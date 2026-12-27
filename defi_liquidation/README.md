# Synthetic DeFi Liquidation Scenario Calculator — delivery README

## What is delivered

- `cases.json` — four hypothetical positions (ETH, BTC, SOL, LINK) with synthetic prices and parameters.
- `calculator.py` — Decimal-based formulas and CLI output.
- `test_calculator.py` — seven tests, including exact expected triggers, health factors, a below-trigger case, and invalid-input rejection.
- `README.md` — this file.

## Model and formulas

For each position:

```text
collateral_value = collateral × current_price
health_factor    = (collateral_value × liquidation_threshold) / debt
trigger_price    = debt / (collateral × liquidation_threshold)
distance_to_trigger_pct = (current_price − trigger_price) / current_price × 100
```

A position is treated as liquidatable when `health_factor < 1` (equivalently, `current_price < trigger_price`). Equality is not liquidatable in this model.

## Expected results (synthetic)

| Position | Health factor | Trigger price | Liquidatable at current price? |
|---|---:|---:|---|
| ETH (10, debt 12,000, L 0.825, price 1,600) | 1.100000 | 1,454.545455 | No |
| BTC (0.5, debt 15,000, L 0.80, price 40,000) | 1.066667 | 37,500.000000 | No |
| SOL (1,000, debt 8,000, L 0.75, price 12) | 1.125000 | 10.666667 | No |
| LINK (2,000, debt 9,000, L 0.70, price 7) | 1.088889 | 6.428571 | No |

## Method and provenance

The formulas are simplified, original definitions for this exercise. They intentionally omit interest accrual, reserve factors, liquidation bonuses, close factors, slippage, gas, and cross-asset correlation. Decimal arithmetic is used for deterministic rounding to six decimal places. No real market data, protocol state, wallet, or external API is used. The design is a mechanical scenario calculator, not a protocol specification or financial advice. General risk-review language was informed by the NIST AI Risk Management Framework (checked 2026-12-27):

- <https://www.nist.gov/itl/ai-risk-management-framework>

## Limitations and unknowns

- Not a liquidation engine: no interest, fees, close factor, oracle delay, liquidity, or MEV effects.
- Liquidation thresholds and prices are synthetic and may not match any live protocol.
- The trigger formula assumes one collateral asset and one debt asset with fixed parameters.
- A health factor is not a probability of liquidation; it is a deterministic ratio under the stated assumptions.
- No real funds are at risk in this deliverable.

## Verify

```bash
python calculator.py
python -m unittest -v test_calculator
```

Observed on 2026-12-27: CLI emits four results; tests report 7 passed. Recompute one row independently: for ETH, `trigger = 12000 / (10 × 0.825) = 1454.545454…`, and `HF = (10 × 1600 × 0.825) / 12000 = 1.10`.
