import sqlite3
from datetime import datetime

conn = sqlite3.connect("estate.db", check_same_thread=False)
cursor = conn.cursor()

def init_db():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS estate_plan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assets TEXT,
            security INTEGER,
            beneficiary TEXT,
            inactivity_months INTEGER,
            last_active TEXT,
            status TEXT
        )
    """)
    conn.commit()

def save_plan(assets, security, beneficiary, inactivity_months):
    cursor.execute("""
        INSERT INTO estate_plan
        VALUES (NULL, ?, ?, ?, ?, ?, ?)
    """, (
        ",".join(assets),
        int(security),
        beneficiary,
        inactivity_months,
        datetime.now().isoformat(),
        "ACTIVE"
    ))
    conn.commit()

def update_activity():
    cursor.execute("""
        UPDATE estate_plan
        SET last_active=?
        WHERE status='ACTIVE'
    """, (datetime.now().isoformat(),))
    conn.commit()

def get_latest_plan():
    cursor.execute("""
        SELECT * FROM estate_plan
        ORDER BY id DESC LIMIT 1
    """)
    return cursor.fetchone()
