"""Calibration parameters for the synthetic data generator.

In order to avoid any risk of using real data from the coffee shop, this data
is used to create similar inferences to what could be made with the real data.
Every number in this file is a **rounded, hand-picked assumption** meant to
produce data with a realistic *shape* (busy mid-mornings, bagels as the top
seller, online being a meaningful-but-minority revenue channel, and so on).
None of it is a real observed Pavement Coffeehouse metric -- the real project
was never summarized into precise statistics for this rebuild, only into a
few qualitative, already-public takeaways (e.g. "9am-1pm is the busiest
window") that this calibration nudges the data toward for realism. 

"""

from __future__ import annotations

from datetime import date

# ---------------------------------------------------------------------------
# Date range for the data that we have
# ---------------------------------------------------------------------------
START_DATE = date(2023, 8, 1)
END_DATE = date(2025, 2, 28)

# ---------------------------------------------------------------------------
# Order volume
# ---------------------------------------------------------------------------
BASE_ORDERS_PER_DAY = 145  # average orders/day before weekday & seasonal adjustment

# Dictionary that is created to later weigh the different days of the week. Monday = 0, 
# Tuesday is 1, etc. etc.
WEEKDAY_MULTIPLIER = {
    0: 0.85,
    1: 0.90,
    2: 0.95,
    3: 1.00,
    4: 1.10,
    5: 1.30,
    6: 1.20,
}

# Additional dictionary created to weigh the different quarters of the year.
SEASON_ORDER_MULTIPLIER = {
    "Winter": 0.90,
    "Spring": 1.00,
    "Summer": 1.15,
    "Fall": 1.00,
}

# Hourly demand shape: relative weight per open hour (6am-7pm), peak
# 9am-1pm per the original project's key takeaway.
HOURLY_WEIGHTS = {
    6: 0.4,
    7: 1.2,
    8: 2.2,
    9: 3.2,
    10: 3.6,
    11: 3.4,
    12: 3.0,
    13: 2.2,
    14: 1.4,
    15: 1.1,
    16: 1.0,
    17: 0.9,
    18: 0.6,
}

# ---------------------------------------------------------------------------
# Order source mix -- in-store majority, online ~1/3, branded site as the
# largest single online channel (matches the original's qualitative finding).
# ---------------------------------------------------------------------------
ORDER_SOURCE_WEIGHTS = {
    "In Store": 0.62,
    "Branded Online Ordering": 0.13,
    "Toast Pickup App": 0.08,
    "Online": 0.06,
    "Google": 0.05,
    "API": 0.06,
    "Toast Local": 0.00,
}

# This dictionary is created to denote the different online ordering sources
# and their respective weights. These weights were again based off the original project's findings
IN_STORE_SOURCE = "In Store"
API_SOURCE = "API"
API_DINING_OPTIONS = {
    "UberEats Delivery": 0.55,
    "DoorDash Delivery": 0.30,
    "DoorDash Takeout": 0.15,
}


# ---------------------------------------------------------------------------
# Discounts / voids -- kept small and realistic
# ---------------------------------------------------------------------------
DISCOUNT_PROBABILITY = 0.04
VOID_PROBABILITY = 0.01

# ---------------------------------------------------------------------------
# Basket composition -- how many distinct menu items per order, and pairing
# affinities so association-rule mining finds non-trivial structure. In a way, this
# is basically just saying that orders with 1 or 2 items are more common than
# orders with 3 or 4 items.
# ---------------------------------------------------------------------------
ITEMS_PER_ORDER_WEIGHTS = {1: 0.35, 2: 0.40, 3: 0.18, 4: 0.07}

# Probability that, given a basket already containing an item from a group
# with a defined pairing affinity (below), the *next* item is drawn
# specifically from the paired target category rather than the full menu --
# this is what gives association-rule mining real signal to find.
PAIR_TARGET_PROBABILITY = 0.6

# When a drink from these groups is in the basket, bump the chance of also
# adding a pastry/snack or a bagel sandwich -- mirrors the original's
# "espresso drink -> pastry" and "other drinks -> bagel sandwich" rules.
PAIRING_BOOST = {
    ("Hot Espresso Drinks", "Pastries/Snacks"): 2.5,
    ("Iced Espresso Drinks", "Pastries/Snacks"): 2.2,
    ("Other Drinks", "Bagel Sandwiches"): 2.8,
    ("Hot Coffee", "Bagels and Sandwiches"): 1.8,
    ("Iced Coffee", "Bagels and Sandwiches"): 1.6,
}
# Used to seed the random number generator for reproducibility of the synthetic data.
RANDOM_SEED = 20250820
