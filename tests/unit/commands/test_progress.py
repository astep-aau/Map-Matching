import pytest
import re

from map_matching.commands.progress import TAG, MatchProgress, _emit, _format_duration


class TestFormatDuration:
   @pytest.mark.parametrize(
      ("seconds", "expected"),
      [
         (12.3, "12.3s"),        # seconds branch
         (123.0, "2m 03s"),      # minutes branch, zero-padded
         (3723.0, "1h 02m 03s"), # hours branch
         (60.0, "1m 00s"),       # boundary: not "60.0s"
         (-5.0, "0.0s"),         # clamp
      ],
   )
   def test_format_duration(self, seconds, expected):
      assert _format_duration(seconds) == expected


class TestEmit:
   # "capsys" is a built-in pytest fixture. It captures everything written to "stdout" and "stderr" during the test so you can assert on it.
   def test_emit_has_timestamp_and_tag(self, capsys):
      _emit("hello")
      assert re.match(
         r"^\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\] \[match\] hello\n$",
         capsys.readouterr().out,
      )
      assert TAG == "[match]"


class TestMatchProgress:
   @pytest.mark.parametrize(
      ("limit", "done", "rate", "expected"),
      [
         (100, 5, 1.0, ["5.0% of 100", "ETA 1m 35s"]),     # in progress
         (100, 100, 20.0, ["100.0% of 100", "ETA 0.0s"]),  # complete
         (100, 120, 20.0, ["100.0% of 100", "ETA 0.0s"]),  # overshoot capped
         (0, 0, 0.0, ["100.0% of 0", "ETA 0.0s"]),         # zero limit
         (100, 5, 0.0, ["5.0% of 100"]),                   # no rate -> no ETA
         (None, 5, 0.0, []),                               # no limit -> nothing
      ],
   )
   def test_limit_parts(self, limit, done, rate, expected):
      progress = MatchProgress()
      progress._limit = limit
      assert progress._limit_parts(done, rate) == expected

   def test_batch_with_limit(self, monkeypatch, capsys):
      progress = MatchProgress()
      progress.start(limit=10000)
      monkeypatch.setattr(progress, "_elapsed", lambda: 10.0)

      progress.batch(
         batch_number=1, batch_len=500, matched=498, failed=2,
         total_done=500, total_matched=498, total_failed=2,
      )

      message = capsys.readouterr().out.split(f"{TAG} ", 1)[1].strip()
      assert message == (
         "batch 1: trips=500 matched=498 failed=2"
         " | total done=500 matched=498 failed=2"
         " | fail=0.4% | 50.0 trips/s | 5.0% of 10000 | ETA 3m 10s"
      )

   def test_batch_without_limit(self, monkeypatch, capsys):
      progress = MatchProgress()
      progress.start(limit=None)
      monkeypatch.setattr(progress, "_elapsed", lambda: 10.0)

      progress.batch(
         batch_number=2, batch_len=100, matched=100, failed=0,
         total_done=600, total_matched=598, total_failed=2,
      )

      message = capsys.readouterr().out.split(f"{TAG} ", 1)[1].strip()
      assert message == (
         "batch 2: trips=100 matched=100 failed=0"
         " | total done=600 matched=598 failed=2"
         " | fail=0.3% | 60.0 trips/s"
      )



