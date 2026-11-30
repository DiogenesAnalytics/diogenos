"""Handle component installation method selections."""

from typing import Dict
from typing import Tuple

import click

from diogenos.component.implementation.method import InstallMethodType


def parse_component_methods(
    selections: Tuple[str, ...],
) -> Dict[str, InstallMethodType]:
    """Parse component installation method selections."""
    install_methods: Dict[str, InstallMethodType] = {}

    for selection in selections:
        component_id, separator, method_name = selection.partition("=")

        if not separator or not component_id or not method_name:
            raise click.UsageError(
                f"Invalid component selection {selection!r}. "
                "Expected COMPONENT_ID=METHOD."
            )

        if component_id in install_methods:
            raise click.UsageError(
                f"Installation method specified more than once "
                f"for component {component_id!r}."
            )

        try:
            install_methods[component_id] = InstallMethodType(method_name)
        except ValueError as error:
            available_methods = ", ".join(method.value for method in InstallMethodType)
            raise click.UsageError(
                f"Unknown installation method {method_name!r}. "
                f"Available methods: {available_methods}."
            ) from error

    return install_methods
