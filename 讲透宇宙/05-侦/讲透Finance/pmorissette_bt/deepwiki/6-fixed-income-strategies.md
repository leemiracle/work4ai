<!-- source: DeepWiki mcp.deepwiki.com · repo pmorissette/bt · page 6 Fixed Income Strategies · fetched 2026-11-12 -->

# Fixed Income Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bt/algos.py](bt/algos.py)
- [bt/core.py](bt/core.py)
- [examples/Target_Volatility.ipynb](examples/Target_Volatility.ipynb)
- [examples/fixed_income.ipynb](examples/fixed_income.ipynb)
- [tests/bench.py](tests/bench.py)
- [tests/test_algos.py](tests/test_algos.py)
- [tests/test_core.py](tests/test_core.py)

</details>



## Purpose and Scope

This page provides an overview of bt's fixed income strategy capabilities. Fixed income strategies differ fundamentally from equity strategies in their treatment of capital, returns, and position sizing. This page covers the core concepts, specialized classes, and workflows unique to fixed income backtesting.

For detailed information on specific security types, see [Fixed Income Securities](#6.1). For lifecycle management features like maturity and rolling, see [Lifecycle Management](#6.2). For risk tracking and hedging, see [Risk Tracking and Hedging](#6.3).

---

## Key Differences from Equity Strategies

Fixed income strategies in bt operate under a different paradigm than traditional equity strategies:

| Aspect | Equity Strategy | Fixed Income Strategy |
|--------|----------------|----------------------|
| **Weighting basis** | Market value | Notional value (position size) |
| **Returns** | Multiplicative: `price[t] = price[t-1] × (1 + return)` | Additive: `price[t] = price[t-1] + PNL/notional × PAR` |
| **Initial price** | 100 | PAR (100) |
| **Capital management** | Required, allocations tracked | Optional, can run with zero capital |
| **Bankruptcy** | Enabled | Disabled (borrowing always possible) |
| **Position sizing** | Value = position × price | Notional = abs(position) |

**Sources:** [bt/core.py:12](), [bt/core.py:744-762](), [examples/fixed_income.ipynb:6-16]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Strategy Layer"
        FIStrat["FixedIncomeStrategy<br/>_fixed_income=True"]
        RegStrat["Strategy<br/>_fixed_income=False"]
    end
    
    subgraph "Security Types"
        FISec["FixedIncomeSecurity<br/>base class"]
        CouponSec["CouponPayingSecurity<br/>periodic coupons"]
        HedgeSec["HedgeSecurity<br/>risk=-position"]
        CouponHedge["CouponPayingHedgeSecurity<br/>combined"]
        
        FISec --> CouponSec
        FISec --> HedgeSec
        FISec --> CouponHedge
    end
    
    subgraph "Lifecycle Algos"
        ClosePos["ClosePositionsAfterDates<br/>handle maturity"]
        RollPos["RollPositionsAfterDates<br/>OTR rolling"]
        SelectActive["SelectActive<br/>filter closed/rolled"]
    end
    
    subgraph "Risk Algos"
        UpdateRisk["UpdateRisk<br/>aggregate risk"]
        HedgeRisks["HedgeRisks<br/>neutralize exposures"]
    end
    
    subgraph "Execution Algos"
        SetNotional["SetNotional<br/>set portfolio size"]
        Rebalance["Rebalance<br/>adjust positions"]
    end
    
    FIStrat --> FISec
    FIStrat --> ClosePos
    FIStrat --> RollPos
    FIStrat --> SelectActive
    FIStrat --> UpdateRisk
    FIStrat --> HedgeRisks
    FIStrat --> SetNotional
    FIStrat --> Rebalance
    
    RegStrat -.->|"not supported"| FISec
```

**Diagram: Fixed Income System Architecture**

This diagram shows how `FixedIncomeStrategy` integrates with specialized securities and algorithms to support fixed income backtesting workflows.

**Sources:** [bt/core.py:1508-1600](), [bt/algos.py:2585-2750](), [examples/fixed_income.ipynb:358-421]()

---

## FixedIncomeStrategy Class

The `FixedIncomeStrategy` class extends `Strategy` with fixed income-specific behavior:

```mermaid
graph LR
    subgraph "Key Attributes"
        FI["_fixed_income = True"]
        NotlVal["_notl_value<br/>sum of abs(child.notional_value)"]
        Price["_price<br/>PAR + cumulative additive returns"]
    end
    
    subgraph "Calculation Flow"
        PNL["PNL = value - (last_value + net_flows)"]
        AddRet["additive_return = PNL / last_notl_value * PAR"]
        NewPrice["new_price = last_price + additive_return"]
        
        PNL --> AddRet
        AddRet --> NewPrice
    end
    
    subgraph "Child Weighting"
        ChildNotl["child.notional_value"]
        TotalNotl["strategy.notional_value"]
        Weight["weight = child_notl / total_notl"]
        
        ChildNotl --> Weight
        TotalNotl --> Weight
    end
    
    FI --> NotlVal
    NotlVal --> AddRet
    AddRet --> Price
```

**Diagram: FixedIncomeStrategy Computation Model**

**Sources:** [bt/core.py:1508-1600](), [bt/core.py:744-762](), [tests/test_core.py:607-645]()

### Creating a Fixed Income Strategy

```python
# From examples/fixed_income.ipynb
strategy = bt.FixedIncomeStrategy(
    'MyStrategy',
    [algo1, algo2, ...],
    children=[security1, security2, ...]
)
```

The `_fixed_income` flag is automatically set to `True` when using `FixedIncomeStrategy`. This flag triggers notional-based weighting throughout the strategy tree.

**Sources:** [bt/core.py:1508-1535](), [examples/fixed_income.ipynb:419-420]()

---

## Fixed Income Securities

Fixed income securities track notional value differently from regular securities:

| Security Class | Notional Value | Use Case |
|----------------|---------------|----------|
| `FixedIncomeSecurity` | `position` (unsigned) | Basic fixed income asset |
| `CouponPayingSecurity` | `position` | Bonds with periodic coupons |
| `HedgeSecurity` | `-position` (signed) | Risk-neutralizing positions |
| `CouponPayingHedgeSecurity` | `-position` | Hedges with coupons |

The key difference is that hedge securities use **signed** notional values (`-position`), allowing them to offset risk when aggregated.

**Sources:** [bt/core.py:2280-2380](), [bt/core.py:2510-2610](), [examples/fixed_income.ipynb:416-417]()

### Coupon Payments

`CouponPayingSecurity` and `CouponPayingHedgeSecurity` automatically process coupon payments:

1. On each date, the security's capital is increased by the coupon amount
2. During `StrategyBase.update()`, the strategy sweeps up cash from child securities
3. Coupons flow into the strategy's capital, affecting P&L but not notional value

Coupon data must be provided via `additional_data={'coupons': coupon_df}` during backtest setup.

**Sources:** [bt/core.py:2380-2450](), [bt/core.py:704-706](), [examples/fixed_income.ipynb:416-426]()

---

## Lifecycle Management

Fixed income securities have lifecycles: they are issued, trade for a period, and then mature or are rolled into new securities.

### Maturity Handling

The `ClosePositionsAfterDates` algo closes positions when securities mature:

```python
# Close positions after maturity dates
bt.algos.ClosePositionsAfterDates('maturity')
```

The `maturity` parameter references a DataFrame in `additional_data` with columns `['date']` indexed by security name. Positions are closed when `target.now >= maturity_date`.

**Sources:** [bt/algos.py:2585-2670](), [examples/fixed_income.ipynb:369]()

### On-The-Run Rolling

The `RollPositionsAfterDates` algo transfers positions from one security to another:

```python
# Roll government bond positions on roll dates
bt.algos.RollPositionsAfterDates('govt_roll_map')
```

The `govt_roll_map` is a DataFrame with columns `['date', 'target', 'factor']` indexed by source security name. When `target.now >= roll_date`, the position in the source security is transferred to the target security, scaled by the factor.

**Sources:** [bt/algos.py:2670-2750](), [examples/fixed_income.ipynb:148-153]()

### Filtering Active Securities

The `SelectActive` algo filters out securities that have been closed or rolled:

```python
# Only select securities that are still active
bt.algos.SelectActive()
```

This prevents closed or rolled securities from being rebalanced into.

**Sources:** [bt/algos.py:2530-2585](), [examples/fixed_income.ipynb:405]()

---

## Risk Management

### Risk Tracking

The `UpdateRisk` algo aggregates risk from individual securities to the strategy level:

```python
# Track PVBP (price value of a basis point)
bt.algos.UpdateRisk('pvbp', history=True)
```

Risk data must be provided as `unit_risk` in `additional_data`:

```python
additional_data = {
    'unit_risk': {
        'pvbp': pvbp_df,  # Risk per unit notional
        'beta': beta_df
    }
}
```

For each security, risk is calculated as `unit_risk × notional_value`, then summed to the strategy level.

**Sources:** [bt/algos.py:2750-2850](), [examples/fixed_income.ipynb:378-379](), [examples/fixed_income.ipynb:432-433]()

### Hedging

The `HedgeRisks` algo neutralizes specified risks using selected securities:

```python
# First select the hedging instrument(s)
bt.algos.SelectThese(['govt_10Y']),
# Then hedge out PVBP risk
bt.algos.HedgeRisks(['pvbp'])
```

The algo:
1. Calculates current risk exposure of the strategy
2. For each selected security, calculates the hedge ratio needed to neutralize each risk
3. Adjusts positions in hedging securities accordingly

**Sources:** [bt/algos.py:2850-3050](), [examples/fixed_income.ipynb:388-389]()

---

## Execution Flow

```mermaid
sequenceDiagram
    participant Backtest
    participant Strategy as FixedIncomeStrategy
    participant Lifecycle as Lifecycle Algos
    participant Trading as Trading Algos
    participant Risk as Risk Algos
    participant Hedging as Hedging Algos
    
    Backtest->>Strategy: update(date)
    Strategy->>Strategy: sweep coupons from children
    
    Backtest->>Lifecycle: ClosePositionsAfterDates
    Lifecycle->>Strategy: close matured positions
    
    Backtest->>Lifecycle: RollPositionsAfterDates
    Lifecycle->>Strategy: roll OTR positions
    
    Backtest->>Trading: SetNotional
    Trading->>Strategy: set target notional_value
    
    Backtest->>Trading: SelectAll/SelectActive
    Trading->>Strategy: populate temp['selected']
    
    Backtest->>Trading: WeighEqually
    Trading->>Strategy: populate temp['weights']
    
    Backtest->>Trading: Rebalance
    Trading->>Strategy: adjust positions by notional
    
    Backtest->>Risk: UpdateRisk
    Risk->>Strategy: aggregate risks
    
    Backtest->>Hedging: SelectThese + HedgeRisks
    Hedging->>Strategy: add hedge positions
    
    Backtest->>Risk: UpdateRisk (post-hedge)
    Risk->>Strategy: re-aggregate risks
    
    Backtest->>Strategy: update(date) again
    Strategy->>Strategy: calculate additive returns
    Strategy->>Strategy: update notional weights
```

**Diagram: Fixed Income Strategy Execution Sequence**

This shows the typical order of operations within a single date's algo execution.

**Sources:** [examples/fixed_income.ipynb:367-421](), [bt/core.py:667-830]()

---

## Data Requirements

Fixed income strategies require several data sources:

### Required Data

| Data | Type | Purpose |
|------|------|---------|
| `prices` | DataFrame | Main backtest data, prices per unit notional |
| `coupons` | DataFrame | Periodic coupon payments per unit notional |

### Optional Data

| Data | Type | Purpose |
|------|------|---------|
| `notional_value` | Series/DataFrame | Target portfolio size over time |
| `maturity` | DataFrame | Maturity dates for `ClosePositionsAfterDates` |
| `roll_map` | DataFrame | Roll instructions for `RollPositionsAfterDates` |
| `otr_map` | DataFrame | On-the-run resolution for `ResolveOnTheRun` |
| `unit_risk` | dict of DataFrames | Risk per unit notional for `UpdateRisk` |
| `bidoffer` | DataFrame | Bid/offer spreads for transaction costs |

**Sources:** [examples/fixed_income.ipynb:422-434](), [bt/backtest.py:50-150]()

---

## Complete Example Walkthrough

The [examples/fixed_income.ipynb]() notebook demonstrates a comprehensive fixed income strategy:

### Data Generation

1. **Government bonds**: Rolling 10-year bonds issued quarterly
2. **Corporate bonds**: 50 bonds with varying maturities and credit spreads
3. **Risk data**: PVBP (price value of basis point) and credit beta

**Sources:** [examples/fixed_income.ipynb:116-241]()

### Strategy Components

```mermaid
graph TB
    subgraph "Algo Stacks"
        LC["lifecycle_stack<br/>ClosePositionsAfterDates<br/>RollPositionsAfterDates"]
        TR["trading_stack<br/>RunMonthly<br/>SelectAll → SelectActive → SelectRegex<br/>WeighEqually<br/>SetNotional<br/>Rebalance"]
        RS["risk_stack<br/>RunWeekly/RunMonthly<br/>UpdateRisk(pvbp)<br/>UpdateRisk(beta)"]
        HG["hedging_stack<br/>RunMonthly<br/>SelectThese → ResolveOnTheRun<br/>HedgeRisks(pvbp)<br/>UpdateRisk(pvbp, post-hedge)"]
        DB["debug_stack<br/>RunMonthly<br/>PrintInfo<br/>PrintRisk"]
    end
    
    subgraph "Execution Order"
        LC --> A["Or([trading_stack, risk_stack,<br/>hedging_stack, debug_stack])"]
    end
    
    subgraph "Securities"
        GS["govt_securities<br/>CouponPayingHedgeSecurity[]"]
        CS["corp_securities<br/>CouponPayingSecurity[]"]
    end
    
    A --> TR
    A --> RS
    A --> HG
    A --> DB
```

**Diagram: Example Strategy Structure**

**Sources:** [examples/fixed_income.ipynb:367-420]()

### Base Strategy Results

The base strategy holds an equal-weighted portfolio of corporate bonds:
- Monthly rebalancing to maintain equal weights
- No hedging, exposed to interest rate risk
- Returns driven by credit spreads and interest rate movements

**Sources:** [examples/fixed_income.ipynb:359-421](), [examples/fixed_income.ipynb:453-477]()

### Hedged Strategy Results

The hedged strategy adds interest rate hedging:
- Same corporate bond portfolio
- Monthly hedging of PVBP risk using government bonds
- Returns isolated to credit spread movements
- Lower volatility due to rate hedging

**Sources:** [examples/fixed_income.ipynb:359-421](), [examples/fixed_income.ipynb:453-477]()

---

## Best Practices

### 1. Ordering Algo Stacks

The order of algo stacks matters significantly in fixed income strategies:

```python
# Correct order
strategy = bt.FixedIncomeStrategy('s', [
    lifecycle_stack,      # First: handle maturity and rolling
    bt.algos.Or([         # Then: execute these in parallel
        trading_stack,    # Rebalance portfolio
        risk_stack,       # Update risk metrics
        hedging_stack,    # Hedge risks
        debug_stack       # Display info
    ])
])
```

Always handle lifecycle events before trading to avoid trading in matured securities.

**Sources:** [examples/fixed_income.ipynb:367-421]()

### 2. Notional Value Specification

Use `SetNotional` to specify portfolio size:

```python
additional_data = {
    'notional_value': pd.Series(data=1e6, index=data.index)
}

# In algo stack
bt.algos.SetNotional('notional_value')
```

Without `SetNotional`, the strategy uses existing notional value, which may be zero initially.

**Sources:** [bt/algos.py:2452-2530](), [examples/fixed_income.ipynb:411]()

### 3. Risk Data Format

Risk data should be per unit notional, not total risk:

```python
# Correct: risk per unit notional
unit_risk = {
    'pvbp': pvbp_per_unit_notional_df,
    'beta': beta_per_unit_notional_df
}

# The framework multiplies by notional_value internally
```

**Sources:** [bt/algos.py:2750-2850](), [examples/fixed_income.ipynb:432-433]()

### 4. Coupon Handling

Coupons should represent the accrual amount for each period:

```python
# Daily accrual
coupons = annual_coupon * (date_diff / 365)

# Alternative: use dirty prices as main data, zero coupons
```

**Sources:** [bt/core.py:2380-2450](), [examples/fixed_income.ipynb:424-426]()

---

## Limitations and Considerations

1. **No bankruptcy**: Fixed income strategies cannot go bankrupt, assuming infinite borrowing capacity
2. **Initial capital ignored**: Capital allocations are not used; everything is based on notional sizing
3. **Signed notionals for hedges**: Only `HedgeSecurity` and `CouponPayingHedgeSecurity` use signed notionals
4. **Parent-child restrictions**: Fixed income strategies cannot be children of regular strategies (raises `ValueError`)

**Sources:** [bt/core.py:560-563](), [bt/core.py:724-727](), [bt/core.py:2280-2380]()

---

## Related Pages

- [Strategy Classes](#3.2) - General strategy concepts and `StrategyBase`
- [Security Classes](#3.3) - All security types including fixed income variants
- [Fixed Income Securities](#6.1) - Detailed documentation of fixed income security classes
- [Lifecycle Management](#6.2) - In-depth coverage of maturity and rolling mechanisms
- [Risk Tracking and Hedging](#6.3) - Comprehensive risk management documentation
- [Rebalancing and Execution](#4.6) - How `Rebalance` works differently for fixed income

---

