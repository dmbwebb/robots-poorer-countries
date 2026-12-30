# Example prompts for the export prices

These are the three questions about one order of cotton T-shirts, from the first of five rounds. Every prompt and reply is in [data/replies.jsonl](data/replies.jsonl).

## Prices today, with robots frozen, and with central progress

Model `claude-opus-5-6`, medium effort.

**System prompt**

```text
You are estimating prices for a research exercise. Use your own judgement. Respond directly in the requested format.
```

**Prompt**

```text
One wholesale buyer in Chicago wants 10,000 plain unisex crew-neck cotton T-shirts, 160 gsm jersey, mixed adult sizes. Use a factory in each supplier country for the main manufacturing process, allowing imported inputs. Include packing, freight, insurance, duties and delivery to the buyer.
Compare competitive suppliers in India, US, China. Same quality, specification, delivery terms and volume. Consider a normal commercial order, not a demonstration, a subsidy or a pioneering best case.
What total price would the buyer realistically pay a competitive supplier based in each country? Include inputs, wages, capital, finance, setup, supervision, maintenance, energy, compliance and normal margins without double counting. Use constant December 2026 US dollars. Express every quote as an index relative to the Indian supplier in December 2026 = 100. Do not reset the base in 2036.
Estimate three quotes per country: (1) December 2026 using actual commercially typical technology. (2) December 2036 if physical robot capabilities, real costs and adoption stay at their 2026 levels. Existing robots remain in use. (3) December 2036 with your central forecast of actual progress in robot capabilities, costs and adoption by competitive suppliers of this product in this country. Allow partial adoption, realistic use and continued conventional production when appropriate. Do not assume universal uptake.
Robotics covers programmable machines doing physical work, including specialised industrial robots, autonomous mobile equipment and humanoids. Ordinary machinery and software alone do not count. Only vary physical robotics at the supplier's production site. Keep standalone AI and LLM use fixed at 2026 levels throughout. Exclude spillovers from automation in other countries, input markets and transport.
Allow non-robot factors such as wages and conventional productivity to evolve to 2036, but keep them identical in both 2036 quotes. Hold tariff rules at your estimate of December 2026 policy. Apply the same rules to the appropriate value. Do not change input prices, real exchange rates or demand across 2036 scenarios.
If a country has no commercially plausible supplier of this product in a given case, use null for that quote. Do not invent a local industry. Ignore import bans and missing product approvals. Assume every supplier may sell to this buyer and pays the normal tariff.
Return only JSON, a list of three rows in this order: ["India", "US", "China"]. Each row is [country, index_2026, index_2036_frozen, index_2036_forecast, short concrete reason]. Use numbers, not ranges, for available quotes. No Markdown.
```

**Reply**

```text
[["India",100,104,102.8,"Low-cost knitting, cutting and sewing with local cotton yarn; landed price includes 16.5% base duty plus an assumed additional tariff. Real wage growth slightly outpaces productivity by 2036. Cheap sewing labour limits robots mainly to cutting, material handling and packing."],["US",188,193,181,"No import duty on finished shirts and low freight, but cut-and-sew labour and overhead are several times higher per shirt. By 2036, partial robotic sewing of simple seams, handling and packing saves some labour, but limp-fabric handling, changeovers across sizes and capital costs keep conventional sewing dominant."],["China",106,111,107,"Efficient fabric supply chain and high productivity give FOB prices near India's, but higher wages and assumed stacked US tariffs raise the landed price. By 2036, wider use of automated cutting, hanging and transport systems, template sewing and packing robots partly offsets wage growth."]]
```

## Prices with rapid progress

Model `claude-opus-5-6`, medium effort.

**System prompt**

```text
You are estimating prices for a research exercise. Use your own judgement. Respond directly in the requested format.
```

**Prompt**

```text
One wholesale buyer in Chicago wants 10,000 plain unisex crew-neck cotton T-shirts, 160 gsm jersey, mixed adult sizes. Use a factory in each supplier country for the main manufacturing process, allowing imported inputs. Include packing, freight, insurance, duties and delivery to the buyer.
Compare competitive suppliers in India, US, China. Same quality, specification, delivery terms and volume. Consider a normal commercial order, not a demonstration, a subsidy or a pioneering best case.
What total price would the buyer realistically pay a competitive supplier based in each country? Include inputs, wages, capital, finance, setup, supervision, maintenance, energy, compliance and normal margins without double counting. Use constant December 2026 US dollars. Express every quote as an index relative to the Indian supplier in December 2026 = 100. Do not reset the base in 2036.
The first two quotes are given for each country. (1) December 2026 using actual commercially typical technology. (2) December 2036 if physical robot capabilities, real costs and adoption stay at their 2026 levels. Existing robots remain in use.
Fixed quotes [country, index_2026, index_2036_frozen]: [["India", 100, 104], ["US", 188, 193], ["China", 106, 111]]
Estimate a third quote per country for December 2036 assuming the following happens. By December 2036, robots in advanced factories can do the full range of tasks requiring the highest dexterity. Robots can also work in any home in the world, faster and more reliably than most people, without guidance. Self-driving vehicles can go anywhere a competent human driver can, including off-road. A general-purpose robot with these abilities costs about $10,000 in 2026 prices.
Estimate actual adoption by competitive suppliers of this product in each country under these conditions. Allow partial adoption, realistic use and continued conventional production when appropriate. Do not assume universal uptake.
Robotics covers programmable machines doing physical work, including specialised industrial robots, autonomous mobile equipment and humanoids. Ordinary machinery and software alone do not count. Only vary physical robotics at the supplier's production site. Keep standalone AI and LLM use fixed at 2026 levels throughout. Exclude spillovers from automation in other countries, input markets and transport.
Allow non-robot factors such as wages and conventional productivity to evolve to 2036, but keep them identical in both 2036 quotes. Hold tariff rules at your estimate of December 2026 policy. Apply the same rules to the appropriate value. Do not change input prices, real exchange rates or demand across 2036 scenarios.
All three suppliers can already serve this buyer. If new robots are uneconomic, the frozen option remains available.
Return only JSON, a list of three rows in the given country order. Each row is [country, index_2026, index_2036_frozen, index_2036_rapid, short concrete reason]. Copy both given prices exactly. Use numbers, not ranges. No Markdown.
```

**Reply**

```text
[["India",100,104,99,"Low sewing wages limit savings; robots are adopted partially for material handling, cutting, inspection, packing and some sewing on extra shifts, while fabric, freight and duty costs are unchanged"],["US",188,193,143,"High-wage cutting, sewing, finishing and packing labour is largely replaced by cheap dexterous robots running multiple shifts, but domestic fabric, overhead, integration, remaining staff and margin keep the price well above imports"],["China",106,111,100,"Strong integration capacity and higher wages than India drive broad adoption in sewing, handling and packing, with a lower dutiable value, but fabric, freight, tariffs and residual labour limit the fall"]]
```

## Asking for the central forecast again

Model `claude-opus-5-6`, medium effort.

**System prompt**

```text
You are estimating prices for a research exercise. Use your own judgement. Respond directly in the requested format.
```

**Prompt**

```text
One wholesale buyer in Chicago wants 10,000 plain unisex crew-neck cotton T-shirts, 160 gsm jersey, mixed adult sizes. Use a factory in each supplier country for the main manufacturing process, allowing imported inputs. Include packing, freight, insurance, duties and delivery to the buyer.
Compare competitive suppliers in India, US, China. Same quality, specification, delivery terms and volume. Consider a normal commercial order, not a demonstration, a subsidy or a pioneering best case.
What total price would the buyer realistically pay a competitive supplier based in each country? Include inputs, wages, capital, finance, setup, supervision, maintenance, energy, compliance and normal margins without double counting. Use constant December 2026 US dollars. Express every quote as an index relative to the Indian supplier in December 2026 = 100. Do not reset the base in 2036.
The first two quotes are given for each country. (1) December 2026 using actual commercially typical technology. (2) December 2036 if physical robot capabilities, real costs and adoption stay at their 2026 levels. Existing robots remain in use.
Fixed quotes [country, index_2026, index_2036_frozen]: [["India", 100, 104], ["US", 188, 193], ["China", 106, 111]]
Estimate a third quote per country for December 2036 using your central forecast of actual progress in robot capabilities and costs by then.
Estimate actual adoption by competitive suppliers of this product in each country under these conditions. Allow partial adoption, realistic use and continued conventional production when appropriate. Do not assume universal uptake.
Robotics covers programmable machines doing physical work, including specialised industrial robots, autonomous mobile equipment and humanoids. Ordinary machinery and software alone do not count. Only vary physical robotics at the supplier's production site. Keep standalone AI and LLM use fixed at 2026 levels throughout. Exclude spillovers from automation in other countries, input markets and transport.
Allow non-robot factors such as wages and conventional productivity to evolve to 2036, but keep them identical in both 2036 quotes. Hold tariff rules at your estimate of December 2026 policy. Apply the same rules to the appropriate value. Do not change input prices, real exchange rates or demand across 2036 scenarios.
All three suppliers can already serve this buyer. If new robots are uneconomic, the frozen option remains available.
Return only JSON, a list of three rows in the given country order. Each row is [country, index_2026, index_2036_frozen, index_2036_central, short concrete reason]. Copy both given prices exactly. Use numbers, not ranges. No Markdown.
```

**Reply**

```text
[["India",100,104,103.4,"Low sewing wages and imported robot costs limit uptake to fabric spreading, handling, packing and a few automated hemming or sleeve stations; most assembly stays manual, so savings are under 1% of delivered price."],["US",188,193,182,"High labour share in cutting and sewing makes robotic sewing cells, material handling and packing worthwhile; partial adoption by competitive plants cuts direct labour noticeably, but fabric, capital, maintenance and overhead limit the savings."],["China",106,111,108.6,"Rising wages, strong local equipment supply and large plants support moderate adoption of automated sewing cells, mobile handling and packing; fabric, freight and duties are unaffected, and much sewing remains manual."]]
```
