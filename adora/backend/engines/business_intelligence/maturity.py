"""
Stage 5: Business Maturity Assessment

Classifies business maturity using deterministic rules.
Knowledge loaded from knowledge/datasets/business-dna.yaml via KnowledgeRegistry.
"""

from ...core.knowledge_registry import KnowledgeRegistry
from ...schemas.onboarding import BusinessMaturityOutput


class MaturityAssessor:
    """Assesses business maturity level."""

    def __init__(self):
        self._registry = KnowledgeRegistry()

    def assess(self, data: dict) -> BusinessMaturityOutput:
        """Assess business maturity from normalized data."""
        score = self._calculate_score(data)
        level, label = self._classify(score)
        indicators = self._generate_indicators(data, level)

        return BusinessMaturityOutput(
            level=level,
            label=label,
            score=min(score, 100),
            indicators=indicators,
        )

    def _calculate_score(self, data: dict) -> int:
        score = 0

        # Budget indicators
        if data["budget"]:
            budget = data["budget"]
            if any(w in budget for w in ["500", "1000", "thousand", "k"]):
                score += 10
            if any(w in budget for w in ["5000", "10000", "10k", "5k"]):
                score += 20
            if any(w in budget for w in ["20000", "50000", "50k", "20k"]):
                score += 30

        # Online presence
        if data["website"]:
            score += 15
        if data["instagram"]:
            score += 10
        if data["facebook"]:
            score += 10

        # Marketing sophistication
        if data["current_marketing_channels"]:
            channels = data["current_marketing_channels"]
            channel_count = len([c for c in channels.split(",") if c.strip()])
            score += min(channel_count * 5, 20)

        # Business clarity
        if data["business_goal"]:
            score += 10
        if data["target_audience"]:
            score += 10
        if data["competitors"]:
            score += 5

        return score

    def _classify(self, score: int):
        if score < 20:
            return "beginner", "Beginner"
        elif score < 40:
            return "growing", "Growing"
        elif score < 65:
            return "scaling", "Scaling"
        return "established", "Established"

    def _generate_indicators(self, data: dict, level: str) -> list:
        indicators = []
        if not data["website"]:
            indicators.append("No website — establish online presence")
        if not data["instagram"] and not data["facebook"]:
            indicators.append("No social media — build brand awareness channels")
        if not data["current_marketing_channels"]:
            indicators.append("No active marketing channels — start with one platform")
        if data["budget"] and any(w in data["budget"] for w in ["low", "small", "500", "1000"]):
            indicators.append("Limited budget — focus on high-ROI channels")

        level_indicators = {
            "beginner": "Focus on foundational marketing setup",
            "growing": "Expand to multiple channels",
            "scaling": "Optimize and scale proven channels",
            "established": "Diversify and innovate marketing strategy",
        }
        if level in level_indicators:
            indicators.append(level_indicators[level])

        return indicators