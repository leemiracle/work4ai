<!-- source: DeepWiki mcp.deepwiki.com · repo domokane/FinancePy · page 2 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/market/curves/__init__.py](financepy/market/curves/__init__.py)
- [financepy/models/black.py](financepy/models/black.py)
- [financepy/models/equity_barrier_models.py](financepy/models/equity_barrier_models.py)
- [financepy/models/lmm_mc.py](financepy/models/lmm_mc.py)
- [financepy/models/volatility_fns.py](financepy/models/volatility_fns.py)
- [financepy/products/__init__.py](financepy/products/__init__.py)
- [financepy/products/bonds/__init__.py](financepy/products/bonds/__init__.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/credit/__init__.py](financepy/products/credit/__init__.py)
- [financepy/products/equity/equity_barrier_option.py](financepy/products/equity/equity_barrier_option.py)
- [requirements.txt](requirements.txt)
- [version.py](version.py)

</details>



This page outlines the overall architecture of FinancePy, focusing on the core design principles, component structure, and interaction patterns. It explains how the library implements the fundamental equation that drives financial product valuation.

For specific details about individual components, refer to the dedicated pages on [Core Components](#2.1), [Financial Products](#3), [Pricing Models](#4), and [Market Data](#5).

## The Fundamental Equation

FinancePy's architecture is built around a simple yet powerful concept:

```mermaid
graph LR
    Product["PRODUCT"] --> Valuation["VALUATION"]
    Model["MODEL"] --> Valuation
    Market["MARKET"] --> Valuation
```

This equation, **VALUATION = PRODUCT + MODEL + MARKET**, means that to value any financial instrument, you need:

1. A **PRODUCT** definition (e.g., a bond, option, or swap)
2. A **MODEL** to price it (e.g., Black-Scholes, Monte Carlo)
3. **MARKET** data to calibrate the model (e.g., yield curves, volatility surfaces)

Every financial product in FinancePy has a `value()` method that accepts a model and market data to produce a price.

Sources: [README.md:76-77]()

## High-Level Component Structure

FinancePy is organized into four main modules:

```mermaid
graph TD
    subgraph "FinancePy Library"
        Products["Products Module"]
        Models["Models Module"]
        Market["Market Data Module"]
        Utils["Utilities Module"]
    end
    
    Products -->|"uses"| Models
    Products -->|"uses"| Market
    Products -->|"uses"| Utils
    Models -->|"uses"| Utils
    Market -->|"uses"| Utils
```

- **Products Module**: Financial instruments categorized by asset class
- **Models Module**: Mathematical pricing models
- **Market Data Module**: Market information needed for valuations
- **Utilities Module**: Core functionality used by all other modules

Sources: [README.md:68-73](), [financepy/__init__.py:1-10]()

## Products Module

The Products module contains classes for various financial instruments:

```mermaid
graph TD
    Products["Products Module"] --> Bonds["Bond Products"]
    Products --> Equity["Equity Products"]
    Products --> FX["FX Products"]
    Products --> Rates["Interest Rate Products"]
    Products --> Credit["Credit Products"]
    
    Bonds --> Bond["Bond"]
    Bonds --> BondOption["BondOption"]
    Bonds --> BondZero["BondZero"]
    Bonds --> BondCallable["BondCallable"]
    
    Equity --> EquityOption["EquityOption"]
    Equity --> EquityBarrierOption["EquityBarrierOption"]
    
    FX --> FXOption["FXOption"]
    FX --> FXForward["FXForward"]
    
    Rates --> IborSwap["IborSwap"]
    Rates --> IborSwaption["IborSwaption"]
    
    Credit --> CDS["CDS"]
    Credit --> CDSBasket["CDSBasket"]
```

Each product class implements:
- Parameters that define the instrument
- A `value()` method that computes the price given a model and market data
- Risk metrics (e.g., duration, delta, gamma)

For example, the `Bond` class provides methods to calculate dirty price, yield to maturity, and duration, among others.

Sources: [financepy/products/bonds/__init__.py:1-14](), [financepy/products/credit/__init__.py:1-8](), [financepy/products/bonds/bond.py:95-278]()

## Models Module

The Models module implements various pricing methodologies:

```mermaid
graph TD
    Models["Models Module"] --> BS["Black-Scholes Family"]
    Models --> Trees["Tree-Based Models"]
    Models --> FD["Finite Difference"]
    Models --> MC["Monte Carlo"]
    Models --> VM["Volatility Models"]
    
    BS --> Black["Black"]
    BS --> BlackScholes["BlackScholes"]
    
    Trees --> BinomialTree["BinomialTree"]
    Trees --> TrinomialTree["TrinomialTree"]
    
    FD --> FDM["FiniteDifferenceMethod"]
    FD --> FDCN["CrankNicolson"]
    
    MC --> LMMMC["LMM_MC"]
    MC --> GBMMC["GBMProcess"]
    
    VM --> SABR["SABR"]
    VM --> VolFuncs["VolFunctions"]
```

Each model:
- Defines parameters for the pricing algorithm
- Implements methods for calculating prices and risk measures
- Provides calibration functionality to fit market data

For example, the `Black` class implements the Black model for option pricing, with methods for value, delta, gamma, and other Greeks.

Sources: [financepy/models/black.py:29-235](), [financepy/models/equity_barrier_models.py:13-201](), [financepy/models/lmm_mc.py:22-673](), [financepy/models/volatility_fns.py:17-26]()

## Market Data Module

The Market Data module represents market information required for valuation:

```mermaid
graph TD
    Market["Market Data Module"] --> Curves["Curves"]
    Market --> Volatility["Volatility Surfaces"]
    
    Curves --> DiscountCurve["DiscountCurve"]
    Curves --> ZeroCurve["ZeroCurve"]
    Curves --> YieldCurve["YieldCurve"]
    Curves --> CreditCurve["CreditCurve"]
    
    Volatility --> FXVol["FXVolSurface"]
    Volatility --> EquityVol["EquityVolSurface"]
    Volatility --> SwaptionVol["SwaptionVolSurface"]
```

Market data classes:
- Provide methods to construct curves and surfaces from market quotes
- Implement interpolation techniques
- Include bootstrapping algorithms for consistent market representation

Sources: [financepy/market/curves/__init__.py:1-10](), [financepy/products/bonds/bond.py:627-639]()

## Utilities Module

The Utilities module provides core functionality used throughout the library:

```mermaid
graph TD
    Utils["Utilities Module"] --> Date["Date"]
    Utils --> Calendar["Calendar"]
    Utils --> Schedule["Schedule"]
    Utils --> Math["Mathematical Functions"]
    Utils --> Solver["Numerical Solvers"]
    Utils --> Types["Global Types and Enumerations"]
    
    Date -->|"uses"| Calendar
    Schedule -->|"uses"| Date
    Schedule -->|"uses"| Calendar
    Solver -->|"uses"| Math
```

These utilities handle:
- Date and time calculations
- Business day conventions and calendars
- Cash flow scheduling
- Mathematical functions for finance
- Numerical optimization methods

Sources: [README.md:70]()

## Valuation Process Flow

The valuation process in FinancePy follows a consistent pattern:

```mermaid
sequenceDiagram
    participant User
    participant Product as "Product (e.g., Bond)"
    participant Model as "Model (e.g., Black)"
    participant Market as "Market (e.g., DiscountCurve)"
    
    User->>Product: Create product with parameters
    User->>Model: Create model with parameters
    User->>Market: Create market data
    User->>Product: value(model, marketData)
    Product->>Model: Calculate price
    Model->>Market: Get required data
    Market-->>Model: Return data
    Model-->>Product: Return price
    Product-->>User: Return price
```

This process is consistent across all product types, creating a uniform interface for valuation.

Sources: [financepy/products/bonds/bond.py:609-623](), [financepy/models/black.py:45-76]()

## Bond Pricing Example

A concrete example of the valuation equation in action is bond pricing:

```mermaid
graph TD
    Bond["Bond"] -->|"dirty_price_from_discount_curve()"| DiscountCurve["DiscountCurve"]
    Bond -->|"generates"| CashFlows["Cash Flows"]
    DiscountCurve -->|"df(date)"| DiscountFactors["Discount Factors"]
    CashFlows -->|"multiplied by"| DiscountFactors
    DiscountFactors -->|"sum"| BondPrice["Bond Price"]
    
    subgraph "Bond Methods"
        CleanPrice["clean_price_from_discount_curve()"]
        DirtyPrice["dirty_price_from_discount_curve()"]
        YTM["yield_to_maturity()"]
        Duration["modified_duration()"]
        Convexity["convexity_from_ytm()"]
    end
    
    Bond --- CleanPrice
    Bond --- DirtyPrice
    Bond --- YTM
    Bond --- Duration
    Bond --- Convexity
```

In this example:
1. The `Bond` class generates cash flows based on coupon dates and amounts
2. The `DiscountCurve` provides discount factors for each cash flow date
3. Each cash flow is multiplied by its corresponding discount factor
4. The sum of discounted cash flows gives the bond price

Sources: [financepy/products/bonds/bond.py:627-674]()

## Key Design Principles

FinancePy follows several core design principles:

| Principle | Description |
|-----------|-------------|
| Simplicity | Code is designed to be accessible to users with basic Python knowledge |
| Pure Python | All code is in Python, allowing users to examine the implementation |
| Performance | Numba is used for computational efficiency without sacrificing readability |
| Product-Based Design | Organized around products rather than models |
| Completeness | Provides comprehensive finance-related functionality in one library |
| Limited Inheritance | Avoids complex inheritance hierarchies for maintainability |

Sources: [README.md:49-58]()

## Code Organization

The codebase structure mirrors the architectural components:

```mermaid
graph TD
    FinancePy["financepy/"] --> Products["products/"]
    FinancePy --> Models["models/"]
    FinancePy --> Market["market/"]
    FinancePy --> Utils["utils/"]
    
    Products --> Bonds["bonds/"]
    Products --> Equity["equity/"]
    Products --> FX["fx/"]
    Products --> Rates["rates/"]
    Products --> Credit["credit/"]
    
    Models --> Black["black.py"]
    Models --> LMM["lmm_mc.py"]
    Models --> BarrierModels["equity_barrier_models.py"]
    
    Market --> Curves["curves/"]
    Market --> Volatility["volatility/"]
    
    Utils --> Date["date.py"]
    Utils --> Calendar["calendar.py"]
    Utils --> Schedule["schedule.py"]
    Utils --> Math["math.py"]
    Utils --> Solvers["solvers.py"]
```

This modular organization makes it easy to locate specific functionality and understand component relationships.

Sources: [financepy/products/__init__.py]()

## Performance Optimization

FinancePy uses Numba to achieve high performance while maintaining readable Python code:

```python
@njit(float64[:](float64, float64, float64, float64), fastmath=True, cache=True)
def calculate_d1_d2(f, t, k, v):
    # Implementation of Black-Scholes d1 and d2 calculations
```

This just-in-time compilation approach:
- Accelerates numerical computations to near-C++ speeds
- Preserves pure Python implementation for transparency
- Supports vectorization for efficient handling of arrays

Sources: [financepy/models/equity_barrier_models.py:16-17](), [financepy/models/black.py:293-311](), [requirements.txt:2-5]()

## Conclusion

FinancePy's architecture exemplifies a well-structured approach to financial modeling:

1. The core equation **VALUATION = PRODUCT + MODEL + MARKET** drives the design
2. Clear separation between products, models, and market data provides flexibility
3. Consistent interfaces make the library intuitive to use
4. Performance optimization with Numba enables efficient calculations
5. Modular organization supports extensibility and maintainability

This architecture enables users to perform sophisticated financial analysis without getting lost in implementation details, while still providing transparency for those who want to understand the underlying methods.

Sources: [README.md:31-47]()

---

