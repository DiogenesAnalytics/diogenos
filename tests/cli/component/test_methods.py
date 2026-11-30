"""Test component installation method parsing."""

import click
import pytest

from diogenos.cli.component import parse_component_methods
from diogenos.component.implementation.method import InstallMethodType


@pytest.mark.cli
def test_parse_component_methods() -> None:
    """Parse a component installation method selection."""
    result = parse_component_methods(("firefox=apt",))

    assert result == {
        "firefox": InstallMethodType.APT,
    }


@pytest.mark.cli
def test_parse_multiple_component_methods() -> None:
    """Parse multiple component installation method selections."""
    result = parse_component_methods(
        (
            "firefox=apt",
            "docker=snap",
        ),
    )

    assert result == {
        "firefox": InstallMethodType.APT,
        "docker": InstallMethodType.SNAP,
    }


@pytest.mark.cli
@pytest.mark.parametrize(
    "selection",
    (
        "firefox",
        "=apt",
        "firefox=",
        "",
    ),
)
def test_parse_invalid_component_selection(selection: str) -> None:
    """Reject malformed component installation method selections."""
    with pytest.raises(click.UsageError, match="Invalid component selection"):
        parse_component_methods((selection,))


@pytest.mark.cli
def test_parse_duplicate_component_selection() -> None:
    """Reject duplicate component installation method selections."""
    with pytest.raises(
        click.UsageError,
        match="Installation method specified more than once",
    ):
        parse_component_methods(
            (
                "firefox=apt",
                "firefox=snap",
            ),
        )


@pytest.mark.cli
def test_parse_unknown_installation_method() -> None:
    """Reject an unknown installation method."""
    with pytest.raises(
        click.UsageError,
        match="Unknown installation method",
    ):
        parse_component_methods(("firefox=unknown",))
