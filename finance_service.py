import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("FINNHUB_API_KEY")

def get_market_news():
    url = f"https://finnhub.io/api/v1/news?category=general&token={API_KEY}"

    response = requests.get(url, timeout=10)
    data = response.json()

    return data[:8]