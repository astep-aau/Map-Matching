"""Console progress reporting for the `match` command.

Standalone by design: only the standard library and typer are imported, so the
formatting can be reused and tested without a database or the algorithms. The
matching code only calls the methods below - it never formats output itself.

Each finished batch is reported on one line:

    [2026-12-07 12:00:03] [match] batch 1: trips=500 matched=498 failed=2 | total done=500 matched=498 failed=2 | fail=0.4% | 9975.4 trips/s | 5.0% of 10000 | ETA 1.0s

The `[match]` tag keeps these lines distinct from the `[info]` lines printed by
FMM's C++ code, and each line is flushed so it shows up immediately inside
Docker instead of buffered until the run ends.
"""

import sys
import time
from datetime import datetime

import typer


TAG = "[match]"


def _timestamp() -> str:
    """Wall clock time in the local timezone of the container."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _format_duration(seconds: float) -> str:
    """Format a duration in seconds as `1h 02m 03s`, `2m 03s` or `12.3s`."""
    seconds = max(seconds, 0.0)
    if seconds < 60:
        return f"{seconds:.1f}s"

    whole_seconds = int(seconds)
    minutes, secs = divmod(whole_seconds, 60)
    if minutes < 60:
        return f"{minutes}m {secs:02d}s"

    hours, minutes = divmod(minutes, 60)
    return f"{hours}h {minutes:02d}m {secs:02d}s"


def _emit(message: str) -> None:
    """Print one progress line and flush it so it is visible right away."""
    typer.echo(f"[{_timestamp()}] {TAG} {message}", err=False)
    sys.stdout.flush()


class MatchProgress:
    """Progress lines for one `match` run: one line per finished batch."""

    def __init__(self) -> None:
        self._started_at = time.perf_counter()
        self._limit: int | None = None

    def _elapsed(self) -> float:
        return time.perf_counter() - self._started_at

    def start(self, limit: int | None) -> None:
        """Reset the timers and remember the total, so batches can show an ETA."""
        self._started_at = time.perf_counter()
        self._limit = limit

    def batch(
        self,
        batch_number: int,
        batch_len: int,
        matched: int,
        failed: int,
        total_done: int,
        total_matched: int,
        total_failed: int,
    ) -> None:
        """Print one line for a finished batch, with cumulative totals."""
        elapsed = self._elapsed()
        rate = total_done / elapsed if elapsed > 0 else 0.0
        failure_pct = total_failed / total_done * 100 if total_done else 0.0

        parts = [
            f"batch {batch_number}: trips={batch_len} matched={matched} failed={failed}",
            f"total done={total_done} matched={total_matched} failed={total_failed}",
            f"fail={failure_pct:.1f}%",
            f"{rate:.1f} trips/s",
        ]
        parts.extend(self._limit_parts(total_done, rate))
        _emit(" | ".join(parts))

    def _limit_parts(self, total_done: int, rate: float) -> list[str]:
        """Percentage and ETA, only when a limit makes the total known."""
        if self._limit is None:
            return []

        limit = self._limit
        percentage = 100.0 if limit == 0 else min(total_done / limit * 100, 100.0)
        remaining = max(limit - total_done, 0)

        parts = [f"{percentage:.1f}% of {limit}"]
        if remaining == 0:
            parts.append("ETA 0.0s")
        elif rate > 0:
            parts.append(f"ETA {_format_duration(remaining / rate)}")
        return parts
