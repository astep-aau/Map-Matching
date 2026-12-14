import pytest
from typer.testing import CliRunner

from map_matching.commands.cli import app


def test_hello_command():
   runner = CliRunner()
   result = runner.invoke(
      app,
      ["hello"]
   )

   assert result.exit_code == 0
   assert "hello" in result.output.lower()
