"""Test the environment check command."""

from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from diogenos.cli import main
from diogenos.system.base import System


@pytest.mark.cli
def test_environment_check_satisfied(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that a satisfied environment is reported."""
    selected_environment = Mock()
    selected_environment.is_satisfied.return_value = True
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "check", "development_workstation"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment              Status\n"
        "-----------------------  ---------\n"
        "development_workstation  Satisfied\n"
    )
    registry.get.assert_called_once_with("development_workstation")
    selected_environment.is_satisfied.assert_called_once_with(system)
    detector.detect.assert_called_once_with()


@pytest.mark.cli
def test_environment_check_not_satisfied(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that an unsatisfied environment is reported."""
    selected_environment = Mock()
    selected_environment.is_satisfied.return_value = False
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "check", "development_workstation"],
    )

    assert result.exit_code == 1
    assert result.output == (
        "Environment              Status\n"
        "-----------------------  -------------\n"
        "development_workstation  Not satisfied\n"
    )


@pytest.mark.cli
def test_environment_check_multiple_environments(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that multiple environments are checked."""
    first_environment = Mock()
    first_environment.is_satisfied.return_value = True

    second_environment = Mock()
    second_environment.is_satisfied.return_value = False

    registry.get.side_effect = [
        lambda: first_environment,
        lambda: second_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "check", "first", "second"],
    )

    assert result.exit_code == 1
    assert result.output == (
        "Environment  Status\n"
        "-----------  -------------\n"
        "first        Satisfied\n"
        "second       Not satisfied\n"
    )


@pytest.mark.cli
def test_environment_check_all(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that all registered environments are checked."""
    selected_environment = Mock()
    selected_environment.is_satisfied.return_value = True

    registry.list.return_value = ("development_workstation",)
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "check", "--all"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment              Status\n"
        "-----------------------  ---------\n"
        "development_workstation  Satisfied\n"
    )
    registry.list.assert_called_once_with()
    registry.get.assert_called_once_with("development_workstation")


@pytest.mark.cli
def test_environment_check_unknown_environment(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Report an error when an environment is not registered."""
    registry.get.side_effect = KeyError("unknown environment identifier: missing")

    result = CliRunner().invoke(
        main,
        ["environment", "check", "missing"],
    )

    assert result.exit_code == 1
    assert result.output == (
        "Error: missing is not a registered environment.\n"
        "Environment  Status\n"
        "-----------  ------\n"
    )


@pytest.mark.cli
def test_environment_check_continues_after_unknown_environment(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that checking continues after an unknown environment."""
    selected_environment = Mock()
    selected_environment.is_satisfied.return_value = True

    registry.get.side_effect = [
        KeyError("unknown environment identifier: missing"),
        lambda: selected_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "check", "missing", "development_workstation"],
    )

    assert result.exit_code == 1
    assert result.output == (
        "Error: missing is not a registered environment.\n"
        "Environment              Status\n"
        "-----------------------  ---------\n"
        "development_workstation  Satisfied\n"
    )


@pytest.mark.cli
def test_environment_check_requires_environment_id(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Require environment IDs or the --all option."""
    result = CliRunner().invoke(
        main,
        ["environment", "check"],
    )

    assert result.exit_code == 2
    assert "Specify one or more environment IDs or use --all." in result.output
    detector.detect.assert_not_called()


@pytest.mark.cli
def test_environment_check_all_rejects_environment_ids(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Reject environment IDs when --all is specified."""
    result = CliRunner().invoke(
        main,
        ["environment", "check", "--all", "development_workstation"],
    )

    assert result.exit_code == 2
    assert "Specify either --all or environment IDs, not both." in result.output
    detector.detect.assert_not_called()
