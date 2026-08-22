"""End-to-end script: (optionally) generate synthetic data, then run every
analysis and write its output table to reports/output/.

    python -m pavement_analytics.pipeline --generate
"""

import sys
from pathlib import Path

import polars as pl

from pavement_analytics import io as pio
from pavement_analytics.association_rules import build_baskets, mine_rules
from pavement_analytics.features import add_season, add_time_block
from pavement_analytics.forecasting import bagel_weekly_series, forecast_all_varieties

REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = REPO_ROOT / "reports" / "output"


def run_seasonal_trends(selection_df: pl.DataFrame) -> pl.DataFrame:
    """Top 3 best-selling menu items in each season."""
    df = add_season(selection_df, "sent_dt")
    counts = df.group_by(["season", "menu_item"]).agg(pl.len().cast(pl.Int64).alias("item_count"))
    ranked = counts.with_columns(
        (-pl.col("item_count")).rank("dense").over("season").alias("rank")
    )
    top_3 = ranked.filter(pl.col("rank") <= 3)
    return top_3.sort(["season", "rank"])


def run_peak_hours(order_df: pl.DataFrame) -> pl.DataFrame:
    """Order count and average order size for each time-of-day block."""
    df = add_time_block(order_df, "opened_dt")
    return (
        df.group_by("time_block")
        .agg(
            pl.len().alias("order_count"),
            pl.col("amount").cast(pl.Float64).mean().alias("mean_order_amount"),
        )
        .sort("order_count", descending=True)
    )


def run_online_vs_instore(order_df: pl.DataFrame) -> pl.DataFrame:
    """Total sales, average order size, and order count for in-store vs. online."""
    purchase_type = (
        pl.when(pl.col("order_source") == "In Store")
        .then(pl.lit("In Store"))
        .otherwise(pl.lit("Online"))
    )
    df = order_df.with_columns(purchase_type.alias("purchase_type"))
    return df.group_by("purchase_type").agg(
        pl.col("total").cast(pl.Float64).sum().alias("total_sales"),
        pl.col("total").cast(pl.Float64).mean().alias("avg_order_size"),
        pl.len().alias("order_count"),
    )


def run_bagel_forecast(modifier_df: pl.DataFrame) -> pl.DataFrame:
    weekly = bagel_weekly_series(modifier_df)
    return forecast_all_varieties(weekly)


def run_association_rules(selection_df: pl.DataFrame) -> pl.DataFrame:
    baskets = build_baskets(selection_df)
    return mine_rules(baskets)


def regenerate_data() -> None:
    """Rebuilds the synthetic dataset from scratch (only run when asked,
    since it takes a few seconds and overwrites whatever's already there)."""
    from pavement_synth.combine import combine_dataset
    from pavement_synth.generate import generate_dataset

    generate_dataset()
    combine_dataset()


def main() -> None:
    # A plain check of the command-line arguments -- if the word
    # "--generate" was typed after the script name, regenerate the data first.
    should_generate = "--generate" in sys.argv
    if should_generate:
        regenerate_data()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    order_df = pio.load_order_details()
    selection_df = pio.load_item_selection()
    modifier_df = pio.load_item_modifiers()

    seasonal = run_seasonal_trends(selection_df)
    seasonal.write_csv(OUTPUT_DIR / "seasonal_top_items.csv")

    peak_hours = run_peak_hours(order_df)
    peak_hours.write_csv(OUTPUT_DIR / "peak_hours.csv")

    online_vs_instore = run_online_vs_instore(order_df)
    online_vs_instore.write_csv(OUTPUT_DIR / "online_vs_instore.csv")

    bagel_forecast = run_bagel_forecast(modifier_df)
    bagel_forecast.to_csv(OUTPUT_DIR / "bagel_forecast.csv", index=False)

    rules = run_association_rules(selection_df)
    rules[["rule", "support", "confidence", "lift"]].to_csv(OUTPUT_DIR / "association_rules.csv", index=False)

    print("Peak hours:\n", peak_hours)
    print("\nOnline vs. in-store:\n", online_vs_instore)
    print("\nBagel forecast (top 5 by next-period forecast):\n", bagel_forecast.head())
    print("\nTop association rules by lift:\n", rules[["rule", "lift"]].head(10))
    print(f"\nWrote output tables to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
