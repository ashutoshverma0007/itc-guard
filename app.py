import hashlib
import io
import os
import uuid
from decimal import Decimal
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from itcguard import agent, db, ui
from itcguard import matching as m

ROOT = Path(__file__).parent
DB_PATH = str(ROOT / "decisions.db")
AI_LIMIT = 10
load_dotenv(ROOT / ".env")


def secret(name, default=None):
    if os.getenv(name):
        return os.getenv(name)
    try:
        # load_if_toml_exists() stays silent when there is no secrets file
        if st.secrets.load_if_toml_exists():
            return st.secrets.get(name, default)
    except Exception:
        pass
    return default


def read_csv(data):
    return pd.read_csv(io.BytesIO(data), dtype=str, keep_default_na=False, encoding="utf-8-sig")


st.set_page_config(page_title="ITC Guard", layout="wide")
st.session_state.setdefault("session", uuid.uuid4().hex)
st.session_state.setdefault("ai_calls", 0)
st.session_state.setdefault("drafts", {})

st.html(ui.PAGE_CSS)
st.html('<div class="progress"></div>')
if st.session_state.pop("celebrate", False):
    st.html(ui.leaves())
st.title("ITC Guard")
st.write("Compare your purchase register with GSTR-2B, see GST input tax credit at risk, "
         "and record your decision on each follow-up.")

with st.sidebar:
    st.header("Data")
    up_books = st.file_uploader("purchase_register.csv", type="csv")
    up_portal = st.file_uploader("gstr2b.csv", type="csv")
    if st.button("Load sample data (synthetic)", width="stretch"):
        st.session_state.sample = True
    tolerance = st.slider("Rounding tolerance (Rs)", 0.0, 100.0, 1.0, 0.5)

api_key = secret("GEMINI_API_KEY")
if not api_key:
    st.caption("AI explanations are off (no GEMINI_API_KEY). Standard text is used instead.")

if up_books and up_portal:
    books_bytes, portal_bytes = up_books.getvalue(), up_portal.getvalue()
elif up_books or up_portal:
    st.info("Upload both files to continue.")
    st.stop()
elif st.session_state.get("sample"):
    books_bytes = (ROOT / "sample_data/purchase_register.csv").read_bytes()
    portal_bytes = (ROOT / "sample_data/gstr2b.csv").read_bytes()
else:
    st.info("Upload both CSV files, or click **Load sample data (synthetic)**.")
    st.stop()

try:
    books, book_errors = m.load(read_csv(books_bytes), "purchase_register.csv")
    portal, portal_errors = m.load(read_csv(portal_bytes), "gstr2b.csv")
except Exception as exc:
    st.error(f"Could not read the files: {exc}")
    st.stop()

results = m.reconcile(books, portal, Decimal(str(tolerance)))
dataset = hashlib.sha256(books_bytes + b"|" + portal_bytes + str(tolerance).encode()).hexdigest()[:16]

if book_errors or portal_errors:
    st.warning(f"{len(book_errors) + len(portal_errors)} row(s) were left out. Fix them: results may be "
               "incomplete, for example a skipped GSTR-2B row can look like a missing invoice.")
    st.dataframe(pd.DataFrame(book_errors + portal_errors), hide_index=True)

exception_cards = [r for r in results if r["category"] != m.MATCHED]
st.iframe(ui.board(m.totals(results), exception_cards), height=440)

frame = m.to_frame(results)
present = sorted(frame["category"].unique())
chosen = st.multiselect("Filter by category", present, default=[x for x in present if x != m.MATCHED])
shown = frame[frame["category"].isin(chosen)]
money = ["books_gst", "portal_gst", "itc_at_risk", "review_amount"]
view = shown.copy()
for col in money:
    view[col] = view[col].map(lambda v: "" if v is None or pd.isna(v) else f"{v:,.2f}")
st.dataframe(view, hide_index=True, width="stretch")
st.download_button("Export all results (CSV)", m.safe_csv(frame), "itc_guard_results.csv", "text/csv")

exceptions = [r for r in results if r["category"] != m.MATCHED and r["category"] in chosen]
log = db.history(DB_PATH, st.session_state.session, dataset)

if exceptions:
    st.subheader("Review an exception")
    by_id = {r["id"]: r for r in exceptions}
    rid = st.selectbox("Invoice", list(by_id), format_func=lambda i:
                       f"{by_id[i]['invoice_no']} | {by_id[i]['supplier_name']} | {by_id[i]['category']}")
    r = by_id[rid]
    st.write(r["reason"])
    fields = ["supplier_gstin", "invoice_no", "invoice_date", *m.AMOUNTS]
    st.table(pd.DataFrame({
        "field": fields,
        "Purchase register": [str(r["books"][f]) if r["books"] else "-" for f in fields],
        "GSTR-2B": [str(r["portal"][f]) if r["portal"] else "-" for f in fields],
    }).set_index("field"))

    key = f"{dataset}:{rid}"
    if key not in st.session_state.drafts:
        explanation, message = agent.template(r)
        st.session_state.drafts[key] = (explanation, message, "Standard text (no AI)")

    if api_key:
        left = AI_LIMIT - st.session_state.ai_calls
        if st.button(f"Explain with AI ({left} left)", disabled=left <= 0):
            st.session_state.ai_calls += 1
            try:
                with st.spinner("Reading records..."):
                    explanation, message, used = agent.run_agent(
                        agent.gemini_client(api_key), r, results, secret("GEMINI_MODEL", agent.MODEL))
                st.session_state.drafts[key] = (explanation, message, "AI. Tools used: " + ", ".join(used))
                st.session_state.pop(f"msg:{key}", None)
            except Exception as exc:
                st.warning(f"AI answer not used: {str(exc)[:200]}")

    explanation, message, source = st.session_state.drafts[key]
    st.caption(source)
    st.write(explanation.replace("$", "\\$"))
    edited = st.text_area("Follow-up draft (you can edit it)", message, height=180, key=f"msg:{key}")

    made = [x for x in log if x["result_id"] == rid]
    if made:
        st.info(f"Latest decision: {made[-1]['decision']}")
    yes, no = st.columns(2)
    for column, label, decision in ((yes, "Approve", "approved"), (no, "Reject", "rejected")):
        if column.button(label, key=f"{decision}:{key}", width="stretch"):
            db.log_decision(DB_PATH, st.session_state.session, dataset, r, decision, edited)
            st.session_state.celebrate = decision == "approved"
            st.rerun()
    st.caption("Approving only records your decision. Nothing is sent.")

if log:
    st.subheader("Decision log")
    log_frame = pd.DataFrame(log).drop(columns="result_id")
    st.dataframe(log_frame, hide_index=True, width="stretch")
    st.download_button("Export decision log (CSV)", m.safe_csv(log_frame), "itc_guard_decisions.csv", "text/csv")
