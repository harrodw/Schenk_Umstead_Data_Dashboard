#!/usr/bin/env python3
"""
Build data/dashboard-data.js for the Schenck + Umstead camera-trap dashboard.

Inputs  : deployments_schenk_umstead_cleaned.csv, sequences_schenk_umstead_cleaned.csv
Outputs : data/dashboard-data.js  (window.DASH_DATA = {...})
          data/qc_report.txt      (counts of everything that was excluded, and why)

Decisions (each one is a setting below so it can be changed and the script re-run):
  * SITE_RADIUS_M   cameras that are all within this distance of each other (complete linkage,
                    computed separately for each park) are one "site".      [user: 50 m]
  * Every sequence is one detection record (no independence interval).     [user]
  * A sequence is used only if its Deployment name matches a deployment record AND its timestamp
    falls inside that deployment's Start/End dates (+1 day).               [pipeline choice - flagged]
  * Human activity = 'Human non-staff' + 'Human'. 'Human-Camera Trapper' (staff) is excluded.
    Vehicles and domestic animals are not counted as human activity.        [pipeline choice - flagged]
"""
import sys, json, re, math
import numpy as np, pandas as pd
from scipy.cluster.hierarchy import linkage, fcluster

DEP_CSV = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads/deployments_schenk_umstead_cleaned.csv"
SEQ_CSV = sys.argv[2] if len(sys.argv) > 2 else "/mnt/user-data/uploads/sequences_schenk_umstead_cleaned.csv"
OUT_DIR = sys.argv[3] if len(sys.argv) > 3 else "data"

SITE_RADIUS_M = 50
MIN_DETECTIONS_FOR_MODEL = 20      # total detections in the tab
MIN_SITES_DETECTED_FOR_MODEL = 8   # units (sites or site-years) with >=1 detection
ZERO_SEQ_MIN_DAYS = 14             # a deployment this long with no sequences of ANY kind is treated as a failed camera (camera-trap-qc)
HOUR_BINS = 48                     # half-hour bins
COORD_DECIMALS = 3                 # public map: 3 decimals ~ 100 m. Set to 5 for exact site centres (flagged, see About)
LAT0 = 35.83
PARK_BOX = dict(xmin=-79.0, xmax=-78.6, ymin=35.7, ymax=35.95)   # drops the stray Kansas deployment

SPECIES = {  # Common.Name in the sequences file -> key used on the site
    "White-tailed Deer": "white_tailed_deer",
    "Eastern Gray Squirrel": "gray_squirrel",
    "Coyote": "coyote",
    "Northern Raccoon": "raccoon",
    "Virginia Opossum": "opossum",
    "Eastern Cottontail": "cottontail",
    "Grey Fox": "gray_fox",
    "Red Fox": "red_fox",
    "Wild Turkey": "turkey",
    "Southern Flying Squirrel": "flying_squirrel",
    "North American River Otter": "river_otter",
    "Striped Skunk": "striped_skunk",
}
HUMAN_NAMES = {"Human non-staff", "Human"}
qc = []

# ---------------------------------------------------------------- deployments
d = pd.read_csv(DEP_CSV)
qc.append(f"Deployment rows read (cleaned file): {len(d)}")
d["Location"] = d["Location"].replace({"Schenk": "Schenck"})
d = d.rename(columns={"Camera.Status": "Status"})
d["S"] = pd.to_datetime(d["Start.Date"]).dt.tz_localize(None).dt.normalize()
d["E"] = pd.to_datetime(d["End.Date"]).dt.tz_localize(None).dt.normalize()
d = d[["Deployment", "Location", "Year", "x", "y", "S", "E", "Status"]]

# extra raw deployment files (Wildlife Insights export format), filtered to the Raleigh study area
EXTRA = [a for a in sys.argv[4:]] if len(sys.argv) > 4 else [
    "/mnt/user-data/uploads/deployments_2024.csv", "/mnt/user-data/uploads/deployments_2026.csv"]
alias = {}   # placename -> deployment_id, for sequences that use the placename instead
for f in EXTRA:
    r = pd.read_csv(f)
    box = r.longitude.between(PARK_BOX["xmin"], PARK_BOX["xmax"]) & r.latitude.between(PARK_BOX["ymin"], PARK_BOX["ymax"])
    r = r[box].copy()
    txt = (r.subproject_name.fillna("") + " " + r.deployment_id.fillna("")).str.lower()
    r["Location"] = np.where(txt.str.contains("schenc"), "Schenck", np.where(txt.str.contains("umstead"), "Umstead", None))
    r = r[r.Location.notna()]
    r["S"] = pd.to_datetime(r.start_date).dt.tz_localize(None).dt.normalize()
    r["E"] = pd.to_datetime(r.end_date).dt.tz_localize(None).dt.normalize()
    for pn, di in zip(r.placename, r.deployment_id):
        if pn != di: alias.setdefault(pn, di)
    add = pd.DataFrame({"Deployment": r.deployment_id, "Location": r.Location, "Year": r.S.dt.year, "x": r.longitude,
                        "y": r.latitude, "S": r.S, "E": r.E, "Status": r.camera_functioning})
    qc.append(f"Extra deployments added from {f.split('/')[-1]}: {len(add)} (Raleigh study area only; file had {len(pd.read_csv(f))} rows nationwide)")
    d = pd.concat([d, add], ignore_index=True)

out_of_box = ~d.x.between(PARK_BOX["xmin"], PARK_BOX["xmax"]) | ~d.y.between(PARK_BOX["ymin"], PARK_BOX["ymax"])
qc.append(f"Deployments outside the Raleigh study area (dropped): {int(out_of_box.sum())} -> {d[out_of_box].Deployment.tolist()}")
d = d[~out_of_box].copy()

# A name can be re-used in different years, so rows are only merged when their date windows overlap.
n0 = len(d)
d = d.sort_values(["Deployment", "S"]).reset_index(drop=True)
rows = []
for name, g in d.groupby("Deployment", sort=False):
    cur = None
    for _, r in g.iterrows():
        if cur is not None and r.S <= cur["E"]:
            cur["E"] = max(cur["E"], r.E)
        else:
            if cur is not None: rows.append(cur)
            cur = r.to_dict()
    rows.append(cur)
d = pd.DataFrame(rows).reset_index(drop=True)
qc.append(f"Deployment rows after merging same-name rows with overlapping dates: {n0} -> {len(d)}")
reused = d.groupby("Deployment").size(); reused = reused[reused > 1]
qc.append(f"Deployment names used for more than one separate period: {len(reused)}")
d["camdays"] = np.maximum(1, (d.E - d.S).dt.days)
d["Year"] = d.Year.astype(int)

d["X"] = d.x * 111320 * math.cos(math.radians(LAT0))
d["Y"] = d.y * 110574
d["site"] = ""
for loc, prefix in (("Schenck", "S"), ("Umstead", "U")):
    idx = d.index[d.Location == loc]
    Z = linkage(d.loc[idx, ["X", "Y"]].values, method="complete")
    lab = fcluster(Z, SITE_RADIUS_M, criterion="distance")
    d.loc[idx, "site"] = [f"{prefix}{l:03d}" for l in lab]
sites = d.groupby("site").agg(loc=("Location", "first"), lat=("y", "mean"), lon=("x", "mean"),
                              ncam=("Deployment", "size")).reset_index()
qc.append(f"Sites at {SITE_RADIUS_M} m: " + ", ".join(f"{k}={v}" for k, v in sites.groupby('loc').size().items()))

# ---------------------------------------------------------------- sequences
s = pd.read_csv(SEQ_CSV, low_memory=False)
qc.append(f"Sequence rows read: {len(s)}")
has_time = s["Time.Start"].astype(str).str.contains(r"\d:\d")
qc.append(f"Sequence rows with a date but no time of day (excluded, never treated as midnight): {int((~has_time).sum())}")
s = s[has_time].copy()
s["ts"] = pd.to_datetime(s["Time.Start"], errors="coerce", format="mixed")
qc.append(f"Sequence rows with unreadable Time.Start (dropped): {int(s.ts.isna().sum())}")
s = s[s.ts.notna()].copy()
known = set(d.Deployment)
s["Deployment"] = s.Deployment.map(lambda n: alias[n] if (n not in known and n in alias) else n)
s["sid"] = np.arange(len(s))
mm = s.merge(d[["Deployment", "site", "Location", "Year", "S", "E"]], on="Deployment", how="left", suffixes=("", "_dep"))
mm["inside"] = mm.site.notna() & (mm.ts >= mm.S) & (mm.ts < mm.E + pd.Timedelta(days=2))
good = mm[mm.inside].drop_duplicates("sid")
has_name = set(mm[mm.site.notna()].sid)
unmatched_rows = s[~s.sid.isin(has_name)]
outside_rows = mm[mm.site.notna() & ~mm.sid.isin(good.sid)].drop_duplicates("sid")
N_UNMATCHED_ROWS = int(len(unmatched_rows)); N_UNMATCHED_NAMES = int(unmatched_rows.Deployment.nunique()); N_SEQ_TOTAL = int(len(s))
qc.append(f"Rows whose Deployment name is not in any deployments file (no coordinates, excluded): {N_UNMATCHED_ROWS} from {N_UNMATCHED_NAMES} names: {sorted(unmatched_rows.Deployment.unique())[:10]}")
N_OUTSIDE = int(len(outside_rows))
qc.append(f"Rows whose name matches but whose timestamp is outside every Start/End window for that name (excluded): {N_OUTSIDE} of {N_SEQ_TOTAL}")
qc.append("  outside-window rows by deployment year: " + str(outside_rows.Year_dep.value_counts().sort_index().to_dict()))
m = good.copy()
m["year"] = m.Year_dep.astype(int)       # year of the deployment (from its start date for 2024/2026; as recorded for older files)
m["cn"] = m["Common.Name"].astype(str).str.strip()
m["sp"] = m.cn.map(SPECIES)
m["is_human"] = m.cn.isin(HUMAN_NAMES)
genus_level = m["sp"].notna() & m["Species.Name"].astype(str).str.contains(r"_NA$|_sp$|\bsp\.?$", regex=True)
qc.append(f"Rows with a genus-level identification (excluded from species analyses): {int(genus_level.sum())} -> {m[genus_level]['Species.Name'].value_counts().to_dict()}")
m.loc[genus_level, "sp"] = np.nan
qc.append("Rows used for species counts: " + str(int(m.sp.notna().sum())) + "; human rows: " + str(int(m.is_human.sum())))
qc.append("Rows in other categories (not shown on the site): " + str(m[m.sp.isna() & ~m.is_human].cn.value_counts().head(12).to_dict()))

# ---------------------------------------------------------------- public display positions (~100 m) kept inside the parks
# No park boundary file is available, so "inside" is enforced like this: sites are grouped into contiguous clusters
# (single linkage, 400 m); a rounded position must fall inside the convex hull of the real camera positions of its
# own cluster, otherwise it is moved to the nearest point of that hull. A cluster with only one or two sites has no
# area, so those sites keep (almost) their real position. Supply boundary GeoJSON files in boundaries/ to replace this.
from shapely.geometry import MultiPoint, Point
from shapely.ops import nearest_points
def to_xy(lat, lon): return lon * 111320 * math.cos(math.radians(LAT0)), lat * 110574
def to_ll(x, y): return y / 110574, x / (111320 * math.cos(math.radians(LAT0)))
sites["dlat"] = sites.lat; sites["dlon"] = sites.lon; sites["disp_m"] = 0.0; sites["mode"] = "rounded"
for loc in ("Schenck", "Umstead"):
    idx = sites.index[sites["loc"] == loc]
    xy = np.array([to_xy(la, lo) for la, lo in zip(sites.loc[idx, "lat"], sites.loc[idx, "lon"])])
    comp = fcluster(linkage(xy, method="single"), 400, criterion="distance") if len(idx) > 1 else np.array([1])
    for c in np.unique(comp):
        sel = np.where(comp == c)[0]
        hull = MultiPoint([tuple(xy[i]) for i in sel]).convex_hull
        for i in sel:
            la, lo = sites.loc[idx[i], "lat"], sites.loc[idx[i], "lon"]
            rx, ry = to_xy(round(la, COORD_DECIMALS), round(lo, COORD_DECIMALS))
            pt = Point(rx, ry); mode = "rounded"
            if hull.geom_type == "Polygon":
                if not hull.covers(pt):
                    pt = nearest_points(hull, pt)[0]; mode = "pulled_to_hull"
            else:   # one or two sites in the cluster: no area to round within
                pt = nearest_points(hull, pt)[0]; mode = "near_exact"
            dl, do = to_ll(pt.x, pt.y)
            sites.loc[idx[i], ["dlat", "dlon", "mode"]] = [dl, do, mode]
            sites.loc[idx[i], "disp_m"] = float(np.hypot(pt.x - xy[i][0], pt.y - xy[i][1]))
cnt_modes = sites.groupby(["loc", "mode"]).size().to_dict()
qc.append(f"Public position handling by park: {cnt_modes}; displacement from true position: median {sites.disp_m.median():.0f} m, max {sites.disp_m.max():.0f} m")

# ---------------------------------------------------------------- failed-camera screen (camera-trap-qc: drop from the exposure denominator)
used = set(zip(m.Deployment, m.S))
d["has_seq"] = [(n_, sd_) in used for n_, sd_ in zip(d.Deployment, d.S)]
fail = (~d.has_seq) & (d.camdays >= ZERO_SEQ_MIN_DAYS)
qc.append(f"Deployments of >= {ZERO_SEQ_MIN_DAYS} days with no sequences of any kind (treated as failed; removed from effort): {int(fail.sum())} deployments, {int(d[fail].camdays.sum())} of {int(d.camdays.sum())} camera-days; status values: {d[fail].Status.fillna('blank').value_counts().to_dict()}")
FAIL_DAYS = int(d[fail].camdays.sum())
d.loc[fail, "camdays"] = 0

# ---------------------------------------------------------------- effort / counts per site-year
eff = d.assign(year=d.Year.astype(int)).groupby(["site", "year"]).camdays.sum().rename("camdays").reset_index()
eff = eff[eff.camdays > 0]
cnt = (m[m.sp.notna()].groupby(["site", "year", "sp"]).size().rename("n").reset_index())
hum = m[m.is_human].groupby(["site", "year"]).size().rename("human").reset_index()

site_years = eff.merge(hum, on=["site", "year"], how="left").fillna({"human": 0})
site_years["human"] = site_years.human.astype(int)
sp_keys = list(SPECIES.values())
piv = cnt.pivot_table(index=["site", "year"], columns="sp", values="n", fill_value=0).reset_index()
site_years = site_years.merge(piv, on=["site", "year"], how="left")
for k in sp_keys:
    if k not in site_years: site_years[k] = 0
    site_years[k] = site_years[k].fillna(0).astype(int)
loc_of = sites.set_index("site")["loc"].to_dict()
site_years["loc"] = site_years.site.map(loc_of)

# ---------------------------------------------------------------- local sunrise/sunset -> night flag (clock time, DST-aware)
from astral import Observer
from astral.sun import sun
import zoneinfo
TZ = zoneinfo.ZoneInfo("America/New_York")
loc_xy = sites.groupby("loc")[["lat", "lon"]].mean()
_sun = {}
def sun_times(loc, day):
    k = (loc, day)
    if k not in _sun:
        t = sun(Observer(latitude=float(loc_xy.loc[loc, "lat"]), longitude=float(loc_xy.loc[loc, "lon"])), date=day, tzinfo=TZ)
        _sun[k] = (t["sunrise"].replace(tzinfo=None), t["sunset"].replace(tzinfo=None))
    return _sun[k]
m["loc_of"] = m.site.map(loc_of)
m["night"] = [bool(t < sun_times(l, t.date())[0] or t > sun_times(l, t.date())[1]) for l, t in zip(m.loc_of, m.ts)]

# ---------------------------------------------------------------- clock check with sentinel species (camera-trap-qc section 1)
DIURNAL, NOCT = {"gray_squirrel", "turkey"}, {"raccoon", "opossum", "striped_skunk"}
clock = {}
for y, g in m.groupby("year"):
    dn, nn = g[g.sp.isin(DIURNAL)], g[g.sp.isin(NOCT)]
    clock[int(y)] = {"diurnal_n": int(len(dn)), "diurnal_night": round(float(dn.night.mean()), 3) if len(dn) else None,
                     "noct_n": int(len(nn)), "noct_day": round(float((~nn.night).mean()), 3) if len(nn) else None}
qc.append("Clock check by year (share of diurnal sentinels at night / share of nocturnal sentinels in daylight): " +
          "; ".join(f"{y}: {v['diurnal_night']} (n={v['diurnal_n']}) / {v['noct_day']} (n={v['noct_n']})" for y, v in sorted(clock.items())))
gq = m[m.sp.isin(DIURNAL)].groupby(["Deployment", "S"]).night.agg(["size", "mean"])
queue = gq[(gq["size"] >= 5) & (gq["mean"] > 0.5)]
qc.append(f"Deployments with >= 5 diurnal-sentinel detections and > 50% of them at night (a screening queue to check against images, NOT a verdict, nothing was shifted): {len(queue)} -> {[a for a, b in queue.index][:12]}")

# ---------------------------------------------------------------- hourly activity (half-hour bins) and night share
m["bin"] = (m.ts.dt.hour * 2 + (m.ts.dt.minute >= 30).astype(int)).astype(int)
hourly, nightshare = {}, {}
for loc in ["Schenck", "Umstead"]:
    hourly[loc], nightshare[loc] = {}, {}
    mm = m[m.loc_of == loc]
    for key in sp_keys + ["human"]:
        sel = mm[mm.is_human] if key == "human" else mm[mm.sp == key]
        hourly[loc][key] = {str(int(y)): np.bincount(g.bin.values, minlength=HOUR_BINS).tolist() for y, g in sel.groupby("year")}
        nightshare[loc][key] = {str(int(y)): [int(g.night.sum()), int(len(g))] for y, g in sel.groupby("year")}

# ---------------------------------------------------------------- models: detection rate (negative binomial) and naive occupancy (logistic)
import statsmodels.api as sm
from statsmodels.discrete.discrete_model import NegativeBinomial
from statsmodels.stats.proportion import proportion_confint
import warnings; warnings.filterwarnings("ignore")

def prep(df, key, unit):
    if unit == "site":
        g = df.groupby("site").agg(y=(key, "sum"), eff=("camdays", "sum"), h=("human", "sum"), loc=("loc", "first")).reset_index()
    else:
        g = df.rename(columns={key: "y", "camdays": "eff", "human": "h"})[["site", "year", "y", "eff", "h", "loc"]].reset_index(drop=True)
    g = g[g.eff > 0].reset_index(drop=True)
    groups = pd.factorize(g.site)[0] if unit == "site_year" else None
    return g, groups

def fit_nb(df, key, unit, tab):
    """NB2 count model: detections ~ ln(1 + people per 100 camera-days), offset ln(camera-days)."""
    g, groups = prep(df, key, unit)
    info = dict(n_units=int(len(g)), n_detected=int((g.y > 0).sum()), total=int(g.y.sum()))
    if info["total"] < MIN_DETECTIONS_FOR_MODEL or info["n_detected"] < MIN_SITES_DETECTED_FOR_MODEL:
        info["status"] = "too_few"; return info
    X = pd.DataFrame({"const": 1.0, "x": np.log1p(g.h / g.eff * 100)})
    if tab == "Combined": X["umstead"] = (g["loc"] == "Umstead").astype(float)
    try:
        kw = dict(cov_type="cluster", cov_kwds={"groups": groups}) if groups is not None else {}
        res = NegativeBinomial(g.y.values, X.values, offset=np.log(g.eff.values)).fit(disp=0, maxiter=200, **kw)
        k = X.shape[1]; b, se = res.params[:k], res.bse[:k]
        if not (np.all(np.isfinite(b)) and np.all(np.isfinite(se))): info["status"] = "no_converge"; return info
        info.update(status="ok", b0=float(b[0]), b_h=float(b[1]), se_h=float(se[1]), p_h=float(res.pvalues[1]),
                    alpha=float(res.params[k]), b_umstead=float(b[2]) if tab == "Combined" else 0.0)
    except Exception as e:
        info["status"] = "error"; info["msg"] = str(e)[:120]
    return info

def fit_logit(df, key, unit, tab):
    """Naive occupancy model: P(detected) ~ ln(1 + people per 100 camera-days) + ln(camera-days)."""
    g, groups = prep(df, key, unit)
    pos = (g.y > 0)
    info = dict(n_units=int(len(g)), n_detected=int(pos.sum()), total=int(g.y.sum()))
    if pos.sum() < MIN_SITES_DETECTED_FOR_MODEL or (~pos).sum() < MIN_SITES_DETECTED_FOR_MODEL:
        info["status"] = "too_few"; return info
    X = pd.DataFrame({"const": 1.0, "x": np.log1p(g.h / g.eff * 100), "le": np.log(g.eff)})
    if tab == "Combined": X["umstead"] = (g["loc"] == "Umstead").astype(float)
    try:
        kw = dict(cov_type="cluster", cov_kwds={"groups": groups}) if groups is not None else {}
        res = sm.Logit(pos.astype(float).values, X.values).fit(disp=0, maxiter=200, **kw)
        b, se = res.params, res.bse
        if not (np.all(np.isfinite(b)) and np.all(np.isfinite(se))): info["status"] = "no_converge"; return info
        info.update(status="ok", b0=float(b[0]), b_h=float(b[1]), b_e=float(b[2]), se_h=float(se[1]), p_h=float(res.pvalues[1]),
                    b_umstead=float(b[3]) if tab == "Combined" else 0.0)
    except Exception as e:
        info["status"] = "error"; info["msg"] = str(e)[:120]
    return info

# ---------------------------------------------------------------- change through time: per-year rate and naive occupancy
rng = np.random.default_rng(20261124); B = 500
def per_year(df, key):
    o = {k: [] for k in ["years", "n", "days", "det", "k", "rate", "rate_lo", "rate_hi", "occ", "occ_lo", "occ_hi"]}
    for y, g in df.groupby("year"):
        N = len(g); days = float(g.camdays.sum()); det = int(g[key].sum()); k = int((g[key] > 0).sum())
        idx = rng.integers(0, N, size=(B, N))
        bs = g[key].values[idx].sum(1) / g.camdays.values[idx].sum(1) * 100
        lo, hi = np.percentile(bs, [2.5, 97.5]); olo, ohi = proportion_confint(k, N, method="wilson")
        for kk, v in zip(o, [int(y), N, int(days), det, k, det / days * 100, lo, hi, k / N, olo, ohi]):
            o[kk].append(round(v, 4) if isinstance(v, float) else v)
    return o

def slope(df, key, tab, kind):
    """Change per year (exploratory): NB rate ratio or logistic odds ratio, standard errors clustered by site."""
    g = df[["site", "year", "camdays", key, "loc"]].rename(columns={key: "y"}).reset_index(drop=True)
    if g.year.nunique() < 4 or g.y.sum() < MIN_DETECTIONS_FOR_MODEL or (g.y > 0).sum() < MIN_SITES_DETECTED_FOR_MODEL: return None
    groups = pd.factorize(g.site)[0]; X = pd.DataFrame({"const": 1.0, "yr": g.year - g.year.mean()})
    if kind == "occ":
        pos = (g.y > 0)
        if (~pos).sum() < MIN_SITES_DETECTED_FOR_MODEL: return None
        X["le"] = np.log(g.camdays)
    if tab == "Combined": X["umstead"] = (g["loc"] == "Umstead").astype(float)
    try:
        kw = dict(cov_type="cluster", cov_kwds={"groups": groups})
        if kind == "rate":
            res = NegativeBinomial(g.y.values, X.values, offset=np.log(g.camdays.values)).fit(disp=0, maxiter=200, **kw)
        else:
            res = sm.Logit((g.y > 0).astype(float).values, X.values).fit(disp=0, maxiter=200, **kw)
        b, se, p = float(res.params[1]), float(res.bse[1]), float(res.pvalues[1])
        if not np.isfinite(b) or not np.isfinite(se): return None
        return dict(per_year=round(math.exp(b), 4), lo=round(math.exp(b - 1.96 * se), 4), hi=round(math.exp(b + 1.96 * se), 4), p=round(p, 4))
    except Exception:
        return None

models, trends = {}, {}
for tab in ["Schenck", "Umstead", "Combined"]:
    df = site_years if tab == "Combined" else site_years[site_years["loc"] == tab]
    models[tab], trends[tab] = {}, {}
    for key in sp_keys:
        models[tab][key] = {u: {"rate": fit_nb(df, key, u, tab), "occ": fit_logit(df, key, u, tab)} for u in ("site", "site_year")}
        t = per_year(df, key); t["slope_rate"] = slope(df, key, tab, "rate"); t["slope_occ"] = slope(df, key, tab, "occ")
        trends[tab][key] = t

# ---------------------------------------------------------------- assemble output
site_list = []
for _, r in sites.iterrows():
    sy = site_years[site_years.site == r.site]
    if sy.empty: continue
    years = {str(int(q.year)): {"d": int(q.camdays), "h": int(q.human), **{k: int(q[k]) for k in sp_keys if q[k] > 0}} for _, q in sy.iterrows()}
    site_list.append({"id": r.site, "loc": r["loc"], "lat": round(float(r.dlat), 5), "lon": round(float(r.dlon), 5), "y": years})

totals = {}
for loc in ["Schenck", "Umstead"]:
    t = site_years[site_years["loc"] == loc]
    totals[loc] = {"sites": int(t.site.nunique()), "site_years": int(len(t)), "camera_days": int(t.camdays.sum()),
                   "years": sorted(int(v) for v in t.year.unique()), "human": int(t.human.sum()),
                   **{k: int(t[k].sum()) for k in sp_keys}}

payload = {"meta": {"site_radius_m": SITE_RADIUS_M, "hour_bins": HOUR_BINS, "species_order": sp_keys,
                    "min_detections_for_model": MIN_DETECTIONS_FOR_MODEL, "min_units_detected_for_model": MIN_SITES_DETECTED_FOR_MODEL,
                    "coord_decimals": COORD_DECIMALS, "clock": clock,
                    "qc": {"seq_rows": N_SEQ_TOTAL, "unmatched_rows": N_UNMATCHED_ROWS, "unmatched_names": N_UNMATCHED_NAMES,
                           "outside_window": N_OUTSIDE, "used_rows": int(len(m)), "failed_deployments": int(fail.sum()),
                           "failed_camera_days": FAIL_DAYS},
                    "human_definition": "Human non-staff + Human (camera-trapper staff, vehicles and domestic animals excluded)"},
           "sites": site_list, "hourly": hourly, "night": nightshare, "models": models, "trends": trends, "totals": totals}

import os
os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, "dashboard-data.js"), "w") as f:
    f.write("window.DASH_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n")
qc.append("Totals: " + json.dumps(totals))
status = {tab: {k: (v["site"]["rate"]["status"], v["site"]["occ"]["status"], v["site_year"]["rate"]["status"], v["site_year"]["occ"]["status"]) for k, v in models[tab].items()} for tab in models}
qc.append("Model status (site rate, site occ, site-year rate, site-year occ): " + json.dumps(status))
with open(os.path.join(OUT_DIR, "qc_report.txt"), "w") as f:
    f.write("\n".join(qc) + "\n")
print("\n".join(qc))
