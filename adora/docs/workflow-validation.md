# Phase 1 Workflow Validation — Sprint 1.6

## Executive Summary

All 5 Phase 1 business workflows have been validated against the current schema. **No schema changes are required.** The domain model fully supports the complete MVP workflow from onboarding to campaign recommendations.

**Schema Status: ✅ VALIDATED**

---

## Workflow 1: Onboarding → Business DNA → Growth Blueprint

### Scenario
A new business completes onboarding and receives its first Business DNA and Growth Blueprint.

### Data Flow

```
1. Organization created
   └─> organizations table

2. User account created
   └─> users table

3. OrganizationMember links user to org
   └─> organization_members table

4. Business created
   └─> businesses table (organization_id FK)

5. BusinessProfile populated during onboarding
   └─> business_profiles table (business_id FK, 1:1)

6. Business Intelligence engine analyzes business
   └─> Reads: business, business_profile, products, offers, target_audiences
   └─> Produces: BusinessDNA

7. BusinessDNA created
   └─> business_dna table (business_id FK, 1:1)
   └─> Stores: voice_profile (JSON), full_dna (JSON)

8. BusinessGoal(s) defined
   └─> business_goals table (business_id FK)

9. Growth Blueprint engine generates blueprint
   └─> Reads: business, business_dna, business_goals, industry
   └─> Produces: GrowthBlueprint

10. GrowthBlueprint created
    └─> growth_blueprints table (business_id FK)
    └─> Stores: strategy (JSON), platform_recommendations (JSON),
        budget_recommendation (JSON), expected_outcomes (JSON)

11. BlueprintAction(s) created
    └─> blueprint_actions table (blueprint_id FK)

12. BlueprintMilestone(s) created
    └─> blueprint_milestones table (blueprint_id FK)
```

### Tables Used (10)
- organizations
- users
- organization_members
- businesses
- business_profiles
- business_dna
- business_goals
- growth_blueprints
- blueprint_actions
- blueprint_milestones

### Schema Validation: ✅ PASS
- Business → BusinessProfile (1:1) ✅
- Business → BusinessDNA (1:1) ✅
- Business → BusinessGoal (1:N) ✅
- Business → GrowthBlueprint (1:N) ✅
- GrowthBlueprint → BlueprintAction (1:N) ✅
- GrowthBlueprint → BlueprintMilestone (1:N) ✅

### No Schema Changes Required

---

## Workflow 2: Update Products → Regenerate Blueprint

### Scenario
The same business updates its products and regenerates a new Growth Blueprint.

### Data Flow

```
1. Business updates products
   └─> products table (UPDATE or INSERT new products)

2. Business may update goals
   └─> business_goals table (UPDATE existing or INSERT new)

3. Business Intelligence engine re-analyzes
   └─> Reads: updated products, goals, existing DNA
   └─> May update: business_dna (if brand understanding changed)

4. Growth Blueprint engine generates NEW blueprint
   └─> Creates: New GrowthBlueprint (version="2.0")
   └─> Old blueprint: status=DRAFT or ARCHIVED
    └─> New blueprint: status=ACTIVE

5. New BlueprintAction(s) created
   └─> blueprint_actions table (linked to new blueprint)

6. New BlueprintMilestone(s) created
   └─> blueprint_milestones table (linked to new blueprint)

7. Previous blueprint remains queryable
   └─> growth_blueprints table (business.blueprints relationship)
```

### Tables Used (6)
- products (UPDATE)
- business_goals (UPDATE/INSERT)
- business_dna (UPDATE, optional)
- growth_blueprints (INSERT new version)
- blueprint_actions (INSERT)
- blueprint_milestones (INSERT)

### Schema Validation: ✅ PASS
- Multiple blueprints per business supported (1:N) ✅
- Blueprint versioning supported via `version` field ✅
- Previous blueprints remain accessible via `business.blueprints` ✅
- No cascade delete (blueprints don't cascade to business) ✅

### No Schema Changes Required

---

## Workflow 3: Connect Meta → Launch Multiple Campaigns

### Scenario
The business connects Meta and launches multiple campaigns from the same blueprint.

### Data Flow

```
1. Business initiates Meta connection
   └─> PlatformConnection created (platform="meta")
   └─> platform_connections table (business_id FK)

2. OAuth flow completes
   └─> PlatformConnection updated with tokens
   └─> MetaConnection created (1:1 with PlatformConnection)
   └─> meta_connections table (platform_connection_id FK)

3. Business selects blueprint to execute
   └─> Reads: growth_blueprints (strategy, platform_recommendations)

4. Campaign 1 created from blueprint
   └─> campaigns table (business_id FK, blueprint_id FK)
   └─> platform="meta"
   └─> objective from blueprint

5. Campaign 1 objectives set
   └─> campaign_objectives table (campaign_id FK)

6. Campaign 1 creative sets created
   └─> creative_sets table (campaign_id FK)
   └─> creative_assets table (creative_set_id FK)

7. Campaign 1 tracking configured
   └─> tracking_configurations table (campaign_id FK)
   └─> Stores: pixel_id, CAPI config in JSON

8. Campaign 1 launched
   └─> campaigns.status = "active"
   └─> platform_campaign_id populated

9. Campaign 2 created from SAME blueprint
   └─> campaigns table (same blueprint_id FK)
   └─> Different objective or audience

10. Multiple campaigns reference same blueprint
    └─> growth_blueprints.campaigns relationship (1:N)
    └─> No cascade delete (blueprint deletion doesn't affect campaigns)
```

### Tables Used (8)
- platform_connections (INSERT)
- meta_connections (INSERT)
- campaigns (INSERT × 2)
- campaign_objectives (INSERT × 2)
- creative_sets (INSERT × 2)
- creative_assets (INSERT × N)
- tracking_configurations (INSERT × 2)
- growth_blueprints (READ)

### Schema Validation: ✅ PASS
- Business → PlatformConnection (1:N) ✅
- PlatformConnection → MetaConnection (1:1) ✅
- GrowthBlueprint → Campaign (1:N, optional FK) ✅
- Multiple campaigns per blueprint supported ✅
- Campaign → CampaignObjective (1:N) ✅
- Campaign → CreativeSet (1:N) ✅
- Campaign → TrackingConfiguration (1:N) ✅

### No Schema Changes Required

---

## Workflow 4: Campaign Health → Recommendations

### Scenario
Campaign health generates recommendations linked to the correct campaign and business.

### Data Flow

```
1. Daily metrics synced from platform
   └─> daily_metrics table (campaign_id FK)
   └─> Unique constraint: (campaign_id, date)

2. Growth Health engine evaluates campaign
   └─> Reads: daily_metrics, tracking_configurations, campaigns
   └─> Produces: HealthScore

3. HealthScore created
   └─> health_scores table (campaign_id FK)
   └─> category="tracking", "creative", "overall", etc.
   └─> score (0-100), grade (A-F), details (JSON)

4. Diagnostics engine identifies issues
   └─> Reads: health_scores, tracking_configurations, campaigns
   └─> Produces: Recommendation(s)

5. Recommendation created
   └─> recommendations table (campaign_id FK)
   └─> NOT tied to audit (decoupled from audits)
   └─> priority, status, category, estimated_effort, estimated_impact

6. Business views recommendations
   └─> Query: recommendations WHERE campaign_id = X
   └─> Join: campaigns → businesses → organizations
   └─> Result: Recommendations with full business context

7. Recommendation status updated
   └─> recommendations.status = "in_progress" → "implemented"
```

### Tables Used (4)
- daily_metrics (READ)
- health_scores (INSERT)
- recommendations (INSERT/UPDATE)
- campaigns (READ)

### Schema Validation: ✅ PASS
- Campaign → HealthScore (1:N) ✅
- Campaign → Recommendation (1:N) ✅
- Recommendation directly linked to campaign (not audit) ✅
- HealthScore details stored as JSON ✅
- Recommendation priority/status tracked ✅

### No Schema Changes Required

---

## Workflow 5: Revisit Blueprints & Recommendations

### Scenario
The business can revisit previous blueprints and recommendations without data ambiguity.

### Data Flow

```
1. Business views all blueprints
   └─> Query: growth_blueprints WHERE business_id = X
   └─> Result: All blueprints with status (draft/active/archived)

2. Business views blueprint details
   └─> Query: blueprint_actions WHERE blueprint_id = Y
   └─> Query: blueprint_milestones WHERE blueprint_id = Y
   └─> Result: Actions and milestones for selected blueprint

3. Business views campaigns from blueprint
   └─> Query: campaigns WHERE blueprint_id = Y
   └─> Result: All campaigns launched from this blueprint

4. Business views campaign health history
   └─> Query: health_scores WHERE campaign_id = Z
   └─> Filter: is_latest = true (for current score)
   └─> Result: Latest health score per category

5. Business views recommendations for campaign
   └─> Query: recommendations WHERE campaign_id = Z
   └─> Filter: status = "open" (for active recommendations)
   └─> Result: All recommendations with implementation status

6. Business views historical recommendations
   └─> Query: recommendations WHERE campaign_id = Z AND status = "implemented"
   └─> Result: Past recommendations with implemented_at timestamp

7. No data ambiguity
   └─> All entities have business_id (via campaign or direct)
   └─> All timestamps (created_at, updated_at) preserved
   └─> Soft relationships via FK ensure referential integrity
```

### Tables Used (7)
- growth_blueprints (READ)
- blueprint_actions (READ)
- blueprint_milestones (READ)
- campaigns (READ)
- health_scores (READ)
- recommendations (READ)
- daily_metrics (READ, optional)

### Schema Validation: ✅ PASS
- Business → Blueprint (1:N) with versioning ✅
- Blueprint → Campaign (1:N) ✅
- Campaign → HealthScore (1:N) with is_latest flag ✅
- Campaign → Recommendation (1:N) with status tracking ✅
- All entities have created_at/updated_at timestamps ✅
- No cascade deletes from business downward ✅

### No Schema Changes Required

---

## Summary

### All Workflows Validated: ✅ PASS

| Workflow | Tables Used | Schema Changes Required |
|----------|-------------|------------------------|
| 1. Onboarding → DNA → Blueprint | 10 | ❌ No |
| 2. Update Products → Regenerate Blueprint | 6 | ❌ No |
| 3. Connect Meta → Launch Campaigns | 8 | ❌ No |
| 4. Campaign Health → Recommendations | 4 | ❌ No |
| 5. Revisit Blueprints & Recommendations | 7 | ❌ No |

### Critical Fix Applied During Validation

**Issue Found**: Campaign referenced `DailyMetric` from deleted `.metrics` module.

**Fix Applied**: Created `daily_metric.py` with `DailyMetric` model including:
- Composite unique constraint on (campaign_id, date)
- All required metric fields (impressions, clicks, spend, conversions, etc.)
- Proper relationship back to Campaign

**Files Modified**:
- Created: `adora/backend/models/daily_metric.py`
- Updated: `adora/backend/models/campaign.py` (fixed import)
- Updated: `adora/backend/models/__init__.py` (added DailyMetric export)

### Final Schema: 26 Tables

| Module | Tables |
|--------|--------|
| Organization | 4 |
| Business | 8 |
| Blueprint | 3 |
| Campaign | 2 |
| Platform | 3 |
| Creative | 2 |
| Tracking | 1 |
| Health | 2 |
| Metrics | 1 (DailyMetric) |

**Total: 26 tables**

### Recommendation

**Sprint 2 can safely begin.**

The domain model has been validated against all 5 Phase 1 business workflows. The schema supports:
- ✅ Complete onboarding flow
- ✅ Business DNA generation
- ✅ Growth Blueprint creation and versioning
- ✅ Meta platform connection
- ✅ Multiple campaign launches from blueprints
- ✅ Campaign health scoring
- ✅ Recommendation generation and tracking
- ✅ Historical data access without ambiguity

The only issue found (missing DailyMetric model) has been fixed. No further schema changes are needed for Phase 1.