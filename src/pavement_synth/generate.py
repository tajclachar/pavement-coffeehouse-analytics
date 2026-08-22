"""Fabricates synthetic Toast-POS-style exports for Pavement Coffeehouse
(Toast is the point-of-sale software the coffeeshop used)

Produces three linked, month-by-month CSV exports -- Order Details, Item
Selection, and Item Modifier -- in the exact column layout of a real Toast
export, but every row (names, order ids, timestamps, dollar amounts) is
generated from the calibration parameters in calibration.py. No row here
was copied, scaled, or derived from any real transaction.

Run as a script:  python -m pavement_synth.generate
"""

# Necessary imports.
import csv
import random
from calendar import monthrange
from datetime import date, datetime, timedelta
from pathlib import Path

# Faker is used to generate fake names
from faker import Faker


from pavement_synth import calibration as cal
from pavement_synth.menu import (
    ADDON_MODIFIERS,
    BAGEL_VARIETIES,
    CHEESE_MODIFIERS,
    MENU_ITEMS,
    PROTEIN_MODIFIERS,
    SPREAD_MODIFIERS,
    MenuItem,
)

# The below essentially allows us to run these files regardless of where 
# they are in the file system, as long as the repo root is in the path.
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data" / "raw"

# ---------------------------------------------------------------------------
# Lists of the column names of the 3 different files that the coffeeshop provided
# ---------------------------------------------------------------------------
ORDER_DETAIL_COLUMNS = [
    "Location", "Order Id", "Order #", "Checks", "Opened", "# of Guests",
    "Tab Names", "Server", "Table", "Revenue Center", "Dining Area", "Service",
    "Dining Options", "Discount Amount", "Amount", "Tax", "Tip", "Gratuity",
    "Total", "Voided", "Paid", "Closed", "Duration (Opened to Paid)", "Order Source",
]
ITEM_SELECTION_COLUMNS = [
    "Order Id", "Order #", "Sent Date", "Dining Option", "Menu Item", "Menu Group",
    "Gross Price", "Discount", "Net Price", "Qty", "Tax", "Tab Name",
]
ITEM_MODIFIER_COLUMNS = [
    "Order #", "Sent Date", "Modifier", "Option Group Name", "Net Price", "Void?", "Void Reason",
]

# Location name of the coffeehouse and the tax rate.
LOCATION = "Pavement | Symphony"
TAX_RATE = 0.07

# The below is a set used to check if an order is a bagel order or not.
BAGEL_BASE_ITEMS = {"Build Your Bagel", "Bagel with Cream Cheese"}
BAGEL_SANDWICH_GROUP = "Bagel Sandwiches"

# Assigning names to the different revenue sources that the coffeeshop used.
ONLINE_DINING_OPTION = "Pickup OO"
ONLINE_REVENUE_SOURCES = {"Online", "Toast Pickup App", "Branded Online Ordering", "Google", "Toast Local"}

MONTH_ABBR = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "June",
    7: "July", 8: "Aug", 9: "Sept", 10: "Oct", 11: "Nov", 12: "Dec",
}


# ---------------------------------------------------------------------------
# Small helper functions -- each one does one simple job.
# ---------------------------------------------------------------------------

# Inserting an integer between 1 and 12 (inclusive) returns the season that
# month is in (str)
def season_for_month(month_number: int) -> str:
    if month_number in (12, 1, 2):
        return "Winter"
    if month_number in (3, 4, 5):
        return "Spring"
    if month_number in (6, 7, 8):
        return "Summer"
    return "Fall"


def weighted_choice(rng: random.Random, weights: dict):
    """Randomly pick one key from a {key: weight} dictionary -- keys with a
    bigger weight are more likely to be picked. This is how the generator
    turns the "popularity" numbers in menu.py/calibration.py into actual
    random choices.

    This function basically just picks a random key from a dictionary.
    """
    options = list(weights.keys())
    option_weights = list(weights.values())
    picked_list = rng.choices(options, weights=option_weights, k=1)  # returns a list with 1 item
    return picked_list[0]


def format_datetime(dt: datetime) -> str:
    """Matches the real export's date format, e.g. "1/1/25 7:08 AM" -- note
    there's no leading zero on the month/day/hour, unlike a typical format.
    """
    hour_in_12_format = dt.hour % 12
    if hour_in_12_format == 0:
        hour_in_12_format = 12

    if dt.hour < 12:
        am_or_pm = "AM"
    else:
        am_or_pm = "PM"

    year_2_digit = dt.strftime("%y")
    return f"{dt.month}/{dt.day}/{year_2_digit} {hour_in_12_format}:{dt.minute:02d} {am_or_pm}"


def format_duration(total_seconds: int) -> str:
    """Turns a number of seconds into "HH:MM:SS" format, e.g. 522 -> "00:08:42"."""
    total_seconds = max(0, total_seconds)
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def format_money(amount: float) -> str:
    # Returns the amount as a string with 2 decimal places, e.g. 3.5 -> "3.50"
    return f"{amount:.2f}"


def format_tax(amount: float) -> str:
    # Returns the amount as a string with 8 decimal places, e.g. 0.12345678 -> "0.12345678"
    return f"{amount:.8f}"


# ---------------------------------------------------------------------------
# Fake people
# ---------------------------------------------------------------------------

class StaffDirectory:
    """A small, fixed pool of fake employees, so the same "server" names
    recur across the dataset, the way a real staff roster would."""

    # init is used to carry and store the fake names that are generated by 
    # the Faker library. The size of the staff directory can be adjusted by 
    # changing the size parameter.
    def __init__(self, fake: Faker, size: int = 10):
        self.names = []
        for _ in range(size):
            self.names.append(fake.name())

    # This just chooses a random name from the list of staff we created. 
    def random_server(self, rng: random.Random) -> str:
        return rng.choice(self.names)


def make_courier_tab(rng: random.Random, fake: Faker, dining_option: str) -> str:
    """Builds a fake delivery-courier-style name, like the real export's
    "  UBER4DEB0 Ashley Y.  " or "DD 03529b4f Carolyn L"."""
    first_name = fake.first_name()
    last_initial = fake.last_name()[0]

    if dining_option == "UberEats Delivery":
        token = "".join(rng.choices("0123456789ABCDEF", k=5))
        return f"  UBER{token} {first_name} {last_initial}.  "

    # DoorDash-style tab name
    token = "".join(rng.choices("0123456789abcdef", k=8))
    if rng.random() < 0.4:
        return f"DD {token} PickUp-{first_name} {last_initial}"
    return f"DD {token} {first_name} {last_initial}"


# ---------------------------------------------------------------------------
# Building a "basket" of menu items for one order
# ---------------------------------------------------------------------------

def group_items_by_category() -> dict:
    """Returns {menu_group: [MenuItem, MenuItem, ...]} so we can quickly grab
    "all the Pastries" or "all the Bagels" when building a paired basket."""
    items_by_group = {}
    for item in MENU_ITEMS:
        if item.menu_group not in items_by_group:
            items_by_group[item.menu_group] = []
        items_by_group[item.menu_group].append(item)
    return items_by_group


ITEMS_BY_GROUP = group_items_by_category()


def seasonal_weight(item: MenuItem, season: str) -> float:
    """This function takes an item and the current season, and returns
    how popular the item currently is."""
    if season == "Summer":
        multiplier = item.summer_multiplier
    elif season == "Winter":
        multiplier = item.winter_multiplier
    else:
        multiplier = 1.0
    return item.base_weight * multiplier


def all_menu_weights(season: str) -> list:
    """The seasonal weight of every item in MENU_ITEMS, in the same order
    used to make a weighted random pick across the whole menu."""
    weights = []
    for item in MENU_ITEMS:
        weights.append(seasonal_weight(item, season))
    return weights


def find_paired_categories(chosen_groups: set) -> list:
    """Looks at calibration.PAIRING_BOOST (a list of (from_category, to_category)
    pairs) and returns every to_category that pairs with something already
    in the basket."""
    target_groups = []
    for source_group, target_group in cal.PAIRING_BOOST:
        if source_group in chosen_groups:
            target_groups.append(target_group)
    return target_groups


def choose_basket(rng: random.Random, season: str) -> list:
    """Creates almos t asimulated order basket of 1-4 menu items which isn't random but rather
    based popularity and probability of being ordered together.

    The first item is drawn from the whole menu by seasonal popularity.
    Each additional item has a `PAIR_TARGET_PROBABILITY` chance of being
    drawn specifically from a category paired with something already in the
    basket (see calibration.PAIRING_BOOST), and otherwise falls back to the
    full menu. This deliberate, explicit affinity is what gives the
    downstream association-rule mining real (if fabricated) structure.
    """
    n_items = weighted_choice(rng, cal.ITEMS_PER_ORDER_WEIGHTS)
    menu_weights = all_menu_weights(season)

    first_item = rng.choices(MENU_ITEMS, weights=menu_weights, k=1)[0]
    basket = [first_item]
    chosen_groups = {first_item.menu_group}

    while len(basket) < n_items:
        target_groups = find_paired_categories(chosen_groups)

        if len(target_groups) > 0 and rng.random() < cal.PAIR_TARGET_PROBABILITY:
            # Draw specifically from a paired category.
            chosen_target_group = rng.choice(target_groups)
            candidates = ITEMS_BY_GROUP[chosen_target_group]
            candidate_weights = []
            for candidate in candidates:
                candidate_weights.append(seasonal_weight(candidate, season))
            picked_item = rng.choices(candidates, weights=candidate_weights, k=1)[0]
        else:
            # No pairing applies this round -- draw from the whole menu again.
            picked_item = rng.choices(MENU_ITEMS, weights=menu_weights, k=1)[0]

        basket.append(picked_item)
        chosen_groups.add(picked_item.menu_group)

    return basket


# ---------------------------------------------------------------------------
# Bagel modifiers (flavor, cheese, spread, protein, add-ons)
# ---------------------------------------------------------------------------

def bagel_variety_weights() -> dict:
    """BAGEL_VARIETIES is a list of (name, weight) tuples -- this turns it
    into the {name: weight} dictionary weighted_choice needs."""
    weights = {}
    for name, weight in BAGEL_VARIETIES:
        weights[name] = weight
    return weights


BAGEL_VARIETY_WEIGHTS = bagel_variety_weights()


def bagel_modifier_rows(rng: random.Random, sent_date_str: str, order_num: int) -> list:
    """One order's worth of bagel-related modifier rows: which variety, and
    optionally a cheese, a spread, a protein, and an add-on."""
    rows = []

    variety = weighted_choice(rng, BAGEL_VARIETY_WEIGHTS)
    rows.append([order_num, sent_date_str, variety, "Bagel Choice", format_money(0.0), "false", ""])

    if rng.random() < 0.5:
        cheese = rng.choice(CHEESE_MODIFIERS)
        if cheese == "no cheese":
            cheese_price = -2.50
        else:
            cheese_price = 0.0
        rows.append([order_num, sent_date_str, cheese, "Cheese", format_money(cheese_price), "false", ""])

    if rng.random() < 0.6:
        spread = rng.choice(SPREAD_MODIFIERS)
        rows.append([order_num, sent_date_str, spread, "Spread Choice", format_money(0.0), "false", ""])

    if rng.random() < 0.3:
        protein = rng.choice(PROTEIN_MODIFIERS)
        rows.append([order_num, sent_date_str, protein, "Protein", format_money(0.0), "false", ""])

    if rng.random() < 0.25:
        addon = rng.choice(ADDON_MODIFIERS)
        if addon == "garlic-herb aioli":
            addon_price = 0.25
        elif addon == "JUST egg":
            addon_price = 0.50
        else:
            addon_price = 0.0
        rows.append([order_num, sent_date_str, addon, "Add / Sub", format_money(addon_price), "false", ""])

    return rows


# ---------------------------------------------------------------------------
# One day's worth of orders
# ---------------------------------------------------------------------------

def pick_order_times(day: date, n_orders: int, rng: random.Random) -> list:
    """This function picks a random time for each order on a given day based on 
    the hourly weights in calibration.py. The times are returned as a sorted list of datetimes."""
    hours = list(cal.HOURLY_WEIGHTS.keys())
    hour_weights = list(cal.HOURLY_WEIGHTS.values())

    order_times = []
    for _ in range(n_orders):
        hour = rng.choices(hours, weights=hour_weights, k=1)[0]
        minute = rng.randint(0, 59)
        order_times.append(datetime(day.year, day.month, day.day, hour, minute))

    order_times.sort()
    return order_times


def pick_channel_details(rng: random.Random, fake: Faker, staff: StaffDirectory, source: str):
    """Works out the dining option, server name, tab/customer name, and
    revenue-center label for one order, based on which channel it came
    through (in-store, third-party delivery API, or Toast's own online
    ordering). Returns them as a tuple in that order.
    """
    if source == cal.IN_STORE_SOURCE:
        if rng.random() < 0.7:
            dining_option = "Cafe To Go"
        else:
            dining_option = "Dine In"
        server = staff.random_server(rng)
        if rng.random() < 0.6:
            tab_name = fake.first_name()
        else:
            tab_name = fake.name()
        revenue_center = "None"

    elif source == cal.API_SOURCE:
        dining_option = weighted_choice(rng, cal.API_DINING_OPTIONS)
        server = "Online _"
        tab_name = make_courier_tab(rng, fake, dining_option)
        revenue_center = "None"

    else:
        dining_option = ONLINE_DINING_OPTION
        server = "Online _"
        tab_name = fake.name()
        if source in ONLINE_REVENUE_SOURCES:
            revenue_center = "Online"
        else:
            revenue_center = "None"

    return dining_option, server, tab_name, revenue_center


def build_one_order(rng: random.Random, fake: Faker, staff: StaffDirectory, season: str,
                     order_id: int, order_num: int, opened_dt: datetime):
    """Builds every row for one order: one Order Details row, one Item
    Selection row per basket item, and any bagel modifier rows those items
    need. Returns (order_details_row, list_of_selection_rows, list_of_modifier_rows).
    """
    source = weighted_choice(rng, cal.ORDER_SOURCE_WEIGHTS)
    is_in_store = source == cal.IN_STORE_SOURCE
    dining_option, server, tab_name, revenue_center = pick_channel_details(rng, fake, staff, source)

    basket = choose_basket(rng, season)
    order_is_discounted = rng.random() < cal.DISCOUNT_PROBABILITY

    selection_rows = []
    modifier_rows = []
    net_total = 0.0
    tax_total = 0.0
    discount_total = 0.0

    for item in basket:
        is_multi_buy_category = item.menu == "Retail" or item.menu_group == "Other Drinks"
        if is_multi_buy_category and rng.random() < 0.08:
            qty = 2
        else:
            qty = 1

        gross_price = item.price * qty
        if order_is_discounted:
            discount = round(gross_price * rng.uniform(0.1, 0.3), 2)
        else:
            discount = 0.0
        net_price = round(gross_price - discount, 2)
        tax = round(net_price * TAX_RATE, 8)

        net_total += net_price
        tax_total += tax
        discount_total += discount

        sent_dt = opened_dt + timedelta(seconds=rng.randint(0, 45))
        sent_dt_str = format_datetime(sent_dt)

        selection_rows.append([
            order_id, order_num, sent_dt_str, dining_option, item.name,
            item.menu_group, format_money(gross_price), format_money(discount),
            format_money(net_price), "1.0", format_tax(tax), tab_name,
        ])

        item_needs_bagel = item.name in BAGEL_BASE_ITEMS or item.menu_group == BAGEL_SANDWICH_GROUP
        if item_needs_bagel:
            for modifier_row in bagel_modifier_rows(rng, sent_dt_str, order_num):
                modifier_rows.append(modifier_row)

    tip = 0.0
    if is_in_store and rng.random() < 0.4:
        tip = round(net_total * rng.uniform(0.12, 0.22), 2)
    elif not is_in_store and rng.random() < 0.05:
        tip = round(net_total * rng.uniform(0.05, 0.10), 2)

    total = round(net_total + tax_total + tip, 2)
    is_voided = rng.random() < cal.VOID_PROBABILITY

    if is_in_store:
        duration_seconds = rng.randint(60, 900)
    else:
        duration_seconds = 0
    paid_dt = opened_dt + timedelta(seconds=duration_seconds)
    closed_dt = paid_dt

    order_details_row = [
        LOCATION, order_id, order_num, order_num, format_datetime(opened_dt), 1,
        tab_name, server, "", revenue_center, "", "", dining_option,
        format_money(discount_total), format_money(net_total), format_money(round(tax_total, 2)),
        format_money(tip), format_money(0.0), format_money(total),
        "true" if is_voided else "false", format_datetime(paid_dt), format_datetime(closed_dt),
        format_duration(duration_seconds), source,
    ]

    return order_details_row, selection_rows, modifier_rows


def generate_day(day: date, rng: random.Random, fake: Faker, staff: StaffDirectory, order_id_start: int):
    """Generates every order for one calendar day.

    Returns (order_rows, selection_rows, modifier_rows, next_order_id) --
    that last value is handed back in so the *next* day's orders keep
    counting up from where this day left off, instead of every day
    restarting at the same Order Id.
    """
    season = season_for_month(day.month)
    weekday_multiplier = cal.WEEKDAY_MULTIPLIER[day.weekday()]
    season_multiplier = cal.SEASON_ORDER_MULTIPLIER[season]
    daily_noise = rng.uniform(0.85, 1.15)
    n_orders = max(1, round(cal.BASE_ORDERS_PER_DAY * weekday_multiplier * season_multiplier * daily_noise))

    order_times = pick_order_times(day, n_orders, rng)

    order_rows = []
    selection_rows = []
    modifier_rows = []
    order_id = order_id_start

    order_num = 0
    for opened_dt in order_times:
        order_num += 1  # Order # resets to 1 each day, like the real export
        order_id += rng.randint(80, 400)

        order_row, item_rows, mod_rows = build_one_order(
            rng, fake, staff, season, order_id, order_num, opened_dt
        )
        order_rows.append(order_row)
        selection_rows.extend(item_rows)
        modifier_rows.extend(mod_rows)

    return order_rows, selection_rows, modifier_rows, order_id


# ---------------------------------------------------------------------------
# Writing CSV files and driving the whole month-by-month generation
# ---------------------------------------------------------------------------

def write_csv(path: Path, columns: list, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    output_file = open(path, "w", newline="", encoding="utf-8")
    writer = csv.writer(output_file)
    writer.writerow(columns)
    writer.writerows(rows)
    output_file.close()


def days_in_range(month_start: date, month_end: date) -> list:
    days = []
    current_day = month_start
    while current_day <= month_end:
        days.append(current_day)
        current_day += timedelta(days=1)
    return days


def generate_dataset(output_dir: Path = DATA_DIR, seed: int = cal.RANDOM_SEED) -> None:
    rng = random.Random(seed)
    fake = Faker()
    Faker.seed(seed)
    staff = StaffDirectory(fake)

    order_id_counter = 600_000_030_000_000_000

    year = cal.START_DATE.year
    month = cal.START_DATE.month
    while (year, month) <= (cal.END_DATE.year, cal.END_DATE.month):
        _, days_this_month = monthrange(year, month)
        month_start = date(year, month, 1)
        month_end = date(year, month, days_this_month)
        if month_start < cal.START_DATE:
            month_start = cal.START_DATE
        if month_end > cal.END_DATE:
            month_end = cal.END_DATE

        month_orders = []
        month_selections = []
        month_modifiers = []
        for day in days_in_range(month_start, month_end):
            day_orders, day_selections, day_modifiers, order_id_counter = generate_day(
                day, rng, fake, staff, order_id_counter
            )
            month_orders.extend(day_orders)
            month_selections.extend(day_selections)
            month_modifiers.extend(day_modifiers)

        label = f"{MONTH_ABBR[month]}{str(year)[2:]}"
        write_csv(output_dir / "order_details" / f"OrderDetails{label}.csv", ORDER_DETAIL_COLUMNS, month_orders)
        write_csv(output_dir / "item_selection" / f"ItemSelection{label}.csv", ITEM_SELECTION_COLUMNS, month_selections)
        write_csv(output_dir / "item_modifiers" / f"ItemModifier{label}.csv", ITEM_MODIFIER_COLUMNS, month_modifiers)
        print(f"Generated {label}: {len(month_orders)} orders, {len(month_selections)} line items, {len(month_modifiers)} modifiers")

        # advance to the next month
        month += 1
        if month > 12:
            month = 1
            year += 1


if __name__ == "__main__":
    generate_dataset()
