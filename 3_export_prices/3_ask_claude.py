"""Ask Claude what a US buyer would pay for the same order from a supplier in each country.

Every question covers one order, in its own session, and is asked five times with the countries in a different order. There
are three versions:
  central  The 2026 price, the 2036 price with robots frozen at their 2026 level, and Claude's own forecast for 2036.
  rapid    Given the first two prices from the matching central reply, the 2036 price if robots improve very fast.
  check    The same as rapid, but asking for the central forecast again. This shows how much the wording matters.

data/goods.csv lists the orders the essay uses. data/first_goods.csv lists the ones from an earlier version, chosen without
fixed rules, which also had a supplier in Bangladesh. The two remote services in the chart come from that list.

This is a tidied version of the script I ran on 29 December 2026. 4_compare_prices.py checks that it still builds the exact
text of every prompt in the saved replies.

  python3 3_export_prices/3_ask_claude.py                  show the prompts for one good, without asking anything
  python3 3_export_prices/3_ask_claude.py --run OUT.jsonl  ask everything again (270 questions) and save to a new file
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import sys
import threading

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from ask import append_jsonl, ask_claude, parse_json, read_csv, read_jsonl

MODEL = "claude-opus-5-6"
SYSTEM = "You are estimating prices for a research exercise. Use your own judgement. Respond directly in the requested format."
ROUNDS = range(1, 6)
SAMPLES = {"main": dict(goods="goods.csv", replies="replies.jsonl", countries=["India", "US", "China"], number="three"),
           "first": dict(goods="first_goods.csv", replies="replies_first_goods.jsonl",
                         countries=["India", "Bangladesh", "US", "China"], number="four")}
ORDERS = {s: {r["id"]: r for r in read_csv(HERE / "data" / v["goods"])} for s, v in SAMPLES.items()}

RAPID = ("By December 2036, robots in advanced factories can do the full range of tasks requiring the highest dexterity. "
         "Robots can also work in any home in the world, faster and more reliably than most people, without guidance. "
         "Self-driving vehicles can go anywhere a competent human driver can, including off-road. "
         "A general-purpose robot with these abilities costs about $10,000 in 2026 prices.")
NO_SUPPLIER = {
    "first": "If a commercially plausible supplier cannot serve this buyer in a given case, use null for that quote. Do not invent a local industry.",
    "main": "If a country has no commercially plausible supplier of this product in a given case, use null for that quote. Do not invent a local industry. "
            "Ignore import bans and missing product approvals. Assume every supplier may sell to this buyer and pays the normal tariff."}


def country_order(sample, good, round_):
    countries = list(SAMPLES[sample]["countries"])
    random.Random(good + str(round_)).shuffle(countries)
    return countries


def central_prompt(sample, good, round_):
    item, countries = ORDERS[sample][good], country_order(sample, good, round_)
    service = item["group"] == "Services"
    place = ("The service must be performed in the supplier country and delivered remotely. Include coordination and compliance." if service else
             "Use a factory in each supplier country for the main manufacturing process, allowing imported inputs. Include packing, freight, insurance, duties and delivery to the buyer.")
    return "\n".join([
        f"One wholesale buyer in Chicago wants {item['order']}. {place}",
        f"Compare competitive suppliers in {', '.join(countries)}. Same quality, specification, delivery terms and volume. Consider a normal commercial order, not a demonstration, a subsidy or a pioneering best case.",
        "What total price would the buyer realistically pay a competitive supplier based in each country? Include inputs, wages, capital, finance, setup, supervision, maintenance, energy, compliance and normal margins without double counting. Use constant December 2026 US dollars. Express every quote as an index relative to the Indian supplier in December 2026 = 100. Do not reset the base in 2036.",
        "Estimate three quotes per country: (1) December 2026 using actual commercially typical technology. (2) December 2036 if physical robot capabilities, real costs and adoption stay at their 2026 levels. Existing robots remain in use. (3) December 2036 with your central forecast of actual progress in robot capabilities, costs and adoption by competitive suppliers of this product in this country. Allow partial adoption, realistic use and continued conventional production when appropriate. Do not assume universal uptake.",
        "Robotics covers programmable machines doing physical work, including specialised industrial robots, autonomous mobile equipment and humanoids. Ordinary machinery and software alone do not count. Only vary physical robotics at the supplier's production site. Keep standalone AI and LLM use fixed at 2026 levels throughout. Exclude spillovers from automation in other countries, input markets and transport.",
        "Allow non-robot factors such as wages and conventional productivity to evolve to 2036, but keep them identical in both 2036 quotes. Hold tariff rules at your estimate of December 2026 policy. Apply the same rules to the appropriate value. Do not change input prices, real exchange rates or demand across 2036 scenarios.",
        "These are remote services with no physical production step. The two 2036 quotes must coincide." if service else NO_SUPPLIER[sample],
        f"Return only JSON, a list of {SAMPLES[sample]['number']} rows in this order: {json.dumps(countries)}. Each row is [country, index_2026, index_2036_frozen, index_2036_forecast, short concrete reason]. Use numbers, not ranges, for available quotes. No Markdown."])


def follow_up_prompt(sample, good, round_, case, central):
    """The rapid and check versions. `central` is the matching central answer, whose first two prices are given."""
    lines, number = central_prompt(sample, good, round_).splitlines(), SAMPLES[sample]["number"]
    given = [[c, *central[c][:2]] for c in country_order(sample, good, round_)]
    assumption = ("assuming the following happens. " + RAPID if case == "rapid" else
                  "using your central forecast of actual progress in robot capabilities and costs by then.")
    column = "index_2036_rapid" if case == "rapid" else "index_2036_central"
    return "\n".join([
        *lines[:3],
        "The first two quotes are given for each country. (1) December 2026 using actual commercially typical technology. (2) December 2036 if physical robot capabilities, real costs and adoption stay at their 2026 levels. Existing robots remain in use.",
        "Fixed quotes [country, index_2026, index_2036_frozen]: " + json.dumps(given),
        "Estimate a third quote per country for December 2036 " + assumption,
        "Estimate actual adoption by competitive suppliers of this product in each country under these conditions. Allow partial adoption, realistic use and continued conventional production when appropriate. Do not assume universal uptake.",
        *lines[4:6],
        f"All {number} suppliers can already serve this buyer. If new robots are uneconomic, the frozen option remains available.",
        f"Return only JSON, a list of {number} rows in the given country order. Each row is [country, index_2026, index_2036_frozen, {column}, short concrete reason]. Copy both given prices exactly. Use numbers, not ranges. No Markdown."])


def build_prompt(sample, good, round_, case, attempt=0, central=None):
    text = central_prompt(sample, good, round_) if case == "central" else follow_up_prompt(sample, good, round_, case, central)
    if attempt:
        text += f"\nCheck all {SAMPLES[sample]['number']} rows, the base, units, and exact JSON syntax before replying."
    return text


def read_answer(sample, good, case, reply, central=None):
    """Return {country: [2026, 2036 frozen, 2036 forecast, reason]}, or raise ValueError if the reply breaks the format."""
    rows, countries = parse_json(reply), SAMPLES[sample]["countries"]
    if not isinstance(rows, list) or len(rows) != len(countries):
        raise ValueError("wrong number of rows")
    prices = {}
    for r in rows:
        if not isinstance(r, list) or len(r) != 5 or r[0] not in countries or not isinstance(r[4], str):
            raise ValueError("wrong format")
        if any(x is not None and (type(x) not in (int, float) or not 0 < x < float("inf")) for x in r[1:4]):
            raise ValueError("invalid price")
        prices[r[0]] = r[1:]
    if len(prices) != len(countries) or prices["India"][0] != 100:
        raise ValueError("a country is missing or India's 2026 price is not 100")
    if ORDERS[sample][good]["group"] == "Services" and any(p[1] != p[2] for p in prices.values()):
        raise ValueError("robots should not change the price of a remote service")
    if case != "central" and any(prices[c][:2] != central[c][:2] or prices[c][2] is None for c in countries):
        raise ValueError("a given price was changed, or the new one is missing")
    return prices


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, metavar="OUT.jsonl")
    ap.add_argument("--sample", choices=SAMPLES, default="main")
    ap.add_argument("--goods", nargs="+", help="IDs from the goods file, e.g. tee boots")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    goods = a.goods or list(ORDERS[a.sample])
    if not a.run:
        example = {c: [f"[2026 price, {c}]", f"[2036 frozen price, {c}]"] for c in SAMPLES[a.sample]["countries"]}
        for case in ("central", "rapid", "check"):
            print(f"===== {case}\n{build_prompt(a.sample, goods[0] if a.goods else 'tee', 1, case, central=example)}\n")
        return
    if a.run.resolve().parent == (HERE / "data").resolve():
        ap.error("save to a new file outside data/, so that the published replies stay as they are")
    lock = threading.Lock()
    done = {(r["order"], r["case"], r["round"], r["attempt"]): r for r in read_jsonl(a.run) if r["sample"] == a.sample}

    def ask(good, round_, case, central=None):
        for attempt in range(4):
            record = done.get((good, case, round_, attempt))
            if record is None:
                text = build_prompt(a.sample, good, round_, case, attempt, central)
                record = dict(sample=a.sample, order=good, case=case, round=round_, attempt=attempt, **ask_claude(text, SYSTEM, MODEL))
                with lock:
                    append_jsonl(a.run, record)
            try:
                return read_answer(a.sample, good, case, record["reply"], central)
            except ValueError:
                continue
        raise RuntimeError(f"no valid reply for {good}, round {round_}, {case}")

    def one(job):
        good, round_ = job
        central = ask(good, round_, "central")
        if ORDERS[a.sample][good]["group"] != "Services" and not any(None in p[:3] for p in central.values()):
            for case in ("rapid", "check"):
                ask(good, round_, case, central)
        print("finished", good, round_, flush=True)

    with ThreadPoolExecutor(a.workers) as pool:
        list(pool.map(one, [(g, r) for r in ROUNDS for g in goods]))


if __name__ == "__main__":
    main()
