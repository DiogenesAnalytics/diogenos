"""Discover and look up environments."""

from typing import Type
from typing import cast

import diogenos.environment.catalog
from diogenos.environment.base import Environment
from diogenos.registry import Registry


class EnvironmentRegistry(Registry):
    """Discover environments and look them up by identifier."""

    def __init__(self) -> None:
        """Initialize the environment registry."""
        package = diogenos.environment.catalog

        super().__init__(
            base_class=Environment,
            package_name=package.__name__,
            package_path=package.__path__,
            item_name="environment",
        )

    def get(self, registry_id: str) -> Type[Environment]:
        """Return an environment class by identifier."""
        return cast(Type[Environment], super().get(registry_id))
