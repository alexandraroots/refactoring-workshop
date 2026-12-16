import checkout


def make_customer(kind="regular", country="RU", orders_count=0):
    return {"type": kind, "country": country, "orders_count": orders_count}


def test_empty_order_returns_none():
    assert checkout.checkout([], make_customer()) is None


def test_simple_regular_order_ru():
    order = [{"sku": "A", "price": 1000, "qty": 1}]

    result = checkout.checkout(order, make_customer())

    assert result["subtotal"] == 1000
    assert result["tax"] == 200.0
    assert result["shipping"] == 300
    assert result["total"] == 1500.0


def test_vip_gets_five_percent_and_half_shipping():
    order = [{"sku": "A", "price": 2000, "qty": 1}]

    result = checkout.checkout(order, make_customer("vip", orders_count=5))

    assert result["discount_pct"] == 5
    assert result["shipping"] == 150
    assert result["total"] == 2430.0


def test_loyal_regular_customer_gets_three_percent():
    order = [{"sku": "A", "price": 1000, "qty": 2}]

    result = checkout.checkout(order, make_customer(orders_count=10))

    assert result["discount_pct"] == 3
    assert result["total"] == 2628.0


def test_kazakhstan_tax_and_shipping():
    order = [{"sku": "A", "price": 1000, "qty": 1}]

    result = checkout.checkout(order, make_customer(country="KZ"))

    assert result["tax"] == 120.0
    assert result["shipping"] == 700


def test_freeship_promo_removes_shipping():
    order = [{"sku": "A", "price": 100, "qty": 1}]

    result = checkout.checkout(order, make_customer(), promo="FREESHIP")

    assert result["shipping"] == 0


def test_bulk_discount_from_ten_items():
    order = [{"sku": "A", "price": 100, "qty": 10}]

    result = checkout.checkout(order, make_customer())

    assert result["subtotal"] == 930.0


def test_negative_price_is_rejected():
    order = [{"sku": "A", "price": -5, "qty": 1}]

    assert checkout.checkout(order, make_customer()) is None


def test_custom_log():
    order = [{"sku": "A", "price": 100, "qty": 1}]
    log = []

    result = checkout.checkout(order, make_customer(), log=log)

    assert log == [result["id"]]


def test_checkout_without_log():
    order = [{"sku": "A", "price": 100, "qty": 1}]

    result = checkout.checkout(order, make_customer())

    assert result is not None
