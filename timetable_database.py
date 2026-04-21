# timetable_database.py
# Initialize Time Table related tables

import sqlite3

DB = "students.db"


def init_timetable_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            class TEXT NOT NULL,
            section TEXT NOT NULL,
            day TEXT NOT NULL,
            period TEXT NOT NULL,
            subject TEXT NOT NULL,
            teacher TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

    print("✅ TimeTable database initialized successfully!")
