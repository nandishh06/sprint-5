"""
Stage 6: Customer Persona Generation

Builds initial customer persona from onboarding data.
Knowledge loaded from knowledge/datasets/business-dna.yaml via KnowledgeRegistry.
"""

from typing import List

from ...core.knowledge_registry import KnowledgeRegistry
from ...schemas.onboarding import CustomerPersona


class PersonaBuilder:
    """Builds customer personas from onboarding data."""

    def __init__(self):
        self._registry = KnowledgeRegistry()

    def build(self, data: dict, industry_info: dict) -> CustomerPersona:
        """Build a customer persona from normalized data and industry info."""
        industry = industry_info["industry"]

        return CustomerPersona(
            age_group=self._registry.get_age_range(industry),
            location=data.get("location") or data.get("operating_region") or "Local area",
            pain_points=self._build_pain_points(data, industry),
            buying_motivation=self._registry.get_buying_motivation(industry),
            preferred_platforms=self._registry.get_preferred_platforms(industry),
            buying_behaviour=self._registry.get_buying_behaviour(industry),
        )

    def _build_pain_points(self, data: dict, industry: str) -> List[str]:
        """Build pain points from user data or fall back to industry defaults."""
        if data["pain_points"]:
            return [p.strip() for p in data["pain_points"].split(",") if p.strip()]
        return self._registry.get_industry_pain_points(industry)