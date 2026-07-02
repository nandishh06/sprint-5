"""
Business Intelligence Engine

Responsibility: Transform raw onboarding data into structured Business Intelligence.

This engine is deterministic and rule-based. It does not use LLMs.
It performs 8 stages:
1. Validate Input
2. Normalize Data
3. Detect Industry
4. Generate Business DNA
5. Assess Business Maturity
6. Build Customer Persona
7. Generate Business Profile
8. Persist Results
"""

from .engine import BusinessIntelligenceEngine

__all__ = ["BusinessIntelligenceEngine"]