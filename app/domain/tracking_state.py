from enum import Enum
from dataclasses import dataclass
from typing import Optional


class TrackingStatus(Enum):
    NO_TASK_SELECTED = "no_task_selected"
    TRACKING_ACTIVE = "tracking_active"
    PAUSED_IDLE = "paused_idle"
    PAUSED_SLEEP = "paused_sleep"


@dataclass
class TrackingState:
    status: TrackingStatus
    active_task: Optional[str] = None

    @property
    def is_tracking(self) -> bool:
        return self.status == TrackingStatus.TRACKING_ACTIVE and self.active_task is not None