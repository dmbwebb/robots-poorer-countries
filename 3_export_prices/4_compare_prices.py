"""Average the saved prices and compare each country's price with India's. Makes no new calls.

  python3 3_export_prices/4_compare_prices.py

India's 2026 price for each good is 100. I average each good's price over the five rounds, average over the goods in a group
with equal weights, and divide the group average for the US or China by the one for India in the same scenario.

Writes to results/:
  quotes.csv                 every price used, with Claude's reason
  prices_by_good.csv         each good's average price
  price_ratios.csv           the ratios in the chart and essay
  with_shrimp_and_meat.csv   the labour-intensive ratios with the two foods I removed
  sensitivity.csv            the ratios from one round at a time and leaving out one good at a time
  first_goods_ratios.csv     the ratios for the goods in an earlier version
"""
from importlib import import_module
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "shared"), str(HERE)]
from ask import read_jsonl, write_csv

q = import_module("3_ask_claude")
OUT = HERE / "results"
LABOUR, CAPITAL, SERVICES = "Labour-intensive", "Capital-intensive", "Services"
SCENARIOS = ("today", "frozen", "central", "rapid", "check")
RIVALS = ("US", "China")


def first_valid(sample):
    """Check each saved prompt against the prompt builder and return the first valid answer to each question."""
    answers, bad = {}, 0
    order = {"central": 0, "rapid": 1, "check": 1}
    for r in sorted(read_jsonl(HERE / "data" / q.SAMPLES[sample]["replies"]), key=lambda r: (order[r["case"]], r["attempt"])):
        key = r["order"], r["round"], r["case"]
        central = answers.get((r["order"], r["round"], "central"))
        assert key not in answers, f"{key} was asked again after a valid reply"
        assert r["prompt"] == q.build_prompt(sample, *key, r["attempt"], central), key
        assert r["model"] == q.MODEL and r["system"] == q.SYSTEM and r["effort"] == "medium"
        try:
            answers[key] = q.read_answer(sample, r["order"], r["case"], r["reply"], central)
        except ValueError:
            bad += 1
    print(f"{sample} goods: {len(answers)} answers, {bad} replies in the wrong format")
    return answers


def collect(sample, answers, wanted):
    """Prices for each good, round and country. Services have no rapid or check version, because robots don't affect them."""
    prices = {}
    for good in wanted:
        for n in q.ROUNDS:
            central = answers[good, n, "central"]
            rapid, check = (answers.get((good, n, case), central) for case in ("rapid", "check"))
            for c in q.SAMPLES[sample]["countries"]:
                row = dict(zip(SCENARIOS, (*central[c][:3], rapid[c][2], check[c][2])))
                assert None not in row.values(), (good, n, c)
                prices[good, n, c] = row | dict(reason_central=central[c][3], reason_rapid=rapid[c][3] if rapid is not central else "")
    return prices


class Comparison:
    def __init__(self, prices, goods):
        self.prices, self.goods = prices, goods  # goods: {id: (group, product)}

    def level(self, group, country, scenario, rounds=q.ROUNDS, omit=()):
        return mean(mean(self.prices[g, n, country][scenario] for n in rounds)
                    for g, (its_group, _) in self.goods.items() if its_group == group and g not in omit)

    def ratios(self, rival, group, **kw):
        """The rival's price over India's in each scenario, then with rapid progress abroad while India stays frozen."""
        row = {s: self.level(group, rival, s, **kw) / self.level(group, "India", s, **kw) for s in SCENARIOS}
        row["rapid_abroad_only"] = self.level(group, rival, "rapid", **kw) / self.level(group, "India", "frozen", **kw)
        return row


def with_falls(row):
    """Add how far each 2036 ratio falls below the one with robots frozen, in percent."""
    return row | {f"{s}_fall_pct": 100 * (1 - row[s] / row["frozen"]) for s in ("central", "check", "rapid")}


def tidy(row):
    return {k: round(v, 4) if isinstance(v, float) else v for k, v in row.items()}


def variants(group):
    """For sensitivity.csv: all rounds and goods together, then one round at a time, then leaving out one good at a time."""
    yield "all", dict(omit=foods)
    for n in q.ROUNDS:
        yield f"round {n} only", dict(rounds=[n], omit=foods)
    for k, (its_group, product) in goods.items():
        if its_group == group and k not in foods:
            yield f"without {product}", dict(omit=foods | {k})


main, first = first_valid("main"), first_valid("first")
orders, early = q.ORDERS["main"], q.ORDERS["first"]
missing = {k[0] for k, v in main.items() if k[2] == "central" and any(None in p[:3] for p in v.values())}
assert missing == {k for k, v in orders.items() if v["left_out"].startswith("No US supplier")}
foods = {k for k, v in orders.items() if v["left_out"].startswith("Removed after")}
assert foods == {"shrimp", "meat"}

prices = collect("main", main, [k for k in orders if k not in missing])
services = [k for k, v in early.items() if v["group"] == SERVICES]
prices |= {k: v for k, v in collect("first", first, services).items() if k[2] != "Bangladesh"}
goods = {k: (v["group"], v["product"]) for k, v in orders.items() if k not in missing}
goods |= {k: (SERVICES, early[k]["product"]) for k in services}
comparison = Comparison(prices, goods)

write_csv(OUT / "quotes.csv", [dict(product=goods[g][1], group=goods[g][0], round=n, country=k, **row) for (g, n, k), row in prices.items()])
write_csv(OUT / "prices_by_good.csv", [
    dict(product=product, group=group, country=k, **{s: round(mean(prices[g, n, k][s] for n in q.ROUNDS), 2) for s in SCENARIOS})
    for g, (group, product) in goods.items() if g not in foods for k in ("India", *RIVALS)])
ratios = [tidy(dict(rival=r, group=g, **with_falls(comparison.ratios(r, g, omit=foods))))
          for r in RIVALS for g in (LABOUR, CAPITAL, SERVICES)]
write_csv(OUT / "price_ratios.csv", ratios)
write_csv(OUT / "with_shrimp_and_meat.csv", [
    tidy(dict(rival=r, goods=name, **with_falls(comparison.ratios(r, LABOUR, omit=omit))))
    for r in RIVALS for name, omit in (("six goods", foods), ("with shrimp and buffalo meat", ()))])
write_csv(OUT / "sensitivity.csv", [
    tidy(dict(rival=r, group=g, version=name, **with_falls(comparison.ratios(r, g, **kw))))
    for r in RIVALS for g in (LABOUR, CAPITAL) for name, kw in variants(g)])

kept = {k: (v["group"], v["product"]) for k, v in early.items() if not v["left_out"]}
first_comparison = Comparison(collect("first", first, kept), kept)
write_csv(OUT / "first_goods_ratios.csv", [
    tidy(dict(rival=r, group=g, **with_falls(first_comparison.ratios(r, g)))) for r in RIVALS for g in (LABOUR, CAPITAL)])
for row in ratios:
    print(*row.values())
