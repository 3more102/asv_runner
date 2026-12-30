import math

import pytest

from asv_runner.statistics import LaplacePosterior


@pytest.mark.parametrize("point", [-2.5, 0.0, 7.25])
@pytest.mark.parametrize("count", [2, 3, 5])
def test_degenerate_posterior_cdf(point, count):
    posterior = LaplacePosterior([point] * count)
    assert posterior.cdf(point - 1) == 0
    assert posterior.cdf(point) == 1
    assert posterior.cdf(point + 1) == 1
    assert posterior.cdf(-math.inf) == 0
    assert posterior.cdf(math.inf) == 1


@pytest.mark.parametrize("sample", [[1.0, 1.0], [0.0, 2.0]])
def test_posterior_cdf_nan(sample):
    assert math.isnan(LaplacePosterior(sample).cdf(math.nan))


def test_nondegenerate_posterior_cdf():
    posterior = LaplacePosterior([-1.0, 1.0])
    assert posterior.cdf(0) == pytest.approx(0.5)
    assert posterior.cdf(-math.inf) == 0
    assert posterior.cdf(math.inf) == 1
