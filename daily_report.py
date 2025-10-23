import pandas as pd
from datetime import datetime, timedelta
from auth import get_token
from transactions import get_transactions
import os
from dotenv import load_dotenv

load_dotenv()

REPORT_DIR = os.getenv("REPORT_DIR", "reports")

def save_daily_report():
    """
    Get token, fetch yesterday's transactions and save to Excel.
    1. Get token
    2. Get yesterday's transactions
    3. Save to Excel
    Returns the file path if successful, None if failed.
    """
    print("Günlük rapor oluşturma başlatıldı...")

    token = get_token()
    if not token:
        print("Token alınamadı.")
        return None

    transactions = get_transactions(token)
    if not transactions:
        print("Dünkü işlem bulunamadı.")
        return None

    os.makedirs(REPORT_DIR, exist_ok=True) # Ensure report directory exists

    # Yesterday's date for filename
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d") # timedelta(days=1) means 1 day ago .strftime formats the date
    filename = f"{yesterday}_BankaHareketleri.xlsx"
    filepath = os.path.join(REPORT_DIR, filename) # Full path to save the report

    # Form a DataFrame and save to Excel
    df = pd.DataFrame(transactions)
    df.to_excel(filepath, index=False) # index=False to avoid writing row numbers

    print(f"Rapor oluşturuldu: {filepath}")
    return filepath

if __name__ == "__main__":
    save_daily_report()
