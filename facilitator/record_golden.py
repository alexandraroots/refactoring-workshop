"""Записывает golden.json по исходному (legacy) checkout.py.

Запускать один раз, из корня проекта:  python facilitator/record_golden.py
Результат не содержит id заказа и ничего, что зависит от глобального состояния.
"""
import contextlib
import copy
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

import checkout  # noqa: E402
from scenarios import REPORT_SETS, SCENARIOS  # noqa: E402


def strip(result):
    if result is None:
        return None
    return {k: v for k, v in result.items() if k != "id"}


def main():
    golden = {"checkout": {}, "report": []}
    results = {}
    for name, order, customer, promo in SCENARIOS:
        with contextlib.redirect_stdout(io.StringIO()):
            res = checkout.checkout(copy.deepcopy(order), copy.deepcopy(customer), promo)
        results[name] = res
        golden["checkout"][name] = strip(res)
    for names in REPORT_SETS:
        golden["report"].append({"names": names, "expected": checkout.daily_report([results[n] for n in names])})
    path = os.path.join(HERE, "golden.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(golden, f, ensure_ascii=False, indent=1)
    print("written", path, len(golden["checkout"]), "scenarios")


if __name__ == "__main__":
    main()
