import requests
from config.settings import SLACK_WEBHOOK_URL

def send_slack_message(message):
    try:
        requests.post(SLACK_WEBHOOK_URL, json={"text": message})
    except Exception as e:
        print(f"Slack message failed: {e}")
