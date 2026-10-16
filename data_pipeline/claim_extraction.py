import os
import pickle
import json
import re
import time
import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from sklearn.metrics.pairwise import cosine_similarity

# ---------------- CONFIG ----------------
HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "cache"
OUTPUT_CSV = CACHE / "extracted_claims.csv"
INDEX_PKL = CACHE / "all_deals_rag_index.pkl"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
# Specific free models, tried in order. If one gives a 404, pick another from
# openrouter.ai/models (filter: Free). Avoid "openrouter/free": it picks a random
# model each call, and some of those return empty or non-JSON replies.
MODELS = ["poolside/laguna-s-2.1:free", "poolside/laguna-xs-2.1:free"]
MAX_PROMPT_CHARS = 5000        # lower to 3500 if you hit the token-limit error
MAX_TOKENS = 500
SLEEP_BETWEEN_DEALS = 5
MAX_RETRIES = 6
DEBUG = True                   # True = print the passages sent to the model. Set False when done checking.

QUERIES = [
    "synergies expected from the merger, cost synergies, revenue synergies",
    "management target in crore or million to be achieved within years after the acquisition",
    "integration benefits, margin improvement, EBITDA accretion, timeline",
    "management cautious, cannot commit, difficult to quantify, will not share numbers",
]

SYNERGY_RE = re.compile(r"synerg|cost saving|cost reduction|accreti", re.I)
NUMBER_RE = re.compile(
    r"(rs\.?|inr|₹|us\$|\$)\s?\d|\d[\d,.]*\s?(crore|cr|million|mn|billion|bn|bps|basis points|%)|\b\d+\s?(years?|months?)",
    re.I,
)


class OutOfCredits(Exception):
    pass


def load_api_key():
    key_file = HERE / "api_key.txt"
    if key_file.exists():
        return key_file.read_text().strip()
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if key:
        return key
    raise SystemExit("No API key. Put it in data_pipeline/api_key.txt or set OPENROUTER_API_KEY.")


# ---------------- ARGUMENTS ----------------
ap = argparse.ArgumentParser(description="Extract synergy claims for deals in the RAG index.")
ap.add_argument("deals", nargs="*", help="deal folders to run (default: all in the index)")
ap.add_argument("--force", action="store_true", help="redo deals even if already saved")
args = ap.parse_args()

API_KEY = load_api_key()

# ---------------- LOAD DATA ----------------
with open(INDEX_PKL, "rb") as f:
    index_data = pickle.load(f)
all_chunks = index_data["chunks"]
embeddings = index_data["embeddings"]

deal_indices = {}
for i, c in enumerate(all_chunks):
    deal_indices.setdefault(c["deal"], []).append(i)
ALL_DEALS = sorted(deal_indices)

# Query embeddings are cached, so the embedding model only loads when QUERIES change.
qfile = CACHE / f"query_emb_{hashlib.md5('|'.join(QUERIES).encode()).hexdigest()[:10]}.npy"
if qfile.exists():
    query_embeddings = np.load(qfile)
else:
    from sentence_transformers import SentenceTransformer
    print("Loading embedding model (first run only)...")
    query_embeddings = SentenceTransformer("all-MiniLM-L6-v2").encode(QUERIES)
    np.save(qfile, query_embeddings)
all_sims = cosine_similarity(query_embeddings, embeddings)  # (queries, chunks)


# ---------------- HELPERS ----------------
def retrieve(deal, max_chars=MAX_PROMPT_CHARS):
    """Semantic score, boosted for chunks mentioning synergies and numbers.
    Fills a character budget instead of taking a fixed number of chunks."""
    scored = []
    for i in deal_indices.get(deal, []):
        score = max(all_sims[q][i] for q in range(len(QUERIES)))
        text = all_chunks[i]["text"]
        has_syn = bool(SYNERGY_RE.search(text))
        has_num = bool(NUMBER_RE.search(text))
        if has_syn:
            score += 0.25
        if has_syn and has_num:
            score += 0.25
        scored.append((score, i))
    scored.sort(reverse=True)

    picked, used = [], 0
    for _, i in scored:
        text = all_chunks[i]["text"]
        if used + len(text) > max_chars:
            break
        picked.append(text)
        used += len(text)
    return picked


def squash(s):
    """Lowercase, keep only letters/digits, so spacing and punctuation don't matter."""
    return re.sub(r"\W+", "", (s or "").lower())


def clean(v):
    if v is None:
        return None
    if isinstance(v, str) and v.strip().lower() in ("", "null", "none", "n/a"):
        return None
    return v


def quote_in_text(quote, haystack):
    """True if the quote really appears in the retrieved passages."""
    if not quote:
        return False
    quote = re.sub(r"\[[^\]]*\]", " ", quote)
    parts = re.split(r"\.\.\.|\u2026", quote)
    parts = [squash(p) for p in parts if len(squash(p)) >= 15]
    if not parts:
        return squash(quote) in haystack
    return all(p in haystack for p in parts)


def compute_confidence(claim_ok, amount, timeline):
    """Confidence comes from the evidence, not from the model's own guess."""
    if claim_ok and amount and timeline:
        return "high"
    if claim_ok and (amount or timeline):
        return "medium"
    return "low"


def parse_json(text):
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", text, re.DOTALL)
        if m:
            return json.loads(m.group(0))
        raise


def call_llm(prompt):
    """Try each model in MODELS. Returns (content, model_that_answered)."""
    response = None
    for model_name in MODELS:
        for attempt in range(1, MAX_RETRIES + 1):
            response = requests.post(
                OPENROUTER_URL,
                headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
                json={
                    "model": model_name,
                    "max_tokens": MAX_TOKENS,
                    "temperature": 0,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=90,
            )
            code = response.status_code

            if code == 200:
                data = response.json()
                content = (data.get("choices") or [{}])[0].get("message", {}).get("content")
                if content:
                    return content, data.get("model", model_name)
                wait = 5 + attempt * 3
                print(f"  empty reply, retrying in {wait}s (attempt {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
                continue

            in_flight = code == 402 and "in_flight" in response.text
            if code == 402 and not in_flight:
                raise OutOfCredits(response.text[:250])
            if code in (429, 500, 502, 503, 504) or in_flight:
                wait = int(response.headers.get("Retry-After", 10)) + attempt * 3
                print(f"  {code}, retrying in {wait}s (attempt {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
                continue
            break
        print(f"  {model_name} failed ({response.status_code}), trying next model...")

    if response is not None:
        print(f"  ERROR: {response.status_code} - {response.text[:300]}")
    return None, None


def save_results(rows):
    """Write to a temp file first, then swap it in. If the disk is full, the
    old results file is left untouched instead of being cut off."""
    tmp = OUTPUT_CSV.with_suffix(".tmp")
    pd.DataFrame(rows).to_csv(tmp, index=False)
    os.replace(tmp, OUTPUT_CSV)


# ---------------- EXTRACTION ----------------
def extract_claim(deal_name, chunks):
    combined_text = "\n\n---\n\n".join(chunks)
    prompt = f"""You are a careful M&A analyst reviewing source documents for the deal: {deal_name}

PASSAGES:
{combined_text}

TASK: Extract the synergy claim made by the acquirer/target MANAGEMENT or in the official deal announcement.

RULES:
1. Use ONLY the passages above. Never use outside knowledge.
2. "synergy_claim_text" must be a VERBATIM quote from the passages. If several statements exist, pick the most specific quantified one (a number and/or timeframe beats a vague one).
3. Ignore journalist, analyst and article commentary. Only management or official company statements count.
4. "synergy_amount": the figure exactly as stated, with currency and unit. Copy it only from the passages. null if no figure is stated.
5. "synergy_timeline": the timeframe exactly as stated. null if none.
6. "hedging_quote": a VERBATIM quote where MANAGEMENT hedges specifically about the synergy, benefit or integration target itself: declines to quantify it, delays it, lowers expectations, or attaches conditions/uncertainty to it. It must be about the synergy or integration outcome, NOT about unrelated topics (general profitability, market conditions, one-off costs). Use the shortest passage that shows the hedge. null if none.
7. If a field is not clearly supported by the passages, use null. Do not guess.

Return ONLY valid JSON, no other text:
{{
  "synergy_claim_text": "verbatim quote or null",
  "synergy_amount": "string or null",
  "synergy_timeline": "string or null",
  "hedging_detected": true or false,
  "hedging_quote": "verbatim management quote or null"
}}"""

    content, used_model = call_llm(prompt)
    if content is None:
        return None

    try:
        data = parse_json(content)
    except (json.JSONDecodeError, ValueError):
        print(f"  WARNING: could not parse JSON from {used_model}: {content[:200]}")
        return None

    haystack = squash(combined_text)

    claim = clean(data.get("synergy_claim_text"))
    amount = clean(data.get("synergy_amount"))
    timeline = clean(data.get("synergy_timeline"))
    hedge_quote = clean(data.get("hedging_quote"))

    claim_ok = quote_in_text(claim, haystack)
    hedge_ok = quote_in_text(hedge_quote, haystack)

    if claim and not claim_ok:
        print("  WARNING: claim quote not found in source text, discarding it")
        claim, amount, timeline = None, None, None
    if hedge_quote and not hedge_ok:
        print("  WARNING: hedging quote not found in source text, discarding it")
        hedge_quote = None

    return {
        "deal": deal_name,
        "synergy_claim_text": claim,
        "synergy_amount": amount,
        "synergy_timeline": timeline,
        "hedging_detected": bool(hedge_quote),
        "hedging_quote": hedge_quote,
        "confidence": compute_confidence(bool(claim) and claim_ok, amount, timeline),
        "chunks_used": len(chunks),
        "model_used": used_model,
    }


# ---------------- MAIN ----------------
targets = args.deals or ALL_DEALS
unknown = [d for d in targets if d not in deal_indices]
if unknown:
    raise SystemExit(f"Not in the index: {unknown}. Known deals: {ALL_DEALS}")
FORCE = set(targets) if args.force else set()

results = []
if OUTPUT_CSV.exists():
    try:
        old = pd.read_csv(OUTPUT_CSV)
        results = [r for r in old.to_dict("records") if r["deal"] not in FORCE]
    except pd.errors.EmptyDataError:
        print("Saved claims file was empty, starting fresh.")
done = {r["deal"] for r in results}
print(f"Already done: {sorted(done) if done else 'none'}")

pending = []
try:
    for deal in targets:
        if deal in done:
            print(f"\nSkipping {deal} (already saved)")
            continue

        print(f"\nExtracting claims for {deal}...")
        chunks = retrieve(deal)
        if not chunks:
            print("  No chunks found, skipping")
            pending.append(deal)
            continue
        if DEBUG:
            print("  --- passages sent to the model ---")
            for c in chunks:
                print("   >", c.replace("\n", " "))
            print("  --- end of passages ---")

        extracted = extract_claim(deal, chunks)
        time.sleep(SLEEP_BETWEEN_DEALS)
        if extracted:
            results.append(extracted)
            save_results(results)  # saved after every deal
            print(f"  {json.dumps(extracted, indent=2, ensure_ascii=False)}")
        else:
            pending.append(deal)

except OutOfCredits as e:
    print("\nOUT OF CREDITS, stopping. Progress is saved. Run again later.")
    print(f"  {e}")
    saved = {r["deal"] for r in results}
    pending = [d for d in targets if d not in saved]

if not results:
    raise SystemExit("Nothing saved yet. Check your API key and OpenRouter limits, then run again.")

df = pd.DataFrame(results)
print(f"\n\nSaved to {OUTPUT_CSV}")
print(df[["deal", "synergy_amount", "synergy_timeline", "hedging_detected", "confidence"]].to_string(index=False))

if pending:
    print(f"\nStill to do (run again later): {pending}")