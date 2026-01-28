from sqlalchemy import create_engine
from config.settings import DB_URL

def load_data(fact_orders, dim_dates):
    engine = create_engine(DB_URL)

    fact_orders.to_sql("fact_orders", engine, if_exists="replace", index=False)
    dim_dates.to_sql("dim_dates", engine, if_exists="replace", index=False)
