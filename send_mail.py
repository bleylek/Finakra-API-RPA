import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

MAIL_USERNAME = os.getenv("MAIL_USERNAME")   
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")   

def send_report_via_email(receiver_emails, report_path):
    """
    This function sends an email with the daily bank report attached.
    :param receiver_emails: List of email addresses to send the report to.
    :param report_path: Path to the Excel report file to attach.
    """
    msg = EmailMessage()
    msg["Subject"] = "Finekra Günlük Banka Raporu"
    msg["From"] = MAIL_USERNAME
    msg["To"] = ", ".join(receiver_emails) # Multiple recipients that are joined by commas

    msg.set_content(
        "Merhaba,\n\nEk'te son günün otomatik oluşturulmuş banka hareketleri raporunu bulabilirsiniz.\n\nİyi çalışmalar,\nControlix"
    )

    # Attach the report file
    with open(report_path, "rb") as f: # rb means read binary. f is the file object
        file_data = f.read() # read the file data
        file_name = os.path.basename(report_path) # get the file name from the path
    msg.add_attachment(file_data, maintype="application", subtype="xlsx", filename=file_name)

    try:
        with smtplib.SMTP("smtp.office365.com", 587) as server:
            server.starttls()
            server.login(MAIL_USERNAME, MAIL_PASSWORD)
            server.send_message(msg)
            print(f"Rapor başarıyla gönderildi: {receiver_emails}")

    except Exception as e:
        print("E-posta gönderiminde hata oluştu:", e)
