#!/usr/bin/env python3
"""Build the Psychiatry Black Pages static site.

Usage:  python3 build.py [DATASET_DIR] [OUTPUT_DIR]
Defaults: DATASET_DIR = path in dataset_path.txt (git-ignored), OUTPUT_DIR = ./docs

Copies only publishable files (see exclude_patterns in facilities.json) from the
dataset into OUTPUT_DIR/records/<facility-id>/..., writes OUTPUT_DIR/data/site.json,
and copies the static pages and assets.
Python 3 standard library only. Re-run any time the dataset changes.
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(HERE, "facilities.json"), encoding="utf-8"))
_local = os.path.join(HERE, "dataset_path.txt")  # private, git-ignored: one line with the dataset folder path
_default = open(_local).read().strip() if os.path.exists(_local) else os.path.dirname(HERE)
DATASET = os.path.abspath(os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else _default))
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(HERE, "docs")
EXCL = cfg["exclude_patterns"] + [os.path.basename(HERE)]
MAXB = cfg.get("max_file_mb", 95) * 1024 * 1024
skipped = []

def excluded(p):
    return any(x in p for x in EXCL)

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def pretty(name):
    base = os.path.splitext(name)[0]
    base = re.sub(r"_REDACTED$", "", base)
    return re.sub(r"[_]+", " ", base).strip()

_PLATFORMS = [("GoogleReview", "Google review"), ("YelpReview", "Yelp review"), ("FacebookReview", "Facebook reviews"),
              ("FacebookPost", "Facebook post"), ("BBBComplaint", "Better Business Bureau complaint"),
              ("FindRehabReview", "FindRehab review"), ("Reddit", "Reddit thread")]
_MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

def _fmt_date(tok):
    """'2024-10-22' -> 'Oct 22, 2024'; 'c2026-08' -> 'about Aug 2026'; '2019' -> '2019'."""
    about = tok.startswith("c")
    tok = tok.lstrip("c")
    m = re.fullmatch(r"(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", tok)
    if not m:
        return None
    y, mo, d = m.groups()
    out = y if not mo else (f"{_MON[int(mo) - 1]} {int(d)}, {y}" if d else f"{_MON[int(mo) - 1]} {y}")
    return ("about " + out) if about else out

def neutral_title(name):
    """Neutral display title for a community review/complaint capture: platform and posting date only,
    so the site does not summarize or characterize the allegations in its own words."""
    base = os.path.splitext(name)[0]
    label = next((t for pre, t in _PLATFORMS if base.startswith(pre)), "Community post")
    if base.startswith("Reddit_r"):
        label += f", r/{base.split('_')[1][1:]}"
    m = re.search(r"posted-(.+)$", base)
    if not m:
        return label
    toks = [t for t in m.group(1).split("_") if t not in ("partial-capture",)]
    if toks and toks[0] == "undated":
        return f"{label}, date unknown"
    dates = [d for d in (_fmt_date(t) for t in toks) if d]
    if not dates:
        return label
    if len(dates) > 1:
        label = re.sub(r"\b(review|complaint|post)\b", r"\1s", label)
    return f"{label}, posted " + (dates[0] if len(dates) == 1 else ", ".join(dates[:-1]) + " and " + dates[-1])

def title_for(src, name):
    """Display title: a "titles" entry ([filename-substring, title]) if one matches, else cleaned filename."""
    for pat, t in src.get("titles", []):
        if pat.lower() in name.lower():
            return t
    if src.get("neutral_titles"):
        return neutral_title(name)
    if src.get("strip_numbers"):               # "03_Occupancy.png" -> "Occupancy" (files still sort by number)
        return re.sub(r"^\d{1,2}\s+", "", pretty(name))
    return pretty(name)

def platform_link(src, sub, name):
    """Link a review screenshot to the platform it came from. platform_links maps a subfolder
    (e.g. "Google") to either one URL, or a list of [filename-substring, url] pairs; "*" matches any file."""
    for pat, url, lab in src.get("file_links", []):   # per-file source links, e.g. third-party reports
        if pat.lower() in name.lower():
            return {"orig_url": url, "orig_label": lab}
    folder = sub.split(os.sep)[0]
    v = src.get("platform_links", {}).get(folder)
    label = {"BBB": "BBB", "FindRehabCenters": "FindRehabCenters"}.get(folder, folder)
    if isinstance(v, str):
        return {"orig_url": v, "orig_label": label}
    for pat, url in (v or []):
        if pat == "*" or pat.lower() in name.lower():
            return {"orig_url": url, "orig_label": label}
    return {}

def collect(group):
    gid = group["id"]
    cats = {}
    for src in group["sources"]:
        if src.get("links"):  # external articles: listed as links, not copied (copyright)
            for l in src["links"]:
                cats.setdefault(src["category"], []).append({
                    "title": l["title"], "url": l["url"], "ext": "link",
                    "group": l.get("outlet", ""), "date": l.get("date", "")})
            continue
        root = os.path.join(DATASET, src["path"])
        if not os.path.exists(root):
            print(f"  ! missing source: {src['path']}")
            continue
        files = [root] if os.path.isfile(root) else [
            os.path.join(d, f) for d, dirs, fs in os.walk(root)
            if not any(x in os.path.relpath(d, root).split(os.sep) for x in src.get("exclude_dirs", []))
            for f in fs]
        for fp in sorted(files):
            rel = os.path.relpath(fp, DATASET)
            name = os.path.basename(fp)
            if excluded(rel):
                continue
            lo = next(((u, lab) for pat, u, lab in src.get("link_only", []) if pat.lower() in name.lower()), None)
            if lo:  # third-party document: list as a link to the original, don't copy the file
                cats.setdefault(src["category"], []).append({
                    "title": title_for(src, name), "url": lo[0], "ext": "link", "group": lo[1], "date": ""})
                continue
            m = src.get("match")
            if m:
                ms = [m] if isinstance(m, str) else m
                if not any(x.lower() in name.lower() for x in ms):
                    continue
            size = os.path.getsize(fp)
            if size > MAXB:
                skipped.append(rel); continue
            sub = "." if os.path.isfile(root) else os.path.relpath(os.path.dirname(fp), root)   # single-file sources have no subfolder
            subcat = "" if sub == "." else " / ".join(x[:1].upper() + x[1:] for x in sub.replace("_", " ").split(os.sep))
            if src.get("group") is not None:      # explicit subheading for this source
                subcat = src["group"]
            parts = ["records", gid, src.get("folder") or slug(src["category"])]
            if src.get("case_folder"):
                parts.append(src["case_folder"])
                subcat = src.get("case", src["case_folder"].replace("_", " "))
            dest_rel = os.path.join(*parts, name)
            dest = os.path.join(OUT, dest_rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            if not os.path.exists(dest) or os.path.getsize(dest) != size:
                shutil.copy2(fp, dest)
            cats.setdefault(src["category"], []).append({
                "title": title_for(src, name), "file": dest_rel.replace(os.sep, "/"),
                "ext": os.path.splitext(name)[1].lower().lstrip("."),
                "kb": round(size / 1024), "group": subcat, "source_path": rel.replace(os.sep, "/"),
                **platform_link(src, sub, name)})
    order = {s_["category"]: i for i, s_ in enumerate(group["sources"])}
    def key(kv):
        m = re.match(r"(\d+)\.", kv[0])
        return (int(m.group(1)) if m else 99, order.get(kv[0], 99))
    return [{"category": c, "records": r} for c, r in sorted(cats.items(), key=key)]

ZIP_NOTE = """{title}: {name}
Downloaded from the site's bulk-download link.

These files compile public records and published community accounts.
Inspection findings are cited as published, lawsuit claims are allegations,
and community accounts are unverified. Identifying information for patients
and frontline staff is redacted from reviews and screenshots; court filings
appear as filed. We are not responsible for your use of these records.
"""
def set_counts(g):
    """Records count excludes stats (the "1. Stats" categories are counted separately)."""
    ischart = lambda c: re.match(r"(\d+\.\s*)?stats\b", c["category"].lower()) is not None
    g["count"] = sum(len(c["records"]) for c in g["categories"] if not ischart(c))
    g["charts"] = sum(len(c["records"]) for c in g["categories"] if ischart(c))

def add_dl(g):
    """Bulk download is zipped in the visitor's browser (assets/app.js); record the total size."""
    g["dl_kb"] = sum(r.get("kb", 0) for c in g["categories"] for r in c["records"] if not r.get("url"))

def main():
    print(f"Dataset: {DATASET}\nOutput:  {OUT}")
    if os.path.exists(os.path.join(OUT, "records")):
        shutil.rmtree(os.path.join(OUT, "records"))
    if os.path.exists(os.path.join(OUT, "downloads")):
        shutil.rmtree(os.path.join(OUT, "downloads"))
    shutil.copytree(os.path.join(HERE, "static"), OUT, dirs_exist_ok=True)
    # footer: "Last updated <build date>" replaces the <!--UPDATED--> marker in every page
    import datetime
    _d = datetime.date.today()
    stamp = f"Last updated {_d.strftime('%B')} {_d.day}, {_d.year}"
    for _f in os.listdir(OUT):
        if _f.endswith(".html"):
            _p = os.path.join(OUT, _f)
            _s = open(_p, encoding="utf-8").read()
            if "<!--UPDATED-->" in _s:
                open(_p, "w", encoding="utf-8").write(_s.replace("<!--UPDATED-->", stamp))
    site = {"site": cfg["site"], "facilities": [], "context": None}
    for f in cfg["facilities"]:
        print(f"- {f['name']}")
        g = {k: v for k, v in f.items() if k != "sources"}
        g["categories"] = collect(f)
        set_counts(g)
        add_dl(g)
        site["facilities"].append(g)
    c = cfg["context"]; print(f"- {c['name']}")
    g = {k: v for k, v in c.items() if k != "sources"}
    g["categories"] = collect(c)
    set_counts(g)
    add_dl(g)
    site["context"] = g
    site["dl_all_kb"] = sum(x["dl_kb"] for x in site["facilities"] + [g])
    site["zip_note"] = ZIP_NOTE.replace("{title}", cfg["site"]["title"])
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    json.dump(site, open(os.path.join(OUT, "data", "site.json"), "w", encoding="utf-8"), indent=1)
    # search engines: sitemap.xml + robots.txt (base URL from facilities.json "site.url")
    base = cfg["site"].get("url", "").rstrip("/")
    if base:
        from urllib.parse import quote
        pages = ["", "about.html", "resources.html", "facility.html?id=context"]
        pages += [f"facility.html?id={quote(g['id'])}" for g in site["facilities"]]
        pages += [f"complaint.html?id={quote(g['id'])}" for g in site["facilities"] if not g.get("closed") and not g.get("no_complaint")]
        try:
            idx = json.load(open(os.path.join(HERE, "static", "resources.json")))
            pages += [p["href"] if p.get("href") else f"resources.html?p={quote(p['slug'])}" for p in idx.get("pages", [])]
        except Exception:
            pass
        today = __import__("datetime").date.today().isoformat()
        xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        xml += [f"  <url><loc>{base}/{p.replace('&', '&amp;')}</loc><lastmod>{today}</lastmod></url>" for p in pages]
        xml.append("</urlset>")
        open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(xml) + "\n")
        open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    total = sum(x["count"] for x in site["facilities"]) + site["context"]["count"]
    mb = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs) / 1e6
    print(f"\nDone: {total} records, {mb:.0f} MB in {OUT}")
    if skipped:
        print("Skipped (over size limit):", *skipped, sep="\n  ")
    import make_search                       # full-text search index (docs/pagefind/); skipped if pagefind isn't installed
    make_search.main(DATASET)

if __name__ == "__main__":
    main()
