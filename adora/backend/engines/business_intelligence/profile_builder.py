"""
Stage 7: Business Profile Generation

Generates normalized Business Profile from onboarding data.
Pure data transformation — no marketing knowledge.
"""

from typing import Dict, List, Optional

from ...schemas.onboarding import BusinessProfileOutput


class ProfileBuilder:
    """Builds normalized Business Profile from onboarding data."""

    def build(self, data: dict, industry_info: dict) -> BusinessProfileOutput:
        """Generate a normalized Business Profile."""
        return BusinessProfileOutput(
            business_name=data["business_name"],
            industry=industry_info["industry"],
            sub_industry=industry_info["sub_industry"],
            description=data["business_description"] or None,
            website=data["website"] or None,
            social_media=self._parse_social_media(data),
            location=data["location"] or None,
            operating_region=data["operating_region"] or None,
            target_audience_summary=data["target_audience"] or None,
            budget_tier=self._detect_budget_tier(data["budget"]),
            primary_goal=data["business_goal"] or None,
            marketing_channels=self._parse_csv(data["current_marketing_channels"]),
            pain_points=self._parse_csv(data["pain_points"]),
            preferred_tone=data["preferred_tone"] or None,
            brand_style=data["brand_style"] or None,
            primary_cta=data["primary_cta"] or None,
            competitors=self._parse_csv(data["competitors"]),
        )

    def _parse_social_media(self, data: dict) -> Dict[str, str]:
        social: Dict[str, str] = {}
        if data["instagram"]:
            social["instagram"] = data["instagram"]
        if data["facebook"]:
            social["facebook"] = data["facebook"]
        return social

    def _parse_csv(self, value: str) -> List[str]:
        if not value:
            return []
        return [item.strip() for item in value.split(",") if item.strip()]

    def _detect_budget_tier(self, budget: str) -> Optional[str]:
        if not budget:
            return None
        if any(w in budget for w in ["low", "small", "minimal", "500", "1000"]):
            return "starter"
        elif any(w in budget for w in ["medium", "moderate", "5000", "10000", "10k"]):
            return "growth"
        elif any(w in budget for w in ["high", "large", "significant", "20000", "50000", "50k"]):
            return "established"
        return "starter"