"""Define the command execution interface."""

from abc import ABC
from abc import abstractmethod
from typing import Any
from typing import Sequence


class ExecutionContext(ABC):
    """Define an environment in which commands are executed."""

    @abstractmethod
    def run(
        self,
        command: Sequence[str],
        **kwargs: Any,
    ) -> Any:
        """Execute a command within this context."""
