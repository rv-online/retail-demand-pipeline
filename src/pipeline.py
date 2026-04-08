from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Iterable


REQUIRED_FIELDS = {
    "order_id",
    "order_ts",
    "region",
    "product",
    "units",
    "unit_price",
}


@dataclass(frozen=True)
class OrderRecord:
    order_id: str
    order_ts: str
    region: str
    product: str
    units: int
    unit_price: float

    @property
    def revenue(self) -> float:
        return round(self.units * self.unit_price, 2)

    @property
    def order_date(self) -> str:
        return datetime.fromisoformat(self.order_ts).date().isoformat()


def parse_row(row: dict[str, str]) -> OrderRecord:
    missing = REQUIRED_FIELDS.difference(row)
    if missing:
        raise ValueError(f"missing fields: {sorted(missing)}")
    units = int(row["units"])
    unit_price = float(row["unit_price"])
    if units <= 0:
        raise ValueError("units must be positive")
    if unit_price <= 0:
        raise ValueError("unit_price must be positive")
    datetime.fromisoformat(row["order_ts"])
    return OrderRecord(
        order_id=row["order_id"].strip(),
        order_ts=row["order_ts"].strip(),
        region=row["region"].strip(),
        product=row["product"].strip(),
        units=units,
        unit_price=unit_price,
    )


def load_orders(csv_path: Path) -> tuple[list[OrderRecord], list[dict[str, str]]]:
    accepted: list[OrderRecord] = []
    rejected: list[dict[str, str]] = []
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            try:
                accepted.append(parse_row(row))
            except Exception as exc:  # deliberate collection for data quality report
                rejected.append({"row": json.dumps(row), "error": str(exc)})
    return accepted, rejected


def summarize(orders: Iterable[OrderRecord], rejected_count: int) -> dict[str, object]:
    by_region: dict[str, float] = defaultdict(float)
    by_product: dict[str, int] = defaultdict(int)
    by_day: dict[str, float] = defaultdict(float)
    region_product_revenue: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    orders_list = list(orders)

    for order in orders_list:
        by_region[order.region] += order.revenue
        by_product[order.product] += order.units
        by_day[order.order_date] += order.revenue
        region_product_revenue[order.region][order.product] += order.revenue

    average_order_value = round(sum(order.revenue for order in orders_list) / len(orders_list), 2) if orders_list else 0.0
    strongest_day = max(by_day, key=by_day.get, default=None)
    run_rate_forecast = round((sum(order.revenue for order in orders_list) / max(len(by_day), 1)) * 30, 2) if orders_list else 0.0

    return {
        "record_count": len(orders_list),
        "rejected_count": rejected_count,
        "total_revenue": round(sum(order.revenue for order in orders_list), 2),
        "average_order_value": average_order_value,
        "top_region_by_revenue": max(by_region, key=by_region.get, default=None),
        "top_product_by_units": max(by_product, key=by_product.get, default=None),
        "strongest_day": strongest_day,
        "monthly_run_rate_forecast": run_rate_forecast,
        "daily_revenue": {day: round(value, 2) for day, value in sorted(by_day.items())},
        "region_revenue": {region: round(value, 2) for region, value in sorted(by_region.items())},
        "region_product_revenue": {
            region: {product: round(value, 2) for product, value in sorted(products.items())}
            for region, products in sorted(region_product_revenue.items())
        },
        "orders": [asdict(order) | {"revenue": order.revenue, "order_date": order.order_date} for order in orders_list],
    }


def run_pipeline(input_path: Path, output_path: Path) -> dict[str, object]:
    accepted, rejected = load_orders(input_path)
    summary = summarize(accepted, len(rejected))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if rejected:
        rejected_path = output_path.with_name("rejected_rows.json")
        rejected_path.write_text(json.dumps(rejected, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Retail demand ETL")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    summary = run_pipeline(args.input, args.output)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
