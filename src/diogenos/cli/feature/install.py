"""Define the feature install command."""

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
from diogenos.feature.base import Feature
from diogenos.feature.registry import FeatureRegistry
from diogenos.system.base import System
from diogenos.system.base import SystemDetector


def resolve_features(
    registry: FeatureRegistry,
    registry_ids: Tuple[str, ...],
) -> Tuple[List[Tuple[str, Optional[Feature]]], bool]:
    """Resolve the requested features."""
    selected_features: List[Tuple[str, Optional[Feature]]] = []
    all_found = True

    for registry_id in registry_ids:
        try:
            feature_class = registry.get(registry_id)
        except KeyError:
            click.echo(
                f"Error: {registry_id} is not a registered feature.",
                err=True,
            )
            selected_features.append((registry_id, None))
            all_found = False
            continue

        feature_factory = cast(Callable[[], Feature], feature_class)
        selected_features.append((registry_id, feature_factory()))

    return selected_features, all_found


def apply_features(
    selected_features: List[Tuple[str, Optional[Feature]]],
    system: System,
    install_methods: Dict[str, InstallMethodType],
) -> bool:
    """Apply the selected features."""
    all_installed = True
    post_install_instructions: List[str] = []

    for registry_id, selected_feature in selected_features:
        if selected_feature is None:
            continue

        try:
            if install_methods:
                instructions = selected_feature.apply(system, install_methods)
            else:
                instructions = selected_feature.apply(system)
        except Exception as error:
            click.echo(
                f"Error: installation of feature {registry_id!r} failed: {error}",
                err=True,
            )
            all_installed = False
            continue

        click.echo(f"Feature {registry_id!r} installed successfully.")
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
    "all_features",
    is_flag=True,
    help="Install all registered features.",
)
@click.option(
    "--component",
    "component_selections",
    multiple=True,
    metavar="COMPONENT_ID=METHOD",
    help="Select an installation method for a component.",
)
def install_feature(
    registry_ids: Tuple[str, ...],
    all_features: bool,
    component_selections: Tuple[str, ...],
) -> None:
    """Install features and their required components."""
    if all_features and registry_ids:
        raise click.UsageError("Specify either --all or feature IDs, not both.")

    if not all_features and not registry_ids:
        raise click.UsageError("Specify one or more feature IDs or use --all.")

    install_methods = parse_component_methods(component_selections)

    registry = FeatureRegistry()

    if all_features:
        registry_ids = registry.list()

    selected_features, all_found = resolve_features(registry, registry_ids)

    if not all_found and install_methods:
        raise click.UsageError(
            "Cannot validate component selections because a feature was not found."
        )

    system = SystemDetector().detect()

    if install_methods:
        validate_component_methods(
            [
                component
                for _, selected_feature in selected_features
                if selected_feature is not None
                for component in selected_feature.resolved_components
            ],
            system,
            install_methods,
        )

    all_installed = apply_features(selected_features, system, install_methods)

    if not all_found or not all_installed:
        raise click.exceptions.Exit(1)
