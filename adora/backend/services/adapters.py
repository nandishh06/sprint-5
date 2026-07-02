"""
Lightweight adapter service — maps backend domain data to frontend-facing
response shapes so the frontend can consume existing APIs without backend
architecture changes.

These are thin mapping layers, not new business logic.
"""

from typing import Any, Dict, List, Optional

from ..schemas.blueprint import GrowthBlueprintOutput
from ..schemas.onboarding import OnboardingResponse


def onboarding_to_frontend_business(
    onboarding: OnboardingResponse,
) -> Dict[str, Any]:
    """Map a FullOnboardingResponse to the frontend's expected Business shape.

    Frontend `/workspaces/:id/business` GET expects:
    {
      profile: { id, name, industry, website, description, createdAt },
      dna: { positioning, differentiators[], valueProps[], archetype? },
      audience: { segments: [...] },
      maturity: { stage, score },
      growthScore: { overall, breakdown: [{label, value}] },
      brandVoice?: { tone, guidelines[] },
      decisionConfidence?: number
    }
    """
    profile = onboarding.business_profile
    dna = onboarding.business_dna
    persona = onboarding.customer_persona

    return {
        "profile": {
            "id": onboarding.business_id,
            "name": profile.business_name,
            "industry": profile.industry,
            "website": profile.website,
            "description": profile.description,
            "createdAt": onboarding.processed_at,
        },
        "dna": {
            "positioning": dna.brand_positioning,
            "differentiators": dna.business_strengths or [],
            "valueProps": [dna.core_offer],
            "archetype": dna.communication_style,
        },
        "audience": {
            "segments": [
                {
                    "name": "Primary",
                    "description": dna.target_market,
                    "ageRange": persona.age_group,
                    "location": persona.location,
                    "painPoints": persona.pain_points,
                    "buyingMotivation": persona.buying_motivation,
                }
            ]
        },
        "maturity": {
            "stage": onboarding.business_maturity.level,
            "score": onboarding.business_maturity.score,
        },
        "growthScore": {
            "overall": onboarding.confidence_score * 100,
            "breakdown": [
                {"label": "Data Quality", "value": onboarding.confidence_score * 100},
                {"label": "Market Fit", "value": min(100, onboarding.confidence_score * 100 + 10)},
                {"label": "Readiness", "value": max(0, onboarding.confidence_score * 100 - 5)},
            ],
        },
        "brandVoice": {
            "tone": dna.brand_voice,
            "guidelines": [dna.communication_style],
        },
        "decisionConfidence": onboarding.confidence_score,
    }


def blueprint_to_frontend_blueprint(
    blueprint: GrowthBlueprintOutput,
) -> Dict[str, Any]:
    """Map a GrowthBlueprintOutput to the frontend's expected Blueprint shape.

    Frontend `/workspaces/:id/blueprint` GET expects:
    {
      id, summary,
      platforms: [{ platform, priority, rationale, objective, budgetShare }],
      budget: { total, currency, breakdown: [{ platform, amount, pct }] },
      roadmap: [{ phase, weeks, actions: [...] }],
      milestones: [{ week, title, metric, target }],
      risks: [{ risk, likelihood, impact, mitigation }],
      outcomes: [{ month, description }],
      nextActions: [{ action, priority, effort }],
      generatedAt
    }
    """
    return {
        "id": blueprint.business_id,
        "summary": blueprint.summary,
        "platforms": [
            {
                "platform": p.platform,
                "priority": p.priority,
                "rationale": p.rationale,
                "objective": p.suggested_objective,
                "budgetShare": p.budget_allocation,
            }
            for p in blueprint.platform_recommendations
        ],
        "budget": {
            "total": blueprint.budget_allocation.total_monthly_estimate if blueprint.budget_allocation else "N/A",
            "currency": "USD",
            "breakdown": [
                {"platform": k, "amount": v, "pct": v}
                for k, v in (blueprint.budget_allocation.platform_split.items() if blueprint.budget_allocation else {})
            ],
        },
        "roadmap": [
            {
                "phase": p.name,
                "weeks": f"W{p.week_start}-W{p.week_end}",
                "objective": p.objective,
                "actions": [
                    {
                        "title": a.title,
                        "description": a.description,
                        "priority": a.priority,
                        "effort": a.estimated_effort,
                    }
                    for a in p.actions
                ],
            }
            for p in blueprint.phases
        ],
        "milestones": [
            m for phase in blueprint.phases for m in [
                {
                    "week": ms.target_week,
                    "title": ms.title,
                    "metric": ms.metric_target,
                    "target": ms.metric_value,
                }
                for ms in phase.milestones
            ]
        ],
        "risks": [
            {
                "risk": r.risk,
                "likelihood": r.likelihood,
                "impact": r.impact,
                "mitigation": r.mitigation,
            }
            for r in blueprint.risks
        ],
        "outcomes": [
            {"month": k.replace("_", " ").title(), "description": v}
            for k, v in blueprint.expected_outcomes.items()
        ],
        "nextActions": [
            a for phase in blueprint.phases for a in [
                {
                    "action": act.title,
                    "priority": f"P{act.priority}",
                    "effort": act.estimated_effort,
                }
                for act in phase.actions[:3]
            ]
        ][:5],
        "generatedAt": blueprint.generated_at,
    }
