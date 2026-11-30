"""Test the environment features command."""

from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from diogenos.cli import main


@pytest.mark.cli
def test_environment_features_lists_features(
    registry: Mock,
) -> None:
    """List the features comprising an environment."""
    first_feature = Mock()
    first_feature.registry_id = "docker"

    second_feature = Mock()
    second_feature.registry_id = "firefox"

    selected_environment = Mock()
    selected_environment.features = (first_feature, second_feature)

    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "features", "development_workstation"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation'\n" "  docker\n" "  firefox\n" "\n"
    )
    registry.get.assert_called_once_with("development_workstation")


@pytest.mark.cli
def test_environment_features_lists_unnamed_feature(
    registry: Mock,
) -> None:
    """Display a placeholder for a feature without a registry ID."""
    feature = Mock()
    feature.registry_id = None

    selected_environment = Mock()
    selected_environment.features = (feature,)

    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "features", "development_workstation"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation'\n" "  <unnamed>\n" "\n"
    )


@pytest.mark.cli
def test_environment_features_multiple_environments(
    registry: Mock,
) -> None:
    """List features for multiple environments."""
    first_feature = Mock()
    first_feature.registry_id = "docker"

    second_feature = Mock()
    second_feature.registry_id = "firefox"

    first_environment = Mock()
    first_environment.features = (first_feature,)

    second_environment = Mock()
    second_environment.features = (second_feature,)

    registry.get.side_effect = [
        lambda: first_environment,
        lambda: second_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "features", "first", "second"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'first'\n"
        "  docker\n"
        "\n"
        "Environment 'second'\n"
        "  firefox\n"
        "\n"
    )


@pytest.mark.cli
def test_environment_features_unknown_environment(
    registry: Mock,
) -> None:
    """Report an error when an environment is not registered."""
    registry.get.side_effect = KeyError("unknown environment identifier: missing")

    result = CliRunner().invoke(
        main,
        ["environment", "features", "missing"],
    )

    assert result.exit_code == 1
    assert result.output == ("Error: missing is not a registered environment.\n")


@pytest.mark.cli
def test_environment_features_continues_after_unknown_environment(
    registry: Mock,
) -> None:
    """Verify that listing continues after an unknown environment."""
    feature = Mock()
    feature.registry_id = "docker"

    selected_environment = Mock()
    selected_environment.features = (feature,)

    registry.get.side_effect = [
        KeyError("unknown environment identifier: missing"),
        lambda: selected_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "features", "missing", "development_workstation"],
    )

    assert result.exit_code == 1
    assert result.output == (
        "Error: missing is not a registered environment.\n"
        "Environment 'development_workstation'\n"
        "  docker\n"
        "\n"
    )
