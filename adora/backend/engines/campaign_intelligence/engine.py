"""
Campaign Intelligence Engine — Analyzes synchronized campaign data using
the Decision Engine to produce explainable, traceable recommendations.

Every recommendation includes:
  - Evidence (metric values that triggered it)
  - Reasoning (why the decision was made)
  - Confidence (how certain the engine is)
  - Knowledge source (which benchmarks/rules were referenced)
  - Lifecycle status (generated, approved, executed, measured)
"""

import json
import logging
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import select

from ...core.database import AsyncSessionLocal
from ...core.decision_engine import CriterionDef, DecisionEngine
from ...core.marketing_knowledge import MarketingKnowledge
from ...models.business import Business as BusinessModel
from ...models.campaign import Campaign as CampaignModel
from ...models.daily_metric import DailyMetric as DailyMetricModel
from ...models.health import Recommendation as RecommendationModel
from ...models.enums import RecommendationPriority, RecommendationStatus
from ...schemas.types import CampaignHealthAnalysis, CampaignRecommendation

logger = logging.getLogger("adora.campaign_intelligence")


class CampaignIntelligenceEngine:
    """
    Analyzes live campaign data and produces structured recommendations
    using the Decision Engine for scoring and the existing Recommendation
    model for persistence.
    """

    def __init__(
        self,
        decision_engine: Optional[DecisionEngine] = None,
        knowledge: Optional[MarketingKnowledge] = None,
    ):
        self.de = decision_engine or DecisionEngine()
        self.knowledge = knowledge or MarketingKnowledge()

    async def analyze_business_campaigns(
        self, business_id: str
    ) -> CampaignHealthAnalysis:
        """Analyze all campaigns for a business using the Decision Engine."""
        b_id = self._resolve_uuid(business_id)
        if b_id is None:
            return self._empty_analysis(business_id)

        async with AsyncSessionLocal() as session:
            campaigns = await self._fetch_campaigns_with_industry(session, b_id)
            if not campaigns:
                return self._empty_analysis(business_id)

            all_recommendations: List[CampaignRecommendation] = []

            for campaign in campaigns:
                metrics = await self._fetch_recent_metrics(session, campaign["id"], days=14)
                recs = self._analyze_campaign(campaign, metrics)
                all_recommendations.extend(recs)
                await self._persist_recommendations(session, campaign["id"], recs)

            await session.commit()

            return CampaignHealthAnalysis(
                business_id=business_id,
                campaign_count=len(campaigns),
                recommendations=all_recommendations,
                analyzed_at=datetime.now(timezone.utc).isoformat(),
            )

    def _analyze_campaign(
        self, campaign: Dict[str, Any], metrics: List[Dict[str, Any]]
    ) -> List[CampaignRecommendation]:
        """Evaluate a single campaign using the Decision Engine.

        Each evaluation dimension becomes a Decision Engine invocation.
        Scorer functions receive the campaign context and metric data.
        """
        recommendations: List[CampaignRecommendation] = []
        summary = self._summarize_metrics(metrics)

        if not summary["has_data"]:
            return recommendations

        # ── Dimension 1: Spend Efficiency vs CPA benchmark ────
        rec = self._evaluate_spend_efficiency(campaign, summary)
        if rec:
            recommendations.append(rec)

        # ── Dimension 2: ROAS Performance ─────────────────────
        if summary["has_conversion_data"]:
            rec = self._evaluate_roas(campaign, summary)
            if rec:
                recommendations.append(rec)

        # ── Dimension 3: Creative Fatigue ─────────────────────
        if summary.get("frequency"):
            rec = self._evaluate_creative_fatigue(campaign, summary)
            if rec:
                recommendations.append(rec)

        # ── Dimension 4: Budget Utilization ───────────────────
        rec = self._evaluate_budget(campaign, summary)
        if rec:
            recommendations.append(rec)

        # ── Dimension 5: Conversion Volume ────────────────────
        if summary["has_conversion_data"]:
            rec = self._evaluate_conversion_volume(campaign, summary)
            if rec:
                recommendations.append(rec)

        return recommendations

    def _evaluate_spend_efficiency(
        self, campaign: Dict[str, Any], summary: Dict[str, Any]
    ) -> Optional[CampaignRecommendation]:
        """Evaluate CPA against industry benchmarks via the Decision Engine."""
        industry = campaign.get("industry", "")
        platform = campaign.get("platform", "")
        cpa = summary.get("cpa")
        if cpa is None or cpa <= 0:
            return None

        benchmarks = self.knowledge.get_benchmarks(platform, industry)
        if not benchmarks or not benchmarks.cpa_range:
            return None

        benchmark_low, benchmark_high = benchmarks.cpa_range
        context = {
            "cpa": cpa,
            "benchmark_low": benchmark_low,
            "benchmark_high": benchmark_high,
            "industry": industry,
            "platform": platform,
            "daily_budget": campaign.get("daily_budget"),
        }

        criteria = [
            CriterionDef(
                name="cpa_vs_benchmark",
                description="CPA compared to industry benchmark range",
                weight=1.0,
                scorer=self._score_cpa_vs_benchmark,
                knowledge_source="knowledge/marketing/benchmarks.md",
            ),
        ]

        result = self.de.evaluate(
            decision_type="spend_efficiency",
            options=[{"name": campaign.get("name", "Unknown"), **context}],
            criteria=criteria,
            context=context,
        )

        ev = result.top_option
        if ev is None:
            return None

        score = ev.composite_score
        if score > 0.7:
            return CampaignRecommendation(
                campaign_id=str(campaign["id"]),
                campaign_name=campaign.get("name", "Unknown"),
                category="budget",
                title="CPA exceeds benchmark — review targeting and creative",
                description=(
                    f"Current CPA (${cpa:.2f}) is {((cpa / benchmark_high) - 1) * 100:.0f}% above "
                    f"benchmark range (${benchmark_low}-${benchmark_high})."
                ),
                priority="high",
                confidence=ev.overall_confidence,
                estimated_impact="high",
                estimated_effort="1 hour",
                reasoning=ev.summary,
                evidence={"cpa": cpa, "benchmark_low": benchmark_low, "benchmark_high": benchmark_high},
                knowledge_source="knowledge/marketing/benchmarks.md",
                generated_at=datetime.now(timezone.utc).isoformat(),
            )

        if score < 0.3:
            return CampaignRecommendation(
                campaign_id=str(campaign["id"]),
                campaign_name=campaign.get("name", "Unknown"),
                category="budget",
                title="Strong CPA performance — consider scaling budget",
                description=f"CPA (${cpa:.2f}) is well below benchmark (${benchmark_low}). Opportunity to increase spend.",
                priority="medium",
                confidence=ev.overall_confidence,
                estimated_impact="medium",
                estimated_effort="15 minutes",
                reasoning=ev.summary,
                evidence={"cpa": cpa, "benchmark_low": benchmark_low},
                knowledge_source="knowledge/marketing/benchmarks.md",
                generated_at=datetime.now(timezone.utc).isoformat(),
            )

        return None

    def _evaluate_roas(
        self, campaign: Dict[str, Any], summary: Dict[str, Any]
    ) -> Optional[CampaignRecommendation]:
        """Evaluate ROAS profitability via the Decision Engine."""
        roas = summary.get("roas")
        if roas is None or roas <= 0:
            return None

        context = {"roas": roas, "campaign_name": campaign.get("name", "Unknown")}
        criteria = [
            CriterionDef(
                name="roas_profitability",
                description="ROAS relative to profitability threshold",
                weight=1.0,
                scorer=self._score_roas_profitability,
                knowledge_source=None,
            ),
        ]

        result = self.de.evaluate(
            decision_type="roas_performance",
            options=[{"name": campaign.get("name", "Unknown"), **context}],
            criteria=criteria,
            context=context,
        )

        ev = result.top_option
        if ev is None or ev.composite_score < 0.7:
            return None

        return CampaignRecommendation(
            campaign_id=str(campaign["id"]),
            campaign_name=campaign.get("name", "Unknown"),
            category="bidding",
            title="Campaign is not profitable — ROAS below 1.0",
            description=f"Current ROAS is {roas:.2f}:1. Each dollar spent returns less than a dollar.",
            priority="critical",
            confidence=ev.overall_confidence,
            estimated_impact="high",
            estimated_effort="30 minutes",
            reasoning=ev.summary,
            evidence={"roas": roas},
            knowledge_source=None,
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

    def _evaluate_creative_fatigue(
        self, campaign: Dict[str, Any], summary: Dict[str, Any]
    ) -> Optional[CampaignRecommendation]:
        """Detect creative fatigue from frequency via the Decision Engine."""
        frequency = summary.get("frequency")
        if frequency is None:
            return None

        context = {"frequency": frequency, "threshold": 4.0}
        criteria = [
            CriterionDef(
                name="creative_fatigue",
                description="Ad frequency relative to fatigue threshold",
                weight=1.0,
                scorer=self._score_creative_fatigue,
                knowledge_source="knowledge/marketing/benchmarks.md",
            ),
        ]

        result = self.de.evaluate(
            decision_type="creative_fatigue",
            options=[{"name": campaign.get("name", "Unknown"), **context}],
            criteria=criteria,
            context=context,
        )

        ev = result.top_option
        if ev is None or ev.composite_score < 0.7:
            return None

        return CampaignRecommendation(
            campaign_id=str(campaign["id"]),
            campaign_name=campaign.get("name", "Unknown"),
            category="creative",
            title="Creative fatigue detected — high frequency",
            description=f"Frequency is {frequency:.1f} (threshold: 4.0). Audiences are seeing the same ads too often.",
            priority="high",
            confidence=ev.overall_confidence,
            estimated_impact="medium",
            estimated_effort="2 hours",
            reasoning=ev.summary,
            evidence={"frequency": frequency, "threshold": 4.0},
            knowledge_source="knowledge/marketing/benchmarks.md",
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

    def _evaluate_budget(
        self, campaign: Dict[str, Any], summary: Dict[str, Any]
    ) -> Optional[CampaignRecommendation]:
        """Evaluate budget utilization via the Decision Engine."""
        daily_budget = campaign.get("daily_budget")
        if not daily_budget or float(daily_budget) <= 0:
            return None

        daily_spend = summary.get("daily_avg_spend", 0)
        utilization = daily_spend / float(daily_budget)

        context = {"utilization": utilization, "daily_budget": float(daily_budget), "daily_spend": daily_spend}
        criteria = [
            CriterionDef(
                name="budget_utilization",
                description="Percentage of daily budget being spent",
                weight=1.0,
                scorer=self._score_budget_utilization,
                knowledge_source=None,
            ),
        ]

        result = self.de.evaluate(
            decision_type="budget_utilization",
            options=[{"name": campaign.get("name", "Unknown"), **context}],
            criteria=criteria,
            context=context,
        )

        ev = result.top_option
        if ev is None or ev.composite_score < 0.7:
            return None

        return CampaignRecommendation(
            campaign_id=str(campaign["id"]),
            campaign_name=campaign.get("name", "Unknown"),
            category="budget",
            title="Budget underutilized — increase daily budget or check delivery",
            description=f"Only {utilization * 100:.0f}% of daily budget (${float(daily_budget):.0f}) is being spent.",
            priority="medium",
            confidence=ev.overall_confidence,
            estimated_impact="medium",
            estimated_effort="15 minutes",
            reasoning=ev.summary,
            evidence={"utilization": utilization, "daily_budget": float(daily_budget), "daily_spend": daily_spend},
            knowledge_source=None,
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

    def _evaluate_conversion_volume(
        self, campaign: Dict[str, Any], summary: Dict[str, Any]
    ) -> Optional[CampaignRecommendation]:
        """Evaluate conversion volume for Smart Bidding readiness via the Decision Engine."""
        total_conversions = summary.get("total_conversions", 0)
        if total_conversions >= 50:
            return None

        context = {"total_conversions": total_conversions, "threshold": 50}
        criteria = [
            CriterionDef(
                name="conversion_volume",
                description="Conversion volume relative to Smart Bidding threshold",
                weight=1.0,
                scorer=self._score_conversion_volume,
                knowledge_source="knowledge/marketing/bidding-stratergies.md",
            ),
        ]

        result = self.de.evaluate(
            decision_type="conversion_volume",
            options=[{"name": campaign.get("name", "Unknown"), **context}],
            criteria=criteria,
            context=context,
        )

        ev = result.top_option
        if ev is None or ev.composite_score < 0.5:
            return None

        score = ev.composite_score
        is_zero = total_conversions == 0

        return CampaignRecommendation(
            campaign_id=str(campaign["id"]),
            campaign_name=campaign.get("name", "Unknown"),
            category="tracking" if is_zero else "bidding",
            title="No conversions detected — verify tracking setup" if is_zero
                  else "Low conversion volume — Smart Bidding may struggle",
            description="Zero conversions in the last 14 days." if is_zero
                        else f"Only {total_conversions} conversions in 14 days. Minimum 50 needed.",
            priority="critical" if is_zero else "medium",
            confidence=ev.overall_confidence,
            estimated_impact="high" if is_zero else "medium",
            estimated_effort="1 hour" if is_zero else "30 minutes",
            reasoning=ev.summary,
            evidence={"total_conversions": total_conversions, "threshold": 50},
            knowledge_source="knowledge/marketing/bidding-stratergies.md",
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

    # ── Decision Engine Scorer Functions ───────────────────────────────

    @staticmethod
    def _score_cpa_vs_benchmark(option: Dict, context: Dict) -> Tuple[float, str, float]:
        cpa = option.get("cpa", 0)
        low = option.get("benchmark_low", 0)
        high = option.get("benchmark_high", 0)
        if high <= 0:
            return 0.5, "No benchmark available", 0.3

        ratio = cpa / high
        if ratio > 1.5:
            score = min(1.0, (ratio - 1.5) / 2.0 + 0.7)
            return score, f"CPA ${cpa:.2f} is {(ratio - 1) * 100:.0f}% above benchmark high ${high}", 0.8
        if ratio < 0.7:
            score = max(0.1, 0.3 - (0.7 - ratio))
            return score, f"CPA ${cpa:.2f} is {((low / cpa) - 1) * 100:.0f}% below benchmark low ${low}", 0.8
        return 0.5, f"CPA ${cpa:.2f} within benchmark range ${low}-${high}", 0.7

    @staticmethod
    def _score_roas_profitability(option: Dict, context: Dict) -> Tuple[float, str, float]:
        roas = option.get("roas", 1.0)
        if roas < 1.0:
            return 0.9, f"ROAS {roas:.2f}:1 is below breakeven — campaign losing money", 0.9
        if roas < 2.0:
            return 0.5, f"ROAS {roas:.2f}:1 is marginal — above breakeven but below healthy", 0.7
        return 0.1, f"ROAS {roas:.2f}:1 is healthy", 0.8

    @staticmethod
    def _score_creative_fatigue(option: Dict, context: Dict) -> Tuple[float, str, float]:
        frequency = option.get("frequency", 0)
        threshold = option.get("threshold", 4.0)
        if frequency > threshold:
            excess = (frequency - threshold) / threshold
            score = min(1.0, 0.7 + excess)
            return score, f"Frequency {frequency:.1f} exceeds threshold {threshold:.1f}", 0.85
        return 0.1, f"Frequency {frequency:.1f} is below fatigue threshold {threshold:.1f}", 0.8

    @staticmethod
    def _score_budget_utilization(option: Dict, context: Dict) -> Tuple[float, str, float]:
        utilization = option.get("utilization", 1.0)
        if utilization < 0.5:
            score = 0.7 + (0.5 - utilization)
            return min(1.0, score), f"Only {utilization * 100:.0f}% of budget utilized", 0.7
        return 0.1, f"{utilization * 100:.0f}% of budget utilized — sufficient", 0.7

    @staticmethod
    def _score_conversion_volume(option: Dict, context: Dict) -> Tuple[float, str, float]:
        conversions = option.get("total_conversions", 0)
        threshold = option.get("threshold", 50)
        if conversions == 0:
            return 0.95, "Zero conversions in 14 days — tracking may be broken", 0.9
        ratio = conversions / threshold
        if ratio < 0.3:
            return 0.8, f"Only {conversions} conversions ({ratio * 100:.0f}% of {threshold} threshold)", 0.7
        if ratio < 0.5:
            return 0.6, f"{conversions} conversions — approaching {threshold} threshold", 0.7
        return 0.1, f"{conversions} conversions is sufficient", 0.8

    # ── Persistence ────────────────────────────────────────────────────

    async def _persist_recommendations(
        self, session: Any, campaign_id: uuid.UUID, recommendations: List[CampaignRecommendation]
    ) -> None:
        for rec in recommendations:
            new_rec = RecommendationModel(
                campaign_id=campaign_id,
                title=rec.title,
                description=rec.description,
                priority=self._map_priority(rec.priority),
                status=RecommendationStatus.OPEN,
                category=rec.category,
                estimated_effort=rec.estimated_effort,
                estimated_impact=rec.estimated_impact,
                confidence=rec.confidence,
                reasoning=rec.reasoning,
                knowledge_source=rec.knowledge_source,
                evidence=json.dumps(rec.evidence) if rec.evidence else None,
            )
            session.add(new_rec)

    # ── Helpers ────────────────────────────────────────────────────────

    @staticmethod
    def _resolve_uuid(value: str) -> Optional[uuid.UUID]:
        try:
            return uuid.UUID(value)
        except (ValueError, AttributeError):
            return None

    @staticmethod
    def _empty_analysis(business_id: str) -> CampaignHealthAnalysis:
        return CampaignHealthAnalysis(
            business_id=business_id,
            campaign_count=0,
            recommendations=[],
            analyzed_at=datetime.now(timezone.utc).isoformat(),
        )

    @staticmethod
    def _map_priority(priority: str) -> RecommendationPriority:
        mapping = {"critical": RecommendationPriority.CRITICAL, "high": RecommendationPriority.HIGH,
                    "medium": RecommendationPriority.MEDIUM, "low": RecommendationPriority.LOW}
        return mapping.get(priority, RecommendationPriority.MEDIUM)

    @staticmethod
    def _summarize_metrics(metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not metrics:
            return {"has_data": False, "has_conversion_data": False}
        total_spend = sum(m.get("spend", 0) or 0 for m in metrics)
        total_impressions = sum(m.get("impressions", 0) or 0 for m in metrics)
        total_clicks = sum(m.get("clicks", 0) or 0 for m in metrics)
        total_conversions = sum(m.get("conversions", 0) or 0 for m in metrics)
        total_conversion_value = sum(m.get("conversion_value", 0) or 0 for m in metrics)
        days = len(metrics)
        return {
            "has_data": total_spend > 0 and total_impressions > 0,
            "has_conversion_data": total_conversions > 0,
            "total_spend": total_spend,
            "daily_avg_spend": total_spend / days if days > 0 else 0,
            "total_impressions": total_impressions,
            "total_clicks": total_clicks,
            "total_conversions": total_conversions,
            "cpa": total_spend / total_conversions if total_conversions > 0 else None,
            "roas": total_conversion_value / total_spend if total_spend > 0 else None,
            "ctr": (total_clicks / total_impressions * 100) if total_impressions > 0 else 0,
            "frequency": metrics[-1].get("frequency", 0) if metrics else 0,
        }

    @staticmethod
    async def _fetch_campaigns_with_industry(session: Any, business_id: uuid.UUID) -> List[Dict[str, Any]]:
        """Fetch campaigns joined with their Business industry."""
        result = await session.execute(
            select(CampaignModel, BusinessModel.industry)
            .join(BusinessModel, CampaignModel.business_id == BusinessModel.id)
            .where(
                CampaignModel.business_id == business_id,
                CampaignModel.status.in_(["active", "paused", "ready"]),
            )
            .order_by(CampaignModel.created_at.desc())
        )
        rows = result.all()
        return [
            {
                "id": c.id,
                "name": c.name,
                "status": c.status.value if hasattr(c.status, "value") else str(c.status),
                "platform": c.platform.value if hasattr(c.platform, "value") else str(c.platform),
                "objective": c.objective.value if hasattr(c.objective, "value") else str(c.objective),
                "daily_budget": float(c.daily_budget) if c.daily_budget else None,
                "is_active": c.is_active,
                "industry": industry,
            }
            for c, industry in rows
        ]

    @staticmethod
    async def _fetch_recent_metrics(session: Any, campaign_id: uuid.UUID, days: int = 14) -> List[Dict[str, Any]]:
        result = await session.execute(
            select(DailyMetricModel)
            .where(DailyMetricModel.campaign_id == campaign_id)
            .order_by(DailyMetricModel.date.desc())
            .limit(days)
        )
        metrics = result.scalars().all()
        return [
            {
                "date": m.date, "impressions": m.impressions, "clicks": m.clicks,
                "spend": float(m.spend) if m.spend else 0,
                "conversions": m.conversions,
                "conversion_value": float(m.conversion_value) if m.conversion_value else 0,
                "ctr": m.ctr, "cpc": m.cpc,
                "cpa": float(m.cpa) if m.cpa else None,
                "roas": float(m.roas) if m.roas else None,
                "frequency": m.frequency,
            }
            for m in metrics
        ]
