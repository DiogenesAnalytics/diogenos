"""Test the Keyd application mapper component."""

import ast
import subprocess
from pathlib import Path
from typing import List

import pytest

import diogenos.component.catalog.keyboard.keyd.application_mapper as application_mapper
from diogenos.component.catalog.keyboard.keyd.application_mapper import (
    KEYD_EXTENSION_SOURCE,
)
from diogenos.component.catalog.keyboard.keyd.application_mapper import (
    KEYD_EXTENSION_UUID,
)
from diogenos.component.catalog.keyboard.keyd.application_mapper import (
    KeydApplicationMapper,
)
from diogenos.component.catalog.keyboard.keyd.application_mapper import (
    UbuntuKeydApplicationMapper,
)
from diogenos.component.catalog.keyboard.keyd.application_mapper import (
    _get_extension_directory,
)
from diogenos.system.base import System
from tests.component.support import RunStub


class ApplicationMapperRunStub(RunStub):
    """Stub subprocess.run with command-specific results."""

    def __init__(
        self,
        extension_registered: bool = True,
    ) -> None:
        """Initialize the stub."""
        super().__init__()
        self.registered_extensions = (
            [KEYD_EXTENSION_UUID] if extension_registered else []
        )

    def __call__(
        self,
        command: List[str],
        **kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        """Record a command and return a simulated result."""
        if command == [
            "gsettings",
            "get",
            "org.gnome.shell",
            "enabled-extensions",
        ]:
            returncode = 0
            stdout = str(self.registered_extensions)

        elif command[:4] == [
            "gsettings",
            "set",
            "org.gnome.shell",
            "enabled-extensions",
        ]:
            returncode = 0
            stdout = ""
            self.registered_extensions = ast.literal_eval(command[4])

        else:
            returncode = self.returncode
            stdout = self.stdout

        self.calls.append((command, kwargs))

        result = subprocess.CompletedProcess(
            args=command,
            returncode=returncode,
            stdout=stdout,
            stderr="",
        )

        if kwargs.get("check", False) and result.returncode != 0:
            raise subprocess.CalledProcessError(
                returncode=result.returncode,
                cmd=command,
                output=result.stdout,
                stderr=result.stderr,
            )

        return result


@pytest.fixture
def extension_directory(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Path:
    """Create a temporary Keyd GNOME extension directory."""
    directory = tmp_path / KEYD_EXTENSION_UUID
    directory.mkdir()

    (directory / "extension.js").write_text("", encoding="utf-8")
    (directory / "metadata.json").write_text("{}", encoding="utf-8")

    monkeypatch.setattr(
        application_mapper,
        "_get_extension_directory",
        lambda: directory,
    )

    return directory


@pytest.mark.component
def test_application_mapper_registry_id() -> None:
    """Test the application mapper registry ID."""
    assert KeydApplicationMapper.registry_id == "keyd.application_mapper"


@pytest.mark.component
def test_application_mapper_dependencies() -> None:
    """Test the application mapper dependencies."""
    component = KeydApplicationMapper()

    dependencies = component.dependencies()

    assert tuple(dependency.name for dependency in dependencies) == (
        "keyd.config.user",
        "gnome.gjs",
    )


@pytest.mark.component
def test_application_mapper_is_satisfied(
    system: System,
    extension_directory: Path,
) -> None:
    """Test that the installed and registered application mapper is satisfied."""
    run_stub = ApplicationMapperRunStub()
    component = KeydApplicationMapper(run=run_stub)

    assert component.is_satisfied(system) is True
    assert run_stub.calls == [
        (
            [
                "gsettings",
                "get",
                "org.gnome.shell",
                "enabled-extensions",
            ],
            {
                "capture_output": True,
                "check": True,
                "text": True,
            },
        ),
    ]


@pytest.mark.component
def test_application_mapper_is_not_satisfied_when_extension_is_missing(
    system: System,
    extension_directory: Path,
) -> None:
    """Test that a missing extension makes the component unsatisfied."""
    (extension_directory / "extension.js").unlink()
    component = KeydApplicationMapper(run=ApplicationMapperRunStub())

    assert component.is_satisfied(system) is False


@pytest.mark.component
def test_application_mapper_is_not_satisfied_when_extension_is_not_registered(
    system: System,
    extension_directory: Path,
) -> None:
    """Test that an unregistered extension makes the component unsatisfied."""
    run_stub = ApplicationMapperRunStub(extension_registered=False)
    component = KeydApplicationMapper(run=run_stub)

    assert component.is_satisfied(system) is False


@pytest.mark.component
def test_application_mapper_implementations(
    system: System,
) -> None:
    """Test that the Ubuntu implementation is available."""
    component = KeydApplicationMapper()

    implementations = component.implementations()

    assert len(implementations) == 1
    assert isinstance(implementations[0], UbuntuKeydApplicationMapper)
    assert implementations[0].supports(system)


@pytest.mark.component
def test_ubuntu_application_mapper_install(
    system: System,
) -> None:
    """Test installing the Keyd application mapper."""
    run_stub = ApplicationMapperRunStub(extension_registered=False)
    implementation = UbuntuKeydApplicationMapper(run=run_stub)

    implementation.install(system)

    extension_directory = _get_extension_directory()

    assert run_stub.calls == [
        (
            ["rm", "-rf", str(extension_directory)],
            {"check": True},
        ),
        (
            ["mkdir", "-p", str(extension_directory.parent)],
            {"check": True},
        ),
        (
            [
                "cp",
                "-r",
                str(KEYD_EXTENSION_SOURCE),
                str(extension_directory),
            ],
            {"check": True},
        ),
        (
            [
                "gsettings",
                "get",
                "org.gnome.shell",
                "enabled-extensions",
            ],
            {
                "capture_output": True,
                "check": True,
                "text": True,
            },
        ),
        (
            [
                "gsettings",
                "set",
                "org.gnome.shell",
                "enabled-extensions",
                str([KEYD_EXTENSION_UUID]),
            ],
            {"check": True},
        ),
    ]

    assert run_stub.registered_extensions == [KEYD_EXTENSION_UUID]


@pytest.mark.component
def test_ubuntu_application_mapper_install_preserves_registered_extensions(
    system: System,
) -> None:
    """Test that installation preserves existing GNOME extensions."""
    existing_extension = "existing@example.com"
    run_stub = ApplicationMapperRunStub(extension_registered=False)
    run_stub.registered_extensions = [existing_extension]

    implementation = UbuntuKeydApplicationMapper(run=run_stub)
    implementation.install(system)

    assert run_stub.registered_extensions == [
        existing_extension,
        KEYD_EXTENSION_UUID,
    ]


@pytest.mark.component
def test_ubuntu_application_mapper_verify(
    system: System,
    extension_directory: Path,
) -> None:
    """Test verifying the installed Keyd application mapper."""
    run_stub = ApplicationMapperRunStub()
    implementation = UbuntuKeydApplicationMapper(run=run_stub)

    assert implementation.verify(system) is True


@pytest.mark.component
def test_ubuntu_application_mapper_verify_failure(
    system: System,
    extension_directory: Path,
) -> None:
    """Test failed verification when the extension is not registered."""
    run_stub = ApplicationMapperRunStub(extension_registered=False)
    implementation = UbuntuKeydApplicationMapper(run=run_stub)

    assert implementation.verify(system) is False


@pytest.mark.component
def test_ubuntu_application_mapper_install_failure(
    system: System,
) -> None:
    """Test that an installation failure raises an error."""
    run_stub = RunStub(returncode=1)
    implementation = UbuntuKeydApplicationMapper(run=run_stub)

    with pytest.raises(subprocess.CalledProcessError):
        implementation.install(system)


@pytest.mark.component
def test_application_mapper_post_install_instructions(
    system: System,
) -> None:
    """Test the application mapper post-install instructions."""
    component = KeydApplicationMapper()

    assert component.post_install_instructions(system) == (
        "Log out and log back in to load the Keyd GNOME extension.",
    )
