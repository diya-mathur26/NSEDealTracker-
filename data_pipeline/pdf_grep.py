import re
import sys
from pathlib import Path

import fitz  # pymupdf, already in requirements.txt

ROOT = Path(__file__).resolve().parent / "rag_documents"

if len(sys.argv) < 3:
    raise SystemExit('Usage: py data_pipeline\\pdf_grep.py <folder> "<regex>"\n'
                     "Folders: " + ", ".join(p.name for p in sorted(ROOT.iterdir()) if p.is_dir()))

folder, pattern = sys.argv[1], sys.argv[2]
rx = re.compile(pattern, re.I)
hits = 0
for pdf in sorted((ROOT / folder).rglob("*.pdf")):
    doc = fitz.open(pdf)
    total_text = 0
    for pno, page in enumerate(doc, 1):
        lines = page.get_text().splitlines()
        total_text += sum(len(x) for x in lines)
        for i, line in enumerate(lines):
            if rx.search(line):
                hits += 1
                ctx = " | ".join(x.strip() for x in lines[max(0, i - 1): i + 2])
                print(f"{pdf.name} p{pno}: {ctx[:300]}")
    if total_text == 0:
        print(f"{pdf.name}: no readable text (probably a scanned image)")
print(f"\n{hits} matching lines")