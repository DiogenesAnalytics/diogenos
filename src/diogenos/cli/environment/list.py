"""Define the environment list command."""

import click

from diogenos.environment.registry import EnvironmentRegistry


@click.command(name="list")
def list_environments() -> None:
    """List available environments."""
    registry = EnvironmentRegistry()

    for registry_id in registry.list():
        click.echo(registry_id)
