# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/__init__.template](financepy/__init__.template)
- [financepy/models/black.py](financepy/models/black.py)
- [financepy/models/equity_barrier_models.py](financepy/models/equity_barrier_models.py)
- [financepy/models/lmm_mc.py](financepy/models/lmm_mc.py)
- [financepy/models/volatility_fns.py](financepy/models/volatility_fns.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/equity/equity_barrier_option.py](financepy/products/equity/equity_barrier_option.py)
- [financepy/products/rates/ibor_basis_swap.py](financepy/products/rates/ibor_basis_swap.py)
- [financepy/products/rates/ois.py](financepy/products/rates/ois.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [version.py](version.py)

</details>



FinancePy is a Python library for pricing and risk management of financial instruments and derivatives. It provides a comprehensive set of tools for valuing and analyzing various financial products including equities, fixed income, foreign exchange, interest rates, and credit derivatives. This wiki page introduces the library's purpose, architecture, and core functionality.

## Purpose and Scope

FinancePy aims to deliver a versatile financial modeling platform with the following key characteristics:

- **Comprehensive coverage** of financial products and pricing models
- **Performance optimization** via Numba for Python code that approaches C++ speeds
- **Transparency** with readable, accessible Python source code
- **Product-based design** allowing users to focus on specific products rather than underlying models
- **Educational value** for students, academics, and practitioners

The library targets financial professionals, academics, students, quantitative analysts, traders, risk managers, and portfolio managers who need to price or analyze financial derivatives.

Sources: [README.md:31-46]()

## Core Philosophy

FinancePy is built around a fundamental equation that represents how any financial product is valued:

```
VALUATION = PRODUCT + MODEL + MARKET
```

This equation embodies the library's design approach: to value any financial product, you need to define the product itself, select an appropriate pricing model, and provide relevant market data.

Sources: [README.md:76-79]()

## High-Level Architecture

```mermaid
graph TD
    subgraph "FinancePy Core Components"
        Products["Products<br>(Financial Instruments)"]
        Models["Models<br>(Pricing Algorithms)"]
        Market["Market<br>(Data & Curves)"]
        Utils["Utils<br>(Support Functions)"]
    end
    
    Products -->|uses| Models
    Products -->|uses| Market
    Products -->|uses| Utils
    Models -->|uses| Utils
    Market -->|uses| Utils
    
    Products -->|produces| Valuation["Valuation<br>Pricing & Risk"]
    Models -->|contributes to| Valuation
    Market -->|feeds| Valuation
```

The library is organized into four primary modules:

1. **Utils**: Core utility functions supporting the entire library, including date handling, calendars, scheduling, mathematical routines, and numerical solvers.

2. **Market**: Classes and functions for representing market data, including discount curves, volatility surfaces, and other market parameters needed for valuation.

3. **Models**: Implementation of various pricing models ranging from Black-Scholes to complex stochastic volatility models and Monte Carlo simulations.

4. **Products**: The financial instruments themselves, organized by asset class, with implementations for their specific pricing behavior.

Sources: [README.md:68-77](), [financepy/__init__.py:1-11]()

## Version and Status

FinancePy is currently in beta version. The version at the time of writing is 0.370 as defined in [version.py:1]().

Sources: [financepy/__init__.py:1-11](), [version.py:1]()

## Supported Product Categories

```mermaid
graph TD
    subgraph "Financial Products"
        Bonds["Bonds"]
        Equity["Equity"]
        FX["Foreign Exchange"]
        Rates["Interest Rates"]
        Credit["Credit"]
    end
    
    Bonds --> Bond[Fixed Coupon Bonds]
    Bonds --> ZeroBond[Zero Coupon Bonds]
    Bonds --> CallableBond[Callable Bonds]
    Bonds --> ConvertibleBond[Convertible Bonds]
    
    Equity --> EqOption[Vanilla Options]
    Equity --> EqBarrierOption[Barrier Options]
    Equity --> EqAsianOption[Asian Options]
    Equity --> EqSwap[Equity Swaps]
    
    FX --> FXOption[FX Options]
    FX --> FXForward[FX Forwards]
    FX --> FXBarrierOption[FX Barrier Options]
    
    Rates --> IborSwap[Ibor Swaps]
    Rates --> OIS[OIS]
    Rates --> IborBasisSwap[Ibor Basis Swaps]
    Rates --> Swaption[Swaptions]
    
    Credit --> CDS[Credit Default Swaps]
    Credit --> CDSBasket[CDS Baskets]
```

FinancePy provides implementations for a wide range of financial products across different asset classes. Each product class implements valuation methods that integrate with the models and market data components.

Sources: [financepy/products/bonds/bond.py:1-986](), [financepy/products/equity/equity_barrier_option.py:1-280](), [financepy/products/rates/ois.py:1-233](), [financepy/products/rates/ibor_basis_swap.py:1-187]()

## Pricing Models

```mermaid
graph TD
    subgraph "Pricing Models"
        BS["Black-Scholes<br>& Variants"]
        FD["Finite<br>Difference"]
        Trees["Tree<br>Methods"]
        MC["Monte Carlo<br>Simulation"]
        Volatility["Volatility<br>Models"]
    end
    
    BS --> BlackAnalytic["Analytical<br>Solutions"]
    
    FD --> FDPDE["PDE<br>Solvers"]
    
    Trees --> Binomial["Binomial<br>Trees"]
    Trees --> Trinomial["Trinomial<br>Trees"]
    Trees --> HW["Hull-White<br>Trees"]
    
    MC --> GBM["Geometric<br>Brownian Motion"]
    MC --> LMM["LIBOR Market<br>Model"]
    
    Volatility --> SABR["SABR<br>Model"]
    Volatility --> SVI["SVI<br>Surfaces"]
```

The library implements a variety of pricing models for different financial instruments. The Black-Scholes model and its variants form the foundation for many option pricing calculations, while more sophisticated models like SABR, Monte Carlo, and Finite Difference methods handle complex derivative structures.

Sources: [financepy/models/black.py:1-416](), [financepy/models/lmm_mc.py:1-805](), [financepy/models/equity_barrier_models.py:1-204](), [financepy/models/volatility_fns.py:1-254]()

## Market Data Representation

FinancePy uses various curve and surface types to represent market data needed for pricing:

1. **Discount Curves**: For present value calculations (risk-free rates, LIBOR, etc.)
2. **Volatility Surfaces**: For option pricing across strikes and maturities
3. **Credit Curves**: For pricing credit derivatives
4. **Yield Curves**: For bond pricing

This market data integrates with products and models to produce valuations.

## Valuation Workflow

```mermaid
flowchart TD
    subgraph "Valuation Process"
        direction LR
        Product["Define Product<br>Parameters"]
        Market["Build Market<br>Data Objects"]
        Model["Select Pricing<br>Model"]
        Pricing["Calculate<br>Price/Value"]
        Risk["Calculate<br>Risk Metrics"]
    end
    
    Product --> Pricing
    Market --> Pricing
    Model --> Pricing
    Pricing --> Risk
    
    subgraph "Example: Bond Valuation"
        Bond["Bond Class<br>Payment Schedule<br>Coupon Rate"]
        Curve["Discount Curve<br>Yield Curve"]
        YieldCalc["Yield Calculator<br>Present Value"]
        BondPrice["Clean Price<br>Dirty Price"]
        BondRisk["Duration<br>Convexity"]
    end
    
    Bond -.-> BondPrice
    Curve -.-> BondPrice
    YieldCalc -.-> BondPrice
    BondPrice -.-> BondRisk
```

The valuation process in FinancePy follows a consistent pattern across different product types:

1. **Define the product**: Create a product instance with its parameters
2. **Provide market data**: Build necessary curves and surfaces
3. **Select a model**: Choose an appropriate pricing model
4. **Calculate value**: Calculate price and other metrics
5. **Analyze risk**: Calculate risk measures like sensitivities (Greeks)

This modular approach allows for flexibility in pricing different instruments while maintaining a consistent interface.

Sources: [README.md:76-79]()

## Technical Requirements

FinancePy has the following dependencies:

- numba (version 0.60.0)
- numpy (version 1.26.4)
- scipy (version 1.13.1)
- llvmlite (version 0.43.0)
- Other supporting libraries: pandas, ipython, prettytable

Sources: [requirements.txt:1-7](), [setup.py:49-58]()

## License and Contribution

FinancePy is distributed under the GPL-3.0 License. The project welcomes contributions, particularly from those with knowledge of Quantitative Finance and Python.

Contribution guidelines include maintaining PEP8 compliance, providing clear documentation, testing, and prioritizing readability and speed.

Sources: [README.md:17-27](), [README.md:97-97]()

## Relationship to Other Wiki Pages

For more detailed information on specific components:

- For detailed architecture information, see [Architecture](#2)
- For information about specific financial products, see [Financial Products](#3)
- For details on pricing models, see [Pricing Models](#4)
- For information about market data representation, see [Market Data](#5)
- For details on utility functions, see [Utilities](#6)
- For usage examples, see [Usage Examples](#7)

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/models/black.py](financepy/models/black.py)
- [financepy/models/equity_barrier_models.py](financepy/models/equity_barrier_models.py)
- [financepy/models/lmm_mc.py](financepy/models/lmm_mc.py)
- [financepy/models/volatility_fns.py](financepy/models/volatility_fns.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/equity/equity_barrier_option.py](financepy/products/equity/equity_barrier_option.py)
- [financepy/products/rates/ibor_lmm_products.py](financepy/products/rates/ibor_lmm_products.py)
- [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py](financepy/products/rates/swaps/FinFixedFixedXCcySwap.py)
- [financepy/products/rates/swaps/FinFixedIborXCcySwap.py](financepy/products/rates/swaps/FinFixedIborXCcySwap.py)
- [financepy/products/rates/swaps/FinIborIborSwap.py](financepy/products/rates/swaps/FinIborIborSwap.py)
- [financepy/products/rates/swaps/FinIborIborXCcySwap.py](financepy/products/rates/swaps/FinIborIborXCcySwap.py)
- [financepy/utils/date.py](financepy/utils/date.py)
- [financepy/utils/schedule.py](financepy/utils/schedule.py)
- [requirements.txt](requirements.txt)
- [version.py](version.py)

</details>



## Introduction

This document covers the fundamental building blocks that make up the FinancePy library's architecture. FinancePy is a Python-based library for pricing and risk-managing financial instruments. The core components described here form the foundation upon which all of the library's functionality is built.

For an overview of the entire FinancePy library and its purpose, see [Overview](#1). For information about specific design principles, see [Design Principles](#2.2).

## Architecture Overview

FinancePy is structured around four major component categories that work together to provide a comprehensive financial derivatives pricing and risk management system.

```mermaid
graph TD
    subgraph "FinancePy Core Architecture"
        Utils["Utilities"]
        Market["Market Data"]
        Models["Models"]
        Products["Products"]
    end
    
    Products -->|uses| Market
    Products -->|uses| Models
    Products -->|uses| Utils
    Models -->|uses| Utils
    Market -->|uses| Utils
```

The key principle driving FinancePy's design is captured in the equation:

**VALUATION = PRODUCT + MODEL + MARKET**

This formula represents how any valuation in the system is produced by combining:
- A financial **PRODUCT** with its specific contractual terms
- A pricing **MODEL** appropriate for that product
- **MARKET** data required for the valuation

Each product has a `value()` method that takes both a model and market data to produce a price. This design allows for flexibility in how products can be valued while maintaining a consistent interface.

Sources: [README.md:76-79]()

## Utility Components

The Utilities module forms the foundation of the library, providing essential functionality that is used throughout the other components. These utilities handle date manipulation, calendar operations, schedule generation, day count conventions, and mathematical functions.

```mermaid
graph TD
    subgraph "Utility Components"
        Date["Date"]
        Calendar["Calendar"]
        Schedule["Schedule"]
        DayCount["DayCount"]
        Math["Mathematical Functions"]
        Solvers["Numerical Solvers"]
        ErrorHandling["Error Handling"]
    end
    
    Schedule -->|uses| Date
    Schedule -->|uses| Calendar
    Calendar -->|uses| Date
    DayCount -->|uses| Date
```

### Date Class

The `Date` class is a fundamental component that provides date manipulation capabilities beyond what's available in Python's standard library. It handles date arithmetic, business day adjustments, and financial date conventions.

Key features include:
- Date creation and manipulation
- Adding days, months, years
- Calculating date differences
- Handling business days and weekends
- Supporting IMM dates and CDS dates
- Adding date tenors

Sources: [financepy/utils/date.py:226-984]()

### Calendar and Schedule Classes

The `Calendar` class implements financial calendars for determining business days across different jurisdictions. The `Schedule` class generates series of dates for financial contracts according to market conventions.

The `Schedule` class is particularly important for generating payment dates for instruments like swaps, bonds, and other cash-flowing securities. It follows ISDA standard rules for date generation.

Sources: [financepy/utils/schedule.py:20-286]()

## Market Data Components

Market data components represent the various types of market information needed for pricing financial instruments. They capture the time value of money, volatility, and other market parameters.

```mermaid
graph TD
    subgraph "Market Data Components"
        Curves["Curves"]
        VolSurfaces["Volatility Surfaces"]
        Correlations["Correlation Matrices"]
    end
    
    subgraph "Curves"
        DiscountCurve["DiscountCurve"]
        IborCurve["IborCurve"]
        CreditCurve["CreditCurve"]
        BondCurve["BondCurve"]
    end
    
    subgraph "Volatility Surfaces"
        EquityVolSurface["EquityVolSurface"]
        FXVolSurface["FXVolSurface"]
        IRVolSurface["IRVolSurface"]
    end
    
    Curves -->|contains| DiscountCurve
    Curves -->|contains| IborCurve
    Curves -->|contains| CreditCurve
    Curves -->|contains| BondCurve
    
    VolSurfaces -->|contains| EquityVolSurface
    VolSurfaces -->|contains| FXVolSurface
    VolSurfaces -->|contains| IRVolSurface
```

The market data components are designed to handle the complexities of financial market data, including:
- Term structures of interest rates
- Volatility surfaces that vary by strike and maturity
- Correlation matrices for multi-asset models

Sources: [financepy/products/bonds/bond_zero_curve.py](), [financepy/models/volatility_fns.py:17-254]()

## Model Components

Models implement the mathematical frameworks used to price financial derivatives. These range from simple analytical models to complex numerical methods.

```mermaid
graph TD
    subgraph "Model Components"
        BS["Black-Scholes"]
        FD["Finite Difference"]
        Trees["Tree Models"]
        MC["Monte Carlo"]
        VolModels["Volatility Models"]
    end
    
    subgraph "Black-Scholes Models"
        BlackModel["Black"]
        BlackScholes["BlackScholes"]
    end
    
    subgraph "Tree Models"
        Binomial["BinomialTree"]
        Trinomial["TrinomialTree"]
    end
    
    subgraph "Monte Carlo Models"
        LMM["LMM"]
        Heston["Heston"]
        SABR["SABR"]
    end
    
    BS -->|contains| BlackModel
    BS -->|contains| BlackScholes
    
    Trees -->|contains| Binomial
    Trees -->|contains| Trinomial
    
    MC -->|contains| LMM
    MC -->|contains| Heston
    
    VolModels -->|contains| SABR
```

### Black Model

The `Black` class implements Black's model for pricing options in the forward measure. This model is widely used for pricing options on futures and forward contracts.

Key features:
- Analytical pricing formulas
- Greeks calculation (delta, gamma, theta, vega)
- Support for different implementation types (analytical, tree-based)

Sources: [financepy/models/black.py:29-416]()

### Libor Market Model (LMM)

The LMM implementation provides Monte Carlo simulation of interest rate evolution, which is essential for pricing interest rate derivatives like swaptions and caps.

Sources: [financepy/models/lmm_mc.py:32-1108](), [financepy/products/rates/ibor_lmm_products.py:45-397]()

## Product Components

The Products module contains implementations of various financial instruments. Each product class encapsulates the contract terms and provides methods for valuation and risk management.

```mermaid
graph TD
    subgraph "Product Components"
        Bonds["Bond Products"]
        Equity["Equity Products"]
        IR["Interest Rate Products"]
        FX["FX Products"]
        Credit["Credit Products"]
    end
    
    subgraph "Bond Products"
        Bond["Bond"]
        ZeroBond["BondZero"]
        FloatingBond["BondFRN"]
    end
    
    subgraph "Equity Products"
        VanillaOption["EquityVanillaOption"]
        BarrierOption["EquityBarrierOption"]
        AsianOption["EquityAsianOption"]
    end
    
    subgraph "Interest Rate Products"
        Swap["IborSwap"]
        Swaption["IborSwaption"]
        Cap["IborCap"]
        XCcySwap["FixedIborXCcySwap"]
    end
    
    Bonds -->|contains| Bond
    Bonds -->|contains| ZeroBond
    Bonds -->|contains| FloatingBond
    
    Equity -->|contains| VanillaOption
    Equity -->|contains| BarrierOption
    Equity -->|contains| AsianOption
    
    IR -->|contains| Swap
    IR -->|contains| Swaption
    IR -->|contains| Cap
    IR -->|contains| XCcySwap
```

### Bond Classes

The `Bond` class is a comprehensive implementation of fixed-coupon bonds. It handles various bond market conventions and provides methods for calculating:
- Clean and dirty prices
- Yields to maturity
- Duration and convexity
- Cash flows
- Accrued interest

Sources: [financepy/products/bonds/bond.py:95-1022]()

### Equity Products

Equity products include various option types, such as the `EquityBarrierOption` class which implements barrier options on equity underliers. These products use Black-Scholes and other models for pricing.

Sources: [financepy/products/equity/equity_barrier_option.py:24-280]()

### Interest Rate Products

Interest rate products include swaps, swaptions, caps, floors, and other derivatives. Classes like `FixedIborXCcySwap` implement cross-currency swaps between a fixed-rate leg and a floating-rate (Ibor) leg.

Sources: [financepy/products/rates/swaps/FinFixedIborXCcySwap.py:20-444](), [financepy/products/rates/swaps/FinIborIborSwap.py:18-323](), [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py:20-445]()

## Component Interaction

The interaction between components follows a clear pattern that implements the VALUATION equation. This is illustrated in the following diagram:

```mermaid
graph TD
    subgraph "Valuation Process"
        Product["Product (e.g., Bond, Option)"]
        Model["Model (e.g., Black-Scholes)"]
        Market["Market Data (e.g., Curves, Surfaces)"]
        ValueMethod["value() Method"]
        Price["Price/Valuation"]
    end
    
    Product -->|contractual terms| ValueMethod
    Model -->|pricing algorithm| ValueMethod
    Market -->|rates, volatilities| ValueMethod
    ValueMethod -->|calculates| Price
```

A typical interaction might look like:
1. Create a product instance with specific contract terms
2. Obtain or construct appropriate market data
3. Select and configure a suitable model
4. Call the product's `value()` method, passing the model and market data
5. Retrieve the resulting price and risk metrics

### Example Flow for an Equity Option

```mermaid
sequenceDiagram
    participant Client
    participant EquityOption
    participant BlackModel
    participant DiscountCurve
    participant VolSurface
    
    Client->>EquityOption: create(expiry_dt, strike_price, etc.)
    Client->>BlackModel: create(volatility)
    Client->>DiscountCurve: create(value_dt, rates)
    Client->>VolSurface: create(strikes, expiries, vols)
    Client->>EquityOption: value(value_dt, stock_price, discount_curve, dividend_curve, model)
    EquityOption->>BlackModel: value(forward_rate, strike_rate, time_to_expiry, df, option_type)
    BlackModel->>EquityOption: option_value
    EquityOption->>Client: price
```

This pattern is consistent across different product types, with each product implementing its own `value()` method that knows how to interact with the appropriate models and market data.

Sources: [financepy/products/equity/equity_barrier_option.py:57-120](), [financepy/models/black.py:44-76]()

## Dependencies and Requirements

FinancePy is built on several key Python libraries that provide the numerical and computational infrastructure needed for financial calculations:

| Library | Purpose |
|---------|---------|
| NumPy | Numerical computing and array operations |
| Numba | Just-in-time compilation for performance critical code |
| SciPy | Scientific computing, optimization, and numerical methods |
| LLVM Lite | Required by Numba |
| IPython | Interactive computing |
| pandas | Data analysis and manipulation |
| prettytable | Formatted table output |

Sources: [requirements.txt:1-8]()

The library version as of this documentation is 0.370.

Sources: [financepy/__init__.py:3-10](), [version.py:1-2]()

This core architecture provides the foundation for FinancePy's extensive capabilities in pricing and risk management of financial derivatives.

---

# Page: Design Principles

# Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinancePyManual.pdf](FinancePyManual.pdf)
- [README.md](README.md)
- [docs/FinancePyManual.pdf](docs/FinancePyManual.pdf)
- [docs/head.tex](docs/head.tex)
- [docs/make_user_guide.py](docs/make_user_guide.py)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)
- [financepy/utils/solver_nm.py](financepy/utils/solver_nm.py)
- [version.py](version.py)

</details>



This document describes the fundamental design principles and architectural patterns that guide the FinancePy library's implementation. FinancePy follows specific design approaches that make it both powerful for financial modeling and accessible to users. For information on core components and implementation details, see [Core Components](#2.1).

## Core Philosophy

FinancePy follows several key philosophical principles that guide its development:

1. **Python-first approach**: The library is entirely written in Python to ensure users can examine all code down to the lowest level.

2. **Simplicity over complexity**: Code readability takes precedence over overly complex designs.

3. **Product-based design**: The architecture prioritizes a product-based approach rather than a model-based one, allowing users to focus on pricing specific products without worrying about model complexity.

4. **Performance with transparency**: Numba is used to achieve C++-like speeds while maintaining the readability and inspectability of Python code.

5. **Completeness**: The library aims to provide comprehensive finance-related functionality in one place with a consistent interface.

6. **Limited inheritance**: Inheritance is used judiciously, only when it enables significant code reuse.

7. **Accessibility**: The design makes it easy for interested parties to understand the code and contribute.

Sources:
- [README.md:39-61]()
- [README.md:67-76]()

## Architectural Pattern

The core architectural pattern of FinancePy follows a fundamental equation:

**VALUATION = PRODUCT + MODEL + MARKET**

This equation represents the design principle that any financial valuation requires three distinct components:

1. **PRODUCT**: The specific financial instrument being valued
2. **MODEL**: The mathematical/theoretical model used for valuation 
3. **MARKET**: The relevant market data (curves, volatilities, etc.)

This pattern is consistently implemented throughout the library, with the interface to each product having a `value()` function that takes a model and market data to produce a price.

```mermaid
graph TD
    subgraph "Fundamental Equation"
        Product["PRODUCT<br>(Financial Instrument)"]
        Model["MODEL<br>(Valuation Model)"]
        Market["MARKET<br>(Market Data)"]
        Valuation["VALUATION<br>(Price/Risk)"]

        Product --> Valuation
        Model --> Valuation
        Market --> Valuation
    end
```

Sources:
- [README.md:76-79]()
- [financepy/products/bonds/bond.py:91-241]()
- [financepy/products/fx/fx_vanilla_option.py:174-231]()

## Code Organization

The FinancePy library is organized into several major modules that reflect the architectural pattern:

```mermaid
flowchart TD
    subgraph "FinancePy Library Structure"
        Utils["Utils<br>Date, Calendar, Math, etc."]
        Market["Market<br>Curves, Volatility Surfaces"]
        Models["Models<br>Black-Scholes, SABR, etc."]
        Products["Products<br>Bonds, Equity, FX, etc."]

        Utils --> Market
        Utils --> Models
        Utils --> Products
        Market --> Products
        Models --> Products
    end
```

- **Utils**: Contains utility functions and classes for date handling, calendars, schedule generation, math helpers, and other supporting functionality.
- **Market**: Houses modules for representing market data like discount curves and volatility surfaces.
- **Models**: Contains the mathematical models used for valuation, from simple Black-Scholes to complex stochastic volatility models.
- **Products**: Implements the actual financial instruments, organizing them by category (bonds, equity, FX, rates, credit).

Sources:
- [README.md:68-74]()
- [financepy/market/curves/discount_curve.py:25-29]()
- [financepy/market/volatility/fx_vol_surface.py:527-533]()

## Interface Design Pattern

The interface design follows a consistent pattern across products where each financial instrument:

1. Is initialized with its key parameters and contractual terms
2. Provides a `value()` method that takes market data and a model as inputs
3. Returns valuation results that can include price and risk metrics

```mermaid
sequenceDiagram
    participant Client
    participant Product as "Product (e.g., Bond, Option)"
    participant Model as "Model (e.g., BlackScholes)"
    participant Market as "Market Data (e.g., DiscountCurve)"
    
    Client->>Product: create(contractual terms)
    Client->>Market: create(market data)
    Client->>Model: create(model parameters)
    Client->>Product: value(Market, Model)
    Product->>Model: calculate price using market data
    Model-->>Product: return valuation result
    Product-->>Client: return price and risk metrics
```

Sources:
- [financepy/products/bonds/bond.py:95-166]()
- [financepy/products/fx/fx_vanilla_option.py:177-233]()
- [financepy/products/fx/fx_digital_option.py:21-33]()

## Class Design and Inheritance

FinancePy uses inheritance judiciously, primarily in cases where there's significant shared functionality:

```mermaid
classDiagram
    class DiscountCurve {
        +value_dt: Date
        +df(dt): float
        +df_t(t): float
        +zero_rate(): float
        +fwd(): float
    }
    
    DiscountCurve <|-- DiscountCurveFlat
    DiscountCurve <|-- DiscountCurvePWF
    DiscountCurve <|-- DiscountCurveZeros
    
    class FXOption {
        +value(valuedt, spot, domestic_curve, foreign_curve, model): dict
    }
    
    FXOption <|-- FXVanillaOption
    FXOption <|-- FXDigitalOption
    FXOption <|-- FXDoubleDigitalOption
```

This approach provides a good balance between code reuse and maintaining simplicity. Base classes like `DiscountCurve` provide common functionality while derived classes implement specific behaviors.

Sources:
- [financepy/market/curves/discount_curve.py:25-74]()
- [financepy/market/curves/discount_curve_flat.py:25-56]()
- [financepy/market/curves/discount_curve_zeros.py:23-64]()
- [financepy/products/fx/fx_vanilla_option.py:176-299]()
- [financepy/products/fx/fx_digital_option.py:21-91]()

## Performance Optimization Pattern

FinancePy uses Numba for performance optimization while maintaining code readability:

1. **JIT compilation**: Functions are decorated with `@njit` to compile them to machine code
2. **Vectorization**: Operations are designed to work efficiently with NumPy arrays
3. **Caching**: Common calculations are cached to avoid redundancy

This approach allows the library to achieve performance comparable to C++ without sacrificing the readability and flexibility of Python.

Sources:
- [financepy/market/volatility/fx_vol_surface.py:60-79]()
- [financepy/market/volatility/fx_vol_surface_plus.py:60-79]()
- [financepy/utils/solver_nm.py:30-96]()

## Mathematical Implementation Approach

The library implements financial models with a focus on numerical robustness:

1. **Multiple algorithms**: Many products have multiple implementation methods (analytical, tree-based, Monte Carlo)
2. **Careful edge cases**: Extra care is taken with limiting cases and numerical stability
3. **Validation**: Results are designed to be comparable with industry standards

This design approach allows for both educational clarity and practical use in real-world scenarios.

Sources:
- [financepy/products/bonds/bond.py:240-347]()
- [financepy/market/volatility/fx_vol_surface_plus.py:113-348]()
- [financepy/market/volatility/equity_vol_surface.py:99-176]()

## API Design Consistency

FinancePy maintains consistent API patterns across different product types:

1. **Initialization**: Products are initialized with their contractual terms
2. **Valuation**: Products provide methods for valuation using different approaches
3. **Risk metrics**: Products calculate risk measures like delta, gamma, etc.
4. **Market data**: Curves and surfaces follow consistent interfaces

This consistency makes it easier for users to work with different parts of the library without having to learn new patterns.

Sources:
- [financepy/products/bonds/bond.py:91-166]()
- [financepy/products/fx/fx_vanilla_option.py:183-230]()
- [financepy/products/fx/fx_digital_option.py:22-74]()

## Example of Design Pattern Implementation

The Bond class demonstrates these principles in action:

1. It follows a clear initialization pattern with all contractual terms
2. It provides multiple valuation methods (from YTM, discount curve, OAS)
3. It calculates risk metrics like duration and convexity
4. It provides clean and dirty price calculations

This makes the Bond class both educational (showing how bonds work) and practical (usable for real-world calculations).

Sources:
- [financepy/products/bonds/bond.py:95-166]()
- [financepy/products/bonds/bond.py:240-347]()
- [financepy/products/bonds/bond.py:575-624]()

## Solver Implementation Pattern

For numerical problems requiring optimization, FinancePy implements robust solvers:

1. **Root-finding**: Methods like Newton-Secant are used for implied volatility calculations
2. **Optimization**: Methods like Nelder-Mead are used for calibration problems
3. **Fallback mechanisms**: If one solver fails, the code tries alternative approaches

This approach ensures numerical robustness while maintaining performance.

Sources:
- [financepy/market/volatility/equity_vol_surface.py:113-138]()
- [financepy/utils/solver_nm.py:30-96]()
- [financepy/market/volatility/fx_vol_surface_plus.py:779-796]()

The design principles of FinancePy create a library that is both powerful for financial applications and accessible for education and verification, with a consistent architectural approach that makes it easy to extend and maintain.

---

# Page: Financial Products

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

# Page: Bonds

# Bonds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/models/bdt_tree.py](financepy/models/bdt_tree.py)
- [financepy/models/bk_tree.py](financepy/models/bk_tree.py)
- [financepy/models/hw_tree.py](financepy/models/hw_tree.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/bonds/bond_annuity.py](financepy/products/bonds/bond_annuity.py)
- [financepy/products/bonds/bond_callable.py](financepy/products/bonds/bond_callable.py)
- [financepy/products/bonds/bond_convertible.py](financepy/products/bonds/bond_convertible.py)
- [financepy/products/bonds/bond_frn.py](financepy/products/bonds/bond_frn.py)
- [financepy/products/bonds/bond_future.py](financepy/products/bonds/bond_future.py)
- [financepy/products/bonds/bond_mortgage.py](financepy/products/bonds/bond_mortgage.py)
- [financepy/products/bonds/bond_option.py](financepy/products/bonds/bond_option.py)
- [financepy/products/bonds/bond_yield_curve.py](financepy/products/bonds/bond_yield_curve.py)
- [financepy/products/bonds/bond_zero.py](financepy/products/bonds/bond_zero.py)
- [financepy/products/bonds/bond_zero_curve.py](financepy/products/bonds/bond_zero_curve.py)
- [financepy/products/bonds/yield_curve.py](financepy/products/bonds/yield_curve.py)
- [financepy/products/credit/cds_basket.py](financepy/products/credit/cds_basket.py)
- [financepy/products/credit/cds_tranche.py](financepy/products/credit/cds_tranche.py)
- [financepy/products/equity/equity_cliquet_option.py](financepy/products/equity/equity_cliquet_option.py)
- [financepy/products/fx/fx_forward.py](financepy/products/fx/fx_forward.py)
- [financepy/products/rates/callable_swap.py](financepy/products/rates/callable_swap.py)
- [financepy/products/rates/ibor_bermudan_swaption.py](financepy/products/rates/ibor_bermudan_swaption.py)
- [financepy/products/rates/ibor_swaption.py](financepy/products/rates/ibor_swaption.py)
- [version.py](version.py)

</details>



This page provides a comprehensive overview of bond-related functionality in the FinancePy library. It covers the various bond classes, their key features, pricing methods, and analytics capabilities. The focus is on fixed-income instruments represented by the `Bond` class and its specialized derivatives, including zero-coupon bonds, convertible bonds, callable bonds, and floating-rate notes.

For information about equity products, see [Equity Products](#3.2). For interest rate products like swaps, see [Interest Rate Products](#3.4).

## Bond Class Hierarchy

FinancePy implements several bond classes to represent different types of bond instruments, allowing for accurate pricing and risk management. The following diagram illustrates the hierarchy of bond-related classes:

```mermaid
classDiagram
    class Bond {
        +issue_dt
        +maturity_dt
        +cpn
        +freq_type
        +dc_type
        +cal_type
        +dirty_price_from_ytm()
        +clean_price_from_ytm()
        +yield_to_maturity()
        +accrued_interest()
        +dollar_duration()
        +macauley_duration()
        +modified_duration()
        +convexity_from_ytm()
        +dirty_price_from_discount_curve()
        +asset_swap_spread()
        +z_spread()
        +option_adjusted_spread()
    }
    
    class BondZero {
        +issue_dt
        +maturity_dt
        +issue_price
        +dc_type
        +dirty_price_from_ytm()
        +clean_price_from_ytm()
        +yield_to_maturity()
    }
    
    class BondAnnuity {
        +maturity_dt
        +cpn
        +freq_type
        +cal_type
        +clean_price_from_discount_curve()
        +calculate_payments()
    }
    
    class BondFRN {
        +issue_dt
        +maturity_dt
        +quoted_margin
        +freq_type
        +dc_type
        +dirty_price_from_dm()
        +discount_margin()
    }
    
    class BondConvertible {
        +maturity_dt
        +cpn
        +freq_type
        +start_convert_dt
        +conversion_ratio
        +call_dts
        +put_dts
        +value()
    }
    
    class BondEmbeddedOption {
        +issue_dt
        +maturity_dt
        +cpn
        +freq_type
        +dc_type
        +call_dts
        +put_dts
        +value()
    }
    
    class BondOption {
        +bond
        +expiry_dt
        +strike_price
        +option_type
        +value()
    }
    
    class BondFuture {
        +ticker_name
        +first_delivery_dt
        +last_delivery_dt
        +contract_size
        +cpn
        +conversion_factor()
        +principal_invoice_price()
        +cheapest_to_deliver()
    }
    
    Bond <|-- BondZero
    Bond <|-- BondAnnuity
    Bond <|-- BondFRN
    Bond <|-- BondConvertible
    Bond <|-- BondEmbeddedOption
```

Sources: [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py), [financepy/products/bonds/bond_zero.py](financepy/products/bonds/bond_zero.py), [financepy/products/bonds/bond_annuity.py](financepy/products/bonds/bond_annuity.py), [financepy/products/bonds/bond_frn.py](financepy/products/bonds/bond_frn.py), [financepy/products/bonds/bond_convertible.py](financepy/products/bonds/bond_convertible.py), [financepy/products/bonds/bond_callable.py](financepy/products/bonds/bond_callable.py), [financepy/products/bonds/bond_option.py](financepy/products/bonds/bond_option.py)

## Bond Component Relationships

The following diagram illustrates how bond components interact with other components in the FinancePy system, especially for pricing and risk calculations:

```mermaid
graph TD
    subgraph "Bond Components"
        Bond["Bond"]
        BondZero["BondZero"]
        BondOption["BondOption"]
        BondCallable["BondEmbeddedOption"]
        BondConvertible["BondConvertible"]
        BondFRN["BondFRN"]
    end

    subgraph "Market Data"
        DiscountCurve["DiscountCurve"]
        BondZeroCurve["BondZeroCurve"]
        BondYieldCurve["BondYieldCurve"]
    end

    subgraph "Pricing Models"
        HWTree["HWTree"]
        BKTree["BKTree"]
        Black["Black"]
    end

    subgraph "Utilities"
        DayCount["DayCount"]
        Schedule["Schedule"]
        Calendar["Calendar"]
    end

    Bond -->|"uses"| DayCount
    Bond -->|"uses"| Schedule
    Bond -->|"uses"| Calendar
    
    BondZero -->|"inherits from"| Bond
    BondFRN -->|"inherits from"| Bond
    
    BondOption -->|"references"| Bond
    BondOption -->|"values using"| HWTree
    BondOption -->|"values using"| BKTree
    
    BondCallable -->|"references"| Bond
    BondCallable -->|"values using"| HWTree
    BondCallable -->|"values using"| BKTree
    
    BondConvertible -->|"references"| Bond
    
    Bond -->|"priced with"| DiscountCurve
    Bond -->|"creates"| BondZeroCurve
    Bond -->|"creates"| BondYieldCurve
    
    BondZeroCurve -->|"extends"| DiscountCurve
```

Sources: [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py), [financepy/products/bonds/bond_option.py](financepy/products/bonds/bond_option.py), [financepy/products/bonds/bond_callable.py](financepy/products/bonds/bond_callable.py), [financepy/products/bonds/bond_zero_curve.py](financepy/products/bonds/bond_zero_curve.py), [financepy/models/hw_tree.py](financepy/models/hw_tree.py)

## Core Bond Class

The `Bond` class is the foundation of the bond module, representing fixed-coupon bullet bonds with regular coupon payments and principal repayment at maturity.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `issue_dt` | Date | The bond's issue date |
| `maturity_dt` | Date | The bond's maturity date |
| `cpn` | float | Annual coupon rate (e.g., 0.05 for 5%) |
| `freq_type` | FrequencyTypes | Coupon frequency (ANNUAL, SEMI_ANNUAL, etc.) |
| `dc_type` | DayCountTypes | Day count convention for accrued interest |
| `ex_div_days` | int | Number of days before a coupon when the bond goes ex-dividend |
| `cal_type` | CalendarTypes | Calendar for determining business days |
| `bd_type` | BusDayAdjustTypes | Business day adjustment convention |
| `dg_type` | DateGenRuleTypes | Date generation rule for coupon schedule |

Sources: [financepy/products/bonds/bond.py:93-166](financepy/products/bonds/bond.py:93-166)

### Key Functions

The `Bond` class provides numerous methods for bond pricing and risk analytics:

```mermaid
graph LR
    subgraph "Price Calculation"
        dirty_price_from_ytm["dirty_price_from_ytm()"]
        clean_price_from_ytm["clean_price_from_ytm()"]
        dirty_price_from_discount_curve["dirty_price_from_discount_curve()"]
        clean_price_from_discount_curve["clean_price_from_discount_curve()"]
        dirty_price_from_oas["dirty_price_from_oas()"]
        dirty_price_from_survival_curve["dirty_price_from_survival_curve()"]
    end

    subgraph "Yield Calculation"
        yield_to_maturity["yield_to_maturity()"]
        current_yield["current_yield()"]
        z_spread["z_spread()"]
        option_adjusted_spread["option_adjusted_spread()"]
        asset_swap_spread["asset_swap_spread()"]
    end

    subgraph "Risk Metrics"
        dollar_duration["dollar_duration()"]
        macauley_duration["macauley_duration()"]
        modified_duration["modified_duration()"]
        convexity_from_ytm["convexity_from_ytm()"]
        key_rate_durations["key_rate_durations()"]
    end

    subgraph "Other"
        accrued_interest["accrued_interest()"]
        principal["principal()"]
        print_payments["print_payments()"]
    end
```

Sources: [financepy/products/bonds/bond.py:240-984](financepy/products/bonds/bond.py:240-984)

## Bond Pricing

The FinancePy library supports multiple approaches to bond pricing:

### Yield-Based Pricing

Bonds can be priced based on their yield to maturity using:
- `dirty_price_from_ytm()` - Calculates the full price including accrued interest
- `clean_price_from_ytm()` - Calculates the quoted price excluding accrued interest

The yield calculation supports different market conventions through the `YTMCalcType` enum:
- `ZERO` - For zero-coupon bonds
- `UK_DMO` - UK Debt Management Office convention
- `US_STREET` - US Street convention
- `US_TREASURY` - US Treasury convention
- `CFETS` - China Foreign Exchange Trade System convention

Sources: [financepy/products/bonds/bond.py:240-347](financepy/products/bonds/bond.py:240-347)

### Discount Curve Pricing

For more accurate pricing that accounts for the term structure of interest rates:
- `dirty_price_from_discount_curve()` - Prices bonds using a discount curve
- `clean_price_from_discount_curve()` - Clean price from a discount curve

Sources: [financepy/products/bonds/bond.py:609-673](financepy/products/bonds/bond.py:609-673)

### Credit Risk Pricing

For bonds with credit risk, the library provides:
- `dirty_price_from_survival_curve()` - Prices considering default probability
- `dirty_price_from_oas()` - Prices using option-adjusted spread methodology

Sources: [financepy/products/bonds/bond.py:883-913](financepy/products/bonds/bond.py:883-913), [financepy/products/bonds/bond.py:1003-1048](financepy/products/bonds/bond.py:1003-1048)

## Bond Risk Metrics

FinancePy implements several measures of interest rate risk:

### Duration Measures

```python
# Duration calculations
dollar_duration = bond.dollar_duration(settle_dt, ytm, convention)
macauley_duration = bond.macauley_duration(settle_dt, ytm, convention)
modified_duration = bond.modified_duration(settle_dt, ytm, convention)
```

Sources: [financepy/products/bonds/bond.py:366-411](financepy/products/bonds/bond.py:366-411)

### Convexity

```python
# Convexity calculation
convexity = bond.convexity_from_ytm(settle_dt, ytm, convention)
```

Sources: [financepy/products/bonds/bond.py:575-589](financepy/products/bonds/bond.py:575-589)

### Key Rate Durations

The library provides a method to calculate key rate durations, which measure a bond's sensitivity to changes in yield at specific points on the yield curve:

```python
# Key rate durations
key_rate_tenors, key_rate_durations = bond.key_rate_durations(
    settle_dt, ytm, key_rate_tenors=[0.5, 1, 2, 3, 5, 7, 10, 20, 30])
```

Sources: [financepy/products/bonds/bond.py:415-571](financepy/products/bonds/bond.py:415-571)

## Specialized Bond Types

### Zero-Coupon Bonds

The `BondZero` class represents bonds that don't pay periodic coupons but are issued at a discount:

```python
bond_zero = BondZero(
    issue_dt=Date(15, 3, 2019),
    maturity_dt=Date(15, 3, 2025),
    issue_price=80.0  # Issue price as percentage of face value
)
```

Sources: [financepy/products/bonds/bond_zero.py:52-95](financepy/products/bonds/bond_zero.py:52-95)

### Floating Rate Notes (FRNs)

The `BondFRN` class models bonds with coupon rates that reset periodically based on a reference rate plus a spread:

```python
frn = BondFRN(
    issue_dt=Date(15, 3, 2018),
    maturity_dt=Date(15, 3, 2023),
    quoted_margin=0.0050,  # 50 basis points
    freq_type=FrequencyTypes.QUARTERLY,
    dc_type=DayCountTypes.ACT_360
)
```

Sources: [financepy/products/bonds/bond_frn.py:44-78](financepy/products/bonds/bond_frn.py:44-78)

### Convertible Bonds

The `BondConvertible` class represents bonds that can be converted into a specified number of equity shares:

```python
convertible_bond = BondConvertible(
    maturity_dt=Date(15, 3, 2025),
    coupon=0.05,  # 5% annual coupon
    freq_type=FrequencyTypes.SEMI_ANNUAL,
    start_convert_dt=Date(15, 3, 2022),  # Conversion allowed from this date
    conversion_ratio=20.0,  # Number of shares per bond
    call_dts=[Date(15, 3, 2023)],  # Call dates
    call_prices=[102.0],  # Call prices as % of par
    put_dts=[],  # Put dates
    put_prices=[],  # Put prices
    dc_type=DayCountTypes.ACT_ACT_ISDA
)
```

Sources: [financepy/products/bonds/bond_convertible.py:272-347](financepy/products/bonds/bond_convertible.py:272-347)

### Callable and Puttable Bonds

The `BondEmbeddedOption` class handles bonds with embedded call or put options:

```python
callable_bond = BondEmbeddedOption(
    issue_dt=Date(15, 3, 2019),
    maturity_dt=Date(15, 3, 2029),
    coupon=0.06,  # 6% annual coupon
    freq_type=FrequencyTypes.SEMI_ANNUAL,
    dc_type=DayCountTypes.ACT_ACT_ISDA,
    call_dts=[Date(15, 3, 2024), Date(15, 3, 2025)],  # Call dates
    call_prices=[101.0, 100.5],  # Call prices as % of par
    put_dts=[],  # Put dates
    put_prices=[]  # Put prices
)
```

Sources: [financepy/products/bonds/bond_callable.py:48-123](financepy/products/bonds/bond_callable.py:48-123)

## Bond Options

The `BondOption` class represents options on bonds, allowing for the valuation of European and American-style call and put options on fixed-coupon bonds:

```python
bond_option = BondOption(
    bond=bond,  # Underlying bond
    expiry_dt=Date(15, 3, 2022),
    strike_price=102.0,  # Strike price
    option_type=OptionTypes.EUROPEAN_CALL  # Option type
)
```

The option can be valued using tree-based models:

```python
option_value = bond_option.value(
    value_dt=Date(15, 3, 2020),
    discount_curve=discount_curve,
    model=HWTree(sigma=0.01, a=0.1, num_time_steps=100)
)
```

Sources: [financepy/products/bonds/bond_option.py:31-147](financepy/products/bonds/bond_option.py:31-147)

## Bond Curve Construction

### Bond Zero Curve

The `BondZeroCurve` class builds a zero-rate curve from a set of bond prices through bootstrapping:

```python
bond_zero_curve = BondZeroCurve(
    value_dt=settle_dt,
    bonds=[bond1, bond2, bond3, bond4],
    clean_prices=[99.0, 98.5, 100.2, 97.8],
    interp_type=InterpTypes.FLAT_FWD_RATES
)
```

Sources: [financepy/products/bonds/bond_zero_curve.py:41-106](financepy/products/bonds/bond_zero_curve.py:41-106)

### Bond Yield Curve

The `BondYieldCurve` class fits a yield curve to bond yields for visualization and interpolation:

```python
bond_yield_curve = BondYieldCurve(
    settle_dt=settle_dt,
    bonds=[bond1, bond2, bond3, bond4],
    ylds=[0.02, 0.025, 0.028, 0.03],  # Yields to maturity
    curve_fit=CurveFitNelsonSiegel()  # Curve fitting model
)
```

Sources: [financepy/products/bonds/bond_yield_curve.py:28-113](financepy/products/bonds/bond_yield_curve.py:28-113)

## Bond Pricing Workflow

The following diagram illustrates the typical workflow for bond pricing and risk analysis in FinancePy:

```mermaid
flowchart TD
    A["Create Bond Object"] --> B["Calculate Coupon Dates"]
    B --> C["Price Bond"]
    
    subgraph "Pricing Methods"
        C1["Yield-Based Pricing\ndirty_price_from_ytm()"]
        C2["Curve-Based Pricing\ndirty_price_from_discount_curve()"]
        C3["Credit-Adjusted Pricing\ndirty_price_from_survival_curve()"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    
    C1 --> D["Risk Metrics"]
    C2 --> D
    C3 --> D
    
    subgraph "Risk Measures"
        D1["Duration\ndollar_duration()\nmodified_duration()\nmacauley_duration()"]
        D2["Convexity\nconvexity_from_ytm()"]
        D3["Spread Measures\nz_spread()\nasset_swap_spread()\noption_adjusted_spread()"]
    end
    
    D --> D1
    D --> D2
    D --> D3
```

Sources: [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)

## Interaction with Credit Models

Bond pricing can incorporate credit risk through survival curves and recovery rates:

```mermaid
graph TD
    subgraph "Bond Credit Pricing"
        Bond["Bond"]
        SurvivalCurve["SurvivalCurve"]
        RecoveryRate["Recovery Rate"]
        DiscountCurve["DiscountCurve"]
        
        Bond -->|"uses"| SurvivalCurve
        Bond -->|"adjusts price with"| RecoveryRate
        Bond -->|"discounts with"| DiscountCurve
        
        Bond -->|"dirty_price_from_survival_curve()"| CreditAdjustedPrice["Credit-Adjusted Price"]
        Bond -->|"clean_price_from_survival_curve()"| CreditAdjustedCleanPrice["Credit-Adjusted Clean Price"]
    end
```

Sources: [financepy/products/bonds/bond.py:1003-1046](financepy/products/bonds/bond.py:1003-1046)

## Model Integration for Bond Options and Callable Bonds

The following diagram shows how tree-based interest rate models are used to value bond options and callable bonds:

```mermaid
graph TD
    subgraph "Tree-Based Models"
        HWTree["HWTree \n(Hull-White)"]
        BKTree["BKTree \n(Black-Karasinski)"]
        BDTTree["BDTTree \n(Black-Derman-Toy)"]
    end
    
    subgraph "Bond Options"
        BondOption["BondOption"]
        Bond["Bond"]
        BondOption -->|"references"| Bond
        BondOption -->|"value()"| HWTree
        BondOption -->|"value()"| BKTree
    end
    
    subgraph "Callable Bonds"
        BondEmbeddedOption["BondEmbeddedOption"]
        BondEmbeddedOption -->|"contains"| Bond
        BondEmbeddedOption -->|"value()"| HWTree
        BondEmbeddedOption -->|"value()"| BKTree
    end
```

Sources: [financepy/products/bonds/bond_option.py:31-147](financepy/products/bonds/bond_option.py:31-147), [financepy/products/bonds/bond_callable.py:48-279](financepy/products/bonds/bond_callable.py:48-279), [financepy/models/hw_tree.py](financepy/models/hw_tree.py), [financepy/models/bk_tree.py](financepy/models/bk_tree.py)

## Summary

The FinancePy bond module provides a comprehensive set of tools for modeling, pricing, and analyzing fixed-income securities. The core `Bond` class can represent standard fixed-coupon bonds, while specialized classes handle zero-coupon bonds, floating-rate notes, convertible bonds, and bonds with embedded options. The library supports different pricing methodologies, including yield-based, curve-based, and credit-adjusted approaches, and provides various risk metrics like duration, convexity, and key rate durations. Additional classes support bond derivatives such as options and futures, as well as yield curve construction and visualization.

---

# Page: Equity Products

# Equity Products

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/products/equity/equity_binomial_tree.py](financepy/products/equity/equity_binomial_tree.py)
- [financepy/products/equity/equity_digital_option.py](financepy/products/equity/equity_digital_option.py)
- [financepy/products/equity/equity_one_touch_option.py](financepy/products/equity/equity_one_touch_option.py)
- [financepy/products/equity/equity_swap.py](financepy/products/equity/equity_swap.py)
- [financepy/products/equity/equity_swap_leg.py](financepy/products/equity/equity_swap_leg.py)
- [financepy/products/equity/equity_vanilla_option.py](financepy/products/equity/equity_vanilla_option.py)
- [financepy/products/fx/fx_one_touch_option.py](financepy/products/fx/fx_one_touch_option.py)
- [financepy/products/fx/fx_variance_swap.py](financepy/products/fx/fx_variance_swap.py)
- [financepy/products/inflation/FinInflationIndexCurve.py](financepy/products/inflation/FinInflationIndexCurve.py)
- [financepy/products/rates/ibor_deposit.py](financepy/products/rates/ibor_deposit.py)
- [financepy/products/rates/ibor_fra.py](financepy/products/rates/ibor_fra.py)
- [financepy/products/rates/ibor_swap.py](financepy/products/rates/ibor_swap.py)
- [financepy/products/rates/ois_curve.py](financepy/products/rates/ois_curve.py)
- [financepy/products/rates/swap_fixed_leg.py](financepy/products/rates/swap_fixed_leg.py)
- [financepy/products/rates/swap_float_leg.py](financepy/products/rates/swap_float_leg.py)
- [financepy/utils/global_types.py](financepy/utils/global_types.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)

</details>



This page documents the equity products available in FinancePy and explains how they are implemented, valued, and used. These components handle equity derivatives such as options, swaps, and other contracts whose values are derived from underlying equity securities. For information about fixed income products, see [Bonds](#3.1), and for foreign exchange products, see [FX Products](#3.3).

## Overview

The equity products module provides a suite of classes that model various equity derivatives. These classes implement the valuation equation `PRICE = PRODUCT + MODEL + MARKET` by defining the product terms (contract specifications), connecting to appropriate models, and incorporating market data to produce valuations and risk metrics.

```mermaid
graph TD
    subgraph "Equity Products"
        EquityVanillaOption["EquityVanillaOption"]
        EquityAmericanOption["EquityAmericanOption"]
        EquityDigitalOption["EquityDigitalOption"]
        EquityAsianOption["EquityAsianOption"]
        EquityOneTouchOption["EquityOneTouchOption"]
        EquitySwap["EquitySwap"]
    end
    
    subgraph "Models"
        BlackScholes["BlackScholes"]
        Trees["Binomial Trees"]
        FD["Finite Difference"]
        MC["Monte Carlo"]
        LSMC["Least Squares MC"]
    end
    
    subgraph "Market Data"
        DiscountCurve["DiscountCurve"]
        DividendCurve["DividendCurve"]
        Volatility["Volatility"]
    end
    
    EquityVanillaOption -->|uses| BlackScholes
    EquityAmericanOption -->|uses| Trees
    EquityAmericanOption -->|uses| LSMC
    EquityAmericanOption -->|uses| FD
    EquityDigitalOption -->|uses| BlackScholes
    EquityAsianOption -->|uses| MC
    EquityOneTouchOption -->|uses| BlackScholes
    EquitySwap -->|uses| DiscountCurve
    
    EquityVanillaOption -->|needs| DiscountCurve
    EquityVanillaOption -->|needs| DividendCurve
    EquityVanillaOption -->|needs| Volatility
```

Sources: [financepy/products/equity/equity_vanilla_option.py:72-207](). [financepy/products/equity/equity_american_option.py:25-51](). [financepy/products/equity/equity_digital_option.py:32-50](). [financepy/products/equity/equity_one_touch_option.py:127-153](). [financepy/products/equity/equity_swap.py:20-34]().

## Equity Option Types

FinancePy supports a wide range of equity option types, each with specific payoff structures, exercise rules, and valuation methods.

### Core Option Types

The library organizes option types using enumeration values defined in `OptionTypes`:

```mermaid
classDiagram
    class OptionTypes {
        EUROPEAN_CALL
        EUROPEAN_PUT
        AMERICAN_CALL
        AMERICAN_PUT
        DIGITAL_CALL
        DIGITAL_PUT
        ASIAN_CALL
        ASIAN_PUT
        COMPOUND_CALL
        COMPOUND_PUT
    }
    
    class TouchOptionTypes {
        DOWN_AND_IN_CASH_AT_HIT
        UP_AND_IN_CASH_AT_HIT
        DOWN_AND_IN_CASH_AT_EXPIRY
        UP_AND_IN_CASH_AT_EXPIRY
        DOWN_AND_OUT_CASH_OR_NOTHING
        UP_AND_OUT_CASH_OR_NOTHING
        DOWN_AND_IN_ASSET_AT_HIT
        UP_AND_IN_ASSET_AT_HIT
        DOWN_AND_IN_ASSET_AT_EXPIRY
        UP_AND_IN_ASSET_AT_EXPIRY
        DOWN_AND_OUT_ASSET_OR_NOTHING
        UP_AND_OUT_ASSET_OR_NOTHING
    }
    
    class FinDigitalOptionTypes {
        CASH_OR_NOTHING
        ASSET_OR_NOTHING
    }
    
    class EquityBarrierTypes {
        DOWN_AND_OUT_CALL
        DOWN_AND_IN_CALL
        UP_AND_OUT_CALL
        UP_AND_IN_CALL
        UP_AND_OUT_PUT
        UP_AND_IN_PUT
        DOWN_AND_OUT_PUT
        DOWN_AND_IN_PUT
    }
```

Sources: [financepy/utils/global_types.py:19-33](). [financepy/utils/global_types.py:84-96](). [financepy/products/equity/equity_digital_option.py:24-26]().

## Equity Vanilla Options

Vanilla options are the most basic form of options. They give the holder the right, but not the obligation, to buy (call) or sell (put) an underlying asset at a fixed price on or before a specified date.

### Implementation

The `EquityVanillaOption` class implements European-style vanilla options with the following key features:

```mermaid
classDiagram
    class EquityVanillaOption {
        expiry_dt: Date
        strike_price: float
        option_type: OptionTypes
        num_options: float
        value()
        delta()
        gamma()
        vega()
        theta()
        rho()
        implied_volatility()
        value_mc()
    }
```

Key components:
- Contract specifications (strike, expiry, etc.)
- Valuation methods using analytical, tree-based, and Monte Carlo approaches
- Greeks calculation (delta, gamma, vega, theta, rho)
- Implied volatility calculation

Sources: [financepy/products/equity/equity_vanilla_option.py:72-207](). [financepy/products/equity/equity_vanilla_option.py:227-252](). [financepy/products/equity/equity_vanilla_option.py:272-316](). [financepy/products/equity/equity_vanilla_option.py:319-360](). [financepy/products/equity/equity_vanilla_option.py:363-402](). [financepy/products/equity/equity_vanilla_option.py:405-444](). [financepy/products/equity/equity_vanilla_option.py:447-486](). [financepy/products/equity/equity_vanilla_option.py:489-519]().

### Valuation Process

The valuation process of a vanilla option follows these steps:

1. Define the option contract parameters (expiry, strike, option type)
2. Select a pricing model (typically Black-Scholes)
3. Set market data (spot price, discount curve, dividend curve)
4. Calculate the option value

```python
# Example valuation flow
vanilla_option = EquityVanillaOption(expiry_dt, strike_price, EU_CALL)
model = BlackScholes(volatility)
option_value = vanilla_option.value(value_dt, stock_price, discount_curve, dividend_curve, model)
```

Sources: [financepy/products/equity/equity_vanilla_option.py:151-224](). [financepy/models/black_scholes.py:67-103]().

## American Options

American options can be exercised at any time before expiry, making their valuation more complex than European options.

### Implementation

The `EquityAmericanOption` class extends `EquityOption` and handles the early exercise feature:

```mermaid
classDiagram
    EquityOption <|-- EquityAmericanOption
    class EquityAmericanOption {
        expiry_dt: Date
        strike_price: float
        option_type: OptionTypes
        num_options: float
        value()
    }
```

American options are typically valued using:
- Binomial/trinomial trees
- Finite difference methods
- Least Squares Monte Carlo (LSMC)

Sources: [financepy/products/equity/equity_american_option.py:25-126](). [financepy/models/black_scholes.py:176-212]().

## Digital Options

Digital (binary) options provide a fixed payoff if a specific condition is met at expiry. They come in two main varieties: cash-or-nothing and asset-or-nothing.

### Implementation

```mermaid
classDiagram
    EquityOption <|-- EquityDigitalOption
    class EquityDigitalOption {
        expiry_dt: Date
        barrier: float
        call_put_type: OptionTypes
        digital_type: FinDigitalOptionTypes
        value()
        value_mc()
    }
    
    class FinDigitalOptionTypes {
        CASH_OR_NOTHING
        ASSET_OR_NOTHING
    }
```

Digital options can be valued using:
- Analytical Black-Scholes formulas
- Monte Carlo simulation

Sources: [financepy/products/equity/equity_digital_option.py:32-138](). [financepy/products/equity/equity_digital_option.py:139-190]().

## Touch Options (Barrier Options)

Touch options (also known as barrier options) are path-dependent options where the payoff depends on whether the underlying asset price reaches a specified barrier level during the option's life.

### Implementation

```mermaid
classDiagram
    EquityOption <|-- EquityOneTouchOption
    class EquityOneTouchOption {
        expiry_dt: Date
        option_type: TouchOptionTypes
        barrier_price: float
        payment_size: float
        value()
        value_mc()
    }
```

FinancePy supports various barrier types (down-and-in, up-and-out, etc.) and payment mechanisms (at hit time or at expiry).

Sources: [financepy/products/equity/equity_one_touch_option.py:127-207](). [financepy/products/equity/equity_one_touch_option.py:154-437]().

## Asian Options

Asian options are path-dependent options where the payoff depends on the average price of the underlying asset over a specified period.

### Implementation

Asian options can be valued using:
- Geometric approximation
- Monte Carlo simulation
- Other analytical approximations

Sources: [financepy/products/equity/equity_asian_option.py:17-38]().

## Equity Swaps

Equity swaps are contracts where one party exchanges the returns from an equity index or stock for either a fixed or floating rate of interest.

### Structure and Components

An equity swap consists of:
1. An equity leg that pays the return on an equity index or stock
2. A floating rate leg (typically linked to an interest rate like LIBOR)

```mermaid
graph TD
    subgraph "Equity Swap"
        EquitySwap["EquitySwap"] --> EquityLeg["EquitySwapLeg"]
        EquitySwap --> RateLeg["SwapFloatLeg"]
    end
    
    subgraph "Market Data"
        DiscountCurve1["DiscountCurve"]
        IndexCurve["IndexCurve"]
        DividendCurve["DividendCurve"]
        EquityPrice["Current Price"]
    end
    
    EquitySwap -->|values using| DiscountCurve1
    EquitySwap -->|values using| IndexCurve
    EquitySwap -->|values using| DividendCurve
    EquitySwap -->|values using| EquityPrice
```

### Implementation

```mermaid
classDiagram
    class EquitySwap {
        effective_dt: Date
        term_dt_or_tenor: (Date, str)
        eq_leg_type: SwapTypes
        eq_freq_type: FrequencyTypes
        eq_dc_type: DayCountTypes
        strike: float
        quantity: float
        eq_payment_lag: int
        eq_return_type: ReturnTypes
        rate_freq_type: FrequencyTypes
        rate_dc_type: DayCountTypes
        rate_spread: float
        rate_payment_lag: int
        value()
    }
    
    class EquitySwapLeg {
        effective_dt: Date
        term_dt_or_tenor: (Date, str)
        leg_type: SwapTypes
        freq_type: FrequencyTypes
        dc_type: DayCountTypes
        strike: float
        quantity: float
        payment_lag: int
        return_type: ReturnTypes
        value()
    }
    
    class SwapFloatLeg {
        effective_dt: Date
        end_dt: (Date, str)
        leg_type: SwapTypes
        spread: float
        freq_type: FrequencyTypes
        dc_type: DayCountTypes
        notional: float
        principal: float
        payment_lag: int
        value()
    }
    
    EquitySwap --> EquitySwapLeg
    EquitySwap --> SwapFloatLeg
```

### Valuation Process

Equity swaps are valued by separately calculating the present value of the equity leg and the floating rate leg, then combining them:

1. The equity leg pays the return on the equity index/stock
2. The floating rate leg pays the interest rate plus any spread
3. The value of the swap is the sum of the two leg values

Sources: [financepy/products/equity/equity_swap.py:20-184](). [financepy/products/equity/equity_swap_leg.py:24-394](). [financepy/products/rates/swap_float_leg.py:26-387]().

## Pricing Models

FinancePy implements several models for pricing equity derivatives:

### Black-Scholes Model

```mermaid
classDiagram
    Model <|-- BlackScholes
    class BlackScholes {
        volatility: (float, np.ndarray)
        bs_type: BlackScholesTypes
        num_steps_per_year: int
        num_paths: int
        seed: int
        value()
    }
    
    class BlackScholesTypes {
        DEFAULT
        ANALYTICAL
        CRR_TREE
        BARONE_ADESI
        LSMC
        Bjerksund_Stensland
        FINITE_DIFFERENCE
        PSOR
    }
```

The Black-Scholes model in FinancePy supports multiple implementation methods:
- Analytical (closed-form solutions)
- Binomial trees (CRR)
- Least Squares Monte Carlo
- Finite difference methods
- Specialized approximations for American options

Sources: [financepy/models/black_scholes.py:39-279](). [financepy/models/black_scholes.py:25-33]().

### Monte Carlo Methods

FinancePy offers Monte Carlo simulation for options that don't have closed-form solutions:

```mermaid
graph TD
    EquityMC["Monte Carlo Engines"] --> PathSim["Path Simulation"]
    PathSim --> VanillaMC["Vanilla Option MC"]
    PathSim --> AsianMC["Asian Option MC"]
    PathSim --> LSMC["Least Squares MC"]
    
    VanillaMC --> EuroPayoff["European Payoff"]
    AsianMC --> AveragePrice["Average Price Payoff"]
    LSMC --> AmericanEarly["Early Exercise Optimization"]
```

Monte Carlo pricing is especially valuable for:
- Path-dependent options (Asian, barrier)
- American options (using LSMC)
- Complex payoff structures

Sources: [financepy/models/equity_lsmc.py:19-144](). [financepy/products/equity/equity_vanilla_option.py:720-757]().

## Usage Examples

### Pricing a European Option

```python
# Create the option
expiry_dt = Date(1, 1, 2022)
strike_price = 100.0
option = EquityVanillaOption(expiry_dt, strike_price, OptionTypes.EUROPEAN_CALL)

# Market data
value_dt = Date(1, 1, 2021)
spot_price = 100.0
volatility = 0.20

# Models and curves
discount_curve = DiscountCurveFlat(value_dt, 0.05)
dividend_curve = DiscountCurveFlat(value_dt, 0.02)
model = BlackScholes(volatility)

# Value the option
price = option.value(value_dt, spot_price, discount_curve, dividend_curve, model)
```

### Pricing an Equity Swap

```python
# Create the swap
effective_dt = Date(1, 1, 2021)
maturity_dt = Date(1, 1, 2025)
eq_leg_type = SwapTypes.PAY
eq_freq_type = FrequencyTypes.SEMI_ANNUAL
eq_dc_type = DayCountTypes.ACT_360
strike = 100.0  # Initial equity price
quantity = 1000.0  # Number of shares

swap = EquitySwap(effective_dt, maturity_dt, eq_leg_type, eq_freq_type, 
                  eq_dc_type, strike, quantity)

# Market data
value_dt = Date(1, 1, 2021)
current_price = 100.0

# Models and curves
discount_curve = DiscountCurveFlat(value_dt, 0.05)
index_curve = DiscountCurveFlat(value_dt, 0.03)
dividend_curve = DiscountCurveFlat(value_dt, 0.02)

# Value the swap
value = swap.value(value_dt, discount_curve, index_curve, 
                  dividend_curve, current_price)
```

## Integration with Market Data

Equity products in FinancePy require several types of market data for valuation:

### Required Market Data

| Market Data Type | Purpose | Related Classes |
|------------------|---------|-----------------|
| Discount Curve | Discounting future cash flows | DiscountCurve |
| Dividend Curve | Modeling future dividend yields | DiscountCurve |
| Volatility | Option pricing input | Model parameter |
| Current Price | Initial value of underlying | Direct input |

### Interaction with Models

Equity products interact with pricing models through a consistent interface, which allows flexibility in model selection while maintaining a uniform API for product valuation.

Sources: [financepy/products/equity/equity_vanilla_option.py:151-224](). [financepy/products/equity/equity_swap.py:121-146]().

## Summary

The equity products module in FinancePy provides a comprehensive framework for defining, valuing, and analyzing equity derivatives. The library follows an object-oriented approach where:

1. Product classes define the terms and structure of financial contracts
2. Model classes implement various pricing methodologies
3. Market data classes provide the necessary inputs for valuation

This separation of concerns allows for flexibility in combining different products with different models while maintaining a consistent API for users.

---

# Page: FX Products

# FX Products

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/models/cir_montecarlo.py](financepy/models/cir_montecarlo.py)
- [financepy/models/sabr.py](financepy/models/sabr.py)
- [financepy/products/bonds/bond_annuity.py](financepy/products/bonds/bond_annuity.py)
- [financepy/products/bonds/bond_callable.py](financepy/products/bonds/bond_callable.py)
- [financepy/products/bonds/bond_mortgage.py](financepy/products/bonds/bond_mortgage.py)
- [financepy/products/bonds/bond_option.py](financepy/products/bonds/bond_option.py)
- [financepy/products/bonds/bond_yield_curve.py](financepy/products/bonds/bond_yield_curve.py)
- [financepy/products/bonds/bond_zero.py](financepy/products/bonds/bond_zero.py)
- [financepy/products/bonds/bond_zero_curve.py](financepy/products/bonds/bond_zero_curve.py)
- [financepy/products/bonds/yield_curve.py](financepy/products/bonds/yield_curve.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_forward.py](financepy/products/fx/fx_forward.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)
- [financepy/products/rates/callable_swap.py](financepy/products/rates/callable_swap.py)
- [financepy/products/rates/ibor_bermudan_swaption.py](financepy/products/rates/ibor_bermudan_swaption.py)
- [financepy/products/rates/ibor_swaption.py](financepy/products/rates/ibor_swaption.py)

</details>



This document provides a comprehensive overview of the foreign exchange (FX) product classes in the FinancePy library. It covers vanilla options, digital options, double digital options, and forwards, along with the market data structures and valuation models used in their implementation.

For information about interest rate products, see [Interest Rate Products](#3.4). For credit products, see [Credit Products](#3.5).

## Overview of FX Products

The FinancePy library implements several types of FX derivatives that allow users to model and value foreign exchange contracts. These include:

1. **FX Vanilla Options** - Standard call/put options on currency pairs
2. **FX Digital Options** - Binary options that pay a fixed amount if a condition is met
3. **FX Double Digital Options** - Pay out if the underlying price is between two strike levels
4. **FX Forwards** - Contracts to exchange currencies at a predetermined rate on a future date

All these products follow the convention that currency pairs are represented in the format FORDOM, where FOR is the foreign currency and DOM is the domestic currency. The exchange rate represents the price in domestic currency of one unit of foreign currency.

Sources: [financepy/products/fx/fx_vanilla_option.py:168-183](). [financepy/products/fx/fx_digital_option.py:24-34](). [financepy/products/fx/fx_double_digital_option.py:21-22](). [financepy/products/fx/fx_forward.py:20-22]().

## FX Product Architecture

The FX products in FinancePy are structured according to the library's core principle: VALUATION = PRODUCT + MODEL + MARKET. Each product has specific characteristics, but they all interact with pricing models and market data.

### FX Products Class Hierarchy

```mermaid
classDiagram
    class "FXVanillaOption" {
        +expiry_dt: Date
        +strike_fx_rate: float
        +currency_pair: str
        +option_type: OptionTypes
        +notional: float
        +prem_currency: str
        +spot_days: int
        +value()
        +delta()
        +gamma()
        +vega()
        +theta()
        +rho()
        +implied_volatility()
    }
    
    class "FXDigitalOption" {
        +expiry_dt: Date
        +strike_fx_rate: float
        +currency_pair: str
        +option_type: OptionTypes
        +notional: float
        +prem_currency: str
        +spot_days: int
        +value()
    }
    
    class "FXDoubleDigitalOption" {
        +expiry_dt: Date
        +upper_strike: float
        +lower_strike: float
        +currency_pair: str
        +notional: float
        +prem_currency: str
        +spot_days: int
        +value()
    }
    
    class "FXForward" {
        +expiry_dt: Date
        +strike_fx_rate: float
        +currency_pair: str
        +notional: float
        +notional_currency: str
        +spot_days: int
        +value()
        +forward()
    }
```

Sources: [financepy/products/fx/fx_vanilla_option.py:176-245](). [financepy/products/fx/fx_digital_option.py:24-81](). [financepy/products/fx/fx_double_digital_option.py:21-76](). [financepy/products/fx/fx_forward.py:20-67]().

### Market Data and Models Interaction

```mermaid
graph TD
    subgraph "FX Products"
        FXVanillaOption[FXVanillaOption]
        FXDigitalOption[FXDigitalOption]
        FXDoubleDigitalOption[FXDoubleDigitalOption]
        FXForward[FXForward]
    end
    
    subgraph "Market Data"
        DiscountCurve[DiscountCurve]
        FXVolSurface[FXVolSurface]
        FXVolSurfacePlus[FXVolSurfacePlus]
    end
    
    subgraph "Models"
        BlackScholes[BlackScholes]
        SABR[SABR]
        CRRTree[CRR Tree]
    end
    
    FXVanillaOption -->|uses| DiscountCurve
    FXVanillaOption -->|uses| BlackScholes
    FXVanillaOption -->|uses| CRRTree
    FXVanillaOption -->|uses| FXVolSurface
    
    FXDigitalOption -->|uses| DiscountCurve
    FXDigitalOption -->|uses| BlackScholes
    
    FXDoubleDigitalOption -->|uses| DiscountCurve
    FXDoubleDigitalOption -->|uses| BlackScholes
    
    FXForward -->|uses| DiscountCurve
    
    FXVolSurface -->|calibrates to| SABR
    FXVolSurfacePlus -->|calibrates to| SABR
```

Sources: [financepy/products/fx/fx_vanilla_option.py:248-347](). [financepy/products/fx/fx_digital_option.py:84-172](). [financepy/products/fx/fx_double_digital_option.py:79-157](). [financepy/products/fx/fx_forward.py:74-137](). [financepy/market/volatility/fx_vol_surface.py:50-176]().

## FX Vanilla Options

The `FXVanillaOption` class represents standard FX options that give the holder the right to buy (call) or sell (put) a specified amount of foreign currency at a predetermined exchange rate (strike) on or before a specific date (expiry).

### Key Properties

- **Expiry Date**: The date on which the option expires
- **Strike Rate**: The exchange rate at which the option can be exercised
- **Currency Pair**: The foreign and domestic currencies (e.g., "EURUSD")
- **Option Type**: European Call/Put or American Call/Put
- **Notional**: The amount of the contract
- **Premium Currency**: The currency in which the option premium is paid

### Risk Measures and Greeks

The class provides methods to calculate various risk metrics:

- **Delta**: Sensitivity to changes in the spot FX rate
- **Gamma**: Rate of change of delta with respect to spot FX rate
- **Vega**: Sensitivity to volatility changes
- **Theta**: Sensitivity to the passage of time
- **Rho**: Sensitivity to interest rate changes

### Implementation

The `FXVanillaOption.value()` method calculates the option value based on the pricing model provided. For European options, it typically uses the Black-Scholes model. For American options, it uses a binomial tree approach (Cox-Ross-Rubinstein).

```python
# Example of value calculation logic from FXVanillaOption
if option_type == OptionTypes.EUROPEAN_CALL:
    vdf = bs_value(s0, t_exp, k, r_d, r_f, v, OptionTypes.EUROPEAN_CALL.value)
elif option_type == OptionTypes.AMERICAN_CALL:
    vdf = crr_tree_val_avg(s0, r_d, r_f, volatility, num_steps_per_year, 
                          t_exp, OptionTypes.AMERICAN_CALL.value, k)["value"]
```

Sources: [financepy/products/fx/fx_vanilla_option.py:176-364](). [financepy/products/fx/fx_vanilla_option.py:85-107]().

## FX Digital Options

Digital options (also known as binary options) pay a fixed amount if a condition is met at expiry. The `FXDigitalOption` class implements this type of contract.

### Key Properties

- **Expiry Date**: The date on which the option expires
- **Strike Rate**: The trigger exchange rate
- **Currency Pair**: The foreign and domestic currencies 
- **Option Type**: DIGITAL_CALL or DIGITAL_PUT
- **Notional**: The fixed payout amount
- **Premium Currency**: The currency of the payout

### Valuation

The valuation of digital options is based on the Black-Scholes framework but with a modified payoff. For a digital call, the formula is based on the probability that the FX rate will be above the strike at expiry.

```python
# Valuation logic for digital call
ln_s0_k = np.log(s0 / K)
den = volatility * np.sqrt(t_exp)
v2 = volatility * volatility
mu = r_d - r_f
d2 = (ln_s0_k + (mu - v2 / 2.0) * t_del) / den

if self.option_type == OptionTypes.DIGITAL_CALL and self.for_name == self.prem_currency:
    v = s0 * np.exp(-r_f * t_del) * n_vect(d2)
```

Sources: [financepy/products/fx/fx_digital_option.py:24-173]().

## FX Double Digital Options

The `FXDoubleDigitalOption` class implements an option that pays out if the FX rate at expiry is between the upper and lower strike rates.

### Key Properties

- **Expiry Date**: The date on which the option expires
- **Upper Strike**: The upper bound exchange rate
- **Lower Strike**: The lower bound exchange rate
- **Currency Pair**: The foreign and domestic currencies
- **Notional**: The fixed payout amount
- **Premium Currency**: The currency of the payout

### Valuation

The double digital option valuation is equivalent to the difference between two digital options:

```python
# Valuation approach for double digital
if self.prem_currency == self.for_name:
    lower_digital = s0 * np.exp(-r_f * t_del) * n_vect(-lower_d2)
    upper_digital = s0 * np.exp(-r_f * t_del) * n_vect(-upper_d2)
elif self.prem_currency == self.dom_name:
    lower_digital = np.exp(-r_f * t_del) * n_vect(-lower_d2)
    upper_digital = np.exp(-r_f * t_del) * n_vect(-upper_d2)

v = (upper_digital - lower_digital) * self.notional
```

Sources: [financepy/products/fx/fx_double_digital_option.py:21-157]().

## FX Forwards

The `FXForward` class represents a contract to exchange currencies at a predetermined rate on a future date.

### Key Properties

- **Expiry Date**: The date of the exchange
- **Strike Rate**: The agreed exchange rate
- **Currency Pair**: The foreign and domestic currencies
- **Notional**: The amount to be exchanged
- **Notional Currency**: The currency of the notional amount

### Forward Rate Calculation

A key function of the `FXForward` class is to calculate the theoretical forward FX rate based on interest rate parity:

```python
forward_fx_rate = spot_fx_rate * foreign_df / domestic_df
```

Where `domestic_df` and `foreign_df` are the discount factors from the respective interest rate curves.

### Valuation

The value of an FX forward is derived from the difference between the contracted forward rate and the current market-implied forward rate:

```python
# Valuation approach for FX forward
newfwd_fx_rate = self.forward(value_dt, spot_fx_rate, domestic_curve, foreign_curve)
dom_df = domestic_curve.df_t(t)
v = newfwd_fx_rate - self.strike_fx_rate
v = v * self.notional * dom_df
```

Sources: [financepy/products/fx/fx_forward.py:20-163]().

## FX Volatility Surfaces

FX volatility surfaces are essential market data structures for the valuation of FX options. FinancePy provides two implementations:

1. `FXVolSurface` - Standard volatility surface
2. `FXVolSurfacePlus` - Enhanced volatility surface with additional fitting capabilities

### FX Volatility Surface Structure

```mermaid
classDiagram
    class "FXVolSurface" {
        +value_dt: Date
        +spot_fx_rate: float
        +currency_pair: str
        +notional_currency: str
        +domestic_curve: DiscountCurve
        +foreign_curve: DiscountCurve
        +tenors: list
        +atm_vols: list
        +ms_25_delta_vols: list
        +rr_25_delta_vols: list
        +atm_method: FinFXATMMethod
        +delta_method: FinFXDeltaMethod
        +vol_func_type: VolFuncTypes
        +volatility()
        +build_vol_surface()
    }
    
    class "FXVolSurfacePlus" {
        +value_dt: Date
        +spot_fx_rate: float
        +currency_pair: str
        +notional_currency: str
        +domestic_curve: DiscountCurve
        +foreign_curve: DiscountCurve
        +tenors: list
        +atm_vols: list
        +ms_25_delta_vols: list
        +rr_25_delta_vols: list
        +ms_10_delta_vols: list
        +rr_10_delta_vols: list
        +alpha: float
        +atm_method: FinFXATMMethod
        +delta_method: FinFXDeltaMethod
        +vol_func_type: VolFuncTypes
        +fin_solver_type: FinSolverTypes
    }
    
    FXVolSurface <|-- FXVolSurfacePlus
```

### Volatility Surface Construction

Both classes construct volatility surfaces from market data consisting of:

1. **ATM (At-The-Money) volatilities**: For options with strike at or near the current spot rate
2. **25-delta Risk Reversals**: Difference in implied volatility between 25-delta call and 25-delta put
3. **25-delta Market Strangles**: Average premium of 25-delta call and 25-delta put

Additionally, `FXVolSurfacePlus` also supports:
- **10-delta Risk Reversals**
- **10-delta Market Strangles**
- Adjustable weighting (alpha) between 25-delta and 10-delta points

The volatility surface is constructed by fitting a parametric model to these market quotes using optimization techniques.

### Volatility Interpolation

Once constructed, the volatility surface can be used to interpolate implied volatility for any strike and expiry using methods like:

```python
volatility = fx_vol_surface.volatility(strike, expiry_dt)
```

Sources: [financepy/market/volatility/fx_vol_surface.py:527-697](). [financepy/market/volatility/fx_vol_surface_plus.py:1201-1251]().

## Pricing Models

FX products in FinancePy primarily use the following models:

### Black-Scholes Model

The Black-Scholes model is the foundation for most FX option pricing in the library. It assumes that the exchange rate follows a geometric Brownian motion with constant volatility.

Key implementation classes:
- `BlackScholes` - Core implementation
- `bs_value` - Direct function for Black-Scholes valuation
- `bs_delta` - Function for calculating Black-Scholes delta

### SABR Model

The SABR (Stochastic Alpha, Beta, Rho) model provides a more sophisticated approach to modeling implied volatility smiles and is used in the calibration of volatility surfaces.

Key implementation elements:
- `SABR` class
- `vol_function_sabr` function

### Binomial Tree Model

For American-style options, which can be exercised before expiry, FinancePy uses the Cox-Ross-Rubinstein binomial tree model:

- `crr_tree_val_avg` function - Implements the binomial tree valuation

Sources: [financepy/models/black_scholes.py](). [financepy/models/sabr.py:28-40](). [financepy/models/equity_crr_tree.py]().

## Usage Examples

Here are simplified examples of how to use the FX product classes:

### FX Vanilla Option Valuation

```python
# Create an FX vanilla option
fx_option = FXVanillaOption(
    expiry_dt=Date(2022, 6, 30),
    strike_fx_rate=1.20,
    currency_pair="EURUSD",
    option_type=OptionTypes.EUROPEAN_CALL,
    notional=1000000,
    prem_currency="USD"
)

# Value the option
value_dt = Date(2021, 6, 30)
spot_fx_rate = 1.18
domestic_curve = DiscountCurve(value_dt, ...)  # USD curve
foreign_curve = DiscountCurve(value_dt, ...)   # EUR curve
model = BlackScholes(volatility=0.12)

result = fx_option.value(value_dt, spot_fx_rate, domestic_curve, foreign_curve, model)
```

### FX Forward Valuation

```python
# Create an FX forward
fx_forward = FXForward(
    expiry_dt=Date(2022, 6, 30),
    strike_fx_rate=1.20,
    currency_pair="EURUSD",
    notional=1000000,
    notional_currency="EUR"
)

# Value the forward
value_dt = Date(2021, 6, 30)
spot_fx_rate = 1.18
domestic_curve = DiscountCurve(value_dt, ...)  # USD curve
foreign_curve = DiscountCurve(value_dt, ...)   # EUR curve

result = fx_forward.value(value_dt, spot_fx_rate, domestic_curve, foreign_curve)
```

### Creating an FX Volatility Surface

```python
# Create an FX volatility surface
vol_surface = FXVolSurface(
    value_dt=Date(2021, 6, 30),
    spot_fx_rate=1.18,
    currency_pair="EURUSD",
    notional_currency="USD",
    domestic_curve=usd_curve,
    foreign_curve=eur_curve,
    tenors=["1M", "3M", "6M", "1Y"],
    atm_vols=[10.0, 10.5, 11.0, 11.5],
    ms_25_delta_vols=[0.5, 0.6, 0.7, 0.8],
    rr_25_delta_vols=[-0.5, -0.6, -0.7, -0.8],
    atm_method=FinFXATMMethod.FWD_DELTA_NEUTRAL,
    delta_method=FinFXDeltaMethod.SPOT_DELTA,
    vol_func_type=VolFuncTypes.CLARK
)

# Get implied volatility for a strike and expiry
implied_vol = vol_surface.volatility(1.20, Date(2021, 9, 30))
```

Sources: [financepy/products/fx/fx_vanilla_option.py:248-347](). [financepy/products/fx/fx_forward.py:74-137](). [financepy/market/volatility/fx_vol_surface.py:625-696]().

---

# Page: Interest Rate Products

# Interest Rate Products

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/__init__.template](financepy/__init__.template)
- [financepy/models/bdt_tree.py](financepy/models/bdt_tree.py)
- [financepy/models/bk_tree.py](financepy/models/bk_tree.py)
- [financepy/models/hw_tree.py](financepy/models/hw_tree.py)
- [financepy/products/bonds/bond_convertible.py](financepy/products/bonds/bond_convertible.py)
- [financepy/products/bonds/bond_frn.py](financepy/products/bonds/bond_frn.py)
- [financepy/products/bonds/bond_future.py](financepy/products/bonds/bond_future.py)
- [financepy/products/credit/cds_basket.py](financepy/products/credit/cds_basket.py)
- [financepy/products/credit/cds_tranche.py](financepy/products/credit/cds_tranche.py)
- [financepy/products/equity/equity_cliquet_option.py](financepy/products/equity/equity_cliquet_option.py)
- [financepy/products/equity/equity_swap.py](financepy/products/equity/equity_swap.py)
- [financepy/products/equity/equity_swap_leg.py](financepy/products/equity/equity_swap_leg.py)
- [financepy/products/rates/ibor_basis_swap.py](financepy/products/rates/ibor_basis_swap.py)
- [financepy/products/rates/ibor_deposit.py](financepy/products/rates/ibor_deposit.py)
- [financepy/products/rates/ibor_fra.py](financepy/products/rates/ibor_fra.py)
- [financepy/products/rates/ibor_swap.py](financepy/products/rates/ibor_swap.py)
- [financepy/products/rates/ois.py](financepy/products/rates/ois.py)
- [financepy/products/rates/swap_fixed_leg.py](financepy/products/rates/swap_fixed_leg.py)
- [financepy/products/rates/swap_float_leg.py](financepy/products/rates/swap_float_leg.py)
- [financepy/utils/global_types.py](financepy/utils/global_types.py)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of the interest rate products implemented in the FinancePy library. It covers the key classes, their relationships, valuation methodologies, and implementation details for various interest rate derivatives like deposits, forward rate agreements, interest rate swaps, and related products.

For information on bond products, see [Bonds](#3.1). For equity products, see [Equity Products](#3.2).

## Core Architecture

Interest rate products in FinancePy follow a modular design pattern where simple building blocks are combined to create more complex instruments. The architecture is structured around several key components:

```mermaid
graph TD
    subgraph "Interest Rate Products"
        IborDeposit["IborDeposit"]
        IborFRA["IborFRA"]
        IborSwap["IborSwap"]
        IborBasisSwap["IborBasisSwap"]
        OIS["OIS"]
    end
    
    subgraph "Building Blocks"
        SwapFixedLeg["SwapFixedLeg"]
        SwapFloatLeg["SwapFloatLeg"]
    end
    
    subgraph "Market Data"
        DiscountCurve["DiscountCurve"] 
        IndexCurve["IndexCurve"]
    end
    
    IborSwap --> SwapFixedLeg
    IborSwap --> SwapFloatLeg
    IborBasisSwap --> SwapFloatLeg
    OIS --> SwapFixedLeg
    OIS --> SwapFloatLeg
    
    IborDeposit --> DiscountCurve
    IborFRA --> DiscountCurve
    IborFRA --> IndexCurve
    IborSwap --> DiscountCurve
    IborSwap --> IndexCurve
    IborBasisSwap --> DiscountCurve
    IborBasisSwap --> IndexCurve
    OIS --> DiscountCurve
```

Sources: [financepy/products/rates/ibor_deposit.py](financepy/products/rates/ibor_deposit.py), [financepy/products/rates/ibor_fra.py](financepy/products/rates/ibor_fra.py), [financepy/products/rates/ibor_swap.py](financepy/products/rates/ibor_swap.py), [financepy/products/rates/ibor_basis_swap.py](financepy/products/rates/ibor_basis_swap.py), [financepy/products/rates/ois.py](financepy/products/rates/ois.py), [financepy/products/rates/swap_fixed_leg.py](financepy/products/rates/swap_fixed_leg.py), [financepy/products/rates/swap_float_leg.py](financepy/products/rates/swap_float_leg.py)

## Valuation Methodology

FinancePy implements a consistent valuation approach across interest rate products, following the equation:

VALUATION = PRODUCT + MODEL + MARKET

Each product is valued by combining the product definition, a valuation model, and market data (generally in the form of discount curves and index curves). The dual-curve approach is employed where a discount curve is used for present value calculations, while an index curve can be used to derive forward rates.

```mermaid
graph LR
    subgraph "Valuation Process"
        direction TB
        Product["Product Definition"] 
        MarketData["Market Data (Curves)"]
        Model["Model"]
        Valuation["Valuation"]
        
        Product --> Valuation
        MarketData --> Valuation
        Model --> Valuation
    end
    
    subgraph "Market Data Components"
        DiscountCurve["Discount Curve"]
        IndexCurve["Index Curve"]
        MarketData --> DiscountCurve
        MarketData --> IndexCurve
    end
    
    subgraph "Models"
        AnalyticModel["Analytic Model"]
        TreeModel["Tree-Based Models"]
        Model --> AnalyticModel
        Model --> TreeModel
    end
```

Sources: [financepy/products/rates/ibor_deposit.py:94-112](financepy/products/rates/ibor_deposit.py:94-112), [financepy/products/rates/ibor_fra.py:85-139](financepy/products/rates/ibor_fra.py:85-139), [financepy/products/rates/ibor_swap.py:155-190](financepy/products/rates/ibor_swap.py:155-190)

## Interbank Deposits (IborDeposit)

The `IborDeposit` class represents an interbank deposit, where money is borrowed at the IBOR fixing rate from a start date to a maturity date. 

Key features:
- Handles various deposit terms (overnight, tomorrow-next, longer maturities)
- Supports different day count conventions and calendar adjustments
- Can be used as a building block for bootstrapping interest rate curves

```python
def __init__(
    self,
    start_dt: Date,                       # When interest starts to accrue
    maturity_dt_or_tenor: (Date, str),    # Repayment date of interest
    deposit_rate: float,                  # Money market rate using simple interest
    dc_type: DayCountTypes,               # How year fraction is calculated
    notional: float = 100.0,              # Amount borrowed
    cal_type: CalendarTypes = CalendarTypes.WEEKEND,  # Calendar for date adjustments
    bd_type: BusDayAdjustTypes = BusDayAdjustTypes.MODIFIED_FOLLOWING
)
```

Valuation method:
```python
def value(self, value_dt: Date, libor_curve):
    # Calculate PV of future repayment with interest
    dc = DayCount(self.dc_type)
    acc_factor = dc.year_frac(self.start_dt, self.maturity_dt)[0]
    df_settle = libor_curve.df(self.start_dt)
    df_maturity = libor_curve.df(self.maturity_dt)

    value = (1.0 + acc_factor * self.deposit_rate) * self.notional
    value = value * df_maturity / df_settle
    return value
```

Sources: [financepy/products/rates/ibor_deposit.py:19-46](financepy/products/rates/ibor_deposit.py:19-46), [financepy/products/rates/ibor_deposit.py:94-112](financepy/products/rates/ibor_deposit.py:94-112)

## Forward Rate Agreements (IborFRA)

The `IborFRA` class represents a Forward Rate Agreement, which is a contract to exchange a fixed pre-agreed rate for a floating rate linked to IBOR at a future date.

Key features:
- Agreement to exchange fixed vs. floating rate at future settlement date
- Can be used for hedging or speculation on future interest rate movements
- Supports dual-curve valuation (discount curve and index curve)

```python
def __init__(
    self,
    start_dt: Date,                  # The date the FRA starts to accrue
    maturity_dt_or_tenor: (Date, str), # End of the Ibor rate period
    fra_rate: float,                 # The fixed contractual FRA rate
    dc_type: DayCountTypes,          # For interest period
    notional: float = 100.0,
    pay_fixed_rate: bool = True,     # True if the FRA rate is being paid
    cal_type: CalendarTypes = CalendarTypes.WEEKEND,
    bd_type: BusDayAdjustTypes = BusDayAdjustTypes.MODIFIED_FOLLOWING
)
```

Valuation method:
```python
def value(
    self,
    value_dt: Date,
    discount_curve: DiscountCurve,   # For discounting cash flows
    index_curve: DiscountCurve = None,  # For deriving forward rates
    pv_only=True
)
```

The FRA value is calculated based on the difference between the contractual FRA rate and the implied forward rate derived from the index curve.

Sources: [financepy/products/rates/ibor_fra.py:19-140](financepy/products/rates/ibor_fra.py:19-140)

## Interest Rate Swaps (IborSwap)

The `IborSwap` class implements standard interest rate swaps where a fixed rate is exchanged for a floating rate. These are among the most common interest rate derivatives.

Key features:
- Composed of a fixed leg (`SwapFixedLeg`) and a floating leg (`SwapFloatLeg`)
- Supports various frequencies, day count conventions, and calendars
- Implements dual-curve valuation methodology
- Provides calculation of swap rates (par rates)

```mermaid
graph TD
    subgraph "IborSwap Structure"
        IborSwap["IborSwap"]
        SwapFixedLeg["SwapFixedLeg"]
        SwapFloatLeg["SwapFloatLeg"]
        
        IborSwap --> SwapFixedLeg
        IborSwap --> SwapFloatLeg
        
        DiscountCurve["DiscountCurve"]
        IndexCurve["IndexCurve"]
        
        SwapFixedLeg --> DiscountCurve
        SwapFloatLeg --> DiscountCurve
        SwapFloatLeg --> IndexCurve
    end
```

Constructor:
```python
def __init__(
    self,
    effective_dt: Date,            # Date interest starts to accrue
    term_dt_or_tenor: (Date, str), # Date contract ends
    fixed_leg_type: SwapTypes,     # PAY or RECEIVE
    fixed_cpn: float,              # Fixed coupon (annualized)
    fixed_freq_type: FrequencyTypes,
    fixed_dc_type: DayCountTypes,
    notional: float = ONE_MILLION,
    float_spread: float = 0.0,
    float_freq_type: FrequencyTypes = FrequencyTypes.QUARTERLY,
    float_dc_type: DayCountTypes = DayCountTypes.THIRTY_E_360,
    cal_type: CalendarTypes = CalendarTypes.WEEKEND,
    bd_type: BusDayAdjustTypes = BusDayAdjustTypes.FOLLOWING,
    dg_type: DateGenRuleTypes = DateGenRuleTypes.BACKWARD
)
```

Valuation method:
```python
def value(
    self,
    value_dt: Date,
    discount_curve: DiscountCurve,
    index_curve: DiscountCurve = None,
    first_fixing_rate=None,
    pv_only=True
)
```

The swap value is the sum of the present values of the fixed and floating legs.

Sources: [financepy/products/rates/ibor_swap.py:27-254](financepy/products/rates/ibor_swap.py:27-254), [financepy/products/rates/swap_fixed_leg.py:26-77](financepy/products/rates/swap_fixed_leg.py:26-77), [financepy/products/rates/swap_float_leg.py:26-76](financepy/products/rates/swap_float_leg.py:26-76)

## Swap Legs

The swap leg classes form the building blocks of various swap products:

### Fixed Leg (SwapFixedLeg)

The `SwapFixedLeg` class represents the fixed-rate leg of a swap contract:

- Generates a sequence of fixed-rate payments
- Handles schedule generation with various business day conventions
- Contains valuation logic for the fixed payments

```python
def __init__(
    self,
    effective_dt: Date,           # Date interest starts to accrue
    end_dt: (Date, str),          # Date contract ends
    leg_type: SwapTypes,          # PAY or RECEIVE fixed
    coupon: float,                # Fixed rate
    freq_type: FrequencyTypes,    # Payment frequency
    dc_type: DayCountTypes,       # Day count convention
    notional: float = ONE_MILLION,
    principal: float = 0.0,
    payment_lag: int = 0,
    cal_type: CalendarTypes = CalendarTypes.WEEKEND,
    bd_type: BusDayAdjustTypes = BusDayAdjustTypes.FOLLOWING,
    dg_type: DateGenRuleTypes = DateGenRuleTypes.BACKWARD,
    end_of_month: bool = False
)
```

Key methods:
- `generate_payments()`: Creates the payment schedule
- `value()`: Values the fixed leg against a discount curve

Sources: [financepy/products/rates/swap_fixed_leg.py:26-344](financepy/products/rates/swap_fixed_leg.py:26-344)

### Floating Leg (SwapFloatLeg)

The `SwapFloatLeg` class represents the floating-rate leg of a swap contract:

- Generates a sequence of floating-rate payments
- Handles schedule generation with various business day conventions
- Contains valuation logic for floating payments using forward rates

```python
def __init__(
    self,
    effective_dt: Date,          # Date interest starts to accrue
    end_dt: (Date, str),         # Date contract ends
    leg_type: SwapTypes,         # PAY or RECEIVE floating
    spread: float,               # Spread over the reference rate
    freq_type: FrequencyTypes,   # Payment frequency
    dc_type: DayCountTypes,      # Day count convention
    notional: float = ONE_MILLION,
    principal: float = 0.0,
    payment_lag: int = 0,
    cal_type: CalendarTypes = CalendarTypes.WEEKEND,
    bd_type: BusDayAdjustTypes = BusDayAdjustTypes.FOLLOWING,
    dg_type: DateGenRuleTypes = DateGenRuleTypes.BACKWARD,
    end_of_month: bool = False
)
```

Key methods:
- `generate_payment_dts()`: Creates the payment schedule
- `value()`: Values the floating leg using forward rates from an index curve

Sources: [financepy/products/rates/swap_float_leg.py:26-387](financepy/products/rates/swap_float_leg.py:26-387)

## Basis Swaps (IborBasisSwap)

The `IborBasisSwap` class represents a swap where two floating rate legs with different IBOR tenors are exchanged.

Key features:
- Composed of two floating legs (`SwapFloatLeg`)
- Allows for different frequencies and day count conventions on each leg
- Supports different spreads on each floating leg
- Implements dual-curve valuation methodology

```python
def __init__(
    self,
    effective_dt: Date,                # Date interest starts to accrue
    term_dt_or_tenor: (Date, str),     # Date contract ends
    leg_1_type: SwapTypes,
    leg_1_freq_type: FrequencyTypes = FrequencyTypes.QUARTERLY,
    leg_1_day_count_type: DayCountTypes = DayCountTypes.THIRTY_E_360,
    leg_1_spread: float = 0.0,
    leg2FreqType: FrequencyTypes = FrequencyTypes.QUARTERLY,
    leg2DayCountType: DayCountTypes = DayCountTypes.THIRTY_E_360,
    leg2Spread: float = 0.0,
    notional: float = ONE_MILLION,
    cal_type: CalendarTypes = CalendarTypes.WEEKEND,
    bd_type: BusDayAdjustTypes = BusDayAdjustTypes.FOLLOWING,
    dg_type: DateGenRuleTypes = DateGenRuleTypes.BACKWARD
)
```

Valuation method:
```python
def value(
    self,
    value_dt: Date,
    discount_curve: DiscountCurve,
    index_curve_leg_1: DiscountCurve = None,
    index_curve_leg_2: DiscountCurve = None,
    first_fixing_rate_leg_1=None,
    first_fixing_rate_leg_2=None
)
```

The value is the sum of the present values of the two floating legs.

Sources: [financepy/products/rates/ibor_basis_swap.py:21-186](financepy/products/rates/ibor_basis_swap.py:21-186)

## Overnight Index Swaps (OIS)

The `OIS` class implements overnight index swaps, which are similar to standard interest rate swaps but reference overnight rates like Fed Funds or SONIA.

Key features:
- Similar structure to standard swaps (fixed leg vs. floating leg)
- Floating rates based on overnight indices compounded over the payment period
- Used for different compounding conventions for overnight rates

```python
def __init__(
    self,
    effective_dt: Date,            # Date interest starts to accrue
    term_dt_or_tenor: (Date, str), # Date contract ends
    fixed_leg_type: SwapTypes,
    fixed_cpn: float,              # Fixed coupon (annualized)
    fixed_freq_type: FrequencyTypes,
    fixed_dc_type: DayCountTypes,
    notional: float = ONE_MILLION,
    payment_lag: int = 0,          # Number of days after period payment occurs
    float_spread: float = 0.0,
    float_freq_type: FrequencyTypes = FrequencyTypes.ANNUAL,
    float_dc_type: DayCountTypes = DayCountTypes.THIRTY_E_360,
    cal_type: CalendarTypes = CalendarTypes.WEEKEND,
    bd_type: BusDayAdjustTypes = BusDayAdjustTypes.FOLLOWING,
    dg_type: DateGenRuleTypes = DateGenRuleTypes.BACKWARD
)
```

Valuation method:
```python
def value(self, value_dt: Date, ois_curve: DiscountCurve, first_fixing_rate=None)
```

Sources: [financepy/products/rates/ois.py:36-231](financepy/products/rates/ois.py:36-231)

## Tree-Based Valuation Models

For more complex interest rate derivatives (like Bermudan swaptions), FinancePy implements several tree-based models:

- Hull-White (HW) Tree
- Black-Karasinski (BK) Tree
- Black-Derman-Toy (BDT) Tree

These models create a binomial or trinomial tree representing the evolution of interest rates, which can be used to value interest rate options and other derivatives where analytical solutions don't exist.

```mermaid
graph LR
    subgraph "Tree-based Models"
        HWTree["Hull-White Tree"]
        BKTree["Black-Karasinski Tree"]
        BDTTree["Black-Derman-Toy Tree"]
    end
    
    subgraph "Valuation Applications"
        BermudanSwaption["Bermudan Swaption"]
        AmericanBondOption["American Bond Option"]
        callable_bond["Callable Bond"]
    end
    
    HWTree --> BermudanSwaption
    HWTree --> AmericanBondOption
    BKTree --> BermudanSwaption
    BDTTree --> BermudanSwaption
    
    HWTree --> callable_bond
    BKTree --> callable_bond
    BDTTree --> callable_bond
```

Sources: [financepy/models/hw_tree.py:33-413](financepy/models/hw_tree.py:33-413), [financepy/models/bk_tree.py:31-250](financepy/models/bk_tree.py:31-250), [financepy/models/bdt_tree.py:16-300](financepy/models/bdt_tree.py:16-300)

## Integration with Other Components

Interest rate products in FinancePy are designed to work seamlessly with:

1. **Market Data**: Discount curves and index curves for valuation
2. **Models**: For more complex derivatives requiring numerical methods 
3. **Risk Management**: For calculating sensitivities like DV01
4. **Curves Construction**: Interest rate products can be used as bootstrapping instruments

This integration enables a complete workflow from market data to valuation and risk management.

| Product Type | Key Classes | Application |
|--------------|-------------|-------------|
| Deposits | `IborDeposit` | Short-term money market instruments, curve building |
| FRAs | `IborFRA` | Forward rate hedging, curve building |
| Swaps | `IborSwap`, `IborBasisSwap`, `OIS` | Interest rate hedging, curve building, structured products |
| Swap Legs | `SwapFixedLeg`, `SwapFloatLeg` | Building blocks for more complex products |

Sources: [financepy/products/rates/ibor_deposit.py](financepy/products/rates/ibor_deposit.py), [financepy/products/rates/ibor_fra.py](financepy/products/rates/ibor_fra.py), [financepy/products/rates/ibor_swap.py](financepy/products/rates/ibor_swap.py), [financepy/products/rates/ois.py](financepy/products/rates/ois.py)

## Representation and Output

All interest rate products in FinancePy implement comprehensive `__repr__` methods for displaying product details. Additionally, most classes provide methods for:

- Printing payment schedules (`print_payments()`)
- Printing valuation details (`print_valuation()`)
- Detailed cash flow data for analysis

This enables transparency in both contract details and valuation results.

Sources: [financepy/products/rates/ibor_swap.py:367-427](financepy/products/rates/ibor_swap.py:367-427), [financepy/products/rates/swap_fixed_leg.py:232-314](financepy/products/rates/swap_fixed_leg.py:232-314), [financepy/products/rates/swap_float_leg.py:272-361](financepy/products/rates/swap_float_leg.py:272-361)

---

# Page: Credit Products

# Credit Products

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/models/bdt_tree.py](financepy/models/bdt_tree.py)
- [financepy/models/bk_tree.py](financepy/models/bk_tree.py)
- [financepy/models/cir_montecarlo.py](financepy/models/cir_montecarlo.py)
- [financepy/models/hw_tree.py](financepy/models/hw_tree.py)
- [financepy/models/sabr.py](financepy/models/sabr.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/bonds/bond_convertible.py](financepy/products/bonds/bond_convertible.py)
- [financepy/products/bonds/bond_frn.py](financepy/products/bonds/bond_frn.py)
- [financepy/products/bonds/bond_future.py](financepy/products/bonds/bond_future.py)
- [financepy/products/credit/cds_basket.py](financepy/products/credit/cds_basket.py)
- [financepy/products/credit/cds_tranche.py](financepy/products/credit/cds_tranche.py)
- [financepy/products/equity/equity_cliquet_option.py](financepy/products/equity/equity_cliquet_option.py)
- [version.py](version.py)

</details>



This page documents the credit derivative products in FinancePy, focusing on Credit Default Swap (CDS) baskets and tranches. For standard single-name CDS products, see the FinancePy CDS implementation (not covered in this document). For bond pricing with credit risk considerations, refer to [Bonds](#3.1).

## Overview

FinancePy provides implementations for pricing and risk-managing complex credit derivatives that reference portfolios of credit instruments. These include:

1. **CDS Baskets** - Products that provide protection on the nth default in a basket of reference entities
2. **CDS Tranches** - Products that provide protection for losses within specific attachment and detachment points of a reference portfolio

These products allow users to model and price default risk across multiple entities using various copula approaches and loss distribution models.

```mermaid
graph TD
    subgraph "Credit Products"
        CDS["CDS (Single-name)"]
        CDSBasket["CDS Basket (n-to-default)"]
        CDSTranche["CDS Tranche"]
        BondCredit["Bond with Credit Risk"]
    end
    
    subgraph "Default Models"
        GaussianCopula["Gaussian Copula"]
        StudentTCopula["Student-T Copula"]
        OneFactor["One-Factor Gaussian"]
        LHP["Large Homogeneous Portfolio"]
    end
    
    CDSBasket -->|uses| GaussianCopula
    CDSBasket -->|uses| StudentTCopula
    CDSBasket -->|uses| OneFactor
    CDSTranche -->|uses| OneFactor
    CDSTranche -->|uses| LHP
    BondCredit -->|uses| "Survival Curves"
```

Sources: [financepy/products/credit/cds_basket.py:35-190](), [financepy/products/credit/cds_tranche.py:47-116]()

## CDS Baskets

CDS Baskets provide protection against the nth default in a portfolio of reference credits. The most common is the first-to-default (1-to-default) basket, which pays out when the first entity in the basket defaults.

### Class Structure

The `CDSBasket` class implements n-to-default credit default swap baskets:

```mermaid
classDiagram
    class CDSBasket {
        +step_in_dt: Date
        +maturity_dt: Date
        +notional: float
        +running_cpn: float
        +long_protect: bool
        +dc_type: DayCountTypes
        +dg_type: DateGenRuleTypes
        +cal_type: CalendarTypes
        +freq_type: FrequencyTypes
        +bd_type: BusDayAdjustTypes
        +cds_contract: CDS
        +value_legs_mc()
        +value_gaussian_mc()
        +value_student_t_mc()
        +value_1f_gaussian_homo()
    }
```

The class provides various methods to value CDS baskets using different modeling approaches:

1. **Monte Carlo with Gaussian Copula** - `value_gaussian_mc()` 
2. **Monte Carlo with Student-T Copula** - `value_student_t_mc()`
3. **One-factor Gaussian Homogeneous** - `value_1f_gaussian_homo()`

Sources: [financepy/products/credit/cds_basket.py:35-190]()

### Pricing with Monte Carlo

The Monte Carlo approach simulates default times for all reference entities in the basket using either a Gaussian copula or Student-T copula model.

```mermaid
flowchart TD
    A["Generate correlated default times"]
    B["Determine nth default time"]
    C["Calculate risky PV01"]
    D["Calculate protection leg value"]
    E["Calculate spread and value"]
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
```

The key steps in the valuation are:

1. Simulate default times using a copula model
2. For each simulation, determine the time of the nth default
3. Calculate the present value of both the premium leg (risky PV01) and protection leg
4. Derive the fair spread and basket value

Sources: [financepy/products/credit/cds_basket.py:80-194]()

### Pricing with One-Factor Gaussian Homogeneous Model

For homogeneous baskets (where all entities have similar characteristics), the `value_1f_gaussian_homo()` method provides an analytical approach using a one-factor Gaussian model:

```mermaid
flowchart TD
    A["Calculate survival probabilities for each credit"]
    B["Build homogeneous basket loss distribution"]
    C["Calculate basket survival curve"]
    D["Calculate protection leg"]
    E["Calculate premium leg (risky PV01)"]
    F["Calculate value and spread"]
    
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> F
```

This approach is faster than Monte Carlo but assumes all entities are homogeneous, which is a simplification.

Sources: [financepy/products/credit/cds_basket.py:236-321]()

## CDS Tranches

CDS Tranches provide protection for a specific range of portfolio losses, defined by attachment point (k1) and detachment point (k2).

### Class Structure

The `CDSTranche` class handles the creation and valuation of CDS tranches:

```mermaid
classDiagram
    class CDSTranche {
        +step_in_dt: Date
        +maturity_dt: Date
        +k1: float
        +k2: float
        +notional: float
        +running_cpn: float
        +long_protect: bool
        +dc_type: DayCountTypes
        +dg_type: DateGenRuleTypes
        +cal_type: CalendarTypes
        +freq_type: FrequencyTypes
        +bd_type: BusDayAdjustTypes
        +cds_contract: CDS
        +value_bc()
    }
    
    class FinLossDistributionBuilder {
        <<enumeration>>
        RECURSION
        ADJUSTED_BINOMIAL
        GAUSSIAN
        LHP
    }
```

The `value_bc()` method prices the CDS tranche using various loss distribution builders specified by the `FinLossDistributionBuilder` enumeration:

1. **RECURSION** - Builds the loss distribution using a recursive algorithm
2. **ADJUSTED_BINOMIAL** - Uses an adjusted binomial approach
3. **GAUSSIAN** - Employs a Gaussian approximation
4. **LHP** - Large Homogeneous Portfolio model approach

Sources: [financepy/products/credit/cds_tranche.py:37-123]()

### Tranche Valuation Process

The valuation of a CDS tranche involves calculating survival probabilities and then pricing the premium and protection legs:

```mermaid
flowchart TD
    A["For each time step"]
    B["Extract survival probabilities for each credit"]
    C["Build loss distribution using chosen method"]
    D["Calculate tranche survival probabilities"]
    E["Create tranche survival curve"]
    F["Calculate protection leg value"]
    G["Calculate premium leg value (risky PV01)"]
    H["Calculate tranche value and spread"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F --> H
    G --> H
```

The key distinction between models is how the loss distribution is built in step C. Each approach makes different assumptions and trade-offs between accuracy and computational efficiency.

Sources: [financepy/products/credit/cds_tranche.py:101-296]()

## Loss Distribution Builders

The various loss distribution builders are key components for pricing CDS tranches:

```mermaid
flowchart TD
    subgraph "Loss Distribution Builders"
        A["RECURSION"]
        B["ADJUSTED_BINOMIAL"]
        C["GAUSSIAN"]
        D["LHP (Large Homogeneous Portfolio)"]
    end
    
    A -->|"Builds loss recursively"| E["High accuracy but computationally intensive"]
    B -->|"Uses adjusted binomial approach"| F["Good balance of speed and accuracy"]
    C -->|"Uses Gaussian approximation"| G["Fast but less accurate for tail events"]
    D -->|"Analytical approximation"| H["Very fast but assumes homogeneity"]
```

Each model makes different assumptions:

1. **Recursion** - Most accurate but computationally intensive
2. **Adjusted Binomial** - Balances accuracy and speed
3. **Gaussian** - Fast but may underestimate tail risks
4. **LHP** - Very fast but assumes large homogeneous portfolios

Sources: [financepy/products/credit/cds_tranche.py:37-49](), [financepy/products/credit/cds_tranche.py:176-250]()

## Integration with Credit Models

Credit Products in FinancePy integrate with various underlying models:

```mermaid
graph TD
    subgraph "Credit Products"
        CDSBasket["CDSBasket"]
        CDSTranche["CDSTranche"]
    end
    
    subgraph "Models"
        GC["Gaussian Copula"]
        STC["Student-T Copula"]
        GC1F["One-Factor Gaussian"]
        TrancheSurv["Tranche Survival Functions"]
    end
    
    subgraph "Implementation Files"
        GCOF["gauss_copula_onefactor.py"]
        GC_py["gauss_copula.py"]
        STC_py["student_t_copula.py"]
    end
    
    CDSBasket -->|"Default time simulation"| GC
    CDSBasket -->|"Default time simulation"| STC
    CDSBasket -->|"Homogeneous pricing"| GC1F
    
    CDSTranche -->|"Uses various tranche survival methods"| TrancheSurv
    
    GC -->|"Implemented in"| GC_py
    STC -->|"Implemented in"| STC_py
    GC1F -->|"Implemented in"| GCOF
    TrancheSurv -->|"Implemented in"| GCOF
```

Key model functions include:

1. **default_times_gc** - Generates default times using a Gaussian copula
2. **homog_basket_loss_dbn** - Builds loss distribution for homogeneous baskets
3. **tranch_surv_prob_gaussian** - Calculates tranche survival probabilities using Gaussian approach 
4. **tr_surv_prob_lhp** - Calculates tranche survival probabilities using LHP approach

Sources: [financepy/products/credit/cds_basket.py:180-182](), [financepy/products/credit/cds_tranche.py:176-250]()

## Credit Risk in Bonds

Additionally, FinancePy supports modeling credit risk in bond instruments:

```mermaid
flowchart TD
    A["Bond"]
    B["dirty_price_from_survival_curve()"]
    C["BondConvertible"]
    D["Credit spread & recovery rate parameters"]
    
    A --> B
    C --> D
    B -->|"Discounts cashflows using\nsurvival and recovery curves"| E["Bond price with credit risk"]
    D -->|"Incorporates default risk\nin convertible model"| F["Convertible bond price with credit risk"]
```

The `Bond` class includes a method `dirty_price_from_survival_curve()` that calculates the present value of bond cash flows under a default model, taking into account:

1. The survival probability curve
2. The recovery rate
3. The discount curve

Similarly, the `BondConvertible` class takes a credit spread and recovery rate as inputs to incorporate default risk into convertible bond pricing.

Sources: [financepy/products/bonds/bond.py:1003-1076](), [financepy/products/bonds/bond_convertible.py:79-86]()

## Example Usage Pattern

A typical workflow for using credit products in FinancePy would involve:

```mermaid
flowchart LR
    A["1. Create credit curves for\nreference entities"]
    B["2. Define correlation matrix or\nbeta values"]
    C["3. Instantiate CDS Basket or\nCDS Tranche"]
    D["4. Specify valuation parameters\nand model choice"]
    E["5. Call valuation method to\nobtain price, spread, etc."]
    
    A --> B --> C --> D --> E
```

The valuation outputs typically include:
- MTM (Mark-to-Market) value
- Premium leg present value
- Protection leg present value
- Fair spread

Sources: [financepy/products/credit/cds_basket.py:188-194](), [financepy/products/credit/cds_tranche.py:286-296]()

## Technical Implementation Notes

When implementing credit products, several technical details are important to consider:

1. **Correlation Modeling** - The correlation between defaults is a critical factor in pricing credit derivatives that reference multiple entities.

2. **Default Time Simulation** - For Monte Carlo approaches, accurate simulation of default times is essential.

3. **Loss Distribution** - The choice of loss distribution builder significantly impacts both accuracy and performance.

4. **Numerical Precision** - Credit derivatives often involve calculations with very small probabilities, requiring careful handling of numerical precision.

5. **Recovery Rate Assumptions** - Recovery rates can significantly impact the pricing of credit products.

Sources: [financepy/products/credit/cds_basket.py:180-194](), [financepy/products/credit/cds_tranche.py:176-250]()

---

# Page: Pricing Models

# Pricing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/__init.py](financepy/__init.py)
- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/black_scholes_analytic.py](financepy/models/black_scholes_analytic.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/models/finite_difference.py](financepy/models/finite_difference.py)
- [financepy/models/gbm_process_simulator.py](financepy/models/gbm_process_simulator.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/utils/math.py](financepy/utils/math.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [golden_tests/TestFinBondZeroCoupon.py](golden_tests/TestFinBondZeroCoupon.py)
- [notebooks/models/FINGBMPROCESS_generatePaths.ipynb](notebooks/models/FINGBMPROCESS_generatePaths.ipynb)
- [notebooks/models/FINITE_DIFFERENCE.ipynb](notebooks/models/FINITE_DIFFERENCE.ipynb)
- [notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb](notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb)
- [notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb](notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)

</details>



This document provides an overview of the pricing models available in the FinancePy library. Pricing models are essential components used to value financial instruments by combining product specifications with market data. For information about specific financial products that use these models, see [Financial Products](#3).

## Purpose and Scope

Pricing models in FinancePy implement various mathematical and numerical methods to determine the fair value of financial instruments. The library follows the equation:

`VALUATION = PRODUCT + MODEL + MARKET`

where:
- Products define the contractual terms and cash flows
- Models contain the mathematical valuation approaches
- Market data provides the necessary inputs like rates, volatilities, and prices

This separation of concerns allows for flexible valuation, where the same product can be valued using different models or market assumptions.

Sources: [financepy/models/black_scholes.py:15-39](), [financepy/models/finite_difference.py:1-51]()

## Model Architecture

The pricing model architecture in FinancePy consists of a base Model class with various implementations for different numerical methods and approximations.

### Model Hierarchy

```mermaid
classDiagram
    class Model {
        +value(spot_price, time_to_expiry, strike_price, risk_free_rate, dividend_rate, option_type)
    }
    Model <|-- BlackScholes
    BlackScholes --> BlackScholesTypes
    
    class BlackScholes {
        -volatility
        -bs_type
        -num_steps_per_year
        -num_paths
        -seed
        -use_sobol
        -params
        +value(spot_price, time_to_expiry, strike_price, risk_free_rate, dividend_rate, option_type)
    }
    
    class BlackScholesTypes {
        <<enumeration>>
        DEFAULT
        ANALYTICAL
        CRR_TREE
        BARONE_ADESI
        LSMC
        Bjerksund_Stensland
        FINITE_DIFFERENCE
        PSOR
    }
```

Sources: [financepy/models/black_scholes.py:25-33](), [financepy/models/black_scholes.py:39-64]()

### Valuation Process Flow

```mermaid
flowchart LR
    subgraph "Valuation Components"
        Product["Product\n(terms, cash flows)"]
        Model["Model\n(mathematical approach)"]
        Market["Market Data\n(rates, volatilities)"]
    end
    
    Product --> Valuation
    Model --> Valuation
    Market --> Valuation
    
    Valuation --> Result["Value/Risk Metrics"]
    
    subgraph "Example: Option Pricing"
        EquityOption["EquityOption\n- expiry\n- strike\n- option type"]
        BSModel["BlackScholes\n- volatility\n- method type"]
        MarketData["Market Data\n- spot price\n- discount curve\n- dividend curve"]
    end
    
    EquityOption -.-> Product
    BSModel -.-> Model
    MarketData -.-> Market
```

Sources: [financepy/models/black_scholes.py:69-77](), [financepy/products/equity/equity_american_option.py:57-64]()

## Available Models

FinancePy provides several types of pricing models to handle different financial instruments and market conditions.

### Black-Scholes and Variants

The Black-Scholes model is implemented with various extensions and solution methods:

| Model Type | Description | Key Features |
|------------|-------------|--------------|
| Analytical | Closed-form solutions | Fast, precise for European options |
| Barone-Adesi-Whaley | Analytical approximation | American option approximation |
| Bjerksund-Stensland | Analytical approximation | American option approximation |
| Implied Volatility | Root-finding algorithm | Calculates implied vol from price |

The model supports various option types including European calls/puts and American calls/puts.

Sources: [financepy/models/black_scholes_analytic.py:20-60](), [financepy/models/black_scholes_analytic.py:412-536]()

### Finite Difference Methods

Finite Difference methods solve the option pricing partial differential equations (PDEs) numerically:

```
0 = dV/dt + A*V
A = -risk_free_rate + mu*d/dx + 0.5*var*d²/dx²
```

Using the theta scheme for discretization:

```
[1-theta*dt*A]*V(t) = [1 + (1-theta)*dt*A]*V(t+dt)
```

Key parameters include:
- Grid size (num_samples)
- Number of time steps (num_time_steps)
- Theta parameter (0 = explicit, 0.5 = Crank-Nicolson, 1 = implicit)
- Wind parameter (governs treatment of first derivative)

Sources: [financepy/models/finite_difference.py:72-116](), [financepy/models/finite_difference.py:118-157]()

### Tree-Based Models

Tree-based models (like Cox-Ross-Rubinstein binomial trees) are used primarily for American options and other path-dependent derivatives. They represent the evolution of the underlying asset price as a discrete-time, discrete-state process.

The BlackScholes class provides an interface to tree-based methods through the CRR_TREE type.

Sources: [financepy/models/black_scholes.py:89-116](), [financepy/models/black_scholes.py:198-211]()

### Monte Carlo Methods

Monte Carlo simulation approaches include:

| Method | Description | Use Cases |
|--------|-------------|-----------|
| Standard GBM | Geometric Brownian Motion | European options, simple path-dependent |
| LSMC | Least Squares Monte Carlo | American options, complex exercise features |
| GBM Process Simulator | Multi-asset correlated simulation | Basket options, multi-asset derivatives |

The LSMC method uses regression techniques (polynomial fitting) to estimate continuation values for optimal exercise decisions.

Sources: [financepy/models/equity_lsmc.py:32-143](), [financepy/models/gbm_process_simulator.py:20-62]()

## Implementation Details

### Black-Scholes Implementation

The BlackScholes class is the primary implementation for option pricing. It supports multiple solution methods through the `bs_type` parameter:

```mermaid
flowchart TD
    Input["Inputs\n- spot_price\n- time_to_expiry\n- strike_price\n- risk_free_rate\n- dividend_rate\n- option_type\n- volatility"]
    
    Input --> BlackScholes["BlackScholes.value()"]
    
    BlackScholes --> OptionCheck{"Option Type?"}
    
    OptionCheck -->|"European Call/Put"| EuropeanMethod["Select Method"]
    OptionCheck -->|"American Call/Put"| AmericanMethod["Select Method"]
    
    EuropeanMethod -->|"ANALYTICAL"| BSAnalytic["bs_value()"]
    EuropeanMethod -->|"CRR_TREE"| CRRTree["crr_tree_val_avg()"]
    EuropeanMethod -->|"FINITE_DIFFERENCE"| FiniteDiff["black_scholes_fd()"]
    EuropeanMethod -->|"LSMC"| LSMC["equity_lsmc()"]
    
    AmericanMethod -->|"BARONE_ADESI"| BAW["baw_value()"]
    AmericanMethod -->|"CRR_TREE"| CRRTree
    AmericanMethod -->|"Bjerksund_Stensland"| BjerkSten["bjerksund_stensland_value()"]
    AmericanMethod -->|"FINITE_DIFFERENCE"| FiniteDiff
    AmericanMethod -->|"LSMC"| LSMC
    
    BSAnalytic --> Result["Option Value"]
    CRRTree --> Result
    FiniteDiff --> Result
    LSMC --> Result
    BAW --> Result
    BjerkSten --> Result
```

Sources: [financepy/models/black_scholes.py:69-278](), [financepy/models/black_scholes_analytic.py:25-59]()

### Finite Difference Implementation

The finite difference implementation follows these key steps:

1. Define the spatial grid (underlying asset prices)
2. Calculate finite difference matrices for derivatives
3. Set up the PDE operator matrix
4. Apply boundary conditions (option payoff at expiry)
5. Solve the system backward in time using the theta scheme

The implementation supports:
- Variable grid spacing
- Different wind schemes for first derivative treatment
- Digital (binary) option payoffs
- Smoothing of discontinuities at the strike

Sources: [financepy/models/finite_difference.py:183-282](), [financepy/models/finite_difference.py:14-70]()

### Monte Carlo Implementation

The Monte Carlo implementation in `equity_lsmc.py` uses:

1. Simulation of underlying asset paths using GBM
2. Regression-based estimation of continuation values
3. Backward induction to determine optimal exercise strategy
4. Path-wise valuation of the option

Different regression methods are supported through `FIT_TYPES`:
- HERMITE_E
- LAGUERRE
- HERMITE
- LEGENDRE
- CHEBYCHEV
- POLYNOMIAL

Sources: [financepy/models/equity_lsmc.py:19-26](), [financepy/models/equity_lsmc.py:32-143]()

## Usage Examples

### Basic Model Selection

To use a pricing model, instantiate it with appropriate parameters and pass it to a product's value method:

```python
# Create a model
model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.ANALYTICAL
)

# Use it to value an option
option_value = option.value(
    value_dt=valuation_date,
    stock_price=spot_price,
    discount_curve=discount_curve,
    dividend_curve=dividend_curve,
    model=model
)
```

For American options, appropriate model types must be used:

```python
# For American options, use a tree method
american_model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.CRR_TREE,
    num_steps_per_year=100
)
```

Sources: [financepy/products/equity/equity_american_option.py:57-106](), [financepy/models/black_scholes.py:174-234]()

### Advanced Model Configuration

For more complex models like Finite Difference:

```python
# Finite Difference model for an American option
fd_model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.FINITE_DIFFERENCE,
    params={
        "num_time_steps": 50,
        "num_samples": 200,
        "num_std": 5,
        "theta": 0.5
    }
)
```

For Monte Carlo simulation with Least Squares Method:

```python
# LSMC model for American option
lsmc_model = BlackScholes(
    volatility=0.30,
    bs_type=BlackScholesTypes.LSMC,
    num_paths=10000,
    num_steps_per_year=50,
    seed=42,
    params={
        "poly_degree": 3,
        "fit_type": FIT_TYPES.HERMITE_E
    }
)
```

Sources: [financepy/models/black_scholes.py:44-66](), [financepy/models/equity_lsmc.py:32-143]()

## Performance Considerations

Different models have different performance characteristics:

| Model Type | Speed | Accuracy | Memory Usage | Use Cases |
|------------|-------|----------|--------------|-----------|
| Analytical | Fastest | High for European | Very Low | European options, real-time pricing |
| Tree Methods | Medium | Depends on steps | Medium | American options, structured products |
| Finite Difference | Slow | High with sufficient grid | High | Path-dependent options, complex features |
| Monte Carlo | Slowest | Depends on paths | Very High | Multi-asset, complex path dependence |

The appropriate model should be selected based on the product complexity, required accuracy, and performance constraints.

Sources: [financepy/models/black_scholes.py:69-278](), [financepy/models/finite_difference.py:183-282]()

---

# Page: Black-Scholes and Variants

# Black-Scholes and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/__init.py](financepy/__init.py)
- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/black_scholes_analytic.py](financepy/models/black_scholes_analytic.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/models/gbm_process_simulator.py](financepy/models/gbm_process_simulator.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [golden_tests/TestFinBondZeroCoupon.py](golden_tests/TestFinBondZeroCoupon.py)
- [notebooks/models/FINGBMPROCESS_generatePaths.ipynb](notebooks/models/FINGBMPROCESS_generatePaths.ipynb)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)

</details>



## Purpose and Scope

This document covers the Black-Scholes model implementation and its variants in the FinancePy library. It details the core analytical formulation, numerical methods, and approximations used for pricing various option types, including European and American options. For information about specific option product implementations, see [Financial Products](#3) and for more details on other pricing models such as Monte Carlo, see [Monte Carlo Models](#4.4).

## Overview

The Black-Scholes model is a mathematical model for pricing European-style options, first published by Fischer Black and Myron Scholes in 1973. FinancePy implements the Black-Scholes model along with several extensions and numerical methods to handle different option types, including American options that allow early exercise.

```mermaid
graph TD
    subgraph "Black-Scholes Model Ecosystem"
        BS["BlackScholes Model"] --> BSTypes["BlackScholesTypes"]
        BSTypes --> A["ANALYTICAL"]
        BSTypes --> CRR["CRR_TREE"]
        BSTypes --> BAW["BARONE_ADESI"]
        BSTypes --> LSMC["LSMC"]
        BSTypes --> BST["Bjerksund_Stensland"]
        BSTypes --> FD["FINITE_DIFFERENCE"]
        BSTypes --> PSOR["PSOR"]
        
        BS --> Value["value()"]
        Value --> European["European Options"]
        Value --> American["American Options"]
        
        A --> BSA["bs_value()"]
        BAW --> BAWA["baw_value()"]
        BST --> BSTA["bjerksund_stensland_value()"]
        CRR --> CRRA["crr_tree_val_avg()"]
        LSMC --> LSMCA["equity_lsmc()"]
        FD --> FDA["black_scholes_fd()"]
        PSOR --> PSORA["black_scholes_fd_PSOR()"]
    end
```

Sources: [financepy/models/black_scholes.py:24-34](), [financepy/models/black_scholes.py:39-281](), [financepy/models/black_scholes_analytic.py:20-59]()

## Core Implementation

The `BlackScholes` class is the central component that provides option pricing capabilities through various methods. It implements the Model interface and can be configured to use different valuation techniques.

### BlackScholes Class Structure

```mermaid
classDiagram
    class Model {
        <<interface>>
    }
    class BlackScholes {
        -volatility
        -bs_type
        -num_steps_per_year
        -num_paths
        -seed
        -use_sobol
        -params
        -poly_degree
        -fit_type
        +__init__(volatility, bs_type, num_steps_per_year, num_paths, seed, use_sobol, params)
        +value(spot_price, time_to_expiry, strike_price, risk_free_rate, dividend_rate, option_type)
    }
    class BlackScholesTypes {
        <<enum>>
        DEFAULT
        ANALYTICAL
        CRR_TREE
        BARONE_ADESI
        LSMC
        Bjerksund_Stensland
        FINITE_DIFFERENCE
        PSOR
    }
    
    Model <|-- BlackScholes
    BlackScholes --> BlackScholesTypes
```

Sources: [financepy/models/black_scholes.py:25-33](), [financepy/models/black_scholes.py:39-66]()

### Valuation Process

The valuation process is handled by the `value` method in the `BlackScholes` class, which takes the following parameters:
- `spot_price`: Current price of the underlying asset
- `time_to_expiry`: Time until option expiry in years
- `strike_price`: Option strike price
- `risk_free_rate`: Risk-free interest rate
- `dividend_rate`: Dividend yield
- `option_type`: Type of option (from `OptionTypes` enum)

This method then delegates to the appropriate implementation based on the `bs_type` property.

```mermaid
flowchart TD
    Start["Start: value()"] --> CheckType["Check Option Type"]
    CheckType --> European["European Option"]
    CheckType --> American["American Option"]
    
    European --> SetDefault1["Set Default Type if needed"]
    SetDefault1 --> DispatchEu["Dispatch to implementation"]
    
    American --> SetDefault2["Set Default Type if needed"]
    SetDefault2 --> DispatchAm["Dispatch to implementation"]
    
    DispatchEu --> AnalyticalEu["Analytical"]
    DispatchEu --> TreeEu["CRR Tree"]
    DispatchEu --> FDEu["Finite Difference"]
    DispatchEu --> PSOReu["PSOR"]
    DispatchEu --> LSMCeu["LSMC"]
    
    DispatchAm --> BAW["Barone-Adesi-Whaley"]
    DispatchAm --> TreeAm["CRR Tree"]
    DispatchAm --> LSMCam["LSMC"]
    DispatchAm --> BSam["Bjerksund-Stensland"]
    DispatchAm --> FDam["Finite Difference"]
    DispatchAm --> PSORam["PSOR"]
    
    AnalyticalEu & TreeEu & FDEu & PSOReu & LSMCeu & BAW & TreeAm & LSMCam & BSam & FDam & PSORam --> ReturnValue["Return Option Value"]
```

Sources: [financepy/models/black_scholes.py:67-278]()

## Black-Scholes Analytical Solution

The analytical solution is the standard Black-Scholes formula implemented in the `bs_value` function, which is vectorized for performance.

### Key Components

1. **bs_value**: Calculates option price using the closed-form Black-Scholes formula
2. **Greeks Calculation**:
   - `bs_delta`: First derivative with respect to underlying price
   - `bs_gamma`: Second derivative with respect to underlying price
   - `bs_vega`: Sensitivity to volatility
   - `bs_theta`: Sensitivity to time decay
   - `bs_rho`: Sensitivity to interest rate changes

### Implied Volatility

The `bs_implied_volatility` function calculates the implied volatility from market option prices using numerical methods:
1. Newton-Raphson method as the primary approach
2. Bisection method as a fallback
3. Initial estimate uses Hallerbach's approximation

Sources: [financepy/models/black_scholes_analytic.py:20-409]()

## American Option Approximations

American options can be exercised early, making their valuation more complex. FinancePy implements multiple approaches:

### Barone-Adesi-Whaley Approximation

The `baw_value` function implements the Barone-Adesi-Whaley approximation for American options. It treats the early exercise premium as an adjustment to the European option price.

### Bjerksund-Stensland Approximation

The `bjerksund_stensland_value` function implements the Bjerksund-Stensland (1993) approximation, which provides a closed-form solution for American options.

Sources: [financepy/models/black_scholes_analytic.py:414-588]()

## Numerical Methods

For cases where analytical solutions aren't available or precise, FinancePy offers several numerical approaches.

### Binomial Tree (CRR)

The Cox-Ross-Rubinstein tree model discretizes time and stock price movements, allowing for early exercise evaluation at each node. This is implemented via the `crr_tree_val_avg` function.

### Finite Difference Methods

Two finite difference implementations are available:
1. **Standard Finite Difference**: `black_scholes_fd` solves the Black-Scholes PDE using a finite difference grid
2. **PSOR**: `black_scholes_fd_PSOR` uses Projected Successive Over-Relaxation to handle the early exercise constraint for American options

### Least Squares Monte Carlo (LSMC)

The Longstaff-Schwartz method uses regression to estimate continuation values in a Monte Carlo simulation. The `equity_lsmc` function handles this with various regression basis functions:

```mermaid
flowchart TD
    LSMC["equity_lsmc()"] --> Simulate["Simulate Stock Paths"]
    Simulate --> InitMatrices["Initialize exercise & value matrices"]
    InitMatrices --> BackwardLoop["Backward induction loop"]
    BackwardLoop --> Regression["Regression for continuation value"]
    Regression -->|"FIT_TYPES.HERMITE_E"| HermiteE["Hermite E polynomials"]
    Regression -->|"FIT_TYPES.LAGUERRE"| Laguerre["Laguerre polynomials"]
    Regression -->|"FIT_TYPES.HERMITE"| Hermite["Hermite polynomials"]
    Regression -->|"FIT_TYPES.LEGENDRE"| Legendre["Legendre polynomials"]
    Regression -->|"FIT_TYPES.CHEBYCHEV"| Chebychev["Chebyshev polynomials"]
    Regression -->|"FIT_TYPES.POLYNOMIAL"| Poly["Standard polynomials"]
    
    HermiteE & Laguerre & Hermite & Legendre & Chebychev & Poly --> CompareValues["Compare with exercise value"]
    CompareValues --> FindStoppingTime["Find optimal stopping time"]
    FindStoppingTime --> CalculatePrice["Calculate option price"]
```

Sources: [financepy/models/equity_lsmc.py:19-143]()

## Integration with Options Products

The Black-Scholes model class integrates with various option products in FinancePy.

### Option Types and Products

```mermaid
flowchart TD
    subgraph "OptionTypes"
        EuroCall["EUROPEAN_CALL"]
        EuroPut["EUROPEAN_PUT"]
        AmCall["AMERICAN_CALL"]
        AmPut["AMERICAN_PUT"]
    end
    
    subgraph "Option Products"
        EquityVanilla["EquityVanillaOption"]
        EquityAmerican["EquityAmericanOption"]
        EquityAsian["EquityAsianOption"]
    end
    
    subgraph "Models"
        BS["BlackScholes"]
    end
    
    EquityVanilla -->|"uses"| BS
    EquityAmerican -->|"uses"| BS
    EquityAsian -->|"uses"| BS
    
    EquityVanilla -->|"supports"| EuroCall
    EquityVanilla -->|"supports"| EuroPut
    EquityAmerican -->|"supports"| EuroCall
    EquityAmerican -->|"supports"| EuroPut
    EquityAmerican -->|"supports"| AmCall
    EquityAmerican -->|"supports"| AmPut
```

Sources: [financepy/products/equity/equity_american_option.py:25-123]()

### Model Selection

When pricing an option, a properly configured `BlackScholes` instance is passed to the option's `value` method along with market data:

```python
# Example flow (pseudocode)
model = BlackScholes(volatility, BlackScholesTypes.ANALYTICAL)  # For European options
# OR
model = BlackScholes(volatility, BlackScholesTypes.CRR_TREE)    # For American options

option_value = option.value(
    value_dt, 
    stock_price,
    discount_curve,
    dividend_curve,
    model
)
```

The choice of model implementation affects the accuracy, performance, and capabilities of the option pricing.

## Usage Considerations

### Selecting the Appropriate Method

The choice of valuation method depends on the option type and specific requirements:

| Option Type | Recommended Method | Alternative Methods |
|-------------|-------------------|---------------------|
| European Call/Put | ANALYTICAL | CRR_TREE, FINITE_DIFFERENCE |
| American Call | CRR_TREE | BARONE_ADESI, LSMC, Bjerksund_Stensland, PSOR |
| American Put | CRR_TREE | BARONE_ADESI, LSMC, Bjerksund_Stensland, PSOR |

### Performance Considerations

1. **Analytical method** is fastest but limited to European options
2. **CRR Tree** offers a good balance of performance and flexibility
3. **Finite Difference methods** can be computationally intensive but handle complex payoffs
4. **LSMC** requires significant computation but handles path-dependent features

### Implementation Details

The `BlackScholes` class accepts additional parameters to fine-tune the valuation methods:

- `num_steps_per_year`: Controls the time discretization for tree and finite difference methods
- `num_paths`: Number of simulations for Monte Carlo methods
- `params`: Dictionary of method-specific parameters (e.g., grid layout for finite difference)

Sources: [financepy/models/black_scholes.py:43-65]()

## Limitations and Extensions

### Limitations of the Black-Scholes Model

1. Assumes constant volatility
2. Assumes geometric Brownian motion for stock prices
3. Standard form only prices European options

### FinancePy Extensions

FinancePy addresses these limitations through:

1. Support for numerical methods that can handle American options
2. Integration with more advanced models for complex volatility patterns
3. Support for more exotic option types using the same framework

For more advanced volatility models, see [Volatility Models](#4.5).

Sources: [financepy/models/black_scholes.py:39-280](), [financepy/models/black_scholes_analytic.py:16-590]()

---

# Page: Finite Difference Methods

# Finite Difference Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/models/finite_difference.py](financepy/models/finite_difference.py)
- [financepy/models/finite_difference_PSOR.py](financepy/models/finite_difference_PSOR.py)
- [financepy/utils/math.py](financepy/utils/math.py)
- [notebooks/models/FINITE_DIFFERENCE.ipynb](notebooks/models/FINITE_DIFFERENCE.ipynb)
- [notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb](notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb)
- [notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb](notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb)
- [notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb](notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb)

</details>



This page documents the implementation and usage of finite difference methods in FinancePy for derivative pricing. Finite difference methods are numerical techniques for solving partial differential equations (PDEs) that govern option prices and other financial derivatives. These methods discretize the continuous PDE into a system of equations that can be solved computationally.

For information about other numerical methods in FinancePy, see [Tree-Based Models](#4.3) and [Monte Carlo Models](#4.4).

## Mathematical Foundation

Finite difference methods solve the Black-Scholes PDE and other pricing equations by approximating continuous derivatives with discrete differences. The Black-Scholes PDE can be written as:

```
∂V/∂t + (r-q)S∂V/∂S + (1/2)σ²S²∂²V/∂S² - rV = 0
```

Where:
- V is the option value
- t is time
- S is the underlying asset price
- r is the risk-free rate
- q is the dividend yield
- σ is the volatility

In FinancePy, this equation is discretized and solved using various finite difference schemes.

```mermaid
graph TB
    subgraph "Finite Difference Process"
        A["PDE Formulation"] --> B["Discretization"]
        B --> C["Matrix Construction"]
        C --> D["Boundary Conditions"]
        D --> E["Solution Method"]
        E --> F["Option Value"]
    end
```

Sources: [financepy/models/finite_difference.py:1-282]()

## Core Implementation

The finite difference implementation in FinancePy is primarily contained in two modules: `finite_difference.py` for standard methods and `finite_difference_PSOR.py` for the Projected Successive Over-Relaxation technique.

### Key Components

```mermaid
flowchart TD
    subgraph "Finite Difference Components"
        fd["black_scholes_fd()"] -->|Uses| diff["Derivative Approximations"]
        fd -->|Creates| matrix["FD Matrix"]
        fd -->|Applies| rollback["Time-stepping"]
        fd -->|Computes| payoff["Option Payoff"]
        
        diff -->|First Derivative| dx["dx()"]
        diff -->|Second Derivative| dxx["dxx()"]
        
        matrix -->|Creates| A["calculate_fd_matrix()"]
        
        rollback -->|Backward| backward["fd_roll_backwards()"]
        rollback -->|Forward| forward["fd_roll_forwards()"]
    end
```

Sources: [financepy/models/finite_difference.py:14-50](), [financepy/models/finite_difference.py:53-69](), [financepy/models/finite_difference.py:72-116](), [financepy/models/finite_difference.py:119-157]()

### Derivative Approximations

FinancePy implements central, forward, and backward finite difference approximations for the first and second derivatives:

1. **First derivatives (`dx`)**: Implemented with different "wind" parameters:
   - `wind = 0`: Central difference
   - `wind < 0`: Backward difference
   - `wind > 0`: Forward difference

2. **Second derivatives (`dxx`)**: Uses central difference approximation

These approximations form the building blocks for constructing the finite difference matrices.

Sources: [financepy/models/finite_difference.py:14-50](), [financepy/models/finite_difference.py:53-69]()

### Matrix Construction

The `calculate_fd_matrix` function builds the finite difference matrix representing the discretized PDE:

```
A = dt * theta * (mu.T * Dx + 0.5 * var.T * Dxx)
```

Where:
- `Dx` and `Dxx` are matrices representing first and second derivative approximations
- `mu` is the drift term (risk-free rate minus dividend yield)
- `var` is the variance term (volatility squared)
- `theta` is a parameter controlling the implicitness of the scheme
- `dt` is the time step

Sources: [financepy/models/finite_difference.py:72-116]()

### Time-stepping Methods

FinancePy implements both forward and backward time-stepping methods:

1. **Backward method** (`fd_roll_backwards`): Used for standard option pricing
2. **Forward method** (`fd_roll_forwards`): Used in specialized applications

The theta parameter controls the type of scheme:
- `theta = 0`: Explicit scheme
- `theta = 0.5`: Crank-Nicolson scheme
- `theta = 1`: Fully implicit scheme

Sources: [financepy/models/finite_difference.py:119-157]()

## Black-Scholes Finite Difference Implementation

The primary implementation is in the `black_scholes_fd` function, which prices options using finite differences:

```python
def black_scholes_fd(spot_price, volatility, time_to_expiry,
                    strike_price, risk_free_rate,
                    dividend_yield, option_type,
                    num_time_steps=None, num_samples=2000,
                    num_std=5, theta=0.5, wind=0,
                    digital=False,
                    smooth=False, update=False)
```

This function:
1. Sets up a grid of asset prices
2. Computes option payoffs at expiry
3. Builds finite difference matrices
4. Steps backward in time to price the option

Key parameters:
- `theta`: Controls the implicit/explicit nature of the scheme
- `wind`: Controls the type of finite difference approximation
- `digital`: Flag for pricing digital options
- `smooth`: Flag for smooth option payoffs

Sources: [financepy/models/finite_difference.py:224-282]()

## PSOR Implementation

For American options and other early-exercise derivatives, the Projected Successive Over-Relaxation (PSOR) method is implemented in `finite_difference_PSOR.py`.

### How PSOR Works

PSOR is an iterative method for solving the linear system with inequality constraints that arise from American option pricing:

```mermaid
flowchart LR
    subgraph "PSOR Algorithm"
        start["Initialize with European value"] --> iteration["Iterate PSOR"]
        iteration --> |"Until Converged"| check["Check early exercise"]
        check --> |"Max(Option value, Exercise value)"| solution["Final Option Value"]
    end
```

The method involves:
1. Setting up initial values
2. Iteratively solving a system with a relaxation parameter omega
3. Enforcing early exercise constraints

Sources: [financepy/models/finite_difference_PSOR.py:11-87](), [financepy/models/finite_difference_PSOR.py:92-151]()

### PSOR Function

The main function is `black_scholes_fd_PSOR`:

```python
def black_scholes_fd_PSOR(spot_price, volatility, time_to_expiry,
                         strike_price, risk_free_rate, dividend_yield,
                         option_type, num_time_steps=None, num_samples=2000,
                         num_std=5, theta=0.5, wind=0, digital=False,
                         smooth=False, acc=1e-13, d_omega=5e-5, max_iter=0)
```

Additional parameters compared to standard FD:
- `acc`: Convergence accuracy threshold
- `d_omega`: Step size for adjusting the relaxation parameter
- `max_iter`: Maximum number of iterations

Sources: [financepy/models/finite_difference_PSOR.py:11-87]()

## Grid Construction

Both implementations use a grid of asset prices for discretization:

1. Define the range of asset prices based on standard deviations (`num_std`)
2. Create a logarithmic grid to ensure higher resolution near the strike price
3. Set boundary conditions based on option type
4. Create the finite difference matrix based on this grid

The grid is constructed as:

```
s = spot_price * np.exp(xl + d_x * np.arange(0, num_samples))
```

Where:
- `xl` and `xu` are the lower and upper bounds (-/+ `num_std` standard deviations)
- `d_x` is the grid spacing
- `num_samples` is the number of grid points

Sources: [financepy/models/finite_difference.py:224-246](), [financepy/models/finite_difference_PSOR.py:30-40]()

## Utility Functions

The finite difference implementation relies on several mathematical utility functions:

1. **Band matrix multiplication**: For multiplying banded matrices efficiently
2. **Tridiagonal solver**: For solving tridiagonal systems that arise in finite difference schemes
3. **Matrix transposition**: For handling forward and backward stepping

These are implemented in `utils/math.py`.

Sources: [financepy/utils/math.py:686-758]()

## Example Usage

Here's an example of using the finite difference method to price a European call option:

```python
# Define option parameters
expiry_dt = Date(1, 7, 2015)
strike_price = 100.0
option_type = OptionTypes.EUROPEAN_CALL
value_dt = Date(1, 1, 2015)
stock_price = 100
volatility = 0.30
risk_free_rate = 0.05
dividend_yield = 0.01

# Calculate time to expiry
time_to_expiry = (expiry_dt - value_dt) / 365

# Price using finite differences
result = black_scholes_fd(spot_price=stock_price, 
                         volatility=volatility,
                         time_to_expiry=time_to_expiry,
                         strike_price=strike_price, 
                         risk_free_rate=risk_free_rate,
                         dividend_yield=dividend_yield, 
                         option_type=option_type)
```

For American options, the PSOR implementation would be used instead:

```python
# Price American option using PSOR
result = black_scholes_fd_PSOR(spot_price=stock_price, 
                              volatility=volatility,
                              time_to_expiry=time_to_expiry,
                              strike_price=strike_price, 
                              risk_free_rate=risk_free_rate,
                              dividend_yield=dividend_yield, 
                              option_type=OptionTypes.AMERICAN_PUT)
```

Sources: [notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb:41-72]()

## Performance and Limitations

### Performance Considerations

1. **Grid size**: Larger grids (`num_samples`) provide more accurate results but increase computation time
2. **Time steps**: More time steps (`num_time_steps`) improve accuracy but increase computation time
3. **Scheme selection**: Different values of `theta` offer different trade-offs between stability and accuracy

### Limitations

1. Finite difference methods become computationally expensive for high-dimensional problems
2. The method requires careful handling of boundary conditions
3. For complex payoffs or path-dependent options, Monte Carlo methods may be more suitable

## Comparison with Other Methods

| Method | Pros | Cons | Best For |
|--------|------|------|----------|
| Finite Difference | Accurate for most options<br>Handles early exercise | Computationally intensive for many dimensions | American options<br>Exotic options with few factors |
| Tree Methods | Intuitive<br>Good for early exercise | Less accurate for some exotics | American options<br>Simple barrier options |
| Monte Carlo | Handles high dimensions<br>Flexible for complex payoffs | Slow for early exercise<br>Statistical error | Path-dependent options<br>High dimensional problems |
| Analytical | Fast<br>No discretization error | Limited to specific models | Black-Scholes vanilla options |

For more information on these alternative methods, see [Tree-Based Models](#4.3), [Monte Carlo Models](#4.4), and [Black-Scholes and Variants](#4.1).

Sources: [financepy/models/finite_difference.py:1-282](), [financepy/models/finite_difference_PSOR.py:1-152]()

---

# Page: Tree-Based Models

# Tree-Based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/models/bdt_tree.py](financepy/models/bdt_tree.py)
- [financepy/models/bk_tree.py](financepy/models/bk_tree.py)
- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/equity_crr_tree.py](financepy/models/equity_crr_tree.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/models/hw_tree.py](financepy/models/hw_tree.py)
- [financepy/products/bonds/bond_convertible.py](financepy/products/bonds/bond_convertible.py)
- [financepy/products/bonds/bond_frn.py](financepy/products/bonds/bond_frn.py)
- [financepy/products/bonds/bond_future.py](financepy/products/bonds/bond_future.py)
- [financepy/products/credit/cds_basket.py](financepy/products/credit/cds_basket.py)
- [financepy/products/credit/cds_tranche.py](financepy/products/credit/cds_tranche.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/products/equity/equity_cliquet_option.py](financepy/products/equity/equity_cliquet_option.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)

</details>



Tree-based models are numerical methods used in FinancePy for pricing financial derivatives, particularly options and interest rate products. This document explains the implementation and usage of binomial and trinomial tree models within the FinancePy library, with a focus on their application to equity options, interest rate derivatives, and other financial instruments that require modeling of path-dependent behaviors or early exercise features.

For Monte Carlo simulation approaches, see [Monte Carlo Models](#4.4).

## Overview of Tree-Based Models in FinancePy

Tree-based models in FinancePy are implemented as part of the overall pricing framework, where valuation follows the equation: VALUATION = PRODUCT + MODEL + MARKET. These models discretize the evolution of an underlying asset (stock price, interest rate, etc.) into a tree structure, allowing for efficient backwards recursion to calculate derivative prices.

```mermaid
graph TD
    subgraph "Tree-Based Models in FinancePy"
        CRR["Cox-Ross-Rubinstein<br>Binomial Tree"]
        HW["Hull-White<br>Trinomial Tree"]
        BK["Black-Karasinski<br>Tree"]
        BDT["Black-Derman-Toy<br>Tree"]
    end

    subgraph "Applications"
        AmOption["American Options"]
        EurOption["European Options"]
        BermSwaption["Bermudan Swaptions"]
        BondOption["Bond Options"]
        ConvBond["Convertible Bonds"]
    end

    CRR --> AmOption
    CRR --> EurOption
    HW --> BermSwaption
    HW --> BondOption
    BK --> BermSwaption
    BK --> BondOption
    BDT --> BondOption
    HW --> ConvBond
```

Sources: [financepy/models/black_scholes.py:103-117](), [financepy/models/equity_crr_tree.py:15-182](), [financepy/models/hw_tree.py:37-596](), [financepy/models/bk_tree.py:31-365](), [financepy/models/bdt_tree.py:23-358]()

## Key Tree-Based Models

FinancePy implements several tree-based models that are suited to different types of financial instruments:

1. **Cox-Ross-Rubinstein (CRR) Binomial Tree**: Used for equity options, particularly American options.
2. **Hull-White Trinomial Tree**: Used for interest rate derivatives, particularly bond options and swaptions.
3. **Black-Karasinski (BK) Tree**: Used for interest rate modeling with positive interest rates.
4. **Black-Derman-Toy (BDT) Tree**: Used for interest rate modeling with time-varying volatility.

### Tree Model Selection in `BlackScholes` Implementation

Tree-based models are integrated into the `BlackScholes` class as calculation methods, allowing for consistency in the API across different numerical approaches:

```mermaid
graph TD
    subgraph "BlackScholesTypes"
        DEFAULT["DEFAULT"]
        ANALYTICAL["ANALYTICAL"]
        CRR_TREE["CRR_TREE"]
        BARONE_ADESI["BARONE_ADESI"]
        LSMC["LSMC"]
        FINITE_DIFFERENCE["FINITE_DIFFERENCE"]
        PSOR["PSOR"]
    end

    DEFAULT --> ANALYTICAL
    DEFAULT --> CRR_TREE

    CRR_TREE --> crr_tree_val["crr_tree_val_avg()"]
    
    subgraph "Option Types"
        EUROPEAN["EUROPEAN CALL/PUT"]
        AMERICAN["AMERICAN CALL/PUT"]
    end
    
    AMERICAN --> CRR_TREE
    EUROPEAN --> ANALYTICAL
    EUROPEAN --> CRR_TREE
```

Sources: [financepy/models/black_scholes.py:25-33](), [financepy/models/black_scholes.py:103-117](), [financepy/models/black_scholes.py:198-211]()

## Cox-Ross-Rubinstein (CRR) Binomial Tree

The CRR tree is a binomial tree model implemented in FinancePy for pricing equity options, particularly those with American exercise features. It discretizes the stock price process into up and down movements.

### CRR Tree Structure

```mermaid
graph TD
    S["S"]
    Su["S×u"]
    Sd["S×d"]
    Suu["S×u×u"]
    Sud["S×u×d = S"]
    Sdd["S×d×d"]
    
    S --> Su
    S --> Sd
    Su --> Suu
    Su --> Sud
    Sd --> Sud
    Sd --> Sdd
    
    classDef node fill:white,stroke:black;
    class S,Su,Sd,Suu,Sud,Sdd node;
```

### Implementation Details

The `crr_tree_val` function in FinancePy implements the CRR binomial tree model with the following key steps:

1. **Tree Construction**: Builds a binomial tree with up and down movements determined by volatility
2. **Backward Induction**: Calculates option values at each node working backwards from expiry
3. **Early Exercise Handling**: For American options, compares the continuation value with the exercise value at each node
4. **Greek Calculation**: Calculates delta, gamma, and theta in one pass through the tree

```python
# Key parameters for the CRR tree model
u = np.exp(volatility * np.sqrt(dt))  # Up factor
d = 1.0 / u                          # Down factor
prob = (np.exp((r - q) * dt) - d) / (u - d)  # Risk-neutral probability
```

Sources: [financepy/models/equity_crr_tree.py:15-143](), [financepy/models/equity_crr_tree.py:148-181]()

## Hull-White Trinomial Tree

The Hull-White model is implemented as a trinomial tree in FinancePy, primarily used for interest rate derivatives. This model captures mean reversion in the interest rate process.

### Hull-White Tree Structure

```mermaid
graph TD
    r0["r(0,0)"]
    
    r0 --> r1u["r(1,1)"]
    r0 --> r1m["r(1,0)"]
    r0 --> r1d["r(1,-1)"]
    
    r1u --> r2uu["r(2,2)"]
    r1u --> r2um["r(2,1)"]
    r1u --> r2ud["r(2,0)"]
    
    r1m --> r2mu["r(2,1)"]
    r1m --> r2mm["r(2,0)"]
    r1m --> r2md["r(2,-1)"]
    
    r1d --> r2du["r(2,0)"]
    r1d --> r2dm["r(2,-1)"]
    r1d --> r2dd["r(2,-2)"]
    
    classDef node fill:white,stroke:black;
    class r0,r1u,r1m,r1d,r2uu,r2um,r2ud,r2mu,r2mm,r2md,r2du,r2dm,r2dd node;
```

### Implementation Details

The Hull-White tree implementation in FinancePy includes:

1. **Tree Building**: `build_tree_fast` function constructs the trinomial tree for short rates
2. **Special Handling for Bond Options**: `american_bond_option_tree_fast` for pricing bond options with early exercise
3. **Bermudan Swaption Pricing**: `bermudan_swaption_tree_fast` for pricing swaptions with Bermudan exercise

The model has two key parameters:
- `a`: Mean reversion rate
- `sigma`: Volatility of the short rate

Sources: [financepy/models/hw_tree.py:55-161](), [financepy/models/hw_tree.py:166-410](), [financepy/models/hw_tree.py:414-596]()

## Black-Karasinski (BK) Tree

The Black-Karasinski model is implemented as a tree in FinancePy, modeling the logarithm of the short rate to ensure positive interest rates.

### Implementation Details

1. **Search for Root**: `search_root_deriv` function used to calibrate the tree to market rates
2. **Bermudan Swaption Pricing**: `bermudan_swaption_tree_fast` for pricing interest rate derivatives with Bermudan exercise
3. **American Bond Option Pricing**: `american_bond_option_tree_fast` for pricing bond options with American exercise

Sources: [financepy/models/bk_tree.py:44-134](), [financepy/models/bk_tree.py:139-362](), [financepy/models/bk_tree.py:366-607]()

## Black-Derman-Toy (BDT) Tree

The Black-Derman-Toy model is implemented as a tree in FinancePy, allowing for time-varying volatility in the interest rate process.

### Implementation Details

Similar to the BK model, the BDT implementation includes functions for:

1. **Tree Calibration**: `search_root` function to calibrate to market rates
2. **Bermudan Swaption Pricing**: `bermudan_swaption_tree_fast` for Bermudan swaptions
3. **American Bond Option Pricing**: `american_bond_option_tree_fast` for American bond options

Sources: [financepy/models/bdt_tree.py:38-89](), [financepy/models/bdt_tree.py:94-241](), [financepy/models/bdt_tree.py:246-428]()

## Applications of Tree-Based Models

Tree-based models in FinancePy are used for a variety of financial instruments, particularly those with early exercise features or path dependencies.

```mermaid
flowchart TD
    subgraph "Tree-Based Models" 
        CRR["CRR Binomial Tree"]
        HW["Hull-White Tree"]
        BK["Black-Karasinski Tree"]
        BDT["Black-Derman-Toy Tree"]
    end

    subgraph "Equity Products"
        AmEqOption["EquityAmericanOption<br>American Call/Put"]
    end

    subgraph "Fixed Income Products"
        BondOption["American Bond Options"]
        BermSwaption["Bermudan Swaptions"]
        ConvBond["BondConvertible<br>Convertible Bonds"]
    end

    CRR --> AmEqOption
    HW --> BondOption
    HW --> BermSwaption
    HW --> ConvBond
    BK --> BondOption
    BK --> BermSwaption
    BDT --> BondOption
    BDT --> BermSwaption
```

Sources: [financepy/products/equity/equity_american_option.py:57-106](), [financepy/products/bonds/bond_convertible.py:33-266](), [financepy/models/hw_tree.py:166-410](), [financepy/models/hw_tree.py:414-596](), [financepy/models/bk_tree.py:139-362](), [financepy/models/bk_tree.py:366-607](), [financepy/models/bdt_tree.py:94-241](), [financepy/models/bdt_tree.py:246-428]()

### American Equity Options

American options are priced using the CRR binomial tree model, which allows for early exercise at any node in the tree. The `EquityAmericanOption` class leverages the `BlackScholes` implementation with `BlackScholesTypes.CRR_TREE` to price American options.

```python
# Pricing an American option with CRR tree
americanOption = EquityAmericanOption(expiry_dt, strike_price, OptionTypes.AMERICAN_PUT)
model = BlackScholes(volatility, bs_type=BlackScholesTypes.CRR_TREE, num_steps_per_year=100)
value = americanOption.value(value_dt, stock_price, discount_curve, dividend_curve, model)
```

Sources: [financepy/products/equity/equity_american_option.py:24-126](), [financepy/models/black_scholes.py:198-211]()

### Bermudan Swaptions

Bermudan swaptions are priced using interest rate tree models like Hull-White, Black-Karasinski, and Black-Derman-Toy. These models capture the interest rate dynamics and allow for exercise on specified dates.

Key implementation features:
- Construction of interest rate tree
- Incorporation of coupon payments
- Valuation of exercise decisions at eligible exercise dates
- Handling of accrued interest

Sources: [financepy/models/hw_tree.py:414-596](), [financepy/models/bk_tree.py:139-362](), [financepy/models/bdt_tree.py:94-241]()

### Convertible Bonds

Convertible bonds are priced using tree-based models that simulate both the interest rate and the underlying stock price. The `BondConvertible` class uses a tree model to handle the complex features of convertible bonds:

- Conversion option (right to convert to equity)
- Call provision (issuer's right to call the bond)
- Put provision (bondholder's right to put the bond back to the issuer)

The implementation uses a tree approach to model the joint evolution of interest rates and stock prices, allowing for accurate valuation of these complex hybrid securities.

Sources: [financepy/products/bonds/bond_convertible.py:33-266](), [financepy/products/bonds/bond_convertible.py:513-534]()

## Numerical Techniques Used in Tree Models

Tree-based models in FinancePy employ several numerical techniques to enhance performance and accuracy:

### Interpolation

Interpolation is used in various tree models to map values from the tree timeline to actual cashflow dates:

```python
# Example from Hull-White tree
df_flow = _uinterpolate(t_cpn, _df_times, _df_values, interp)
df_tree = _uinterpolate(ttree, _df_times, _df_values, interp)
tree_flows[n] += cpn_flows[i] * 1.0 * df_flow / df_tree
```

Sources: [financepy/models/hw_tree.py:112-113](), [financepy/models/bk_tree.py:174-176](), [financepy/models/bdt_tree.py:129-132]()

### Root-Finding Algorithms

Root-finding algorithms such as Newton-Raphson and secant methods are used to calibrate tree models to market prices:

```python
# Example of Newton-Raphson implementation in BK tree
for _ in range(0, max_iter):
    fval = f(x0, nm, Q, P, dx, dt, N)
    if abs(fval) <= max_error:
        return x0
    fderiv = fprime(x0, nm, Q, P, dx, dt, N)
    step = fval/fderiv
    x0 = x0 - step
```

Sources: [financepy/models/bk_tree.py:111-134](), [financepy/models/bdt_tree.py:64-89]()

### Numba Acceleration

FinancePy extensively uses Numba's `@njit` decorator to accelerate the tree-based calculations:

```python
@njit(fastmath=True, cache=True)
def build_tree_fast(a, sigma, tree_times, num_time_steps, discount_factors):
    """ Fast tree construction using Numba. """
    # Implementation details...
```

This allows for near-C-speed performance in the Python implementation of these numerically intensive algorithms.

Sources: [financepy/models/hw_tree.py:83-161](), [financepy/models/bk_tree.py:44-45](), [financepy/models/bdt_tree.py:37-38]()

## Conclusion

Tree-based models in FinancePy provide powerful tools for pricing a wide range of financial derivatives, particularly those with early exercise features or path-dependent characteristics. The implementation includes several well-known models such as CRR, Hull-White, Black-Karasinski, and Black-Derman-Toy, each designed for specific types of financial instruments.

These models are carefully implemented with numerical optimization techniques like Numba acceleration, efficient interpolation, and robust root-finding algorithms. They integrate seamlessly with FinancePy's overall architecture, providing consistent interfaces for pricing various financial products.

The tree-based approach, while sometimes computationally more intensive than closed-form solutions, offers greater flexibility in handling complex derivative features that analytical models cannot accommodate.

---

# Page: Monte Carlo Models

# Monte Carlo Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/__init.py](financepy/__init.py)
- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/black_scholes_analytic.py](financepy/models/black_scholes_analytic.py)
- [financepy/models/cir_montecarlo.py](financepy/models/cir_montecarlo.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/models/gbm_process_simulator.py](financepy/models/gbm_process_simulator.py)
- [financepy/models/sabr.py](financepy/models/sabr.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [golden_tests/TestFinBondZeroCoupon.py](golden_tests/TestFinBondZeroCoupon.py)
- [notebooks/models/FINGBMPROCESS_generatePaths.ipynb](notebooks/models/FINGBMPROCESS_generatePaths.ipynb)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)

</details>



This page documents the Monte Carlo simulation capabilities in FinancePy, which are used for pricing complex derivatives and modeling stochastic processes. These models are especially valuable for instruments where analytical solutions are unavailable or too complex. For information about Black-Scholes analytical models, see [Black-Scholes and Variants](#4.1).

## Overview of Monte Carlo Methods in FinancePy

Monte Carlo (MC) simulation in FinancePy enables the valuation of complex financial derivatives by simulating thousands of possible future paths for underlying asset prices. The library implements several stochastic processes and numerical techniques to generate these paths and price various derivative securities.

```mermaid
flowchart TD
    subgraph "MC Components"
        GBM["GBM Process Simulator"]
        LSMC["Least Squares MC"]
        CIR["CIR Monte Carlo"]
        Polyfit["Polynomial Fitting"]
    end
    
    subgraph "Integration Points"
        BlackScholes["Black-Scholes Model"]
        Products["Equity Products"]
    end
    
    GBM --> BlackScholes
    LSMC --> BlackScholes
    Polyfit --> LSMC
    BlackScholes --> Products
    CIR --> Products
```

Sources:
- [financepy/models/gbm_process_simulator.py:1-235]()
- [financepy/models/equity_lsmc.py:1-145]()
- [financepy/models/black_scholes.py:1-281]()
- [financepy/models/cir_montecarlo.py:1-348]()

## Core Monte Carlo Components

FinancePy offers several core components for Monte Carlo simulations:

### GBM Process Simulator

The Geometric Brownian Motion (GBM) process simulator forms the backbone of many Monte Carlo simulations in FinancePy. It provides functions to generate sample paths for asset prices under the GBM assumption.

```mermaid
flowchart LR
    subgraph "GBM Process Simulator"
        direction TB
        get_paths_times["get_paths_times()"]
        get_assets_paths_times["get_assets_paths_times()"]
        get_assets_paths["get_assets_paths()"]
    end
    
    input["Input Parameters:
    - num_paths
    - time_steps
    - drift
    - volatility
    - correlation"]
    
    output["Output:
    - Time array
    - Price paths array"]
    
    input --> get_paths_times
    input --> get_assets_paths_times
    input --> get_assets_paths
    
    get_paths_times --> output
    get_assets_paths_times --> output
    get_assets_paths --> output
```

Key features of the GBM simulator:
- Single and multi-asset path generation
- Correlation between assets
- Antithetic variance reduction
- Numba-optimized for performance

The GBM simulator includes three main functions:
1. `get_paths_times`: Simulates a single asset over multiple time steps
2. `get_assets_paths_times`: Simulates multiple assets over multiple time steps
3. `get_assets_paths`: Simulates multiple assets to a single time horizon

Sources:
- [financepy/models/gbm_process_simulator.py:16-63]()
- [financepy/models/gbm_process_simulator.py:64-153]()
- [financepy/models/gbm_process_simulator.py:154-232]()

### Least Squares Monte Carlo (LSMC)

The LSMC implementation enables the pricing of American-style options using the Longstaff-Schwartz method, which combines Monte Carlo simulation with regression to approximate the continuation value at each exercise opportunity.

```mermaid
flowchart TD
    subgraph "LSMC Process"
        GenPaths["Generate Price Paths"]
        CalcPayoff["Calculate Exercise Values"]
        RegPoly["Regression for Continuation Values"]
        OptExer["Determine Optimal Exercise"]
        Price["Calculate Option Price"]
    end
    
    GenPaths --> CalcPayoff
    CalcPayoff --> RegPoly
    RegPoly --> OptExer
    OptExer --> Price

    subgraph "Polynomial Fitting"
        FitTypes["FIT_TYPES Enum:
        - HERMITE_E
        - LAGUERRE
        - HERMITE
        - LEGENDRE
        - CHEBYCHEV
        - POLYNOMIAL"]
    end
    
    FitTypes --> RegPoly
```

The LSMC implementation features:
- Multiple polynomial basis functions (Hermite, Laguerre, etc.)
- Antithetic sampling for variance reduction
- Optional Sobol sequence for improved convergence
- Path-wise optimal stopping time determination

Sources:
- [financepy/models/equity_lsmc.py:7-27]()
- [financepy/models/equity_lsmc.py:32-143]()
- [financepy/utils/polyfit.py:1-69]()

### CIR Monte Carlo

The Cox-Ingersoll-Ross (CIR) model is a mean-reverting process used primarily for interest rate modeling. FinancePy implements Monte Carlo simulation for the CIR process with various numerical schemes.

```mermaid
flowchart TD
    subgraph "CIR Monte Carlo"
        Schemes["Numerical Schemes:
        - EULER
        - LOGNORMAL
        - MILSTEIN
        - KAHLJACKEL
        - EXACT"]
        
        rate_path_mc["rate_path_mc()"]
        zero_price_mc["zero_price_mc()"]
    end
    
    Schemes --> rate_path_mc
    Schemes --> zero_price_mc
    
    Inputs["Inputs:
    - r0 (initial rate)
    - a (mean reversion)
    - b (long-term mean)
    - sigma (volatility)
    - time horizon
    - time step"]
    
    Outputs["Outputs:
    - Interest rate path
    - Zero coupon bond price"]
    
    Inputs --> rate_path_mc
    rate_path_mc --> Outputs
    Inputs --> zero_price_mc
    zero_price_mc --> Outputs
```

Key features of the CIR Monte Carlo implementation:
- Multiple numerical schemes for different accuracy/performance tradeoffs
- Exact sampling option for the CIR process
- Specialized sampling techniques for when the process can hit zero
- Functions for calculating mean and variance of the process

Sources:
- [financepy/models/cir_montecarlo.py:22-27]()
- [financepy/models/cir_montecarlo.py:138-221]()
- [financepy/models/cir_montecarlo.py:238-345]()

## Integration with Black-Scholes Model

The Monte Carlo methods integrate with FinancePy's Black-Scholes model to provide additional pricing approaches beyond analytical solutions.

```mermaid
flowchart TD
    subgraph "BlackScholes Class"
        BS_Types["BlackScholesTypes Enum:
        - ANALYTICAL
        - CRR_TREE
        - BARONE_ADESI
        - LSMC
        - Bjerksund_Stensland
        - FINITE_DIFFERENCE
        - PSOR"]
        
        value_method["value() method"]
    end
    
    Inputs["Inputs:
    - spot price
    - time to expiry
    - strike price
    - risk-free rate
    - dividend yield
    - option type"]
    
    LSMC["LSMC Implementation:
    - equity_lsmc()"]
    
    Outputs["Option Value"]
    
    BS_Types --> value_method
    Inputs --> value_method
    value_method --> LSMC
    LSMC --> Outputs
```

When the LSMC method is selected in the BlackScholes model, the following process occurs:
1. The model constructs the necessary parameters for the Monte Carlo simulation
2. It calls the `equity_lsmc` function with these parameters
3. Paths are generated and the Least Squares method is applied
4. The resulting option value is returned

Sources:
- [financepy/models/black_scholes.py:25-34]()
- [financepy/models/black_scholes.py:148-170]()
- [financepy/models/black_scholes.py:213-234]()

## Application to Financial Products

The Monte Carlo models are applied to various financial products in FinancePy, particularly for complex derivatives where analytical solutions are limited or unavailable.

### American Options

American options can be priced using Monte Carlo methods through the `EquityAmericanOption` class, which leverages the LSMC method when selected in the Black-Scholes model.

```mermaid
flowchart TD
    subgraph "American Option Pricing"
        AmericanOption["EquityAmericanOption"]
        value_method["value() method"]
    end
    
    Inputs["Inputs:
    - value date
    - stock price
    - discount curve
    - dividend curve
    - model (BlackScholes)"]
    
    BlackScholes["BlackScholes model with LSMC"]
    
    Outputs["Option Value"]
    
    Inputs --> AmericanOption
    AmericanOption --> value_method
    value_method --> BlackScholes
    BlackScholes --> Outputs
```

Sources:
- [financepy/products/equity/equity_american_option.py:25-57]()
- [financepy/products/equity/equity_american_option.py:57-107]()

### Asian Options

Asian options with arithmetic averaging can be priced using Monte Carlo simulation through the `EquityAsianOption` class, which implements both geometric approximations and simulation-based methods.

```mermaid
flowchart TD
    subgraph "Asian Option"
        AsianOption["EquityAsianOption"]
        value_method["value() method"]
        
        Approximations["Valuation Methods:
        - GEOMETRIC
        - TURNBULL_WAKEMAN
        - CURRAN"]
        
        MC_Methods["Monte Carlo Methods:
        - _value_mc_numba()
        - _value_mc_fast_numba()
        - _value_mc_fast_cv_numba()"]
    end
    
    Inputs["Inputs:
    - start averaging date
    - expiry date
    - strike price
    - option type"]
    
    Outputs["Option Value"]
    
    Inputs --> AsianOption
    AsianOption --> value_method
    Approximations --> value_method
    value_method --> MC_Methods
    MC_Methods --> Outputs
```

The Asian option pricing includes three Monte Carlo implementations:
1. `_value_mc_numba`: Basic implementation with antithetic variates
2. `_value_mc_fast_numba`: Optimized vectorized implementation
3. `_value_mc_fast_cv_numba`: Implementation with control variates for variance reduction

Sources:
- [financepy/products/equity/equity_asian_option.py:28-32]()
- [financepy/products/equity/equity_asian_option.py:69-153]()
- [financepy/products/equity/equity_asian_option.py:160-248]()
- [financepy/products/equity/equity_asian_option.py:255-370]()

## Performance Optimizations

FinancePy's Monte Carlo implementations emphasize performance through several optimizations:

### Numba Acceleration

The Monte Carlo simulations heavily utilize Numba for just-in-time (JIT) compilation, which provides near-C performance for numerical Python code.

| Component | Numba Optimizations |
|-----------|---------------------|
| GBM Simulator | `@njit` used on all path generation functions |
| LSMC | `@numba.njit` for the main pricing function |
| CIR Monte Carlo | `@njit` with type specifications for performance |
| Polynomial Fitting | Specialized Numba implementations for regression |

### Variance Reduction Techniques

Several variance reduction techniques are implemented to improve the efficiency of the Monte Carlo simulations:

1. **Antithetic Variates**: Used in both GBM and Asian option pricing to reduce variance
2. **Control Variates**: Implemented in Asian option pricing using geometric averaging as a control
3. **Quasi-Monte Carlo**: Optional Sobol sequence for improved convergence in LSMC

Sources:
- [financepy/models/gbm_process_simulator.py:52-59]()
- [financepy/models/equity_lsmc.py:65-67]()
- [financepy/products/equity/equity_asian_option.py:353-370]()

## Usage Example

To use the Monte Carlo models for option pricing, you typically:

1. Create the option object
2. Create a model object with the desired simulation type
3. Call the option's `value()` method with the model

For example, to price an American option using LSMC:

```python
# Create option
americanOption = EquityAmericanOption(expiry_dt, strike_price, OptionTypes.AMERICAN_PUT)

# Create model with LSMC
model = BlackScholes(volatility, bsType=BlackScholesTypes.LSMC, 
                    num_paths=10000, seed=42, 
                    poly_degree=3, fit_type=FIT_TYPES.HERMITE_E)

# Price the option
option_price = americanOption.value(value_dt, stock_price, 
                                   discount_curve, dividend_curve, model)
```

Sources:
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb:257-274]()
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb:608-632]()

## Key Parameters and Configurations

The Monte Carlo models in FinancePy can be configured with various parameters to balance performance and accuracy:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `num_paths` | Number of simulation paths | 10,000-100,000 |
| `num_steps_per_year` | Time discretization | 52 (weekly) |
| `seed` | Random number seed for reproducibility | Any integer |
| `use_sobol` | Whether to use Sobol sequence | `True`/`False` |
| `poly_degree` | Polynomial degree for LSMC | 3-5 |
| `fit_type` | Regression basis function type | `HERMITE_E`, `LAGUERRE`, etc. |

For American options, the LSMC method is typically selected through the Black-Scholes model type, while Asian options have specialized Monte Carlo implementations accessible through their valuation methods.

Sources:
- [financepy/models/black_scholes.py:43-66]()
- [financepy/models/equity_lsmc.py:32-44]()

---

# Page: Volatility Models

# Volatility Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/models/cir_montecarlo.py](financepy/models/cir_montecarlo.py)
- [financepy/models/sabr.py](financepy/models/sabr.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)

</details>



This document provides an in-depth overview of the volatility models implemented in FinancePy for pricing and risk management of financial derivatives. It focuses on the parametric volatility functions, stochastic volatility models (particularly SABR), and volatility surface construction techniques for different asset classes.

For information about curve-building and interest rate modeling, see [Discount Curves](#5.1). For details about option pricing models that use these volatility inputs, see [Black-Scholes and Variants](#4.1).

## Overview of Volatility Models in FinancePy

FinancePy implements a comprehensive suite of volatility models that form a critical component in the pricing and risk management of options and other derivatives. The library adopts a flexible approach where volatility can be represented through various forms:

1. Constant volatility (as in the basic Black-Scholes model)
2. Parametric volatility functions (Clark, Bloomberg, etc.)
3. Stochastic volatility models (SABR)
4. Calibrated volatility surfaces for different asset classes

The choice of volatility model depends on the specific application, asset class, and the market conditions being modeled.

```mermaid
graph TD
    subgraph "Volatility Models in FinancePy"
        ConstVol["Constant Volatility"]
        ParamVol["Parametric Volatility"]
        StochVol["Stochastic Volatility"]
        VolSurf["Volatility Surfaces"]
    end
    
    ParamVol --> Clark["Clark Models"]
    ParamVol --> Bloomberg["Bloomberg Model"]
    ParamVol --> SVI["SVI/SSVI Models"]
    
    StochVol --> SABR["SABR Model"]
    SABR --> SABRFull["Full SABR"]
    SABR --> SABRBeta["Beta Variants"]
    
    VolSurf --> FXVolSurf["FX Vol Surface"]
    VolSurf --> EqVolSurf["Equity Vol Surface"]
    VolSurf --> SwaptionVolSurf["Swaption Vol Surface"]
    
    ConstVol --> PricingMethods["Pricing Methods"]
    ParamVol --> PricingMethods
    StochVol --> PricingMethods
    VolSurf --> PricingMethods
    
    PricingMethods --> OptionPricing["Option Pricing"]
    PricingMethods --> Greeks["Greeks Calculation"]
    PricingMethods --> RiskManagement["Risk Management"]
```

Sources: [financepy/models/sabr.py](), [financepy/market/volatility/fx_vol_surface.py](), [financepy/market/volatility/equity_vol_surface.py](), [financepy/market/volatility/swaption_vol_surface.py]()

## Volatility Functions

FinancePy implements several parametric volatility functions to model volatility smiles and skews observed in options markets. These functions map strikes and other parameters to volatility values, allowing for flexible representation of market dynamics.

### Supported Volatility Function Types

The `VolFuncTypes` enumeration defines the available volatility function types:

| Function Type | Description |
|---------------|-------------|
| CLARK | Clark's model with 3 parameters |
| CLARK5 | Clark's model with 5 parameters |
| SABR | Full SABR model with 4 parameters |
| SABR_BETA_HALF | SABR with fixed β=0.5 |
| SABR_BETA_ONE | SABR with fixed β=1.0 |
| BBG | Bloomberg's volatility function |
| SVI | Stochastic Volatility Inspired |
| SSVI | Surface Stochastic Volatility Inspired |

Each volatility function takes a set of parameters, forward price, strike, and time to expiry as inputs and returns the implied volatility.

```mermaid
graph LR
    subgraph "Volatility Function Inputs"
        Params["Parameters"]
        F["Forward Price (f)"]
        K["Strike Price (k)"]
        T["Time to Expiry (t)"]
    end
    
    subgraph "Volatility Functions"
        VolFunc["vol_function()"]
        Clark["vol_function_clark()"]
        BBG["vol_function_bloomberg()"]
        SABR["vol_function_sabr()"]
        SVI["vol_function_svi()"]
        SSVI["vol_function_ssvi()"]
    end
    
    Params --> VolFunc
    F --> VolFunc
    K --> VolFunc
    T --> VolFunc
    
    VolFunc --> Clark
    VolFunc --> BBG
    VolFunc --> SABR
    VolFunc --> SVI
    VolFunc --> SSVI
    
    subgraph "Output"
        Vol["Implied Volatility"]
    end
    
    Clark --> Vol
    BBG --> Vol
    SABR --> Vol
    SVI --> Vol
    SSVI --> Vol
```

The parametric functions are implemented in a way that allows them to be used both independently and within volatility surface construction methods. The common interface `vol_function()` calls the appropriate specific function based on the chosen model type.

Sources: [financepy/models/volatility_fns.py](), [financepy/models/sabr.py:28-164](), [financepy/market/volatility/fx_vol_surface.py:293-316](), [financepy/market/volatility/equity_vol_surface.py:142-178](), [financepy/market/volatility/swaption_vol_surface.py:194-224]()

## SABR Model

The SABR (Stochastic Alpha, Beta, Rho) model is a stochastic volatility model commonly used in the pricing of interest rate options and FX options. FinancePy provides a comprehensive implementation of the SABR model in the `SABR` class.

### Parameters and Implementation

The SABR model is defined by four parameters:

| Parameter | Description |
|-----------|-------------|
| alpha (α) | Controls the overall level of volatility |
| beta (β) | Exponent on the underlying asset's process (0 for normal, 1 for lognormal) |
| rho (ρ) | Correlation between the underlying and volatility processes |
| nu (ν) | Volatility of volatility |

The implementation includes specialized variants for commonly used beta values:
- `vol_function_sabr`: Full SABR implementation with all parameters
- `vol_function_sabr_beta_one`: SABR with β fixed at 1.0 (lognormal)
- `vol_function_sabr_beta_half`: SABR with β fixed at 0.5 (intermediate)

```mermaid
flowchart TD
    subgraph "SABR Model Structure"
        SABRClass["SABR Class"]
        SABRParams["SABR Parameters"]
        SABRFunctions["SABR Functions"]
    end
    
    SABRParams --> Alpha["alpha (α): Vol level"]
    SABRParams --> Beta["beta (β): Process type"]
    SABRParams --> Rho["rho (ρ): Correlation"]
    SABRParams --> Nu["nu (ν): Vol of vol"]
    
    Beta --> Beta0["β=0: Normal model"]
    Beta --> BetaHalf["β=0.5: Mixed model"]
    Beta --> Beta1["β=1: Lognormal model"]
    
    SABRFunctions --> VolFunc["black_vol(): Implied vol"]
    SABRFunctions --> ValueFunc["value(): Option price"]
    SABRFunctions --> CalibFunc["set_alpha_from_black_vol(): Calibration"]
    
    subgraph "Usage in Pricing"
        ForwardRate["Forward Rate (F)"]
        Strike["Strike (K)"]
        Maturity["Time to Expiry (t)"]
        InputVol["Market Vol (σ)"]
    end
    
    InputVol -- "Calibration" --> CalibFunc
    ForwardRate --> VolFunc
    Strike --> VolFunc
    Maturity --> VolFunc
    
    VolFunc --> BSVol["Black-Scholes Vol (σBS)"]
    
    ForwardRate --> ValueFunc
    Strike --> ValueFunc
    Maturity --> ValueFunc
    BSVol --> ValueFunc
    
    ValueFunc --> OptionPrice["Option Price"]
```

### Calibrating the SABR Model

The `SABR` class provides methods for calibrating the model to market data:

1. `set_alpha_from_black_vol()`: Calibrates the alpha parameter given market implied volatility
2. `set_alpha_from_atm_black_vol()`: Special case for at-the-money options with an analytical solution

These methods allow users to fit the SABR model to market data while fixing the other parameters (beta, rho, nu) based on prior knowledge or market practice.

Sources: [financepy/models/sabr.py:15-312](), [financepy/market/volatility/fx_vol_surface.py:27-30](), [financepy/market/volatility/fx_vol_surface_plus.py:24-30]()

## Volatility Surfaces

FinancePy provides implementations of volatility surfaces for different asset classes, allowing for the interpolation of volatilities across different strikes and maturities. These surfaces are essential for pricing exotic options and for risk management.

### Types of Volatility Surfaces

The library includes three main types of volatility surfaces:

1. **FX Volatility Surfaces**:
   - `FXVolSurface`: Basic FX volatility surface using ATM and 25-delta points
   - `FXVolSurfacePlus`: Enhanced version that also incorporates 10-delta points

2. **Equity Volatility Surface**:
   - `EquityVolSurface`: Constructs a volatility surface for equity options

3. **Swaption Volatility Surface**:
   - `SwaptionVolSurface`: Builds a volatility surface for interest rate swaptions

```mermaid
graph TD
    subgraph "Volatility Surface Classes"
        FXVolSurf["FXVolSurface"]
        FXVolSurfPlus["FXVolSurfacePlus"]
        EqVolSurf["EquityVolSurface"]
        SwaptionVolSurf["SwaptionVolSurface"]
    end
    
    subgraph "Market Data Inputs"
        ATMVols["ATM Volatilities"]
        MS25d["25d Market Strangles"]
        RR25d["25d Risk Reversals"]
        MS10d["10d Market Strangles"]
        RR10d["10d Risk Reversals"]
        StrikeGrid["Strike Grid"]
        VolGrid["Volatility Grid"]
    end
    
    ATMVols --> FXVolSurf
    MS25d --> FXVolSurf
    RR25d --> FXVolSurf
    
    ATMVols --> FXVolSurfPlus
    MS25d --> FXVolSurfPlus
    RR25d --> FXVolSurfPlus
    MS10d --> FXVolSurfPlus
    RR10d --> FXVolSurfPlus
    
    StrikeGrid --> EqVolSurf
    VolGrid --> EqVolSurf
    
    StrikeGrid --> SwaptionVolSurf
    VolGrid --> SwaptionVolSurf
    
    subgraph "Volatility Function Fitting"
        ObjFunc["_obj(): Objective function"]
        Solver["_solve_to_horizon(): Solver"]
        VolFunc["vol_function(): Vol calculation"]
    end
    
    FXVolSurf --> ObjFunc
    FXVolSurfPlus --> ObjFunc
    EqVolSurf --> ObjFunc
    SwaptionVolSurf --> ObjFunc
    
    ObjFunc --> Solver
    Solver --> VolFunc
    
    subgraph "Usage Methods"
        VolFromStrike["vol_from_strike_date(): Get vol by strike"]
        VolFromDelta["vol_from_delta_date(): Get vol by delta"]
    end
    
    FXVolSurf --> VolFromStrike
    FXVolSurfPlus --> VolFromStrike
    FXVolSurfPlus --> VolFromDelta
    EqVolSurf --> VolFromStrike
    EqVolSurf --> VolFromDelta
    SwaptionVolSurf --> VolFromStrike
```

### Surface Construction Process

The volatility surface construction process involves:

1. **Data Input**: Market data specific to the asset class (e.g., ATM, risk reversals, and butterflies for FX)
2. **Calibration**: Fitting parametric volatility functions to the market data at each time slice
3. **Interpolation**: Methods for interpolating between calibrated volatility points

The calibration process typically uses numerical optimizers (Nelder-Mead, conjugate gradient) to find the parameters of the chosen volatility function that best fit the market data at each expiry. Interpolation in the time dimension is then performed in variance space to ensure consistency.

Sources: [financepy/market/volatility/fx_vol_surface.py:45-170](), [financepy/market/volatility/fx_vol_surface_plus.py:60-383](), [financepy/market/volatility/equity_vol_surface.py:53-176](), [financepy/market/volatility/swaption_vol_surface.py:99-125]()

## Application in FX Option Pricing

Volatility models are heavily used in the pricing of FX options. The `FXVanillaOption`, `FXDigitalOption`, and `FXDoubleDigitalOption` classes all rely on volatility inputs for their valuation.

### Implementation in FX Vanilla Options

The `FXVanillaOption` class uses volatility models in its `value()` method to calculate option prices:

```python
def value(self, value_dt, spot_fx_rate, domestic_curve, foreign_curve, model):
    # ... code to set up calculation parameters ...
    
    if isinstance(model, BlackScholes) or isinstance(model, SABR):
        if isinstance(model, BlackScholes):
            volatility = model.volatility
        elif isinstance(model, SABR):
            params_list = np.array([model.alpha, model.beta, model.rho, model.nu])
            volatility = vol_function_sabr(params_list, f0t, k, t_del)
            
        # ... code to calculate option value using the volatility ...
```

```mermaid
graph TD
    subgraph "Option Pricing Process"
        FXOption["FXVanillaOption"]
        ValueMethod["value() method"]
        VolModel["Volatility Model"]
        MarketData["Market Data"]
    end
    
    FXOption --> ValueMethod
    
    subgraph "Market Inputs"
        SpotFX["Spot FX Rate"]
        DomCurve["Domestic Curve"]
        ForCurve["Foreign Curve"]
    end
    
    subgraph "Volatility Models"
        BSModel["BlackScholes"]
        SABRModel["SABR"]
        VolSurf["FXVolSurface"]
    end
    
    SpotFX --> ValueMethod
    DomCurve --> ValueMethod
    ForCurve --> ValueMethod
    
    BSModel --> VolModel
    SABRModel --> VolModel
    VolSurf --> VolModel
    
    VolModel --> ValueMethod
    
    ValueMethod --> OptionPrice["Option Price"]
    ValueMethod --> Greeks["Option Greeks"]
```

### Delta Calculation

The `fast_delta()` function calculates the delta of an FX option for different delta conventions, which is critical for calibrating volatility surfaces:

- Spot delta
- Forward delta
- Premium-adjusted spot delta
- Premium-adjusted forward delta

This function allows for efficient calculation of option sensitivities without the overhead of full object instantiation, which is particularly useful in volatility surface construction.

Sources: [financepy/products/fx/fx_vanilla_option.py:86-107](), [financepy/products/fx/fx_digital_option.py:84-173](), [financepy/products/fx/fx_double_digital_option.py:79-157]()

## Relationship with Discount Curves

Volatility models in FinancePy operate in conjunction with discount curves, which represent the time value of money. The main implementations include:

- `DiscountCurve`: Base class for all discount curves
- `DiscountCurveFlat`: Simple flat curve with a single rate
- `DiscountCurvePWF`: Piecewise flat zero rate curve
- `DiscountCurveZeros`: Curve built from zero rates

These curves provide discount factors essential for option pricing, as they determine the present value of future cash flows.

```mermaid
graph TD
    subgraph "Discount Curves"
        DC["DiscountCurve"]
        DCFlat["DiscountCurveFlat"]
        DCPWF["DiscountCurvePWF"]
        DCZeros["DiscountCurveZeros"]
    end
    
    DC --> DCFlat
    DC --> DCPWF
    DC --> DCZeros
    
    subgraph "Volatility Models & Surfaces"
        VolModel["Volatility Models"]
        FXVolSurf["FXVolSurface"]
        EqVolSurf["EquityVolSurface"]
        SwaptionVolSurf["SwaptionVolSurface"]
    end
    
    DCFlat --> VolModel
    DCPWF --> VolModel
    DCZeros --> VolModel
    
    DC --> FXVolSurf
    DC --> EqVolSurf
    DC --> SwaptionVolSurf
    
    subgraph "Option Pricing"
        FXOption["FX Options"]
        EqOption["Equity Options"]
        IROption["Interest Rate Options"]
    end
    
    FXVolSurf --> FXOption
    EqVolSurf --> EqOption
    SwaptionVolSurf --> IROption
    
    DC --> FXOption
    DC --> EqOption
    DC --> IROption
```

The integration of discount curves and volatility models is particularly evident in option pricing:

1. Discount curves determine the forward rates
2. Forward rates are inputs to volatility models 
3. Volatility models produce implied volatilities
4. Implied volatilities are used to price options

This interconnected system allows for accurate pricing that reflects both interest rate environments and volatility dynamics.

Sources: [financepy/market/curves/discount_curve.py:25-468](), [financepy/market/curves/discount_curve_flat.py:25-122](), [financepy/market/curves/discount_curve_pwf.py:22-157](), [financepy/market/curves/discount_curve_zeros.py:23-133]()

## Conclusion

FinancePy's implementation of volatility models provides a flexible framework for modeling the volatility surface across different asset classes. The library offers:

1. A range of parametric volatility functions (Clark, SABR, SVI, etc.)
2. Stochastic volatility models for more sophisticated modeling
3. Surface construction methods for different market conventions
4. Integration with option pricing and risk management functions

This comprehensive approach allows users to accurately capture market dynamics in option pricing, from simple vanilla options to more complex exotic derivatives.

---

# Page: Market Data

# Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)
- [financepy/products/rates/__init__.py](financepy/products/rates/__init__.py)
- [financepy/utils/calendar.py](financepy/utils/calendar.py)
- [golden_tests/TestFinBondZSpread.py](golden_tests/TestFinBondZSpread.py)
- [golden_tests/TestFinIborBenchmarksReport.py](golden_tests/TestFinIborBenchmarksReport.py)
- [golden_tests/TestFinIborCurveParRateShock.py](golden_tests/TestFinIborCurveParRateShock.py)
- [golden_tests/TestFinIborCurveRiskEngine.py](golden_tests/TestFinIborCurveRiskEngine.py)
- [golden_tests/data/GBP_OIS_20120919.csv](golden_tests/data/GBP_OIS_20120919.csv)
- [golden_tests/helpers.py](golden_tests/helpers.py)
- [unit_tests/test_FinBondZSpread.py](unit_tests/test_FinBondZSpread.py)
- [unit_tests/test_FinIborBenchmarksReport.py](unit_tests/test_FinIborBenchmarksReport.py)
- [unit_tests/test_FinIborCurveRiskEngine.py](unit_tests/test_FinIborCurveRiskEngine.py)

</details>



## Purpose and Scope

This page documents the market data representations in the FinancePy library. Market data in FinancePy refers to the various financial data structures that represent market conditions such as interest rates, volatilities, and other parameters needed for financial instrument valuation. These components are fundamental to the valuation framework, following the equation: VALUATION = PRODUCT + MODEL + MARKET.

For specific information about discount curve implementations, see [Discount Curves](#5.1). For volatility surface implementations, see [Volatility Surfaces](#5.2). For information about other market data representations like yield curves, see [Other Market Data](#5.3).

## Market Data Architecture

The market data components in FinancePy are organized into a hierarchy of specialized classes that represent different market data types. Each market data class is designed to provide the necessary information for pricing specific types of financial instruments.

### Market Data Class Hierarchy

```mermaid
classDiagram
    class "DiscountCurve" {
        +value_dt: Date
        +df(dates): float
        +df_t(times): float
        +zero_rate(dates): float
        +fwd(dates): float
        +fwd_rate(start_dt, end_dt): float
        +bump(bump_size): DiscountCurve
    }
    
    class "DiscountCurveFlat" {
        +flat_rate: float
        +freq_type: FrequencyTypes
        +dc_type: DayCountTypes
    }
    
    class "DiscountCurvePWF" {
        +times: array
        +_zero_dts: list
        +_zero_rates: array
    }
    
    class "DiscountCurveZeros" {
        +zero_dts: list
        +zero_rates: array
        +interpolator: Interpolator
    }
    
    class "VolatilitySurface" {
        +value_dt: Date
        +volatility(strike, expiry_dt): float
    }
    
    class "FXVolSurface" {
        +spot_fx_rate: float
        +currency_pair: str
        +atm_vols: array
        +ms_25_delta_vols: array
        +rr_25_delta_vols: array
    }
    
    class "FXVolSurfacePlus" {
        +ms_10_delta_vols: array
        +rr_10_delta_vols: array
        +alpha: float
    }
    
    class "EquityVolSurface" {
        +stock_price: float
        +strikes: array
        +expiry_dts: list
        +volatility_grid: array
    }
    
    class "SwaptionVolSurface" {
        +expiry_dts: list
        +fwd_swap_rates: array
        +strike_grid: array
        +vol_grid: array
    }
    
    DiscountCurve <|-- DiscountCurveFlat
    DiscountCurve <|-- DiscountCurvePWF
    DiscountCurve <|-- DiscountCurveZeros
    
    VolatilitySurface <|-- FXVolSurface
    FXVolSurface <|-- FXVolSurfacePlus
    VolatilitySurface <|-- EquityVolSurface
    VolatilitySurface <|-- SwaptionVolSurface
```

Sources: 
- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)

### Market Data in the Valuation Framework

Market data forms one of the three critical components in the FinancePy valuation framework:

```mermaid
graph LR
    subgraph "Valuation Framework"
        Product["Financial Product"]
        Model["Pricing Model"]
        Market["Market Data"]
        Valuation["Valuation/Price"]
    end
    
    Product --> Valuation
    Model --> Valuation
    Market --> Valuation
    
    subgraph "Market Data Components"
        Curves["Discount Curves"]
        Surfaces["Volatility Surfaces"]
        Other["Other Market Data"]
    end
    
    Market --- Curves
    Market --- Surfaces
    Market --- Other
```

Sources:
- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)

## Discount Curves

Discount curves are fundamental market data components that represent the time value of money. They are used to calculate the present value of future cash flows by providing discount factors for specific dates.

### Types of Discount Curves

FinancePy implements several types of discount curves:

1. **Base Discount Curve** (`DiscountCurve`): An abstract base class that defines the interface for all discount curves.
2. **Flat Discount Curve** (`DiscountCurveFlat`): A simple curve based on a single zero rate, useful for quick analysis.
3. **Piecewise Flat Discount Curve** (`DiscountCurvePWF`): A curve with piecewise flat zero rates.
4. **Zero Rate Discount Curve** (`DiscountCurveZeros`): A curve constructed from dates and corresponding zero rates.

### Key Methods of Discount Curves

Discount curves provide several key methods for financial calculations:

| Method | Description |
|--------|-------------|
| `df(dates)` | Returns discount factors for given dates |
| `df_t(times)` | Returns discount factors for given times |
| `zero_rate(dates)` | Returns zero rates for given dates |
| `cc_rate(dates)` | Returns continuously compounded rates |
| `fwd(dates)` | Returns forward rates at given dates |
| `fwd_rate(start_dt, date_or_tenor)` | Returns forward rate between two dates |
| `bump(bump_size)` | Returns a new curve with rates bumped by specified amount |
| `survival_prob(date)` | Returns survival probability to specified date |

### Discount Curve Construction

Discount curves can be constructed from various inputs:

```python
# Creating a flat discount curve
flat_curve = DiscountCurveFlat(
    value_dt=Date(1, 1, 2020),
    flat_rate=0.05,  # 5%
    freq_type=FrequencyTypes.CONTINUOUS,
    dc_type=DayCountTypes.ACT_ACT_ISDA
)

# Creating a curve from dates and rates
dates = [Date(1, 1, 2020), Date(1, 1, 2021), Date(1, 1, 2022)]
rates = [0.03, 0.04, 0.045]
zero_curve = DiscountCurveZeros(
    value_dt=dates[0],
    zero_dts=dates,
    zero_rates=rates,
    freq_type=FrequencyTypes.ANNUAL,
    dc_type=DayCountTypes.ACT_365,
    interp_type=InterpTypes.LINEAR_ZERO_RATES
)
```

Sources:
- [financepy/market/curves/discount_curve.py:25-469](financepy/market/curves/discount_curve.py:25-469)
- [financepy/market/curves/discount_curve_flat.py:25-121](financepy/market/curves/discount_curve_flat.py:25-121)
- [financepy/market/curves/discount_curve_pwf.py:22-235](financepy/market/curves/discount_curve_pwf.py:22-235)
- [financepy/market/curves/discount_curve_zeros.py:23-134](financepy/market/curves/discount_curve_zeros.py:23-134)

## Volatility Surfaces

Volatility surfaces represent the volatility of an underlying asset across different strikes and expiry dates. They are essential for pricing options and other derivatives.

### Types of Volatility Surfaces

FinancePy implements various volatility surface classes for different asset classes:

1. **FX Volatility Surface** (`FXVolSurface`): Represents volatility for FX options.
2. **Enhanced FX Volatility Surface** (`FXVolSurfacePlus`): An extended FX volatility surface with additional features.
3. **Equity Volatility Surface** (`EquityVolSurface`): Represents volatility for equity options.
4. **Swaption Volatility Surface** (`SwaptionVolSurface`): Represents volatility for interest rate swaptions.

### Volatility Surface Construction

```mermaid
graph TD
    subgraph "Volatility Surface Construction"
        MD["Market Data Inputs"]
        CALIB["Calibration Process"]
        VS["Volatility Surface"]
        INTERP["Interpolation"]
    end
    
    MD -->|"ATM, RR, MS vols"| CALIB
    CALIB -->|"Calibrated parameters"| VS
    VS -->|"query at any strike/expiry"| INTERP
    
    subgraph "Market Data Inputs (FX Example)"
        ATM["ATM Volatilities"]
        RR["Risk Reversals"]
        MS["Market Strangles"]
        TENORS["Expiry Tenors"]
    end
    
    ATM --> MD
    RR --> MD
    MS --> MD
    TENORS --> MD
    
    subgraph "Volatility Function Types"
        CLARK["CLARK"]
        SABR["SABR"]
        BBG["Bloomberg"]
        SVI["SVI/SSVI"]
    end
    
    CLARK --> CALIB
    SABR --> CALIB
    BBG --> CALIB
    SVI --> CALIB
```

Sources:
- [financepy/market/volatility/fx_vol_surface.py:42-526](financepy/market/volatility/fx_vol_surface.py:42-526)
- [financepy/market/volatility/fx_vol_surface_plus.py:41-534](financepy/market/volatility/fx_vol_surface_plus.py:41-534)
- [financepy/market/volatility/equity_vol_surface.py:41-257](financepy/market/volatility/equity_vol_surface.py:41-257)
- [financepy/market/volatility/swaption_vol_surface.py:41-224](financepy/market/volatility/swaption_vol_surface.py:41-224)

### FX Volatility Surface

The FX volatility surface is constructed from the following market data:

- **ATM Volatilities**: Volatilities for at-the-money options at different tenors
- **Risk Reversals (RR)**: Difference in implied volatility between equidistant OTM call and put
- **Market Strangles (MS)**: Average premium of equidistant OTM call and put

Example of creating an FX volatility surface:

```python
fx_vol_surface = FXVolSurface(
    value_dt=Date(1, 1, 2020),
    spot_fx_rate=1.3000,  # EUR/USD
    currency_pair="EURUSD",
    notional_currency="USD",
    domestic_curve=dom_curve,  # USD curve
    foreign_curve=for_curve,  # EUR curve
    tenors=["1M", "3M", "6M", "1Y", "2Y"],
    atm_vols=[10.0, 11.0, 11.5, 12.0, 12.5],  # percentages
    ms_25_delta_vols=[0.5, 0.6, 0.7, 0.8, 0.9],
    rr_25_delta_vols=[-0.3, -0.4, -0.5, -0.6, -0.7],
    atm_method=FinFXATMMethod.FWD_DELTA_NEUTRAL,
    delta_method=FinFXDeltaMethod.SPOT_DELTA,
    vol_func_type=VolFuncTypes.CLARK
)
```

### Equity Volatility Surface

The equity volatility surface is constructed from market data for different strikes and expiries:

```python
equity_vol_surface = EquityVolSurface(
    value_dt=Date(1, 1, 2020),
    stock_price=100.0,
    discount_curve=discount_curve,
    dividend_curve=dividend_curve,
    expiry_dts=[Date(1, 1, 2021), Date(1, 1, 2022)],
    strikes=np.array([80, 90, 100, 110, 120]),
    volatility_grid=np.array([
        [0.25, 0.23],  # volatilities for strike 80
        [0.22, 0.20],  # for strike 90
        [0.20, 0.18],  # for strike 100 (ATM)
        [0.22, 0.20],  # for strike 110
        [0.25, 0.23]   # for strike 120
    ]),
    vol_func_type=VolFuncTypes.SABR
)
```

### Swaption Volatility Surface

The swaption volatility surface is constructed with strike and volatility grids:

```python
swaption_vol_surface = SwaptionVolSurface(
    value_dt=Date(1, 1, 2020),
    expiry_dts=[Date(1, 1, 2021), Date(1, 1, 2022)],
    fwd_swap_rates=[0.02, 0.025],  # forward swap rates
    strike_grid=np.array([
        [0.01, 0.015],
        [0.02, 0.025],  # ATM strikes
        [0.03, 0.035]
    ]),
    vol_grid=np.array([
        [0.22, 0.20],
        [0.20, 0.18],  # ATM vols
        [0.22, 0.20]
    ]),
    vol_func_type=VolFuncTypes.SABR
)
```

Sources:
- [financepy/market/volatility/fx_vol_surface.py:534-622](financepy/market/volatility/fx_vol_surface.py:534-622)
- [financepy/market/volatility/fx_vol_surface_plus.py:1199-1267](financepy/market/volatility/fx_vol_surface_plus.py:1199-1267)
- [financepy/market/volatility/equity_vol_surface.py:258-458](financepy/market/volatility/equity_vol_surface.py:258-458)
- [financepy/market/volatility/swaption_vol_surface.py:379-434](financepy/market/volatility/swaption_vol_surface.py:379-434)

## Market Data Usage

Market data components are used throughout FinancePy for pricing and risk calculations. Here are some common usage patterns:

### Using Discount Curves for Present Value Calculations

```mermaid
graph TD
    Product["Financial Product"]
    CFs["Future Cash Flows"]
    DFs["Discount Factors"]
    DC["Discount Curve"]
    PV["Present Value"]
    
    Product -->|"generates"| CFs
    CFs -->|"require"| DFs
    DC -->|"provides"| DFs
    CFs -->|"multiplied by"| DFs
    DFs -->|"summed to get"| PV
```

Example of using a discount curve to price a bond:

```python
bond = Bond(
    issue_dt=Date(1, 1, 2020),
    maturity_dt=Date(1, 1, 2025),
    coupon=0.05,
    freq_type=FrequencyTypes.ANNUAL,
    accrual_type=DayCountTypes.ACT_ACT_ISDA
)

# Calculate the clean price
clean_price = bond.clean_price(
    settlement_dt=Date(1, 1, 2021),
    discount_curve=discount_curve
)

# Calculate z-spread
z_spread = bond.z_spread(
    settlement_dt=Date(1, 1, 2021),
    clean_price=98.0,
    discount_curve=discount_curve
)
```

### Using Volatility Surfaces for Option Pricing

```mermaid
graph TD
    Option["Option Product"]
    VS["Volatility Surface"]
    K["Strike"]
    T["Expiry"]
    Vol["Implied Volatility"]
    Model["Option Pricing Model"]
    Price["Option Price"]
    
    Option -->|"has"| K
    Option -->|"has"| T
    K -->|"input to"| VS
    T -->|"input to"| VS
    VS -->|"provides"| Vol
    Vol -->|"input to"| Model
    Model -->|"calculates"| Price
```

Example of using a volatility surface to price an FX option:

```python
fx_option = FXVanillaOption(
    expiry_dt=Date(1, 1, 2021),
    strike_fx_rate=1.35,
    currency_pair="EURUSD",
    option_type=OptionTypes.EUROPEAN_CALL,
    notional=1000000,
    prem_currency="USD"
)

# Get implied volatility from surface
strike = fx_option.strike_fx_rate
expiry_dt = fx_option.expiry_dt
implied_vol = fx_vol_surface.vol_from_strike_date(strike, expiry_dt)

# Create model with implied volatility
model = BlackScholes(implied_vol)

# Price the option
option_value = fx_option.value(
    value_dt=Date(1, 1, 2020),
    spot_fx_rate=1.3000,
    domestic_curve=dom_curve,
    foreign_curve=for_curve,
    model=model
)
```

### Market Data in Risk Calculations

Market data is also crucial for risk calculations and scenario analysis:

```mermaid
graph TD
    MD["Market Data"]
    Bump["Bumped Market Data"]
    BaseVal["Base Valuation"]
    BumpVal["Bumped Valuation"]
    Risk["Risk Measure"]
    
    MD -->|"bump"| Bump
    MD -->|"value with"| BaseVal
    Bump -->|"value with"| BumpVal
    BaseVal -->|"compare"| Risk
    BumpVal -->|"compare"| Risk
```

Example of calculating interest rate sensitivity:

```python
# Original price with base curve
base_price = bond.clean_price(
    settlement_dt=Date(1, 1, 2021),
    discount_curve=discount_curve
)

# Bumped curve (parallel shift of 1 basis point)
bumped_curve = discount_curve.bump(0.0001)  # 1bp = 0.01%

# Price with bumped curve
bumped_price = bond.clean_price(
    settlement_dt=Date(1, 1, 2021),
    discount_curve=bumped_curve
)

# DV01 - Dollar value of 1 basis point
dv01 = bumped_price - base_price
```

Sources:
- [financepy/market/curves/discount_curve.py:384-401](financepy/market/curves/discount_curve.py:384-401)
- [unit_tests/test_FinBondZSpread.py:19-118](unit_tests/test_FinBondZSpread.py:19-118)
- [financepy/products/fx/fx_vanilla_option.py:248-400](financepy/products/fx/fx_vanilla_option.py:248-400)
- [golden_tests/TestFinIborCurveRiskEngine.py:62-81](golden_tests/TestFinIborCurveRiskEngine.py:62-81)
- [golden_tests/TestFinIborBenchmarksReport.py:29-182](golden_tests/TestFinIborBenchmarksReport.py:29-182)

## Conclusion

Market data components form a critical part of the FinancePy valuation framework, providing the necessary representations of market conditions for pricing financial instruments. The library offers a comprehensive set of classes for representing various types of market data, from discount curves to volatility surfaces, with flexible construction methods and interpolation techniques.

These components are designed to be composable with the product and model components to form a complete valuation system according to the equation VALUATION = PRODUCT + MODEL + MARKET.

---

# Page: Discount Curves

# Discount Curves

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)
- [financepy/products/rates/__init__.py](financepy/products/rates/__init__.py)
- [financepy/utils/calendar.py](financepy/utils/calendar.py)
- [golden_tests/TestFinBondZSpread.py](golden_tests/TestFinBondZSpread.py)
- [golden_tests/TestFinIborBenchmarksReport.py](golden_tests/TestFinIborBenchmarksReport.py)
- [golden_tests/TestFinIborCurveParRateShock.py](golden_tests/TestFinIborCurveParRateShock.py)
- [golden_tests/TestFinIborCurveRiskEngine.py](golden_tests/TestFinIborCurveRiskEngine.py)
- [golden_tests/data/GBP_OIS_20120919.csv](golden_tests/data/GBP_OIS_20120919.csv)
- [golden_tests/helpers.py](golden_tests/helpers.py)
- [unit_tests/test_FinBondZSpread.py](unit_tests/test_FinBondZSpread.py)
- [unit_tests/test_FinIborBenchmarksReport.py](unit_tests/test_FinIborBenchmarksReport.py)
- [unit_tests/test_FinIborCurveRiskEngine.py](unit_tests/test_FinIborCurveRiskEngine.py)
- [version.py](version.py)

</details>



Discount curves are fundamental components in financial mathematics that allow for the calculation of present values of future cash flows. In FinancePy, the discount curve implementation enables pricing of various financial instruments through time value of money calculations. This page documents the discount curve system within FinancePy, including its architecture, key functionalities, and integration with other components of the library.

For information about volatility surfaces, see [Volatility Surfaces](#5.2). For information about other market data representations, see [Other Market Data](#5.3).

## Core Concepts

A discount curve represents the time value of money through discount factors. A discount factor is a value between 0 and 1 that, when multiplied by a future cash flow amount, gives the present value of that cash flow. In mathematical terms, if DF(t) is the discount factor for time t, then:

Present Value = Future Value × DF(t)

In FinancePy, discount curves are used extensively in the pricing of fixed income securities, derivatives, and for risk management calculations. The library provides various implementations of discount curves with different construction methods and interpolation techniques.

Sources:
- [financepy/market/curves/discount_curve.py:1-471]()
- [financepy/README.md:1-98]()

## Discount Curve Architecture

The discount curve system is structured around a base `DiscountCurve` class with several specialized implementations. The following diagram illustrates this architecture:

```mermaid
classDiagram
    class "DiscountCurve" {
        +value_dt: Date
        +freq_type: FrequencyTypes
        +dc_type: DayCountTypes
        +_times: array
        +_dfs: array
        +_interp_type: InterpTypes
        +_interpolator: Interpolator
        +zero_rate()
        +cc_rate()
        +swap_rate()
        +df()
        +df_t()
        +survival_prob()
        +fwd()
        +bump()
    }
    class "DiscountCurveFlat" {
        +flat_rate: float
        +bump()
        +df()
    }
    class "DiscountCurvePWF" {
        +_zero_dts: list
        +_zero_rates: array
        +times: array
        +_zero_rate()
    }
    class "DiscountCurveZeros" {
        +_zero_dts: list
        +_zero_rates: array
        +_times: array
        +_zero_rate()
    }
    class "IborSingleCurve" {
        +build_curve()
        +_build_curve_using_1d_solver()
        +_build_curve_using_nd_solver()
    }
    class "BondZeroCurve" {
        +bond_prices: array
        +bond_yields: array
    }
    
    DiscountCurve <|-- DiscountCurveFlat
    DiscountCurve <|-- DiscountCurvePWF
    DiscountCurve <|-- DiscountCurveZeros
    DiscountCurve <|-- IborSingleCurve
    DiscountCurve <|-- BondZeroCurve
```

Sources:
- [financepy/market/curves/discount_curve.py:26-471]()
- [financepy/market/curves/discount_curve_flat.py:1-132]()
- [financepy/market/curves/discount_curve_pwf.py:1-140]()
- [financepy/market/curves/discount_curve_zeros.py:1-23]()

## Base DiscountCurve Class

The `DiscountCurve` class serves as the foundation for all discount curve implementations in FinancePy. It provides core functionality for calculating present values, forward rates, and other financial metrics.

```mermaid
flowchart TB
    subgraph "DiscountCurve Functions"
        init["__init__(value_dt, df_dates, df_values, interp_type)"]
        zr["zero_rate(dts, freq_type, dc_type)"]
        df["df(dt, day_count)"]
        dft["df_t(t)"]
        fwd["fwd(dts)"]
        bump["bump(bump_size)"]
        swap["swap_rate(effective_dt, maturity_dt, freq_type, dc_type)"]
        surv["survival_prob(dt)"]
    end
    
    init --> zr
    init --> df
    init --> dft
    init --> fwd
    init --> bump
    init --> swap
    init --> surv
```

### Key Components of the Base Class

1. **Date and Time Management**
   - The base class handles conversion between dates and time fractions
   - Uses day count conventions to ensure accurate time calculations

2. **Discount Factor Calculation**
   - Core method `df(dt)` returns discount factors for specified dates
   - Method `df_t(t)` provides discount factors for time values directly

3. **Zero Rate Calculations**
   - Convert between discount factors and zero rates
   - Support for different compounding frequencies

4. **Forward Rates**
   - Calculate implied forward rates between dates
   - Essential for pricing forward-starting instruments

5. **Interpolation**
   - Various interpolation methods are supported (flat forward rates, linear zero rates, etc.)
   - Interpolation is managed through the Interpolator class

Sources:
- [financepy/market/curves/discount_curve.py:32-471]()

## Types of Discount Curves

FinancePy provides several implementations of discount curves, each with specific characteristics and use cases:

### 1. Flat Discount Curve (`DiscountCurveFlat`)

A simple discount curve based on a single zero rate with a specified compounding method. The curve is assumed to be flat across all maturities.

- **Use case**: Quick analysis when limited information is available
- **Construction**: Requires only a valuation date and a flat rate
- **Example**: `DiscountCurveFlat(Date(1, 1, 2020), 0.05)` creates a flat 5% curve

### 2. Piecewise Flat Forward Rate Curve (`DiscountCurvePWF`)

A discount curve where the zero rates are piecewise flat between specified dates.

- **Use case**: When market data is available at specific tenors
- **Construction**: Created from a list of dates and corresponding zero rates
- **Interpolation**: Uses flat forward rates between dates

### 3. Zero Rates Discount Curve (`DiscountCurveZeros`)

A discount curve calculated from a set of dates and zero rates with specific compounding frequency.

- **Use case**: Building curves from observed or quoted market rates
- **Construction**: Takes dates and zero rates as inputs
- **Interpolation**: Allows various interpolation methods in the zero rate space

### 4. Market-Based Curves

Several specialized curve types build on the DiscountCurve base class to create curves from market instruments:

- **IborSingleCurve**: Built from money market instruments like deposits, FRAs, and swaps
- **BondZeroCurve**: Constructed from bond prices or yields

Sources:
- [financepy/market/curves/discount_curve_flat.py:1-132]()
- [financepy/market/curves/discount_curve_pwf.py:1-140]()
- [financepy/market/curves/discount_curve_zeros.py:1-23]()

## Creating and Using Discount Curves

### Initialization

Discount curves can be initialized in several ways depending on the available market data:

1. **From Discount Factors**:
```python
curve = DiscountCurve(value_dt, df_dates, df_values, interp_type)
```

2. **From a Flat Rate**:
```python
curve = DiscountCurveFlat(value_dt, flat_rate, freq_type, dc_type)
```

3. **From Zero Rates**:
```python
curve = DiscountCurveZeros(value_dt, zero_dts, zero_rates, freq_type, day_count_type)
```

4. **From Market Instruments**:
```python
curve = IborSingleCurve(value_dt, depos, fras, swaps, interp_type)
```

### Key Methods and Usage

The following diagram shows the typical workflow for using discount curves in financial calculations:

```mermaid
flowchart LR
    A["Create Curve"] --> B["Extract Discount Factors"]
    A --> C["Calculate Zero Rates"]
    A --> D["Calculate Forward Rates"]
    B --> E["Price Fixed Cash Flows"]
    C --> F["Calculate Bond Yields"]
    D --> G["Price Forward Instruments"]
    E --> H["Value Financial Products"]
    F --> H
    G --> H
```

Examples of key method usage:

1. **Discount Factors**:
   ```python
   # Get discount factor for a future date
   df = curve.df(future_date)
   
   # Get discount factor for a time in years
   df_t = curve.df_t(time_in_years)
   ```

2. **Zero Rates**:
   ```python
   # Get continuously compounded zero rate
   cc_rate = curve.cc_rate(date)
   
   # Get zero rate with specific compounding
   zero_rate = curve.zero_rate(date, freq_type, dc_type)
   ```

3. **Forward Rates**:
   ```python
   # Calculate forward rate between dates
   fwd_rate = curve.fwd_rate(start_date, end_date)
   ```

4. **Curve Modification**:
   ```python
   # Create parallel shifted curve
   bumped_curve = curve.bump(0.0001)  # Bump by 1bp
   ```

Sources:
- [financepy/market/curves/discount_curve.py:177-448]()
- [unit_tests/test_FinBondZSpread.py:25-65]()
- [golden_tests/TestFinBondZSpread.py:1-31]()

## Curve Mathematics

The following table summarizes the key mathematical relationships in discount curve calculations:

| Function | Formula | Description |
|----------|---------|-------------|
| Discount Factor | $DF(t) = e^{-r \times t}$ | For continuously compounded rates |
| | $DF(t) = \frac{1}{(1 + r)^t}$ | For annually compounded rates |
| | $DF(t) = \frac{1}{(1 + \frac{r}{f})^{f \times t}}$ | For rates with frequency f |
| Zero Rate (Continuous) | $r = -\frac{\ln(DF(t))}{t}$ | From discount factor to zero rate |
| Zero Rate (Discrete) | $r = f \times ((DF(t))^{-\frac{1}{f \times t}} - 1)$ | With frequency f |
| Forward Rate | $F(t_1, t_2) = \frac{DF(t_1)}{DF(t_2)} - 1$ | Over year fraction (t₂-t₁) |

### Interpolation Methods

FinancePy provides several interpolation methods for discount curves:

1. **Flat Forward Rates** (default)
   - Forward rates are constant between adjacent points
   - Preserves no-arbitrage properties

2. **Linear Zero Rates**
   - Zero rates vary linearly between points
   - Simple but can introduce arbitrage opportunities

3. **Linear Forward Rates**
   - Forward rates vary linearly between points

4. **Cubic Spline on Zero Rates**
   - Smooth interpolation in the zero rate space
   - Provides continuous first and second derivatives

Sources:
- [financepy/market/curves/discount_curve.py:87-176]()
- [financepy/market/curves/interpolator.py]()

## Integration with Financial Products

Discount curves are central to pricing and risk management across various financial products in FinancePy:

```mermaid
flowchart TB
    subgraph "Discount Curve"
        DC["DiscountCurve"]
    end
    
    subgraph "Fixed Income Products"
        Bonds["Bonds"]
        Swaps["Swaps"]
        FRAs["FRAs"]
    end
    
    subgraph "Derivatives"
        Options["Options"]
        Swaptions["Swaptions"]
        CDS["Credit Default Swaps"]
    end
    
    subgraph "Risk Metrics"
        ZSpread["Z-Spread"]
        OAS["Option-Adjusted Spread"]
        PVBPs["PVBP/DV01"]
    end
    
    DC --> Bonds
    DC --> Swaps
    DC --> FRAs
    DC --> Options
    DC --> Swaptions
    DC --> CDS
    DC --> ZSpread
    DC --> OAS
    DC --> PVBPs
```

### Bond Pricing and Analysis

Discount curves are essential for bond pricing, yield calculation, and spread analysis:

1. **Dirty Price Calculation**:
   ```python
   dirty_price = bond.dirty_price_from_discount_curve(settlement_date, discount_curve)
   ```

2. **Z-Spread Calculation**:
   ```python
   z_spread = bond.z_spread(settlement_date, clean_price, discount_curve)
   ```

3. **Option-Adjusted Spread**:
   ```python
   oas = bond.option_adjusted_spread(settlement_date, clean_price, discount_curve)
   ```

### Derivatives Pricing

Discount curves provide the risk-free discounting needed for derivatives pricing:

1. **FX Option Valuation**:
   ```python
   option_value = fx_option.value(value_date, spot_fx_rate, domestic_curve, foreign_curve, model)
   ```

2. **Interest Rate Swaps**:
   ```python
   swap_value = swap.value(valuation_date, discount_curve, index_curve)
   ```

3. **Credit Derivatives**:
   ```python
   cds_value = cds.value(valuation_date, discount_curve, survival_curve, recovery_rate)
   ```

Sources:
- [financepy/products/bonds/bond.py:627-672]()
- [financepy/products/fx/fx_vanilla_option.py:247-302]()

## Risk Management Applications

Discount curves are foundational for various risk management calculations:

### Curve Risk Analysis

Discount curves enable sensitivity analysis through curve bumping:

```python
# Create a parallel shifted curve
bumped_curve = discount_curve.bump(0.0001)  # Shift by 1 basis point

# Calculate price change due to the shift
base_price = instrument.value(valuation_date, discount_curve)
bumped_price = instrument.value(valuation_date, bumped_curve)
dv01 = bumped_price - base_price  # Dollar value of a basis point
```

### Curve Construction and Calibration

Curves can be constructed and calibrated to market instruments:

```python
# Build a curve from market instruments
curve = IborSingleCurve(valuation_date, deposits, fras, swaps, interpolation_type)

# Generate a report of the calibration
benchmarks_report = ibor_benchmarks_report(curve)
```

Sources:
- [golden_tests/TestFinIborCurveRiskEngine.py:1-60]()
- [unit_tests/test_FinIborBenchmarksReport.py:1-35]()

## Common Implementation Patterns

When working with discount curves in FinancePy, several common patterns emerge:

1. **Creation of a base discount curve**:
   ```python
   # Create a flat discount curve
   valuation_date = Date(1, 1, 2022)
   discount_curve = DiscountCurveFlat(valuation_date, 0.05)
   ```

2. **Market-calibrated curve construction**:
   ```python
   # Build a curve from market instruments
   curve = IborSingleCurve(
       valuation_date,
       deposits,
       fras,
       swaps,
       InterpTypes.FLAT_FWD_RATES
   )
   ```

3. **Curve transformation for analysis**:
   ```python
   # Create a bumped curve for sensitivity analysis
   bump_size = 0.0001  # 1 basis point
   bumped_curve = curve.bump(bump_size)
   ```

4. **Integration with pricing models**:
   ```python
   # Value an instrument using the curve
   value = instrument.value(valuation_date, curve)
   ```

Sources:
- [golden_tests/TestFinIborCurveParRateShock.py:85-93]()
- [unit_tests/test_FinBondZSpread.py:25-31]()

## Conclusion

Discount curves form the backbone of financial mathematics within FinancePy. They provide the essential time value of money calculations required for pricing and risk management across a wide range of financial instruments. The flexible architecture of the discount curve system allows for multiple curve types and interpolation methods, enabling users to select the most appropriate approach for their specific requirements.

The integration of discount curves with other components of FinancePy, such as financial products and risk management tools, creates a powerful framework for financial analysis. Whether constructing simple flat curves for quick analysis or building complex market-calibrated curves for precise pricing, the discount curve system provides the necessary functionality for modern financial applications.

Sources:
- [financepy/market/curves/discount_curve.py:1-471]()
- [financepy/README.md:67-78]()

---

# Page: Volatility Surfaces

# Volatility Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/models/cir_montecarlo.py](financepy/models/cir_montecarlo.py)
- [financepy/models/sabr.py](financepy/models/sabr.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)

</details>



This document describes the volatility surface implementations in FinancePy. Volatility surfaces are mathematical representations of option implied volatilities across different strike prices and maturities. They are crucial for pricing and risk management of derivatives, providing a market-consistent way to capture volatility smile and term structure effects.

For information about related components such as discount curves, see [Discount Curves](#5.1). For details about various pricing models that use volatility surfaces, see [Black-Scholes and Variants](#4.1) and [Volatility Models](#4.5).

## Overview of Volatility Surfaces in FinancePy

FinancePy implements three main types of volatility surfaces:

1. **FX Volatility Surfaces**: For foreign exchange options
2. **Equity Volatility Surfaces**: For equity options
3. **Swaption Volatility Surfaces**: For interest rate options

Each implementation handles market-specific conventions while sharing a common architectural approach to volatility surface construction and interpolation.

```mermaid
graph TD
    subgraph "Volatility Surface Components"
        VolSurface[("Volatility<br>Surfaces")]
        FXVol["FX Volatility<br>Surfaces"]
        EquityVol["Equity Volatility<br>Surfaces"]
        SwaptionVol["Swaption Volatility<br>Surfaces"]
        VolFuncs["Volatility<br>Functions"]
        
        VolSurface --> FXVol
        VolSurface --> EquityVol
        VolSurface --> SwaptionVol
        VolSurface --> VolFuncs
    end
    
    subgraph "Common Features"
        CalibMethod["Calibration<br>Methods"]
        VolInterp["Volatility<br>Interpolation"]
        VolParam["Volatility<br>Parameterization"]
        
        CalibMethod --> VolSurface
        VolInterp --> VolSurface
        VolParam --> VolSurface
    end
    
    subgraph "Market Inputs"
        MarketQuotes["Market<br>Quotes"]
        MarketConv["Market<br>Conventions"]
        
        MarketQuotes --> CalibMethod
        MarketConv --> CalibMethod
    end
    
    subgraph "Consumers"
        OptionPricing["Option<br>Pricing Models"]
        RiskMgmt["Risk<br>Management"]
        
        VolSurface --> OptionPricing
        VolSurface --> RiskMgmt
    end
```

Sources: 
[financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
[financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
[financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
[financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)

## Core Architecture

Volatility surfaces in FinancePy follow a consistent design pattern across different asset classes. They are typically constructed by calibrating a parametric volatility function to market quotes at various strikes and expiries, then providing interpolation for arbitrary strikes and maturities.

```mermaid
classDiagram
    class VolatilitySurface {
        +value_dt: Date
        +build_vol_surface()
        +volatility()
    }
    
    class FXVolSurface {
        +spot_fx_rate: float
        +currency_pair: str
        +atm_vols: array
        +ms_25_delta_vols: array
        +rr_25_delta_vols: array
        +delta_method: FinFXDeltaMethod
        +vol_func_type: VolFuncTypes
        +volatility()
        +build_vol_surface()
    }
    
    class FXVolSurfacePlus {
        +ms_10_delta_vols: array
        +rr_10_delta_vols: array
        +alpha: float
    }
    
    class EquityVolSurface {
        +stock_price: float
        +discount_curve: DiscountCurve
        +dividend_curve: DiscountCurve
        +strikes: array
        +volatility_grid: array
        +vol_func_type: VolFuncTypes
        +vol_from_strike_date()
        +vol_from_delta_date()
    }
    
    class SwaptionVolSurface {
        +fwd_swap_rates: array
        +strike_grid: array
        +vol_grid: array
        +vol_func_type: VolFuncTypes
        +vol_from_strike_dt()
    }
    
    class VolFuncTypes {
        +CLARK
        +SABR
        +SABR_BETA_ONE
        +SABR_BETA_HALF
        +BBG
        +CLARK5
        +SVI
        +SSVI
    }
    
    VolatilitySurface <|-- FXVolSurface
    VolatilitySurface <|-- EquityVolSurface
    VolatilitySurface <|-- SwaptionVolSurface
    FXVolSurface <|-- FXVolSurfacePlus
```

Sources:
[financepy/market/volatility/fx_vol_surface.py:527-622](financepy/market/volatility/fx_vol_surface.py:527-622)
[financepy/market/volatility/fx_vol_surface_plus.py:1201-1304](financepy/market/volatility/fx_vol_surface_plus.py:1201-1304)
[financepy/market/volatility/equity_vol_surface.py:257-307](financepy/market/volatility/equity_vol_surface.py:257-307)
[financepy/market/volatility/swaption_vol_surface.py:379-433](financepy/market/volatility/swaption_vol_surface.py:379-433)

## Volatility Functions

FinancePy implements several parametric volatility functions that can be used to represent the volatility smile. These are defined in the `VolFuncTypes` enum and include:

1. **CLARK**: A cubic function in delta, good for basic smile modeling
2. **CLARK5**: A fifth-order extension of the CLARK model for more flexibility
3. **SABR**: The Stochastic Alpha Beta Rho model, widely used in the industry
4. **SABR_BETA_ONE**: SABR with beta fixed at 1.0 (lognormal underlying)
5. **SABR_BETA_HALF**: SABR with beta fixed at 0.5
6. **BBG**: The Bloomberg parameterization
7. **SVI**: The Stochastic Volatility Inspired model
8. **SSVI**: The Surface Stochastic Volatility Inspired model

The `vol_function` implementations in each volatility surface class provide the mapping from these parametric functions to actual volatility values.

```mermaid
graph TD
    subgraph "Volatility Function Flow"
        MktData["Market Data<br>(Strikes, Tenors, Vols)"]
        CalibObj["Optimization<br>Objective Function"]
        SolverAlgo["Numerical Solver<br>(Nelder-Mead, CG)"]
        VolFunc["Volatility Function<br>(SABR, CLARK, etc.)"]
        Params["Calibrated<br>Parameters"]
        Surface["Full Volatility<br>Surface"]
        
        MktData --> CalibObj
        CalibObj --> SolverAlgo
        VolFunc --> CalibObj
        SolverAlgo --> Params
        Params --> VolFunc
        VolFunc --> Surface
        MktData --> Surface
    end
```

Sources:
[financepy/market/volatility/fx_vol_surface.py:293-316](financepy/market/volatility/fx_vol_surface.py:293-316)
[financepy/market/volatility/fx_vol_surface_plus.py:947-982](financepy/market/volatility/fx_vol_surface_plus.py:947-982)
[financepy/market/volatility/equity_vol_surface.py:149-178](financepy/market/volatility/equity_vol_surface.py:149-178)
[financepy/market/volatility/swaption_vol_surface.py:194-223](financepy/market/volatility/swaption_vol_surface.py:194-223)
[financepy/models/sabr.py:27-165](financepy/models/sabr.py:27-165)

## FX Volatility Surfaces

FinancePy provides two implementations for FX volatility surfaces:

1. `FXVolSurface`: Standard implementation calibrated to ATM, 25-delta risk reversals, and 25-delta market strangles
2. `FXVolSurfacePlus`: Enhanced implementation that can also incorporate 10-delta quotes and provides more flexibility

### Market Conventions

FX volatility surfaces support different market conventions:

| Convention Type | Options | Description |
|-----------------|---------|-------------|
| ATM Method | SPOT, FWD, FWD_DELTA_NEUTRAL, FWD_DELTA_NEUTRAL_PREM_ADJ | Defines how At-The-Money is determined |
| Delta Method | SPOT_DELTA, FORWARD_DELTA, SPOT_DELTA_PREM_ADJ, FORWARD_DELTA_PREM_ADJ | Defines how delta is calculated |

### Calibration Process

The FX volatility surface is built by:

1. Converting market quotes (ATM, RR, MS) into a grid of implied strikes and volatilities
2. Solving for the parameters of the selected volatility function (e.g., CLARK, SABR)
3. Creating a continuous volatility surface using these parameters

```mermaid
sequenceDiagram
    participant User
    participant FXVolSurface
    participant Optimizer
    participant VolFunction

    User->>FXVolSurface: Create(value_dt, spot_fx_rate, tenors, atm_vols, rr_vols, ms_vols)
    activate FXVolSurface
    FXVolSurface->>FXVolSurface: build_vol_surface()
    
    loop for each tenor
        FXVolSurface->>FXVolSurface: Calculate strike grid
        FXVolSurface->>Optimizer: solve_to_horizon_fast(params)
        activate Optimizer
        
        loop optimization
            Optimizer->>VolFunction: vol_function(params, f, k, t)
            VolFunction-->>Optimizer: Return vol
            Optimizer->>Optimizer: Evaluate obj_fast
        end
        
        Optimizer-->>FXVolSurface: Return optimal parameters
        deactivate Optimizer
        
        FXVolSurface->>FXVolSurface: Store calibrated parameters
    end
    
    FXVolSurface-->>User: Return calibrated surface
    deactivate FXVolSurface
    
    User->>FXVolSurface: volatility(K, expiry_dt)
    activate FXVolSurface
    FXVolSurface->>VolFunction: vol_function(params, f, k, t)
    VolFunction-->>FXVolSurface: Return interpolated vol
    FXVolSurface-->>User: Return volatility
    deactivate FXVolSurface
```

Sources:
[financepy/market/volatility/fx_vol_surface.py:527-622](financepy/market/volatility/fx_vol_surface.py:527-622)
[financepy/market/volatility/fx_vol_surface.py:699-696](financepy/market/volatility/fx_vol_surface.py:699-696)
[financepy/market/volatility/fx_vol_surface_plus.py:1201-1304](financepy/market/volatility/fx_vol_surface_plus.py:1201-1304)
[financepy/market/volatility/fx_vol_surface_plus.py:596-934](financepy/market/volatility/fx_vol_surface_plus.py:596-934)

## Equity Volatility Surfaces

The `EquityVolSurface` class provides a volatility surface implementation for equity options. Unlike FX options, which are quoted in terms of delta, equity options are typically quoted directly in terms of strike prices.

### Key Components

1. **Inputs**: 
   - Spot stock price
   - Discount curve (for domestic currency rates)
   - Dividend curve (for equity dividend yields)
   - Expiry dates
   - Strike prices
   - Volatility grid (market volatilities for each strike and expiry)

2. **Functionality**:
   - Calibration to market volatilities at grid points
   - Interpolation for arbitrary strikes and expiry dates
   - Conversion between strikes and deltas

### Usage Example Structure

```mermaid
graph TD
    subgraph "Equity Volatility Surface Construction"
        MarketData["Market Data<br>(Stock Price, Strikes,<br>Expiries, Vol Grid)"]
        DiscountCurve["Discount<br>Curve"]
        DividendCurve["Dividend<br>Curve"]
        
        EqVolSurface["EquityVolSurface"]
        
        BuildSurface["build_vol_surface()"]
        
        VolInterp["vol_from_strike_date()"]
        DeltaInterp["vol_from_delta_date()"]
        
        MarketData --> EqVolSurface
        DiscountCurve --> EqVolSurface
        DividendCurve --> EqVolSurface
        
        EqVolSurface --> BuildSurface
        BuildSurface --> VolInterp
        BuildSurface --> DeltaInterp
    end
    
    subgraph "Applications"
        OptionPricing["Option<br>Pricing"]
        VolInterp --> OptionPricing
        DeltaInterp --> OptionPricing
    end
```

Sources:
[financepy/market/volatility/equity_vol_surface.py:257-307](financepy/market/volatility/equity_vol_surface.py:257-307)
[financepy/market/volatility/equity_vol_surface.py:311-394](financepy/market/volatility/equity_vol_surface.py:311-394)
[financepy/market/volatility/equity_vol_surface.py:492-607](financepy/market/volatility/equity_vol_surface.py:492-607)
[financepy/market/volatility/equity_vol_surface.py:611-691](financepy/market/volatility/equity_vol_surface.py:611-691)

## Swaption Volatility Surfaces

The `SwaptionVolSurface` class models volatility surfaces for interest rate swaptions. It follows a similar design pattern to the equity and FX volatility surfaces but with adaptations specific to interest rate derivatives.

### Key Components

1. **Inputs**:
   - Value date
   - Expiry dates
   - Forward swap rates
   - Strike grid
   - Volatility grid

2. **Functionality**:
   - Calibration to market volatilities
   - Interpolation for arbitrary strikes and expiry dates

### Structure

```mermaid
graph TD
    subgraph "Swaption Volatility Surface"
        MarketData["Market Data<br>(Swap Rates, Strikes,<br>Expiries, Vol Grid)"]
        
        SwaptionVolSurface["SwaptionVolSurface"]
        
        BuildSurface["_build_vol_surface()"]
        SolveHorizon["_solve_to_horizon()"]
        
        VolFunction["vol_function()"]
        VolInterp["vol_from_strike_dt()"]
        
        MarketData --> SwaptionVolSurface
        SwaptionVolSurface --> BuildSurface
        BuildSurface --> SolveHorizon
        SolveHorizon --> VolFunction
        BuildSurface --> VolInterp
        VolFunction --> VolInterp
    end
    
    subgraph "Applications"
        SwaptionPricing["Swaption<br>Pricing"]
        StructuredProducts["Structured<br>Products"]
        
        VolInterp --> SwaptionPricing
        VolInterp --> StructuredProducts
    end
```

Sources:
[financepy/market/volatility/swaption_vol_surface.py:379-433](financepy/market/volatility/swaption_vol_surface.py:379-433)
[financepy/market/volatility/swaption_vol_surface.py:445-516](financepy/market/volatility/swaption_vol_surface.py:445-516)
[financepy/market/volatility/swaption_vol_surface.py:133-183](financepy/market/volatility/swaption_vol_surface.py:133-183)
[financepy/market/volatility/swaption_vol_surface.py:194-223](financepy/market/volatility/swaption_vol_surface.py:194-223)

## Surface Calibration

The calibration of volatility surfaces is a key feature in FinancePy. The process involves finding the parameters of a volatility function that best fit the market quotes at specified points.

### Calibration Methods

FinancePy supports several numerical optimization methods for calibration:

| Method | Implementation | Description |
|--------|---------------|-------------|
| NELDER_MEAD | SciPy | Standard Nelder-Mead simplex algorithm |
| NELDER_MEAD_NUMBA | Numba-accelerated | Faster implementation of Nelder-Mead |
| CONJUGATE_GRADIENT | SciPy | Conjugate gradient method |

### Objective Function

For each volatility surface type, an objective function is defined that measures the difference between market volatilities and the parameterized volatility function. This function is minimized during calibration.

```mermaid
flowchart TD
    subgraph "Calibration Process"
        init["Initialize Parameters"]
        obj["Define Objective Function<br>_obj() or obj_fast()"]
        solve["Solve using Numerical Optimizer<br>_solve_to_horizon()"]
        params["Calibrated Parameters"]
        evaluate["Evaluate Surface Quality"]
        
        init --> obj
        obj --> solve
        solve --> params
        params --> evaluate
        evaluate -->|If needed| init
    end
    
    subgraph "Optimization Methods"
        nm["Nelder-Mead"]
        nmn["Nelder-Mead Numba"]
        cg["Conjugate Gradient"]
        
        solve --> nm
        solve --> nmn
        solve --> cg
    end
    
    subgraph "Volatility Functions"
        clark["CLARK Functions"]
        sabr["SABR Functions"]
        svi["SVI Functions"]
        
        obj --> clark
        obj --> sabr
        obj --> svi
    end
```

Sources:
[financepy/market/volatility/fx_vol_surface.py:71-169](financepy/market/volatility/fx_vol_surface.py:71-169)
[financepy/market/volatility/fx_vol_surface.py:177-282](financepy/market/volatility/fx_vol_surface.py:177-282)
[financepy/market/volatility/fx_vol_surface_plus.py:115-349](financepy/market/volatility/fx_vol_surface_plus.py:115-349)
[financepy/market/volatility/fx_vol_surface_plus.py:596-934](financepy/market/volatility/fx_vol_surface_plus.py:596-934)
[financepy/market/volatility/equity_vol_surface.py:54-81](financepy/market/volatility/equity_vol_surface.py:54-81)
[financepy/market/volatility/equity_vol_surface.py:89-138](financepy/market/volatility/equity_vol_surface.py:89-138)
[financepy/market/volatility/swaption_vol_surface.py:99-125](financepy/market/volatility/swaption_vol_surface.py:99-125)
[financepy/market/volatility/swaption_vol_surface.py:133-183](financepy/market/volatility/swaption_vol_surface.py:133-183)

## SABR Model Implementation

The SABR (Stochastic Alpha Beta Rho) model is one of the most widely used volatility models in FinancePy. It's a stochastic volatility model with parameters:

- **Alpha (α)**: Controls the overall level of volatility
- **Beta (β)**: Controls the forward price dependency (0 = normal, 1 = lognormal)
- **Rho (ρ)**: Correlation between forward and volatility processes
- **Nu (ν)**: Volatility of volatility

The `vol_function_sabr` function implements the Hagan et al. (2002) approximation formula for the SABR implied volatility:

```mermaid
graph TD
    subgraph "SABR Model Implementation"
        SABRClass["SABR Class"]
        SABRParams["SABR Parameters<br>(alpha, beta, rho, nu)"]
        
        BlackVol["black_vol()<br>Returns Black-Scholes<br>Equivalent Volatility"]
        VolFunction["vol_function_sabr()<br>Hagan Formula Implementation"]
        
        SABRParams --> SABRClass
        SABRClass --> BlackVol
        BlackVol --> VolFunction
        
        SABRClass --> SetAlpha["set_alpha_from_black_vol()<br>Calibrates alpha to market vol"]
        SABRClass --> SetAlphaATM["set_alpha_from_atm_black_vol()<br>Analytic solution for ATM"]
    end
    
    subgraph "SABR Variants"
        SABR_BETA_ONE["SABR Beta=1<br>(Lognormal)"]
        SABR_BETA_HALF["SABR Beta=0.5<br>(Mix of Normal/Lognormal)"]
        
        SABRClass --> SABR_BETA_ONE
        SABRClass --> SABR_BETA_HALF
    end
```

Sources:
[financepy/models/sabr.py:159-206](financepy/models/sabr.py:159-206)
[financepy/models/sabr.py:27-65](financepy/models/sabr.py:27-65)
[financepy/models/sabr.py:70-111](financepy/models/sabr.py:70-111)
[financepy/models/sabr.py:116-154](financepy/models/sabr.py:116-154)
[financepy/models/sabr.py:246-300](financepy/models/sabr.py:246-300)

## Integration with Option Pricing

Volatility surfaces are a critical input for option pricing models. In FinancePy, they are used across various option types:

### FX Options

FX option classes like `FXVanillaOption`, `FXDigitalOption`, and `FXDoubleDigitalOption` take volatility as an input, which can be sourced from an `FXVolSurface` or `FXVolSurfacePlus`.

```mermaid
graph TD
    subgraph "FX Option Pricing Process"
        FXVolSurface["FXVolSurface"]
        BlackScholes["BlackScholes Model"]
        SABR["SABR Model"]
        
        Strike["Option Strike"]
        Expiry["Option Expiry"]
        
        FXVolSurface --> volatility["Interpolated<br>Volatility"]
        Strike --> volatility
        Expiry --> volatility
        
        volatility --> BlackScholes
        volatility --> SABR
        
        BlackScholes --> FXOption["FXVanillaOption.value()"]
        SABR --> FXOption
        
        FXOption --> OptionPrice["Option Price"]
        FXOption --> Greeks["Option Greeks<br>(Delta, Vega, etc.)"]
    end
```

Sources:
[financepy/products/fx/fx_vanilla_option.py:176-401](financepy/products/fx/fx_vanilla_option.py:176-401)
[financepy/products/fx/fx_digital_option.py:24-173](financepy/products/fx/fx_digital_option.py:24-173)
[financepy/products/fx/fx_double_digital_option.py:22-157](financepy/products/fx/fx_double_digital_option.py:22-157)

## Conclusion

Volatility surfaces in FinancePy provide a flexible and powerful framework for modeling and interpolating option implied volatilities across different strikes and maturities. The library offers specialized implementations for FX, equity, and interest rate options, each accommodating the specific market conventions and quoting practices of those asset classes.

Key features include:
- Support for various parametric volatility functions (CLARK, SABR, SVI, etc.)
- Calibration to market quotes using numerical optimization
- Interpolation for arbitrary strikes and maturities
- Integration with option pricing models

This architecture allows for effective modeling of volatility smiles and term structures, which is essential for accurate pricing and risk management of derivative instruments.

---

# Page: Other Market Data

# Other Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/products/equity/equity_binomial_tree.py](financepy/products/equity/equity_binomial_tree.py)
- [financepy/products/equity/equity_digital_option.py](financepy/products/equity/equity_digital_option.py)
- [financepy/products/equity/equity_one_touch_option.py](financepy/products/equity/equity_one_touch_option.py)
- [financepy/products/equity/equity_vanilla_option.py](financepy/products/equity/equity_vanilla_option.py)
- [financepy/products/fx/fx_one_touch_option.py](financepy/products/fx/fx_one_touch_option.py)
- [financepy/products/fx/fx_variance_swap.py](financepy/products/fx/fx_variance_swap.py)
- [financepy/products/inflation/FinInflationIndexCurve.py](financepy/products/inflation/FinInflationIndexCurve.py)
- [financepy/products/rates/__init__.py](financepy/products/rates/__init__.py)
- [financepy/products/rates/ois_curve.py](financepy/products/rates/ois_curve.py)
- [financepy/utils/calendar.py](financepy/utils/calendar.py)
- [golden_tests/TestFinBondZSpread.py](golden_tests/TestFinBondZSpread.py)
- [golden_tests/TestFinIborBenchmarksReport.py](golden_tests/TestFinIborBenchmarksReport.py)
- [golden_tests/TestFinIborCurveParRateShock.py](golden_tests/TestFinIborCurveParRateShock.py)
- [golden_tests/TestFinIborCurveRiskEngine.py](golden_tests/TestFinIborCurveRiskEngine.py)
- [golden_tests/data/GBP_OIS_20120919.csv](golden_tests/data/GBP_OIS_20120919.csv)
- [golden_tests/helpers.py](golden_tests/helpers.py)
- [unit_tests/test_FinBondZSpread.py](unit_tests/test_FinBondZSpread.py)
- [unit_tests/test_FinIborBenchmarksReport.py](unit_tests/test_FinIborBenchmarksReport.py)
- [unit_tests/test_FinIborCurveRiskEngine.py](unit_tests/test_FinIborCurveRiskEngine.py)

</details>



This document covers the additional market data components in FinancePy beyond the core discount curves (covered in [Discount Curves](#5.1)) and volatility surfaces (covered in [Volatility Surfaces](#5.2)). These include inflation indices, IBOR benchmarks, reference rates, and other specialized market data structures that are essential for pricing and risk management of various financial instruments.

## Inflation Index Curves

Inflation index curves represent the evolution of inflation indices (such as CPI) over time, allowing for the valuation of inflation-linked products. In FinancePy, inflation indices are modeled using the `FinInflationIndexCurve` class, which supports interpolation between index values with customizable lag periods.

```mermaid
graph TD
    subgraph "Inflation Index Curve System"
        IIC["FinInflationIndexCurve"]
        IV["index_value()"]
        IR["index_ratio()"]
        
        IC["Index Curve Data Points"]
        LM["Lag in Months"]
        BD["Base Date"]
        
        IIC -->|contains| IC
        IIC -->|has parameter| LM
        IIC -->|has parameter| BD
        IIC -->|provides| IV
        IIC -->|provides| IR
    end
    
    subgraph "Usage Examples"
        TIPS["TIPS Valuation"]
        ILB["Inflation-Linked Bonds"]
        ILS["Inflation Swaps"]
        
        TIPS -->|uses| IIC
        ILB -->|uses| IIC
        ILS -->|uses| IIC
    end
```

The inflation index curve is designed to work with CPI-like indices, providing both raw index values and inflation ratios between dates. It handles interpolation between data points to provide continuous values for any date.

Key features:
- Monthly lag adjustment (typically 3 months for most inflation-linked products)
- Linear interpolation between index values
- Calculation of index ratios for determining inflation adjustments

Sources: [financepy/products/inflation/FinInflationIndexCurve.py:1-124]()

## IBOR Benchmarks and Reference Rates

IBOR (Interbank Offered Rate) benchmarks are critical market reference rates used for numerous financial products. FinancePy provides comprehensive support for working with these benchmarks, including reporting, conversion, and risk analysis.

### Benchmark Construction and Reporting

The library includes functionality for generating benchmark reports and converting between different data formats, facilitating the integration of market benchmark data into pricing and risk applications.

```mermaid
graph TD
    subgraph "IBOR Benchmark Management"
        IBR["ibor_benchmarks_report()"]
        DTB["dataframe_to_benchmarks()"]
        
        DF["Benchmark DataFrame"]
        DLIST["Deposit List"]
        FRALIST["FRA List"]
        SWAPLIST["Swap List"]
        
        IBR -->|outputs| DF
        DTB -->|inputs| DF
        DTB -->|outputs| DLIST
        DTB -->|outputs| FRALIST
        DTB -->|outputs| SWAPLIST
    end
    
    subgraph "Market Data Components"
        CURVE["IborSingleCurve"]
        
        DLIST -->|constructs| CURVE
        FRALIST -->|constructs| CURVE
        SWAPLIST -->|constructs| CURVE
    end
```

The benchmark reporting system allows for standardized representation of market data, facilitating consistent pricing and risk management across different systems.

Sources: [unit_tests/test_FinIborBenchmarksReport.py:1-208](), [golden_tests/TestFinIborBenchmarksReport.py:1-215]()

### Risk Analysis for Benchmark Rates

FinancePy includes specialized tools for analyzing risks associated with changes in benchmark rates, including par rate risk, forward rate risk, and curve shifts.

```mermaid
graph TD
    subgraph "IBOR Curve Risk Analysis"
        PRISKR["par_rate_risk_report()"]
        FRISKR["forward_rate_risk_report()"]
        CRDR["carry_rolldown_report()"]
        PSLR["parallel_shift_ladder_report()"]
        
        BC["Base Curve"]
        TR["Trades"]
        
        BC -->|input to| PRISKR
        TR -->|input to| PRISKR
        BC -->|input to| FRISKR
        TR -->|input to| FRISKR
        BC -->|input to| CRDR
        TR -->|input to| CRDR
        BC -->|input to| PSLR
        TR -->|input to| PSLR
        
        PRISKR -->|outputs| PRR["Par Risk Report"]
        FRISKR -->|outputs| FRR["Forward Risk Report"]
        CRDR -->|outputs| CRR["Carry Rolldown Report"]
        PSLR -->|outputs| PSLR_R["Parallel Shift Ladder Report"]
    end
```

These risk analysis tools provide crucial insights into how changes in benchmark rates affect the value of financial instruments and portfolios.

Sources: [golden_tests/TestFinIborCurveRiskEngine.py:1-623](), [golden_tests/TestFinIborCurveParRateShock.py:1-140]()

## Bond Spread Market Data

Bond spreads represent the additional yield over a reference rate and are important market data for fixed income instruments. FinancePy supports several types of bond spreads including Z-spreads and asset swap spreads.

### Z-Spreads and Asset Swap Spreads

Z-spreads and asset swap spreads are key metrics for bond valuation and relative value analysis. FinancePy provides functionality to calculate these spreads using market bond prices and reference discount curves.

```mermaid
graph TD
    subgraph "Bond Spread Calculation"
        BOND["Bond"]
        DC["Discount Curve"]
        CP["Clean Price"]
        
        BOND -->|inputs to| ZS["z_spread()"]
        DC -->|inputs to| ZS
        CP -->|inputs to| ZS
        
        BOND -->|inputs to| ASS["asset_swap_spread()"]
        DC -->|inputs to| ASS
        CP -->|inputs to| ASS
        
        ZS -->|outputs| ZSV["Z-Spread Value"]
        ASS -->|outputs| ASSV["Asset Swap Spread Value"]
    end
    
    subgraph "Applications"
        ZSV -->|used for| RV["Relative Value Analysis"]
        ZSV -->|used for| CR["Credit Risk Assessment"]
        ASSV -->|used for| RV
        ASSV -->|used for| CM["Curve Mapping"]
    end
```

These spread calculations enable accurate pricing and risk assessment for fixed income portfolios.

Sources: [unit_tests/test_FinBondZSpread.py:1-119](), [golden_tests/TestFinBondZSpread.py:1-130]()

## OIS (Overnight Index Swap) Curves

OIS curves represent the expected path of overnight interest rates and have gained importance since the 2008 financial crisis. FinancePy provides specialized support for constructing and using OIS curves.

```mermaid
graph TD
    subgraph "OIS Curve Construction"
        OIS_C["OISCurve"]
        DEPOSITS["OIS Deposits"]
        FRAS["OIS FRAs"]
        SWAPS["OIS Swaps"]
        INTERP["Interpolation Type"]
        
        DEPOSITS -->|input to| OIS_C
        FRAS -->|input to| OIS_C
        SWAPS -->|input to| OIS_C
        INTERP -->|input to| OIS_C
        
        OIS_C -->|inherits from| DC["DiscountCurve"]
        OIS_C -->|has method| BC["_build_curve()"]
        OIS_C -->|has method| BCS["_build_curve_using_1d_solver()"]
    end
    
    subgraph "Usage"
        OIS_C -->|used for| DVAL["Discounting Valuations"]
        OIS_C -->|used for| CVAL["Collateralized Valuations"]
        OIS_C -->|input to| MULT["Multi-Curve Framework"]
    end
```

The OIS curve is a specialized discount curve that reflects overnight indexed rates and is increasingly used as the standard discount curve for collateralized transactions.

Sources: [financepy/products/rates/ois_curve.py:1-622]()

## Calendar-Based Market Data

Calendars defining business days, holidays, and adjustment conventions are essential market data components that affect the timing of cash flows and valuation of financial instruments.

```mermaid
graph TD
    subgraph "Calendar System"
        CAL["Calendar"]
        CAL_T["CalendarTypes"]
        BDA_T["BusDayAdjustTypes"]
        DGR_T["DateGenRuleTypes"]
        
        CAL_T -->|used by| CAL
        BDA_T -->|used by| CAL
        
        CAL -->|has method| IBD["is_business_day()"]
        CAL -->|has method| IH["is_holiday()"]
        CAL -->|has method| ADJ["adjust()"]
        CAL -->|has method| ABD["add_business_days()"]
    end
    
    subgraph "Regional Calendars"
        US["UNITED_STATES"]
        UK["UNITED_KINGDOM"]
        EU["TARGET"]
        JP["JAPAN"]
        
        CAL_T -->|includes| US
        CAL_T -->|includes| UK
        CAL_T -->|includes| EU
        CAL_T -->|includes| JP
    end
    
    subgraph "Day Count Types"
        DCC["DayCountTypes"]
        
        DCC -->|used with| CAL
    end
```

Calendar data is fundamental to almost all financial calculations as it determines the timing of cash flows and therefore affects present values.

Sources: [financepy/utils/calendar.py:1-275]()

## FX Variance Swap Market Data

Variance swaps are derivatives that allow trading volatility directly. FinancePy provides support for FX variance swaps, including methods to calculate realized variance and fair strikes based on market data.

```mermaid
graph TD
    subgraph "FX Variance Swap"
        VS["FinFXVarianceSwap"]
        RV["realised_variance()"]
        FS["fair_strike()"]
        FSA["fair_strike_approx()"]
        
        VS -->|has method| RV
        VS -->|has method| FS
        VS -->|has method| FSA
    end
    
    subgraph "Market Data Inputs"
        CP["Close Prices"]
        SP["Stock Price"]
        DC["Dividend Curve"]
        VC["Volatility Curve"]
        DISC["Discount Curve"]
        
        CP -->|input to| RV
        SP -->|input to| FS
        DC -->|input to| FS
        VC -->|input to| FS
        DISC -->|input to| FS
    end
    
    subgraph "Replication Portfolio"
        PUT["Put Options"]
        CALL["Call Options"]
        
        FS -->|constructs| PUT
        FS -->|constructs| CALL
    end
```

The variance swap functionality allows for sophisticated volatility trading strategies and risk management approaches.

Sources: [financepy/products/fx/fx_variance_swap.py:1-282]()

## Integration with Other Market Data Components

The "Other Market Data" components integrate with the primary market data components (Discount Curves and Volatility Surfaces) to provide a comprehensive framework for financial modeling.

```mermaid
graph TD
    subgraph "Market Data Framework"
        DC["Discount Curves"]
        VS["Volatility Surfaces"]
        OMD["Other Market Data"]
    end
    
    subgraph "Other Market Data Components"
        IIC["Inflation Index Curves"]
        IBOR["IBOR Benchmarks"]
        BS["Bond Spreads"]
        OIS["OIS Curves"]
        CAL["Calendars"]
        FXV["FX Variance Data"]
    end
    
    OMD -->|includes| IIC
    OMD -->|includes| IBOR
    OMD -->|includes| BS
    OMD -->|includes| OIS
    OMD -->|includes| CAL
    OMD -->|includes| FXV
    
    DC -->|used with| IIC
    DC -->|used with| IBOR
    DC -->|used with| BS
    DC -->|used with| OIS
    
    VS -->|used with| FXV
    
    subgraph "Financial Products"
        BONDS["Bonds"]
        DERIV["Derivatives"]
        STRUCT["Structured Products"]
    end
    
    DC -->|inputs to| BONDS
    DC -->|inputs to| DERIV
    DC -->|inputs to| STRUCT
    
    VS -->|inputs to| DERIV
    VS -->|inputs to| STRUCT
    
    IIC -->|inputs to| BONDS
    IBOR -->|inputs to| DERIV
    BS -->|inputs to| BONDS
    OIS -->|inputs to| DERIV
    CAL -->|inputs to| BONDS
    CAL -->|inputs to| DERIV
    CAL -->|inputs to| STRUCT
    FXV -->|inputs to| DERIV
```

This integration allows for comprehensive modeling of complex financial instruments that depend on multiple types of market data.

Sources: [financepy/products/equity/equity_vanilla_option.py:1-777](), [financepy/products/equity/equity_one_touch_option.py:1-622](), [financepy/products/fx/fx_one_touch_option.py:1-623](), [financepy/products/equity/equity_digital_option.py:1-210]()

## Summary

The "Other Market Data" components in FinancePy provide essential functionality for working with specialized market data beyond the core discount curves and volatility surfaces. These components include:

1. **Inflation Index Curves** - for valuing inflation-linked products
2. **IBOR Benchmarks** - for working with reference rates and associated risks
3. **Bond Spreads** - for fixed income relative value analysis
4. **OIS Curves** - for overnight interest rate discounting
5. **Calendar-Based Data** - for accurate timing of cash flows
6. **FX Variance Swap Data** - for volatility trading

Together with the primary market data components, these provide a comprehensive framework for pricing and risk management across a wide range of financial instruments.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinancePyManual.pdf](FinancePyManual.pdf)
- [docs/FinancePyManual.pdf](docs/FinancePyManual.pdf)
- [docs/head.tex](docs/head.tex)
- [docs/make_user_guide.py](docs/make_user_guide.py)
- [financepy/products/rates/ibor_lmm_products.py](financepy/products/rates/ibor_lmm_products.py)
- [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py](financepy/products/rates/swaps/FinFixedFixedXCcySwap.py)
- [financepy/products/rates/swaps/FinFixedIborXCcySwap.py](financepy/products/rates/swaps/FinFixedIborXCcySwap.py)
- [financepy/products/rates/swaps/FinIborIborSwap.py](financepy/products/rates/swaps/FinIborIborSwap.py)
- [financepy/products/rates/swaps/FinIborIborXCcySwap.py](financepy/products/rates/swaps/FinIborIborXCcySwap.py)
- [financepy/utils/date.py](financepy/utils/date.py)
- [financepy/utils/schedule.py](financepy/utils/schedule.py)
- [financepy/utils/solver_nm.py](financepy/utils/solver_nm.py)

</details>



The Utilities module forms the foundation of the FinancePy library, providing essential functionality that supports all other library components. This module offers a collection of classes and functions for date manipulation, schedule generation, mathematical operations, and numerical solvers that are necessary for financial calculations.

## Overview

The FinancePy Utilities module serves as the infrastructure layer that enables the more complex financial modeling and product valuation capabilities of the library. All other FinancePy modules—Market Data, Models, and Products—rely on these utilities to perform their core functions.

```mermaid
graph TD
    subgraph "FinancePy Core Architecture"
        Utils["Utilities"]
        MarketData["Market Data"]
        Models["Models"]
        Products["Products"]
        
        MarketData -->|depends on| Utils
        Models -->|depends on| Utils
        Products -->|depends on| Utils
    end
```

Sources: [financepy/utils/date.py:1-1087]()

## Key Components

The Utilities module consists of several key components that provide different types of functionality:

```mermaid
graph TD
    subgraph "Utilities Module Components"
        Date["Date Class"]
        Calendar["Calendar"]
        Schedule["Schedule"]
        DayCount["Day Count Conventions"]
        Math["Mathematical Utilities"]
        Solvers["Numerical Solvers"]
        GlobalTypes["Global Types"]
        
        Date <-->|used by| Calendar
        Date <-->|used by| Schedule
        Calendar -->|used by| Schedule
        GlobalTypes -->|used by| Calendar
        GlobalTypes -->|used by| Schedule
        GlobalTypes -->|used by| DayCount
        Math -->|used by| Solvers
    end
```

Sources: [financepy/utils/date.py:1-1087](), [financepy/utils/schedule.py:1-287]()

### Date Class

The `Date` class is one of the most important utilities in FinancePy, providing comprehensive date manipulation capabilities for financial calculations. It handles date math, business day adjustments, date format conversions, and more.

Key features of the `Date` class include:

- Creating dates from various input formats
- Adding days, months, or years to a date
- Working with business days and weekends
- Generating date sequences
- Supporting different date formats
- Working with IMM dates and CDS dates for financial contracts

Example operations:
- Adding days: `add_days()`
- Adding business days: `add_weekdays()`
- Adding months: `add_months()`
- Adding years: `add_years()`
- Adding a tenor: `add_tenor()`

The `Date` class is also equipped with various helper functions for date generation and manipulation:

```python
# Common date operations
date_range(start_dt, end_dt, tenor)  # Generate sequence of dates
datediff(d1, d2)  # Calculate days between dates
daily_working_day_schedule(start_dt, end_dt)  # Generate business days
```

Sources: [financepy/utils/date.py:226-1087]()

### Calendar

The Calendar functionality in FinancePy provides support for handling business days, holidays, and date adjustments according to market conventions. It works closely with the `Date` class to ensure that financial calculations respect appropriate business day rules.

Key calendar-related enumerations include:
- `CalendarTypes` - Different calendar standards (WEEKEND, TARGET, etc.)
- `BusDayAdjustTypes` - Business day adjustment rules (FOLLOWING, MODIFIED_FOLLOWING, etc.)
- `DateGenRuleTypes` - Rules for date generation (BACKWARD, FORWARD)

Sources: [financepy/utils/date.py:25-40](), [financepy/utils/schedule.py:7-9]()

### Schedule Generation

The `Schedule` class is responsible for generating payment schedules for financial instruments like swaps, bonds, and other products with periodic cash flows. It creates sequences of dates following ISDA standard rules.

Key features of the `Schedule` class:
- Generating periodic payment dates based on frequency
- Handling business day adjustments
- Supporting different date generation rules (backward/forward)
- Managing end-of-month conventions

```python
# Creating a schedule
schedule = Schedule(
    effective_dt,      # Start date
    termination_dt,    # End date
    freq_type,         # Frequency (Annual, Semi-Annual, etc.)
    cal_type,          # Calendar type
    bd_type,           # Business day adjustment type
    dg_type            # Date generation rule type
)
```

The `Schedule` class is heavily used by financial product classes to determine payment dates for instruments like swaps.

Sources: [financepy/utils/schedule.py:20-286](), [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py:151-158]()

### Day Count Conventions

FinancePy supports various day count conventions used in financial markets to calculate accrued interest and present values. These conventions define how to count days between two dates and calculate year fractions.

Common day count conventions include:
- ACT/360
- ACT/365
- 30E/360
- 30/360

These day count conventions are used throughout the library for calculating interest amounts, discount factors, and various other time-based financial calculations.

Sources: [financepy/utils/schedule.py:7-9](), [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py:8-9]()

### Mathematical Utilities

The Utilities module provides various mathematical functions required for financial calculations, including:

- Integration methods
- Matrix operations
- Statistical distributions
- Interpolation techniques

These mathematical utilities form the foundation for more complex financial model implementations within the library.

Sources: [financepy/utils/date.py:60-75]()

### Numerical Solvers

FinancePy includes several numerical solvers to handle optimization and root-finding problems that arise in financial applications:

1. One-dimensional solvers (`solver_1d.py`)
2. Conjugate gradient optimization (`solver_cg.py`) 
3. Nelder-Mead optimization (`solver_nm.py`)

The Nelder-Mead solver, for example, provides a robust method for minimizing multi-dimensional functions without requiring derivatives, which is particularly useful for calibrating financial models.

```python
# Nelder-Mead optimization
result = nelder_mead(fun, x0, bounds, args, tol_f, tol_x, max_iter)
```

Sources: [financepy/utils/solver_nm.py:30-265]()

## Relationships with Other Modules

The Utilities module forms the foundation for all other components of FinancePy:

```mermaid
graph TD
    subgraph "FinancePy System Architecture"
        Date["Date"]
        Calendar["Calendar"]
        Schedule["Schedule"]
        DayCount["DayCount"]
        Math["Math Utilities"]
        Solvers["Numerical Solvers"]
        
        subgraph "Market Data"
            Curves["Discount Curves"]
            VolSurfaces["Volatility Surfaces"]
        end
        
        subgraph "Products"
            Swaps["Swaps"]
            Bonds["Bonds"]
            Options["Options"]
        end
        
        subgraph "Models"
            BS["Black-Scholes"]
            Trees["Tree Models"]
            MC["Monte Carlo"]
        end
        
        Date --> Schedule
        Calendar --> Schedule
        
        Schedule --> Swaps
        Schedule --> Bonds
        
        Date --> Curves
        DayCount --> Curves
        
        Math --> Models
        Solvers --> Models
        
        DayCount --> Swaps
        DayCount --> Bonds
        DayCount --> Options
    end
```

Sources: [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py:5-15](), [financepy/products/rates/ibor_lmm_products.py:15-35]()

### Usage in Financial Products

The utility classes are extensively used in financial product implementations:

1. **Swaps**: Use `Date`, `Schedule`, `DayCount`, and `Calendar` to manage payment dates and calculate interest amounts
   ```python
   # From FinFixedFixedXCcySwap
   self._adjusted_fixed_dts = FinSchedule(
       self.effective_dt,
       self._termination_dt,
       self._fixed_freq_type,
       self._cal_type,
       self._bd_type,
       self._dg_type
   ).generate()
   ```

2. **Bonds**: Rely on date utilities to handle maturity, coupon dates, and day count conventions

3. **Options**: Use date utilities for expiry dates and mathematical utilities for pricing models

Sources: [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py:151-158](), [financepy/products/rates/swaps/FinIborIborXCcySwap.py:153-159]()

### Usage in Market Data

Market data components use utilities for:

1. **Curves**: Date handling, interpolation, and numerical methods for building yield curves
2. **Volatility Surfaces**: Mathematical utilities and solvers for calibration

Sources: [financepy/products/rates/ibor_lmm_products.py:72-90]()

## Date Handling in Detail

The `Date` class is particularly important and deserves additional attention. It provides a comprehensive set of methods for date operations that are essential for financial calculations.

```mermaid
flowchart TD
    subgraph "Date Class Structure"
        Constructor["Constructor: Date(d, m, y, hh, mm, ss)"]
        FromString["from_string(date_string, format_string)"]
        FromDate["from_date(datetime_object)"]
        
        DateMath["Date Mathematics"]
        DateMath --> AddDays["add_days(num_days)"]
        DateMath --> AddWeekdays["add_weekdays(num_days)"]
        DateMath --> AddMonths["add_months(mm)"]
        DateMath --> AddYears["add_years(yy)"]
        DateMath --> AddTenor["add_tenor(tenor)"]
        
        MarketDates["Market Date Functions"]
        MarketDates --> NextIMM["next_imm_date()"]
        MarketDates --> NextCDS["next_cds_date()"]
        
        Comparison["Comparison Operations"]
        Comparison --> LessThan["__lt__(other)"]
        Comparison --> GreaterThan["__gt__(other)"]
        Comparison --> Equals["__eq__(other)"]
        
        DateChecks["Date Checks"]
        DateChecks --> IsWeekend["is_weekend()"]
        DateChecks --> IsEOM["is_eom()"]
    end
```

Sources: [financepy/utils/date.py:226-466](), [financepy/utils/date.py:467-844]()

## Schedule Generation in Detail

The `Schedule` class generates payment schedules according to market conventions:

```mermaid
flowchart TD
    subgraph "Schedule Generation Process"
        Input["Inputs: 
            - effective_dt
            - termination_dt
            - freq_type
            - cal_type
            - bd_type
            - dg_type"]
            
        Direction{"DateGenRuleType?"}
        Direction -->|BACKWARD| BackwardGen["Generate dates backwards from termination_dt"]
        Direction -->|FORWARD| ForwardGen["Generate dates forwards from effective_dt"]
        
        BackwardGen --> UnadjustedDates["Unadjusted Schedule Dates"]
        ForwardGen --> UnadjustedDates
        
        UnadjustedDates --> BusinessDayAdjust["Apply Business Day Adjustments"]
        BusinessDayAdjust --> EOMCheck["Apply End-of-Month Rule if specified"]
        EOMCheck --> CleanDates["Remove duplicates and check monotonic order"]
        CleanDates --> FinalSchedule["Final Payment Schedule"]
    end
```

Sources: [financepy/utils/schedule.py:139-247]()

## Conclusion

The Utilities module provides the essential building blocks needed for financial calculations in FinancePy. By offering robust date handling, schedule generation, and numerical methods, it enables the implementation of complex financial products and models. Understanding these utilities is fundamental to working effectively with the FinancePy library.

For more detailed information about specific financial products that use these utilities, see the Product modules ([Equity Products](#3.2), [FX Products](#3.3), [Interest Rate Products](#3.4), etc.). For information about market data components that rely on these utilities, see the [Market Data](#5) section.

---

# Page: Date and Calendar

# Date and Calendar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/products/rates/__init__.py](financepy/products/rates/__init__.py)
- [financepy/products/rates/ibor_lmm_products.py](financepy/products/rates/ibor_lmm_products.py)
- [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py](financepy/products/rates/swaps/FinFixedFixedXCcySwap.py)
- [financepy/products/rates/swaps/FinFixedIborXCcySwap.py](financepy/products/rates/swaps/FinFixedIborXCcySwap.py)
- [financepy/products/rates/swaps/FinIborIborSwap.py](financepy/products/rates/swaps/FinIborIborSwap.py)
- [financepy/products/rates/swaps/FinIborIborXCcySwap.py](financepy/products/rates/swaps/FinIborIborXCcySwap.py)
- [financepy/utils/calendar.py](financepy/utils/calendar.py)
- [financepy/utils/date.py](financepy/utils/date.py)
- [financepy/utils/schedule.py](financepy/utils/schedule.py)
- [golden_tests/TestFinBondZSpread.py](golden_tests/TestFinBondZSpread.py)
- [golden_tests/TestFinIborBenchmarksReport.py](golden_tests/TestFinIborBenchmarksReport.py)
- [golden_tests/TestFinIborCurveParRateShock.py](golden_tests/TestFinIborCurveParRateShock.py)
- [golden_tests/TestFinIborCurveRiskEngine.py](golden_tests/TestFinIborCurveRiskEngine.py)
- [golden_tests/data/GBP_OIS_20120919.csv](golden_tests/data/GBP_OIS_20120919.csv)
- [golden_tests/helpers.py](golden_tests/helpers.py)
- [unit_tests/test_FinBondZSpread.py](unit_tests/test_FinBondZSpread.py)
- [unit_tests/test_FinIborBenchmarksReport.py](unit_tests/test_FinIborBenchmarksReport.py)
- [unit_tests/test_FinIborCurveRiskEngine.py](unit_tests/test_FinIborCurveRiskEngine.py)

</details>



## Purpose and Scope

This document covers the date and calendar utility components of FinancePy, which provide the foundation for temporal calculations in financial contracts. These utilities handle date representation, manipulation, business day adjustments, and holiday calculations that are essential for accurate pricing and risk analytics in financial contracts.

For information on how dates are organized into payment schedules for financial instruments, see [Schedule Generation](#6.2).

## Overview

The Date and Calendar utilities are core components in FinancePy's architecture, enabling accurate time-based calculations for financial products. Financial contracts often specify payment dates that must be adjusted according to business conventions and holiday calendars. These utilities ensure that date calculations respect market conventions, such as business day adjustments, day count conventions, and holiday schedules.

```mermaid
graph TD
    subgraph "Date and Calendar Framework"
        Date["Date Class"]
        Calendar["Calendar Class"]
        BusDayAdjust["Business Day Adjustment"]
        HolidayCalendars["Holiday Calendars"]
        DateGeneration["Date Generation Rules"]
    end

    Date --> |"used by"| Calendar
    Calendar --> |"implements"| BusDayAdjust
    Calendar --> |"implements"| HolidayCalendars
    Calendar --> |"supports"| DateGeneration
    
    subgraph "Financial Products"
        Bonds["Bonds"]
        Swaps["Swaps"]
        Options["Options"]
    end

    Date --> |"used by"| Bonds
    Date --> |"used by"| Swaps
    Date --> |"used by"| Options
    Calendar --> |"used by"| Bonds
    Calendar --> |"used by"| Swaps
    Calendar --> |"used by"| Options
```

Sources: [financepy/utils/date.py:226-232](). [financepy/utils/calendar.py:82-88]()

## Date Class

The `Date` class is a specialized date representation optimized for financial calculations. It provides functionality beyond standard date libraries, with methods specifically designed for financial applications.

### Key Capabilities

- Date creation with various input formats
- Date arithmetic (adding days, months, years)
- Business day adjustments
- Financial date concepts (IMM dates, CDS dates)
- Day fraction calculations
- Date comparisons with vectorized operations

### Date Class Structure

```mermaid
classDiagram
    class Date {
        +int d
        +int m
        +int y
        +int hh
        +int mm
        +int ss
        +float excel_dt
        +int weekday
        +__init__(d, m, y, hh, mm, ss)
        +from_string(dateString, formatString)
        +from_date(date)
        +add_days(numDays)
        +add_months(mm)
        +add_years(yy)
        +add_weekdays(numDays)
        +add_tenor(tenor)
        +is_weekend()
        +is_eom()
        +eom()
        +next_cds_date(mm)
        +next_imm_date()
        +__gt__(other)
        +__lt__(other)
        +__eq__(other)
        +__sub__(other)
    }
```

Sources: [financepy/utils/date.py:226-446]()

### Date Creation

The `Date` class provides several ways to create date objects:

1. **Direct instantiation**: `Date(day, month, year)`
2. **From string**: `Date.from_string(date_string, format_string)`
3. **From Python date objects**: `Date.from_date(date_object)`

Example:
```python
# Direct instantiation
settlement_date = Date(6, 10, 2001)

# From string
trade_date = Date.from_string('2001-10-05', '%Y-%m-%d')
```

Sources: [financepy/utils/date.py:240-359](), [unit_tests/test_FinIborBenchmarksReport.py:23]()

### Date Arithmetic

The `Date` class provides methods for date manipulation:

- `add_days(num_days)`: Add a specific number of days
- `add_months(mm)`: Add a specific number of months
- `add_years(yy)`: Add a specific number of years
- `add_weekdays(num_days)`: Add a specific number of business days (excluding weekends)
- `add_tenor(tenor)`: Add a period specified by a tenor (e.g., "3M", "1Y")

Example:
```python
# Add 2 business days to settle date
settlement_date = valuation_date.add_weekdays(2)

# Add a 3-month tenor
forward_date = settlement_date.add_tenor("3M")
```

Sources: [financepy/utils/date.py:469-844](), [unit_tests/test_FinIborBenchmarksReport.py:30-31]()

### Special Date Methods

The `Date` class includes methods for handling special financial dates:

- `is_weekend()`: Checks if a date falls on a weekend
- `is_eom()`: Checks if a date is the end of a month
- `eom()`: Returns the end of month for the date's month
- `next_cds_date(mm)`: Returns the next Credit Default Swap date
- `next_imm_date()`: Returns the next IMM date (International Monetary Market date)

Sources: [financepy/utils/date.py:420-767]()

## Calendar Class

The `Calendar` class manages holidays according to regional or country-specific calendar conventions. It provides methods for determining business days and applying business day adjustment rules.

### Calendar Class Structure

```mermaid
classDiagram
    class Calendar {
        +CalendarTypes cal_type
        +__init__(cal_type)
        +adjust(dt, bd_type)
        +add_business_days(start_dt, num_days)
        +is_business_day(dt)
        +is_holiday(dt)
    }
    
    class CalendarTypes {
        <<enumeration>>
        NONE
        WEEKEND
        AUSTRALIA
        CANADA
        FRANCE
        GERMANY
        ITALY
        JAPAN
        NEW_ZEALAND
        NORWAY
        SWEDEN
        SWITZERLAND
        TARGET
        UNITED_STATES
        UNITED_KINGDOM
    }
    
    class BusDayAdjustTypes {
        <<enumeration>>
        NONE
        FOLLOWING
        MODIFIED_FOLLOWING
        PRECEDING
        MODIFIED_PRECEDING
    }
    
    class DateGenRuleTypes {
        <<enumeration>>
        FORWARD
        BACKWARD
    }
    
    Calendar --> CalendarTypes : uses
    Calendar --> BusDayAdjustTypes : uses
    Calendar --> DateGenRuleTypes : uses
```

Sources: [financepy/utils/calendar.py:49-88](), [financepy/utils/calendar.py:57-72]()

### Calendar Types

FinancePy supports numerous calendar types for different countries and regions:

- **NONE**: No holiday calendar (all days are business days)
- **WEEKEND**: Only weekends are treated as holidays
- **Country-specific**: Calendars for AUSTRALIA, CANADA, FRANCE, GERMANY, etc.

Example:
```python
# Create a UK calendar
uk_calendar = Calendar(CalendarTypes.UNITED_KINGDOM)
```

Sources: [financepy/utils/calendar.py:57-72]()

### Business Day Adjustment Types

The following business day adjustment conventions are supported:

- **NONE**: No adjustment
- **FOLLOWING**: Move to the next business day
- **MODIFIED_FOLLOWING**: Move to the next business day unless it's in the next month, then move to the previous business day
- **PRECEDING**: Move to the previous business day
- **MODIFIED_PRECEDING**: Move to the previous business day unless it's in the previous month, then move to the next business day

Example:
```python
# Adjust a date using the FOLLOWING convention
adjusted_date = calendar.adjust(unadjusted_date, BusDayAdjustTypes.FOLLOWING)
```

Sources: [financepy/utils/calendar.py:49-55](), [financepy/utils/calendar.py:104-182]()

### Date Adjustment and Business Day Handling

The `Calendar` class provides methods to adjust dates and handle business days:

- `adjust(dt, bd_type)`: Adjust a date according to the specified business day convention
- `add_business_days(start_dt, num_days)`: Add a specific number of business days to a date
- `is_business_day(dt)`: Check if a date is a business day
- `is_holiday(dt)`: Check if a date is a holiday

Example:
```python
# Check if a date is a business day
if calendar.is_business_day(payment_date):
    process_payment()
```

Sources: [financepy/utils/calendar.py:103-218]()

## Integration with Financial Products

Date and Calendar utilities are fundamental to most financial products in FinancePy, particularly for constructing payment schedules and calculating accrued amounts.

```mermaid
graph TD
    subgraph "Date and Calendar System"
        Date["Date Class"]
        Calendar["Calendar Class"]
        DayCount["Day Count Conventions"]
        BusDayAdjust["Business Day Adjustments"]
    end

    subgraph "Financial Instruments"
        Bond["Bond Pricing"]
        Swap["Interest Rate Swaps"]
        CDS["Credit Default Swaps"]
        Option["Options"]
    end

    Date --> |"payment dates"| Bond
    Date --> |"accrual dates"| Swap
    Date --> |"exercise dates"| Option
    Date --> |"payment dates"| CDS
    
    Calendar --> |"adjust dates"| Bond
    Calendar --> |"adjust dates"| Swap
    Calendar --> |"adjust dates"| Option
    Calendar --> |"adjust dates"| CDS
    
    DayCount --> |"calculate accrual"| Bond
    DayCount --> |"calculate accrual"| Swap
    DayCount --> |"calculate accrual"| CDS
    
    BusDayAdjust --> |"modify payment dates"| Bond
    BusDayAdjust --> |"modify payment dates"| Swap
    BusDayAdjust --> |"modify exercise dates"| Option
    BusDayAdjust --> |"modify payment dates"| CDS
```

Sources: [unit_tests/test_FinIborBenchmarksReport.py:23-30](), [unit_tests/test_FinIborCurveRiskEngine.py:42-61]()

### Example: Creating a Swap Schedule

This example demonstrates how the Date and Calendar classes are used to create the payment schedule for an interest rate swap:

```python
# Create settlement date as 2 business days after valuation date
valuation_date = Date(6, 10, 2001)
calendar = CalendarTypes.UNITED_KINGDOM
spot_days = 2
settlement_date = valuation_date.add_weekdays(spot_days)

# Create a swap with specified dates and calendar
swap = IborSwap(
    settlement_date,
    "5Y",  # 5-year tenor
    SwapTypes.PAY,
    0.0540,  # 5.40% fixed rate
    FrequencyTypes.SEMI_ANNUAL,
    DayCountTypes.THIRTY_E_360_ISDA,
    cal_type=calendar
)
```

The swap internally uses the Calendar class to adjust all payment dates according to the specified calendar and business day convention.

Sources: [unit_tests/test_FinIborBenchmarksReport.py:30-60]()

## Date Format Types

FinancePy supports multiple date format types for displaying dates:

```python
class DateFormatTypes(Enum):
    BLOOMBERG = 1
    US_SHORT = 2
    US_MEDIUM = 3
    US_LONG = 4
    US_LONGEST = 5
    UK_SHORT = 6
    UK_MEDIUM = 7
    UK_LONG = 8
    UK_LONGEST = 9
    DATETIME = 10
```

The default format can be set globally using the `set_date_format()` function.

Sources: [financepy/utils/date.py:25-45]()

## Date Generation Rules

When generating a schedule of dates, two date generation rules are supported:

- **FORWARD**: Generates dates by stepping forward from the effective date
- **BACKWARD**: Generates dates by stepping backward from the termination date

```mermaid
graph LR
    subgraph "FORWARD Generation"
        StartF["Effective Date"] -->|"Step 1"| F1["Date 1"]
        F1 -->|"Step 2"| F2["Date 2"]
        F2 -->|"Step 3"| F3["Date 3"]
        F3 -->|"..."| FN["Maturity Date"]
    end
    
    subgraph "BACKWARD Generation"
        EndB["Maturity Date"] -->|"Step 1"| B1["Date n-1"]
        B1 -->|"Step 2"| B2["Date n-2"]
        B2 -->|"Step 3"| B3["Date n-3"]
        B3 -->|"..."| StartB["Effective Date"]
    end
```

Sources: [financepy/utils/calendar.py:75-77](), [financepy/utils/schedule.py:41-106]()

## Date Utility Functions

FinancePy provides several date utility functions:

- `date_range(start_dt, end_dt, tenor)`: Generate a list of dates between start and end dates
- `daily_working_day_schedule(start_dt, end_dt)`: Generate a list of working days between dates
- `datediff(d1, d2)`: Calculate the number of days between two dates
- `days_in_month(m, y)`: Get the number of days in a month
- `is_leap_year(y)`: Check if a year is a leap year

Sources: [financepy/utils/date.py:1001-1075]()

## Performance Optimization

The `Date` class includes optimizations for performance:

1. **Excel-like date representation**: Dates are stored as days since January 1, 1900
2. **Precalculated lookup tables**: Quick access to date information
3. **Vectorized operations**: Support for array operations through the `vectorisation_helper` decorator

Sources: [financepy/utils/date.py:116-196](), [financepy/utils/date.py:211-220]()

## Integration with Schedule Generation

The Date and Calendar utilities form the foundation for schedule generation, which is crucial for creating payment schedules in financial contracts. The `Schedule` class uses these utilities to generate sequences of dates according to ISDA standards.

Example of Schedule creation:
```python
schedule = Schedule(
    effective_dt,
    termination_dt,
    freq_type,
    cal_type,
    bd_type,
    dg_type
)

# Generate the actual dates
payment_dates = schedule.generate()
```

Sources: [financepy/utils/schedule.py:19-136]()

---

# Page: Schedule Generation

# Schedule Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/products/equity/equity_swap.py](financepy/products/equity/equity_swap.py)
- [financepy/products/equity/equity_swap_leg.py](financepy/products/equity/equity_swap_leg.py)
- [financepy/products/rates/ibor_deposit.py](financepy/products/rates/ibor_deposit.py)
- [financepy/products/rates/ibor_fra.py](financepy/products/rates/ibor_fra.py)
- [financepy/products/rates/ibor_lmm_products.py](financepy/products/rates/ibor_lmm_products.py)
- [financepy/products/rates/ibor_swap.py](financepy/products/rates/ibor_swap.py)
- [financepy/products/rates/swap_fixed_leg.py](financepy/products/rates/swap_fixed_leg.py)
- [financepy/products/rates/swap_float_leg.py](financepy/products/rates/swap_float_leg.py)
- [financepy/products/rates/swaps/FinFixedFixedXCcySwap.py](financepy/products/rates/swaps/FinFixedFixedXCcySwap.py)
- [financepy/products/rates/swaps/FinFixedIborXCcySwap.py](financepy/products/rates/swaps/FinFixedIborXCcySwap.py)
- [financepy/products/rates/swaps/FinIborIborSwap.py](financepy/products/rates/swaps/FinIborIborSwap.py)
- [financepy/products/rates/swaps/FinIborIborXCcySwap.py](financepy/products/rates/swaps/FinIborIborXCcySwap.py)
- [financepy/utils/date.py](financepy/utils/date.py)
- [financepy/utils/global_types.py](financepy/utils/global_types.py)
- [financepy/utils/schedule.py](financepy/utils/schedule.py)

</details>



## Introduction

The Schedule Generation system in FinancePy provides functionality for creating sequences of dates according to ISDA (International Swaps and Derivatives Association) standards. These date schedules are fundamental to financial contracts like swaps, bonds, and other derivatives, as they determine payment dates, accrual periods, and other time-related aspects of these instruments.

This page focuses specifically on the generation of date schedules. For information about date manipulation and calculations, see [Date and Calendar](#6.1).

## Schedule Class Overview

The core of the Schedule Generation system is the `Schedule` class, which takes key parameters to generate a sequence of dates that follow ISDA conventions.

```mermaid
classDiagram
    class Schedule {
        +effective_dt: Date
        +termination_dt: Date
        +freq_type: FrequencyTypes
        +cal_type: CalendarTypes
        +bd_type: BusDayAdjustTypes
        +dg_type: DateGenRuleTypes
        +end_of_month: bool
        +adjusted_dts: List[Date]
        +generate()
        +schedule_dts()
    }
    
    Schedule --> Date: "uses"
    Schedule --> Calendar: "uses"
    Schedule --> FrequencyTypes: "uses"
    Schedule --> DateGenRuleTypes: "uses"
    Schedule --> BusDayAdjustTypes: "uses"
```

Sources: [financepy/utils/schedule.py:20-40](). [financepy/utils/schedule.py:125-137]()

### Key Parameters

The `Schedule` class accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `effective_dt` | `Date` | Start date of the schedule (also known as the effective date) |
| `termination_dt` | `Date` | End date of the schedule (unadjusted) |
| `freq_type` | `FrequencyTypes` | Frequency of dates (ANNUAL, SEMI_ANNUAL, QUARTERLY, etc.) |
| `cal_type` | `CalendarTypes` | Calendar to use for holidays (WEEKEND, TARGET, etc.) |
| `bd_type` | `BusDayAdjustTypes` | Business day adjustment convention (FOLLOWING, MODIFIED_FOLLOWING, etc.) |
| `dg_type` | `DateGenRuleTypes` | Date generation rule (BACKWARD, FORWARD) |
| `adjust_termination_dt` | `bool` | Whether to adjust the termination date for business days |
| `end_of_month` | `bool` | Whether to follow end-of-month convention |

Sources: [financepy/utils/schedule.py:27-40]()

## Date Generation Process

The schedule generation process follows specific ISDA conventions for creating date sequences. The process differs based on whether a forward or backward date generation rule is used.

```mermaid
flowchart TD
    Start["Start Schedule Generation"]
    ReadParams["Read Input Parameters"]
    CheckRule["Check Generation Rule"]
    Forward["Forward Generation Rule"]
    Backward["Backward Generation Rule"]
    GenerateForward["Generate dates forward from effective date"]
    GenerateBackward["Generate dates backward from termination date"]
    AdjustDates["Adjust dates for holidays/weekends"]
    CheckEndOfMonth["Apply end-of-month convention if needed"]
    Output["Return adjusted dates sequence"]
    
    Start --> ReadParams
    ReadParams --> CheckRule
    CheckRule -- "FORWARD" --> Forward
    CheckRule -- "BACKWARD" --> Backward
    Forward --> GenerateForward
    Backward --> GenerateBackward
    GenerateForward --> CheckEndOfMonth
    GenerateBackward --> CheckEndOfMonth
    CheckEndOfMonth --> AdjustDates
    AdjustDates --> Output
```

Sources: [financepy/utils/schedule.py:139-244]()

### Backward vs Forward Generation

The two main date generation rules are:

**Backward Generation (Default)**:
- Starts from the termination date
- Moves backward in time by the specified frequency
- Stops before reaching the effective date
- More commonly used in market practice

**Forward Generation**:
- Starts from the effective date
- Moves forward in time by the specified frequency
- Stops before exceeding the termination date

Sources: [financepy/utils/schedule.py:151-208]()

### End-of-Month Convention

When the `end_of_month` flag is set to `True`:
- If the effective date is at the end of a month, all subsequent dates will be adjusted to the end of their respective months
- This is particularly important for financial instruments where payments occur at month-end

Sources: [financepy/utils/schedule.py:162-164](), [financepy/utils/schedule.py:199-200]()

## Usage in Financial Products

The Schedule Generation system is used extensively across FinancePy to create payment schedules for various financial products. Here are the key usage patterns:

```mermaid
graph TD
    subgraph "Schedule Generation System"
        Schedule["Schedule Class"]
    end
    
    subgraph "Swap Products"
        SwapFixedLeg["SwapFixedLeg"]
        SwapFloatLeg["SwapFloatLeg"]
        IborSwap["IborSwap"]
        EquitySwapLeg["EquitySwapLeg"]
        EquitySwap["EquitySwap"]
    end
    
    subgraph "Other Products"
        IborFRA["IborFRA"]
        IborDeposit["IborDeposit"]
        IborLMMProducts["IborLMMProducts"]
    end
    
    SwapFixedLeg -->|"uses"| Schedule
    SwapFloatLeg -->|"uses"| Schedule
    EquitySwapLeg -->|"uses"| Schedule
    IborLMMProducts -->|"uses"| Schedule
    
    IborSwap -->|"contains"| SwapFixedLeg
    IborSwap -->|"contains"| SwapFloatLeg
    EquitySwap -->|"contains"| EquitySwapLeg
    EquitySwap -->|"contains"| SwapFloatLeg
```

Sources: [financepy/products/rates/swap_fixed_leg.py:100-108](), [financepy/products/rates/swap_float_leg.py:96-104](), [financepy/products/equity/equity_swap_leg.py:122-130]()

### Example: Schedule in Swap Legs

In swap products, the schedule generation is used to determine payment dates for both fixed and floating legs. Here's how it's implemented in a fixed leg:

```python
# Creating a payment schedule for a fixed leg
schedule = Schedule(
    self.effective_dt,
    self.termination_dt,
    self.freq_type,
    self.cal_type,
    self.bd_type,
    self.dg_type,
    end_of_month=self.end_of_month,
)

schedule_dts = schedule.adjusted_dts
```

Once the schedule is generated, additional calculations like accrual periods, payment amounts, and discount factors are created based on these dates.

Sources: [financepy/products/rates/swap_fixed_leg.py:100-108](), [financepy/products/rates/swap_float_leg.py:96-104]()

### Example: Schedule in Equity Swaps

For equity swap legs, schedule generation follows the same pattern but may have different conventions:

```python
# Creating a payment schedule for an equity swap leg
schedule = Schedule(
    self.effective_dt,
    self.maturity_dt,
    self.freq_type,
    self.cal_type,
    self.bd_type,
    self.dg_type,
    end_of_month=self.end_of_month,
)

schedule_dts = schedule.adjusted_dts
```

Sources: [financepy/products/equity/equity_swap_leg.py:122-130]()

## Key Implementation Details

### Date Generation Algorithm

The core of the Schedule class is the `generate()` method, which implements the date generation algorithm:

1. Create a calendar instance based on the specified calendar type
2. Calculate the number of months between dates based on the frequency
3. Generate unadjusted dates using either forward or backward rule
4. Apply end-of-month convention if specified
5. Adjust dates for business days according to the calendar and business day adjustment type
6. Perform additional checks to ensure dates are monotonically increasing and unique

Sources: [financepy/utils/schedule.py:139-244]()

### Business Day Adjustments

After the raw schedule is generated, each date is adjusted according to the specified business day adjustment convention:

```python
# Adjusting dates for business days
dt = calendar.adjust(unadjusted_schedule_dts[flow_num - i - 1], self.bd_type)
self.adjusted_dts.append(dt)
```

Sources: [financepy/utils/schedule.py:179-183]()

### Termination Date Handling

The termination date is handled specially:

- By default, it's not adjusted for business days in swaps (market standard)
- It can be adjusted if `adjust_termination_dt` is set to `True` (standard for CDS)
- The adjusted termination date is called the maturity date

```python
if self.adjust_termination_dt is True:
    self.termination_dt = calendar.adjust(
        self.termination_dt, self.bd_type
    )
    self.adjusted_dts[-1] = self.termination_dt
```

Sources: [financepy/utils/schedule.py:216-222]()

## Common Usage Patterns

### Standard Swap Schedule

The most common usage of the Schedule class is in interest rate swaps:

```mermaid
sequenceDiagram
    participant IborSwap as "IborSwap"
    participant SwapFixedLeg as "SwapFixedLeg"
    participant SwapFloatLeg as "SwapFloatLeg"
    participant Schedule as "Schedule"
    participant Calendar as "Calendar"
    
    IborSwap->>SwapFixedLeg: "Create fixed leg"
    IborSwap->>SwapFloatLeg: "Create floating leg"
    SwapFixedLeg->>Schedule: "Generate fixed leg dates"
    SwapFloatLeg->>Schedule: "Generate floating leg dates"
    Schedule->>Calendar: "Adjust dates for holidays"
    Calendar-->>Schedule: "Return adjusted dates"
    Schedule-->>SwapFixedLeg: "Return payment schedule"
    Schedule-->>SwapFloatLeg: "Return payment schedule"
    SwapFixedLeg->>SwapFixedLeg: "Calculate payment amounts"
    SwapFloatLeg->>SwapFloatLeg: "Calculate payment amounts"
```

Sources: [financepy/products/rates/ibor_swap.py:88-101](), [financepy/products/rates/ibor_swap.py:103-116]()

### Equity Swap Schedule

For equity swaps, the schedule is used to determine when equity returns are calculated and payments are made:

```mermaid
sequenceDiagram
    participant EquitySwap as "EquitySwap"
    participant EquitySwapLeg as "EquitySwapLeg"
    participant SwapFloatLeg as "SwapFloatLeg"
    participant Schedule as "Schedule"
    
    EquitySwap->>EquitySwapLeg: "Create equity leg"
    EquitySwap->>SwapFloatLeg: "Create floating rate leg"
    EquitySwapLeg->>Schedule: "Generate equity payment dates"
    SwapFloatLeg->>Schedule: "Generate rate payment dates"
    Schedule-->>EquitySwapLeg: "Return equity payment schedule"
    Schedule-->>SwapFloatLeg: "Return rate payment schedule"
    EquitySwapLeg->>EquitySwapLeg: "Generate payment notifications"
    EquitySwap->>EquitySwap: "Map equity notional to rate leg"
```

Sources: [financepy/products/equity/equity_swap.py:86-100](), [financepy/products/equity/equity_swap.py:103-117]()

## Additional Considerations

### Stub Periods

The Schedule class currently handles short stubs (periods that are shorter than the standard frequency) at the start or end of the schedule. Long stubs are mentioned in the code but not fully implemented yet:

```python
# TODO: Start and end date to allow for long stubs
```

Sources: [financepy/utils/schedule.py:16-17]()

### First and Next-to-Last Date Parameters

The Schedule class has parameters for `first_dt` and `next_to_last_dt` which are designed for managing long payment stubs, but these are not fully implemented yet:

```python
if first_dt is None:
    self.first_dt = effective_dt
else:
    if first_dt > effective_dt and first_dt < termination_dt:
        self.first_dt = first_dt
        print("FIRST DATE NOT IMPLEMENTED")  # TODO
    else:
        raise FinError(
            "First date must be after effective date and"
            + " before termination date"
        )
```

Sources: [financepy/utils/schedule.py:84-94](), [financepy/utils/schedule.py:96-109]()

## Summary

The Schedule Generation system in FinancePy provides a flexible and standards-compliant way to create payment and accrual schedules for financial instruments. It follows ISDA conventions and handles various special cases like end-of-month rules and business day adjustments.

The system is used extensively across different product types in FinancePy, from interest rate swaps to equity derivatives, ensuring consistent date generation according to market standards.

---

# Page: Mathematical Utilities

# Mathematical Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/__init.py](financepy/__init.py)
- [financepy/models/black_scholes_analytic.py](financepy/models/black_scholes_analytic.py)
- [financepy/models/finite_difference.py](financepy/models/finite_difference.py)
- [financepy/models/gbm_process_simulator.py](financepy/models/gbm_process_simulator.py)
- [financepy/utils/math.py](financepy/utils/math.py)
- [golden_tests/TestFinBondZeroCoupon.py](golden_tests/TestFinBondZeroCoupon.py)
- [notebooks/models/FINGBMPROCESS_generatePaths.ipynb](notebooks/models/FINGBMPROCESS_generatePaths.ipynb)
- [notebooks/models/FINITE_DIFFERENCE.ipynb](notebooks/models/FINITE_DIFFERENCE.ipynb)
- [notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb](notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb)
- [notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb](notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb)

</details>



This page documents the mathematical utility functions in FinancePy that support various financial computations. These utilities provide core mathematical operations needed for financial modeling, simulations, and analytics. For numerical solvers used in optimization and root-finding, see [Numerical Solvers](#6.4).

## Overview

The FinancePy mathematical utilities provide essential mathematical operations including statistical functions, linear algebra operations, numerical methods, and specialized financial math functions. These functions form the computational foundation for more complex financial calculations throughout the library.

```mermaid
graph TD
    subgraph "Mathematical Utilities Overview"
        StatFuncs["Statistical Functions"]
        LinAlg["Linear Algebra"]
        NumMethods["Numerical Methods"]
        FinMath["Financial Math Utils"]
    end

    StatFuncs --> |"includes"| Normal["Normal Distribution\nCalculations"]
    StatFuncs --> |"includes"| Stats["Statistical Measures"]
    
    LinAlg --> |"includes"| Matrix["Matrix Operations"]
    LinAlg --> |"includes"| Decomp["Matrix Decompositions"]
    
    NumMethods --> |"includes"| FiniteDiff["Finite Difference\nHelpers"]
    NumMethods --> |"includes"| Integration["Numerical Integration"]
    
    FinMath --> |"includes"| InterestCalc["Interest Calculations"]
    FinMath --> |"includes"| DateUtils["Calendar Support"]
```

Sources: [financepy/utils/math.py:1-759]()

## Core Statistical Functions

A key set of utilities focuses on normal distribution calculations, which are fundamental to many financial models including Black-Scholes and related derivatives pricing models.

### Normal Distribution Functions

The library provides efficient implementations of the following normal distribution functions:

| Function | Description | Implementation |
|----------|-------------|----------------|
| `N(x)` | Normal CDF (cumulative distribution function) | Fast approximation with 6-decimal accuracy |
| `n_vect(x)` | Vectorized normal CDF | Applies `N(x)` across arrays |
| `normpdf(x)` | Normal PDF (probability density function) | Standard normal density function |
| `nprime(x)` | Derivative of normal CDF | Used in option Greeks calculations |
| `n_prime_vect(x)` | Vectorized derivative of normal CDF | Vectorized version of `nprime` |
| `norminvcdf(p)` | Inverse normal CDF | Converts probability to standard normal value |
| `phi2(h1, hk, r)` | Bivariate normal CDF | For correlation calculations |

Sources: [financepy/utils/math.py:234-550]()

### Usage in Option Pricing

These statistical functions are particularly important for option pricing as shown in their use in the Black-Scholes analytical model:

```mermaid
flowchart LR
    BS["Black-Scholes\nModel"] --> |"uses"| NormalDist["Normal Distribution\nFunctions"]
    NormalDist --> |"implements"| N["N(x):\nNormal CDF"]
    NormalDist --> |"implements"| NPrime["nprime(x):\nNormal PDF"]
    
    BS --> |"calculates"| Greeks["Option Greeks"]
    Greeks --> |"requires"| Delta["Delta\n(uses N)"]
    Greeks --> |"requires"| Gamma["Gamma\n(uses nprime)"]
    Greeks --> |"requires"| Vega["Vega\n(uses nprime)"]
```

Sources: [financepy/models/black_scholes_analytic.py:20-135]()

## Linear Algebra Operations

The library includes specialized linear algebra utilities that focus on efficient implementations for financial computations.

### Matrix Operations

Key matrix operations include:

| Function | Description | Used in |
|----------|-------------|---------|
| `band_matrix_multiplication` | Efficient multiplication for banded matrices | Finite difference methods |
| `solve_tridiagonal_matrix` | Solves tridiagonal matrix systems | Option pricing, finite difference |
| `transpose_tridiagonal_matrix` | Transpose operation for tridiagonal matrices | Finite difference methods |
| `cholesky` | Wrapper for Cholesky decomposition | Correlated asset simulation |

Sources: [financepy/utils/math.py:644-758](), [financepy/models/finite_difference.py:1-282]()

## Numerical Methods Support

### Finite Difference Utilities

Several utilities support finite difference calculations for option pricing and other numerical solutions:

```mermaid
graph TD
    FiniteDiff["Finite Difference\nMethods"] --> |"implements"| dx["dx():\nFirst derivatives"]
    FiniteDiff --> |"implements"| dxx["dxx():\nSecond derivatives"]
    FiniteDiff --> |"implements"| FDMatrix["calculate_fd_matrix():\nMatrix for PDE"]
    
    FDMatrix --> |"used by"| FDRoll["fd_roll_backwards()/\nfd_roll_forwards()"]
    
    FDRoll --> |"used in"| BSFd["black_scholes_fd():\nOption pricing"]
    
    dx --> |"uses"| Bandmat["band_matrix_multiplication()"]
    dx --> |"uses"| TriSolve["solve_tridiagonal_matrix()"]
```

Sources: [financepy/models/finite_difference.py:14-156](), [financepy/utils/math.py:686-758]()

### Monte Carlo Simulation Support

The mathematical utilities provide essential functionality for Monte Carlo simulations, particularly for geometric Brownian motion processes:

```mermaid
flowchart LR
    MC["Monte Carlo\nSimulation"] --> |"uses"| GBM["GBM Process\nSimulator"]
    GBM --> |"depends on"| Cholesky["cholesky()\nDecomposition"]
    GBM --> |"depends on"| CorrMatrix["corr_matrix_generator()"]
    
    GBM --> |"implements"| PathsGen["generatePaths()\nMethods"]
    PathsGen --> |"includes"| Single["Single Asset\nSimulation"]
    PathsGen --> |"includes"| Multiple["Multiple Asset\nSimulation"]
```

Sources: [financepy/models/gbm_process_simulator.py:1-235](), [financepy/utils/math.py:644-666]()

## Financial Calculation Utilities

Several mathematical functions support specific financial calculations.

### Interest and NPV Calculations

| Function | Description | Use Case |
|----------|-------------|----------|
| `npv` | Net present value calculation | Cash flow valuation |
| `accrued_interpolator` | Accrued interest calculation | Bond pricing |
| `pair_gcd` | Greatest common divisor helper | Various financial calculations |

Sources: [financepy/utils/math.py:24-45](), [financepy/utils/math.py:207-222](), [financepy/utils/math.py:673-680]()

### Testing and Validation Functions

These functions help ensure correctness of financial calculations:

| Function | Description |
|----------|-------------|
| `test_monotonicity` | Ensures arrays (like yield curves) are strictly increasing |
| `test_range` | Verifies values are within expected bounds |
| `scale` | Scales elements for transformations |

Sources: [financepy/utils/math.py:62-93]()

## Usage Patterns

The mathematical utilities are heavily used across the library in three main ways:

1. **Direct usage in financial models**: Black-Scholes and other models directly call these functions
2. **Support for numerical methods**: Finite difference and Monte Carlo methods rely on these utilities
3. **Helper functions in financial products**: Bond, option, and other product implementations use these for calculations

Example from the Black-Scholes analytical implementation:

```python
# This shows how the normal CDF (N function) and its derivative are used
# to calculate option prices and Greeks
value = phi * ss * N(phi * d1) - phi * kk * N(phi * d2)  # Option price calculation
delta = phi * np.exp(-q * t) * n_vect(phi * d1)  # Delta calculation
gamma = np.exp(-q * t) * n_prime_vect(d1) / s / v_sqrt_t  # Gamma calculation
```

Sources: [financepy/models/black_scholes_analytic.py:58-111]()

## Performance Considerations

The mathematical utilities are optimized in several ways:

1. Use of **Numba** for just-in-time compilation (with `@njit`, `@vectorize` decorators)
2. Specialized implementations of functions like `N(x)` for performance
3. Vectorized operations with NumPy for efficient array processing
4. Memory-efficient implementations of matrix operations for large-scale problems

Sources: [financepy/utils/math.py:7-9](), [financepy/utils/math.py:304-308]()

## Integration with Other Library Components

```mermaid
flowchart TD
    MathUtils["Mathematical Utilities"] --> |"supports"| Models["Financial Models"]
    MathUtils --> |"supports"| Products["Financial Products"]
    MathUtils --> |"supports"| Simulations["Market Simulations"]
    
    Models --> |"includes"| BS["BlackScholesAnalytic"]
    Models --> |"includes"| FD["FiniteDifference"]
    Models --> |"includes"| MC["MonteCarloModels"]
    
    Products --> |"includes"| Options["Options Pricing"]
    Products --> |"includes"| Bonds["Bond Analytics"]
    
    Simulations --> |"includes"| GBM["GBM Process"]
    Simulations --> |"includes"| Assets["Multi-Asset\nSimulations"]
```

Sources: [financepy/models/black_scholes_analytic.py:1-590](), [financepy/models/finite_difference.py:1-282](), [financepy/models/gbm_process_simulator.py:1-235]()

---

# Page: Numerical Solvers

# Numerical Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinancePyManual.pdf](FinancePyManual.pdf)
- [docs/FinancePyManual.pdf](docs/FinancePyManual.pdf)
- [docs/head.tex](docs/head.tex)
- [docs/make_user_guide.py](docs/make_user_guide.py)
- [financepy/models/finite_difference_PSOR.py](financepy/models/finite_difference_PSOR.py)
- [financepy/utils/solver_nm.py](financepy/utils/solver_nm.py)
- [notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb](notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb)

</details>



This page documents the numerical solver components in FinancePy, which are essential tools for finding solutions to equations, optimization problems, and differential equations that arise in financial modeling. These solvers form a critical part of the utilities infrastructure, enabling many of the valuation and calibration features throughout the library.

For information about mathematical utilities more broadly, see [Mathematical Utilities](#6.3).

## Overview

Numerical solvers in FinancePy are used for three main types of problems:

1. **Root-finding problems** - Finding values that make a function equal to zero
2. **Optimization problems** - Finding values that minimize or maximize a function
3. **Differential equation problems** - Solving partial differential equations (PDEs) that appear in option pricing

These solvers are primarily located in the utility modules and are leveraged by the higher-level pricing models.

```mermaid
graph TD
    subgraph "Numerical Solvers"
        Root["Root-Finding Solvers"]
        Opt["Optimization Solvers"]
        PDE["PDE Solvers"]
    end
    
    Root -->|"implements"| Newton["Newton-Raphson Method"]
    Root -->|"implements"| Bisection["Bisection Method"]
    
    Opt -->|"implements"| NelderMead["Nelder-Mead Method"]
    Opt -->|"implements"| CG["Conjugate Gradient Method"]
    
    PDE -->|"implements"| PSOR["Projected Successive Over-Relaxation"]
    
    subgraph "Usage"
        Models["Pricing Models"]
        Calib["Calibration"]
        Products["Financial Products"]
    end
    
    Models -->|"uses"| PDE
    Models -->|"uses"| Root
    Calib -->|"uses"| Opt
    Products -->|"uses"| Models
```

Sources: [financepy/utils/solver_nm.py](), [financepy/models/finite_difference_PSOR.py](), [docs/FinancePyManual.pdf]()

## Optimization Solvers

Optimization solvers find input values that minimize or maximize a specific objective function. These are particularly useful in model calibration where parameters are adjusted to match market prices.

### Nelder-Mead Method

The Nelder-Mead method, implemented in `solver_nm.py`, is a derivative-free optimization algorithm that minimizes an objective function in a multidimensional space. It's particularly useful when derivatives are unavailable or expensive to compute.

```mermaid
flowchart TD
    Start["Initialize Simplex"] --> Evaluate["Evaluate Function at Vertices"]
    Evaluate --> Sort["Sort Vertices by Function Value"]
    Sort --> Centroid["Calculate Centroid of Best Points"]
    Centroid --> Reflect["Reflect Worst Point"]
    
    Reflect --> CheckReflect{"Is Reflected Point\nBetter Than Best?"}
    CheckReflect -->|"No"| CheckSecondBest{"Is Reflected Point\nBetter Than Second Worst?"}
    CheckReflect -->|"Yes"| Expand["Try Expansion"]
    
    Expand --> CheckExpand{"Is Expanded Point\nBetter Than Reflected?"}
    CheckExpand -->|"Yes"| ReplaceWorst1["Replace Worst with\nExpanded Point"]
    CheckExpand -->|"No"| ReplaceWorst2["Replace Worst with\nReflected Point"]
    
    CheckSecondBest -->|"Yes"| ReplaceWorst3["Replace Worst with\nReflected Point"]
    CheckSecondBest -->|"No"| Contract["Try Contraction"]
    
    Contract --> CheckContract{"Is Contracted Point\nBetter Than Worst?"}
    CheckContract -->|"Yes"| ReplaceWorst4["Replace Worst with\nContracted Point"]
    CheckContract -->|"No"| Shrink["Shrink Simplex"]
    
    ReplaceWorst1 --> Converge
    ReplaceWorst2 --> Converge
    ReplaceWorst3 --> Converge
    ReplaceWorst4 --> Converge
    Shrink --> Converge
    
    Converge{"Check\nConvergence"} -->|"Not Converged"| Sort
    Converge -->|"Converged"| End["Return Best Point"]
```

The Nelder-Mead algorithm in FinancePy is JIT-compiled using Numba for performance and includes the following key components:

- **Simplex initialization**: Creates an initial simplex around the starting point
- **Transformation operations**: Implements reflection, expansion, contraction, and shrinking
- **Bound constraints**: Supports optimization within specified parameter bounds
- **Convergence criteria**: Uses function value and domain-based tolerance checks

The implementation is most notably used for calibrating volatility surfaces in FX and equity markets.

Key implementation details:
- The main function `nelder_mead()` is defined at [financepy/utils/solver_nm.py:30-265]()
- Simplex initialization occurs at [financepy/utils/solver_nm.py:271-308]()
- Parameter validation is performed at [financepy/utils/solver_nm.py:314-355]()

Sources: [financepy/utils/solver_nm.py:25-265]()

### Conjugate Gradient Method

FinancePy also implements the Conjugate Gradient (CG) method, which is an algorithm for solving systems of linear equations and optimization problems. Unlike Nelder-Mead, the CG method leverages gradient information and is particularly effective for large-scale optimization problems with many parameters.

The CG method is primarily used for calibration problems in FinancePy, particularly when dealing with more complex models with many parameters.

Sources: [docs/FinancePyManual.pdf]()

## PDE Solvers

Partial Differential Equation (PDE) solvers are used extensively in option pricing models. FinancePy implements the Projected Successive Over-Relaxation (PSOR) method for solving the Black-Scholes PDE.

### Projected Successive Over-Relaxation (PSOR)

The PSOR algorithm is used to solve PDEs that arise in finite difference methods for option pricing, particularly for American options where early exercise creates a free boundary problem.

```mermaid
flowchart TD
    Start["Setup PDE Grid"] --> InitMatrix["Initialize Finite Difference Matrix"]
    InitMatrix --> Explicit["Calculate Explicit Matrix"]
    Explicit --> Implicit["Calculate Implicit Matrix"]
    Implicit --> TimeSteps["Loop Through Time Steps"]
    
    TimeSteps --> PSOR["Apply PSOR Algorithm"]
    PSOR --> Iter["Iterate Until Convergence"]
    
    subgraph "PSOR_Algorithm"
        Iter --> CalcNext["Calculate Next Iteration"]
        CalcNext --> Relax["Apply Relaxation"]
        Relax --> Check["Check Convergence"] 
        Check -->|"Not Converged"| CalcNext
        Check -->|"Converged"| EndIter["Return Solution"]
    end
    
    PSOR --> EarlyEx{"Check Early Exercise\n(for American Options)"}
    EarlyEx -->|"Apply Constraints"| NextTimeStep["Move to Next Time Step"]
    NextTimeStep -->|"Continue"| TimeSteps
    NextTimeStep -->|"Complete"| End["Return Option Price"]
```

The PSOR implementation in FinancePy:

- Solves the Black-Scholes PDE using a finite difference grid
- Handles both European and American option types
- Uses an adaptive relaxation parameter (omega) to speed up convergence
- Is optimized with Numba JIT compilation for performance

Key implementation details:
- The main function `black_scholes_fd_PSOR()` is defined at [financepy/models/finite_difference_PSOR.py:11-87]()
- The core PSOR algorithm is implemented in `PSOR()` at [financepy/models/finite_difference_PSOR.py:105-150]()
- The function `PSOR_roll_backwards()` handles the time-stepping at [financepy/models/finite_difference_PSOR.py:93-99]()

Sources: [financepy/models/finite_difference_PSOR.py:11-150](), [notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb:66-71]()

## Root-Finding Solvers

Root-finding solvers are used to find the zeros of a function. In financial applications, these are frequently used for finding implied volatilities, yield-to-maturities, and other parameters where an equation must be solved.

### Newton-Raphson Method

The Newton-Raphson method is an iterative approach for finding successively better approximations to the roots of a real-valued function. It uses the function value and its derivative to quickly converge to a solution.

In FinancePy, this method is primarily used for:
- Finding implied volatilities from option prices
- Calculating yields from bond prices
- Solving for forward rates in interest rate models

### Bisection Method

The Bisection method is a more robust but slower root-finding algorithm that is guaranteed to converge if the function changes sign within the search interval. It works by repeatedly dividing the interval and selecting the subinterval where the function changes sign.

FinancePy uses the Bisection method as a fallback when more efficient methods like Newton-Raphson fail to converge.

Sources: [docs/FinancePyManual.pdf]()

## Integration with FinancePy Architecture

The numerical solvers are integrated into the broader FinancePy architecture, serving as fundamental utilities for more complex calculations.

```mermaid
flowchart TD
    subgraph "FinancePy Structure"
        Utils["Utilities"]
        Models["Models"]
        Products["Products"]
        Market["Market Data"]
    end
    
    subgraph "Numerical Solvers" 
        NM["Nelder-Mead\n(solver_nm.py)"]
        CG["Conjugate Gradient\n(solver_cg.py)"]
        OneD["One-Dimensional Solvers\n(solver_1d.py)"]
        PSOR["PSOR\n(finite_difference_PSOR.py)"]
    end
    
    Utils -->|"contains"| NM
    Utils -->|"contains"| CG
    Utils -->|"contains"| OneD
    Models -->|"contains"| PSOR
    
    NM -->|"used for"| VolCal["Volatility Surface Calibration"]
    CG -->|"used for"| ModelCal["Model Parameter Calibration"]
    OneD -->|"used for"| Prices["Implied Parameters from Prices"]
    PSOR -->|"used for"| AmOpt["American Option Pricing"]
    
    VolCal -->|"enhances"| Market
    ModelCal -->|"enhances"| Models
    Prices -->|"enhances"| Products
    AmOpt -->|"enhances"| Products
```

Sources: [financepy/utils/solver_nm.py](), [financepy/models/finite_difference_PSOR.py](), [docs/FinancePyManual.pdf]()

## Usage Examples

### Using PSOR for Option Pricing

The PSOR solver is primarily used for pricing American options using the finite difference method. Here's an example of how it's used in the codebase:

```python
# From notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb
res = black_scholes_fd_PSOR(spot_price=stock_price, volatility=volatility,
                           time_to_expiry=time_to_expiry,
                           strike_price=100.0, risk_free_rate=risk_free_rate,
                           dividend_yield=dividend_yield, digital=0,
                           option_type=option_type, smooth=0, theta=0.5, wind=0,
                           num_std=5, num_time_steps=None, num_samples=num_samples)
```

### Using Nelder-Mead for Optimization

The Nelder-Mead optimizer is typically used for calibrating model parameters to match market prices:

```python
# Example of how Nelder-Mead would be used
result = nelder_mead(objective_function, initial_parameters, 
                     bounds=parameter_bounds, tol_f=1e-6)
```

Sources: [notebooks/models/FINITE_DIFFERENCE_PSOR.ipynb:66-71](), [financepy/utils/solver_nm.py:30-36]()

## Performance Considerations

The numerical solvers in FinancePy are designed with performance in mind:

1. **JIT Compilation**: Both Nelder-Mead and PSOR implementations use Numba's just-in-time compilation to achieve near-C performance speeds.

2. **Adaptive Parameters**: 
   - The PSOR implementation uses an adaptive relaxation parameter (omega) that adjusts based on convergence speed.
   - Nelder-Mead uses configurable parameters for reflection, expansion, contraction, and shrinking.

3. **Early Termination**:
   - Both solvers implement convergence checks to stop iterations when sufficient accuracy is achieved.
   - Additional maximum iteration limits prevent infinite loops.

4. **Memory Efficiency**:
   - The implementations are designed to minimize memory allocation during the solution process.
   - In-place modifications are used where possible to avoid unnecessary copying.

Sources: [financepy/utils/solver_nm.py:30-265](), [financepy/models/finite_difference_PSOR.py:11-87]()

## Summary

The numerical solvers in FinancePy provide essential computational tools for solving equations, optimization problems, and differential equations that are fundamental to financial modeling. These solvers are implemented with a focus on performance, robustness, and accuracy to support the valuation and risk analysis capabilities of the library.

The primary solvers include:
- Nelder-Mead and Conjugate Gradient methods for optimization
- Newton-Raphson and Bisection methods for root-finding
- Projected Successive Over-Relaxation (PSOR) for solving PDEs in option pricing

These solvers are integrated throughout the library and provide the mathematical foundation for many of the more complex financial calculations.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FinancePyManual.pdf](FinancePyManual.pdf)
- [README.md](README.md)
- [docs/FinancePyManual.pdf](docs/FinancePyManual.pdf)
- [docs/head.tex](docs/head.tex)
- [docs/make_user_guide.py](docs/make_user_guide.py)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/utils/solver_nm.py](financepy/utils/solver_nm.py)
- [version.py](version.py)

</details>



This page provides practical examples of how to use FinancePy for various financial tasks, including bond pricing, option pricing, curve construction, and risk management. These examples demonstrate the core equation of FinancePy: VALUATION = PRODUCT + MODEL + MARKET. For a detailed explanation of the architecture behind this equation, see [Architecture](#2).

## Overview of Using FinancePy

FinancePy can be installed using pip:

```
pip install financepy
```

To upgrade an existing installation:

```
pip install --upgrade financepy
```

The typical workflow for using FinancePy involves:

1. Creating financial products
2. Defining market data
3. Selecting pricing models
4. Calculating valuations and risk metrics

```mermaid
graph TD
    subgraph "FinancePy Workflow"
        A["1. Define Product"] --> D["4. Valuation/Risk"]
        B["2. Define Market Data"] --> D
        C["3. Select Model"] --> D
    end
```

Sources: [README.md:4-15](), [README.md:75-77]()

## Bond Pricing Examples

### Creating and Pricing a Fixed-Rate Bond

To price a bond, you need to:
1. Create a bond object specifying its characteristics
2. Define a valuation date
3. Calculate prices, yields, and risk measures

```mermaid
flowchart LR
    subgraph "Bond Pricing Process"
        direction LR
        A["Create Bond Instance"] --> B["Calculate Clean/Dirty Price"]
        B --> C["Calculate Yield to Maturity"]
        B --> D["Calculate Risk Measures\n(Duration, Convexity)"]
    end

    subgraph "Required Components"
        direction TB
        E["Bond Parameters\n- Issue Date\n- Maturity Date\n- Coupon Rate\n- Frequency\n- Day Count"]
        F["Market Data\n- Settlement Date\n- Discount Curve\n- Yield"]
    end

    E --> A
    F --> B
```

Sources: [financepy/products/bonds/bond.py:95-166]()

### Calculating Bond Yields and Prices

FinancePy offers multiple conventions for calculating bond yields and prices:

| Convention | Description | Use Case |
|------------|-------------|----------|
| UK_DMO | UK Debt Management Office | UK Gilts |
| US_TREASURY | US Treasury | US Treasury Bonds |
| US_STREET | US Street Convention | Corporate Bonds |
| CFETS | China Foreign Exchange Trade System | Chinese Bonds |

Here's how to calculate a bond's dirty price from yield to maturity:

```python
# Create a bond
bond = Bond(issue_dt, maturity_dt, coupon, freq_type, dc_type)

# Calculate dirty price from yield
dirty_price = bond.dirty_price_from_ytm(settle_dt, ytm, YTMCalcType.UK_DMO)

# Calculate clean price from yield
clean_price = bond.clean_price_from_ytm(settle_dt, ytm, YTMCalcType.UK_DMO)

# Calculate yield from price
ytm = bond.yield_to_maturity(settle_dt, clean_price, YTMCalcType.US_TREASURY)
```

Sources: [financepy/products/bonds/bond.py:240-309](), [financepy/products/bonds/bond.py:593-733]()

### Bond Risk Measures

FinancePy supports various bond risk metrics:

```python
# Calculate dollar duration (DV01)
dollar_duration = bond.dollar_duration(settle_dt, ytm)

# Calculate Macauley duration
macauley_duration = bond.macauley_duration(settle_dt, ytm)

# Calculate modified duration
modified_duration = bond.modified_duration(settle_dt, ytm)

# Calculate convexity
convexity = bond.convexity_from_ytm(settle_dt, ytm)

# Calculate key rate durations
key_rate_tenors, key_rate_durations = bond.key_rate_durations(settle_dt, ytm)
```

Sources: [financepy/products/bonds/bond.py:366-571]()

## Option Pricing Examples

### Pricing Equity Options

FinancePy provides classes for various types of equity options such as vanilla options, barrier options, American options, and more. Here's the general approach to pricing equity options:

```mermaid
flowchart LR
    subgraph "Equity Option Pricing"
        A["Define Option Parameters"] --> B["Create Option Object"]
        B --> C["Select Pricing Model"]
        C --> D["Provide Market Data"]
        D --> E["Calculate Option Value and Greeks"]
    end

    subgraph "Option Types"
        F["EquityVanillaOption"]
        G["EquityBarrierOption"]
        H["EquityAmericanOption"]
        I["EquityAsianOption"]
        J["EquityDigitalOption"]
    end

    subgraph "Models"
        K["BlackScholes"]
        L["FiniteDifference"]
        M["Tree Models"]
        N["Monte Carlo"]
    end

    subgraph "Market Data"
        O["Stock Price"]
        P["DiscountCurve"]
        Q["EquityVolSurface"]
        R["DividendCurve"]
    end
```

Sources: [README.md:35-36]()

### Option Pricing Process

The typical process for pricing an option follows these steps:

1. Create the option object specifying terms
2. Select a pricing model (e.g., Black-Scholes, Monte Carlo)
3. Provide market data (e.g., stock price, discount curve, volatility)
4. Calculate the option value and risk measures (Greeks)

Here's an example of the classes and methods you might use:

```python
# Create the option
option = EquityVanillaOption(expiry_dt, strike_price, option_type)

# Select model
model = BlackScholes(volatility)

# Provide market data
stock_price = 100.0
discount_curve = DiscountCurve(value_dt, discount_factors)
dividend_curve = DiscountCurve(value_dt, dividend_factors)

# Calculate price and Greeks
price = option.value(value_dt, stock_price, discount_curve, dividend_curve, model)
delta = option.delta(value_dt, stock_price, discount_curve, dividend_curve, model)
gamma = option.gamma(value_dt, stock_price, discount_curve, dividend_curve, model)
```

Sources: [README.md:36]()

## Curve Construction Examples

### Building Discount Curves

FinancePy offers several types of discount curves for present value calculations:

```mermaid
flowchart TD
    subgraph "Discount Curve Types"
        A["DiscountCurve (Base Class)"]
        A --> B["DiscountCurveFlat"]
        A --> C["DiscountCurveNS (Nelson-Siegel)"]
        A --> D["DiscountCurvePWF (Piecewise Flat)"]
        A --> E["DiscountCurvePWL (Piecewise Linear)"]
        A --> F["DiscountCurveZeros (From Zero Rates)"]
    end

    subgraph "Curve Construction Process"
        G["1. Select Instruments\n- Deposits\n- FRAs\n- Swaps\n- Bonds"]
        H["2. Define Bootstrap Method"]
        I["3. Build Curve"]
        J["4. Interpolate as Needed"]
        
        G --> H
        H --> I
        I --> J
    end
```

Sources: [README.md:70]()

### Creating Volatility Surfaces

Volatility surfaces map volatilities across strikes and expirations:

```python
# Create a volatility surface for equity options
equity_vol_surface = EquityVolSurface(value_dt, stock_price, strikes, expiry_dts, volatilities)

# Create a volatility surface for FX options
fx_vol_surface = FXVolSurface(value_dt, spot_fx_rate, currency_pair, volatilities, strikes, expiry_dts)

# Create a volatility surface for swaptions
swaption_vol_surface = SwaptionVolSurface(value_dt, volatilities, strikes, expiry_dts, swap_tenors)
```

Sources: [README.md:36]()

## Risk Management Examples

### Calculating Greeks

Greeks measure the sensitivity of option prices to various factors:

| Greek | Measures Sensitivity To | Calculation Method |
|-------|-------------------------|-------------------|
| Delta | Underlying Price | option.delta() |
| Gamma | Delta Change | option.gamma() |
| Vega | Volatility | option.vega() |
| Theta | Time Decay | option.theta() |
| Rho | Interest Rates | option.rho() |

```mermaid
flowchart LR
    subgraph "Risk Measurement Process"
        A["Financial Instrument"] --> B["Calculate Price"]
        B --> C["Calculate Risk Metrics"]
        C --> D1["First-Order Greeks\n- Delta\n- Theta\n- Rho\n- Vega"]
        C --> D2["Second-Order Greeks\n- Gamma\n- Vanna\n- Volga"]
        C --> D3["Scenario Analysis"]
    end
```

Sources: [README.md:43-45]()

### Portfolio Risk Analysis

For portfolio risk management, FinancePy allows you to:

1. Aggregate positions across multiple instruments
2. Calculate portfolio-level risk measures
3. Run scenario analyses and stress tests

```python
# Create a portfolio of instruments
portfolio = BondPortfolio()
portfolio.add(bond1, notional1)
portfolio.add(bond2, notional2)

# Calculate portfolio value
value = portfolio.value(value_dt, discount_curve)

# Calculate portfolio risk
duration = portfolio.duration(value_dt, discount_curve)
convexity = portfolio.convexity(value_dt, discount_curve)
```

Sources: [README.md:46]()

## Practical Integration Example

This example shows how the three components (Product, Model, Market) work together:

```mermaid
graph TD
    subgraph "Complete Bond Valuation Example"
        P1["1. Create Bond\nBond(issue_dt, maturity_dt, coupon, freq_type, dc_type)"]
        M1["2. Choose Valuation Method\n- Yield to Maturity\n- Discount Curve"]
        MD1["3. Provide Market Data\n- Settlement Date\n- Discount Curve or Yield"]
        V1["4. Calculate Value and Risk\n- Price\n- Duration\n- Convexity"]
        
        P1 --> V1
        M1 --> V1
        MD1 --> V1
    end

    subgraph "Complete Option Valuation Example"
        P2["1. Create Option\nEquityVanillaOption(expiry_dt, strike_price, option_type)"]
        M2["2. Choose Model\nBlackScholes(volatility)"]
        MD2["3. Provide Market Data\n- Stock Price\n- Discount Curve\n- Volatility Surface"]
        V2["4. Calculate Value and Risk\n- Price\n- Delta, Gamma\n- Vega, Theta"]
        
        P2 --> V2
        M2 --> V2
        MD2 --> V2
    end
```

Sources: [README.md:75-77]()

## Conclusion

This page has demonstrated how to use FinancePy for various financial tasks. The library follows a consistent pattern where valuation is the result of combining a product definition, a model, and market data. For more detailed examples, refer to the specific sections on [Bonds](#3.1), [Equity Products](#3.2), [FX Products](#3.3), and [Interest Rate Products](#3.4).

Remember that FinancePy is designed to be both easy to use and transparent, allowing users to examine the underlying calculations while still achieving good performance through Numba optimization.

Sources: [README.md:31-58](), [__init__.py:1-11](), [version.py:1-2]()

---

# Page: Bond Pricing

# Bond Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [financepy/__init__.py](financepy/__init__.py)
- [financepy/models/bdt_tree.py](financepy/models/bdt_tree.py)
- [financepy/models/bk_tree.py](financepy/models/bk_tree.py)
- [financepy/models/hw_tree.py](financepy/models/hw_tree.py)
- [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)
- [financepy/products/bonds/bond_annuity.py](financepy/products/bonds/bond_annuity.py)
- [financepy/products/bonds/bond_callable.py](financepy/products/bonds/bond_callable.py)
- [financepy/products/bonds/bond_convertible.py](financepy/products/bonds/bond_convertible.py)
- [financepy/products/bonds/bond_frn.py](financepy/products/bonds/bond_frn.py)
- [financepy/products/bonds/bond_future.py](financepy/products/bonds/bond_future.py)
- [financepy/products/bonds/bond_mortgage.py](financepy/products/bonds/bond_mortgage.py)
- [financepy/products/bonds/bond_option.py](financepy/products/bonds/bond_option.py)
- [financepy/products/bonds/bond_yield_curve.py](financepy/products/bonds/bond_yield_curve.py)
- [financepy/products/bonds/bond_zero.py](financepy/products/bonds/bond_zero.py)
- [financepy/products/bonds/bond_zero_curve.py](financepy/products/bonds/bond_zero_curve.py)
- [financepy/products/bonds/yield_curve.py](financepy/products/bonds/yield_curve.py)
- [financepy/products/credit/cds_basket.py](financepy/products/credit/cds_basket.py)
- [financepy/products/credit/cds_tranche.py](financepy/products/credit/cds_tranche.py)
- [financepy/products/equity/equity_cliquet_option.py](financepy/products/equity/equity_cliquet_option.py)
- [financepy/products/fx/fx_forward.py](financepy/products/fx/fx_forward.py)
- [financepy/products/rates/callable_swap.py](financepy/products/rates/callable_swap.py)
- [financepy/products/rates/ibor_bermudan_swaption.py](financepy/products/rates/ibor_bermudan_swaption.py)
- [financepy/products/rates/ibor_swaption.py](financepy/products/rates/ibor_swaption.py)
- [version.py](version.py)

</details>



This document covers the methodologies and implementations for pricing various types of bonds in the FinancePy library. It explains the core bond classes, pricing methodologies, yield calculations, and risk metrics. For information about bond options, see [Bond Options](#7.2).

## Core Bond Classes

FinancePy provides several bond classes to represent different types of bonds with varying cash flow structures and features:

```mermaid
classDiagram
    class "Bond" {
        +dirty_price_from_ytm()
        +clean_price_from_ytm()
        +yield_to_maturity()
        +dirty_price_from_discount_curve()
        +modified_duration()
        +convexity_from_ytm()
    }
    
    class "BondZero" {
        +dirty_price_from_ytm()
        +clean_price_from_ytm()
        +yield_to_maturity()
    }
    
    class "BondAnnuity" {
        +clean_price_from_discount_curve()
        +dirty_price_from_discount_curve()
    }
    
    class "BondCallable" {
        +value()
    }
    
    class "BondConvertible" {
        +value()
    }
    
    class "BondFRN" {
        +dirty_price_from_dm()
        +clean_price_from_dm()
        +discount_margin()
    }
```

Sources: [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py), [financepy/products/bonds/bond_zero.py](financepy/products/bonds/bond_zero.py), [financepy/products/bonds/bond_annuity.py](financepy/products/bonds/bond_annuity.py), [financepy/products/bonds/bond_callable.py](financepy/products/bonds/bond_callable.py), [financepy/products/bonds/bond_convertible.py](financepy/products/bonds/bond_convertible.py), [financepy/products/bonds/bond_frn.py](financepy/products/bonds/bond_frn.py)

### Standard Fixed Coupon Bond

The `Bond` class represents a standard fixed coupon bullet bond with regular coupon payments and a principal payment at maturity. It requires the following key information:

- Issue date
- Maturity date
- Coupon rate
- Frequency type
- Day count convention

```python
bond = Bond(issue_dt, maturity_dt, coupon, freq_type, dc_type)
```

Sources: [financepy/products/bonds/bond.py:95-166](financepy/products/bonds/bond.py:95-166)

### Zero Coupon Bond

The `BondZero` class represents a zero coupon bond that doesn't pay periodic coupons but is issued at a discount to its face value.

```python
zero_bond = BondZero(issue_dt, maturity_dt, issue_price)
```

Sources: [financepy/products/bonds/bond_zero.py:52-94](financepy/products/bonds/bond_zero.py:52-94)

### Annuity Bond

The `BondAnnuity` class represents a bond that makes regular payments with a mixture of interest and principal in each payment.

```python
annuity_bond = BondAnnuity(maturity_dt, cpn, freq_type)
```

Sources: [financepy/products/bonds/bond_annuity.py:20-48](financepy/products/bonds/bond_annuity.py:20-48)

## Bond Pricing Methodologies

### Yield-Based Pricing

The most common way to price bonds is using yield to maturity (YTM). The yield to maturity is the single discount rate that makes the present value of all future cash flows equal to the current price.

```mermaid
flowchart TD
    A["Clean Price"] --> B["Add Accrued Interest"]
    B --> C["Dirty Price"]
    D["Yield to Maturity"] --> E["Calculate PV of Cash Flows"]
    E --> C
    F["Coupon Dates"] --> E
    G["Coupon Amounts"] --> E
```

FinancePy supports multiple YTM calculation conventions:

| Convention | Description |
|------------|-------------|
| UK_DMO     | UK Debt Management Office |
| US_STREET  | US Street Convention |
| US_TREASURY| US Treasury Convention |
| CFETS      | China Foreign Exchange Trade System |

Sources: [financepy/products/bonds/bond.py:240-347](financepy/products/bonds/bond.py:240-347), [financepy/products/bonds/bond.py:593-605](financepy/products/bonds/bond.py:593-605), [financepy/products/bonds/bond.py:687-733](financepy/products/bonds/bond.py:687-733)

#### Calculating Price from YTM

The `dirty_price_from_ytm` method calculates the full (dirty) price of a bond from its yield to maturity using the specified convention:

```python
dirty_price = bond.dirty_price_from_ytm(settle_dt, ytm, convention)
```

The clean price can then be calculated by subtracting the accrued interest:

```python
clean_price = bond.clean_price_from_ytm(settle_dt, ytm, convention)
```

Sources: [financepy/products/bonds/bond.py:240-347](financepy/products/bonds/bond.py:240-347), [financepy/products/bonds/bond.py:593-605](financepy/products/bonds/bond.py:593-605)

#### Calculating YTM from Price

The `yield_to_maturity` method calculates the YTM from a clean price using a root-finding algorithm:

```python
ytm = bond.yield_to_maturity(settle_dt, clean_price, convention)
```

Sources: [financepy/products/bonds/bond.py:687-733](financepy/products/bonds/bond.py:687-733)

### Discount Curve Pricing

Bonds can also be priced using a discount curve, which represents the term structure of interest rates:

```python
dirty_price = bond.dirty_price_from_discount_curve(settle_dt, discount_curve)
clean_price = bond.clean_price_from_discount_curve(settle_dt, discount_curve)
```

This approach allows for a more accurate representation of how different cash flows are discounted at different rates according to their timing.

Sources: [financepy/products/bonds/bond.py:627-673](financepy/products/bonds/bond.py:627-673), [financepy/products/bonds/bond.py:609-623](financepy/products/bonds/bond.py:609-623)

## Bond Risk Measures

### Duration

Duration measures the sensitivity of a bond's price to changes in interest rates. FinancePy provides several methods to calculate different types of duration:

#### Dollar Duration (DV01)

This represents the absolute change in a bond's price for a 1 basis point change in yield:

```python
dv01 = bond.dollar_duration(settle_dt, ytm, convention)
```

Sources: [financepy/products/bonds/bond.py:366-378](financepy/products/bonds/bond.py:366-378)

#### Modified Duration

This represents the percentage change in a bond's price for a 100 basis point change in yield:

```python
mod_duration = bond.modified_duration(settle_dt, ytm, convention)
```

Sources: [financepy/products/bonds/bond.py:399-411](financepy/products/bonds/bond.py:399-411)

#### Macauley Duration

This is the weighted average time to receive the present value of cash flows:

```python
mac_duration = bond.macauley_duration(settle_dt, ytm, convention)
```

Sources: [financepy/products/bonds/bond.py:383-395](financepy/products/bonds/bond.py:383-395)

### Convexity

Convexity measures the curvature of the price-yield relationship and becomes important for large yield changes:

```python
convexity = bond.convexity_from_ytm(settle_dt, ytm, convention)
```

Sources: [financepy/products/bonds/bond.py:575-589](financepy/products/bonds/bond.py:575-589)

### Key Rate Durations

Key rate durations measure the sensitivity of a bond's price to changes in the yield at specific maturities (key rates):

```python
key_rates, key_durations = bond.key_rate_durations(settle_dt, ytm, key_rate_tenors)
```

This helps analyze how the bond will respond to non-parallel shifts in the yield curve.

Sources: [financepy/products/bonds/bond.py:415-571](financepy/products/bonds/bond.py:415-571)

## Advanced Bond Pricing Techniques

### Spread Measures

FinancePy provides methods to calculate various spread measures:

#### Asset Swap Spread

The asset swap spread represents the spread over LIBOR that makes a fixed-rate bond's value equal to par:

```python
asw = bond.asset_swap_spread(settle_dt, clean_price, discount_curve)
```

Sources: [financepy/products/bonds/bond.py:789-844](financepy/products/bonds/bond.py:789-844)

#### Z-Spread

The Z-spread is the parallel shift to the zero curve needed to match the bond's price:

```python
z_spread = bond.z_spread(settlement_date, clean_price, discount_curve)
```

Sources: [financepy/products/bonds/bond.py:848-878](financepy/products/bonds/bond.py:848-878)

#### Option-Adjusted Spread (OAS)

The OAS adjusts the discount rate to match the bond's price:

```python
oas = bond.option_adjusted_spread(settle_dt, clean_price, discount_curve)
```

Sources: [financepy/products/bonds/bond.py:918-965](financepy/products/bonds/bond.py:918-965)

### Bond Yield Curves and Zero Curves

FinancePy provides classes to create yield and zero curves from bond prices:

#### BondZeroCurve

This class bootstraps a zero rate curve from bond prices:

```python
zero_curve = BondZeroCurve(value_dt, bonds, clean_prices, interp_type)
```

Sources: [financepy/products/bonds/bond_zero_curve.py:41-74](financepy/products/bonds/bond_zero_curve.py:41-74)

#### BondYieldCurve

This class fits a yield curve to bond yields using various fitting methods:

```python
yield_curve = BondYieldCurve(settlement_date, bonds, yields, curve_fit)
```

Sources: [financepy/products/bonds/bond_yield_curve.py:28-104](financepy/products/bonds/bond_yield_curve.py:28-104)

## Bond Pricing Workflow

The entire bond pricing workflow can be visualized as follows:

```mermaid
flowchart TD
    subgraph "Inputs"
        A["Bond Parameters\n- Issue Date\n- Maturity Date\n- Coupon\n- Frequency\n- Day Count"]
        B["Valuation Date"]
        C["Market Data\n- Yield to Maturity\n- Discount Curve"]
    end
    
    subgraph "Bond Object"
        D["Create Bond Object"]
        E["Generate Coupon Schedule"]
        F["Calculate Accrued Interest"]
    end
    
    subgraph "Pricing Methods"
        G["Price from YTM"]
        H["Price from Discount Curve"]
        I["Calculate Risk Metrics\n- Duration\n- Convexity\n- Key Rate Durations"]
    end
    
    A --> D
    B --> F
    D --> E
    E --> F
    F --> G
    F --> H
    C --> G
    C --> H
    G --> I
    H --> I
```

Sources: [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)

## Example Bond Pricing Process

The typical bond pricing process in FinancePy follows these steps:

1. Create a bond object with its parameters
2. Calculate accrued interest as of the settlement date
3. Calculate either:
   - Dirty price from yield to maturity
   - Clean price from yield to maturity
   - Dirty price from a discount curve
   - Clean price from a discount curve
4. Calculate risk metrics:
   - Duration measures
   - Convexity
   - Key rate durations

```python
# Create a bond
bond = Bond(issue_dt, maturity_dt, coupon, freq_type, dc_type)

# Price the bond from YTM
clean_price = bond.clean_price_from_ytm(settle_dt, ytm, YTMCalcType.US_TREASURY)

# Or price the bond from a discount curve
clean_price = bond.clean_price_from_discount_curve(settle_dt, discount_curve)

# Calculate risk metrics
duration = bond.modified_duration(settle_dt, ytm, YTMCalcType.US_TREASURY)
convexity = bond.convexity_from_ytm(settle_dt, ytm, YTMCalcType.US_TREASURY)
```

Sources: [financepy/products/bonds/bond.py](financepy/products/bonds/bond.py)

---

# Page: Option Pricing

# Option Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/models/finite_difference.py](financepy/models/finite_difference.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/products/equity/equity_binomial_tree.py](financepy/products/equity/equity_binomial_tree.py)
- [financepy/products/equity/equity_digital_option.py](financepy/products/equity/equity_digital_option.py)
- [financepy/products/equity/equity_one_touch_option.py](financepy/products/equity/equity_one_touch_option.py)
- [financepy/products/equity/equity_vanilla_option.py](financepy/products/equity/equity_vanilla_option.py)
- [financepy/products/fx/fx_one_touch_option.py](financepy/products/fx/fx_one_touch_option.py)
- [financepy/products/fx/fx_variance_swap.py](financepy/products/fx/fx_variance_swap.py)
- [financepy/products/inflation/FinInflationIndexCurve.py](financepy/products/inflation/FinInflationIndexCurve.py)
- [financepy/products/rates/ois_curve.py](financepy/products/rates/ois_curve.py)
- [financepy/utils/math.py](financepy/utils/math.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [notebooks/models/FINITE_DIFFERENCE.ipynb](notebooks/models/FINITE_DIFFERENCE.ipynb)
- [notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb](notebooks/products/bonds/FINBONDOPTION_Tree_Convergence_With_Volatility.ipynb)
- [notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb](notebooks/products/bonds/FINBOND_QuantStackExchangeQuestion.ipynb)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)

</details>



This page describes the option pricing capabilities in FinancePy, focusing on the models, implementation methods, and integration between option products and pricing algorithms. For information about specific option products, see [Financial Products](#3).

## Overview

FinancePy implements a comprehensive suite of option pricing models and techniques, following the core principle that `VALUATION = PRODUCT + MODEL + MARKET`. This means that option pricing requires:
- A financial product (option) that defines the payoff structure
- A model that implements the pricing methodology
- Market data (discount curves, volatility surfaces) for inputs

The library supports multiple pricing methodologies:
- Analytical (closed-form solutions)
- Lattice/Tree-based methods
- Finite difference methods
- Monte Carlo simulation
- Least Squares Monte Carlo (for American options)

Sources: [financepy/models/black_scholes.py:39-279](), [financepy/models/finite_difference.py:1-282]()

## Option Pricing Architecture

The option pricing architecture in FinancePy follows a modular design that separates option products, pricing models, and market data.

### Option Pricing Flow Diagram

```mermaid
flowchart TD
    subgraph "Option Pricing Flow"
        OptionProduct["Option Product\n(EquityVanillaOption, etc.)"]
        MarketData["Market Data\n(Discount Curves, Volatility)"]
        Model["Pricing Model\n(BlackScholes, etc.)"]
        Value["Option Value"]

        OptionProduct -->|"value()"| Value
        MarketData -->|"Inputs"| Value
        Model -->|"Pricing Algorithm"| Value
    end
```

Sources: [financepy/products/equity/equity_vanilla_option.py:152-224](). [financepy/models/black_scholes.py:69-102]()

### BlackScholes Class Implementation

```mermaid
classDiagram
    class Model {
        +value()
    }
    class BlackScholes {
        +volatility
        +bs_type: BlackScholesTypes
        +num_steps_per_year
        +num_paths
        +seed
        +use_sobol
        +params
        +value()
    }
    class BlackScholesTypes {
        <<enumeration>>
        DEFAULT
        ANALYTICAL
        CRR_TREE
        BARONE_ADESI
        LSMC
        Bjerksund_Stensland
        FINITE_DIFFERENCE
        PSOR
    }
    Model <|-- BlackScholes
    BlackScholes --> BlackScholesTypes: uses
```

Sources: [financepy/models/black_scholes.py:25-33](), [financepy/models/black_scholes.py:39-62]()

## Pricing Methods

FinancePy offers several pricing methods for options, each with specific advantages depending on the option type and requirements.

### Analytic Solutions

For European-style vanilla options, the Black-Scholes analytical solution provides a fast and accurate price. This is implemented in the `ANALYTICAL` mode of the `BlackScholes` class.

```python
# Example Black-Scholes analytic pricing:
# price = bs_value(spot_price, time_to_expiry, strike_price, risk_free_rate, 
#                 dividend_rate, volatility, option_type.value)
```

Sources: [financepy/models/black_scholes.py:89-101]()

### Tree-Based Methods

Binomial and trinomial trees are used for American options and other path-dependent options. The Cox-Ross-Rubinstein (CRR) tree is the default method for American options.

```mermaid
graph TD
    subgraph "Tree-Based Pricing"
        S0["S0\n(Initial Price)"]
        S0u["S0 × u"]
        S0d["S0 × d"]
        S0uu["S0 × u²"]
        S0ud["S0 × u × d"]
        S0dd["S0 × d²"]
        
        S0 --> S0u
        S0 --> S0d
        S0u --> S0uu
        S0u --> S0ud
        S0d --> S0ud
        S0d --> S0dd
    end
```

Sources: [financepy/models/black_scholes.py:198-211](), [financepy/products/equity/equity_binomial_tree.py:1-274]()

### Finite Difference Methods

Finite difference methods solve the Black-Scholes partial differential equation numerically by discretizing the price and time dimensions.

```mermaid
graph TD
    subgraph "Finite Difference Method"
        PDE["Black-Scholes PDE"]
        Grid["Price-Time Grid"]
        BC["Boundary Conditions"]
        FD["Finite Difference Approximation"]
        Solve["Solve Tridiagonal System"]
        Price["Option Price"]
        
        PDE --> Grid
        BC --> Grid
        Grid --> FD
        FD --> Solve
        Solve --> Price
    end
```

Sources: [financepy/models/finite_difference.py:72-116](), [financepy/models/finite_difference.py:224-282]()

### Monte Carlo Simulation

Monte Carlo methods are implemented for complex options where analytical solutions don't exist. They work by simulating many price paths and averaging the resulting payoffs.

```mermaid
graph TD
    subgraph "Monte Carlo Pricing"
        Init["Initialize Parameters"]
        Paths["Generate Price Paths"]
        Payoff["Calculate Payoffs"]
        Discount["Discount to Present Value"]
        Average["Average Results"]
        
        Init --> Paths
        Paths --> Payoff
        Payoff --> Discount
        Discount --> Average
    end
```

Sources: [financepy/products/equity/equity_vanilla_option.py:720-757]()

### Least Squares Monte Carlo

For American options, the Longstaff-Schwartz Least Squares Monte Carlo (LSMC) method is implemented to handle early exercise decisions.

Sources: [financepy/models/equity_lsmc.py:1-146](), [financepy/models/black_scholes.py:148-170](), [financepy/models/black_scholes.py:213-234]()

## Option Products and Pricing Integration

The following table shows the relationship between option products and the applicable pricing methods:

| Option Type | Analytical | Tree | Finite Difference | Monte Carlo | LSMC |
|-------------|:----------:|:----:|:-----------------:|:-----------:|:----:|
| European Vanilla | ✓ | ✓ | ✓ | ✓ | - |
| American | - | ✓ | ✓ | - | ✓ |
| Digital | ✓ | ✓ | ✓ | ✓ | - |
| Asian | - | - | - | ✓ | - |
| Barrier/Touch | ✓ | ✓ | ✓ | ✓ | - |

Sources: [financepy/models/black_scholes.py:81-279](), [financepy/products/equity/equity_vanilla_option.py:151-225](), [financepy/products/equity/equity_american_option.py:57-102]()

## Implementation Details

### Finite Difference Implementation

The finite difference method implementation involves several key steps:

1. Set up a grid of stock prices and time points
2. Define boundary conditions based on option payoffs
3. Use backward induction to solve the Black-Scholes PDE
4. For American options, check for early exercise at each time step

The key implementation is in `black_scholes_fd` function:

```python
# black_scholes_fd(spot_price, volatility, time_to_expiry, strike_price, 
#                 risk_free_rate, dividend_yield, option_type, num_time_steps, 
#                 num_samples, num_std, theta, wind, digital, smooth, update)
```

Sources: [financepy/models/finite_difference.py:224-282](), [financepy/models/black_scholes.py:118-131](), [financepy/models/black_scholes.py:248-259]()

### Monte Carlo Implementation

Monte Carlo simulations are implemented with several optimizations:

1. Multiple implementations (numpy, numba) for performance
2. Antithetic variates for variance reduction
3. Sobol sequences option for quasi-random sampling
4. Parallelization options

Sources: [financepy/products/equity/equity_vanilla_option.py:520-757]()

### Greeks Calculation

Greeks (sensitivity measures) are calculated either analytically or using finite differences:

- Delta: First derivative with respect to the underlying price
- Gamma: Second derivative with respect to the underlying price
- Vega: Derivative with respect to volatility
- Theta: Derivative with respect to time
- Rho: Derivative with respect to interest rate

Sources: [financepy/products/equity/equity_vanilla_option.py:228-486]()

## Option Pricing Class Hierarchy

```mermaid
graph TD
    subgraph "Models"
        Model["Model"]
        BS["BlackScholes"]
        
        Model --> BS
    end
    
    subgraph "Products"
        EO["EquityOption"]
        EVO["EquityVanillaOption"]
        EAO["EquityAmericanOption"]
        EDO["EquityDigitalOption"]
        EAsO["EquityAsianOption"]
        EOTO["EquityOneTouchOption"]
        
        EO --> EVO
        EO --> EAO
        EO --> EDO
        EO --> EAsO
        EO --> EOTO
    end
    
    subgraph "Market Data"
        DC["DiscountCurve"]
        VS["VolatilitySurface"]
    end
    
    EVO -->|"value()"| BS
    DC -->|"inputs"| EVO
    VS -->|"inputs"| BS
```

Sources: [financepy/products/equity/equity_vanilla_option.py:72-125](), [financepy/products/equity/equity_american_option.py:25-54](), [financepy/models/black_scholes.py:39-44]()

## Option Types and Enumerations

The following enumerations define the types of options supported:

```python
# OptionTypes enum defines:
# - EUROPEAN_CALL
# - EUROPEAN_PUT  
# - AMERICAN_CALL
# - AMERICAN_PUT
```

```python
# BlackScholesTypes enum defines pricing methods:
# - DEFAULT
# - ANALYTICAL  
# - CRR_TREE
# - BARONE_ADESI
# - LSMC
# - Bjerksund_Stensland  
# - FINITE_DIFFERENCE
# - PSOR
```

Sources: [financepy/models/black_scholes.py:25-33](), [financepy/utils/global_types.py]()

## Practical Example

To price an option, you typically:

1. Create an option product (e.g., `EquityVanillaOption`)
2. Create or obtain market data (discount curve, dividend curve)
3. Create a model (e.g., `BlackScholes`)
4. Call the `value()` method on the option, passing market data and the model

```python
# Example flow:
# option = EquityVanillaOption(expiry_dt, strike_price, option_type)
# discount_curve = DiscountCurveFlat(value_dt, risk_free_rate)
# dividend_curve = DiscountCurveFlat(value_dt, dividend_yield)
# model = BlackScholes(volatility)
# price = option.value(value_dt, stock_price, discount_curve, dividend_curve, model)
```

Sources: [financepy/products/equity/equity_vanilla_option.py:151-224]()

## Conclusion

FinancePy's option pricing capabilities provide a flexible and comprehensive framework for valuing a wide range of option types using various pricing methodologies. The modular design allows users to mix and match option products with different pricing models while maintaining a consistent interface.

---

# Page: Curve Construction

# Curve Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)
- [financepy/products/rates/__init__.py](financepy/products/rates/__init__.py)
- [financepy/utils/calendar.py](financepy/utils/calendar.py)
- [golden_tests/TestFinBondZSpread.py](golden_tests/TestFinBondZSpread.py)
- [golden_tests/TestFinIborBenchmarksReport.py](golden_tests/TestFinIborBenchmarksReport.py)
- [golden_tests/TestFinIborCurveParRateShock.py](golden_tests/TestFinIborCurveParRateShock.py)
- [golden_tests/TestFinIborCurveRiskEngine.py](golden_tests/TestFinIborCurveRiskEngine.py)
- [golden_tests/data/GBP_OIS_20120919.csv](golden_tests/data/GBP_OIS_20120919.csv)
- [golden_tests/helpers.py](golden_tests/helpers.py)
- [unit_tests/test_FinBondZSpread.py](unit_tests/test_FinBondZSpread.py)
- [unit_tests/test_FinIborBenchmarksReport.py](unit_tests/test_FinIborBenchmarksReport.py)
- [unit_tests/test_FinIborCurveRiskEngine.py](unit_tests/test_FinIborCurveRiskEngine.py)

</details>



This page explains the process of constructing discount and yield curves in FinancePy, which form the foundation for pricing fixed income instruments, derivatives, and performing risk analysis. The focus is on creating curves from market instruments and configuring them for specific use cases. For information about specific curve types, see [Market Data](#5) and for using curves in option pricing, see [Option Pricing](#7.2).

## Overview of Curve Construction

In financial modeling, curves represent the time value of money and provide discount factors that are essential for pricing and risk management. In FinancePy, curve construction is the process of taking observable market instruments with known prices and deriving a consistent curve that can be used to:

1. Calculate discount factors for arbitrary dates
2. Determine zero rates and forward rates
3. Price other fixed income instruments
4. Measure risk sensitivities

The core of curve construction involves calibrating a mathematical representation that matches the prices of market-traded instruments, while providing a means to interpolate between given data points.

Sources: [financepy/market/curves/discount_curve.py:25-85](financepy/market/curves/discount_curve.py:25-85)

## Curve Hierarchy

FinancePy implements a hierarchy of curve classes to accommodate different curve construction methods and use cases.

```mermaid
classDiagram
    class "DiscountCurve" {
        +value_dt: Date
        +freq_type: FrequencyTypes
        +dc_type: DayCountTypes
        +_interp_type: InterpTypes
        +df(dates): array
        +df_t(times): array
        +zero_rate(dates): array
        +fwd(dates): array
        +bump(bumpSize): DiscountCurve
    }
    
    "DiscountCurve" <|-- "DiscountCurveFlat"
    "DiscountCurve" <|-- "DiscountCurvePWF"
    "DiscountCurve" <|-- "DiscountCurveZeros"
    "DiscountCurve" <|-- "IborSingleCurve"
    "DiscountCurve" <|-- "OISCurve"
    
    class "DiscountCurveFlat" {
        +flat_rate: float
    }
    
    class "DiscountCurvePWF" {
        +_zero_dts: list
        +_zero_rates: array
    }
    
    class "DiscountCurveZeros" {
        +_zero_dts: list
        +_zero_rates: array
    }
    
    class "IborSingleCurve" {
        +depos: list[IborDeposit]
        +fras: list[IborFRA]
        +swaps: list[IborSwap]
    }
    
    class "OISCurve" {
        +ois: list[OIS]
    }
```

Sources: [financepy/market/curves/discount_curve.py:25-120](financepy/market/curves/discount_curve.py:25-120), [financepy/market/curves/discount_curve_flat.py:25-42](financepy/market/curves/discount_curve_flat.py:25-42), [financepy/market/curves/discount_curve_pwf.py:22-35](financepy/market/curves/discount_curve_pwf.py:22-35), [financepy/market/curves/discount_curve_zeros.py:23-40](financepy/market/curves/discount_curve_zeros.py:23-40)

## Building Blocks for Curve Construction

Construction of market curves relies on several key market instruments that provide pricing information at different points along the curve.

```mermaid
flowchart TD
    subgraph "Curve Construction Instruments"
        Deposits["IborDeposit
        (Short-term rates)"]
        FRAs["IborFRA
        (Forward Rate Agreements)"]
        Swaps["IborSwap
        (Interest Rate Swaps)"]
        OIS["OIS
        (Overnight Index Swaps)"]
    end
    
    Deposits --> |"Very short-term
    (0-3 months)"| Curve["IborSingleCurve/
    OISCurve"]
    FRAs --> |"Short-term
    (3-24 months)"| Curve
    Swaps --> |"Medium to long-term
    (2-30+ years)"| Curve
    OIS --> |"Used for OIS curves"| Curve
    
    Curve --> |"Provides"| Functions["Key Functions:
    - Discount factors (df)
    - Zero rates (zero_rate)
    - Forward rates (fwd_rate)
    - Swap rates (swap_rate)"]
```

Sources: [unit_tests/test_FinIborBenchmarksReport.py:28-131](unit_tests/test_FinIborBenchmarksReport.py:28-131), [golden_tests/TestFinBondZSpread.py:31-62](golden_tests/TestFinBondZSpread.py:31-62)

## Curve Construction Process

The process of building a curve involves several steps, from gathering market data to the final calibration.

```mermaid
flowchart TD
    Step1["1. Define valuation date"] --> Step2
    Step2["2. Select market instruments 
    (deposits, FRAs, swaps)"] --> Step3
    Step3["3. Choose interpolation method
    (InterpTypes)"] --> Step4
    Step4["4. Create instrument objects with
    market rates"] --> Step5
    Step5["5. Instantiate curve with instruments"] --> Step6
    Step6["6. Curve internally solves for
    discount factors"] --> Step7
    Step7["7. Verify curve by repricing
    input instruments"]
    
    class Step5,Step6 highlight;
```

### Simple Example: Creating a Flat Discount Curve

A flat discount curve is the simplest curve type, using a single constant rate:

```python
from financepy.utils.date import Date
from financepy.utils.frequency import FrequencyTypes
from financepy.utils.day_count import DayCountTypes
from financepy.market.curves.discount_curve_flat import DiscountCurveFlat

valuation_date = Date(6, 10, 2022)  # October 6, 2022
flat_rate = 0.03  # 3% flat rate
freq_type = FrequencyTypes.CONTINUOUS  # Continuous compounding
dc_type = DayCountTypes.ACT_ACT_ISDA  # Day count convention

# Create the flat curve
curve = DiscountCurveFlat(valuation_date, flat_rate, freq_type, dc_type)
```

Sources: [financepy/market/curves/discount_curve_flat.py:33-42](financepy/market/curves/discount_curve_flat.py:33-42)

### Building an IBOR Curve from Market Instruments

A more realistic approach involves constructing a curve from market instruments:

```python
from financepy.utils.date import Date
from financepy.utils.global_types import SwapTypes
from financepy.utils.calendar import CalendarTypes
from financepy.utils.day_count import DayCountTypes
from financepy.utils.frequency import FrequencyTypes
from financepy.market.curves.interpolator import InterpTypes
from financepy.products.rates.ibor_deposit import IborDeposit
from financepy.products.rates.ibor_fra import IborFRA
from financepy.products.rates.ibor_swap import IborSwap
from financepy.products.rates.ibor_single_curve import IborSingleCurve

valuation_date = Date(6, 10, 2022)
cal = CalendarTypes.UNITED_KINGDOM
interp_type = InterpTypes.FLAT_FWD_RATES

# Define market instruments with rates
depos = []
spot_days = 2
settlement_date = valuation_date.add_weekdays(spot_days)
depos.append(IborDeposit(settlement_date, "3M", 0.042, DayCountTypes.ACT_360, cal_type=cal))

fras = []
fras.append(IborFRA(settlement_date.add_tenor("3M"), "3M", 0.042, DayCountTypes.ACT_360, cal_type=cal))

swaps = []
swapType = SwapTypes.PAY
fixed_freq_type = FrequencyTypes.SEMI_ANNUAL
fixed_day_count = DayCountTypes.THIRTY_E_360_ISDA

# Add swaps with different tenors
swaps.append(IborSwap(settlement_date, "1Y", swapType, 0.042, fixed_freq_type, fixed_day_count, cal_type=cal))
swaps.append(IborSwap(settlement_date, "2Y", swapType, 0.043, fixed_freq_type, fixed_day_count, cal_type=cal))
swaps.append(IborSwap(settlement_date, "3Y", swapType, 0.047, fixed_freq_type, fixed_day_count, cal_type=cal))
# ... add more swaps as needed

# Create the curve
ibor_curve = IborSingleCurve(valuation_date, depos, fras, swaps, interp_type)
```

Sources: [unit_tests/test_FinIborBenchmarksReport.py:22-162](unit_tests/test_FinIborBenchmarksReport.py:22-162), [golden_tests/TestFinIborCurveRiskEngine.py:23-62](golden_tests/TestFinIborCurveRiskEngine.py:23-62)

## Interpolation Methods

FinancePy supports various interpolation methods for constructing curves, each with different characteristics:

| Interpolation Type | Description | Best Use Cases |
|-------------------|-------------|----------------|
| FLAT_FWD_RATES | Piecewise flat forward rates | Default for most applications |
| LINEAR_FWD_RATES | Linear interpolation of forward rates | When smooth forwards are needed |
| LINEAR_ZERO_RATES | Linear interpolation of zero rates | When smooth zero rates are needed |
| FINCUBIC_ZERO_RATES | Cubic interpolation of zero rates | Smooth curves with better behavior at ends |
| NATCUBIC_LOG_DISCOUNT | Natural cubic on log of discount factors | Very smooth discount curves |
| NATCUBIC_ZERO_RATES | Natural cubic on zero rates | Very smooth zero rates |

When constructing a curve, the interpolation method is specified as a parameter:

```python
# Using flat forward rates interpolation
curve1 = IborSingleCurve(value_dt, depos, fras, swaps, InterpTypes.FLAT_FWD_RATES)

# Using linear zero rates interpolation
curve2 = IborSingleCurve(value_dt, depos, fras, swaps, InterpTypes.LINEAR_ZERO_RATES)
```

Sources: [financepy/market/curves/interpolator.py](financepy/market/curves/interpolator.py), [golden_tests/TestFinIborCurveRiskEngine.py:34](golden_tests/TestFinIborCurveRiskEngine.py:34)

## Using the Constructed Curve

Once constructed, a curve provides several key functions:

### Discount Factors

```python
# Get discount factor for a specific date
discountFactor = curve.df(someDate)

# Get discount factor for a specific time (in years)
discountFactor = curve.df_t(timeInYears)
```

### Zero Rates

```python
# Get zero rate for a specific date with specified compounding
zeroRate = curve.zero_rate(someDate, FrequencyTypes.CONTINUOUS, DayCountTypes.ACT_360)

# Shortcut for continuous compounding
ccRate = curve.cc_rate(someDate)
```

### Forward Rates

```python
# Calculate forward rate between two dates
fwdRate = curve.fwd_rate(startDate, endDate, DayCountTypes.ACT_360)

# Calculate instantaneous forward rate at a date
instFwdRate = curve.fwd(someDate)
```

### Swap Rates

```python
# Calculate par swap rate for a maturity date
swapRate = curve.swap_rate(effectiveDate, maturityDate, FrequencyTypes.SEMI_ANNUAL)
```

Sources: [financepy/market/curves/discount_curve.py:176-304](financepy/market/curves/discount_curve.py:176-304)

## Curve Construction for Risk Analysis

Curves are essential for risk analysis, with FinancePy providing specialized functionality for curve-related risk metrics:

```mermaid
flowchart TD
    Base["Base Curve"] --> |"Apply shock"| Par["Par Rate Shock
    IborSingleCurveParShocker"]
    Base --> |"Sensitivity analysis"| Risk["Curve Risk Engine
    ibor_curve_risk_engine"]
    
    Par --> |"Produces"| BumpedCurve["Bumped Curve"]
    Risk --> |"Calculates"| Reports["Risk Reports:
    - par_rate_risk_report
    - forward_rate_risk_report
    - carry_rolldown_report"]
    
    BumpedCurve --> |"Measure impact on"| Trades["Financial Instruments"]
    Reports --> |"Quantify risk for"| Trades
```

### Example: Calculating Risk Metrics

```python
import financepy.products.rates.ibor_curve_risk_engine as re
from financepy.utils.global_vars import g_basis_point

# Generate risk report with 1bp bump
base_values, risk_report = re.par_rate_risk_report(
    curve, trades, bump_size=1*g_basis_point
)

# Forward rate risk with 3-month bucketing
base_values, fwd_risk_report = re.forward_rate_risk_report(
    curve, grid_last_date, "3M", trades, bump_size=1*g_basis_point
)
```

Sources: [golden_tests/TestFinIborCurveRiskEngine.py:62-199](golden_tests/TestFinIborCurveRiskEngine.py:62-199), [golden_tests/TestFinIborCurveParRateShock.py:26-137](golden_tests/TestFinIborCurveParRateShock.py:26-137)

## Best Practices for Curve Construction

1. **Select appropriate instruments**: Use the most liquid instruments for each part of the curve.
2. **Choose the right interpolation**: Different interpolation methods have different numerical properties.
3. **Validate the curve**: Check that the curve reprices input instruments correctly.
4. **Consider the application**: Different pricing applications may require different curve types.
5. **Balance complexity and accuracy**: More complex curves with many instruments and sophisticated interpolation may provide more accuracy but at the cost of complexity and potential over-fitting.

## Conclusion

Curve construction is a foundational component of financial modeling in FinancePy. By understanding the different curve types, construction methods, and their applications, users can build accurate models for pricing and risk management. The flexibility of FinancePy's curve framework allows for both simple flat curves for quick analysis and sophisticated multi-instrument curves for more precise modeling.

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [financepy/market/curves/discount_curve.py](financepy/market/curves/discount_curve.py)
- [financepy/market/curves/discount_curve_flat.py](financepy/market/curves/discount_curve_flat.py)
- [financepy/market/curves/discount_curve_pwf.py](financepy/market/curves/discount_curve_pwf.py)
- [financepy/market/curves/discount_curve_zeros.py](financepy/market/curves/discount_curve_zeros.py)
- [financepy/market/volatility/equity_vol_surface.py](financepy/market/volatility/equity_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface.py](financepy/market/volatility/fx_vol_surface.py)
- [financepy/market/volatility/fx_vol_surface_plus.py](financepy/market/volatility/fx_vol_surface_plus.py)
- [financepy/market/volatility/swaption_vol_surface.py](financepy/market/volatility/swaption_vol_surface.py)
- [financepy/models/black_scholes.py](financepy/models/black_scholes.py)
- [financepy/models/equity_lsmc.py](financepy/models/equity_lsmc.py)
- [financepy/products/equity/equity_american_option.py](financepy/products/equity/equity_american_option.py)
- [financepy/products/equity/equity_asian_option.py](financepy/products/equity/equity_asian_option.py)
- [financepy/products/fx/fx_digital_option.py](financepy/products/fx/fx_digital_option.py)
- [financepy/products/fx/fx_double_digital_option.py](financepy/products/fx/fx_double_digital_option.py)
- [financepy/products/fx/fx_vanilla_option.py](financepy/products/fx/fx_vanilla_option.py)
- [financepy/products/rates/__init__.py](financepy/products/rates/__init__.py)
- [financepy/utils/calendar.py](financepy/utils/calendar.py)
- [financepy/utils/polyfit.py](financepy/utils/polyfit.py)
- [golden_tests/TestFinBondZSpread.py](golden_tests/TestFinBondZSpread.py)
- [golden_tests/TestFinIborBenchmarksReport.py](golden_tests/TestFinIborBenchmarksReport.py)
- [golden_tests/TestFinIborCurveParRateShock.py](golden_tests/TestFinIborCurveParRateShock.py)
- [golden_tests/TestFinIborCurveRiskEngine.py](golden_tests/TestFinIborCurveRiskEngine.py)
- [golden_tests/data/GBP_OIS_20120919.csv](golden_tests/data/GBP_OIS_20120919.csv)
- [golden_tests/helpers.py](golden_tests/helpers.py)
- [notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb](notebooks/products/equity/EQUITY_VANILLA_AMERICAN_STYLE_OPTION_REPAIR.ipynb)
- [unit_tests/test_FinBondZSpread.py](unit_tests/test_FinBondZSpread.py)
- [unit_tests/test_FinIborBenchmarksReport.py](unit_tests/test_FinIborBenchmarksReport.py)
- [unit_tests/test_FinIborCurveRiskEngine.py](unit_tests/test_FinIborCurveRiskEngine.py)

</details>



## Purpose and Scope

This document explains how to calculate and manage financial risk using FinancePy. It covers the calculation of common risk measures (Greeks), market data risk sensitivities, and various risk management techniques. For information about pricing specific products, see [Financial Products](#3), and for details on market data construction, see [Market Data](#5).

## Overview of Risk Measures in FinancePy

Risk management in finance involves identifying, analyzing, and mitigating the potential impact of market movements on the value of financial instruments. FinancePy provides multiple approaches to calculate risk metrics for various financial products, from simple vanilla options to complex derivatives.

### Key Risk Calculation Methods

```mermaid
flowchart TD
    subgraph "Risk Calculation Approaches"
        Analytical["Analytical Methods"]
        Numerical["Numerical Methods"]
        Simulation["Simulation Methods"]
    end
    
    subgraph "Analytical Methods"
        BS["Black-Scholes Formulae"]
        BAW["Barone-Adesi-Whaley"]
    end
    
    subgraph "Numerical Methods"
        FD["Finite Difference"]
        Tree["Binomial/Trinomial Trees"]
        Bumping["Parameter Bumping"]
    end
    
    subgraph "Simulation Methods"
        MC["Monte Carlo"]
        LSMC["Least Squares Monte Carlo"]
    end
    
    Analytical --> BS
    Analytical --> BAW
    Numerical --> FD
    Numerical --> Tree
    Numerical --> Bumping
    Simulation --> MC
    Simulation --> LSMC
    
    subgraph "Risk Measures"
        Greeks["Option Greeks"]
        CurveRisk["Curve Risk"]
        VaR["Value at Risk"]
        Scenario["Scenario Analysis"]
    end
    
    BS --> Greeks
    Bumping --> Greeks
    Bumping --> CurveRisk
    MC --> VaR
    MC --> Scenario
```

Sources:
- [financepy/models/black_scholes.py:67-171]()
- [financepy/market/curves/discount_curve.py:384-401]()
- [financepy/models/equity_lsmc.py:32-143]()

## Option Greeks

Greeks measure the sensitivity of option prices to various market factors. They are essential tools for risk management, hedging, and understanding option price behavior.

### Types of Greeks and Calculation

```mermaid
flowchart TD
    subgraph "Market Parameters"
        S["Stock Price"]
        K["Strike Price"]
        T["Time to Expiry"]
        r["Risk-Free Rate"]
        q["Dividend Yield"]
        σ["Volatility"]
    end
    
    subgraph "First-Order Greeks"
        Delta["Delta: ∂V/∂S"]
        Vega["Vega: ∂V/∂σ"]
        Theta["Theta: ∂V/∂T"]
        Rho["Rho: ∂V/∂r"]
    end
    
    subgraph "Second-Order Greeks"
        Gamma["Gamma: ∂²V/∂S²"]
        Vomma["Vomma: ∂²V/∂σ²"]
        Charm["Charm: ∂Delta/∂T"]
    end
    
    S --> Delta
    S --> Gamma
    σ --> Vega
    σ --> Vomma
    T --> Theta
    T --> Charm
    r --> Rho
    
    Delta --> HedgePosition["Hedge Position Size"]
    Gamma --> DeltaStability["Delta Stability"]
    Vega --> VolRisk["Volatility Risk"]
    Theta --> TimeDecay["Time Decay"]
    Rho --> InterestRateRisk["Interest Rate Risk"]
```

Sources:
- [financepy/products/fx/fx_vanilla_option.py:85-107]()
- [financepy/models/black_scholes_analytic.py]()

### Delta Calculation Example

Delta represents the rate of change of the option value with respect to changes in the underlying asset's price. In FinancePy, the `fast_delta` function in FX options provides the calculation:

```python
# Example of delta calculation for an FX option
spot_price = 1.20  # EUR/USD spot rate
expiry_time = 1.0  # 1 year to expiry
strike = 1.25      # Strike price
r_d = 0.03         # USD interest rate
r_f = 0.02         # EUR interest rate 
volatility = 0.15  # Implied volatility
option_type = OptionTypes.EUROPEAN_CALL.value

# Calculate delta using FinancePy
delta = fast_delta(spot_price, expiry_time, strike, r_d, r_f, 
                  volatility, delta_method_value, option_type)
```

Sources:
- [financepy/products/fx/fx_vanilla_option.py:85-107]()

### Calculating All Greeks for Equity Options

For equity options, the Greeks are calculated based on the Black-Scholes model:

```python
# Create an equity option
option = EquityOption(expiry_dt, strike_price, option_type)

# Create a Black-Scholes model with a given volatility
model = BlackScholes(volatility)

# Calculate the Greeks
greeks = option.value(value_dt, stock_price, discount_curve, 
                      dividend_curve, model)
delta = greeks["delta"]
gamma = greeks["gamma"]
vega = greeks["vega"]
theta = greeks["theta"]
rho = greeks["rho"]
```

Sources:
- [financepy/products/equity/equity_vanilla_option.py]()
- [financepy/models/black_scholes.py:67-171]()

## Sensitivity Analysis and Curve Risk

Interest rate risk is a critical component of fixed income and derivative risk management. FinancePy provides tools for analyzing risk to interest rate changes through discount curve manipulation.

### Discount Curve Bumping

The `bump` method in the `DiscountCurve` class allows shifting the entire curve by a specified amount to assess interest rate sensitivity:

```mermaid
flowchart TD
    OriginalCurve["Original Discount Curve"]
    BumpedCurve["Bumped Discount Curve"]
    Products["Financial Products"]
    ValueChange["Value Change"]
    
    OriginalCurve -- "Calculate Baseline Value" --> Products
    OriginalCurve -- "Apply bump()" --> BumpedCurve
    BumpedCurve -- "Calculate New Value" --> Products
    Products -- "Compare" --> ValueChange
    
    subgraph "Risk Measures"
        DV01["DV01 (Dollar Value of 1bp)"]
        KeyRateDurations["Key Rate Durations"]
        Convexity["Convexity"]
    end
    
    ValueChange --> DV01
    ValueChange --> KeyRateDurations
    ValueChange --> Convexity
```

Sources:
- [financepy/market/curves/discount_curve.py:384-401]()
- [financepy/market/curves/discount_curve_flat.py:67-77]()

Example of bumping a yield curve to calculate DV01:

```python
# Create a discount curve
curve = DiscountCurve(value_dt, times, dfs)

# Create a bumped curve (1 basis point up)
bumped_curve = curve.bump(0.0001)  # 1bp = 0.0001 or 0.01%

# Calculate value with original curve
original_value = product.value(value_dt, original_curve)

# Calculate value with bumped curve
bumped_value = product.value(value_dt, bumped_curve)

# Calculate DV01
dv01 = bumped_value - original_value
```

Sources:
- [financepy/market/curves/discount_curve.py:384-401]()
- [golden_tests/TestFinIborCurveRiskEngine.py:154-234]()

### Par Rate and Forward Rate Risk

FinancePy provides specialized tools for analyzing interest rate risk through par rate and forward rate sensitivity:

```mermaid
flowchart TD
    subgraph "Interest Rate Risk Tools"
        ParRiskReport["Par Rate Risk Report"]
        FwdRiskReport["Forward Rate Risk Report"]
    end
    
    subgraph "Risk Analysis Workflow"
        BaseCurve["Base Curve"]
        Trades["Trade Portfolio"]
        GridBucket["Time Grid Buckets"]
        BumpSize["Bump Size"]
        
        BaseCurve --> BaseValues["Calculate Base Values"]
        Trades --> BaseValues
        
        BaseCurve --> BumpedCurve["Generate Bumped Curves"]
        BumpSize --> BumpedCurve
        
        BumpedCurve --> NewValues["Calculate New Values"]
        Trades --> NewValues
        
        BaseValues --> RiskReport["Generate Risk Report"]
        NewValues --> RiskReport
        GridBucket --> RiskReport
    end
    
    ParRiskReport --> RiskReport
    FwdRiskReport --> RiskReport
```

Sources:
- [golden_tests/TestFinIborCurveRiskEngine.py:23-152]()
- [golden_tests/TestFinIborCurveRiskEngine.py:154-234]()
- [unit_tests/test_FinIborCurveRiskEngine.py:23-288]()

Example of running a par rate risk report:

```python
# Import the risk engine module
import financepy.products.rates.ibor_curve_risk_engine as re

# Define bump size (1 basis point)
par_rate_bump = 1 * g_basis_point  # 0.0001 or 0.01%

# Run the risk report
base_values, risk_report = re.par_rate_risk_report(
    base_curve, trades, bump_size=par_rate_bump)

# Analyze risk by tenor
tenor_risk = risk_report["total"].values
```

Sources:
- [golden_tests/TestFinIborCurveRiskEngine.py:57-82]()
- [unit_tests/test_FinIborCurveRiskEngine.py:57-88]()

## Volatility Surface Risk

Volatility surfaces are critical for pricing options and understanding volatility risk. FinancePy includes sophisticated tools for constructing and manipulating volatility surfaces.

### Volatility Surface Calibration and Risk

```mermaid
flowchart TD
    subgraph "Volatility Surface Construction"
        MarketData["Market Data\n(ATM, RR, MS)"]
        VolModel["Volatility Model\n(SABR, SVI, Clark)"]
        Calibration["Parameter Calibration"]
        VolSurface["Volatility Surface"]
    end
    
    MarketData --> Calibration
    VolModel --> Calibration
    Calibration --> VolSurface
    
    subgraph "Volatility Risk Analysis"
        BumpATM["Bump ATM Volatility"]
        BumpSkew["Bump Volatility Skew"]
        BumpTerm["Bump Term Structure"]
        VegaProfile["Vega Risk Profile"]
    end
    
    VolSurface --> BumpATM
    VolSurface --> BumpSkew
    VolSurface --> BumpTerm
    BumpATM --> VegaProfile
    BumpSkew --> VegaProfile
    BumpTerm --> VegaProfile
```

Sources:
- [financepy/market/volatility/fx_vol_surface_plus.py:1-1212]()
- [financepy/market/volatility/equity_vol_surface.py:99-651]()
- [financepy/market/volatility/swaption_vol_surface.py:98-379]()

Example of assessing volatility risk by manipulating a volatility surface:

```python
# Create an FX volatility surface
vol_surface = FXVolSurfacePlus(value_dt, spot_fx_rate, currency_pair,
                              notional_currency, domestic_curve,
                              foreign_curve, tenors, atm_vols,
                              ms_25_delta_vols, rr_25_delta_vols,
                              ms_10_delta_vols, rr_10_delta_vols,
                              alpha=0.5)

# Get original volatility for a specific strike and tenor
original_vol = vol_surface.vol_from_strike_date(strike, expiry_dt)

# Create a bumped volatility surface (bump ATM vols by 1%)
bumped_atm_vols = [vol * 1.01 for vol in atm_vols]
bumped_vol_surface = FXVolSurfacePlus(value_dt, spot_fx_rate, currency_pair,
                                     notional_currency, domestic_curve,
                                     foreign_curve, tenors, bumped_atm_vols,
                                     ms_25_delta_vols, rr_25_delta_vols,
                                     ms_10_delta_vols, rr_10_delta_vols,
                                     alpha=0.5)

# Get bumped volatility
bumped_vol = bumped_vol_surface.vol_from_strike_date(strike, expiry_dt)

# Calculate vega impact
vega_impact = option.vega() * (bumped_vol - original_vol)
```

Sources:
- [financepy/market/volatility/fx_vol_surface_plus.py:1201-1251]()
- [financepy/market/volatility/equity_vol_surface.py:311-451]()

## Monte Carlo Methods for Risk Measurement

Monte Carlo simulation is a powerful technique for complex risk analysis, particularly for American-style options and complex derivatives.

### Least Squares Monte Carlo for American Options

```mermaid
flowchart LR
    subgraph "LSMC Process"
        SimPaths["Simulate Price Paths"]
        CalculatePayoffs["Calculate Option Payoffs"]
        EstimateContinuation["Estimate Continuation Value\n(Regression)"]
        DetermineExercise["Determine Optimal Exercise"]
        DiscountCashflows["Discount Cash Flows"]
    end
    
    SimPaths --> CalculatePayoffs
    CalculatePayoffs --> EstimateContinuation
    EstimateContinuation --> DetermineExercise
    DetermineExercise --> DiscountCashflows
    
    subgraph "Risk Analysis"
        VaryParameters["Vary Input Parameters"]
        RecalculateValue["Recalculate Option Value"]
        BuildRiskProfile["Build Risk Profile"]
    end
    
    DiscountCashflows --> RecalculateValue
    VaryParameters --> SimPaths
    RecalculateValue --> BuildRiskProfile
```

Sources:
- [financepy/models/equity_lsmc.py:32-143]()
- [financepy/models/black_scholes.py:153-235]()

Example of using Monte Carlo for risk analysis of an American option:

```python
# Create an American option
option = EquityAmericanOption(expiry_dt, strike_price, option_type)

# Create a Black-Scholes model with LSMC valuation method
model = BlackScholes(volatility, bs_type=BlackScholesTypes.LSMC,
                    num_paths=10000, num_steps_per_year=50)

# Calculate base value
base_value = option.value(value_dt, stock_price, discount_curve,
                         dividend_curve, model)

# Perform sensitivity analysis by varying stock price
price_points = np.linspace(stock_price * 0.8, stock_price * 1.2, 21)
delta_profile = []

for price in price_points:
    value = option.value(value_dt, price, discount_curve, 
                         dividend_curve, model)
    delta_profile.append((value - base_value) / (price - stock_price))
```

Sources:
- [financepy/products/equity/equity_american_option.py:57-78]()
- [financepy/models/black_scholes.py:153-235]()
- [financepy/models/equity_lsmc.py:32-143]()

## Risk Management Examples

### Bond Risk Management with Z-Spread Analysis

Z-spread analysis allows for assessing bond credit risk relative to a benchmark yield curve:

```python
# Load a set of gilts (UK government bonds)
bonds = load_gilt_bonds()

# Create a base curve (risk-free)
base_curve = DiscountCurveFlat(settlement_date, flat_rate=1.0 * g_percent)

# Calculate z-spread for each bond
for bond in bonds:
    clean_price = bond.market_price
    z_spread = bond.z_spread(valuation_date, clean_price, base_curve)
    asset_swap_spread = bond.asset_swap_spread(valuation_date, 
                                              clean_price, base_curve)
    
    # The z-spread represents the additional yield required to match the bond price
    # Higher z-spreads indicate higher credit risk
```

Sources:
- [unit_tests/test_FinBondZSpread.py:24-31]()
- [golden_tests/TestFinBondZSpread.py:24-31]()

### Scenario Analysis for Currency Options

Scenario analysis involves assessing option value under different market scenarios:

```python
# Create an FX option
fx_option = FXVanillaOption(expiry_dt, strike_fx_rate, currency_pair,
                          option_type, notional, premium_currency)

# Define scenarios
scenarios = [
    {"name": "Base Case", "spot": spot_fx_rate, "vol": volatility},
    {"name": "Spot Up 10%", "spot": spot_fx_rate * 1.1, "vol": volatility},
    {"name": "Spot Down 10%", "spot": spot_fx_rate * 0.9, "vol": volatility},
    {"name": "Vol Up 20%", "spot": spot_fx_rate, "vol": volatility * 1.2},
    {"name": "Vol Down 20%", "spot": spot_fx_rate, "vol": volatility * 0.8},
    {"name": "Stress Scenario", "spot": spot_fx_rate * 1.15, "vol": volatility * 1.5}
]

# Evaluate option under each scenario
for scenario in scenarios:
    model = BlackScholes(scenario["vol"])
    value = fx_option.value(value_dt, scenario["spot"], domestic_curve,
                          foreign_curve, model)
    print(f"{scenario['name']}: {value['v']}")
```

Sources:
- [financepy/products/fx/fx_vanilla_option.py:248-377]()

### Digital Option Risk Analysis

Digital options have discontinuous payoffs, making risk management particularly challenging:

```python
# Create a digital FX option
digital_option = FXDigitalOption(expiry_dt, strike_fx_rate, currency_pair,
                               option_type, notional, premium_currency)

# Calculate base value
model = BlackScholes(volatility)
base_value = digital_option.value(value_dt, spot_fx_rate, domestic_curve,
                                foreign_curve, model)

# Analyze delta around the strike
spots_near_strike = np.linspace(strike_fx_rate * 0.95, 
                               strike_fx_rate * 1.05, 21)
values = []
for spot in spots_near_strike:
    value = digital_option.value(value_dt, spot, domestic_curve,
                               foreign_curve, model)
    values.append(value)

# The delta of a digital option is very high near the strike
# This presents significant hedging challenges
```

Sources:
- [financepy/products/fx/fx_digital_option.py:84-173]()

## Comprehensive Risk Framework with Curve Shocks

For more comprehensive risk management, FinancePy enables systematic shocking of curve parameters:

```mermaid
flowchart TD
    subgraph "Risk Analysis Framework"
        BaseCurve["Base Interest Rate Curve"]
        Benchmarks["Curve Benchmarks\n(Deposits, FRAs, Swaps)"]
        ParShocker["IborSingleCurveParShocker"]
        BumpsGrid["Defined Bumps Grid"]
        ShockedCurves["Shocked Curves"]
        Portfolio["Product Portfolio"]
        RiskReport["Risk Report"]
    end
    
    BaseCurve --> Benchmarks
    Benchmarks --> ParShocker
    BaseCurve --> ParShocker
    BumpsGrid --> ParShocker
    ParShocker --> ShockedCurves
    ShockedCurves --> Portfolio
    Portfolio --> RiskReport
    
    subgraph "Risk Measures"
        DV01["DV01 by Tenor"]
        KeyRateDurations["Key Rate Durations"]
        CrossGamma["Cross Gamma Effects"]
        StressTests["Stress Test Results"]
    end
    
    RiskReport --> DV01
    RiskReport --> KeyRateDurations
    RiskReport --> CrossGamma
    RiskReport --> StressTests
```

Sources:
- [golden_tests/TestFinIborCurveParRateShock.py:25-139]()
- [golden_tests/TestFinIborBenchmarksReport.py:29-182]()
- [unit_tests/test_FinIborBenchmarksReport.py:22-175]()

## Summary

FinancePy provides a comprehensive suite of tools for risk management, from simple Greeks calculation to sophisticated interest rate and volatility surface modeling. The key risk management capabilities include:

1. Greek calculations for options (Delta, Gamma, Vega, Theta, Rho)
2. Yield curve risk analysis through bumping and shifting
3. Volatility surface calibration and risk assessment
4. Monte Carlo methods for complex derivatives
5. Scenario analysis and stress testing

By combining these tools, users can build robust risk management frameworks to understand and mitigate financial risks across various asset classes and market conditions.

Sources:
- [financepy/models/black_scholes.py:67-171]()
- [financepy/market/curves/discount_curve.py:384-401]()
- [financepy/market/volatility/fx_vol_surface_plus.py:1-1212]()
- [golden_tests/TestFinIborCurveRiskEngine.py:23-234]()