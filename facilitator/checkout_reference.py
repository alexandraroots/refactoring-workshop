"""Один из возможных вариантов рефакторинга checkout.py (для ведущего).

Это не «единственно правильный» ответ, а ориентир: что можно получить, если
идти маленькими шагами под защитой тестов. Арифметика сохранена один в один
(порядок умножений и округлений), иначе копейки поплывут.
"""
import logging
from dataclasses import dataclass
from enum import Enum
from typing import Optional

logger = logging.getLogger(__name__)

FREE_SHIPPING_THRESHOLD = 5000
MAX_DISCOUNT_PCT = 25
SAVE15_MIN_SUBTOTAL = 3000
BULK_QTY, BULK_FACTOR = 10, 0.93
BOOKS_BULK_QTY, BOOKS_BULK_FACTOR = 5, 0.95
ELECTRONICS_FACTOR = 0.97
VETERAN_ORDERS = 50
LOYAL_ORDERS = 10
SHIPPING_BY_COUNTRY = {"RU": 300, "BY": 500, "KZ": 700}
DEFAULT_SHIPPING = 1500
TAX_BY_COUNTRY = {"RU": 0.2, "BY": 0.2, "KZ": 0.12}
RU_BOOKS_TAX = 0.1


class CustomerType(str, Enum):
    REGULAR = "regular"
    VIP = "vip"
    EMPLOYEE = "employee"


@dataclass(frozen=True)
class Item:
    sku: str
    price: float
    qty: int
    category: str = "other"


def parse_price(value) -> Optional[float]:
    if isinstance(value, (int, float)):
        return value
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_items(order) -> Optional[list]:
    if not order:
        logger.warning("Empty order")
        return None
    items = []
    for raw in order:
        price = parse_price(raw["price"])
        if price is None or price < 0:
            logger.warning("Bad price for %s", raw["sku"])
            return None
        if raw["qty"] <= 0:
            logger.warning("Bad qty for %s", raw["sku"])
            return None
        items.append(Item(raw["sku"], price, raw["qty"], raw.get("category", "other")))
    return items


def line_total(item: Item, customer_type: CustomerType) -> float:
    total = item.price * item.qty
    if item.qty >= BULK_QTY:
        total = total * BULK_FACTOR
    elif item.qty >= BOOKS_BULK_QTY and item.category == "books":
        total = total * BOOKS_BULK_FACTOR
    if item.category == "electronics" and customer_type != CustomerType.EMPLOYEE:
        total = total * ELECTRONICS_FACTOR
    return round(total, 2)


def customer_discount_pct(customer_type: CustomerType, orders_count: int) -> int:
    if customer_type == CustomerType.VIP:
        return 10 if orders_count > VETERAN_ORDERS else 5
    if customer_type == CustomerType.EMPLOYEE:
        return 20
    return 3 if orders_count >= LOYAL_ORDERS else 0


def promo_effect(promo, customer_type: CustomerType, subtotal: float):
    """Возвращает (добавка к скидке в процентах, бесплатная ли доставка)."""
    if promo is None:
        return 0, False
    if promo == "SAVE10":
        return (0 if customer_type == CustomerType.EMPLOYEE else 10), False
    if promo == "SAVE15":
        return (15 if subtotal > SAVE15_MIN_SUBTOTAL else 0), False
    if promo == "FREESHIP":
        return 0, True
    logger.warning("Unknown promo %s", promo)
    return 0, False


def tax_rate(country: str, category: str) -> float:
    if country == "RU" and category == "books":
        return RU_BOOKS_TAX
    return TAX_BY_COUNTRY.get(country, 0)


def calc_tax(lines, subtotal, discounted, country) -> float:
    tax = 0
    for line in lines:
        share = line["total"] / subtotal if subtotal > 0 else 0
        tax = tax + discounted * share * tax_rate(country, line["category"])
    return round(tax, 2)


def calc_shipping(country, customer_type, discounted, free_shipping) -> float:
    if free_shipping or discounted >= FREE_SHIPPING_THRESHOLD:
        return 0
    cost = SHIPPING_BY_COUNTRY.get(country, DEFAULT_SHIPPING)
    return cost / 2 if customer_type == CustomerType.VIP else cost


def checkout(order, customer, promo=None):
    items = parse_items(order)
    if items is None:
        return None
    try:
        customer_type = CustomerType(customer["type"])
    except ValueError:
        logger.warning("Unknown customer type %s", customer["type"])
        return None
    country = customer.get("country", "RU")

    lines = [
        {"sku": i.sku, "category": i.category, "total": line_total(i, customer_type)}
        for i in items
    ]
    subtotal = sum(line["total"] for line in lines)

    pct = customer_discount_pct(customer_type, customer.get("orders_count", 0))
    promo_pct, free_shipping = promo_effect(promo, customer_type, subtotal)
    pct = min(pct + promo_pct, MAX_DISCOUNT_PCT)
    discounted = round(subtotal * (1 - pct / 100), 2)

    tax = calc_tax(lines, subtotal, discounted, country)
    shipping = calc_shipping(country, customer_type, discounted, free_shipping)
    total = round(discounted + tax + shipping, 2)

    return {
        "country": country,
        "customer_type": customer_type.value,
        "lines": lines,
        "subtotal": round(subtotal, 2),
        "discount_pct": pct,
        "discounted": discounted,
        "tax": tax,
        "shipping": shipping,
        "total": total,
    }


def format_receipt(result) -> str:
    rows = [f"  {line['sku']}: {line['total']}" for line in result["lines"]]
    rows += [
        f"Subtotal: {result['subtotal']}",
        f"Discount: {result['discount_pct']}%",
        f"Tax: {result['tax']}",
        f"Shipping: {result['shipping']}",
        f"TOTAL: {result['total']}",
    ]
    return "\n".join(rows)


def daily_report(results):
    valid = [r for r in results if r is not None]
    by_country, by_type, by_sku = {}, {}, {}
    revenue = 0
    for r in valid:
        revenue = revenue + r["total"]
        by_country[r["country"]] = by_country.get(r["country"], 0) + r["total"]
        by_type[r["customer_type"]] = by_type.get(r["customer_type"], 0) + r["total"]
        for line in r["lines"]:
            by_sku[line["sku"]] = by_sku.get(line["sku"], 0) + line["total"]
    return {
        "count": len(valid),
        "revenue": round(revenue, 2),
        "by_country": {k: round(v, 2) for k, v in by_country.items()},
        "by_type": {k: round(v, 2) for k, v in by_type.items()},
        "top_sku": max(by_sku, key=by_sku.get, default=None),
    }
