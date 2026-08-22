import pytest

from pavement_analytics.io import clean_column_name


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Order #", "order"),
        ("Order Id", "order_id"),
        ("Sent Date", "sent_date"),
        ("Menu Item", "menu_item"),
        ("# of Guests", "of_guests"),
        ("Void?", "void"),
        ("Duration (Opened to Paid)", "duration_opened_to_paid"),
        ("Tab Name", "tab_name"),
    ],
)
def test_clean_column_name(raw, expected):
    assert clean_column_name(raw) == expected


def test_clean_column_name_strips_non_ascii():
    assert clean_column_name("Café Price") == "caf_price"
