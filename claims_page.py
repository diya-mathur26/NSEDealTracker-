"""NSEDealTracker dashboard.
Run from the project folder:  py -m streamlit run dashboard.py
Needs: streamlit pandas plotly.  Palette: midnight black, neon orange, white, grey.
"""
from html import escape as esc
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

HERE = Path(__file__).resolve().parent
CSV = [Path("cache/extracted_claims.csv"), HERE / "cache" / "extracted_claims.csv"]
ORANGE, INK, MUTED, PANEL, LINE = "#FF6A00", "#F2F4F8", "#8B93A7", "#11131A", "#242938"

st.set_page_config(page_title="NSEDealTracker", page_icon="📑", layout="wide", initial_sidebar_state="collapsed")
st.markdown(
    """<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Instrument+Sans:wght@400;500;600;700&display=swap');
:root{--bg:#0A0B10;--panel:#11131A;--panel2:#171A23;--line:#242938;--ink:#F2F4F8;--muted:#8B93A7;--o:#FF6A00;--os:rgba(255,106,0,.12);--ol:rgba(255,106,0,.55);--d:'Bricolage Grotesque',system-ui,sans-serif;}
.stApp{background:var(--bg);color:var(--ink);font-family:'Instrument Sans',system-ui,sans-serif;}
header[data-testid="stHeader"],footer,#MainMenu{display:none;}
.block-container{max-width:1100px;padding:2.5rem 1.5rem 4rem;}
.eyebrow{font-size:.78rem;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--o);margin-bottom:.8rem;}
h1.t{font-family:var(--d);font-weight:800;font-size:clamp(2rem,4.5vw,3.3rem);line-height:1.03;letter-spacing:-.035em;margin:0 0 .8rem;max-width:16em;}
h1.t span{color:var(--o);}
.sub{color:var(--muted);font-size:1.05rem;line-height:1.55;max-width:42em;margin:0 0 1.2rem;}
.headline{background:var(--o);color:#0A0B10;border-radius:12px;padding:1.1rem 1.4rem;font-family:var(--d);font-weight:700;font-size:1.2rem;line-height:1.4;margin:1rem 0;}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin-bottom:1rem;}
.stat{background:var(--panel);border:1px solid var(--line);border-top:3px solid var(--o);border-radius:12px;padding:1rem 1.3rem;}
.sv{font-family:var(--d);font-weight:800;font-size:2.2rem;line-height:1.05;letter-spacing:-.02em;}
.sl{color:var(--muted);font-size:.85rem;margin-top:.3rem;}
.sect{font-family:var(--d);font-weight:700;font-size:1.05rem;margin:1.8rem 0 .8rem;}
.k{font-size:.72rem;color:var(--muted);font-weight:700;letter-spacing:.14em;text-transform:uppercase;margin-bottom:.4rem;}
.card{background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--c,#FF6A00);border-radius:14px;padding:1.3rem 1.6rem;margin:0 0 1rem;}
.card h3{font-family:var(--d);font-weight:800;font-size:1.35rem;letter-spacing:-.02em;margin:0 0 .8rem;display:flex;justify-content:space-between;flex-wrap:wrap;gap:.6rem;align-items:center;}
.pill{display:inline-block;padding:.18rem .7rem;border-radius:999px;font-size:.76rem;font-weight:700;color:var(--c);border:1px solid var(--c);background:color-mix(in srgb,var(--c) 14%,transparent);}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:1.4rem;}
@media(max-width:760px){.g2,.stats{grid-template-columns:1fr;}}
.card p{margin:0;line-height:1.55;font-size:.98rem;}
.score{font-family:var(--d);font-weight:800;font-size:2.6rem;color:var(--o);line-height:1;}
.score.na{font-size:1.4rem;color:var(--muted);font-weight:600;}
.hb{background:var(--os);border:1px solid var(--ol);border-radius:12px;padding:1rem 1.2rem;}
.tag{display:inline-block;background:var(--o);color:#0A0B10;font-size:.68rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;padding:.15rem .55rem;border-radius:4px;margin-bottom:.6rem;}
.big{font-family:var(--d);font-weight:800;font-size:2.8rem;color:var(--o);letter-spacing:-.03em;line-height:1;}
.note{color:var(--muted);font-size:.88rem;margin-top:.8rem;}
button[data-baseweb="tab"] p{color:#F2F4F8!important;font-weight:600;font-size:1rem;}
button[data-baseweb="tab"][aria-selected="true"] p{color:#FF6A00!important;}
div[data-baseweb="tab-highlight"]{background:#FF6A00!important;}
[data-testid="stWidgetLabel"] p,label p{color:#F2F4F8!important;}
.stDownloadButton button{background:var(--o);border:0;border-radius:8px;}
.stDownloadButton button p{color:#0A0B10!important;font-weight:700;}
</style>""",
    unsafe_allow_html=True,
)

# ---------------- DATA (from verdicts.md and the promise table) ----------------
VERDICTS = [
    ("LTI / Mindtree", "Fair between L&T's two companies (-0.6%), but needed about 31% growth against Mindtree's 14.5%.", "Margin promise not delivered: about 220 bps below pre-merger.", "Medium"),
    ("PVR / INOX", "Only real premium (+16.7%), for a loss-making company. Reported synergies would cover it about twice, if real.", "Largely met by management's own account (Rs 185-208 crore of Rs 225 crore). Unaudited.", "Low"),
    ("Zomato / Blinkit", "An aggressive bet: about 66% a year needed against one year of 18%.", "Closed on time. Break-even about six months late.", "Low"),
    ("Sun Pharma / Ranbaxy", "Priced at market (-0.4%), but needed a margin turnaround from about 3%.", "Two-thirds of US$300M claimed by management. Target too loose to test.", "Low"),
    ("HDFC / HDFC Bank", "Market-priced, about 4.0x book against the buyer's 3.6-3.7x.", "Timing met. EPS accretion roughly neutral. No synergy figure.", "Medium"),
    ("Adani / Ambuja & ACC", "About 14x EBITDA (UltraTech's multiple) for lower profit per tonne.", "Timing met. No synergy figure ever given.", "Low-Medium"),
]
ST = {"met": ("Met", "#3DDC97", 1.0), "partial": ("Roughly neutral", "#FFC247", 0.5), "missed": ("Missed", "#FF3B5C", 0.0),
      "unverified": ("Not confirmed", "#FF6A00", None), "untestable": ("Not testable", "#8B93A7", None)}
PROMISES = [
    ("HDFC / HDFC Bank", "Complete in 15-18 months", "4 Oct 2023", "Closed 1 Jul 2023", "met"),
    ("HDFC / HDFC Bank", "EPS accretion from year one", "Year one", "Same-year EPS about -2.8% to +1.1%", "partial"),
    ("HDFC / HDFC Bank", "Revenue, efficiency, underwriting synergies", "None given", "No figure to test", "untestable"),
    ("Zomato / Blinkit", "Close in early August 2022", "15 Aug 2022", "Closed 10 Aug 2022", "met"),
    ("Zomato / Blinkit", "Blinkit adjusted-EBITDA break-even in 3 years", "24 Jun 2025", "First profit Q3 FY26 (about 6 months late)", "missed"),
    ("Adani / Ambuja & ACC", "Close in second half of 2022", "31 Dec 2022", "Closed 16 Sep 2022", "met"),
    ("Adani / Ambuja & ACC", "Synergies", "None given", "No figure to test", "untestable"),
    ("LTI / Mindtree", "+200 bps margin in 3-4 years", "14 Nov 2026", "15.6% vs 17.8% pre-merger (about -220 bps)", "missed"),
    ("PVR / INOX", "Rs 225 crore a year of synergy", "12-24 months", "Rs 185-208 crore reported in FY24 (unaudited)", "unverified"),
    ("Sun Pharma / Ranbaxy", "US$250M synergies, raised to US$300M", "Year 3 / FY18", "Two-thirds claimed in FY17 (management only)", "unverified"),
]
GAP = [("Sun Pharma", 11.4, 7.4), ("LTI / Mindtree", 31.1, 14.5), ("Zomato / Blinkit", 65.5, 18.1), ("PVR / INOX", 52.0, 13.1)]
DEALS = [v[0] for v in VERDICTS]


def say_do(deal):
    pts = [ST[p[4]][2] for p in PROMISES if p[0] == deal and ST[p[4]][2] is not None]
    n = sum(1 for p in PROMISES if p[0] == deal)
    return (sum(pts) / len(pts) if pts else None), len(pts), n


def implied_growth(ev, rev0, m0, mt, r, sc, tax=0.2517, gl=0.05):
    """Simplified reverse DCF: growth held 5 years, faded to 5% over the next 5."""
    def val(g):
        rev, pv = rev0, 0.0
        for t in range(1, 11):
            gt = g if t <= 5 else g + (gl - g) * (t - 5) / 5
            new = rev * (1 + gt)
            m = m0 + (mt - m0) * min(t, 5) / 5
            nopat = new * m * (1 - tax) if m > 0 else new * m
            pv += (nopat - (new - rev) / sc) / (1 + r) ** t
            rev = new
        tv = (rev * (1 + gl) * mt * (1 - tax) - rev * gl / sc) / (r - gl)
        return pv + tv / (1 + r) ** 10
    lo, hi = -0.05, 1.5
    if val(hi) < ev:
        return None
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if val(mid) < ev else (lo, mid)
    return mid


# ---------------- HEADER ----------------
st.markdown(
    f"""<div class="eyebrow">NSEDealTracker &middot; Indian M&amp;A, checked against the promises</div>
<h1 class="t">Did they pay a fair price, and <span>did they deliver?</span></h1>
<p class="sub">Six flagship Indian deals plus 14 comparison deals. Price tested with a reverse DCF, delivery tested against every promise management made.</p>""",
    unsafe_allow_html=True,
)
t_over, t_ver, t_pro, t_price, t_claims = st.tabs(["Overview", "Verdicts", "Promises", "Price test", "Claims"])

# ---------------- OVERVIEW ----------------
with t_over:
    st.markdown(
        '<div class="headline">Where management reported its own progress, it was positive. Where an outside number existed, it was not.</div>'
        '<div class="stats">'
        '<div class="stat"><div class="sv">10</div><div class="sl">Promises logged across 6 deals</div></div>'
        '<div class="stat"><div class="sv">13 of 18</div><div class="sl">Buyers trailed the Nifty after 24 months (p about 0.10)</div></div>'
        '<div class="stat"><div class="sv">4 of 4</div><div class="sl">Reverse DCFs needed more growth than the target had managed</div></div></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sect">Say-Do score by deal</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    for i, d in enumerate(DEALS):
        s, tested, n = say_do(d)
        score = f'<div class="score">{s:.0%}</div>' if s is not None else '<div class="score na">Not testable</div>'
        with cols[i % 3]:
            st.markdown(f'<div class="card"><div class="k">{esc(d)}</div>{score}<div class="note">{tested} of {n} promises testable</div></div>', unsafe_allow_html=True)
    st.markdown('<div class="note">My own simple index: met = 1, roughly neutral = 0.5, missed = 0. Self-reported and no-number promises are left out, so read it with the coverage line. Five of ten promises are untestable or unverified.</div>', unsafe_allow_html=True)

# ---------------- VERDICTS ----------------
with t_ver:
    for d, price, delivery, conf in VERDICTS:
        c = {"Medium": "#FFC247", "Low": "#8B93A7", "Low-Medium": "#8B93A7"}[conf]
        st.markdown(
            f'<div class="card" style="--c:{c}"><h3>{esc(d)}<span class="pill" style="--c:{c}">{conf} confidence</span></h3>'
            f'<div class="g2"><div><div class="k">Price</div><p>{esc(price)}</p></div><div><div class="k">Delivery</div><p>{esc(delivery)}</p></div></div></div>',
            unsafe_allow_html=True,
        )

# ---------------- PROMISES ----------------
with t_pro:
    pick = st.radio("Filter", ["All"] + [v[0] for v in ST.values()], horizontal=True, label_visibility="collapsed")
    for deal, promise, deadline, outcome, s in PROMISES:
        label, color, _ = ST[s]
        if pick != "All" and pick != label:
            continue
        st.markdown(
            f'<div class="card" style="--c:{color}"><h3>{esc(promise)}<span class="pill" style="--c:{color}">{label}</span></h3>'
            f'<div class="g2"><div><div class="k">{esc(deal)}</div><p>Deadline: {esc(deadline)}</p></div><div><div class="k">Outcome</div><p>{esc(outcome)}</p></div></div></div>',
            unsafe_allow_html=True,
        )

# ---------------- PRICE TEST ----------------
with t_price:
    st.markdown('<div class="sect">What the price needed vs what the target had managed (revenue growth a year, %)</div>', unsafe_allow_html=True)
    fig = go.Figure()
                         legend=dict(orientation="h", y=1.1, font=dict(color="#F2F4F8", size=14)), yaxis=dict(gridcolor=LINE, ticksuffix="%"), xaxis=dict(gridcolor=LINE))
    fig.add_bar(name="Target had managed", x=[g[0] for g in GAP], y=[g[2] for g in GAP], marker_color=MUTED, text=[f"{g[2]:.1f}%" for g in GAP], textposition="outside")
    fig.update_layout(barmode="group", paper_bgcolor="#0A0B10", plot_bgcolor="#0A0B10", font=dict(color=INK), height=380, margin=dict(t=20, b=20, l=10, r=10),
                      legend=dict(orientation="h", y=1.1), yaxis=dict(gridcolor=LINE, ticksuffix="%"), xaxis=dict(gridcolor=LINE))
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('<div class="note">Implied growth is at each deal\'s main margin case (PVR / INOX from the FY22 base at 18%). The method itself tends to ask for high growth, so this shows what the price assumed. It does not prove overpayment.</div>', unsafe_allow_html=True)

    st.markdown('<div class="sect">Try it yourself: reverse DCF calculator</div>', unsafe_allow_html=True)
    PRE = {  # ev, base revenue, start margin, target margin, discount rate, sales per rupee, actual growth %
        "LTI / Mindtree": (51600, 10525, 18.9, 19.0, 13.76, 3.0, 14.5),
        "PVR / INOX (FY22 base)": (6686, 683.9, -15.0, 18.0, 11.8, 1.5, 13.1),
        "Zomato / Blinkit": (4855, 696, -25.0, 12.0, 15.18, 3.0, 18.1),
        "Sun Pharma / Ranbaxy": (24085, 10500, 3.0, 18.0, 10.58, 1.5, 7.4),
        "Custom deal": (10000, 1000, 10.0, 20.0, 12.0, 2.0, 10.0),
    }
    name = st.selectbox("Deal", list(PRE))
    ev0, rv0, m00, mt0, r0, sc0, act = PRE[name]
    a, b, c = st.columns(3)
    ev = a.number_input("Enterprise value paid (Rs crore)", value=float(ev0), step=100.0, key=f"{name}ev")
    rev0 = b.number_input("Starting annual revenue (Rs crore)", value=float(rv0), step=50.0, key=f"{name}rv")
    sc = c.number_input("Sales per rupee of reinvestment", value=float(sc0), step=0.5, key=f"{name}sc")
    m0 = a.slider("Starting margin (%)", -50.0, 40.0, float(m00), 0.5, key=f"{name}m0")
    mt = b.slider("Target margin (%)", 0.0, 40.0, float(mt0), 0.5, key=f"{name}mt")
    r = c.slider("Discount rate (%)", 8.0, 18.0, float(r0), 0.25, key=f"{name}r")
    g = implied_growth(ev, rev0, m0 / 100, mt / 100, r / 100, sc)
    if g is None:
        st.markdown('<div class="card"><div class="k">Implied growth</div><div class="big">&gt;150%</div><div class="note">No growth rate up to 150% justifies this price.</div></div>', unsafe_allow_html=True)
    else:
        gap = g * 100 - act
        st.markdown(
            f'<div class="card"><div class="g2"><div><div class="k">Growth the price needed (5 years)</div><div class="big">{g:.1%}</div></div>'
            f'<div><div class="k">Target had managed</div><div class="big" style="color:{INK}">{act:.1f}%</div></div></div>'
            f'<div class="note">Gap: {gap:+.1f} points. Drag the sliders to see how fragile the answer is.</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown('<div class="note">Simplified version of reverse_dcf.py with the settings from the methodology notes (25.17% tax, 5% long-run growth, 5 years of growth then a 5-year fade). It reproduces the LTI-Mindtree and Zomato results. Base revenue for LTI-Mindtree and Sun Pharma is approximate, so edit it to match fill_deal.py.</div>', unsafe_allow_html=True)

# ---------------- CLAIMS ----------------
with t_claims:
    path = next((p for p in CSV if p.exists()), None)
    if path is None:
        st.info("No claims file yet. Run claim_extraction.py to create cache/extracted_claims.csv.")
    else:
        df = pd.read_csv(path)
        for _, r in df.iterrows():
            def v(col):
                x = r.get(col)
                return None if pd.isna(x) else str(x)
            amt, tl, claim, hq = v("synergy_amount"), v("synergy_timeline"), v("synergy_claim_text"), v("hedging_quote")
            amt_h = f'<div class="big">{esc(amt)}</div>' if amt else '<div class="score na">No figure given</div>'
            hedge = f'<div class="hb"><div class="tag">Hedged</div><p><i>{esc(hq)}</i></p></div>' if hq else '<div class="hb" style="background:none;border-style:dashed;border-color:#242938"><p style="color:#8B93A7">No hedging found.</p></div>'
            st.markdown(
                f'<div class="card"><h3>{esc(str(r["deal"]).replace("_", " ").title())}<span class="pill" style="--c:#FF6A00">{esc(str(r.get("confidence", "")))}</span></h3>'
                f'<div class="g2"><div><div class="k">Promised</div>{amt_h}<div class="note">{"over " + esc(tl) if tl else "No timeline given"}</div>'
                f'<p style="margin-top:.6rem">{esc(claim) if claim else "No specific claim found."}</p></div>{hedge}</div></div>',
                unsafe_allow_html=True,
            )
        st.download_button("Download the claims as CSV", df.to_csv(index=False), "extracted_claims.csv", "text/csv")