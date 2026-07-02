# Architecture Workflow
See [architecture-workflow/taste.md](architecture-workflow/taste.md)
# Engine Design
- Engines should act as coordinators that delegate to specialized, single-responsibility modules. Confidence: 0.85
- Keep engine coordinator (engine.py) small — prefer orchestration over inline implementation. Confidence: 0.85
- Avoid files exceeding reasonable maintainability; each module should be independently testable. Confidence: 0.80

# Engine Contract
- Every intelligence module should follow this lifecycle: Input → Validate → Read Knowledge → Apply Decision Logic → Generate Structured Output → Return Result. Confidence: 0.85
- No engine module should directly depend on API code (schemas, routes, etc.). Confidence: 0.80

# Knowledge Layer
- Engines must consume structured marketing knowledge through abstractions, not hardcode domain assumptions. Confidence: 0.85
- Design knowledge layer interfaces even if initial knowledge is static/in-memory. Confidence: 0.80

# Platform Selection
- Evaluate multiple dimensions for platform recommendations: Business Profile, Business DNA, Growth Goal, Budget, Marketing Maturity, Target Audience, Benchmarks, Platform Characteristics, Confidence. Confidence: 0.85
- Return a structured reasoning object explaining WHY each platform was selected. Confidence: 0.80

# Budget Allocation
- Budget decisions should consider: Business goal, Industry, Platform, Audience, Campaign objective, Expected CPA, Expected ROAS, Business maturity, Growth strategy. Confidence: 0.85
- Return a detailed explanation of every allocation decision. Confidence: 0.80
