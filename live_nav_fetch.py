import os
import requests
import pandas as pd

RAW_DIR = "data/raw"
os.makedirs(RAW_DIR, exist_ok=True)

SCHEMES = {
    "hdfc_top_100_direct": "125497",
    "sbi_bluechip": "119551",
    "icici_bluechip": "120503",
    "nippon_large_cap": "118632",
    "axis_bluechip": "119092",
    "kotak_bluechip": "120841",
}

def fetch_and_save_nav(name: str, scheme_code: str) -> None:
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    print(f"Fetching {name} ({scheme_code})...")
    
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    payload = response.json()

    meta = payload.get("meta", {})
    nav_data = payload.get("data", [])

    df = pd.DataFrame(nav_data)
    if df.empty:
        print(f"  [WARNING] No NAV data returned for {name} ({scheme_code})")
        return

    # Add metadata columns for easier downstream joins
    df["scheme_code"] = meta.get("scheme_code", scheme_code)
    df["scheme_name"] = meta.get("scheme_name", name)
    df["fund_house"] = meta.get("fund_house", "")
    df["scheme_category"] = meta.get("scheme_category", "")

    output_path = os.path.join(RAW_DIR, f"live_nav_{scheme_code}_{name}.csv")
    df.to_csv(output_path, index=False)
    print(f"  [SAVED] {output_path} ({len(df)} rows)")

if __name__ == "__main__":
    for scheme_name, code in SCHEMES.items():
        try:
            fetch_and_save_nav(scheme_name, code)
        except Exception as e:
            print(f"  [ERROR] Failed to fetch {scheme_name} ({code}): {e}")
    print("\nLive NAV fetching complete.")