from sfag.main import app
from typer.testing import CliRunner


def test_cli_doctor_runs() -> None:
    result = CliRunner().invoke(app, ["doctor"])

    assert result.exit_code == 0
    assert "SignalForge Aegis" in result.output


def test_cli_watchlist_runs() -> None:
    result = CliRunner().invoke(app, ["watchlist"])

    assert result.exit_code == 0
    assert "Standing Watchlist" in result.output
    assert "Builder's Action List" in result.output
