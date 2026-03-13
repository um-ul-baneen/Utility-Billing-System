from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session, send_file
from app.utils.db import get_db
from app.utils.ai_engine import generate_notifications
from app.services.notification_service import send_email, send_email_notifications, send_email_with_attachment
import pdfkit
from app.models.bill_model import get_bill_by_id
from app.models.user_model import get_user_by_id
import os
import platform

user_bp = Blueprint('user', __name__)

# ---------------------------
# Configure wkhtmltopdf path
# ---------------------------
if os.name == 'nt':  # Windows
    PDF_CONFIG = pdfkit.configuration(wkhtmltopdf=r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')
elif platform.system() == 'Darwin':  # macOS
    PDF_CONFIG = pdfkit.configuration(wkhtmltopdf='/usr/local/bin/wkhtmltopdf')
else:  # Linux
    PDF_CONFIG = pdfkit.configuration(wkhtmltopdf='/usr/bin/wkhtmltopdf')

# ---------------------------
# Register a New User
# ---------------------------
@user_bp.route('/register', methods=['POST'])
def register_user():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    income = data.get('income')

    if not all([name, email, phone, income]):
        return jsonify({"error": "Missing fields"}), 400

    conn = get_db()
    conn.execute('''
        INSERT INTO Users (name, email, phone, income, registration_date, password)
        VALUES (?, ?, ?, ?, CURRENT_DATE, ?)
    ''', (name, email, phone, income, "1234"))  # default password, consider hashing in future
    conn.commit()
    return jsonify({"message": "User registered successfully with default password '1234'"}), 201

# ---------------------------
# Dashboard
# ---------------------------
@user_bp.route('/dashboard')
def dashboard():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login'))

    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()
    bills = conn.execute('SELECT * FROM Bills WHERE user_id = ?', (user_id,)).fetchall()

    total_amount = sum(bill['amount'] for bill in bills if bill['status'] == 'Unpaid')

    return render_template("dashboard.html", user=user, bills=bills, total_amount=total_amount)

# ---------------------------
# Download PDF Bill
# ---------------------------
@user_bp.route('/download_pdf/<int:bill_id>')
def download_pdf(bill_id):
    conn = get_db()
    bill_row = conn.execute('SELECT * FROM Bills WHERE bill_id = ?', (bill_id,)).fetchone()
    if not bill_row:
        return "Bill not found", 404
    bill = dict(bill_row)

    user_row = conn.execute('SELECT * FROM Users WHERE user_id = ?', (bill['user_id'],)).fetchone()
    if not user_row:
        return "User not found", 404
    user = dict(user_row)

    unit_cost = bill['amount']
    tax_percent = 5
    service_percent = 2

    tax_amount = (tax_percent / 100) * unit_cost
    service_charge = (service_percent / 100) * unit_cost
    total_amount = unit_cost + tax_amount + service_charge

    template_name = 'electricity_bill.html'

    html = render_template(
        template_name,
        user=user,
        bill=bill,
        unit_cost=unit_cost,
        tax_percent=tax_percent,
        service_percent=service_percent,
        tax_amount=tax_amount,
        service_charge=service_charge,
        total_amount=total_amount
    )

    output_path = os.path.join(os.getcwd(), f"bill_{bill_id}.pdf")
    pdfkit.from_string(html, output_path, configuration=PDF_CONFIG)

    response = send_file(output_path, as_attachment=True)

    @response.call_on_close
    def cleanup():
        if os.path.exists(output_path):
            os.remove(output_path)

    return response

# ---------------------------
# Pay a Bill
# ---------------------------
@user_bp.route('/pay-bill', methods=['GET', 'POST'])
def pay_bill():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login'))

    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()
    bills = conn.execute('SELECT * FROM Bills WHERE user_id = ?', (user_id,)).fetchall()

    if request.method == 'POST':
        bill_id = request.form.get('bill_id')
        if not bill_id:
            return jsonify({"error": "Bill ID required"}), 400

        bill = conn.execute('SELECT * FROM Bills WHERE bill_id = ?', (bill_id,)).fetchone()
        if not bill:
            return jsonify({"error": "Bill not found"}), 404
        if bill['status'] == 'Paid':
            return jsonify({"message": "Bill already paid"}), 200

        conn.execute('UPDATE Bills SET status = "Paid" WHERE bill_id = ?', (bill_id,))
        conn.commit()

        subject = f"Bill Payment Confirmation: {bill['bill_type']} - Rs. {bill['amount']}"
        message = f"Dear {user['name']},\n\nYour {bill['bill_type']} bill of Rs. {bill['amount']} has been successfully paid.\n\nThank you!"
        send_email(user['email'], subject, message)

        return redirect(url_for('user.pay_bill'))

    return render_template('paybill.html', user=user, bills=bills)

# ---------------------------
# Payment Options Page
# ---------------------------
@user_bp.route('/payment-options/<int:bill_id>', methods=['GET', 'POST'])
def payment_options(bill_id):
    conn = get_db()
    bill = get_bill_by_id(bill_id)

    if not bill:
        return "Bill not found", 404

    if request.method == 'POST':
        conn.execute('UPDATE Bills SET status = "Paid" WHERE bill_id = ?', (bill_id,))
        conn.commit()

        user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (bill['user_id'],)).fetchone()
        subject = f"Bill Payment Confirmation: {bill['bill_type']} - Rs. {bill['amount']}"
        message = f"Dear {user['name']},\n\nYour {bill['bill_type']} bill of Rs. {bill['amount']} has been successfully paid.\n\nThank you!"
        send_email(user['email'], subject, message)

        return redirect(url_for('user.dashboard'))

    return render_template('payment_options.html', bill=bill)

# ---------------------------
# Notifications Page
# ---------------------------
@user_bp.route('/notifications')
def notifications_page():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login'))
    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()
    bills = conn.execute('SELECT * FROM Bills WHERE user_id = ?', (user_id,)).fetchall()
    notifications = []
    if user:
        notifications = generate_notifications(user, bills)
    return render_template('notifications.html', notifications=notifications)

# ---------------------------
# Send Email to Specific User
# ---------------------------
@user_bp.route('/send-email', methods=['POST'])
def send_email_to_user():
    data = request.get_json()
    user_id = data.get('user_id')
    subject = data.get('subject')
    message = data.get('message')

    if not all([user_id, subject, message]):
        return jsonify({"error": "Missing fields"}), 400

    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()

    if not user:
        return jsonify({"error": "User not found"}), 404

    success = send_email(user['email'], subject, message)
    if success:
        return jsonify({"message": f"Email sent to {user['email']}"}), 200
    else:
        return jsonify({"error": "Failed to send email"}), 500

# ---------------------------
# Send Email to Last 5 Users
# ---------------------------
@user_bp.route('/send-email-last5', methods=['POST'])
def send_email_to_last_5_users():
    data = request.get_json()
    subject = data.get('subject')
    message = data.get('message')

    if not all([subject, message]):
        return jsonify({"error": "Missing subject or message"}), 400

    conn = get_db()
    users = conn.execute('SELECT * FROM Users ORDER BY user_id DESC LIMIT 5').fetchall()

    failed_emails = []
    for user in users:
        if not send_email(user['email'], subject, message):
            failed_emails.append(user['email'])

    if failed_emails:
        return jsonify({
            "message": "Emails sent to some users",
            "failed_emails": failed_emails
        }), 207

    return jsonify({"message": "Emails sent to last 5 users successfully"}), 200

# ---------------------------
# AI-Generated Notifications
# ---------------------------
@user_bp.route('/notifications/<int:user_id>', methods=['GET'])
def get_notifications(user_id):
    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()
    bills = conn.execute('SELECT * FROM Bills WHERE user_id = ?', (user_id,)).fetchall()

    if not user:
        return jsonify({"error": "User not found"}), 404

    # Generate notifications (already personalized)
    notifications = generate_notifications(user, bills)

    # Send notifications by email
    subject = "Your Latest Notifications"
    message = "\n\n".join(notifications)
    success = send_email(user['email'], subject, message)
    if not success:
        print("Failed to send email to", user['email'])
    else:
        print("Email sent to", user['email'])

    return jsonify({"notifications": notifications}), 200

def send_bill_email(user, bill, bill_type):
    # Select the correct template
    template_map = {
        'electricity': 'electricity_bill.html',
        'water': 'water_bill.html',
        'gas': 'gas_bill.html'
    }
    template = template_map.get(bill_type, 'electricity_bill.html')

    # Prepare context for rendering
    context = {
        'user': user,
        'bill': bill,
        'unit_cost': bill['unit_cost'],
        'tax_percent': bill['tax_percent'],
        'service_percent': bill['service_percent'],
        'tax_amount': bill['tax_amount'],
        'service_charge': bill['service_charge'],
        'total_amount': bill['total_amount'],
    }

    # Render HTML
    html = render_template(template, **context)
    pdf = pdfkit.from_string(html, False)

    # Send email with PDF attachment
    subject = f"Your {bill_type.capitalize()} Bill from Volte Serve"
    message = f"Dear {user['name']},\n\nPlease find your attached bill."
    send_email_with_attachment(user['email'], subject, message, pdf, f"{bill_type}_bill.pdf")
    # Do NOT add any more DB calls or recursive calls here!

# ---------------------------
# Upload Bill
# ---------------------------
@user_bp.route('/upload_bill', methods=['POST'])
def upload_bill():
    # Save the bill to the database here and get the new bill_id
    user_id = request.form['user_id']
    bill_id = saved_bill_id  # Set this to the new bill's ID

    conn = get_db()
    user_row = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()
    bill_row = conn.execute('SELECT * FROM Bills WHERE bill_id = ?', (bill_id,)).fetchone()
    user = dict(user_row) if user_row else None
    bill = dict(bill_row) if bill_row else None

    bill_type = bill['bill_type']
    send_bill_email(user, bill, bill_type)

    return jsonify({"message": "Bill uploaded and emailed to user successfully!"})