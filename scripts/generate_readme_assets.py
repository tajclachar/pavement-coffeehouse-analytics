"""One-off script: renders a handful of static PNG charts (from the real
pipeline output) into assets/ so the README can embed them directly on
GitHub, with no setup required to view them. Not part of the package --
just a helper for building the README's visuals.

Run: python scripts_generate_readme_assets.py
"""

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from pavement_analytics import io as pio
from pavement_analytics.association_rules import build_baskets, mine_rules
from pavement_analytics.features import TIME_BLOCK_ORDER, add_season, add_time_block
from pavement_analytics.forecasting import bagel_weekly_series

OUT = "assets"
COFFEE_COLORS = ["#4B2E2B", "#A9746E", "#C89F9C", "#DCC6B0", "#8C5E58", "#5C4033"]

order_df = pio.load_order_details()
selection_df = pio.load_item_selection()
modifier_df = pio.load_item_modifiers()

# --- 1. Top 3 menu items per season ---
seasonal = add_season(selection_df, "sent_dt")
counts = (
    seasonal.group_by(["season", "menu_item"])
    .agg(pio.pl.len().alias("item_count"))
    .to_pandas()
)
top3 = counts.sort_values("item_count", ascending=False).groupby("season").head(3)
season_order = ["Winter", "Spring", "Summer", "Fall"]
fig, ax = plt.subplots(figsize=(9, 5))
width = 0.25
for i, season in enumerate(season_order):
    rows = top3[top3["season"] == season].sort_values("item_count", ascending=False)
    x = [i + j * width for j in range(len(rows))]
    ax.bar(x, rows["item_count"], width=width, color=COFFEE_COLORS[: len(rows)])
    for xi, (_, row) in zip(x, rows.iterrows()):
        ax.text(xi, row["item_count"] + 5, row["menu_item"], ha="center", va="bottom", rotation=90, fontsize=8)
ax.set_xticks(range(len(season_order)))
ax.set_xticklabels(season_order)
ax.set_ylabel("Item count")
ax.set_title("Top 3 Menu Items per Season (synthetic data)")
plt.tight_layout()
plt.savefig(f"{OUT}/top_items_by_season.png", dpi=130)
plt.close()

# --- 2. Orders by time of day ---
peak = add_time_block(order_df, "opened_dt").drop_nulls("time_block").to_pandas()
counts_by_block = peak["time_block"].value_counts().reindex(TIME_BLOCK_ORDER)
fig, ax = plt.subplots(figsize=(9, 5))
ax.bar(counts_by_block.index, counts_by_block.values, color=COFFEE_COLORS)
ax.set_ylabel("Number of orders")
ax.set_title("Orders by Time of Day (synthetic data)")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(f"{OUT}/peak_hours.png", dpi=130)
plt.close()

# --- 3. Online vs in-store ---
purchase_type = order_df.with_columns(
    pio.pl.when(pio.pl.col("order_source") == "In Store").then(pio.pl.lit("In Store")).otherwise(pio.pl.lit("Online")).alias("purchase_type")
).with_columns(pio.pl.col("total").cast(pio.pl.Float64))
totals = purchase_type.group_by("purchase_type").agg(pio.pl.col("total").sum().alias("total_sales")).to_pandas()
fig, ax = plt.subplots(figsize=(5, 5))
ax.pie(totals["total_sales"], labels=totals["purchase_type"], autopct="%1.0f%%", colors=["#A67B5B", "#EBD8C3"])
ax.set_title("In-Store vs. Online Revenue Share (synthetic data)")
plt.tight_layout()
plt.savefig(f"{OUT}/online_vs_instore.png", dpi=130)
plt.close()

# --- 4. Bagel forecast: actual vs Random Forest, top variety ---
weekly = bagel_weekly_series(modifier_df)
top_variety = weekly.groupby("modifier")["qty"].sum().idxmax()
series = weekly[weekly["modifier"] == top_variety].sort_values("week_index")
X, y = series[["week_index"]].values, series["qty"].values
rf = RandomForestRegressor(random_state=42, n_estimators=200)
rf.fit(X, y)
preds = rf.predict(X)
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(series["week_index"], y, label="Actual", marker="o", color="#4B2E2B")
ax.plot(series["week_index"], preds, label="Random Forest", linestyle="--", marker="x", color="#A9746E")
ax.set_title(f"Weekly Demand Forecast: {top_variety.title()} (synthetic data)")
ax.set_xlabel("Week")
ax.set_ylabel("Quantity")
ax.legend()
plt.tight_layout()
plt.savefig(f"{OUT}/bagel_forecast.png", dpi=130)
plt.close()

# --- 5. Top association rules ---
baskets = build_baskets(selection_df)
rules = mine_rules(baskets).head(8)
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(rules["rule"], rules["lift"], color="#8C5E58")
ax.invert_yaxis()
ax.set_xlabel("Lift")
ax.set_title("Top Association Rules by Lift (synthetic data)")
plt.tight_layout()
plt.savefig(f"{OUT}/association_rules.png", dpi=130)
plt.close()

print("Saved 5 chart images to assets/")
