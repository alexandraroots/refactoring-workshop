def validate_order(order, customer):
    """
    проверка входных данных
    """
    if order == None or len(order) == 0:
        print("Empty order")
        return False
    for it in order:
        if not isinstance(it["price"], (int, float)):
            try:
                it["price"] = float(it["price"])
            except:
                print("Bad price for " + it["sku"])
                return False
        if it["price"] < 0:
            print("Negative price for " + it["sku"])
            return False
        if it["qty"] <= 0:
            print("Bad qty for " + it["sku"])
            return False
    if customer["type"] not in ("regular", "vip", "employee"):
        print("Unknown customer type " + customer["type"])
        return False
    return True


def calculate_subtotal(order, customer):
    """
    Расчёт стоимости позиций заказа
    """
    subtotal = 0
    lines = []
    for it in order:
        line = it["price"] * it["qty"]
        cat = it.get("category", "other")
        if it["qty"] >= 10:
            line = line * 0.93
        elif it["qty"] >= 5 and cat == "books":
            line = line * 0.95
        if cat == "electronics" and customer["type"] != "employee":
            line = line * 0.97
        line = round(line, 2)
        lines.append({"sku": it["sku"], "category": cat, "total": line})
        subtotal = subtotal + line
    return subtotal, lines

def checkout(order, customer, promo=None, log=None, order_counter=1):
    if not validate_order(order, customer):
        return None
    
    if log is None:
        log = []

    country = customer.get("country", "RU")

    
    subtotal, lines = calculate_subtotal(order, customer)

    # --- скидка клиента ---
    pct = 0
    if customer["type"] == "vip":
        if customer.get("orders_count", 0) > 50:
            pct = 10
        else:
            pct = 5
    elif customer["type"] == "employee":
        pct = 20
    else:
        if customer.get("orders_count", 0) >= 10:
            pct = 3

    # --- промокод ---
    free_ship = False
    if promo is not None:
        if promo == "SAVE10":
            if customer["type"] != "employee":
                pct = pct + 10
        elif promo == "SAVE15":
            if subtotal > 3000:
                pct = pct + 15
        elif promo == "FREESHIP":
            free_ship = True
        else:
            print("Unknown promo " + promo)
    if pct > 25:
        pct = 25
    discounted = round(subtotal * (1 - pct / 100), 2)

    # --- налог ---
    tax = 0
    for l in lines:
        if subtotal > 0:
            share = l["total"] / subtotal
        else:
            share = 0
        base = discounted * share
        if country == "RU":
            if l["category"] == "books":
                rate = 0.1
            else:
                rate = 0.2
        elif country == "BY":
            rate = 0.2
        elif country == "KZ":
            rate = 0.12
        else:
            rate = 0
        tax = tax + base * rate
    tax = round(tax, 2)

    # --- доставка ---
    shipping = 0
    if not free_ship and discounted < 5000:
        if country == "RU":
            shipping = 300
        elif country == "BY":
            shipping = 500
        elif country == "KZ":
            shipping = 700
        else:
            shipping = 1500
        if customer["type"] == "vip":
            shipping = shipping / 2

    total = round(discounted + tax + shipping, 2)

    # --- вывод и журнал ---
    print("Order #" + str(order_counter))
    for l in lines:
        print("  " + l["sku"] + ": " + str(l["total"]))
    print("Subtotal: " + str(round(subtotal, 2)))
    print("Discount: " + str(pct) + "%")
    print("Tax: " + str(tax))
    print("Shipping: " + str(shipping))
    print("TOTAL: " + str(total))
    log.append(order_counter)

    result = {
        "id": order_counter,
        "country": country,
        "customer_type": customer["type"],
        "lines": lines,
        "subtotal": round(subtotal, 2),
        "discount_pct": pct,
        "discounted": discounted,
        "tax": tax,
        "shipping": shipping,
        "total": total,
    }
    return result


def daily_report(results):
    rep = {"count": 0, "revenue": 0, "by_country": {}, "by_type": {}, "top_sku": None}
    sku_rev = {}
    for r in results:
        if r is None:
            continue
        rep["count"] = rep["count"] + 1
        rep["revenue"] = rep["revenue"] + r["total"]
        if r["country"] in rep["by_country"]:
            rep["by_country"][r["country"]] = rep["by_country"][r["country"]] + r["total"]
        else:
            rep["by_country"][r["country"]] = r["total"]
        if r["customer_type"] in rep["by_type"]:
            rep["by_type"][r["customer_type"]] = rep["by_type"][r["customer_type"]] + r["total"]
        else:
            rep["by_type"][r["customer_type"]] = r["total"]
        for l in r["lines"]:
            if l["sku"] in sku_rev:
                sku_rev[l["sku"]] = sku_rev[l["sku"]] + l["total"]
            else:
                sku_rev[l["sku"]] = l["total"]
    best = None
    for s in sku_rev:
        if best is None or sku_rev[s] > sku_rev[best]:
            best = s
    rep["top_sku"] = best
    rep["revenue"] = round(rep["revenue"], 2)
    for k in rep["by_country"]:
        rep["by_country"][k] = round(rep["by_country"][k], 2)
    for k in rep["by_type"]:
        rep["by_type"][k] = round(rep["by_type"][k], 2)
    return rep


# TODO: удалить, когда перейдём на новую схему скидок
def apply_old_discount(total, pct):
    return total - total * pct / 100


def _debug(order):
    print(order)
