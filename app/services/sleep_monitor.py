import time


class SleepMonitor:
    def __init__(self, expected_tick_seconds: float = 10.0, min_sleep_gap_seconds: float = 40.0):
        self.expected_tick_seconds = expected_tick_seconds
        self.min_sleep_gap_seconds = min_sleep_gap_seconds
        self._last_tick = time.monotonic()

    def mark_alive(self):
        self._last_tick = time.monotonic()

    def did_system_sleep(self) -> bool:
        now = time.monotonic()
        elapsed = now - self._last_tick
        self._last_tick = now

        threshold = max(self.min_sleep_gap_seconds, self.expected_tick_seconds * 3)
        return elapsed > threshold
