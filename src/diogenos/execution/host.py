"""Provide command execution on the running host."""

import subprocess
from typing import Any
from typing import Callable
from typing import Sequence

from .base import ExecutionContext


class HostExecutionContext(ExecutionContext):
    """Execute commands directly on the running host."""

    def __init__(
        self,
        run: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
    ) -> None:
        """Initialize the host execution context."""
        self._run = run

    def run(
        self,
        command: Sequence[str],
        **kwargs: Any,
    ) -> subprocess.CompletedProcess[str]:
        """Execute a command on the running host."""
        return self._run(list(command), **kwargs)
