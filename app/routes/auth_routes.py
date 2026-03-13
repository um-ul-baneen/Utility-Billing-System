from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from app.utils.db import get_db

auth_bp = Blueprint('auth', __name__)
DEFAULT_PASSWORD = "1234"

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        income = request.form['income']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO Users (name, email, phone, income, registration_date, password)
            VALUES (?, ?, ?, ?, DATE('now'), ?)
        ''', (name, email, phone, income, DEFAULT_PASSWORD))
        conn.commit()
        conn.close()

        flash('Registration successful! You can now log in.')
        return redirect(url_for('auth.login'))

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    user_id = request.form.get('user_id')
    password = request.form.get('password')

    if not user_id or not password:
        return render_template('login.html', error="Please enter both fields.")

    conn = get_db()

    # Admin login
    if user_id.lower() == "admin":
        admin = conn.execute('SELECT * FROM Users WHERE user_id = 1').fetchone()
        if admin and password == admin['password']:
            session['admin_logged_in'] = True
            return redirect(url_for('admin.dashboard'))
        return render_template('login.html', error="Invalid admin credentials.")

    # User login
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()
    if user and password == user['password']:
        session['user_id'] = user['user_id']
        return redirect(url_for('user.dashboard'))

    return render_template('login.html', error="Invalid user credentials.")

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for('auth.login'))

@auth_bp.route('/update-password', methods=['POST'])
def update_password():
    data = request.get_json()
    user_id = data.get('user_id')
    old_password = data.get('old_password')
    new_password = data.get('new_password')

    if not all([user_id, old_password, new_password]):
        return jsonify({"error": "Missing fields"}), 400

    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()

    if not user or user['password'] != old_password:
        return jsonify({"error": "Invalid credentials"}), 401

    conn.execute('UPDATE Users SET password = ? WHERE user_id = ?', (new_password, user_id))
    conn.commit()
    return jsonify({"message": "Password updated successfully"}), 200

@auth_bp.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin_id = request.form['admin_id']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Admin WHERE admin_id = ? AND password = ?", (admin_id, password))
        admin = cursor.fetchone()

        if admin:
            session['admin_logged_in'] = True
            session['admin_id'] = admin_id
            return redirect(url_for('admin.admin_dashboard'))
        else:
            flash('Invalid credentials')
            return redirect(url_for('auth.admin_login'))

    return render_template('admin_login.html')