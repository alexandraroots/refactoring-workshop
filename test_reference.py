"""
Тесты проверяют отдельные функции и кладут границы правил, которые легко сломать.
"""
import logging
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import checkout_refactoring as ref  # noqa: E402
from checkout_refactoring import CustomerType, Item  # noqa: E402


def item(price=100, qty=1, category="other", sku="A"):
    return Item(sku, price, qty, category)


def raw(price=100, qty=1, category="other", sku="A"):
    return {"sku": sku, "price": price, "qty": qty, "category": category}


def customer(kind="regular", country="RU", orders=0):
    return {"type": kind, "country": country, "orders_count": orders}


# ---------- parse_price ----------

def test_parse_price_number_passes_through():
    assert ref.parse_price(10.5) == 10.5


def test_parse_price_numeric_string():
    assert ref.parse_price("12.5") == 12.5


@pytest.mark.parametrize("bad", ["abc", None, [], ""])
def test_parse_price_garbage_is_none(bad):
    assert ref.parse_price(bad) is None


# ---------- parse_items ----------

@pytest.mark.parametrize("order", [None, []])
def test_parse_items_empty_order_is_none(order):
    assert ref.parse_items(order) is None


def test_parse_items_converts_string_price_and_default_category():
    items = ref.parse_items([{"sku": "A", "price": "10", "qty": 2}])
    assert items == [Item("A", 10.0, 2, "other")]


@pytest.mark.parametrize("price", [-1, "abc"])
def test_parse_items_bad_price_is_none(price):
    assert ref.parse_items([raw(price=price)]) is None


@pytest.mark.parametrize("qty", [0, -3])
def test_parse_items_bad_qty_is_none(qty):
    assert ref.parse_items([raw(qty=qty)]) is None


def test_parse_items_does_not_mutate_input():
    order = [{"sku": "A", "price": "10", "qty": 1}]
    ref.parse_items(order)
    assert order[0]["price"] == "10"


# ---------- line_total ----------

def test_line_total_plain():
    assert ref.line_total(item(price=100, qty=2), CustomerType.REGULAR) == 200


def test_line_total_bulk_from_ten():
    assert ref.line_total(item(price=100, qty=9), CustomerType.REGULAR) == 900
    assert ref.line_total(item(price=100, qty=10), CustomerType.REGULAR) == 930


def test_line_total_books_from_five():
    assert ref.line_total(item(price=100, qty=4, category="books"), CustomerType.REGULAR) == 400
    assert ref.line_total(item(price=100, qty=5, category="books"), CustomerType.REGULAR) == 475


def test_line_total_books_discount_does_not_stack_with_bulk():
    # от 10 штук действует только bulk, скидка на книги не добавляется
    assert ref.line_total(item(price=100, qty=10, category="books"), CustomerType.REGULAR) == 930


def test_line_total_electronics_for_all_but_employee():
    e = item(price=100, qty=1, category="electronics")
    assert ref.line_total(e, CustomerType.REGULAR) == 97
    assert ref.line_total(e, CustomerType.VIP) == 97
    assert ref.line_total(e, CustomerType.EMPLOYEE) == 100


def test_line_total_rounds_each_line_to_cents():
    # 0.333 * 3 * 0.93 = 0.92907 -> 0.93 уже на уровне строки
    assert ref.line_total(item(price=0.333, qty=10), CustomerType.REGULAR) == 3.1


# ---------- customer_discount_pct ----------

@pytest.mark.parametrize("kind,orders,expected", [
    (CustomerType.REGULAR, 9, 0),
    (CustomerType.REGULAR, 10, 3),
    (CustomerType.VIP, 50, 5),
    (CustomerType.VIP, 51, 10),
    (CustomerType.EMPLOYEE, 0, 20),
])
def test_customer_discount_pct(kind, orders, expected):
    assert ref.customer_discount_pct(kind, orders) == expected


# ---------- promo_effect ----------

def test_promo_none():
    assert ref.promo_effect(None, CustomerType.REGULAR, 1000) == (0, False)


def test_promo_save10_not_for_employee():
    assert ref.promo_effect("SAVE10", CustomerType.REGULAR, 1000) == (10, False)
    assert ref.promo_effect("SAVE10", CustomerType.EMPLOYEE, 1000) == (0, False)


def test_promo_save15_strictly_above_3000():
    assert ref.promo_effect("SAVE15", CustomerType.REGULAR, 3000) == (0, False)
    assert ref.promo_effect("SAVE15", CustomerType.REGULAR, 3000.01) == (15, False)


def test_promo_freeship():
    assert ref.promo_effect("FREESHIP", CustomerType.REGULAR, 100) == (0, True)


def test_promo_unknown_logs_warning_and_does_nothing(caplog):
    with caplog.at_level(logging.WARNING):
        assert ref.promo_effect("NOPE", CustomerType.REGULAR, 100) == (0, False)
    assert "Unknown promo NOPE" in caplog.text


# ---------- tax_rate / calc_tax ----------

@pytest.mark.parametrize("country,category,expected", [
    ("RU", "other", 0.2),
    ("RU", "books", 0.1),
    ("BY", "books", 0.2),   # льгота на книги только в RU
    ("KZ", "other", 0.12),
    ("KZ", "books", 0.12),
    ("DE", "other", 0),
])
def test_tax_rate(country, category, expected):
    assert ref.tax_rate(country, category) == expected


def test_calc_tax_shares_discount_between_lines():
    lines = [{"total": 100, "category": "other"}, {"total": 100, "category": "books"}]
    # скидка 50% -> база 100 на строку-долю 0.5 каждая: 50*0.2 + 50*0.1 = 15
    assert ref.calc_tax(lines, 200, 100, "RU") == 15


def test_calc_tax_zero_subtotal_has_no_tax():
    assert ref.calc_tax([{"total": 0, "category": "other"}], 0, 0, "RU") == 0


# ---------- calc_shipping ----------

@pytest.mark.parametrize("country,expected", [("RU", 300), ("BY", 500), ("KZ", 700), ("DE", 1500)])
def test_shipping_by_country(country, expected):
    assert ref.calc_shipping(country, CustomerType.REGULAR, 100, False) == expected


def test_shipping_free_from_5000_after_discount():
    assert ref.calc_shipping("RU", CustomerType.REGULAR, 4999.99, False) == 300
    assert ref.calc_shipping("RU", CustomerType.REGULAR, 5000, False) == 0


def test_shipping_free_with_promo():
    assert ref.calc_shipping("DE", CustomerType.REGULAR, 100, True) == 0


def test_shipping_vip_pays_half():
    assert ref.calc_shipping("RU", CustomerType.VIP, 100, False) == 150
    assert ref.calc_shipping("DE", CustomerType.VIP, 100, False) == 750


# ---------- checkout ----------

def test_checkout_simple_ru_order():
    r = ref.checkout([raw(price=1000, qty=1)], customer())
    assert r == {
        "country": "RU", "customer_type": "regular",
        "lines": [{"sku": "A", "category": "other", "total": 1000}],
        "subtotal": 1000, "discount_pct": 0, "discounted": 1000,
        "tax": 200, "shipping": 300, "total": 1500,
    }


def test_checkout_has_no_global_state():
    a = ref.checkout([raw()], customer())
    b = ref.checkout([raw()], customer())
    assert a == b
    assert "id" not in a


def test_checkout_does_not_mutate_input():
    order = [{"sku": "A", "price": "100", "qty": 1}]
    ref.checkout(order, customer())
    assert order == [{"sku": "A", "price": "100", "qty": 1}]


@pytest.mark.parametrize("order", [None, [], [raw(price=-1)], [raw(qty=0)], [raw(price="x")]])
def test_checkout_invalid_order_is_none(order):
    assert ref.checkout(order, customer()) is None


def test_checkout_unknown_customer_type_is_none(caplog):
    with caplog.at_level(logging.WARNING):
        assert ref.checkout([raw()], customer("gold")) is None
    assert "Unknown customer type gold" in caplog.text


def test_checkout_country_defaults_to_ru():
    r = ref.checkout([raw()], {"type": "regular"})
    assert r["country"] == "RU"


def test_checkout_discount_is_capped_at_25():
    # employee 20 + SAVE15 15 = 35 -> 25
    r = ref.checkout([raw(price=5000)], customer("employee"), promo="SAVE15")
    assert r["discount_pct"] == 25


def test_checkout_discounts_add_up_not_multiply():
    # vip-ветеран 10 + SAVE10 10 = 20 (а не 19)
    r = ref.checkout([raw(price=1000)], customer("vip", orders=51), promo="SAVE10")
    assert r["discount_pct"] == 20
    assert r["discounted"] == 800


def test_checkout_free_shipping_threshold_uses_discounted_amount():
    # subtotal 5100 >= 5000, но после SAVE10 это 4590 < 5000 -> доставка платная
    r = ref.checkout([raw(price=5100)], customer(), promo="SAVE10")
    assert r["discounted"] == 4590
    assert r["shipping"] == 300


def test_checkout_freeship_promo():
    r = ref.checkout([raw(price=100)], customer(), promo="FREESHIP")
    assert r["shipping"] == 0


def test_checkout_total_is_discounted_plus_tax_plus_shipping():
    r = ref.checkout([raw(price=800, qty=3, category="books")], customer("vip", "KZ", 60), promo="SAVE10")
    assert r["total"] == round(r["discounted"] + r["tax"] + r["shipping"], 2)


# ---------- format_receipt ----------

def test_format_receipt():
    r = ref.checkout([raw(price=1000)], customer())
    assert ref.format_receipt(r) == "\n".join([
        "  A: 1000", "Subtotal: 1000", "Discount: 0%", "Tax: 200.0", "Shipping: 300", "TOTAL: 1500.0",
    ])


# ---------- daily_report ----------

def test_daily_report_empty():
    assert ref.daily_report([]) == {
        "count": 0, "revenue": 0, "by_country": {}, "by_type": {}, "top_sku": None,
    }


def test_daily_report_skips_none_and_aggregates():
    r1 = ref.checkout([raw(price=1000, sku="X")], customer("regular", "RU"))
    r2 = ref.checkout([raw(price=3000, sku="Y")], customer("vip", "BY"))
    rep = ref.daily_report([r1, None, r2])
    assert rep["count"] == 2
    assert rep["revenue"] == round(r1["total"] + r2["total"], 2)
    assert rep["by_country"] == {"RU": r1["total"], "BY": r2["total"]}
    assert rep["by_type"] == {"regular": r1["total"], "vip": r2["total"]}
    assert rep["top_sku"] == "Y"
