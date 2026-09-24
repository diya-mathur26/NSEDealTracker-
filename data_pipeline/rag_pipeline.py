"""
RAG pipeline for the India M&A Deal Analyser.

Run it:
    py rag_pipeline.py                      # build (or load) index + test every deal
    py rag_pipeline.py --rebuild            # force re-chunk / re-embed (keeps OCR cache)
    py rag_pipeline.py --reocr              # also ignore the OCR text cache (slow)
    py rag_pipeline.py --query "..." --deal pvr_inox --top-k 5

Use it from another script:
    from rag_pipeline import load_index, retrieve
    chunks, embeddings = load_index()
    results = retrieve("management commentary on synergies", chunks, embeddings, deal_filter="pvr_inox")

Install:
    py -m pip install pymupdf pytesseract pillow sentence-transformers numpy
"""
import argparse
import io
import os
import pickle
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pymupdf  # PyMuPDF
import pytesseract
from PIL import Image
from sentence_transformers import SentenceTransformer

# --------------------------------------------------------------------------- #
# Config
# --------------------------------------------------------------------------- #
BASE_DIR = Path(__file__).resolve().parent
DOCS_ROOT = BASE_DIR / "rag_documents"        # one sub-folder per deal
CACHE_DIR = BASE_DIR.parent / "cache"
INDEX_PATH = CACHE_DIR / "all_deals_rag_index.pkl"
TEXT_CACHE_PATH = CACHE_DIR / "pdf_text_cache.pkl"   # caches extracted/OCR'd text per PDF

TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(TESSERACT_PATH):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_SIZE = 800          # max characters per chunk
CHUNK_OVERLAP = 150       # characters carried over between chunks (whole sentences)
MIN_CHUNK_CHARS = 80      # drop tiny fragments
OCR_MIN_CHARS = 20        # page with fewer real chars than this is treated as scanned
OCR_DPI = 300

# Garbled-chunk filter (applied only to OCR'd files). Loosen if it drops good text.
MIN_ALPHA_RATIO = 0.60        # letters / non-space characters
MAX_SHORT_TOKEN_RATIO = 0.45  # share of tokens with <= 2 characters

# Generic (deal-name-free) queries. The best score across them is used, so the
# deal filter does the deal selection and the query only has to describe "synergy talk".
DEFAULT_QUERIES = [
    "expected synergies, cost savings and benefits from the merger",
    "strategic rationale for the transaction and expected value creation",
    "revenue synergies, margin improvement and integration benefits management expects",
]

# Deal-aware queries, added on top of the generic ones (best score across all is used).
DEAL_QUERIES = {
    "sun_pharma_ranbaxy": "expected synergies, cost savings and benefits of the Sun Pharma Ranbaxy merger",
    "zomato_blinkit": "rationale for acquiring Blinkit and expected benefits for Zomato quick commerce",
    "pvr_inox": "strategic rationale and benefits of the PVR and INOX merger",
    "hdfc_hdfc_bank": "benefits, synergies and cross-sell opportunities from the HDFC Ltd and HDFC Bank merger",
    "adani_ambuja_acc": "synergies, cost benefits and integration plans for Ambuja Cements and ACC under Adani",
    "lti_mindtree": "revenue and margin synergies expected from the LTI Mindtree merger",
}


def queries_for(deal):
    """Generic synergy queries + the deal-specific one (if defined)."""
    extra = [DEAL_QUERIES[deal]] if deal in DEAL_QUERIES else []
    return DEFAULT_QUERIES + extra


CONFIG = {
    "model": MODEL_NAME,
    "chunk_size": CHUNK_SIZE,
    "chunk_overlap": CHUNK_OVERLAP,
    "min_chunk_chars": MIN_CHUNK_CHARS,
    "normalized": True,
}

# Browser / website junk that ends up in saved web-page PDFs
TIMESTAMP_RE = re.compile(r"\b\d{1,2}/\d{1,2}/\d{4},?\s+\d{1,2}:\d{2}\b")   # 21/09/2026, 15:34
IST_LINE_RE = re.compile(r"\d{1,2}:\d{2}\s*IST", re.I)                       # 15:51 IST
JUNK_PHRASES = [
    "also read", "advertisement", "follow us", "share this", "you are in personal",
    "need help", "better money choices", "top gainers", "top losers", "e-paper",
    "webinars", "privacy policy", "terms of use", "all rights reserved", "download app",
    "popular pages", "52 week range", "add as preferred source", "min read",
]

_model = None


def get_model():
    global _model
    if _model is None:
        print("Loading embedding model...")
        _model = SentenceTransformer(MODEL_NAME)
    return _model


# --------------------------------------------------------------------------- #
# PDF -> text (with OCR fallback and on-disk cache)
# --------------------------------------------------------------------------- #
def extract_text_from_pdf(filepath):
    """Extract text from a PDF, OCR'ing pages with little/no text layer.
    Returns (text, ocr_pages)."""
    text = ""
    ocr_pages = 0
    with pymupdf.open(filepath) as doc:
        total_pages = len(doc)  # captured while the doc is still open
        for page in doc:
            page_text = page.get_text()
            if len(page_text.strip()) < OCR_MIN_CHARS:
                pix = page.get_pixmap(dpi=OCR_DPI)
                img = Image.open(io.BytesIO(pix.tobytes("png")))
                ocr_text = pytesseract.image_to_string(img)
                if len(ocr_text.strip()) > len(page_text.strip()):
                    page_text = ocr_text
                    ocr_pages += 1
            text += page_text + "\n"
    if ocr_pages:
        print(f"    OCR used on {ocr_pages}/{total_pages} page(s)")
    return text, ocr_pages


def load_text_cache():
    if TEXT_CACHE_PATH.exists():
        try:
            with open(TEXT_CACHE_PATH, "rb") as f:
                return pickle.load(f)
        except Exception:
            return {}
    return {}


def save_text_cache(cache):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with open(TEXT_CACHE_PATH, "wb") as f:
        pickle.dump(cache, f)


def get_pdf_text(filepath, cache):
    """Return (text, ocr_pages). Uses the cache when the file hasn't changed."""
    stat = filepath.stat()
    key = str(filepath.relative_to(DOCS_ROOT))
    sig = (stat.st_mtime_ns, stat.st_size, OCR_DPI, OCR_MIN_CHARS)
    hit = cache.get(key)
    if hit and hit["sig"] == sig:
        print("    (cached text, skipping OCR)")
        return hit["text"], hit["ocr_pages"]
    text, ocr_pages = extract_text_from_pdf(filepath)
    cache[key] = {"sig": sig, "text": text, "ocr_pages": ocr_pages}
    return text, ocr_pages


# --------------------------------------------------------------------------- #
# Cleaning + chunking
# --------------------------------------------------------------------------- #
def clean_text(text):
    """Strip web-page junk, URLs, page numbers and repeated headers/footers,
    then join hard-wrapped lines into flowing text."""
    text = TIMESTAMP_RE.sub("", text)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    counts = Counter(lines)
    kept = []
    for s in lines:
        low = s.lower()
        if s.count("|") >= 3:                                           # nav menus / ticker bars
            continue
        if re.search(r"https?://|www\.", s):                            # URLs
            continue
        if re.fullmatch(r"(page\s*)?\d+(\s*(of|/)\s*\d+)?", s, re.I):   # page numbers
            continue
        if counts[s] >= 3 and len(s) < 80:                              # repeated headers/footers
            continue
        if IST_LINE_RE.search(s):                                       # "15:51 IST" lines
            continue
        if any(p in low for p in JUNK_PHRASES):                         # website boilerplate
            continue
        kept.append(s)
    return re.sub(r"\s+", " ", " ".join(kept)).strip()


def is_garbled(chunk):
    """True if a chunk looks like OCR noise / symbol soup."""
    no_space = re.sub(r"\s+", "", chunk)
    if not no_space:
        return True
    alpha_ratio = sum(ch.isalpha() for ch in no_space) / len(no_space)
    tokens = chunk.split()
    short_ratio = sum(len(t.strip(".,;:!?()[]{}\"'")) <= 2 for t in tokens) / max(len(tokens), 1)
    return alpha_ratio < MIN_ALPHA_RATIO or short_ratio > MAX_SHORT_TOKEN_RATIO


def split_sentences(text):
    sentences = []
    for p in re.split(r"(?<=[.!?])\s+", text):
        while len(p) > CHUNK_SIZE:          # hard-split any over-long "sentence"
            sentences.append(p[:CHUNK_SIZE])
            p = p[CHUNK_SIZE:]
        if p:
            sentences.append(p)
    return sentences


def chunk_text(text, source_name, deal_name, filter_garbled=False):
    """Sentence-aware chunks with sentence-level overlap; optional OCR-noise filter."""
    sentences = split_sentences(clean_text(text))
    raw, current, current_len = [], [], 0

    for sent in sentences:
        if current and current_len + len(sent) + 1 > CHUNK_SIZE:
            raw.append(" ".join(current))
            carry, carry_len = [], 0
            for s in reversed(current):
                if carry_len + len(s) > CHUNK_OVERLAP:
                    break
                carry.insert(0, s)
                carry_len += len(s) + 1
            current, current_len = carry, carry_len
        current.append(sent)
        current_len += len(sent) + 1
    if current:
        raw.append(" ".join(current))

    chunks, dropped = [], 0
    for c in raw:
        if len(c) < MIN_CHUNK_CHARS or (filter_garbled and is_garbled(c)):
            dropped += 1
            continue
        chunks.append({"text": c, "source": source_name, "deal": deal_name})
    if dropped:
        print(f"    Dropped {dropped} short/garbled chunk(s)")
    return chunks


# --------------------------------------------------------------------------- #
# Build / load index
# --------------------------------------------------------------------------- #
def discover_deals():
    if not DOCS_ROOT.is_dir():
        raise SystemExit(f"Folder not found: {DOCS_ROOT}")
    deals = sorted(p.name for p in DOCS_ROOT.iterdir() if p.is_dir())
    if not deals:
        raise SystemExit(f"No deal sub-folders inside {DOCS_ROOT}")
    return deals


def build_index(use_text_cache=True):
    text_cache = load_text_cache() if use_text_cache else {}
    all_chunks = []

    for deal in discover_deals():
        print(f"\n=== {deal} ===")
        pdf_count = 0
        pdfs = sorted(p for p in (DOCS_ROOT / deal).iterdir() if p.suffix.lower() == ".pdf")
        for pdf in pdfs:
            print(f"  Reading {pdf.name}...")
            try:
                text, ocr_pages = get_pdf_text(pdf, text_cache)
                print(f"    Extracted {len(text)} characters")
                chunks = chunk_text(text, pdf.name, deal, filter_garbled=ocr_pages > 0)
                print(f"    Split into {len(chunks)} chunks")
                all_chunks.extend(chunks)
                pdf_count += 1
            except Exception as e:
                print(f"    FAILED to read: {e}")
        print(f"  Total PDFs processed for {deal}: {pdf_count}/{len(pdfs)}")

    save_text_cache(text_cache)
    if not all_chunks:
        raise SystemExit("No chunks were created - check your PDFs.")

    print(f"\n\nTotal chunks across ALL deals: {len(all_chunks)}")
    print("\nEmbedding all chunks...")
    embeddings = get_model().encode(
        [c["text"] for c in all_chunks],
        batch_size=64,
        normalize_embeddings=True,   # cosine similarity == dot product
        show_progress_bar=True,
    )

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with open(INDEX_PATH, "wb") as f:
        pickle.dump({"chunks": all_chunks, "embeddings": embeddings, "meta": CONFIG}, f)
    print(f"\nSaved index to {INDEX_PATH}")
    return all_chunks, embeddings


def load_index():
    """Load the saved index. Raises RuntimeError if missing or built with other settings."""
    if not INDEX_PATH.exists():
        raise RuntimeError("No index found.")
    with open(INDEX_PATH, "rb") as f:
        data = pickle.load(f)
    if data.get("meta") != CONFIG:
        raise RuntimeError("Index was built with different settings.")
    return data["chunks"], data["embeddings"]


# --------------------------------------------------------------------------- #
# Retrieval
# --------------------------------------------------------------------------- #
def is_numeric_table(text, max_digit_ratio=0.35):
    """True if a chunk is mostly numbers (financial tables), which rarely answer qualitative queries."""
    no_space = re.sub(r"\s+", "", text)
    return bool(no_space) and sum(ch.isdigit() for ch in no_space) / len(no_space) > max_digit_ratio


def retrieve(query, chunks, embeddings, deal_filter=None, top_k=3, skip_tables=True, combine="mean"):
    """Return top_k chunks as dicts: {score, deal, source, text}.
    `query` may be a string or a list of strings. With several queries, combine="mean"
    averages the scores (a chunk must fit the queries overall, so one deal-name match
    can't dominate); combine="max" takes the best single-query score.
    Set skip_tables=False when you WANT numeric/financial-table chunks."""
    queries = [query] if isinstance(query, str) else list(query)
    q_emb = get_model().encode(queries, normalize_embeddings=True)

    if deal_filter:
        idx = np.array([i for i, c in enumerate(chunks) if c["deal"] == deal_filter], dtype=int)
    else:
        idx = np.arange(len(chunks))
    if skip_tables:
        idx = np.array([i for i in idx if not is_numeric_table(chunks[i]["text"])], dtype=int)
    if len(idx) == 0:
        return []

    sims = embeddings[idx] @ q_emb.T
    scores = sims.mean(axis=1) if combine == "mean" else sims.max(axis=1)
    order = np.argsort(-scores)[:top_k]
    return [
        {
            "score": float(scores[o]),
            "deal": chunks[idx[o]]["deal"],
            "source": chunks[idx[o]]["source"],
            "text": chunks[idx[o]]["text"],
        }
        for o in order
    ]


def print_results(label, results, width=300):
    print(f"\nQuery: {label}")
    if not results:
        print("  No chunks found.")
    for r in results:
        print(f"  [Score: {r['score']:.3f}] Deal: {r['deal']} | Source: {r['source']}")
        print(f"  Text: {r['text'][:width]}...\n")


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(description="Deal-document RAG pipeline")
    ap.add_argument("--rebuild", action="store_true", help="force re-chunk and re-embed")
    ap.add_argument("--reocr", action="store_true", help="ignore the PDF text/OCR cache")
    ap.add_argument("--query", help="run a single query instead of the per-deal test")
    ap.add_argument("--deal", help="restrict --query to one deal folder")
    ap.add_argument("--top-k", type=int, default=3)
    args = ap.parse_args()

    chunks = embeddings = None
    if not (args.rebuild or args.reocr):
        try:
            chunks, embeddings = load_index()
            print(f"Loaded existing index ({len(chunks)} chunks). Use --rebuild to re-create it.")
        except RuntimeError as e:
            print(f"{e} Rebuilding...")
    if chunks is None:
        chunks, embeddings = build_index(use_text_cache=not args.reocr)

    if args.query:
        results = retrieve(args.query, chunks, embeddings, deal_filter=args.deal, top_k=args.top_k)
        print_results(f"'{args.query}'" + (f" (deal: {args.deal})" if args.deal else ""), results)
        return

    print("\n" + "=" * 70)
    print("TESTING RETRIEVAL ACROSS ALL DEALS")
    print("=" * 70)
    for deal in sorted({c["deal"] for c in chunks}):
        results = retrieve(queries_for(deal), chunks, embeddings, deal_filter=deal, top_k=2)
        print_results(f"synergies / benefits (deal: {deal})", results)


if __name__ == "__main__":
    main()