from datetime import datetime
from app.utils.db import get_db_connection

def create_bill(user_id, bill_type, amount, due_date):
    """
    Creates a new bill entry for the user.
    """
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO Bills (user_id, bill_type, amount, due_date, upload_date, status)
        VALUES (?, ?, ?, ?, CURRENT_DATE, "Unpaid")
    ''', (user_id, bill_type, amount, due_date))
    conn.commit()
    conn.close()

def get_all_bills(user_id):
    """
    Fetches all bills for a specific user.
    """
    conn = get_db_connection()
    bills = conn.execute('SELECT * FROM Bills WHERE user_id = ?', (user_id,)).fetchall()
    conn.close()
    return bills

def get_due_bills(user_id):
    """
    Fetches all unpaid bills that are due today or earlier for a specific user.
    """
    conn = get_db_connection()
    due_bills = conn.execute('''
        SELECT * FROM Bills
        WHERE user_id = ? AND status = "Unpaid" AND due_date <= ?
    ''', (user_id, datetime.now().date())).fetchall()
    conn.close()
    return due_bills

def mark_bill_as_paid(bill_id):
    """
    Marks a bill as paid.
    """
    conn = get_db_connection()
    conn.execute('UPDATE Bills SET status = "Paid" WHERE bill_id = ?', (bill_id,))
    conn.commit()
    conn.close()

def get_total_amount_due(user_id):
    """
    Returns the total amount due (sum of unpaid bills) for a specific user.
    """
    conn = get_db_connection()
    result = conn.execute('''
        SELECT SUM(amount) FROM Bills
        WHERE user_id = ? AND status = "Unpaid"
    ''', (user_id,)).fetchone()
    conn.close()
    return result[0] if result[0] else 0