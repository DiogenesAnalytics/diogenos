"""Define the environment abstraction."""

from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple

from diogenos.component.implementation.method import InstallMethodType
from diogenos.feature import Feature
from diogenos.system.base import System


class Environment:
    """Represent an environment composed of features."""

    registry_id: Optional[str] = None

    def __init__(
        self,
        features: Tuple[Feature, ...],
    ) -> None:
        """Initialize the environment with its features."""
        self._features = features

    @property
    def features(self) -> Tuple[Feature, ...]:
        """Return the features that comprise the environment."""
        return self._features

    def is_satisfied(self, system: System) -> bool:
        """Determine if all features are satisfied."""
        return all(feature.is_satisfied(system) for feature in self.features)

    def apply(
        self,
        system: System,
        install_methods: Optional[Dict[str, InstallMethodType]] = None,
    ) -> Tuple[str, ...]:
        """Apply the environment to bring the system into its desired state."""
        if install_methods is None:
            install_methods = {}

        post_install_instructions: List[str] = []

        for feature in self.features:
            post_install_instructions.extend(feature.apply(system, install_methods))

        if not self.is_satisfied(system):
            raise RuntimeError(
                f"environment {type(self).__name__} remains unsatisfied",
            )

        return tuple(post_install_instructions)
