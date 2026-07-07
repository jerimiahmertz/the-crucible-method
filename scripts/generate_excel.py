#!/usr/bin/env python3
"""
Generate an Excel model workbook from session JSON data.
Creates worksheets for valuation analysis, sensitivity tables, and deal mechanics
based on what was covered in the Socratic dialogue.
"""

import json
import sys
import os

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
    from openpyxl.utils import get_column_letter
except ImportError:
    os.system("pip install openpyxl --break-system-packages -q")
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
    from openpyxl.utils import get_column_letter


# ── Style constants (TTS convention: blue = assumptions, black = calculated, green = results) ──
FONT_HEADER = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
FONT_LABEL = Font(name='Calibri', size=10, bold=True)
FONT_NORMAL = Font(name='Calibri', size=10)
FONT_ASSUMPTION = Font(name='Calibri', size=10, color='0000CC')  # Blue = assumptions
FONT_RESULT = Font(name='Calibri', size=10, bold=True, color='006600')  # Green = results
FONT_SECTION = Font(name='Calibri', size=11, bold=True, color='1F3864')

FILL_HEADER = PatternFill(start_color='1F3864', end_color='1F3864', fill_type='solid')
FILL_ASSUMPTION = PatternFill(start_color='DAEEF3', end_color='DAEEF3', fill_type='solid')
FILL_RESULT = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')
FILL_LIGHT_GRAY = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')

ALIGN_CENTER = Alignment(horizontal='center', vertical='center')
ALIGN_LEFT = Alignment(horizontal='left', vertical='center', wrap_text=True)
ALIGN_RIGHT = Alignment(horizontal='right', vertical='center')

THIN_BORDER = Border(
    left=Side(style='thin', color='C0C0C0'),
    right=Side(style='thin', color='C0C0C0'),
    top=Side(style='thin', color='C0C0C0'),
    bottom=Side(style='thin', color='C0C0C0')
)


def style_header_row(ws, row, max_col):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = ALIGN_CENTER
        cell.border = THIN_BORDER


def style_cell(ws, row, col, font=FONT_NORMAL, fill=None, alignment=ALIGN_RIGHT, border=THIN_BORDER):
    cell = ws.cell(row=row, column=col)
    cell.font = font
    if fill:
        cell.fill = fill
    cell.alignment = alignment
    cell.border = border
    return cell


def load_session(session_path: str) -> dict:
    with open(session_path, 'r') as f:
        return json.load(f)


def create_summary_sheet(wb, session):
    """Create a summary/cover sheet."""
    ws = wb.active
    ws.title = "Summary"
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 50

    meta = session.get("meta", {})

    # Title
    ws['A1'] = "Case Analysis — The Crucible Method"
    ws['A1'].font = Font(name='Calibri', size=14, bold=True, color='1F3864')
    ws['A2'] = f"Case: {meta.get('case_name', '')}"
    ws['A2'].font = Font(name='Calibri', size=12, bold=True)
    ws['A3'] = f"Session {meta.get('session_number', '')} — {meta.get('session_date', '')}"
    ws['A3'].font = Font(name='Calibri', size=10, color='666666')
    ws['A4'] = f"{'GRADED' if meta.get('graded') else 'Non-Graded'}"
    ws['A4'].font = Font(name='Calibri', size=10, color='CC0000' if meta.get('graded') else '666666')

    # Legend
    row = 6
    ws.cell(row=row, column=1, value="COLOR LEGEND").font = FONT_SECTION
    row += 1
    c = ws.cell(row=row, column=1, value="Blue text / light blue fill")
    c.font = FONT_ASSUMPTION
    c.fill = FILL_ASSUMPTION
    ws.cell(row=row, column=2, value="= Assumption (editable input)").font = FONT_NORMAL
    row += 1
    c = ws.cell(row=row, column=1, value="Green text / light green fill")
    c.font = FONT_RESULT
    c.fill = FILL_RESULT
    ws.cell(row=row, column=2, value="= Result / Output (calculated)").font = FONT_NORMAL
    row += 1
    ws.cell(row=row, column=1, value="Black text").font = FONT_NORMAL
    ws.cell(row=row, column=2, value="= Label or case data").font = FONT_NORMAL

    # Key assumptions summary
    row += 2
    ws.cell(row=row, column=1, value="KEY ASSUMPTIONS").font = FONT_SECTION
    row += 1
    assumptions = session.get("treatment", {}).get("step_iv", {}).get("key_assumptions", [])
    if assumptions:
        ws.cell(row=row, column=1, value="Assumption").font = FONT_LABEL
        ws.cell(row=row, column=2, value="Value / Source").font = FONT_LABEL
        style_header_row(ws, row, 2)
        row += 1
        for a in assumptions:
            if isinstance(a, dict):
                ws.cell(row=row, column=1, value=a.get("assumption", "")).font = FONT_NORMAL
                ws.cell(row=row, column=2, value=f"{a.get('value', '')} (Source: {a.get('source', 'N/A')})").font = FONT_ASSUMPTION
            else:
                ws.cell(row=row, column=1, value=str(a)).font = FONT_NORMAL
            row += 1

    # Recommendation
    row += 1
    ws.cell(row=row, column=1, value="RECOMMENDATION").font = FONT_SECTION
    row += 1
    rec = session.get("treatment", {}).get("step_vi", {}).get("recommendation", "")
    ws.cell(row=row, column=1, value=rec).font = FONT_NORMAL
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=2)


def create_valuation_sheet(wb, session):
    """Create a valuation methods worksheet with placeholders for the methods identified."""
    ws = wb.create_sheet("Valuation")
    ws.column_dimensions['A'].width = 30
    for c in range(2, 8):
        ws.column_dimensions[get_column_letter(c)].width = 15

    methods = session.get("treatment", {}).get("step_iv", {}).get("valuation_methods", [])
    details = session.get("treatment", {}).get("step_iv", {}).get("method_details", {})

    row = 1
    ws.cell(row=row, column=1, value="VALUATION ANALYSIS").font = FONT_SECTION
    row += 2

    if not methods:
        ws.cell(row=row, column=1, value="No valuation methods specified in session data.").font = FONT_NORMAL
        ws.cell(row=row+1, column=1, value="Use this sheet to build your valuation model.").font = Font(name='Calibri', size=10, color='666666', italic=True)
        return

    for method in methods:
        ws.cell(row=row, column=1, value=method.upper()).font = FONT_SECTION
        row += 1

        detail = details.get(method, "")
        if detail:
            ws.cell(row=row, column=1, value=f"Notes: {detail}").font = Font(name='Calibri', size=9, color='666666', italic=True)
            ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=5)
            row += 1

        # Create a generic assumption/calculation framework for the method
        method_lower = method.lower()

        if "dcf" in method_lower or "wacc" in method_lower:
            labels = [
                ("WACC Components", None),
                ("Risk-Free Rate", "assumption"),
                ("Equity Risk Premium", "assumption"),
                ("Unlevered Beta", "assumption"),
                ("Target D/E Ratio", "assumption"),
                ("Tax Rate", "assumption"),
                ("Levered Beta", "calculated"),
                ("Cost of Equity", "calculated"),
                ("Pre-Tax Cost of Debt", "assumption"),
                ("WACC", "result"),
                ("", None),
                ("Terminal Value", None),
                ("Terminal Growth Rate", "assumption"),
                ("Terminal Value (Gordon Growth)", "result"),
                ("Implied Exit Multiple", "result"),
                ("", None),
                ("Enterprise Value", "result"),
                ("Less: Net Debt", "assumption"),
                ("Equity Value", "result"),
                ("Shares Outstanding", "assumption"),
                ("Implied Price per Share", "result"),
            ]
        elif "apv" in method_lower:
            labels = [
                ("APV Components", None),
                ("Unlevered Cost of Equity", "assumption"),
                ("Base-Case NPV (Unlevered)", "result"),
                ("PV of Tax Shields", "result"),
                ("Tax Shield Discount Rate", "assumption"),
                ("APV = Base NPV + PV(Tax Shields)", "result"),
            ]
        elif "lbo" in method_lower or "irr" in method_lower:
            labels = [
                ("Sources", None),
                ("Senior Debt", "assumption"),
                ("Mezzanine / Sub Debt", "assumption"),
                ("Sponsor Equity", "calculated"),
                ("Total Sources", "result"),
                ("", None),
                ("Uses", None),
                ("Purchase Price (Equity)", "assumption"),
                ("Refinance Existing Debt", "assumption"),
                ("Transaction Fees", "assumption"),
                ("Total Uses", "result"),
                ("", None),
                ("Returns Analysis", None),
                ("Entry Multiple (EV/EBITDA)", "assumption"),
                ("Exit Multiple (EV/EBITDA)", "assumption"),
                ("Exit Year", "assumption"),
                ("Sponsor IRR", "result"),
                ("Cash-on-Cash Multiple (MOIC)", "result"),
            ]
        elif "multiple" in method_lower or "trading" in method_lower or "transaction" in method_lower:
            labels = [
                ("Comparable Company / Transaction", None),
                ("Comp 1", "assumption"),
                ("Comp 2", "assumption"),
                ("Comp 3", "assumption"),
                ("Comp 4", "assumption"),
                ("", None),
                ("Median Multiple", "calculated"),
                ("Mean Multiple", "calculated"),
                ("Implied Valuation (Median)", "result"),
                ("Implied Valuation (Mean)", "result"),
            ]
        elif "fulcrum" in method_lower:
            labels = [
                ("Capital Structure Waterfall", None),
                ("Enterprise Value", "assumption"),
                ("Senior Secured Debt", "assumption"),
                ("Value Remaining after Senior", "calculated"),
                ("Unsecured / Sub Debt", "assumption"),
                ("Value Remaining after Unsecured", "calculated"),
                ("Equity Value (Residual)", "result"),
                ("Fulcrum Security", "result"),
                ("Recovery Rate on Fulcrum", "result"),
            ]
        else:
            labels = [
                (f"{method} — Build your model below", None),
                ("Input 1", "assumption"),
                ("Input 2", "assumption"),
                ("Input 3", "assumption"),
                ("Result", "result"),
            ]

        # Headers
        ws.cell(row=row, column=1, value="Item").font = FONT_LABEL
        ws.cell(row=row, column=2, value="Value").font = FONT_LABEL
        ws.cell(row=row, column=3, value="Source / Notes").font = FONT_LABEL
        for c in range(1, 4):
            style_cell(ws, row, c, font=FONT_HEADER, fill=FILL_HEADER, alignment=ALIGN_CENTER)
        row += 1

        for label, ltype in labels:
            if not label:
                row += 1
                continue
            if ltype is None:
                # Section header
                ws.cell(row=row, column=1, value=label).font = Font(name='Calibri', size=10, bold=True, color='1F3864')
                row += 1
                continue

            ws.cell(row=row, column=1, value=label).font = FONT_NORMAL
            ws.cell(row=row, column=1).border = THIN_BORDER

            if ltype == "assumption":
                style_cell(ws, row, 2, font=FONT_ASSUMPTION, fill=FILL_ASSUMPTION)
                ws.cell(row=row, column=3, value="[Source]").font = Font(name='Calibri', size=9, color='999999', italic=True)
            elif ltype == "calculated":
                style_cell(ws, row, 2, font=FONT_NORMAL, fill=FILL_LIGHT_GRAY)
                ws.cell(row=row, column=3, value="[Calculated]").font = Font(name='Calibri', size=9, color='999999', italic=True)
            elif ltype == "result":
                style_cell(ws, row, 2, font=FONT_RESULT, fill=FILL_RESULT)
                ws.cell(row=row, column=3, value="[Output]").font = Font(name='Calibri', size=9, color='999999', italic=True)

            ws.cell(row=row, column=3).border = THIN_BORDER
            row += 1

        row += 2  # Space between methods


def create_sensitivity_sheet(wb, session):
    """Create a sensitivity analysis worksheet."""
    ws = wb.create_sheet("Sensitivity")
    ws.column_dimensions['A'].width = 25
    for c in range(2, 10):
        ws.column_dimensions[get_column_letter(c)].width = 14

    s5 = session.get("treatment", {}).get("step_v", {})
    key_vars = s5.get("key_variables", [])
    roo = s5.get("range_of_outcomes", {})

    row = 1
    ws.cell(row=row, column=1, value="SENSITIVITY ANALYSIS").font = FONT_SECTION
    row += 2

    # Range of outcomes
    ws.cell(row=row, column=1, value="RANGE OF OUTCOMES").font = FONT_LABEL
    row += 1
    for scenario, label in [("best_case", "Best Case"), ("base_case", "Base Case"), ("worst_case", "Worst Case")]:
        ws.cell(row=row, column=1, value=label).font = FONT_NORMAL
        val = roo.get(scenario, "")
        c = ws.cell(row=row, column=2, value=val if val else "[Enter value]")
        if scenario == "base_case":
            c.font = FONT_RESULT
            c.fill = FILL_RESULT
        else:
            c.font = FONT_ASSUMPTION
            c.fill = FILL_ASSUMPTION
        row += 1

    row += 1

    # Key variables
    ws.cell(row=row, column=1, value="KEY VARIABLES").font = FONT_LABEL
    row += 1
    if key_vars:
        for v in key_vars:
            ws.cell(row=row, column=1, value=str(v)).font = FONT_NORMAL
            row += 1
    else:
        ws.cell(row=row, column=1, value="[Identify the 2-3 variables that drive the most variance]").font = Font(name='Calibri', size=10, color='999999', italic=True)
        row += 1

    row += 1

    # 2-variable sensitivity table template
    ws.cell(row=row, column=1, value="TWO-VARIABLE SENSITIVITY TABLE").font = FONT_SECTION
    row += 1
    ws.cell(row=row, column=1, value="Output: [Implied Share Price / IRR / NPV]").font = Font(name='Calibri', size=10, italic=True, color='666666')
    row += 2

    # Build a 5x5 sensitivity grid
    var1_label = key_vars[0] if len(key_vars) > 0 else "Variable 1"
    var2_label = key_vars[1] if len(key_vars) > 1 else "Variable 2"

    ws.cell(row=row, column=1, value=f"{var1_label} \u2192").font = FONT_LABEL
    ws.cell(row=row, column=1).alignment = ALIGN_RIGHT
    for i, col in enumerate(range(2, 7)):
        c = ws.cell(row=row, column=col, value=f"[Val {i+1}]")
        c.font = FONT_ASSUMPTION
        c.fill = FILL_ASSUMPTION
        c.alignment = ALIGN_CENTER
        c.border = THIN_BORDER
    row += 1

    ws.cell(row=row-1, column=1).border = THIN_BORDER

    for r in range(5):
        ws.cell(row=row, column=1, value=f"[{var2_label} {r+1}]").font = FONT_ASSUMPTION
        ws.cell(row=row, column=1).fill = FILL_ASSUMPTION
        ws.cell(row=row, column=1).alignment = ALIGN_CENTER
        ws.cell(row=row, column=1).border = THIN_BORDER
        for col in range(2, 7):
            c = ws.cell(row=row, column=col)
            c.font = FONT_RESULT
            c.fill = FILL_RESULT if (r == 2 and col == 4) else FILL_LIGHT_GRAY  # Highlight base case center
            c.alignment = ALIGN_CENTER
            c.border = THIN_BORDER
        row += 1

    row += 2
    ws.cell(row=row, column=1, value="STRESS TEST NOTES").font = FONT_SECTION
    row += 1
    for dim, label in [("market_business", "Market & Business"), ("strategy_policies", "Strategy & Policies"), ("financial_alternatives", "Financial Alternatives")]:
        val = s5.get(dim, "")
        ws.cell(row=row, column=1, value=f"{label}:").font = FONT_LABEL
        ws.cell(row=row, column=2, value=val if val else "[Not yet addressed]").font = FONT_NORMAL
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=6)
        row += 1


def create_deal_mechanics_sheet(wb, session):
    """Create a deal mechanics worksheet if relevant."""
    dm = session.get("treatment", {}).get("step_iv", {}).get("deal_mechanics", {})
    has_content = any(v for v in dm.values() if v)
    if not has_content:
        return  # Skip if no deal mechanics data

    ws = wb.create_sheet("Deal Mechanics")
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 40
    ws.column_dimensions['C'].width = 20

    row = 1
    ws.cell(row=row, column=1, value="DEAL MECHANICS").font = FONT_SECTION
    row += 2

    ws.cell(row=row, column=1, value="Metric").font = FONT_LABEL
    ws.cell(row=row, column=2, value="Analysis").font = FONT_LABEL
    ws.cell(row=row, column=3, value="Status").font = FONT_LABEL
    style_header_row(ws, row, 3)
    row += 1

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
        ws.cell(row=row, column=1, value=label).font = FONT_LABEL
        ws.cell(row=row, column=1).border = THIN_BORDER
        ws.cell(row=row, column=2, value=val if val else "[N/A]").font = FONT_NORMAL
        ws.cell(row=row, column=2).border = THIN_BORDER
        ws.cell(row=row, column=2).alignment = ALIGN_LEFT
        status = "Complete" if val else "Pending"
        c = ws.cell(row=row, column=3, value=status)
        c.font = FONT_RESULT if val else Font(name='Calibri', size=10, color='CC0000')
        c.alignment = ALIGN_CENTER
        c.border = THIN_BORDER
        row += 1


def generate_excel(session: dict, output_path: str) -> str:
    """Generate the complete Excel workbook."""
    wb = openpyxl.Workbook()

    create_summary_sheet(wb, session)
    create_valuation_sheet(wb, session)
    create_sensitivity_sheet(wb, session)
    create_deal_mechanics_sheet(wb, session)

    wb.save(output_path)
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python generate_excel.py <session_json_path> [output_path]")
        sys.exit(1)

    session_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else session_path.replace("_session.json", "_model.xlsx")

    session = load_session(session_path)
    result = generate_excel(session, output_path)
    print(f"Excel model generated: {result}")
