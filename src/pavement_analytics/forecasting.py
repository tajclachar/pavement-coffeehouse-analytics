"""Bagel demand forecasting.

Pavement orders bagels ~2 weeks ahead of when they're baked, so the goal is
a per-variety weekly quantity forecast for the next order-able week.

This is a rebuild of the original notebook's Random Forest model with three
concrete upgrades:

1. Continuous weekly index. The original only counted weeks that had at
   least one sale, so a zero-sale week silently vanished instead of
   creating a gap. This corrupted the "weeks since start" feature.
   Here every variety gets a full, zero-filled weekly calendar.
2. An actual train/test evaluation. The original fit the model on 100% of
   the data and reported the forecast with no accuracy check. Here the
   last few weeks are held out, and the model's error on that holdout is
   reported.
3. A naive baseline for comparison. A model is only useful if it beats a
   trivial forecast, which here is a trailing 4-week average.
"""

import pandas as pd
import polars as pl
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

BAGEL_MODIFIER_GROUPS = ["bagel choice", "choose bagels"]
MIN_WEEKS_FOR_MODEL = 12
TEST_WEEKS = 8
TRAILING_WINDOW = 4


def bagel_weekly_series(modifier_df: pl.DataFrame) -> pd.DataFrame:
    """One zero-filled row per (variety, week) with the quantity sold.

    "Zero-filled" means: even if a variety had zero sales in some week, we
    still want a row for that week with qty=0, instead of that week just
    being missing -- otherwise "weeks since start" would silently be wrong.
    """
    # Our first step is filtering the dataframe.
    bagels = modifier_df.filter(
        pl.col("option_group_name").str.to_lowercase().is_in(BAGEL_MODIFIER_GROUPS)
    ).with_columns(pl.col("sent_dt").dt.truncate("1w").alias("week"))

    weekly_counts = (
        bagels.group_by(["week", "modifier"])
        .agg(pl.len().alias("qty"))
        .sort(["modifier", "week"])
        .to_pandas()
    )

    # A lookup of "how many were sold, for this variety, in this week" --
    # any (variety, week) combination missing from this dictionary means 0.
    qty_lookup = {}
    for _, row in weekly_counts.iterrows():
        qty_lookup[(row["modifier"], row["week"])] = row["qty"]

    # Every Monday between the earliest and latest week seen, so no week
    # gets skipped even if nothing sold that week.
    all_weeks = []
    current_week = weekly_counts["week"].min()
    last_week = weekly_counts["week"].max()
    while current_week <= last_week:
        all_weeks.append(current_week)
        current_week += pd.Timedelta(days=7)

    all_varieties = sorted(weekly_counts["modifier"].unique())

    filled_rows = []
    for variety in all_varieties:
        week_index = 0
        for week in all_weeks:
            qty = qty_lookup.get((variety, week), 0)
            filled_rows.append({
                "modifier": variety,
                "week": week,
                "qty": qty,
                "week_index": week_index,
            })
            week_index += 1

    return pd.DataFrame(filled_rows)


def trailing_average_baseline(quantities: list, window: int = TRAILING_WINDOW) -> list:
    """Predicts week t using the plain average of the previous `window`
    weeks -- the simplest possible forecast, used as a sanity check for
    whether the Random Forest is actually worth the extra complexity."""
    predictions = []
    for i in range(len(quantities)):
        history = quantities[max(0, i - window):i]
        if len(history) == 0:
            # No history yet for the very first week(s) -- just repeat the first value.
            predictions.append(quantities[0])
        else:
            predictions.append(sum(history) / len(history))
    return predictions


def forecast_variety(series: pd.DataFrame, random_state: int = 42):
    """Trains and evaluates a Random Forest for one bagel variety.

    Returns a dictionary of results, or None if there isn't enough history
    (fewer than MIN_WEEKS_FOR_MODEL weeks) to bother modeling.
    """
    series = series.sort_values("week_index").reset_index(drop=True)
    if len(series) < MIN_WEEKS_FOR_MODEL:
        return None

    X = series[["week_index"]].values  # sklearn wants a 2D array of features
    y = series["qty"].values

    split = len(series) - TEST_WEEKS
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = RandomForestRegressor(random_state=random_state, n_estimators=200)
    model.fit(X_train, y_train)
    rf_predictions = model.predict(X_test)

    all_baseline_predictions = trailing_average_baseline(list(y))
    baseline_predictions = all_baseline_predictions[split:]

    rf_mae = mean_absolute_error(y_test, rf_predictions)
    rf_rmse = mean_squared_error(y_test, rf_predictions) ** 0.5
    baseline_mae = mean_absolute_error(y_test, baseline_predictions)
    baseline_rmse = mean_squared_error(y_test, baseline_predictions) ** 0.5

    # Refit on all available data for the actual forward forecast, same as
    # the original approach -- but now we know from the holdout above
    # whether this model is even worth trusting.
    full_model = RandomForestRegressor(random_state=random_state, n_estimators=200)
    full_model.fit(X, y)
    next_week_index = int(series["week_index"].max()) + 2  # 2-week lead time
    next_forecast = full_model.predict([[next_week_index]])[0]

    return {
        "modifier": series["modifier"].iloc[0],
        "weeks_of_data": len(series),
        "rf_mae": rf_mae,
        "rf_rmse": rf_rmse,
        "baseline_mae": baseline_mae,
        "baseline_rmse": baseline_rmse,
        "beats_baseline": rf_mae < baseline_mae,
        "next_period_forecast": round(next_forecast),
    }


def forecast_all_varieties(weekly: pd.DataFrame) -> pd.DataFrame:
    """Forecasts all bagel flavors, returning a DataFrame of results. Basically just automates the above function"""
    results = []
    for modifier, group in weekly.groupby("modifier"):
        result = forecast_variety(group)
        if result is not None:
            results.append(result)

    results_df = pd.DataFrame(results)
    return results_df.sort_values("next_period_forecast", ascending=False).reset_index(drop=True)
