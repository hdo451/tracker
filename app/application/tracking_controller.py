from datetime import datetime, timedelta
from typing import List, Optional

from app.persistence.database_manager import DatabaseManager
from app.persistence.session_repository import SessionRepository

from app.domain.tracking_state import TrackingState, TrackingStatus
from app.domain.models import Session


class TrackingController:
    def __init__(self):
        self._state = TrackingState(
            status=TrackingStatus.NO_TASK_SELECTED,
            active_task=None
        )

        self._current_session: Optional[Session] = None
        self._sessions: List[Session] = []

        self.db_manager = DatabaseManager()
        self.session_repository = SessionRepository(self.db_manager)

        # NUEVO: recovery al iniciar
        self._recover_open_sessions()

    def get_state(self) -> TrackingState:
        return self._state

    def get_sessions(self) -> List[Session]:
        return self._sessions

    def start_task(self, task_name: str) -> TrackingState:
        if not task_name or not task_name.strip():
            raise ValueError("Task name cannot be empty.")

        now = datetime.now()

        # cerrar sesión anterior si existe
        if self._current_session:
            self._close_current_session(now)

        # crear nueva sesión (abierta)
        self._current_session = Session(
            task_name=task_name.strip(),
            start_time=now
        )

        session_id = self.session_repository.save_open_session(self._current_session)
        self._current_session.id = session_id

        self._state = TrackingState(
            status=TrackingStatus.TRACKING_ACTIVE,
            active_task=task_name.strip()
        )

        return self._state

    def clear_selection(self) -> TrackingState:
        now = datetime.now()

        if self._current_session:
            self._close_current_session(now)
            self._current_session = None

        self._state = TrackingState(
            status=TrackingStatus.NO_TASK_SELECTED,
            active_task=None
        )

        return self._state

    def add_manual_minutes(self, task_name: str, minutes: int):
        clean_task_name = task_name.strip() if task_name else ""

        if not clean_task_name:
            raise ValueError("Task name cannot be empty.")

        if minutes <= 0:
            raise ValueError("Minutes must be greater than zero.")

        end_time = datetime.now()
        start_time = end_time - timedelta(minutes=minutes)

        session = Session(
            task_name=clean_task_name,
            start_time=start_time,
            end_time=end_time,
        )

        session.id = self.session_repository.save_closed_session(session)
        self._sessions.append(session)

    def pause_for_idle(self) -> TrackingState:
        now = datetime.now()

        if self._current_session:
            self._close_current_session(now)
            self._current_session = None

        self._state = TrackingState(
            status=TrackingStatus.PAUSED_IDLE,
            active_task=None
        )

        return self._state

    def pause_for_sleep(self) -> TrackingState:
        now = datetime.now()

        if self._current_session:
            self._close_current_session(now)
            self._current_session = None

        self._state = TrackingState(
            status=TrackingStatus.PAUSED_SLEEP,
            active_task=None
        )

        return self._state

    # 🔴 MÉTODO CLAVE (evita duplicación de lógica)
    def _close_current_session(self, now: datetime):
        session = self._current_session

        if session is None:
            return

        session.close(now)

        self.session_repository.close_session(
            session.id,
            now,
            session.duration_seconds
        )

        self._sessions.append(session)

    # 🔴 RECOVERY (lo que hace robusto el sistema)
    def _recover_open_sessions(self):
        rows = self.session_repository.get_open_sessions()

        now = datetime.now()

        for session_id, task_name, start_time_str in rows:
            start_time = datetime.fromisoformat(start_time_str)
            duration = int((now - start_time).total_seconds())

            self.session_repository.close_session(
                session_id,
                now,
                duration)
            

    def get_today_totals(self):
        from collections import defaultdict

        totals = defaultdict(int)

        now = datetime.now()

         # sesiones cerradas (desde DB)
        rows = self.session_repository.get_sessions_for_day(now)

        for task_name, start_time, end_time, duration in rows:
            totals[task_name] += duration

        # sesión activa (en memoria)
        if self._current_session:
            duration = int((now - self._current_session.start_time).total_seconds())
            totals[self._current_session.task_name] += duration

        return totals