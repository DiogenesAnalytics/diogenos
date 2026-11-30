"""Define the environment check command."""

from typing import Callable
from typing import List
from typing import Tuple
from typing import cast

import click

from diogenos.environment.base import Environment
from diogenos.environment.registry import EnvironmentRegistry
from diogenos.system.base import SystemDetector


@click.command(name="check")
@click.argument("registry_ids", nargs=-1)
@click.option(
    "--all",
    "all_environments",
    is_flag=True,
    help="Check all registered environments.",
)
def check_environment(
    registry_ids: Tuple[str, ...],
    all_environments: bool,
) -> None:
    """Check whether environments are satisfied."""
    if all_environments and registry_ids:
        raise click.UsageError("Specify either --all or environment IDs, not both.")

    if not all_environments and not registry_ids:
        raise click.UsageError("Specify one or more environment IDs or use --all.")

    registry = EnvironmentRegistry()

    if all_environments:
        registry_ids = registry.list()

    system = SystemDetector().detect()
    results: List[Tuple[str, str]] = []
    all_satisfied = True

    for registry_id in registry_ids:
        try:
            environment_class = registry.get(registry_id)
        except KeyError:
            click.echo(
                f"Error: {registry_id} is not a registered environment.",
                err=True,
            )
            all_satisfied = False
            continue

        environment_factory = cast(Callable[[], Environment], environment_class)
        selected_environment = environment_factory()

        if selected_environment.is_satisfied(system):
            status = "Satisfied"
        else:
            status = "Not satisfied"
            all_satisfied = False

        results.append((registry_id, status))

    environment_width = max(
        len("Environment"),
        max((len(registry_id) for registry_id, _ in results), default=0),
    )
    status_width = max(
        len("Status"),
        max((len(status) for _, status in results), default=0),
    )

    click.echo(f"{'Environment':<{environment_width}}  Status")
    click.echo(f"{'-' * environment_width}  {'-' * status_width}")

    for registry_id, status in results:
        click.echo(f"{registry_id:<{environment_width}}  {status}")

    if not all_satisfied:
        raise click.exceptions.Exit(1)
