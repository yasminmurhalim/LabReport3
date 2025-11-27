#lab report 3
import json
import operator
import streamlit as st
from typing import List, Dict, Any, Tuple

# --- 1. THE RULE ENGINE ---
# (Logic adapted from rbs_streamlit.pdf)

# Define supported operators
OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
    "in": lambda a, b: a in b,
    "not in": lambda a, b: a not in b,
}

def evaluate_condition(facts: Dict[str, Any], cond: List[Any]) -> bool:
    """Evaluate a single condition: [field, op, value]."""
    if len(cond) != 3:
        return False
    field, op, value = cond
    
    if field not in facts:
        return False
    if op not in OPS:
        return False
    
    try:
        # Check specific condition against facts
        return OPS[op](facts[field], value)
    except Exception:
        return False

def rule_matches(facts: Dict[str, Any], rule: Dict[str, Any]) -> bool:
    """Check if ALL conditions in a rule are true (AND logic)."""
    return all(evaluate_condition(facts, c) for c in rule.get("conditions", []))

def run_rules(facts: Dict[str, Any], rules: List[Dict[str, Any]]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """
    Returns (best_action, fired_rules).
    Best action is chosen by the highest priority among matching rules.
    """
    fired = [r for r in rules if rule_matches(facts, r)]
    
    if not fired:
        return ({"decision": "REVIEW", "reason": "No rules matched"}, [])
    
    # Sort by priority (descending)
    fired_sorted = sorted(fired, key=lambda r: r.get("priority", 0), reverse=True)
    
    # Select the action from the highest priority rule
    best = fired_sorted[0].get("action", {"decision": "REVIEW", "reason": "No action defined"})
    return best, fired_sorted

# --- 2. SCHOLARSHIP RULES CONFIGURATION ---
# (Rules derived from Lab Report Question 2)

DEFAULT_RULES = [
    {
        "name": "Top merit candidate",
        "priority": 100,
        "conditions": [
            ["cgpa", ">=", 3.7],
            ["co_curricular_score", ">=", 80],
            ["family_income", "<=", 8000],
            ["disciplinary_actions", "==", 0]
        ],
        "action": {
            "decision": "AWARD FULL",
            "reason": "Excellent academic & co-curricular performance, with acceptable need"
        }
    },
    {
        "name": "Good candidate partial scholarship",
        "priority": 80,
        "conditions": [
            ["cgpa", ">=", 3.3],
            ["co_curricular_score", ">=", 60],
            ["family_income", "<=", 12000],
            ["disciplinary_actions", "<=", 1]
        ],
        "action": {
            "decision": "AWARD PARTIAL",
            "reason": "Good academic & involvement record with moderate need"
        }
    },
    {
        "name": "Need-based review",
        "priority": 70,
        "conditions": [
            ["cgpa", ">=", 2.5],
            ["family_income", "<=", 4000]
        ],
        "action": {
            "decision": "REVIEW",
            "reason": "High need but borderline academic score"
        }
    },
    {
        "name": "Low CGPA not eligible",
        "priority": 95,
        "conditions": [
            ["cgpa", "<", 2.5]
        ],
        "action": {
            "decision": "REJECT",
            "reason": "CGPA below minimum scholarship requirement"
        }
    },
    {
        "name": "Serious disciplinary record",
        "priority": 90,
        "conditions": [
            ["disciplinary_actions", ">=", 2]
        ],
        "action": {
            "decision": "REJECT",
            "reason": "Too many disciplinary records"
        }
    }
]

# --- 3. STREAMLIT INTERFACE ---

st.set_page_config(page_title="Scholarship Advisory System", layout="wide")
st.title("University Scholarship Advisory System")
st.caption("Rule-Based System for determining scholarship eligibility.")

# Sidebar: Applicant Inputs
with st.sidebar:
    st.header("Applicant Facts")
    
    # Inputs required by Lab Report Question 2
    cgpa = st.number_input("Cumulative GPA (CGPA)", min_value=0.0, max_value=4.0, step=0.01, value=3.5)
    family_income = st.number_input("Monthly Family Income (RM)", min_value=0, step=100, value=5000)
    co_curricular_score = st.number_input("Co-curricular Score (0-100)", min_value=0, max_value=100, step=1, value=75)
    disciplinary_actions = st.number_input("Disciplinary Actions", min_value=0, step=1, value=0)
    
    st.divider()
    
    # JSON Editor for Rules
    st.header("Rules Configuration")
    st.caption("Edit the JSON logic below to change criteria.")
    default_json = json.dumps(DEFAULT_RULES, indent=2)
    rules_text = st.text_area("Edit Rules JSON", value=default_json, height=300)
    
    run_btn = st.button("Evaluate Application", type="primary")

# Create Facts Dictionary
facts = {
    "cgpa": float(cgpa),
    "family_income": float(family_income),
    "co_curricular_score": int(co_curricular_score),
    "disciplinary_actions": int(disciplinary_actions)
}

# Main Area Display
st.subheader("Current Applicant Data")
st.json(facts)

# Parse Rules
try:
    rules = json.loads(rules_text)
    if not isinstance(rules, list):
        st.error("Rules must be a list of dictionaries.")
        rules = DEFAULT_RULES
except Exception as e:
    st.error(f"Invalid JSON format. Using defaults. Error: {e}")
    rules = DEFAULT_RULES

st.divider()

if run_btn:
    # Run the engine
    best_action, fired_rules = run_rules(facts, rules)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Final Decision")
        decision = best_action.get("decision", "REVIEW")
        reason = best_action.get("reason", "Unknown")
        
        # Color coding results
        if decision == "AWARD FULL":
            st.success(f"### {decision}\n{reason}")
        elif decision == "AWARD PARTIAL":
            st.success(f"### {decision}\n{reason}")
        elif decision == "REJECT":
            st.error(f"### {decision}\n{reason}")
        else:
            st.warning(f"### {decision}\n{reason}")
            
    with col2:
        st.subheader("Rule Execution Trace")
        if fired_rules:
            st.write(f"Matched {len(fired_rules)} rule(s). Top priority rule applied.")
            for r in fired_rules:
                with st.expander(f"Matched: {r.get('name')} (Priority: {r.get('priority')})"):
                    st.write(f"Action: {r.get('action')}")
                    st.code(str(r.get('conditions')))
        else:
            st.info("No specific rules matched this profile. Default fallback applied.")
else:
    st.info("Adjust applicant data in the sidebar and click 'Evaluate'.")