"""
Campaign Intelligence Engine — Analyzes live campaign data and generates
structured AI recommendations using the Decision Engine.

Consumes synchronized DailyMetric, Campaign, and HealthScore data.
Produces recommendations with reasoning, confidence, and expected impact.
"""

from .engine import CampaignIntelligenceEngine

__all__ = ["CampaignIntelligenceEngine"]
