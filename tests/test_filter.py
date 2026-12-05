import math

import pytest

from bloom import BloomFilter, optimal_params


def test_optimal_params_match_formulas():
    m, k = optimal_params(1000, 0.01)
    assert m == math.ceil(-1000 * math.log(0.01) / (math.log(2) ** 2))
    assert k == round(m / 1000 * math.log(2))


def test_no_false_negatives():
    bf = BloomFilter(2000, 0.01)
    items = [f"user-{i}" for i in range(2000)]
    bf.update(items)
    assert all(it in bf for it in items)


def test_false_positive_rate_near_target():
    n = 3000
    bf = BloomFilter(n, 0.02)
    bf.update(range(n))
    fp = sum(1 for i in range(100000, 130000) if i in bf) / 30000
    assert fp < 0.05          # target 2%, allow slack for one random draw
    assert fp > 0.0           # a filter that never says yes would be broken


def test_byte_size_and_fill():
    bf = BloomFilter(100, 0.05)
    assert bf.byte_size == math.ceil(bf.m / 8)
    assert bf.fill_ratio == 0.0
    bf.add("x")
    assert 0 < bf.fill_ratio <= 1.0


def test_different_types():
    bf = BloomFilter(10, 0.1)
    bf.update(["a", 42, b"raw"])
    assert "a" in bf and 42 in bf and b"raw" in bf
    assert "b" not in bf


def test_unsupported_type_raises():
    bf = BloomFilter(10)
    with pytest.raises(TypeError):
        bf.add(3.5)


def test_bad_params():
    with pytest.raises(ValueError):
        optimal_params(0, 0.1)
    with pytest.raises(ValueError):
        optimal_params(10, 1.5)
