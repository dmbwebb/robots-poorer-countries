#!/bin/sh
# Rebuild every result and chart from the saved replies. Asks no model anything and needs no internet connection.
set -e
cd "$(dirname "$0")"

echo "1. Task length"
python3 1_task_length/1_build_tasks.py
python3 1_task_length/2_ask_models.py > /dev/null  # stops here if a saved prompt no longer matches
Rscript 1_task_length/3_convert.R > /dev/null
Rscript 1_task_length/4_essay_chart.R
Rscript 1_task_length/5_interactive_page.R

echo "2. India index"
python3 2_india_index/3_score.py
Rscript 2_india_index/4_essay_chart.R

echo "3. Export prices"
python3 3_export_prices/4_compare_prices.py
Rscript 3_export_prices/5_essay_chart.R

echo "4. Footnotes"
python3 4_footnotes/footnote_calculations.py

python3 shared/write_example_prompts.py
echo "Done"
