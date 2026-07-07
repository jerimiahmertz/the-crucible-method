#!/usr/bin/env python3
"""
Generate a completed case prep worksheet (.docx) from session JSON data.
Mirrors a standard case-prep worksheet structure.
"""

import json
import sys
import os

try:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
except ImportError:
    print("Installing python-docx...")
    os.system("pip install python-docx --break-system-packages -q")
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT


def load_session(session_path: str) -> dict:
    with open(session_path, 'r') as f:
        return json.load(f)


def add_heading(doc, text, level=1, color=RGBColor(0, 0, 0)):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = color
        run.font.name = 'Times New Roman'
    h.paragraph_format.line_spacing = 1.0
    if level == 1:
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
    elif level == 2:
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(3)
    elif level == 3:
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(2)
    return h


def add_field(doc, label, value, fallback="[Not yet addressed]"):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(f"{label}  ")
    run.bold = True
    run.font.name = 'Times New Roman'
    run.font.size = Pt(11)
    content = value if value else fallback
    run2 = p.add_run(content)
    run2.font.name = 'Times New Roman'
    run2.font.size = Pt(11)
    if not value:
        run2.font.color.rgb = RGBColor(160, 160, 160)
    return p


def add_body(doc, text, bold=False, size=Pt(11)):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = size
    run.bold = bold
    return p


def add_checked(doc, text, checked=True):
    marker = "\u2611" if checked else "\u2610"
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(f"{marker}  {text}")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(10)
    if checked:
        run.bold = True
    return p


def add_spacer(doc, pts=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(pts)
    p.paragraph_format.line_spacing = 1.0


def add_divider(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run("\u2500" * 72)
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(180, 180, 180)


def generate_worksheet(session: dict, output_path: str):
    doc = Document()

    # Page setup
    for section in doc.sections:
        section.page_width = Cm(21.59)
        section.page_height = Cm(27.94)
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)

    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(11)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.line_spacing = 1.0

    meta = session.get("meta", {})
    diag = session.get("diagnosis", {})
    treat = session.get("treatment", {})
    prep = session.get("class_prep", {})
    log = session.get("dialogue_log", {})

    # ── TITLE ──
    add_spacer(doc, 12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(meta.get("course_name", "CASE PREP"))
    run.bold = True
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("COMPLETED CASE PREP WORKSHEET")
    run.bold = True
    run.font.name = 'Times New Roman'
    run.font.size = Pt(16)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    case_title = meta.get("case_name", "[Case Name]")
    run = p.add_run(case_title)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)
    run.italic = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("Generated via The Crucible Method \u2014 a two-examiner Socratic case-prep framework")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(9)
    run.italic = True
    run.font.color.rgb = RGBColor(128, 128, 128)

    add_divider(doc)

    # ── CASE ID ──
    add_heading(doc, "Case Identification", level=2)
    add_field(doc, "Case Name:", meta.get("case_name", ""))
    add_field(doc, "Session & Date:", f"Session {meta.get('session_number', '')} \u2014 {meta.get('session_date', '')}")
    add_field(doc, "Course Part:", meta.get("course_part", ""))
    add_field(doc, "Graded:", "Yes" if meta.get("graded") else "No")
    add_spacer(doc, 6)

    # ── PROGRESS ──
    comp = meta.get("completion", {})
    steps_labels = [
        ("step_i", "Step I: Business/Industry/Strategy"),
        ("step_ii", "Step II: Performance Analysis"),
        ("step_iii", "Step III: Diagnosis"),
        ("step_iv", "Step IV: Pro-Forma/Valuation"),
        ("step_v", "Step V: Sensitivity Analysis"),
        ("step_vi", "Step VI: Recommendation"),
        ("class_prep", "Class Participation Prep"),
    ]
    add_heading(doc, "Completion Status", level=2)
    for key, label in steps_labels:
        done = comp.get(key, False)
        add_checked(doc, label, checked=done)
    add_spacer(doc, 8)

    # ══════════════════════════════════════
    # PART A: DIAGNOSIS
    # ══════════════════════════════════════
    add_heading(doc, "PART A: DIAGNOSIS", level=1, color=RGBColor(31, 56, 100))

    # Step I
    s1 = diag.get("step_i", {})
    add_heading(doc, "Step I: Business Environment, Industry & Strategy", level=2)
    add_field(doc, "Big-Picture Problem:", s1.get("big_picture_problem", ""))
    add_field(doc, "Industry / Business Environment:", s1.get("industry_environment", ""))
    add_field(doc, "Key Success Factors:", s1.get("key_success_factors", ""))
    add_field(doc, "Firm\u2019s Strategy:", s1.get("firm_strategy", ""))
    add_field(doc, "Strategy Framework:", s1.get("strategy_framework", ""))
    add_spacer(doc, 4)
    add_field(doc, "Transaction Type:", s1.get("transaction_type", ""))
    add_field(doc, "Buyer Type:", s1.get("buyer_type", ""))
    add_field(doc, "Deal Structure:", s1.get("deal_structure", ""))
    add_field(doc, "Key Decision-Maker:", s1.get("key_decision_maker", ""))
    add_field(doc, "Core Decision:", s1.get("core_decision", ""))
    add_spacer(doc, 4)

    stakeholders = s1.get("stakeholders", [])
    if stakeholders:
        add_body(doc, "Key Players & Incentives:", bold=True)
        for sh in stakeholders:
            if isinstance(sh, dict):
                add_body(doc, f"\u2022 {sh.get('name', '')}: {sh.get('incentive', '')}", size=Pt(10))
            else:
                add_body(doc, f"\u2022 {sh}", size=Pt(10))
    else:
        add_field(doc, "Key Players & Incentives:", "")
    add_spacer(doc, 6)

    # Step II
    s2 = diag.get("step_ii", {})
    add_heading(doc, "Step II: Analysis of Performance", level=2)

    add_heading(doc, "a. Historical Accounting Ratios", level=3)
    op = s2.get("overall_performance", {})
    add_body(doc, "Overall Performance:", bold=True, size=Pt(10))
    add_field(doc, "  Growth:", op.get("growth", ""))
    add_field(doc, "  Profitability:", op.get("profitability", ""))
    add_field(doc, "  Market Performance:", op.get("market_performance", ""))
    add_spacer(doc, 2)

    oprp = s2.get("operating_performance", {})
    add_body(doc, "Operating Performance:", bold=True, size=Pt(10))
    add_field(doc, "  Pricing/Margins:", oprp.get("pricing_margins", ""))
    add_field(doc, "  Efficiency:", oprp.get("efficiency", ""))
    add_field(doc, "  Operating Margin:", oprp.get("operating_margin", ""))
    add_spacer(doc, 2)

    fs = s2.get("financial_structure", {})
    add_body(doc, "Financial & Capital Structure:", bold=True, size=Pt(10))
    add_field(doc, "  Leverage (Stock):", fs.get("leverage_stock", ""))
    add_field(doc, "  Coverage (Flow):", fs.get("coverage_flow", ""))
    add_spacer(doc, 2)

    lq = s2.get("liquidity_wc", {})
    add_body(doc, "Liquidity & Working Capital:", bold=True, size=Pt(10))
    add_field(doc, "  Short-Term Liquidity:", lq.get("short_term", ""))
    add_field(doc, "  Working Capital:", lq.get("working_capital", ""))
    add_spacer(doc, 4)

    add_heading(doc, "b. Sources and Uses of Funds", level=3)
    add_field(doc, "", s2.get("sources_uses", ""))
    add_spacer(doc, 4)

    add_heading(doc, "c. Relative Benchmarking", level=3)
    add_field(doc, "", s2.get("benchmarking", ""))
    add_spacer(doc, 6)

    # Step III
    s3 = diag.get("step_iii", {})
    add_heading(doc, "Step III: Interpretation & Diagnosis", level=2)
    add_field(doc, "Diagnosis:", s3.get("diagnosis_statement", ""))
    add_spacer(doc, 2)
    add_field(doc, "Asset vs. Liability Side:", s3.get("asset_vs_liability", ""))
    add_spacer(doc, 2)

    vs = s3.get("value_sources", [])
    if vs:
        add_body(doc, "Value Sources:", bold=True)
        for v in vs:
            add_body(doc, f"\u2022 {v}", size=Pt(10))
    vd = s3.get("value_destruction", [])
    if vd:
        add_body(doc, "Value Destruction Risks:", bold=True)
        for v in vd:
            add_body(doc, f"\u2022 {v}", size=Pt(10))
    add_spacer(doc, 8)

    # ══════════════════════════════════════
    # PART B: TREATMENT
    # ══════════════════════════════════════
    doc.add_page_break()
    add_heading(doc, "PART B: TREATMENT", level=1, color=RGBColor(31, 56, 100))

    # Step IV
    s4 = treat.get("step_iv", {})
    add_heading(doc, "Step IV: Pro-Forma Analysis & Financial Model", level=2)

    add_heading(doc, "a. Valuation Methods", level=3)
    methods = s4.get("valuation_methods", [])
    details = s4.get("method_details", {})
    all_methods = ["DCF / WACC", "APV", "CCF / Capital Cash Flows", "Equity Cash Flows",
                   "Trading Multiples", "Transaction Multiples", "Sum-of-the-Parts",
                   "LBO Model / IRR", "Fulcrum Security"]
    for m in all_methods:
        selected = m in methods or m.lower() in [x.lower() for x in methods]
        add_checked(doc, m, checked=selected)
        detail = details.get(m, "")
        if detail:
            add_body(doc, f"    {detail}", size=Pt(10))
    add_spacer(doc, 4)

    add_heading(doc, "b. Key Model Assumptions", level=3)
    assumptions = s4.get("key_assumptions", [])
    if assumptions:
        for a in assumptions:
            if isinstance(a, dict):
                add_body(doc, f"\u2022 {a.get('assumption', '')}: {a.get('value', '')} (Source: {a.get('source', 'N/A')})", size=Pt(10))
            else:
                add_body(doc, f"\u2022 {a}", size=Pt(10))
    else:
        add_field(doc, "", "")
    add_spacer(doc, 4)

    add_heading(doc, "c. Deal Mechanics", level=3)
    dm = s4.get("deal_mechanics", {})
    for key, label in [
        ("eps_accretion_dilution", "EPS Accretion/Dilution"),
        ("debt_capacity", "Debt Capacity"),
        ("exchange_ratio", "Exchange Ratio"),
        ("premium_analysis", "Premium Analysis"),
        ("sources_uses", "Sources & Uses"),
        ("credit_impact", "Credit Impact"),
        ("purchase_accounting", "Purchase Accounting"),
        ("tax_implications", "Tax Implications"),
    ]:
        val = dm.get(key, "")
        if val:
            add_checked(doc, f"{label}:", checked=True)
            add_body(doc, f"    {val}", size=Pt(10))
        else:
            add_checked(doc, f"{label}: [N/A or not yet addressed]", checked=False)
    add_spacer(doc, 4)

    add_heading(doc, "d. Legal & Structural Considerations", level=3)
    ls = s4.get("legal_structural", {})
    add_field(doc, "Jurisdiction:", ls.get("jurisdiction", ""))
    add_field(doc, "Fiduciary Duties:", ls.get("fiduciary_duties", ""))
    add_field(doc, "Defense Mechanisms:", ls.get("defense_mechanisms", ""))
    add_field(doc, "MAE / MAC Clauses:", ls.get("mae_clauses", ""))
    add_spacer(doc, 6)

    # Step V
    s5 = treat.get("step_v", {})
    add_heading(doc, "Step V: Sensitivity Analysis", level=2)
    add_field(doc, "Market & Business Forecast:", s5.get("market_business", ""))
    add_field(doc, "Strategy & Policies:", s5.get("strategy_policies", ""))
    add_field(doc, "Financial Alternatives:", s5.get("financial_alternatives", ""))
    add_spacer(doc, 2)
    kv = s5.get("key_variables", [])
    if kv:
        add_body(doc, "Key Variables (highest variance drivers):", bold=True)
        for v in kv:
            add_body(doc, f"\u2022 {v}", size=Pt(10))
    roo = s5.get("range_of_outcomes", {})
    if any(roo.values()):
        add_spacer(doc, 2)
        add_field(doc, "Best Case:", roo.get("best_case", ""))
        add_field(doc, "Base Case:", roo.get("base_case", ""))
        add_field(doc, "Worst Case:", roo.get("worst_case", ""))
    add_spacer(doc, 6)

    # Step VI
    s6 = treat.get("step_vi", {})
    add_heading(doc, "Step VI: Recommendation", level=2)
    add_field(doc, "Recommendation:", s6.get("recommendation", ""))
    add_field(doc, "Price / Structure:", s6.get("price_structure", ""))
    add_field(doc, "Key Assumptions:", s6.get("key_assumptions", ""))
    add_field(doc, "Risks:", s6.get("risks", ""))
    add_field(doc, "Alternatives:", s6.get("alternatives", ""))
    add_spacer(doc, 4)
    pitch = s6.get("elevator_pitch", "")
    if pitch:
        add_body(doc, "30-Second Elevator Pitch:", bold=True)
        add_body(doc, f"\u201c{pitch}\u201d", size=Pt(11))
    add_spacer(doc, 8)

    # ══════════════════════════════════════
    # CLASS PARTICIPATION
    # ══════════════════════════════════════
    doc.add_page_break()
    add_heading(doc, "CLASS PARTICIPATION PREP", level=1, color=RGBColor(31, 56, 100))

    tp = prep.get("talking_points", [])
    if tp:
        add_body(doc, "Prepared Talking Points:", bold=True)
        for i, point in enumerate(tp, 1):
            add_body(doc, f"{i}. {point}", size=Pt(10))
        add_spacer(doc, 4)

    add_field(doc, "Contrarian View:", prep.get("contrarian_view", ""))
    add_spacer(doc, 2)
    add_field(doc, "Connection to Lecture:", prep.get("lecture_connection", ""))
    add_spacer(doc, 2)
    add_field(doc, "Open Question for Class:", prep.get("open_question", ""))
    add_spacer(doc, 6)

    # ── STUDENT PERFORMANCE NOTES ──
    strengths = log.get("strengths", [])
    weaknesses = log.get("weaknesses", [])
    if strengths or weaknesses:
        add_divider(doc)
        add_heading(doc, "Session Performance Notes", level=2)
        if strengths:
            add_body(doc, "Strengths Demonstrated:", bold=True, size=Pt(10))
            for s in strengths:
                note = s.get("note", s) if isinstance(s, dict) else s
                add_body(doc, f"\u2022 {note}", size=Pt(10))
        if weaknesses:
            add_spacer(doc, 2)
            add_body(doc, "Areas for Improvement:", bold=True, size=Pt(10))
            for w in weaknesses:
                note = w.get("note", w) if isinstance(w, dict) else w
                add_body(doc, f"\u2022 {note}", size=Pt(10))

    # Save
    doc.save(output_path)
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_prep_worksheet.py <session_json_path> [output_path]")
        sys.exit(1)

    session_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else session_path.replace("_session.json", "_prep_worksheet.docx")

    session = load_session(session_path)
    result = generate_worksheet(session, output_path)
    print(f"Prep worksheet generated: {result}")
