<!-- source: DeepWiki mcp.deepwiki.com · repo domokane/FinancePy · page 1 Overview · fetched 2026-11-12 -->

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

