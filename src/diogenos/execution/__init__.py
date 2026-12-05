"""Provide command execution contexts."""

from .base import ExecutionContext
from .host import HostExecutionContext


__all__ = [
    "ExecutionContext",
    "HostExecutionContext",
]
