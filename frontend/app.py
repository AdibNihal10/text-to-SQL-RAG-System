import pandas as pd
import requests
import streamlit as st

BACKEND_URL = "http://localhost:8000"

ROLE_EXAMPLES = {
    "Doctor": [
        "List all patients assigned to Dr. Sarah Mitchell with their diagnoses.",
        "Show patients with abnormal lab results in the last 3 months.",
        "Which patients currently admitted have severe diagnoses?",
        "What medications did I prescribe most frequently this year?",
        "Show upcoming appointments for Dr. Emily Chen today.",
        "List all patients with Type 2 Diabetes and their latest HbA1c results.",
        "Which of my patients have been readmitted within 30 days?",
    ],
    "Nurse": [
        "List all currently admitted patients and their ward locations.",
        "Which patients in the Cardiac Care Unit have active prescriptions?",
        "Show patients due for discharge today.",
        "List all active prescriptions with dosage and frequency for ward 1.",
        "Which patients have not had lab results recorded this week?",
        "Show all patients admitted to the Emergency Ward right now.",
        "List medications that require prescription and their categories.",
    ],
    "Admin": [
        "How many patients are currently admitted per ward?",
        "What is the total number of appointments per department this month?",
        "Which departments have the most doctors?",
        "Show ward occupancy rates across all wards.",
        "How many admissions were there per month in 2024?",
        "List doctors sorted by years of experience descending.",
        "What is the average number of prescriptions per patient?",
    ],
}


def fetch_schema() -> str:
    try:
        resp = requests.get(f"{BACKEND_URL}/schema", timeout=10)
        resp.raise_for_status()
        return resp.json().get("schema", "")
    except Exception:
        return ""


def call_query(question: str) -> dict:
    try:
        resp = requests.post(
            f"{BACKEND_URL}/query",
            json={"question": question},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return {
            "error": (
                "Cannot reach the backend. "
                "Start it with:  uvicorn backend.main:app --reload"
            )
        }
    except requests.exceptions.HTTPError as exc:
        detail = exc.response.json().get("detail", str(exc))
        return {"error": detail}
    except Exception as exc:
        return {"error": str(exc)}


# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Text-to-SQL Agent",
    page_icon="🗄️",
    layout="wide",
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("👤 Role")
    role = st.radio(
        "Select your role",
        options=["Doctor", "Nurse", "Admin"],
        horizontal=True,
        label_visibility="collapsed",
    )

    st.divider()
    st.header("💡 Example Questions")
    for example in ROLE_EXAMPLES[role]:
        if st.button(example, key=example, use_container_width=True):
            st.session_state["pending_question"] = example

    st.divider()
    st.header("📋 Database Schema")
    schema_text = fetch_schema()
    st.code(schema_text or "Loading…", language="")

# ── Main area ─────────────────────────────────────────────────────────────────
role_icons = {"Doctor": "🩺", "Nurse": "💉", "Admin": "🏥"}
st.title(f"🗄️ Text-to-SQL Agent  {role_icons[role]} {role}")
st.markdown(
    "Ask anything about the hospital database in plain English. "
    "The agent translates your question to SQL, runs it, and explains the results."
)

# Populate text area from example buttons
default_text = st.session_state.pop("pending_question", "")

question = st.text_area(
    "Your question",
    value=default_text,
    placeholder=f"e.g. {ROLE_EXAMPLES[role][0]}",
    height=90,
    label_visibility="collapsed",
)

col_ask, col_clear, _ = st.columns([1, 1, 6])
with col_ask:
    ask = st.button("Ask", type="primary", use_container_width=True)
with col_clear:
    if st.button("Clear", use_container_width=True):
        st.rerun()

# ── Query & results ───────────────────────────────────────────────────────────
if ask:
    if not question.strip():
        st.warning("Please type a question first.")
    else:
        with st.spinner("Agent is thinking…"):
            result = call_query(question.strip())

        if "error" in result:
            st.error(result["error"])
        else:
            st.subheader("Answer")
            st.markdown(result["answer"])

            if result.get("sql_queries"):
                with st.expander("SQL generated", expanded=True):
                    for i, sql in enumerate(result["sql_queries"], 1):
                        if len(result["sql_queries"]) > 1:
                            st.caption(f"Query {i}")
                        st.code(sql, language="sql")

            cols = result.get("columns", [])
            rows = result.get("rows", [])
            if cols and rows:
                st.subheader("Data")
                df = pd.DataFrame(rows, columns=cols)
                st.dataframe(df, width="stretch")
                st.caption(f"{len(rows)} row{'s' if len(rows) != 1 else ''} returned")
            elif cols and not rows:
                st.info("Query returned no rows.")
