"""
Stage 4: Business DNA Generation

Generates structured Business DNA from normalized onboarding data.
Knowledge loaded from knowledge/datasets/business-dna.yaml via KnowledgeRegistry.
"""

from typing import List

from ...core.knowledge_registry import KnowledgeRegistry
from ...schemas.onboarding import BusinessDnaOutput


class DnaBuilder:
    """Builds structured Business DNA from onboarding data."""

    def __init__(self):
        self._registry = KnowledgeRegistry()

    def build(self, data: dict, industry_info: dict) -> BusinessDnaOutput:
        """Generate Business DNA from normalized data and industry info."""
        industry = industry_info["industry"]
        business_name = data["business_name"]
        products = data["products_services"] or "products/services"
        goal = data["business_goal"] or "brand awareness"

        return BusinessDnaOutput(
            business_identity=self._build_identity(business_name, industry, products),
            brand_positioning=self._build_positioning(business_name, industry, data),
            target_market=self._build_target_market(data, industry),
            core_offer=products,
            audience_type=self._registry.get_audience_type(industry),
            audience_intent=self._registry.get_audience_intent(industry),
            business_category=industry_info["category"],
            marketing_maturity=self._detect_marketing_maturity(data),
            communication_style=self._registry.get_communication_style(industry),
            brand_voice=self._registry.get_brand_voice(industry),
            growth_goal=self._map_growth_goal(goal),
            business_strengths=self._detect_strengths(data, industry),
            potential_weaknesses=self._detect_weaknesses(data, industry),
            estimated_complexity=self._estimate_complexity(data),
            confidence_score=self._calculate_confidence(data),
        )

    def _build_identity(self, name: str, industry: str, products: str) -> str:
        return f"{name} is a {industry.replace('_', ' ')} business offering {products}"

    def _build_positioning(self, name: str, industry: str, data: dict) -> str:
        audience = data.get("target_audience") or "customers"
        templates = {
            "fashion": f"{name} positions itself as a style destination for {audience}",
            "jewelry": f"{name} positions itself as a purveyor of quality jewelry for {audience}",
            "skincare": f"{name} positions itself as a skincare solution for {audience}",
            "beauty": f"{name} positions itself as a beauty authority for {audience}",
            "salon": f"{name} positions itself as a trusted salon for {audience}",
            "clinic": f"{name} positions itself as a professional healthcare provider for {audience}",
            "gym": f"{name} positions itself as a fitness partner for {audience}",
            "local_service": f"{name} positions itself as a reliable service provider for {audience}",
        }
        return templates.get(industry, f"{name} serves {audience}")

    def _build_target_market(self, data: dict, industry: str) -> str:
        return data.get("target_audience") or f"Customers interested in {industry.replace('_', ' ')}"

    def _detect_strengths(self, data: dict, industry: str) -> List[str]:
        strengths: List[str] = []
        strengths.extend(self._registry.get_industry_strengths(industry))

        if data["website"]:
            strengths.append("Has an online presence")
        if data["instagram"] or data["facebook"]:
            strengths.append("Active on social media")
        if data["products_services"]:
            strengths.append("Clear product/service offering")
        if data["target_audience"]:
            strengths.append("Defined target audience")
        if data["business_goal"]:
            strengths.append("Has clear business objectives")
        if data["competitors"]:
            strengths.append("Aware of competitive landscape")

        return strengths[:5]

    def _detect_weaknesses(self, data: dict, industry: str) -> List[str]:
        weaknesses: List[str] = []

        if not data["website"]:
            weaknesses.append("No website detected — limits credibility and tracking")
        if not data["instagram"] and not data["facebook"]:
            weaknesses.append("No social media presence detected")
        if not data["target_audience"]:
            weaknesses.append("Undefined target audience — may waste ad spend")
        if not data["business_goal"]:
            weaknesses.append("No clear business goal — campaigns may lack direction")
        if not data["pain_points"]:
            weaknesses.append("Customer pain points not identified — messaging may miss the mark")
        if not data["competitors"]:
            weaknesses.append("Competitive landscape unknown — positioning may be weak")
        if not data["products_services"]:
            weaknesses.append("Product/service offering unclear — creative direction limited")

        weaknesses.extend(self._registry.get_industry_weaknesses(industry))
        return weaknesses[:5]

    def _map_growth_goal(self, goal: str) -> str:
        goal_lower = goal.lower()
        if any(w in goal_lower for w in ["lead", "customer", "client", "appointment"]):
            return "Lead generation and customer acquisition"
        elif any(w in goal_lower for w in ["sale", "revenue", "sell", "product", "order"]):
            return "Sales and revenue growth"
        elif any(w in goal_lower for w in ["aware", "reach", "visibility", "brand"]):
            return "Brand awareness and reach"
        elif any(w in goal_lower for w in ["traffic", "visit", "website"]):
            return "Website traffic and engagement"
        elif any(w in goal_lower for w in ["loyalty", "retain", "repeat", "return"]):
            return "Customer loyalty and retention"
        elif any(w in goal_lower for w in ["engage", "follow", "social", "community"]):
            return "Social media engagement and community"
        else:
            return "Brand awareness and customer acquisition"

    def _estimate_complexity(self, data: dict) -> str:
        score = sum(1 for field in [
            "website", "instagram", "target_audience", "business_goal",
            "products_services", "competitors", "pain_points", "budget",
        ] if data.get(field))

        if score <= 2:
            return "simple"
        elif score <= 5:
            return "moderate"
        return "complex"

    def _calculate_confidence(self, data: dict) -> float:
        score = 0.3
        if data["products_services"]:
            score += 0.15
        if data["business_description"]:
            score += 0.1
        if data["target_audience"]:
            score += 0.1
        if data["business_goal"]:
            score += 0.1
        if data["website"]:
            score += 0.05
        if data["instagram"] or data["facebook"]:
            score += 0.05
        if data["pain_points"]:
            score += 0.05
        if data["competitors"]:
            score += 0.05
        if data["budget"]:
            score += 0.05
        return min(score, 1.0)

    def _detect_marketing_maturity(self, data: dict) -> str:
        score = 0
        if data["website"]:
            score += 1
        if data["instagram"]:
            score += 1
        if data["facebook"]:
            score += 1
        if data["current_marketing_channels"]:
            channels = data["current_marketing_channels"]
            if "google" in channels or "ads" in channels or "facebook" in channels:
                score += 1
            if "email" in channels:
                score += 1
            if "seo" in channels or "content" in channels:
                score += 1
        if data["budget"]:
            score += 1
        if data["competitors"]:
            score += 1

        if score <= 1:
            return "beginner"
        elif score <= 3:
            return "emerging"
        elif score <= 5:
            return "growing"
        return "established"