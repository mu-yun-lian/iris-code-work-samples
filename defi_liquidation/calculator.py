"""Simplified DeFi liquidation scenario calculator.

Definitions (synthetic, no interest/fees/close factor):
  collateral_value = collateral * price
  health_factor     = (collateral_value * liquidation_threshold) / debt
  trigger_price     = debt / (collateral * liquidation_threshold)
A position is liquidatable when health_factor < 1 (equivalently price < trigger_price).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from decimal import Decimal, ROUND_HALF_UP

Q6 = Decimal("0.000001")


def d(value) -> Decimal:
    return Decimal(str(value))


@dataclass
class PositionResult:
    id: str
    asset: str
    health_factor: str
    trigger_price: str
    distance_to_trigger_pct: str
    liquidatable_at_current: bool


def evaluate(position: dict) -> PositionResult:
    c = d(position["collateral"])
    debt = d(position["debt"])
    threshold = d(position["liquidation_threshold"])
    price = d(position["current_price"])
    if c <= 0 or debt <= 0 or not (0 < threshold <= 1) or price <= 0:
        raise ValueError("collateral, debt, price must be > 0 and 0 < threshold <= 1")
    collateral_value = c * price
    health = (collateral_value * threshold) / debt
    trigger = debt / (c * threshold)
    distance = ((price - trigger) / price * Decimal("100")) if price > 0 else Decimal("0")
    return PositionResult(
        id=position["id"],
        asset=position["asset"],
        health_factor=str(health.quantize(Q6, rounding=ROUND_HALF_UP)),
        trigger_price=str(trigger.quantize(Q6, rounding=ROUND_HALF_UP)),
        distance_to_trigger_pct=str(distance.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)),
        liquidatable_at_current=health < 1,
    )


def main() -> None:
    with open("cases.json", encoding="utf-8") as handle:
        cases = json.load(handle)
    print(json.dumps([asdict(evaluate(case)) for case in cases], indent=2))


if __name__ == "__main__":
    main()
