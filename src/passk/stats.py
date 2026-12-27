from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from math import ceil, comb, log, sqrt


def pass_at_k(passes: int, attempts: int, k: int) -> float:
    """Unbiased estimate of P(at least one of k attempts passes).

    1 - C(n-c, k) / C(n, k): the share of k-sized draws from the n observed attempts
    that contain a pass. The plug-in form 1 - (1 - c/n)**k is biased for small n.
    """
    if not 0 <= passes <= attempts:
        raise ValueError("need 0 <= passes <= attempts")
    if not 1 <= k <= attempts:
        raise ValueError("need 1 <= k <= attempts")
    return 1 - comb(attempts - passes, k) / comb(attempts, k)


def wilson(passes: int, attempts: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for the pass rate. Holds up at 0% and 100%."""
    if attempts < 1 or not 0 <= passes <= attempts:
        raise ValueError("need attempts >= 1 and 0 <= passes <= attempts")
    p = passes / attempts
    denominator = 1 + z * z / attempts
    centre = (p + z * z / (2 * attempts)) / denominator
    half = z * sqrt(p * (1 - p) / attempts + z * z / (4 * attempts**2)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)


def attempts_needed(rate: float, confidence: float = 0.95) -> int:
    """Attempts needed to see at least one pass, if the true pass rate is `rate`."""
    if not 0 < rate <= 1 or not 0 < confidence < 1:
        raise ValueError("need 0 < rate <= 1 and 0 < confidence < 1")
    return 1 if rate == 1 else ceil(log(1 - confidence) / log(1 - rate))


def band(passes: int, attempts: int, low: float = 0.2, high: float = 0.8) -> str:
    """Place a task in a difficulty band, or say the data can't decide.

    A task is only called too hard or too easy when its whole interval is outside
    the target range, and only called on target when the interval is inside it.
    """
    lower, upper = wilson(passes, attempts)
    if upper < low:
        return "too hard"
    if lower > high:
        return "too easy"
    if low <= lower and upper <= high:
        return "on target"
    return "unclear"


@dataclass(frozen=True)
class TaskStats:
    task: str
    model: str
    passes: int
    attempts: int

    @property
    def rate(self) -> float:
        return self.passes / self.attempts


def summarize(rows: Iterable[tuple[str, str, bool]]) -> list[TaskStats]:
    """Group (task, model, passed) attempts, keeping first-seen order."""
    counts: dict[tuple[str, str], list[int]] = {}
    for task, model, passed in rows:
        entry = counts.setdefault((task, model), [0, 0])
        entry[0] += bool(passed)
        entry[1] += 1
    return [TaskStats(t, m, c, n) for (t, m), (c, n) in counts.items()]
