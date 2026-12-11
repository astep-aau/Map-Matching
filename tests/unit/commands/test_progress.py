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





