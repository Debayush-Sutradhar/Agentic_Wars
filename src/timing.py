
import time

from src import config


class LatencyTracker:

    def __init__(self, alpha: float = 0.2):

        self.alpha = alpha
        self.average = 0.0
        self.samples = 0

    def update(self, latency: float) -> None:

        if self.samples == 0:
            self.average = latency
        else:
            self.average = (
                self.alpha * latency
                + (1 - self.alpha) * self.average
            )

        self.samples += 1

    def get_latency(self) -> float:

        return self.average


class TimeBudget:

    def __init__(
        self,
        latency: float = 0.0,
        started_at: float | None = None,
    ):

        self.start = (
            time.perf_counter()
            if started_at is None
            else started_at
        )

        reserve = max(0.7, latency * 1.5)

        self.hard_limit = max(
            0.0,
            min(
                config.HARD_DEADLINE,
                config.TURN_TIME_LIMIT - reserve,
            ),
        )

        self.soft_limit = min(
            config.SOFT_DEADLINE,
            self.hard_limit,
        )

    def elapsed(self) -> float:

        return time.perf_counter() - self.start

    def remaining(self) -> float:

        return max(
            0.0,
            self.hard_limit - self.elapsed(),
        )

    def soft_expired(self) -> bool:

        return self.elapsed() >= self.soft_limit

    def hard_expired(self) -> bool:

        return self.elapsed() >= self.hard_limit
