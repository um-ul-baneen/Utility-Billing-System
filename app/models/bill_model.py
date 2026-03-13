from app.utils.db import get_db

def get_user_bills(user_id):
    db = get_db()
    return db.execute('SELECT * FROM Bills WHERE user_id = ?', (user_id,)).fetchall()

def pay_bill(bill_id):
    db = get_db()
    db.execute('UPDATE Bills SET status = "Paid" WHERE bill_id = ?', (bill_id,))
    db.commit()

def get_due_bills():
    db = get_db()
    return db.execute('SELECT * FROM Bills WHERE status = "Unpaid"').fetchall()

def get_bill_by_id(bill_id):
    conn = get_db()
    bill = conn.execute("SELECT * FROM Bills WHERE bill_id = ?", (bill_id,)).fetchone()
    conn.close()
    return bill