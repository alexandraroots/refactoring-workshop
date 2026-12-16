"""Эталонные проверки поведения (для ведущего и для финального кросс-чека).

Запуск из корня проекта:
    pytest facilitator/test_golden.py
Проверить другой модуль (например, эталонный рефакторинг или ветку группы):
    CHECKOUT_MODULE=checkout_reference pytest facilitator/test_golden.py

Публичный контракт, который проверяется:
  * checkout(order, customer, promo=None) возвращает словарь с ключами
    country, customer_type, lines, subtotal, discount_pct, discounted, tax,
    shipping, total, либо None для некорректных данных;
  * daily_report(results) возвращает count, revenue, by_country, by_type, top_sku.
Поле id, тексты print и глобальные счётчики контрактом НЕ являются.
"""
import contextlib
import copy
import importlib
import io
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

from scenarios import REPORT_SETS, SCENARIOS  # noqa: E402

module = importlib.import_module(os.environ.get("CHECKOUT_MODULE", "checkout"))

with open(os.path.join(HERE, "golden.json"), encoding="utf-8") as f:
    GOLDEN = json.load(f)


def assert_same(actual, expected, path="result"):
    if isinstance(expected, dict):
        assert isinstance(actual, dict), path
        assert set(actual) >= set(expected), f"{path}: нет ключей {set(expected) - set(actual)}"
        for key, value in expected.items():
            assert_same(actual[key], value, f"{path}.{key}")
    elif isinstance(expected, list):
        assert len(actual) == len(expected), path
        for i, (a, e) in enumerate(zip(actual, expected)):
            assert_same(a, e, f"{path}[{i}]")
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
        assert actual == pytest.approx(expected, abs=1e-6, rel=0), f"{path}: {actual} != {expected}"
    else:
        assert actual == expected, f"{path}: {actual!r} != {expected!r}"


def run(name):
    _, order, customer, promo = next(s for s in SCENARIOS if s[0] == name)
    with contextlib.redirect_stdout(io.StringIO()):
        return module.checkout(copy.deepcopy(order), copy.deepcopy(customer), promo)


@pytest.mark.parametrize("name", [s[0] for s in SCENARIOS])
def test_checkout_matches_golden(name):
    expected = GOLDEN["checkout"][name]
    actual = run(name)
    if expected is None:
        assert actual is None
    else:
        assert actual is not None
        assert_same(actual, expected)


@pytest.mark.parametrize("case", GOLDEN["report"], ids=lambda c: "+".join(c["names"]) or "empty")
def test_daily_report_matches_golden(case):
    results = [run(n) for n in case["names"]]
    assert_same(module.daily_report(results), case["expected"], "report")
