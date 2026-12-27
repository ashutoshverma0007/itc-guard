"""Minimal light & dark UI primitives. No matching or business logic here."""
from html import escape

FONTS = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700&display=swap');"
)

THEMES = {
    "light": {
        "bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_subtle": "#F8F9FA",
        "surface_hover": "#F3F4F6",
        "header_bg": "rgba(255, 255, 255, 0.88)",
        "border": "#E5E7EB",
        "border_strong": "#D1D5DB",
        "text": "#111827",
        "text_secondary": "#4B5563",
        "text_muted": "#6B7280",
        "accent": "#0F766E",
        "accent_hover": "#0D655E",
        "accent_text": "#FFFFFF",
        "accent_soft": "rgba(15, 118, 110, 0.09)",
        "focus_ring": "rgba(15, 118, 110, 0.18)",
        "diff_bg": "rgba(185, 28, 28, 0.06)",
        "diff_text": "#991B1B",
        "scrollbar": "#D1D5DB",
        "shadow_subtle": "0 1px 2px rgba(17, 24, 39, 0.04)",
        "shadow_hover": "0 4px 12px -4px rgba(17, 24, 39, 0.09)",
        "colours": {
            "Matched": "#15803D",
            "Amount mismatch": "#B91C1C",
            "Missing in 2B": "#9A3412",
            "Duplicate": "#B45309",
            "Missing in books": "#475569",
            "Tax head mismatch": "#6D28D9",
            "Possible match": "#0F766E",
        },
    },
    "dark": {
        "bg": "#0C0E12",
        "surface": "#12161E",
        "surface_subtle": "#161B24",
        "surface_hover": "#1C222E",
        "header_bg": "rgba(12, 14, 18, 0.88)",
        "border": "#242A35",
        "border_strong": "#333C4B",
        "text": "#ECEEF2",
        "text_secondary": "#B4BCC8",
        "text_muted": "#8A94A6",
        "accent": "#2DD4BF",
        "accent_hover": "#5EEAD4",
        "accent_text": "#0B0F14",
        "accent_soft": "rgba(45, 212, 191, 0.12)",
        "focus_ring": "rgba(45, 212, 191, 0.24)",
        "diff_bg": "rgba(248, 113, 113, 0.10)",
        "diff_text": "#FCA5A5",
        "scrollbar": "#333C4B",
        "shadow_subtle": "0 1px 2px rgba(0, 0, 0, 0.25)",
        "shadow_hover": "0 6px 16px -6px rgba(0, 0, 0, 0.45)",
        "colours": {
            "Matched": "#4ADE80",
            "Amount mismatch": "#F87171",
            "Missing in 2B": "#FB923C",
            "Duplicate": "#FBBF24",
            "Missing in books": "#94A3B8",
            "Tax head mismatch": "#A78BFA",
            "Possible match": "#2DD4BF",
        },
    },
}

# Backwards-compatible default palette export
COLOURS = dict(THEMES["light"]["colours"])


def _palette(theme: str | None) -> dict:
    return THEMES["dark"] if theme == "dark" else THEMES["light"]


def page_css(theme: str = "light") -> str:
    """Return minimal, theme-aware application CSS."""
    t = _palette(theme)
    return f"""<style>{FONTS}
:root {{
  --ig-bg: {t["bg"]};
  --ig-surface: {t["surface"]};
  --ig-subtle: {t["surface_subtle"]};
  --ig-hover: {t["surface_hover"]};
  --ig-header: {t["header_bg"]};
  --ig-border: {t["border"]};
  --ig-border-strong: {t["border_strong"]};
  --ig-text: {t["text"]};
  --ig-text-2: {t["text_secondary"]};
  --ig-muted: {t["text_muted"]};
  --ig-accent: {t["accent"]};
  --ig-accent-hover: {t["accent_hover"]};
  --ig-accent-text: {t["accent_text"]};
  --ig-accent-soft: {t["accent_soft"]};
  --ig-ring: {t["focus_ring"]};
  --ig-diff-bg: {t["diff_bg"]};
  --ig-diff-text: {t["diff_text"]};
  --ig-shadow: {t["shadow_subtle"]};
  --ig-shadow-hover: {t["shadow_hover"]};
}}

html, body, .stApp, .stApp p, .stApp label, .stApp button,
.stApp input, .stApp textarea, [data-testid="stSidebar"] {{
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

/* Tight, balanced main workspace width & spacing */
[data-testid="stMainBlockContainer"] {{
  max-width: 1240px;
  padding-top: 2.2rem;
  padding-bottom: 3rem;
}}

/* Subtle translucent top bar (menu, deploy, sidebar toggle) */
header[data-testid="stHeader"] {{
  background: var(--ig-header);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--ig-border);
}}

/* Minimal sidebar framing */
section[data-testid="stSidebar"] {{
  border-right: 1px solid var(--ig-border);
}}
section[data-testid="stSidebar"] > div:first-child {{
  padding-top: 1.25rem;
}}
section[data-testid="stSidebar"] hr {{
  margin: 0.9rem 0;
  border-color: var(--ig-border);
}}

/* Headings */
.stApp h1, .stApp h2, .stApp h3 {{
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  letter-spacing: -0.02em;
  color: var(--ig-text);
  font-weight: 600;
}}
.stApp h2 {{
  font-size: 1.125rem;
  margin-top: 0.25rem;
}}
.stApp h3 {{
  font-size: 0.95rem;
}}

/* Minimal brand header inside sidebar */
.ig-brand {{
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 2px 2px 14px;
  border-bottom: 1px solid var(--ig-border);
  margin-bottom: 14px;
}}
.ig-logo {{
  width: 32px;
  height: 32px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--ig-accent-soft);
  border: 1px solid var(--ig-border);
  color: var(--ig-accent);
  flex-shrink: 0;
}}
.ig-brand-title {{
  font-size: 0.95rem;
  font-weight: 600;
  letter-spacing: -0.015em;
  color: var(--ig-text);
  line-height: 1.2;
}}
.ig-brand-sub {{
  font-size: 0.72rem;
  color: var(--ig-muted);
  margin-top: 1px;
}}

/* Sidebar menu section labels */
.ig-sec-label {{
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ig-muted);
  margin: 14px 0 6px;
}}
.ig-sec-label.first {{
  margin-top: 2px;
}}

/* Sidebar session status list */
.ig-status-list {{
  display: flex;
  flex-direction: column;
  gap: 0;
  border: 1px solid var(--ig-border);
  border-radius: 8px;
  background: var(--ig-surface);
  overflow: hidden;
}}
.ig-status-row {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  font-size: 0.78rem;
  border-bottom: 1px solid var(--ig-border);
}}
.ig-status-row:last-child {{
  border-bottom: none;
}}
.ig-status-key {{
  color: var(--ig-muted);
}}
.ig-status-val {{
  color: var(--ig-text);
  font-weight: 500;
  font-variant-numeric: tabular-nums;
  text-align: right;
}}
.ig-dot {{
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 999px;
  margin-right: 5px;
  vertical-align: middle;
}}
.ig-sidebar-note {{
  font-size: 0.72rem;
  color: var(--ig-muted);
  line-height: 1.45;
  margin-top: 10px;
}}

/* Top page header */
.ig-header {{
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  padding-bottom: 16px;
  margin-bottom: 16px;
  border-bottom: 1px solid var(--ig-border);
}}
.ig-title {{
  font-size: 1.55rem;
  font-weight: 600;
  letter-spacing: -0.025em;
  color: var(--ig-text);
  margin: 0;
  line-height: 1.2;
}}
.ig-subtitle {{
  font-size: 0.875rem;
  color: var(--ig-text-2);
  margin: 4px 0 0;
  line-height: 1.45;
}}
.ig-pills {{
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}}
.ig-pill {{
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.74rem;
  font-weight: 500;
  color: var(--ig-text-2);
  background: var(--ig-subtle);
  border: 1px solid var(--ig-border);
  border-radius: 999px;
  padding: 4px 10px;
  white-space: nowrap;
}}
.ig-pill.accent {{
  color: var(--ig-accent);
  background: var(--ig-accent-soft);
  border-color: transparent;
}}

/* Onboarding empty state */
.ig-empty {{
  border: 1px solid var(--ig-border);
  border-radius: 12px;
  background: var(--ig-surface);
  padding: 28px 28px 24px;
  margin-top: 8px;
  box-shadow: var(--ig-shadow);
}}
.ig-empty-title {{
  font-size: 1.05rem;
  font-weight: 600;
  letter-spacing: -0.015em;
  color: var(--ig-text);
  margin: 0 0 6px;
}}
.ig-empty-desc {{
  font-size: 0.86rem;
  color: var(--ig-text-2);
  margin: 0 0 22px;
  max-width: 620px;
  line-height: 1.5;
}}
.ig-steps {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 14px;
}}
.ig-step {{
  border: 1px solid var(--ig-border);
  border-radius: 10px;
  background: var(--ig-subtle);
  padding: 14px 16px;
}}
.ig-step-num {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: var(--ig-surface);
  border: 1px solid var(--ig-border);
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--ig-accent);
  margin-bottom: 10px;
}}
.ig-step-title {{
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--ig-text);
  margin-bottom: 4px;
}}
.ig-step-text {{
  font-size: 0.78rem;
  color: var(--ig-muted);
  line-height: 1.45;
}}

/* Section toolbar / subtle labels */
.ig-section-meta {{
  font-size: 0.78rem;
  color: var(--ig-muted);
  margin: 0 0 8px;
}}
.ig-reason-box {{
  border: 1px solid var(--ig-border);
  border-left: 3px solid var(--ig-accent);
  border-radius: 8px;
  background: var(--ig-subtle);
  padding: 10px 14px;
  font-size: 0.84rem;
  color: var(--ig-text);
  line-height: 1.5;
  margin: 8px 0 12px;
}}
.ig-panel-header {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 8px;
}}
.ig-panel-title {{
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--ig-text);
}}
.ig-source-badge {{
  font-size: 0.71rem;
  font-weight: 500;
  color: var(--ig-muted);
  background: var(--ig-subtle);
  border: 1px solid var(--ig-border);
  border-radius: 999px;
  padding: 2px 9px;
}}
.ig-explanation {{
  font-size: 0.84rem;
  line-height: 1.58;
  color: var(--ig-text-2);
  background: var(--ig-subtle);
  border: 1px solid var(--ig-border);
  border-radius: 8px;
  padding: 12px 14px;
  margin-bottom: 12px;
  white-space: pre-wrap;
}}

/* Clean side-by-side invoice comparison table */
.ig-cmp-wrap {{
  border: 1px solid var(--ig-border);
  border-radius: 8px;
  overflow: hidden;
  background: var(--ig-surface);
}}
.ig-cmp {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8rem;
}}
.ig-cmp th {{
  text-align: left;
  font-size: 0.7rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ig-muted);
  background: var(--ig-subtle);
  padding: 9px 12px;
  border-bottom: 1px solid var(--ig-border);
}}
.ig-cmp td {{
  padding: 8px 12px;
  border-bottom: 1px solid var(--ig-border);
  color: var(--ig-text);
  font-variant-numeric: tabular-nums;
  word-break: break-word;
}}
.ig-cmp tr:last-child td {{
  border-bottom: none;
}}
.ig-cmp td.ig-field {{
  color: var(--ig-muted);
  font-weight: 500;
  width: 32%;
}}
.ig-cmp tr.is-diff td {{
  background: var(--ig-diff-bg);
}}
.ig-cmp tr.is-diff td.ig-val {{
  color: var(--ig-diff-text);
  font-weight: 500;
}}
.ig-diff-tag {{
  display: inline-block;
  margin-left: 6px;
  font-size: 0.65rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--ig-diff-text);
  vertical-align: middle;
}}

/* Sleek underline navigation tabs (Linear / Vercel style) */
div[data-testid="stTabs"] [role="tablist"] {{
  gap: 24px;
  border-bottom: 1px solid var(--ig-border);
  padding-bottom: 0;
  margin-bottom: 14px;
}}
div[data-testid="stTabs"] [role="tab"] {{
  background: transparent !important;
  border: none !important;
  padding: 10px 2px 12px !important;
  font-size: 0.86rem;
  font-weight: 500;
  color: var(--ig-muted);
  transition: color 0.15s ease;
}}
div[data-testid="stTabs"] [role="tab"]:hover {{
  color: var(--ig-text);
}}
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {{
  color: var(--ig-text);
  font-weight: 600;
}}
div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{
  background-color: var(--ig-accent) !important;
  height: 2px !important;
}}
div[data-testid="stTabs"] [data-baseweb="tab-border"] {{
  background-color: transparent !important;
}}

/* Minimal crisp buttons */
.stButton button, .stDownloadButton button {{
  border-radius: 7px;
  border: 1px solid var(--ig-border-strong);
  background: var(--ig-surface);
  color: var(--ig-text);
  font-size: 0.82rem;
  font-weight: 500;
  padding: 0.42rem 0.9rem;
  box-shadow: var(--ig-shadow);
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease;
}}
.stButton button:hover, .stDownloadButton button:hover {{
  background: var(--ig-hover);
  border-color: var(--ig-border-strong);
  color: var(--ig-text);
  box-shadow: var(--ig-shadow-hover);
}}
.stButton button:focus-visible, .stDownloadButton button:focus-visible {{
  outline: none;
  box-shadow: 0 0 0 3px var(--ig-ring);
}}
.stButton button[kind="primary"] {{
  background: var(--ig-accent);
  border-color: var(--ig-accent);
  color: var(--ig-accent-text);
}}
.stButton button[kind="primary"]:hover {{
  background: var(--ig-accent-hover);
  border-color: var(--ig-accent-hover);
  color: var(--ig-accent-text);
}}
.stButton button:disabled, .stDownloadButton button:disabled {{
  opacity: 0.45;
  box-shadow: none;
}}

/* Compact, crisp file uploader in sidebar */
[data-testid="stFileUploader"] section {{
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px dashed var(--ig-border-strong);
  background: var(--ig-surface);
}}
[data-testid="stFileUploader"] section:hover {{
  border-color: var(--ig-accent);
}}
[data-testid="stFileUploader"] label p {{
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--ig-text-2);
}}

/* Clean data tables, KPI cards & inputs */
div[data-testid="stMetric"] {{
  background: var(--ig-surface);
  border: 1px solid var(--ig-border);
  border-radius: 10px;
  padding: 14px 16px;
  box-shadow: var(--ig-shadow);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}}
div[data-testid="stMetric"]:hover {{
  border-color: var(--ig-border-strong);
  box-shadow: var(--ig-shadow-hover);
}}
div[data-testid="stMetricLabel"] p {{
  font-size: 0.7rem !important;
  font-weight: 600 !important;
  text-transform: uppercase;
  letter-spacing: 0.055em;
  color: var(--ig-muted) !important;
  margin-bottom: 4px !important;
}}
div[data-testid="stMetricValue"] {{
  font-size: 1.48rem !important;
  font-weight: 600 !important;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  color: var(--ig-text) !important;
}}
div[data-testid="stDataFrame"] {{
  border: 1px solid var(--ig-border);
  border-radius: 8px;
  overflow: hidden;
}}
[data-testid="stExpander"] details {{
  border: 1px solid var(--ig-border);
  border-radius: 8px;
  background: var(--ig-surface);
}}
[data-testid="stNumberInput"] > div > div,
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {{
  border-radius: 7px !important;
  border-color: var(--ig-border-strong) !important;
}}
.stApp textarea, .stApp input {{
  border-radius: 7px !important;
  font-size: 0.84rem !important;
}}
.stApp textarea:focus, .stApp input:focus {{
  box-shadow: 0 0 0 3px var(--ig-ring) !important;
  border-color: var(--ig-accent) !important;
}}

/* Subtle bordered container tweak */
[data-testid="stVerticalBlockBorderWrapper"] {{
  border-color: var(--ig-border) !important;
  border-radius: 10px !important;
}}

/* Quiet alerts */
[data-testid="stAlert"] {{
  border-radius: 8px;
  font-size: 0.84rem;
}}

@media (prefers-reduced-motion: reduce) {{
  .stApp * {{
    animation: none !important;
    transition: none !important;
  }}
}}
</style>"""


# Backwards-compatible CSS export
PAGE_CSS = page_css("light")


def leaves() -> str:
    """Deprecated decorative helper kept for API compatibility (minimal UI uses toast feedback)."""
    return ""


def brand_html(theme: str = "light") -> str:
    """Compact brand mark and title for the sidebar menu header."""
    del theme  # styled via active CSS variables
    return (
        '<div class="ig-brand">'
        '<div class="ig-logo" aria-hidden="true">'
        '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 3l7 3v6c0 4.5-3 7.9-7 9-4-1.1-7-4.5-7-9V6l7-3z"/>'
        '<path d="M9 12l2 2 4-4"/>'
        '</svg></div>'
        '<div><div class="ig-brand-title">ITC Guard</div>'
        '<div class="ig-brand-sub">GSTR-2B Reconciliation</div></div>'
        '</div>'
    )


def section_label(text: str, first: bool = False) -> str:
    """Minimal uppercase section heading for the sidebar menu."""
    cls = "ig-sec-label first" if first else "ig-sec-label"
    return f'<div class="{cls}">{escape(text)}</div>'


def sidebar_status(rows: list[tuple[str, str, str | None]]) -> str:
    """Render compact key/value status rows. Each row is (label, value, optional_dot_color)."""
    items = []
    for label, value, dot in rows:
        dot_html = f'<span class="ig-dot" style="background:{escape(dot)}"></span>' if dot else ""
        items.append(
            f'<div class="ig-status-row">'
            f'<span class="ig-status-key">{escape(label)}</span>'
            f'<span class="ig-status-val">{dot_html}{escape(value)}</span>'
            f'</div>'
        )
    return f'<div class="ig-status-list">{"".join(items)}</div>'


def page_header(
    subtitle: str,
    dataset_label: str | None = None,
    ai_label: str | None = None,
    ai_active: bool = False,
) -> str:
    """Minimal main header bar with compact status pills."""
    pills = []
    if dataset_label:
        pills.append(f'<span class="ig-pill">{escape(dataset_label)}</span>')
    if ai_label:
        cls = "ig-pill accent" if ai_active else "ig-pill"
        pills.append(f'<span class="{cls}">{escape(ai_label)}</span>')
    pills_html = f'<div class="ig-pills">{"".join(pills)}</div>' if pills else ""
    return (
        f'<div class="ig-header">'
        f'<div><h1 class="ig-title">ITC Guard</h1>'
        f'<p class="ig-subtitle">{escape(subtitle)}</p></div>'
        f'{pills_html}</div>'
    )


def empty_state() -> str:
    """Minimal onboarding state before CSV files are loaded."""
    return (
        '<div class="ig-empty">'
        '<div class="ig-empty-title">Start a reconciliation</div>'
        '<p class="ig-empty-desc">'
        'Upload your purchase register and GSTR-2B CSV exports from the sidebar menu, '
        'or load the synthetic sample dataset to explore the workflow.'
        '</p>'
        '<div class="ig-steps">'
        '<div class="ig-step">'
        '<div class="ig-step-num">1</div>'
        '<div class="ig-step-title">Import CSV files</div>'
        '<div class="ig-step-text">Add both <b>purchase_register.csv</b> and <b>gstr2b.csv</b> in the Data menu.</div>'
        '</div>'
        '<div class="ig-step">'
        '<div class="ig-step-num">2</div>'
        '<div class="ig-step-title">Inspect exceptions</div>'
        '<div class="ig-step-text">Review GST input tax credit at risk, filter mismatches, and inspect line items.</div>'
        '</div>'
        '<div class="ig-step">'
        '<div class="ig-step-num">3</div>'
        '<div class="ig-step-title">Log decisions</div>'
        '<div class="ig-step-text">Refine follow-up drafts and record approve or reject decisions for export.</div>'
        '</div>'
        '</div></div>'
    )


_FIELD_LABELS = {
    "supplier_gstin": "Supplier GSTIN",
    "invoice_no": "Invoice no.",
    "invoice_date": "Invoice date",
    "taxable_value": "Taxable value",
    "igst": "IGST",
    "cgst": "CGST",
    "sgst": "SGST",
}


def comparison_table(fields: list[str], books: dict | None, portal: dict | None) -> str:
    """Minimal side-by-side field comparison highlighting differences cleanly."""
    rows_html = []
    for field in fields:
        b_val = str(books.get(field)) if books and books.get(field) is not None else "—"
        p_val = str(portal.get(field)) if portal and portal.get(field) is not None else "—"
        is_diff = bool(books and portal and b_val != p_val) or (books is None) != (portal is None)
        tr_cls = ' class="is-diff"' if is_diff else ""
        label = _FIELD_LABELS.get(field, field.replace("_", " ").title())
        tag = '<span class="ig-diff-tag">Diff</span>' if is_diff else ""
        rows_html.append(
            f'<tr{tr_cls}>'
            f'<td class="ig-field">{escape(label)}{tag}</td>'
            f'<td class="ig-val">{escape(b_val)}</td>'
            f'<td class="ig-val">{escape(p_val)}</td>'
            f'</tr>'
        )
    return (
        '<div class="ig-cmp-wrap"><table class="ig-cmp">'
        '<thead><tr><th>Field</th><th>Purchase register</th><th>GSTR-2B</th></tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody></table></div>'
    )


def _money(value) -> str:
    return "Not found" if value is None else f"Rs {value:,.2f}"


def board(totals: dict, exceptions: list[dict], theme: str = "light") -> str:
    """Minimal KPI strip plus a horizontal row of interactive exception cards."""
    t = _palette(theme)
    colours = t["colours"]

    stats = [
        ("Results", totals["invoices"], 0, None),
        ("Exceptions", totals["exceptions"], 0, colours["Amount mismatch"] if totals["exceptions"] else colours["Matched"]),
        ("ITC at risk (Rs)", totals["at_risk"], 2, colours["Missing in 2B"] if float(totals["at_risk"]) > 0 else colours["Matched"]),
        ("Other to review (Rs)", totals["review"], 2, None),
    ]
    tile_items = []
    for label, value, places, dot in stats:
        dot_html = f'<span class="dot" style="background:{escape(dot)}"></span>' if dot else ""
        tile_items.append(
            f'<div class="tile">'
            f'<small>{dot_html}{escape(label)}</small>'
            f'<b data-to="{value}" data-dp="{places}">{value:,.{places}f}</b>'
            f'</div>'
        )
    tiles = "".join(tile_items)

    cards = "".join(
        f'<div class="card" tabindex="0" role="button" aria-label="Toggle details for {escape(r["invoice_no"])}" '
        f'style="--c:{colours.get(r["category"], t["text_muted"])}">'
        f'<div class="inner">'
        f'<div class="face front">'
        f'<div class="cat"><span class="dot" style="background:var(--c)"></span>{escape(r["category"])}</div>'
        f'<h3>{escape(r["invoice_no"])}</h3>'
        f'<p class="supplier">{escape(r["supplier_name"])}</p>'
        f'<div class="metric"><b>{_money(r["itc_at_risk"])}</b><span>at risk</span></div>'
        f'</div>'
        f'<div class="face back">'
        f'<div class="cat"><span class="dot" style="background:var(--c)"></span>{escape(r["category"])}</div>'
        f'<p class="reason">{escape(r["reason"])}</p>'
        f'<div class="kv">'
        f'<div><span>Books GST</span><strong>{_money(r["books_gst"])}</strong></div>'
        f'<div><span>GSTR-2B GST</span><strong>{_money(r["portal_gst"])}</strong></div>'
        f'</div>'
        f'</div>'
        f'</div></div>'
        for r in exceptions[:60]
    )

    count_label = f"{len(exceptions)} open" if exceptions else "0 open"
    if not cards:
        rail_section = '<div class="empty-rail">All records matched — no exceptions to review.</div>'
    else:
        hint = "Drag to scroll · Click card for details"
        if len(exceptions) > 60:
            hint = f"Showing first 60 of {len(exceptions)} · Full list in Reconciliation tab"
        rail_section = (
            f'<div class="bar">'
            f'<div class="bar-left"><span class="bar-title">Exceptions</span>'
            f'<span class="count">{escape(count_label)}</span></div>'
            f'<span class="hint">{escape(hint)}</span>'
            f'</div>'
            f'<div class="rail">{cards}</div>'
        )

    return f"""<!doctype html><meta charset="utf-8"><style>{FONTS}
* {{ box-sizing: border-box; margin: 0; }}
html, body {{
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: transparent;
  color: {t["text"]};
  overflow: hidden;
  -webkit-font-smoothing: antialiased;
}}
.tiles {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
  padding: 2px 1px 0;
}}
.tile {{
  background: {t["surface"]};
  border: 1px solid {t["border"]};
  border-radius: 10px;
  padding: 14px 16px;
  box-shadow: {t["shadow_subtle"]};
}}
.tile small {{
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.055em;
  color: {t["text_muted"]};
  margin-bottom: 6px;
}}
.tile b {{
  font-size: 24px;
  font-weight: 600;
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
  color: {t["text"]};
}}
.dot {{
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 999px;
  flex-shrink: 0;
}}
.bar {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin: 18px 2px 8px;
}}
.bar-left {{
  display: flex;
  align-items: center;
  gap: 8px;
}}
.bar-title {{
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: {t["text_muted"]};
}}
.count {{
  font-size: 11px;
  font-weight: 500;
  color: {t["text_secondary"]};
  background: {t["surface_subtle"]};
  border: 1px solid {t["border"]};
  border-radius: 999px;
  padding: 1px 8px;
  font-variant-numeric: tabular-nums;
}}
.hint {{
  font-size: 11.5px;
  color: {t["text_muted"]};
}}
.empty-rail {{
  margin-top: 14px;
  padding: 14px 16px;
  border: 1px dashed {t["border_strong"]};
  border-radius: 10px;
  background: {t["surface_subtle"]};
  color: {t["text_muted"]};
  font-size: 12.5px;
  text-align: center;
}}
.rail {{
  display: flex;
  gap: 12px;
  overflow-x: auto;
  padding: 2px 2px 10px;
  cursor: grab;
  user-select: none;
  scrollbar-width: thin;
  scrollbar-color: {t["scrollbar"]} transparent;
}}
.rail.drag {{ cursor: grabbing; }}
.card {{
  flex: 0 0 236px;
  height: 158px;
  perspective: 900px;
  cursor: pointer;
  outline: none;
}}
.card:focus-visible .face {{
  box-shadow: 0 0 0 2px {t["accent"]};
}}
.inner {{
  position: relative;
  width: 100%;
  height: 100%;
  transform-style: preserve-3d;
  transition: transform 0.36s cubic-bezier(0.22, 1, 0.36, 1);
}}
.card.flip .inner {{
  transform: rotateY(180deg);
}}
.face {{
  position: absolute;
  inset: 0;
  backface-visibility: hidden;
  display: flex;
  flex-direction: column;
  background: {t["surface"]};
  border: 1px solid {t["border"]};
  border-top: 2px solid var(--c);
  border-radius: 10px;
  padding: 13px 14px;
  box-shadow: {t["shadow_subtle"]};
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}}
.card:hover .face {{
  border-color: {t["border_strong"]};
  border-top-color: var(--c);
  box-shadow: {t["shadow_hover"]};
}}
.cat {{
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 10.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.055em;
  color: var(--c);
}}
.front h3 {{
  font-size: 14.5px;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: {t["text"]};
  margin: 8px 0 3px;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.supplier {{
  font-size: 12px;
  color: {t["text_muted"]};
  line-height: 1.35;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}}
.metric {{
  margin-top: auto;
  padding-top: 10px;
  border-top: 1px solid {t["border"]};
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px;
}}
.metric b {{
  font-size: 15px;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: {t["text"]};
}}
.metric span {{
  font-size: 11px;
  color: {t["text_muted"]};
}}
.back {{
  transform: rotateY(180deg);
  background: {t["surface_subtle"]};
}}
.reason {{
  font-size: 11.5px;
  color: {t["text_secondary"]};
  line-height: 1.42;
  margin-top: 7px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}}
.kv {{
  margin-top: auto;
  padding-top: 8px;
  border-top: 1px solid {t["border"]};
  display: flex;
  flex-direction: column;
  gap: 3px;
  font-size: 11.5px;
}}
.kv div {{
  display: flex;
  justify-content: space-between;
  gap: 8px;
}}
.kv span {{ color: {t["text_muted"]}; }}
.kv strong {{
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: {t["text"]};
}}
@media (prefers-reduced-motion: reduce) {{
  * {{ animation: none !important; transition: none !important; }}
}}
</style>
<div class="tiles">{tiles}</div>{rail_section}
<script>
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('[data-to]').forEach(el => {{
  if (calm) return;
  const to = +el.dataset.to, dp = +el.dataset.dp;
  let start;
  const step = ts => {{
    start ??= ts;
    const k = Math.min((ts - start) / 550, 1);
    const eased = 1 - Math.pow(1 - k, 3);
    el.textContent = (to * eased).toLocaleString('en-US', {{ minimumFractionDigits: dp, maximumFractionDigits: dp }});
    if (k < 1) requestAnimationFrame(step);
  }};
  requestAnimationFrame(step);
}});
const rail = document.querySelector('.rail');
if (rail) {{
  let down = false, startX = 0, startLeft = 0, moved = 0;
  rail.addEventListener('pointerdown', e => {{
    if (e.pointerType !== 'mouse') {{ moved = 0; return; }}
    down = true; startX = e.clientX; startLeft = rail.scrollLeft; moved = 0;
  }});
  addEventListener('pointermove', e => {{
    if (!down) return;
    moved = Math.abs(e.clientX - startX);
    if (moved > 4) rail.classList.add('drag');
    rail.scrollLeft = startLeft - (e.clientX - startX);
  }});
  addEventListener('pointerup', () => {{
    down = false;
    rail.classList.remove('drag');
  }});
  document.querySelectorAll('.card').forEach(card => {{
    card.addEventListener('click', () => {{ if (moved < 5) card.classList.toggle('flip'); }});
    card.addEventListener('keydown', e => {{
      if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); card.classList.toggle('flip'); }}
    }});
  }});
}}
</script>"""
