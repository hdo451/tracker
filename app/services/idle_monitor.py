import re
import subprocess


class IdleMonitor:
    def __init__(self, idle_threshold_seconds: int = 180):
        self.idle_threshold_seconds = idle_threshold_seconds

    def should_pause_for_idle(self) -> bool:
        idle_seconds = self.get_idle_seconds()

        if idle_seconds is None:
            return False

        if idle_seconds < self.idle_threshold_seconds:
            return False

        return not self.is_video_playback_active()

    def get_idle_seconds(self):
        try:
            result = subprocess.run(
                ["ioreg", "-c", "IOHIDSystem"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
        except (subprocess.SubprocessError, FileNotFoundError):
            return None

        if result.returncode != 0:
            return None

        match = re.search(r'"HIDIdleTime"\s*=\s*(\d+)', result.stdout)

        if not match:
            return None

        idle_ns = int(match.group(1))
        return idle_ns / 1_000_000_000

    def is_video_playback_active(self) -> bool:
        try:
            result = subprocess.run(
                ["pmset", "-g", "assertions"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            )
        except (subprocess.SubprocessError, FileNotFoundError):
            return False

        if result.returncode != 0:
            return False

        output = result.stdout
        display_sleep_prevented = bool(
            re.search(r"PreventUserIdleDisplaySleep\s+1", output)
        )

        if not display_sleep_prevented:
            return False

        video_keywords = [
            "safari",
            "google chrome",
            "chrome",
            "firefox",
            "vlc",
            "quicktime",
            "iina",
            "mpv",
            "youtube",
            "netflix",
            "hbo",
            "prime video",
            "disney+",
            "plex",
            "video",
            "media",
            "playback",
        ]

        lower_output = output.lower()
        return any(keyword in lower_output for keyword in video_keywords)
