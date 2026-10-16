"""Management claims page.
Run from the NSEDealTracker folder:  py -m streamlit run claims_page.py
"""
from html import escape as esc
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------- CONFIG ----------------
HERE = Path(__file__).resolve().parent
CSV_CANDIDATES = [
    Path("cache/extracted_claims.csv"),
    Path("../cache/extracted_claims.csv"),
    HERE / "cache" / "extracted_claims.csv",
    HERE.parent / "cache" / "extracted_claims.csv",
]
RAG_ROOT_CANDIDATES = [
    HERE / "data_pipeline" / "rag_documents",
    HERE / "rag_documents",
]

# Optional nicer names. Any deal not listed here gets a name made from its folder.
DEAL_NAMES = {
    "sun_pharma_ranbaxy": "Sun Pharma / Ranbaxy",
    "zomato_blinkit": "Zomato / Blinkit",
    "pvr_inox": "PVR / INOX",
    "hdfc_hdfc_bank": "HDFC / HDFC Bank",
    "adani_ambuja_acc": "Adani / Ambuja & ACC",
    "lti_mindtree": "LTI / Mindtree",
}

# Optional reader warnings, shown on a deal's card. Edit or delete freely.
CAVEATS = {
    "adani_ambuja_acc": (
        "The figure is a general cost-reduction target reported by a secondary source "
        "(a write-up of the Q4 FY26 call), not a synergy promised at the Holcim deal. "
        "Treat it as context, not as a deal synergy."
    ),
    "zomato_blinkit": (
        "The quote is a profitability estimate for Blinkit, and the company called it "
        "\"an educated guess at this stage and not a guidance\". No synergy figure was given."
    ),
}

CONF = {
    "high": ("#0F8B6D", "High confidence", "A quote with both an amount and a timeframe."),
    "medium": ("#D48806", "Medium confidence", "A quote with an amount or a timeframe, not both."),
    "low": ("#8A94A6", "Low confidence", "Qualitative only, no figure to hold them to."),
}


def find_deals():
    for root in RAG_ROOT_CANDIDATES:
        if root.exists():
            found = sorted(p.name for p in root.iterdir() if p.is_dir())
            if found:
                return found
    return list(DEAL_NAMES)


def pretty(d):
    return DEAL_NAMES.get(d, str(d).replace("_", " ").title())


ALL_DEALS = find_deals()

st.set_page_config(page_title="What management promised", page_icon="📑", layout="wide")

# ---------------- STYLE ----------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Instrument+Sans:wght@400;500;600&display=swap');
:root{--ink:#10203B;--muted:#5F6B7E;--line:#DCE2EC;--bg:#F4F6FA;--hedge:#FFF3DC;--hedge-ink:#6F4300;}
.stApp{background:var(--bg);color:var(--ink);font-family:'Instrument Sans',system-ui,sans-serif;}
header[data-testid="stHeader"],footer,#MainMenu{display:none;}
.block-container{max-width:1060px;padding:3rem 1.5rem 4rem;}
.hero h1{font-family:'Bricolage Grotesque',system-ui,sans-serif;font-weight:700;font-size:clamp(2.2rem,5vw,3.6rem);line-height:1.02;letter-spacing:-0.03em;margin:0 0 1rem;color:var(--ink);max-width:14em;}
.hero p{font-size:1.1rem;line-height:1.55;color:var(--muted);max-width:38em;margin:0 0 .6rem;}
.hero .sofar{color:var(--ink);font-weight:500;}
.ledger{margin:2.2rem 0 1.6rem;border-top:2px solid var(--ink);}
.lrow{display:grid;grid-template-columns:2.6fr repeat(4,.8fr) 1.5fr;align-items:center;gap:.5rem;padding:.85rem 0;border-bottom:1px solid var(--line);}
.lrow.lhead{padding:.6rem 0;color:var(--muted);font-size:.85rem;}
.lrow.pend{opacity:.55;}
.lname{font-family:'Bricolage Grotesque',system-ui,sans-serif;font-weight:500;font-size:1.15rem;color:var(--ink);}
.pip{display:inline-block;width:14px;height:14px;border-radius:50%;border:2px solid var(--line);box-sizing:border-box;}
.pip.on{background:var(--ink);border-color:var(--ink);}
.pip.hedge{background:#E8A317;border-color:#E8A317;}
.lconf{display:flex;align-items:center;gap:.5rem;font-size:.92rem;color:var(--ink);font-weight:500;}
.dot{width:9px;height:9px;border-radius:50%;display:inline-block;}
.deal{margin:2.6rem 0 0;padding-left:1.4rem;border-left:5px solid var(--c);}
.dhead{display:flex;flex-wrap:wrap;align-items:baseline;gap:.9rem;margin-bottom:1.1rem;}
.dhead h3{font-family:'Bricolage Grotesque',system-ui,sans-serif;font-weight:700;font-size:1.7rem;letter-spacing:-0.02em;margin:0;color:var(--ink);}
.dhead span{color:var(--c);font-weight:600;font-size:.95rem;}
.dgrid{display:grid;grid-template-columns:1.15fr 1fr;gap:2rem;}
@media(max-width:760px){.dgrid{grid-template-columns:1fr;}.lrow{grid-template-columns:2fr repeat(4,.6fr);}.lrow>.lconf{display:none;}}
.k{font-size:.88rem;color:var(--muted);margin-bottom:.35rem;font-weight:500;}
.amt{font-family:'Bricolage Grotesque',system-ui,sans-serif;font-weight:700;font-size:2.1rem;letter-spacing:-0.02em;line-height:1.1;color:var(--ink);}
.amt.none{font-weight:500;font-size:1.4rem;color:var(--muted);}
.tl{font-size:1rem;color:var(--muted);margin:.25rem 0 1rem;}
.q{margin:0;padding:0;font-size:1.02rem;line-height:1.6;color:var(--ink);}
.hedgebox{background:var(--hedge);border-radius:6px;padding:1.1rem 1.3rem;}
.hedgebox .k{color:var(--hedge-ink);}
.hedgebox .q{color:var(--hedge-ink);}
.hedgebox.empty{background:transparent;border:1px dashed var(--line);}
.hedgebox.empty .k,.hedgebox.empty .q{color:var(--muted);}
.note{color:var(--muted);font-size:.92rem;margin-top:.9rem;}
.caveat{color:var(--hedge-ink);background:var(--hedge);border-radius:6px;padding:.7rem 1rem;margin-top:.7rem;font-size:.92rem;line-height:1.5;}
div[role="radiogroup"] label p{color:var(--ink)!important;font-weight:500;}
.stDownloadButton button{background:var(--ink);border:0;border-radius:8px;padding:.55rem 1.1rem;}
.stDownloadButton button p{color:#fff!important;font-weight:500;}
.stCaption,.stCaption p{color:var(--muted)!important;}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------- DATA ----------------
def find_csv():
    for p in CSV_CANDIDATES:
        if p.exists():
            return p
    return None


@st.cache_data
def load_claims(path, mtime):
    """mtime is part of the cache key, so the page reloads when the CSV changes."""
    df = pd.read_csv(path)
    df["name"] = df["deal"].map(pretty)
    return df


def val(row, col):
    v = row.get(col)
    return None if pd.isna(v) else v


csv_path = find_csv()
if csv_path is None:
    st.error("No claims file found. Run claim_extraction.py first, then reload. Expected: cache/extracted_claims.csv")
    st.stop()

try:
    df = load_claims(str(csv_path), csv_path.stat().st_mtime).copy()
except pd.errors.EmptyDataError:
    st.error("The claims file is empty. Delete cache/extracted_claims.csv and run claim_extraction.py again.")
    st.stop()
path = str(csv_path)

df["hedged"] = df["hedging_detected"].fillna(False).astype(bool)
n_total = len(ALL_DEALS)
n_amount = int(df["synergy_amount"].notna().sum())
n_hedged = int(df["hedged"].sum())

# ---------------- HERO ----------------
st.markdown(
    f"""<div class="hero"><h1>What deals promised, and where the language softened</h1>
<p>Synergy claims from press releases and earnings calls for {n_total} Indian mergers, with every quote checked against the source text.</p>
<p class="sofar">So far: {len(df)} of {n_total} deals analysed, {n_amount} with a stated amount, {n_hedged} where management hedged.</p></div>""",
    unsafe_allow_html=True,
)

# ---------------- FILTER ----------------
choice = st.radio(
    "Filter",
    ["All deals", "High confidence", "Medium confidence", "Low confidence", "Hedged"],
    horizontal=True,
    label_visibility="collapsed",
)
view = df
if choice == "Hedged":
    view = df[df["hedged"]]
elif choice != "All deals":
    view = df[df["confidence"] == choice.split()[0].lower()]


# ---------------- LEDGER ----------------
def pip(on, kind=""):
    cls = ("on" if not kind else kind) if on else ""
    return f'<span class="pip {cls}"></span>'


rows = [
    '<div class="lrow lhead"><div>Deal</div><div>Claim</div><div>Amount</div><div>Timeline</div><div>Hedged</div><div>Confidence</div></div>'
]
for _, r in view.iterrows():
    color, label, _ = CONF.get(r["confidence"], CONF["low"])
    rows.append(
        f'<div class="lrow"><div class="lname">{esc(r["name"])}</div>'
        f'<div>{pip(val(r, "synergy_claim_text") is not None)}</div>'
        f'<div>{pip(val(r, "synergy_amount") is not None)}</div>'
        f'<div>{pip(val(r, "synergy_timeline") is not None)}</div>'
        f'<div>{pip(bool(r["hedged"]), "hedge")}</div>'
        f'<div class="lconf"><span class="dot" style="background:{color}"></span>{label.split()[0]}</div></div>'
    )
if choice == "All deals":
    extracted = set(df["deal"])
    for d in ALL_DEALS:
        if d not in extracted:
            rows.append(
                f'<div class="lrow pend"><div class="lname">{esc(pretty(d))}</div>'
                '<div style="grid-column:2 / -1;font-size:.92rem">Not extracted yet</div></div>'
            )
st.markdown('<div class="ledger">' + "".join(rows) + "</div>", unsafe_allow_html=True)

# ---------------- DEAL DETAILS ----------------
if view.empty:
    st.write("No deals match this filter. Pick another one above.")

for _, r in view.iterrows():
    color, label, why = CONF.get(r["confidence"], CONF["low"])
    amount, timeline = val(r, "synergy_amount"), val(r, "synergy_timeline")
    claim, hq = val(r, "synergy_claim_text"), val(r, "hedging_quote")

    amt_html = f'<div class="amt">{esc(str(amount))}</div>' if amount else '<div class="amt none">No figure given</div>'
    tl_html = f"over {esc(str(timeline))}" if timeline else "No timeline given"
    claim_html = esc(str(claim)) if claim else "No specific synergy claim found in the sources."
    if hq:
        hedge_html = f'<div class="hedgebox"><div class="k">Where management hedged</div><p class="q">{esc(str(hq))}</p></div>'
    else:
        hedge_html = '<div class="hedgebox empty"><div class="k">Where management hedged</div><p class="q">No hedging found in the sources.</p></div>'

    caveat = CAVEATS.get(r["deal"])
    caveat_html = f'<div class="caveat"><b>Read with care:</b> {esc(caveat)}</div>' if caveat else ""

    st.markdown(
        f'<section class="deal" style="--c:{color}">'
        f'<div class="dhead"><h3>{esc(r["name"])}</h3><span>{label}</span></div>'
        f'<div class="dgrid"><div><div class="k">Promised</div>{amt_html}<div class="tl">{tl_html}</div>'
        f'<p class="q">{claim_html}</p></div>{hedge_html}</div>'
        f'<div class="note">{why}</div>{caveat_html}</section>',
        unsafe_allow_html=True,
    )

# ---------------- FOOTER ----------------
st.write("")
st.download_button(
    "Download the claims as CSV",
    data=df.drop(columns=["name", "hedged"]).to_csv(index=False),
    file_name="extracted_claims.csv",
    mime="text/csv",
)
st.caption(f"Data file: {path}")