"""
Knowledge Registry — Central knowledge loading and caching system.

All engines load their knowledge through this registry.
Knowledge comes from the knowledge/ directory (YAML datasets, Markdown files).
This enforces the architectural principle: knowledge lives in files, not code.
"""

import yaml
from pathlib import Path
from typing import Any, Dict, List
from functools import lru_cache


class KnowledgeRegistry:
    """
    Central registry for loading and caching knowledge.

    Usage:
        registry = KnowledgeRegistry()
        dna_knowledge = registry.get_business_dna()
        playbook = registry.get_playbook("fashion")
        rules = registry.get_rules("meta")
    """

    _instance = None
    _knowledge_base_path: Path

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._knowledge_base_path = Path(__file__).parent.parent.parent / "knowledge"
            cls._instance._cache: Dict[str, Any] = {}
        return cls._instance

    # ── Business DNA Knowledge ──────────────────────────────────────

    @lru_cache(maxsize=1)
    def get_business_dna(self) -> Dict[str, Any]:
        """Load the business DNA knowledge dataset."""
        return self._load_yaml("datasets/business-dna.yaml").get("industries", {})

    def get_industry_profile(self, industry: str) -> Dict[str, Any]:
        """Get the profile for a specific industry."""
        dna = self.get_business_dna()
        return dna.get(industry, {})

    def get_sub_industries(self, industry: str) -> Dict[str, Any]:
        """Get sub-industry definitions for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("sub_industries", {})

    def get_communication_style(self, industry: str) -> str:
        """Get communication style for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("communication_style", "professional and clear")

    def get_brand_voice(self, industry: str) -> str:
        """Get brand voice for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("brand_voice", "professional")

    def get_audience_type(self, industry: str) -> str:
        """Get audience type for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("audience_type", "B2C")

    def get_audience_intent(self, industry: str) -> str:
        """Get audience intent for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("audience_intent", "consideration")

    def get_age_range(self, industry: str) -> str:
        """Get age range for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("age_range", "18-55")

    def get_industry_strengths(self, industry: str) -> List[str]:
        """Get strengths for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("strengths", [])

    def get_industry_weaknesses(self, industry: str) -> List[str]:
        """Get weaknesses for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("weaknesses", [])

    def get_buying_motivation(self, industry: str) -> str:
        """Get buying motivation for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("buying_motivation", "Meeting a specific need")

    def get_buying_behaviour(self, industry: str) -> str:
        """Get buying behaviour for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("buying_behaviour", "Considered purchase with research")

    def get_preferred_platforms(self, industry: str) -> List[str]:
        """Get preferred platforms for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("preferred_platforms", ["facebook", "instagram"])

    def get_industry_pain_points(self, industry: str) -> List[str]:
        """Get default pain points for an industry."""
        profile = self.get_industry_profile(industry)
        return profile.get("pain_points", ["Solving a specific need"])

    # ── Playbook Knowledge ──────────────────────────────────────────

    @lru_cache(maxsize=8)
    def get_playbook(self, industry: str) -> str:
        """Load a playbook markdown file for an industry."""
        path = self._knowledge_base_path / "playbooks" / f"{industry}.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    # ── Rules Knowledge ─────────────────────────────────────────────

    @lru_cache(maxsize=10)
    def get_rules(self, category: str) -> Dict[str, Any]:
        """Load rules from a YAML rules file."""
        return self._load_yaml(f"rules/{category}.yaml")

    # ── Marketing Knowledge ─────────────────────────────────────────

    @lru_cache(maxsize=10)
    def get_marketing_knowledge(self, topic: str) -> str:
        """Load a marketing knowledge markdown file."""
        path = self._knowledge_base_path / "marketing" / f"{topic}.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    # ── Business Knowledge ──────────────────────────────────────────

    @lru_cache(maxsize=10)
    def get_business_knowledge(self, topic: str) -> str:
        """Load a business knowledge markdown file."""
        path = self._knowledge_base_path / "business" / f"{topic}.md"
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    # ── Internal ────────────────────────────────────────────────────

    def _load_yaml(self, relative_path: str) -> Dict[str, Any]:
        """Load a YAML file relative to the knowledge base path."""
        path = self._knowledge_base_path / relative_path
        if not path.exists():
            return {}
        try:
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        except Exception:
            return {}

    def get_knowledge_source(self, category: str, identifier: str) -> str:
        """Get the knowledge source path for a decision trace."""
        return f"knowledge/{category}/{identifier}"