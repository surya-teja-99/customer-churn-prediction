"""Download the IBM Telco Customer Churn dataset.

Source: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
7,043 customers, 21 columns. If the download fails, the script exits with
an error instead of silently substituting data — see README.md.
"""
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv"
OUT = Path(__file__).resolve().parent.parent / "data" / "Telco-Customer-Churn.csv"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        print(f"Already present: {OUT} — skipping download (delete it to re-fetch).")
        return
    print(f"Downloading {URL} ...")
    urllib.request.urlretrieve(URL, OUT)
    print(f"Saved to {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
