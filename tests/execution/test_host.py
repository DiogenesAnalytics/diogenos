"""Test host command execution."""

import subprocess
from unittest.mock import MagicMock

import pytest

from diogenos.execution import HostExecutionContext


@pytest.mark.execution
def test_run() -> None:
    """Execute commands on the host."""
    expected: subprocess.CompletedProcess[str] = subprocess.CompletedProcess(
        args=["git", "--version"],
        returncode=0,
    )
    run = MagicMock(return_value=expected)
    context = HostExecutionContext(run=run)

    result = context.run(["git", "--version"], check=True)

    run.assert_called_once_with(["git", "--version"], check=True)
    assert result is expected


@pytest.mark.execution
def test_run_accepts_sequence() -> None:
    """Accept command sequences without modifying the input."""
    run = MagicMock()
    context = HostExecutionContext(run=run)
    command = ("git", "--version")

    context.run(command)

    run.assert_called_once_with(["git", "--version"])
    assert command == ("git", "--version")
