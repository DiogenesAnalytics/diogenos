"""Define the Keyd application mapper component."""

import ast
import subprocess
from pathlib import Path
from typing import Callable
from typing import List
from typing import Optional
from typing import Tuple

from diogenos.component import Component
from diogenos.component import ComponentImplementation
from diogenos.component import UbuntuComponentImplementation
from diogenos.component.dependency import Dependency
from diogenos.component.implementation.method import InstallMethodType
from diogenos.system.base import System


KEYD_EXTENSION_SOURCE = Path("/usr/local/share/keyd/gnome-extension-45")
KEYD_EXTENSION_UUID = "keyd@keyd.rvaiya.github.com"


def _get_extension_directory() -> Path:
    """Return the Keyd GNOME extension directory."""
    return Path.home() / ".local/share/gnome-shell/extensions" / KEYD_EXTENSION_UUID


def _is_extension_installed() -> bool:
    """Determine whether the Keyd GNOME extension is installed."""
    extension_directory = _get_extension_directory()

    return (extension_directory / "extension.js").is_file() and (
        extension_directory / "metadata.json"
    ).is_file()


def _get_registered_extensions(
    run: Callable[..., subprocess.CompletedProcess[str]],
) -> List[str]:
    """Return the UUIDs registered in GNOME's enabled extensions setting."""
    result = run(
        ["gsettings", "get", "org.gnome.shell", "enabled-extensions"],
        capture_output=True,
        check=True,
        text=True,
    )

    output = result.stdout.strip()

    if output.startswith("@as "):
        output = output[4:]

    extensions = ast.literal_eval(output)

    if not isinstance(extensions, list) or not all(
        isinstance(extension, str) for extension in extensions
    ):
        raise ValueError("Invalid GNOME enabled-extensions setting")

    return extensions


def _is_extension_registered(
    run: Callable[..., subprocess.CompletedProcess[str]],
) -> bool:
    """Determine whether the Keyd GNOME extension is registered."""
    return KEYD_EXTENSION_UUID in _get_registered_extensions(run)


class UbuntuKeydApplicationMapper(UbuntuComponentImplementation):
    """Define the Ubuntu implementation of the Keyd application mapper."""

    def __init__(
        self,
        run: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
    ) -> None:
        """Initialize the Ubuntu application mapper."""
        self._run = run

    def install(
        self,
        system: System,
        method: Optional[InstallMethodType] = None,
    ) -> None:
        """Install and register the Keyd application mapper."""
        extension_directory = _get_extension_directory()

        self._run(
            ["rm", "-rf", str(extension_directory)],
            check=True,
        )
        self._run(
            ["mkdir", "-p", str(extension_directory.parent)],
            check=True,
        )
        self._run(
            ["cp", "-r", str(KEYD_EXTENSION_SOURCE), str(extension_directory)],
            check=True,
        )

        registered_extensions = _get_registered_extensions(self._run)

        if KEYD_EXTENSION_UUID not in registered_extensions:
            registered_extensions.append(KEYD_EXTENSION_UUID)

            self._run(
                [
                    "gsettings",
                    "set",
                    "org.gnome.shell",
                    "enabled-extensions",
                    str(registered_extensions),
                ],
                check=True,
            )

    def verify(self, system: System) -> bool:
        """Verify that the extension is installed and registered."""
        return _is_extension_installed() and _is_extension_registered(self._run)


class KeydApplicationMapper(Component):
    """Represent the Keyd application mapper."""

    registry_id = "keyd.application_mapper"

    def __init__(
        self,
        run: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
    ) -> None:
        """Initialize the Keyd application mapper."""
        self._run = run

    def dependencies(self) -> Tuple[Dependency, ...]:
        """Return the component dependencies."""
        return (
            Dependency("keyd.config.user"),
            Dependency("gnome.gjs"),
        )

    def is_satisfied(self, system: System) -> bool:
        """Determine whether the application mapper is installed and registered."""
        return _is_extension_installed() and _is_extension_registered(self._run)

    def implementations(
        self,
    ) -> Tuple[ComponentImplementation, ...]:
        """Return the available application mapper implementations."""
        return (UbuntuKeydApplicationMapper(run=self._run),)

    def post_install_instructions(
        self,
        system: System,
    ) -> Tuple[str, ...]:
        """Return instructions for activating the GNOME extension."""
        return ("Log out and log back in to load the Keyd GNOME extension.",)
