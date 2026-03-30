from datetime import datetime, timedelta
from collections import defaultdict

from app.persistence.session_repository import SessionRepository


class ReportingController:
    def __init__(self, session_repository: SessionRepository):
        self.session_repository = session_repository

    def get_totals(self, range_type: str):
        now = datetime.now()

        if range_type == "today":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        elif range_type == "week":
            start = now - timedelta(days=7)

        elif range_type == "month":
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        else:
            raise ValueError("Invalid range")

        rows = self.session_repository.get_sessions_between(start, now)

        totals = defaultdict(int)

        for task_name, start_time, end_time, duration in rows:
            totals[task_name] += duration

        return totals