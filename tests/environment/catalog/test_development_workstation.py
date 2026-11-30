"""Test the development workstation environment."""

import pytest

from diogenos.environment.catalog.development_workstation import DevelopmentWorkstation
from diogenos.feature.catalog.docker import Docker
from diogenos.feature.catalog.firefox import Firefox
from diogenos.feature.catalog.git import Git
from diogenos.feature.catalog.gnome_dark_mode import GnomeDarkMode
from diogenos.feature.catalog.gnome_terminal import GnomeTerminal
from diogenos.feature.catalog.gnupg import GnuPG
from diogenos.feature.catalog.gopass import GoPass
from diogenos.feature.catalog.macos_keyboard import MacOSKeyboard
from diogenos.feature.catalog.pulsar import Pulsar
from diogenos.feature.catalog.tmux import Tmux
from diogenos.feature.catalog.zed import Zed


@pytest.mark.environment
def test_registry_id() -> None:
    """Expose the development workstation registry ID."""
    environment = DevelopmentWorkstation()

    assert environment.registry_id == "development_workstation"


@pytest.mark.environment
def test_features() -> None:
    """Configure the expected features in order."""
    environment = DevelopmentWorkstation()

    assert tuple(type(feature) for feature in environment.features) == (
        Docker,
        Firefox,
        Git,
        GnomeDarkMode,
        GnomeTerminal,
        GnuPG,
        GoPass,
        MacOSKeyboard,
        Pulsar,
        Tmux,
        Zed,
    )
