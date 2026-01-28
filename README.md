# Olist E-commerce ETL Pipeline

A Python-based ETL (Extract, Transform, Load) pipeline for processing Olist e-commerce data into a dimensional data warehouse model.

## Overview

This ETL pipeline processes Brazilian e-commerce data from Olist, transforming raw CSV files into a star schema data warehouse with fact and dimension tables stored in PostgreSQL.

## Project Structure

```
etl/
├── pipeline.py                 # Main orchestration script
├── config/
│   └── settings.py            # Configuration (DB connection, paths)
├── data/
│   └── raw/                   # Source CSV files
│       ├── olist_customers_dataset.csv
│       ├── olist_order_items_dataset.csv
│       ├── olist_order_payments_dataset.csv
│       ├── olist_orders_dataset.csv
│       ├── olist_products_dataset.csv
│       └── olist_sellers_dataset.csv
├── etl/
│   ├── extract.py             # Data extraction from CSV files
│   ├── transform.py           # Data transformation and metrics
│   └── load.py                # Load data to PostgreSQL
└── notifications/
    └── slack.py               # Slack notifications
```

## Data Engineering Steps

### 1. Extract
**Location**: `etl/extract.py`

Reads raw CSV files from the `data/raw/` directory:
- Customer data
- Order data
- Order items
- Payment information
- Product catalog
- Seller information

Returns pandas DataFrames for downstream processing.

### 2. Transform
**Location**: `etl/transform.py`

**Date Conversions:**
- Converts `order_purchase_timestamp` to datetime
- Converts `order_delivered_customer_date` to datetime

**Data Merging:**
Joins multiple tables on common keys:
- Items → Orders (on `order_id`)
- Orders → Customers (on `customer_id`)
- Orders → Payments (on `order_id`)
- Items → Products (on `product_id`)
- Items → Sellers (on `seller_id`)

**Calculated Metrics:**
- `total_value` = price + freight_value
- `delivery_days` = delivery date - purchase date (in days)
- `items_count` = number of items per order
- `on_time` = boolean flag (delivery ≤ 7 days)
- `profit_margin` = payment_value - total_value

**Output Tables:**
- `fact_orders` - Fact table with order metrics and foreign keys
- `dim_dates` - Date dimension table with time-series data

### 3. Load
**Location**: `etl/load.py`

Loads transformed data into PostgreSQL database:
- Uses SQLAlchemy engine for database connection
- Replaces existing tables with new data
- Target tables: `fact_orders` and `dim_dates`

### 4. Notifications
**Location**: `notifications/slack.py`

Sends pipeline status notifications to Slack webhook on completion or failure.

## Setup

### Prerequisites
- Python 3.9+
- PostgreSQL database
- Virtual environment

### Installation

1. **Create and activate virtual environment:**
```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables:**
Create a `.env` file in the project root:
```bash
SLACK_WEBHOOK_URL=your_slack_webhook_url_here
```

4. **Configure database:**
Edit `config/settings.py` if needed to update the database connection:
```python
DB_URL = "postgresql://user:password@localhost:5432/database_name"
```

5. **Ensure PostgreSQL is running:**
```bash
# macOS with Homebrew
brew services start postgresql

# Or check if already running
psql -U postgres -c "SELECT version();"
```

## Running the Pipeline

### Full Pipeline Execution
```bash
python pipeline.py
```

The pipeline will:
1. Extract data from CSV files
2. Transform and calculate metrics
3. Load to PostgreSQL
4. Send Slack notification on completion

### Expected Output
```
2026-01-28 10:30:00 - INFO - ETL started
2026-01-28 10:30:15 - INFO - ETL finished
✅ Olist ETL pipeline completed successfully
```

## Testing

### 1. Test Data Extraction
```python
from etl.extract import extract_data

customers, orders, items, payments, products, sellers = extract_data()
print(f"Customers: {len(customers)} rows")
print(f"Orders: {len(orders)} rows")
print(f"Items: {len(items)} rows")
```

### 2. Test Data Transformation
```python
from etl.extract import extract_data
from etl.transform import transform_data

customers, orders, items, payments, products, sellers = extract_data()
fact_orders, dim_dates = transform_data(customers, orders, items, payments, products, sellers)

print(f"Fact Orders: {len(fact_orders)} rows")
print(f"Dimension Dates: {len(dim_dates)} rows")
print(fact_orders.head())
```

### 3. Test Database Connection
```python
from sqlalchemy import create_engine
from config.settings import DB_URL

engine = create_engine(DB_URL)
with engine.connect() as conn:
    result = conn.execute("SELECT 1")
    print("Database connection successful!")
```

### 4. Verify Loaded Data
```python
import pandas as pd
from sqlalchemy import create_engine
from config.settings import DB_URL

engine = create_engine(DB_URL)
fact_orders = pd.read_sql("SELECT * FROM fact_orders LIMIT 10", engine)
dim_dates = pd.read_sql("SELECT * FROM dim_dates LIMIT 10", engine)

print(fact_orders)
print(dim_dates)
```

### 5. Test Individual Components
```bash
# Test extract only
python -c "from etl.extract import extract_data; data = extract_data(); print('Extract OK')"

# Test Slack notification
python -c "from notifications.slack import send_slack_message; send_slack_message('Test message')"
```

### 6. Run with Error Handling
```bash
python pipeline.py && echo "Pipeline completed successfully" || echo "Pipeline failed"
```

## Troubleshooting

### Common Issues

**ModuleNotFoundError: No module named 'pandas'**
```bash
pip install pandas sqlalchemy psycopg2-binary requests
```

**Database connection error**
- Verify PostgreSQL is running
- Check credentials in `config/settings.py`
- Test connection: `psql -U postgres -d olist_dw`

**CSV file not found**
- Ensure CSV files are in `data/raw/` directory
- Check file names match exactly

**Date conversion errors**
- Already handled with `errors="coerce"` parameter
- Invalid dates will be converted to NaT (Not a Time)

## Data Warehouse Schema

### Fact Table: `fact_orders`
- `order_id`
- `customer_id`
- `seller_id`
- `product_id`
- `order_purchase_timestamp`
- `order_delivered_customer_date`
- `order_status`
- `payment_type`
- `payment_value`
- `total_value`
- `profit_margin`
- `delivery_days`
- `items_count`
- `on_time`
- Geographic dimensions (customer/seller city/state)
- `product_category_name`

### Dimension Table: `dim_dates`
Contains date-related attributes for time-series analysis.

## Next Steps

- Add data quality checks (null values, duplicates)
- Implement incremental loading instead of full refresh
- Add unit tests with pytest
- Schedule with Airflow or cron
- Add data validation and monitoring
- Implement logging to file
- Add retry logic for failed operations
