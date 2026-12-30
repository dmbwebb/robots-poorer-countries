"""Choose 200 jobs to represent all hours worked in India, from the 2025 Periodic Labour Force Survey (PLFS).

A job is a combination of occupation, industry, type of employment and rural or urban area. The 40 largest groups at the
most detailed industry level come first, then the 110 largest broader groups among the rest, then 50 of the remaining
groups drawn at random with probability proportional to hours. The 50 are weighted up to stand for everything left over.

You don't need this script to rebuild the results, because data/jobs.csv holds its output. To run it, download the 2025
file (43 MB) from a public conversion of the PLFS, pinned to the version I used, and install pandas, numpy and pyarrow:

  curl -L -o plfs_2025.parquet https://github.com/Vonter/india-plf-survey/raw/1c5cdf139bb82305bf510b91c77c57d0c446436d/data/2025.parquet
  python3 2_india_index/1_sample_jobs.py plfs_2025.parquet

The government's own release is at https://microdata.gov.in/NADA/index.php/catalog/284.
"""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SHA256 = "c8fd61f5d80abe97554de31342500165aab8b7be5405f8c2d7559336a33c3e8f"
SEED = 20261221
BROAD = ["occupation", "employment", "area", "industry"]
DETAILED = BROAD + ["activity"]
LABELS = {r["job"]: r for r in csv.DictReader((HERE / "data" / "job_labels.csv").open(encoding="utf-8"))}


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        sys.exit("This is not the version of the survey file I used, so the sample could differ.")
    names = {"Age": "age", "Person Final Weight": "weight", "Sector": "area", "CWS Status": "status", "CWS Occupation": "occupation",
             "CWS Industry": "industry", "CWS Total Weekly Hours": "hours", "Principal Activity Status": "usual_status",
             "Principal Occupation": "usual_occupation", "Principal Industry": "usual_industry"}
    d = pd.read_parquet(path, columns=list(names)).rename(columns=names)
    d = d[d.occupation.notna() & d.occupation.str.strip().ne("") & (d.age >= 15) & (d.hours > 0)].copy()
    kinds = ["own account", "employer", "helper", "regular salaried", "casual"]
    d["employment"] = d.status.map(lambda x: next((k for k in kinds if k in x), "had work in h.h."))
    # The survey records the detailed industry only for a person's usual job. Use it when that matches this week's job.
    same = d.occupation.eq(d.usual_occupation) & d.status.eq(d.usual_status) & d.usual_industry.notna()
    d["activity"] = d.usual_industry.where(same, "Broad only")
    # All weekly hours go to the main job of the week, even for people with several.
    d["share_of_hours_pct"] = 100 * d.weight * d.hours / (d.weight * d.hours).sum()
    g = d.groupby(DETAILED, dropna=False).agg(share_of_hours_pct=("share_of_hours_pct", "sum")).reset_index()
    return g.sort_values(["share_of_hours_pct"] + DETAILED, ascending=[False] + [True] * 5).reset_index(drop=True)


def choose(g):
    g["job"] = ""
    rows = []

    def take(job, sample, group, chance, activity):
        g.loc[group.index, "job"] = job
        rows.append(dict(job=job, sample=sample, **group.iloc[0][BROAD], activity=activity,
                         share_of_hours_pct=group.share_of_hours_pct.sum(), chance_of_selection=chance))

    for i, j in enumerate(g.index[g.activity.ne("Broad only")][:40], 1):
        take(f"D{i:02d}", "40 largest detailed groups", g.loc[[j]], 1.0, g.loc[j, "activity"])
    groups = g[g.job.eq("")].groupby(BROAD)
    largest = groups.share_of_hours_pct.sum().sort_values(ascending=False)[:110]
    for i, key in enumerate(largest.index, 1):
        take(f"B{i:02d}", "110 largest broad groups", groups.get_group(key), 1.0, "Broad only")
    # Shuffle what is left, then take 50 groups at equal steps along the cumulative hours.
    rest = g[g.job.eq("")].copy()
    rng = np.random.default_rng(SEED)
    rest = rest.iloc[rng.permutation(len(rest))]
    step = float(rest.share_of_hours_pct.sum() / 50)
    start = float(rng.random() * step)
    picks = np.searchsorted(rest.share_of_hours_pct.cumsum(), start + np.arange(50) * step, side="right")
    assert len(set(picks)) == 50
    for i, j in enumerate(rest.index[picks], 1):
        take(f"S{i:02d}", "50 random groups", g.loc[[j]], float(g.loc[j, "share_of_hours_pct"] / step), g.loc[j, "activity"])
    jobs = pd.DataFrame(rows)
    # Each random group stands for an equal share of the hours not covered by the first 150.
    jobs["weight_pct"] = jobs.share_of_hours_pct
    jobs.loc[jobs["sample"].eq("50 random groups"), "weight_pct"] = rest.share_of_hours_pct.sum() / 50
    assert abs(jobs.weight_pct.sum() - 100) < 1e-8
    return jobs, g


EMPLOYMENT = {"own account": "self-employed without regular hired workers", "helper": "an unpaid family helper in the household enterprise",
              "casual": "a casual wage labourer", "regular salaried": "in regular paid employment",
              "employer": "self-employed with regular hired workers"}
SHORTER = {
    "Inorganic farming of non-basmati rice": "non-basmati rice cultivation using conventional inputs",
    "Construction of buildings carried out on own-account basis or on a fee or contract basis": "construction of buildings on own account or under contract",
    "Mixed farming": "mixed crop and livestock farming",
    "Production of milk from cows or buffaloes": "cow or buffalo milk production",
    "Housemaid/Servant": "household employment of domestic staff",
    "Retail sale in non-specialized stores with food, beverages or tobacco predominating": "general stores selling mainly food, beverages or tobacco",
    "Retail sale of cereals and pulses, tea, coffee, spices and flour": "specialist sales of cereals, pulses, tea, coffee, spices or flour"}


def brief(name):
    if name.startswith("Agricultural activities on a fee or contract basis"):
        return "contract or fee-based agricultural services"
    return SHORTER.get(name, name.split(" (includes")[0].split(" [including")[0].replace(";", ",").strip(" .")).lower()


def describe(x, jobs, g):
    """The description Claude sees. Ten were written individually for an early trial. The rest follow this template."""
    if LABELS[x.job]["custom_description"]:
        return LABELS[x.job]["custom_description"]
    text = (f"a worker in {x.area} India who is {EMPLOYMENT[x.employment]}. The survey occupation is "
            f"{x.occupation.replace('&', 'and').lower()}. The industry is {brief(x.industry)}")
    if x.activity != "Broad only":
        text += ". The recorded activity is " + brief(x.activity)
    if x.job[0] == "B":
        covered = jobs[jobs.job.str.startswith("D") & (jobs[BROAD] == x[BROAD]).all(axis=1)]
        if len(covered):
            text += ". Where separately identifiable, these activities are covered by other profiles: " + ", ".join(
                map(brief, g[g.job.isin(covered.job)].activity))
            mix = g[g.job.eq(x.job)].assign(pct=lambda m: 100 * m.share_of_hours_pct / m.share_of_hours_pct.sum())
            if mix[mix.activity.eq("Broad only")].pct.sum() >= 35:
                text += ". For much of this group only the broad industry is known. Include such workers"
            else:
                rest = mix[mix.activity.ne("Broad only") & (mix.pct >= 4)].sort_values(["pct", "activity"], ascending=False)
                if len(rest):
                    text += ". Include the remaining mix, such as " + ", ".join(map(brief, rest.activity[:3]))
    if x.job in ("S03", "S36"):
        text += ". Where the survey categories are hard to reconcile, give priority to the reported occupation"
    return text


def sector(industry):
    for name, starts in {
            "Agriculture": ("Crop and animal", "Fishing", "Forestry"),
            "Construction": ("Construction of buildings", "Civil engineering", "Specialized construction activities"),
            "Industry": ("Manufacture", "Other manufacturing", "Printing and", "Repair and installation of machinery", "Other mining", "Mining ",
                         "Extraction of crude", "Electricity", "Water collection", "Sewerage", "Waste collection", "Remediation activities"),
            "Trade and hospitality": ("Retail trade", "Wholesale", "Food and beverage", "Accommodation"),
            "Transport": ("Land transport", "Water transport", "Air transport", "Warehousing", "Postal and courier"),
            "Education, health and government": ("Education", "Human health", "Social work", "Residential care", "Public administration")}.items():
        if industry.startswith(starts):
            return name
    return "Other services"


if __name__ == "__main__":
    jobs, groups = choose(load(Path(sys.argv[1])))
    jobs["description"] = [describe(x, jobs, groups) for _, x in jobs.iterrows()]
    jobs["label"] = [LABELS[j]["label"] for j in jobs.job]
    jobs["sector"] = jobs.industry.map(sector)
    jobs["activity"] = jobs.activity.replace("Broad only", "")
    jobs = jobs[["job", "sample", "label", "occupation", "employment", "area", "industry", "activity", "sector",
                 "share_of_hours_pct", "chance_of_selection", "weight_pct", "description"]]
    saved = pd.read_csv(HERE / "data" / "jobs.csv", keep_default_na=False)
    text = [c for c in jobs if not pd.api.types.is_numeric_dtype(jobs[c])]
    numbers = [c for c in jobs if c not in text]
    same = jobs[text].equals(saved[text]) and np.allclose(jobs[numbers], saved[numbers].astype(float), rtol=1e-9)
    print("Matches data/jobs.csv" if same else "DIFFERS from data/jobs.csv")
    if not same:
        for c in jobs:
            if c in text and not jobs[c].equals(saved[c]):
                bad = jobs[c].ne(saved[c])
                print(c, bad.sum(), jobs[c][bad].iloc[0], "|", saved[c][bad].iloc[0])
