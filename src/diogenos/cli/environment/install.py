"""Define the environment install command."""

from typing import Callable
from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
from typing import cast

import click

from diogenos.cli.component import parse_component_methods
from diogenos.cli.component import validate_component_methods
from diogenos.component.implementation.method import InstallMethodType
from diogenos.environment.base import Environment
from diogenos.environment.registry import EnvironmentRegistry
from diogenos.system.base import System
from diogenos.system.base import SystemDetector


def resolve_environments(
    registry: EnvironmentRegistry,
    registry_ids: Tuple[str, ...],
) -> Tuple[List[Tuple[str, Optional[Environment]]], bool]:
    """Resolve the requested environments."""
    selected_environments: List[Tuple[str, Optional[Environment]]] = []
    all_found = True

    for registry_id in registry_ids:
        try:
            environment_class = registry.get(registry_id)
        except KeyError:
            click.echo(
                f"Error: {registry_id} is not a registered environment.",
                err=True,
            )
            selected_environments.append((registry_id, None))
            all_found = False
            continue

        environment_factory = cast(
            Callable[[], Environment],
            environment_class,
        )
        selected_environments.append((registry_id, environment_factory()))

    return selected_environments, all_found


def apply_environments(
    selected_environments: List[Tuple[str, Optional[Environment]]],
    system: System,
    install_methods: Dict[str, InstallMethodType],
) -> bool:
    """Apply the selected environments."""
    all_installed = True
    post_install_instructions: List[str] = []

    for registry_id, selected_environment in selected_environments:
        if selected_environment is None:
            continue

        try:
            if install_methods:
                instructions = selected_environment.apply(system, install_methods)
            else:
                instructions = selected_environment.apply(system)
        except Exception as error:
            click.echo(
                f"Error: installation of environment "
                f"{registry_id!r} failed: {error}",
                err=True,
            )
            all_installed = False
            continue

        click.echo(f"Environment {registry_id!r} installed successfully.")
        post_install_instructions.extend(instructions)

    if post_install_instructions:
        click.echo("\nPost-install instructions:")

        for instruction in post_install_instructions:
            click.echo(f"  - {instruction}")

    return all_installed


@click.command(name="install")
@click.argument("registry_ids", nargs=-1)
@click.option(
    "--all",
    "all_environments",
    is_flag=True,
    help="Install all registered environments.",
)
@click.option(
    "--component",
    "component_selections",
    multiple=True,
    metavar="COMPONENT_ID=METHOD",
    help="Select an installation method for a component.",
)
def install_environment(
    registry_ids: Tuple[str, ...],
    all_environments: bool,
    component_selections: Tuple[str, ...],
) -> None:
    """Install environments and their features."""
    if all_environments and registry_ids:
        raise click.UsageError("Specify either --all or environment IDs, not both.")

    if not all_environments and not registry_ids:
        raise click.UsageError("Specify one or more environment IDs or use --all.")

    install_methods = parse_component_methods(component_selections)

    registry = EnvironmentRegistry()

    if all_environments:
        registry_ids = registry.list()

    selected_environments, all_found = resolve_environments(
        registry,
        registry_ids,
    )

    if not all_found and install_methods:
        raise click.UsageError(
            "Cannot validate component selections because an environment was not found."
        )

    system = SystemDetector().detect()

    if install_methods:
        validate_component_methods(
            [
                component
                for _, selected_environment in selected_environments
                if selected_environment is not None
                for feature in selected_environment.features
                for component in feature.resolved_components
            ],
            system,
            install_methods,
        )

    all_installed = apply_environments(
        selected_environments,
        system,
        install_methods,
    )

    if not all_found or not all_installed:
        raise click.exceptions.Exit(1)
