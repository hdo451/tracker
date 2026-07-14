import sqlite3
from pathlib import Path


DB_PATH = Path("data/timetracker.db")


class DatabaseManager:
    def __init__(self):
        DB_PATH.parent.mkdir(exist_ok=True)
        self.conn = sqlite3.connect(DB_PATH)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_name TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT,
                duration_seconds INTEGER
            )
        """)

        cursor.execute("""
            UPDATE sessions
            SET task_name = 'IA para educar'
            WHERE task_name = 'Grupo Educar'
        """)

        self.conn.commit()

    def get_connection(self):
        return self.conn