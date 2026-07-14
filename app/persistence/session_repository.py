from datetime import datetime
from app.domain.models import Session
from app.persistence.database_manager import DatabaseManager


class SessionRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.conn = db_manager.get_connection()

    def save_open_session(self, session: Session) -> int:
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT INTO sessions (task_name, start_time)
            VALUES (?, ?)
        """, (
            session.task_name,
            session.start_time.isoformat()
        ))

        self.conn.commit()

        return cursor.lastrowid

    def save_closed_session(self, session: Session) -> int:
        cursor = self.conn.cursor()

        cursor.execute("""
            INSERT INTO sessions (task_name, start_time, end_time, duration_seconds)
            VALUES (?, ?, ?, ?)
        """, (
            session.task_name,
            session.start_time.isoformat(),
            session.end_time.isoformat() if session.end_time else None,
            session.duration_seconds,
        ))

        self.conn.commit()

        return cursor.lastrowid

    def close_session(self, session_id: int, end_time: datetime, duration: int):
        cursor = self.conn.cursor()

        cursor.execute("""
            UPDATE sessions
            SET end_time = ?, duration_seconds = ?
            WHERE id = ?
        """, (
            end_time.isoformat(),
            duration,
            session_id
        ))

        self.conn.commit()

    def get_open_sessions(self):
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT id, task_name, start_time
            FROM sessions
            WHERE end_time IS NULL
        """)

        return cursor.fetchall()
    def get_sessions_for_day(self, date: datetime):
         cursor = self.conn.cursor()

         start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
         end_of_day = date.replace(hour=23, minute=59, second=59, microsecond=999999)

         cursor.execute("""
         SELECT task_name, start_time, end_time, duration_seconds
         FROM sessions
         WHERE start_time BETWEEN ? AND ?
          AND end_time IS NOT NULL
         """, (
         start_of_day.isoformat(),
         end_of_day.isoformat()
         ))

         return cursor.fetchall()
    def get_sessions_between(self, start: datetime, end: datetime):
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT task_name, start_time, end_time, duration_seconds
        FROM sessions
        WHERE start_time BETWEEN ? AND ?
          AND end_time IS NOT NULL
        """, (
        start.isoformat(),
        end.isoformat()
        ))

        return cursor.fetchall()