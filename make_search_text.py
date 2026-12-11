"""Extract searchable text for every published record into DATASET/_search_text/ (never published).

Usage:  python3 make_search_text.py [DATASET_DIR] [--force]
Run after build.py (it reads docs/data/site.json to know what is published).
- PDFs with a text layer: pdftotext (poppler). Pages are marked [[page N]].
- Scanned PDFs (< 30 words/page) and review screenshots: OCR with tesseract.
- Charts, spreadsheets and links are searched by title only (no text file needed).
Text comes only from the published (redacted) copies in docs/, never from originals.
Requires: poppler (pdftotext, pdftoppm, pdfinfo) and tesseract.  macOS: brew install poppler tesseract
Existing text files are kept unless --force.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
DATA = os.path.abspath(os.path.expanduser(_args[0] if _args else open(os.path.join(HERE, "dataset_path.txt")).read().strip()))
FORCE = "--force" in sys.argv
OUT = os.path.join(DATA, "_search_text")
DOCS = os.path.join(HERE, "docs")

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout

def ocr_image(p):
    return run(["tesseract", p, "-", "--psm", "3"])

def pdf_text(p):
    pages = run(["pdftotext", "-layout", p, "-"]).split("\f")
    words = sum(len(x.split()) for x in pages)
    if pages and words / max(len(pages), 1) >= 30:
        return "\n".join(f"[[page {i}]]\n{t}" for i, t in enumerate(pages, 1) if t.strip())
    d = tempfile.mkdtemp()                       # scanned: OCR each page
    subprocess.run(["pdftoppm", "-r", "200", "-png", p, os.path.join(d, "pg")])
    out = []
    for i, img in enumerate(sorted(os.listdir(d)), 1):
        out.append(f"[[page {i}]]\n" + ocr_image(os.path.join(d, img)))
    return "\n".join(out)

site = json.load(open(os.path.join(DOCS, "data", "site.json"), encoding="utf-8"))
made = kept = 0
for g in site["facilities"] + [site["context"]]:
    for c in g["categories"]:
        for r in c["records"]:
            f, ext = r.get("file"), r.get("ext")
            if not f or not r.get("source_path"):
                continue
            is_review_img = ext in ("png", "jpg", "jpeg") and "community" in f
            if ext != "pdf" and not is_review_img:
                continue
            dst = os.path.join(OUT, r["source_path"] + ".txt")
            if os.path.exists(dst) and not FORCE:
                kept += 1
                continue
            src = os.path.join(DOCS, f)
            txt = pdf_text(src) if ext == "pdf" else ocr_image(src)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf-8").write(txt)
            made += 1
print(f"{made} text files written, {kept} kept, in {OUT}")
