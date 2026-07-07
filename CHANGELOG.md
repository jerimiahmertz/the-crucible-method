# Changelog

## v1.0 — 2026-07-06

Initial public release.

- Two-examiner panel design: the Strategist (chairs The Story, Steps I–III) and the Modeler (chairs The Number, Steps IV–VI), with a formal panel protocol covering chairs, interjections, on-the-record disagreement, and the closing Gauntlet
- Six-step examination with hard exit-test gates between steps
- Materials gate: the panel refuses to examine without the case documents, and grounds every challenge in the uploaded exhibits
- Resumable session state (`scripts/session_manager.py` defines the canonical schema); `/prep` and `/resume` Claude Code commands
- Document generation from session state: prep worksheet (`.docx`) and valuation model scaffold (`.xlsx`)
- Course configuration via `course/schedule.json` (fictional samples shipped)

Lineage: generalized from a private, course-specific study tool the author built for an MBA M&A course. All personas, catchphrases, and course content in this public version are original inventions; the pedagogical architecture (materials gating, evidence citation, staged exit tests, resumable state) is the part that carried over.
