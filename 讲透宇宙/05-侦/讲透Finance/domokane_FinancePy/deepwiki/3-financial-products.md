<!-- source: DeepWiki mcp.deepwiki.com · repo domokane/FinancePy · page 3 Financial Products · fetched 2026-11-12 -->

# Financial Products

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/bonds/bond_annuity.py](financepy/products/bonds/bond_annuity.py)
- [financepy/products/bonds/bond_callable.py](financepy/products/bonds/bond_callable.py)
- [financepy/products/bonds/bond_mortgage.py](financepy/products/bonds/bond_mortgage.py)
- [financepy/products/bonds/bond_option.py](financepy/products/bonds/bond_option.py)
- [financepy/products/bonds/bond_yield_curve.py](financepy/products/bonds/bond_yield_curve.py)
- [financepy/products/bonds/bond_zero.py](financepy/products/bonds/bond_zero.py)
- [financepy/products/bonds/bond_zero_curve.py](financepy/products/bonds/bond_zero_curve.py)
- [financepy/products/bonds/yield_curve.py](financepy/products/bonds/yield_curve.py)
- [financepy/products/equity/equity_swap.py](financepy/products/equity/equity_swap.py)
- [financepy/products/equity/equity_swap_leg.py](financepy/products/equity/equity_swap_leg.py)
- [financepy/products/fx/fx_forward.py](financepy/products/fx/fx_forward.py)
- [financepy/products/rates/callable_swap.py](financepy/products/rates/callable_swap.py)
- [financepy/products/rates/ibor_bermudan_swaption.py](financepy/products/rates/ibor_bermudan_swaption.py)
- [financepy/products/rates/ibor_deposit.py](financepy/products/rates/ibor_deposit.py)
- [financepy/products/rates/ibor_fra.py](financepy/products/rates/ibor_fra.py)
- [financepy/products/rates/ibor_swap.py](financepy/products/rates/ibor_swap.py)
- [financepy/products/rates/ibor_swaption.py](financepy/products/rates/ibor_swaption.py)
- [financepy/products/rates/swap_fixed_leg.py](financepy/products/rates/swap_fixed_leg.py)
- [financepy/products/rates/swap_float_leg.py](financepy/products/rates/swap_float_leg.py)
- [financepy/utils/global_types.py](financepy/utils/global_types.py)
- [version.py](version.py)

</details>



This page provides an overview of the financial products and instruments available in the FinancePy library. Financial products are a core component of FinancePy, representing various financial contracts that can be priced and risk-managed using the library. For information about pricing models, see [Pricing Models](#4), and for details on market data representation, see [Market Data](#5).

## Overview and Architecture

In FinancePy, financial products follow the design principle expressed in the README:

**VALUATION = PRODUCT + MODEL + MARKET**

Each product's `value()` method takes a model and market data as inputs to produce a valuation. This separation of concerns enables flexible pricing across different market conditions and modeling approaches.

```mermaid
graph TD
    subgraph "Financial Products Architecture"
        Product["Product\n(Contract Terms)"]
        Market["Market Data\n(Curves, Volatility)"]
        Model["Model\n(Pricing Method)"]
        Valuation["Valuation\n(Price, Risk Metrics)"]
        
        Product --> Valuation
        Market --> Valuation
        Model --> Valuation
    end
```

Sources: [README.md:76-77]()

## Product Categories

FinancePy organizes financial products into several major categories:

```mermaid
graph TD
    subgraph "Product Categories"
        Products["Financial Products"]
        Bonds["Bond Products"]
        Equity["Equity Products"]
        FX["FX Products"]
        Rates["Interest Rate Products"]
        Credit["Credit Products"]
        
        Products --> Bonds
        Products --> Equity
        Products --> FX
        Products --> Rates
        Products --> Credit
    end
```

Sources: [README.md:69-74](), [financepy/products/bonds/bond.py](), [financepy/products/equity/equity_swap.py](), [financepy/products/fx/fx_forward.py](), [financepy/products/rates/ibor_swap.py]()

### Bond Products

FinancePy implements a wide range of bond products, from standard fixed-coupon bonds to more complex structures like callable bonds and convertible bonds.

```mermaid
graph TD
    subgraph "Bond Products Hierarchy"
        Bond["Bond\n(Fixed Coupon)"]
        BondZero["BondZero\n(Zero Coupon)"]
        BondAnnuity["BondAnnuity"]
        BondCallable["BondCallable\n(Embedded Options)"]
        BondOption["BondOption\n(Option on Bond)"]
        BondMortgage["BondMortgage"]
        
        Bond --> BondCallable
        Bond --> BondOption
    end
```

Key bond classes include:

- **Bond**: Standard fixed-coupon bond with regular coupon payments and principal repayment at maturity.
- **BondZero**: Zero-coupon bond issued at a discount with no periodic payments.
- **BondAnnuity**: Sequence of regular payments with no principal repayment.
- **BondCallable**: Bond with embedded call or put options.
- **BondOption**: Option to buy or sell a bond at a predetermined strike price.
- **BondMortgage**: Mortgage structure with principal amortization.

The Bond class provides extensive functionality for bond analytics including:
- Dirty and clean price calculations
- Yield to maturity
- Duration (Macauley, modified)
- Convexity
- Option-adjusted spread (OAS)
- Asset swap spread

Sources: [financepy/products/bonds/bond.py](), [financepy/products/bonds/bond_zero.py](), [financepy/products/bonds/bond_callable.py](), [financepy/products/bonds/bond_option.py](), [financepy/products/bonds/bond_annuity.py](), [financepy/products/bonds/bond_mortgage.py]()

### Equity Products

FinancePy supports various equity derivatives, particularly focused on equity swaps.

```mermaid
graph TD
    subgraph "Equity Products"
        EquitySwap["EquitySwap"]
        EquitySwapLeg["EquitySwapLeg"]
        
        EquitySwap --> EquitySwapLeg
    end
```

- **EquitySwap**: Contract where an equity payment leg is exchanged for a series of floating rate payments.
- **EquitySwapLeg**: Individual leg of an equity swap representing equity returns.

The library handles various return types (total return, price return) and supports different payment frequencies and day count conventions.

Sources: [financepy/products/equity/equity_swap.py](), [financepy/products/equity/equity_swap_leg.py]()

### FX Products

Foreign exchange products include forwards and various types of FX options.

```mermaid
graph TD
    subgraph "FX Products"
        FXForward["FXForward"]
        FXOptions["FX Options (Various)"]
    end
```

- **FXForward**: Contract to buy or sell currency at a forward rate decided today.

FX products handle currency pair specifications (e.g., EURUSD), notional currency, and settlement mechanics.

Sources: [financepy/products/fx/fx_forward.py]()

### Interest Rate Products

FinancePy provides a comprehensive set of interest rate derivatives including swaps, swaptions, and money market instruments.

```mermaid
graph TD
    subgraph "Interest Rate Products"
        IborSwap["IborSwap"]
        IborSwaption["IborSwaption"]
        SwapFixedLeg["SwapFixedLeg"]
        SwapFloatLeg["SwapFloatLeg"]
        IborFRA["IborFRA"]
        IborDeposit["IborDeposit"]
        IborBermudan["IborBermudanSwaption"]
        
        IborSwap --> SwapFixedLeg
        IborSwap --> SwapFloatLeg
    end
```

Key interest rate products include:

- **IborSwap**: Standard interest rate swap with fixed vs. floating payments.
- **SwapFixedLeg**: Fixed-rate leg of an interest rate swap.
- **SwapFloatLeg**: Floating-rate leg tied to an Ibor index.
- **IborSwaption**: Option to enter into an interest rate swap.
- **IborFRA**: Forward Rate Agreement on an Ibor rate.
- **IborDeposit**: Short-term money market deposit.
- **IborBermudanSwaption**: Bermudan-style option on an interest rate swap.

Sources: [financepy/products/rates/ibor_swap.py](), [financepy/products/rates/swap_fixed_leg.py](), [financepy/products/rates/swap_float_leg.py](), [financepy/products/rates/ibor_swaption.py](), [financepy/products/rates/ibor_fra.py](), [financepy/products/rates/ibor_deposit.py](), [financepy/products/rates/ibor_bermudan_swaption.py]()

## Common Implementation Patterns

The financial products in FinancePy share several implementation patterns:

### Product Definition

Products are typically defined by:
1. Dates (start, maturity, payment dates)
2. Cash flow amounts or rates
3. Contract specifications (notional, currency, etc.)
4. Payment conventions (day count, frequency, etc.)

```mermaid
graph LR
    subgraph "Product Definition Pattern"
        ProdDef["Product Definition"]
        Dates["Contract Dates"]
        Flows["Cash Flow Terms"]
        Specs["Contract Specifications"]
        Conventions["Payment Conventions"]
        
        ProdDef --> Dates
        ProdDef --> Flows
        ProdDef --> Specs
        ProdDef --> Conventions
    end
```

### Valuation Interface

Most products implement a standard valuation interface with these patterns:

1. A `value()` method that takes:
   - Valuation date
   - Discount curve
   - (Optional) Model parameters
   - (Optional) Market data (index curves, volatility surfaces)

2. Supporting methods for risk metrics:
   - Duration, convexity, etc. for bonds
   - Greeks for options
   - Cash flow generation and analysis

```mermaid
graph TD
    subgraph "Valuation Process"
        Product["Product Object"]
        ValuationDate["Valuation Date"]
        DiscountCurve["Discount Curve"]
        Model["Model (optional)"]
        MarketData["Additional Market Data"]
        
        Product --> ValMethod["value() Method"]
        ValuationDate --> ValMethod
        DiscountCurve --> ValMethod
        Model --> ValMethod
        MarketData --> ValMethod
        
        ValMethod --> Valuation["Product Valuation"]
        
        Valuation --> RiskMetrics["Risk Metrics"]
    end
```

Sources: [financepy/products/bonds/bond.py:240-246](), [financepy/products/equity/equity_swap.py:121-145](), [financepy/products/fx/fx_forward.py:74-146](), [financepy/products/rates/ibor_swap.py:155-190]()

## Type System for Products

FinancePy uses enumerations to standardize option types, exercise styles, and other product parameters:

```mermaid
graph TD
    subgraph "Product Type System"
        OptionTypes["OptionTypes Enum"]
        SwapTypes["SwapTypes Enum"]
        FinExerciseTypes["FinExerciseTypes Enum"]
        ReturnTypes["ReturnTypes Enum"]
        
        OptionTypes -->|Types| European["EUROPEAN_CALL/PUT"]
        OptionTypes -->|Types| American["AMERICAN_CALL/PUT"]
        OptionTypes -->|Types| Digital["DIGITAL_CALL/PUT"]
        OptionTypes -->|Types| Asian["ASIAN_CALL/PUT"]
        
        SwapTypes -->|Types| Pay["PAY"]
        SwapTypes -->|Types| Receive["RECEIVE"]
        
        FinExerciseTypes -->|Types| Eu["EUROPEAN"]
        FinExerciseTypes -->|Types| Berm["BERMUDAN"]
        FinExerciseTypes -->|Types| Am["AMERICAN"]
        
        ReturnTypes -->|Types| TotalReturn["TOTAL_RETURN"]
        ReturnTypes -->|Types| PriceReturn["PRICE_RETURN"]
    end
```

Sources: [financepy/utils/global_types.py]()

## Product Valuation Example

This example shows the typical workflow for valuing a financial product in FinancePy:

```mermaid
graph TD
    subgraph "Bond Pricing Example"
        Define["Define Bond\n(dates, coupon, etc.)"]
        MarketSetup["Setup Market Data\n(discount curve)"]
        ModelSetup["Setup Model\n(if needed)"]
        Value["Call value() method"]
        Results["Process Results"]
        
        Define --> MarketSetup
        MarketSetup --> ModelSetup
        ModelSetup --> Value
        Value --> Results
    end
```

The process follows these steps:
1. Define the product with its terms and conditions
2. Set up required market data (curves, volatility surfaces)
3. Configure a pricing model (if needed)
4. Call the `value()` method
5. Process the valuation results (price, risk metrics)

## Key Design Principles

The product implementations in FinancePy follow several key design principles:

1. **Separation of concerns**: Products, models, and market data are kept separate
2. **Flexibility**: Products can be valued with different models and market data
3. **Simplicity**: Code is kept simple and readable
4. **Full Python implementation**: All code is in Python (using Numba for performance)
5. **Product-based design**: Users can find products easily without worrying about models

Sources: [README.md:50-58]()

## Summary

FinancePy provides a comprehensive set of financial products across multiple asset classes, with a consistent interface for valuation and risk management. The library's design principles make it accessible for users who need to price and analyze financial instruments while providing the flexibility to use different market data sources and pricing models.

---

