"""Rebuild every chart in 07_Stats_charts from the CSVs published in the dataset.

Usage:  python3 make_charts.py [DATASET_DIR] [OUTPUT_DIR]
Defaults: DATASET_DIR = path in dataset_path.txt; OUTPUT_DIR = DATASET_DIR/07_Stats_charts
Inputs (all in the dataset):
  02_CMS_cost_reports/Indiana_psych_hospitals_cost_report_metrics_2011-2024.csv
  01_CMS_inspection_reports_2567/Indiana_psychiatric_hospitals_all/IN_psychiatric_hospitals_CMS_2567_deficiencies_2010-2026_from_QCOR.csv
  03_Court_statistics/*.csv
  facilities.json (this repo) for each hospital's county
Charts show reported figures only; titles describe what is plotted, not conclusions.
Requires: pandas, matplotlib
"""
import json, os, re, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
_p = os.path.join(HERE, "dataset_path.txt")
DATA = os.path.abspath(os.path.expanduser(sys.argv[1] if len(sys.argv) > 1 else open(_p).read().strip()))
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(DATA, "07_Stats_charts")
HILITE = "Sycamore Springs"; HILITE_CCN = "154059"; RB_CCN = "154005"; HOME = "Tippecanoe"

BLUE, ORANGE, GRAY, INK, MUTED, GRID = "#2780e3", "#e07b39", "#b8b8b8", "#222222", "#666666", "#e6e6e6"
SRC_COST = "Source: CMS Hospital Provider Cost Reports (Medicare), compiled by The Psychiatry Black Pages"
SRC_2567 = "Source: CMS QCOR Form 2567 deficiency data, compiled by The Psychiatry Black Pages"
SRC_COURT = "Source: Indiana Office of Court Services (ICOR trial court statistics; 2025 provisional), compiled by The Psychiatry Black Pages"
SRC_BOTH = "Sources: Indiana court statistics (ICOR) and CMS Hospital Provider Cost Reports, compiled by The Psychiatry Black Pages"
SRC_POP = "Sources: Indiana ICOR court statistics; U.S. Census county estimates. Compiled by The Psychiatry Black Pages"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})

# ---------- load ----------
M = pd.read_csv(os.path.join(DATA, "02_CMS_cost_reports/Indiana_psych_hospitals_cost_report_metrics_2011-2024.csv"), dtype={"CCN": str})
M["cmhc"] = M["Community MH center (org-wide finances/staff)"].eq("yes")
M["partial"] = M["Days in report"] < 330   # first/last-year reports covering part of a year: counts are not comparable
D = pd.read_csv(os.path.join(DATA, "01_CMS_inspection_reports_2567/Indiana_psychiatric_hospitals_all/IN_psychiatric_hospitals_CMS_2567_deficiencies_2010-2026_from_QCOR.csv"),
                usecols=["CCN", "Survey Event ID", "Survey Date", "Survey Type", "Deficiency Tag Type"], dtype=str)
D["Year"] = D["Survey Date"].str[:4].astype(int)
EV = D.drop_duplicates("Survey Event ID")
COMPLAINTS = EV[EV["Survey Type"].str.contains("Complaint", na=False)].groupby(["CCN", "Year"]).size()
CONDITION = D[D["Deficiency Tag Type"].eq("Condition")].groupby(["CCN", "Year"]).size()
YEARS_2567 = list(range(2010, int(D["Year"].max()) + 1))
CT = os.path.join(DATA, "03_Court_statistics")
def county_table(name):
    t = pd.read_csv(os.path.join(CT, name)); t.columns = [re.sub(r"\D", "", c) or c for c in t.columns]
    return t.set_index("County")
FIL = county_table("MH_case_filings_by_county_2010-2025.csv")
P100K = county_table("MH_case_filings_per_100k_residents_by_county_2010-2025.csv")
TVI = pd.read_csv(os.path.join(CT, "MH_case_filings_Tippecanoe_vs_Indiana_2010-2025.csv")).set_index("Year")
COUNTY = {f["ccn"]: f["county"] for f in json.load(open(os.path.join(HERE, "facilities.json")))["facilities"] if f.get("ccn")}
NAME = M.drop_duplicates("CCN", keep="last").set_index("CCN")["Facility"].to_dict()
YCOLS = [str(y) for y in range(2010, 2026)]

# ---------- drawing helpers ----------
def fig(h=5.0, w=9.0):
    f = plt.figure(figsize=(w, h), dpi=100); return f, f.add_axes([0.07, 0.17, 0.91, 0.58])
def frame(f, ax, title, sub, src, wrap=95):
    import textwrap
    lines = textwrap.wrap(sub, wrap) if sub else []
    f.text(0.012, 0.93, title, fontsize=16 if len(title) <= 62 else 13.5, weight="bold", color=INK, va="top")
    f.text(0.012, 0.855, "\n".join(lines), fontsize=11.5, color=MUTED, va="top")
    f.text(0.012, 0.02, src, fontsize=9, color="#888888")
    ax.set_position([0.07, 0.17, 0.91, 0.62 - 0.045 * max(len(lines), 1)])
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
def save(f, *parts):
    p = os.path.join(OUT, *parts); os.makedirs(os.path.dirname(p), exist_ok=True)
    f.savefig(p, facecolor="white"); plt.close(f); made.append(os.path.relpath(p, OUT))
def fmt(v, kind):
    if kind == "$": return f"${v:,.0f}"
    if kind == "int": return f"{v:,.0f}"
    return f"{v:,.1f}" if abs(v) < 100 else f"{v:,.0f}"
def line(s, title, sub, src, kind="num", parts=(), extra=None, minpts=2):
    s = s.dropna()
    if len(s) < minpts: return
    f, ax = fig(); ax.plot(s.index, s.values, color=BLUE, lw=2.6, marker="o", ms=5.5, label=extra and extra[2])
    if extra is not None:
        e = extra[0].dropna(); ax.plot(e.index, e.values, color=ORANGE, lw=2.6, marker="o", ms=5.5, label=extra[1]); ax.legend(frameon=False, loc="upper left")
    ax.annotate(fmt(s.iloc[-1], kind), (s.index[-1], s.iloc[-1]), xytext=(8, 8), textcoords="offset points", fontsize=11, color=INK)
    ax.set_ylim(bottom=0); ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    if kind == "$": ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"${v:,.0f}"))
    frame(f, ax, title, sub, src); save(f, *parts)
def yearbars(s, title, sub, src, parts):
    s = s.reindex(YEARS_2567, fill_value=0)  # all-zero years are drawn too: "none found" is a finding
    f, ax = fig(); ax.bar([str(y) for y in s.index], s.values, color=BLUE, width=0.6)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True)); ax.grid(axis="x", visible=False)
    plt.setp(ax.get_xticklabels(), rotation=45); frame(f, ax, title, sub, src); save(f, *parts)
def hbars(items, title, sub, src, parts, kind="num", wrap=95):
    """items: list of (label, value, highlight) sorted high->low."""
    n = len(items); h = 1.6 + 0.36 * n
    f = plt.figure(figsize=(10.5, h), dpi=100); top = 1 - 1.35 / h
    import textwrap
    nsub = len(textwrap.wrap(sub, wrap)); top = 1 - (1.05 + 0.2 * nsub) / h
    left = min(0.55, 0.03 + 0.0068 * max(len(l) for l, _, _ in items))
    ax = f.add_axes([left, 0.75 / h, 0.95 - left, top - 0.75 / h])
    labels = [l for l, _, _ in items][::-1]; vals = [v for _, v, _ in items][::-1]; hl = [x for _, _, x in items][::-1]
    ax.barh(range(n), vals, color=[BLUE if x else GRAY for x in hl], height=0.65)
    ax.set_yticks(range(n)); ax.set_yticklabels(labels, fontsize=10.5)
    for t, x in zip(ax.get_yticklabels(), hl):
        if x: t.set_weight("bold"); t.set_color(INK)
    for i, v in enumerate(vals): ax.text(v, i, " " + fmt(v, kind), va="center", fontsize=10.5, color=INK)
    ax.grid(axis="y", visible=False); ax.margins(x=0.08)
    import textwrap
    f.text(0.012, 1 - 0.3 / h, title, fontsize=16, weight="bold", color=INK, va="top")
    f.text(0.012, 1 - 0.68 / h, "\n".join(textwrap.wrap(sub, wrap)), fontsize=11.5, color=MUTED, va="top")
    f.text(0.012, 0.15 / h, src, fontsize=9, color="#888888")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    f.canvas.draw(); r = f.canvas.get_renderer()   # make room for the longest label
    lw = max(t.get_window_extent(r).width for t in ax.get_yticklabels()) / f.bbox.width
    pos = ax.get_position(); ax.set_position([lw + 0.03, pos.y0, 0.95 - lw - 0.03, pos.height])
    save(f, *parts)
def short(s, n=58): return s if len(s) <= n else s[:n - 1] + "…"

# ---------- derived series ----------
def series(ccn, col, full=False):
    t = M[(M.CCN == ccn) & ~(M.partial & full)]
    return t.set_index("Year")[col].astype(float)
def partial_note(ccn):
    t = M[(M.CCN == ccn) & M.partial]
    return "; ".join(f"{r.Year} report covers {r['Days in report']} days" for _, r in t.iterrows())
def county_discharges(county, year=None):
    """Combined discharges of the county's psychiatric hospitals. For a time series, only years in which
    every one of those hospitals filed a cost report are kept, so openings don't distort the trend."""
    ccns = [c for c, k in COUNTY.items() if k == county]
    g = M[M.CCN.isin(ccns) & ~M.partial].groupby("Year")["Discharges"]
    if year is not None: return g.sum().get(year)
    n = g.count(); return g.sum()[n == M[M.CCN.isin(ccns)].CCN.nunique()]
def filings(county):
    return FIL.loc[county, YCOLS].astype(float).set_axis(range(2010, 2026))
made = []

# ---------- 1. per-hospital charts ----------
for ccn in sorted(M.CCN.unique()):
    nm = NAME[ccn]; cmhc = M[M.CCN == ccn].cmhc.any(); county = COUNTY.get(ccn)
    d = f"CCN{ccn}_" + re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9]+", "_", nm)).strip("_")
    P = lambda fn: ("by_hospital", d, fn)
    line(series(ccn, "Discharges"), f"{nm}: discharges per year", ("As reported; " + partial_note(ccn)) if partial_note(ccn) else "", SRC_COST, "int", P("01_Discharges.png"), minpts=1)
    line(series(ccn, "Average length of stay (days)"), f"{nm}: average length of stay", "Patient days ÷ discharges", SRC_COST, "num", P("02_Average_Length_of_Stay.png"))
    line(series(ccn, "Occupancy %"), f"{nm}: occupancy", "Patient days ÷ available bed days (%)", SRC_COST, "num", P("03_Occupancy.png"))
    line(series(ccn, "Medicaid share of discharges %"), f"{nm}: Medicaid share of discharges", "Medicaid (Title XIX) discharges as % of all discharges", SRC_COST, "num", P("04_Medicaid_Share_of_Discharges.png"))
    if not cmhc:
        line(series(ccn, "Net revenue per discharge"), f"{nm}: net revenue per discharge", "Net patient revenue ÷ discharges (nominal dollars)", SRC_COST, "$", P("05_Net_Revenue_per_Discharge.png"))
        line(series(ccn, "FTE per occupied bed"), f"{nm}: payroll staff per occupied bed", "Payroll FTEs ÷ average daily census (excludes contract/agency staff)", SRC_COST, "num", P("06_Staff_per_Occupied_Bed.png"))
    yearbars(COMPLAINTS.get(ccn, pd.Series(dtype=int)), f"{nm}: complaint investigations", "Federal complaint survey events per year (CMS Form 2567 records with findings)", SRC_2567, P("07_Complaint_Investigations_by_Year.png"))
    yearbars(CONDITION.get(ccn, pd.Series(dtype=int)), f"{nm}: condition-level citations", "Condition-level deficiency citations per year (CMS Form 2567)", SRC_2567, P("08_Condition-Level_Citations_by_Year.png"))
    if county in FIL.index:
        line(filings(county), f"{county} County: mental health commitment filings", "New mental health (MH) cases filed per year; 2025 provisional", SRC_COURT, "int", P("09_County_MH_Commitment_Filings.png"))
        ratio = (filings(county) / county_discharges(county) * 100).dropna()
        if len(ratio) >= 3: line(ratio, f"{county} County: commitment filings per 100 psychiatric discharges",
             "County MH filings ÷ combined discharges of its psychiatric hospitals × 100. Filings also come from general-hospital EDs and other facilities, so this is a rough ratio, not a per-hospital rate.",
             SRC_BOTH, "num", P("10_County_Filings_per_100_Psychiatric_Discharges.png"))
        line(P100K.loc[county, YCOLS].astype(float).set_axis(range(2010, 2026)), f"{county} County: commitment filings per 100,000 residents",
             "New MH cases filed per 100,000 residents; 2025 provisional", SRC_POP, "num", P("11_County_MH_Commitment_Filings_per_100k_Residents.png"))

# ---------- 2. Indiana comparison ----------
L = M[M.Year >= 2022].sort_values("Year").drop_duplicates("CCN", keep="last")
def comp(col, title, sub, fn, kind="num", no_cmhc=False):
    t = L[~L.cmhc] if no_cmhc else L
    t = t.dropna(subset=[col]).sort_values(col, ascending=False)
    hbars([(f"{r.Facility} ({r.Year})", float(r[col]), r.CCN == HILITE_CCN) for _, r in t.iterrows()], title, sub, SRC_COST, ("Indiana_comparison", fn), kind)
comp("Occupancy %", "Occupancy, Indiana psychiatric hospitals", f"Latest cost-report year (2022–2024); {HILITE} highlighted", "01_Occupancy.png")
comp("Average length of stay (days)", "Average length of stay (days)", f"Latest cost-report year; {HILITE} highlighted", "02_Average_Length_of_Stay.png")
comp("Medicaid share of discharges %", "Medicaid share of discharges (%)", f"Latest cost-report year; {HILITE} highlighted", "03_Medicaid_Share_of_Discharges.png")
comp("Net revenue per discharge", "Net patient revenue per discharge", "Latest cost-report year; excludes community mental health centers (organization-wide finances)", "04_Net_Revenue_per_Discharge.png", "$", True)
comp("FTE per occupied bed", "Payroll staff per occupied bed", "Latest cost-report year; payroll FTEs only (no contract/agency staff); excludes community MH centers", "05_Staff_per_Occupied_Bed.png", "num", True)
since = lambda s: s[s.index.get_level_values("Year") >= 2016].groupby(level="CCN").sum()
ci, cc = since(COMPLAINTS), since(CONDITION)
rows = [(f"{r.Facility}", ci.get(r.CCN, 0) / r.Beds * 100, r.CCN == HILITE_CCN) for _, r in L.iterrows() if r.Beds and r.Beds > 0]
hbars(sorted(rows, key=lambda x: -x[1]), "Federal complaint investigations per 100 beds, 2016–2026",
      f"Complaint survey events with findings ÷ beds (latest cost report) × 100; {HILITE} highlighted", SRC_2567, ("Indiana_comparison", "06_Complaint_Investigations_per_100_Beds.png"))
rows = [(f"{r.Facility}", float(cc.get(r.CCN, 0)), r.CCN == HILITE_CCN) for _, r in L.iterrows()]
hbars(sorted(rows, key=lambda x: -x[1]), "Condition-level federal citations, 2016–2026",
      f"Count of condition-level deficiency rows; {HILITE} highlighted", SRC_2567, ("Indiana_comparison", "07_Condition-Level_Citations_2016-2026.png"), "int")
rows = []
for county in sorted(set(COUNTY.values())):
    dis = county_discharges(county, 2024)
    if county in FIL.index and dis:
        hosp = ", ".join(sorted(NAME[c] for c, k in COUNTY.items() if k == county and c in NAME and not M[(M.CCN == c) & (M.Year == 2024)].empty))
        rows.append((short(f"{county} ({hosp})"), float(FIL.loc[county, "2024"]) / dis * 100, county == HOME))
hbars(sorted(rows, key=lambda x: -x[1]), "Commitment filings per 100 psychiatric discharges, by county (2024)",
      f"County MH filings ÷ combined 2024 discharges of the county's psychiatric hospitals × 100; {HOME} highlighted. Rough ratio: filings also come from general-hospital EDs and other facilities.",
      SRC_BOTH, ("Indiana_comparison", "08_County_Commitment_Filings_per_100_Psychiatric_Discharges_2024.png"), "int")
c24 = FIL.drop(index="INDIANA TOTAL")["2024"].astype(float).sort_values(ascending=False)
hbars([(c, v, c == HOME) for c, v in c24.head(20).items()], "Mental health commitment filings, top 20 counties (2024)",
      f"New MH cases filed per county; {HOME} highlighted", SRC_COURT, ("Indiana_comparison", "09_County_MH_Commitment_Filings_Top_20_2024.png"), "int")
k24 = P100K.drop(index="INDIANA TOTAL")["2024"].astype(float).sort_values(ascending=False)
hbars([(c, v, c == HOME) for c, v in k24.head(25).items()], "Commitment filings per 100,000 residents, top 25 counties (2024)",
      f"New mental health (MH) cases filed per 100,000 residents. Indiana: {P100K.loc['INDIANA TOTAL','2024']:.0f}. {HOME} highlighted.", SRC_POP,
      ("Indiana_comparison", "10_County_MH_Commitment_Filings_per_100k_Residents_Top_25_2024.png"), "int")

# ---------- 3. Tippecanoe / Sycamore Springs / River Bend ----------
S, R = (lambda col: series(HILITE_CCN, col)), (lambda col: series(RB_CCN, col))
SF, RF = (lambda col: series(HILITE_CCN, col, True)), (lambda col: series(RB_CCN, col, True))  # full-year reports only
tf = TVI["Tippecanoe_MH_filings"].astype(float)
idx = lambda s, base=2018: (s / s.get(base) * 100) if s.get(base) else s * float("nan")
def bars(s, title, sub, src, fn, kind="int"):
    s = s.dropna(); f, ax = fig(); ax.bar([str(y) for y in s.index], s.values, color=BLUE, width=0.65)
    for i, v in enumerate(s.values): ax.text(i, v, fmt(v, kind), ha="center", va="bottom", fontsize=10, color=INK)
    ax.grid(axis="x", visible=False); plt.setp(ax.get_xticklabels(), rotation=45); frame(f, ax, title, sub, src); save(f, fn)
SRC_S = f"Source: CMS Hospital Provider Cost Reports (CCN {HILITE_CCN})"; SRC_SR = f"Source: CMS Hospital Provider Cost Reports (CCN {HILITE_CCN}, {RB_CCN})"
SRC_TC = "Source: Indiana Office of Judicial Administration, trial court statistics (2025 provisional)"
bars(tf, "Mental health court filings, Tippecanoe County", "New MH (mental health) cases filed per year, 2010–2025", SRC_TC, "01_Tippecanoe_MH_filings_2010-2025.png")
line(TVI["Tippecanoe_index_2018eq100"].astype(float), "MH case filings indexed to 2018: Tippecanoe vs. Indiana", "2018 = 100", SRC_TC, "int", ("02_Indexed_Tippecanoe_vs_Indiana.png",),
     extra=(TVI["Indiana_index_2018eq100"].astype(float), "Indiana", "Tippecanoe"))
line(TVI["Tippecanoe_share_pct"].astype(float), "Tippecanoe's share of all Indiana MH filings", "Percent of statewide mental health case filings", SRC_TC, "num", ("03_Tippecanoe_share_of_Indiana_MH_filings.png",))
bars((tf / SF("Discharges") * 100).dropna(), f"County MH filings per 100 {HILITE} discharges", f"Tippecanoe MH case filings ÷ {HILITE} discharges × 100; full-year cost reports only", SRC_S + "; Indiana trial court statistics. County filings include all facilities.", "04_MH_filings_per_100_Sycamore_discharges.png")
line(SF("Discharges"), f"{HILITE} discharges vs. Tippecanoe MH court filings", "Annual counts; full-year cost reports only", SRC_S + "; Indiana trial court statistics", "int", ("05_Sycamore_discharges_vs_MH_filings.png",), extra=(tf.loc[2011:2024], "County MH filings", f"{HILITE} discharges"))
bars(SF("Medicaid discharges"), f"{HILITE} Medicaid discharges", "Medicaid (Title XIX) discharges per year, full-year cost reports; Title XIX may exclude Medicaid managed care", SRC_S, "06_Sycamore_Medicaid_discharges.png")
line(S("Average length of stay (days)"), f"{HILITE} average length of stay", "Days per discharge, as reported", SRC_S, "num", ("07_Sycamore_average_length_of_stay.png",))
line(idx(S("Net patient revenue")), f"{HILITE}: net patient revenue and discharges, indexed", "Indexed to 2018 = 100", SRC_S, "int", ("08_Sycamore_revenue_vs_discharges_indexed.png",), extra=(idx(S("Discharges")), "Discharges", "Net patient revenue"))
line(S("Occupancy %"), f"Occupancy: {HILITE} vs. River Bend", "Patient days ÷ available bed days (%), as reported", SRC_SR, "num", ("09_Occupancy_Sycamore_vs_RiverBend.png",), extra=(R("Occupancy %"), "River Bend", HILITE))
comb = SF("Discharges").add(RF("Discharges")).dropna()
line(idx(comb), "Tippecanoe psychiatric discharges vs. county MH filings, indexed", f"Indexed to 2018 = 100; {HILITE} and River Bend discharges combined", SRC_SR + "; Indiana trial court statistics", "int", ("10_Combined_discharges_vs_MH_filings_indexed.png",), extra=(idx(tf.loc[2011:2024]), "County MH filings", "Combined discharges"))
line(S("Medicaid share of discharges %"), f"Medicaid share of discharges: {HILITE} vs. River Bend", "Medicaid (Title XIX) discharges as % of all discharges; managed care may be excluded", SRC_SR, "num", ("11_Medicaid_share_Sycamore_vs_RiverBend.png",), extra=(R("Medicaid share of discharges %"), "River Bend", HILITE))
line(S("Net revenue per discharge"), "Net patient revenue per discharge", "Nominal dollars, not inflation-adjusted. River Bend is part of a nonprofit system; accounting may differ.", SRC_SR, "$", ("12_Revenue_per_discharge_Sycamore_vs_RiverBend.png",), extra=(R("Net revenue per discharge"), "River Bend", HILITE))
line(idx(S("Net patient revenue")), "Total net patient revenue, indexed to 2018", "2018 = 100", SRC_SR, "int", ("13_Net_revenue_indexed_Sycamore_vs_RiverBend.png",), extra=(idx(R("Net patient revenue")), "River Bend", HILITE))
line(S("Average length of stay (days)"), "Average length of stay (days)", "Patient days ÷ discharges, as reported", SRC_SR, "num", ("14_Length_of_stay_Sycamore_vs_RiverBend.png",), extra=(R("Average length of stay (days)"), "River Bend", HILITE))
cs, cr = COMPLAINTS.get(HILITE_CCN, pd.Series(dtype=int)).reindex(YEARS_2567, fill_value=0), COMPLAINTS.get(RB_CCN, pd.Series(dtype=int)).reindex(YEARS_2567, fill_value=0)
f, ax = fig(); x = range(len(YEARS_2567))
ax.bar([i - 0.2 for i in x], cs.values, 0.4, color=BLUE, label=HILITE); ax.bar([i + 0.2 for i in x], cr.values, 0.4, color=ORANGE, label="River Bend")
ax.set_xticks(list(x)); ax.set_xticklabels([str(y) for y in YEARS_2567], rotation=45); ax.legend(frameon=False); ax.grid(axis="x", visible=False)
ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
frame(f, ax, "Federal complaint investigations (CMS-2567), by year", "On-site complaint surveys with findings; excludes complaints closed without a federal survey", f"Source: CMS QCOR Hospital 2567s (CCN {HILITE_CCN}, {RB_CCN})"); save(f, "15_CMS_complaint_investigations_Sycamore_vs_RiverBend.png")
line(idx(S("Net patient revenue")), f"{HILITE}: net patient revenue and total salaries, indexed", "Indexed to 2018 = 100 (nominal dollars)", SRC_S, "int", ("16_Sycamore_payroll_vs_revenue.png",), extra=(idx(S("Total salaries")), "Total salaries", "Net patient revenue"))
line(S("FTE per occupied bed"), f"{HILITE} staff per occupied bed", "Payroll FTEs ÷ average daily census, as reported; excludes contract/agency staff", SRC_S, "num", ("17_Sycamore_staff_per_occupied_bed.png",))

print(f"{len(made)} charts written to {OUT}")
