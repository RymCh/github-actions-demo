import pandas as pd

# Filtrage des articles chers


def filter_expensive_items(df, min_price):
    return df[df["price"] >= min_price]


# Jointure
def join_dataframes(df_left, df_right, join_key, join_type="left"):
    return df_left.join(df_right.set_index(join_key), on=join_key, how=join_type)


# Filtrer les delivered items:


def filter_delivered_orders(df_orders):
    return df_orders[df_orders["order_status"] == "delivered"]


def calculate_monthly_sales(df_orders, df_orders_items):
    joined_df = join_dataframes(
        filter_delivered_orders(df_orders), df_orders_items, "order_id", "inner"
    )
    joined_df["month"] = pd.to_datetime(
        joined_df["order_purchase_timestamp"]
    ).dt.to_period("M")
    return joined_df.groupby(["month"])["price"].sum()


# sum et group by
