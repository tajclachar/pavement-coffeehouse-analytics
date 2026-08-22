"""Menu catalog for the synthetic Pavement Coffeehouse dataset.

This file contains the different menu items, their prices, and relative popularity weights. 
This data is later used to predict demand.
Item names, categories, and prices mirror a real neighborhood café's public
menu (what any customer sees when ordering), however, this is not proprietary
business data, unlike order volume, revenue mix, or customer identity, which
are fabricated elsewhere in this package. Every price here is an assumption
for realism, not a real observed Pavement price.
"""

# This is imported to write type hints like list[MenuItem].
from __future__ import annotations

from dataclasses import dataclass


# Here we use data class to define the structure of a menu item, which is then used to 
# create a list of all menu items with their respective attributes. Data class is also used
# as a blank form to autogenerate the setup code.
@dataclass(frozen=True)
class MenuItem:
    name: str
    menu_group: str  # e.g. "Espresso Drinks" -- matches Toast's "Menu Group"
    menu: str  # broad bucket -- matches Toast's "Menu" (Food / Hot Drinks / Cold Drinks / Retail)
    price: float
    # relative popularity weight, and how much it swings by season
    base_weight: float
    summer_multiplier: float = 1.0
    winter_multiplier: float = 1.0


# A list of all of the menu items that we have in this project. It's formatted
# in correspondence with the above.
MENU_ITEMS: list[MenuItem] = [
    # --- Hot espresso / coffee drinks ---
    MenuItem("Latte", "Hot Espresso Drinks", "Hot Drinks", 5.75, 10.0, 0.7, 1.3),
    MenuItem("Cappuccino", "Hot Espresso Drinks", "Hot Drinks", 5.50, 6.0, 0.7, 1.3),
    MenuItem("Mocha", "Hot Espresso Drinks", "Hot Drinks", 6.25, 5.5, 0.7, 1.4),
    MenuItem("Cortado", "Hot Espresso Drinks", "Hot Drinks", 5.00, 3.0, 0.8, 1.1),
    MenuItem("Spanish Latte", "Hot Espresso Drinks", "Hot Drinks", 6.25, 4.0, 0.7, 1.3),
    MenuItem("Maple Latte", "Hot Espresso Drinks", "Hot Drinks", 6.25, 3.0, 0.6, 1.5),
    MenuItem("Pumpkin Spice Latte", "Hot Espresso Drinks", "Hot Drinks", 6.50, 3.5, 0.3, 1.2),
    MenuItem("Cinnamon-Fig Latte", "Hot Espresso Drinks", "Hot Drinks", 6.50, 2.0, 0.5, 1.4),
    MenuItem("Eggnog Latte", "Hot Espresso Drinks", "Hot Drinks", 6.50, 1.5, 0.2, 1.8),
    MenuItem("Hot Coffee", "Hot Coffee", "Hot Drinks", 3.25, 8.0, 0.6, 1.3),
    MenuItem("Americano", "Hot Coffee", "Hot Drinks", 4.00, 5.0, 0.7, 1.2),
    MenuItem("Red Eye", "Hot Coffee", "Hot Drinks", 4.25, 2.5, 0.7, 1.2),
    MenuItem("Café au Lait", "Hot Coffee", "Hot Drinks", 4.25, 2.0, 0.7, 1.2),
    # --- Iced espresso / coffee drinks ---
    MenuItem("Iced Latte", "Iced Espresso Drinks", "Cold Drinks", 5.75, 9.0, 1.8, 0.4),
    MenuItem("Iced Mocha", "Iced Espresso Drinks", "Cold Drinks", 6.25, 4.0, 1.8, 0.4),
    MenuItem("Iced Maple Latte", "Iced Espresso Drinks", "Cold Drinks", 6.25, 2.5, 1.9, 0.3),
    MenuItem("Iced Spanish Latte", "Iced Espresso Drinks", "Cold Drinks", 6.25, 3.5, 1.8, 0.4),
    MenuItem("Iced Vanilla Latte", "Iced Espresso Drinks", "Cold Drinks", 6.25, 3.0, 1.8, 0.4),
    MenuItem("Iced Coffee", "Iced Coffee", "Cold Drinks", 3.75, 8.5, 1.9, 0.3),
    MenuItem("Iced Americano", "Iced Coffee", "Cold Drinks", 4.25, 4.5, 1.8, 0.4),
    MenuItem("Cold Brew", "Iced Coffee", "Cold Drinks", 4.50, 6.0, 2.0, 0.3),
    MenuItem("Iced Red Eye", "Iced Coffee", "Cold Drinks", 4.75, 1.5, 1.8, 0.3),
    # --- Tea / chai / matcha ---
    MenuItem("Chai Latte", "Matcha / Chai", "Hot Drinks", 5.50, 4.0, 0.8, 1.2),
    MenuItem("Iced Chai Latte", "Matcha / Chai", "Cold Drinks", 5.50, 2.5, 1.7, 0.4),
    MenuItem("Matcha Latte", "Matcha / Chai", "Hot Drinks", 5.75, 3.0, 0.9, 1.1),
    MenuItem("Iced Matcha Latte", "Matcha / Chai", "Cold Drinks", 5.75, 3.0, 1.7, 0.4),
    MenuItem("London Fog", "Tea / Tea Lattes", "Hot Drinks", 5.25, 1.5, 0.7, 1.2),
    MenuItem("Chamomile Tea", "Tea / Tea Lattes", "Hot Drinks", 3.50, 1.0, 0.8, 1.1),
    MenuItem("Earl Grey Tea", "Tea / Tea Lattes", "Hot Drinks", 3.50, 1.5, 0.8, 1.1),
    MenuItem("English Breakfast Tea", "Tea / Tea Lattes", "Hot Drinks", 3.50, 1.5, 0.8, 1.1),
    # --- Other drinks ---
    MenuItem("Hot Chocolate", "Other Drinks", "Hot Drinks", 4.50, 2.0, 0.4, 1.6),
    MenuItem("Apple Cider", "Other Drinks", "Hot Drinks", 4.25, 1.0, 0.3, 1.5),
    MenuItem("Bottled Water", "Other Drinks", "Cold Drinks", 2.50, 3.0, 1.2, 0.8),
    MenuItem("Orange Juice", "Other Drinks", "Cold Drinks", 4.25, 2.0, 1.1, 0.9),
    MenuItem("San Pellegrino", "Other Drinks", "Cold Drinks", 3.50, 1.5, 1.1, 0.9),
    MenuItem("Spindrift", "Other Drinks", "Cold Drinks", 3.25, 2.0, 1.2, 0.8),
    MenuItem("Culture Pop Kombucha", "Other Drinks", "Cold Drinks", 5.00, 1.5, 1.2, 0.8),
    MenuItem("Green Juice", "Other Drinks", "Cold Drinks", 6.50, 1.0, 1.2, 0.8),
    # --- Bagels (base item; variety comes from modifiers) ---
    MenuItem("Build Your Bagel", "Bagels and Sandwiches", "Food", 6.00, 14.0, 0.9, 1.1),
    MenuItem("Bagel with Cream Cheese", "Bagels and Sandwiches", "Food", 6.00, 10.0, 0.9, 1.1),
    # --- Bagel sandwiches (named menu items) ---
    MenuItem("Presto! Pesto!", "Bagel Sandwiches", "Food", 11.50, 5.0, 1.0, 1.0),
    MenuItem("Sunrise", "Bagel Sandwiches", "Food", 12.50, 5.5, 1.0, 1.0),
    MenuItem("Tequila Sunrise", "Bagel Sandwiches", "Food", 12.75, 3.0, 1.0, 1.0),
    MenuItem("Classic Turkey", "Bagel Sandwiches", "Food", 11.75, 4.5, 1.0, 1.0),
    MenuItem("Classic Lox", "Bagel Sandwiches", "Food", 13.50, 4.0, 1.0, 1.0),
    MenuItem("Egg & Cheese", "Bagel Sandwiches", "Food", 7.50, 6.0, 1.0, 1.0),
    MenuItem("Chicken Salad", "Bagel Sandwiches", "Food", 11.25, 2.5, 1.0, 1.0),
    MenuItem("BLT", "Bagel Sandwiches", "Food", 10.75, 3.0, 1.0, 1.0),
    MenuItem("Spicy Tempeh", "Bagel Sandwiches", "Food", 10.50, 2.0, 1.0, 1.0),
    MenuItem("Harper", "Bagel Sandwiches", "Food", 12.25, 2.0, 1.0, 1.0),
    MenuItem("Jackson Crook", "Bagel Sandwiches", "Food", 12.25, 1.8, 1.0, 1.0),
    MenuItem("Awakening", "Bagel Sandwiches", "Food", 11.00, 1.8, 1.0, 1.0),
    MenuItem("Beetdown", "Bagel Sandwiches", "Food", 10.25, 1.5, 1.0, 1.0),
    # --- Pastries / snacks ---
    MenuItem("Vegan Orange Spice Muffin", "Pastries/Snacks", "Food", 4.70, 3.0, 1.0, 1.0),
    MenuItem("Blueberry Muffin", "Pastries/Snacks", "Food", 4.50, 3.5, 1.0, 1.0),
    MenuItem("Croissant", "Pastries/Snacks", "Food", 4.25, 3.5, 1.0, 1.0),
    MenuItem("Pain au Chocolat", "Pastries/Snacks", "Food", 4.75, 3.0, 1.0, 1.0),
    MenuItem("Sticky Bun", "Pastries/Snacks", "Food", 5.25, 2.5, 1.0, 1.1),
    MenuItem("Brownie", "Pastries/Snacks", "Food", 4.00, 2.5, 1.0, 1.0),
    MenuItem("Chocolate Chip Cookie", "Pastries/Snacks", "Food", 3.50, 3.0, 1.0, 1.0),
    MenuItem("Scone", "Pastries/Snacks", "Food", 4.25, 2.0, 1.0, 1.0),
    MenuItem("Overnight Oats", "Pastries/Snacks", "Food", 6.50, 1.8, 1.2, 0.9),
    MenuItem("Yogurt Parfait", "Pastries/Snacks", "Food", 6.75, 1.8, 1.2, 0.9),
    MenuItem("Chia Pudding", "Pastries/Snacks", "Food", 6.25, 1.2, 1.2, 0.9),
    # --- Retail ---
    MenuItem("Single Origin Beans (Bag)", "Retail", "Retail", 18.00, 1.0, 1.0, 1.0),
    MenuItem("Seasonal Blend Beans (Bag)", "Retail", "Retail", 17.00, 0.8, 1.0, 1.1),
    MenuItem("Pavement Tote Bag", "Retail", "Retail", 15.00, 0.4, 1.0, 1.0),
    MenuItem("Gift Card", "Retail", "Retail", 25.00, 0.5, 1.0, 1.2),
]


# Bagel flavors and their relative popularity weight (same idea as
# base_weight on MenuItem, just for bagel choice instead of a whole item).
BAGEL_VARIETIES: list[tuple[str, float]] = [
    ("everything bagel", 10.0),
    ("plain bagel", 8.0),
    ("sesame bagel", 4.0),
    ("cinnamon raisin bagel", 3.5),
    ("rosemary-salt bagel", 4.5),
    ("jalapeno bagel", 2.5),
    ("multigrain bagel", 2.0),
    ("sourdough bread", 3.0),
    ("gluten free bagel", 1.5),
]

# Each list below is the set of choices for one modifier category on a
# bagel order (pick one cheese, one spread, one protein, one add-on) --
# used in generate.py to build a realistic bagel order.
CHEESE_MODIFIERS = ["no cheese", "cheddar cheese", "american cheese", "swiss cheese", "SUB vegan cheese"]
SPREAD_MODIFIERS = ["plain CC", "veggie CC", "garlic & chive cream cheese", "veggie tofu spread", "no spread"]
PROTEIN_MODIFIERS = ["bacon", "tempeh", "turkey", "no protein"]
ADDON_MODIFIERS = ["garlic-herb aioli", "JUST egg", "extra-hot", "Toasted", "Double toasted please"]
