"""Test the environment abstraction."""

import pytest

from diogenos.environment import Environment
from diogenos.system.base import System
from tests.environment.support import FakeFeature


@pytest.mark.environment
def test_features_returns_configured_features() -> None:
    """Return the features supplied during initialization."""
    features = (FakeFeature(),)
    environment = Environment(features)

    assert environment.features is features


@pytest.mark.environment
def test_is_satisfied_when_all_features_are_satisfied(
    system: System,
) -> None:
    """Return true when all features are satisfied."""
    environment = Environment(
        (
            FakeFeature(satisfied=True),
            FakeFeature(satisfied=True),
        ),
    )

    assert environment.is_satisfied(system)


@pytest.mark.environment
def test_is_not_satisfied_when_a_feature_is_unsatisfied(
    system: System,
) -> None:
    """Return false when any feature is unsatisfied."""
    environment = Environment(
        (
            FakeFeature(satisfied=True),
            FakeFeature(satisfied=False),
        ),
    )

    assert not environment.is_satisfied(system)


@pytest.mark.environment
def test_apply_delegates_to_satisfied_features(
    system: System,
) -> None:
    """Delegate application to features that are already satisfied."""
    feature = FakeFeature(satisfied=True)
    environment = Environment((feature,))

    environment.apply(system)

    assert feature.apply_called


@pytest.mark.environment
def test_apply_applies_features_in_order(
    system: System,
) -> None:
    """Apply each feature in its configured order."""
    first = FakeFeature()
    second = FakeFeature()
    environment = Environment((first, second))

    environment.apply(system)

    assert first.apply_called
    assert second.apply_called


@pytest.mark.environment
def test_apply_passes_system_to_features(
    system: System,
) -> None:
    """Pass the system to each feature."""
    feature = FakeFeature()
    environment = Environment((feature,))

    environment.apply(system)

    assert feature.apply_system is system


@pytest.mark.environment
def test_apply_returns_post_install_instructions(
    system: System,
) -> None:
    """Return post-install instructions from applied features."""
    instructions = ("Restart the desktop session.",)
    feature = FakeFeature(instructions=instructions)
    environment = Environment((feature,))

    assert environment.apply(system) == instructions


@pytest.mark.environment
def test_apply_aggregates_post_install_instructions(
    system: System,
) -> None:
    """Aggregate instructions in feature order."""
    first = FakeFeature(instructions=("Restart the desktop session.",))
    second = FakeFeature(instructions=("Log out and log back in.",))
    environment = Environment((first, second))

    assert environment.apply(system) == (
        "Restart the desktop session.",
        "Log out and log back in.",
    )


@pytest.mark.environment
def test_apply_stops_when_a_feature_fails(
    system: System,
) -> None:
    """Stop applying features when one fails."""
    error = RuntimeError("feature application failed")
    first = FakeFeature()
    second = FakeFeature(error=error)
    third = FakeFeature()
    environment = Environment((first, second, third))

    with pytest.raises(RuntimeError, match="feature application failed"):
        environment.apply(system)

    assert first.apply_called
    assert second.apply_called
    assert not third.apply_called


@pytest.mark.environment
def test_apply_raises_when_environment_remains_unsatisfied(
    system: System,
) -> None:
    """Raise an error when application does not satisfy the environment."""
    feature = FakeFeature(satisfied=False)
    environment = Environment((feature,))

    with pytest.raises(RuntimeError, match="remains unsatisfied"):
        environment.apply(system)
