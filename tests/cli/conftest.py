"""Define shared CLI test fixtures."""

from unittest.mock import Mock

import pytest
from pytest import MonkeyPatch

from diogenos.cli.environment import check as environment_check
from diogenos.cli.environment import features as environment_features
from diogenos.cli.environment import install as environment_install
from diogenos.cli.environment import list as environment_list
from diogenos.cli.feature import check
from diogenos.cli.feature import components
from diogenos.cli.feature import install
from diogenos.cli.feature import list
from diogenos.system.base import System


@pytest.fixture
def registry(monkeypatch: MonkeyPatch) -> Mock:
    """Provide a mocked feature and environment registry."""
    registry = Mock()

    for module in (list, check, install, components):
        monkeypatch.setattr(
            module,
            "FeatureRegistry",
            lambda: registry,
        )

    for module in (
        environment_list,
        environment_check,
        environment_install,
        environment_features,
    ):
        monkeypatch.setattr(
            module,
            "EnvironmentRegistry",
            lambda: registry,
        )

    return registry


@pytest.fixture
def detector(monkeypatch: MonkeyPatch, system: System) -> Mock:
    """Provide a mocked system detector."""
    detector = Mock()
    detector.detect.return_value = system

    for module in (check, install, components, environment_check, environment_install):
        monkeypatch.setattr(
            module,
            "SystemDetector",
            lambda: detector,
        )

    return detector
