from datetime import datetime

import polars as pl
import pytest

from pavement_analytics.features import add_season, add_time_block, categorize_menu_item


@pytest.mark.parametrize(
    "month, expected",
    [(12, "Winter"), (1, "Winter"), (2, "Winter"), (3, "Spring"), (4, "Spring"),
     (5, "Spring"), (6, "Summer"), (7, "Summer"), (8, "Summer"), (9, "Fall"),
     (10, "Fall"), (11, "Fall")],
)
def test_add_season(month, expected):
    df = pl.DataFrame({"dt": [datetime(2024, month, 15)]})
    result = add_season(df, "dt")
    assert result["season"][0] == expected


@pytest.mark.parametrize(
    "hour, expected",
    [
        (6, "Early Morning (6-9am)"),
        (8, "Early Morning (6-9am)"),
        (9, "Mid Morning (9-11am)"),
        (10, "Mid Morning (9-11am)"),
        (11, "Midday (11-1pm)"),
        (12, "Midday (11-1pm)"),
        (13, "Early Afternoon (1-3pm)"),
        (15, "Late Afternoon (3-5pm)"),
        (17, "Evening (5-7pm)"),
    ],
)
def test_add_time_block(hour, expected):
    df = pl.DataFrame({"dt": [datetime(2024, 1, 1, hour, 30)]})
    result = add_time_block(df, "dt")
    assert result["time_block"][0] == expected


def test_add_time_block_outside_open_hours_is_null():
    df = pl.DataFrame({"dt": [datetime(2024, 1, 1, 3, 0)]})
    result = add_time_block(df, "dt")
    assert result["time_block"][0] is None


@pytest.mark.parametrize(
    "item, expected",
    [
        ("Iced Latte", "Iced Espresso Drinks"),
        ("Latte", "Hot Espresso Drinks"),
        ("Cold Brew", "Iced Coffee"),
        ("Hot Coffee", "Hot Coffee"),
        ("Chai Latte", "Matcha / Chai"),
        ("Earl Grey Tea", "Tea / Tea Lattes"),
        ("Bottled Water", "Other Drinks"),
        ("Blueberry Muffin", "Pastries/Snacks"),
        ("Build Your Bagel", "Bagels"),
        ("Sunrise", "Bagel Sandwiches"),
        ("Gift Card", "Retail"),
        ("Something Unrelated", "Uncategorized"),
    ],
)
def test_categorize_menu_item(item, expected):
    assert categorize_menu_item(item) == expected


def test_categorize_menu_item_is_case_insensitive():
    assert categorize_menu_item("LATTE") == categorize_menu_item("latte")
