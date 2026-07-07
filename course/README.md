# Course Configuration

## `schedule.json`

Your case list. The panel uses it in Phase 0 to look up session context and calibrate intensity — graded cases get the full crucible; concept-building cases run warmer.

Format — keys are **lowercase case-name fragments** (matched by substring against whatever the student types), values carry the metadata:

```json
{
  "meridian foods": {"session": "3", "date": "TBD", "graded": true, "part": "A"}
}
```

| Field | Meaning |
|-------|---------|
| `session` | Session/class number or identifier |
| `date` | Class date (any format you like — it's shown, not parsed) |
| `graded` | `true` cranks the panel to full intensity |
| `part` | Course module/part label (optional, free-form) |

Add one entry per case in your course. Aliases are fine — add multiple keys pointing at the same metadata if a case has several common names.

The shipped entries are **fictional samples** — replace them with your own course. If the file is missing or empty, the framework simply asks the student for case context at intake.
