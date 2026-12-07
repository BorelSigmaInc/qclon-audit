import pytest

from app.core.nocloning import (
    NoCloningViolation,
    exact_clone,
    ket0,
    prepare_bb84,
    simulate_delayed_measurement,
    unknown_nonorthogonal_state,
)


def test_exact_clone_fails_on_unknown():
    with pytest.raises(NoCloningViolation):
        exact_clone(unknown_nonorthogonal_state(seed=1))


def test_orthogonal_clone_ok():
    clone = exact_clone(ket0())
    assert clone.fidelity(ket0()) == 1.0


def test_delayed_measurement_requires_disturbance():
    session = prepare_bb84(n=64, seed=42)
    result = simulate_delayed_measurement(session)
    assert result.disturbed is True
    assert result.qber is not None and result.qber > 0
