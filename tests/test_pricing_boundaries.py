import pytest

from legacy.pricing import calculate_order_total


@pytest.mark.parametrize(("quantity", "expected"), [(9, 90), (10, 95), (11, 104.5)])
def test_bulk_discount_starts_at_ten(quantity, expected):
    items = [{"quantity": quantity, "price": 10}]
    assert calculate_order_total(items, "regular", None, "local") == expected


@pytest.mark.parametrize(("quantity", "price"), [(-1, 20), (0, 20), (2, -10), (2, 0), (-1, -1)])
def test_nonpositive_lines_are_ignored(quantity, price):
    items = [{"quantity": 1, "price": 40}, {"quantity": quantity, "price": price}]
    assert calculate_order_total(items, "regular", None, "local") == 40


@pytest.mark.parametrize(
    ("price", "expected"), [(500, 500), (501, 475.95), (1000, 950), (1001, 900.9)]
)
def test_regular_thresholds_are_strict(price, expected):
    items = [{"quantity": 1, "price": price}]
    assert calculate_order_total(items, "regular", None, "local") == expected


@pytest.mark.parametrize(
    ("tier", "price", "expected"),
    [
        ("vip", 500, 500),
        ("vip", 600, 540),
        ("vip", 1000, 900),
        ("vip", 1100, 935),
        ("staff", 500, 500),
        ("staff", 600, 510),
        ("staff", 1000, 850),
        ("staff", 1100, 880),
        ("guest", 1100, 1100),
    ],
)
def test_customer_rates(tier, price, expected):
    items = [{"quantity": 1, "price": price}]
    assert calculate_order_total(items, tier, None, "local") == expected


@pytest.mark.parametrize(("price", "expected"), [(300, 300), (301, 251)])
def test_spring_discount_threshold(price, expected):
    items = [{"quantity": 1, "price": price}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == expected


def test_welcome_applies_after_customer_discount():
    items = [{"quantity": 1, "price": 600}]
    assert calculate_order_total(items, "vip", "WELCOME", "local") == 513


def test_bulk_discount_precedes_customer_threshold():
    items = [{"quantity": 10, "price": 52}]
    assert calculate_order_total(items, "regular", None, "local") == 494


@pytest.mark.parametrize(
    ("region", "price", "expected"),
    [("national", 850, 860), ("national", 851, 801), ("abroad", 850, 950), ("abroad", 851, 901)],
)
def test_shipping_uses_discounted_total(region, price, expected):
    items = [{"quantity": 1, "price": price}]
    assert calculate_order_total(items, "guest", "SPRING", region) == expected


def test_empty_order_still_includes_delivery():
    assert calculate_order_total([], "regular", None, "national") == 60


def test_rounding_happens_after_summing_lines():
    items = [{"quantity": 1, "price": 0.004}, {"quantity": 1, "price": 0.004}]
    assert calculate_order_total(items, "regular", None, "local") == 0.01
