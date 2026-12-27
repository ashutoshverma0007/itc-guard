import hashlib
import io
import os
import uuid
from decimal import Decimal
from html import escape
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


def active_theme() -> str:
    try:
        theme_type = st.context.theme.type
        if theme_type in ("light", "dark"):
            return theme_type
    except Exception:
        pass
    return "light"


def read_csv(data):
    return pd.read_csv(io.BytesIO(data), dtype=str, keep_default_na=False, encoding="utf-8-sig")


st.set_page_config(page_title="ITC Guard", layout="wide", initial_sidebar_state="expanded")
st.session_state.setdefault("session", uuid.uuid4().hex)
st.session_state.setdefault("ai_calls", 0)
st.session_state.setdefault("drafts", {})

theme = active_theme()
palette = ui.THEMES[theme]
st.html(ui.page_css(theme))

if toast_msg := st.session_state.pop("toast_msg", None):
    st.toast(toast_msg)

api_key = secret("GEMINI_API_KEY")
ai_left = max(AI_LIMIT - st.session_state.ai_calls, 0)

with st.sidebar:
    st.html(ui.brand_html(theme))
    st.html(ui.section_label("Data", first=True))
    up_books = st.file_uploader("Purchase register (CSV)", type="csv", key="up_books")
    up_portal = st.file_uploader("GSTR-2B (CSV)", type="csv", key="up_portal")
    if st.button("Load sample data (synthetic)", width="stretch"):
        st.session_state.sample = True

    st.html(ui.section_label("Matching"))
    tolerance = st.number_input("Rounding tolerance (Rs)", 0.0, 100.0, 1.0, 0.5)

    st.html(ui.section_label("Session"))
    session_status_slot = st.empty()
    st.html(
        '<div class="ig-sidebar-note">'
        'Switch Light / Dark theme from the top-right menu '
        '(<b>⋮</b> → <b>Settings</b> → <b>Choose app theme</b>).'
        '</div>'
    )


def render_sidebar_status(dataset_label: str, dataset_dot: str, decisions_count: int | None = None):
    ai_value = f"Ready ({ai_left}/{AI_LIMIT})" if api_key else "Templates only"
    ai_dot = palette["colours"]["Matched"] if api_key else palette["text_muted"]
    rows = [
        ("Dataset", dataset_label, dataset_dot),
        ("AI assist", ai_value, ai_dot),
        ("Theme", "Dark" if theme == "dark" else "Light", None),
    ]
    if decisions_count is not None:
        rows.append(("Decisions", str(decisions_count), None))
    session_status_slot.html(ui.sidebar_status(rows))


ai_pill = f"AI ready · {ai_left} left" if api_key else "Standard templates"
subtitle = (
    "Compare your purchase register with GSTR-2B, see GST input tax credit at risk, "
    "and record your decision on each follow-up."
)

if up_books and up_portal:
    books_bytes, portal_bytes = up_books.getvalue(), up_portal.getvalue()
    dataset_label, dataset_dot = "Custom CSV", palette["colours"]["Matched"]
elif up_books or up_portal:
    render_sidebar_status("Partial upload", palette["colours"]["Duplicate"])
    st.html(ui.page_header(subtitle, dataset_label="Waiting for second CSV", ai_label=ai_pill, ai_active=bool(api_key)))
    st.info("Upload both purchase_register.csv and gstr2b.csv to continue.")
    st.html(ui.empty_state())
    st.stop()
elif st.session_state.get("sample"):
    books_bytes = (ROOT / "sample_data/purchase_register.csv").read_bytes()
    portal_bytes = (ROOT / "sample_data/gstr2b.csv").read_bytes()
    dataset_label, dataset_dot = "Sample data", palette["accent"]
else:
    render_sidebar_status("Not loaded", palette["text_muted"])
    st.html(ui.page_header(subtitle, dataset_label="No dataset loaded", ai_label=ai_pill, ai_active=bool(api_key)))
    st.html(ui.empty_state())
    st.stop()

try:
    books, book_errors = m.load(read_csv(books_bytes), "purchase_register.csv")
    portal, portal_errors = m.load(read_csv(portal_bytes), "gstr2b.csv")
except Exception as exc:
    render_sidebar_status("Load error", palette["colours"]["Amount mismatch"])
    st.html(ui.page_header(subtitle, dataset_label="Load error", ai_label=ai_pill, ai_active=bool(api_key)))
    st.error(f"Could not read the files: {exc}")
    st.stop()

results = m.reconcile(books, portal, Decimal(str(tolerance)))
dataset = hashlib.sha256(books_bytes + b"|" + portal_bytes + str(tolerance).encode()).hexdigest()[:16]
exception_count = sum(r["category"] != m.MATCHED for r in results)
log = db.history(DB_PATH, st.session_state.session, dataset)

render_sidebar_status(dataset_label, dataset_dot, decisions_count=len(log))
st.html(ui.page_header(subtitle, dataset_label=dataset_label, ai_label=ai_pill, ai_active=bool(api_key)))

if book_errors or portal_errors:
    skipped_count = len(book_errors) + len(portal_errors)
    st.warning(
        f"{skipped_count} row(s) were left out. Fix them: results may be incomplete, "
        "for example a skipped GSTR-2B row can look like a missing invoice."
    )
    with st.expander(f"View skipped rows ({skipped_count})"):
        st.dataframe(pd.DataFrame(book_errors + portal_errors), hide_index=True, width="stretch")

# Keep exact 4 st.metric order expected by tests/test_agent_and_app.py
t = m.totals(results)
a, b, c, d = st.columns(4)
a.metric("Results", t["invoices"])
b.metric("Exceptions", t["exceptions"])
c.metric("ITC at risk", f"Rs {t['at_risk']:,.2f}")
d.metric("Other amounts to review", f"Rs {t['review']:,.2f}")

st.html('<div style="height:10px"></div>')

frame = m.to_frame(results)
present = sorted(frame["category"].unique())
default_cats = [x for x in present if x != m.MATCHED]

tab_reconcile, tab_review, tab_log = st.tabs([
    f"Reconciliation ({len(results)})",
    f"Exception review ({exception_count})",
    f"Decision log ({len(log)})",
])

with tab_reconcile:
    filter_col, export_col = st.columns([3.2, 1.0], vertical_alignment="bottom")
    with filter_col:
        chosen = st.multiselect("Filter by category", present, default=default_cats)
    with export_col:
        st.download_button(
            "Export all results (CSV)",
            m.safe_csv(frame),
            "itc_guard_results.csv",
            "text/csv",
            width="stretch",
        )

    shown = frame[frame["category"].isin(chosen)]
    st.html(f'<div class="ig-section-meta">Showing {len(shown)} of {len(frame)} records</div>')
    money = ["books_gst", "portal_gst", "itc_at_risk", "review_amount"]
    view = shown.copy()
    for col in money:
        view[col] = view[col].map(lambda v: "" if v is None or pd.isna(v) else f"{v:,.2f}")
    st.dataframe(view, hide_index=True, width="stretch")

exceptions = [r for r in results if r["category"] != m.MATCHED and r["category"] in chosen]

with tab_review:
    if not exceptions:
        st.info("No exceptions match the selected categories. Adjust the filter in the Reconciliation tab to review others.")
    else:
        by_id = {r["id"]: r for r in exceptions}
        rid = st.selectbox(
            "Invoice",
            list(by_id),
            format_func=lambda i: (
                f"{by_id[i]['invoice_no']}  ·  {by_id[i]['supplier_name']}  ·  {by_id[i]['category']}"
            ),
        )
        r = by_id[rid]
        fields = ["supplier_gstin", "invoice_no", "invoice_date", *m.AMOUNTS]

        key = f"{dataset}:{rid}"
        if key not in st.session_state.drafts:
            explanation, message = agent.template(r)
            st.session_state.drafts[key] = (explanation, message, "Standard template")

        left_col, right_col = st.columns([1.05, 1.0], gap="large")

        with left_col:
            st.html(f'<div class="ig-reason-box">{escape(r["reason"])}</div>')
            st.html(ui.comparison_table(fields, r["books"], r["portal"]))

        with right_col:
            explanation, message, source = st.session_state.drafts[key]
            st.html(
                '<div class="ig-panel-header">'
                '<span class="ig-panel-title">Analysis & follow-up</span>'
                f'<span class="ig-source-badge">{escape(source)}</span>'
                '</div>'
            )

            if api_key:
                left_calls = max(AI_LIMIT - st.session_state.ai_calls, 0)
                if st.button(f"Explain with AI ({left_calls} left)", disabled=left_calls <= 0):
                    st.session_state.ai_calls += 1
                    try:
                        with st.spinner("Reading records..."):
                            explanation, message, used = agent.run_agent(
                                agent.gemini_client(api_key),
                                r,
                                results,
                                secret("GEMINI_MODEL", agent.MODEL),
                            )
                        source = "AI · Tools: " + ", ".join(used)
                        st.session_state.drafts[key] = (explanation, message, source)
                        st.session_state.pop(f"msg:{key}", None)
                    except Exception as exc:
                        st.warning(f"AI answer not used: {str(exc)[:200]}")

            st.html(f'<div class="ig-explanation">{escape(explanation)}</div>')
            edited = st.text_area("Follow-up draft (you can edit it)", message, height=165, key=f"msg:{key}")

            made = [x for x in log if x["result_id"] == rid]
            if made:
                st.info(f"Latest decision: {made[-1]['decision']}")

            yes, no = st.columns(2)
            if yes.button("Approve", key=f"approved:{key}", type="primary", width="stretch"):
                db.log_decision(DB_PATH, st.session_state.session, dataset, r, "approved", edited)
                st.session_state.toast_msg = "Decision recorded as approved."
                st.rerun()
            if no.button("Reject", key=f"rejected:{key}", width="stretch"):
                db.log_decision(DB_PATH, st.session_state.session, dataset, r, "rejected", edited)
                st.session_state.toast_msg = "Decision recorded as rejected."
                st.rerun()
            st.caption("Approving only records your decision. Nothing is sent.")

with tab_log:
    if not log:
        st.info("No decisions recorded for this dataset yet. Approve or reject an exception to populate the log.")
    else:
        log_frame = pd.DataFrame(log).drop(columns="result_id")
        meta_col, dl_col = st.columns([3.2, 1.0], vertical_alignment="bottom")
        with meta_col:
            st.html(f'<div class="ig-section-meta">{len(log_frame)} recorded decision(s) in this session</div>')
        with dl_col:
            st.download_button(
                "Export decision log (CSV)",
                m.safe_csv(log_frame),
                "itc_guard_decisions.csv",
                "text/csv",
                width="stretch",
            )
        st.dataframe(log_frame, hide_index=True, width="stretch")
