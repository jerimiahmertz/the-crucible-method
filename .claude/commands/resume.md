---
description: "Resume a saved Crucible session exactly where the examination stopped"
---

Resume a Crucible panel examination from saved state.

1. List the session files in `sessions/` (or match against the case the student named: $ARGUMENTS).
2. Load the session with `load_session()` from `scripts/session_manager.py` and present `get_progress_summary()`.
3. Read @agents/panel-protocol.md, @agents/strategist.md, and @agents/modeler.md, then re-read the `uploaded_materials` summaries in the session JSON. If the original case documents are no longer available in context, ask the student to re-upload them before resuming — the evidence-grounding rules in CLAUDE.md still apply.
4. Resume at the first incomplete step, with the correct examiner in the chair. Give the student a two-sentence recap of where the examination stood, in the chair's voice, then continue.
