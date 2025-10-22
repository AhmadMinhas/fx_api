from fastapi import FastAPI
import requests
import json
import time
from functools import lru_cache
from utils import calculate_summary

app = FastAPI()

FRANKFURTER_URL = "https://api.frankfurter.app"
FALLBACK_FILE = "data/sample_fx.json"


@app.get("/health")
def health():
    return {"status": "ok"}


#  Cached and retried fetcher
@lru_cache(maxsize=10)
def fetch_fx_data(start: str, end: str):
    """Fetch FX data from Frankfurter API with retry and fallback."""
    url = f"{FRANKFURTER_URL}/{start}..{end}?from=EUR&to=USD"
    retries = 3
    delay = 2

    for attempt in range(retries):
        try:
            print(f"Attempt {attempt + 1} fetching: {url}")
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"⚠️ Attempt {attempt + 1} failed: {e}")
            if attempt < retries - 1:
                time.sleep(delay)

    #  fallback to local file
    print(" All attempts failed — loading from local sample file.")
    with open(FALLBACK_FILE, "r") as f:
        return json.load(f)


@app.get("/summary")
def summary(start: str, end: str, breakdown: str = "day"):
    """Return FX rate summary for given date range."""
    data = fetch_fx_data(start, end)
    return calculate_summary(data, breakdown)
