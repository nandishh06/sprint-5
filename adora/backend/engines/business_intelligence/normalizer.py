"""
Stage 2: Data Normalization

Cleans and normalizes onboarding input data.
Pure data transformation — no business logic.
"""

from typing import Dict


class DataNormalizer:
    """Normalizes onboarding input data."""

    def normalize(self, data: dict) -> Dict[str, str]:
        """Normalize and clean input data."""
        return {
            "business_name": data.get("business_name", "").strip(),
            "industry": data.get("industry", "").strip().lower(),
            "business_type": (data.get("business_type") or "").strip(),
            "products_services": (data.get("products_services") or "").strip(),
            "business_description": (data.get("business_description") or "").strip(),
            "website": (data.get("website") or "").strip(),
            "instagram": (data.get("instagram") or "").strip(),
            "facebook": (data.get("facebook") or "").strip(),
            "location": (data.get("location") or "").strip(),
            "operating_region": (data.get("operating_region") or "").strip(),
            "target_audience": (data.get("target_audience") or "").strip(),
            "budget": (data.get("budget") or "").strip().lower(),
            "business_goal": (data.get("business_goal") or "").strip().lower(),
            "current_marketing_channels": (data.get("current_marketing_channels") or "").strip().lower(),
            "pain_points": (data.get("pain_points") or "").strip(),
            "preferred_tone": (data.get("preferred_tone") or "").strip().lower(),
            "brand_style": (data.get("brand_style") or "").strip(),
            "primary_cta": (data.get("primary_cta") or "").strip(),
            "competitors": (data.get("competitors") or "").strip(),
        }