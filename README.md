# Pavement Coffeehouse Analytics

**[See the full report](https://tajclachar.github.io/pavement-coffeehouse-analytics/)**

What sells at a café, when is it busiest, and how many bagels should they make next week? This project answers all of that with one command, using fake data I generated to look like a real café's sales export.

## Data disclosure

**Pavement Coffeehouse is a real café chain in Boston. The dataset here is not.**

This project started as a real group-project analysis of Pavement's actual point-of-sale
data. That data contained real customer names, real courier/delivery order strings, and real
revenue — none of which is shareable in any form, scaled or otherwise. This repo is a solo
rebuild: every row of data is fabricated by [`src/pavement_synth/`](src/pavement_synth/), a
generator calibrated to produce *realistic patterns* (bagels as the top seller, a busy
mid-morning, online orders as a meaningful-but-minority revenue channel) without using,
scaling, or deriving from any real transaction. The menu itself (item names, categories, list
prices) is reused as-is, since that's public information any customer sees when ordering — not
proprietary business data.

Every parameter that shapes the fabricated data lives in one place:
[`src/pavement_synth/calibration.py`](src/pavement_synth/calibration.py).

## Key findings

*(All numbers below are from the synthetic dataset — see the disclosure above.)*

**Bagels dominate the menu in every season**, with "Build Your Bagel" and "Bagel with Cream
Cheese" as the top 2 items year-round.

![Top 3 menu items per season](assets/top_items_by_season.png)

**Mid-morning (9am–1pm) is by far the busiest window**, which should drive staffing and prep
schedules.

![Orders by time of day](assets/peak_hours.png)

**Online ordering is a meaningful minority of revenue (~37%)** — sizable enough to be a real
growth lever, not an afterthought.

![In-store vs. online revenue share](assets/online_vs_instore.png)

**A Random Forest forecasts weekly bagel demand per variety, validated against a holdout —
not just trusted blindly.** For high-volume varieties like Everything, it tracks actual demand
closely; for some lower-volume varieties, a simple trailing average performs just as well,
which the model evaluation surfaces honestly instead of hiding.

![Bagel demand forecast](assets/bagel_forecast.png)

**Apriori market-basket mining surfaces real cross-category pairings** — bagels pairing with
both hot and iced coffee, and bagel sandwiches pairing with non-coffee drinks — concrete
bundling/upsell opportunities.

![Top association rules by lift](assets/association_rules.png)

## Why this exists

This is a solo rebuild of a college group project, redone end to end to (a) actually own and
understand every part of the pipeline, and (b) demonstrate a more rigorous, engineering-minded
version of it — a real package structure, a validated forecasting model instead of an
asserted one, and test coverage — as a portfolio piece.

## Quickstart

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Generate synthetic data (per-month files -> combined files) and run every analysis
python -m pavement_analytics.pipeline --generate

# Run the test suite
pytest

# Render the narrative reports (requires Quarto: https://quarto.org/docs/get-started/)
quarto render reports/final_writeup.qmd
quarto render reports/seasonal_trends.qmd
quarto render reports/peak_hours.qmd
quarto render reports/online_vs_instore.qmd
quarto render reports/bagel_forecast.qmd
quarto render reports/association_rules.qmd

# Regenerate the static chart images used in this README's "Key findings" section
python scripts/generate_readme_assets.py
```

> If `brew install --cask quarto` asks for a password you don't want to give a script,
> download the tarball release from the [Quarto releases page](https://github.com/quarto-dev/quarto-cli/releases)
> and extract it anywhere on your `PATH` — no admin rights needed.
>
> The reports execute against a dedicated Jupyter kernel pointed at this project's venv:
> `python -m ipykernel install --user --name pavement --display-name "Pavement (.venv)"`.

Generated data and rendered reports are git-ignored (see `.gitignore`) — the pipeline is
deterministic (fixed random seed), so nothing is lost by not committing them; running
`--generate` again reproduces byte-identical output.

## Project layout

```
src/pavement_synth/        # the synthetic data generator (all fabrication happens here)
  calibration.py           # every tunable parameter -- order volume, seasonality, pairing
                            # affinities, order-source mix, etc.
  menu.py                  # menu catalog (public info: item names, categories, prices)
  generate.py               # builds linked Order Details / Item Selection / Item Modifier
                            # rows per month, in the exact schema of a real Toast export
  combine.py                # concatenates monthly files into Combined_*.csv, the same way
                            # the original project refreshed its dataset (cat file >> combined)

src/pavement_analytics/    # the analysis package (imported by every report -- no duplicated
                            # logic across notebooks)
  io.py                     # CSV loading + column-name cleaning
  features.py               # season / time-of-day-block / menu-category feature engineering
  forecasting.py            # bagel demand model, with a real train/test holdout + baseline
  association_rules.py      # Apriori / market-basket mining
  pipeline.py                # CLI: generate -> combine -> analyze -> write output tables

reports/                   # Quarto notebooks -- narrative analysis, importing from src/
tests/                     # pytest coverage for the transform functions
data/                      # generated at run time (git-ignored)
```

## Technical highlights

- **Reproducible pipeline**: `python -m pavement_analytics.pipeline --generate` regenerates
  the dataset and reruns every analysis end to end from one command.
- **Validated forecasting, not an asserted one**: the bagel-demand Random Forest is evaluated
  against an 8-week holdout and compared to a trailing-average baseline — for several
  varieties, the simpler baseline wins, and the report says so rather than presenting the
  fancier model as unconditionally better.
- **DRY analysis code**: column cleaning, season/time-block bucketing, and menu-item
  categorization are each implemented once and imported everywhere, instead of pasted across
  notebooks (a real issue in the original project this rebuild replaces).
- **Test coverage**: `tests/` exercises the season/time-block bucketing, menu categorization,
  and column-cleaning logic with `pytest`.
- **Schema-faithful synthetic data**: the generator's output matches a real Toast POS export
  column-for-column and format-for-format (including its non-zero-padded date strings), so the
  analysis code is exactly what it would be against real data.

## Original project context

This started as a team project analyzing Pavement Coffeehouse's Symphony-location POS data
in a data analytics course, covering: seasonal sales patterns, peak-hour demand, online vs.
in-store revenue, Random Forest bagel-demand forecasting, and Apriori-based market-basket
analysis. This repo keeps both ML components (forecasting + association rules) and rebuilds
everything else from scratch, solo, on synthetic data.
