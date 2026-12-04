import pytest

from orderlab.pricing import final_total, subtotal


# Level 1: subtotal
def test_subtotal_normal():
    assert subtotal(10_000, 2) == 20_000


def test_subtotal_zero():
    assert subtotal(0, 3) == 0


def test_subtotal_negative():
    with pytest.raises(ValueError):
        subtotal(-100, 2)


# Level 2: final_total (discount + shipping)
@pytest.mark.parametrize(
    "price, qty, discount, expected",
    [
        (10_000, 2, 0, 23_000),  # normal: shipping added
        (49_999, 1, 0, 52_999),  # boundary: just below free shipping
        (50_000, 1, 0, 50_000),  # boundary: exactly free shipping
        (50_001, 1, 0, 50_001),  # boundary: just above free shipping
        (10_000, 2, 10, 21_000),  # 10% discount then shipping
        (0, 3, 0, 0),  # zero amount: no shipping
        (10_000, 1, 100, 0),  # 100% discount: no shipping
    ],
)
def test_final_total(price, qty, discount, expected):
    assert final_total(price, qty, discount) == expected


def test_discount_below_zero():
    with pytest.raises(ValueError):
        final_total(10_000, 2, -1)


def test_discount_over_100():
    with pytest.raises(ValueError, match="invalid discount"):
        final_total(10_000, 2, 101)
