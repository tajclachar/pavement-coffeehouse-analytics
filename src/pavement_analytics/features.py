"""Feature engineering shared across reports: season, time-of-day block, and
menu-item categorization for market-basket analysis.
"""

import polars as pl

TIME_BLOCKS = [
    (6, 9, "Early Morning (6-9am)"),
    (9, 11, "Mid Morning (9-11am)"),
    (11, 13, "Midday (11-1pm)"),
    (13, 15, "Early Afternoon (1-3pm)"),
    (15, 17, "Late Afternoon (3-5pm)"),
    (17, 19, "Evening (5-7pm)"),
]

TIME_BLOCK_ORDER = []
for _start, _end, _label in TIME_BLOCKS:
    TIME_BLOCK_ORDER.append(_label)


def add_season(df: pl.DataFrame, date_col: str) -> pl.DataFrame:
    return df.with_columns(
        pl.when(pl.col(date_col).dt.month().is_in([12, 1, 2])).then(pl.lit("Winter"))
        .when(pl.col(date_col).dt.month().is_in([3, 4, 5])).then(pl.lit("Spring"))
        .when(pl.col(date_col).dt.month().is_in([6, 7, 8])).then(pl.lit("Summer"))
        .otherwise(pl.lit("Fall"))
        .alias("season")
    )


def add_time_block(df: pl.DataFrame, datetime_col: str) -> pl.DataFrame:
    """Builds up a chain of "if the hour is in this range, use this label"
    rules, one per entry in TIME_BLOCKS, then applies the whole chain to
    every row at once."""
    hour = pl.col(datetime_col).dt.hour()
    time_block_rule = pl.lit(None, dtype=pl.Utf8)  # default: no label matched yet

    for start_hour, end_hour, label in TIME_BLOCKS:
        is_in_this_block = (hour >= start_hour) & (hour < end_hour)
        time_block_rule = pl.when(is_in_this_block).then(pl.lit(label)).otherwise(time_block_rule)

    return df.with_columns(time_block_rule.alias("time_block"))


def contains_any(text: str, keywords: list) -> bool:
    """True if any of the keywords appears anywhere inside text."""
    for keyword in keywords:
        if keyword in text:
            return True
    return False


def categorize_menu_item(item: str) -> str:
    """Group a menu item name into a broader basket category for
    association-rule mining -- same grouping idea as the original project's
    ad hoc function, cleaned up and centralized here.

    Checked in order, top to bottom -- the first matching category wins.
    """
    item = item.lower()

    # Checked before the generic "latte" match below, since "chai latte" and
    # "matcha latte" would otherwise be misclassified as espresso drinks.
    if contains_any(item, ["chai", "matcha"]):
        return "Matcha / Chai"

    if contains_any(item, ["tea", "london fog", "chamomile", "earl grey", "english breakfast"]):
        return "Tea / Tea Lattes"

    if contains_any(item, ["iced coffee", "iced americano", "cold brew", "iced red eye"]):
        return "Iced Coffee"

    if contains_any(item, ["hot coffee", "cafe au lait", "americano", "red eye"]):
        return "Hot Coffee"

    hot_espresso_keywords = [
        "latte", "mocha", "cappuccino", "espresso", "eggnog",
        "cinnamon-fig", "spanish latte", "cortado",
    ]
    if contains_any(item, hot_espresso_keywords) and "iced" not in item:
        return "Hot Espresso Drinks"

    iced_espresso_keywords = [
        "iced latte", "iced mocha", "iced maple", "iced pumpkin", "iced cinnamon",
        "iced vanilla", "iced spanish latte", "iced eggnog", "iced red eye",
    ]
    if contains_any(item, iced_espresso_keywords):
        return "Iced Espresso Drinks"

    other_drink_keywords = [
        "apple cider", "hot chocolate", "chocolate milk", "bottled water", "orange juice",
        "san pellegrino", "spindrift", "kombucha", "green juice",
    ]
    if contains_any(item, other_drink_keywords):
        return "Other Drinks"

    pastry_keywords = [
        "brownie", "sticky bun", "croissant", "pain au chocolat", "muffin", "scone",
        "cookie", "chia pudding", "overnight oats", "yogurt parfait",
    ]
    if contains_any(item, pastry_keywords):
        return "Pastries/Snacks"

    if "bagel" in item and "sandwich" not in item:
        return "Bagels"

    bagel_sandwich_keywords = [
        "egg & cheese", "classic turkey", "classic lox", "chicken salad", "blt",
        "spicy tempeh", "presto", "harper", "sunrise", "tequila sunrise",
        "jackson crook", "awakening", "beetdown",
    ]
    if contains_any(item, bagel_sandwich_keywords):
        return "Bagel Sandwiches"

    if contains_any(item, ["gift card", "tote", "single origin", "seasonal blend"]):
        return "Retail"

    return "Uncategorized"
