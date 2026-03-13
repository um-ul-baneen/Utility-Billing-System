import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from app.utils.db import get_db
from app.utils.ai_engine import generate_notifications


# === CONFIG ===
import os
EMAIL_HOST = "smtp.gmail.com"
EMAIL_PORT = 587
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD")  # Set via environment variable

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------------------------------------
# Fetch Users and Their Bills
# ---------------------------------------
def fetch_users_for_notifications():
    conn = get_db()
    users = conn.execute('SELECT * FROM Users').fetchall()
    conn.close()
    return users

def fetch_user_bills(user_id):
    conn = get_db()
    bills = conn.execute('SELECT * FROM Bills WHERE user_id = ?', (user_id,)).fetchall()
    conn.close()
    return bills

# ---------------------------------------
# Send Email
# ---------------------------------------
def send_email_notifications(to_email, subject, message):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_HOST_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(message, 'plain'))

        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
            server.starttls()
            server.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
            server.sendmail(EMAIL_HOST_USER, to_email, msg.as_string())

        logger.info(f"Email sent to {to_email}")
        return True

    except Exception as e:
        logger.error(f"Email failed to {to_email}: {str(e)}")
        return False

# Optional alias for simpler usage
send_email = send_email_notifications

# ---------------------------------------
# Send Email with Attachment
# ---------------------------------------
def send_email_with_attachment(to_email, subject, message, attachment_bytes, filename):
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_HOST_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(message, 'plain'))

        # Attach PDF
        part = MIMEApplication(attachment_bytes, Name=filename)
        part['Content-Disposition'] = f'attachment; filename="{filename}"'
        msg.attach(part)

        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
            server.starttls()
            server.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
            server.sendmail(EMAIL_HOST_USER, to_email, msg.as_string())

        logger.info(f"Bill email sent to {to_email}")
        return True
    except Exception as e:
        logger.error(f"Failed to send bill email to {to_email}: {str(e)}")
        return False

# ---------------------------------------
# Notify Individual User with AI Messages
# ---------------------------------------
def notify_user(user):
    try:
        bills = fetch_user_bills(user['user_id'])
        notifications = generate_notifications(user, bills)
        for message in notifications:
            send_email_notifications(user['email'], "Utility Bill Notification", message)
        return True
    except Exception as e:
        logger.error(f"Notification failed for user {user['user_id']}: {str(e)}")
        return False

# ---------------------------------------
# Notify All Users
# ---------------------------------------
def notify_all_users():
    users = fetch_users_for_notifications()
    results = []

    for user in users:
        success = notify_user(user)
        results.append({
            "user_id": user['user_id'],
            "email": user['email'],
            "status": "Sent" if success else "Failed"
        })

    return results