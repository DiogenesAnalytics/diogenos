"""Test the GJS component and its implementation."""

import subprocess

import pytest
from pytest import MonkeyPatch

from diogenos.component.catalog.gnome.gjs import Gjs
from diogenos.component.catalog.gnome.gjs import UbuntuGjs
from diogenos.system.base import System
from tests.component.support import RunStub


@pytest.mark.component
def test_gjs_is_satisfied_when_gjs_is_available(
    system: System,
    run_stub: RunStub,
) -> None:
    """Verify that GJS is satisfied when gjs --version succeeds."""
    component = Gjs(run=run_stub)

    assert component.is_satisfied(system) is True
    assert run_stub.calls == [
        (
            ["gjs", "--version"],
            {
                "capture_output": True,
                "check": False,
                "text": True,
            },
        ),
    ]


@pytest.mark.component
def test_gjs_is_not_satisfied_when_gjs_is_unavailable(
    system: System,
    run_stub: RunStub,
) -> None:
    """Verify that GJS is not satisfied when gjs --version fails."""
    run_stub.returncode = 127
    component = Gjs(run=run_stub)

    assert component.is_satisfied(system) is False


@pytest.mark.component
def test_gjs_returns_compatible_implementations(
    system: System,
) -> None:
    """Verify that the GJS component exposes a compatible implementation."""
    component = Gjs()

    implementations = component.implementations()

    assert any(implementation.supports(system) for implementation in implementations)


@pytest.mark.component
def test_ubuntu_gjs_installs_gjs(
    system: System,
    run_stub: RunStub,
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify that Ubuntu GJS installation runs the expected commands."""
    monkeypatch.setattr("os.geteuid", lambda: 0)
    implementation = UbuntuGjs(run=run_stub)

    implementation.install(system)

    assert run_stub.calls == [
        (
            ["apt-get", "update"],
            {"check": True},
        ),
        (
            ["apt-get", "install", "-y", "gjs"],
            {"check": True},
        ),
    ]


@pytest.mark.component
def test_ubuntu_gjs_installs_gjs_with_sudo(
    system: System,
    run_stub: RunStub,
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify that Ubuntu GJS installation uses sudo when not root."""
    monkeypatch.setattr("os.geteuid", lambda: 1000)
    implementation = UbuntuGjs(run=run_stub)

    implementation.install(system)

    assert run_stub.calls == [
        (
            ["sudo", "apt-get", "update"],
            {"check": True},
        ),
        (
            ["sudo", "apt-get", "install", "-y", "gjs"],
            {"check": True},
        ),
    ]


@pytest.mark.component
def test_ubuntu_gjs_verifies_successful_installation(
    system: System,
    run_stub: RunStub,
) -> None:
    """Verify that Ubuntu GJS reports successful verification."""
    implementation = UbuntuGjs(run=run_stub)

    assert implementation.verify(system) is True
    assert run_stub.calls == [
        (
            ["gjs", "--version"],
            {
                "capture_output": True,
                "check": False,
                "text": True,
            },
        ),
    ]


@pytest.mark.component
def test_ubuntu_gjs_verifies_failed_installation(
    system: System,
    run_stub: RunStub,
) -> None:
    """Verify that Ubuntu GJS reports failed verification."""
    run_stub.returncode = 127
    implementation = UbuntuGjs(run=run_stub)

    assert implementation.verify(system) is False


@pytest.mark.component
def test_ubuntu_gjs_installation_propagates_command_failure(
    system: System,
    run_stub: RunStub,
    monkeypatch: MonkeyPatch,
) -> None:
    """Verify that an APT failure interrupts GJS installation."""
    monkeypatch.setattr("os.geteuid", lambda: 0)
    run_stub.returncode = 1
    implementation = UbuntuGjs(run=run_stub)

    with pytest.raises(subprocess.CalledProcessError):
        implementation.install(system)
