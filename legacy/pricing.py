"""Розрахунок вартості замовлення."""

BULK_QUANTITY = 10
BULK_RATE = 0.05
LOWER_THRESHOLD = 500
UPPER_THRESHOLD = 1000
CUSTOMER_RATES = {
    "regular": (0.05, 0.10),
    "vip": (0.10, 0.15),
    "staff": (0.15, 0.20),
}
WELCOME_RATE = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT = 50
SHIPPING_THRESHOLD = 800
NATIONAL_FEE = 60
INTERNATIONAL_FEE = 150
REDUCED_INTERNATIONAL_FEE = 100


def _subtotal(items):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if not (quantity > 0 and item["price"] > 0):
            continue
        line = item["price"] * quantity
        if quantity >= BULK_QUANTITY:
            line -= line * BULK_RATE
        total += line
    return total


def _customer_discount(total, customer_type):
    rates = CUSTOMER_RATES.get(customer_type)
    if rates is None or total <= LOWER_THRESHOLD:
        return 0
    lower_rate, upper_rate = rates
    return total * (upper_rate if total > UPPER_THRESHOLD else lower_rate)


def _delivery(total, region):
    if region == "local":
        return 0
    reduced = total > SHIPPING_THRESHOLD
    if region == "national":
        return 0 if reduced else NATIONAL_FEE
    return REDUCED_INTERNATIONAL_FEE if reduced else INTERNATIONAL_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    total = _subtotal(items)
    total -= _customer_discount(total, customer_type)
    if promo_code == "WELCOME":
        total -= total * WELCOME_RATE
    elif promo_code == "SPRING" and total > SPRING_THRESHOLD:
        total -= SPRING_DISCOUNT

    return round(max(total + _delivery(total, region), 0), 2)
