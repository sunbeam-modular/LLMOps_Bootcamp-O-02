import random

from observability.drift_check import psi


def test_psi_same_distribution_is_small():
    rnd = random.Random(1)
    a = [rnd.gauss(0, 1) for _ in range(2000)]
    b = [rnd.gauss(0, 1) for _ in range(2000)]
    assert psi(a, b) < 0.1


def test_psi_shifted_distribution_is_large():
    rnd = random.Random(1)
    a = [rnd.gauss(0, 1) for _ in range(2000)]
    b = [rnd.gauss(2, 1) for _ in range(2000)]
    assert psi(a, b) > 0.25
