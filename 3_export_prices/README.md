# Would robots help the US and China undercut India's exports?

I asked Claude Opus 5.6 what a wholesale buyer in Chicago would pay for the same order from a supplier in India, the US or China, today and in 2036. The 2036 prices come in three versions: robots stay as they are now, they improve as Claude expects, or they improve very fast.

![US prices relative to Indian prices](../figures/export_prices.png)

If robots stay as they are, the US price for labour-intensive goods averages 2.56 times India's in 2036. It falls to **2.44 times** with the progress Claude expects and **1.95 times** with rapid progress. The ratios for capital-intensive goods are 1.43, 1.40 and 1.33.

**These are one model's estimates for example orders. I haven't checked them against real quotes.**

## The order and the questions

Each question describes one order, such as 10,000 plain cotton T-shirts. It asks for the total price the buyer would pay, including materials, wages, financing, shipping and tariffs. India's 2026 price is set to 100 and everything else is relative to that.

The first question asks for three prices in each country: 2026, 2036 with robots frozen at their 2026 level, and 2036 with Claude's own forecast of progress. A second question repeats the first two prices and asks for the 2036 price if the following happens:

> By December 2036, robots in advanced factories can do the full range of tasks requiring the highest dexterity. Robots can also work in any home in the world, faster and more reliably than most people, without guidance. Self-driving vehicles can go anywhere a competent human driver can, including off-road. A general-purpose robot with these abilities costs about $10,000 in 2026 prices.

Suppliers in every country can adopt the robots if it pays to. Wages, tariffs and the prices of other inputs are the same in all three versions of 2036. Only robots at the supplier's own site change, so the questions leave out cheaper inputs or transport.

I asked about each order five times, with the countries in a different order each time. [PROMPTS.md](PROMPTS.md) has full examples.

For each good I average the five answers, then average across goods with equal weights, then divide the US or Chinese average by India's. The results are in [results/price_ratios.csv](results/price_ratios.csv).

## How I chose the goods

I fixed these rules before asking for any of the prices used here, although I had already seen prices for the goods in my [first version](#sensitivity).

1. Rank product categories by the value of India's exports in 2025, using UN Comtrade.
2. Leave out petroleum and cut diamonds, because much of their value is imported. Leave out ceramic tiles, because the factory survey groups them with brick kilns. Leave out raw farm and mine products.
3. Match each category to the industry that makes it in India's 2024–25 Annual Survey of Industries.
4. Call an industry labour-intensive if it has less capital per worker than the median industry (1.3 million rupees) and pays out a larger share of its value added to workers than the median (39%). Call it capital-intensive if both are the other way round. Skip the 36 of 129 industries where the two disagree.
5. Take the eight largest categories in each group, with at most one per industry, and price one typical order from each.

I then made two changes.

- **Two categories without a US supplier.** In some rounds Claude couldn't name a US supplier for a bulk medicine ingredient or for motorcycles. I replaced them with the next categories in the ranking, ferro-alloys and gearboxes.
- **Shrimp and buffalo meat.** I removed these after seeing the prices, because the animals account for most of the cost, and didn't replace them. Including them would make the fall in the US ratio under rapid progress 20.7% instead of 23.7%.

That leaves six labour-intensive goods: cotton dresses, T-shirts, towels, leather boots, canvas handbags and steel brackets. The eight capital-intensive goods are smartphones, paracetamol, small cars, aluminium, insecticide, tractor tyres, ferro-alloys and gearboxes. [results/selection.csv](results/selection.csv) shows how each category was treated.

The two remote services in the chart, bookkeeping and customer support, come from an earlier version. The question told Claude that robots don't change their prices, so they are there only for comparison.

## China

With robots frozen, the Chinese price for the labour-intensive goods averages 1.13 times India's in 2036. It falls to 1.10 with central progress and 1.07 with rapid progress. If China adopts the new robots and India doesn't, rapid progress takes it to 1.03.

Removing the two foods matters most for this comparison. With shrimp and buffalo meat included, the Chinese price is 1.26 times India's with robots frozen and 1.22 times with rapid progress.

## Sensitivity

The table shows how much the US price falls relative to India's, compared with robots staying as they are.

| | Labour-intensive, central | Labour-intensive, rapid | Capital-intensive, central | Capital-intensive, rapid |
|:--|--:|--:|--:|--:|
| In the essay | 4.8% | 23.7% | 2.6% | 7.1% |
| Using one round at a time | 4.4% to 5.3% | 21.5% to 24.9% | 2.3% to 2.8% | 6.4% to 7.8% |
| Leaving out one good at a time | 4.3% to 5.0% | 21.2% to 25.1% | 2.0% to 2.8% | 5.1% to 7.6% |
| With shrimp and buffalo meat | 4.3% | 20.7% | | |
| The goods in my first version | 4.7% | 26.2% | 3.9% | 11.7% |

The rapid question gives Claude the first two prices, while the central one doesn't. To see whether that matters, I asked for the central forecast again in the same form as the rapid question. The fall for labour-intensive goods rose from 4.8% to 6.0%. For capital-intensive goods it stayed at 2.6%.

For my first version I chose the goods without fixed rules. I replaced them with the ranking above and kept the results for comparison.

These checks show how stable Claude's answers are. They can't show whether the prices are right.

## Other limits

- India sells almost no cars to the US, so that comparison is hypothetical. The question tells Claude to ignore import bans.
- The factory survey covers registered factories and misses small informal workshops.
- The questions don't limit how many robots the world can make.

## Files

- `1_download_sources.py` downloads the trade and factory data. UN Comtrade's terms may not allow its raw data to be republished, so you need to run this before `2_choose_goods.py`.
- `2_choose_goods.py` applies the rules above.
- `3_ask_claude.py` asks the questions. By default it only prints prompts.
- `4_compare_prices.py` calculates the ratios and the checks from the saved replies.
- `5_essay_chart.R` draws the chart.
- `data/goods.csv` and `data/first_goods.csv` have the wording of every order. `data/industry_links.csv` matches products to industries.
- `data/replies.jsonl` and `data/replies_first_goods.jsonl` have every prompt and reply.
- `results/quotes.csv` has every price, with Claude's reason for it.
