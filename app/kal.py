import sqlite3

db_path = r'C:\Users\alama\OneDrive\Desktop\utility_project\database\utility_bills.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("Tables in database:", cursor.fetchall())