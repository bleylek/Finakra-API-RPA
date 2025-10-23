import requests
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
import os
from auth import get_token

load_dotenv()

# API Endpoints from environment variables
TRANSACTIONS_URL = os.getenv("ACCOUNT_TRANSACTION_URL")
TENANT_ACCOUNT_URL = os.getenv("TENANT_ACCOUNT_URL")

# Keywords for categorization
CATEGORY_KEYWORDS = {
    "BANKA MASRAFLARI": ["eft ücreti", "havale ücreti", "swift masrafı", "akreditif masrafı", "çek karnesi"],
    "BLOKE": ["bloke"],
    "CEZA ÖDEMELERİ": ["trafik cezası", "icra", "icra dairesi"],
    "FON": ["temdit"],
    "GRUP FİRMA ÖDEMELERİ": ["progresiva", "pomega", "emek elektrik", "mcfly", "joule", "kmt"],
    "KREDİ KARTI": ["kredi kartı"],
    "KREDİ KOMİSYONU": ["kredi komisyonu"],
    "KREDİ KULLANIMI": ["murabaha"],
    "KREDİ MASRAFLARI": ["kredi masraf"],
    "KREDİ ÖDEMELERİ": ["müşteri", "ek no", "taksit"],
    "MÜŞTERİ TAHSİLAT": ["gelen bedel", "tahsilat", "ft ödemesi", "fast ödemesi", "fast", "gelen"],
    "MAAŞ": ["maaş"],
    "NAKİT ÇEKİM": ["nakit çekim"],
    "PERSONEL AVANS": ["iş avansı", "masraf ödemesi", "iş avansi", "avans"],
    "SGK": ["sgk", "sicil no"],
    "TALİMATLI FATURA ÖDEMELERİ": ["hgs", "plaka"],
    "TEDARİKÇİ CARİ ÖDEMESİ": ["km-"],  # proje kodları "KM-" ile başlar
    "TEMİNAT MEKTUBU KOMİSYONLARI": ["gayrinakdi", "mektup"],
    "VİRMAN": ["virman"],
    "VERGİ": ["vergi"],
    "NET FAİZ": ["mevduat faiz", "stopaj", "int "],
    "SİGORTA": ["sigorta", "hermes", "euler", "prim ödemesi"],
    "ARAÇ GİDERLERİ": ["araç", "bakim", "bakım", "otomotiv"],
    "BİLİŞİM": ["kontrolmatik yillik", "yıllık ödeme", "final bilgi", "bilgi hizmetleri"]
}


def categorize_transaction(description: str) -> str: 
    """Açıklamaya göre kategori belirler."""
    if not description:
        return "Diğer"

    desc_lower = description.lower()
    
    # First, try to match predefined keywords in other words categories
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in desc_lower:
                return category
    
    # If no match found, use specific rules
    
    # Operations related to checks
    if "çek" in desc_lower or "check" in desc_lower:
        return "BANKA MASRAFLARI"
    
    # Operations related to EFT/Transfer - could be customer collection
    if ("eft" in desc_lower or "havale" in desc_lower) and any(word in desc_lower for word in ["gelen", "alınan", "tahsilat"]):
        return "MÜŞTERİ TAHSİLAT"
    
    # Operations related to EFT/Transfer - could be supplier payment
    if "eft" in desc_lower or "havale" in desc_lower:
        return "TEDARİKÇİ CARİ ÖDEMESİ"
    
    return "Diğer"

# Function to fetch account IBANs
def fetch_accounts(token):
    """Get all accounts from TenantAccount endpoint (IBAN list)."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    try:
        response = requests.get(TENANT_ACCOUNT_URL, headers=headers)
        response.raise_for_status() # Raise error for bad status codes
        accounts = response.json().get("value", []) # Get list of accounts

        accounts_map = {} # Map of account ID to IBAN
        for acc in accounts:
            acc_id = acc.get("id")
            iban = acc.get("iban") or acc.get("accountNumber") or acc.get("accountNumberWithoutSuffix")
            if acc_id and iban: # Only add if both ID and IBAN exist
                accounts_map[acc_id] = iban # Map account ID to IBAN
        print(f"[DEBUG] {len(accounts_map)} hesap IBAN bilgisi alındı.")
        return accounts_map

    except Exception as e:
        print("[HATA] TenantAccount verileri alınamadı:", e)
        return {}


def get_transactions(token):
    """Only fetch yesterday's transactions from the AccountTransaction endpoint."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Yesterday's date range in UTC
    tz_tr = timezone(timedelta(hours=3)) # Turkey Time UTC+3
    yesterday = datetime.now(tz_tr) - timedelta(days=1)
    start_tr = yesterday.replace(hour=0, minute=0, second=0, microsecond=0) # Start of yesterday
    end_tr = yesterday.replace(hour=23, minute=59, second=59, microsecond=0) # End of yesterday

    start_utc = start_tr.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") # Convert to UTC string
    end_utc = end_tr.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") # Convert to UTC string

    print(f"[DEBUG] Türkiye Saati: {start_tr} → {end_tr}")
    print(f"[DEBUG] UTC Filtre: {start_utc} → {end_utc}")

    url = f"{TRANSACTIONS_URL}?$filter=date(TransactionDateValue) ge {start_utc} and date(TransactionDateValue) le {end_utc}"
    print(f"[DEBUG] İstek URL: {url}")

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        data = response.json()
        txs = data.get("value", [])
        print(f"{len(txs)} adet işlem bulundu (yalnızca dünün işlemleri).")

        accounts_map = fetch_accounts(token) # Fetch account IBANs
        transactions = []

        # Process each transaction and get required fields 
        for tx in txs:
            tenant_id = tx.get("tenantAccountId")
            iban = (
                tx.get("tenantIban") or
                tx.get("ibanOrAccountNumber") or
                accounts_map.get(tenant_id, "")
            )

            description = tx.get("description", "") or tx.get("erpDescription", "")
            kategori = categorize_transaction(description)

            transactions.append({
                "Tarih": tx.get("transactionSeperateDate", "")[:10],
                "Tutar": tx.get("amountString", ""),
                "PB": tx.get("currency", ""),
                "Açıklama": description,
                "Banka": tx.get("tenantBankName", "") or tx.get("bankName", ""),
                "Hesap": iban,
                "Kategori": kategori
            })

        # Example print first 5 transactions for debugging
        print("\nÖrnek İşlemler:")
        for t in transactions[:5]:
            print(f"- {t['Tarih']} | {t['Banka']} | {t['Tutar']} | {t['Kategori']} | {t['Açıklama'][:40]}...")

        return transactions

    except requests.exceptions.RequestException as e:
        print("API isteğinde hata:", e)
        if hasattr(e, "response") and e.response is not None:
            print("Yanıt:", e.response.text)
        return None


if __name__ == "__main__":
    token = get_token()
    if token:
        get_transactions(token)
    else:
        print("Token alınamadı, işlem iptal edildi.")
