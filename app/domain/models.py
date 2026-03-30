from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Session:
    task_name: str
    start_time: datetime
    end_time: Optional[datetime] = None
    id: Optional[int] = None

    def close(self, end_time: datetime):
        self.end_time = end_time

    @property
    def duration_seconds(self) -> Optional[int]:
        if self.end_time is None:
            return None
        return int((self.end_time - self.start_time).total_seconds())
    
    