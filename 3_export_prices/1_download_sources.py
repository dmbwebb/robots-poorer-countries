"""Download India's 2025 exports and its 2024-25 factory survey into data/raw/. Takes a few minutes.

  python3 3_export_prices/1_download_sources.py

Trade data comes from UN Comtrade, whose terms may not allow the raw figures to be republished, so they aren't in this
repository. Both sources can be revised after I downloaded them on 29 December 2026.
"""
import datetime
import json
from pathlib import Path
import time
import urllib.request

RAW = Path(__file__).resolve().parent / "data" / "raw"
TRADE = ("https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode={r}&flowCode={f}&partnerCode={p}"
         "&customsCode=C00&motCode=0&partner2Code=0&period=2025&cmdCode=")
SURVEY = ("https://api.mospi.gov.in/api/asi/getASIData?classification_year=2008&year=2024-25&indicator_code={}"
          "&nic_type=4-digit&Format=JSON&limit=200")
NAMES = "https://comtradeapi.un.org/files/v1/app/reference/HS.json"
INDIA, US, WORLD = 699, 842, 0
TOP = 90  # number of four-digit headings to look at in more detail


def get(url):
    for _ in range(8):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "research-script"})
            with urllib.request.urlopen(request, timeout=45) as reply:
                return json.load(reply)
        except Exception as err:
            last = err
            time.sleep(3)
    raise RuntimeError(f"{url[:200]}: {last}")


def save(name, build):
    path = RAW / name
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(dict(retrieved=str(datetime.date.today()), **build()), ensure_ascii=False), encoding="utf-8")
    print("saved", name, flush=True)
    return json.loads(path.read_text(encoding="utf-8"))


def trade(codes, reporter=INDIA, flow="X", partner=WORLD, batch=180):
    url, rows = TRADE.format(r=reporter, f=flow, p=partner), []
    for i in range(0, len(codes), batch):
        part = get(url + ",".join(codes[i:i + batch]))["data"]
        assert len(part) < 500, "the free service cuts off at 500 rows"
        rows += [dict(code=x["cmdCode"], usd=x["primaryValue"]) for x in part]
        time.sleep(1.1)
    return dict(url=url, rows=rows)


def values(doc):
    return {x["code"]: x["usd"] for x in doc["rows"]}


def survey():
    fields = {3: "fixed_capital", 19: "gva", 31: "persons", 43: "pay"}
    return dict(url=SURVEY, rows=[dict(nic=x["nic_code"], name=x["nic_description"], field=name, value=float(x["value"]))
                                  for number, name in fields.items() for x in get(SURVEY.format(number))["data"]])


if __name__ == "__main__":
    chapters = values(save("india_exports_2_digit.json", lambda: trade(["AG2"])))
    codes = [f"{c}{k:02d}" for c in sorted(chapters) if c != "99" for k in range(1, 100)] + (["9999"] if "99" in chapters else [])
    headings = values(save("india_exports_4_digit.json", lambda: trade(codes, batch=297)))
    assert abs(sum(headings.values()) / sum(chapters.values()) - 1) < 1e-6
    top = sorted(headings, key=headings.get, reverse=True)[:TOP]
    lines = [x["id"] for x in get(NAMES)["results"] if len(x["id"]) == 6 and x["id"][:4] in top]
    save("india_exports_6_digit.json", lambda: trade(sorted(lines)))
    save("us_imports_from_india_4_digit.json", lambda: trade(top, US, "M", INDIA))
    save("factory_survey_2024_25.json", survey)
