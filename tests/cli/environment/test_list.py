"""Test the environment list command."""

from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from diogenos.cli import main


@pytest.mark.cli
def test_environment_list(
    registry: Mock,
) -> None:
    """List registered environments."""
    registry.list.return_value = (
        "development_workstation",
        "server",
    )

    result = CliRunner().invoke(
        main,
        ["environment", "list"],
    )

    assert result.exit_code == 0
    assert result.output == ("development_workstation\n" "server\n")
    registry.list.assert_called_once_with()


@pytest.mark.cli
def test_environment_list_empty(
    registry: Mock,
) -> None:
    """Handle an empty environment registry."""
    registry.list.return_value = ()

    result = CliRunner().invoke(
        main,
        ["environment", "list"],
    )

    assert result.exit_code == 0
    assert result.output == ""
    registry.list.assert_called_once_with()
