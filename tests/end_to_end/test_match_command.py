import pytest
from typer.testing import CliRunner
from map_matching.commands.cli import app

def check_match_command(db_connection, mocker, command_parameters):
    # Patch connect() so the command reuses the test's DB connection
    mocker.patch("map_matching.commands.match.connect", return_value=db_connection)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["match", *command_parameters], # The * splices the elements into the surrounding list, as if you'd written them out individually.
    )

    assert result.exit_code == 0
    assert "matched" in result.output.lower()

def test_match_fmm(db_connection, mocker):
    check_match_command(db_connection, mocker, ["--algorithm", "fmm", "--dataset", "traj_valid", "--limit", "5", "--dry-run"])

def test_match_stmatch(db_connection, mocker):
    check_match_command(db_connection, mocker, ["--algorithm", "stmatch", "--dataset", "traj_valid", "--limit", "5", "--dry-run"])