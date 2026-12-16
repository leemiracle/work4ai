<!-- source: DeepWiki mcp.deepwiki.com · repo google/tf-quant-finance · page 6 Instruments and Pricing · fetched 2026-11-12 -->

# Instruments and Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api_docs/index.md](api_docs/index.md)
- [api_docs/tf_quant_finance/experimental/instruments.md](api_docs/tf_quant_finance/experimental/instruments.md)
- [api_docs/tf_quant_finance/experimental/instruments/FixedCashflowStream.md](api_docs/tf_quant_finance/experimental/instruments/FixedCashflowStream.md)
- [api_docs/tf_quant_finance/experimental/instruments/FloatingCashflowStream.md](api_docs/tf_quant_finance/experimental/instruments/FloatingCashflowStream.md)
- [api_docs/tf_quant_finance/experimental/instruments/InterestRateMarket.md](api_docs/tf_quant_finance/experimental/instruments/InterestRateMarket.md)
- [api_docs/tf_quant_finance/experimental/instruments/InterestRateModelType.md](api_docs/tf_quant_finance/experimental/instruments/InterestRateModelType.md)
- [api_docs/tf_quant_finance/experimental/instruments/InterestRateSwap.md](api_docs/tf_quant_finance/experimental/instruments/InterestRateSwap.md)
- [tf_quant_finance/experimental/instruments/BUILD](tf_quant_finance/experimental/instruments/BUILD)
- [tf_quant_finance/experimental/instruments/__init__.py](tf_quant_finance/experimental/instruments/__init__.py)
- [tf_quant_finance/experimental/instruments/cashflow_stream.py](tf_quant_finance/experimental/instruments/cashflow_stream.py)
- [tf_quant_finance/experimental/instruments/cashflow_stream_test.py](tf_quant_finance/experimental/instruments/cashflow_stream_test.py)
- [tf_quant_finance/experimental/instruments/interest_rate_swap.py](tf_quant_finance/experimental/instruments/interest_rate_swap.py)
- [tf_quant_finance/experimental/instruments/interest_rate_swap_test.py](tf_quant_finance/experimental/instruments/interest_rate_swap_test.py)
- [tf_quant_finance/experimental/instruments/rates_common.py](tf_quant_finance/experimental/instruments/rates_common.py)

</details>



## Purpose and Scope

The Instruments and Pricing module provides a framework for defining, representing, and pricing various financial instruments in TensorFlow Quant Finance. It focuses primarily on fixed income and interest rate derivatives, allowing users to model complex financial contracts, compute their present values, and analyze their characteristics. This module is part of the experimental namespace, so APIs may change in future versions.

For more information about specific interest rate models, see [Interest Rate Models](#3).

Sources:
[tf_quant_finance/experimental/instruments/__init__.py:1-76]()
[tf_quant_finance/experimental/instruments/BUILD:1-14]()

## Architecture Overview

The instruments module follows a composable architecture where complex instruments are built from simpler building blocks, particularly cashflow streams. All instruments expose a common pricing interface that takes market data and valuation dates as inputs.

```mermaid
graph TD
    subgraph "Market Environment"
        Market["InterestRateMarket"]
        RefCurve["RateCurve (reference)"]
        DiscCurve["RateCurve (discount)"]
        Rates["Rate Fixings"]
        VolCurve["Volatility Data"]
        
        Market --> RefCurve
        Market --> DiscCurve
        Market --> Rates
        Market --> VolCurve
    end
    
    subgraph "Building Blocks"
        CFS["CashflowStream"]
        FixedCFS["FixedCashflowStream"]
        FloatingCFS["FloatingCashflowStream"]
        CMSCFS["CMSCashflowStream"]
        
        CFS --> FixedCFS
        CFS --> FloatingCFS
        CFS --> CMSCFS
    end
    
    subgraph "Instruments"
        IRS["InterestRateSwap"]
        Bond["Bond"]
        Swaption["Swaption"]
        FRA["ForwardRateAgreement"]
        CapFloor["CapAndFloor"]
        EDF["EurodollarFutures"]
        FRN["FloatingRateNote"]
        CMSSwap["CMSSwap"]
        OILF["OvernightIndexLinkedFutures"]
    end
    
    IRS --> FixedCFS
    IRS --> FloatingCFS
    Bond --> FixedCFS
    FRN --> FloatingCFS
    CMSSwap --> CMSCFS
    
    PriceMethod["price(valuation_date, market)"]
    
    IRS --> PriceMethod
    Bond --> PriceMethod
    Swaption --> PriceMethod
    FRA --> PriceMethod
    CapFloor --> PriceMethod
    EDF --> PriceMethod
    FRN --> PriceMethod
    
    Market --> PriceMethod
```

Sources:
[tf_quant_finance/experimental/instruments/BUILD:9-31]()
[tf_quant_finance/experimental/instruments/cashflow_stream.py:22-82]()
[tf_quant_finance/experimental/instruments/interest_rate_swap.py:23-154]()

## Key Components

### Market Data

At the core of the pricing framework is the `InterestRateMarket` dataclass, which encapsulates all necessary market information for pricing instruments.

```mermaid
classDiagram
    class InterestRateMarket {
        +reference_curve: RateCurve
        +discount_curve: RateCurve
        +libor_rate: Tensor
        +swap_rate: Tensor
        +volatility_curve: VolatilityCube
    }
    
    class RateCurve {
        +get_forward_rate(start_date, end_date)
        +get_discount_factor(date)
    }
    
    InterestRateMarket --> RateCurve: reference_curve
    InterestRateMarket --> RateCurve: discount_curve
```

The market data components include:

1. **Reference Curve**: Used for computing forward expectations of rates
2. **Discount Curve**: Used for discounting cashflows to present value
3. **Rate Fixings**: Known market rates (like LIBOR) at the valuation date
4. **Volatility Data**: Market implied volatilities for options pricing

Sources:
[tf_quant_finance/experimental/instruments/rates_common.py:70-83]()
[tf_quant_finance/experimental/instruments/BUILD:109-119]()

### Cashflow Streams

Cashflow streams serve as the fundamental building blocks for constructing more complex instruments. They represent sequences of payments over time.

```mermaid
classDiagram
    class CashflowStream {
        +price(valuation_date, market)
    }
    
    class FixedCashflowStream {
        +price(valuation_date, market)
        +payment_dates
        +daycount_fractions
        +fixed_rate
        +notional
    }
    
    class FloatingCashflowStream {
        +price(valuation_date, market)
        +notional
    }
    
    CashflowStream <|-- FixedCashflowStream
    CashflowStream <|-- FloatingCashflowStream
```

The library implements three main types of cashflow streams:

1. **FixedCashflowStream**: Represents regular fixed payments (such as bond coupons or the fixed leg of a swap)
2. **FloatingCashflowStream**: Represents payments linked to floating rates (such as LIBOR)
3. **CMSCashflowStream**: Represents payments linked to constant maturity swap rates

Sources:
[tf_quant_finance/experimental/instruments/cashflow_stream.py:84-245]()
[tf_quant_finance/experimental/instruments/cashflow_stream.py:293-532]()
[tf_quant_finance/experimental/instruments/BUILD:83-94]()

### Instrument Specifications

Instruments are configured using specification dataclasses that define their parameters:

1. **FixedCouponSpecs**: Defines parameters for fixed cashflows
   - Coupon frequency
   - Coupon rate
   - Notional amount
   - Day count convention
   - Business day rule

2. **FloatCouponSpecs**: Defines parameters for floating rate cashflows
   - Coupon frequency
   - Reference rate term
   - Reset frequency
   - Coupon basis and multiplier
   - Day count convention

Sources:
[tf_quant_finance/experimental/instruments/rates_common.py:86-133]()

## Pricing Framework

All instruments follow a consistent pricing interface through their `price()` method:

```mermaid
sequenceDiagram
    participant Client
    participant Instrument
    participant Cashflows
    participant Market
    
    Client->>Instrument: Create instrument
    Client->>Market: Define market data
    Client->>Instrument: price(valuation_date, market)
    Instrument->>Cashflows: Calculate expected cashflows
    Cashflows->>Market: Get discount factors
    Market-->>Cashflows: Return discount factors
    Cashflows->>Market: Get forward rates (if floating)
    Market-->>Cashflows: Return forward rates
    Cashflows-->>Instrument: Return present value of cashflows
    Instrument-->>Client: Return price
```

The pricing process typically involves:

1. **Cashflow projection**: Determine the expected cashflows based on instrument terms
2. **Present value calculation**: Discount cashflows to the valuation date
3. **Model application**: For instruments with optionality, apply appropriate pricing models

Sources:
[tf_quant_finance/experimental/instruments/interest_rate_swap.py:213-239]()
[tf_quant_finance/experimental/instruments/cashflow_stream.py:192-224]()
[tf_quant_finance/experimental/instruments/cashflow_stream.py:403-457]()

## Instrument Types

### Interest Rate Swap (IRS)

An interest rate swap is a contract to exchange a series of cashflows, typically with one leg based on a fixed rate and the other on a floating rate.

```mermaid
graph TD
    subgraph "InterestRateSwap"
        IRS["InterestRateSwap Class"] --> PayLeg["Pay Leg"]
        IRS --> RecLeg["Receive Leg"]
        PayLeg --> FixedStream["FixedCashflowStream"] 
        RecLeg --> FloatStream["FloatingCashflowStream"]
        
        IRS --> PriceMethod["price()"]
        IRS --> ParRate["par_rate()"]
        IRS --> Annuity["annuity()"]
    end
    
    subgraph "Market Data"
        Market["InterestRateMarket"]
        DiscCurve["Discount Curve"]
        RefCurve["Reference Curve"]
        
        Market --> DiscCurve
        Market --> RefCurve
    end
    
    PriceMethod --> FixedStream
    PriceMethod --> FloatStream
    Market --> FixedStream
    Market --> FloatStream
```

The `InterestRateSwap` class provides:
- `price()`: Calculates the present value
- `par_rate()`: Calculates the fixed rate that would make the swap's value zero
- `annuity()`: Calculates the annuity factor of the fixed leg

Sources:
[tf_quant_finance/experimental/instruments/interest_rate_swap.py:156-305]()
[tf_quant_finance/experimental/instruments/BUILD:97-107]()

### Other Instrument Types

The library implements a variety of fixed income and interest rate derivative instruments:

- **Bond**: Fixed coupon bonds with regular payment schedules
- **Swaption**: Options to enter into interest rate swaps
- **CapAndFloor**: Interest rate options providing protection against rate movements
- **ForwardRateAgreement**: Contracts fixing an interest rate for a future period
- **EurodollarFutures**: Futures contracts based on LIBOR rates
- **FloatingRateNote**: Securities with coupons linked to floating rates
- **CMSSwap**: Swaps where payments are linked to constant maturity swap rates
- **OvernightIndexLinkedFutures**: Futures contracts linked to overnight rates

Sources:
[tf_quant_finance/experimental/instruments/BUILD:15-31]()
[tf_quant_finance/experimental/instruments/__init__.py:29-73]()

## Pricing Examples

### Interest Rate Swap Pricing

The following example demonstrates how to price an interest rate swap:

```python
# Create instrument specifications
fix_spec = instruments.FixedCouponSpecs(
    coupon_frequency=period_6m,
    currency='usd',
    notional=1.,
    coupon_rate=0.03134,
    daycount_convention=instruments.DayCountConvention.ACTUAL_365,
    businessday_rule=dates.BusinessDayConvention.NONE)

flt_spec = instruments.FloatCouponSpecs(
    coupon_frequency=period_3m,
    reference_rate_term=period_3m,
    reset_frequency=period_3m,
    currency='usd',
    notional=1.,
    businessday_rule=dates.BusinessDayConvention.NONE,
    coupon_basis=0.,
    coupon_multiplier=1.,
    daycount_convention=instruments.DayCountConvention.ACTUAL_365)

# Create the swap
swap = instruments.InterestRateSwap(start_date, maturity_date,
                                    fix_spec, flt_spec)

# Create market data
curve_dates = valuation_date + dates.periods.years([1, 2, 3, 5, 7, 10, 30])
reference_curve = instruments.RateCurve(curve_dates, rates)
market = instruments.InterestRateMarket(
    reference_curve=reference_curve, discount_curve=reference_curve)

# Price the swap
price = swap.price(valuation_date, market)
```

Sources:
[tf_quant_finance/experimental/instruments/interest_rate_swap_test.py:50-73]()
[tf_quant_finance/experimental/instruments/interest_rate_swap.py:54-96]()

### Fixed Cashflow Stream Pricing

Example of pricing a fixed cashflow stream (like a bond's coupon stream):

```python
# Create fixed coupon specifications
fix_spec = instruments.FixedCouponSpecs(
    coupon_frequency=period_6m,
    currency='usd',
    notional=1.e6,
    coupon_rate=0.03134,
    daycount_convention=instruments.DayCountConvention.ACTUAL_365,
    businessday_rule=dates.BusinessDayConvention.NONE)

# Create the cashflow stream
cf_stream = instruments.FixedCashflowStream(start_date, maturity_date,
                                           [fix_spec])

# Create market data
curve_dates = valuation_date + dates.periods.years([1, 2, 3, 5, 7, 10, 30])
reference_curve = instruments.RateCurve(curve_dates, rates)
market = instruments.InterestRateMarket(
    reference_curve=reference_curve, discount_curve=reference_curve)

# Price the cashflow stream
price = cf_stream.price(valuation_date, market)
```

Sources:
[tf_quant_finance/experimental/instruments/cashflow_stream_test.py:33-63]()
[tf_quant_finance/experimental/instruments/cashflow_stream.py:98-126]()

## Batched Pricing

A key feature of the instruments module is its support for efficient batched pricing. You can create and price multiple instruments simultaneously:

```mermaid
graph TD
    subgraph "Batched Instruments"
        InstrumentBatch["Batch of Instruments"]
        Instrument1["Instrument 1"]
        Instrument2["Instrument 2"]
        InstrumentN["Instrument N"]
        
        InstrumentBatch --> Instrument1
        InstrumentBatch --> Instrument2
        InstrumentBatch --> InstrumentN
    end
    
    subgraph "TensorFlow Operations"
        BatchOps["Vectorized Operations"]
        CurveInter["Curve Interpolation"]
        CashflowCalc["Cashflow Calculations"]
        
        BatchOps --> CurveInter
        BatchOps --> CashflowCalc
    end
    
    InstrumentBatch --> BatchOps
    BatchOps --> BatchedResults["Batched Results"]
```

Example of batched pricing:

```python
# Create batch of swap specifications
fix_spec = instruments.FixedCouponSpecs(
    coupon_frequency=period_6m,
    currency='usd',
    notional=notional,
    coupon_rate=[0.03134, 0.03181],  # Batch of rates
    daycount_convention=instruments.DayCountConvention.ACTUAL_365,
    businessday_rule=dates.BusinessDayConvention.NONE)

# Create batch of swaps
swap = instruments.InterestRateSwap(start_date, maturity_date,
                                   fix_spec, flt_spec)

# Price the batch
price = swap.price(valuation_date, market)
# Returns a tensor with prices for all swaps in the batch
```

Sources:
[tf_quant_finance/experimental/instruments/interest_rate_swap_test.py:100-127]()
[tf_quant_finance/experimental/instruments/cashflow_stream_test.py:65-99]()

## Day Count Conventions and Rate Models

The module supports various day count conventions and rate modeling approaches:

```mermaid
graph LR
    subgraph "Day Count Conventions"
        ACTUAL_360["ACTUAL_360"]
        ACTUAL_365["ACTUAL_365"]
        THIRTY_360["THIRTY_360_ISDA"]
    end
    
    subgraph "Rate Index Types"
        LIBOR["LIBOR"]
        SWAP["SWAP"]
    end
    
    subgraph "Interest Rate Models"
        LOGNORMAL["LOGNORMAL_RATE"]
        NORMAL["NORMAL_RATE"]
        SCR_LOG["LOGNORMAL_SMILE_CONSISTENT_REPLICATION"]
        SCR_NORM["NORMAL_SMILE_CONSISTENT_REPLICATION"]
    end
```

These conventions and models are used in pricing calculations to represent market practices and apply appropriate mathematical models.

Sources:
[tf_quant_finance/experimental/instruments/rates_common.py:25-67]()
[tf_quant_finance/experimental/instruments/rates_common.py:164-184]()

## Conclusion

The Instruments and Pricing module provides a comprehensive framework for modeling and pricing fixed income instruments and interest rate derivatives. Built on TensorFlow, it allows for efficient vectorized pricing of instrument batches and seamless integration with other TensorFlow Quant Finance components.

Sources:
[tf_quant_finance/experimental/instruments/__init__.py:1-76]()
[tf_quant_finance/experimental/instruments/BUILD:1-327]()

---

