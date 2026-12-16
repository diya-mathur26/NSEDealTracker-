from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import sys
from typing import Iterable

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
    page_title="NSEDealTracker | Executive M&A Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------- DESIGN SYSTEM -----------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');
:root {
 --bg:#090716; --bg2:#100B20; --panel:#17132B; --panel2:#21183B;
 --panel3:#2B2050; --line:#45336C; --text:#F7F4FF; --muted:#B8ACD3;
 --violet:#8B5CF6; --purple:#A855F7; --pink:#E879F9; --cyan:#45D6CF;
 --lime:#A3E635; --amber:#FBBF24; --red:#FB7185;
}
html,body,[class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:radial-gradient(ellipse at 78% -8%,rgba(124,58,237,.27),transparent 38%),
 radial-gradient(ellipse at 5% 38%,rgba(217,70,239,.10),transparent 30%),
 linear-gradient(135deg,#090716 0%,#100B20 55%,#090716 100%);color:var(--text);}
.block-container {max-width:1580px;padding:1.15rem 2rem 3.5rem;}
header[data-testid="stHeader"] {background:transparent;}
#MainMenu,footer {visibility:hidden;}
h1,h2,h3,h4 {font-family:'Manrope',sans-serif;color:var(--text);letter-spacing:-.04em;}
p,li,label {color:var(--muted);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#100B20,#0B0918);border-right:1px solid var(--line);}
[data-testid="stSidebar"] > div:first-child {padding-top:1.2rem;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:8px 10px;border-radius:10px;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:rgba(168,85,247,.14);}
[data-testid="stMetric"] {background:linear-gradient(145deg,#241A43,#17132B);border:1px solid #4A3674;
 border-radius:17px;padding:17px 18px;min-height:112px;box-shadow:0 10px 30px rgba(0,0,0,.18);
 transition:transform .18s ease,border-color .18s ease;}
[data-testid="stMetric"]:hover {transform:translateY(-2px);border-color:#B78BFF;}
[data-testid="stMetricLabel"] {color:#C9BCE4;font-size:.77rem;font-weight:700;}
[data-testid="stMetricValue"] {color:#FFF;font-family:'DM Mono',monospace;font-size:1.75rem;}
[data-testid="stMetricDelta"] {font-family:'DM Mono',monospace;}
[data-testid="stTabs"] button {color:#C9BCE4;font-weight:700;}
[data-testid="stTabs"] button[aria-selected="true"] {color:#E9D5FF;border-bottom-color:#B56BFF;}
div[data-baseweb="select"]>div {background:#21183B;border-color:#55417D;}
.stButton>button {background:linear-gradient(100deg,#7C3AED,#C026D3);color:white;border:0;border-radius:10px;font-weight:700;}
.stButton>button:hover {background:linear-gradient(100deg,#A78BFA,#F0ABFC);color:#160D28;}
hr {border-color:#45336C;}
[data-testid="stDataFrame"] {border:1px solid #45336C;border-radius:12px;}
.stPlotlyChart {border:1px solid rgba(139,92,246,.18);border-radius:16px;padding:4px;background:rgba(25,17,43,.34);}
.eyebrow {color:#C084FC;font:600 .68rem 'DM Mono',monospace;letter-spacing:.18em;text-transform:uppercase;margin-bottom:.45rem;}
.hero {padding:1.1rem 0 1.2rem;border-bottom:1px solid #45336C;margin-bottom:1.15rem;}
.hero-title {font:800 clamp(2.2rem,4vw,3.8rem)/1.03 'Manrope',sans-serif;letter-spacing:-.065em;color:#fff;margin:.15rem 0 .45rem;}
.hero-title span {background:linear-gradient(90deg,#C084FC,#E879F9 52%,#67E8F9);-webkit-background-clip:text;background-clip:text;color:transparent;}
.hero-sub {color:#B8ACD3;max-width:920px;font-size:.98rem;line-height:1.55;margin-bottom:.75rem;}
.hero-meta {color:#9384B3;font:500 .65rem 'DM Mono',monospace;letter-spacing:.10em;text-transform:uppercase;}
.panel {background:linear-gradient(145deg,#21183B,#17132B);border:1px solid #45336C;border-radius:17px;padding:1.05rem 1.15rem;margin-bottom:.9rem;box-shadow:0 10px 28px rgba(0,0,0,.12);}
.panel-title {color:#F7F4FF;font:700 1rem 'Manrope',sans-serif;margin-bottom:.35rem;}
.panel-sub {color:#B8ACD3;font-size:.82rem;line-height:1.55;}
.section-heading {font:800 1.28rem 'Manrope',sans-serif;color:#F7F4FF;letter-spacing:-.04em;margin:1rem 0 .22rem;}
.section-description {color:#AFA2CC;font-size:.84rem;margin-bottom:.8rem;line-height:1.5;}
.pill {display:inline-block;padding:5px 9px;border-radius:999px;font:600 .63rem 'DM Mono',monospace;letter-spacing:.04em;border:1px solid rgba(255,255,255,.1);}
.pill-good {color:#9AE6B4;background:rgba(52,211,153,.10);border-color:rgba(52,211,153,.28);}
.pill-warn {color:#FDE68A;background:rgba(251,191,36,.10);border-color:rgba(251,191,36,.28);}
.pill-risk {color:#FDA4AF;background:rgba(251,113,133,.10);border-color:rgba(251,113,133,.28);}
.pill-neutral {color:#D8B4FE;background:rgba(168,85,247,.12);border-color:rgba(168,85,247,.3);}
.quote {border-left:3px solid #A855F7;background:rgba(168,85,247,.09);padding:.9rem 1rem;border-radius:0 10px 10px 0;color:#E9D5FF;line-height:1.6;margin:.8rem 0;}
.sidebar-brand {font:800 1.35rem 'Manrope',sans-serif;color:white;letter-spacing:-.05em;}
.sidebar-brand span {color:#D8B4FE;}
.sidebar-caption {color:#9D8CBF;font:500 .62rem 'DM Mono',monospace;letter-spacing:.12em;text-transform:uppercase;}
.footer {color:#83749F;border-top:1px solid #45336C;padding-top:.9rem;margin-top:1.6rem;font:500 .63rem 'DM Mono',monospace;letter-spacing:.06em;}
div[data-testid="stAlert"] {background:#21183B;border:1px solid #55417D;color:#E9D5FF;}
[data-testid="stExpander"] {background:rgba(33,24,59,.45);border:1px solid #45336C;border-radius:12px;}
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
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#D8CFF0", size=11),
        title_font=dict(family="Manrope", color="#F7F4FF", size=15),
        height=height,
        margin=dict(l=18, r=18, t=38, b=28),
        showlegend=showlegend,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#C9BCE4", size=10)),
        xaxis=dict(gridcolor="rgba(184,172,211,.12)", zerolinecolor="rgba(184,172,211,.2)"),
        yaxis=dict(gridcolor="rgba(184,172,211,.12)", zerolinecolor="rgba(184,172,211,.2)"),
    )
    return fig


def donut_chart(labels, values, colors, centre_text, height=245):
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=.72,
        sort=False,
        textinfo="none",
        marker=dict(colors=colors, line=dict(color="#17132B", width=4)),
        hovertemplate="%{label}<br>%{value} item(s) · %{percent}<extra></extra>",
    ))
    fig.add_annotation(text=centre_text, x=.5, y=.5, showarrow=False,
                       font=dict(family="Manrope", size=20, color="#FFFFFF"))
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        height=height, margin=dict(l=4, r=4, t=8, b=34),
        legend=dict(orientation="h", y=-.12, x=.5, xanchor="center", font=dict(size=9, color="#C9BCE4")),
    )
    return fig


def safe_table(df: pd.DataFrame, height=None):
    """Render every dashboard table without passing an invalid None height."""
    if df is None or df.empty:
        st.info("No output is available yet. Run the relevant project pipeline to populate this section.")
        return

    table_kwargs = {
        "use_container_width": True,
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
    if "PVR" not in name and "HDFC" not in name and "Adani" not in name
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
        return "EV CALCULATED", "good", "Net debt is supplied; validate source and FX conversion before publication."
    if "lti" in name or "mindtree" in name:
        return "EV CALCULATED", "good", "Net cash is reflected as negative net debt; reconcile lease treatment."
    if "zomato" in name or "blinkit" in name:
        return "PROVISIONAL", "warn", "Equity value is used as an EV proxy because target net debt is not available."
    if "pvr" in name:
        return "PENDING", "risk", "Historical acquisition-date EV and lease treatment require reconciliation."
    if "adani" in name or "ambuja" in name:
        return "PENDING", "risk", "Acquisition-date net debt and ACC minority-interest treatment remain unresolved."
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
    st.markdown('<div class="sidebar-caption">Research build · 16 Dec 2026</div>', unsafe_allow_html=True)

# -------------------------------- TOP HEADER --------------------------------
st.markdown(
    """
<div class="hero">
  <div class="eyebrow">India M&A · 2014—2023 · Executive research terminal</div>
  <div class="hero-title">The Price of <span>Growth.</span></div>
  <div class="hero-sub">A transaction-level review of what buyers paid, the operating performance embedded in those prices,
  what management committed to deliver, and what the post-deal evidence can actually support.</div>
  <div class="hero-meta">6 FLAGSHIP DEALS &nbsp;·&nbsp; 14 COMPARISON DEALS &nbsp;·&nbsp; 10 TRACKED PROMISES &nbsp;·&nbsp; EVIDENCE-GRADED CONCLUSIONS</div>
</div>
""",
    unsafe_allow_html=True,
)

# ============================= PAGE 1: COMMAND CENTRE =======================
if page == "Executive command centre":
    st.markdown('<div class="eyebrow">01 / Executive briefing</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">Portfolio pulse</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">A senior-management view of transaction coverage, valuation status, operating hurdles and commitment delivery.</div>', unsafe_allow_html=True)

    promise_count = len(promise_df)
    dcf_count = len(active_cases)
    modelled_count = 2  # Sun Pharma and LTI are the two cases with a reconciled EV input in the current engine.
    provisional_count = 1 if "Zomato–Blinkit" in active_cases else 0
    deal_count = len(deal_df) if not deal_df.empty else 6
    comp_count = 14  # project research universe; not presented as a calculated KPI.
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Flagship transactions", f"{deal_count:02d}", help="Six transactions selected for the primary case-study analysis.")
    p2.metric("Management commitments", f"{promise_count:02d}" if promise_count else "10", help="Rows in cache/promise_table.csv, when available.")
    p3.metric("Live DCF cases", f"{dcf_count:02d}", help="Two modelled EV cases and one provisional Zomato equity-value proxy.")
    p4.metric("Comparison deals", f"{comp_count:02d}", help="Supporting comparison universe tracked in the research project.")

    main_col, rail_col = st.columns([1.75, 1], gap="large")
    with main_col:
        st.markdown('<div class="section-heading">Growth hurdle vs. historical record</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-description">The price-implied five-year revenue CAGR compared with each target\'s selected pre-deal growth benchmark. This is a valuation hurdle, not a return forecast.</div>', unsafe_allow_html=True)
        growth_rows = []
        for name, case in active_cases.items():
            result = solve_case(case)
            if result.get("growth") is not None:
                growth_rows.append({"Deal": name, "Growth measure": "Price-implied CAGR", "Growth": result["growth"], "Benchmark": case.prior_growth})
                growth_rows.append({"Deal": name, "Growth measure": "Prior target growth", "Growth": case.prior_growth, "Benchmark": case.prior_growth})
        if growth_rows:
            growth_df = pd.DataFrame(growth_rows)
            fig = px.bar(
                growth_df, x="Growth", y="Deal", color="Growth measure", barmode="group", orientation="h",
                text=growth_df["Growth"].map(lambda x: f"{x:.1%}"),
                color_discrete_map={"Price-implied CAGR": "#B56BFF", "Prior target growth": "#45D6CF"},
                category_orders={"Deal": list(active_cases.keys())[::-1]},
            )
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_xaxes(tickformat=".0%", title="Annual revenue growth", zeroline=True)
            fig.update_layout(barmode="group", height=335, margin=dict(l=8, r=58, t=10, b=28), legend=dict(orientation="h", y=1.12))
            style_chart(fig, 335)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Reverse-DCF cases did not return a solvable growth result under the current model inputs.")

    with rail_col:
        st.markdown('<div class="section-heading">Valuation coverage</div>', unsafe_allow_html=True)
        coverage_labels = ["EV modelled", "Provisional EV proxy", "EV pending", "Separate bank method"]
        coverage_values = [2, 1, 2, 1]
        coverage_colors = ["#8B5CF6", "#E879F9", "#FB7185", "#45D6CF"]
        st.plotly_chart(donut_chart(coverage_labels, coverage_values, coverage_colors, "6<br>DEALS", 245), use_container_width=True, config={"displayModeBar": False})
        st.caption("Two modelled EV cases · one provisional proxy · two pending reconciliations · one bank-specific method.")

    st.markdown("")
    ring_a, ring_b, ring_c = st.columns([1, 1, 1.15], gap="large")
    with ring_a:
        st.markdown('<div class="section-heading">Promise outcomes</div>', unsafe_allow_html=True)
        if not promise_df.empty:
            groups = promise_df["status_group"].value_counts()
            labels = groups.index.tolist()
            vals = groups.values.tolist()
            color_map = {"Met":"#45D6CF", "Largely met":"#A3E635", "Mixed / neutral":"#FBBF24", "Not confirmed":"#C084FC", "Missed / not delivered":"#FB7185", "Not testable":"#64748B", "Other / review":"#94A3B8"}
            st.plotly_chart(donut_chart(labels, vals, [color_map.get(x, "#94A3B8") for x in labels], f"{len(promise_df)}<br>PROMISES", 250), use_container_width=True, config={"displayModeBar": False})
            st.caption("Status groups are a display summary; see the full promise ledger for exact wording.")
        else:
            st.info("Promise ledger not found.")
    with ring_b:
        st.markdown('<div class="section-heading">Evidence quality</div>', unsafe_allow_html=True)
        if not promise_df.empty and "evidence_group" in promise_df:
            groups = promise_df["evidence_group"].value_counts()
            labels = groups.index.tolist(); vals = groups.values.tolist()
            colors = ["#45D6CF" if "Verifiable" == x else "#FBBF24" if "Partly" in x else "#FB7185" if "Not independently" in x else "#64748B" for x in labels]
            st.plotly_chart(donut_chart(labels, vals, colors, "EVIDENCE<br>MIX", 250), use_container_width=True, config={"displayModeBar": False})
            st.caption("Evidence grade is based on each ledger row's verifiability field, not a subjective quality score.")
        else:
            st.info("No promise evidence classification is loaded.")
    with ring_c:
        st.markdown('<div class="section-heading">Consideration structure</div>', unsafe_allow_html=True)
        if not deal_df.empty and "consideration" in deal_df:
            mix = deal_df["consideration"].fillna("Not specified").str.title().value_counts()
            st.plotly_chart(donut_chart(mix.index.tolist(), mix.values.tolist(), ["#8B5CF6", "#E879F9", "#45D6CF", "#FBBF24"], f"{len(deal_df)}<br>DEALS", 250), use_container_width=True, config={"displayModeBar": False})
            st.caption("Transaction-level consideration label from deal_terms.csv; not a consideration-value weighting.")
        else:
            st.info("Deal consideration inputs are not loaded.")

    st.markdown('<div class="section-heading">Executive watchlist</div>', unsafe_allow_html=True)
    watch = [
        ("Zomato–Blinkit", "High growth hurdle", "The provisional equity-value proxy implies a demanding growth hurdle; net debt remains unavailable."),
        ("LTI–Mindtree", "Margin delivery", "The 200 bps margin commitment is assessed against the pre-merger baseline; latest in-window margin remains below it."),
        ("PVR–INOX", "Valuation reconciliation", "Historical acquisition-date EV and lease treatment must be reconciled before using the FY20 DCF case."),
        ("Adani–Ambuja/ACC", "Enterprise value bridge", "Acquisition-date net debt and ACC minority interest remain unresolved."),
    ]
    cols = st.columns(2)
    for i, (deal, tag, detail) in enumerate(watch):
        with cols[i % 2]:
            html_panel(deal, f'<span class="pill pill-warn">{tag}</span><div style="height:8px"></div><div class="panel-sub">{detail}</div>')

    st.markdown('<div class="section-heading">Recent transaction milestones</div>', unsafe_allow_html=True)
    if not deal_df.empty and {"deal", "announce_date", "close_date"}.issubset(deal_df.columns):
        milestone = deal_df[["deal", "announce_date", "close_date", "consideration"]].copy()
        milestone = milestone.sort_values("close_date", ascending=False)
        milestone.columns = ["Transaction", "Announcement", "Completion", "Consideration"]
        safe_table(milestone, height=245)

# ============================== PAGE 2: VALUATION ============================
elif page == "Valuation & reverse DCF":
    st.markdown('<div class="eyebrow">02 / Valuation laboratory</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">What operating performance was priced in?</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-description">Solve for the first-five-year revenue growth rate that supports the transaction valuation under explicit WACC, EBIT margin and reinvestment assumptions.</div>', unsafe_allow_html=True)

    selected = st.selectbox("Select transaction", list(active_cases.keys()))
    case = active_cases[selected]
    left, right = st.columns([.82, 1.5], gap="large")
    with left:
        html_panel("Transaction inputs", f"<div class='panel-sub'>Valuation base: <b>{money(case.ev_cr)}</b><br>Starting revenue: <b>{money(case.revenue_cr)}</b><br>Starting EBIT margin: <b>{percent(case.start_margin)}</b><br>Selected historical growth: <b>{percent(case.prior_growth)}</b></div>")
        target_margin = st.slider("Target EBIT margin", 2.0, 30.0, float(case.target_margin * 100), .5, key="vp_margin") / 100
        wacc = st.slider("WACC", 7.0, 22.0, float(case.wacc * 100), .1, key="vp_wacc") / 100
        s2c = st.slider("Sales-to-capital ratio", .5, 5.0, float(case.sales_to_capital), .1, key="vp_s2c")
        st.caption("The model uses a 10-year FCFF forecast, 25.17% tax rate, 5% terminal growth and a five-year margin ramp.")
    result = solve_case(case, target_margin, wacc, s2c)
    growth = result.get("growth")
    with right:
        k1, k2, k3 = st.columns(3)
        k1.metric("Implied 5Y CAGR", percent(growth))
        k2.metric("Historical benchmark", percent(case.prior_growth))
        k3.metric("Growth premium / (discount)", f"{(growth-case.prior_growth)*100:+.1f} pp" if growth is not None else "N/A")
        if growth is not None:
            gauge = go.Figure(go.Indicator(
                mode="gauge+number", value=growth * 100,
                number={"suffix":"%", "font":{"family":"DM Mono", "color":"#FFFFFF", "size":30}},
                title={"text":"Price-implied revenue CAGR · first five years", "font":{"color":"#D8CFF0", "size":13}},
                gauge={"axis":{"range":[-5,150],"tickcolor":"#B8ACD3"},
                       "bar":{"color":"#C084FC"},"bgcolor":"#21183B","bordercolor":"#45336C",
                       "steps":[{"range":[-5,case.prior_growth*100],"color":"rgba(69,214,207,.18)"},
                                {"range":[case.prior_growth*100,150],"color":"rgba(232,121,249,.12)"}],
                       "threshold":{"line":{"color":"#45D6CF","width":4},"thickness":.8,"value":case.prior_growth*100}},
            ))
            style_chart(gauge, 280, False)
            st.plotly_chart(gauge, use_container_width=True, config={"displayModeBar":False})
            comp = pd.DataFrame({"Benchmark": ["Historical growth", "Price-implied growth"], "CAGR": [case.prior_growth, growth]})
            fig = px.bar(comp, x="Benchmark", y="CAGR", color="Benchmark", text=comp["CAGR"].map(lambda x:f"{x:.1%}"),
                         color_discrete_sequence=["#45D6CF", "#B56BFF"])
            fig.update_traces(textposition="outside")
            fig.update_yaxes(tickformat=".0%", title="Annual revenue CAGR")
            style_chart(fig, 280, False)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
        else:
            st.warning(result.get("message", "No solution within the model's search range."))
    if "Zomato" in selected:
        st.warning("Provisional case: the 100% implied equity value is used as an EV proxy because standalone acquisition-date net debt is not available.")
    st.markdown('<div class="section-heading">Interpretation & model audit trail</div>', unsafe_allow_html=True)
    gap = growth - case.prior_growth if growth is not None else np.nan
    if pd.notna(gap):
        interpretation = f"At the selected assumptions, the transaction valuation requires {abs(gap):.1%} {'more' if gap >= 0 else 'less'} annual revenue growth than the chosen historical benchmark. This compares a model-implied hurdle with a backward-looking period; it is not a probability-weighted forecast or proof of overpayment."
        st.markdown(f'<div class="quote">{interpretation}</div>', unsafe_allow_html=True)
    st.caption(case.source_note)
    with st.expander("Model conventions and key assumptions"):
        st.markdown("- Forecast horizon: 10 years; revenue grows at the solved rate in years 1–5, then fades linearly to 5% in years 6–10.\n- EBIT margin ramps linearly from starting margin to target margin over five years.\n- FCFF deducts incremental revenue divided by sales-to-capital.\n- Tax rate: 25.17%; terminal growth: 5.0%.\n- The existing model applies no tax benefit to negative forecast EBIT, while terminal FCFF uses the positive-tax convention. This asymmetry is disclosed rather than silently corrected.")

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
    fig = go.Figure(go.Heatmap(
        z=z, x=labels, y=ylabels,
        colorscale=[[0,"#21183B"],[.30,"#5B21B6"],[.62,"#A855F7"],[1,"#F0ABFC"]],
        colorbar={"title":{"text":"Implied CAGR (%)","font":{"color":"#E9D5FF"}},"tickfont":{"color":"#D8CFF0"}},
        hovertemplate="Target EBIT margin: %{x}<br>WACC: %{y}<br>Implied CAGR: %{z:.1f}%<extra></extra>",
        connectgaps=False,
    ))
    fig.update_layout(xaxis_title="Target EBIT margin", yaxis_title="WACC")
    style_chart(fig, 440, False)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

    if not np.isnan(z).all():
        selected_wacc_idx = int(np.argmin(np.abs(np.array(waccs) - case.wacc)))
        curve = pd.DataFrame({"Target EBIT margin": margins, "Implied CAGR": z[selected_wacc_idx, :]})
        curve = curve.dropna()
        if not curve.empty:
            fig2 = px.line(curve, x="Target EBIT margin", y="Implied CAGR", markers=True,
                           color_discrete_sequence=["#E879F9"], text=curve["Implied CAGR"].map(lambda x:f"{x:.1f}%"))
            fig2.update_traces(line=dict(width=4), marker=dict(size=10), textposition="top center")
            fig2.update_xaxes(tickformat=".0%")
            fig2.update_yaxes(title="Implied revenue CAGR", ticksuffix="%")
            style_chart(fig2, 310, False)
            st.markdown('<div class="section-heading">Margin sensitivity at base WACC</div>', unsafe_allow_html=True)
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar":False})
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
                                   "Value":[row["Acquirer"],row["Target"],row["Announcement"],row["Close"],row["Consideration"],money(row["Revenue (₹ cr)"]),money(row["EBITDA (₹ cr)"]),percent(row["Premium (%)"])]})
            safe_table(detail, height=330)
        with right:
            st.markdown('<div class="section-heading">Valuation bridge</div>', unsafe_allow_html=True)
            bridge_items = [("Equity value", row["Equity value (₹ cr)"]), ("Net debt", deal_metric(deal_df[deal_df["deal"] == selected_deal].iloc[0], ["target_net_debt_cr"]) if "deal" in deal_df else np.nan), ("Enterprise value", row["Enterprise value (₹ cr)"])]
            bridge_df = pd.DataFrame([{"Component":k,"₹ crore":num(v)} for k,v in bridge_items if pd.notna(num(v))])
            if not bridge_df.empty:
                figb = px.bar(bridge_df, x="Component", y="₹ crore", color="Component", text=bridge_df["₹ crore"].map(lambda x:f"₹{x:,.0f} cr"), color_discrete_sequence=["#8B5CF6","#45D6CF","#E879F9"])
                figb.update_traces(textposition="outside")
                figb.update_layout(showlegend=False, yaxis_title="₹ crore", xaxis_title="")
                style_chart(figb, 300, False)
                st.plotly_chart(figb, use_container_width=True, config={"displayModeBar":False})
            else:
                st.info("A complete equity-to-enterprise-value bridge is not available for this transaction.")

        st.markdown('<div class="section-heading">Investment-committee watchpoints</div>', unsafe_allow_html=True)
        watchpoints = {
            "Sun Pharma-Ranbaxy":["CY2013 target financials are unaudited.","Net debt conversion uses an assumed INR/USD rate.","Headline premium depends on the unaffected-price reference chosen."],
            "LTI-Mindtree":["Negative net debt indicates net cash.","EBIT and EBITDA must not be interchanged.","Lease and net-cash reconciliation should be documented."],
            "Zomato-Blinkit":["Equity value is a provisional EV proxy; target net debt is unavailable.","FY22 revenue is stale versus the annualised May 2022 run-rate used in the DCF.","Do not present an unverified EBITDA multiple."],
            "PVR-INOX":["Historical acquisition-date EV requires reconciliation.","FY22 EBITDA is negative; EV/EBITDA is not meaningful.","Lease liabilities require consistent treatment; FY20 and FY22 DCF bases are separate."],
            "Adani-Ambuja/ACC":["Acquisition-date net debt remains unresolved.","ACC minority interest must be reflected in consolidated EV.","Consolidated EBITDA and transaction perimeter must align."],
            "HDFC-HDFC Bank":["Use bank-specific methods such as P/B, DDM or excess returns.","Do not apply industrial EV/EBITDA conventions to a bank.","Separate pro-forma EPS analysis from audited post-merger outcomes."],
        }
        matching = next((v for k,v in watchpoints.items() if k.lower().split("-")[0] in selected_deal.lower()), [explanation])
        for item in matching:
            st.markdown(f'<div class="quote">{item}</div>', unsafe_allow_html=True)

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
        a,b,c,d = st.columns(4)
        a.metric("Tracked promises", len(promise_df))
        a.metric("Explicitly met", int((promise_df["status_group"] == "Met").sum()))
        a.metric("Adverse outcomes", int((promise_df["status_group"] == "Missed / not delivered").sum()))
        a.metric("Not testable", int((promise_df["status_group"] == "Not testable").sum()))

        left, right = st.columns([1, 1.4], gap="large")
        with left:
            st.markdown('<div class="section-heading">Outcome distribution</div>', unsafe_allow_html=True)
            counts = promise_df["status_group"].value_counts()
            labels = counts.index.tolist(); vals = counts.values.tolist()
            cmap = {"Met":"#45D6CF","Largely met":"#A3E635","Mixed / neutral":"#FBBF24","Not confirmed":"#C084FC","Missed / not delivered":"#FB7185","Not testable":"#64748B","Other / review":"#94A3B8"}
            st.plotly_chart(donut_chart(labels, vals, [cmap.get(x,"#94A3B8") for x in labels], f"{len(promise_df)}<br>TRACKED", 300), use_container_width=True, config={"displayModeBar":False})
        with right:
            st.markdown('<div class="section-heading">Evidence verifiability</div>', unsafe_allow_html=True)
            ev = promise_df["evidence_group"].value_counts()
            evdf = pd.DataFrame({"Evidence grade":ev.index,"Count":ev.values})
            fige = px.bar(evdf, x="Count", y="Evidence grade", orientation="h", color="Evidence grade", text="Count",
                          color_discrete_sequence=["#45D6CF","#FBBF24","#FB7185","#64748B"])
            fige.update_traces(textposition="outside")
            style_chart(fige, 300, False)
            st.plotly_chart(fige, use_container_width=True, config={"displayModeBar":False})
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
                st.caption(f"Type: {item.get('kind','—')} · Date made: {item.get('date_made','—')} · Deadline: {item.get('deadline','—')} · Verifiability: {item.get('verifiable','—')}")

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
                    fig = px.bar(chartdf, x=deal_col, y="Return", color="Return window", barmode="group", text_auto=".1%",
                                 color_discrete_sequence=["#8B5CF6","#E879F9","#45D6CF"])
                    fig.update_yaxes(tickformat=".0%", title="Return / relative return")
                    style_chart(fig, 430)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("The tracker file exists, but its return fields are blank or non-numeric for the selected sample.")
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
            c2.metric("Review required", int((verify_df["verification_status"] == "REVIEW REQUIRED").sum()))
            c3.metric("Hard failures", int((verify_df["verification_status"] == "FAIL").sum()))
        safe_table(verify_df)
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
        st.markdown("#### Unresolved valuation treatment")
        for deal,status,detail in [
            ("PVR–INOX","Pending","Historical acquisition-date EV and lease-liability treatment remain to be reconciled; do not mix FY20 and FY22 bases."),
            ("Adani–Ambuja/ACC","Pending","Acquisition-date net debt and ACC minority-interest treatment remain unresolved."),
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
