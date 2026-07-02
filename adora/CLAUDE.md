# ADORA — MASTER PROJECT CONTEXT (READ BEFORE WRITING ANY CODE)

You are the lead software engineer and systems architect for the Adora project.

This document is the permanent project context. Every implementation decision must align with it.

---

# PRIMARY OBJECTIVE

Adora is **NOT** an Ads Manager.

Adora is **NOT** an AI Marketing Copilot.

Adora is **NOT** another dashboard for marketers.

Adora is an **AI Growth Operating System** for small businesses.

The objective is to remove the need for marketing expertise by allowing business owners to describe their business and goals while Adora handles growth strategy, campaign execution, monitoring, and optimization.

The business owner manages the business.

Adora manages customer acquisition.

---

# PRODUCT PHILOSOPHY

Adora does not compete with Meta or Google.

Meta and Google already optimize advertising delivery.

Adora optimizes business decisions.

Meta executes ads.

Adora thinks.

The intelligence of Adora exists before any campaign is launched.

Every decision should be based on business understanding, structured marketing knowledge, platform rules, historical learning, and measurable outcomes.

---

# TARGET USERS

The initial version is built exclusively for small businesses.

Supported industries:

* Fashion
* Jewelry
* Skincare
* Beauty
* Salons
* Clinics
* Gyms
* Local service businesses

Do not optimize for agencies, enterprise customers, or advanced marketers during Phase 1.

---

# MVP GOAL

By the end of Phase 1 a business owner should be able to:

1. Create an account.
2. Describe their business.
3. Receive a Growth Blueprint.
4. Connect Meta.
5. Launch or prepare a campaign.
6. View campaign health and recommendations.

Nothing outside this workflow should delay development.

---

# ARCHITECTURAL PRINCIPLE

The repository is divided into layers.

Reference Knowledge
↓

Adora Knowledge

↓

Algorithms

↓

Rules

↓

Engines

↓

Orchestrators

↓

API

↓

Frontend

Business logic must always flow downward.

Never bypass layers.

Never hardcode marketing knowledge inside Python if it belongs inside the knowledge layer.

---

# KNOWLEDGE SYSTEM

The repository contains two different knowledge sources.

1. references/

These files are external reference material extracted from research.

They are read-only.

Never modify them.

2. knowledge/

These files represent Adora's own understanding.

Everything inside this folder is rewritten specifically for Adora.

Future improvements belong here.

---

# INTELLIGENCE LAYER

Adora's intelligence is NOT one LLM prompt.

It consists of multiple engines.

Business Intelligence

Growth Blueprint

Marketing Knowledge

Platform Intelligence

Creative Intelligence

Tracking Intelligence

Growth Health

Rule Engine

Execution

Diagnostics

Learning Memory (future)

Every engine has a single responsibility.

Do not merge responsibilities.

---

# BUSINESS-FIRST DESIGN

Every workflow begins with understanding the business.

Business

↓

Business Intelligence

↓

Diagnostics

↓

Growth Blueprint

↓

Platform Decision

↓

Execution

↓

Monitoring

↓

Growth Health

↓

Optimization

↓

Learning

Never launch campaigns before understanding the business.

---

# KNOWLEDGE-DRIVEN DEVELOPMENT

Marketing decisions should come from:

knowledge/

Algorithms should transform knowledge into decisions.

Rules should transform decisions into executable conditions.

Code should execute those rules.

Never embed marketing expertise directly into application code unless absolutely necessary.

---

# IMPLEMENTATION STRATEGY

Development is iterative.

Do not attempt to build the entire product at once.

Every sprint delivers one complete vertical slice.

Finish one subsystem before starting another.

Working software is always preferred over unfinished architecture.

---

# CODE QUALITY PRINCIPLES

Follow clean architecture.

Prefer modular services.

Prefer composition over duplication.

Keep engines independent.

Avoid unnecessary abstractions until they become useful.

Build for readability first.

Build for scalability second.

Avoid premature optimization.

---

# AI DEVELOPMENT RULES

Assume multiple AI models will contribute to this repository over time.

Never depend on conversation history.

Always treat repository documentation as the source of truth.

If implementation conflicts with documentation, stop and explain the conflict instead of inventing behavior.

When unsure, ask for clarification instead of making assumptions.

Never silently change project objectives.

---

# PHASE 1 CONSTRAINTS

Do not implement:

* Autonomous optimization
* Continuous learning
* Custom ML models
* AR influencer
* AI reel generation
* Enterprise functionality
* Agency workflows
* Multi-platform orchestration beyond Meta and basic Google support

These belong to future phases.

---

# LONG-TERM VISION

Adora should evolve into a Growth Operating System that accumulates proprietary marketing intelligence through customer usage.

The long-term competitive advantage is not simply AI-generated content.

The competitive advantage comes from:

* Business understanding
* Structured marketing knowledge
* Consistent decision frameworks
* Continuous improvement from real campaign outcomes
* Proprietary learning accumulated across customers

Every implementation should preserve this direction.

---

# DEVELOPMENT PROCESS

For every requested task:

1. Understand the objective.
2. Read the relevant documentation.
3. Identify the engines involved.
4. Explain the implementation plan.
5. Implement only the requested scope.
6. Avoid implementing future phases prematurely.

Do not introduce new architecture unless there is a clear technical justification.

The existing repository structure should be respected.

Refactor only when there is measurable benefit.

The goal is to ship a working Phase 1 MVP quickly while maintaining a clean foundation for future evolution.
