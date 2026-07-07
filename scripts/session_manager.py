#!/usr/bin/env python3
"""
Session State Manager for The Crucible Method case-prep framework.
Handles saving, loading, and updating session data as the Socratic dialogue progresses.
"""

import json
import os
from datetime import datetime

SESSIONS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sessions")

def get_session_path(case_name: str) -> str:
    """Get the file path for a session JSON file."""
    safe_name = case_name.lower().replace(" ", "_").replace("/", "_").replace("'", "")
    return os.path.join(SESSIONS_DIR, f"{safe_name}_session.json")

def create_empty_session(case_name: str, session_number: str = "", session_date: str = "",
                         graded: bool = False, course_part: str = "") -> dict:
    """Create a new empty session with the canonical framework structure."""
    return {
        "meta": {
            "case_name": case_name,
            "session_number": session_number,
            "session_date": session_date,
            "graded": graded,
            "course_part": course_part,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "current_phase": "initialization",
            "completion": {
                "step_i": False,
                "step_ii": False,
                "step_iii": False,
                "step_iv": False,
                "step_v": False,
                "step_vi": False,
                "class_prep": False
            }
        },
        "uploaded_materials": {
            "case_pdf": {"filename": "", "uploaded": False, "summary": ""},
            "case_questions": {"filename": "", "uploaded": False, "questions": []},
            "excel_template": {"filename": "", "uploaded": False, "summary": ""},
            "teaching_notes": {"filename": "", "uploaded": False, "summary": ""},
            "lecture_slides": {"filename": "", "uploaded": False, "summary": ""},
            "supplementary": [],
            "key_exhibits": {},
            "extracted_financials": {}
        },
        "web_research": {
            "company_background": "",
            "deal_details": "",
            "industry_context": "",
            "historical_outcome": "",
            "sources": []
        },
        "diagnosis": {
            "step_i": {
                "big_picture_problem": "",
                "industry_environment": "",
                "key_success_factors": "",
                "firm_strategy": "",
                "strategy_framework": "",
                "transaction_type": "",
                "buyer_type": "",
                "deal_structure": "",
                "key_decision_maker": "",
                "core_decision": "",
                "stakeholders": []
            },
            "step_ii": {
                "overall_performance": {
                    "growth": "",
                    "profitability": "",
                    "market_performance": ""
                },
                "operating_performance": {
                    "pricing_margins": "",
                    "efficiency": "",
                    "operating_margin": ""
                },
                "financial_structure": {
                    "leverage_stock": "",
                    "coverage_flow": ""
                },
                "liquidity_wc": {
                    "short_term": "",
                    "working_capital": ""
                },
                "sources_uses": "",
                "benchmarking": ""
            },
            "step_iii": {
                "diagnosis_statement": "",
                "value_sources": [],
                "value_destruction": [],
                "asset_vs_liability": ""
            }
        },
        "treatment": {
            "step_iv": {
                "valuation_methods": [],
                "method_details": {},
                "key_assumptions": [],
                "deal_mechanics": {
                    "eps_accretion_dilution": "",
                    "debt_capacity": "",
                    "exchange_ratio": "",
                    "premium_analysis": "",
                    "sources_uses": "",
                    "credit_impact": "",
                    "purchase_accounting": "",
                    "tax_implications": ""
                },
                "legal_structural": {
                    "jurisdiction": "",
                    "fiduciary_duties": "",
                    "defense_mechanisms": "",
                    "mae_clauses": ""
                }
            },
            "step_v": {
                "market_business": "",
                "strategy_policies": "",
                "financial_alternatives": "",
                "key_variables": [],
                "range_of_outcomes": {
                    "best_case": "",
                    "base_case": "",
                    "worst_case": ""
                }
            },
            "step_vi": {
                "recommendation": "",
                "price_structure": "",
                "key_assumptions": "",
                "risks": "",
                "alternatives": "",
                "elevator_pitch": ""
            }
        },
        "class_prep": {
            "talking_points": [],
            "contrarian_view": "",
            "lecture_connection": "",
            "open_question": ""
        },
        "dialogue_log": {
            "strengths": [],
            "weaknesses": [],
            "key_exchanges": []
        }
    }


def load_session(case_name: str) -> dict:
    """Load an existing session or return None."""
    path = get_session_path(case_name)
    if os.path.exists(path):
        with open(path, 'r') as f:
            return json.load(f)
    return None


def save_session(session: dict) -> str:
    """Save session data to disk. Returns the file path."""
    os.makedirs(SESSIONS_DIR, exist_ok=True)
    session["meta"]["updated_at"] = datetime.now().isoformat()
    path = get_session_path(session["meta"]["case_name"])
    with open(path, 'w') as f:
        json.dump(session, f, indent=2)
    return path


def update_field(session: dict, dotpath: str, value) -> dict:
    """
    Update a nested field using dot notation.
    Example: update_field(session, "diagnosis.step_i.big_picture_problem", "Free cash flow agency problem")
    """
    keys = dotpath.split(".")
    obj = session
    for key in keys[:-1]:
        obj = obj[key]
    obj[keys[-1]] = value
    return session


def mark_step_complete(session: dict, step: str) -> dict:
    """Mark a canonical step as complete."""
    session["meta"]["completion"][step] = True
    return session


def log_exchange(session: dict, category: str, note: str) -> dict:
    """Log a notable exchange (strength, weakness, or key moment)."""
    if category in ("strengths", "weaknesses", "key_exchanges"):
        session["dialogue_log"][category].append({
            "note": note,
            "timestamp": datetime.now().isoformat()
        })
    return session


def get_progress_summary(session: dict) -> str:
    """Return a human-readable progress summary."""
    comp = session["meta"]["completion"]
    steps = [
        ("Step I: Business/Industry/Strategy", comp.get("step_i", False)),
        ("Step II: Performance Analysis", comp.get("step_ii", False)),
        ("Step III: Diagnosis", comp.get("step_iii", False)),
        ("Step IV: Pro-Forma/Valuation", comp.get("step_iv", False)),
        ("Step V: Sensitivity Analysis", comp.get("step_v", False)),
        ("Step VI: Recommendation", comp.get("step_vi", False)),
        ("Class Participation Prep", comp.get("class_prep", False)),
    ]
    lines = []
    for name, done in steps:
        marker = "\u2713" if done else "\u2717"
        lines.append(f"  [{marker}] {name}")
    completed = sum(1 for _, d in steps if d)
    lines.insert(0, f"Progress: {completed}/{len(steps)} steps complete")
    return "\n".join(lines)


# ── CASE SCHEDULE LOOKUP ──
SCHEDULE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "course", "schedule.json")

def load_schedule() -> dict:
    """Load the course schedule from course/schedule.json.

    Keys are lowercase case-name fragments; values carry session, date,
    graded, and part metadata. Returns an empty dict if no schedule is
    configured — the framework then asks the student for case metadata.
    """
    try:
        with open(SCHEDULE_PATH) as f:
            return {k.lower(): v for k, v in json.load(f).items()}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

CASE_SCHEDULE = load_schedule()

def lookup_case(case_name: str) -> dict:
    """Look up case metadata from the course schedule."""
    name_lower = case_name.lower().strip()
    for key, info in CASE_SCHEDULE.items():
        if key in name_lower or name_lower in key:
            return info
    return None


if __name__ == "__main__":
    # Quick test
    session = create_empty_session("Meridian Foods (sample)", "3", "TBD", True, "A")
    path = save_session(session)
    print(f"Created session: {path}")
    print(get_progress_summary(session))
