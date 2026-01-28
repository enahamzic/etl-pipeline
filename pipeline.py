import logging
from etl.extract import extract_data
from etl.transform import transform_data
from etl.load import load_data
from notifications.slack import send_slack_message

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def run_pipeline():
    logging.info("ETL started")
    customers, orders, items, payments, products, sellers = extract_data()
    fact_orders, dim_dates = transform_data(customers, orders, items, payments, products, sellers)
    load_data(fact_orders, dim_dates)
    logging.info("ETL finished")

if __name__ == "__main__":
    try:
        run_pipeline()
        send_slack_message("✅ Olist ETL pipeline completed successfully")
    except Exception as e:
        send_slack_message(f"❌ ETL pipeline failed: {e}")
        raise
