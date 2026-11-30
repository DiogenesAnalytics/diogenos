"""Define the development workstation environment."""

from diogenos.environment import Environment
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


class DevelopmentWorkstation(Environment):
    """Represent a development workstation environment."""

    registry_id = "development_workstation"

    def __init__(self) -> None:
        """Initialize the development workstation environment."""
        super().__init__(
            features=(
                Docker(),
                Firefox(),
                Git(),
                GnomeDarkMode(),
                GnomeTerminal(),
                GnuPG(),
                GoPass(),
                MacOSKeyboard(),
                Pulsar(),
                Tmux(),
                Zed(),
            ),
        )
