# Architecture Overview

## System Context

Adora is an AI-powered Growth Operating System for small businesses. The system ingests business descriptions through an onboarding flow, processes them through a pipeline of intelligence engines, and produces executable marketing plans.

## Dependency Graph

```
                    +---------------------+
                    |   MarketingKnowledge |
                    |  (core/marketing_   |
                    |   knowledge.py)      |
                    +----------+----------+
                               |
            +------------------+------------------+
            |                                     |
 +----------+----------+            +-------------+----------+
 |  KnowledgeRegistry  |            |  DecisionEngine        |
 |  (core/knowledge_   |            |  (core/decision_       |
 |   registry.py)       |            |   engine.py)           |
 +----------+----------+            +-------------+----------+
            |                                     |
            v                                     v
 +----------+----------+            +-------------+----------+
 | BusinessIntelligence|            | GrowthBlueprintEngine  |
 | Engine              |            | (coordinator)          |
 | (8-stage pipeline)  |            |  +-- PlatformSelector  |
 +----------+----------+            |  +-- BudgetAllocator   |
            |                       |  +-- ActionGenerator   |
            v                       |  +-- MilestoneBuilder  |
 +----------+----------+            |  +-- RiskAnalyzer      |
 | OnboardingResponse   |           |  +-- ProjectionEngine  |
 | (typed Pydantic)     |           +-------------+----------+
 +----------------------+                         |
                                                  v
                                     +-------------+----------+
                                     | GrowthBlueprintOutput  |
                                     | (typed Pydantic)       |
                                     +------------------------+
```

## Data Flow

### Phase 1 Pipeline (Current)
```
OnboardingRequest (Pydantic)
        |
        v
BusinessIntelligenceEngine.process()
  Stage 1: Validate Input
  Stage 2: Normalize Data
  Stage 3: Detect Industry (uses KnowledgeRegistry)
  Stage 4: Generate Business DNA
  Stage 5: Assess Maturity
  Stage 6: Build Customer Persona
  Stage 7: Generate Business Profile
  Stage 8: Calculate Confidence
        |
        v
OnboardingResponse (Pydantic)
        |
        v
GrowthBlueprintEngine.generate()
  Step 1: Validate (BlueprintValidator)
  Step 2: Select Platforms (PlatformSelector via DecisionEngine)
  Step 3: Allocate Budget (BudgetAllocator via DecisionEngine)
  Step 4: Generate Actions (ActionGenerator)
  Step 5: Build Milestones (MilestoneBuilder)
  Step 6: Analyze Risks (RiskAnalyzer via MarketingKnowledge)
  Step 7: Project Outcomes (ProjectionEngine)
        |
        v
GrowthBlueprintOutput (Pydantic)
```

## Type Contracts

All public interfaces use strongly typed models:

| Layer | Input Type | Output Type |
|-------|-----------|-------------|
| API (onboarding) | OnboardingRequest (Pydantic) | OnboardingResponse (Pydantic) |
| BI Engine | OnboardingRequest | OnboardingResponse |
| Blueprint Engine | OnboardingResponse | GrowthBlueprintOutput |
| Decision Engine | DecisionContext + options + criteria | DecisionResult |
| Platform Selector | OnboardingResponse | List[PlatformRecommendation] |
| Budget Allocator | Profile + DNA + Maturity + Platforms | BudgetAllocation |

## Key Design Decisions

1. Decision Engine is stateless - all context passed in each call
2. MarketingKnowledge is a singleton - loaded once, cached forever
3. Engines are composable - they accept their dependencies via constructor injection
4. No engine depends on API code (routes, schemas)
5. No engine reads YAML directly - all knowledge access goes through KnowledgeRegistry or MarketingKnowledge
6. DecisionContext is the standard input for all future engine decisions
