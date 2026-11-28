
from pathlib import Path
import sys
from dataclasses import replace
from datetime import datetime
from html import escape

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------
# PATHS AND MODEL
# ------------------------------------------------------------

DATA_DIR = Path(__file__).resolve().parent
ROOT = DATA_DIR.parent

sys.path.insert(0, str(DATA_DIR))

from dcf_engine import CASES, solve_implied_growth, sensitivity_grid

DEAL_FILE = DATA_DIR / "deal_terms.csv"
CALCULATED_FILE = ROOT / "cache" / "deal_terms_calculated.csv"
REVERSE_DCF_FILE = ROOT / "cache" / "reverse_dcf.csv"
VERIFY_FILE = ROOT / "cache" / "input_verification_report.csv"
PROMISE_FILE = ROOT / "cache" / "promise_timeline.csv"
SYNERGY_FILE = ROOT / "cache" / "synergy_realization.csv"

st.set_page_config(
    page_title="NSEDealTracker | India M&A Research",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# DESIGN SYSTEM
# ------------------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #07111f;
    --bg2: #0a1727;
    --panel: #101f31;
    --panel2: #14263a;
    --panel3: #182d43;
    --line: #263b52;
    --text: #edf3fa;
    --muted: #91a4b9;
    --gold: #d6ad70;
    --gold2: #f0ca8d;
    --teal: #5bc2b1;
    --red: #e17d7d;
    --blue: #7da8d8;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 80% -10%, #18304a 0%, transparent 38%),
        linear-gradient(135deg, #07111f 0%, #091625 52%, #07111f 100%);
    color: var(--text);
}

.block-container {
    max-width: 1540px;
    padding: 1.8rem 2.4rem 4rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

h1, h2, h3, h4 {
    color: var(--text);
    font-family: 'Manrope', sans-serif;
    letter-spacing: -0.035em;
}

p, label, li {
    color: var(--muted);
}

[data-testid="stSidebar"] {
    background: #091625;
    border-right: 1px solid #20354b;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #14263a, #101e2e);
    border: 1px solid #263d55;
    border-radius: 13px;
    padding: 17px 19px;
    min-height: 112px;
}

[data-testid="stMetricLabel"] {
    color: #9db0c4;
    font-size: 0.78rem;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #f2f5f9;
    font-family: 'DM Mono', monospace;
    font-size: 1.8rem;
}

[data-testid="stMetricDelta"] {
    font-family: 'DM Mono', monospace;
}

div[data-testid="stTabs"] button {
    color: #9db0c4;
    font-weight: 600;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: var(--gold2);
    border-bottom-color: var(--gold);
}

.stSelectbox, .stMultiSelect, .stSlider {
    color: var(--text);
}

div[data-baseweb="select"] > div {
    background: #14263a;
    border-color: #314960;
}

.stButton > button {
    background: #d6ad70;
    color: #101a26;
    border: 0;
    border-radius: 8px;
    font-weight: 700;
}

.stButton > button:hover {
    background: #f0ca8d;
    color: #101a26;
}

hr {
    border-color: #263b52;
}

[data-testid="stDataFrame"] {
    border: 1px solid #263b52;
    border-radius: 10px;
}

.eyebrow {
    color: var(--gold);
    font-family: 'DM Mono', monospace;
    font-size: 0.70rem;
    letter-spacing: 0.19em;
    text-transform: uppercase;
    margin-bottom: 0.65rem;
}

.hero {
    padding: 1.5rem 0 1.7rem;
    border-bottom: 1px solid #263b52;
    margin-bottom: 1.6rem;
}

.hero-title {
    color: #f3f6fa;
    font-family: 'Manrope', sans-serif;
    font-size: clamp(2.6rem, 5.3vw, 4.8rem);
    font-weight: 800;
    letter-spacing: -0.065em;
    line-height: 1.02;
    margin: 0.2rem 0 0.8rem;
}

.hero-title span {
    color: var(--gold2);
}

.hero-sub {
    color: #a5b6c8;
    font-size: 1.02rem;
    line-height: 1.7;
    max-width: 780px;
    margin-bottom: 1rem;
}

.hero-meta {
    color: #71879d;
    font-family: 'DM Mono', monospace;
    font-size: 0.69rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

.panel {
    background: linear-gradient(145deg, #13253a, #0f1d2d);
    border: 1px solid #263d55;
    border-radius: 14px;
    padding: 1.25rem 1.35rem;
    margin-bottom: 1rem;
}

.panel-title {
    color: #eaf0f7;
    font-family: 'Manrope', sans-serif;
    font-weight: 700;
    font-size: 1rem;
    margin-bottom: 0.45rem;
}

.panel-sub {
    color: #91a4b9;
    font-size: 0.83rem;
    line-height: 1.55;
}

.big-number {
    color: #f2f5f9;
    font-family: 'DM Mono', monospace;
    font-size: 2rem;
    font-weight: 500;
    letter-spacing: -0.06em;
}

.gold-number {
    color: var(--gold2);
}

.teal-number {
    color: var(--teal);
}

.status-pill {
    display: inline-block;
    padding: 5px 9px;
    border-radius: 30px;
    background: rgba(91,194,177,.12);
    color: #77d5c4;
    border: 1px solid rgba(91,194,177,.28);
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.05em;
}

.warning-pill {
    display: inline-block;
    padding: 5px 9px;
    border-radius: 30px;
    background: rgba(214,173,112,.12);
    color: #e8c58f;
    border: 1px solid rgba(214,173,112,.28);
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
}

.section-heading {
    font-family: 'Manrope', sans-serif;
    color: #edf3fa;
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    margin: 1.2rem 0 0.3rem;
}

.section-description {
    color: #91a4b9;
    font-size: 0.86rem;
    margin-bottom: 1rem;
}

.quote {
    border-left: 3px solid var(--gold);
    background: rgba(214,173,112,.07);
    padding: 1rem 1.2rem;
    border-radius: 0 9px 9px 0;
    color: #dce5ef;
    line-height: 1.65;
    margin: 1rem 0;
}

.sidebar-brand {
    font-family: 'Manrope', sans-serif;
    font-size: 1.4rem;
    font-weight: 800;
    letter-spacing: -0.05em;
    color: #f4f6f9;
}

.sidebar-brand span {
    color: var(--gold2);
}

.sidebar-caption {
    color: #8298ae;
    font-family: 'DM Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.footer {
    color: #6f849a;
    border-top: 1px solid #263b52;
    padding-top: 1rem;
    margin-top: 2rem;
    font-family: 'DM Mono', monospace;
    font-size: 0.66rem;
    letter-spacing: 0.05em;
}

div[data-testid="stAlert"] {
    background: #14263a;
    border: 1px solid #344b63;
    color: #dce5ef;
}

</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------
# DATA HELPERS
# ------------------------------------------------------------

@st.cache_data
def read_csv(path_string):
    path = Path(path_string)
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def money(value):
    if value is None or pd.isna(value):
        return "N/A"
    return f"₹{value:,.1f} Cr"


def pct(value):
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:.1%}"


deal_df = read_csv(str(DEAL_FILE))
calculated_df = read_csv(str(CALCULATED_FILE))
reverse_df = read_csv(str(REVERSE_DCF_FILE))
verify_df = read_csv(str(VERIFY_FILE))
promise_df = read_csv(str(PROMISE_FILE))
synergy_df = read_csv(str(SYNERGY_FILE))

# Keep the model assumptions from dcf_engine.py.
# Refresh Zomato's EV proxy from the corrected deal CSV.
# PVR is deliberately excluded until acquisition-date EV is reconciled.

active_cases = {
    name: case
    for name, case in CASES.items()
    if "PVR" not in name
}

if not deal_df.empty:
    zomato_row = deal_df[deal_df["deal"].astype(str).str.contains("Zomato", case=False, na=False)]
    if not zomato_row.empty and pd.notna(zomato_row.iloc[0].get("equity_value_cr")):
        active_cases["Zomato–Blinkit"] = replace(
            active_cases["Zomato–Blinkit"],
            ev_cr=float(zomato_row.iloc[0]["equity_value_cr"]),
            source_note="Corrected implied 100% equity value from deal_terms.csv. Used as a provisional EV proxy because standalone net debt is unavailable.",
        )


# ------------------------------------------------------------
# PLOTLY THEME
# ------------------------------------------------------------

def style_chart(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#b6c5d5", size=12),
        title_font=dict(family="Manrope", color="#edf3fa", size=16),
        height=height,
        margin=dict(l=15, r=20, t=35, b=25),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#a9b9ca"),
        ),
        xaxis=dict(
            gridcolor="rgba(115,145,175,.13)",
            zerolinecolor="rgba(115,145,175,.2)",
        ),
        yaxis=dict(
            gridcolor="rgba(115,145,175,.13)",
            zerolinecolor="rgba(115,145,175,.2)",
        ),
    )
    return fig


def solve_case(case, target_margin=None, wacc=None, sales_to_capital=None):
    return solve_implied_growth(
        case.ev_cr,
        revenue=case.revenue_cr,
        start_margin=case.start_margin,
        target_margin=case.target_margin if target_margin is None else target_margin,
        wacc=case.wacc if wacc is None else wacc,
        sales_to_capital=case.sales_to_capital if sales_to_capital is None else sales_to_capital,
    )


def html_panel(title, body):
    st.markdown(
        f'<div class="panel"><div class="panel-title">{title}</div>{body}</div>',
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

with st.sidebar:
    st.markdown(
        '<div class="sidebar-brand">◈ NSE<span>Deal</span>Tracker</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="sidebar-caption">Independent M&A research · India</div>',
        unsafe_allow_html=True,
    )
    st.divider()

    page = st.radio(
        "RESEARCH TERMINAL",
        [
            "Executive overview",
            "Reverse DCF laboratory",
            "Sensitivity analysis",
            "Deal universe",
            "Evidence & methodology",
        ],
        label_visibility="visible",
    )

    st.divider()
    st.markdown("**MODEL FRAMEWORK**")
    st.caption("10-year FCFF valuation")
    st.caption("Years 1–5: constant growth")
    st.caption("Years 6–10: fade to 5%")
    st.caption("Tax rate: 25.17%")
    st.caption("Terminal growth: 5.00%")

    st.divider()
    st.markdown(
        '<div class="sidebar-caption">Research build · 27 Nov 2026</div>',
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# TOP HEADER
# ------------------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="eyebrow">Independent M&A research · India · 2014—2023</div>
    <div class="hero-title">The Price of <span>Growth.</span></div>
    <div class="hero-sub">
        Did acquisition prices hold up — and did the promises?
        A research-led examination of Indian mergers and acquisitions,
        the expectations embedded in deal valuations, and what management
        subsequently delivered.
    </div>
    <div class="hero-meta">
        SIX FLAGSHIP TRANSACTIONS &nbsp;·&nbsp;
        FOURTEEN COMPARISON DEALS &nbsp;·&nbsp;
        EVIDENCE BEFORE CONCLUSIONS
    </div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# PAGE 1 — EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive overview":

    st.markdown('<div class="eyebrow">01 / Executive briefing</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-heading">Research at a glance</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-description">A consolidated view of the research programme and its current analytical coverage.</div>',
        unsafe_allow_html=True,
    )

    a, b, c, d = st.columns(4)
    a.metric("Flagship transactions", "06")
    b.metric("Comparison transactions", "14")
    c.metric("Active DCF cases", "03")
    d.metric("Management promises", "10")

    st.markdown("")
    left, right = st.columns([1.35, 1], gap="large")

    with left:
        st.markdown(
            '<div class="section-heading">The central question</div>',
            unsafe_allow_html=True,
        )
        st.markdown("""
        <div class="panel">
            <div class="eyebrow">THE RESEARCH THESIS</div>
            <div style="font-family:Manrope;font-size:1.55rem;font-weight:800;line-height:1.3;color:#f1f5fa;">
                What did the buyer pay for — and what did the business actually deliver?
            </div>
            <div style="height:12px"></div>
            <div class="panel-sub">
                The analysis connects three independent dimensions:
                valuation expectations, management commitments and
                shareholder outcomes.
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-heading">Three research pillars</div>', unsafe_allow_html=True)

        p1, p2, p3 = st.columns(3)
        with p1:
            html_panel(
                "01 · PRICE",
                '<div class="big-number gold-number">DCF</div>'
                '<div class="panel-sub">Reverse valuation, deal premiums, implied growth and sensitivity.</div>',
            )
        with p2:
            html_panel(
                "02 · DELIVERY",
                '<div class="big-number teal-number">10</div>'
                '<div class="panel-sub">Management promises, deadlines, outcomes and evidence quality.</div>',
            )
        with p3:
            html_panel(
                "03 · MARKET",
                '<div class="big-number">NIFTY</div>'
                '<div class="panel-sub">Post-close shareholder returns compared with market benchmarks.</div>',
            )

    with right:
        st.markdown(
            '<div class="section-heading">Research integrity</div>',
            unsafe_allow_html=True,
        )
        html_panel(
            "Evidence-first approach",
            '<span class="status-pill">NO FABRICATED VALUES</span>'
            '<div style="height:10px"></div>'
            '<div class="panel-sub">Missing financial inputs remain missing. Provisional valuations are labelled. Model outputs are not presented as proof of acquisition success or failure.</div>',
        )
        html_panel(
            "Current valuation coverage",
            '<div style="display:flex;justify-content:space-between;margin:7px 0">'
            '<span class="panel-sub">Sun Pharma–Ranbaxy</span><span class="status-pill">CALCULABLE</span></div>'
            '<div style="display:flex;justify-content:space-between;margin:7px 0">'
            '<span class="panel-sub">LTI–Mindtree</span><span class="status-pill">CALCULABLE</span></div>'
            '<div style="display:flex;justify-content:space-between;margin:7px 0">'
            '<span class="panel-sub">Zomato–Blinkit</span><span class="warning-pill">PROVISIONAL</span></div>'
            '<div style="display:flex;justify-content:space-between;margin:7px 0">'
            '<span class="panel-sub">PVR–INOX</span><span class="warning-pill">EV PENDING</span></div>',
        )
        st.caption("HDFC is treated separately as a financial institution. Adani–Ambuja/ACC remains pending EV and minority-interest reconciliation.")

    st.markdown('<div class="section-heading">Reverse DCF — base-case results</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-description">Model-implied annual revenue growth during years 1–5, using the current active model assumptions.</div>',
        unsafe_allow_html=True,
    )

    rows = []
    for name, case in active_cases.items():
        result = solve_case(case)
        rows.append({
            "Transaction": name,
            "Valuation base": money(case.ev_cr),
            "Starting revenue": money(case.revenue_cr),
            "WACC": pct(case.wacc),
            "Target EBIT margin": pct(case.target_margin),
            "Implied growth": pct(result.get("growth")),
            "Prior growth record": pct(case.prior_growth),
            "Status": "Provisional" if "Zomato" in name else "Modelled",
        })

    results_df = pd.DataFrame(rows)
    st.dataframe(results_df, use_container_width=True, hide_index=True)

    chart_rows = []
    for name, case in active_cases.items():
        result = solve_case(case)
        if result.get("growth") is not None:
            chart_rows.extend([
                {"Deal": name, "Measure": "Price-implied growth", "Growth": result["growth"]},
                {"Deal": name, "Measure": "Prior growth record", "Growth": case.prior_growth},
            ])

    if chart_rows:
        chart_df = pd.DataFrame(chart_rows)
        fig = px.bar(
            chart_df,
            x="Deal",
            y="Growth",
            color="Measure",
            barmode="group",
            text_auto=".1%",
            color_discrete_map={
                "Price-implied growth": "#d6ad70",
                "Prior growth record": "#5bc2b1",
            },
        )
        fig.update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="Annual growth")
        style_chart(fig, 390)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="quote">
        A reverse-DCF result is a model-implied hurdle, not proof that an acquisition was overpaid.
        Its interpretation depends on margin, WACC, reinvestment and terminal assumptions.
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# PAGE 2 — REVERSE DCF LABORATORY
# ============================================================

elif page == "Reverse DCF laboratory":

    st.markdown('<div class="eyebrow">02 / Valuation laboratory</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-heading">What growth was priced in?</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-description">Change the operating assumptions and observe the revenue-growth hurdle required to support the selected valuation.</div>',
        unsafe_allow_html=True,
    )

    selected_name = st.selectbox("Select transaction", list(active_cases.keys()))
    case = active_cases[selected_name]

    left, right = st.columns([0.85, 1.5], gap="large")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**MODEL INPUTS**")
        st.caption(f"Starting revenue: {money(case.revenue_cr)}")
        st.caption(f"Starting EBIT margin: {pct(case.start_margin)}")
        st.caption(f"Valuation base: {money(case.ev_cr)}")

        margin = st.slider(
            "Target EBIT margin",
            min_value=2.0,
            max_value=30.0,
            value=float(case.target_margin * 100),
            step=0.5,
        ) / 100

        wacc = st.slider(
            "WACC",
            min_value=7.0,
            max_value=22.0,
            value=float(case.wacc * 100),
            step=0.1,
        ) / 100

        s2c = st.slider(
            "Sales-to-capital ratio",
            min_value=0.5,
            max_value=5.0,
            value=float(case.sales_to_capital),
            step=0.1,
        )

        st.markdown("</div>", unsafe_allow_html=True)

    result = solve_case(case, margin, wacc, s2c)

    with right:
        st.markdown('<div class="eyebrow">MODEL OUTPUT</div>', unsafe_allow_html=True)
        m1, m2, m3 = st.columns(3)

        growth = result.get("growth")
        m1.metric(
            "Implied growth · Y1–Y5",
            pct(growth),
        )
        m2.metric(
            "Prior growth record",
            pct(case.prior_growth),
        )
        m3.metric(
            "Gap to prior record",
            f"{(growth-case.prior_growth)*100:+.1f} pp"
            if growth is not None else "N/A",
        )

        if growth is not None:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=[growth * 100],
                y=["Price-implied growth"],
                orientation="h",
                marker_color="#d6ad70",
                text=[f"{growth:.1%}"],
                textposition="outside",
                name="Price-implied growth",
            ))
            fig.add_trace(go.Bar(
                x=[case.prior_growth * 100],
                y=["Prior target record"],
                orientation="h",
                marker_color="#5bc2b1",
                text=[f"{case.prior_growth:.1%}"],
                textposition="outside",
                name="Prior growth record",
            ))
            fig.update_layout(
                barmode="group",
                xaxis_title="Annual revenue growth (%)",
                showlegend=False,
            )
            style_chart(fig, 300)
            st.plotly_chart(fig, use_container_width=True)

            gap = growth - case.prior_growth
            if gap > 0:
                st.markdown(
                    f'<div class="quote">At these assumptions, the valuation requires '
                    f'<b>{gap:.1%}</b> more annual revenue growth than the selected prior growth benchmark.</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="quote">At these assumptions, the implied growth hurdle is '
                    f'<b>{abs(gap):.1%}</b> below the selected prior growth benchmark.</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.warning(result.get("message", "No solution inside the model search range."))

        if "Zomato" in selected_name:
            st.warning(
                "Provisional valuation: equity value is used as an EV proxy because "
                "Blinkit's standalone acquisition-date net debt is not reconciled."
            )

    st.markdown('<div class="section-heading">Model notes</div>', unsafe_allow_html=True)
    st.caption(case.source_note)
    st.caption("The model searches from −5% to +150% annual growth. An out-of-range result is not converted into a fabricated point estimate.")


# ============================================================
# PAGE 3 — SENSITIVITY ANALYSIS
# ============================================================

elif page == "Sensitivity analysis":

    st.markdown('<div class="eyebrow">03 / Assumption risk</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-heading">How sensitive is the growth hurdle?</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-description">Explore how the implied growth changes when the cost of capital and target EBIT margin move around the base case.</div>',
        unsafe_allow_html=True,
    )

    selected_name = st.selectbox(
        "Select transaction",
        list(active_cases.keys()),
        key="sensitivity_case",
    )
    case = active_cases[selected_name]

    waccs, margins, grid = sensitivity_grid(case)
    labels = [f"{m:.0%}" for m in margins]
    ylabels = [f"{w:.1%}" for w in waccs]

    fig = go.Figure(data=go.Heatmap(
        z=grid,
        x=labels,
        y=ylabels,
        colorscale=[
            [0, "#173d4b"],
            [0.45, "#357f80"],
            [0.72, "#b68a52"],
            [1, "#e2b36f"],
        ],
        colorbar=dict(
            title="Implied CAGR %",
            tickfont=dict(color="#aebed0"),
            titlefont=dict(color="#aebed0"),
        ),
        hovertemplate=(
            "Target margin: %{x}<br>"
            "WACC: %{y}<br>"
            "Implied growth: %{z:.1f}%<extra></extra>"
        ),
    ))

    fig.update_layout(
        xaxis_title="Target EBIT margin",
        yaxis_title="WACC",
    )
    style_chart(fig, 480)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    <div class="quote">
        This interactive grid is a diagnostic around the selected base case.
        It should not be confused with the separately specified research
        sensitivity tables or with the distinct PVR FY22-base analysis.
    </div>
    """, unsafe_allow_html=True)

    sens_table = pd.DataFrame(
        grid,
        index=ylabels,
        columns=labels,
    )
    sens_table.index.name = "WACC"
    st.markdown("#### Sensitivity values")
    st.dataframe(
        sens_table.style.format("{:.1f}%", na_rep="—"),
        use_container_width=True,
    )


# ============================================================
# PAGE 4 — DEAL UNIVERSE
# ============================================================

elif page == "Deal universe":

    st.markdown('<div class="eyebrow">04 / Transaction coverage</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-heading">Flagship transaction universe</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-description">The six transactions selected for deeper analysis. Values below are drawn from the current deal terms and calculated outputs.</div>',
        unsafe_allow_html=True,
    )

    if deal_df.empty:
        st.warning("deal_terms.csv was not found. Check the data_pipeline folder.")
    else:
        view = deal_df.copy()

        calc_lookup = {}
        if not calculated_df.empty and "deal" in calculated_df.columns:
            for _, row in calculated_df.iterrows():
                calc_lookup[str(row["deal"])] = row.to_dict()

        output_rows = []
        for _, row in view.iterrows():
            deal = str(row.get("deal", ""))
            calc = calc_lookup.get(deal, {})

            output_rows.append({
                "Transaction": deal,
                "Announcement": row.get("announce_date", "—"),
                "Consideration": row.get("consideration", "—"),
                "Equity value": money(calc.get("calc_equity_cr", row.get("equity_value_cr"))),
                "Net debt": money(row.get("target_net_debt_cr")),
                "Enterprise value": money(calc.get("calc_ev_cr")),
                "Revenue": money(row.get("target_revenue_cr")),
                "EBITDA": money(row.get("target_ebitda_cr")),
            })

        st.dataframe(
            pd.DataFrame(output_rows),
            use_container_width=True,
            hide_index=True,
        )

    st.markdown('<div class="section-heading">Valuation treatment</div>', unsafe_allow_html=True)

    statuses = [
        ("Sun Pharma–Ranbaxy", "EV calculated", "Net debt supplied; original source verification remains necessary."),
        ("LTI–Mindtree", "EV calculated", "Negative net debt represents net cash; lease reconciliation remains necessary."),
        ("Zomato–Blinkit", "Provisional", "Equity value used as an EV proxy; standalone net debt is unavailable."),
        ("PVR–INOX", "Pending", "Historical acquisition-date EV and lease treatment require reconciliation."),
        ("Adani–Ambuja/ACC", "Pending", "Net debt and ACC minority-interest adjustment remain unresolved."),
        ("HDFC–HDFC Bank", "Separate method", "Bank valuation requires P/B, DDM or excess-return methods."),
    ]

    for name, status, description in statuses:
        with st.container(border=True):
            c1, c2 = st.columns([1, 2])
            c1.markdown(f"**{name}**")
            c2.markdown(f"`{status}` · {description}")


# ============================================================
# PAGE 5 — EVIDENCE AND METHODOLOGY
# ============================================================

else:

    st.markdown('<div class="eyebrow">05 / Evidence and methodology</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-heading">The evidence behind the conclusions</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-description">A transparent record of the available evidence, assumptions and unresolved research limitations.</div>',
        unsafe_allow_html=True,
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Input audit",
        "Promise ledger",
        "Synergy evidence",
        "Model methodology",
    ])

    with tab1:
        st.markdown("#### Input verification")
        if verify_df.empty:
            st.info("No input_verification_report.csv found. Run the input verification script.")
        else:
            st.dataframe(verify_df, use_container_width=True, hide_index=True)

        st.markdown("#### Calculated deal terms")
        if calculated_df.empty:
            st.info("No deal_terms_calculated.csv found. Run deal_terms.py.")
        else:
            st.dataframe(calculated_df, use_container_width=True, hide_index=True)

        st.markdown("#### Reverse DCF output")
        if reverse_df.empty:
            st.info("No reverse_dcf.csv found. Run reverse_dcf.py.")
        else:
            st.dataframe(reverse_df, use_container_width=True, hide_index=True)

    with tab2:
        st.markdown("#### Management promise timeline")
        if promise_df.empty:
            st.info(
                "No promise_timeline.csv found. Missing evidence is not fabricated. "
                "Run the existing promise-ledger pipeline to populate this section."
            )
        else:
            st.dataframe(promise_df, use_container_width=True, hide_index=True)

    with tab3:
        st.markdown("#### Synergy realization")
        if synergy_df.empty:
            st.info(
                "No synergy_realization.csv found. Run the existing synergy analysis "
                "to populate this section."
            )
        else:
            st.dataframe(synergy_df, use_container_width=True, hide_index=True)

    with tab4:
        st.markdown("#### Reverse DCF model conventions")
        st.markdown("""
        - Forecast horizon: **10 years**.
        - Tax rate: **25.17%**.
        - Terminal growth: **5.0%**.
        - Revenue growth remains constant in years 1–5.
        - Revenue growth fades linearly to 5% in years 6–10.
        - EBIT margin ramps linearly to the selected target over five years.
        - FCFF = NOPAT − incremental revenue / sales-to-capital.
        - Negative forecast EBIT receives no tax benefit in the existing model.
        - Terminal FCFF applies the positive-tax convention.
        """)

        st.warning(
            "The forecast and terminal tax conventions are asymmetric. "
            "This is preserved from the existing model and must be disclosed "
            "when interpreting or publishing results."
        )

        st.markdown("#### Research limitations")
        st.markdown("""
        - A reverse-DCF result is a model-implied growth hurdle, not proof of overpayment.
        - Zomato uses equity value as a provisional EV proxy because standalone net debt is unavailable.
        - PVR remains excluded from active DCF calculations pending historical EV reconciliation.
        - HDFC is a financial institution and requires bank-appropriate valuation methods.
        - Adani–Ambuja/ACC requires net-debt and minority-interest reconciliation.
        - Company-reported synergy progress is not automatically independently verified.
        - Post-close stock performance is descriptive, not a risk-adjusted causal estimate.
        """)

        st.markdown("#### Source and data discipline")
        st.caption(
            "The dashboard reads existing project outputs. It does not create missing "
            "financial data, replace source documents or silently fill missing values."
        )


# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------

st.markdown("""
<div class="footer">
    NSEDEALTRACKER &nbsp;·&nbsp;
    INDEPENDENT STUDENT RESEARCH &nbsp;·&nbsp;
    INDIA M&A ANALYSIS &nbsp;·&nbsp;
    NOT INVESTMENT ADVICE
</div>
""", unsafe_allow_html=True)
