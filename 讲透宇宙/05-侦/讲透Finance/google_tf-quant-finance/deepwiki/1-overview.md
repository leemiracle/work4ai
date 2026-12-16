<!-- source: DeepWiki mcp.deepwiki.com · repo google/tf-quant-finance · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ci_build/Dockerfile](ci_build/Dockerfile)
- [ci_build/cloudbuild.yaml](ci_build/cloudbuild.yaml)
- [tf_quant_finance/BUILD](tf_quant_finance/BUILD)
- [tf_quant_finance/__init__.py](tf_quant_finance/__init__.py)
- [tf_quant_finance/experimental/BUILD](tf_quant_finance/experimental/BUILD)
- [tf_quant_finance/experimental/__init__.py](tf_quant_finance/experimental/__init__.py)
- [tf_quant_finance/experimental/finite_difference/BUILD](tf_quant_finance/experimental/finite_difference/BUILD)
- [tf_quant_finance/experimental/finite_difference/README.md](tf_quant_finance/experimental/finite_difference/README.md)
- [tf_quant_finance/experimental/finite_difference/__init__.py](tf_quant_finance/experimental/finite_difference/__init__.py)
- [tf_quant_finance/experimental/finite_difference/methods.py](tf_quant_finance/experimental/finite_difference/methods.py)
- [tf_quant_finance/math/README.md](tf_quant_finance/math/README.md)
- [tf_quant_finance/models/cir/BUILD](tf_quant_finance/models/cir/BUILD)

</details>



TensorFlow Quantitative Finance (TF Quant Finance) is a library that provides high-performance quantitative finance tools built on TensorFlow. It leverages TensorFlow's hardware acceleration capabilities and automatic differentiation to efficiently implement pricing models, risk calculations, and other quantitative finance applications.

> **Note**: As mentioned in the project README, this library is no longer actively maintained and has been archived. If you depend on its functionality, you may want to fork it and continue development elsewhere.

## Library Purpose and Scope

TF Quant Finance aims to provide efficient implementations of common quantitative finance algorithms and models, with a focus on performance and flexibility. The library is designed to support:

- Option pricing and derivatives modeling
- Stochastic process simulation
- Interest rate modeling and curve construction
- Monte Carlo methods for pricing
- Mathematical utilities commonly used in finance

Sources: [README.md:22-28]()

## Library Architecture

TF Quant Finance is structured in three tiers, each building on the capabilities of the layers below:

```mermaid
graph TD
    A["TF Quant Finance"] --> B["Tier 1: Foundational Methods"]
    A --> C["Tier 2: Mid-level Methods"]
    A --> D["Tier 3: Pricing Models"]
    
    B --> B1["Optimization"]
    B --> B2["Interpolation"]
    B --> B3["Root Finders"]
    B --> B4["Random Number Generation"]
    B --> B5["Linear Algebra"]
    
    C --> C1["ODE & PDE Solvers"]
    C --> C2["Ito Process Framework"]
    C --> C3["Diffusion Path Generators"]
    C --> C4["Copula Samplers"]
    
    D --> D1["Option Pricing Models"]
    D --> D2["Interest Rate Models"]
    D --> D3["Volatility Models"]
    D --> D4["Rate Curve Building"]
    D --> D5["Payoff Descriptions"]
```

The three-tier structure supports different levels of abstraction:

1. **Foundational Methods**: Core mathematical utilities that form the building blocks for higher-level components
2. **Mid-level Methods**: Implementations of common financial mathematical techniques
3. **Pricing Models**: Specific implementations of pricing models and related financial utilities

Sources: [README.md:30-46](), [tf_quant_finance/BUILD:28-59]()

## Core Components

TF Quant Finance organizes its functionality into several main modules:

```mermaid
graph LR
    A["tf_quant_finance"] --> B["black_scholes"]
    A --> C["math"]
    A --> D["models"]
    A --> E["rates"]
    A --> F["experimental"]
    A --> G["datetime"]
    A --> H["utils"]
    
    B --> B1["vanilla_prices.py"]
    B --> B2["implied_vol.py"]
    
    C --> C1["interpolation"]
    C --> C2["random_ops"]
    C --> C3["root_search.py"]
    C --> C4["optimizer"]
    C --> C5["pde"]
    
    D --> D1["hull_white"]
    D --> D2["hjm"]
    D --> D3["generic_ito_process.py"]
    D --> D4["cir"]
    
    E --> E1["swap_curve_fit"]
    E --> E2["swap_curve_bootstrap"]
    E --> E3["cashflows"]
    
    F --> F1["american_option_pricing"]
    F --> F2["local_volatility"]
    F --> F3["local_stochastic_volatility"]
    F --> F4["pricing_platform"]
```

### Key Module Functions

1. **black_scholes**: Implements the Black-Scholes model for option pricing
2. **math**: Provides mathematical utilities like interpolation, optimization, and random number generation
3. **models**: Contains stochastic process models including Hull-White, Heath-Jarrow-Morton, and generic Ito processes
4. **rates**: Implements tools for yield curve construction and interest rate calculations
5. **experimental**: Houses newer or less stable features including American option pricing and volatility models
6. **datetime**: Provides date and time utilities for financial calculations
7. **utils**: Contains general utility functions used throughout the library

Sources: [tf_quant_finance/__init__.py:70-94](), [tf_quant_finance/BUILD:28-59](), [tf_quant_finance/experimental/__init__.py:14-37]()

## Mathematical Utilities

The math module provides essential numerical methods frequently needed in quantitative finance:

```mermaid
graph TD
    A["tf_quant_finance.math"] --> B["interpolation"]
    A --> C["random_ops"]
    A --> D["root_search"]
    A --> E["optimizer"]
    A --> F["pde"]
    A --> G["segment_ops"]
    A --> H["piecewise"]
    
    C --> C1["sobol"]
    C --> C2["halton"]
    C --> C3["multivariate_normal"]
    
    F --> F1["finite_difference"]
    
    B --> B1["cubic"]
    B --> B2["linear"]
```

These utilities include:

- **Interpolation**: Linear and cubic interpolation methods for curve fitting
- **Optimization**: Algorithms for numerical optimization problems
- **PDE Solvers**: Methods for solving partial differential equations using finite difference methods
- **Random Number Generation**: Low-discrepancy sequences (Sobol, Halton) for efficient Monte Carlo simulation
- **Root Finding**: Brent's method for finding roots of functions in one dimension
- **Segment Operations**: Utility methods for applying element-wise operations in segments

Sources: [tf_quant_finance/math/README.md:1-23]()

## Stochastic Process Modeling

A key feature of TF Quant Finance is its framework for modeling and simulating stochastic processes:

```mermaid
flowchart TD
    A["Stochastic Process Definition"] --> B["Process Type"]
    B -->|"Generic Ito"| C["GenericItoProcess"]
    B -->|"Hull-White"| D["HullWhiteModel"]
    B -->|"HJM"| E["HeathJarrowMorton"]
    B -->|"CIR"| F["CoxIngersollRoss"]
    B -->|"Local Vol"| G["LocalVolatilityModel"]
    
    C --> H["Path Sampling"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H -->|"Euler"| I["euler_sampling.sample"]
    H -->|"Milstein"| J["milstein_sampling.sample"]
    
    I --> K["Sample Paths"]
    J --> K
    
    K --> L["Pricing Applications"]
```

The library supports:

- Various stochastic process models (Ito processes, Hull-White, Heath-Jarrow-Morton, etc.)
- Path sampling methods (Euler, Milstein)
- Integration with pricing models for option valuation and risk calculations

Sources: [README.md:80-95](), [tf_quant_finance/models/cir/BUILD:1-46]()

## Installation and Usage

TF Quant Finance requires Python 3.7 or later and TensorFlow 2.7 or later. It can be installed via pip:

```
pip3 install --upgrade tensorflow
pip3 install --upgrade tf-quant-finance
```

For more detailed installation instructions, including how to build from source, see [Installation and Setup](#1.2).

Sources: [README.md:48-69]()

## Examples

The library includes numerous examples demonstrating its capabilities, including:

- American option pricing under the Black-Scholes model
- Monte Carlo simulation with Euler schemes
- Black-Scholes pricing and implied volatility calculation
- Root finding using Brent's method
- Swap curve fitting
- Performance optimization through vectorization and XLA compilation

For more examples and tutorials, see [Examples and Tutorials](#7).

Sources: [README.md:102-117]()

## Key Implementation Patterns

TF Quant Finance follows several common implementation patterns:

- Public API functions call into core implementation functions
- Vectorized operations for processing batches of inputs efficiently
- Support for automatic differentiation for gradient calculations
- Input validation and preprocessing
- Hardware acceleration through TensorFlow's XLA compilation

The library is designed to efficiently handle batched calculations across multiple inputs, which is particularly useful for simulations, sensitivity analysis, and calibration tasks.

Sources: [README.md:113-115]()

## Development Status

While TF Quant Finance is no longer actively maintained, it provides implementations for many important quantitative finance models and algorithms, including:

- Black-Scholes and other option pricing models
- Hull-White and Heath-Jarrow-Morton interest rate models
- Local volatility and stochastic volatility models
- Path sampling for various Ito processes
- Rate curve construction algorithms

For users requiring continued development, the recommendation is to fork the repository and continue development separately.

Sources: [README.md:3-6](), [README.md:79-101]()

---

