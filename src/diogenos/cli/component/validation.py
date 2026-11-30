"""Validate component installation method selections."""

from typing import Dict
from typing import Sequence

import click

from diogenos.component import Component
from diogenos.component.implementation.method import InstallMethodType
from diogenos.system.base import System


def validate_component_methods(
    components: Sequence[Component],
    system: System,
    install_methods: Dict[str, InstallMethodType],
) -> None:
    """Validate component installation method selections."""
    components_by_id = {component.registry_id: component for component in components}

    for component_id, method in install_methods.items():
        component = components_by_id.get(component_id)

        if component is None:
            raise click.UsageError(
                f"Component {component_id!r} is not part of the selected items."
            )

        implementation = next(
            (
                implementation
                for implementation in component.implementations()
                if implementation.supports(system)
            ),
            None,
        )

        if implementation is None:
            raise click.UsageError(
                f"Component {component_id!r} has no implementation "
                "for the detected system."
            )

        if method not in implementation.install_methods:
            raise click.UsageError(
                f"Component {component_id!r} does not support "
                f"installation method {method.value!r}."
            )
