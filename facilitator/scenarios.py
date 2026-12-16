"""Сценарии для эталонных (golden) проверок. Только для ведущего.

Каждый сценарий: (имя, заказ, клиент, промокод).
Порядок и состав не менять: golden.json записан именно по ним.
"""


def item(sku, price, qty, category=None):
    d = {"sku": sku, "price": price, "qty": qty}
    if category is not None:
        d["category"] = category
    return d


REGULAR = {"type": "regular", "country": "RU", "orders_count": 0}

SCENARIOS = [
    ("empty_list", [], REGULAR, None),
    ("none_order", None, REGULAR, None),
    ("price_as_numeric_string", [item("A", "100.5", 2)], REGULAR, None),
    ("price_as_garbage", [item("A", "abc", 1)], REGULAR, None),
    ("negative_price", [item("A", -5, 1)], REGULAR, None),
    ("zero_qty", [item("A", 10, 0)], REGULAR, None),
    ("unknown_customer_type", [item("A", 10, 1)], {"type": "guest", "country": "RU"}, None),
    ("simple_regular_ru", [item("A", 1000, 1)], REGULAR, None),
    ("books_and_other_ru", [item("B", 400, 2, "books"), item("C", 250, 1, "other")], REGULAR, None),
    ("regular_loyal_discount", [item("A", 1000, 2)], {"type": "regular", "country": "RU", "orders_count": 10}, None),
    ("regular_missing_orders_count", [item("A", 1000, 1)], {"type": "regular", "country": "RU"}, None),
    ("missing_country_defaults_ru", [item("A", 1000, 1)], {"type": "regular"}, None),
    ("vip_basic", [item("A", 2000, 1)], {"type": "vip", "country": "RU", "orders_count": 5}, None),
    ("vip_veteran_save10", [item("A", 2000, 2)], {"type": "vip", "country": "RU", "orders_count": 51}, "SAVE10"),
    ("vip_veteran_exactly_50", [item("A", 2000, 2)], {"type": "vip", "country": "RU", "orders_count": 50}, None),
    ("employee_basic", [item("A", 1500, 2, "electronics")], {"type": "employee", "country": "RU"}, None),
    ("employee_save10_ignored", [item("A", 1500, 2)], {"type": "employee", "country": "RU"}, "SAVE10"),
    ("employee_save15_cap", [item("A", 4000, 1)], {"type": "employee", "country": "RU"}, "SAVE15"),
    ("vip_veteran_save15_exact_cap", [item("A", 4000, 1)], {"type": "vip", "country": "RU", "orders_count": 99}, "SAVE15"),
    ("regular_save15_below_threshold", [item("A", 3000, 1)], REGULAR, "SAVE15"),
    ("regular_save15_above_threshold", [item("A", 3000.01, 1)], REGULAR, "SAVE15"),
    ("unknown_promo", [item("A", 1000, 1)], REGULAR, "save10"),
    ("freeship_promo", [item("A", 100, 1)], REGULAR, "FREESHIP"),
    ("bulk_qty_9", [item("A", 100, 9)], REGULAR, None),
    ("bulk_qty_10", [item("A", 100, 10)], REGULAR, None),
    ("books_qty_5_ru", [item("B", 100, 5, "books")], REGULAR, None),
    ("books_qty_10_both_rules", [item("B", 100, 10, "books")], REGULAR, None),
    ("electronics_regular", [item("E", 10000, 1, "electronics")], REGULAR, None),
    ("kz_tax_and_shipping", [item("A", 1000, 1)], {"type": "regular", "country": "KZ"}, None),
    ("by_tax_and_shipping", [item("A", 1000, 1)], {"type": "regular", "country": "BY"}, None),
    ("unknown_country", [item("A", 1000, 1)], {"type": "regular", "country": "US"}, None),
    ("vip_half_shipping_kz", [item("A", 1000, 1)], {"type": "vip", "country": "KZ", "orders_count": 1}, None),
    ("threshold_uses_discounted_not_subtotal", [item("A", 5100, 1)], REGULAR, "SAVE10"),
    ("threshold_exactly_5000", [item("A", 5000, 1)], REGULAR, None),
    ("threshold_just_below_5000", [item("A", 4999.99, 1)], REGULAR, None),
    ("rounding_half_cent_line", [item("A", 2.675, 1)], REGULAR, None),
    ("rounding_many_small_lines", [item("A", 0.1, 3), item("B", 0.2, 3), item("C", 19.99, 3)], REGULAR, None),
    ("rounding_tax_accumulation", [item("A", 33.33, 3, "books"), item("B", 14.97, 7), item("C", 9.99, 1, "books")], REGULAR, None),
    ("zero_price_item", [item("A", 0, 1)], REGULAR, None),
    ("mixed_big_order", [item("E", 15000, 1, "electronics"), item("B", 350, 6, "books"), item("O", 49.9, 12)], {"type": "vip", "country": "RU", "orders_count": 60}, "SAVE10"),
    ("mixed_big_order_kz", [item("E", 15000, 1, "electronics"), item("B", 350, 6, "books"), item("O", 49.9, 12)], {"type": "regular", "country": "KZ", "orders_count": 20}, "SAVE15"),
]

# Наборы результатов для проверки daily_report.
# Каждый набор: список индексов сценариев (по имени), по которым строим отчёт.
REPORT_SETS = [
    ["simple_regular_ru", "books_and_other_ru", "vip_basic", "kz_tax_and_shipping", "empty_list"],
    ["employee_basic", "mixed_big_order", "mixed_big_order_kz", "by_tax_and_shipping", "unknown_country"],
    ["simple_regular_ru", "simple_regular_ru"],
    [],
]
