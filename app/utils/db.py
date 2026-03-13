import sqlite3
from flask import g, current_app

DATABASE = 'database\\utility_bills.db'

def get_db():
    
    if 'db' not in g:
        current_app.logger.debug("Opening new DB connection.")
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        current_app.logger.debug("Closing DB connection.")
        db.close()

def init_db(app):
    app.teardown_appcontext(close_db)