"""
Decision Engine — Central reasoning layer for all Adora intelligence engines.

Provides a reusable framework for multi-factor scoring, weighted decision
making, confidence calculation, recommendation ranking, and explanation
generation.

All engines (Platform Selection, Budget Allocation, Creative Intelligence,
Growth Health, Execution) use this same engine instead of implementing
their own scoring systems.

The Decision Engine contains NO marketing knowledge.
It consumes knowledge through scorer functions provided by the caller.

Architecture:
    Engine → Scorer Functions → MarketingKnowledge / Rules / Benchmarks

Input: DecisionContext (strongly typed) or Dict[str, Any] for backward compat.
Output: DecisionResult with ranked options and decision trace.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from .types import DecisionContext


# ── Type aliases ────────────────────────────────────────────────────────────

# A scorer function evaluates one option against one criterion.
# Signature: (option_data, context) -> (score: 0-1, rationale: str, confidence: 0-1)
# context is a DecisionContext (preferred) or Dict[str, Any] (legacy).
ScorerFn = Callable[..., Tuple[float, str, float]]


# ── Data classes ────────────────────────────────────────────────────────────

@dataclass
class CriterionDef:
    """Definition of a scoring criterion."""
    name: str
    description: str
    weight: float  # 0.0 to 1.0 (relative importance)
    scorer: ScorerFn
    knowledge_source: Optional[str] = None  # e.g. "knowledge/marketing/benchmarks.md"


@dataclass
class FactorScore:
    """Score for a single criterion applied to one option."""
    criterion_name: str
    criterion_description: str
    raw_score: float          # 0.0 to 1.0
    weight: float             # 0.0 to 1.0
    weighted_score: float     # raw_score * weight
    rationale: str            # Why this score was given
    confidence: float         # 0.0 to 1.0 — how sure we are of this score
    knowledge_source: Optional[str] = None


@dataclass
class OptionEval:
    """Complete evaluation of one option across all criteria."""
    option_id: str
    option_name: str
    option_data: Dict[str, Any] = field(default_factory=dict)
    factor_scores: List[FactorScore] = field(default_factory=list)
    composite_score: float = 0.0   # 0.0 to 1.0 — weighted average
    overall_confidence: float = 0.0  # 0.0 to 1.0
    summary: str = ""
    rank: int = 0


@dataclass
class DecisionEntry:
    """A single recorded decision in the decision log."""
    decision_id: str = ""
    decision_type: str = ""       # e.g. "platform_selection", "budget_allocation"
    option_name: str = ""
    composite_score: float = 0.0
    confidence: float = 0.0
    summary: str = ""
    factor_details: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: str = ""


@dataclass
class DecisionResult:
    """The complete result of a decision process."""
    decision_type: str
    evaluations: List[OptionEval]
    ranked_options: List[OptionEval]
    top_option: Optional[OptionEval] = None
    decision_log: List[DecisionEntry] = field(default_factory=list)
    generated_at: str = ""


# ── The Engine ──────────────────────────────────────────────────────────────

class DecisionEngine:
    """
    Central decision-making engine for Adora.

    Provides generic multi-factor scoring, weighted ranking, confidence
    calculation, and explanation generation. Contains NO domain knowledge.

    Usage:
        engine = DecisionEngine()

        result = engine.evaluate(
            decision_type="platform_selection",
            options=[{"name": "instagram", ...}, {"name": "google", ...}],
            criteria=[
                CriterionDef(name="industry_fit", weight=0.25,
                    scorer=lambda opt, ctx: (0.9, "Good fit", 0.8)),
                ...
            ],
            context={"industry": "skincare", ...},
        )

        # result.ranked_options — sorted by composite score
        # result.top_option — the best option
        # result.decision_log — trace of every decision
    """

    def evaluate(
        self,
        decision_type: str,
        options: List[Dict[str, Any]],
        criteria: List[CriterionDef],
        context: Optional[Union[DecisionContext, Dict[str, Any]]] = None,
        weights: Optional[Dict[str, float]] = None,
    ) -> DecisionResult:
        """
        Evaluate multiple options against multiple criteria.

        Args:
            decision_type: Identifier for this type of decision
            options: List of option dicts (must include "name" key)
            criteria: List of CriterionDef with scorer functions
            context: DecisionContext (preferred) or Dict (legacy)
            weights: Optional override of criterion weights

        Returns:
            DecisionResult with scored, ranked options and decision log
        """
        # Normalize context to dict for scorer functions
        ctx: Dict[str, Any]
        if isinstance(context, DecisionContext):
            ctx = context.__dict__
        else:
            ctx = context or {}
        evaluations: List[OptionEval] = []
        log_entries: List[DecisionEntry] = []

        # Apply weight overrides if provided
        resolved_criteria = self._apply_weights(criteria, weights)

        for option in options:
            option_name = option.get("name", str(option.get("id", "unknown")))
            option_id = option.get("id", str(uuid.uuid4()))

            # Score this option against every criterion
            factor_scores = self._score_option(option, ctx, resolved_criteria)

            # Calculate composite score (weighted average)
            composite = self._calculate_composite(factor_scores)

            # Calculate overall confidence
            confidence = self._calculate_confidence(factor_scores)

            # Generate summary explanation
            summary = self._generate_summary(
                option_name, factor_scores, composite, confidence
            )

            evaluation = OptionEval(
                option_id=option_id,
                option_name=option_name,
                option_data=option,
                factor_scores=factor_scores,
                composite_score=composite,
                overall_confidence=confidence,
                summary=summary,
            )
            evaluations.append(evaluation)

            # Log the decision
            log_entries.append(DecisionEntry(
                decision_id=str(uuid.uuid4()),
                decision_type=decision_type,
                option_name=option_name,
                composite_score=composite,
                confidence=confidence,
                summary=summary,
                factor_details=[
                    {
                        "criterion": fs.criterion_name,
                        "score": fs.raw_score,
                        "weight": fs.weight,
                        "weighted_score": fs.weighted_score,
                        "rationale": fs.rationale,
                        "confidence": fs.confidence,
                        "knowledge_source": fs.knowledge_source,
                    }
                    for fs in factor_scores
                ],
                timestamp=datetime.now(timezone.utc).isoformat(),
            ))

        # Rank by composite score (descending)
        ranked = sorted(evaluations, key=lambda e: e.composite_score, reverse=True)
        for i, ev in enumerate(ranked):
            ev.rank = i + 1

        top = ranked[0] if ranked else None

        return DecisionResult(
            decision_type=decision_type,
            evaluations=evaluations,
            ranked_options=ranked,
            top_option=top,
            decision_log=log_entries,
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

    def score_single(
        self,
        option: Dict[str, Any],
        criteria: List[CriterionDef],
        context: Optional[Union[DecisionContext, Dict[str, Any]]] = None,
    ) -> OptionEval:
        """
        Evaluate a single option against criteria.
        Useful when you already know which option to evaluate.
        """
        ctx: Dict[str, Any]
        if isinstance(context, DecisionContext):
            ctx = context.__dict__
        else:
            ctx = context or {}
        option_name = option.get("name", "unknown")
        option_id = option.get("id", str(uuid.uuid4()))

        factor_scores = self._score_option(option, ctx, criteria)
        composite = self._calculate_composite(factor_scores)
        confidence = self._calculate_confidence(factor_scores)
        summary = self._generate_summary(option_name, factor_scores, composite, confidence)

        return OptionEval(
            option_id=option_id,
            option_name=option_name,
            option_data=option,
            factor_scores=factor_scores,
            composite_score=composite,
            overall_confidence=confidence,
            summary=summary,
        )

    def _score_option(
        self,
        option: Dict[str, Any],
        context: Dict[str, Any],
        criteria: List[CriterionDef],
    ) -> List[FactorScore]:
        """Score one option against all criteria."""
        scores: List[FactorScore] = []

        for criterion in criteria:
            try:
                raw_score, rationale, confidence = criterion.scorer(option, context)
            except Exception as e:
                # If a scorer fails, score neutrally with low confidence
                raw_score = 0.5
                rationale = f"Scoring error: {str(e)}"
                confidence = 0.1

            # Clamp values
            raw_score = max(0.0, min(1.0, raw_score))
            confidence = max(0.0, min(1.0, confidence))

            weighted = raw_score * criterion.weight

            scores.append(FactorScore(
                criterion_name=criterion.name,
                criterion_description=criterion.description,
                raw_score=raw_score,
                weight=criterion.weight,
                weighted_score=weighted,
                rationale=rationale,
                confidence=confidence,
                knowledge_source=criterion.knowledge_source,
            ))

        return scores

    def _calculate_composite(self, factor_scores: List[FactorScore]) -> float:
        """Calculate weighted composite score across all factors."""
        if not factor_scores:
            return 0.0

        total_weight = sum(fs.weight for fs in factor_scores)
        if total_weight == 0:
            return 0.0

        weighted_sum = sum(fs.weighted_score for fs in factor_scores)
        return weighted_sum / total_weight

    def _calculate_confidence(self, factor_scores: List[FactorScore]) -> float:
        """Calculate overall confidence from individual factor confidences."""
        if not factor_scores:
            return 0.0

        total_weight = sum(fs.weight for fs in factor_scores)
        if total_weight == 0:
            return 0.0

        # Weighted average of confidences
        weighted_confidence = sum(
            fs.confidence * fs.weight for fs in factor_scores
        ) / total_weight

        # Penalize for missing knowledge sources
        missing_knowledge = sum(
            1 for fs in factor_scores if not fs.knowledge_source
        )
        penalty = missing_knowledge * 0.05

        # Penalize for very low scores (indicates guessing)
        low_score_count = sum(1 for fs in factor_scores if fs.raw_score == 0.5 and fs.confidence < 0.3)
        penalty += low_score_count * 0.1

        return max(0.1, min(1.0, weighted_confidence - penalty))

    def _generate_summary(
        self,
        option_name: str,
        factor_scores: List[FactorScore],
        composite: float,
        confidence: float,
    ) -> str:
        """Generate a human-readable summary of why this option scored as it did."""
        parts: List[str] = []

        # Score tier
        if composite >= 0.8:
            parts.append(f"Strong recommendation for {option_name}")
        elif composite >= 0.6:
            parts.append(f"Moderate recommendation for {option_name}")
        elif composite >= 0.4:
            parts.append(f"Weak recommendation for {option_name}")
        else:
            parts.append(f"Not recommended: {option_name}")

        # Top contributing factors (highest scores)
        high_scores = sorted(
            [fs for fs in factor_scores if fs.raw_score >= 0.7],
            key=lambda fs: fs.weighted_score, reverse=True
        )
        for fs in high_scores[:2]:
            parts.append(f"  + {fs.criterion_name}: {fs.rationale}")

        # Bottom contributing factors (lowest scores)
        low_scores = sorted(
            [fs for fs in factor_scores if fs.raw_score < 0.5],
            key=lambda fs: fs.weighted_score
        )
        for fs in low_scores[:2]:
            parts.append(f"  - {fs.criterion_name}: {fs.rationale}")

        # Confidence note
        if confidence < 0.4:
            parts.append(f"  Low confidence ({confidence:.2f}) — limited data available")
        elif confidence > 0.8:
            parts.append(f"  High confidence ({confidence:.2f}) — strong data support")

        return "\n".join(p.strip() for p in parts)

    def _apply_weights(
        self,
        criteria: List[CriterionDef],
        weights: Optional[Dict[str, float]],
    ) -> List[CriterionDef]:
        """Apply weight overrides to criteria."""
        if not weights:
            return criteria

        resolved = []
        for c in criteria:
            if c.name in weights:
                resolved.append(CriterionDef(
                    name=c.name,
                    description=c.description,
                    weight=weights[c.name],
                    scorer=c.scorer,
                    knowledge_source=c.knowledge_source,
                ))
            else:
                resolved.append(c)

        return resolved

    def compute_priority(
        self,
        composite_score: float,
        confidence: float,
        base_priority: int = 1,
        max_priority: int = 5,
    ) -> int:
        """
        Convert a composite score to a priority ranking.

        Lower number = higher priority (1 = highest).
        Useful when you need to assign ordinal priorities from scores.
        """
        if composite_score >= 0.9 and confidence >= 0.7:
            return max(1, base_priority)
        elif composite_score >= 0.7:
            return max(1, base_priority)
        elif composite_score >= 0.5:
            return min(max_priority, base_priority + 1)
        else:
            return min(max_priority, base_priority + 2)
