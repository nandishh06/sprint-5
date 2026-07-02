"""
Unit tests for the Decision Engine — central reasoning layer.

Tests that the Decision Engine correctly handles:
  - Multi-factor scoring with weights
  - Composite score calculation
  - Confidence calculation
  - Recommendation ranking
  - Explanation generation
  - Error handling in scorers
  - Weight overrides
"""

import pytest

from ..core.decision_engine import (
    DecisionEngine,
    CriterionDef,
    OptionEval,
    DecisionResult,
)


@pytest.fixture
def engine():
    return DecisionEngine()


@pytest.fixture
def simple_criteria():
    """Simple criteria with mock scorer functions."""
    def high_scorer(option, context):
        return 0.9, "Always scores high", 0.8

    def medium_scorer(option, context):
        return 0.5, "Always scores medium", 0.6

    def low_scorer(option, context):
        return 0.1, "Always scores low", 0.9

    return [
        CriterionDef(name="criterion_a", description="Scores high", weight=0.5, scorer=high_scorer),
        CriterionDef(name="criterion_b", description="Scores medium", weight=0.3, scorer=medium_scorer),
        CriterionDef(name="criterion_c", description="Scores low", weight=0.2, scorer=low_scorer),
    ]


@pytest.fixture
def sample_options():
    return [
        {"name": "option_a", "id": "opt_1", "value": 100},
        {"name": "option_b", "id": "opt_2", "value": 200},
    ]


# ── Core Functionality ──────────────────────────────────────────────────────

class TestDecisionEngineCore:
    """Tests for core Decision Engine functionality."""

    def test_evaluate_returns_result(self, engine, simple_criteria, sample_options):
        """Evaluate should return a DecisionResult."""
        result = engine.evaluate(
            decision_type="test",
            options=sample_options[:1],
            criteria=simple_criteria,
        )
        assert isinstance(result, DecisionResult)
        assert result.decision_type == "test"

    def test_evaluate_scores_all_options(self, engine, simple_criteria, sample_options):
        """All options should be evaluated."""
        result = engine.evaluate(
            decision_type="test",
            options=sample_options,
            criteria=simple_criteria,
        )
        assert len(result.evaluations) == 2

    def test_composite_score_calculation(self, engine, simple_criteria, sample_options):
        """Composite score should be weighted average."""
        result = engine.evaluate(
            decision_type="test",
            options=sample_options[:1],
            criteria=simple_criteria,
        )
        ev = result.evaluations[0]

        # (0.9*0.5 + 0.5*0.3 + 0.1*0.2) / (0.5+0.3+0.2)
        # = (0.45 + 0.15 + 0.02) / 1.0 = 0.62
        assert ev.composite_score == pytest.approx(0.62, abs=0.001)

    def test_ranking_by_score(self, engine, sample_options):
        """Higher-scored options should rank first."""
        # High option should rank first if it scores higher
        criteria_high = [
            CriterionDef(name="test", description="Test", weight=1.0,
                         scorer=lambda o, c: (0.9 if o["name"] == "high" else 0.3, "Score", 0.9)),
        ]

        result = engine.evaluate(
            decision_type="test",
            options=[{"name": "low"}, {"name": "high"}],
            criteria=criteria_high,
        )

        assert result.ranked_options[0].option_name == "high"
        assert result.ranked_options[1].option_name == "low"

    def test_top_option_is_highest_ranked(self, engine, sample_options):
        """Top option should be the highest-ranked."""
        def make_scorer(score):
            return lambda o, c: (score, "Score", 0.9)

        criteria = [
            CriterionDef(name="test", description="Test", weight=1.0,
                         scorer=lambda o, c: (0.9 if o["name"] == "option_b" else 0.3, "Score", 0.9)),
        ]

        result = engine.evaluate(
            decision_type="test",
            options=sample_options,
            criteria=criteria,
        )

        assert result.top_option is not None
        assert result.top_option.option_name == "option_b"


# ── Confidence Calculation ──────────────────────────────────────────────────

class TestDecisionEngineConfidence:
    """Tests for confidence calculation."""

    def test_high_confidence_with_good_data(self, engine):
        """Should have high confidence when scorers are confident."""
        criteria = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.9, "Good", 0.9),
                         knowledge_source="knowledge/test.md"),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        assert result.evaluations[0].overall_confidence > 0.7

    def test_low_confidence_with_poor_data(self, engine):
        """Should have low confidence when scorers are unsure."""
        criteria = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.5, "Unsure", 0.2)),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        assert result.evaluations[0].overall_confidence < 0.5

    def test_confidence_penalty_for_missing_knowledge(self, engine):
        """Confidence should drop when knowledge sources are missing."""
        criteria_with = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.9, "Good", 0.9),
                         knowledge_source="knowledge/test.md"),
        ]
        criteria_without = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.9, "Good", 0.9),
                         knowledge_source=None),
        ]

        result_with = engine.evaluate("test", [{"name": "x"}], criteria_with)
        result_without = engine.evaluate("test", [{"name": "x"}], criteria_without)

        assert result_with.evaluations[0].overall_confidence > result_without.evaluations[0].overall_confidence


# ── Factor Scores ───────────────────────────────────────────────────────────

class TestDecisionEngineFactors:
    """Tests for factor-level scoring."""

    def test_factor_scores_have_rationale(self, engine):
        """Each factor should include rationale."""
        criteria = [
            CriterionDef(name="quality", description="Quality check", weight=1.0,
                         scorer=lambda o, c: (0.8, "High quality product", 0.8)),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        fs = result.evaluations[0].factor_scores[0]
        assert fs.rationale == "High quality product"
        assert fs.raw_score == 0.8
        assert fs.weight == 1.0

    def test_weighted_score_is_raw_times_weight(self, engine):
        """Weighted score should be raw_score * weight."""
        criteria = [
            CriterionDef(name="a", description="a", weight=0.5,
                         scorer=lambda o, c: (0.8, "Good", 0.8)),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        fs = result.evaluations[0].factor_scores[0]
        assert fs.weighted_score == 0.4  # 0.8 * 0.5

    def test_scorer_error_handling(self, engine):
        """Should handle scorer errors gracefully."""
        def broken_scorer(option, context):
            raise ValueError("Scorer failed")

        criteria = [
            CriterionDef(name="broken", description="Broken scorer", weight=1.0,
                         scorer=broken_scorer),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        fs = result.evaluations[0].factor_scores[0]
        assert fs.raw_score == 0.5  # Neutral score
        assert fs.confidence == 0.1  # Very low confidence


# ── Summary Generation ──────────────────────────────────────────────────────

class TestDecisionEngineSummaries:
    """Tests for explanation/summary generation."""

    def test_strong_recommendation_summary(self, engine):
        """High scores should produce strong recommendation text."""
        criteria = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.95, "Excellent", 0.9)),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        summary = result.evaluations[0].summary
        assert "Strong recommendation" in summary

    def test_weak_recommendation_summary(self, engine):
        """Low scores should produce weak recommendation text."""
        criteria = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.2, "Poor", 0.9)),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        summary = result.evaluations[0].summary
        assert "Not recommended" in summary

    def test_summary_includes_high_scoring_factors(self, engine):
        """Summary should mention top-performing criteria."""
        criteria = [
            CriterionDef(name="strength", description="strength", weight=0.6,
                         scorer=lambda o, c: (0.9, "Very strong", 0.9)),
            CriterionDef(name="weakness", description="weakness", weight=0.4,
                         scorer=lambda o, c: (0.3, "Very weak", 0.9)),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        summary = result.evaluations[0].summary
        assert "Very strong" in summary
        assert "Very weak" in summary


# ── Weight Overrides ────────────────────────────────────────────────────────

class TestDecisionEngineWeights:
    """Tests for weight override functionality."""

    def test_weight_overrides_affect_scores(self, engine):
        """Custom weights should change composite scores."""
        def high_fn(o, c): return (1.0, "High", 0.9)
        def low_fn(o, c): return (0.0, "Low", 0.9)

        criteria = [
            CriterionDef(name="high", description="h", weight=0.5, scorer=high_fn),
            CriterionDef(name="low", description="l", weight=0.5, scorer=low_fn),
        ]

        # Default weights: 50/50 → composite = 0.5
        result_default = engine.evaluate("test", [{"name": "x"}], criteria)
        default_score = result_default.evaluations[0].composite_score

        # Custom weights: 90/10 → composite = 0.9
        result_custom = engine.evaluate(
            "test", [{"name": "x"}], criteria,
            weights={"high": 0.9, "low": 0.1},
        )
        custom_score = result_custom.evaluations[0].composite_score

        assert abs(custom_score - 0.9) < 0.01
        assert custom_score > default_score


# ── Single Option Scoring ───────────────────────────────────────────────────

class TestDecisionEngineSingle:
    """Tests for single option scoring."""

    def test_score_single_returns_evaluation(self, engine):
        """score_single should return an OptionEval."""
        criteria = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.8, "Good", 0.7)),
        ]
        ev = engine.score_single({"name": "test"}, criteria)
        assert isinstance(ev, OptionEval)
        assert ev.option_name == "test"
        assert ev.composite_score == 0.8


# ── Decision Log ────────────────────────────────────────────────────────────

class TestDecisionEngineLog:
    """Tests for decision logging."""

    def test_decision_log_created(self, engine):
        """Evaluate should produce a decision log."""
        criteria = [
            CriterionDef(name="a", description="a", weight=1.0,
                         scorer=lambda o, c: (0.8, "Good", 0.8)),
        ]
        result = engine.evaluate("test_type", [{"name": "x"}], criteria)
        assert len(result.decision_log) == 1
        assert result.decision_log[0].decision_type == "test_type"

    def test_decision_log_has_factor_details(self, engine):
        """Decision log entries should include factor-level details."""
        criteria = [
            CriterionDef(name="quality", description="Quality check", weight=1.0,
                         scorer=lambda o, c: (0.8, "High quality", 0.7)),
        ]
        result = engine.evaluate("test", [{"name": "x"}], criteria)
        entry = result.decision_log[0]
        assert len(entry.factor_details) == 1
        assert entry.factor_details[0]["criterion"] == "quality"
        assert entry.factor_details[0]["score"] == 0.8
        assert entry.factor_details[0]["rationale"] == "High quality"


# ── Priority Calculation ───────────────────────────────────────────────────

class TestDecisionEnginePriority:
    """Tests for priority computation."""

    def test_high_score_high_confidence_gets_high_priority(self, engine):
        """High score + high confidence should get priority 1."""
        priority = engine.compute_priority(0.95, 0.9)
        assert priority == 1

    def test_low_score_gets_low_priority(self, engine):
        """Low score should get lower priority."""
        priority = engine.compute_priority(0.3, 0.5)
        assert priority == 3

    def test_priority_respects_max(self, engine):
        """Priority should not exceed max_priority."""
        priority = engine.compute_priority(0.1, 0.1, base_priority=3, max_priority=5)
        assert priority <= 5
