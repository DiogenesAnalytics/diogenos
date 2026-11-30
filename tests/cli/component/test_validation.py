"""Test component installation method validation."""

from typing import Callable
from typing import Tuple
from unittest.mock import Mock

import click
import pytest

from diogenos.cli.component import validate_component_methods
from diogenos.component.implementation.method import InstallMethodType
from diogenos.system.base import System


@pytest.fixture
def create_component() -> Callable[..., Mock]:
    """Create a component mock factory."""

    def factory(
        component_id: str,
        supported_methods: Tuple[InstallMethodType, ...] = (),
        supports_system: bool = True,
    ) -> Mock:
        implementation = Mock()
        implementation.supports.return_value = supports_system
        implementation.install_methods = supported_methods

        component = Mock()
        component.registry_id = component_id
        component.implementations.return_value = (implementation,)

        return component

    return factory


@pytest.mark.cli
def test_validate_component_method(
    system: System,
    create_component: Callable[..., Mock],
) -> None:
    """Accept a supported component installation method."""
    component = create_component(
        "firefox",
        supported_methods=(InstallMethodType.APT,),
    )

    validate_component_methods(
        [component],
        system,
        {"firefox": InstallMethodType.APT},
    )

    component.implementations.return_value[0].supports.assert_called_once_with(system)


@pytest.mark.cli
def test_validate_component_method_not_in_selected_components(
    system: System,
    create_component: Callable[..., Mock],
) -> None:
    """Reject a component that is not among the selected components."""
    component = create_component(
        "firefox",
        supported_methods=(InstallMethodType.APT,),
    )

    with pytest.raises(
        click.UsageError,
        match="is not part of the selected",
    ):
        validate_component_methods(
            [component],
            system,
            {"docker": InstallMethodType.APT},
        )


@pytest.mark.cli
def test_validate_component_without_system_implementation(
    system: System,
    create_component: Callable[..., Mock],
) -> None:
    """Reject a component without an implementation for the system."""
    component = create_component(
        "firefox",
        supported_methods=(InstallMethodType.APT,),
        supports_system=False,
    )

    with pytest.raises(
        click.UsageError,
        match="has no implementation for the detected system",
    ):
        validate_component_methods(
            [component],
            system,
            {"firefox": InstallMethodType.APT},
        )


@pytest.mark.cli
def test_validate_unsupported_installation_method(
    system: System,
    create_component: Callable[..., Mock],
) -> None:
    """Reject an installation method unsupported by the implementation."""
    component = create_component(
        "firefox",
        supported_methods=(InstallMethodType.SNAP,),
    )

    with pytest.raises(
        click.UsageError,
        match="does not support installation method 'apt'",
    ):
        validate_component_methods(
            [component],
            system,
            {"firefox": InstallMethodType.APT},
        )
