# The Crucible Method

**A two-examiner Socratic framework for finance case preparation, built for Claude Code. You don't fill out worksheets — you defend your analysis in front of a panel until it holds.**

---

## What This Is

Most AI study tools answer questions. This one asks them — and doesn't stop.

The Crucible Method turns case preparation (M&A, valuation, restructuring, corporate finance) into a panel examination run by two AI examiners with opposite instincts:

| Examiner | Chairs | Instinct | Signature |
|----------|--------|----------|-----------|
| **The Strategist** | Examination A: The Story | Narrative, stakeholders, incentives | "Who wins, who pays, and who decides?" |
| **The Modeler** | Examination B: The Number | Sources, mechanics, stress tests | "A number without a source is a rumor." |

The two examiners cross-examine into each other's phases, openly disagree when the case supports it — and when they split, **you adjudicate** and defend your ruling. Every session ends with the Gauntlet: a 30-second verdict delivered as if to the board, judged independently by both examiners.

## Why a Panel?

A single Socratic examiner has one failure mode: whatever it under-weights stays under-weighted for the whole session. Two examiners with opposed instincts create productive tension:

- The Strategist stops you from modeling a story you can't tell.
- The Modeler stops you from telling a story you can't source.
- Their disagreements train the real skill: **committing under conflicting expert advice** — which is what boards, deal committees, and case-method classrooms actually demand.

## The Method

Six steps, two examinations, hard gates between every step:

| Phase | Step | What You Must Survive |
|-------|------|----------------------|
| **A: The Story** (Strategist) | I. Situation & Stakes | The decision, decision-maker, deadline, and a stakeholder map with real conflicts |
| | II. Performance Evidence | What the financial record says — every ratio benchmarked, every claim cited to an exhibit |
| | III. The Thesis | Where the value is, the mechanism, creation vs. transfer, the assumption it all rests on |
| **B: The Number** (Modeler) | IV. The Model | Method fit defended; every assumption gets "Source. Formula. Sensitivity." |
| | V. The Break Test | What kills the deal — downside/base/upside, break-evens, the second-worst case |
| | VI. The Verdict | A recommendation with a price, a structure, and a defense |
| **Close** | The Gauntlet | 30 seconds, both examiners must pass you independently |

You cannot skip steps. Each gate has an exit test, and the panel enforces it.

## Quick Start

```bash
git clone https://github.com/jerimiahmertz/the-crucible-method.git
cd the-crucible-method
pip install python-docx openpyxl   # only needed for document generation
claude
# Then: /prep
```

The panel will demand your case materials before it asks a single question — at minimum the case document, ideally also the assignment questions, exhibit spreadsheet, and course notes. **This is deliberate.** The examination grounds every challenge in your actual materials ("Exhibit 4 disagrees with you — read it again"), which is what separates it from generic AI tutoring.

Sessions auto-save after every step. `/resume` picks up a cold session exactly where the examination stopped.

## What You Get Out

- A battle-tested analysis you have already defended once before class or committee
- A completed **prep worksheet** (`.docx`) populated from your own answers in the dialogue
- A **valuation model scaffold** (`.xlsx`) with your assumptions, sensitivity tables, and standard color conventions
- A resumable session record (`sessions/*.json`)

## Adapting It to Your Course

Everything course-specific lives in two places:

1. **`course/schedule.json`** — your case list with dates and stakes. The panel uses it to calibrate intensity (graded cases get the full crucible). See `course/README.md` for the format; a fictional sample is included.
2. **The examiner personas** (`agents/strategist.md`, `agents/modeler.md`) — the pedagogical machinery (gates, evidence rules, the Gauntlet) is persona-independent. Rewrite the voices to match your course's discipline: the same structure works for strategy cases, restructuring, or public policy with different examiners in the chairs.

## Repo Structure

```
the-crucible-method/
├── CLAUDE.md                    # Orchestrator — session flow, rules (Claude Code reads this)
├── .claude/commands/            # /prep and /resume slash commands
├── agents/
│   ├── strategist.md            # Examiner 1 — chairs The Story (Steps I–III)
│   ├── modeler.md               # Examiner 2 — chairs The Number (Steps IV–VI)
│   └── panel-protocol.md        # How they share the room: chairs, interjections, the Gauntlet
├── scripts/
│   ├── session_manager.py       # Canonical session schema + persistence helpers
│   ├── generate_prep_worksheet.py  # .docx worksheet from session JSON
│   └── generate_excel.py        # .xlsx valuation scaffold from session JSON
├── course/                      # Your course config (schedule.json) — sample included
├── sessions/                    # Session state + your materials (gitignored)
├── CHANGELOG.md
└── LICENSE
```

## Design Notes

Three decisions carry most of the framework's value:

1. **The materials gate.** The panel refuses to begin without the case documents. Grounded challenges ("cite the exhibit") are categorically better pedagogy than generic probing, and the gate is what makes them possible.
2. **Exit tests over vibes.** Every step ends with an explicit test the student must pass out loud. Progress is a checkable state, not a feeling — which is also what makes sessions resumable.
3. **Disagreement as curriculum.** The panel split forces the one move no single-examiner design can: ruling against an expert and defending the ruling.

## Integrity

This is a preparation tool. It refuses to hand over conclusions or produce finished write-ups without the examination — by design, in character, and in the orchestrator rules. Use it in accordance with your program's academic integrity policies: the work it produces is a record of *your* defended reasoning, and it should stay that way.

## License

[MIT](LICENSE)

---

*Built by [Jerimiah Mertz](https://github.com/jerimiahmertz) — product leader working at the intersection of AI systems and business strategy. Companion framework: [agentic-ai-product-framework](https://github.com/jerimiahmertz/agentic-ai-product-framework).*
