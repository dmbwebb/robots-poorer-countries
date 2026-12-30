"""Choose labour-intensive and capital-intensive goods from India's largest exports. Uses no prices.

  python3 3_export_prices/1_download_sources.py    (first, to get the trade and factory data)
  python3 3_export_prices/2_choose_goods.py

I fixed these rules on 29 December 2026 before asking for any of the prices:
1. Rank four-digit product headings by India's exports to the world in 2025.
2. Leave out petroleum, cut diamonds and ceramic tiles, for the reasons in data/industry_links.csv, and unprocessed farm
   and mine output.
3. Match each heading to the Indian industry that makes its largest six-digit product, following the UN's CPC 2.1 tables.
4. An industry is labour-intensive if it has less fixed capital per person than the median industry and pays out a larger
   share of its value added to workers. It is capital-intensive if the reverse is true on both. Skip headings where the two
   measures disagree.
5. Take the largest headings in each group, at most one per industry, until each has eight.
6. If Claude can't name a plausible supplier in some country, move to the next heading in the group. This applied to two
   headings after the first round of prices.

I made one change after seeing the prices. I removed shrimp and buffalo meat, because the animals account for most of the
cost, and did not replace them. That leaves six labour-intensive goods. 4_compare_prices.py also gives the results with both
included. The last column of data/goods.csv records everything left out at steps 6 and later.

Writes results/selection.csv and results/industries.csv.
"""
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from ask import read_csv, write_csv

LABOUR, CAPITAL, MIXED = "Labour-intensive", "Capital-intensive", "Measures disagree"


def load(name):
    path = HERE / "data" / "raw" / name
    if not path.exists():
        sys.exit("Run 1_download_sources.py first.")
    return json.loads(path.read_text(encoding="utf-8"))["rows"]


def classify_industries():
    table = {}
    for r in load("factory_survey_2024_25.json"):
        table.setdefault(r["nic"], dict(nic=r["nic"], industry=r["name"]))[r["field"]] = r["value"]
    table = {k: v for k, v in table.items() if 10 <= int(k[:2]) <= 32}  # manufacturing only
    for v in table.values():
        v["capital_per_person_rs"] = v.pop("fixed_capital") * 1e5 / v["persons"]
        v["pay_share"] = v.pop("pay") / v.pop("gva")
        del v["persons"]
    typical = {f: median(v[f] for v in table.values()) for f in ("capital_per_person_rs", "pay_share")}
    for v in table.values():
        low_capital = v["capital_per_person_rs"] < typical["capital_per_person_rs"]
        high_capital = v["capital_per_person_rs"] > typical["capital_per_person_rs"]
        low_pay, high_pay = v["pay_share"] < typical["pay_share"], v["pay_share"] > typical["pay_share"]
        v["group"] = LABOUR if low_capital and high_pay else CAPITAL if high_capital and low_pay else MIXED
    return table, typical


def choose(table, wanted=8):
    total = sum(r["usd"] for r in load("india_exports_2_digit.json"))
    exports, lines, us = ({r["code"]: r["usd"] for r in load(f)} for f in
                          ("india_exports_4_digit.json", "india_exports_6_digit.json", "us_imports_from_india_4_digit.json"))
    links = read_csv(HERE / "data" / "industry_links.csv")
    left_out = {r["heading"]: r["left_out"] for r in read_csv(HERE / "data" / "goods.csv")}
    ranked = sorted(exports, key=exports.get, reverse=True)
    assert [x["heading"] for x in links] == ranked[:len(links)], "the export ranking has changed since 29 December 2026"
    rows, used, taken = [], set(), {LABOUR: 0, CAPITAL: 0}
    for rank, x in enumerate(links, 1):
        assert x["line"] == max((c for c in lines if c[:4] == x["heading"]), key=lines.get)
        industry = table.get(x["nic"])
        group = industry["group"] if industry else ""
        reason = left_out.get(x["heading"], "")
        if x["note"].startswith("Excluded"):
            status = x["note"]
        elif not industry:
            status = "Not factory-made: " + x["note"].lower()
        elif group == MIXED:
            status = MIXED
        elif x["nic"] in used:
            status = "Same industry as a larger export"
        elif reason.startswith("No US supplier"):
            status = reason
            used.add(x["nic"])
        elif taken[group] == wanted:
            status = "Next in line, not needed"
            used.add(x["nic"])
        else:
            status = reason or "Selected"
            used.add(x["nic"])
            taken[group] += 1
        rows.append(dict(rank=rank, heading=x["heading"], largest_line=x["line"], label=x["label"],
                         exports_usd_bn=round(exports[x["heading"]] / 1e9, 1), share_of_exports_pct=round(100 * exports[x["heading"]] / total, 2),
                         us_imports_usd_bn=round(us.get(x["heading"], 0) / 1e9, 1), nic=x["nic"], industry=industry["industry"] if industry else "",
                         capital_per_person_rs=round(industry["capital_per_person_rs"]) if industry else "",
                         pay_share_pct=round(100 * industry["pay_share"], 1) if industry else "", group=group, status=status))
    assert taken == {LABOUR: wanted, CAPITAL: wanted}
    return rows


if __name__ == "__main__":
    table, typical = classify_industries()
    rows = choose(table)
    write_csv(HERE / "results" / "selection.csv", rows)
    write_csv(HERE / "results" / "industries.csv", [
        dict(v, capital_per_person_rs=round(v["capital_per_person_rs"]), pay_share=round(v["pay_share"], 4))
        for v in sorted(table.values(), key=lambda v: v["capital_per_person_rs"])])
    selected = {r["heading"] for r in rows if r["status"] == "Selected"}
    assert selected == {r["heading"] for r in read_csv(HERE / "data" / "goods.csv") if not r["left_out"]}
    print(f"{len(table)} industries. Median capital per person Rs {typical['capital_per_person_rs']:,.0f}, median pay share {typical['pay_share']:.1%}. "
          f"The measures disagree for {sum(v['group'] == MIXED for v in table.values())}.")
    for group in (LABOUR, CAPITAL):
        chosen = [r for r in rows if r["group"] == group and r["status"] == "Selected"]
        print(group, f"({sum(r['share_of_exports_pct'] for r in chosen):.1f}% of exports):", ", ".join(r["label"] for r in chosen))
