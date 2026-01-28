import pandas as pd
from config.settings import RAW_DATA_PATH

def extract_data():
    customers = pd.read_csv(f"{RAW_DATA_PATH}/olist_customers_dataset.csv")
    orders = pd.read_csv(f"{RAW_DATA_PATH}/olist_orders_dataset.csv")
    items = pd.read_csv(f"{RAW_DATA_PATH}/olist_order_items_dataset.csv")
    payments = pd.read_csv(f"{RAW_DATA_PATH}/olist_order_payments_dataset.csv")
    products = pd.read_csv(f"{RAW_DATA_PATH}/olist_products_dataset.csv")
    sellers = pd.read_csv(f"{RAW_DATA_PATH}/olist_sellers_dataset.csv")

    return customers, orders, items, payments, products, sellers
