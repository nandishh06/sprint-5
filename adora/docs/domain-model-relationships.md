# Domain Model Relationship Diagram — Phase 1 (Post-Verification)

## Entity-Relationship Overview

```
ORGANIZATION ──── owns ────> BUSINESS ────> CAMPAIGN
      │                       │                 │
      │                       │                 ├── CampaignObjective
      ├── User (via OrgMember)│                 ├── CreativeSet
      ├── OrganizationMember  │                 │   └── CreativeAsset
      └── Subscription        │                 ├── TrackingConfiguration
                              │                 ├── HealthScore
                              ├── BusinessProfile (1:1) └── Recommendation
                              ├── BusinessDNA (1:1)  └── DailyMetric
                              ├── BusinessGoal
                              ├── BusinessLocation
                              ├── Product
                              ├── Offer
                              ├── TargetAudience
                              ├── GrowthBlueprint
                              │   ├── BlueprintAction
                              │   └── BlueprintMilestone
                              └── PlatformConnection
                                    ├── MetaConnection (1:1)
                                    └── GoogleConnection (1:1)
```

## Detailed Table Relationships (25 Tables)

### 1. Organization Domain (4 tables)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `organizations` | — | Root | owns → businesses, members, subscriptions |
| `users` | — | Root | M:N → organizations via organization_members |
| `organization_members` | organizations, users | Junction | N:1 → organizations, N:1 → users |
| `subscriptions` | organizations | Child | N:1 → organizations |

### 2. Business Domain (8 tables)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `businesses` | organizations | Child | N:1 → organizations; owns → profile, dna, goals, locations, products, offers, audiences, blueprints, campaigns, connections |
| `business_profiles` | businesses | Child | **1:1** → businesses (unique constraint) |
| `business_dna` | businesses | Child | **1:1** → businesses (unique constraint) |
| `business_goals` | businesses | Child | N:1 → businesses |
| `business_locations` | businesses | Child | N:1 → businesses |
| `products` | businesses | Child | N:1 → businesses |
| `offers` | businesses | Child | N:1 → businesses |
| `target_audiences` | businesses | Child | N:1 → businesses |

### 3. Blueprint Domain (3 tables)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `growth_blueprints` | businesses | Child | N:1 → businesses; owns → actions, milestones; referenced by → campaigns |
| `blueprint_actions` | growth_blueprints | Child | N:1 → blueprints |
| `blueprint_milestones` | growth_blueprints | Child | N:1 → blueprints |

### 4. Campaign Domain (2 tables)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `campaigns` | businesses, growth_blueprints | Child | N:1 → businesses; N:1 → blueprints (optional); owns → objectives, creative_sets, tracking_configs, health_scores, recommendations, daily_metrics |
| `campaign_objectives` | campaigns | Child | N:1 → campaigns |

### 5. Platform Domain (3 tables)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `platform_connections` | businesses | Child | N:1 → businesses; **1:1** → meta_config; **1:1** → google_config |
| `meta_connections` | platform_connections | Child | **1:1** → platform_connections |
| `google_connections` | platform_connections | Child | **1:1** → platform_connections |

### 6. Creative Domain (2 tables)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `creative_sets` | campaigns | Child | N:1 → campaigns; owns → assets |
| `creative_assets` | creative_sets | Child | N:1 → creative_sets |

### 7. Tracking Domain (1 table)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `tracking_configurations` | campaigns | Child | N:1 → campaigns |

### 8. Health Domain (2 tables)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `health_scores` | campaigns | Child | N:1 → campaigns |
| `recommendations` | campaigns | Child | **N:1 → campaigns** (not tied to audits) |

### 9. Metrics Domain (1 table)

| Table | Parent | Type | Key Relationships |
|-------|--------|------|-------------------|
| `daily_metrics` | campaigns | Child | N:1 → campaigns |

---

## Entity Count Summary

**Total Tables: 25** (reduced from 43)

| Module | Tables | Purpose | Status |
|--------|--------|---------|--------|
| Organization | 4 | Multi-tenant user management | Phase 1 |
| Business | 8 | Core business intelligence entities | Phase 1 |
| Blueprint | 3 | Strategic growth planning | Phase 1 |
| Campaign | 2 | Campaign execution management | Phase 1 |
| Platform | 3 | Advertising platform connections | Phase 1 |
| Creative | 2 | Creative asset management | Phase 1 |
| Tracking | 1 | Conversion tracking configuration | Phase 1 |
| Health | 2 | Health scoring and recommendations | Phase 1 |
| Metrics | 1 | Performance data | Phase 1 |

---

## Deferred Models (Phase 2+)

| Module | Tables | Target Phase |
|--------|--------|-------------|
| Workspace | Workspace | Phase 2 |
| Budget | BudgetPlan, BudgetAllocation, BudgetRule | Phase 2 |
| Audit | Audit, AuditCheckResult | Phase 2 |
| Tracking | ConversionEvent, TrackingCheck | Phase 2 |
| Creative | Creative (standalone) | Phase 2 |
| Industry | Industry, Playbook | Phase 2 |
| Knowledge | KnowledgeReference, Rule | Phase 2 |
| Metrics | Metric (table), Benchmark, CampaignMetric | Phase 2 |
| Memory | DecisionLog, OptimizationEvent, LearningEntry | Phase 3 |