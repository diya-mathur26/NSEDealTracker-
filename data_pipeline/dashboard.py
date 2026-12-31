from __future__ import annotations

from dataclasses import replace
from html import escape
from pathlib import Path
import sys
from typing import Iterable

from html import escape

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================================
# NSEDealTracker | Executive M&A Intelligence Terminal
# All figures are sourced from the project's own CSV outputs or DCF engine.
# Missing inputs remain unavailable; no financial values are fabricated.
# ============================================================================

DATA_DIR = Path(__file__).resolve().parent
ROOT = DATA_DIR.parent
sys.path.insert(0, str(DATA_DIR))

from dcf_engine import CASES, solve_implied_growth, sensitivity_grid  # noqa: E402

CACHE = ROOT / "cache"
DEAL_FILE = DATA_DIR / "deal_terms.csv"
CALCULATED_FILE = CACHE / "deal_terms_calculated.csv"
REVERSE_DCF_FILE = CACHE / "reverse_dcf.csv"
VERIFY_FILE = CACHE / "input_verification_report.csv"
PROMISE_TIMELINE_FILE = CACHE / "promise_timeline.csv"
PROMISE_LEDGER_FILE = CACHE / "promise_table.csv"
SYNERGY_FILE = CACHE / "synergy_realization.csv"
PRICE_TEST_FILE = CACHE / "price_test.csv"
SENSITIVITY_FILE = CACHE / "sensitivity.csv"
PEER_FILE = CACHE / "peer_control.csv"
POST_CLOSE_CANDIDATES = [
    CACHE / "post_close_tracker_flagship.csv",
    CACHE / "post_close_tracker.csv",
    CACHE / "post_close_tracker_compset.csv",
]

st.set_page_config(
    page_title="The Price of Growth | NSEDealTracker",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------- DESIGN SYSTEM -----------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600;700;800&display=swap');
:root {
  --bg: #0B0615;
  --bg-soft: #12091F;
  --panel: #1B102B;
  --panel-raised: #241438;
  --line: #4A3268;
  --line-soft: #332145;
  --text: #F7F2FC;
  --muted: #C8B9DA;
  --subtle: #A08CB8;
  --accent: #C084FC;
  --accent-strong: #9B5DE5;
  --teal: #55C7B5;
  --gold: #E4B96F;
  --red: #E18A9A;
  --neutral: #9290A8;
}
html, body, [class*="css"] { font-family: Inter, Arial, sans-serif; }
.stApp {
  background:
    radial-gradient(ellipse 78% 46% at 82% -9%, rgba(132, 54, 204, .34) 0%, rgba(101, 43, 159, .15) 34%, transparent 68%),
    radial-gradient(ellipse 46% 40% at 3% 82%, rgba(105, 45, 164, .22) 0%, transparent 70%),
    radial-gradient(ellipse 35% 28% at 100% 52%, rgba(88, 34, 139, .13) 0%, transparent 72%),
    linear-gradient(135deg, #100719 0%, #160A25 46%, #0A0612 100%);
  color: var(--text);
}
.block-container { max-width: 1540px; padding: 1.2rem 2.0rem 3.2rem; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
h1, h2, h3, h4 { color: var(--text); font-family: Inter, Arial, sans-serif; letter-spacing: -.025em; }
p, li, label { color: var(--muted); }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(17, 8, 29, .98) 0%, rgba(13, 7, 23, .98) 100%);
  border-right: 1px solid rgba(174, 126, 219, .25);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.2rem; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  padding: 8px 10px; border-radius: 6px; color: #C5BCD3;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: rgba(180,154,232,.09); }
[data-testid="stMetric"] {
  background: linear-gradient(145deg, rgba(48, 27, 72, .94) 0%, rgba(24, 14, 39, .98) 100%);
  border: 1px solid rgba(181, 129, 230, .34); border-left: 3px solid #B66AEE;
  border-radius: 9px; padding: 14px 16px; min-height: 96px;
  box-shadow: 0 8px 24px rgba(4, 2, 12, .20);
}
[data-testid="stMetricLabel"] { color: #D2C4E4; font-size: .75rem; font-weight: 600; }
[data-testid="stMetricValue"] { color: #FCF9FF; font-family: 'Source Sans', 'Source Sans Pro', Arial, sans-serif; font-size: 1.72rem; }
[data-testid="stMetricDelta"] { font-family: 'Source Sans', 'Source Sans Pro', Arial, sans-serif; }
[data-testid="stTabs"] button { color: #C2B8D1; font-weight: 600; }
[data-testid="stTabs"] button[aria-selected="true"] { color: #E0D2F7; border-bottom-color: var(--accent); }
div[data-baseweb="select"] > div { background: #211832; border-color: #4A3B5D; }
.stButton > button {
  background: #2A203B; color: #F0EAF7; border: 1px solid #57466F;
  border-radius: 6px; font-weight: 600;
}
.stButton > button:hover { background: #37294D; color: #FFFFFF; border-color: #8C78AC; }
hr { border-color: var(--line-soft); }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 7px; }
.stPlotlyChart {
  border: 1px solid #342744; border-radius: 8px; padding: 2px;
  background: rgba(23,17,39,.72); box-shadow: none;
}
.eyebrow { color: #C2A9ED; font: 500 .76rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; letter-spacing: .14em; text-transform: uppercase; margin-bottom: .42rem; }
.hero { padding: 1.12rem 0 1.15rem; border-bottom: 1px solid #3B2D50; margin-bottom: 1.28rem; }
.hero-title { color: #F6F2F9; font: 400 clamp(2.35rem, 4.3vw, 3.8rem)/1.04 'DM Serif Display', Georgia, serif; letter-spacing: -.025em; margin: .14rem 0 .46rem; }
.hero-title span { color: #B99BEA; }
.hero-sub { color: #C4BBD2; max-width: 1020px; font-size: .92rem; line-height: 1.58; margin-bottom: .78rem; }
.hero-meta { color: #A294B7; font: 500 .76rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; letter-spacing: .10em; text-transform: uppercase; }
.panel { background: linear-gradient(150deg, #1B142B 0%, #171127 100%); border: 1px solid #3B2D50; border-radius: 8px; padding: 1rem 1.1rem; margin-bottom: .8rem; box-shadow: none; }
.panel-title { color: #F0EBF6; font: 600 .94rem Inter, Arial, sans-serif; margin-bottom: .38rem; }
.panel-sub { color: #C0B6D0; font-size: .80rem; line-height: 1.58; }
.section-heading { font: 650 1.13rem Inter, Arial, sans-serif; color: #F0EBF6; letter-spacing: -.025em; margin: .92rem 0 .22rem; }
.section-description { color: #B6ABC7; font-size: .81rem; margin-bottom: .76rem; line-height: 1.5; }
.pill { display: inline-block; padding: 4px 8px; border-radius: 4px; font: 600 .76rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; letter-spacing: .035em; border: 1px solid transparent; }
.pill-good { color: #B3D0C7; background: rgba(126,170,160,.10); border-color: rgba(126,170,160,.26); }
.pill-warn { color: #E0C99E; background: rgba(198,168,120,.10); border-color: rgba(198,168,120,.25); }
.pill-risk { color: #DCAAB0; background: rgba(199,131,141,.10); border-color: rgba(199,131,141,.25); }
.pill-neutral { color: #D0C2E8; background: rgba(180,154,232,.09); border-color: rgba(180,154,232,.23); }
.quote { font-size: .85rem; border-left: 2px solid #A98DDA; background: rgba(180,154,232,.06); padding: .82rem 1rem; border-radius: 0 6px 6px 0; color: #E1D9EA; line-height: 1.6; margin: .76rem 0; }
.sidebar-brand { font: 700 1.23rem Inter, Arial, sans-serif; color: #F4F0F8; letter-spacing: -.035em; }
.sidebar-brand span { color: #B99BEA; }
.sidebar-caption { color: #A294B7; font: 500 .76rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; letter-spacing: .10em; text-transform: uppercase; }
.footer { color: #8D819F; border-top: 1px solid var(--line-soft); padding-top: .8rem; margin-top: 1.4rem; font: 500 .76rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; letter-spacing: .05em; }
div[data-testid="stAlert"] { background: #211832; border: 1px solid #514065; color: #E7DFEF; }
[data-testid="stExpander"] { background: #171127; border: 1px solid #382B4B; border-radius: 7px; }
[data-testid="stExpander"] summary { color: #E7DFEF; }
.deal-card {
  background: linear-gradient(145deg, rgba(42, 24, 63, .94), rgba(19, 12, 31, .97));
  border: 1px solid rgba(166, 115, 213, .30); border-radius: 9px;
  padding: 15px 16px 14px; min-height: 188px; margin-bottom: 12px;
  box-shadow: 0 8px 22px rgba(3, 1, 10, .16);
}
.deal-card-head { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:11px; }
.deal-card-title { color:#F4EEF9; font:600 .93rem Inter,Arial,sans-serif; line-height:1.35; }
.deal-card-status { color:#E6D4F7; background:rgba(174,106,220,.12); border:1px solid rgba(174,106,220,.30); border-radius:4px; padding:3px 6px; font:600 .76rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; white-space:nowrap; }
.deal-card-status.good { color:#A8E0D3; background:rgba(85,199,181,.10); border-color:rgba(85,199,181,.28); }
.deal-card-status.warn { color:#F0D09A; background:rgba(228,185,111,.10); border-color:rgba(228,185,111,.27); }
.deal-card-status.risk { color:#F0AAB7; background:rgba(225,138,154,.10); border-color:rgba(225,138,154,.27); }
.deal-card-grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin:10px 0; }
.deal-card-label { color:#A997BD; font:500 .76rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; letter-spacing:.07em; text-transform:uppercase; }
.deal-card-value { color:#F3EDF9; font:600 .88rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; margin-top:3px; }
.deal-card-note { color:#BBAECD; font-size:.76rem; line-height:1.45; border-top:1px solid rgba(166,115,213,.18); padding-top:9px; margin-top:8px; }
.takeaway-row { display:flex; gap:12px; padding:12px 0; border-bottom:1px solid rgba(174,126,219,.19); }
.takeaway-row:last-child { border-bottom:0; }
.takeaway-num { flex:0 0 34px; height:34px; display:flex; align-items:center; justify-content:center; border-radius:7px; color:#F6EFFF; background:linear-gradient(145deg,rgba(152,80,211,.38),rgba(82,45,123,.26)); border:1px solid rgba(189,135,236,.32); font:600 .83rem 'Source Sans', 'Source Sans Pro', Arial, sans-serif; }
.takeaway-title { color:#F4EEF9; font-weight:700; font-size:.84rem; margin-bottom:3px; }
.takeaway-text { color:#C1B3D2; font-size:.75rem; line-height:1.48; }
.small-caveat { color:#A997BD; font-size:.76rem; line-height:1.48; margin-top:.35rem; }
[data-testid="stMetricValue"] { font-size: 1.4rem; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { overflow: visible !important; text-overflow: clip !important; white-space: normal !important; overflow-wrap: anywhere; }
[data-testid="stMetricLabel"] p { white-space: normal; }
</style>
""",
    unsafe_allow_html=True,
)

# -------------------------------- DATA HELPERS ------------------------------
@st.cache_data(show_spinner=False)
def read_csv(path_string: str) -> pd.DataFrame:
    path = Path(path_string)
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except (OSError, pd.errors.ParserError, UnicodeDecodeError):
        return pd.DataFrame()


def first_existing(paths: Iterable[Path]) -> Path | None:
    return next((path for path in paths if path.exists()), None)


def num(value):
    try:
        result = float(value)
        return result if np.isfinite(result) else np.nan
    except (TypeError, ValueError):
        return np.nan


def money(value, decimals=0):
    value = num(value)
    return "N/A" if pd.isna(value) else f"₹{value:,.{decimals}f} cr"


def percent(value, already_pct=False, decimals=1):
    value = num(value)
    if pd.isna(value):
        return "N/A"
    return f"{value if already_pct else value * 100:.{decimals}f}%"


def status_group(value: str) -> str:
    text = str(value).strip().lower()
    if text == "met":
        return "Met"
    if "largely met" in text:
        return "Largely met"
    if "not clearly met" in text:
        return "Mixed / neutral"
    if "not confirmed" in text:
        return "Not confirmed"
    if "not delivered" in text or "missed" in text:
        return "Missed / not delivered"
    if "not testable" in text:
        return "Not testable"
    return "Other / review"


def evidence_group(value: str) -> str:
    text = str(value).strip().lower()
    if text.startswith("yes"):
        return "Verifiable"
    if text.startswith("partly"):
        return "Partly verifiable"
    if text.startswith("no"):
        return "Not independently verifiable"
    return "Unclassified"


def style_chart(fig, height=340, showlegend=True):
    """Readable executive chart styling on the approved deep-plum surface."""
    axis_tick = dict(family="Inter", color="#E4D9F0", size=11)
    axis_title = dict(family="Inter", color="#F1E8FA", size=12)
    axis_common = dict(
        tickfont=axis_tick,
        title=dict(font=axis_title),
        gridcolor="rgba(205,176,232,.17)",
        zerolinecolor="rgba(205,176,232,.31)",
        linecolor="rgba(205,176,232,.43)",
        tickcolor="#C3A9DE",
        automargin=True,
        fixedrange=True,
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color="#E8DFF1", size=11),
        title_font=dict(family="Inter", color="#FBF7FF", size=15),
        height=height,
        margin=dict(l=18, r=28, t=30, b=30),
        showlegend=showlegend,
        colorway=["#B86CF0", "#55C7B5", "#E4B96F", "#E18A9A", "#9D91D8", "#9290A8"],
        legend=dict(
            bgcolor="rgba(23,17,39,.92)",
            bordercolor="rgba(192,182,208,.20)",
            borderwidth=1,
            font=dict(family="Inter", color="#DED6E7", size=10),
        ),
        xaxis=axis_common,
        yaxis=axis_common,
        hoverlabel=dict(
            bgcolor="#211832",
            bordercolor="#746188",
            font=dict(family="Inter", color="#FFFFFF", size=11),
        ),
    )
    return fig


def distribution_chart(labels, values, colors=None, centre_text=None, height=245):
    """Compact horizontal count chart; uses only supplied or observed counts."""
    rows = pd.DataFrame({"Category": list(labels), "Count": list(values)})
    rows["Count"] = pd.to_numeric(rows["Count"], errors="coerce").fillna(0)
    if rows.empty:
        fig = go.Figure()
        fig.add_annotation(text="No evidence rows available", x=.5, y=.5, xref="paper", yref="paper", showarrow=False, font=dict(color="#C0B6D0"))
        fig.update_layout(height=height)
        return style_chart(fig, height, False)
    # Keep input order so displayed category/status order is stable and interpretable.
    palette = list(colors) if colors is not None else ["#B76AEF"] * len(rows)
    if len(palette) < len(rows):
        palette += ["#9299AA"] * (len(rows) - len(palette))
    fig = go.Figure(go.Bar(
        x=rows["Count"], y=rows["Category"], orientation="h",
        marker=dict(color=palette[:len(rows)], line=dict(width=0)),
        text=rows["Count"].astype(int).astype(str), textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>%{x} item(s)<extra></extra>",
    ))
    fig.update_layout(showlegend=False, height=height, bargap=.40, xaxis_title="Number of records", yaxis_title="")
    fig.update_xaxes(rangemode="tozero", dtick=1)
    return style_chart(fig, height, False)


PROMISE_COLOURS = {
    "Met": "#4FD1BD", "Largely met": "#8CCFB6", "Mixed / neutral": "#E8BC6A",
    "Not confirmed": "#B3A4D6", "Missed / not delivered": "#F0839A",
    "Not testable": "#8D889F", "Other / review": "#9290A8",
}


def promise_tiles(df):
    """One tile per promise, coloured by outcome. Wraps to one column on phones."""
    order = list(PROMISE_COLOURS)
    rows = sorted(df.to_dict("records"), key=lambda r: order.index(r.get("status_group", "Other / review")))
    html_out = '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:10px;margin:.4rem 0 1rem">'
    for r in rows:
        group = r.get("status_group", "Other / review")
        colour = PROMISE_COLOURS[group]
        html_out += (
            f'<div style="background:{colour}17;border:1px solid {colour}55;border-top:3px solid {colour};border-radius:12px;padding:12px">'
            f'<div style="color:{colour};font-size:.76rem;font-weight:700;letter-spacing:.07em;text-transform:uppercase">{escape(group)}</div>'
            f'<div style="color:#fff;font-weight:700;margin:5px 0 3px;font-size:.9rem">{escape(str(r.get("deal", "")))}</div>'
            f'<div style="color:#CFC5DC;font-size:.78rem;line-height:1.35">{escape(str(r.get("promise", "")))}</div></div>'
        )
    st.markdown(html_out + "</div>", unsafe_allow_html=True)


def safe_table(df: pd.DataFrame, height=None):
    """Render every dashboard table without passing an invalid None height."""
    if df is None or df.empty:
        st.info("No output is available yet. Run the relevant project pipeline to populate this section.")
        return

    df = df.copy()
    for col in df.columns:
        if "return" in str(col).lower() and pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].map(lambda v: "n/a" if pd.isna(v) else f"{v:+.1%}")
        elif df[col].isna().any():
            df[col] = df[col].map(lambda v: "n/a" if pd.isna(v) else str(v))
        elif pd.api.types.is_float_dtype(df[col]):
            df[col] = df[col].round(2)
    df.columns = [str(c).replace("_", " ").strip().capitalize() if "_" in str(c) else c for c in df.columns]

    table_kwargs = {
        "width": "stretch",
        "hide_index": True,
    }
    # Streamlit only accepts a positive integer, "stretch", or "content".
    # Omitting height uses Streamlit's default and avoids InvalidHeightError.
    if isinstance(height, int) and height > 0:
        table_kwargs["height"] = height

    st.dataframe(df, **table_kwargs)


def solve_case(case, target_margin=None, wacc=None, sales_to_capital=None):
    return solve_implied_growth(
        case.ev_cr,
        revenue=case.revenue_cr,
        start_margin=case.start_margin,
        target_margin=case.target_margin if target_margin is None else target_margin,
        wacc=case.wacc if wacc is None else wacc,
        sales_to_capital=case.sales_to_capital if sales_to_capital is None else sales_to_capital,
    )


def html_panel(title: str, body: str):
    st.markdown(f'<div class="panel"><div class="panel-title">{title}</div>{body}</div>', unsafe_allow_html=True)


# -------------------------------- LOAD DATA ---------------------------------
deal_df = read_csv(str(DEAL_FILE))
calculated_df = read_csv(str(CALCULATED_FILE))
reverse_df = read_csv(str(REVERSE_DCF_FILE))
verify_df = read_csv(str(VERIFY_FILE))
promise_timeline_df = read_csv(str(PROMISE_TIMELINE_FILE))
promise_df = read_csv(str(PROMISE_LEDGER_FILE))
synergy_df = read_csv(str(SYNERGY_FILE))
price_test_df = read_csv(str(PRICE_TEST_FILE))
sensitivity_df = read_csv(str(SENSITIVITY_FILE))
peer_df = read_csv(str(PEER_FILE))
post_close_path = first_existing(POST_CLOSE_CANDIDATES)
post_close_df = read_csv(str(post_close_path)) if post_close_path else pd.DataFrame()

# Use the shared model engine, excluding cases that are not cleared for EV-based DCF.
active_cases = {
    name: case for name, case in CASES.items()
    if name != "PVR–INOX (FY20 base)" and "HDFC" not in name and "Adani" not in name
}
if not deal_df.empty and "deal" in deal_df.columns:
    zomato_rows = deal_df[deal_df["deal"].astype(str).str.contains("Zomato", case=False, na=False)]
    if not zomato_rows.empty:
        zrow = zomato_rows.iloc[0]
        z_equity = num(zrow.get("equity_value_cr"))
        if pd.isna(z_equity):
            z_equity = num(zrow.get("calc_equity_cr"))
        if pd.notna(z_equity) and "Zomato–Blinkit" in active_cases:
            active_cases["Zomato–Blinkit"] = replace(
                active_cases["Zomato–Blinkit"],
                ev_cr=float(z_equity),
                source_note="Implied 100% equity value used as a provisional EV proxy because standalone acquisition-date net debt is unavailable.",
            )

# Build a consistently joined deal universe without overwriting raw source columns.
calc_lookup = {}
if not calculated_df.empty and "deal" in calculated_df.columns:
    calc_lookup = {str(r.get("deal")): r.to_dict() for _, r in calculated_df.iterrows()}

def deal_metric(row, candidates):
    for candidate in candidates:
        value = num(row.get(candidate))
        if pd.notna(value):
            return value
    calc = calc_lookup.get(str(row.get("deal", "")), {})
    for candidate in candidates:
        value = num(calc.get(candidate))
        if pd.notna(value):
            return value
    return np.nan


def valuation_status(deal_name: str) -> tuple[str, str, str]:
    name = deal_name.lower()
    if "sun pharma" in name:
        return "EV CALCULATED", "good", "Net debt is converted at an assumed ₹61.8 per US$; CY2013 financials are unaudited."
    if "lti" in name or "mindtree" in name:
        return "EV CALCULATED", "good", "Net cash is shown as negative net debt; lease treatment is not reconciled."
    if "zomato" in name or "blinkit" in name:
        return "PROVISIONAL", "warn", "Equity value is used as an EV proxy because target net debt is not available."
    if "pvr" in name:
        return "PROVISIONAL", "warn", "EV adds FY20 net debt and excludes leases; lease treatment is not reconciled."
    if "adani" in name or "ambuja" in name:
        return "PUBLISHED EV", "good", "Holcim's published EV; includes the ACC minority. Net cash is derived from it, not taken from a balance sheet."
    if "hdfc" in name:
        return "SEPARATE METHOD", "neutral", "Bank valuation requires P/B, DDM or excess-return methods rather than EV/EBITDA."
    return "REVIEW", "neutral", "Review the underlying inputs and source trail."


universe_rows = []
if not deal_df.empty:
    for _, row in deal_df.iterrows():
        name = str(row.get("deal", "Unknown deal"))
        status, _, explanation = valuation_status(name)
        equity = deal_metric(row, ["calc_equity_cr", "equity_value_cr"])
        ev = deal_metric(row, ["calc_ev_cr", "enterprise_value_cr"])
        revenue = deal_metric(row, ["target_revenue_cr"])
        ebitda = deal_metric(row, ["target_ebitda_cr"])
        ev_rev = deal_metric(row, ["calc_ev_revenue", "ev_revenue"])
        ev_ebitda = deal_metric(row, ["calc_ev_ebitda", "ev_ebitda"])
        premium = deal_metric(row, ["calc_premium_pct", "premium_pct"])
        universe_rows.append({
            "Transaction": name,
            "Acquirer": row.get("acquirer", "—"),
            "Target": row.get("target", "—"),
            "Announcement": row.get("announce_date", "—"),
            "Close": row.get("close_date", "—"),
            "Consideration": str(row.get("consideration", "—")).title(),
            "Equity value (₹ cr)": equity,
            "Enterprise value (₹ cr)": ev,
            "Revenue (₹ cr)": revenue,
            "EBITDA (₹ cr)": ebitda,
            "EV / Revenue": ev_rev,
            "EV / EBITDA": ev_ebitda,
            "Premium (%)": premium,
            "Status": status,
            "Status explanation": explanation,
        })
universe_df = pd.DataFrame(universe_rows)

# Adani: Holcim's published EV (see methodology_notes.md and adani_ev.py).
ADANI_EV_CR = 88140.0
if not universe_df.empty:
    adani = universe_df["Transaction"].str.contains("Adani", na=False)
    universe_df.loc[adani, "Enterprise value (₹ cr)"] = ADANI_EV_CR
    universe_df.loc[adani, "EV / Revenue"] = ADANI_EV_CR / universe_df.loc[adani, "Revenue (₹ cr)"]
    universe_df.loc[adani, "EV / EBITDA"] = ADANI_EV_CR / universe_df.loc[adani, "EBITDA (₹ cr)"]

# Promise ledger normalisation for summary charting.
if not promise_df.empty and "status" in promise_df.columns:
    promise_df = promise_df.copy()
    promise_df["status_group"] = promise_df["status"].map(status_group)
    promise_df["evidence_group"] = promise_df.get("verifiable", pd.Series(index=promise_df.index, dtype=str)).map(evidence_group)

# -------------------------------- SIDEBAR -----------------------------------
with st.sidebar:
    st.markdown('<div class="sidebar-brand">◈ NSE<span>Deal</span>Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-caption">Executive M&A intelligence · India</div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "NAVIGATION",
        [
            "Executive command centre",
            "Valuation & reverse DCF",
            "Sensitivity & scenarios",
            "Deal intelligence",
            "Promises & synergy delivery",
            "Shareholder outcomes",
            "Evidence & model governance",
        ],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("**MODEL FRAMEWORK**")
    st.caption("10-year FCFF · 5-year growth phase")
    st.caption("Linear fade to 5% terminal growth")
    st.caption("Tax rate: 25.17% · terminal growth: 5.00%")
    st.divider()
    st.markdown('<div class="sidebar-caption">Research build · 29 Dec 2026</div>', unsafe_allow_html=True)

# -------------------------------- TOP HEADER --------------------------------
st.markdown(
    """
<div class="hero">
  <div class="eyebrow">India M&A · 2014—2023 · Executive research terminal</div>
  <div class="hero-title">The Price of <span>Growth.</span></div>
  <div class="hero-sub">A transaction-level review of what buyers paid, the operating performance embedded in those prices, what management committed to deliver, and what the post-deal evidence can actually support.</div>
  <div class="hero-meta">6 FLAGSHIP DEALS &nbsp;·&nbsp; 14 COMPARISON DEALS &nbsp;·&nbsp; 10 TRACKED PROMISES &nbsp;·&nbsp; EVIDENCE-GRADED CONCLUSIONS</div>
</div>
""",
    unsafe_allow_html=True,
)

# ============================= PAGE 1: COMMAND CENTRE =======================
if page == "Executive command centre":
    st.markdown('<div style="font-size:1.13rem;font-weight:700;line-height:1.35;color:#fff;margin:.4rem 0 1.2rem">'
                'In all four deals I could test, the price needed <span style="color:#C78BF5">faster growth</span> than the company had delivered before.</div>', unsafe_allow_html=True)

    # Solve every active case once and retain the exact assumptions beside the output.
    solved_cases = []
    growth_rows = []
    for name, case in active_cases.items():
        result = solve_case(case)
        if result.get("growth") is not None:
            growth = float(result["growth"])
            solved_cases.append((name, case, growth))
            growth_rows.append({
                "Transaction": name,
                "Measure": "Price-implied 5Y CAGR",
                "Growth (%)": growth * 100,
                "Provisional": "Yes" if "Zomato" in name else "No",
            })
            growth_rows.append({
                "Transaction": name,
                "Measure": "Historical benchmark",
                "Growth (%)": float(case.prior_growth) * 100,
                "Provisional": "Yes" if "Zomato" in name else "No",
            })

    implied_values = [x[2] * 100 for x in solved_cases]
    historical_values = [x[1].prior_growth * 100 for x in solved_cases]
    premium_values = [(x[2] - x[1].prior_growth) * 100 for x in solved_cases]
    median_implied = float(np.median(implied_values)) if implied_values else np.nan
    median_historical = float(np.median(historical_values)) if historical_values else np.nan
    median_premium = float(np.median(premium_values)) if premium_values else np.nan
    median_wacc = float(np.median([x[1].wacc * 100 for x in solved_cases])) if solved_cases else np.nan

    st.markdown('<div style="background:linear-gradient(100deg,#4b2a7a,#241845);border-radius:16px;padding:14px 18px;margin-bottom:.9rem">'
                '<div style="font-size:.72rem;letter-spacing:.14em;color:#D5C3F0;font-weight:700">OVERALL CONCLUSION</div>'
                '<div style="font-size:.92rem;color:#fff;line-height:1.5;margin-top:6px">Prices often assumed a lot, but public information did not always show whether management delivered. '
                'So price, promises and proven results should be judged separately.</div></div>', unsafe_allow_html=True)
    k1, k2, k3 = st.columns(3)
    k1.metric("Prices needing faster growth", "4 of 4")
    k2.metric("Promises met or largely met", "4 of 10")
    k3.metric("Acquirers behind Nifty at 24 months", "5 of 6")
    chart_col = st.container()

    with chart_col:
        st.markdown('<div class="section-heading">Growth delivered vs growth the price needs</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-description">Base-case model: growth the price required against the target’s record. Sun Pharma’s gap closes at higher margins.</div>', unsafe_allow_html=True)
        if growth_rows:
            # Gap chart as HTML so it stays sharp and readable on phones.
            top = 90.0  # scale of every track, in % growth a year
            pos = lambda v: max(0.0, min(v, top)) / top * 100
            html_out = """<style>
.gc{background:radial-gradient(1200px 400px at 100% 0,rgba(236,72,153,.14),transparent 60%),#15102a;border:1px solid #3a2a5e;border-radius:22px;padding:8px 26px 18px}
.gr{display:flex;flex-wrap:wrap;align-items:center;gap:8px 26px;padding:12px 0;border-bottom:1px solid rgba(255,255,255,.07)}
.gn{flex:0 0 190px}.gn b{display:block;color:#fff;font-size:.9rem}.gn span{color:#9d91b5;font-size:.78rem}
.gt{flex:1 1 280px;position:relative;height:66px}
.gt i{position:absolute;display:block}
.gv{position:absolute;transform:translateX(-50%);white-space:nowrap;font-size:.8rem}
.gx{flex:0 0 110px;text-align:right}
.gx b{display:block;font-size:1.4rem;font-weight:800;line-height:1;background:linear-gradient(90deg,#a78bfa,#f472b6);-webkit-background-clip:text;background-clip:text;color:transparent}
.gx span{color:#9d91b5;font-size:.72rem}
@media (max-width:700px){.gc{padding:4px 16px 14px}.gn{flex:1 1 0}.gx{order:2;flex:0 0 auto}.gt{order:3;flex:1 1 100%;margin:0 14px}}
</style><div class="gc">"""
            for name, case, growth in solved_cases:
                past, need = case.prior_growth * 100, growth * 100
                band = ""
                if "PVR" in name:
                    ends = [solve_case(replace(case, target_margin=m)).get("growth") for m in (.18, .12)]
                    if all(v is not None for v in ends):
                        lo, hi = sorted(v * 100 for v in ends)
                        band = f'<i style="left:{pos(lo)}%;width:{pos(hi)-pos(lo)}%;top:22px;height:22px;border-radius:11px;background:rgba(244,114,182,.20)"></i>'
                clean = name.replace(" (FY22 base)", "")
                note = "From a Covid-hit year" if "PVR" in name else "Provisional" if "Zomato" in name else "Base case"
                html_out += (
                    f'<div class="gr"><div class="gn"><b>{clean}</b><span>{note}</span></div><div class="gt">'
                    f'<i style="left:0;right:0;top:31px;height:4px;border-radius:2px;background:rgba(255,255,255,.07)"></i>{band}'
                    f'<i style="left:{pos(past)}%;width:{pos(need)-pos(past)}%;top:28px;height:10px;border-radius:5px;background:linear-gradient(90deg,#6d5a94,#a855f7,#f472b6)"></i>'
                    f'<i style="left:{pos(past)}%;top:25px;width:16px;height:16px;margin-left:-8px;border-radius:50%;background:#15102a;border:3px solid #b9b0cc;box-sizing:border-box"></i>'
                    f'<i style="left:{pos(need)}%;top:22px;width:22px;height:22px;margin-left:-11px;border-radius:50%;background:#f472b6;box-shadow:0 0 0 6px rgba(244,114,182,.18),0 0 22px #f472b6"></i>'
                    f'<span class="gv" style="left:{pos(need)}%;top:0;color:#fbcfe8;font-weight:700">{need:.1f}%</span>'
                    f'<span class="gv" style="left:{pos(past)}%;top:46px;color:#9d91b5">{past:.1f}%</span></div>'
                    f'<div class="gx"><b>+{need-past:.0f}</b><span>points more</span></div></div>'
                )
            html_out += ('<div style="display:flex;gap:22px;flex-wrap:wrap;padding-top:14px;color:#b9b0cc;font-size:.8rem">'
                         '<span>○ Growth delivered before</span><span style="color:#f472b6">● Growth the price needs</span><span>Revenue growth a year</span></div></div>')
            st.markdown(html_out, unsafe_allow_html=True)
            st.caption("PVR INOX shading: 52–81% across 18% to 12% margins. Zomato is provisional.")
        else:
            st.info("No active reverse-DCF case currently returns a solvable growth result.")

    st.markdown('<div style="font-size:1.13rem;font-weight:700;color:#fff;margin:1.4rem 0 .8rem">What I concluded, deal by deal</div>', unsafe_allow_html=True)
    verdicts = [
        ("LTI / Mindtree", "Needed faster growth than Mindtree had delivered; IT peers faced similar pressure", "Margin synergy not delivered", "#F0839A", "Medium"),
        ("PVR / INOX", "Full premium paid", "Largely met, on the company’s own account", "#4FD1BD", "Low–Medium"),
        ("Zomato / Blinkit", "Aggressive growth expectations", "Closed on time; break-even about six months late", "#E8BC6A", "Low"),
        ("Sun Pharma / Ranbaxy", "Priced near market; needed a big margin turnaround", "Synergies not independently confirmed", "#B3A4D6", "Low on price, Medium on statements"),
        ("HDFC / HDFC Bank", "At market", "On time; EPS gain not clearly shown", "#E8BC6A", "Low on price, Medium on timing"),
        ("Adani / Ambuja & ACC", "Market-level multiple despite lower profit per tonne than UltraTech", "On time; no deal synergy figure", "#B3A4D6", "Low–Medium"),
    ]
    cards = '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;margin-bottom:1rem">'
    for deal, price, delivery, colour, confidence in verdicts:
        cards += (f'<div style="background:#1b1430;border:1px solid #3d2d5c;border-left:5px solid {colour};border-radius:14px;padding:14px 16px">'
                  f'<div style="font-size:.94rem;font-weight:700;color:#fff;margin-bottom:10px">{deal}</div>'
                  f'<div style="font-size:.76rem;letter-spacing:.1em;color:#A99BC2">PRICE</div><div style="color:#EDE6F7;font-size:.82rem;margin-bottom:10px">{price}</div>'
                  f'<div style="font-size:.76rem;letter-spacing:.1em;color:#A99BC2">DELIVERY</div><div style="color:{colour};font-size:.82rem;font-weight:700">{delivery}</div>'
                  f'<div style="color:#8D819F;font-size:.72rem;margin-top:12px">Evidence confidence: {confidence}</div></div>')
    st.markdown(cards + '</div>', unsafe_allow_html=True)

    def title(text):
        st.markdown(f'<div style="font-size:1.13rem;font-weight:700;color:#fff;margin:1.6rem 0 .8rem">{text}</div>', unsafe_allow_html=True)

    def grid(items):
        out = '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px">'
        for big, head, body, colour in items:
            out += (f'<div style="background:#1b1430;border:1px solid #3d2d5c;border-top:4px solid {colour};border-radius:14px;padding:14px 16px">'
                    f'<div style="font-size:1.4rem;font-weight:800;color:{colour}">{big}</div>'
                    f'<div style="color:#fff;font-size:.9rem;font-weight:700;margin:4px 0 6px">{head}</div>'
                    f'<div style="color:#CFC5DC;font-size:.81rem;line-height:1.45">{body}</div></div>')
        st.markdown(out + '</div>', unsafe_allow_html=True)

    title("Other key findings")
    grid([
        ("3 of 4", "Gap held in every test", "LTI, Zomato and PVR stayed above their record in all 25 WACC and margin combinations. Sun Pharma did in 16 of 25.", "#C78BF5"),
        ("−0.6%", "A small premium did not mean cheap", "LTI paid slightly below the last close, yet the price still needed 31.1% growth against 14.5% delivered.", "#C78BF5"),
        ("3 claims", "EPS gains depend on the baseline", "Sun Pharma, HDFC and PVR comparisons were each affected by different periods or earnings bases.", "#E8BC6A"),
        ("13 of 18", "Trailed the Nifty over 24 months", "Descriptive only: a small, overlapping sample, not risk-adjusted (p about 0.10).", "#F0839A"),
        ("1.0–2.4x", "PVR synergies may cover the premium", "Only if the company’s unaudited synergy figures are real and lasting.", "#4FD1BD"),
        ("5 of 7", "Timing promises met, all deals", "The two misses were UltraTech / Century’s closing (about seven months late) and integration dates.", "#4FD1BD"),
    ])

    title("The ten main promises")
    grid([
        ("3", "Timing: all met", "Deals closed or merged when management said.", "#4FD1BD"),
        ("3", "Checked against outside figures", "Two missed (LTI margin, Blinkit break-even); HDFC’s EPS effect was about neutral.", "#F0839A"),
        ("2 + 2", "Could not be confirmed", "Two rest on company-reported progress; two had no numerical target.", "#B3A4D6"),
    ])

    title("What this research does not prove")
    st.markdown('''<div class="quote">
<b>It does not prove anyone overpaid.</b> Higher growth can be justified by synergies or a turnaround.<br>
<b>Unconfirmed is not the same as failed.</b> The evidence was simply not enough.<br>
<b>Trailing the Nifty does not prove a deal failed.</b><br>
<b>Six deals are too few</b> to describe Indian M&amp;A as a whole.</div>''', unsafe_allow_html=True)

    with st.expander("Limitations"):
        st.markdown('''- Six large, well-documented, completed deals; smaller and abandoned deals are missing.
- Results depend on WACC, margin, horizon, terminal growth and reinvestment assumptions.
- Combined-company results after a merger are not like-for-like with the target alone.
- Some synergy figures are company-reported; some inputs are derived or from press reports.
- INOX and HDFC FY22 results were published after the deals were announced.
- The 14 comparison deals are preliminary: promises searched for only part of them.
- HDFC (a lender) and Adani (no verified starting margin) have no reverse DCF.''')
    with st.expander("What I would do next"):
        st.markdown('''1. Finish the promise ledger for the comparison deals.
2. Confirm Blinkit’s break-even quarter and LTI’s latest margin from filings.
3. Run a reverse DCF for Adani once a starting margin is verified.
4. Check whether PVR INOX synergies lasted into FY25.
5. Test disclosure quality on a larger sample.''')

elif page == "Valuation & reverse DCF":
    st.markdown('<div class="eyebrow">02 / Valuation laboratory</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">What operating performance was priced in?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Solve for the first-five-year revenue growth rate that supports the transaction valuation under explicit WACC, EBIT margin and reinvestment assumptions.</div>', unsafe_allow_html=True)

    selected = st.selectbox("Select transaction", list(active_cases.keys()))
    case = active_cases[selected]
    input_col, analysis_col = st.columns([.86, 1.65], gap="large")
    with input_col:
        html_panel(
            "Transaction inputs",
            f"<div class='panel-sub'>Valuation base: <b>{money(case.ev_cr)}</b><br>Starting revenue: <b>{money(case.revenue_cr)}</b><br>Starting EBIT margin: <b>{percent(case.start_margin)}</b><br>Historical growth benchmark: <b>{percent(case.prior_growth)}</b></div>",
        )
        target_margin = st.slider("Target EBIT margin", 2.0, 30.0, float(case.target_margin * 100), .5, key="vp_margin") / 100
        wacc = st.slider("WACC", 7.0, 22.0, float(case.wacc * 100), .1, key="vp_wacc") / 100
        s2c = st.slider("Sales-to-capital ratio", .5, 5.0, float(case.sales_to_capital), .1, key="vp_s2c")
        st.caption("10-year FCFF · 25.17% tax · 5.0% terminal growth · five-year EBIT-margin ramp.")

    result = solve_case(case, target_margin, wacc, s2c)
    growth = result.get("growth")
    with analysis_col:
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Implied 5Y CAGR", percent(growth))
        k2.metric("Historical benchmark", percent(case.prior_growth))
        k3.metric("Growth premium / (discount)", f"{(growth-case.prior_growth)*100:+.1f} pp" if growth is not None else "N/A")
        k4.metric("Selected WACC", percent(wacc))

        if growth is not None:
            comparison = pd.DataFrame({
                "Benchmark": ["Historical growth", "Price-implied growth"],
                "CAGR": [case.prior_growth, growth],
            })
            fig = go.Figure()
            values = [case.prior_growth * 100, growth * 100]
            fig.add_trace(go.Scatter(x=values, y=["", ""], mode="lines", line=dict(color="#8F7BAA", width=4), hoverinfo="skip"))
            for label, value, colour, where in (("Delivered before", values[0], "#A9A3B5", "bottom center"), ("Price needs", values[1], "#B76AEF", "top center")):
                fig.add_trace(go.Scatter(x=[value], y=[""], mode="markers+text", marker=dict(size=22, color=colour),
                    text=[f"{label}<br><b>{value:.1f}%</b>"], textposition=where, textfont=dict(color=colour, size=13), hovertemplate="%{x:.1f}% a year<extra></extra>"))
            style_chart(fig, 250, False)
            low, high = min(values), max(values)
            pad = max(12, (high - low) * .25)
            fig.update_xaxes(range=[low - pad, high + pad], ticksuffix="%", showgrid=False, zeroline=False, title=dict(text="Revenue growth a year", font=dict(color="#E4D9F0", size=12)))
            fig.update_yaxes(visible=False)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        else:
            st.warning(result.get("message", "No solution within the model's search range."))

    if "Zomato" in selected:
        st.warning("Provisional valuation: implied 100% equity value is used as an EV proxy because standalone acquisition-date net debt is unavailable.")

    st.markdown('<div class="section-heading">Sensitivity of the growth hurdle to target margin</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">The selected WACC and sales-to-capital assumption are held constant while target EBIT margin moves around the chosen case. This is an interactive diagnostic, not a replacement for the research sensitivity schedule.</div>', unsafe_allow_html=True)
    margin_low = max(0.02, target_margin - 0.04)
    margin_high = min(0.30, target_margin + 0.04)
    margin_values = np.linspace(margin_low, margin_high, 9)
    margin_rows = []
    for margin_value in margin_values:
        margin_result = solve_case(case, margin_value, wacc, s2c)
        margin_rows.append({"Target EBIT margin": margin_value, "Implied revenue CAGR": margin_result.get("growth")})
    margin_curve = pd.DataFrame(margin_rows).dropna(subset=["Implied revenue CAGR"])
    if len(margin_curve) >= 2:
        fig_margin = px.line(
            margin_curve, x="Target EBIT margin", y="Implied revenue CAGR", markers=True,
            color_discrete_sequence=["#B76AEF"],
        )
        fig_margin.update_traces(line=dict(width=3, shape="spline"), marker=dict(size=8), fill="tozeroy", fillcolor="rgba(183,106,239,.12)")
        fig_margin.add_hline(y=case.prior_growth, line_dash="dot", line_color="#A9A3B5", annotation_text="Delivered before", annotation_position="bottom left")
        fig_margin.update_xaxes(tickformat=".0%", title="Target EBIT margin")
        fig_margin.update_yaxes(tickformat=".0%", title="Implied first-five-year CAGR")
        style_chart(fig_margin, 300, False)
        st.plotly_chart(fig_margin, width="stretch", config={"displayModeBar": False})
    else:
        st.info("Too few margins have a solution under these settings to draw a curve. Try a lower WACC or a higher sales-to-capital ratio.")

    st.markdown('<div class="section-heading">Interpretation & model audit trail</div>', unsafe_allow_html=True)
    gap = growth - case.prior_growth if growth is not None else np.nan
    if pd.notna(gap):
        interpretation = (
            f"At the selected assumptions, the transaction valuation requires {abs(gap):.1%} "
            f"{'more' if gap >= 0 else 'less'} annual revenue growth than the selected historical benchmark. "
            "This is a model-implied hurdle compared with a backward-looking period; it is not a probability-weighted forecast or proof of overpayment."
        )
        st.markdown(f'<div class="quote">{interpretation}</div>', unsafe_allow_html=True)
    st.caption(case.source_note)
    with st.expander("Model conventions and key assumptions"):
        st.markdown("- Forecast horizon: 10 years; revenue grows at the solved rate in years 1–5, then fades linearly to 5% in years 6–10.\n- EBIT margin ramps linearly from starting margin to selected target over five years.\n- FCFF deducts incremental revenue divided by sales-to-capital.\n- Tax rate: 25.17%; terminal growth: 5.0%.\n- The existing model applies no tax benefit to negative forecast EBIT, while terminal FCFF uses the positive-tax convention. This asymmetry is disclosed rather than silently corrected.")

# ============================== PAGE 3: SENSITIVITY =========================
elif page == "Sensitivity & scenarios":
    st.markdown('<div class="eyebrow">03 / Scenario analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Where does the valuation become demanding?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">A five-by-five matrix across WACC and target EBIT margin, plus a margin-scenario curve. Blank cells represent cases with no solution inside the model search bounds.</div>', unsafe_allow_html=True)
    selected = st.selectbox("Select transaction", list(active_cases.keys()), key="scenario_deal")
    case = active_cases[selected]
    waccs, margins, grid = sensitivity_grid(case)
    z = np.array(grid, dtype=float)
    labels = [f"{m:.0%}" for m in margins]
    ylabels = [f"{w:.1%}" for w in waccs]
    record = case.prior_growth * 100
    state = np.where(np.isnan(z), np.nan, (z > record).astype(float))
    fig = go.Figure(go.Heatmap(
        z=state, x=labels, y=ylabels, zmin=0, zmax=1, showscale=False, xgap=5, ygap=5,
        colorscale=[[0, "#23806F"], [.5, "#23806F"], [.5, "#8243B8"], [1, "#8243B8"]],
        customdata=z, hovertemplate="Target EBIT margin: %{x}<br>WACC: %{y}<br>Growth needed: %{customdata:.1f}%<extra></extra>",
        text=[["—" if np.isnan(v) else f"{v:.0f}%" for v in r] for r in z],
        texttemplate="%{text}", textfont={"color": "#FFFFFF", "size": 13},
    ))
    st.markdown(f'<div class="section-description"><span style="color:#C78BF5">■</span> needs faster growth than the {record:.1f}% delivered before &nbsp; <span style="color:#4FD1BD">■</span> at or below it &nbsp; — no solution</div>', unsafe_allow_html=True)
    fig.update_layout(xaxis_title="Target EBIT margin", yaxis_title="WACC")
    style_chart(fig, 440, False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar":False})

    if not np.isnan(z).all():
        selected_wacc_idx = int(np.argmin(np.abs(np.array(waccs) - case.wacc)))
        curve = pd.DataFrame({"Target EBIT margin": margins, "Implied CAGR": z[selected_wacc_idx, :]})
        curve = curve.dropna()
        if not curve.empty:
            fig2 = px.line(curve, x="Target EBIT margin", y="Implied CAGR", markers=True,
                           color_discrete_sequence=["#9B8AFB"], text=curve["Implied CAGR"].map(lambda x:f"{x:.1f}%"))
            fig2.update_traces(line=dict(width=4, shape="spline"), marker=dict(size=10), textposition="top center", cliponaxis=False)
            fig2.add_hline(y=case.prior_growth * 100, line_dash="dot", line_color="#A9A3B5", annotation_text="Delivered before", annotation_position="bottom left")
            fig2.update_xaxes(tickformat=".0%")
            fig2.update_yaxes(title="Implied revenue CAGR", ticksuffix="%")
            style_chart(fig2, 310, False)
            st.markdown('<div class="section-heading">Margin sensitivity at base WACC</div>', unsafe_allow_html=True)
            st.plotly_chart(fig2, width="stretch", config={"displayModeBar":False})
    st.markdown('<div class="quote">This interactive grid is a diagnostic around the selected base case. It is distinct from the original research sensitivity outputs and from the separate PVR FY22-base exercise.</div>', unsafe_allow_html=True)

    if not sensitivity_df.empty:
        st.markdown('<div class="section-heading">Research sensitivity output</div>', unsafe_allow_html=True)
        deal_col = next((c for c in ["deal", "Deal"] if c in sensitivity_df.columns), None)
        if deal_col:
            selected_rows = sensitivity_df[sensitivity_df[deal_col].astype(str).str.contains(selected.split("–")[0], case=False, na=False)]
            safe_table(selected_rows if not selected_rows.empty else sensitivity_df.head(20))
        else:
            safe_table(sensitivity_df.head(25))

# ============================== PAGE 4: DEAL INTELLIGENCE ====================
elif page == "Deal intelligence":
    st.markdown('<div class="eyebrow">04 / Transaction intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Six flagship transactions. Six distinct valuation questions.</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Move beyond a league table: each transaction has a distinct valuation method, evidence status and unresolved diligence point.</div>', unsafe_allow_html=True)

    if universe_df.empty:
        st.warning("deal_terms.csv was not found or did not contain usable deal rows.")
    else:
        deal_names = universe_df["Transaction"].tolist()
        selected_deal = st.selectbox("Explore transaction", deal_names, key="deal_detail_select")
        row = universe_df[universe_df["Transaction"] == selected_deal].iloc[0]
        status, tone, explanation = valuation_status(selected_deal)
        pill_class = {"good":"pill-good", "warn":"pill-warn", "risk":"pill-risk", "neutral":"pill-neutral"}.get(tone, "pill-neutral")
        st.markdown(f'<div class="panel"><div class="eyebrow">TRANSACTION PROFILE</div><div style="display:flex;justify-content:space-between;gap:1rem;align-items:center;flex-wrap:wrap"><div style="font:800 1.65rem Manrope;color:#fff">{selected_deal}</div><span class="pill {pill_class}">{status}</span></div><div class="panel-sub">{explanation}</div></div>', unsafe_allow_html=True)

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Equity value", money(row["Equity value (₹ cr)"]))
        m2.metric("Enterprise value", money(row["Enterprise value (₹ cr)"]))
        m3.metric("EV / Revenue", f"{num(row['EV / Revenue']):.2f}x" if pd.notna(num(row["EV / Revenue"])) else "N/A")
        m4.metric("EV / EBITDA", f"{num(row['EV / EBITDA']):.2f}x" if pd.notna(num(row["EV / EBITDA"])) else "N/A")

        left, right = st.columns([1.2, 1], gap="large")
        with left:
            st.markdown('<div class="section-heading">Transaction facts</div>', unsafe_allow_html=True)
            detail = pd.DataFrame({"Field":["Acquirer","Target","Announcement date","Completion date","Consideration","Revenue base","EBITDA base","Premium to unaffected price"],
                                   "Value":[row["Acquirer"],row["Target"],row["Announcement"],row["Close"],row["Consideration"],money(row["Revenue (₹ cr)"]),money(row["EBITDA (₹ cr)"]),percent(row["Premium (%)"], already_pct=True)]})
            safe_table(detail, height=330)
        with right:
            st.markdown('<div class="section-heading">Valuation bridge</div>', unsafe_allow_html=True)
            bridge_items = [("Equity value", row["Equity value (₹ cr)"]), ("Net debt", deal_metric(deal_df[deal_df["deal"] == selected_deal].iloc[0], ["target_net_debt_cr"]) if "deal" in deal_df else np.nan), ("Enterprise value", row["Enterprise value (₹ cr)"])]
            if "Adani" in selected_deal:
                bridge_items = [("Equity value", row["Equity value (₹ cr)"]), ("ACC minority", 21633), ("Net debt (derived)", -9942), ("Enterprise value", ADANI_EV_CR)]
            bridge_df = pd.DataFrame([{"Component":k,"₹ crore":num(v)} for k,v in bridge_items if pd.notna(num(v))])
            if not bridge_df.empty:
                figb = go.Figure(go.Waterfall(
                    x=bridge_df["Component"], y=bridge_df["₹ crore"],
                    measure=["absolute"] + ["relative"] * (len(bridge_df) - 2) + ["total"],
                    text=bridge_df["₹ crore"].map(lambda x: f"₹{x:,.0f}"), textposition="outside", cliponaxis=False,
                    connector=dict(line=dict(color="#6D5A88", dash="dot")),
                    increasing=dict(marker=dict(color="#E8BC6A")), decreasing=dict(marker=dict(color="#4FD1BD")),
                    totals=dict(marker=dict(color="#B76AEF")),
                ))
                figb.update_layout(showlegend=False, yaxis_title="₹ crore", xaxis_title="")
                style_chart(figb, 300, False)
                st.plotly_chart(figb, width="stretch", config={"displayModeBar":False})
            else:
                st.info("A complete equity-to-enterprise-value bridge is not available for this transaction.")

        st.markdown('<div class="section-heading">Investment-committee watchpoints</div>', unsafe_allow_html=True)
        watchpoints = {
            "Sun Pharma-Ranbaxy":["CY2013 target financials are unaudited.","Net debt conversion uses an assumed INR/USD rate.","Headline premium depends on the unaffected-price reference chosen."],
            "LTI-Mindtree":["Negative net debt indicates net cash.","EBIT and EBITDA must not be interchanged.","Lease and net-cash reconciliation should be documented."],
            "Zomato-Blinkit":["Equity value is a provisional EV proxy; target net debt is unavailable.","FY22 revenue is stale versus the annualised May 2022 run-rate used in the DCF.","Do not present an unverified EBITDA multiple."],
            "PVR-INOX":["EV uses FY20 net debt, the latest figure in the file.","FY22 EBITDA is negative; EV/EBITDA is not meaningful.","Lease liabilities require consistent treatment; FY20 and FY22 DCF bases are separate."],
            "Adani-Ambuja/ACC":["Net cash of about ₹9,942 cr is derived from Holcim's published EV.","The ACC minority is valued at the ₹2,300 offer price.","Consolidated EBITDA and transaction perimeter must align."],
            "HDFC-HDFC Bank":["Use bank-specific methods such as P/B, DDM or excess returns.","Do not apply industrial EV/EBITDA conventions to a bank.","Separate pro-forma EPS analysis from audited post-merger outcomes."],
        }
        matching = next((v for k,v in watchpoints.items() if k.lower().split("-")[0] in selected_deal.lower()), [explanation])
        for item in matching:
            st.markdown(f'<div class="quote">{item}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-heading">Premiums across the six deals</div>', unsafe_allow_html=True)
        if not universe_df.empty and "Premium (%)" in universe_df.columns:
            prem = universe_df[["Transaction", "Premium (%)"]].copy()
            prem["Premium (%)"] = pd.to_numeric(prem["Premium (%)"], errors="coerce")
            prem = prem.dropna(subset=["Premium (%)"])
            if not prem.empty:
                prem = prem.sort_values("Premium (%)")
                prem_colors = ["#55C7B5" if v < 0 else "#B76AEF" if v < 10 else "#E4B96F" for v in prem["Premium (%)"]]
                figp = go.Figure()
                for name, value, colour in zip(prem["Transaction"], prem["Premium (%)"], prem_colors):
                    figp.add_trace(go.Scatter(x=[0, value], y=[name, name], mode="lines",
                        line=dict(color=colour, width=3), hoverinfo="skip"))
                    figp.add_trace(go.Scatter(x=[value], y=[name], mode="markers+text", marker=dict(size=14, color=colour),
                        text=[f"{value:+.1f}%"], textposition="top center",
                        textfont=dict(color=colour, size=12), hovertemplate="%{y}<br>Premium: %{x:.2f}%<extra></extra>"))
                figp.add_vline(x=0, line_color="#D8C5EA", line_width=1)
                figp.update_xaxes(range=[-6, 22])
                figp.update_layout(height=300, xaxis_title="Premium / (discount) (%)", yaxis_title="")
                style_chart(figp, 300, False)
                figp.update_xaxes(showgrid=False, ticksuffix="%")
                figp.update_yaxes(showgrid=False, range=[-.5, len(prem) - .2])
                st.plotly_chart(figp, width="stretch", config={"displayModeBar": False})
                st.markdown('<div class="small-caveat">Premiums use deal-specific reference prices and dates from the input file; they are not perfectly comparable. Blinkit is a private target, so no public-market premium is reported.</div>', unsafe_allow_html=True)
            else:
                st.info("No numeric premium observations are available.")
        else:
            st.info("Premium inputs are unavailable.")

        # Deal coverage tiles preserve the original six transactions and the exact current diligence status.
        st.markdown('<div class="section-heading">Flagship deal coverage</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-description">A compact transaction register. Valuation labels reflect the current input audit; provisional values are labelled as such.</div>', unsafe_allow_html=True)
        if not universe_df.empty:
            card_rows = list(universe_df.iterrows())
            for row_start in range(0, len(card_rows), 3):
                card_cols = st.columns(3, gap="medium")
                for col, (_, row) in zip(card_cols, card_rows[row_start:row_start + 3]):
                    status = str(row.get("Status", "REVIEW"))
                    status_lower = status.lower()
                    status_class = "good" if status_lower in {"ev calculated", "published ev"} else "warn" if status_lower in {"provisional", "separate method"} else "risk" if status_lower == "pending" else ""
                    equity_value = money(row.get("Equity value (₹ cr)"))
                    # Only show EV multiples as cleared when the valuation status supports them.
                    if status_lower in {"ev calculated", "published ev"} or "PVR" in str(row.get("Transaction", "")):
                        ev_value = money(row.get("Enterprise value (₹ cr)"))
                        ev_rev = f"{num(row.get('EV / Revenue')):.2f}x" if pd.notna(num(row.get("EV / Revenue"))) else "N/A"
                    elif status_lower == "provisional":
                        ev_value, ev_rev = "Provisional", "Provisional"
                    elif status_lower == "separate method":
                        ev_value, ev_rev = "Not applicable", "Not applicable"
                    else:
                        ev_value, ev_rev = "Pending reconciliation", "Not cleared"
                    premium_value = f"{num(row.get('Premium (%)')):+.1f}%" if pd.notna(num(row.get("Premium (%)"))) else "N/A"
                    title = escape(str(row.get("Transaction", "Transaction")))
                    note = escape(str(row.get("Status explanation", "Valuation inputs require review.")))
                    card_html = (
                        f'<div class="deal-card"><div class="deal-card-head"><div class="deal-card-title">{title}</div>'
                        f'<span class="deal-card-status {status_class}">{escape(status)}</span></div>'
                        f'<div class="deal-card-grid"><div><div class="deal-card-label">Equity value</div><div class="deal-card-value">{equity_value}</div></div>'
                        f'<div><div class="deal-card-label">Enterprise value</div><div class="deal-card-value">{ev_value}</div></div>'
                        f'<div><div class="deal-card-label">EV / Revenue</div><div class="deal-card-value">{ev_rev}</div></div>'
                        f'<div><div class="deal-card-label">Premium / (discount)</div><div class="deal-card-value">{premium_value}</div></div></div>'
                        f'<div class="deal-card-note">{note}</div></div>'
                    )
                    with col:
                        st.markdown(card_html, unsafe_allow_html=True)
        else:
            st.info("Deal-term data is unavailable.")

        with st.expander("Full transaction register and dates"):
            if not universe_df.empty:
                cols = [c for c in ["Transaction", "Acquirer", "Target", "Announcement", "Close", "Consideration", "Equity value (₹ cr)", "Enterprise value (₹ cr)", "EV / Revenue", "EV / EBITDA", "Premium (%)", "Status"] if c in universe_df.columns]
                safe_table(universe_df[cols])
            else:
                st.info("No transaction register is available.")

        with st.expander("Full six-deal comparison table"):
            display_cols = ["Transaction","Announcement","Close","Consideration","Equity value (₹ cr)","Enterprise value (₹ cr)","Revenue (₹ cr)","EBITDA (₹ cr)","EV / Revenue","EV / EBITDA","Premium (%)","Status"]
            view = universe_df[display_cols].copy()
            for col in ["Equity value (₹ cr)","Enterprise value (₹ cr)","Revenue (₹ cr)","EBITDA (₹ cr)"]:
                view[col] = view[col].map(lambda x: f"{x:,.1f}" if pd.notna(num(x)) else "N/A")
            safe_table(view)

# ============================== PAGE 5: PROMISES =============================
elif page == "Promises & synergy delivery":
    st.markdown('<div class="eyebrow">05 / Management accountability</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Did the promises translate into delivery?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">The ledger distinguishes formal guidance, timing expectations, company-reported progress, independently verifiable outcomes and statements explicitly described as estimates.</div>', unsafe_allow_html=True)
    if promise_df.empty:
        st.warning("cache/promise_table.csv is not present. Run data_pipeline/promise_table.py to generate the ten-promise ledger.")
    else:
        a, b, c, d = st.columns(4, gap="medium")

        a.metric("Tracked promises", len(promise_df))

        b.metric(
            "Explicitly met",
            int((promise_df["status_group"] == "Met").sum())
        )

        c.metric(
            "Adverse outcomes",
            int((promise_df["status_group"] == "Missed / not delivered").sum())
        )

        d.metric(
            "Not testable",
            int((promise_df["status_group"] == "Not testable").sum())
        )
        st.markdown('<div class="section-heading">The ten-promise scorecard</div>', unsafe_allow_html=True)
        promise_tiles(promise_df)
        st.markdown('<div class="section-heading">How far can each claim be checked?</div>', unsafe_allow_html=True)
        with st.container():
            ev = promise_df["evidence_group"].value_counts()
            fige = go.Figure()
            colours = {"Verifiable": "#4FD1BD", "Partly verifiable": "#E8BC6A", "Not independently verifiable": "#F0839A", "Unclassified": "#8D889F"}
            for grade, count in ev.items():
                fige.add_trace(go.Bar(x=[count], y=[""], orientation="h", name=grade, marker=dict(color=colours[grade], line=dict(color="#171127", width=3)),
                    text=[str(count)], textposition="inside", insidetextanchor="middle", textfont=dict(color="#171127", size=15),
                    hovertemplate=grade + ": %{x}<extra></extra>"))
            style_chart(fige, 110, False)
            st.markdown(" &nbsp; ".join(f'<span style="color:{colours[g]}">■</span> {g}' for g in ev.index), unsafe_allow_html=True)
            fige.update_layout(barmode="stack")
            fige.update_xaxes(visible=False)
            fige.update_yaxes(visible=False)
            st.plotly_chart(fige, width="stretch", config={"displayModeBar":False})
            st.caption("The grade follows the ledger's verifiable field. Company-reported claims are not automatically treated as independently audited outcomes.")

        st.markdown('<div class="section-heading">Promise-by-promise assessment</div>', unsafe_allow_html=True)
        for _, item in promise_df.iterrows():
            status = str(item.get("status", "Review"))
            group = item.get("status_group", "Other / review")
            tone = "pill-good" if group == "Met" else "pill-risk" if group == "Missed / not delivered" else "pill-warn" if group in ["Largely met","Mixed / neutral","Not confirmed"] else "pill-neutral"
            deal = str(item.get("deal", "Deal"))
            promise = str(item.get("promise", "Promise detail unavailable"))
            outcome = str(item.get("outcome", "Outcome not recorded"))
            evidence = str(item.get("evidence", "Evidence detail unavailable"))
            next_step = str(item.get("next_step", ""))
            with st.expander(f"{deal}  ·  {promise[:105]}"):
                st.markdown(f'<span class="pill {tone}">{status}</span>', unsafe_allow_html=True)
                st.markdown(f"**Outcome:** {outcome}")
                st.markdown(f"**Evidence:** {evidence}")
                if next_step and next_step.lower() != "nan":
                    st.markdown(f"**Next diligence step:** {next_step}")
                st.caption(f"Type: {item.get('kind','—')} · Date made: {item.get('date_made','—')} · Deadline: {item.get('deadline') if pd.notna(item.get('deadline')) else 'n/a'} · Verifiability: {item.get('verifiable','—')}")

        with st.expander("Dated management statement timeline"):
            safe_table(promise_timeline_df)
        with st.expander("Synergy-realisation evidence table"):
            safe_table(synergy_df)

# ============================== PAGE 6: SHAREHOLDER OUTCOMES ================
elif page == "Shareholder outcomes":
    st.markdown('<div class="eyebrow">06 / Shareholder outcomes</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Did shareholders participate in the value creation?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Post-close returns are shown only when the project has a corresponding output file. They are descriptive comparisons, not causal attribution or risk-adjusted alpha.</div>', unsafe_allow_html=True)
    if post_close_df.empty:
        st.info("No post-close tracker output was found in cache. Run the existing flagship post-close tracking script to populate this section; no return series is fabricated.")
    else:
        st.caption(f"Loaded source file: {post_close_path.name}")
        numeric_return_cols = [c for c in post_close_df.columns if "return" in c.lower()]
        if numeric_return_cols:
            deal_col = next((c for c in ["deal","Deal"] if c in post_close_df.columns), None)
            selected_cols = [c for c in numeric_return_cols if "relative" in c.lower()]
            if not selected_cols:
                selected_cols = numeric_return_cols
            if deal_col:
                chartdf = post_close_df[[deal_col] + selected_cols].melt(id_vars=deal_col, var_name="Return window", value_name="Return")
                chartdf["Return"] = pd.to_numeric(chartdf["Return"], errors="coerce")
                chartdf = chartdf.dropna(subset=["Return"])
                if not chartdf.empty:
                    chartdf["Months"] = chartdf["Return window"].str.extract(r"(\d+)mo")[0].astype(int)
                    windows = sorted(chartdf["Months"].unique())
                    months = st.radio("Months after closing", windows, index=len(windows) - 1, horizontal=True)
                    view = chartdf[chartdf["Months"] == months].sort_values("Return")
                    behind = int((view["Return"] < 0).sum())
                    st.markdown(f"#### {behind} of {len(view)} acquirers trailed the Nifty at {months} months")
                    st.caption("Lines above +100% are cut short; the label shows the true figure.")
                    fig = go.Figure()
                    for name, value in zip(view[deal_col], view["Return"]):
                        colour = "#4FD1BD" if value >= 0 else "#F0839A"
                        shown = min(value, 1.0)  # true value stays in the label
                        label = f"{value:+.0%}"
                        fig.add_trace(go.Scatter(x=[0, shown], y=[name, name], mode="lines", line=dict(color=colour, width=3), hoverinfo="skip"))
                        fig.add_trace(go.Scatter(x=[shown], y=[name], mode="markers+text", marker=dict(size=16, color=colour),
                            text=[label], textposition="top center", textfont=dict(color=colour, size=13),
                            hovertemplate=f"{name}: {value:+.1%}<extra></extra>"))
                    fig.add_vline(x=0, line_color="#D8C5EA", line_width=1)
                    style_chart(fig, 380, False)
                    fig.update_xaxes(tickformat=".0%", range=[-1.0, 1.3], nticks=5, showgrid=False, title="Return vs Nifty 50")
                    fig.update_yaxes(showgrid=False)
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
                else:
                    st.info("The tracker file exists, but its return fields are blank or non-numeric for the selected sample.")
            with st.expander("Source figures"):
                safe_table(post_close_df)
        else:
            st.warning("The post-close file was found but no return columns were identified. Review its schema before plotting.")
            safe_table(post_close_df)

    st.markdown('<div class="section-heading">Market-analysis caveats</div>', unsafe_allow_html=True)
    st.markdown("- Close-date entry price and benchmark date must use a consistent convention.\n- A simple stock return minus Nifty return is an excess-return diagnostic, not a risk-adjusted alpha estimate.\n- Corporate actions, dividends, splits, ticker changes and delistings can affect comparability.\n- Different deal-close dates create different market regimes and event windows.")

# ============================== PAGE 7: GOVERNANCE ===========================
else:
    st.markdown('<div class="eyebrow">07 / Evidence, controls & methodology</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">A research process built for scrutiny</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Source integrity, calculation controls and explicit unresolved items—so a reviewer can challenge the work without guessing how an output was produced.</div>', unsafe_allow_html=True)
    t1,t2,t3,t4 = st.tabs(["Input audit","Valuation outputs","Model policy","Peer controls"])
    with t1:
        st.markdown("#### Input verification report")
        if not verify_df.empty and "verification_status" in verify_df.columns:
            counts = verify_df["verification_status"].value_counts()
            c1,c2,c3 = st.columns(3)
            c1.metric("Deals reviewed", len(verify_df))
            c2.metric("Deals with recorded caveats", int((verify_df["verification_status"] == "REVIEW REQUIRED").sum()))
            c3.metric("Hard failures", int((verify_df["verification_status"] == "FAIL").sum()))
        safe_table(verify_df.replace({"verification_status": {"REVIEW REQUIRED": "Caveats recorded"}}))
        st.markdown("#### Raw deal terms")
        safe_table(deal_df)
    with t2:
        st.markdown("#### Calculated deal terms")
        safe_table(calculated_df)
        st.markdown("#### Reverse DCF output")
        safe_table(reverse_df)
        st.markdown("#### Price-implied versus historical growth source table")
        safe_table(price_test_df)
    with t3:
        st.markdown("#### Core FCFF model conventions")
        st.markdown("- Forecast horizon: **10 years**.\n- Years 1–5: constant revenue growth at the solved rate.\n- Years 6–10: linear fade to **5.0%** terminal growth.\n- EBIT margin ramps linearly to target over five years.\n- FCFF deducts incremental revenue divided by sales-to-capital.\n- Tax rate: **25.17%**.\n- Negative forecast EBIT receives no tax benefit under the existing model convention; terminal FCFF uses positive tax. This asymmetry is disclosed and requires review before any change.")
        st.warning("A reverse-DCF output is a model-implied hurdle, not proof of overpayment. Conclusions are conditional on WACC, target margin, reinvestment efficiency, terminal growth and data quality.")
        st.markdown("#### Valuation limitations")
        for deal,status,detail in [
            ("PVR–INOX","Provisional","Lease liabilities are not reconciled. The reverse DCF uses the FY22 base; the FY20 rows above are blocked and not used."),
            ("Adani–Ambuja/ACC","Published EV","Uses Holcim's EV; net cash is derived. No reverse DCF without a verified starting margin."),
            ("Zomato–Blinkit","Provisional","Equity value is used as an EV proxy; standalone net debt is unavailable."),
            ("HDFC–HDFC Bank","Separate method","Use bank-appropriate valuation methods; do not force EV/EBITDA analysis."),
        ]:
            html_panel(deal, f'<span class="pill pill-warn">{status}</span><div style="height:7px"></div><div class="panel-sub">{detail}</div>')
    with t4:
        st.markdown("#### Peer-control data")
        safe_table(peer_df)
        st.caption("Peer comparisons are only as reliable as the period alignment, metric definition and sample selection used in the source file.")

# -------------------------------- FOOTER -------------------------------------
st.markdown(
    '<div class="footer">NSEDEALTRACKER · INDEPENDENT STUDENT RESEARCH · INDIA M&A ANALYSIS · SOURCE-LED · NOT INVESTMENT ADVICE</div>',
    unsafe_allow_html=True,
)
