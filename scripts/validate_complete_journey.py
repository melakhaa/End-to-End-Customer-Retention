"""Profile the original Complete Journey transaction file without modifying it."""

import csv
from collections import Counter, defaultdict
from math import isfinite
from pathlib import Path
from statistics import median

PATH = Path("data/transaction_data.csv")
FIELDS = "household_key BASKET_ID DAY PRODUCT_ID QUANTITY SALES_VALUE STORE_ID RETAIL_DISC TRANS_TIME WEEK_NO COUPON_DISC COUPON_MATCH_DISC".split()
INTEGER_FIELDS = {0, 1, 2, 3, 4, 6, 8, 9}


def main():
    blanks, invalid_numbers, flags = Counter(), Counter(), Counter()
    minima, maxima = {}, {}
    baskets, conflicts, paid_baskets = {}, set(), set()
    basket_product_keys = set()
    repeated_basket_product = 0
    with PATH.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        fields = next(reader)
        assert fields == FIELDS, f"Unexpected CSV header: {fields}"
        for rows, row in enumerate(reader, 1):
            if len(row) != len(fields):
                flags["wrong row width"] += 1
                continue
            values = []
            for i, (field, raw) in enumerate(zip(fields, row, strict=True)):
                value = None
                if not raw.strip():
                    blanks[field] += 1
                else:
                    try:
                        value = int(raw) if i in INTEGER_FIELDS else float(raw)
                        if i not in INTEGER_FIELDS and not isfinite(value):
                            raise ValueError
                    except ValueError:
                        invalid_numbers[field] += 1
                        value = None
                    else:
                        minima[field] = min(minima.get(field, value), value)
                        maxima[field] = max(maxima.get(field, value), value)
                values.append(value)
            if None in values:
                continue
            hh, basket, day, product, qty, sales, store, retail, time, week, coupon, match = values
            metadata = hh, day, store, time, week
            if baskets.setdefault(basket, metadata) != metadata:
                conflicts.add(basket)
            key = basket, product
            repeated_basket_product += key in basket_product_keys
            basket_product_keys.add(key)
            if qty > 0 and sales > 0:
                paid_baskets.add(basket)
            for label, applies in (
                ("nonpositive household/basket/day", min(hh, basket, day) <= 0),
                ("invalid HHMM", not (0 <= time // 100 < 24 and 0 <= time % 100 < 60)),
                ("nonpositive quantity", qty <= 0),
                ("negative sales", sales < 0),
                ("zero sales", sales == 0),
                ("nonzero coupon or coupon match", coupon != 0 or match != 0),
            ):
                if applies:
                    flags[label] += 1

    print(f"Rows: {rows:,}; columns: {len(fields)}")
    print("Blanks:", dict(blanks), "Invalid numbers:", dict(invalid_numbers))
    print("Ranges:", {field: (minima[field], maxima[field]) for field in fields if field in minima})
    print("Flagged rows:", dict(flags))
    print("Baskets:", len(baskets), "Conflicting household/day/store/time/week:", len(conflicts))
    print("Repeated basket/product rows beyond first:", repeated_basket_product)
    print("Baskets with no positive-quantity, positive-sales line:", len(baskets) - len(paid_baskets))
    days = Counter(day for _, day, _, _, _ in baskets.values())
    start, end = min(days), max(days)
    print("Observed day range:", (start, end), "Missing days inside range:", len(set(range(start, end + 1)) - days.keys()))
    print("First/last seven days (baskets):", [days[d] for d in range(start, start + 7)], [days[d] for d in range(end - 6, end + 1)])
    histories = defaultdict(list)
    for basket in paid_baskets - conflicts:
        hh, day, _, time, _ = baskets[basket]
        histories[hh].append((day, time))
    assert sum(map(len, histories.values())) == len(paid_baskets - conflicts)
    assert sum(days.values()) == len(baskets)
    counts = [len(history) for history in histories.values()]
    print("Households (all baskets / paid candidate):", len({b[0] for b in baskets.values()}), len(histories))
    print("Paid candidate baskets per household (min/median/max):", min(counts), median(counts), max(counts))
    print("Households with multiple candidate baskets:", sum(n > 1 for n in counts))
    distinct_days = [sorted({day for day, _ in history}) for history in histories.values()]
    gaps = [days[1] - days[0] for days in distinct_days if len(days) > 1]
    print("Households with a later shopping day:", len(gaps), "Median first-to-next observed shopping day gap:", median(gaps))
    print("Households with any same day/time baskets:", sum(len(h) != len(set(h)) for h in histories.values()))
    print("Potential follow-up denominators (observed last day; not a completeness claim):", {
        window: sum(days[0] + window <= end for days in distinct_days) for window in (30, 60, 90)
    })


if __name__ == "__main__":
    main()
