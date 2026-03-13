from app.utils.db import get_db

def get_user_by_id(user_id):
    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE user_id = ?', (user_id,)).fetchone()
    return user

def get_user_by_email(email):
    conn = get_db()
    user = conn.execute('SELECT * FROM Users WHERE email = ?', (email,)).fetchone()
    return user

def create_user(name, email, phone, income, password="1234"):
    conn = get_db()
    conn.execute('''
        INSERT INTO Users (name, email, phone, income, registration_date, password)
        VALUES (?, ?, ?, ?, CURRENT_DATE, ?)
    ''', (name, email, phone, income, password))
    conn.commit()

def update_password(user_id, new_password):
    conn = get_db()
    conn.execute('UPDATE Users SET password = ? WHERE user_id = ?', (new_password, user_id))
    conn.commit()

def get_all_users(limit=None):
    conn = get_db()
    query = 'SELECT * FROM Users ORDER BY user_id DESC'
    if limit:
        query += f' LIMIT {limit}'
    users = conn.execute(query).fetchall()
    return users