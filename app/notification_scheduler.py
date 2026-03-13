from apscheduler.schedulers.background import BackgroundScheduler
from app.utils.db import get_db
from app.utils.ai_engine import generate_notifications
from app.services.notification_service import send_email

def send_notifications_to_all_users():
    conn = get_db()
    users = conn.execute('SELECT * FROM Users').fetchall()
    for user in users:
        bills = conn.execute('SELECT * FROM Bills WHERE user_id = ?', (user['user_id'],)).fetchall()
        notifications = generate_notifications(user, bills)
        subject = "Your Latest Notifications"
        message = "\n\n".join(notifications)
        send_email(user['email'], subject, message)

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(send_notifications_to_all_users, 'interval', minutes=15)
    scheduler.start()