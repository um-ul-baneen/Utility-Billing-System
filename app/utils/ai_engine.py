import openai
import random
import os
from datetime import datetime, timedelta

# Set your OpenAI API key from environment variable
openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_notifications(user, bills):
    """
    Generate personalized notifications based on bill conditions and user info.
    """
    name = user['name'] if 'name' in user.keys() else 'User'
    predefined_notifications = [
        f"Dear {name}, thank you for your recent payment!",
        f"Dear {name}, scheduled maintenance will occur in your area next week.",
        f"Dear {name}, reminder: Update your contact information for important alerts.",
        f"Dear {name}, you have a new bill available in your account.",
        f"Dear {name}, your payment is being processed.",
        f"Dear {name}, congratulations! You have no outstanding bills.",
        f"Dear {name}, your account has been updated successfully.",
        f"Dear {name}, a new feature is now available in your dashboard.",
        f"Dear {name}, we have updated our privacy policy.",
        f"Dear {name}, refer a friend and get a discount on your next bill!",
        f"Dear {name}, your payment method was declined. Please update your details.",
        f"Dear {name}, you have received a payment receipt via email.",
        f"Dear {name}, your next bill will be generated on the 1st of next month.",
        f"Dear {name}, your service will be temporarily unavailable due to maintenance.",
        f"Dear {name}, you have earned a loyalty reward!",
        f"Dear {name}, your bill has been adjusted due to a recent correction.",
        f"Dear {name}, thank you for being a valued customer.",
        f"Dear {name}, your bill is ready to view online.",
        f"Dear {name}, contact support if you have any questions about your bill.",
        f"Dear {name}, keep your account secure by updating your password regularly.",
        f"Dear {name}, you can now pay your bills using our new mobile app.",
        f"Dear {name}, check out our energy-saving tips to reduce your next bill.",
        f"Dear {name}, your feedback helps us improve our services.",
        f"Dear {name}, you have been selected for a special offer. Check your dashboard.",
        f"Dear {name}, your last login was from a new device. If this wasn't you, contact support."
    ]
    due_soon_msg = "Dear {name}, your {bill_type} bill of Rs.{amount} is due on {due_date}. Please pay soon to avoid late fees."
    overdue_msg = "Dear {name}, your {bill_type} bill of Rs.{amount} was due on {due_date} and is now overdue. Please pay immediately to avoid disconnection."
    high_bill_msg = "Dear {name}, your {bill_type} bill of Rs.{amount} is higher than usual. Consider reducing your consumption: turn off unused appliances, fix leaks, and monitor your usage."
    notifications = []
    today = datetime.today().date()
    for bill in bills:
        amount = float(bill['amount']) if 'amount' in bill.keys() else 0
        bill_type = bill['bill_type'] if 'bill_type' in bill.keys() else "Utility"
        due_date_str = bill['due_date'] if 'due_date' in bill.keys() else None
        try:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date() if due_date_str else None
        except Exception:
            due_date = None
        if due_date:
            if due_date < today:
                notifications.append(overdue_msg.format(name=name, bill_type=bill_type, amount=amount, due_date=due_date_str))
            elif (due_date - today).days <= 3:
                notifications.append(due_soon_msg.format(name=name, bill_type=bill_type, amount=amount, due_date=due_date_str))
            elif amount > 10000:
                notifications.append(high_bill_msg.format(name=name, bill_type=bill_type, amount=amount, due_date=due_date_str))
            else:
                notifications.append(random.choice(predefined_notifications))
        else:
            notifications.append(random.choice(predefined_notifications))
    # Add more random personalized notifications to reach 20-25
    while len(notifications) < 25:
        notifications.append(random.choice(predefined_notifications))
    return notifications[:25]