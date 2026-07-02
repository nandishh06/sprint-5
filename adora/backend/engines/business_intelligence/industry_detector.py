"""
Stage 3: Industry Detection

Detects sub-industry and business category from onboarding data.
Knowledge loaded from knowledge/datasets/business-dna.yaml via KnowledgeRegistry.
"""

from typing import Any, Dict, Optional

from ...core.knowledge_registry import KnowledgeRegistry


class IndustryDetector:
    """Detects industry, sub-industry, and business category."""

    def __init__(self):
        self._registry = KnowledgeRegistry()

    def detect(self, data: dict) -> Dict[str, Any]:
        """
        Detect sub-industry and business category.

        Returns:
            dict with keys: industry, sub_industry, category
        """
        industry = data["industry"]
        combined_text = f"{data['products_services']} {data['business_description']} {data['business_type']}".lower()

        sub_industry = self._detect_sub_industry(industry, combined_text)
        category = self._build_category(industry, sub_industry)

        return {
            "industry": industry,
            "sub_industry": sub_industry,
            "category": category,
        }

    def _detect_sub_industry(self, industry: str, text: str) -> Optional[str]:
        """Detect sub-industry by keyword matching against knowledge."""
        sub_industries = self._registry.get_sub_industries(industry)
        if not sub_industries:
            return None

        best_match = None
        best_score = 0

        for sub_name, sub_config in sub_industries.items():
            keywords = sub_config.get("keywords", [])
            score = sum(1 for kw in keywords if kw in text)
            if score > best_score:
                best_score = score
                best_match = sub_name

        if best_match:
            return best_match.replace("_", " ").title()

        return None

    def _build_category(self, industry: str, sub_industry: Optional[str]) -> str:
        """Build a human-readable category string."""
        base = industry.replace("_", " ").title()
        if sub_industry:
            return f"{base} - {sub_industry}"
        return base