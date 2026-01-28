import os
from dotenv import load_dotenv

load_dotenv()

RAW_DATA_PATH = "data/raw"

DB_URL = os.getenv("DB_URL")
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
