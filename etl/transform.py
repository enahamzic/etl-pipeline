import pandas as pd

def transform_data(customers, orders, items, payments, products, sellers):
    # Convert dates
    orders["order_purchase_timestamp"] = pd.to_datetime(
        orders["order_purchase_timestamp"], errors="coerce"
    )
    orders["order_delivered_customer_date"] = pd.to_datetime(
        orders["order_delivered_customer_date"], errors="coerce"
    )

    # Merge tables
    df = (
        items
        .merge(orders, on="order_id")
        .merge(customers, on="customer_id")
        .merge(payments, on="order_id")
        .merge(products, on="product_id")
        .merge(sellers, on="seller_id")
    )

    # Metrics
    df["total_value"] = df["price"] + df["freight_value"]
    df["delivery_days"] = (df["order_delivered_customer_date"] - df["order_purchase_timestamp"]).dt.days
    df["items_count"] = df.groupby("order_id")["order_item_id"].transform("count")
    df["on_time"] = df["delivery_days"] <= 7  # arbitrary SLA example
    df["profit_margin"] = df["payment_value"] - df["total_value"]

    # Fact table
    fact_orders = df[[
        "order_id",
        "customer_id",
        "seller_id",
        "product_id",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_status",
        "payment_type",
        "payment_value",
        "total_value",
        "profit_margin",
        "delivery_days",
        "items_count",
        "on_time",
        "customer_city",
        "customer_state",
        "product_category_name",
        "seller_city",
        "seller_state"
    ]].drop_duplicates()

    # Dim dates table
    dim_dates = pd.DataFrame()
    dim_dates['date'] = pd.to_datetime(fact_orders['order_purchase_timestamp'].dt.date.unique())
    dim_dates['year'] = dim_dates['date'].dt.year
    dim_dates['month'] = dim_dates['date'].dt.month
    dim_dates['day'] = dim_dates['date'].dt.day
    dim_dates['quarter'] = dim_dates['date'].dt.quarter
    dim_dates['day_of_week'] = dim_dates['date'].dt.day_name()

    return fact_orders, dim_dates
