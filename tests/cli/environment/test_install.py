"""Test the environment install command."""

from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from diogenos.cli import main
from diogenos.component.implementation.method import InstallMethodType
from diogenos.system.base import System


@pytest.mark.cli
def test_environment_install_succeeds(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that installing an environment succeeds."""
    selected_environment = Mock()
    selected_environment.apply.return_value = ()
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "install", "development_workstation"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation' installed successfully.\n"
    )
    registry.get.assert_called_once_with("development_workstation")
    detector.detect.assert_called_once_with()
    selected_environment.apply.assert_called_once_with(system)


@pytest.mark.cli
def test_environment_install_multiple_environments(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that multiple environments are installed."""
    first_environment = Mock()
    first_environment.apply.return_value = ()

    second_environment = Mock()
    second_environment.apply.return_value = ()

    registry.get.side_effect = [
        lambda: first_environment,
        lambda: second_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "install", "development_workstation", "other"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation' installed successfully.\n"
        "Environment 'other' installed successfully.\n"
    )
    registry.get.assert_any_call("development_workstation")
    registry.get.assert_any_call("other")
    first_environment.apply.assert_called_once_with(system)
    second_environment.apply.assert_called_once_with(system)
    detector.detect.assert_called_once_with()


@pytest.mark.cli
def test_environment_install_all(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that --all installs every registered environment."""
    first_environment = Mock()
    first_environment.apply.return_value = ()

    second_environment = Mock()
    second_environment.apply.return_value = ()

    registry.list.return_value = ("development_workstation", "other")
    registry.get.side_effect = [
        lambda: first_environment,
        lambda: second_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "install", "--all"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation' installed successfully.\n"
        "Environment 'other' installed successfully.\n"
    )
    registry.list.assert_called_once_with()
    registry.get.assert_any_call("development_workstation")
    registry.get.assert_any_call("other")
    first_environment.apply.assert_called_once_with(system)
    second_environment.apply.assert_called_once_with(system)


@pytest.mark.cli
def test_environment_install_unknown_environment(
    registry: Mock,
    detector: Mock,
) -> None:
    """Verify that installing an unknown environment reports an error."""
    registry.get.side_effect = KeyError("unknown environment identifier: missing")

    result = CliRunner().invoke(
        main,
        ["environment", "install", "missing"],
    )

    assert result.exit_code == 1
    assert result.output == ("Error: missing is not a registered environment.\n")
    registry.get.assert_called_once_with("missing")


@pytest.mark.cli
def test_environment_install_continues_after_unknown_environment(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that installation continues after an unknown environment."""
    selected_environment = Mock()
    selected_environment.apply.return_value = ()

    registry.get.side_effect = [
        KeyError("unknown environment identifier: missing"),
        lambda: selected_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "install", "missing", "development_workstation"],
    )

    assert result.exit_code == 1
    assert result.output == (
        "Error: missing is not a registered environment.\n"
        "Environment 'development_workstation' installed successfully.\n"
    )
    assert registry.get.call_count == 2
    selected_environment.apply.assert_called_once_with(system)


@pytest.mark.cli
def test_environment_install_continues_after_installation_failure(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that installation continues after an environment fails."""
    failed_environment = Mock()
    failed_environment.apply.side_effect = RuntimeError("feature installation failed")

    successful_environment = Mock()
    successful_environment.apply.return_value = ()

    registry.get.side_effect = [
        lambda: failed_environment,
        lambda: successful_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "install", "first", "second"],
    )

    assert result.exit_code == 1
    assert result.output == (
        "Error: installation of environment 'first' failed: "
        "feature installation failed\n"
        "Environment 'second' installed successfully.\n"
    )
    failed_environment.apply.assert_called_once_with(system)
    successful_environment.apply.assert_called_once_with(system)


@pytest.mark.cli
def test_environment_install_requires_environment_name() -> None:
    """Verify that environment install requires IDs or --all."""
    result = CliRunner().invoke(main, ["environment", "install"])

    assert result.exit_code == 2
    assert "Specify one or more environment IDs or use --all." in result.output


@pytest.mark.cli
def test_environment_install_all_rejects_environment_names() -> None:
    """Verify that --all cannot be combined with environment IDs."""
    result = CliRunner().invoke(
        main,
        ["environment", "install", "--all", "development_workstation"],
    )

    assert result.exit_code == 2
    assert "Specify either --all or environment IDs, not both." in result.output


@pytest.mark.cli
def test_environment_install_displays_post_install_instructions(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Display post-install instructions returned by an environment."""
    selected_environment = Mock()
    selected_environment.apply.return_value = ("Restart the desktop session.",)
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "install", "development_workstation"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation' installed successfully.\n"
        "\n"
        "Post-install instructions:\n"
        "  - Restart the desktop session.\n"
    )


@pytest.mark.cli
def test_environment_install_aggregates_instructions(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Aggregate post-install instructions from multiple environments."""
    first_environment = Mock()
    first_environment.apply.return_value = ("Restart the desktop session.",)

    second_environment = Mock()
    second_environment.apply.return_value = ("Restart the system.",)

    registry.get.side_effect = [
        lambda: first_environment,
        lambda: second_environment,
    ]

    result = CliRunner().invoke(
        main,
        ["environment", "install", "first", "second"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'first' installed successfully.\n"
        "Environment 'second' installed successfully.\n"
        "\n"
        "Post-install instructions:\n"
        "  - Restart the desktop session.\n"
        "  - Restart the system.\n"
    )


@pytest.mark.cli
def test_environment_install_does_not_display_empty_instructions(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Do not display an instruction heading when no instructions exist."""
    selected_environment = Mock()
    selected_environment.apply.return_value = ()
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        ["environment", "install", "development_workstation"],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation' installed successfully.\n"
    )


@pytest.mark.cli
def test_environment_install_with_component_method(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Verify that a component installation method is passed to the environment."""
    implementation = Mock()
    implementation.supports.return_value = True
    implementation.install_methods = (InstallMethodType.APT,)

    component = Mock()
    component.registry_id = "firefox"
    component.implementations.return_value = (implementation,)

    feature = Mock()
    feature.resolved_components = (component,)

    selected_environment = Mock()
    selected_environment.features = (feature,)
    selected_environment.apply.return_value = ()
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        [
            "environment",
            "install",
            "development_workstation",
            "--component",
            "firefox=apt",
        ],
    )

    assert result.exit_code == 0
    assert result.output == (
        "Environment 'development_workstation' installed successfully.\n"
    )
    selected_environment.apply.assert_called_once_with(
        system,
        {"firefox": InstallMethodType.APT},
    )


@pytest.mark.cli
def test_environment_install_rejects_unsupported_component_method(
    registry: Mock,
    detector: Mock,
    system: System,
) -> None:
    """Reject a component installation method unsupported by its implementation."""
    implementation = Mock()
    implementation.supports.return_value = True
    implementation.install_methods = (InstallMethodType.SNAP,)

    component = Mock()
    component.registry_id = "firefox"
    component.implementations.return_value = (implementation,)

    feature = Mock()
    feature.resolved_components = (component,)

    selected_environment = Mock()
    selected_environment.features = (feature,)
    registry.get.return_value = lambda: selected_environment

    result = CliRunner().invoke(
        main,
        [
            "environment",
            "install",
            "development_workstation",
            "--component",
            "firefox=apt",
        ],
    )

    assert result.exit_code == 2
    assert "does not support installation method 'apt'" in result.output
    selected_environment.apply.assert_not_called()
