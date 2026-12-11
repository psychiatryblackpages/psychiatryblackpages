"""Split the QCOR federal deficiency data into one PDF per inspection (survey event) per hospital.

Usage:  python3 make_2567_pdfs.py [DATASET_DIR] [--force]   (--force rewrites existing PDFs)
Default DATASET_DIR = path in dataset_path.txt.

Reads   01_CMS_inspection_reports_2567/Indiana_psychiatric_hospitals_all/IN_psychiatric_hospitals_CMS_2567_deficiencies_2010-2026_from_QCOR.csv
        01_CMS_inspection_reports_2567/IU_Health_Arnett_CCN150173/*.csv
        facilities.json (this repo) for hospital names and CCNs
Writes  01_CMS_inspection_reports_2567/by_survey/CCN<ccn>_<Name>/<Name>_<date>_<eventID>_<type>.pdf
Skips   inspections that already have an official CMS-2567 PDF in the hospital's own folder
        (e.g. Sycamore_Springs_CCN154059, River_Bend_CCN154005), matched by event ID or date.
Each PDF reproduces the CMS text as published and is labeled as compiled data, not the official form.
Requires: reportlab (pip3 install reportlab)
"""
import csv, glob, html, json, os, re, sys
from collections import defaultdict
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether

HERE = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(HERE, "dataset_path.txt")
_args = [a for a in sys.argv[1:] if not a.startswith("--")]
DATA = os.path.abspath(os.path.expanduser(_args[0] if _args else open(_p).read().strip()))
BASE = os.path.join(DATA, "01_CMS_inspection_reports_2567")
OUT = os.path.join(BASE, "by_survey")

fac = json.load(open(os.path.join(HERE, "facilities.json"), encoding="utf-8"))["facilities"]
by_ccn = {str(f["ccn"]): f for f in fac if f.get("ccn")}

def camel(fid):
    return "".join(w.capitalize() for w in re.split(r"[^a-z0-9]+", fid) if w)

def type_slug(t):
    return "-".join(sorted(w.strip().lower() for w in t.split(",") if w.strip())) or "survey"

rows = []
for f in [os.path.join(BASE, "Indiana_psychiatric_hospitals_all", "IN_psychiatric_hospitals_CMS_2567_deficiencies_2010-2026_from_QCOR.csv")] + \
         glob.glob(os.path.join(BASE, "IU_Health_Arnett_CCN150173", "*.csv")):
    rows += list(csv.DictReader(open(f, encoding="utf-8", errors="replace")))

events = defaultdict(list)
for r in rows:
    if r["CCN"] in by_ccn:
        events[(r["CCN"], r["Survey Event ID"], r["Survey Date"], r["Survey Type"])].append(r)

def official(ccn):
    """Event IDs and dates already covered by official PDFs in the hospital's own folder."""
    ids, dates = set(), set()
    for d in glob.glob(os.path.join(BASE, f"*_CCN{ccn}")):
        for pdf in glob.glob(os.path.join(d, "*.pdf")):
            n = os.path.basename(pdf)
            ids |= set(re.findall(r"[A-Z0-9]{6}", n))
            dates |= set(re.findall(r"\d{4}-\d{2}-\d{2}", n))
    return ids, dates

ss = getSampleStyleSheet()
H = ParagraphStyle("h", parent=ss["Title"], fontSize=15, leading=19, spaceAfter=4)
SUB = ParagraphStyle("s", parent=ss["Normal"], fontSize=9.5, leading=13, textColor="#444444")
TAG = ParagraphStyle("t", parent=ss["Heading3"], fontSize=11, leading=14, spaceBefore=10, spaceAfter=2)
BODY = ParagraphStyle("b", parent=ss["Normal"], fontName="Courier", fontSize=8.5, leading=10.5)
NOTE = ParagraphStyle("n", parent=ss["Normal"], fontSize=8, leading=10, textColor="#555555")

def esc(t):
    return html.escape(re.sub(r"\n{3,}", "\n\n", html.unescape(t or "").strip()), quote=False).replace("\n", "<br/>")

made = skipped = 0
for (ccn, ev, date, typ), recs in sorted(events.items()):
    f = by_ccn[ccn]
    ids, dates = official(ccn)
    if ev in ids or date in dates:
        skipped += 1
        continue
    name = camel(f["id"])
    folder = os.path.join(OUT, f"CCN{ccn}_{name}")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{name}_{date}_{ev}_{type_slug(typ)}.pdf")
    if os.path.exists(path) and "--force" not in sys.argv:
        continue
    r0 = recs[0]
    story = [
        Paragraph(esc(r0["Facility Name"]), H),
        Paragraph(f"Federal statement of deficiencies (CMS Form 2567 findings) &middot; Survey date {date} &middot; "
                  f"Event ID {ev} &middot; {esc(typ)} survey &middot; CCN {ccn}", SUB),
        Paragraph(esc(f"{r0['Street Address']}, {r0['City']}, {r0['State/Territory']} {r0['ZIP']}"), SUB),
        Spacer(1, 6),
        Paragraph("Compiled by The Psychiatry Black Pages from the CMS QCOR national deficiency data file (qcor.cms.gov). "
                  "The text below is reproduced as published by CMS. This is not the official CMS-2567 form; "
                  "the official document can be requested from CMS or the Indiana Department of Health.", NOTE),
        Spacer(1, 4),
        Paragraph((f"{n} deficienc{'y' if n == 1 else 'ies'} cited" if (n := sum(1 for x in recs if "Not A Deficiency" not in x["Deficiency Description"]))
                   else "No deficiencies cited (initial comments only)"), SUB),
    ]
    for r in sorted(recs, key=lambda x: x["Deficiency Tag"]):
        text = "".join(r.get(f"Statement of Deficiency Text (Part {i})", "") for i in range(1, 5))
        head = f"{esc(r['Deficiency Tag'])} &ndash; {esc(r['Deficiency Description'])} ({esc(r['Deficiency Tag Type'])})"
        story += [KeepTogether([Paragraph(head, TAG)]), Paragraph(esc(text), BODY)]
    SimpleDocTemplate(path, pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                      topMargin=0.7 * inch, bottomMargin=0.7 * inch,
                      title=f"{r0['Facility Name']} {date} {ev}", author="Compiled from CMS QCOR data").build(story)
    made += 1

print(f"{made} PDFs written to {OUT}; {skipped} inspections skipped (official PDF already in dataset)")
