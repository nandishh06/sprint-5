"""
Growth Blueprint Engine

Orchestrates specialized decision modules to generate structured growth plans.
Consumes Business Intelligence output and produces actionable growth blueprints.

Modules:
  - engine.py: Coordinator only — orchestrates the pipeline
  - validator.py: Validates BI input consistency
  - platform_selector.py: Multi-dimensional platform evaluation
  - budget_allocator.py: Knowledge-driven budget allocation
  - action_generator.py: Generates phased action items
  - milestone_builder.py: Creates measurable milestones
  - risk_analyzer.py: Detects business and marketing risks
  - projection_engine.py: Projects expected outcomes
"""

from .engine import GrowthBlueprintEngine

__all__ = ["GrowthBlueprintEngine"]
