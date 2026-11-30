"""Define the environment features command."""

from typing import Callable
from typing import Tuple
from typing import cast

import click

from diogenos.environment.base import Environment
from diogenos.environment.registry import EnvironmentRegistry


@click.command(name="features")
@click.argument("registry_ids", nargs=-1, required=True)
def list_environment_features(registry_ids: Tuple[str, ...]) -> None:
    """List the features comprising environments."""
    registry = EnvironmentRegistry()
    all_found = True

    for registry_id in registry_ids:
        try:
            environment_class = registry.get(registry_id)
        except KeyError:
            click.echo(
                f"Error: {registry_id} is not a registered environment.",
                err=True,
            )
            all_found = False
            continue

        environment_factory = cast(Callable[[], Environment], environment_class)
        selected_environment = environment_factory()

        click.echo(f"Environment {registry_id!r}")

        for feature in selected_environment.features:
            click.echo(f"  {feature.registry_id or '<unnamed>'}")

        click.echo()

    if not all_found:
        raise click.exceptions.Exit(1)
