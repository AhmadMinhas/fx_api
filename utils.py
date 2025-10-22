import time
import requests
import json
from functools import lru_cache


FRANKFURTER_URL = "https://api.frankfurter.app"
FALLBACK_FILE = "data/sample_fx.json"


#  Retry wrapper
def fetch_with_retry(url, retries=3, delay=2):
    """Try fetching the API up to `retries` times before falling back."""
    for attempt in range(retries):
        try:
            print(f"Attempt {attempt + 1} to fetch: {url}")
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"⚠️ Attempt {attempt + 1} failed: {e}")
            if attempt < retries - 1:
                time.sleep(delay)
    # all retries failed
    print("❌ Falling back to local sample data")
    with open(FALLBACK_FILE, "r") as f:
        return json.load(f)


#  Cached version
@lru_cache(maxsize=10)
def get_fx_data(start: str, end: str):
    """Fetch data from API or cache results."""
    url = f"{FRANKFURTER_URL}/{start}..{end}?from=EUR&to=USD"
    return fetch_with_retry(url)


def calculate_summary(data, breakdown="day"):
    rates = data.get("rates", {})
    if not rates:
        return {"error": "No rates data"}

    # Sort dates and extract rate values
    dates = sorted(rates.keys())
    values = [list(rates[d].values())[0] for d in dates]

    # Prepare daily changes
    daily = []
    for i, date in enumerate(dates):
        rate = values[i]
        prev_rate = values[i - 1] if i > 0 else rate
        pct_change = ((rate - prev_rate) / prev_rate * 100) if prev_rate != 0 else 0
        daily.append({
            "date": date,
            "rate": rate,
            "pct_change": round(pct_change, 3)
        })

    # Compute summary stats
    start_rate = values[0]
    end_rate = values[-1]
    total_change = ((end_rate - start_rate) / start_rate * 100) if start_rate != 0 else 0
    mean_rate = sum(values) / len(values)

    result = {
        "start_rate": start_rate,
        "end_rate": end_rate,
        "total_pct_change": round(total_change, 3),
        "mean_rate": round(mean_rate, 3)
    }

    if breakdown == "day":
        result["daily"] = daily

    return result


