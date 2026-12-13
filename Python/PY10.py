import sqlite3

DB_PASSWORD = "admin123"

def connect():
    return sqlite3.connect(f"file:db.sqlite?password={DB_PASSWORD}")
