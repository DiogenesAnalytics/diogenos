"""Test environment registry configuration."""

from unittest.mock import patch

import pytest

import diogenos.environment.catalog
from diogenos.environment.base import Environment
from diogenos.environment.registry import EnvironmentRegistry


@pytest.mark.registry
@pytest.mark.environment
def test_registry_configures_environment_catalog() -> None:
    """Verify that the registry is configured for the environment catalog."""
    with patch(
        "diogenos.environment.registry.Registry.__init__",
        return_value=None,
    ) as initialize:
        EnvironmentRegistry()

    assert initialize.call_args.kwargs == {
        "base_class": Environment,
        "package_name": diogenos.environment.catalog.__name__,
        "package_path": diogenos.environment.catalog.__path__,
        "item_name": "environment",
    }
