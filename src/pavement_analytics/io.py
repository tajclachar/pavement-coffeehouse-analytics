"""Loading and column-cleaning for the three combined Toast-style exports.

The column-cleaning approach (strip non-ASCII, drop punctuation, snake_case)
is the same idea the original project used ad hoc in several notebooks --
centralized here so every report shares one implementation instead of
copy-pasting it.
"""

import re
from pathlib import Path

import polars as pl

REPO_ROOT = Path(__file__).resolve().parents[2]
COMBINED_DIR = REPO_ROOT / "data" / "combined"

ORDER_DETAILS_PATH = COMBINED_DIR / "Combined_OrderDetails.csv"
ITEM_SELECTION_PATH = COMBINED_DIR / "Combined_ItemSelection.csv"
ITEM_MODIFIER_PATH = COMBINED_DIR / "Combined_ItemModifier.csv"

DATETIME_FORMAT = "%m/%d/%y %I:%M %p"


def clean_column_name(name: str) -> str:
    """Normalize a raw Toast export header into snake_case, e.g. "Order #" -> "order"."""
    name = name.encode("ascii", "ignore").decode("ascii")  # drop any non-English characters
    name = re.sub(r"[^\w\s]", "", name)  # drop punctuation like # and ?
    name = name.strip()  # trim leading/trailing spaces
    name = re.sub(r"\s+", "_", name)  # turn spaces into underscores
    return name.lower()


def read_and_clean_csv(path: Path) -> pl.DataFrame:
    """Load a CSV and rename every column to its snake_case version."""
    df = pl.read_csv(path, infer_schema_length=10_000)

    # Build a lookup of {old column name: new column name} one column at a time,
    # instead of a one-line dict comprehension, so it's easier to read/step through.
    rename_map = {}
    for old_name in df.columns:
        rename_map[old_name] = clean_column_name(old_name)

    return df.rename(rename_map)


def load_order_details(path: Path = ORDER_DETAILS_PATH) -> pl.DataFrame:
    df = read_and_clean_csv(path)
    parsed_dates = pl.col("opened").str.strptime(pl.Datetime, DATETIME_FORMAT, strict=False)
    return df.with_columns(parsed_dates.alias("opened_dt"))


def load_item_selection(path: Path = ITEM_SELECTION_PATH) -> pl.DataFrame:
    df = read_and_clean_csv(path)
    parsed_dates = pl.col("sent_date").str.strptime(pl.Datetime, DATETIME_FORMAT, strict=False)
    return df.with_columns(parsed_dates.alias("sent_dt"))


def load_item_modifiers(path: Path = ITEM_MODIFIER_PATH) -> pl.DataFrame:
    df = read_and_clean_csv(path)
    parsed_dates = pl.col("sent_date").str.strptime(pl.Datetime, DATETIME_FORMAT, strict=False)
    return df.with_columns(parsed_dates.alias("sent_dt"))
