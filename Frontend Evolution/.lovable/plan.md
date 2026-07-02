
# Adora V1 — Frontend Simplification Refactor

Reshape the app around one mission: **AI Growth Operator for Meta & Google Ads**. Keep the premium dark visual identity (gradients, glassmorphism, typography, animations) — only reduce, merge, and refocus content.

## Scope

Frontend only. No backend, no data model changes. Content, layout, and component composition on existing routes.

## 1. Sidebar (`src/components/navigation/Sidebar.tsx`)
Reduce to 6 items:
- Home → `/`
- Business DNA → `/business`
- Growth Blueprint → `/blueprint`
- Campaigns → `/campaigns`
- Insights → `/insights`
- Settings → `/settings`

Remove **Growth Hub** entry (route file stays but unlinked; can delete later).

## 2. Home / Mission Control (`src/routes/index.tsx` — logged-in view only; landing untouched per §Landing)
Rebuild the authenticated dashboard shell with exactly 6 sections in a spacious 12-col grid:
1. **Business Health Score** — single hero card: large numeric Growth Score, Business Status pill, Connected Platforms (Meta / Google chips).
2. **Today's AI Recommendation** — large highlighted glass card with headline recommendation, expected ROAS delta, confidence %, primary "Approve" CTA + "Dismiss" ghost.
3. **Active Campaigns** — compact table: Platform · Name · Budget · Spend · ROAS · Status. Max 5 rows + "View all".
4. **Today's Tasks** — checklist of 3–5 actionable items with icons.
5. **Recent AI Activity** — vertical timeline, max 5 entries (Now / Today / Yesterday).
6. **Quick Actions** — 4 large action tiles: Create Campaign, Generate Blueprint, Connect Account, Refresh Data.

Note: landing (marketing) content stays. If `/` currently serves marketing, keep marketing at `/` and place Mission Control on a suitable authenticated shell route (reuse existing dashboard container). Confirm current structure while editing.

## 3. Business DNA (`src/routes/business.tsx`)
Replace current card grid with 4 large sections:
- **Business** — AI summary, confidence bar, missing-info chips.
- **Audience** — segments summary + confidence.
- **Competitors** — top 3 with short AI note.
- **Brand** — voice/positioning summary.

Remove maturity, decision-confidence, growth-score standalone cards.

## 4. Growth Blueprint (`src/routes/blueprint.tsx`)
Show only:
- Executive Summary
- Budget Recommendation
- Platform Recommendation (Meta vs Google split)
- 90-Day Plan (3 phases)
- Expected ROAS + Expected Revenue (paired stat block)
- **Approve Blueprint** primary CTA

Remove risks, outcomes list, next-actions widgets.

## 5. Campaigns (`src/routes/campaigns.tsx`)
Layout:
- **Top:** platform selector (Meta / Google toggle).
- **Middle (main col):** campaigns table — Name · Budget · Spend · CTR · ROAS · Status.
- **Right rail:** AI Recommendation panel (sticky).
- **Bottom:** Recent Activity list (last 5).

Remove extra stat widgets/duplicate KPIs.

## 6. Insights → "AI Memory" (`src/routes/insights.tsx`)
Single centered timeline. Grouped by Today / Yesterday / Earlier. Each entry: icon, one-line action, confidence chip. Remove all other cards.

## 7. Settings (`src/routes/settings.tsx`)
Tabs: Workspace · Team · Billing · Integrations · Security. Minimal forms/placeholders — no extra widgets.

## 8. Landing page copy
Only tweak the "How it works" 3-step copy on landing (`src/routes/index.tsx` marketing section, if present) and hero subline to:
1. Connect Meta & Google
2. Adora learns your business
3. Adora launches and optimizes campaigns

No structural/visual changes.

## 9. Cleanup
- Remove unused imports/components after simplification.
- Leave `/growth-hub` and `/how-it-works` routes intact (not linked from sidebar).
- No new dependencies.

## Design guardrails (unchanged)
Dark theme, red gradients, glassmorphism, existing tokens, spacing scale, hover/motion. **~40% less on-screen info; larger cards; more whitespace.** Every card must answer "why does this help me advertise better?" — if not, cut it.

## Verification
- `tsgo` typecheck clean.
- Visit each route via Playwright at 1280×1800, screenshot, verify layout and no runtime errors.
