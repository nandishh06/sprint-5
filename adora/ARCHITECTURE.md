# Adora Architecture

## System Overview

Adora is an **AI Growth Operating System** for small businesses. It transforms raw business descriptions into structured marketing intelligence, growth blueprints, and executable campaigns.

## Layer Architecture

```
Reference Knowledge  (references/ - external research, read-only)
        |
        v
Adora Knowledge      (knowledge/ - proprietary, rewritten for Adora)
        |
        v
Decision Engine      (core/decision_engine.py - central reasoning framework)
        |
        v
Engines              (backend/engines/ - domain-specific intelligence modules)
        |
        v
Service Layer        (backend/services/ - orchestrates engines + persistence)
        |
        v
API Layer            (backend/api/ - FastAPI endpoints)
        |
        v
Frontend             (frontend/ - future)
```

## Intelligence Flow

```
Business owner describes their business
        |
        v
Business Intelligence Engine  - analyzes business data, produces Business DNA
        |
        v
Marketing Knowledge           - provides benchmarks, platform profiles, budget rules
        |
        v
Decision Engine               - multi-factor scoring, weighted ranking, confidence
        |
        v
Growth Blueprint Engine       - generates phased growth plan with platforms, budget, risks
        |
        v
Platform Intelligence         - platform-specific campaign setup (future)
        |
        v
Execution                     - campaign launch (future)
```

## Core Components

### Knowledge Layer (knowledge/)
- datasets/ - YAML files with structured marketing data
- marketing/ - Marketing knowledge (bidding, budget allocation, copy frameworks)
- platforms/ - Platform specifications and compliance rules
- playbooks/ - Industry-specific marketing playbooks
- rules/ - Platform rules (Meta, Google compliance)
- business/ - Business maturity model, diagnostics
- creative/ - Creative rules, voice-to-style mappings
- algorithms/ - Algorithm documentation per engine
- memory/ - Campaign memory and decision logs (Phase 3)

### Core Libraries (core/)
| Module | Purpose |
|--------|---------|
| decision_engine.py | Generic multi-factor scoring, ranking, confidence, explanation |
| types.py | Shared types: DecisionContext, Recommendation, Score, RiskAssessment |
| marketing_knowledge.py | Marketing data: platform profiles, benchmarks, budget rules, strategies |
| knowledge_registry.py | File-based knowledge loading and caching |

### Engines (engines/)
| Engine | Status | Purpose |
|--------|--------|---------|
| business_intelligence/ | Complete | 8-stage pipeline: validate, normalize, detect industry, DNA, maturity, persona, profile, confidence |
| growth_blueprint/ | Complete | Generates 12-week growth plans with platforms, budget, milestones, risks, actions |
| creative_intelligence/ | Stub | Creative strategy and copy generation |
| platform_intelligence/ | Stub | Platform-specific logic (Meta, Google) |
| marketing_knowledge/ | Stub | Marketing knowledge retrieval |
| rule_engine/ | Stub | Rule-based recommendations |
| execution/ | Stub | Campaign execution orchestration |
| diagnostics/ | Stub | Ad account diagnostics |
| growth_health/ | Stub | Account health scoring |
| tracking/ | Stub | Conversion tracking analytics |

### Decision Engine Interface
Every engine follows this lifecycle:
```
Input -> Validate -> Read Knowledge -> Apply Decision Logic -> Generate Output -> Return Result
```

All engines consume strongly typed DecisionContext objects and produce typed outputs.

## Domain Model (26 tables)

| Module | Tables | Purpose |
|--------|--------|---------|
| Organization | 4 | Multi-tenant user management |
| Business | 8 | Core business intelligence entities |
| Blueprint | 3 | Strategic growth planning |
| Campaign | 2 | Campaign execution management |
| Platform | 3 | Advertising platform connections |
| Creative | 2 | Creative asset management |
| Tracking | 1 | Conversion tracking configuration |
| Health | 2 | Health scoring and recommendations |
| Metrics | 1 | Performance data |

## Key Principles

1. Knowledge-driven: Marketing decisions come from knowledge/ files, not hardcoded Python
2. Business-first: Every workflow begins with understanding the business
3. Layered dependencies: Knowledge -> Decision Engine -> Engines -> Services -> API
4. Single responsibility: Each engine does one thing
5. Strong typing: Public interfaces use typed models, not dicts
6. Composable: Engines are independent modules testable in isolation
