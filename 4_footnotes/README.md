# Smaller calculations

`footnote_calculations.py` works through the arithmetic in the essay's text and footnotes and stops if any result no longer rounds to the essay's figure. The results are in [results/footnotes.csv](results/footnotes.csv).

## What an hour of robot work costs

A $20,000 robot lasts three years and works around the clock with 20% downtime. Maintenance costs 30% of the purchase price each year, and electricity and running the AI cost another 5% in total. That is $39,000 over 21,024 hours, or $1.86 an hour. The lifetime, downtime and running costs are my assumptions. Financing, installation and any resale value are left out.

## Manufacturing wages

For Bangladesh and Vietnam I use average hourly earnings in manufacturing in 2024 from the ILO. For China I divide average annual pay in private urban manufacturing by 52 weeks of 51.9 hours. The hours cover all urban manufacturing, so this is approximate. I convert with the World Bank's average exchange rates for 2024.

## How fast robot production has to grow

I assume costs fall 20% each time cumulative production doubles. The calculation finds the annual growth in output that would bring the price from $50,000 to $20,000 in five or ten years. It starts from Epoch AI's count of robots made by four leading manufacturers.

## Robots needed for 5% of the work

This takes the number of workers in low- and middle-income countries outside China in 2025, which is the labour force minus the unemployed. It then assumes each robot does the work of five people.

## Share of the world's industrial robots

This adds up the nine middle-income countries outside China that the International Federation of Robotics lists separately. For an upper bound, it also counts every robot in the “other” and “unknown” categories.

## Kinds of work

White-collar workers are managers, professionals, technicians and associate professionals, and clerical support workers. The shares are for 2025.

## Sources

All downloaded on 30 December 2026.

- `data/ilo_employment.csv`: ILO modelled estimates, November 2026, by [occupation](https://rplumber.ilo.org/data/indicator/?id=EMP_2EMP_SEX_OCU_NB_A&ref_area=USA+X02+X03+X04+CHN&sex=SEX_T&timefrom=2025&timeto=2025&format=.csv&lang=en&type=label) and by [sector](https://rplumber.ilo.org/data/indicator/?id=EMP_2EMP_SEX_ECO_NB_A&ref_area=X02&sex=SEX_T&timefrom=2025&timeto=2025&format=.csv&lang=en&type=label).
- `data/world_bank.csv`: World Bank [exchange rates](https://data.worldbank.org/indicator/PA.NUS.FCRF), [labour force](https://data.worldbank.org/indicator/SL.TLF.TOTL.IN) and [unemployment](https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS).
- `data/industrial_robots_2025.csv`: International Federation of Robotics, [as published by the Japan Robot Association](https://www.jara.jp/data/dl/Operational_stock_2025.pdf).
- Hourly earnings in Bangladesh and Vietnam: [ILOSTAT](https://rplumber.ilo.org/data/indicator/?id=EAR_EHRA_SEX_ECO_NB_A&ref_area=BGD+VNM&sex=SEX_T&timefrom=2024&timeto=2024&type=label&format=.csv).
- Pay and hours in China: [National Bureau of Statistics](https://www.stats.gov.cn/english/PressRelease/202505/t20250520_1959885.html) and [China Labour Statistical Yearbook 2025](https://dashboard.laodongqushi.com/yearbook/2025/2-28/).
- Robots made: [Epoch AI](https://epoch.ai/data/robots-built).
