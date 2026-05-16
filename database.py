import sqlite3
from config import Config
def get_connection():
    conn = sqlite3.connect(Config.DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS disaster (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        location TEXT,
        lat REAL,
        lng REAL,
        severity INTEGER,
        victims INTEGER,
        rescued INTEGER,
        risk REAL,
        type TEXT,
        status TEXT DEFAULT 'Active',
        evacuation_complete INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()