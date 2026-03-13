from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.utils.db import get_db
from app.services.notification_service import send_email_notifications
from datetime import date

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Basic hardcoded admin check (can be improved later)
        if username == 'admin' and password == 'admin123':
            # Store login session (optional)
            return redirect(url_for('admin.admin_dashboard'))
        else:
            flash('Invalid credentials', 'error')

    return render_template('admin_login.html')

@admin_bp.route('/admin_dashboard', methods=['GET', 'POST'])
def admin_dashboard():
    db = get_db()
    users = []
    bills = []

    if request.method == 'POST':
        search_term = request.form.get('search_term')
        if search_term:
            # Try searching by ID (numeric) or name (text)
            if search_term.isdigit():
                users = db.execute("SELECT * FROM Users WHERE user_id = ?", (search_term,)).fetchall()
            else:
                users = db.execute("SELECT * FROM Users WHERE name LIKE ?", (f"%{search_term}%",)).fetchall()

            if users:
                user_ids = tuple(user['user_id'] for user in users)
                # Use tuple formatting for SQL IN clause
                if len(user_ids) == 1:
                    bills = db.execute("SELECT * FROM Bills WHERE user_id = ?", (user_ids[0],)).fetchall()
                else:
                    query = f"SELECT * FROM Bills WHERE user_id IN ({','.join('?' for _ in user_ids)})"
                    bills = db.execute(query, user_ids).fetchall()
            else:
                flash("No users found for your search term.", "error")
        else:
            flash("Please enter a User ID or Name.", "error")

    return render_template('admin_dashboard.html', users=users, bills=bills)


@admin_bp.route('/upload_bill', methods=['POST'])
def upload_bill():
    db = get_db()
    user_id = request.form['user_id']
    bill_type = request.form['bill_type']
    amount = request.form['amount']
    due_date = request.form['due_date']
    upload_date = date.today().isoformat()  # Automatically sets today's date (YYYY-MM-DD)

    try:
        # Insert new bill with current date
        db.execute("""
            INSERT INTO Bills (user_id, bill_type, amount, due_date, status, upload_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, bill_type, amount, due_date, 'Unpaid', upload_date))
        db.commit()

        # Fetch user info
        user = db.execute("SELECT * FROM Users WHERE user_id = ?", (user_id,)).fetchone()
        if user:
            user_email = user['email']
            user_name = user['name']

            # Fetch all unpaid bills
            unpaid_bills = db.execute("""
                SELECT bill_type, amount, due_date
                FROM Bills
                WHERE user_id = ? AND status = 'Unpaid'
            """, (user_id,)).fetchall()

            pending_details = "\n".join([
                f"- {bill['bill_type']} | Rs. {bill['amount']} | Due: {bill['due_date']}"
                for bill in unpaid_bills
            ]) or "None"

            subject = f"New {bill_type} Bill & Pending Bills Reminder"
            message = (
                f"Dear {user_name},\n\n"
                f"A new {bill_type} bill of Rs. {amount} has been uploaded and is due by {due_date}.\n\n"
                f"Here is a summary of your pending bills:\n\n"
                f"{pending_details}\n\n"
                "Please ensure timely payment to avoid late fees.\n\n"
                "Thank you!"
            )
            send_email_notifications(user_email, subject, message)

        flash("Bill uploaded and user notified of pending bills.", "success")

    except Exception as e:
        flash(f"Error: {str(e)}", "error")

    return redirect(url_for('admin.admin_dashboard'))


@admin_bp.route('/notifications/<int:user_id>')
def view_notifications(user_id):
    db = get_db()
    user = db.execute("SELECT * FROM Users WHERE user_id = ?", (user_id,)).fetchone()
    notifications = db.execute("SELECT * FROM Notifications WHERE user_id = ? ORDER BY timestamp DESC", (user_id,)).fetchall()
    return render_template('view_notifications.html', user=user, notifications=notifications)