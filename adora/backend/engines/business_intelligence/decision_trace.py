"""
Decision Trace — Records every decision made by the Business Intelligence Engine.

Each decision includes:
- The decision made
- The reason for the decision
- Confidence level
- Knowledge source (file path in knowledge/)

This trace is returned internally for debugging, auditing, and future learning.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class DecisionTrace:
    """A single decision with explanation."""
    decision: str
    reason: str
    confidence: float
    knowledge_source: str
    details: Optional[Dict[str, Any]] = None


@dataclass
class DecisionLog:
    """Collection of decision traces from a pipeline run."""
    decisions: List[DecisionTrace] = field(default_factory=list)

    def add(
        self,
        decision: str,
        reason: str,
        confidence: float,
        knowledge_source: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.decisions.append(DecisionTrace(
            decision=decision,
            reason=reason,
            confidence=confidence,
            knowledge_source=knowledge_source,
            details=details,
        ))

    def get_by_category(self, category: str) -> List[DecisionTrace]:
        """Filter decisions by category prefix."""
        return [d for d in self.decisions if d.decision.startswith(category)]

    def to_dict(self) -> List[Dict[str, Any]]:
        return [
            {
                "decision": d.decision,
                "reason": d.reason,
                "confidence": d.confidence,
                "knowledge_source": d.knowledge_source,
                "details": d.details,
            }
            for d in self.decisions
        ]