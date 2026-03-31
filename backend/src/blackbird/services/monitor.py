"""Runtime memory monitoring for BlackBird. Personal, educational, and legitimate research use only."""

import psutil


class ResourceMonitor:
    def __init__(self, soft_limit_gb: int) -> None:
        self.soft_limit_gb = soft_limit_gb
        self.peak_gb = 0.0

    def memory_used_gb(self) -> float:
        used = psutil.virtual_memory().used / (1024**3)
        if used > self.peak_gb:
            self.peak_gb = used
        return used

    def should_throttle(self) -> bool:
        return self.memory_used_gb() >= self.soft_limit_gb
