"""
Finekra API RPA for Finance - Daily Bank Report
-------------------------------------
When run, this script will:
1- Clean up old reports (older than 30 days) from the report directory.
2- Generate yesterday's bank transaction report in Excel format.
3- Send the report via email to specified recipients.
"""

import os
from datetime import datetime, timedelta
from send_mail import send_report_via_email
from daily_report import save_daily_report
from dotenv import load_dotenv 

load_dotenv()  # Load environment variables from .env file

REPORT_DIR = os.getenv("REPORT_DIR", "reports")


def ensure_report_dir():
    """If report directory does not exist, create it."""
    if not os.path.exists(REPORT_DIR):
        os.makedirs(REPORT_DIR)
        print(f"[INFO] '{REPORT_DIR}' klasörü oluşturuldu.")


def cleanup_old_reports():
    """Clean up Excel reports older than 30 days."""
    if not os.path.exists(REPORT_DIR):
        return
    
    cutoff_date = datetime.now() - timedelta(days=30) # 30 days ago
    deleted_count = 0
    
    for filename in os.listdir(REPORT_DIR):
        if filename.endswith('.xlsx'):
            file_path = os.path.join(REPORT_DIR, filename)
            try:
                # Check file creation time
                file_time = datetime.fromtimestamp(os.path.getctime(file_path)) # Get file creation time
                if file_time < cutoff_date: # If older than cutoff date
                    os.remove(file_path)
                    deleted_count += 1
                    print(f"[TEMIZLIK] Eski rapor silindi: {filename}")
            except Exception as e:
                print(f"[HATA] {filename} silinirken hata: {e}")
    
    if deleted_count > 0:
        print(f"[TEMIZLIK] {deleted_count} adet eski rapor silindi.")
    else:
        print("[TEMIZLIK] Silinecek eski rapor bulunamadı.")


def main():
    print("\nGünlük banka raporu başlatılıyor...\n")

    # 0- Cleanup old reports
    cleanup_old_reports()

    # 1- Save daily report (includes token, transactions, and Excel creation)
    report_path = save_daily_report()

    # 2- Send E-mail with the created report
    if report_path and os.path.exists(report_path):
        receiver_emails = ["bartu.leylek@control-ix.com", "finans@kontrolmatik.com"]
        send_report_via_email(receiver_emails, report_path)
        print("\nGünlük banka raporu tamamlandı ve e-posta ile gönderildi.\n")
    else:
        print("Rapor oluşturulamadı, e-posta gönderilemedi.")


if __name__ == "__main__":
    main()
