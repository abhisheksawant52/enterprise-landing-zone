"""Smoke tests: the package imports and exposes its version and CLI."""

import landing_zone
from landing_zone.cli import main


def test_version() -> None:
    assert landing_zone.__version__ == "0.1.0"


def test_cli_group_exists() -> None:
    # The Click group should expose the four documented subcommands.
    assert set(main.commands) == {"validate", "render", "plan", "apply"}
