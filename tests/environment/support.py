"""Provide shared support for environment tests."""

from typing import Dict
from typing import Optional
from typing import Tuple

from diogenos.component.implementation.method import InstallMethodType
from diogenos.feature import Feature
from diogenos.system.base import System


class FakeFeature(Feature):
    """Provide a controllable feature."""

    def __init__(
        self,
        satisfied: bool = True,
        instructions: Tuple[str, ...] = (),
        error: Optional[Exception] = None,
    ) -> None:
        """Initialize the feature."""
        super().__init__(())
        self.satisfied = satisfied
        self.instructions = instructions
        self.error = error
        self.apply_called = False
        self.apply_system: Optional[System] = None
        self.install_methods: Optional[Dict[str, InstallMethodType]] = None

    def is_satisfied(self, system: System) -> bool:
        """Return the configured satisfaction state."""
        return self.satisfied

    def apply(
        self,
        system: System,
        install_methods: Optional[Dict[str, InstallMethodType]] = None,
    ) -> Tuple[str, ...]:
        """Record application and return configured instructions."""
        self.apply_called = True
        self.apply_system = system
        self.install_methods = install_methods

        if self.error is not None:
            raise self.error

        return self.instructions
