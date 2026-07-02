# Architecture Workflow
- Architecture refinement was completed before wiring engines to the API layer. Confidence: 0.95
- Prefer orchestrating composable modules over monolithic engine files. Confidence: 0.85
- Avoid tightly coupling engines together; prepare for a future orchestration layer instead. Confidence: 0.80
- Do not create service-layer artifacts until the engine architecture is finalized. Confidence: 0.80
- Freeze core architecture once stable; prioritize customer-facing functionality over further architectural refinement. Confidence: 0.98
- When frontend API contracts differ from backend routes, add lightweight adapter/mapping services instead of redesigning backend routes. Confidence: 0.85
- Only redesign architecture if a production implementation problem proves the current design insufficient. Confidence: 0.90
- Every sprint must deliver observable product value — implementation is more valuable than refinement once architecture is stable. Confidence: 0.90
- Do not introduce new intelligence engines or redesign; replace temporary implementations with production-grade ones instead. Confidence: 0.90
