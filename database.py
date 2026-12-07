import sqlite3
import os


def get_connection():
    if os.getenv("DEMO_MODE", "").lower() == "true":
        database = "demo.db"
    else:
        database = "expenses.db"

    connection = sqlite3.connect(database)
    connection.row_factory = sqlite3.Row

    return connection


def create_table():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    # Add sample data only in demo mode
    if os.getenv("DEMO_MODE", "").lower() == "true":

        count = connection.execute(
            "SELECT COUNT(*) FROM expenses"
        ).fetchone()[0]

        if count == 0:
            sample_expenses = [
                (2500, "Food", "2026-06-05"),
                (1200, "Transport", "2026-06-12"),
                (3500, "Shopping", "2026-07-08"),
                (800, "Food", "2026-07-15"),
                (1500, "Transport", "2026-08-03"),
                (4200, "Education", "2026-08-18"),
                (1800, "Food", "2026-09-10"),
                (2500, "Shopping", "2026-09-22"),
                (900, "Transport", "2026-10-06"),
                (5000, "Education", "2026-10-19"),
                (2200, "Food", "2026-11-11"),
                (3000, "Shopping", "2026-12-02")
            ]

            connection.executemany(
                "INSERT INTO expenses (amount, category, date) VALUES (?, ?, ?)",
                sample_expenses
            )

    connection.commit()
    connection.close()