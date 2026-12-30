"""Work through the smaller calculations in the essay's text and footnotes, and check each one against the essay's figure.

  python3 4_footnotes/footnote_calculations.py

The inputs in data/ are extracts from public sources, downloaded on 30 December 2026. README.md lists the sources.
"""
from math import log
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "shared"))
from ask import read_csv, write_csv

DATA = HERE / "data"
RESULTS = []


def record(topic, quantity, value, essay, tolerance):
    """Keep one result, and stop if it no longer rounds to the figure in the essay."""
    assert abs(value - essay) <= tolerance, f"{quantity}: {value} but the essay says {essay}"
    RESULTS.append(dict(topic=topic, quantity=quantity, calculated=round(value, 4), essay=essay))


world_bank = {(r["code"], r["indicator"]): float(r["value"]) for r in read_csv(DATA / "world_bank.csv")}


# What does an hour of robot work cost?
price, years = 20_000, 3
maintenance = 0.30  # of the purchase price, each year
running = 0.05      # of the purchase price, in total, for electricity and running the AI
total_cost = price * (1 + maintenance * years + running)
hours = years * 365 * 24 * (1 - 0.20)  # 20% downtime
robot_hour = total_cost / hours
record("Robot cost", "Total cost over three years, $", total_cost, 39_000, 0.5)
record("Robot cost", "Working hours", hours, 21_024, 0.5)
record("Robot cost", "Cost per working hour, $", robot_hour, 1.86, 0.005)

# Hourly pay in manufacturing in 2024, in US dollars
bangladesh = 70.045 / world_bank["BGD", "PA.NUS.FCRF"]
vietnam = 41_425.659 / world_bank["VNM", "PA.NUS.FCRF"]
china = 71_467 / (52 * 51.9) / world_bank["CHN", "PA.NUS.FCRF"]  # annual pay divided by 52 weeks of 51.9 hours
record("Wages", "Bangladesh, $ an hour", bangladesh, 0.61, 0.005)
record("Wages", "Vietnam, $ an hour", vietnam, 1.71, 0.005)
record("Wages", "China, private urban manufacturing, $ an hour", china, 3.70, 0.05)
record("Wages", "Robot cost as a multiple of the Chinese wage", robot_hour / china, 0.5, 0.05)
record("Wages", "Robot cost as a multiple of the Bangladeshi wage", robot_hour / bangladesh, 3, 0.1)


# How fast must production grow for robots to fall from $50,000 to $20,000, if costs fall 20% with each doubling?
def growth_needed(total, first_year, years):
    """Annual growth g at which first_year * sum((1 + g)^t for t = 1..years) equals total."""
    low, high = 0.0, 10.0
    for _ in range(200):
        g = (low + high) / 2
        if first_year * sum((1 + g) ** t for t in range(1, years + 1)) < total:
            low = g
        else:
            high = g
    return g


made_by_2025, made_by_2026 = 5_275, 39_020  # cumulative total for four manufacturers, third quarter
doublings = log(20_000 / 50_000) / log(0.8)
factor = 2 ** doublings
output = made_by_2026 - made_by_2025
more_robots = made_by_2026 * (factor - 1)
record("Learning curve", "Doublings of cumulative production", doublings, 4.11, 0.005)
record("Learning curve", "Cumulative production must rise by a factor of", factor, 17.2, 0.1)
record("Learning curve", "Robots made in the latest year", output, 33_745, 0.5)
record("Learning curve", "More robots needed", more_robots, 633_000, 1_000)
record("Learning curve", "Annual growth needed over ten years, %", 100 * growth_needed(more_robots, output, 10), 11.2, 0.05)
record("Learning curve", "Annual growth needed over five years, %", 100 * growth_needed(more_robots, output, 5), 48, 0.5)


# How many robots would do 5% of the work in low- and middle-income countries outside China?
def workers(code):
    return world_bank[code, "SL.TLF.TOTL.IN"] * (1 - world_bank[code, "SL.UEM.TOTL.ZS"] / 100)


employed = workers("LMY") - workers("CHN")
record("Robots needed", "Workers outside China, billions", employed / 1e9, 2.1, 0.05)
record("Robots needed", "Robots for 5% of the work, at five workers each, millions", employed * 0.05 / 5 / 1e6, 21, 0.5)

# What share of the world's industrial robots do these countries have?
stock = {}
for r in read_csv(DATA / "industrial_robots_2025.csv"):
    stock[r["group"]] = stock.get(r["group"], 0) + int(r["robots"])
listed, unknown, world = stock["middle_income"], stock["other_or_unknown"], stock["total"]
record("Industrial robots", "World stock, millions", world / 1e6, 5.1, 0.05)
record("Industrial robots", "Nine listed middle-income countries", listed, 287_142, 0.5)
record("Industrial robots", "Nine listed countries, % of the world", 100 * listed / world, 5.7, 0.05)
record("Industrial robots", "Other and unknown", unknown, 268_778, 0.5)
record("Industrial robots", "Upper bound, % of the world", 100 * (listed + unknown) / world, 11, 0.5)
record("Industrial robots", "% of other and unknown needed to reach 10%", 100 * (0.10 * world - listed) / unknown, 82, 0.5)

# What kinds of work do people do?
employment = read_csv(DATA / "ilo_employment.csv")
jobs = {(r["place"], r["category"]): float(r["employment_thousands"]) for r in employment if r["breakdown"] == "occupation"}
sectors = {r["category"]: float(r["employment_thousands"]) for r in employment if r["breakdown"] == "sector"}
WHITE_COLLAR = ("1. Managers", "2. Professionals", "3. Technicians and associate professionals", "4. Clerical support workers")
POORER = ("Low income", "Lower-middle income", "Upper-middle income")


def white_collar(places, without=()):
    def add_up(category):
        return sum(jobs[p, category] for p in places) - sum(jobs[p, category] for p in without)
    return 100 * sum(map(add_up, WHITE_COLLAR)) / add_up("Total")


record("Jobs", "White-collar, low- and middle-income countries, %", white_collar(POORER), 17, 0.5)
record("Jobs", "White-collar, the same without China, %", white_collar(POORER, ["China"]), 17, 0.5)
record("Jobs", "White-collar, United States, %", white_collar(["United States of America"]), 61, 0.5)
record("Jobs", "Agriculture, low-income countries, %", 100 * sectors["Agriculture"] / sectors["Total"], 58, 0.5)

write_csv(HERE / "results" / "footnotes.csv", RESULTS)
for r in RESULTS:
    print(f"{r['topic']:<18}{r['quantity']:<60}{r['calculated']:>16,}   essay: {r['essay']:,}")
