"""Market-basket / association-rule mining over the item-selection export.

Groups each order into a "basket" of menu categories (see
features.categorize_menu_item) and runs Apriori + association-rule mining
(via mlxtend) to surface item pairings worth bundling or promoting.
"""

import pandas as pd
import polars as pl
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

from pavement_analytics.features import categorize_menu_item


def build_baskets(selection_df: pl.DataFrame) -> list:
    """One basket per order, listing the menu category of every line item.

    Groups by order_id (globally unique) rather than the original project's
    sent_date + order# workaround -- that trick existed because Toast's
    Order # resets daily and isn't unique on its own, but order_id already
    is, so it's a more direct join key here.
    """
    # Runs categorize_menu_item(...) on every row's "menu_item" value, and
    # stores the result in a new "menu_category" column.
    df = selection_df.with_columns(
        pl.col("menu_item").map_elements(categorize_menu_item, return_dtype=pl.Utf8).alias("menu_category")
    )

    transactions = (
        df.group_by("order_id")
        .agg(pl.col("menu_category").alias("items"))
        .to_pandas()
    )
    return transactions["items"].tolist()


def add_rule_pair_column(rules: pd.DataFrame) -> pd.DataFrame:
    """Adds a "rule_pair" column: the items in this rule, sorted, so that
    "A -> B" and "B -> A" both produce the same pair -- used below to drop
    duplicate rules that just point in opposite directions."""
    rule_pairs = []
    for _, row in rules.iterrows():
        items_in_rule = set(row["antecedents"]) | set(row["consequents"])
        rule_pairs.append(tuple(sorted(items_in_rule)))
    rules["rule_pair"] = rule_pairs
    return rules


def add_readable_columns(rules: pd.DataFrame) -> pd.DataFrame:
    """mlxtend stores antecedents/consequents as frozensets, which don't
    print nicely -- this converts them to plain tuples and builds a
    human-readable "A, B -> C" description column."""
    antecedent_tuples = []
    consequent_tuples = []
    rule_descriptions = []

    for _, row in rules.iterrows():
        antecedents = tuple(row["antecedents"])
        consequents = tuple(row["consequents"])
        antecedent_tuples.append(antecedents)
        consequent_tuples.append(consequents)
        rule_descriptions.append(", ".join(antecedents) + " -> " + ", ".join(consequents))

    rules["antecedents"] = antecedent_tuples
    rules["consequents"] = consequent_tuples
    rules["rule"] = rule_descriptions
    return rules


def mine_rules(baskets: list, min_support: float = 0.01, min_lift: float = 1.0) -> pd.DataFrame:
    """Run Apriori + association-rule mining, deduplicated by item pair,
    keeping the highest-lift direction of each rule."""
    encoder = TransactionEncoder()
    encoded = encoder.fit(baskets).transform(baskets)
    basket_df = pd.DataFrame(encoded, columns=encoder.columns_)

    frequent_itemsets = apriori(basket_df, min_support=min_support, use_colnames=True)
    if frequent_itemsets.empty:
        return pd.DataFrame(columns=["antecedents", "consequents", "support", "confidence", "lift", "rule"])

    rules = association_rules(frequent_itemsets, metric="lift", min_threshold=min_lift)
    rules = add_rule_pair_column(rules)
    rules = rules.sort_values("lift", ascending=False).drop_duplicates(subset="rule_pair")
    rules = add_readable_columns(rules)
    return rules.sort_values("lift", ascending=False)
