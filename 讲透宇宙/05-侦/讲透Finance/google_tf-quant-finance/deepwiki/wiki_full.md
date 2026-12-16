# Page: Overview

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

# Page: Library Architecture

# Library Architecture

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
- [tf_quant_finance/math/BUILD](tf_quant_finance/math/BUILD)
- [tf_quant_finance/math/README.md](tf_quant_finance/math/README.md)
- [tf_quant_finance/math/__init__.py](tf_quant_finance/math/__init__.py)
- [tf_quant_finance/math/custom_loops.py](tf_quant_finance/math/custom_loops.py)
- [tf_quant_finance/math/custom_loops_test.py](tf_quant_finance/math/custom_loops_test.py)
- [tf_quant_finance/math/diff_ops.py](tf_quant_finance/math/diff_ops.py)
- [tf_quant_finance/math/diff_ops_test.py](tf_quant_finance/math/diff_ops_test.py)
- [tf_quant_finance/math/gradient.py](tf_quant_finance/math/gradient.py)
- [tf_quant_finance/math/gradient_test.py](tf_quant_finance/math/gradient_test.py)
- [tf_quant_finance/math/jacobian.py](tf_quant_finance/math/jacobian.py)
- [tf_quant_finance/math/jacobian_test.py](tf_quant_finance/math/jacobian_test.py)
- [tf_quant_finance/math/piecewise.py](tf_quant_finance/math/piecewise.py)
- [tf_quant_finance/math/piecewise_test.py](tf_quant_finance/math/piecewise_test.py)
- [tf_quant_finance/math/segment_ops.py](tf_quant_finance/math/segment_ops.py)
- [tf_quant_finance/math/segment_ops_test.py](tf_quant_finance/math/segment_ops_test.py)
- [tf_quant_finance/models/cir/BUILD](tf_quant_finance/models/cir/BUILD)

</details>



This document describes the architecture of TensorFlow Quantitative Finance (TF Quant Finance), a library that provides high-performance components for quantitative finance leveraging TensorFlow's hardware acceleration and automatic differentiation capabilities.

## Overview

TF Quant Finance is structured as a layered architecture with three primary tiers of abstraction, each building upon the lower levels to provide comprehensive quantitative finance functionality.

```mermaid
graph TD
    subgraph "Library Structure"
        A["TensorFlow Core"] --> B["Tier 1: Foundational Methods"]
        B --> C["Tier 2: Mid-level Methods"]
        C --> D["Tier 3: Pricing Methods & Quant Finance Utilities"]
    end

    subgraph "Tier 1: Foundational Methods"
        B1["math.interpolation"] 
        B2["math.random_ops"]
        B3["math.optimizer"]
        B4["math.root_search"]
        B5["math.pde"]
    end

    subgraph "Tier 2: Mid-level Methods"
        C1["models.generic_ito_process"]
        C2["models.hull_white"]
        C3["models.hjm"]
        C4["models.euler_sampling"]
    end

    subgraph "Tier 3: Pricing Methods"
        D1["black_scholes"] 
        D2["rates"] 
        D3["experimental.local_volatility"]
        D4["experimental.american_option_pricing"]
    end

    B --> B1 & B2 & B3 & B4 & B5
    C --> C1 & C2 & C3 & C4
    D --> D1 & D2 & D3 & D4
```

**Library Tiers**:

1. **Foundational Methods**: Core mathematical utilities such as optimization, interpolation, root finders, random and quasi-random number generation.

2. **Mid-level Methods**: ODE & PDE solvers, Ito process framework, diffusion path generators, and copula samplers.

3. **Pricing Methods and Finance Utilities**: Specific pricing models (Local Volatility, Stochastic Volatility, Hull-White), rate curve building, payoff descriptions, and schedule generation.

Sources: [README.md:30-46](), [tf_quant_finance/__init__.py:71-83](), [tf_quant_finance/BUILD:28-43]()

## Core Module Structure

TF Quant Finance is organized into several core modules that implement the different tiers of the architecture:

```mermaid
graph LR
    A["tf_quant_finance"] --> B["black_scholes"]
    A --> C["math"]
    A --> D["models"]
    A --> E["rates"]
    A --> F["experimental"]
    A --> G["datetime"]
    A --> H["utils"]
    A --> I["types"]
    
    subgraph "Quantitative Modeling"
        D --> D1["generic_ito_process"]
        D --> D2["hull_white"]
        D --> D3["hjm"]
        D --> D4["euler_sampling"]
        D1 --> D2 & D3
    end
    
    subgraph "Mathematical Utilities"
        C --> C1["interpolation"]
        C --> C2["random_ops"]
        C --> C3["root_search"]
        C --> C4["optimization"]
        C --> C5["gradient"]
        C --> C6["piecewise"]
        C --> C7["pde"]
    end
    
    subgraph "Financial Instruments"
        B --> B1["vanilla_prices"]
        B --> B2["implied_vol"]
        E --> E1["swap_curve_bootstrap"]
        E --> E2["cashflows"]
    end
    
    subgraph "Experimental Features"
        F --> F1["local_volatility"]
        F --> F2["american_option_pricing"]
        F --> F3["instruments"]
        F --> F4["local_stochastic_volatility"]
    end
```

Sources: [tf_quant_finance/__init__.py:71-83](), [tf_quant_finance/math/__init__.py:15-34](), [tf_quant_finance/experimental/__init__.py:15-22](), [tf_quant_finance/BUILD:28-43]()

## Mathematical Core

The mathematical foundation (`math` module) provides essential building blocks used throughout the library:

```mermaid
graph TD
    subgraph "tf_quant_finance.math Module Structure"
        M["math"] --> MI["interpolation"]
        M --> MR["random_ops"]
        M --> MO["optimizer"]
        M --> MRS["root_search"]
        M --> MP["piecewise"]
        M --> MPD["pde"]
        M --> MDO["diff_ops"]
        M --> MG["gradient"]
        M --> MJ["jacobian"]
        M --> MSO["segment_ops"]
        M --> MQM["qmc"]
        M --> MI2["integration"]
        M --> MC["custom_loops"]
    end
    
    subgraph "Core Mathematical Operations"
        MG --> MG1["fwd_gradient"]
        MG --> MG2["gradients"]
        MG --> MG3["value_and_gradient"]
        MG --> MG4["make_val_and_grad_fn"]
        
        MJ --> MJ1["jacobian"]
        MJ --> MJ2["value_and_jacobian"]
        
        MDO --> MDO1["diff"]
        
        MP --> MP1["PiecewiseConstantFunc"]
        MP --> MP2["find_interval_index"]
        
        MR --> MR1["sobol"]
        MR --> MR2["halton"]
        MR --> MR3["multivariate_normal"]
    end
```

The math module provides:

1. **Automatic Differentiation Support**: `gradient.py` and `jacobian.py` provide utilities for computing gradients and Jacobians, essential for optimization and model calibration.

2. **Piecewise Functions**: `piecewise.py` implements the `PiecewiseConstantFunc` class for defining and evaluating piecewise constant functions, critical for representing time-dependent parameters.

3. **Numerical Methods**: Tools for root finding, optimization, interpolation, and solving PDEs.

4. **Random Operations**: Generates random and quasi-random sequences for Monte Carlo simulations.

Sources: [tf_quant_finance/math/BUILD:10-29](), [tf_quant_finance/math/__init__.py:15-34](), [tf_quant_finance/math/gradient.py:14-280](), [tf_quant_finance/math/piecewise.py:15-453]()

## Stochastic Process Modeling

The `models` module provides a framework for defining and simulating stochastic processes:

```mermaid
graph TD
    subgraph "Stochastic Process Framework"
        SP["models"] --> GIP["GenericItoProcess"]
        SP --> HW["HullWhiteModel"]
        SP --> HJM["QuasiGaussianHJM"]
        SP --> ES["euler_sampling"]
        
        GIP --> HW
        GIP --> HJM
        
        subgraph "Process Parameters"
            PP1["drift_fn"]
            PP2["volatility_fn"]
            PP3["corr_matrix"]
            
            PP1 -.-> GIP
            PP2 -.-> GIP
            PP3 -.-> GIP
        end
        
        subgraph "Sampling Methods"
            ES --> MCG["Monte Carlo Generation"]
            ES --> PS["Path Simulation"]
        end
        
        HW --> IR["Interest Rate Models"]
        HJM --> IR
    end
```

The stochastic process modeling framework centers around:

1. **GenericItoProcess**: Base class for defining and simulating Ito processes
2. **Specialized Models**: Implementation of common interest rate models (Hull-White, Heath-Jarrow-Morton)
3. **Sampling Methods**: Euler and other discretization schemes for path generation

Sources: [README.md:80-94](), [tf_quant_finance/models/cir/BUILD:15-29]()

## Implementation Patterns

TF Quant Finance follows several key implementation patterns:

```mermaid
flowchart LR
    A["Public API"] --> B["Core Implementation"]
    B --> C["TensorFlow Ops"]
    
    subgraph "Vectorization & Performance"
        VP1["Batch Processing"]
        VP2["XLA Compilation"]
        VP3["Custom Loops"]
        
        B -.-> VP1 & VP2 & VP3
    end
    
    subgraph "Automatic Differentiation"
        AD1["Forward Gradients"]
        AD2["Backward Gradients"]
        AD3["Value and Gradient"]
        
        AD1 --> MFG["math.fwd_gradient"]
        AD2 --> MG["math.gradients"]
        AD3 --> MVG["math.value_and_gradient"]
        
        B -.-> AD1 & AD2 & AD3
    end
    
    subgraph "Input Handling"
        IH1["Type Conversion"]
        IH2["Validation"]
        IH3["Broadcasting"]
        
        A -.-> IH1 & IH2 & IH3
    end
```

Key implementation patterns include:

1. **Vectorization**: Operations are designed to efficiently process batches of inputs through vectorized implementations

2. **Automatic Differentiation**: Leverages TensorFlow's automatic differentiation for gradients used in optimization and sensitivity analysis

3. **Custom Numerical Methods**: Specialized implementations of numerical methods for quantitative finance applications

4. **Public API Design**: Clear separation between public interfaces and internal implementations

Sources: [tf_quant_finance/math/gradient.py:14-280](), [tf_quant_finance/math/piecewise.py:15-453](), [tf_quant_finance/math/custom_loops.py:15-453]()

## Monte Carlo Simulation Framework

Monte Carlo simulation is a key capability of the library:

```mermaid
flowchart TD
    subgraph "Monte Carlo Simulation Framework"
        A["Process Definition"] --> B["Path Sampling"]
        B --> C["Payoff Calculation"]
        C --> D["Pricing"]
        
        subgraph "Process Types"
            PT1["GenericItoProcess"]
            PT2["HullWhiteModel"]
            PT3["HJM Models"]
            
            A --> PT1 & PT2 & PT3
        end
        
        subgraph "Sampling Methods"
            SM1["euler_sampling.sample"]
            SM2["milstein_sampling.sample"]
            
            B --> SM1 & SM2
        end
        
        subgraph "Path Generation"
            PG1["Random Numbers"]
            PG2["Path Construction"]
            
            PG1 --> MR["math.random_ops"]
            MR --> SOB["sobol"]
            MR --> HAL["halton"]
            
            SM1 & SM2 --> PG1 & PG2
        end
        
        subgraph "Pricing Applications"
            PA1["Option Pricing"]
            PA2["Derivatives Valuation"]
            
            C --> PA1 & PA2
        end
    end
```

The Monte Carlo framework includes:

1. **Stochastic Process Definition**: Define processes using drift and volatility functions
2. **Path Generation**: Sample paths using Euler or Milstein schemes
3. **Numerical Integration**: Compute expectation through Monte Carlo averaging
4. **Random Number Generation**: Support for various sampling methods including low-discrepancy sequences

Sources: [README.md:80-94](), [tf_quant_finance/math/random_ops]() (referenced in BUILD files)

## Integration with TensorFlow

TF Quant Finance tightly integrates with TensorFlow to leverage its core capabilities:

```mermaid
graph TD
    subgraph "TensorFlow Integration"
        TF["TensorFlow Core"] --> AD["Automatic Differentiation"]
        TF --> GP["GPU/TPU Acceleration"]
        TF --> XLA["XLA Compilation"]
        
        AD --> FWD["Forward Mode"]
        AD --> BACK["Backward Mode"]
        
        FWD --> SENS["Sensitivities"]
        BACK --> GRAD["Gradients"]
        
        subgraph "TF Quant Finance"
            TQFM["math Module"]
            TQFB["black_scholes Module"]
            TQFR["rates Module"]
            
            TQFM --> GRAD & SENS
            TQFB --> GRAD
            TQFR --> GRAD
        end
        
        GP --> PERF["Performance Optimization"]
        XLA --> PERF
        
        PERF --> TQFM & TQFB & TQFR
    end
```

Key aspects of TensorFlow integration:

1. **Automatic Differentiation**: Used for computing option price sensitivities and model calibration
2. **Hardware Acceleration**: Leverages GPUs and TPUs for high-performance computation
3. **XLA Compilation**: Just-in-time compilation for performance optimization
4. **TensorFlow Ops**: Core numerical operations implemented using TensorFlow operations

Sources: [README.md:24-28](), [tf_quant_finance/__init__.py:35-66](), [tf_quant_finance/math/gradient.py:14-280](), [tf_quant_finance/math/jacobian.py:1-117]()

## Experimental Features

The `experimental` module contains features under active development:

```mermaid
graph TD
    subgraph "Experimental Features"
        EXP["experimental"] --> LV["local_volatility"]
        EXP --> LSV["local_stochastic_volatility"]
        EXP --> AOP["american_option_pricing"]
        EXP --> INST["instruments"]
        EXP --> LSM["lsm_algorithm"]
        EXP --> PP["pricing_platform"]
        EXP --> SVI["svi"]
        EXP --> FD["finite_difference"]
        
        LV --> VOL["Volatility Modeling"]
        LSV --> VOL
        
        AOP --> OPT["Option Pricing"]
        LSM --> OPT
        
        FD --> NUM["Numerical Methods"]
        
        INST --> PP
    end
```

Experimental modules include:

1. **Local and Stochastic Volatility Models**: Implementation of advanced volatility models
2. **American Option Pricing**: Methods for pricing options with early exercise features
3. **Financial Instruments**: Abstract representations of various financial instruments
4. **Finite Difference Methods**: Numerical methods for solving PDEs in finance

Sources: [tf_quant_finance/experimental/__init__.py:15-22](), [tf_quant_finance/experimental/BUILD:12-45](), [tf_quant_finance/experimental/finite_difference/__init__.py:15-25]()

## Development and Build System

TF Quant Finance uses Bazel as its build system:

| Component | Purpose |
|-----------|---------|
| Bazel | Build system for compiling and testing the library |
| Python 3.7+ | Required Python version |
| TensorFlow 2.7+ | Core dependency for tensor operations and auto-differentiation |
| TensorFlow Probability | Used for probability distributions and statistical tools |
| NumPy | Used for numerical operations |

Key development files:
- `BUILD` files - Define build targets and dependencies
- `__init__.py` files - Define public API surface
- Test files (`*_test.py`) - Validate implementation correctness

Sources: [README.md:49-66](), [README.md:123-152](), [ci_build/Dockerfile:1-26](), [ci_build/cloudbuild.yaml:1-24]()

## Usage Workflow

The typical workflow for using TF Quant Finance follows this pattern:

```mermaid
flowchart LR
    subgraph "Model Definition"
        MD1["Define Process Parameters"]
        MD2["Create Stochastic Process"]
        
        MD1 --> MD2
    end
    
    subgraph "Simulation"
        SIM1["Sample Paths"]
        SIM2["Apply Payoff Function"]
        
        MD2 --> SIM1
        SIM1 --> SIM2
    end
    
    subgraph "Pricing & Analysis"
        PA1["Compute Price"]
        PA2["Compute Sensitivities"]
        
        SIM2 --> PA1
        PA1 --> PA2
    end
    
    subgraph "Low-level Components"
        LLC1["math.random_ops"]
        LLC2["math.interpolation"]
        LLC3["math.optimizer"]
        
        LLC1 -.-> SIM1
        LLC2 -.-> PA1
        LLC3 -.-> PA2
    end
```

This workflow demonstrates how the different layers of the library work together to facilitate quantitative finance tasks from model definition to pricing and analysis.

Sources: [README.md:105-117]()

## Module Dependencies and Interaction

The module dependency structure reflects the layered architecture:

```mermaid
graph TD
    subgraph "Module Dependencies"
        BS["black_scholes"] --> M["math"]
        MOD["models"] --> M
        R["rates"] --> M
        EXP["experimental"] --> M & BS & MOD & R
        
        subgraph "Math Dependencies"
            M --> TF["TensorFlow"]
            M --> NP["NumPy"]
        end
        
        subgraph "Models Dependencies"
            MOD --> M
            MOD --> TF
        end
        
        subgraph "Rates Dependencies"
            R --> M
            R --> TF
        end
        
        subgraph "Black-Scholes Dependencies"
            BS --> M
            BS --> TF
        end
    end
```

Key dependencies:
- All modules depend on `math` for core numerical capabilities
- All modules ultimately depend on TensorFlow
- Experimental features may depend on any of the stable modules

Sources: [tf_quant_finance/BUILD:28-43](), [tf_quant_finance/math/BUILD:10-29](), [tf_quant_finance/experimental/BUILD:12-45]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILD](BUILD)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [build_pip_pkg.sh](build_pip_pkg.sh)
- [ci_build/Dockerfile](ci_build/Dockerfile)
- [ci_build/cloudbuild.yaml](ci_build/cloudbuild.yaml)
- [setup.py](setup.py)
- [tf_quant_finance/math/README.md](tf_quant_finance/math/README.md)

</details>



This document provides comprehensive instructions for installing and setting up TensorFlow Quant Finance (TF Quant Finance) library. This guide focuses on the technical requirements, installation methods, and initial configuration needed to begin working with the library. For information about the overall architecture of the library, see [Library Architecture](#1.1).

## Prerequisites

Before installing TF Quant Finance, ensure your system meets the following requirements:

| Requirement | Version |
|-------------|---------|
| Python | 3.7 or higher |
| TensorFlow | ≥ 2.7 |
| TensorFlow Probability | Between v0.11.0 and v0.12.1 |
| NumPy | ≥ 1.21 |
| attrs | ≥ 18.2.0 |
| protobuf | Any compatible version |

Sources: [setup.py:59-61](), [README.md:52-54]()

## Installation Methods

TF Quant Finance can be installed using two primary methods:

1. **Pip installation** - Recommended for most users
2. **Building from source** - For developers or custom builds

The following diagram illustrates the installation methods and their relationship to the system architecture:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["pip install\ntf-quant-finance"] --> TF["TF Quant Finance"]
        B["Build from Source"] --> TF
    end
    
    subgraph "Dependencies"
        TF --> D1["TensorFlow ≥ 2.7"]
        TF --> D2["TensorFlow Probability\n0.11.0-0.12.1"]
        TF --> D3["NumPy ≥ 1.21"]
        TF --> D4["attrs ≥ 18.2.0"]
        TF --> D5["protobuf"]
    end
    
    subgraph "TF Quant Finance Architecture"
        TF --> L1["Foundation Layer\n(Mathematical Utilities)"]
        L1 --> L2["Mid-Level Methods\n(ODE/PDE Solvers, Processes)"]
        L2 --> L3["Pricing Methods\n(Models, Curve Building)"]
    end
```

Sources: [README.md:48-68](), [setup.py:59-61]()

## Pip Installation (Recommended)

The pip installation is the easiest way to get started with the library and is suitable for most users.

### Step 1: Install TensorFlow

```bash
pip3 install --upgrade tensorflow
```

### Step 2: Install TF Quant Finance

```bash
pip3 install --upgrade tf-quant-finance
```

Note: You may need to add the `--user` option if you don't have administrator privileges.

Sources: [README.md:58-66]()

## Building from Source

For developers or users who need custom builds, you can build TF Quant Finance from source.

### Development Environment Setup

Before building from source, you need to set up your development environment with the following tools:

1. **Bazel** - The build system used by TF Quant Finance
2. **Git** - For cloning the repository
3. **Python 3** - With development headers

The following diagram shows the build process workflow:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Build with Bazel"]
    C --> D["Install Custom Package"]
    
    subgraph "Dependencies Installation"
        B1["TensorFlow ≥ 2.7"]
        B2["TensorFlow Probability 0.11.0-0.12.1"]
        B3["NumPy ≥ 1.21"]
        B4["attrs"]
        B5["Bazel Build System"]
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        B --> B5
    end
    
    subgraph "Build Process"
        C1["bazel build :build_pip_pkg"]
        C2["./bazel-bin/build_pip_pkg artifacts"]
        C --> C1
        C1 --> C2
    end
    
    subgraph "Installation"
        D1["pip install artifacts/*.whl"]
        D --> D1
    end
```

Sources: [README.md:133-152](), [build_pip_pkg.sh:16-77]()

### Step-by-Step Build Instructions

1. Install Bazel following the [Bazel installation instructions](https://docs.bazel.build/versions/master/install.html)

2. Install the required Python dependencies:
   ```bash
   pip3 install --upgrade tf-nightly tensorflow-probability==0.12.1 numpy==1.21 attrs dataclasses
   ```

3. Clone the repository:
   ```bash
   git clone https://github.com/google/tf-quant-finance.git
   cd tf-quant-finance
   ```

4. Build the package:
   ```bash
   bazel build :build_pip_pkg
   ./bazel-bin/build_pip_pkg artifacts
   ```

5. Install the built wheel file:
   ```bash
   pip install --user --upgrade artifacts/*.whl
   ```

Sources: [README.md:183-192](), [BUILD:15-27]()

## Package Structure

After installation, the TF Quant Finance package structure will look like this:

```mermaid
graph TD
    subgraph "tf_quant_finance Package"
        A["tf_quant_finance"] --> B["black_scholes"]
        A --> C["math"]
        A --> D["models"]
        A --> E["rates"]
        A --> F["experimental"]
        
        subgraph "Mathematical Utilities"
            C --> C1["interpolation"]
            C --> C2["random_ops"]
            C --> C3["root_search"]
            C --> C4["optimizer"]
            C --> C5["pde"]
        end
        
        subgraph "Models"
            D --> D1["hull_white"]
            D --> D2["hjm"]
            D --> D3["generic_ito_process"]
        end
        
        subgraph "Pricing Components"
            B --> B1["vanilla_prices"]
            B --> B2["implied_vol"]
            E --> E1["swap_curve_fit"]
            E --> E2["swap_curve_bootstrap"]
        end
    end
```

Sources: [tf_quant_finance/math/README.md:1-24]()

## Verifying Installation

After installing TF Quant Finance, you can verify your installation by running a simple Python script:

```python
import tensorflow as tf
import tf_quant_finance as tff

# Print the versions
print(f"TensorFlow version: {tf.__version__}")
print(f"TF Quant Finance version: {tff.__version__}")

# Try a simple operation
option_price = tff.black_scholes.option_price(
    volatilities=0.2,
    strikes=100.0,
    expiries=1.0,
    spots=100.0,
    discount_rates=0.05)

print(f"Black-Scholes option price: {option_price}")
```

Sources: [README.md:108-110]()

## Nightly Builds

For users who want to access the latest features and updates (which may be less stable), TF Quant Finance provides nightly builds:

```bash
pip3 install --upgrade tff-nightly
```

Sources: [setup.py:41-46]()

## Troubleshooting Common Installation Issues

### Package Conflicts

If you encounter dependency conflicts, try installing in a clean virtual environment:

```bash
python -m venv tff_env
source tff_env/bin/activate  # On Windows, use: tff_env\Scripts\activate
pip install --upgrade pip
pip install --upgrade tensorflow
pip install --upgrade tf-quant-finance
```

### Version Compatibility

Ensure you're using compatible versions of TensorFlow and TensorFlow Probability. The library is tested with specific version combinations as specified in the requirements.

Sources: [setup.py:59-61](), [README.md:136-137]()

## Docker Development Environment

For a consistent development environment, you can use the provided Docker configuration:

```bash
# Build the Docker image
docker build -t tf-quant-finance -f ci_build/Dockerfile .

# Run a container
docker run -it -v $(pwd):/workspace tf-quant-finance
```

This creates a container with all dependencies pre-installed.

Sources: [ci_build/Dockerfile:1-26](), [ci_build/cloudbuild.yaml:1-24]()

## Next Steps

After successfully installing TF Quant Finance, you might want to:

1. Explore the [examples](#7) to understand how to use the library
2. Learn about the [mathematical utilities](#5) provided by the library
3. Explore specific [option pricing](#2) or [interest rate models](#3)

Sources: [README.md:103-117]()

---

# Page: Option Pricing

# Option Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/black_scholes/__init__.py](tf_quant_finance/black_scholes/__init__.py)
- [tf_quant_finance/black_scholes/implied_vol_approximation.py](tf_quant_finance/black_scholes/implied_vol_approximation.py)
- [tf_quant_finance/black_scholes/implied_vol_approximation_test.py](tf_quant_finance/black_scholes/implied_vol_approximation_test.py)
- [tf_quant_finance/black_scholes/implied_vol_lib.py](tf_quant_finance/black_scholes/implied_vol_lib.py)
- [tf_quant_finance/black_scholes/implied_vol_lib_test.py](tf_quant_finance/black_scholes/implied_vol_lib_test.py)
- [tf_quant_finance/black_scholes/implied_vol_newton_root.py](tf_quant_finance/black_scholes/implied_vol_newton_root.py)
- [tf_quant_finance/black_scholes/implied_vol_newton_root_test.py](tf_quant_finance/black_scholes/implied_vol_newton_root_test.py)
- [tf_quant_finance/black_scholes/implied_vol_utils.py](tf_quant_finance/black_scholes/implied_vol_utils.py)
- [tf_quant_finance/black_scholes/vanilla_prices.py](tf_quant_finance/black_scholes/vanilla_prices.py)
- [tf_quant_finance/black_scholes/vanilla_prices_test.py](tf_quant_finance/black_scholes/vanilla_prices_test.py)
- [tf_quant_finance/experimental/american_option_pricing/BUILD](tf_quant_finance/experimental/american_option_pricing/BUILD)
- [tf_quant_finance/experimental/american_option_pricing/__init__.py](tf_quant_finance/experimental/american_option_pricing/__init__.py)
- [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py](tf_quant_finance/experimental/american_option_pricing/andersen_lake.py)
- [tf_quant_finance/experimental/american_option_pricing/andersen_lake_test.py](tf_quant_finance/experimental/american_option_pricing/andersen_lake_test.py)
- [tf_quant_finance/experimental/american_option_pricing/common.py](tf_quant_finance/experimental/american_option_pricing/common.py)
- [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py](tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py)
- [tf_quant_finance/experimental/american_option_pricing/exercise_boundary_test.py](tf_quant_finance/experimental/american_option_pricing/exercise_boundary_test.py)

</details>



This page provides a comprehensive overview of the option pricing functionality in TF Quant Finance. The library offers implementations for various option types including European options, binary options, barrier options, and experimental support for American options. All implementations leverage TensorFlow's computational capabilities, enabling efficient pricing of large batches of options with automatic differentiation support.

For interest rate modeling used in option pricing, see [Interest Rate Models](#3). For details on mathematical utilities that support option pricing, see [Mathematical Utilities](#5).

## Option Pricing Components

TF Quant Finance provides a comprehensive set of option pricing models, with the Black-Scholes model serving as the foundation for European options and extensions for more exotic derivatives.

### Option Pricing Module Hierarchy

```mermaid
graph TD
    TF["tf_quant_finance"] --> BS["black_scholes"]
    TF --> EXP["experimental"]
    
    BS --> VP["vanilla_prices.py"]
    BS --> IV["implied_vol_lib.py"]
    BS --> IVN["implied_vol_newton_root.py"]
    BS --> IVA["implied_vol_approximation.py"]
    
    VP --> OP["option_price()"]
    VP --> BP["binary_price()"]
    VP --> BAP["barrier_price()"]
    VP --> AON["asset_or_nothing_price()"]
    VP --> SP["swaption_price()"]
    
    EXP --> AOP["american_option_pricing"]
    
    AOP --> AL["andersen_lake.py"]
    AOP --> EB["exercise_boundary.py"]
```

Sources: [tf_quant_finance/black_scholes/__init__.py:14-64](), [tf_quant_finance/black_scholes/vanilla_prices.py:14-25](), [tf_quant_finance/experimental/american_option_pricing/__init__.py:1-12]()

## European Option Pricing

European options can only be exercised at expiration. TF Quant Finance implements the Black-Scholes model for pricing European options through the `option_price` function.

### Key Parameters for `option_price`

| Parameter | Description |
|-----------|-------------|
| `volatilities` | Volatilities to expiry |
| `strikes` | Strike prices of the options |
| `expiries` | Time to expiry for each option |
| `spots`/`forwards` | Current spot price or forward price (one must be provided) |
| `discount_rates`/`discount_factors` | Interest rates or discount factors for time value of money |
| `dividend_rates` | Continuous dividend rates on the underlying assets |
| `is_call_options` | Boolean tensor indicating whether each option is a call (True) or put (False) |
| `is_normal_volatility` | Whether to use normal (True) or lognormal (False) volatility model |

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:28-113]()

### European Option Pricing Process Flow

```mermaid
graph LR
    A["Inputs"] --> B["Validate Inputs"]
    B --> C["Convert to Tensors"]
    C --> D["Calculate Forward Prices"]
    D --> E["Determine Volatility Type"]
    
    E -->|"Lognormal Model"| F1["Calculate d1, d2"]
    E -->|"Normal Model"| F2["Calculate d1"]
    
    F1 --> G1["Compute Call Value:\nF*N(d1) - K*N(d2)"]
    F2 --> G2["Compute Call Value:\n(F-K)*N(d1) + σ*pdf(d1)"]
    
    G1 --> H["Apply Put-Call Conversion\nif needed"]
    G2 --> H
    
    H --> I["Apply Discounting"]
    I --> J["Return Option Prices"]
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:123-182]()

### European Option Usage Example

```python
import tf_quant_finance as tff

# Price a batch of 5 vanilla call options
volatilities = [0.0001, 102.0, 2.0, 0.1, 0.4]
forwards = [1.0, 2.0, 3.0, 4.0, 5.0]
strikes = [3.0]  # Will be broadcast to match other dimensions
expiries = 1.0   # Will be broadcast to shape [5]
prices = tff.black_scholes.option_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:44-60]()

## Binary and Asset-or-Nothing Options

Binary and asset-or-nothing options are derivatives that pay discrete amounts based on whether the option expires in-the-money.

### Binary Options

Binary options (also called digital options) pay a fixed amount if the option expires in-the-money and zero otherwise. The `binary_price` function implements this pricing.

```python
# Price a batch of binary call options
prices = tff.black_scholes.binary_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:449-548]()

### Asset-or-Nothing Options

Asset-or-nothing options pay out the value of the underlying asset if the option expires in-the-money, and nothing otherwise.

```python
# Price asset-or-nothing call options
prices = tff.black_scholes.asset_or_nothing_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:608-706]()

## Barrier Options

Barrier options have payoffs that depend on whether the underlying asset price reaches a specified barrier level during the option's lifetime.

### Types of Barrier Options

```mermaid
graph TD
    A["Barrier Options"] --> B["Knock-In\n(Option activates when\nbarrier is hit)"]
    A --> C["Knock-Out\n(Option terminates when\nbarrier is hit)"]
    
    B --> D["Up-and-In\n(Barrier above initial price)"]
    B --> E["Down-and-In\n(Barrier below initial price)"]
    
    C --> F["Up-and-Out\n(Barrier above initial price)"]
    C --> G["Down-and-Out\n(Barrier below initial price)"]
    
    D --> H["call_price = barrier_price(\nbarriers, is_barrier_down=False,\nis_knock_out=False, is_call_options=True)"]
    E --> I["put_price = barrier_price(\nbarriers, is_barrier_down=True,\nis_knock_out=False, is_call_options=False)"]
    F --> J["call_price = barrier_price(\nbarriers, is_barrier_down=False,\nis_knock_out=True, is_call_options=True)"]
    G --> K["put_price = barrier_price(\nbarriers, is_barrier_down=True,\nis_knock_out=True, is_call_options=False)"]
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:185-446]()

### Barrier Option Example

```python
# Calculate price of a down-and-out call option
barrier_price = tff.black_scholes.barrier_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    spots=spots,
    barriers=barriers,  # Barrier levels
    rebates=rebates,    # Payment if barrier is hit for knock-out
    is_barrier_down=True,
    is_knock_out=True,
    is_call_options=True)
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:185-291]()

## Implied Volatility Calculation

TF Quant Finance provides methods to calculate implied volatility from option prices, which is essential for calibrating models and understanding market expectations.

### Implied Volatility Methods

The library offers two primary methods for computing implied volatility:

1. **Newton's Method** (`ImpliedVolMethod.NEWTON`): Uses Newton's root-finding algorithm to find accurate implied volatility values.
2. **Fast Approximation** (`ImpliedVolMethod.FAST_APPROX`): Uses the Stefanica-Radoicic algorithm for faster but approximate implied volatility calculations.

```mermaid
graph TD
    A["Option Price"] --> B["implied_vol()"]
    
    B --> C{"Method?"}
    
    C -->|"ImpliedVolMethod.FAST_APPROX"| D["implied_vol_approximation.py\nStefanica-Radoicic Algorithm"]
    C -->|"ImpliedVolMethod.NEWTON"| E["implied_vol_newton_root.py\nNewton's Method"]
    
    D --> F["Compute Implied Volatility\nfrom Polya Approximation"]
    E --> G["Initial Guess"]
    G --> H["Newton Root Finding"]
    H --> I{"Converged?"}
    
    I -->|"Yes"| J["Return Implied Vol"]
    I -->|"No"| K{"Max Iterations?"}
    
    K -->|"Yes"| L["Return Best Guess + Convergence Status"]
    K -->|"No"| H
    
    F --> M["Return Implied Vol"]
```

Sources: [tf_quant_finance/black_scholes/implied_vol_lib.py:24-171](), [tf_quant_finance/black_scholes/implied_vol_newton_root.py:36-185](), [tf_quant_finance/black_scholes/implied_vol_approximation.py:20-432]()

### Implied Volatility Example

```python
# Calculate implied volatility using Newton's method
implied_vols = tff.black_scholes.implied_vol(
    prices=market_prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    method=tff.black_scholes.ImpliedVolMethod.NEWTON)

# For faster but less precise results
approx_vols = tff.black_scholes.implied_vol(
    prices=market_prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    method=tff.black_scholes.ImpliedVolMethod.FAST_APPROX)
```

Sources: [tf_quant_finance/black_scholes/implied_vol_lib.py:35-140]()

## American Option Pricing

American options can be exercised at any time before expiration, making their pricing more complex than European options. TF Quant Finance provides an experimental implementation using the Andersen-Lake approximation.

### American Option Pricing Implementation

```mermaid
graph TD
    A["American Option"] --> B["andersen_lake()"]
    
    B --> C["Calculate European Option Price"]
    C --> D["Calculate Exercise Boundary"]
    
    D --> E["exercise_boundary()"]
    E --> F["Iterative Calculation\nvia Newton's Method"]
    F --> G["Converged Boundary"]
    
    G --> H["Gauss-Kronrod Integration\nover Early Exercise Premium"]
    H --> I["Add Early Exercise Premium\nto European Price"]
    I --> J["Return American Option Price"]
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-221](), [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:229-364]()

### American Option Example

```python
# Price American options using Andersen-Lake approximation
american_prices = tff.experimental.american_option_pricing.andersen_lake(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    spots=spots,
    discount_rates=discount_rates,
    dividend_rates=dividend_rates,
    is_call_options=is_call_options,
    grid_num_points=40,            # Number of time points in grid
    integration_num_points_kronrod=31,  # Points for numerical integration
    max_iterations_exercise_boundary=200)
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-148]()

## Comparing Option Types and Pricing Models

The following table summarizes the various option types and pricing models available in TF Quant Finance:

| Option Type | Function | File Location | Description |
|-------------|----------|---------------|-------------|
| European | `option_price()` | black_scholes/vanilla_prices.py | Standard call/put options exercisable at expiry |
| Binary | `binary_price()` | black_scholes/vanilla_prices.py | Fixed payout if option expires in-the-money |
| Asset-or-Nothing | `asset_or_nothing_price()` | black_scholes/vanilla_prices.py | Pays underlying asset value if in-the-money |
| Barrier | `barrier_price()` | black_scholes/vanilla_prices.py | Activates or terminates when price hits barrier |
| American | `andersen_lake()` | experimental/american_option_pricing/andersen_lake.py | Exercisable any time before expiry |
| Swaption | `swaption_price()` | black_scholes/vanilla_prices.py | Option on interest rate swaps |

Sources: [tf_quant_finance/black_scholes/__init__.py:14-64](), [tf_quant_finance/experimental/american_option_pricing/__init__.py:1-12]()

## Performance Considerations

- All functions support vectorized operations, allowing efficient pricing of large batches of options
- Calculations leverage TensorFlow's automatic differentiation for gradient-based tasks like hedging
- American option pricing is computationally more intensive due to the boundary calculation and numerical integration
- For large batches, consider using XLA compilation through `tf.function(jit_compile=True)` for improved performance

Sources: [tf_quant_finance/black_scholes/vanilla_prices_test.py:720-758]()

---

# Page: Black-Scholes Model

# Black-Scholes Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/black_scholes/__init__.py](tf_quant_finance/black_scholes/__init__.py)
- [tf_quant_finance/black_scholes/implied_vol_approximation.py](tf_quant_finance/black_scholes/implied_vol_approximation.py)
- [tf_quant_finance/black_scholes/implied_vol_approximation_test.py](tf_quant_finance/black_scholes/implied_vol_approximation_test.py)
- [tf_quant_finance/black_scholes/implied_vol_lib.py](tf_quant_finance/black_scholes/implied_vol_lib.py)
- [tf_quant_finance/black_scholes/implied_vol_lib_test.py](tf_quant_finance/black_scholes/implied_vol_lib_test.py)
- [tf_quant_finance/black_scholes/implied_vol_newton_root.py](tf_quant_finance/black_scholes/implied_vol_newton_root.py)
- [tf_quant_finance/black_scholes/implied_vol_newton_root_test.py](tf_quant_finance/black_scholes/implied_vol_newton_root_test.py)
- [tf_quant_finance/black_scholes/implied_vol_utils.py](tf_quant_finance/black_scholes/implied_vol_utils.py)
- [tf_quant_finance/black_scholes/vanilla_prices.py](tf_quant_finance/black_scholes/vanilla_prices.py)
- [tf_quant_finance/black_scholes/vanilla_prices_test.py](tf_quant_finance/black_scholes/vanilla_prices_test.py)

</details>



This document explains the implementation of the Black-Scholes model in TF Quant Finance, focusing on the option pricing functions and implied volatility calculations provided by the library. For information about American option pricing, see [American Option Pricing](#2.2), and for more advanced volatility models, see [Volatility Models](#4.3).

## 1. Overview

The Black-Scholes model is a mathematical model for pricing European options and other derivative securities. TF Quant Finance implements the Black-Scholes model in a vectorized manner, allowing for efficient computation of option prices for large batches of options with different parameters.

The implementation supports:
- Vanilla European call and put options
- Binary (cash-or-nothing) options
- Asset-or-nothing options
- Barrier options
- Swaptions

Additionally, it provides functions for calculating implied volatilities from market prices using different methods.

### Black-Scholes Model in TF Quant Finance Architecture

```mermaid
graph TD
    subgraph "Black-Scholes Module"
        BS["black_scholes"]
        BS --> VP["vanilla_prices.py"]
        BS --> IV["implied_vol"]
        
        VP --> OP["option_price()"]
        VP --> BP["binary_price()"]
        VP --> BAP["barrier_price()"]
        VP --> ANP["asset_or_nothing_price()"]
        VP --> SP["swaption_price()"]
        
        IV --> IVA["implied_vol_approximation.py"]
        IV --> IVN["implied_vol_newton_root.py"]
        IV --> IVL["implied_vol_lib.py"]
        
        IVA --> IVAA["FAST_APPROX method"]
        IVN --> IVNN["NEWTON method"]
        IVL --> IVM["ImpliedVolMethod"]
    end
    
    OP --> BS_FORMULA["Black-Scholes Formula"]
    BP --> BS_CDF["Normal CDF"]
    BAP --> BARRIER_CALC["Barrier Calculations"]
    
    IVL --> UDIST["UnderlyingDistribution"]
    UDIST --> LOGNORMAL["LOG_NORMAL"]
    UDIST --> NORMAL["NORMAL (Bachelier)"]
```

Sources: [tf_quant_finance/black_scholes/__init__.py:14-64](), [tf_quant_finance/black_scholes/vanilla_prices.py:14-25](), [tf_quant_finance/black_scholes/implied_vol_lib.py:15-72]()

## 2. Core Option Pricing Functions

TF Quant Finance implements several option pricing functions under the Black-Scholes model. All functions support vectorized operations, allowing for pricing of multiple options with different parameters in a single call.

### 2.1 Parameter Conventions

The option pricing functions generally take the following parameters:

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `volatilities` | Volatility to expiry | Required for pricing |
| `strikes` | Strike prices | Required |
| `expiries` | Time to expiry in years | Required |
| `spots` or `forwards` | Current spot price or forward price | Must provide one but not both |
| `discount_rates` or `discount_factors` | Risk-free rate or discount factor | Optional, default is no discounting |
| `dividend_rates` | Continuous dividend yield | Optional, default is 0 |
| `is_call_options` | Boolean indicating call or put | Optional, default is call |
| `is_normal_volatility` | Whether to use normal or log-normal volatility | Optional, default is log-normal |

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:28-40](), [tf_quant_finance/black_scholes/vanilla_prices.py:68-113]()

### 2.2 Vanilla European Option Pricing

The function `option_price()` implements the Black-Scholes formula for European options:

```mermaid
flowchart TD
    A["option_price()"] --> B["Input Validation"]
    B --> C["Calculate d1 & d2"]
    C --> D["Lognormal Model"]
    C --> E["Normal Model"]
    D --> F["Apply Call/Put Logic"]
    E --> F
    F --> G["Return Discounted Price"]
    
    subgraph "Lognormal Calculation"
        D --> D1["d1 = (ln(F/K)/σ√T) + σ√T/2"]
        D1 --> D2["d2 = d1 - σ√T"]
        D2 --> D3["Call Value = F*N(d1) - K*N(d2)"]
    end
    
    subgraph "Normal Calculation"
        E --> E1["d1 = (F-K)/σ√T"]
        E1 --> E2["Call Value = (F-K)*N(d1) + σ√T*n(d1)"]
    end
```

Example usage:

```python
# Price a batch of 5 vanilla call options
volatilities = np.array([0.0001, 102.0, 2.0, 0.1, 0.4])
forwards = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
strikes = np.array([3.0])  # Will be broadcast to match shape
expiries = 1.0
prices = tff.black_scholes.option_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
# Results: [0., 2., 2.048, 1.000, 2.073]
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:41-182](), [tf_quant_finance/black_scholes/vanilla_prices_test.py:32-46]()

### 2.3 Binary (Cash-or-Nothing) Option Pricing

The `binary_price()` function calculates the price of binary options that pay a fixed amount if the option expires in-the-money:

```mermaid
flowchart LR
    A["binary_price()"] --> B["Input Processing"]
    B --> C["Calculate d2"]
    C --> D["Calculate N(d2)"]
    D --> E["Discounted Binary Price"]
    
    subgraph "Lognormal Model"
        CL["d2 = ln(F/K)/σ√T - σ√T/2"]
    end
    
    subgraph "Normal Model"
        CN["d2 = (F-K)/σ√T"]
    end
    
    C --> CL
    C --> CN
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:449-605](), [tf_quant_finance/black_scholes/vanilla_prices_test.py:190-203]()

### 2.4 Asset-or-Nothing Option Pricing

The `asset_or_nothing_price()` function calculates prices for options that pay the value of the underlying asset if the option expires in-the-money:

```python
# Price a batch of asset-or-nothing options
prices = tff.black_scholes.asset_or_nothing_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

An asset-or-nothing call option pays out one unit of the underlying asset if the spot is above the strike at maturity, while a put pays out if it's below the strike.

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:608-764](), [tf_quant_finance/black_scholes/vanilla_prices_test.py:353-366]()

### 2.5 Barrier Option Pricing

Barrier options are path-dependent options where the payoff depends on whether the underlying asset price reaches a certain level (the barrier) during the option's lifetime. The `barrier_price()` function supports four types of barrier options:

1. Up-and-in: Activated when price rises above barrier
2. Up-and-out: Knocked out when price rises above barrier
3. Down-and-in: Activated when price falls below barrier
4. Down-and-out: Knocked out when price falls below barrier

```mermaid
flowchart TD
    A["barrier_price()"] --> B["Process Inputs"]
    B --> C["Calculate Parameters"]
    C --> D["Compute Mask Matrix"]
    D --> E["Compute Terms Matrix"]
    E --> F["Compute CDF Matrix"]
    F --> G["Apply Masks and Sum Terms"]
    
    subgraph "Barrier Types"
        BA["Up-and-in"]
        BB["Up-and-out"] 
        BC["Down-and-in"]
        BD["Down-and-out"]
    end
    
    D --> BA
    D --> BB
    D --> BC
    D --> BD
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:185-446](), [tf_quant_finance/black_scholes/vanilla_prices_test.py:570-717]()

### 2.6 Swaption Pricing

The Black-Scholes model is also applied to price European swaptions through the `swaption_price()` function. A swaption gives the holder the right to enter into an interest rate swap at a future date with predetermined terms.

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:767-1157](), [tf_quant_finance/black_scholes/vanilla_prices_test.py:760-773]()

## 3. Implied Volatility Calculation

The implied volatility is the volatility value that, when used in the Black-Scholes formula, gives a theoretical price matching the observed market price. TF Quant Finance provides two main methods for calculating implied volatility:

### 3.1 Available Methods

```mermaid
graph TD
    A["implied_vol()"] --> B{"Method Selection"}
    B -->|"ImpliedVolMethod.NEWTON"| C["Newton Root Method"]
    B -->|"ImpliedVolMethod.FAST_APPROX"| D["Stefanica-Radiocic Approximation"]
    
    C --> E["implied_vol_newton_root.py"]
    D --> F["implied_vol_approximation.py"]
    
    E --> G["More Accurate"]
    F --> H["Faster"]
    
    subgraph "Underlying Distribution"
        I["UnderlyingDistribution.LOG_NORMAL"]
        J["UnderlyingDistribution.NORMAL"]
    end
    
    C --> I
    C --> J
    D --> I
```

Sources: [tf_quant_finance/black_scholes/implied_vol_lib.py:35-171]()

### 3.2 Newton's Method

The Newton's method implementation (`implied_vol_newton()`) is more accurate but may require more computational resources:

```python
# Calculate implied volatility using Newton's method
implied_vols, converged, failed = tff.black_scholes.implied_vol_newton(
    prices=prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    discount_factors=discount_factors,
    is_call_options=is_call_options)
```

This method supports both lognormal (Black-Scholes) and normal (Bachelier) underlying distributions. It returns three values:
1. The calculated implied volatilities
2. Boolean indicators showing whether each calculation converged
3. Boolean indicators showing whether each calculation failed

Sources: [tf_quant_finance/black_scholes/implied_vol_newton_root.py:36-171](), [tf_quant_finance/black_scholes/implied_vol_newton_root.py:187-247]()

### 3.3 Fast Approximation Method

The fast approximation method (`implied_vol_approx()`) uses the Stefanica-Radiocic algorithm, which is faster but less accurate:

```python
# Calculate implied volatility using the fast approximation method
implied_vols = tff.black_scholes.implied_vol_approx(
    prices=prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)
```

This method only supports lognormal distribution and provides a single return value with the approximated implied volatilities.

Sources: [tf_quant_finance/black_scholes/implied_vol_approximation.py:20-145](), [tf_quant_finance/black_scholes/implied_vol_approximation.py:191-325]()

### 3.4 Unified Interface

The `implied_vol()` function provides a unified interface to both methods:

```python
# Using the default method (Newton)
implied_vols = tff.black_scholes.implied_vol(
    prices=prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards)

# Explicitly selecting a method
implied_vols = tff.black_scholes.implied_vol(
    prices=prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    method=tff.black_scholes.ImpliedVolMethod.FAST_APPROX)
```

Sources: [tf_quant_finance/black_scholes/implied_vol_lib.py:35-171](), [tf_quant_finance/black_scholes/__init__.py:24-62]()

## 4. Implementation Details

### 4.1 Vectorization and Broadcasting

All Black-Scholes functions are designed to work efficiently with tensor operations, supporting batching and broadcasting following TensorFlow's broadcasting rules:

```mermaid
graph LR
    A["Input Tensors"] --> B["TensorFlow Broadcasting"]
    B --> C["Vectorized Calculations"]
    C --> D["Batched Option Prices"]
    
    subgraph "Input Shapes"
        A1["volatilities: [n]"]
        A2["strikes: [m]"]
        A3["expiries: [k]"]
        A4["forwards: [p]"]
    end
    
    subgraph "Output Shape"
        D1["prices: [max(n,m,k,p)]"]
    end
    
    A --> A1
    A --> A2
    A --> A3
    A --> A4
    D --> D1
```

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:43-65](), [tf_quant_finance/black_scholes/vanilla_prices_test.py:156-168]()

### 4.2 Numerical Stability

The implementation includes special handling for edge cases to ensure numerical stability:

1. Zero volatility: Returns intrinsic value of the option
2. Zero expiry: Returns intrinsic value of the option
3. Very long expiry: Approaches the underlying asset price for calls, strike price for puts

Sources: [tf_quant_finance/black_scholes/vanilla_prices_test.py:66-131]()

### 4.3 Gradients and Differentiability

The Black-Scholes implementation supports automatic differentiation, allowing for calculation of greeks (sensitivity measures) through TensorFlow's gradients:

```python
# Calculate option price gradients (greeks)
with tf.GradientTape() as tape:
    tape.watch([spot, volatility, strike, expiry])
    price = tff.black_scholes.option_price(
        volatilities=volatility,
        strikes=strike,
        expiries=expiry,
        spots=spot)
    
# Get all greeks at once
delta, vega, gamma, theta = tape.gradient(
    price, [spot, volatility, strike, expiry])
```

The implementation ensures that gradients are smooth and continuous, even at points where the function might appear non-differentiable.

Sources: [tf_quant_finance/black_scholes/vanilla_prices_test.py:494-551]()

## 5. Model Assumptions and Limitations

The Black-Scholes model implemented in TF Quant Finance assumes:

1. No arbitrage opportunities
2. Option exercise is European (at expiry only)
3. Constant risk-free rate and volatility
4. No transaction costs
5. Lognormal distribution of asset prices (default) or normal distribution (when specified)

For pricing options with American exercise style (early exercise allowed), refer to [American Option Pricing](#2.2). For models with stochastic volatility, see [Volatility Models](#4.3).

Sources: [tf_quant_finance/black_scholes/vanilla_prices.py:63-67]()

## 6. Conclusion

The Black-Scholes model implementation in TF Quant Finance provides a comprehensive set of tools for pricing various types of options and calculating implied volatilities. The implementation leverages TensorFlow's tensor operations for efficient vectorized calculations, making it suitable for pricing large batches of options and for applications requiring automatic differentiation, such as calculating option greeks or model calibration.

---

# Page: American Option Pricing

# American Option Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/experimental/american_option_pricing/BUILD](tf_quant_finance/experimental/american_option_pricing/BUILD)
- [tf_quant_finance/experimental/american_option_pricing/__init__.py](tf_quant_finance/experimental/american_option_pricing/__init__.py)
- [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py](tf_quant_finance/experimental/american_option_pricing/andersen_lake.py)
- [tf_quant_finance/experimental/american_option_pricing/andersen_lake_test.py](tf_quant_finance/experimental/american_option_pricing/andersen_lake_test.py)
- [tf_quant_finance/experimental/american_option_pricing/common.py](tf_quant_finance/experimental/american_option_pricing/common.py)
- [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py](tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py)
- [tf_quant_finance/experimental/american_option_pricing/exercise_boundary_test.py](tf_quant_finance/experimental/american_option_pricing/exercise_boundary_test.py)

</details>



This document explains the implementation of American option pricing in TF Quant Finance using the Andersen-Lake approximation. This implementation is considered experimental and provides high-performance pricing for American options that can be exercised at any time before expiry. For European option pricing that only allows exercise at expiry, see [Black-Scholes Model](#2.1).

## 1. Overview of American Option Pricing

American options differ from European options in that they can be exercised at any point before expiration. This early exercise feature makes pricing American options more computationally challenging, as it requires determining the optimal exercise boundary - the threshold at which it becomes optimal to exercise the option early.

The TF Quant Finance library implements the Andersen-Lake approximation method for American option pricing. This approach offers a good balance between accuracy and computational efficiency compared to traditional approaches like binomial trees.

```mermaid
flowchart TD
    A["Input Parameters"] --> B["Exercise Boundary Calculation"]
    B --> C["Early Exercise Premium Calculation"]
    D["European Option Price"] --> E["Final American Option Price"]
    C --> E
    
    subgraph "American Option Process"
        B
        C
        E
    end
    
    subgraph "Input Parameters"
        A1["volatilities"]
        A2["strikes"]
        A3["expiries"]
        A4["spots/forwards"]
        A5["discount_rates/factors"]
        A6["dividend_rates"]
        A7["is_call_options"]
        
        A --> A1
        A --> A2
        A --> A3
        A --> A4
        A --> A5
        A --> A6
        A --> A7
    end
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:1-322](), [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:1-365]()

## 2. The Andersen-Lake Method

The Andersen-Lake method, as implemented in TF Quant Finance, expresses the American option price as the sum of:

1. The corresponding European option price
2. An early exercise premium calculated through numerical integration

The method is based on the work by Leif Andersen, Mark Lake, and Dimitri Offengenden and provides a computationally efficient approximation for American option pricing.

The formula for American option price using the Andersen-Lake method is:

```
American Price = European Price + Early Exercise Premium
```

where the Early Exercise Premium is calculated as the difference between two integral terms that represent the value of early exercise.

```mermaid
flowchart LR
    A["European Option Price"] --> D["American Option Price"]
    B["Integral Term 1"] --> C["Early Exercise Premium"]
    E["Integral Term 2"] --> C
    C --> D
    
    subgraph "Andersen-Lake Approximation"
        B
        C
        E
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-322]()

## 3. Implementation Architecture

The American option pricing implementation in TF Quant Finance is structured around three main components:

1. **Exercise Boundary Calculation**: Computes the critical asset price at which early exercise is optimal
2. **Integration Components**: Calculates the early exercise premium through numerical integration
3. **Pricing Function**: Combines the European price and early exercise premium

```mermaid
classDiagram
    class andersen_lake {
        +andersen_lake()
        -_andersen_lake()
    }
    
    class exercise_boundary {
        +exercise_boundary()
        +boundary_numerator()
        +boundary_denominator()
    }
    
    class common {
        +standard_normal_cdf()
        +d_plus()
        +d_minus()
        +divide_with_positive_denominator()
        +machine_eps()
    }
    
    class integration_methods {
        +gauss_kronrod()
        +gauss_legendre()
    }
    
    class black_scholes {
        +option_price()
    }
    
    andersen_lake --> exercise_boundary: uses
    andersen_lake --> common: uses
    andersen_lake --> integration_methods: uses
    andersen_lake --> black_scholes: uses
    exercise_boundary --> common: uses
    exercise_boundary --> integration_methods: uses
```

Sources: [tf_quant_finance/experimental/american_option_pricing/BUILD:9-43](), [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:1-322](), [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:1-365]()

### 3.1 Exercise Boundary Calculation

The exercise boundary is a critical component in American option pricing. It represents the threshold asset price at which it's optimal to exercise the option early. This boundary is calculated through an iterative process defined in the `exercise_boundary` function.

The calculation involves:

1. Starting with an initial boundary approximation
2. Iteratively refining the boundary by calculating its numerator and denominator
3. Using cubic spline interpolation to create a continuous boundary function

```mermaid
flowchart TD
    A["Initial Boundary Approximation"] --> B["Calculate Boundary Numerator"]
    A --> C["Calculate Boundary Denominator"]
    B --> D["Update Boundary Function"]
    C --> D
    D --> E{Converged?}
    E -->|No| B
    E -->|Yes| F["Final Exercise Boundary Function"]
    
    subgraph "exercise_boundary()"
        A
        B
        C
        D
        E
    end
    
    subgraph "boundary_numerator()"
        G["Calculate First Term"]
        H["Integration with Gauss-Legendre"]
        I["Combine Terms"]
        
        B --> G
        B --> H
        G --> I
        H --> I
    end
    
    subgraph "boundary_denominator()"
        J["Calculate First Term"]
        K["Integration with Gauss-Legendre"]
        L["Combine Terms"]
        
        C --> J
        C --> K
        J --> L
        K --> L
    end
```

Sources: [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:21-364]()

### 3.2 Numerical Integration Methods

The implementation uses two numerical integration methods:

1. **Gauss-Legendre Integration**: Used in the exercise boundary calculation
2. **Gauss-Kronrod Integration**: Used for calculating the early exercise premium

These numerical methods are crucial for efficiently approximating the integrals that appear in the Andersen-Lake formula.

| Integration Method | Used For | Implementation |
|---|---|---|
| Gauss-Legendre | Exercise boundary calculation | From `tf_quant_finance.math.integration.gauss_legendre` |
| Gauss-Kronrod | Early exercise premium calculation | From `tf_quant_finance.math.integration.gauss_kronrod` |

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:295-321](), [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:116-226]()

## 4. API Usage

The main entry point for pricing American options is the `andersen_lake` function. Below is a table of its key parameters:

| Parameter | Description | Default |
|---|---|---|
| `volatilities` | Volatilities to expiry of the options | Required |
| `strikes` | Strike prices of the options | Required |
| `expiries` | Time to expiry of each option | Required |
| `spots` | Current spot prices (alternative to `forwards`) | Optional |
| `forwards` | Forward prices to maturity (alternative to `spots`) | Optional |
| `discount_rates` | Risk-free interest rates | Optional |
| `discount_factors` | Discount factors to expiry | Optional |
| `dividend_rates` | Continuous dividend rates | Optional |
| `is_call_options` | Whether options are calls (True) or puts (False) | True |
| `grid_num_points` | Number of points in time grid | 10 |
| `integration_num_points_kronrod` | Number of points for Gauss-Kronrod integration | 31 |
| `integration_num_points_legendre` | Number of points for Gauss-Legendre integration | 32 |
| `max_iterations_exercise_boundary` | Maximum iterations for exercise boundary calculation | 30 |
| `tolerance_exercise_boundary` | Convergence tolerance for exercise boundary | 1e-8 |
| `tolerance_kronrod` | Tolerance for Gauss-Kronrod integration | 1e-8 |

A typical usage example:

```python
import tf_quant_finance as tff

# Define option parameters
volatilities = [0.2, 0.3]
strikes = [100.0, 110.0]
expiries = [1.0, 2.0]
spots = [100.0, 100.0]
discount_rates = [0.03, 0.03]
dividend_rates = [0.01, 0.01]
is_call_options = [True, False]

# Price American options
prices = tff.experimental.american_option_pricing.andersen_lake(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    spots=spots,
    discount_rates=discount_rates,
    dividend_rates=dividend_rates,
    is_call_options=is_call_options,
    grid_num_points=40,
    integration_num_points_kronrod=31,
    integration_num_points_legendre=32,
    max_iterations_exercise_boundary=500,
    tolerance_exercise_boundary=1e-11,
    tolerance_kronrod=1e-11,
    dtype=tf.float64
)
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-151]()

## 5. Implementation Details

### 5.1 Core Functions

The implementation is centered around these primary functions:

```mermaid
flowchart TD
    A["andersen_lake()"] --> B["_andersen_lake()"]
    B --> C["exercise_boundary()"]
    C --> D["boundary_numerator()"]
    C --> E["boundary_denominator()"]
    B --> F["gauss_kronrod()"]
    D --> G["gauss_legendre()"]
    E --> G
    B --> H["option_price()"]
    
    subgraph "API Function"
        A
    end
    
    subgraph "Main Implementation"
        B
        H
    end
    
    subgraph "Exercise Boundary"
        C
        D
        E
        G
    end
    
    subgraph "Integration"
        F
        G
    end
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-322](), [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:21-364]()

### 5.2 Data Flow and Transformations

The implementation handles data transformations to ensure efficient batched calculations:

1. Inputs are converted to TensorFlow tensors
2. Data is reshaped to enable vectorized operations
3. Call and put options are handled through transformations (using put-call parity)
4. Numerical stability is ensured through special handling of edge cases

```mermaid
flowchart TD
    A["Input Parameters"] --> B["Parameter Validation"]
    B --> C["Tensor Conversion"]
    C --> D["Handle Call/Put Symmetry"]
    D --> E["Exercise Boundary Calculation"]
    E --> F["Early Exercise Premium Calculation"]
    F --> G["American Option Price"]
    
    subgraph "Parameter Processing"
        B
        C
        D
    end
    
    subgraph "Core Calculation"
        E
        F
    end
```

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:159-220]()

### 5.3 Special Cases and Edge Conditions

The implementation handles several special cases:

1. **Expiry = 0**: When time to expiry is zero, the option price equals its intrinsic value.
2. **r = q = 0**: When both interest rate and dividend rate are zero, the exercise boundary is adjusted to ensure numerical stability.
3. **Very small values**: The implementation uses epsilon values to prevent division by zero and other numerical issues.

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:254-266](), [tf_quant_finance/experimental/american_option_pricing/common.py:37-45]()

## 6. Performance Considerations

For optimal performance when using the American option pricing implementation:

1. **Batch calculations**: The implementation is vectorized to efficiently handle batches of options.
2. **Dtype selection**: Using `tf.float64` provides better numerical stability at the cost of some performance.
3. **Tolerance and iterations**: The parameters `tolerance_exercise_boundary`, `tolerance_kronrod`, and `max_iterations_exercise_boundary` allow tuning the tradeoff between accuracy and speed.
4. **Grid points**: Increasing `grid_num_points` improves accuracy at the cost of computation time.

For large-scale production use, you may want to refer to [Performance Optimization](#7.3) for more detailed strategies.

Sources: [tf_quant_finance/experimental/american_option_pricing/andersen_lake.py:21-151](), [tf_quant_finance/experimental/american_option_pricing/exercise_boundary.py:229-295]()

---

# Page: Interest Rate Models

# Interest Rate Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/hjm/gaussian_hjm.py](tf_quant_finance/models/hjm/gaussian_hjm.py)
- [tf_quant_finance/models/hjm/gaussian_hjm_test.py](tf_quant_finance/models/hjm/gaussian_hjm_test.py)
- [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py](tf_quant_finance/models/hjm/quasi_gaussian_hjm.py)
- [tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py](tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py)
- [tf_quant_finance/models/hjm/swaption_pricing.py](tf_quant_finance/models/hjm/swaption_pricing.py)
- [tf_quant_finance/models/hjm/swaption_pricing_test.py](tf_quant_finance/models/hjm/swaption_pricing_test.py)
- [tf_quant_finance/models/hjm/swaption_util.py](tf_quant_finance/models/hjm/swaption_util.py)
- [tf_quant_finance/models/hjm/zero_coupon_bond_option_util.py](tf_quant_finance/models/hjm/zero_coupon_bond_option_util.py)
- [tf_quant_finance/models/hull_white/BUILD](tf_quant_finance/models/hull_white/BUILD)
- [tf_quant_finance/models/hull_white/__init__.py](tf_quant_finance/models/hull_white/__init__.py)
- [tf_quant_finance/models/hull_white/bermudan_swaption_test.py](tf_quant_finance/models/hull_white/bermudan_swaption_test.py)
- [tf_quant_finance/models/hull_white/calibration.py](tf_quant_finance/models/hull_white/calibration.py)
- [tf_quant_finance/models/hull_white/calibration_test.py](tf_quant_finance/models/hull_white/calibration_test.py)
- [tf_quant_finance/models/hull_white/cap_floor.py](tf_quant_finance/models/hull_white/cap_floor.py)
- [tf_quant_finance/models/hull_white/cap_floor_test.py](tf_quant_finance/models/hull_white/cap_floor_test.py)
- [tf_quant_finance/models/hull_white/hull_white_test.py](tf_quant_finance/models/hull_white/hull_white_test.py)
- [tf_quant_finance/models/hull_white/one_factor.py](tf_quant_finance/models/hull_white/one_factor.py)
- [tf_quant_finance/models/hull_white/swaption.py](tf_quant_finance/models/hull_white/swaption.py)
- [tf_quant_finance/models/hull_white/swaption_test.py](tf_quant_finance/models/hull_white/swaption_test.py)
- [tf_quant_finance/models/hull_white/vector_hull_white.py](tf_quant_finance/models/hull_white/vector_hull_white.py)
- [tf_quant_finance/models/hull_white/zero_coupon_bond_option.py](tf_quant_finance/models/hull_white/zero_coupon_bond_option.py)
- [tf_quant_finance/models/hull_white/zero_coupon_bond_option_test.py](tf_quant_finance/models/hull_white/zero_coupon_bond_option_test.py)
- [tf_quant_finance/rates/BUILD](tf_quant_finance/rates/BUILD)
- [tf_quant_finance/rates/__init__.py](tf_quant_finance/rates/__init__.py)
- [tf_quant_finance/rates/forwards.py](tf_quant_finance/rates/forwards.py)
- [tf_quant_finance/rates/swap_curve_bootstrap.py](tf_quant_finance/rates/swap_curve_bootstrap.py)
- [tf_quant_finance/rates/swap_curve_common.py](tf_quant_finance/rates/swap_curve_common.py)
- [tf_quant_finance/rates/swap_curve_fit.py](tf_quant_finance/rates/swap_curve_fit.py)
- [tf_quant_finance/rates/swap_curve_test.py](tf_quant_finance/rates/swap_curve_test.py)

</details>



This page documents the interest rate models implemented in TensorFlow Quantitative Finance (TF Quant Finance). These models allow the simulation of interest rate dynamics, pricing of interest rate derivatives, and construction of interest rate curves. For information about option pricing using these models, see [Option Pricing](#2).

## Overview

Interest rate models are stochastic processes that describe the evolution of interest rates over time. The TF Quant Finance library implements several industry-standard models with a focus on short rate models (Hull-White) and forward rate models (Heath-Jarrow-Morton). These implementations leverage TensorFlow's computational capabilities, enabling efficient simulations, derivative pricing, and model calibration.

The library offers:
- One-factor and multi-factor Hull-White (HW) models
- Gaussian and Quasi-Gaussian Heath-Jarrow-Morton (HJM) models
- Tools for interest rate curve construction
- Functionality for pricing interest rate derivatives (swaptions, caps/floors, bond options)
- Model calibration methods

### Interest Rate Models Architecture

```mermaid
graph TD
    A["tf_quant_finance.models"] --> B["hull_white"]
    A --> C["hjm"]
    D["tf_quant_finance.rates"] --> E["swap_curve_fit"]
    D --> F["swap_curve_bootstrap"]
    
    subgraph "Hull-White Models"
        B --> B1["HullWhiteModel1F"]
        B --> B2["VectorHullWhiteModel"]
        B --> B3["Derivative Pricing"]
        B3 --> B31["swaption_price()"]
        B3 --> B32["cap_floor_price()"]
        B3 --> B33["bond_option_price()"]
        B --> B4["calibration"]
        B4 --> B41["calibration_from_swaptions()"]
        B4 --> B42["calibration_from_cap_floors()"]
    end
    
    subgraph "HJM Models"
        C --> C1["GaussianHJM"]
        C --> C2["QuasiGaussianHJM"]
        C --> C3["swaption_price()"]
    end
    
    subgraph "Rate Curve Construction"
        E --> E1["Optimization-based curve fitting"]
        F --> F1["Sequential bootstrapping"]
    end
    
    classDef main fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef model fill:#f9f9f9,stroke:#333,stroke-width:1px
    classDef method fill:#f9f9f9,stroke:#333,stroke-width:1px
    
    class A,D main
    class B1,B2,C1,C2 model
    class B31,B32,B33,B41,B42,C3,E1,F1 method
```

Sources: [tf_quant_finance/models/hull_white/__init__.py](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py](). [tf_quant_finance/rates/swap_curve_fit.py](). [tf_quant_finance/rates/swap_curve_bootstrap.py]().

## Hull-White Model

The Hull-White model is a widely used short rate model that extends the Vasicek model by allowing time-dependent parameters. This enables calibration to market data through the forward rate curve.

### Mathematical Formulation

In the one-factor Hull-White model, the short rate `r(t)` follows:

```
dr(t) = (θ(t) - a(t) * r(t)) dt + σ(t) dW(t)
```

Where:
- `a(t)` is the mean reversion rate
- `σ(t)` is the volatility
- `θ(t)` is determined to match the initial forward rate curve
- `W(t)` is a standard Brownian motion

For multi-factor models, correlated processes are used:

```
dr_i(t) = (θ_i(t) - a_i(t) * r_i(t)) dt + σ_i(t) dW_i(t)
```

Where `i` indexes the factors, and `W_i` are correlated Brownian motions.

### Model Implementation and Class Hierarchy

```mermaid
classDiagram
    class GenericItoProcess {
        <<abstract>>
        +sample_paths()
        #_drift_fn()
        #_volatility_fn()
    }
    
    class VectorHullWhiteModel {
        -_mean_reversion
        -_volatility
        -_corr_matrix
        -_initial_discount_rate_fn
        +sample_paths()
        +sample_discount_curve_paths()
        +discount_bond_price()
    }
    
    class HullWhiteModel1F {
        +sample_paths()
        +sample_discount_curve_paths()
        +discount_bond_price()
    }
    
    GenericItoProcess <|-- VectorHullWhiteModel
    VectorHullWhiteModel <|-- HullWhiteModel1F
```

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:35-138](). [tf_quant_finance/models/hull_white/one_factor.py:29-138](). [tf_quant_finance/models/hull_white/hull_white_test.py:29-60]().

### Key Capabilities

The Hull-White model implementation offers:

1. **Path Simulation**
   - Exact sampling when parameters are piecewise constant
   - Euler discretization for general parameter specifications
   - Support for various random number generators (pseudo-random, Sobol, Halton)

2. **Discount Bond Pricing**
   - Analytical pricing of zero-coupon bonds based on the simulated short rate

3. **Derivative Pricing**
   - Swaptions (European and Bermudan)
   - Caps and floors
   - Zero-coupon bond options

4. **Parameter Calibration**
   - From swaption market prices
   - From cap/floor market prices

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:288-636](). [tf_quant_finance/models/hull_white/swaption.py:42-314](). [tf_quant_finance/models/hull_white/calibration.py:56-89]().

### Example: Using the Hull-White One-Factor Model

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

# Define mean-reversion as a piecewise constant function
mean_reversion = tff.math.piecewise.PiecewiseConstantFunc(
    jump_locations=[1.0, 2.0],
    values=[0.1, 0.2, 0.3],
    dtype=dtype)

# Define volatility as a piecewise constant function
volatility = tff.math.piecewise.PiecewiseConstantFunc(
    jump_locations=[0.5, 1.5],
    values=[0.01, 0.02, 0.01],
    dtype=dtype)

# Define the initial discount rate function
def discount_fn(x):
    return 0.01 * tf.ones_like(x, dtype=dtype)

# Create the Hull-White model
model = tff.models.hull_white.HullWhiteModel1F(
    mean_reversion=mean_reversion,
    volatility=volatility,
    initial_discount_rate_fn=discount_fn,
    dtype=dtype)

# Sample paths
times = np.linspace(0.0, 5.0, 101)
num_samples = 1000
paths = model.sample_paths(
    times,
    num_samples=num_samples,
    random_type=tff.math.random.RandomType.SOBOL,
    seed=[42, 42])
```

Sources: [tf_quant_finance/models/hull_white/hull_white_test.py:89-132](). [tf_quant_finance/models/hull_white/one_factor.py:55-95]().

## Heath-Jarrow-Morton (HJM) Model

The Heath-Jarrow-Morton (HJM) model is a forward rate model that directly models the evolution of the entire forward rate curve.

### Mathematical Formulation

The HJM model specifies the dynamics of the instantaneous forward rate `f(t,T)`:

```
df(t,T) = μ(t,T) dt + Σ σᵢ(t,T) dWᵢ(t)
```

Where:
- `μ(t,T)` is the drift term
- `σᵢ(t,T)` is the volatility for the i-th factor
- `Wᵢ(t)` are correlated Brownian motions

Under the risk-neutral measure, no-arbitrage conditions constrain the drift:

```
μ(t,T) = Σ σᵢ(t,T) ∫ₜᵀ σᵢ(t,u) du
```

Using the separability condition `σ(t,T) = σ(t)·h(T)` (often with `h(T) = e^(-kT)`), the HJM model can be reformulated as a Markovian model:

```
dx_i(t) = (Σⱼ y_ij(t) - k_i x_i(t)) dt + σ_i(t) dW_i(t)
dy_ij(t) = (ρ_ij σ_i(t)σ_j(t) - (k_i + k_j) y_ij(t)) dt
r(t) = Σᵢ x_i(t) + f(0, t)
```

### HJM Model Class Hierarchy

```mermaid
classDiagram
    class GenericItoProcess {
        <<abstract>>
        +sample_paths()
        #_drift_fn()
        #_volatility_fn()
    }
    
    class QuasiGaussianHJM {
        -_dim
        -_mean_reversion
        -_volatility
        -_corr_matrix
        -_initial_discount_rate_fn
        +sample_paths()
        +sample_discount_curve_paths()
    }
    
    class GaussianHJM {
        +sample_paths()
        +sample_discount_curve_paths()
    }
    
    GenericItoProcess <|-- QuasiGaussianHJM
    QuasiGaussianHJM <|-- GaussianHJM
```

Sources: [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:33-117](). [tf_quant_finance/models/hjm/gaussian_hjm.py:31-124](). 

### HJM Model Implementations

The library provides two implementations:

1. **GaussianHJM**
   - Volatility `σᵢ(t,T)` is deterministic
   - Allows exact computation of some quantities
   - Simpler and more computationally efficient

2. **QuasiGaussianHJM**
   - More general specification for volatility
   - Can depend on the short rate `r(t)`
   - Handles more complex interest rate dynamics

Both implementations support:
- Multi-factor modeling
- Path simulation using Euler discretization
- Discount curve path generation
- Swaption pricing

Sources: [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:288-457](). [tf_quant_finance/models/hjm/gaussian_hjm.py:351-521](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py:433-525]().

### Example: HJM Model Simulation

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

def discount_fn(x):
  return 0.01 * tf.ones_like(x, dtype=dtype)

# Create a 4-factor HJM model
process = tff.models.hjm.QuasiGaussianHJM(
    dim=4,
    mean_reversion=[0.03, 0.01, 0.02, 0.005],  # constant mean-reversion
    volatility=[0.01, 0.011, 0.015, 0.008],    # constant volatility
    initial_discount_rate_fn=discount_fn,
    dtype=dtype)

# Simulation times
times = np.array([0.1, 1.0, 2.0, 3.0])

# Sample paths
short_rate_paths, discount_paths, _, _ = process.sample_paths(
    times,
    num_samples=10000,
    time_step=0.1,
    random_type=tff.math.random.RandomType.STATELESS_ANTITHETIC,
    seed=[1, 2])
```

Sources: [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:85-117](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py:30-60]().

## Interest Rate Derivatives Pricing

The library provides functionality for pricing various interest rate derivatives using the implemented models.

### Pricing Process Flow

```mermaid
flowchart TD
    A["Model Selection\n(HW or HJM)"] --> B["Parameter Configuration\n(mean_reversion, volatility)"]
    B --> C["Market Data Inputs\n(yield curve, instrument details)"]
    C --> D["Pricing Method Selection\n(analytic or simulation-based)"]
    
    D --> |Analytic Method| E["Closed-Form Formulas"]
    D --> |Simulation Method| F["Monte Carlo Path Generation"]
    
    E --> G["Derivative Price"]
    F --> H["Path-wise Payoff Calculation"]
    H --> I["Expectation (Average)"]
    I --> G
    
    subgraph "Pricing Methods"
        E
        F
        H
        I
    end
```

Sources: [tf_quant_finance/models/hull_white/swaption.py:42-214](). [tf_quant_finance/models/hjm/swaption_pricing.py:37-244]().

### Available Pricing Functions

| Derivative Type | Hull-White Model | HJM Model |
|-----------------|------------------|-----------|
| European Swaptions | `hull_white.swaption_price()` | `hjm.swaption_price()` |
| Bermudan Swaptions | `hull_white.bermudan_swaption_price()` | - |
| Caps/Floors | `hull_white.cap_floor_price()` | - |
| Bond Options | `hull_white.bond_option_price()` | - |

Sources: [tf_quant_finance/models/hull_white/__init__.py:22-38](). [tf_quant_finance/models/hjm/swaption_pricing.py:37-63]().

### Example: Pricing a European Swaption

```python
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

# Swaption details (1y x 1y swaption with quarterly payments)
expiries = tf.constant([1.0], dtype=dtype)
fixed_leg_payment_times = tf.constant([1.25, 1.5, 1.75, 2.0], dtype=dtype)
fixed_leg_daycount_fractions = 0.25 * tf.ones_like(fixed_leg_payment_times)
fixed_leg_coupon = 0.011 * tf.ones_like(fixed_leg_payment_times)
floating_leg_start_times = tf.constant([1.0, 1.25, 1.5, 1.75], dtype=dtype)
floating_leg_end_times = tf.constant([1.25, 1.5, 1.75, 2.0], dtype=dtype)
floating_leg_daycount_fractions = 0.25 * tf.ones_like(floating_leg_start_times)

# Constant zero rate curve
zero_rate_fn = lambda x: 0.01 * tf.ones_like(x, dtype=dtype)

# Price the swaption using Hull-White model
price = tff.models.hull_white.swaption_price(
    expiries=expiries,
    floating_leg_start_times=floating_leg_start_times,
    floating_leg_end_times=floating_leg_end_times,
    fixed_leg_payment_times=fixed_leg_payment_times,
    floating_leg_daycount_fractions=floating_leg_daycount_fractions,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=zero_rate_fn,
    notional=100.0,
    mean_reversion=[0.03],
    volatility=[0.01],
    dtype=dtype)
```

Sources: [tf_quant_finance/models/hull_white/swaption_test.py:33-68](). [tf_quant_finance/models/hull_white/swaption.py:84-120]().

## Model Calibration

The library provides functions to calibrate model parameters to match market prices.

### Calibration Process

```mermaid
flowchart TD
    A["Market Prices\n(Swaptions or Caps/Floors)"] --> B["Initial Parameter Guess\n(mean_reversion, volatility)"]
    B --> C["Compute Model Prices"]
    C --> D["Calculate Error\n(Model vs. Market)"]
    D --> E{"Converged?"}
    E -->|"No"| F["Update Parameters\n(Optimizer Step)"]
    F --> C
    E -->|"Yes"| G["Final Calibrated Parameters"]
    
    subgraph "Optimization Loop"
        C
        D
        E
        F
    end
```

Sources: [tf_quant_finance/models/hull_white/calibration.py:56-543](). [tf_quant_finance/models/hull_white/calibration_test.py:28-70]().

### Available Calibration Functions

1. **Hull-White Calibration**:
   - `calibration_from_swaptions()`: Calibrates to swaption market prices
   - `calibration_from_cap_floors()`: Calibrates to cap/floor market prices

Both functions return a `CalibrationResult` containing:
- `mean_reversion`: Calibrated mean reversion parameter(s)
- `volatility`: Calibrated volatility parameter(s)

Sources: [tf_quant_finance/models/hull_white/calibration.py:40-53](). [tf_quant_finance/models/hull_white/__init__.py:16-18]().

### Example: Calibrating Hull-White from Swaption Prices

```python
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

# Market data
market_prices = [1.5, 2.1, 2.6, 3.2, 3.9]  # Example market prices
expiries = [1.0, 2.0, 3.0, 4.0, 5.0]
tenors = [1.0, 2.0, 3.0, 4.0, 5.0]

# Prepare swaption details
floating_leg_start_times = [...] # Structure based on expiries and tenors
floating_leg_end_times = [...]
fixed_leg_payment_times = [...]
floating_leg_daycount_fractions = [...]
fixed_leg_daycount_fractions = [...]
fixed_leg_coupon = [...]

# Constant zero rate curve
zero_rate_fn = lambda x: 0.01 * tf.ones_like(x, dtype=dtype)

# Initial guess for parameters
initial_mean_reversion = 0.01
initial_volatility = 0.005

# Calibrate the model
calibration_result, converged, iterations = tff.models.hull_white.calibration_from_swaptions(
    prices=market_prices,
    expiries=expiries,
    floating_leg_start_times=floating_leg_start_times,
    floating_leg_end_times=floating_leg_end_times,
    fixed_leg_payment_times=fixed_leg_payment_times,
    floating_leg_daycount_fractions=floating_leg_daycount_fractions,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=zero_rate_fn,
    notional=100.0,
    mean_reversion=initial_mean_reversion,
    volatility=initial_volatility,
    optimizer_fn=tff.math.optimizer.conjugate_gradient_minimize,
    dtype=dtype)
```

Sources: [tf_quant_finance/models/hull_white/calibration.py:98-184](). [tf_quant_finance/models/hull_white/calibration_test.py:157-204]().

## Interest Rate Curves

The rates module provides tools for constructing and manipulating interest rate curves.

### Curve Construction Methods

```mermaid
flowchart TD
    A["Market Instruments\n(Swaps, Bonds, etc.)"] --> B["Extract Cash Flows"]
    B --> C1["Present Value Matching\n(swap_curve_fit)"]
    B --> C2["Sequential Bootstrapping\n(swap_curve_bootstrap)"]
    
    C1 --> D1["Initial Curve Guess"]
    D1 --> E1["Compute Model Present Values"]
    E1 --> F1["Calculate Error"]
    F1 --> G1{"Converged?"}
    G1 -->|"No"| H1["Update Curve"]
    H1 --> E1
    G1 -->|"Yes"| I["Final Rate Curve"]
    
    C2 --> D2["Short Rate Determination"]
    D2 --> E2["Sequential Rate Calculation"]
    E2 --> I
    
    subgraph "Optimization Approach"
        D1
        E1
        F1
        G1
        H1
    end
    
    subgraph "Bootstrapping Approach"
        D2
        E2
    end
```

Sources: [tf_quant_finance/rates/swap_curve_fit.py:48-319](). [tf_quant_finance/rates/swap_curve_bootstrap.py:33-44]().

### Key Curve Construction Functions

1. **`swap_curve_fit`**: 
   - Uses optimization to find the curve that minimizes the error between model-implied and market prices
   - Supports OIS discounting
   - Can handle various interpolation methods

2. **`swap_curve_bootstrap`**:
   - Constructs a curve by sequentially solving for rates
   - More direct approach when the curve can be uniquely determined from instruments
   - Generally faster but less flexible than optimization

Both functions return a `SwapCurveBuilderResult` containing the rates, discount factors, and metadata about the construction process.

Sources: [tf_quant_finance/rates/__init__.py:27-28](). [tf_quant_finance/rates/swap_curve_common.py:20-52]().

### Example: Building a Swap Curve

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = np.float64

# Swap maturities and par rates
maturities = [1.0, 2.0, 3.0, 5.0, 7.0, 10.0, 30.0]
par_swap_rates = [0.02855, 0.03097, 0.03134, 0.03152, 0.03181, 0.03230, 0.03270]

# Set up cash flow times and daycount fractions
float_leg_start_times = [np.arange(0.0, x, 0.25, dtype=dtype) for x in maturities]
float_leg_end_times = [np.arange(0.25, x + 0.1, 0.25, dtype=dtype) for x in maturities]
float_leg_daycount = [np.repeat(0.25, len(x)).astype(dtype) for x in float_leg_start_times]

fixed_leg_start_times = [np.arange(0.0, x, 0.5, dtype=dtype) for x in maturities]
fixed_leg_end_times = [np.arange(0.5, x + 0.1, 0.5, dtype=dtype) for x in maturities]
fixed_leg_daycount = [np.repeat(0.5, len(x)).astype(dtype) for x in fixed_leg_start_times]
fixed_leg_cashflows = [np.repeat(-r, len(s)).astype(dtype) 
                      for r, s in zip(par_swap_rates, fixed_leg_start_times)]

# Present values (all zeros for par swaps)
present_values = np.zeros(len(maturities), dtype=dtype)
initial_curve_rates = np.repeat(0.01, len(maturities), dtype=dtype)

# Construct the curve
result = tff.rates.swap_curve_fit(
    float_leg_start_times=float_leg_start_times,
    float_leg_end_times=float_leg_end_times,
    float_leg_daycount_fractions=float_leg_daycount,
    fixed_leg_start_times=fixed_leg_start_times,
    fixed_leg_end_times=fixed_leg_end_times,
    fixed_leg_daycount_fractions=fixed_leg_daycount,
    fixed_leg_cashflows=fixed_leg_cashflows,
    present_values=present_values,
    initial_curve_rates=initial_curve_rates,
    dtype=dtype)
```

Sources: [tf_quant_finance/rates/swap_curve_test.py:29-93](). [tf_quant_finance/rates/swap_curve_fit.py:89-171]().

## Integration with TF Quant Finance

Interest Rate Models integrate with other components of the TF Quant Finance library:

```mermaid
graph TD
    A["Interest Rate Models"] --> B["TF Math Module"]
    A --> C["TF Models Module"]
    A --> D["TF Black-Scholes"]
    
    B --> B1["Piecewise Functions"]
    B --> B2["Optimization"]
    B --> B3["Random Generation"]
    B --> B4["Root Finding"]
    
    C --> C1["GenericItoProcess"]
    C --> C2["Euler Sampling"]
    
    subgraph "Interest Rate Models Components"
        E["Hull-White Models"]
        F["HJM Models"]
        G["Rate Curves"]
    end
    
    subgraph "Applications"
        H["Swaption Pricing"]
        I["Cap/Floor Pricing"]
        J["Bond Option Pricing"]
        K["Model Calibration"]
    end
    
    A --> E
    A --> F
    A --> G
    
    E --> H
    E --> I
    E --> J
    E --> K
    F --> H
    G --> E
    G --> F
```

Sources: [tf_quant_finance/models/hull_white/__init__.py:14-40](). [tf_quant_finance/rates/__init__.py:14-41](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:16-29]().

### Key Integration Points

1. **Mathematical Utilities**:
   - `piecewise` for representing time-dependent parameters
   - `optimizer` for calibration and curve fitting
   - `random` for simulation methods
   - `interpolation` for rate curve interpolation

2. **Models Framework**:
   - Interest rate models inherit from `GenericItoProcess`
   - Share common simulation infrastructure with other stochastic processes

3. **Automatic Differentiation**:
   - Leverages TensorFlow's autodiff for sensitivity calculations
   - Enables efficient gradient-based optimization for calibration

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:17-29](). [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:17-26]().

## References

The implementation is based on standard industry references:

1. D. Brigo, F. Mercurio. Interest Rate Models - Theory and Practice. Second Edition. 2007.
2. Leif B. G. Andersen and Vladimir V. Piterbarg. Interest Rate Modeling. Volume II: Term Structure Models.
3. J. Hull, A. White. One factor interest rate models and the valuation of interest rate derivative securities. Journal of Financial and Quantitative Analysis. 1990.

---

# Page: Hull-White Model

# Hull-White Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/hjm/zero_coupon_bond_option_util.py](tf_quant_finance/models/hjm/zero_coupon_bond_option_util.py)
- [tf_quant_finance/models/hull_white/BUILD](tf_quant_finance/models/hull_white/BUILD)
- [tf_quant_finance/models/hull_white/__init__.py](tf_quant_finance/models/hull_white/__init__.py)
- [tf_quant_finance/models/hull_white/bermudan_swaption_test.py](tf_quant_finance/models/hull_white/bermudan_swaption_test.py)
- [tf_quant_finance/models/hull_white/calibration.py](tf_quant_finance/models/hull_white/calibration.py)
- [tf_quant_finance/models/hull_white/calibration_test.py](tf_quant_finance/models/hull_white/calibration_test.py)
- [tf_quant_finance/models/hull_white/cap_floor.py](tf_quant_finance/models/hull_white/cap_floor.py)
- [tf_quant_finance/models/hull_white/cap_floor_test.py](tf_quant_finance/models/hull_white/cap_floor_test.py)
- [tf_quant_finance/models/hull_white/hull_white_test.py](tf_quant_finance/models/hull_white/hull_white_test.py)
- [tf_quant_finance/models/hull_white/one_factor.py](tf_quant_finance/models/hull_white/one_factor.py)
- [tf_quant_finance/models/hull_white/swaption.py](tf_quant_finance/models/hull_white/swaption.py)
- [tf_quant_finance/models/hull_white/swaption_test.py](tf_quant_finance/models/hull_white/swaption_test.py)
- [tf_quant_finance/models/hull_white/vector_hull_white.py](tf_quant_finance/models/hull_white/vector_hull_white.py)
- [tf_quant_finance/models/hull_white/zero_coupon_bond_option.py](tf_quant_finance/models/hull_white/zero_coupon_bond_option.py)
- [tf_quant_finance/models/hull_white/zero_coupon_bond_option_test.py](tf_quant_finance/models/hull_white/zero_coupon_bond_option_test.py)

</details>



This page documents the Hull-White interest rate model implementation in TensorFlow Quantitative Finance (TF Quant Finance). The Hull-White model is a popular short rate model used for pricing interest rate derivatives such as swaptions, caps, floors, and bond options. This implementation supports both single-factor (1F) and multi-factor versions with time-dependent parameters.

For information about other interest rate models, see [Heath-Jarrow-Morton (HJM) Model](#3.2).

## Overview of the Hull-White Model

The Hull-White model is a stochastic interest rate model describing the evolution of short-term interest rates. In its one-factor form, the model represents the short rate process as:

```
dr(t) = (θ(t) - a(t) * r(t)) dt + σ(t) * dW(t)
```

where:
- `r(t)` is the short rate at time `t`
- `θ(t)` is a deterministic function that determines the long-run behavior
- `a(t)` is the mean-reversion rate (how quickly rates return to the long-term mean)
- `σ(t)` is the volatility of the process
- `dW(t)` is a standard Brownian motion increment

The function `θ(t)` is calibrated to match the initial yield curve:

```
θ(t) = df(t)/dt + a(t)*f(t) + 0.5*σ(t)²/a(t)*(1 - exp(-2*a(t)*t))
```

where `f(t)` is the instantaneous forward rate at time 0 for maturity `t`.

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:35-58]()

## Implementation Architecture

The TF Quant Finance Hull-White implementation follows a layered architecture, with base classes providing general functionality and specialized classes for specific use cases.

```mermaid
classDiagram
    direction TB
    class GenericItoProcess {
        +drift_fn
        +volatility_fn
        +sample_paths()
    }
    class VectorHullWhiteModel {
        +mean_reversion
        +volatility
        +corr_matrix
        +sample_paths()
        +sample_discount_curve_paths()
        +discount_bond_price()
        +instant_forward_rate()
    }
    class HullWhiteModel1F {
        +sample_paths()
        +sample_discount_curve_paths()
        +discount_bond_price()
    }

    GenericItoProcess <|-- VectorHullWhiteModel
    VectorHullWhiteModel <|-- HullWhiteModel1F
```

The model implementation is centered around three main classes:

1. **GenericItoProcess**: Base class for stochastic processes that follow Ito's lemma
2. **VectorHullWhiteModel**: Implements a multi-factor Hull-White model with correlation
3. **HullWhiteModel1F**: Specialization for the common one-factor Hull-White model

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:30-307](), [tf_quant_finance/models/hull_white/one_factor.py:29-137]()

## Key Model Components and Functions

The Hull-White module provides a comprehensive suite of model components and functions for interest rate modeling and derivative pricing.

```mermaid
flowchart TB
    subgraph "Core Models"
        VM["VectorHullWhiteModel"]
        HW1F["HullWhiteModel1F"]
    end

    subgraph "Pricing Functions"
        ZCB["bond_option_price()"]
        SW["swaption_price()"]
        BSW["bermudan_swaption_price()"]
        CF["cap_floor_price()"]
    end

    subgraph "Calibration Tools"
        CS["calibration_from_swaptions()"]
        CCF["calibration_from_cap_floors()"]
    end

    VM --> ZCB
    VM --> SW
    VM --> BSW
    VM --> CF
    HW1F --> ZCB
    HW1F --> SW
    HW1F --> BSW
    HW1F --> CF
    ZCB --> CS
    SW --> CS
    CF --> CCF
```

Sources: [tf_quant_finance/models/hull_white/__init__.py:28-38](), [tf_quant_finance/models/hull_white/BUILD:10-147]()

## Model Parameters and Configuration

The Hull-White model can be configured with different types of parameters:

1. **Constant Parameters**: Simple scalar values
2. **Piecewise Constant**: Values that change at specific points in time
3. **Generic Time-Dependent**: Arbitrary functions of time

These parameter types apply to both mean reversion and volatility components.

```mermaid
flowchart LR
    subgraph "Parameter Types"
        direction TB
        C["Constant\n(scalar)"]
        PC["Piecewise Constant\n(PiecewiseConstantFunc)"]
        G["Generic Function\n(callable)"]
    end

    subgraph "Model Parameters"
        direction TB
        MR["mean_reversion"]
        V["volatility"]
        CR["corr_matrix\n(optional)"]
    end

    C --> MR
    PC --> MR
    G --> MR
    C --> V
    PC --> V
    G --> V
    C --> CR
    PC --> CR
    G --> CR

    MR --> S["Sampling Method"]
    V --> S
    CR --> S

    S -- "Exact" --> ES["Exact Sampling\n(time-independent mean reversion,\npiecewise constant volatility)"]
    S -- "Generic" --> GS["Euler Sampling\n(generic parameters)"]
```

The choice of parameter type affects the sampling method. Exact sampling is used when the mean reversion is constant and volatility is piecewise constant. For more general parameter specifications, Euler sampling is employed.

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:138-269](), [tf_quant_finance/models/hull_white/hull_white_test.py:100-133]()

## Path Simulation

The Hull-White model provides functionality to simulate interest rate paths and discount curves, which are fundamental for pricing interest rate derivatives.

```mermaid
flowchart TB
    subgraph "Simulation Functions"
        SP["sample_paths()"]
        SDCP["sample_discount_curve_paths()"]
    end

    subgraph "Simulation Parameters"
        times["times: evaluation points"]
        num_samples["num_samples: path count"]
        random_type["random_type: sampling method"]
        seed["seed: for randomization"]
        time_step["time_step: for Euler"]
    end

    subgraph "Simulation Outputs"
        paths["Simulated rate paths\n[num_samples, num_times, dim]"]
        discount_curves["Discount curve simulations\n[num_samples, num_curve_times, num_times, dim]"]
    end

    times --> SP
    num_samples --> SP
    random_type --> SP
    seed --> SP
    time_step --> SP

    times --> SDCP
    curve_times["curve_times: maturities"] --> SDCP
    num_samples --> SDCP
    random_type --> SDCP
    seed --> SDCP
    time_step --> SDCP

    SP --> paths
    SDCP --> discount_curves
    SDCP --> SR["Short rate paths"]
```

The simulation methods support various random number generators, including pseudo-random, quasi-random (Sobol, Halton), and antithetic sampling for variance reduction.

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:319-452](), [tf_quant_finance/models/hull_white/vector_hull_white.py:452-592]()

## Zero-Coupon Bond Pricing

The Hull-White model implements methods for pricing zero-coupon bonds and bond options.

```mermaid
flowchart TB
    subgraph "Discount Bond Pricing"
        DBP["discount_bond_price()"]
        ZCBO["bond_option_price()"]
    end

    subgraph "Inputs"
        direction LR
        rt["short_rate: r(t)"]
        t["times: t"]
        T["maturities: T"]
        K["strikes: option strikes"]
        exp["expiries: option expiries"]
        call["is_call_options: call/put flag"]
    end

    subgraph "Methods"
        analytic["Analytic Formula"]
        mc["Monte Carlo Simulation"]
    end

    rt --> DBP
    t --> DBP
    T --> DBP
    DBP --> "P(t, T) | r(t)"

    K --> ZCBO
    exp --> ZCBO
    T --> ZCBO
    call --> ZCBO

    ZCBO --> analytic
    ZCBO --> mc
    
    analytic --> price["Option Prices"]
    mc --> price
```

The bond option pricing function supports both analytic pricing (when parameters permit) and Monte Carlo simulation for more general cases.

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:594-635](), [tf_quant_finance/models/hull_white/zero_coupon_bond_option.py:41-167]()

## Swaption Pricing

The library provides functions for pricing European and Bermudan swaptions using the Hull-White model.

```mermaid
flowchart TB
    subgraph "Swaption Pricing"
        ESP["swaption_price()\nEuropean Swaptions"]
        BSP["bermudan_swaption_price()\nBermudan Swaptions"]
    end

    subgraph "Common Inputs"
        expiries["expiries/exercise_times"]
        float_start["floating_leg_start_times"]
        float_end["floating_leg_end_times"]
        fixed_pay["fixed_leg_payment_times"]
        fixed_coupon["fixed_leg_coupon"]
        rate_fn["reference_rate_fn"]
        mr["mean_reversion"]
        vol["volatility"]
    end

    subgraph "Pricing Methods"
        jamshidian["Jamshidian Decomposition\n(Analytic, European only)"]
        monte_carlo["Monte Carlo\n(European & Bermudan)"]
        lsm["Least Squares MC\n(Bermudan)"]
        fd["Finite Difference PDE\n(Bermudan)"]
    end

    expiries --> ESP
    float_start --> ESP
    float_end --> ESP
    fixed_pay --> ESP
    fixed_coupon --> ESP
    rate_fn --> ESP
    mr --> ESP
    vol --> ESP

    expiries --> BSP
    float_start --> BSP
    float_end --> BSP
    fixed_pay --> BSP
    fixed_coupon --> BSP
    rate_fn --> BSP
    mr --> BSP
    vol --> BSP

    ESP --> jamshidian
    ESP --> monte_carlo
    BSP --> lsm
    BSP --> fd

    jamshidian --> swaption_prices["Swaption Prices"]
    monte_carlo --> swaption_prices
    lsm --> swaption_prices
    fd --> swaption_prices
```

European swaptions can be priced using either analytic methods (Jamshidian decomposition) or Monte Carlo simulation. Bermudan swaptions require numerical methods such as Least Squares Monte Carlo or finite difference PDE methods.

Sources: [tf_quant_finance/models/hull_white/swaption.py:41-313](), [tf_quant_finance/models/hull_white/swaption.py:314-2032]()

## Cap and Floor Pricing

Caps and floors can be priced using the Hull-White model by decomposing them into a portfolio of zero-coupon bond options.

```mermaid
flowchart TB
    subgraph "Cap/Floor Components"
        CF["cap_floor_price()"]
        ZCBO["bond_option_price()"]
    end

    subgraph "Inputs"
        strikes["strikes: caplet/floorlet strikes"]
        expiries["expiries: reset times"]
        maturities["maturities: payment times"]
        daycount["daycount_fractions"]
        notional["notional"]
        is_cap["is_cap: cap/floor flag"]
    end

    strikes --> CF
    expiries --> CF
    maturities --> CF
    daycount --> CF
    notional --> CF
    is_cap --> CF

    CF --> BOS["Transform to bond option strikes"]
    BOS --> ZCBO
    ZCBO --> caplet_prices["Caplet/Floorlet Prices"]
    caplet_prices --> sum["Sum to get cap/floor price"]
```

Cap and floor pricing is implemented by transforming each caplet/floorlet into a corresponding bond option and summing the individual prices.

Sources: [tf_quant_finance/models/hull_white/cap_floor.py:29-234]()

## Calibration

The Hull-White model includes methods for calibrating parameters to market prices of swaptions or caps/floors.

```mermaid
flowchart TB
    subgraph "Calibration Functions"
        CS["calibration_from_swaptions()"]
        CCF["calibration_from_cap_floors()"]
    end

    subgraph "Inputs"
        prices["market prices"]
        instruments["instrument specifications"]
        initial["initial parameter guesses"]
        bounds["parameter bounds"]
        optimizer["optimization algorithm"]
    end

    subgraph "Calibration Methods"
        price_based["Price-Based Calibration"]
        vol_based["Volatility-Based Calibration"]
    end

    prices --> CS
    instruments --> CS
    initial --> CS
    bounds --> CS
    optimizer --> CS

    prices --> CCF
    instruments --> CCF
    initial --> CCF
    bounds --> CCF
    optimizer --> CCF

    CS --> price_based
    CS --> vol_based
    CCF --> price_based
    CCF --> vol_based

    price_based --> CR["CalibrationResult"]
    vol_based --> CR

    CR --> mr["calibrated mean_reversion"]
    CR --> vol["calibrated volatility"]
```

Calibration can be performed using either price-based or volatility-based methods. The result includes calibrated mean reversion and volatility parameters.

Sources: [tf_quant_finance/models/hull_white/calibration.py:56-1332]()

## Example Usage

Here's a typical usage pattern for the Hull-White model:

### Model Instantiation and Path Simulation

```python
# Create a 1-factor Hull-White model with constant parameters
mean_reversion = 0.03
volatility = 0.01
def discount_rate_fn(t):
    return 0.01 * tf.ones_like(t)

hw_model = tff.models.hull_white.HullWhiteModel1F(
    mean_reversion=mean_reversion,
    volatility=volatility,
    initial_discount_rate_fn=discount_rate_fn,
    dtype=tf.float64)

# Sample paths
times = np.linspace(0.0, 10.0, 100)
num_samples = 1000
paths = hw_model.sample_paths(
    times,
    num_samples=num_samples,
    random_type=tff.math.random.RandomType.SOBOL)
```

### Pricing a European Swaption

```python
price = tff.models.hull_white.swaption_price(
    expiries=expiries,
    floating_leg_start_times=float_leg_start_times,
    floating_leg_end_times=float_leg_end_times,
    fixed_leg_payment_times=fixed_leg_payment_times,
    floating_leg_daycount_fractions=float_leg_daycount_fractions,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=discount_rate_fn,
    notional=100.0,
    mean_reversion=mean_reversion,
    volatility=volatility)
```

### Calibrating Model Parameters

```python
calibrated_result, _, _ = tff.models.hull_white.calibration_from_swaptions(
    prices=market_prices,
    expiries=expiries,
    floating_leg_start_times=float_leg_start_times,
    floating_leg_end_times=float_leg_end_times,
    fixed_leg_payment_times=fixed_leg_payment_times,
    floating_leg_daycount_fractions=float_leg_daycount_fractions,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=discount_rate_fn,
    notional=100.0,
    mean_reversion=[0.01],  # Initial guess
    volatility=[0.005])     # Initial guess
```

Sources: [tf_quant_finance/models/hull_white/hull_white_test.py:100-133](), [tf_quant_finance/models/hull_white/swaption_test.py:97-123](), [tf_quant_finance/models/hull_white/calibration_test.py:208-230]()

## Implementation Details

### Exact vs. Euler Sampling

The Hull-White implementation uses exact sampling when possible (constant mean reversion and piecewise constant volatility) and falls back to Euler sampling for more general parameter specifications.

For exact sampling, the path generation is based on the analytical transition density of the process. For Euler sampling, the stochastic differential equation is discretized and simulated step by step.

The model determines the appropriate sampling method automatically based on the parameter types:

```python
if self._is_piecewise_constant:
  self._exact_discretization_setup(dim)
```

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:271-273](), [tf_quant_finance/models/hull_white/vector_hull_white.py:445-449]()

### Jamshidian Decomposition for Swaption Pricing

For European swaption pricing, the implementation uses the Jamshidian decomposition which transforms a swaption into a portfolio of bond options:

```python
if use_analytic_pricing:
  return _analytic_valuation(expiries, float_leg_start_times,
                           float_leg_end_times, fixed_leg_payment_times,
                           fixed_leg_daycount_fractions,
                           fixed_leg_coupon, reference_rate_fn,
                           mean_reversion, volatility, notional,
                           is_payer_swaption, dtype,
                           name + '_analytic_valuation')
```

Sources: [tf_quant_finance/models/hull_white/swaption.py:250-257]()

### Bermudan Swaption Implementation

Bermudan swaptions are priced using either the Least Squares Monte Carlo method or a finite difference approach to the PDE:

```python
if use_finite_difference:
  return _fd_bermudan_swaption(...)
else:
  return _monte_carlo_bermudan_swaption(...)
```

The Least Squares Monte Carlo method simulates paths and uses regression to estimate continuation values at exercise dates.

Sources: [tf_quant_finance/models/hull_white/swaption.py:535-2032]()

## Performance Considerations

### Vectorization and Batch Processing

The implementation leverages TensorFlow's vectorization capabilities to efficiently process batches of options in parallel:

```python
# Shape after `gather_nd` would be (num_samples*num_strikes*dim,)
payoff_discount_factors_builder = tf.gather_nd(discount_factors_simulated,
                                             gather_index)
# Reshape to `[num_samples] + strikes.shape + [dim]`
payoff_discount_factors = tf.reshape(payoff_discount_factors_builder,
                                   [num_samples] + strikes.shape + [dim])
```

Sources: [tf_quant_finance/models/hjm/zero_coupon_bond_option_util.py:135-141]()

### Random Number Generation

The implementation supports various random number generation methods:

1. Pseudo-random numbers
2. Quasi-random (Sobol, Halton) sequences for faster convergence
3. Antithetic sampling for variance reduction

```python
if random_type in (random.RandomType.SOBOL,
                   random.RandomType.HALTON,
                   random.RandomType.HALTON_RANDOMIZED,
                   random.RandomType.STATELESS,
                   random.RandomType.STATELESS_ANTITHETIC):
  normal_draws = utils.generate_mc_normal_draws(...)
```

Sources: [tf_quant_finance/models/hull_white/vector_hull_white.py:674-683]()

## Testing and Validation

The Hull-White implementation includes extensive tests to validate both the model and the pricing functions. These tests compare numerical results against analytical solutions where available and check for consistency across different implementations.

```python
def test_correctness_1d(self, use_analytic_pricing, error_tol):
  """Tests model with constant parameters in 1 dimension."""
  # 1y x 1y swaption with quarterly payments.
  dtype = tf.float64
  price = tff.models.hull_white.swaption_price(...)
  self.assertEqual(price.dtype, dtype)
  self.assertAllEqual(price.shape, [])
  price = self.evaluate(price)
  self.assertAllClose(price, 0.71632434,
                      rtol=error_tol, atol=error_tol)
```

Sources: [tf_quant_finance/models/hull_white/swaption_test.py:97-123](), [tf_quant_finance/models/hull_white/hull_white_test.py:100-133]()

---

# Page: Heath-Jarrow-Morton (HJM) Model

# Heath-Jarrow-Morton (HJM) Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/hjm/BUILD](tf_quant_finance/models/hjm/BUILD)
- [tf_quant_finance/models/hjm/__init__.py](tf_quant_finance/models/hjm/__init__.py)
- [tf_quant_finance/models/hjm/calibration.py](tf_quant_finance/models/hjm/calibration.py)
- [tf_quant_finance/models/hjm/calibration_test.py](tf_quant_finance/models/hjm/calibration_test.py)
- [tf_quant_finance/models/hjm/calibration_xla_test.py](tf_quant_finance/models/hjm/calibration_xla_test.py)
- [tf_quant_finance/models/hjm/cap_floor.py](tf_quant_finance/models/hjm/cap_floor.py)
- [tf_quant_finance/models/hjm/cap_floor_test.py](tf_quant_finance/models/hjm/cap_floor_test.py)
- [tf_quant_finance/models/hjm/gaussian_hjm.py](tf_quant_finance/models/hjm/gaussian_hjm.py)
- [tf_quant_finance/models/hjm/gaussian_hjm_test.py](tf_quant_finance/models/hjm/gaussian_hjm_test.py)
- [tf_quant_finance/models/hjm/quasi_gaussian_hjm.py](tf_quant_finance/models/hjm/quasi_gaussian_hjm.py)
- [tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py](tf_quant_finance/models/hjm/quasi_gaussian_hjm_test.py)
- [tf_quant_finance/models/hjm/swaption_pricing.py](tf_quant_finance/models/hjm/swaption_pricing.py)
- [tf_quant_finance/models/hjm/swaption_pricing_test.py](tf_quant_finance/models/hjm/swaption_pricing_test.py)
- [tf_quant_finance/models/hjm/swaption_util.py](tf_quant_finance/models/hjm/swaption_util.py)
- [tf_quant_finance/models/hjm/zero_coupon_bond_option.py](tf_quant_finance/models/hjm/zero_coupon_bond_option.py)
- [tf_quant_finance/models/hjm/zero_coupon_bond_option_test.py](tf_quant_finance/models/hjm/zero_coupon_bond_option_test.py)

</details>



This document describes the Heath-Jarrow-Morton (HJM) model implementation in TensorFlow Quantitative Finance. The HJM framework provides a flexible approach to modeling interest rate term structures and is widely used for pricing interest rate derivatives. This implementation supports both Gaussian and Quasi-Gaussian variants of the HJM model, with capabilities for path simulation, yield curve construction, and pricing various interest rate derivatives.

## Model Overview

The Heath-Jarrow-Morton model describes the dynamics of instantaneous forward rates rather than modeling the short rate directly. This approach allows for greater flexibility in matching the initial yield curve and capturing the term structure's evolution.

### Mathematical Formulation

The HJM model specifies the dynamics of the instantaneous forward rate `f(t,T)` with maturity `T` at time `t` as follows:

```
df(t,T) = μ(t,T) dt + ∑ σᵢ(t,T) * dWᵢ(t),  1 ≤ i ≤ n
```

where:
- `μ(t,T)` is the drift term
- `σᵢ(t,T)` is the volatility function for the i-th factor
- `Wᵢ` are Brownian motions with instantaneous correlation matrix `ρ`
- `n` represents the number of factors in the model

Under the risk-neutral measure, the drift `μ(t,T)` is determined by the volatility functions:

```
μ(t,T) = ∑ σᵢ(t,T) ∫ᵗᵀ σᵢ(t,u) du
```

Using the separability condition `σ(t,T) = σ(t) * h(T)` (where a common choice for `h(t)` is `h(t) = exp(-kt)`), the HJM model can be formulated in a Markovian form:

```
dx_i(t) = (∑ y_ij(t) - k_i * x_i(t)) dt + σ_i(t) dW_i
dy_ij(t) = (ρ_ij * σ_i(t)*σ_j(t) - (k_i + k_j) * y_ij(t)) dt
r(t) = ∑ x_i(t) + f(0, t)
```

where `x` is an n-dimensional vector and `y` is an n×n dimensional matrix.

Sources:
[tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:34-65](). This section is based on the docstring explanation of the model.

### Model Variants

The library implements two main variants of the HJM model:

```mermaid
classDiagram
    class "GenericItoProcess" {
        +dim
        +drift_fn
        +volatility_fn
        +dtype
        +name
        +sample_paths()
        +fd_solver_backward()
    }
    
    class "QuasiGaussianHJM" {
        +dim
        +mean_reversion
        +volatility
        +initial_discount_rate_fn
        +corr_matrix
        +sample_paths()
        +sample_discount_curve_paths()
    }
    
    class "GaussianHJM" {
        +state_y()
        +discount_bond_price()
    }
    
    GenericItoProcess <|-- QuasiGaussianHJM
    QuasiGaussianHJM <|-- GaussianHJM
```

#### QuasiGaussianHJM

The base HJM implementation that supports state-dependent volatility. This allows for more flexible modeling of interest rate dynamics where volatility can depend on the level of rates.

#### GaussianHJM

A specialized version with deterministic volatility, making it a true Gaussian model. This variant offers more analytical tractability and computational efficiency.

Sources:
[tf_quant_finance/models/hjm/BUILD:24-63]()
[tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:33-286]()
[tf_quant_finance/models/hjm/gaussian_hjm.py:31-467]()

## Model Components and Architecture

The HJM implementation is structured around a core set of state variables and methods for simulating their evolution:

```mermaid
flowchart TD
    subgraph "HJM Models"
        QG["QuasiGaussianHJM"]
        G["GaussianHJM"]
        
        QG --> G
    end
    
    subgraph "State Variables"
        X["x(t): Factor states"]
        Y["y(t): Cross factor terms"]
        R["r(t): Short rate"]
        
        X --> R
        Y --> X
    end
    
    subgraph "Pricing Applications"
        BO["bond_option_price()"]
        SP["swaption_price()"]
        CF["cap_floor_price()"]
    end
    
    QG --> X
    QG --> Y
    G --> BO
    G --> SP
    G --> CF
    
    subgraph "Calibration"
        CAL["calibration_from_swaptions()"]
    end
    
    SP --> CAL
```

### Key Parameters

1. **Dimension (`dim`)**: Number of factors in the model
2. **Mean Reversion (`mean_reversion`)**: Rate at which factors revert to their mean
3. **Volatility (`volatility`)**: Can be specified as either constant parameters or as a function
4. **Correlation Matrix (`corr_matrix`)**: Defines correlation between factors

### State Variables

The model tracks two primary state variables:
- `x`: Represents the factor states (dimension `n`)
- `y`: Represents cross-factor terms (dimension `n × n`)

The short rate `r(t)` is derived from these state variables and the initial forward curve.

Sources:
[tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:116-286]()
[tf_quant_finance/models/hjm/gaussian_hjm.py:124-229]()

## Path Simulation

The model provides methods for simulating interest rate paths and discount curves:

### sample_paths

Simulates paths of short rates, discount factors, and state variables:

```python
paths, discount_paths, x_t, y_t = hjm_model.sample_paths(
    times,
    num_samples=100000,
    time_step=0.1,
    random_type=tff.math.random.RandomType.STATELESS_ANTITHETIC,
    seed=[1, 2])
```

### sample_discount_curve_paths

Simulates the evolution of the entire discount curve:

```python
p_t_tau, r_t, discount_factors = hjm_model.sample_discount_curve_paths(
    times,
    curve_times=curve_times,
    num_samples=num_samples,
    time_step=time_step)
```

Sources:
[tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:288-514]()
[tf_quant_finance/models/hjm/gaussian_hjm.py:229-458]()

## Pricing Methods

The HJM implementation provides several specialized pricing functions for interest rate derivatives:

```mermaid
flowchart LR
    subgraph "Input Parameters"
        P1["Expiries"]
        P2["Maturities/Payment Times"]
        P3["Strikes/Coupons"]
        P4["Model Parameters"]
    end
    
    subgraph "Pricing Functions"
        F1["bond_option_price()"]
        F2["swaption_price()"]
        F3["cap_floor_price()"]
    end
    
    subgraph "Valuation Methods"
        VM1["Monte Carlo"]
        VM2["Finite Difference"]
    end
    
    P1 --> F1
    P1 --> F2
    P1 --> F3
    P2 --> F1
    P2 --> F2
    P2 --> F3
    P3 --> F1
    P3 --> F2
    P3 --> F3
    P4 --> F1
    P4 --> F2
    P4 --> F3
    
    F2 --> VM1
    F2 --> VM2
```

### Zero-Coupon Bond Options

Prices call or put options on zero-coupon bonds using Monte Carlo simulation:

```python
price = tff.models.hjm.bond_option_price(
    strikes=strikes,
    expiries=expiries,
    maturities=maturities,
    dim=1,
    mean_reversion=[0.03],
    volatility=[0.02],
    discount_rate_fn=discount_rate_fn,
    num_samples=50000,
    time_step=0.1)
```

### Swaptions

Prices European swaptions using either Monte Carlo simulation or finite difference methods:

```python
price = tff.models.hjm.swaption_price(
    expiries=expiries,
    fixed_leg_payment_times=fixed_leg_payment_times,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=zero_rate_fn,
    num_hjm_factors=1,
    mean_reversion=mean_reversion,
    volatility=volatility,
    num_samples=50000,
    time_step=0.1)
```

### Caps and Floors

Prices interest rate caps and floors by decomposing them into a portfolio of options on zero-coupon bonds:

```python
price = tff.models.hjm.cap_floor_price(
    strikes=strikes,
    expiries=expiries,
    maturities=maturities,
    daycount_fractions=daycount_fractions,
    notional=1.0e6,
    dim=1,
    mean_reversion=[0.03],
    volatility=[0.02],
    reference_rate_fn=reference_rate_fn,
    num_samples=500000,
    time_step=0.025)
```

Sources:
[tf_quant_finance/models/hjm/zero_coupon_bond_option.py:30-195]()
[tf_quant_finance/models/hjm/swaption_pricing.py:37-589]()
[tf_quant_finance/models/hjm/cap_floor.py:27-283]()

## Model Calibration

The library provides a method for calibrating the HJM model to market swaption prices:

```python
(calibrated_mr, calibrated_vol, calibrated_corr), _, _ = tff.models.hjm.calibration_from_swaptions(
    prices=prices,
    expiries=expiries,
    floating_leg_start_times=float_leg_start_times,
    floating_leg_end_times=float_leg_end_times,
    fixed_leg_payment_times=fixed_leg_payment_times,
    floating_leg_daycount_fractions=float_leg_daycount_fractions,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=zero_rate_fn,
    num_hjm_factors=2,
    mean_reversion=[0.01, 0.01],  # Initial guess
    volatility=[0.005, 0.004],    # Initial guess
    volatility_based_calibration=True,
    calibrate_correlation=True)
```

The calibration process:

1. Takes market swaption prices as input
2. Starts with initial guesses for mean reversion, volatility, and correlation parameters
3. Uses optimization to minimize the difference between model prices and market prices
4. Can calibrate based on either prices or implied volatilities

### Calibration Options

- **Price vs. Volatility-Based**: Can minimize errors in either prices or implied volatilities
- **Correlation Calibration**: Can optionally calibrate the correlation matrix between factors
- **Optimization Method**: Supports different optimization algorithms through the `optimizer_fn` parameter

Sources:
[tf_quant_finance/models/hjm/calibration.py:103-640]()
[tf_quant_finance/models/hjm/calibration_test.py:71-207]()

## Implementation Details

### Numerical Methods

The HJM model implementation uses several numerical techniques:

1. **Euler Discretization**: Used for path simulation when a closed-form solution is not available
2. **Finite Difference Method**: Used for PDE-based pricing of swaptions
3. **Monte Carlo Simulation**: Used for pricing when analytical solutions are not available

### Performance Optimizations

1. **Vectorization**: Operations are vectorized for improved performance
2. **XLA Compilation**: Supports XLA compilation for further performance gains
3. **Quasi-Random Number Generation**: Supports Sobol, Halton, and other quasi-random sequences for variance reduction in Monte Carlo simulations

Sources:
[tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:459-514]()
[tf_quant_finance/models/hjm/swaption_pricing.py:399-541]()
[tf_quant_finance/models/hjm/calibration_xla_test.py:94-130]()

## Usage Examples

### Creating and Simulating a 1-Factor HJM Model

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64
def discount_fn(x):
  return 0.01 * tf.ones_like(x, dtype=dtype)

process = tff.models.hjm.QuasiGaussianHJM(
    dim=1,
    mean_reversion=[0.03],  # constant mean-reversion
    volatility=[0.01],      # constant volatility
    initial_discount_rate_fn=discount_fn,
    dtype=dtype)

times = np.array([0.1, 1.0, 2.0, 3.0])
short_rate_paths, discount_paths, _, _ = process.sample_paths(
    times,
    num_samples=100000,
    time_step=0.1,
    random_type=tff.math.random.RandomType.STATELESS_ANTITHETIC,
    seed=[1, 2])
```

### Pricing a European Swaption

```python
import numpy as np
import tensorflow.compat.v2 as tf
import tf_quant_finance as tff

dtype = tf.float64

# 1y x 1y swaption with quarterly payments.
expiries = np.array([1.0])
fixed_leg_payment_times = np.array([1.25, 1.5, 1.75, 2.0])
fixed_leg_daycount_fractions = 0.25 * np.ones_like(fixed_leg_payment_times)
fixed_leg_coupon = 0.011 * np.ones_like(fixed_leg_payment_times)
zero_rate_fn = lambda x: 0.01 * tf.ones_like(x, dtype=dtype)
mean_reversion = [0.03]
volatility = [0.02]

price = tff.models.hjm.swaption_price(
    expiries=expiries,
    fixed_leg_payment_times=fixed_leg_payment_times,
    fixed_leg_daycount_fractions=fixed_leg_daycount_fractions,
    fixed_leg_coupon=fixed_leg_coupon,
    reference_rate_fn=zero_rate_fn,
    notional=100.,
    num_hjm_factors=1,
    mean_reversion=mean_reversion,
    volatility=volatility,
    num_samples=50000,
    time_step=0.1)
```

Sources:
[tf_quant_finance/models/hjm/quasi_gaussian_hjm.py:84-109]()
[tf_quant_finance/models/hjm/swaption_pricing.py:79-114]()
[tf_quant_finance/models/hjm/calibration.py:157-235]()

## Relationship with Other Models

The HJM framework is a generalization of many short rate models. Under certain conditions, it can reproduce the behavior of other interest rate models:

1. **Hull-White Model**: A single-factor HJM model with constant mean reversion and volatility is equivalent to the Hull-White model
2. **Multi-factor Models**: The HJM framework naturally extends to multiple factors, allowing for more complex yield curve dynamics

For information about the Hull-White model implementation, see [Hull-White Model](#3.1).

Sources:
[tf_quant_finance/models/hjm/swaption_pricing_test.py:356-495]()
[tf_quant_finance/models/hjm/gaussian_hjm.py:42-123]()

## Performance Considerations

- **Number of Factors**: More factors provide greater modeling flexibility but increase computational cost
- **Simulation Steps**: More time steps increase accuracy but also increase computation time
- **Valuation Method**: Monte Carlo is more flexible but slower than finite difference methods where applicable
- **Random Number Generator**: Using quasi-random sequences (Sobol, Halton) with antithetic variates can improve convergence in Monte Carlo simulations

Sources:
[tf_quant_finance/models/hjm/swaption_pricing.py:42-243]()
[tf_quant_finance/models/hjm/swaption_pricing_test.py:42-218]()

---

# Page: Rate Curve Construction

# Rate Curve Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/longstaff_schwartz/BUILD](tf_quant_finance/models/longstaff_schwartz/BUILD)
- [tf_quant_finance/models/sabr/BUILD](tf_quant_finance/models/sabr/BUILD)
- [tf_quant_finance/models/sabr/approximations/BUILD](tf_quant_finance/models/sabr/approximations/BUILD)
- [tf_quant_finance/rates/BUILD](tf_quant_finance/rates/BUILD)
- [tf_quant_finance/rates/__init__.py](tf_quant_finance/rates/__init__.py)
- [tf_quant_finance/rates/analytics/BUILD](tf_quant_finance/rates/analytics/BUILD)
- [tf_quant_finance/rates/constant_fwd/BUILD](tf_quant_finance/rates/constant_fwd/BUILD)
- [tf_quant_finance/rates/forwards.py](tf_quant_finance/rates/forwards.py)
- [tf_quant_finance/rates/hagan_west/BUILD](tf_quant_finance/rates/hagan_west/BUILD)
- [tf_quant_finance/rates/nelson_seigel_svensson/BUILD](tf_quant_finance/rates/nelson_seigel_svensson/BUILD)
- [tf_quant_finance/rates/swap_curve_bootstrap.py](tf_quant_finance/rates/swap_curve_bootstrap.py)
- [tf_quant_finance/rates/swap_curve_common.py](tf_quant_finance/rates/swap_curve_common.py)
- [tf_quant_finance/rates/swap_curve_fit.py](tf_quant_finance/rates/swap_curve_fit.py)
- [tf_quant_finance/rates/swap_curve_test.py](tf_quant_finance/rates/swap_curve_test.py)
- [tf_quant_finance/types/BUILD](tf_quant_finance/types/BUILD)
- [tf_quant_finance/utils/BUILD](tf_quant_finance/utils/BUILD)

</details>



This document describes the methods and tools for constructing interest rate curves in TensorFlow Quantitative Finance. Rate curves are fundamental in quantitative finance, representing the relationship between interest rates and maturities. These curves are used for pricing derivatives, calculating present values of future cash flows, and serving as inputs to interest rate models.

For stochastic interest rate modeling, see [Interest Rate Models](#3) and its subpages on [Hull-White Model](#3.1) and [Heath-Jarrow-Morton (HJM) Model](#3.2).

## Overview of Rate Curve Construction

In TF Quant Finance, rate curve construction primarily focuses on building swap curves from market data. The library provides two main approaches:

1. **Optimization-based fitting**: Uses numerical optimization to find curve parameters that minimize the error between model prices and market prices
2. **Bootstrapping**: An iterative technique that sequentially solves for curve points based on market instruments

Additionally, the library supports multiple interpolation methods for constructing smooth curves between fitted points.

```mermaid
flowchart TD
    A["Market Data"]
    B["Rate Curve Construction"]
    C["Swap Curve Fit"]
    D["Swap Curve Bootstrap"]
    E["Interpolation Methods"]
    F["Constant Forward"]
    G["Nelson-Seigel-Svensson"]
    H["Hagan-West"]
    I["Calibrated Curve"]
    J["Applications (Pricing, Risk, etc.)"]

    A --> B
    B --> C
    B --> D
    B --> E
    E --> F
    E --> G
    E --> H
    C --> I
    D --> I
    F --> I
    G --> I
    H --> I
    I --> J
```

Sources:
- [tf_quant_finance/rates/BUILD:11-24]()
- [tf_quant_finance/rates/__init__.py:14-41]()

## Core Components and Architecture

The rate curve construction functionality in TF Quant Finance is organized into several modules, each providing specific capabilities for building and manipulating interest rate curves.

```mermaid
classDiagram
    class rates {
        swap_curve_fit()
        swap_curve_bootstrap()
    }
    
    class swap_curve_common {
        SwapCurveBuilderResult
    }
    
    class interpolation_methods {
        constant_fwd
        nelson_seigel_svensson
        hagan_west
    }
    
    class hagan_west {
        monotone_convex
        bond_curve
    }
    
    class analytics {
        forwards
        cashflows
        swap
    }
    
    rates -- swap_curve_common
    rates -- interpolation_methods
    rates -- analytics
    interpolation_methods -- hagan_west
```

Sources:
- [tf_quant_finance/rates/BUILD:11-24]()
- [tf_quant_finance/rates/hagan_west/BUILD:11-18]()
- [tf_quant_finance/rates/analytics/BUILD:11-19]()

## Swap Curve Fitting

The optimization-based approach fits a swap curve to market data by minimizing the weighted least squares error between market prices and model prices. This is implemented in `swap_curve_fit.py`.

### Key Function: `swap_curve_fit`

```mermaid
flowchart LR
    A["Market Data\n(Cashflows, PVs)"] --> B["swap_curve_fit()"]
    B --> C["Initial Curve Rates"]
    C --> D["Optimization"]
    D --> E["Interpolation"]
    D --> F["SwapCurveBuilderResult"]
    
    subgraph "Core Process"
        D
        E
    end
```

The function takes parameters representing the swap instruments (floating and fixed leg details), their present values, and configuration for the fitting process. It returns a `SwapCurveBuilderResult` containing the fitted curve rates, discount factors, and convergence information.

Key parameters include:
- Floating leg details (start times, end times, daycount fractions)
- Fixed leg details (start times, end times, cashflows, daycount fractions)
- Present values of instruments
- Initial curve rates (starting point for optimization)
- Optimizer function (defaults to conjugate gradient)
- Curve interpolator function

Sources:
- [tf_quant_finance/rates/swap_curve_fit.py:48-69]()
- [tf_quant_finance/rates/swap_curve_fit.py:70-318]()

### Optimization Process

The optimization process iteratively adjusts curve rates to minimize pricing errors:

1. Start with initial curve rates
2. Compute model prices of instruments using current rates
3. Calculate error between model and market prices
4. Update rates using gradient-based optimization
5. Repeat until convergence or maximum iterations reached

```mermaid
flowchart TD
    A["Initial Curve Rates"] --> B["Calculate Model Prices"]
    B --> C["Compute Error"]
    C --> D{"Converged?"}
    D -- "No" --> E["Update Rates"]
    E --> B
    D -- "Yes" --> F["Final Curve"]
```

Sources:
- [tf_quant_finance/rates/swap_curve_fit.py:433-553]()

## Swap Curve Bootstrap

The bootstrapping approach builds the curve iteratively, working from shorter to longer maturities. This is implemented in `swap_curve_bootstrap.py`.

### Key Function: `swap_curve_bootstrap`

Similar to `swap_curve_fit`, this function takes swap instrument details and returns a `SwapCurveBuilderResult`. The key difference is in the algorithm used to construct the curve.

```mermaid
flowchart TD
    A["Instrument 1"] --> B[("Bootstrap Node 1")]
    B --> C["Instrument 2"]
    C --> D[("Bootstrap Node 2")]
    D --> E["Instrument 3"]
    E --> F[("Bootstrap Node 3")]
    F --> G["..."]
    
    subgraph "Interpolation"
        H["Rates at intermediate points"]
    end
    
    B --> H
    D --> H
    F --> H
```

Sources:
- [tf_quant_finance/rates/swap_curve_bootstrap.py:50-69]()
- [tf_quant_finance/rates/swap_curve_bootstrap.py:70-297]()

### Bootstrap Algorithm

The bootstrap algorithm:

1. Starts with an initial estimate for the entire curve
2. For each instrument, solves for the discount factor at its maturity that makes its model price match its market price
3. Uses the previously determined discount factors and interpolation to compute intermediate points
4. Iterates until convergence

This approach decouples interpolation from bootstrapping, allowing for flexible choice of interpolation methods.

```mermaid
flowchart LR
    A["Initial Curve"] --> B["Update First Node"]
    B --> C["Update Second Node"]
    C --> D["Update Third Node"]
    D --> E["..."]
    
    F["Interpolation Method"] --> B
    F --> C
    F --> D
```

Sources:
- [tf_quant_finance/rates/swap_curve_bootstrap.py:405-567]()

## Interpolation Methods

TF Quant Finance provides several interpolation methods for constructing smooth curves between fitted points.

### Constant Forward Interpolation

Implemented in the `constant_fwd` module, this method assumes constant forward rates between curve nodes.

Sources:
- [tf_quant_finance/rates/constant_fwd/BUILD:11-18]()

### Nelson-Seigel-Svensson Interpolation

Implemented in the `nelson_seigel_svensson` module, this is a parametric approach to modeling the yield curve using a flexible functional form.

Sources:
- [tf_quant_finance/rates/nelson_seigel_svensson/BUILD:11-18]()

### Hagan-West Algorithm

Implemented in the `hagan_west` module, this includes:

- **Monotone Convex Interpolation**: Ensures the resulting curve is both monotonic and convex
- **Bond Curve Construction**: Specialized for constructing yield curves from bond data

```mermaid
flowchart TD
    A["hagan_west"] --> B["monotone_convex"]
    A --> C["bond_curve"]
    B --> D["Forward Rates"]
    C --> E["Bond Prices"]
    D --> F["Yield Curve"]
    E --> F
```

Sources:
- [tf_quant_finance/rates/hagan_west/BUILD:11-18]()
- [tf_quant_finance/rates/hagan_west/BUILD:20-31]()
- [tf_quant_finance/rates/hagan_west/BUILD:46-58]()

## Common Data Structures

The main data structure for curve construction results is `SwapCurveBuilderResult`, which includes:

| Field | Description |
|-------|-------------|
| `times` | Times for the computed rates |
| `rates` | The inferred zero rates |
| `discount_factors` | The inferred discount factors |
| `initial_rates` | The initial guess for the rates |
| `converged` | Whether the procedure converged |
| `failed` | Whether the procedure failed |
| `iterations` | Number of iterations performed |
| `objective_value` | The objective function value at the optimal solution |

Sources:
- [tf_quant_finance/rates/swap_curve_common.py:25-50]()

## Usage Example: Building a Swap Curve

The following is a conceptual example demonstrating the use of `swap_curve_fit` to construct a swap curve from market data:

1. Define the floating and fixed leg details for a set of swaps
2. Specify the present values for these instruments
3. Set up initial curve rates as a starting point
4. Call `swap_curve_fit` to find the curve that best matches the market data

```mermaid
flowchart TD
    A["Define Swap Details"] --> B["Set Up Initial Curve"]
    B --> C["Call swap_curve_fit"]
    C --> D["Analyze Results"]
    D --> E["Use Curve for Pricing"]
    
    subgraph "Swap Details"
        F["Floating Leg Times"]
        G["Fixed Leg Times"]
        H["Cashflows"]
        I["Market Values"]
    end
    
    F --> A
    G --> A
    H --> A
    I --> A
```

The example in the code shows how to use the library to build a curve from swaps with maturities ranging from 1Y to 4Y, with semi-annual fixed payments and floating LIBOR rates.

Sources:
- [tf_quant_finance/rates/swap_curve_fit.py:89-169]()
- [tf_quant_finance/rates/swap_curve_test.py:37-94]()

## Integration with Other Components

Rate curves constructed using these methods can be used for various purposes within the TF Quant Finance ecosystem:

```mermaid
flowchart LR
    A["Rate Curve Construction"] --> B["Interest Rate Models"]
    A --> C["Derivatives Pricing"]
    A --> D["Risk Calculations"]
    
    B --> B1["Hull-White"]
    B --> B2["Heath-Jarrow-Morton"]
    
    C --> C1["Swaps"]
    C --> C2["Options"]
    C --> C3["Bonds"]
    
    D --> D1["Sensitivities"]
    D --> D2["Value at Risk"]
```

The constructed curves serve as inputs to stochastic interest rate models, pricing engines for various derivatives, and risk management calculations.

Sources:
- [tf_quant_finance/rates/BUILD:14-23]()

## Performance Considerations

When using the rate curve construction functions, consider:

1. **Optimization vs. Bootstrap**: The optimization approach is more flexible but may be slower than bootstrapping for large numbers of instruments.
2. **Interpolation Choice**: Different interpolation methods have trade-offs between smoothness, accuracy, and computational cost.
3. **Initial Curve Rates**: Providing good initial values can significantly improve convergence speed.
4. **Batching**: The functions support batched operations for constructing multiple curves simultaneously.

Sources:
- [tf_quant_finance/rates/swap_curve_fit.py:433-553]()
- [tf_quant_finance/rates/swap_curve_test.py:169-242]()

## Summary

TF Quant Finance provides robust tools for constructing interest rate curves from market data. Key features include:

- Multiple construction methods (optimization-based fitting and bootstrapping)
- Various interpolation techniques (constant forward, Nelson-Seigel-Svensson, Hagan-West)
- Support for custom optimization and interpolation functions
- Ability to use separate discount curves (e.g., OIS discounting)
- Batched operations for constructing multiple curves simultaneously

These capabilities enable accurate modeling of interest rate term structures for pricing, risk management, and other financial applications.

---

# Page: Stochastic Processes

# Stochastic Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/BUILD](tf_quant_finance/models/BUILD)
- [tf_quant_finance/models/__init__.py](tf_quant_finance/models/__init__.py)
- [tf_quant_finance/models/euler_sampling.py](tf_quant_finance/models/euler_sampling.py)
- [tf_quant_finance/models/euler_sampling_test.py](tf_quant_finance/models/euler_sampling_test.py)
- [tf_quant_finance/models/generic_ito_process.py](tf_quant_finance/models/generic_ito_process.py)
- [tf_quant_finance/models/generic_ito_process_test.py](tf_quant_finance/models/generic_ito_process_test.py)
- [tf_quant_finance/models/joined_ito_process.py](tf_quant_finance/models/joined_ito_process.py)
- [tf_quant_finance/models/joined_ito_process_test.py](tf_quant_finance/models/joined_ito_process_test.py)
- [tf_quant_finance/models/milstein_sampling.py](tf_quant_finance/models/milstein_sampling.py)
- [tf_quant_finance/models/milstein_sampling_test.py](tf_quant_finance/models/milstein_sampling_test.py)
- [tf_quant_finance/models/realized_volatility.py](tf_quant_finance/models/realized_volatility.py)
- [tf_quant_finance/models/realized_volatility_test.py](tf_quant_finance/models/realized_volatility_test.py)
- [tf_quant_finance/models/utils.py](tf_quant_finance/models/utils.py)
- [tf_quant_finance/models/utils_test.py](tf_quant_finance/models/utils_test.py)

</details>



This document describes the stochastic processes module in TensorFlow Quantitative Finance, which provides tools for modeling, simulating, and analyzing stochastic processes. In quantitative finance, stochastic processes are mathematical models used to represent the random evolution of financial variables such as asset prices, interest rates, and volatility over time.

The module primarily focuses on Itô processes and provides:
- A framework for defining general and specific stochastic processes
- Numerical schemes for path simulation (Euler and Milstein methods)
- Tools for analyzing path properties (realized volatility)
- Mechanisms for combining multiple processes with correlation

For specific models built on this framework, see [Interest Rate Models](#3) and [Option Pricing](#2).

Sources: [tf_quant_finance/models/__init__.py:1-60]()

## Core Components and Architecture

The stochastic processes module is structured around a hierarchy of classes and sampling methods that work together to provide a comprehensive framework for simulation and analysis.

```mermaid
graph TD
    A["ItoProcess"] -->|"abstract base class"| B["GenericItoProcess"]
    A -->|"abstract base class"| C["JoinedItoProcess"]
    A -->|"abstract base class"| M["Specialized Models"]
    M --> D["GeometricBrownianMotion"]
    M --> E["HullWhiteModel"]
    M --> F["HestonModel"]
    
    G["Sampling Methods"] --> H["euler_sampling"]
    G --> I["milstein_sampling"]
    
    B --> J["sample_paths()"]
    C --> J
    D --> J
    E --> J
    F --> J
    
    H --> J
    I --> J
    
    J --> K["Path Analysis"]
    K --> L["realized_volatility()"]
```

Sources: [tf_quant_finance/models/__init__.py:14-57](), [tf_quant_finance/models/generic_ito_process.py:27-205]()

### ItoProcess and Derivatives

The core abstraction is the `ItoProcess` class, which defines the interface for all stochastic processes. The most important concrete implementation is `GenericItoProcess`, which represents a general Itô process defined by drift and volatility functions. The library also provides specialized models for common financial processes.

```mermaid
classDiagram
    class ItoProcess {
        <<abstract>>
        +drift_fn()
        +volatility_fn()
        +dim()
        +dtype()
        +sample_paths()
    }
    
    class GenericItoProcess {
        -_dim: int
        -_drift_fn: callable
        -_volatility_fn: callable
        -_dtype: tf.DType
        +sample_paths()
        +fd_solver_backward()
    }
    
    class JoinedItoProcess {
        -_processes: List[ItoProcess]
        -_corr_structure: List
        +sample_paths()
    }
    
    ItoProcess <|-- GenericItoProcess
    ItoProcess <|-- JoinedItoProcess
```

Key components:

1. **ItoProcess**: Abstract base class defining the interface for all stochastic processes
2. **GenericItoProcess**: Implementation of a generic Itô process defined by drift and volatility functions
3. **JoinedItoProcess**: A process that combines multiple Itô processes with a specified correlation structure

Sources: [tf_quant_finance/models/generic_ito_process.py:27-187](), [tf_quant_finance/models/joined_ito_process.py:24-205]()

## Stochastic Process Definition

### Mathematical Background

An Itô process is a stochastic process that satisfies the stochastic differential equation (SDE):

```
dX_i = a_i(t, X) dt + Sum(S_{ij}(t, X) dW_j for 1 <= j <= n), 1 <= i <= n
```

where:
- `X` is an n-dimensional process
- `a_i(t, X)` is the drift function
- `S_{ij}(t, X)` is the volatility function
- `dW_j` represents independent Brownian motion increments

In the library, this is implemented by defining:
1. A drift function that returns the coefficient `a_i(t, X)`
2. A volatility function that returns the coefficient matrix `S_{ij}(t, X)`

Sources: [tf_quant_finance/models/generic_ito_process.py:33-62]()

### Implementation

To define a process, you create drift and volatility functions, then initialize a `GenericItoProcess`:

```python
# Example: Geometric Brownian Motion
def drift_fn(t, x):
  return mu * x

def vol_fn(t, x):
  return sigma * tf.expand_dims(x, -1)

process = tff.models.GenericItoProcess(
    dim=1, 
    drift_fn=drift_fn, 
    volatility_fn=vol_fn,
    dtype=tf.float64)
```

Both functions must accept time `t` and process state `x`, and return tensors of appropriate shape.

Sources: [tf_quant_finance/models/generic_ito_process.py:87-118]()

## Path Sampling Methods

The library provides two main numerical schemes for sampling paths from stochastic processes:

### 1. Euler Sampling

The Euler method is a first-order numerical scheme for solving SDEs. For an Itô process:

```
dX = a(t, X_t) dt + b(t, X_t) dW_t
```

The Euler discretization is:

```
X_{n+1} = X_n + a(t_n, X_n) dt + b(t_n, X_n) (W_{n+1} - W_n)
```

This is implemented in the `euler_sampling.sample()` function, which takes:
- Process dimension
- Drift and volatility functions
- Time points to sample
- Number of sample paths
- Initial state
- Time step size or number of steps
- Random number generation parameters

```mermaid
flowchart TD
    A["euler_sampling.sample()"] --> B["Input Processing"]
    B --> C["Time Grid Generation"]
    C --> D{"Precompute Normal Draws?"}
    
    D -->|"Yes"| E["Generate Normal Draws"]
    D -->|"No"| F["Generate On-the-fly"]
    
    E --> G["Time Stepping Loop"]
    F --> G
    
    G --> H["Drift Calculation"]
    H --> I["Volatility Calculation"]
    I --> J["State Update"]
    J --> K{"More Steps?"}
    
    K -->|"Yes"| G
    K -->|"No"| L["Sample Paths"]
```

Sources: [tf_quant_finance/models/euler_sampling.py:27-233](), [tf_quant_finance/models/euler_sampling.py:405-537]()

### 2. Milstein Sampling

The Milstein method is a second-order numerical scheme, more accurate than Euler for nonlinear processes:

```
X_{n+1} = X_n + a(t_n, X_n) dt + b(t_n, X_n) dW_n + 0.5*b(t_n, X_n)*b'(t_n, X_n)*((dW_n)^2 - dt)
```

For multi-dimensional processes, additional terms involving cross-derivatives and multiple stochastic integrals are required.

The implementation is similar to Euler sampling but adds:
- Volatility derivative calculation
- Higher-order terms for accuracy
- Stratonovich integral approximation

Sources: [tf_quant_finance/models/milstein_sampling.py:35-183]()

### Path Generation Flow

Both methods follow a similar workflow:

1. Process inputs and create time grid
2. Generate random normal draws (for Brownian increments)
3. Iterate through time steps:
   - Compute drift term
   - Compute diffusion term (and higher-order terms for Milstein)
   - Update state
4. Return sampled paths

```mermaid
sequenceDiagram
    participant User
    participant GenericItoProcess
    participant SamplingMethod
    participant RandomGenerator
    
    User->>GenericItoProcess: sample_paths(times, num_samples)
    GenericItoProcess->>SamplingMethod: sample(drift_fn, volatility_fn, ...)
    SamplingMethod->>RandomGenerator: generate_normal_draws()
    RandomGenerator-->>SamplingMethod: normal_draws
    
    loop For each time step
        SamplingMethod->>SamplingMethod: drift = drift_fn(t, X)
        SamplingMethod->>SamplingMethod: vol = volatility_fn(t, X)
        SamplingMethod->>SamplingMethod: X = X + drift*dt + vol*dW
    end
    
    SamplingMethod-->>GenericItoProcess: paths
    GenericItoProcess-->>User: paths
```

Sources: [tf_quant_finance/models/generic_ito_process.py:187-317](), [tf_quant_finance/models/euler_sampling.py:334-403]()

## Combining Processes

The `JoinedItoProcess` class allows you to combine multiple processes with a specified correlation structure. This is useful for modeling assets or risk factors with correlated randomness.

### Process Correlation Structure

When joining processes with dimensions d₁, d₂, ..., dₙ, the correlation is specified as a block-diagonal structure of correlation matrices that define how the Brownian motions of the processes are correlated.

```mermaid
flowchart TD
    subgraph "Process 1 (Dim=2)"
        P1D1["Dimension 1"]
        P1D2["Dimension 2"]
    end
    
    subgraph "Process 2 (Dim=3)"
        P2D1["Dimension 1"]
        P2D2["Dimension 2"]
        P2D3["Dimension 3"]
    end
    
    subgraph "Correlation Structure"
        C1["Corr Matrix 1 (2x2)"]
        C2["Corr Matrix 2 (3x3)"]
    end
    
    P1D1 --- C1
    P1D2 --- C1
    P2D1 --- C2
    P2D2 --- C2
    P2D3 --- C2
    
    C1 -->|"Cholesky"| CM["Combined Process (Dim=5)"]
    C2 -->|"Cholesky"| CM
```

Sources: [tf_quant_finance/models/joined_ito_process.py:30-101]()

### Implementation Details

The joined process:
1. Takes a list of processes and a list of correlation matrices
2. Creates a drift function that concatenates the drifts of individual processes
3. Creates a volatility function that:
   - Builds a block-diagonal matrix from individual volatilities
   - Applies the Cholesky decomposition of the correlation structure
   - Returns the combined volatility

Example usage:

```python
# Create two processes
process1 = tff.models.GeometricBrownianMotion(mu=0.05, sigma=0.2)
process2 = tff.models.hull_white.HullWhiteModel(mean_reversion=0.03, volatility=0.01)

# Define correlation structure
corr_matrix = [[1.0, 0.5], [0.5, 1.0]]

# Create joined process
joined_process = tff.models.JoinedItoProcess(
    [process1, process2],
    [corr_matrix])
```

Sources: [tf_quant_finance/models/joined_ito_process.py:177-204]()

## Path Analysis

### Realized Volatility

The module provides functionality to calculate realized volatility from sampled paths:

```python
realized_vol = tff.models.realized_volatility(
    sample_paths,
    returns_type=tff.models.ReturnsType.LOG,
    path_scale=tff.models.PathScale.ORIGINAL)
```

Two types of returns can be calculated:
1. **Logarithmic returns** (default): `R_k = log(S_{t_k} / S_{t_{k-1}})^2`
2. **Absolute returns**: `R_k = |S_{t_k} - S_{t_{k-1}}| / |S_{t_{k-1}}|`

The function supports:
- Custom time grids
- Scaling factors (e.g., for annualization)
- Different path scales (original or log)

Sources: [tf_quant_finance/models/realized_volatility.py:45-198]()

## Integration with Other Components

The stochastic processes module provides essential building blocks for other parts of the TF Quant Finance library:

```mermaid
graph TD
    A["Stochastic Processes"] -->|"used by"| B["Option Pricing"]
    A -->|"used by"| C["Interest Rate Models"]
    A -->|"leverages"| D["Mathematics Module"]
    A -->|"enables"| E["Monte Carlo Simulation"]
    
    D -->|"provides"| D1["Random Number Generation"]
    D -->|"provides"| D2["PDE Solvers"]
    D -->|"provides"| D3["Gradient Calculation"]
    
    A -->|"contains"| F1["GenericItoProcess"]
    A -->|"contains"| F2["euler_sampling"]
    A -->|"contains"| F3["milstein_sampling"]
    A -->|"contains"| F4["JoinedItoProcess"]
    A -->|"contains"| F5["realized_volatility"]
```

1. **Option Pricing**: Uses processes like Geometric Brownian Motion for Monte Carlo pricing
2. **Interest Rate Models**: Builds specialized processes like Hull-White and Heath-Jarrow-Morton
3. **PDE Methods**: `GenericItoProcess` provides `fd_solver_backward()` for solving the Feynman-Kac PDE

Sources: [tf_quant_finance/models/__init__.py:14-57](), [tf_quant_finance/models/generic_ito_process.py:319-605]()

## Example Usage

### Basic Process Sampling

```python
import tensorflow as tf
import tf_quant_finance as tff

# Define drift and volatility functions for GBM
def drift_fn(t, x):
  return 0.05 * x

def vol_fn(t, x):
  return 0.2 * tf.expand_dims(x, -1)

# Create process
process = tff.models.GenericItoProcess(
    dim=1, 
    drift_fn=drift_fn, 
    volatility_fn=vol_fn,
    dtype=tf.float64)

# Sample paths
paths = process.sample_paths(
    times=[0.1, 0.2, 0.3],
    num_samples=1000,
    initial_state=[1.0],
    time_step=0.01,
    random_type=tff.math.random.RandomType.SOBOL)

# Calculate realized volatility
vol = tff.models.realized_volatility(
    paths,
    scaling_factors=tf.sqrt(252.0),  # Annualization 
    returns_type=tff.models.ReturnsType.LOG)
```

Sources: [tf_quant_finance/models/generic_ito_process.py:46-80](), [tf_quant_finance/models/euler_sampling.py:67-107]()

### Multi-dimensional Process with Correlation

```python
# Define a 2D process with correlation
def drift_fn(t, x):
  return tf.zeros_like(x)

def vol_fn(t, x):
  # Create a 2x2 volatility matrix with correlation
  vol_1 = 0.2 * x[..., 0:1]
  vol_2 = 0.3 * x[..., 1:2]
  rho = 0.5
  vol_matrix = tf.constant([
      [1.0, rho],
      [rho, 1.0]
  ], dtype=x.dtype)
  vol_vector = tf.concat([vol_1, vol_2], axis=-1)
  return tf.linalg.diag(vol_vector) @ vol_matrix

process = tff.models.GenericItoProcess(
    dim=2, 
    drift_fn=drift_fn, 
    volatility_fn=vol_fn)

paths = process.sample_paths(
    times=[0.1, 0.2, 0.3],
    num_samples=1000,
    initial_state=[100.0, 100.0],
    time_step=0.01)
```

Sources: [tf_quant_finance/models/generic_ito_process_test.py:91-146]()

## Performance Considerations

- **Sampling method**: Euler is faster but less accurate than Milstein for nonlinear processes
- **Random number generation**: Different methods affect accuracy and performance:
  - `PSEUDO`: Standard TensorFlow random numbers
  - `SOBOL`, `HALTON`: Quasi-random sequences for better convergence
  - `ANTITHETIC`: Variance reduction technique
- **Precomputing random draws**: Can improve performance at the cost of memory usage
- **Time steps**: Smaller steps increase accuracy but slow computation
- **XLA compilation**: Can significantly improve performance for large simulations

```python
# Use XLA compilation for performance
@tf.function(jit_compile=True)
def sample_paths_fn():
  return process.sample_paths(
      times=times,
      num_samples=10000,
      initial_state=initial_state,
      time_step=0.01)

paths = sample_paths_fn()
```

Sources: [tf_quant_finance/models/euler_sampling.py:156-179](), [tf_quant_finance/models/generic_ito_process_test.py:30-68]()

---

# Page: Generic Ito Processes

# Generic Ito Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/euler_sampling.py](tf_quant_finance/models/euler_sampling.py)
- [tf_quant_finance/models/euler_sampling_test.py](tf_quant_finance/models/euler_sampling_test.py)
- [tf_quant_finance/models/generic_ito_process.py](tf_quant_finance/models/generic_ito_process.py)
- [tf_quant_finance/models/generic_ito_process_test.py](tf_quant_finance/models/generic_ito_process_test.py)
- [tf_quant_finance/models/joined_ito_process.py](tf_quant_finance/models/joined_ito_process.py)
- [tf_quant_finance/models/joined_ito_process_test.py](tf_quant_finance/models/joined_ito_process_test.py)
- [tf_quant_finance/models/milstein_sampling.py](tf_quant_finance/models/milstein_sampling.py)
- [tf_quant_finance/models/milstein_sampling_test.py](tf_quant_finance/models/milstein_sampling_test.py)
- [tf_quant_finance/models/utils.py](tf_quant_finance/models/utils.py)
- [tf_quant_finance/models/utils_test.py](tf_quant_finance/models/utils_test.py)

</details>



This page documents the Generic Ito Process framework in TensorFlow Quantitative Finance (TF Quant Finance), which provides tools for modeling and simulating general stochastic processes. This documentation covers the `GenericItoProcess` class, which serves as the foundation for defining, simulating, and solving PDEs associated with Ito processes. For information about specific sampling methods, see [Path Sampling Methods](#4.2).

## Introduction to Generic Ito Processes

Ito processes are a class of stochastic processes that can be described by stochastic differential equations (SDEs) of the form:

```
dX_i = a_i(t, X) dt + ∑ₖ(S_{ik}(t, X) dW_k)
```

where:
- `X_i` is the i-th component of the state vector
- `a_i(t, X)` is the drift function
- `S_{ik}(t, X)` is the volatility function
- `dW_k` represents independent Brownian motion increments

In TF Quant Finance, the `GenericItoProcess` class provides a generic implementation of Ito processes that enables users to define custom drift and volatility functions and simulate paths using various numerical methods.

Sources: [tf_quant_finance/models/generic_ito_process.py:27-145]()</br>

## Class Architecture

```mermaid
classDiagram
    class "ItoProcess" {
        <<Abstract>>
        +dim()
        +dtype()
        +name()
        +drift_fn()
        +volatility_fn()
        +sample_paths()
        +fd_solver_backward()
        +fd_solver_forward()
    }
    
    class "GenericItoProcess" {
        -_dim: int
        -_drift_fn: callable
        -_volatility_fn: callable
        -_dtype: tf.Dtype
        -_name: string
        +__init__(dim, drift_fn, volatility_fn, dtype, name)
        +dim()
        +dtype()
        +name()
        +drift_fn()
        +volatility_fn()
        +sample_paths()
        +fd_solver_backward()
        +fd_solver_forward()
    }
    
    class "JoinedItoProcess" {
        -_processes: List[ItoProcess]
        -_corr_structure: List
        -_dim: int
        +__init__(processes, corr_structure, dtype, name)
        +sample_paths()
    }
    
    ItoProcess <|-- GenericItoProcess
    GenericItoProcess <|-- JoinedItoProcess
```

The `GenericItoProcess` class implements the `ItoProcess` abstract interface and serves as the base class for specialized Ito processes like `JoinedItoProcess`.

Sources: [tf_quant_finance/models/generic_ito_process.py:27-145]() [tf_quant_finance/models/joined_ito_process.py:24-206]()</br>

## Key Components

### Initialization

The `GenericItoProcess` class is initialized with:

- `dim`: The dimension of the process
- `drift_fn`: A callable that computes the drift component
- `volatility_fn`: A callable that computes the volatility component
- `dtype`: Optional data type for the process (default: inferred from inputs)
- `name`: Optional name for the process (default: "generic_ito_process")

```python
def __init__(self, dim, drift_fn, volatility_fn, dtype=None, name=None):
    # Initialization logic...
```

Sources: [tf_quant_finance/models/generic_ito_process.py:30-134]()</br>

### Drift and Volatility Functions

The drift and volatility functions define the behavior of the Ito process:

- `drift_fn(t, x)`: A callable that takes the current time `t` and state `x` and returns the drift component of shape `batch_shape + sample_shape + [dim]`
- `volatility_fn(t, x)`: A callable that takes the current time `t` and state `x` and returns the volatility component of shape `batch_shape + sample_shape + [dim, dim]`

```mermaid
flowchart LR
    A["Initial State\nx0"] --> B["Stochastic Process\nDefinition"]
    B --> C{"Process Type"}
    C --> |GenericItoProcess| D["drift_fn(t, x)\nvolatility_fn(t, x)"]
    D --> E["Sampling Method"]
    E --> |Euler| F["euler_sampling.sample()"]
    E --> |Milstein| G["milstein_sampling.sample()"]
    F --> H["Sample Paths"]
    G --> H
    
    subgraph "Process Parameters"
        I["dim: Process dimension"]
        J["dtype: Data type"]
        K["name: Process name"]
        
        I -.-> B
        J -.-> B
        K -.-> B
    end
```

Sources: [tf_quant_finance/models/generic_ito_process.py:147-185]()</br>

## Path Sampling

The `sample_paths` method generates sample paths from the process using Euler sampling:

```python
def sample_paths(self, times, num_samples=1, initial_state=None, random_type=None,
                 seed=None, swap_memory=True, name=None, time_step=None,
                 num_time_steps=None, skip=0, precompute_normal_draws=True,
                 times_grid=None, normal_draws=None, watch_params=None,
                 validate_args=False):
    # Implementation delegated to euler_sampling.sample
```

This method generates sample paths by calling the `euler_sampling.sample` function with the specified parameters.

```mermaid
flowchart TD
    A["GenericItoProcess.sample_paths()"] --> B["euler_sampling.sample()"]
    B --> C["_sample()"]
    C --> D{"watch_params\nprovided?"}
    D -->|Yes| E["_for_loop()"]
    D -->|No| F["_while_loop()"]
    E --> G["Sample Paths"]
    F --> G
    
    subgraph "Input Parameters"
        H["times: Time points"]
        I["num_samples: Number of paths"]
        J["initial_state: Starting point"]
        K["random_type: Random number type"]
        L["time_step: Time discretization"]
        
        H -.-> A
        I -.-> A
        J -.-> A
        K -.-> A
        L -.-> A
    end
```

Sources: [tf_quant_finance/models/generic_ito_process.py:187-317]() [tf_quant_finance/models/euler_sampling.py:27-257]()</br>

### Sampling Process Flow

The sampling process follows these steps:

1. Process input parameters and prepare the time grid
2. Generate random normal draws if needed
3. Iterate through time steps:
   - Compute the drift term
   - Compute the volatility term
   - Update the state using the Euler scheme
4. Return the sampled paths

```python
# The Euler update equation:
# next_state = current_state + drift_fn(t, current_state) * dt + 
#              volatility_fn(t, current_state) * sqrt(dt) * dW
```

Sources: [tf_quant_finance/models/euler_sampling.py:334-537]()</br>

## PDE Solvers

The `GenericItoProcess` class provides methods for solving partial differential equations (PDEs) associated with the process:

### Backward PDE Solver

```python
def fd_solver_backward(self, start_time, end_time, coord_grid, values_grid,
                       discounting=None, one_step_fn=None, boundary_conditions=None,
                       start_step_count=0, num_steps=None, time_step=None,
                       values_transform_fn=None, dtype=None, name=None, **kwargs):
    # Implementation calling fd_solvers.solve_backward
```

The backward PDE solver solves the Feynman-Kac PDE associated with the Ito process, which is related to the backward Kolmogorov equation.

Sources: [tf_quant_finance/models/generic_ito_process.py:319-632]()</br>

### Forward PDE Solver

```python
def fd_solver_forward(self, start_time, end_time, coord_grid, values_grid,
                      one_step_fn=None, boundary_conditions=None,
                      start_step_count=0, num_steps=None, time_step=None,
                      values_transform_fn=None, dtype=None, name=None, **kwargs):
    # Implementation calling fd_solvers.solve_forward
```

The forward PDE solver solves the Fokker-Planck equation associated with the process, which describes the evolution of the probability density function.

Sources: [tf_quant_finance/models/generic_ito_process.py:634-933]()</br>

## JoinedItoProcess for Combining Processes

The `JoinedItoProcess` class allows combining multiple Ito processes with specified correlation structures:

```python
class JoinedItoProcess(generic_ito_process.GenericItoProcess):
    def __init__(self, processes, corr_structure, dtype=None, name=None):
        # Implementation details
```

This class creates a new Ito process that joins multiple processes with a specified correlation structure between their Brownian motions.

```mermaid
flowchart TD
    A["JoinedItoProcess"] --> B["Process 1\nGenericItoProcess"]
    A --> C["Process 2\nGenericItoProcess"]
    A --> D["Process 3\nGenericItoProcess"]
    
    E["Correlation Structure"] --> A
    
    B --> F["Combined Drift Function"]
    C --> F
    D --> F
    
    B --> G["Combined Volatility Function"]
    C --> G
    D --> G
    E --> G
    
    F --> H["Joint Process Simulation"]
    G --> H
    
    subgraph "Joined Process Parameters"
        I["Processes List"]
        J["Correlation Structure"]
        I -.-> A
        J -.-> A
    end
```

The `JoinedItoProcess` combines the drift and volatility functions of the individual processes and applies the specified correlation structure to the Brownian motion components.

Sources: [tf_quant_finance/models/joined_ito_process.py:24-206]()</br>

## Usage Examples

### Basic Ito Process Definition

```python
# Define a 1D Ito process with constant drift and volatility
def drift_fn(t, x):
    return tf.ones_like(x) * 0.1  # Constant drift of 0.1

def volatility_fn(t, x):
    return tf.ones_like(x)[:, :, tf.newaxis] * 0.2  # Constant volatility of 0.2

process = tff.models.GenericItoProcess(
    dim=1,
    drift_fn=drift_fn,
    volatility_fn=volatility_fn,
    dtype=tf.float64
)

# Sample paths
times = [0.1, 0.2, 0.3, 0.4, 0.5]
samples = process.sample_paths(
    times=times,
    num_samples=1000,
    initial_state=[0.0],
    time_step=0.01
)
```

### Multidimensional Process with State-Dependent Coefficients

```python
# Define a 2D Ito process with state-dependent drift and volatility
def drift_fn(t, x):
    # x has shape [batch_shape, num_samples, 2]
    return tf.stack([
        0.1 * x[..., 0],  # Linear drift for first component
        0.2 * tf.sqrt(t) * x[..., 1]  # Time-dependent drift for second component
    ], axis=-1)

def volatility_fn(t, x):
    # Returns a tensor of shape [batch_shape, num_samples, 2, 2]
    vol1 = 0.3 * tf.ones_like(x[..., 0])
    vol2 = 0.4 * tf.sqrt(t) * tf.ones_like(x[..., 1])
    vol_matrix = tf.stack([
        tf.stack([vol1, tf.zeros_like(vol1)], axis=-1),
        tf.stack([0.1 * vol1, vol2], axis=-1)
    ], axis=-2)
    return vol_matrix

process = tff.models.GenericItoProcess(
    dim=2,
    drift_fn=drift_fn,
    volatility_fn=volatility_fn
)
```

### Joining Multiple Processes

```python
# First define two separate processes
def drift_fn1(t, x):
    return -0.5 * tf.ones_like(x)

def vol_fn1(t, x):
    return 0.1 * tf.ones_like(x)[..., tf.newaxis]

process1 = tff.models.GenericItoProcess(dim=1, drift_fn=drift_fn1, volatility_fn=vol_fn1)

def drift_fn2(t, x):
    return 0.1 * x

def vol_fn2(t, x):
    return 0.2 * tf.expand_dims(x, -1)

process2 = tff.models.GenericItoProcess(dim=1, drift_fn=drift_fn2, volatility_fn=vol_fn2)

# Define correlation structure and join the processes
corr_structure = [[[1.0, 0.5], [0.5, 1.0]]]  # 0.5 correlation between processes
joined_process = tff.models.JoinedItoProcess(
    processes=[process1, process2],
    corr_structure=corr_structure
)
```

Sources: [tf_quant_finance/models/generic_ito_process.py:45-80]() [tf_quant_finance/models/joined_ito_process.py:55-95]()</br>

## Performance Considerations

When working with Generic Ito Processes, consider the following performance optimization techniques:

1. **Use XLA Compilation**: Applying `tf.function` and XLA compilation to the sampling functions can significantly improve performance.

2. **Precomputed Random Draws**: Setting `precompute_normal_draws=True` for sampling can improve performance by generating all random draws upfront.

3. **Quasi-Random Number Generation**: Using quasi-random sequences (`RandomType.SOBOL` or `RandomType.HALTON`) can improve the convergence rate for Monte Carlo simulations.

4. **Batch Processing**: The framework supports batch processing of multiple independent processes simultaneously, which can be more efficient than sequential processing.

Sources: [tf_quant_finance/models/euler_sampling.py:156-179]() [tf_quant_finance/models/utils.py:20-128]()</br>

## Customization and Extension

The `GenericItoProcess` class is designed to be extended for specialized stochastic processes. Key extension points include:

1. **Custom Drift and Volatility Functions**: Define specialized drift and volatility functions for specific models.

2. **Alternative Sampling Methods**: Implement custom sampling methods beyond Euler and Milstein schemes.

3. **Custom PDE Solvers**: Provide custom one-step functions for PDE solving.

4. **Process Combination**: Use `JoinedItoProcess` to create complex multi-factor models with specified correlation structures.

Sources: [tf_quant_finance/models/generic_ito_process.py:27-145]() [tf_quant_finance/models/joined_ito_process.py:24-206]()</br>

---

# Page: Path Sampling Methods

# Path Sampling Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/models/euler_sampling.py](tf_quant_finance/models/euler_sampling.py)
- [tf_quant_finance/models/euler_sampling_test.py](tf_quant_finance/models/euler_sampling_test.py)
- [tf_quant_finance/models/generic_ito_process.py](tf_quant_finance/models/generic_ito_process.py)
- [tf_quant_finance/models/generic_ito_process_test.py](tf_quant_finance/models/generic_ito_process_test.py)
- [tf_quant_finance/models/joined_ito_process.py](tf_quant_finance/models/joined_ito_process.py)
- [tf_quant_finance/models/joined_ito_process_test.py](tf_quant_finance/models/joined_ito_process_test.py)
- [tf_quant_finance/models/milstein_sampling.py](tf_quant_finance/models/milstein_sampling.py)
- [tf_quant_finance/models/milstein_sampling_test.py](tf_quant_finance/models/milstein_sampling_test.py)
- [tf_quant_finance/models/utils.py](tf_quant_finance/models/utils.py)
- [tf_quant_finance/models/utils_test.py](tf_quant_finance/models/utils_test.py)

</details>



This page documents the path sampling methods available in TF Quant Finance for simulating trajectories of stochastic processes. These methods are essential for Monte Carlo simulations in option pricing, risk management, and other quantitative finance applications. This document focuses on the numerical schemes used to discretize and simulate Ito processes, specifically the Euler-Maruyama and Milstein schemes.

For information about the stochastic processes themselves, see [Generic Ito Processes](#4.1).

## Introduction to Path Sampling

Path sampling refers to the generation of sample trajectories from stochastic processes. In TF Quant Finance, path sampling methods are implemented to work with Ito processes, which are stochastic processes that satisfy stochastic differential equations (SDEs) of the form:

```
dX_t = a(t, X_t) dt + b(t, X_t) dW_t
```

where:
- `a(t, X_t)` is the drift function
- `b(t, X_t)` is the volatility function
- `W_t` is a Brownian motion

The library provides two main discretization schemes:

```mermaid
flowchart TB
    A["Path Sampling Methods"] --> B["Euler-Maruyama Scheme"]
    A --> C["Milstein Scheme"]
    
    B --> D["euler_sampling.sample()"]
    C --> E["milstein_sampling.sample()"]
    
    D --> F["Stochastic Process Models"]
    E --> F
    
    F --> G["GenericItoProcess"]
    F --> H["HullWhiteModel"]
    F --> I["QuasiGaussianHJM"]
    F --> J["JoinedItoProcess"]
```

Sources:
- [tf_quant_finance/models/euler_sampling.py:27-266]()
- [tf_quant_finance/models/milstein_sampling.py:35-255]()
- [tf_quant_finance/models/generic_ito_process.py:27-205]()

## Euler-Maruyama Scheme

The Euler-Maruyama scheme is a simple first-order numerical method for approximating solutions to SDEs. For an Ito process, the Euler method generates a sequence {X_n} as follows:

```
X_{n+1} = X_n + a(t_n, X_n) dt + b(t_n, X_n) (W_{t_{n+1}} - W_{t_n})
```

Where:
- `dt = t_{n+1} - t_n` is the time step
- `W_{t_{n+1}} - W_{t_n}` is sampled from a normal distribution with mean 0 and variance `dt`

The Euler sampling implementation in TF Quant Finance follows this algorithm:

```mermaid
flowchart TD
    A["Initialize X_0 = initial_state"] --> B["For each time step n"]
    B --> C["Sample dW = Normal(0, sqrt(dt))"]
    C --> D["Compute drift: dt_inc = dt * drift_fn(t_n, X_n)"]
    D --> E["Compute volatility: dw_inc = volatility_fn(t_n, X_n) * dW"]
    E --> F["Update state: X_{n+1} = X_n + dt_inc + dw_inc"]
    F --> G{"n < steps_num?"}
    G -->|"Yes"| B
    G -->|"No"| H["Return sampled paths"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources:
- [tf_quant_finance/models/euler_sampling.py:513-537]()
- [tf_quant_finance/models/euler_sampling.py:48-108]()

### Implementation Details

The `euler_sampling.sample` function is the core implementation of the Euler-Maruyama scheme in TF Quant Finance. It accepts the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `dim` | Dimension of the Ito process |
| `drift_fn` | Callable that computes the drift of the process |
| `volatility_fn` | Callable that computes the volatility of the process |
| `times` | Times at which to evaluate the paths |
| `num_samples` | Number of sample paths to generate |
| `initial_state` | Initial state of the process |
| `time_step` | Maximum distance between points in the time grid |
| `num_time_steps` | Total number of time steps |
| `random_type` | Type of random number generator to use |

Sources:
- [tf_quant_finance/models/euler_sampling.py:27-219]()

### Internal Workflow

The Euler sampling implementation follows a detailed workflow:

1. Convert input parameters to tensors and validate them
2. Prepare a time grid based on the specified `time_step` or `num_time_steps`
3. Generate normal random draws (either precomputed or on-the-fly)
4. Perform the Euler stepping algorithm, updating the state at each time step
5. Record the state at requested time points
6. Return the sampled paths

The implementation supports both a TensorFlow while loop and a custom for loop for gradient computation:

```mermaid
flowchart TB
    subgraph "Sample Paths Entry Point"
        A["euler_sampling.sample()"] --> B["_sample()"]
    end
    
    subgraph "Path Generation"
        B --> C{"watch_params is None?"}
        C -->|"Yes"| D["_while_loop()"]
        C -->|"No"| E["_for_loop()"]
        
        D --> F["Euler step for each time step"]
        E --> F
    end
    
    subgraph "Step Function"
        F --> G["_euler_step()"]
        G --> H["Compute drift increment"]
        H --> I["Compute volatility increment"]
        I --> J["Update state"]
    end
```

Sources:
- [tf_quant_finance/models/euler_sampling.py:334-402]()
- [tf_quant_finance/models/euler_sampling.py:405-464]()
- [tf_quant_finance/models/euler_sampling.py:467-510]()

### Time Grid Generation

The Euler method requires a time discretization grid. The `prepare_grid` function in the `utils` module helps create this grid:

```mermaid
flowchart LR
    A["prepare_grid()"] --> B{"times_grid\nsupplied?"}
    B -->|"Yes"| C["Use provided grid"]
    B -->|"No"| D{"num_time_steps\nsupplied?"}
    
    D -->|"Yes"| E["Create uniform grid with\nnum_time_steps points"]
    D -->|"No"| F["Create grid using time_step"]
    
    C --> G["Return all_times, mask, time_indices"]
    E --> G
    F --> G
```

Sources:
- [tf_quant_finance/models/utils.py:209-320]()

## Milstein Scheme

The Milstein scheme is a higher-order numerical method for approximating solutions to SDEs, providing better convergence properties than the Euler-Maruyama scheme for certain problems. For a one-dimensional Ito process, the Milstein update formula is:

```
X_{n+1} = X_n + a(t_n, X_n) dt + b(t_n, X_n) dW_n + (1/2) b(t_n, X_n) b'(t_n, X_n) ((dW_n)^2 - dt)
```

Where:
- `b'(t_n, X_n)` is the derivative of the volatility function with respect to the state
- `dW_n = W_{t_{n+1}} - W_{t_n}`

For multi-dimensional processes, the Milstein scheme becomes more complex, requiring calculation of multiple stochastic integrals.

Sources:
- [tf_quant_finance/models/milstein_sampling.py:50-65]()

### Implementation Details

The `milstein_sampling.sample` function implements the Milstein scheme with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `dim` | Dimension of the Ito process |
| `drift_fn` | Callable that computes the drift of the process |
| `volatility_fn` | Callable that computes the volatility of the process |
| `grad_volatility_fn` | Optional callable to compute the gradient of volatility |
| `times` | Times at which to evaluate the paths |
| `num_samples` | Number of sample paths to generate |
| `stratonovich_order` | Order for approximating Stratonovich integrals |

Sources:
- [tf_quant_finance/models/milstein_sampling.py:35-182]()

### Stratonovich Integrals

The Milstein scheme for multi-dimensional processes requires computation of Stratonovich integrals, which are approximated in the implementation:

```mermaid
flowchart TD
    A["milstein_step()"] --> B["Calculate Euler terms"]
    B --> C["Calculate volatility gradient"]
    C --> D{"dim > 1?"}
    D -->|"Yes"| E["Approximate Stratonovich integrals"]
    D -->|"No"| F["Compute simple Milstein correction"]
    E --> G["Calculate Milstein correction terms"]
    F --> G
    G --> H["Update state with all terms"]
```

Sources:
- [tf_quant_finance/models/milstein_sampling.py:371-439]()

## Integration with Stochastic Process Models

Path sampling methods are integrated with stochastic process models in TF Quant Finance through the `ItoProcess` interface. The `GenericItoProcess` class, which implements this interface, uses `euler_sampling.sample` as its default sampling method:

```mermaid
flowchart TB
    A["ItoProcess Interface"] --> B["GenericItoProcess"]
    A --> C["Other Process Implementations"]
    
    B --> D["sample_paths()"]
    D --> E["euler_sampling.sample()"]
    
    C --> F["HullWhiteModel"]
    C --> G["QuasiGaussianHJM"]
    C --> H["JoinedItoProcess"]
    
    F --> I["sample_paths()"]
    G --> I
    H --> I
    
    I --> E
```

Sources:
- [tf_quant_finance/models/generic_ito_process.py:187-317]()
- [tf_quant_finance/models/joined_ito_process.py:206-288]()

The following code shows how the `GenericItoProcess` class delegates to `euler_sampling.sample`:

```python
def sample_paths(self, times, num_samples=1, initial_state=None, ...):
    name = name or (self._name + '_sample_path')
    with tf.name_scope(name):
        return euler_sampling.sample(
            dim=self._dim,
            drift_fn=self._drift_fn,
            volatility_fn=self._volatility_fn,
            times=times,
            num_samples=num_samples,
            initial_state=initial_state,
            ...)
```

Sources:
- [tf_quant_finance/models/generic_ito_process.py:298-317]()

## Random Number Generation

Path sampling methods support various types of random number generation through the `RandomType` enum:

| Random Type | Description |
|-------------|-------------|
| `PSEUDO` | Standard pseudo-random numbers |
| `STATELESS` | Stateless random numbers for reproducibility |
| `SOBOL` | Sobol low-discrepancy sequence |
| `HALTON` | Halton low-discrepancy sequence |
| `HALTON_RANDOMIZED` | Randomized Halton sequence |
| `PSEUDO_ANTITHETIC` | Antithetic sampling with pseudo-random numbers |
| `STATELESS_ANTITHETIC` | Antithetic sampling with stateless random numbers |

Low-discrepancy sequences (Sobol, Halton) can provide faster convergence for Monte Carlo simulations.

Sources:
- [tf_quant_finance/models/euler_sampling.py:155-175]()
- [tf_quant_finance/models/utils.py:20-127]()

## Usage Example

Here's an example of how to use path sampling to simulate a 2-dimensional Ito process:

```python
# Define drift and volatility functions
def drift_fn(t, x):
  return mu * tf.sqrt(t) * tf.ones_like(x)

def volatility_fn(t, x):
  return tf.broadcast_to(sigma * t + b, x.shape + [2])

# Create a generic Ito process
process = tff.models.GenericItoProcess(
    dim=2, drift_fn=drift_fn, volatility_fn=volatility_fn)

# Sample paths
paths = process.sample_paths(
    times=[0.1, 0.2, 0.3],
    num_samples=10000,
    initial_state=[0.1, -1.1],
    time_step=0.01,
    random_type=tff.math.random.RandomType.SOBOL)
```

For direct use of the sampling methods:

```python
paths = tff.models.euler_sampling.sample(
    dim=2,
    drift_fn=drift_fn,
    volatility_fn=volatility_fn,
    times=[0.1, 0.2, 0.3],
    num_samples=10000,
    initial_state=[0.1, -1.1],
    time_step=0.01)
```

Sources:
- [tf_quant_finance/models/euler_sampling_test.py:206-224]()
- [tf_quant_finance/models/generic_ito_process_test.py:79-99]()

## Performance Considerations

### Precomputation of Random Draws

The sampling methods allow precomputation of normal draws, which can improve performance especially for low-discrepancy sequences:

```python
# Precompute normal draws
normal_draws = tf.random.stateless_normal(
    shape=[num_samples, num_time_steps, dim],
    seed=[1, 42],
    dtype=dtype)

# Use precomputed draws
paths = tff.models.euler_sampling.sample(
    dim=dim,
    drift_fn=drift_fn,
    volatility_fn=volatility_fn,
    times=times,
    normal_draws=normal_draws)
```

Sources:
- [tf_quant_finance/models/euler_sampling.py:175-186]()
- [tf_quant_finance/models/euler_sampling.py:360-380]()

### Custom Gradient Computation

For cases where differentiation through the sampling process is needed, the methods support custom gradient computation by specifying `watch_params`:

```python
# Parameters to differentiate with respect to
watch_params = [mu, sigma]

# Sample with custom gradient computation
paths = tff.models.euler_sampling.sample(
    dim=dim,
    drift_fn=drift_fn,
    volatility_fn=volatility_fn,
    times=times,
    watch_params=watch_params)
```

This uses a more efficient custom for-loop implementation for gradient calculation.

Sources:
- [tf_quant_finance/models/euler_sampling.py:164-170]()
- [tf_quant_finance/models/euler_sampling.py:381-402]()

## Conclusion

Path sampling methods in TF Quant Finance provide flexible and efficient ways to simulate trajectories of Ito processes. The Euler-Maruyama scheme offers a simple first-order method suitable for many applications, while the Milstein scheme provides higher-order accuracy for certain problems. These methods are integrated with the stochastic process models in the library and support various types of random number generation for Monte Carlo simulations.

---

# Page: Volatility Models

# Volatility Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/experimental/local_stochastic_volatility/__init__.py](tf_quant_finance/experimental/local_stochastic_volatility/__init__.py)
- [tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model.py](tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model.py)
- [tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model_test.py](tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model_test.py)
- [tf_quant_finance/experimental/local_stochastic_volatility/lsv_variance_model.py](tf_quant_finance/experimental/local_stochastic_volatility/lsv_variance_model.py)
- [tf_quant_finance/experimental/local_volatility/BUILD](tf_quant_finance/experimental/local_volatility/BUILD)
- [tf_quant_finance/experimental/local_volatility/__init__.py](tf_quant_finance/experimental/local_volatility/__init__.py)
- [tf_quant_finance/experimental/local_volatility/local_volatility_model.py](tf_quant_finance/experimental/local_volatility/local_volatility_model.py)
- [tf_quant_finance/experimental/local_volatility/local_volatility_model_test.py](tf_quant_finance/experimental/local_volatility/local_volatility_model_test.py)
- [tf_quant_finance/models/BUILD](tf_quant_finance/models/BUILD)
- [tf_quant_finance/models/__init__.py](tf_quant_finance/models/__init__.py)
- [tf_quant_finance/models/realized_volatility.py](tf_quant_finance/models/realized_volatility.py)
- [tf_quant_finance/models/realized_volatility_test.py](tf_quant_finance/models/realized_volatility_test.py)

</details>



This document describes the various volatility models implemented in TF Quant Finance. It covers local volatility models, local stochastic volatility models, and methods for computing realized volatility from time series data. For information about stochastic processes in general, see [Stochastic Processes](#4).

## Overview of Volatility Models

TF Quant Finance provides several volatility modeling approaches to capture different market dynamics and support option pricing and risk management tasks:

```mermaid
graph TD
    A["Volatility Models"] --> B["Local Volatility Model"]
    A --> C["Local Stochastic Volatility Model"]
    A --> D["Realized Volatility"]
    
    B -->|"implements"| E["Dupire's Formula"]
    B -->|"calibrates to"| F["Market Implied Volatility Surface"]
    
    C -->|"combines"| G["Local Volatility + Stochastic Variance"]
    C -->|"uses"| H["LSVVarianceModel"]
    
    D -->|"computes from"| I["Historical Price Paths"]
    D -->|"supports"| J["LOG/ABS Returns"]
```

Sources: [tf_quant_finance/experimental/local_volatility/local_volatility_model.py](), [tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model.py](), [tf_quant_finance/models/realized_volatility.py]()

## Local Volatility Model

The Local Volatility (LV) model extends the Black-Scholes model by allowing volatility to be a function of both time and the underlying asset price. The model is implemented in the `LocalVolatilityModel` class.

### Theory and Implementation

The LV model specifies that asset price dynamics follow the stochastic differential equation:

```
dS(t)/S(t) = μ(t, S(t))dt + σ(t, S(t))dW(t)
```

where `σ(t, S(t))` is the local volatility function. This function is computed using Dupire's formula, which relates local volatilities to market-implied volatilities:

```
σ(T,K)² = 2(∂C/∂T + (r-q)K∂C/∂K + qC) / (K²∂²C/∂K²)
```

where C is the call option price, K is the strike price, T is the time to expiry, r is the risk-free rate, and q is the dividend yield.

TF Quant Finance implements two variations of Dupire's formula:
1. `_dupire_local_volatility_prices` - Computes local volatility using option prices
2. `_dupire_local_volatility_iv` - Computes local volatility using implied volatilities

Sources: [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:37-103](), [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:106-141]()

### Architecture and Class Structure

The `LocalVolatilityModel` inherits from `GenericItoProcess`, allowing it to leverage the path generation capabilities of the stochastic processes framework.

```mermaid
classDiagram
    GenericItoProcess <|-- LocalVolatilityModel
    
    class GenericItoProcess {
        +drift_fn()
        +volatility_fn()
        +sample_paths()
    }
    
    class LocalVolatilityModel {
        -local_volatility_fn
        -domestic_rate
        -foreign_rate
        -sqrt_rho
        +from_market_data()
        +from_volatility_surface()
        +sample_paths()
        +local_volatility_fn()
    }
```

Sources: [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:307-541]()

### Constructing a Local Volatility Model

There are two primary ways to create a `LocalVolatilityModel`:

1. From market data using `LocalVolatilityModel.from_market_data()`:

```mermaid
flowchart LR
    A["Market Data\n(Dates, Strikes, IVs)"] --> B["from_market_data()"]
    B --> C["Create Volatility Surface"]
    C --> D["Calculate Local Volatility"]
    D --> E["LocalVolatilityModel Instance"]
```

2. From a volatility surface using `LocalVolatilityModel.from_volatility_surface()`:

```mermaid
flowchart LR
    A["Volatility Surface Object"] --> B["from_volatility_surface()"]
    B --> C["Calculate Local Volatility"]
    C --> D["LocalVolatilityModel Instance"]
```

Both methods ultimately result in a model that can simulate price paths and price options.

Sources: [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:542-682](), [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:695-750]()

## Local Stochastic Volatility Model

The Local Stochastic Volatility (LSV) model combines features of local volatility with stochastic volatility to better capture market dynamics. It provides a flexible framework that can match observed volatility smiles while maintaining realistic dynamics.

### Theory and Implementation

The LSV model specifies asset price dynamics as:

```
dS(t)/S(t) = (r-d)dt + √v(t) × L(t, S(t)) × dW_s(t)
dv(t) = a(v(t))dt + b(v(t))dW_v(t)
E[dW_s(t)dW_v(t)] = ρdt
```

where:
- `S(t)` is the spot price
- `v(t)` is the stochastic variance
- `L(t, S(t))` is the leverage function
- `ρ` is the correlation between spot and variance processes

The key relationship used to calibrate the LSV model is:

```
σ(T,K)² = L(T,K)² × E[v(T)|S(T)=K]
```

where `σ(T,K)` is the local volatility function.

Sources: [tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model.py:32-78]()

### LSV Variance Model

The variance process in LSV models is implemented through the `LSVVarianceModel` class, which models a Heston-like mean-reverting process:

```
dv = k(m-v)dt + α√vdW
```

where:
- `k` is the mean-reversion speed
- `m` is the long-term variance
- `α` is the volatility of volatility

Sources: [tf_quant_finance/experimental/local_stochastic_volatility/lsv_variance_model.py:21-87]()

### Architecture and Implementation

```mermaid
classDiagram
    GenericItoProcess <|-- LocalStochasticVolatilityModel
    GenericItoProcess <|-- LSVVarianceModel
    LocalStochasticVolatilityModel ..> LSVVarianceModel : uses
    LocalStochasticVolatilityModel ..> LocalVolatilityModel : uses for calibration
    
    class LocalStochasticVolatilityModel {
        -leverage_fn
        -variance_process
        -risk_free_rate
        -dividend_yield
        -rho
        +from_market_data()
        +from_volatility_surface()
    }
    
    class LSVVarianceModel {
        -k
        -m
        -alpha
        +drift_fn()
        +volatility_fn()
    }
```

The implementation of the LSV model focuses on computing the leverage function using the Fokker-Planck PDE for the joint probability density function of the log spot price and variance.

Sources: [tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model.py:169-318](), [tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model.py:316-450]()

## Realized Volatility

The `realized_volatility` module provides functionality to calculate historical volatility from time series data. This is useful for analyzing market data, backtesting models, and calibrating volatility models.

### Calculation Methods

The module supports two main approaches for calculating returns:

1. Logarithmic returns (`ReturnsType.LOG`):
   ```
   R_k = log(S_{t_k}/S_{t_{k-1}})²
   ```

2. Absolute returns (`ReturnsType.ABS`):
   ```
   R_k = |S_{t_k} - S_{t_{k-1}}|/|S_{t_{k-1}}|
   ```

The realized volatility is then calculated as:
```
V = c × f(∑_{k=1}^{N-1} R_k/dt_k)
```

where `f` is the square root for logarithmic returns and the identity function for absolute returns, and `c` is an optional scaling factor.

Sources: [tf_quant_finance/models/realized_volatility.py:45-98]()

### Usage and Configuration

The `realized_volatility` function provides several configuration options:

```mermaid
flowchart LR
    A["Sample Paths"] --> B["realized_volatility()"]
    C["Configuration Parameters"] --> B
    B --> D["Realized Volatility Measure"]
    
    subgraph "Configuration Parameters"
        C1["times (sampling times)"]
        C2["scaling_factors (annualization)"]
        C3["returns_type (LOG/ABS)"]
        C4["path_scale (ORIGINAL/LOG)"]
    end
```

| Parameter | Options | Description |
|-----------|---------|-------------|
| `returns_type` | `ReturnsType.LOG` or `ReturnsType.ABS` | Specifies how returns are calculated |
| `path_scale` | `PathScale.ORIGINAL` or `PathScale.LOG` | Indicates whether the input paths are on original or log scale |
| `scaling_factors` | Numeric value | Optional scaling factor for annualization or other adjustments |
| `times` | Array of time points | Optional time points corresponding to the path values |

Sources: [tf_quant_finance/models/realized_volatility.py:23-44](), [tf_quant_finance/models/realized_volatility.py:161-198]()

## Implementation Notes and Performance Considerations

### Vectorization and Performance

All volatility models in TF Quant Finance are designed to work efficiently with batched inputs, leveraging TensorFlow's vectorized operations. For example, local volatility calculations can be performed on multiple strikes and expiries simultaneously.

The library provides options for performance optimization:

1. Precomputed interpolation for local volatility with the `precompute_iv` parameter
2. Grid-based interpolation for faster simulation with the `times_grid` and `spot_grid` parameters 
3. Support for XLA compilation through the `jit_compile` parameter in sample path generation

Sources: [tf_quant_finance/experimental/local_volatility/local_volatility_model_test.py:102-107](), [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:144-302]()

### Numerical Stability

The volatility model implementations include several features to ensure numerical stability:

1. Use of `tf.math.divide_no_nan` to avoid division by zero errors
2. Application of `tf.nn.relu` to ensure variances remain positive
3. Careful treatment of boundary conditions in PDE solvers

Sources: [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:101-103](), [tf_quant_finance/experimental/local_volatility/local_volatility_model.py:139-141]()

## Example Workflows

### Calibrating a Local Volatility Model to Market Data

```python
# Create local volatility model from market data
lv_model = LocalVolatilityModel.from_market_data(
    dim=1,
    valuation_date=valuation_date,
    expiry_dates=expiries,
    strikes=strikes,
    implied_volatilities=implied_vols,
    spot=spot,
    discount_factor_fn=lambda t: tf.math.exp(-risk_free_rate * t),
    dividend_yield=[0.0],
    dtype=tf.float64)

# Sample paths
paths = lv_model.sample_paths(
    times=[1.0, 2.0],
    num_samples=10000,
    initial_state=spot,
    random_type=tff.math.random.RandomType.STATELESS_ANTITHETIC,
    seed=[1, 2])
```

### Creating and Using a Local Stochastic Volatility Model

```python
# Create variance model
var_model = LSVVarianceModel(
    k=0.1,  # mean reversion speed
    m=[0.04],  # long-term variance
    alpha=0.1,  # volatility of volatility
    dtype=tf.float64)

# Create LSV model
lsv_model = LocalStochasticVolatilityModel.from_market_data(
    valuation_date,
    expiries,
    strikes,
    implied_vols,
    var_model,
    spot,
    initial_variance,
    rho=-0.5,  # correlation between spot and variance
    risk_free_rate=0.05,
    dividend_yield=0.0,
    time_step=0.1,
    num_grid_points=100,
    dtype=tf.float64)

# Sample paths
paths = lsv_model.sample_paths(
    [1.0, 2.0],
    num_samples=10000,
    initial_state=[spot, variance],
    time_step=0.1,
    random_type=tff.math.random.RandomType.STATELESS_ANTITHETIC,
    seed=[1, 2])
```

### Calculating Realized Volatility

```python
# Calculate annualized realized volatility from price paths
annual_factor = 100 * tf.math.sqrt(num_time_steps)
realized_vol = tff.models.realized_volatility(
    sample_paths,
    times=observation_times,
    scaling_factors=annual_factor,
    returns_type=tff.models.ReturnsType.LOG,
    path_scale=tff.models.PathScale.ORIGINAL)
```

Sources: [tf_quant_finance/experimental/local_volatility/local_volatility_model_test.py:144-175](), [tf_quant_finance/experimental/local_stochastic_volatility/local_stochastic_volatility_model_test.py:86-141](), [tf_quant_finance/models/realized_volatility_test.py:27-108]()

---

# Page: Mathematical Utilities

# Mathematical Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/math/BUILD](tf_quant_finance/math/BUILD)
- [tf_quant_finance/math/__init__.py](tf_quant_finance/math/__init__.py)
- [tf_quant_finance/math/custom_loops.py](tf_quant_finance/math/custom_loops.py)
- [tf_quant_finance/math/custom_loops_test.py](tf_quant_finance/math/custom_loops_test.py)
- [tf_quant_finance/math/diff_ops.py](tf_quant_finance/math/diff_ops.py)
- [tf_quant_finance/math/diff_ops_test.py](tf_quant_finance/math/diff_ops_test.py)
- [tf_quant_finance/math/gradient.py](tf_quant_finance/math/gradient.py)
- [tf_quant_finance/math/gradient_test.py](tf_quant_finance/math/gradient_test.py)
- [tf_quant_finance/math/interpolation/BUILD](tf_quant_finance/math/interpolation/BUILD)
- [tf_quant_finance/math/interpolation/cubic/BUILD](tf_quant_finance/math/interpolation/cubic/BUILD)
- [tf_quant_finance/math/interpolation/interpolation_2d/BUILD](tf_quant_finance/math/interpolation/interpolation_2d/BUILD)
- [tf_quant_finance/math/interpolation/linear/BUILD](tf_quant_finance/math/interpolation/linear/BUILD)
- [tf_quant_finance/math/jacobian.py](tf_quant_finance/math/jacobian.py)
- [tf_quant_finance/math/jacobian_test.py](tf_quant_finance/math/jacobian_test.py)
- [tf_quant_finance/math/optimizer/BUILD](tf_quant_finance/math/optimizer/BUILD)
- [tf_quant_finance/math/pde/BUILD](tf_quant_finance/math/pde/BUILD)
- [tf_quant_finance/math/piecewise.py](tf_quant_finance/math/piecewise.py)
- [tf_quant_finance/math/piecewise_test.py](tf_quant_finance/math/piecewise_test.py)
- [tf_quant_finance/math/random_ops/halton/BUILD](tf_quant_finance/math/random_ops/halton/BUILD)
- [tf_quant_finance/math/random_ops/sobol/BUILD](tf_quant_finance/math/random_ops/sobol/BUILD)
- [tf_quant_finance/math/segment_ops.py](tf_quant_finance/math/segment_ops.py)
- [tf_quant_finance/math/segment_ops_test.py](tf_quant_finance/math/segment_ops_test.py)
- [tf_quant_finance/models/legacy/BUILD](tf_quant_finance/models/legacy/BUILD)

</details>



This page provides an overview of the mathematical building blocks used throughout the TF Quant Finance library. These utilities form a foundational layer that supports higher-level components like financial models and pricing applications. They offer efficient, TensorFlow-native implementations of various mathematical operations essential for quantitative finance computations.

## Core Components and Structure

The Mathematical Utilities module (`tf_quant_finance.math`) contains a diverse set of mathematical tools organized into several submodules. These components provide the computational foundation for the library.

```mermaid
graph TD
    Math["tf_quant_finance.math"]
    Math --> Diff["diff_ops (Differential Operations)"]
    Math --> Grad["gradient (Automatic Differentiation)"]
    Math --> Jacob["jacobian (Jacobian Computation)"]
    Math --> Piece["piecewise (Piecewise Functions)"]
    Math --> Seg["segment_ops (Segment Operations)"]
    Math --> Interp["interpolation (Curve Fitting)"]
    Math --> Opt["optimizer (Numerical Optimization)"]
    Math --> PDE["pde (PDE Solvers)"]
    Math --> QMC["qmc (Quasi-Monte Carlo)"]
    Math --> Random["random_ops (Random Number Generation)"]
    Math --> Root["root_search (Root Finding)"]
    Math --> Integration["integration (Numerical Integration)"]
    Math --> Pad["pad (Padding Utilities)"]
    Math --> Custom["custom_loops (Custom Loop Operations)"]
```

Sources: [tf_quant_finance/math/BUILD:1-199](), [tf_quant_finance/math/__init__.py:1-58]()

## Position in TF Quant Finance Architecture

Mathematical Utilities serve as the bridge between TensorFlow's foundational operations and the higher-level financial models in TF Quant Finance.

```mermaid
flowchart TB
    subgraph "TF Quant Finance Stack"
        direction TB
        
        Base["TensorFlow Foundation"]
        Math["Mathematical Utilities (tf.quant.math)"]
        Models["Financial Models"]
        Pricing["Pricing Applications"]
        
        Base --> Math
        Math --> Models
        Models --> Pricing
    end
    
    subgraph "Mathematical Building Blocks"
        direction TB
        
        Math -.- Diff["Differential Operations"]
        Math -.- Grad["Gradient Computation"]
        Math -.- Interp["Interpolation"]
        Math -.- Random["Random Number Generation"]
        Math -.- PDE["PDE Solvers"]
        Math -.- Opt["Optimization"]
        Math -.- Root["Root Finding"]
        
        Diff --> Pricing
        Grad --> Models
        Interp --> Models
        Random --> Models
        PDE --> Pricing
        Opt --> Models
        Root --> Models
    end
```

Sources: [tf_quant_finance/math/__init__.py:1-58]()

## Key Modules

### Differential Operations

The `diff_ops` module provides functions for computing differences between elements of arrays, which is useful for financial time series analysis.

```python
# Example usage:
x = tf.constant([1, 2, 3, 4, 5])
dx = tff.math.diff(x)  # Returns [1, 1, 1, 1]
```

Sources: [tf_quant_finance/math/diff_ops.py:1-89](), [tf_quant_finance/math/diff_ops_test.py:1-86]()

### Gradient and Jacobian Computation

The `gradient` and `jacobian` modules offer utilities for automatic differentiation, which is essential for many optimization problems in quantitative finance.

#### Gradient Functions

- `fwd_gradient`: Computes forward-mode gradient (useful for directional derivatives)
- `gradients`: Computes standard backward-mode gradients
- `value_and_gradient`: Computes both function value and gradient simultaneously
- `make_val_and_grad_fn`: Function decorator for computing value and gradient

```python
# Example:
@tff.math.make_val_and_grad_fn
def quadratic(x):
    return tf.reduce_sum(scales * (x - minimum) ** 2, axis=-1)

# Returns both value and gradient
value, grad = quadratic(point)
```

Sources: [tf_quant_finance/math/gradient.py:1-281](), [tf_quant_finance/math/gradient_test.py:1-115]()

#### Jacobian Functions

- `jacobian`: Computes the Jacobian matrix of a function
- `value_and_jacobian`: Computes both function value and Jacobian matrix

Sources: [tf_quant_finance/math/jacobian.py:1-117](), [tf_quant_finance/math/jacobian_test.py:1-203]()

### Piecewise Functions

The `piecewise` module provides utilities for working with piecewise constant functions, which are frequently used in financial modeling to represent time-dependent parameters.

The primary class is `PiecewiseConstantFunc`, which creates piecewise constant functions with specified jump locations and values. Methods include:
- `__call__`: Evaluates the function at specified points
- `integrate`: Computes definite integrals of the function

Additional utilities:
- `find_interval_index`: Finds the index of an interval containing query points
- `convert_to_tensor_or_func`: Converts input to either a Tensor or PiecewiseConstantFunc

```python
# Example:
jump_locations = [0.1, 10]
values = [3, 4, 5]
piecewise_func = tff.math.piecewise.PiecewiseConstantFunc(jump_locations, values)
x = tf.constant([0.0, 0.1, 2.0, 11.0])
values = piecewise_func(x)  # [3, 3, 4, 5]
integrals = piecewise_func.integrate(x, x + 1)  # [3.9, 4, 4, 5]
```

Sources: [tf_quant_finance/math/piecewise.py:1-454](), [tf_quant_finance/math/piecewise_test.py:1-313]()

### Segment Operations

The `segment_ops` module provides operations for working with segmented data:

- `segment_diff`: Computes differences of successive elements within segments
- `segment_cumsum`: Computes cumulative sums within segments

Sources: [tf_quant_finance/math/segment_ops.py:1-202](), [tf_quant_finance/math/segment_ops_test.py:1-155]()

### Custom Loop Operations

The `custom_loops` module provides a specialized implementation of `for_loop` with custom gradient calculation, which can outperform `tf.while_loop` for certain batch operations common in Monte Carlo simulations.

Sources: [tf_quant_finance/math/custom_loops.py:1-454](), [tf_quant_finance/math/custom_loops_test.py:1-307]()

## Advanced Mathematical Components

### Interpolation

The interpolation module provides methods for interpolating data points:

```mermaid
graph TD
    Interp["interpolation"]
    Interp --> Linear["linear (Linear Interpolation)"]
    Interp --> Cubic["cubic (Cubic Interpolation)"]
    Interp --> 2D["interpolation_2d (2D Interpolation)"]
```

These interpolation methods are essential for curve construction, volatility surface modeling, and other financial applications where smooth functions need to be constructed from discrete data points.

Sources: [tf_quant_finance/math/interpolation/BUILD:1-27](), [tf_quant_finance/math/interpolation/linear/BUILD:1-43](), [tf_quant_finance/math/interpolation/cubic/BUILD:1-45](), [tf_quant_finance/math/interpolation/interpolation_2d/BUILD:1-43]()

### Optimization

The optimization module provides numerical optimization algorithms:

- `conjugate_gradient`: Implementation of the conjugate gradient method for solving linear systems

These optimizers are used throughout the library to find optimal parameters, calibrate models, and solve minimization problems.

Sources: [tf_quant_finance/math/optimizer/BUILD:1-63]()

### PDE Solvers

The PDE (Partial Differential Equation) solvers module provides tools for solving PDEs that arise in option pricing and other financial applications:

```mermaid
graph TD
    PDE["pde"]
    PDE --> FD["fd_solvers (Finite Difference Solvers)"]
    PDE --> BC["boundary_conditions"]
    PDE --> Grids["grids (Grid Generation)"]
```

Sources: [tf_quant_finance/math/pde/BUILD:1-51]()

### Random Number Generation

The random operations module provides methods for generating various types of random numbers, with particular focus on low-discrepancy sequences which are important for quasi-Monte Carlo methods:

```mermaid
graph TD
    Random["random_ops"]
    Random --> Sobol["sobol (Sobol Sequences)"]
    Random --> Halton["halton (Halton Sequences)"]
    Random --> MVN["multivariate_normal"]
```

These random number generators are crucial for Monte Carlo simulations, which are widely used in quantitative finance for pricing, risk management, and scenario analysis.

Sources: [tf_quant_finance/math/random_ops/sobol/BUILD:1-44](), [tf_quant_finance/math/random_ops/halton/BUILD:1-48]()

## Integration with Financial Models

The mathematical utilities provide essential building blocks that are used throughout the higher-level components of TF Quant Finance:

- **Option Pricing Models**: Use random number generation, interpolation, and PDE solvers
- **Interest Rate Models**: Use piecewise functions, interpolation, and gradient computation
- **Monte Carlo Simulations**: Use random number generation and custom loops
- **Calibration Routines**: Use optimization and root finding methods

For example, the Hull-White interest rate model uses piecewise functions to represent time-dependent parameters, and gradient-based optimization for calibration.

Sources: [tf_quant_finance/models/legacy/BUILD:1-87]()

## Usage Patterns

When using mathematical utilities from TF Quant Finance, it's generally recommended to import the specific function or class needed:

```python
import tensorflow as tf
import tf_quant_finance as tff

# Import specific utilities
from tf_quant_finance.math import interpolation
from tf_quant_finance.math.random_ops import sobol

# Use the utilities
x_data = tf.constant([1.0, 2.0, 3.0])
y_data = tf.constant([1.0, 4.0, 9.0])
interpolator = interpolation.linear.interpolate(x_data, y_data)

# Generate Sobol sequences
dim = 3
num_draws = 1000
sequence = sobol.sample(dim, num_draws)
```

For more detailed examples of specific mathematical components, refer to the corresponding wiki pages:
- Random Number Generation [5.1]
- Interpolation [5.2]
- Optimization [5.3]

## Performance Considerations

Many of the mathematical utilities are designed to be vectorized and compatible with TensorFlow's XLA compilation. This allows for efficient execution on both CPUs and GPUs.

The `custom_loops` module, in particular, provides specialized implementations that can significantly outperform standard TensorFlow operations for certain batch operations common in finance.

When working with large datasets or complex models, consider:
1. Using vectorized operations wherever possible
2. Leveraging XLA compilation via `tf.function(jit_compile=True)`
3. Using quasi-Monte Carlo methods (Sobol, Halton) for improved convergence in Monte Carlo simulations
4. Using the custom gradient and Jacobian functions for more efficient differentiation in complex models

## Conclusion

The Mathematical Utilities module provides a comprehensive set of tools that form the foundation of the TF Quant Finance library. These utilities are designed to be efficient, differentiable, and compatible with TensorFlow's ecosystem, enabling advanced quantitative finance modeling and computation.

---

# Page: Random Number Generation

# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/math/integration/BUILD](tf_quant_finance/math/integration/BUILD)
- [tf_quant_finance/math/random_ops/BUILD](tf_quant_finance/math/random_ops/BUILD)
- [tf_quant_finance/math/random_ops/__init__.py](tf_quant_finance/math/random_ops/__init__.py)
- [tf_quant_finance/math/random_ops/halton/__init__.py](tf_quant_finance/math/random_ops/halton/__init__.py)
- [tf_quant_finance/math/random_ops/halton/halton_impl.py](tf_quant_finance/math/random_ops/halton/halton_impl.py)
- [tf_quant_finance/math/random_ops/halton/halton_test.py](tf_quant_finance/math/random_ops/halton/halton_test.py)
- [tf_quant_finance/math/random_ops/multivariate_normal.py](tf_quant_finance/math/random_ops/multivariate_normal.py)
- [tf_quant_finance/math/random_ops/multivariate_normal_test.py](tf_quant_finance/math/random_ops/multivariate_normal_test.py)
- [tf_quant_finance/math/random_ops/sobol/__init__.py](tf_quant_finance/math/random_ops/sobol/__init__.py)
- [tf_quant_finance/math/random_ops/sobol/sobol_impl.py](tf_quant_finance/math/random_ops/sobol/sobol_impl.py)
- [tf_quant_finance/math/random_ops/sobol/sobol_test.py](tf_quant_finance/math/random_ops/sobol/sobol_test.py)
- [tf_quant_finance/math/random_ops/stateless.py](tf_quant_finance/math/random_ops/stateless.py)
- [tf_quant_finance/math/random_ops/stateless_test.py](tf_quant_finance/math/random_ops/stateless_test.py)
- [tf_quant_finance/math/random_ops/uniform.py](tf_quant_finance/math/random_ops/uniform.py)
- [tf_quant_finance/math/random_ops/uniform_test.py](tf_quant_finance/math/random_ops/uniform_test.py)

</details>



This page documents the random number generation capabilities in TF Quant Finance, which are essential for Monte Carlo simulations, option pricing, and other quantitative finance applications. The library provides both pseudo-random and quasi-random number generators with various distribution types, optimized for performance and accuracy in financial modeling.

For more general mathematical utilities, see [Mathematical Building Blocks](#5). For stochastic process simulation that uses these random numbers, see [Stochastic Processes](#4).

## Overview of Random Number Generation in TF Quant Finance

TF Quant Finance provides a comprehensive suite of random number generators that can be broadly categorized into:

1. **Pseudo-random generators**: Standard and stateless generators that produce sequences with good statistical properties but limited uniformity
2. **Quasi-random generators**: Low-discrepancy sequences (Sobol, Halton) that offer better uniformity for integration and simulation
3. **Distribution-specific generators**: Utilities to generate samples from specific probability distributions (e.g., multivariate normal)

```mermaid
graph TD
    subgraph "TF Quant Finance Random Ops"
        RNG["Random Number Generation"]
        RNG --> PRG["Pseudo-Random Generators"]
        RNG --> QRG["Quasi-Random Generators"]
        RNG --> DG["Distribution Generators"]
        
        PRG --> P1["PSEUDO"]
        PRG --> P2["STATELESS"]
        PRG --> P3["PSEUDO_ANTITHETIC"]
        PRG --> P4["STATELESS_ANTITHETIC"]
        
        QRG --> Q1["SOBOL"]
        QRG --> Q2["HALTON"]
        QRG --> Q3["HALTON_RANDOMIZED"]
        
        DG --> D1["multivariate_normal"]
        DG --> D2["uniform"]
    end
```

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:27-44](). [tf_quant_finance/math/random_ops/BUILD:1-22]()

## Random Types

All random number generation methods in TF Quant Finance use a unified enumeration called `RandomType` that defines the available random number generation algorithms:

```mermaid
classDiagram
    class RandomType {
        <<enum>>
        PSEUDO
        STATELESS
        HALTON
        HALTON_RANDOMIZED
        SOBOL
        PSEUDO_ANTITHETIC
        STATELESS_ANTITHETIC
    }
```

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:27-44]()

Each random type has specific characteristics:

| Random Type | Description | Use Case |
|-------------|-------------|----------|
| `PSEUDO` | Standard TensorFlow random generator | General-purpose randomization |
| `STATELESS` | Deterministic random generator based on seed | Reproducible experiments |
| `HALTON` | Standard Halton sequence | Low-dimensional QMC integration |
| `HALTON_RANDOMIZED` | Randomized Halton sequence (Owen's method) | Low-dimensional QMC with error estimation |
| `SOBOL` | Sobol sequence | Medium to high-dimensional QMC integration |
| `PSEUDO_ANTITHETIC` | Pseudo-random with antithetic variates | Variance reduction technique |
| `STATELESS_ANTITHETIC` | Stateless random with antithetic variates | Reproducible variance reduction |

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:27-44](). [tf_quant_finance/math/random_ops/multivariate_normal.py:146-173]()

## Random Distribution Generation

### Multivariate Normal Distribution

The `multivariate_normal` function provides a flexible interface for generating samples from multivariate normal distributions using any of the supported random types.

```mermaid
flowchart TD
    subgraph "multivariate_normal function"
        start["multivariate_normal()"]
        parse_params["Process parameters\n- sample_shape\n- mean\n- covariance\n- random_type"]
        check_type{"Check random type"}
        
        pseudo["_mvnormal_pseudo()"]
        antithetic["_mvnormal_pseudo_antithetic()"]
        quasi["_mvnormal_quasi()"]
        
        start --> parse_params
        parse_params --> check_type
        
        check_type -- "PSEUDO\nSTATELESS" --> pseudo
        check_type -- "PSEUDO_ANTITHETIC\nSTATELESS_ANTITHETIC" --> antithetic
        check_type -- "SOBOL\nHALTON\nHALTON_RANDOMIZED" --> quasi
        
        quasi --> sobol[["sobol.sample()"]]
        quasi --> halton[["halton.sample()"]]
    end
```

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:47-245](). [tf_quant_finance/math/random_ops/multivariate_normal.py:314-424]()

The function supports:
- Custom mean vectors and covariance matrices
- Scale matrix specification as an alternative to covariance
- Batch processing for efficient computation
- All random types (pseudo-random, quasi-random, and antithetic)

Key parameters:
- `sample_shape`: Shape of the output samples
- `mean`: Mean vector(s) of the distribution
- `covariance_matrix` or `scale_matrix`: Variance-covariance structure
- `random_type`: The type of random number generation to use
- `seed`: Seed for reproducible results (required for some random types)

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:47-146]()

### Uniform Distribution

The `uniform` function generates samples from a uniform distribution over [0, 1) using any of the supported random types.

```mermaid
flowchart TD
    subgraph "uniform function"
        unif_start["uniform()"]
        unif_params["Process parameters\n- dim\n- sample_shape\n- random_type"]
        unif_check_type{"Check random type"}
        
        unif_pseudo["tf.random.uniform()"]
        unif_stateless["tf.random.stateless_uniform()"]
        unif_quasi["_quasi_uniform()"]
        
        unif_start --> unif_params
        unif_params --> unif_check_type
        
        unif_check_type -- "PSEUDO" --> unif_pseudo
        unif_check_type -- "STATELESS" --> unif_stateless
        unif_check_type -- "Others" --> unif_quasi
        
        unif_quasi --> unif_sobol[["sobol.sample()"]]
        unif_quasi --> unif_halton[["halton.sample()"]]
    end
```

Sources: [tf_quant_finance/math/random_ops/uniform.py:24-113](). [tf_quant_finance/math/random_ops/uniform.py:117-153]()

Key parameters:
- `dim`: Dimensionality of each sample
- `sample_shape`: Shape of the output tensor
- `random_type`: Type of random number generation algorithm
- `seed`: Seed for reproducible results
- Additional keyword arguments specific to Sobol or Halton sequences

Sources: [tf_quant_finance/math/random_ops/uniform.py:24-81]()

## Quasi-Random Sequences

Quasi-random sequences (also called low-discrepancy sequences) provide more uniform coverage of the sampling space compared to pseudo-random numbers, which can lead to faster convergence in Monte Carlo simulations and numerical integration.

### Sobol Sequences

The Sobol sequence is a quasi-random low-discrepancy sequence that provides efficient multi-dimensional space filling. It's particularly effective for medium to high-dimensional problems.

```mermaid
flowchart TD
    subgraph "Sobol Generation Process"
        sobol_start["sobol.sample()"]
        
        sobol_validate["Validate inputs\n- dim > 0\n- num_results > 0\n- skip >= 0"]
        sobol_setup["Setup direction numbers"]
        sobol_compute["Compute binary matrix"]
        sobol_combine["Combine with bitwise operations"]
        sobol_convert["Convert to floating point"]
        sobol_result["Return samples"]
        
        sobol_start --> sobol_validate
        sobol_validate --> sobol_setup
        sobol_setup --> sobol_compute
        sobol_compute --> sobol_combine
        sobol_combine --> sobol_convert
        sobol_convert --> sobol_result
    end
```

Sources: [tf_quant_finance/math/random_ops/sobol/sobol_impl.py:39-167]()

Key aspects of the Sobol implementation:
- Support for dimensions up to 1000
- Option to skip initial points in the sequence
- Fast implementation using binary operations
- Data type control (float32 or float64)

Usage constraints:
- Dimension must be known at graph construction time
- Maximum sequence index limited by data type

Sources: [tf_quant_finance/math/random_ops/sobol/sobol_impl.py:39-93]()

### Halton Sequences

The Halton sequence is another quasi-random sequence that works particularly well for low-dimensional problems.

```mermaid
flowchart TD
    subgraph "Halton Generation Process"
        halton_start["halton.sample()"]
        
        halton_validate["Validate inputs\n- dim ≥ 1 and ≤ 1000\n- Maximum index not exceeded"]
        halton_indices["Process sequence indices"]
        halton_check_random{"Randomized?"}
        halton_standard["Generate standard\nHalton sequence"]
        halton_random["Apply Owen (2017)\nrandomization"]
        halton_result["Return samples and\nrandomization parameters"]
        
        halton_start --> halton_validate
        halton_validate --> halton_indices
        halton_indices --> halton_check_random
        halton_check_random -- "No" --> halton_standard
        halton_check_random -- "Yes" --> halton_random
        halton_standard --> halton_result
        halton_random --> halton_result
    end
```

Sources: [tf_quant_finance/math/random_ops/halton/halton_impl.py:59-320]()

Key aspects of the Halton implementation:
- Standard and randomized variants (Owen's method for randomization)
- Support for reusing randomization parameters
- Ability to generate specific sequence elements
- Efficient base-prime representation
- Option to specify sequence indices rather than just sample count

Sources: [tf_quant_finance/math/random_ops/halton/halton_impl.py:59-187]()

## Integration with TensorFlow Operations

All random generators in TF Quant Finance are built on top of TensorFlow operations, allowing them to benefit from:

1. Automatic differentiation
2. GPU/TPU acceleration
3. Vectorized operations
4. XLA compilation

```mermaid
flowchart LR
    subgraph "TF Quant Finance Random Number Generation"
        TFRNG["TF Random Ops"]
        QRImplementation["Quasi-Random\nImplementations"]
        TFRNG --- QRImplementation
    end
    
    subgraph "Used By"
        MC["Monte Carlo Simulation"]
        Integration["Numerical Integration"]
        ModelSampling["Stochastic Process\nSimulation"]
    end
    
    TFRNG --> MC
    TFRNG --> Integration
    QRImplementation --> MC
    QRImplementation --> Integration
    MC --> ModelSampling
```

Sources: [tf_quant_finance/math/random_ops/BUILD:1-22](). [tf_quant_finance/math/random_ops/multivariate_normal.py:27-44]()

## Common Use Cases

Random number generation in TF Quant Finance is primarily used for:

1. **Monte Carlo simulations**: For pricing complex derivatives and estimating risk measures
2. **Quasi-Monte Carlo integration**: For more efficient numerical integration in finance
3. **Stochastic process simulation**: For modeling stock prices, interest rates, and other financial variables
4. **Variance reduction techniques**: Using antithetic variates to improve convergence

When to use different random types:

| Scenario | Recommended Random Type |
|----------|-------------------------|
| High-dimensional integration (>10 dims) | `SOBOL` |
| Low-dimensional integration | `HALTON` or `HALTON_RANDOMIZED` |
| Reproducible results | `STATELESS` or `STATELESS_ANTITHETIC` |
| Variance reduction | `PSEUDO_ANTITHETIC` or `STATELESS_ANTITHETIC` |
| General-purpose simulation | `PSEUDO` |

Sources: [tf_quant_finance/math/random_ops/multivariate_normal_test.py:27-340](). [tf_quant_finance/math/random_ops/sobol/sobol_test.py:110-143]()

## Implementation Details

### Antithetic Sampling

Antithetic sampling is a variance reduction technique that generates pairs of correlated random variables. For each random sample x, the antithetic variable (often 1-x or -x) is also included. This approach helps improve convergence in Monte Carlo simulations.

```mermaid
flowchart TD
    subgraph "Antithetic Sampling Process"
        input["Input Parameters"]
        generate["Generate n/2 samples"]
        transform["Create antithetic pairs"]
        combine["Combine regular and\nantithetic samples"]
        result["Return n samples\n(n/2 pairs)"]
        
        input --> generate
        generate --> transform
        transform --> combine
        combine --> result
    end
```

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:276-311]()

For multivariate normal distributions, if X ~ N(μ, Σ) is a sample, then the antithetic pair is 2μ - X, which is also distributed as N(μ, Σ) but with negative correlation to X.

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:276-311]()

### Performance Considerations

When using random number generation in TF Quant Finance, consider:

1. **Memory usage**: Generating large sample sets may require significant memory
2. **Computation time**: Quasi-random sequences may take longer to generate but converge faster
3. **Dimensionality**: Sobol sequences perform better in higher dimensions, while Halton sequences work well in lower dimensions
4. **Batch processing**: Use vectorized operations for better performance
5. **Data types**: Using float32 instead of float64 can significantly improve performance, especially on GPUs

Sources: [tf_quant_finance/math/random_ops/sobol/sobol_impl.py:94-167](). [tf_quant_finance/math/random_ops/halton/halton_impl.py:188-320]()

## API Summary

### Key Functions

| Function | Description | File Path |
|----------|-------------|-----------|
| `multivariate_normal` | Generates samples from multivariate normal distribution | [tf_quant_finance/math/random_ops/multivariate_normal.py]() |
| `uniform` | Generates samples from uniform distribution | [tf_quant_finance/math/random_ops/uniform.py]() |
| `sobol.sample` | Generates Sobol sequence samples | [tf_quant_finance/math/random_ops/sobol/sobol_impl.py]() |
| `halton.sample` | Generates Halton sequence samples | [tf_quant_finance/math/random_ops/halton/halton_impl.py]() |
| `stateless_random_shuffle` | Performs deterministic shuffling based on seed | [tf_quant_finance/math/random_ops/stateless.py]() |

Sources: [tf_quant_finance/math/random_ops/BUILD:1-22](). [tf_quant_finance/math/random_ops/__init__.py:17-34]()

### Common Parameters

| Parameter | Description | Common Values |
|-----------|-------------|---------------|
| `random_type` | Type of random number generator to use | `RandomType.PSEUDO`, `RandomType.SOBOL`, etc. |
| `seed` | Seed for reproducible results | For `STATELESS`: tensor of shape [2], For others: Python integer |
| `num_results` | Number of samples to generate | Positive integer |
| `dim` | Dimensionality of samples | Positive integer |
| `skip` | Number of initial points to skip (for quasi-random) | Non-negative integer |
| `dtype` | Data type of output | `tf.float32` or `tf.float64` |

Sources: [tf_quant_finance/math/random_ops/multivariate_normal.py:103-146](). [tf_quant_finance/math/random_ops/uniform.py:51-81]()

---

# Page: Interpolation

# Interpolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py](tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py)
- [tf_quant_finance/math/interpolation/cubic/cubic_interpolation_test.py](tf_quant_finance/math/interpolation/cubic/cubic_interpolation_test.py)
- [tf_quant_finance/math/interpolation/linear/__init__.py](tf_quant_finance/math/interpolation/linear/__init__.py)
- [tf_quant_finance/math/interpolation/linear/linear_interpolation.py](tf_quant_finance/math/interpolation/linear/linear_interpolation.py)
- [tf_quant_finance/math/interpolation/linear/linear_interpolation_test.py](tf_quant_finance/math/interpolation/linear/linear_interpolation_test.py)

</details>



This page documents the interpolation functionality provided by TF Quant Finance, which is a key mathematical building block used throughout the library. The interpolation modules provide efficient, vectorized implementations of various interpolation methods to fit curves to discrete data points.

For other mathematical utilities, see [Mathematical Utilities](#5) and for specific components like [Random Number Generation](#5.1) or [Optimization](#5.3).

## Overview

Interpolation is a fundamental mathematical technique used extensively in quantitative finance to estimate values between known data points. TF Quant Finance provides two main interpolation methods:

1. **Linear interpolation**: Simple straight-line interpolation between adjacent points
2. **Cubic spline interpolation**: Smoother interpolation using piecewise cubic polynomials

Both implementations are designed to work efficiently with TensorFlow, supporting batching, automatic differentiation, and hardware acceleration on GPUs and TPUs.

```mermaid
flowchart TD
    subgraph "TF Quant Finance"
        subgraph "Mathematical Utilities"
            I["Interpolation"]
            R["Random Number Generation"]
            O["Optimization"]
            P["PDE Solving"]
        end
        
        subgraph "Higher Level Components"
            YC["Yield Curve Construction"]
            BS["Black-Scholes Models"]
            HW["Hull-White Models"]
            HJM["Heath-Jarrow-Morton Models"]
        end
        
        I --> YC
        I --> HW
        I --> HJM
        R --> BS
        R --> HW
        O --> YC
    end
```

Sources: [tf_quant_finance/math/interpolation/linear/linear_interpolation.py](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py]()

## Linear Interpolation

Linear interpolation provides a simple method to estimate values between two known data points by connecting them with a straight line. The implementation in TF Quant Finance is highly optimized for performance and flexibility.

### Core Functionality

The linear interpolation module exposes a single function `interpolate` that handles both interpolation and extrapolation:

```mermaid
flowchart LR
    subgraph "Input"
        X["x: Points to interpolate"]
        XD["x_data: Known x-coordinates"]
        YD["y_data: Known y-values"]
        LS["left_slope: Extrapolation slope (optional)"]
        RS["right_slope: Extrapolation slope (optional)"]
    end
    
    subgraph "tff.math.interpolation.linear.interpolate"
        SL["Search locations of x in x_data"]
        CF["Compute interpolation factors"]
        LP["Linear interpolation for points inside range"]
        EP["Extrapolation for points outside range"]
    end
    
    subgraph "Output"
        YV["y: Interpolated values"]
    end
    
    X --> SL
    XD --> SL
    XD --> CF
    YD --> LP
    SL --> CF
    CF --> LP
    CF --> EP
    LS --> EP
    RS --> EP
    LP --> YV
    EP --> YV
```

Sources: [tf_quant_finance/math/interpolation/linear/linear_interpolation.py:28-96]()

### Key Features

- **Batching**: Supports multiple sets of data points through batch dimensions
- **Extrapolation**: Configurable extrapolation behavior with left and right slopes
- **Performance optimization**: Special mode for TPU acceleration
- **Validation**: Optional validation of input data (monotonically increasing x values)

### Function Signature

The `interpolate` function has the following signature:

```python
def interpolate(x, x_data, y_data, left_slope=None, right_slope=None, 
                validate_args=False, optimize_for_tpu=False, dtype=None, name=None)
```

Where:
- `x`: Points at which to interpolate
- `x_data`: x-coordinates of known data points (must be non-decreasing)
- `y_data`: y-coordinates of known data points
- `left_slope`/`right_slope`: Slopes for extrapolation (defaults to 0.0 - constant extrapolation)
- `validate_args`: Whether to validate that `x_data` is non-decreasing
- `optimize_for_tpu`: Whether to use TPU-optimized implementation

Sources: [tf_quant_finance/math/interpolation/linear/linear_interpolation.py:28-96]()

### Implementation Details

The interpolation process follows these steps:

1. Convert inputs to tensors and handle batch dimensions
2. Find positions of interpolation points within the data using `tf.searchsorted`
3. Compute interpolation factors (how far between adjacent points)
4. Perform the actual interpolation using the formula:
   ```
   y = y_data[i] + (x - x_data[i]) * (y_data[i+1] - y_data[i]) / (x_data[i+1] - x_data[i])
   ```
5. Handle extrapolation for points outside the data range

Sources: [tf_quant_finance/math/interpolation/linear/linear_interpolation.py:97-196]()

## Cubic Spline Interpolation

Cubic spline interpolation provides smoother curves by fitting piecewise cubic polynomials between data points. TF Quant Finance implements a comprehensive cubic spline system with support for different boundary conditions.

### Core Components

```mermaid
classDiagram
    class BoundaryConditionType {
        <<enum>>
        NATURAL
        CLAMPED
        FIXED_FIRST_DERIVATIVE
    }
    
    class SplineParameters {
        x_data: RealTensor
        y_data: RealTensor
        spline_coeffs: RealTensor
    }
    
    class build {
        <<function>>
        +build(x_data, y_data, boundary_condition_type, left_boundary_value, right_boundary_value, validate_args, dtype, name)
    }
    
    class interpolate {
        <<function>>
        +interpolate(x, spline_data, optimize_for_tpu, dtype, name)
    }
    
    build --> SplineParameters : creates
    interpolate --> SplineParameters : uses
    build --> BoundaryConditionType : uses
```

Sources: [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:31-44](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:47-61](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:64-170](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:173-280]()

### Boundary Conditions

The cubic spline interpolation supports three types of boundary conditions:

1. **NATURAL**: Second derivative is zero at boundaries (default)
2. **CLAMPED**: First derivative is zero at boundaries
3. **FIXED_FIRST_DERIVATIVE**: First derivative set to specified values at boundaries

These boundary conditions affect the behavior of the spline at the endpoints of the data.

Sources: [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:31-44]()

### Two-Phase Process

Cubic spline interpolation in TF Quant Finance is a two-phase process:

```mermaid
flowchart LR
    subgraph "Phase 1: Build Spline"
        XD1["x_data: Known x-coordinates"]
        YD1["y_data: Known y-values"]
        BC["boundary_condition_type"]
        LBV["left_boundary_value (optional)"]
        RBV["right_boundary_value (optional)"]
        
        BUILD["build()"]
        
        SPLINE["SplineParameters object"]
    end
    
    subgraph "Phase 2: Interpolate"
        X2["x: Points to interpolate"]
        SPLINE2["SplineParameters object"]
        
        INTERP["interpolate()"]
        
        RESULT["Interpolated values"]
    end
    
    XD1 --> BUILD
    YD1 --> BUILD
    BC --> BUILD
    LBV --> BUILD
    RBV --> BUILD
    
    BUILD --> SPLINE
    
    SPLINE --> SPLINE2
    X2 --> INTERP
    SPLINE2 --> INTERP
    
    INTERP --> RESULT
```

Sources: [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:64-170](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:173-280]()

### Building Splines

The `build` function computes the spline coefficients needed for interpolation:

```python
def build(x_data, y_data, boundary_condition_type=None, 
          left_boundary_value=None, right_boundary_value=None,
          validate_args=False, dtype=None, name=None)
```

This function:
1. Validates inputs if requested
2. Sets up the linear system of equations based on the boundary conditions
3. Solves the tridiagonal system to compute spline coefficients
4. Returns a `SplineParameters` object containing the data and coefficients

Sources: [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:64-170](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:365-492]()

### Interpolating with Splines

The `interpolate` function uses the pre-computed spline coefficients to perform interpolation:

```python
def interpolate(x, spline_data, optimize_for_tpu=False, dtype=None, name=None)
```

This function:
1. Locates the spline segment for each input point
2. Computes the interpolated values using the cubic polynomial formula
3. Handles points outside the data range with constant extrapolation

Sources: [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:173-280]()

## Usage Examples

### Linear Interpolation Example

```python
import tf_quant_finance as tff
import tensorflow as tf

# Define data points
x = [-10, -1, 1, 3, 6, 7, 8, 15, 18, 25, 30, 35]
x_data = [-1, 2, 6, 8, 18, 30.0]
y_data = [10, -1, -5, 7, 9, 20]

# Perform interpolation
result = tff.math.interpolation.linear.interpolate(
    x, x_data, y_data, dtype=tf.float64)
# Expected result: [10, 10, 2.67, -2, -5, 1, 7, 8.4, 9, 15.42, 20, 20]
```

Sources: [tf_quant_finance/math/interpolation/linear/linear_interpolation.py:46-57]()

### Cubic Interpolation Example

```python
import tensorflow as tf
import tf_quant_finance as tff
import numpy as np

# Define data points
x_data = tf.linspace(-5.0, 5.0, num=11)
y_data = 1.0/(1.0 + x_data**2)

# Build spline
spline = tff.math.interpolation.cubic.build_spline(x_data, y_data)

# Interpolate at specific points
x_args = [3.3, 3.4, 3.9]
result = tff.math.interpolation.cubic.interpolate(x_args, spline)
# Expected result: [0.0833737, 0.07881707, 0.06149562]
```

Sources: [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:89-102]()

## Performance Considerations

### Batching

Both linear and cubic interpolation support batching, allowing for efficient processing of multiple interpolation problems simultaneously. The batch dimensions are automatically broadcast between inputs.

### TPU Optimization

Both interpolation methods include an `optimize_for_tpu` parameter that changes the implementation to be more efficient on TPU devices:

```python
result = tff.math.interpolation.linear.interpolate(
    x, x_data, y_data, optimize_for_tpu=True)
```

When enabled, the implementation uses one-hot encoding for index lookups instead of `tf.gather`. This can significantly improve performance on TPUs but may be slower on CPUs.

Sources: [tf_quant_finance/math/interpolation/linear/linear_interpolation.py:83-87](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py:196-200]()

### Automatic Differentiation

Both interpolation methods are compatible with TensorFlow's automatic differentiation, allowing them to be used in optimization contexts where gradients are required.

## Integration with Other Components

Interpolation serves as a foundational building block for many higher-level components in TF Quant Finance:

```mermaid
flowchart TD
    subgraph "Interpolation Methods"
        LI["Linear Interpolation"]
        CI["Cubic Interpolation"]
    end
    
    subgraph "Rate Models"
        YC["Yield Curve Construction"]
        ZC["Zero Curve Building"]
        DC["Discount Curve"]
    end
    
    subgraph "Volatility Models"
        VS["Volatility Surfaces"]
        LV["Local Volatility"]
    end
    
    subgraph "Instrument Pricing"
        IP["Interest Rate Derivatives"]
        EQ["Equity Derivatives"]
    end
    
    LI --> YC
    LI --> VS
    LI --> ZC
    CI --> YC
    CI --> VS
    CI --> LV
    
    YC --> IP
    ZC --> DC
    DC --> IP
    VS --> EQ
    LV --> EQ
```

Sources: [tf_quant_finance/math/interpolation/linear/linear_interpolation.py](), [tf_quant_finance/math/interpolation/cubic/cubic_interpolation.py]()

## Summary

The interpolation functionality in TF Quant Finance provides:

1. **Linear interpolation** for simple, efficient interpolation between points
2. **Cubic spline interpolation** for smoother curves with configurable boundary conditions
3. **Batching support** for efficient processing of multiple interpolation problems
4. **TPU optimization** options for improved performance
5. **Integration** with other TF Quant Finance components

These implementations are designed to be efficient, differentiable, and hardware-accelerated, making them suitable for use in complex quantitative finance applications.

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/math/interpolation/BUILD](tf_quant_finance/math/interpolation/BUILD)
- [tf_quant_finance/math/interpolation/cubic/BUILD](tf_quant_finance/math/interpolation/cubic/BUILD)
- [tf_quant_finance/math/interpolation/interpolation_2d/BUILD](tf_quant_finance/math/interpolation/interpolation_2d/BUILD)
- [tf_quant_finance/math/interpolation/linear/BUILD](tf_quant_finance/math/interpolation/linear/BUILD)
- [tf_quant_finance/math/optimizer/BUILD](tf_quant_finance/math/optimizer/BUILD)
- [tf_quant_finance/math/pde/BUILD](tf_quant_finance/math/pde/BUILD)
- [tf_quant_finance/math/random_ops/halton/BUILD](tf_quant_finance/math/random_ops/halton/BUILD)
- [tf_quant_finance/math/random_ops/sobol/BUILD](tf_quant_finance/math/random_ops/sobol/BUILD)
- [tf_quant_finance/models/legacy/BUILD](tf_quant_finance/models/legacy/BUILD)

</details>



## Purpose and Scope

This document covers the optimization module within TF Quant Finance, which provides numerical optimization algorithms for solving mathematical and financial optimization problems. The module is part of the mathematical utilities in TF Quant Finance and focuses on efficient, vectorized implementations of optimization methods that work with TensorFlow's automatic differentiation system.

For information about interpolation methods, see [Interpolation](#5.2).

## Overview

The optimization module provides a set of optimization algorithms designed to handle quantitative finance optimization problems such as calibration of model parameters, curve fitting, and portfolio optimization. Currently, the module implements the conjugate gradient method, with plans for expansion to other optimization algorithms in the future.

Sources: [tf_quant_finance/math/optimizer/BUILD:1-17]()

## Architecture

The optimization module is part of the mathematical utilities layer in TF Quant Finance, providing essential building blocks for higher-level financial models and applications.

```mermaid
graph TD
    A["TF Quant Finance"]
    B["Mathematical Utilities"]
    C["Optimization Module"]
    D["Conjugate Gradient"]
    
    A --> B
    B --> C
    C --> D
    
    E["Other Math Modules"]
    B --> E
    E --> E1["Interpolation"]
    E --> E2["Random Number Generation"]
    E --> E3["Root Finding"]
    E --> E4["PDE Solvers"]
    
    F["Financial Models Layer"]
    G["Applications Layer"]
    
    A --> F
    A --> G
    
    B -.-> F
    F -.-> G
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

**Diagram: Optimization Module in TF Quant Finance Architecture**

The optimization module interacts with other components of the library:
1. It builds on TensorFlow's core functionality for tensor operations and automatic differentiation
2. It provides optimization capabilities to higher-level components like model calibration
3. It can leverage other mathematical utilities like interpolation or random number generation when needed

Sources: [tf_quant_finance/math/optimizer/BUILD:11-17]()

## Components

### Conjugate Gradient Method

The primary optimization algorithm currently implemented in the module is the conjugate gradient method, which is particularly efficient for solving large-scale linear systems and for optimization problems with positive definite Hessians.

```mermaid
flowchart LR
    A["Problem Definition"] --> B["Initial Guess x0"]
    B --> C["Compute Gradient g0"]
    C --> D["Set Direction p0 = -g0"]
    D --> E["Line Search"]
    E --> F["Update Position xk+1"]
    F --> G["Compute New Gradient gk+1"]
    G --> H["Compute Beta"]
    H --> I["Update Direction pk+1"]
    I --> J{{"Convergence?"}}
    J -->|"No"| E
    J -->|"Yes"| K["Return Solution"]
    
    style A stroke-width:1px
    style K stroke-width:2px
```

**Diagram: Conjugate Gradient Algorithm Flow**

Key features of the conjugate gradient implementation:

- Vectorized implementation for batch processing
- Support for TensorFlow's automatic differentiation
- Configurable line search methods
- Flexible convergence criteria

Sources: [tf_quant_finance/math/optimizer/conjugate_gradient.py]()

## Implementation Details

The conjugate gradient method in TF Quant Finance is implemented in a modular fashion, with support for different variants and configurations.

```mermaid
classDiagram
    class "ConjugateGradientResult" {
        +position: Tensor
        +objective_value: Tensor
        +objective_gradient: Tensor
        +converged: bool
        +num_iterations: int
    }
    
    class "tfp.optimizer.linesearch" {
        +hager_zhang()
        +backtracking()
    }
    
    class "tff.math.optimizer" {
        +conjugate_gradient()
    }
    
    "tff.math.optimizer" --> "ConjugateGradientResult" : returns
    "tff.math.optimizer" --> "tfp.optimizer.linesearch" : uses
```

**Diagram: Conjugate Gradient Implementation Structure**

The main function `conjugate_gradient` takes the following key parameters:

- `value_and_gradients_function`: A callable that computes the objective function value and gradients
- `initial_position`: The starting point for the optimization
- `tolerance`: Convergence criteria based on gradient magnitude
- `max_iterations`: Maximum number of iterations to perform
- `line_search_method`: Method to use for line search (e.g., Hager-Zhang)

The function returns a `ConjugateGradientResult` object containing the optimized position, objective value, gradient, convergence status, and number of iterations performed.

Sources: [tf_quant_finance/math/optimizer/conjugate_gradient.py]()

## Usage Patterns

The optimization module is typically used in the following contexts in quantitative finance:

1. **Model Calibration**: Optimizing model parameters to fit market data
2. **Curve and Surface Fitting**: Optimizing parameters for yield curves or volatility surfaces
3. **Portfolio Optimization**: Finding optimal portfolio weights

### Basic Usage Example

```python
import tensorflow as tf
import tf_quant_finance as tff

# Define an objective function and its gradient
def value_and_gradients_function(x):
  value = tf.reduce_sum(tf.square(x))
  gradients = 2 * x
  return value, gradients

# Set initial position
initial_position = tf.constant([1.0, 2.0, 3.0])

# Call the conjugate gradient optimizer
results = tff.math.optimizer.conjugate_gradient(
    value_and_gradients_function=value_and_gradients_function,
    initial_position=initial_position,
    tolerance=1e-5,
    max_iterations=100)

# Access optimization results
optimal_position = results.position
optimal_value = results.objective_value
```

Sources: [tf_quant_finance/math/optimizer/optimizer_test.py](), [tf_quant_finance/math/optimizer/conjugate_gradient.py]()

## Integration with Other Components

The optimization module integrates with other components of TF Quant Finance to solve complex quantitative finance problems:

```mermaid
graph TD
    A["Optimization Module"] 
    B["Model Calibration"]
    C["Yield Curve Construction"]
    D["Volatility Surface Fitting"]
    
    A -->|"Used in"| B
    A -->|"Used in"| C
    A -->|"Used in"| D
    
    E["Random Number Generation"]
    F["Interpolation"]
    G["Root Finding"]
    
    E -.->|"Supports"| B
    F -.->|"Supports"| C
    G -.->|"Supports"| A
    
    H["Hull-White Model"]
    I["Black-Scholes Model"]
    
    B -->|"Calibrates"| H
    B -->|"Calibrates"| I
    
    style A stroke-width:2px
```

**Diagram: Integration of Optimization with Other TF Quant Finance Components**

The optimization module typically works alongside:

1. **Interpolation methods** (page [5.2](#5.2)) for surface and curve fitting
2. **Random number generation** (page [5.1](#5.1)) for stochastic optimization
3. **Root finding algorithms** for solving systems of equations as part of optimization

Sources: [tf_quant_finance/math/optimizer/BUILD:11-17](), [tf_quant_finance/math/interpolation/BUILD:1-19](), [tf_quant_finance/math/random_ops/halton/BUILD:1-18]()

## Performance Considerations

The optimization implementations in TF Quant Finance are designed for performance, leveraging:

1. **Vectorization**: Operations are batched for parallel processing
2. **GPU/TPU Acceleration**: Implementations are compatible with TensorFlow's accelerated hardware support
3. **XLA Compilation**: Optimized execution paths through XLA compilation
4. **Automatic Differentiation**: Efficient gradient computation using TensorFlow's automatic differentiation

For more detailed information on performance optimization in TF Quant Finance, see [Performance Optimization](#7.3).

Sources: [tf_quant_finance/math/optimizer/conjugate_gradient.py]()

## Future Directions

While the current implementation focuses on the conjugate gradient method, the module is designed to be extensible for additional optimization algorithms in the future, such as:

- L-BFGS (Limited-memory Broyden–Fletcher–Goldfarb–Shanno)
- Trust region methods
- Stochastic gradient descent variants
- Global optimization methods

Each of these would expand the applicability of the optimization module to different classes of quantitative finance problems.

Sources: [tf_quant_finance/math/optimizer/BUILD:11-17]()

---

# Page: Instruments and Pricing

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

# Page: Interest Rate Instruments

# Interest Rate Instruments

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



This page provides a detailed explanation of interest rate instrument modeling in TF Quant Finance, focusing on their implementation, structure, and usage. The library offers a comprehensive set of classes for representing and pricing various interest rate instruments, built on top of the math utilities and curve-building functionality discussed in other sections.

For information about general option pricing, see [Option Pricing](#2), and for details about interest rate models that power these instruments, see [Interest Rate Models](#3).

## Overview of Interest Rate Instruments

Interest rate instruments are financial contracts whose values depend on interest rates. The TF Quant Finance library provides implementations for the most common types of interest rate instruments, including cashflow streams, swaps, bonds, caps/floors, and more, all within the `tf_quant_finance.experimental.instruments` module.

```mermaid
graph TD
    A["Market Data"] --> B["Interest Rate Instruments"]
    C["Rate Models"] --> B
    D["Mathematical Utilities"] --> C
    D --> B
    
    subgraph "Interest Rate Instruments"
        B --> E["Cashflow Streams"]
        B --> F["Interest Rate Swaps"]
        B --> G["Bonds"]
        B --> H["Caps and Floors"]
        B --> I["Swaptions"]
        B --> J["Forward Rate Agreements"]
        B --> K["Futures"]
        
        E --> E1["FixedCashflowStream"]
        E --> E2["FloatingCashflowStream"]
        E --> E3["CMSCashflowStream"]
        
        F --> F1["Fixed-for-Floating"]
        F --> F2["Basis Swap"]
    end
```

Sources: 
- [tf_quant_finance/experimental/instruments/__init__.py:1-76]()
- [tf_quant_finance/experimental/instruments/BUILD:1-327]()

## Core Data Structures

The interest rate instruments implementation relies on several key data structures that represent market data, cashflow specifications, and other parameters.

### Interest Rate Market

The `InterestRateMarket` class encapsulates the market data needed for pricing interest rate instruments:

```mermaid
classDiagram
    class InterestRateMarket {
        +RateCurve reference_curve
        +RateCurve discount_curve
        +RealTensor libor_rate
        +RealTensor swap_rate
        +VolatilityCube volatility_curve
    }
    
    class RateCurve {
        +get_forward_rate()
        +get_discount_factor()
    }
    
    InterestRateMarket --> RateCurve : uses
```

The `reference_curve` is used for computing forward expectations of interest rates, while the `discount_curve` is used for computing present values of future cashflows. The market data can also include spot rates (e.g., LIBOR) and volatilities for pricing instruments with optionality.

Sources:
- [tf_quant_finance/experimental/instruments/rates_common.py:70-84]()

### Coupon Specifications

The library provides data structures for specifying the parameters of fixed and floating-rate coupons:

```mermaid
classDiagram
    class FixedCouponSpecs {
        +PeriodTensor coupon_frequency
        +str currency
        +RealTensor notional
        +RealTensor coupon_rate
        +DayCountConvention daycount_convention
        +BusinessDayConvention businessday_rule
    }
    
    class FloatCouponSpecs {
        +PeriodTensor coupon_frequency
        +PeriodTensor reference_rate_term
        +PeriodTensor reset_frequency
        +str currency
        +RealTensor notional
        +DayCountConvention daycount_convention
        +BusinessDayConvention businessday_rule
        +RealTensor coupon_basis
        +RealTensor coupon_multiplier
    }
    
    class CMSCouponSpecs {
        +PeriodTensor coupon_frequency
        +PeriodTensor tenor
        +FloatCouponSpecs float_leg
        +FixedCouponSpecs fixed_leg
        +RealTensor notional
        +DayCountConvention daycount_convention
        +RealTensor coupon_basis
        +RealTensor coupon_multiplier
        +BusinessDayConvention businessday_rule
    }
```

These specifications define the key parameters of cashflows, such as notional amount, payment frequency, and day count conventions.

Sources:
- [tf_quant_finance/experimental/instruments/rates_common.py:86-162]()

### Enumerations

The library defines several enumerations for specifying calculation parameters:

1. `DayCountConvention`: Specifies how days are counted for interest accrual
   - `ACTUAL_360`: Actual number of days divided by 360
   - `ACTUAL_365`: Actual number of days divided by 365
   - `THIRTY_360_ISDA`: 30/360 day count convention as defined by ISDA

2. `AverageType`: Specifies how rates are averaged
   - `COMPOUNDING`: Compounded rates
   - `ARITHMETIC_AVERAGE`: Arithmetic averaging

3. `RateIndexType`: Specifies the type of interest rate
   - `LIBOR`: LIBOR rates
   - `SWAP`: Swap rates

4. `InterestRateModelType`: Specifies the model used for pricing instruments with optionality
   - `LOGNORMAL_RATE`: Lognormal model for rates
   - `NORMAL_RATE`: Normal model for rates
   - And more sophisticated models for smile-consistent pricing

Sources:
- [tf_quant_finance/experimental/instruments/rates_common.py:25-67]()

## Cashflow Streams

Cashflow streams represent sequences of cash payments over time. TF Quant Finance provides implementations for fixed-rate and floating-rate cashflow streams.

### Cashflow Stream Base Class

The `CashflowStream` base class provides common functionality for generating payment schedules based on start dates, end dates, and payment frequencies.

Sources:
- [tf_quant_finance/experimental/instruments/cashflow_stream.py:21-81]()

### Fixed Cashflow Stream

The `FixedCashflowStream` class represents a batch of fixed-rate cashflows:

```mermaid
classDiagram
    class CashflowStream {
        #_generate_schedule()
    }
    
    class FixedCashflowStream {
        +price(valuation_date, market)
        +payment_dates
        +contract_index
        +daycount_fractions
        +fixed_rate
        +notional
        -_setup()
    }
    
    CashflowStream <|-- FixedCashflowStream
```

Fixed cashflow streams represent classic coupon-bearing structures where payment amounts are determined by a fixed interest rate.

Example usage:
```python
# Create a fixed cashflow stream
fixed_stream = instruments.FixedCashflowStream(
    start_date=dates.convert_to_date_tensor([(2020, 2, 2)]),
    end_date=dates.convert_to_date_tensor([(2023, 2, 2)]),
    coupon_spec=instruments.FixedCouponSpecs(
        coupon_frequency=dates.periods.months(6),
        currency='usd',
        notional=1.e6,
        coupon_rate=0.03134,
        daycount_convention=instruments.DayCountConvention.ACTUAL_365,
        businessday_rule=dates.BusinessDayConvention.NONE
    ),
    dtype=np.float64
)

# Price the stream
price = fixed_stream.price(valuation_date, market)
```

Sources:
- [tf_quant_finance/experimental/instruments/cashflow_stream.py:84-291]()
- [tf_quant_finance/experimental/instruments/cashflow_stream_test.py:33-63]()

### Floating Cashflow Stream

The `FloatingCashflowStream` class represents a batch of cashflows with payments determined by floating interest rates:

```mermaid
classDiagram
    class CashflowStream {
        #_generate_schedule()
    }
    
    class FloatingCashflowStream {
        +price(valuation_date, market)
        +notional
        -_setup()
    }
    
    CashflowStream <|-- FloatingCashflowStream
```

Floating cashflow streams have payment amounts that depend on an underlying interest rate, such as LIBOR, which is observed or fixed at specified dates.

Example usage:
```python
# Create a floating cashflow stream
floating_stream = instruments.FloatingCashflowStream(
    start_date=dates.convert_to_date_tensor([(2020, 2, 2)]),
    end_date=dates.convert_to_date_tensor([(2023, 2, 2)]),
    coupon_spec=instruments.FloatCouponSpecs(
        coupon_frequency=dates.periods.months(3),
        reference_rate_term=dates.periods.months(3),
        reset_frequency=dates.periods.months(3),
        currency='usd',
        notional=1.0,
        businessday_rule=dates.BusinessDayConvention.NONE,
        coupon_basis=0.0,
        coupon_multiplier=1.0,
        daycount_convention=instruments.DayCountConvention.ACTUAL_365
    ),
    dtype=np.float64
)

# Price the stream
price = floating_stream.price(valuation_date, market)
```

Sources:
- [tf_quant_finance/experimental/instruments/cashflow_stream.py:293-532]()
- [tf_quant_finance/experimental/instruments/cashflow_stream_test.py:104-138]()

## Interest Rate Swaps

Interest rate swaps (IRS) are contracts between two parties to exchange cashflows over a period of time. The `InterestRateSwap` class in TF Quant Finance models these instruments.

```mermaid
classDiagram
    class InterestRateSwap {
        +price(valuation_date, market)
        +annuity(valuation_date, market)
        +par_rate(valuation_date, market)
        +term
        +fixed_rate
        +notional
        +is_payer
        -_setup_leg()
        -_annuity()
    }
    
    class FixedCashflowStream {
        +price(valuation_date, market)
    }
    
    class FloatingCashflowStream {
        +price(valuation_date, market)
    }
    
    InterestRateSwap --> FixedCashflowStream : pay_leg or receive_leg
    InterestRateSwap --> FloatingCashflowStream : pay_leg or receive_leg
```

The `InterestRateSwap` class can model:
- Fixed-for-floating swaps, where one party pays a fixed rate while the other pays a floating rate
- Basis swaps, where both parties pay floating rates but with different reference rates or terms

The class supports both single swaps and batches of swaps, allowing efficient pricing of multiple instruments.

Example usage:
```python
# Create a fixed-for-floating interest rate swap
swap = instruments.InterestRateSwap(
    start_date=dates.convert_to_date_tensor([(2020, 2, 8)]),
    maturity_date=dates.convert_to_date_tensor([(2023, 2, 8)]),
    pay_leg=fixed_coupon_spec,  # FixedCouponSpecs instance
    receive_leg=float_coupon_spec,  # FloatCouponSpecs instance
    dtype=np.float64
)

# Price the swap
price = swap.price(valuation_date, market)

# Calculate par rate
par_rate = swap.par_rate(valuation_date, market)
```

The `price` method calculates the present value of the swap, while the `par_rate` method calculates the fixed rate that would make the swap's value zero.

Sources:
- [tf_quant_finance/experimental/instruments/interest_rate_swap.py:23-306]()
- [tf_quant_finance/experimental/instruments/interest_rate_swap_test.py:32-196]()

## Other Interest Rate Instruments

TF Quant Finance includes implementations of several other interest rate instruments:

### Bonds

The `Bond` class represents fixed-coupon bonds, which are debt securities issued by entities to raise capital:

```python
# Create a bond
bond = instruments.Bond(
    start_date=dates.convert_to_date_tensor([(2020, 2, 8)]),
    maturity_date=dates.convert_to_date_tensor([(2023, 2, 8)]),
    coupon_spec=fixed_coupon_spec,
    dtype=np.float64
)
```

### Caps and Floors

The `CapAndFloor` class represents interest rate options that provide protection against rising rates (caps) or falling rates (floors):

```python
# Create a cap
cap = instruments.CapAndFloor(
    start_date=dates.convert_to_date_tensor([(2020, 2, 8)]),
    maturity_date=dates.convert_to_date_tensor([(2023, 2, 8)]),
    strike=0.03,
    caplet_spec=float_coupon_spec,
    is_cap=True,
    dtype=np.float64
)
```

### Swaptions

The `Swaption` class represents options on interest rate swaps, giving the holder the right to enter into a specified swap at a future date:

```python
# Create a swaption
swaption = instruments.Swaption(
    expiry_date=dates.convert_to_date_tensor([(2021, 2, 8)]),
    swap=swap,
    is_payer_swaption=True,
    dtype=np.float64
)
```

### Forward Rate Agreements

The `ForwardRateAgreement` class represents contracts that fix the interest rate for a future period:

```python
# Create a FRA
fra = instruments.ForwardRateAgreement(
    start_date=dates.convert_to_date_tensor([(2020, 8, 8)]),
    maturity_date=dates.convert_to_date_tensor([(2021, 2, 8)]),
    fixed_rate=0.02,
    notional=1.0e6,
    dtype=np.float64
)
```

### Futures

The library provides implementations for futures contracts linked to interest rates:
- `EurodollarFutures`: Futures contracts based on 3-month LIBOR
- `OvernightIndexLinkedFutures`: Futures contracts based on average overnight rates

```python
# Create Eurodollar futures
futures = instruments.EurodollarFutures(
    start_date=dates.convert_to_date_tensor([(2020, 8, 8)]),
    maturity_date=dates.convert_to_date_tensor([(2021, 2, 8)]),
    contract_size=1.0e6,
    dtype=np.float64
)
```

Sources:
- [tf_quant_finance/experimental/instruments/BUILD:187-313]()
- [tf_quant_finance/experimental/instruments/__init__.py:30-74]()

## Example: Building and Pricing a Swap

Here's a complete example of creating and pricing an interest rate swap:

```mermaid
sequenceDiagram
    participant User
    participant InterestRateSwap
    participant FixedCashflowStream 
    participant FloatingCashflowStream
    participant RateCurve
    
    User->>+InterestRateSwap: Create(start_date, maturity_date, pay_leg, receive_leg)
    InterestRateSwap->>+FixedCashflowStream: _setup_leg(pay_leg)
    FixedCashflowStream-->>-InterestRateSwap: fixed_leg
    InterestRateSwap->>+FloatingCashflowStream: _setup_leg(receive_leg)
    FloatingCashflowStream-->>-InterestRateSwap: floating_leg
    InterestRateSwap-->>-User: swap instance
    
    User->>+InterestRateSwap: price(valuation_date, market)
    InterestRateSwap->>+FixedCashflowStream: price(valuation_date, market)
    FixedCashflowStream->>+RateCurve: get_discount_factor(payment_dates)
    RateCurve-->>-FixedCashflowStream: discount_factors
    FixedCashflowStream-->>-InterestRateSwap: pay_cf
    
    InterestRateSwap->>+FloatingCashflowStream: price(valuation_date, market)
    FloatingCashflowStream->>+RateCurve: get_forward_rate(accrual_dates)
    RateCurve-->>-FloatingCashflowStream: forward_rates
    FloatingCashflowStream->>+RateCurve: get_discount_factor(payment_dates)
    RateCurve-->>-FloatingCashflowStream: discount_factors
    FloatingCashflowStream-->>-InterestRateSwap: receive_cf
    
    InterestRateSwap-->>-User: receive_cf - pay_cf
```

The complete code might look like:

```python
import numpy as np
import tensorflow as tf
import tf_quant_finance as tff

# Create dates
dates = tff.datetime
start_date = dates.convert_to_date_tensor([(2020, 2, 8)])
maturity_date = dates.convert_to_date_tensor([(2023, 2, 8)])
valuation_date = dates.convert_to_date_tensor([(2020, 2, 8)])

# Create coupon specifications
period_3m = dates.periods.months(3)
period_6m = dates.periods.months(6)
instruments = tff.experimental.instruments

fix_spec = instruments.FixedCouponSpecs(
    coupon_frequency=period_6m, 
    currency='usd',
    notional=1.0, 
    coupon_rate=0.03134,
    daycount_convention=instruments.DayCountConvention.ACTUAL_365,
    businessday_rule=dates.BusinessDayConvention.NONE
)

flt_spec = instruments.FloatCouponSpecs(
    coupon_frequency=period_3m, 
    reference_rate_term=period_3m,
    reset_frequency=period_3m, 
    currency='usd', 
    notional=1.0,
    businessday_rule=dates.BusinessDayConvention.NONE,
    coupon_basis=0.0, 
    coupon_multiplier=1.0,
    daycount_convention=instruments.DayCountConvention.ACTUAL_365
)

# Create the swap
swap = instruments.InterestRateSwap(
    start_date, 
    maturity_date,
    pay_leg=fix_spec,
    receive_leg=flt_spec,
    dtype=np.float64
)

# Create market data
curve_dates = valuation_date + dates.periods.years([1, 2, 3, 5, 7, 10, 30])
curve_rates = np.array([
    0.02834814, 0.03077457, 0.03113739, 0.03130794, 0.03160892,
    0.03213901, 0.03257991
], dtype=np.float64)

reference_curve = instruments.RateCurve(
    curve_dates,
    curve_rates,
    valuation_date=valuation_date,
    dtype=np.float64
)

market = instruments.InterestRateMarket(
    reference_curve=reference_curve, 
    discount_curve=reference_curve
)

# Price the swap
price = swap.price(valuation_date, market)

# Get the par rate
par_rate = swap.par_rate(valuation_date, market)
```

Sources:
- [tf_quant_finance/experimental/instruments/interest_rate_swap.py:54-149]()
- [tf_quant_finance/experimental/instruments/interest_rate_swap_test.py:50-73]()

## Summary

The interest rate instruments module in TF Quant Finance provides a comprehensive set of classes for modeling and pricing various interest rate derivatives. The key components include:

1. Data structures for market data and cashflow specifications
2. Implementations of cashflow streams (fixed and floating)
3. Interest rate swap implementation with support for pricing and par rate calculation
4. Other instruments like bonds, caps/floors, swaptions, FRAs, and futures

All instruments follow a consistent API pattern, making it easy to use them for various financial modeling tasks. The implementation leverages TensorFlow's capabilities for efficient computation and automatic differentiation, enabling both pricing and risk management applications.

Sources:
- [tf_quant_finance/experimental/instruments/__init__.py:1-76]()
- [tf_quant_finance/experimental/instruments/BUILD:1-327]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/examples/README.md](tf_quant_finance/examples/README.md)
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb](tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb](tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb](tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb](tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb)

</details>



This page provides an overview of the examples and tutorials available in TF Quant Finance, designed to help users learn how to effectively use the library for various quantitative finance applications. These resources range from introductory TensorFlow training materials to advanced financial modeling examples that demonstrate the capabilities of the library's components.

## Overview of Available Resources

TF Quant Finance offers a collection of Jupyter notebooks that serve as both educational materials and practical demonstrations of the library's functionality. These notebooks are designed to be run in Google Colab, which provides free access to GPU resources for faster execution of computationally intensive financial models.

```mermaid
graph LR
    A["TF Quant Finance\nExamples & Tutorials"] --> B["TensorFlow\nTraining"]
    A --> C["Option Pricing\nExamples"]
    A --> D["Numerical Methods\nExamples"]
    A --> E["Performance\nOptimization"]
    
    B --> B1["Basics"]
    B --> B2["Debugging &\nControl Flow"]
    B --> B3["Advanced Tensor\nManipulation"]
    
    C --> C1["Black-Scholes\nPricing & Implied Vol"]
    C --> C2["American Option\nPricing"]
    
    D --> D1["Monte Carlo\nEuler Scheme"]
    D --> D2["Root Search"]
    D --> D3["Optimization"]
    
    E --> E1["Vectorization"]
    E --> E2["XLA Compilation"]
```

Sources: [tf_quant_finance/examples/README.md:12-21]()

## TensorFlow Training

For users new to TensorFlow, the library provides a self-study introduction series that covers the fundamentals needed to work effectively with TF Quant Finance:

1. **Introduction to TensorFlow Part 1 - Basics**: Covers core TensorFlow concepts including tensors, shapes, operations, and execution modes.

2. **Introduction to TensorFlow Part 2 - Debugging and Control Flow**: Explains debugging techniques, control flow operations, and advanced TensorFlow features.

3. **Introduction to TensorFlow Part 3 - Advanced Tensor Manipulation**: Demonstrates methods for manipulating tensors, including gather/scatter operations, sparse tensors, and functional operators.

These tutorials lay the groundwork for understanding how to implement and optimize quantitative finance models in TensorFlow.

Sources: [tf_quant_finance/examples/README.md:22-30](), [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb:89-97](), [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb:116-126](), [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb:87-104]()

## Option Pricing Examples

The library includes several examples that demonstrate option pricing techniques:

### Black-Scholes Price and Implied Vol

This example shows how to price vanilla options in the Black-Scholes framework and calculate implied volatility. It demonstrates:
- The semantics of the Black-Scholes interface in TF Quant Finance
- Batched computation for pricing multiple options simultaneously
- Implied volatility calculation from market prices
- Visualization of the convergence region for implied volatility calculation

Sources: [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:120-135](), [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:207-208]()

### American Option Pricing

This notebook demonstrates American option pricing under the Black-Scholes model using the library's PDE solvers. Key features include:
- Setting up the finite difference scheme for solving the Black-Scholes PDE
- Handling the early exercise feature of American options
- Batching multiple option pricing problems
- Performance benchmarks comparing CPU and GPU execution

Sources: [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:141-153](), [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:258-273]()

```mermaid
flowchart TB
    subgraph "Option Pricing Workflow"
        direction TB
        A["Define Model\nParameters"] --> B["Set Up\nPDE Coefficients"]
        B --> C["Define Boundary\nConditions"]
        C --> D["Create Value\nTransform Function"]
        D --> E["Solve PDE\nBackward in Time"]
        E --> F["Option Prices"]
    end

    subgraph "Batching Capabilities"
        direction TB
        G["Multiple Strikes"] --> J["Parallel Option\nPricing"]
        H["Multiple Volatilities"] --> J
        I["Multiple Expiries"] --> J
    end
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:283-377]()

## Monte Carlo Simulation

The Monte Carlo Euler Scheme example demonstrates diffusion process simulation for option pricing:

```mermaid
flowchart LR
    A["Define Diffusion\nProcess"] --> B["Specify Drift &\nVolatility Functions"]
    B --> C["Set Up GenericItoProcess\nClass"]
    C --> D["Sample Paths\nUsing Euler Scheme"]
    D --> E["Calculate Option\nPayoffs"]
    E --> F["Apply Discounting\nfor Present Value"]
    F --> G["Option Price"]
```

This notebook covers:
- Setting up a diffusion process (stochastic differential equation) for financial modeling
- Implementing drift and volatility functions
- Using the GenericItoProcess class to sample paths
- Calculating European option prices from the simulated paths
- Performance comparisons between CPU and GPU implementation
- Acceleration using XLA compilation

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:159-167](), [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:200-210](), [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:330-341]()

## Numerical Methods

TF Quant Finance provides examples of various numerical methods commonly used in quantitative finance:

### Root Finding

The Root Search notebook demonstrates how to use Brent's method for root finding, with applications to:
- Finding the risk-free rate for an interest rate swap
- Performance comparison between CPU and GPU implementation
- Acceleration using XLA compilation

Sources: [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb:109-113](), [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb:196-198]()

### Optimization

The Optimization example showcases unconstrained numerical optimization techniques:
- Using the Conjugate Gradient method to find function minima
- Leveraging automatic differentiation for gradient calculation
- Control of convergence criteria and tolerance parameters
- Performance considerations

Sources: [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb:45-51](), [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb:140-152](), [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb:207-218]()

## Performance Optimization

The Vectorization and XLA compilation notebook provides insights into performance optimization techniques for quantitative finance applications:

```mermaid
flowchart LR
    subgraph "Performance Optimization Approaches"
        A["Baseline\nSequential Computation"] -->|"Improvement"| B["Batched\nComputation"]
        B -->|"Improvement"| C["Vectorized\nComputation"]
        C -->|"Acceleration"| D["XLA\nCompilation"]
    end
```

This example demonstrates:
- Sequential pricing of options one-by-one (baseline)
- Batched computation to price multiple options simultaneously
- Vectorized implementation for further performance improvements
- XLA (Accelerated Linear Algebra) compilation for maximum performance
- Benchmarks comparing the different approaches on both CPU and GPU

The notebook uses American option pricing with binomial trees as a practical example to illustrate these techniques.

Sources: [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:84-99](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:176-181](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:322-327]()

## How to Run the Examples

All examples are provided as Jupyter notebooks that can be run directly in Google Colab by following the "Run in Google Colab" link provided with each notebook. To ensure optimal performance, it's recommended to connect to a GPU runtime in Colab (Runtime -> Change runtime type -> Choose GPU in Hardware accelerator section).

For users who want to experiment with custom VM instances and the latest GPU accelerators, these examples can also be run on AI Platform Notebooks.

Sources: [tf_quant_finance/examples/README.md:5-10]()

## Table of Available Examples

| Example | Description | Key Features |
|---------|-------------|--------------|
| [American Option pricing under Black-Scholes](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb) | Prices American options using PDE solvers | PDE solution, early exercise, batching |
| [Monte Carlo via Euler Scheme](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb) | Demonstrates path simulation using Euler scheme | Diffusion processes, path generation, GPU acceleration |
| [Black Scholes: Price and Implied Vol](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb) | Shows options pricing and implied vol calculation | Pricing, implied vol, convergence visualization |
| [Forward and Backward mode gradients](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Forward_Backward_Diff.ipynb) | Demonstrates differentiation techniques | Gradient calculation, sensitivity analysis |
| [Root search using Brent's method](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb) | Shows root finding techniques | Brent's method, performance optimization |
| [Optimization](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb) | Demonstrates numerical optimization | Conjugate gradient, automatic differentiation |
| [Swap Curve Fitting](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Swap_Curve_Fitting.ipynb) | Shows curve construction techniques | Yield curve building, rate interpolation |
| [Vectorization and XLA compilation](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb) | Performance optimization techniques | Batching, vectorization, XLA compilation |

Sources: [tf_quant_finance/examples/README.md:14-21]()

---

# Page: Option Pricing Examples

# Option Pricing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/examples/README.md](tf_quant_finance/examples/README.md)
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb](tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb](tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb](tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb](tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb)

</details>



This document provides practical examples of how to use TF Quant Finance for option pricing tasks. It demonstrates various option pricing methodologies available in the library, including Black-Scholes pricing, American option pricing, and Monte Carlo simulation. The focus is on showing how to implement these methods effectively using TensorFlow's capabilities for performance optimization.

For more detailed information about specific option pricing models, see [Black-Scholes Model](#2.1) and [American Option Pricing](#2.2). For information about Monte Carlo simulation techniques, see [Monte Carlo Simulation Examples](#7.2).

## Overview of Option Pricing Methods

TF Quant Finance provides several approaches to option pricing, each with its own advantages and appropriate use cases.

```mermaid
graph TD
    A["Option Pricing in TF Quant Finance"] --> B["Black-Scholes Model"]
    A --> C["Binomial Tree Methods"]
    A --> D["Monte Carlo Methods"]
    
    B --> B1["tff.black_scholes.option_price()"]
    B --> B2["tff.black_scholes.implied_vol()"]
    C --> C1["tff.black_scholes.option_price_binomial()"]
    D --> D1["tff.models.GenericItoProcess"]
    D1 --> D2["sample_paths()"]
    
    B1 --> E["European Options"]
    C1 --> F["American Options"]
    D2 --> G["Path-dependent Options"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources:
- [tf_quant_finance/examples/README.md:14-16]()
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:97-150]()
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:200-380]()
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:160-260]()

## Black-Scholes Option Pricing

The Black-Scholes model is a closed-form solution for European option pricing. TF Quant Finance provides efficient implementations for both pricing and implied volatility calculation.

### Pricing European Options

To price European options using the Black-Scholes model:

```mermaid
flowchart TD
    A["Define Parameters"] --> B["Call option_price Function"]
    B --> C["Process Results"]
    
    A1["spots\nstrikes\nexpiries\nvolatilities"] --> A
    A2["discount_rates\nis_call_options"] --> A
    
    B --> B1["Forward-based Computation"]
    B1 --> B2["Batch Processing"]
    
    C --> C1["Option Prices"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
```

Example code:

```python
# Calculate discount factors
rate = 0.05
expiries = np.array([0.5, 1.0, 2.0, 1.3])
discount_factors = np.exp(-rate * expiries)

# Asset values
spots = np.array([0.9, 1.0, 1.1, 0.9])
forwards = spots / discount_factors
strikes = np.array([1.0, 2.0, 1.0, 0.5])

# Option types
is_call_options = np.array([True, True, False, False])
volatilities = np.array([0.7, 1.1, 2.0, 0.5])

# Calculate prices
prices = option_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    discount_factors=discount_factors,
    is_call_options=is_call_options)
```

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:150-198]()

### Calculating Implied Volatility

TF Quant Finance can also compute implied volatilities from market prices:

```python
# Initial positions for finding implied vol
initial_volatilities = np.array([2.0, 0.5, 2.0, 0.5])
is_call_options = np.array([True, True, False, False])

# Find the implied vols
implied_vols = implied_vol(
    prices=prices,
    strikes=strikes,
    expiries=expiries,
    forwards=forwards,
    discount_factors=discount_factors,
    is_call_options=is_call_options,
    initial_volatilities=initial_volatilities,
    validate_args=True,
    tolerance=1e-9,
    max_iterations=200)
```

The `implied_vol` function uses a root-finding method to determine the volatility that would produce the given market price. By default, the function uses an adaptive initial guess based on the Radiocic-Polya approximation.

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:230-266]()
- [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb:196-246]()

## American Option Pricing with Binomial Trees

American options differ from European options in that they can be exercised before expiration. TF Quant Finance uses a binomial tree method to price these options.

### Basic Implementation

```mermaid
graph TD
    A["Define Parameters"] --> B["Call option_price_binomial"]
    B --> C["Process Results"]
    
    A1["spots\nstrikes\nexpiries"] --> A
    A2["volatilities\ndiscount_rates"] --> A
    A3["is_call_options\nis_american=True"] --> A
    
    B --> B1["Construct Binomial Tree"]
    B1 --> B2["Backward Induction"]
    B2 --> B3["Early Exercise Check"]
    
    C --> C1["American Option Prices"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style B1 fill:#f9f9f9,stroke:#333
    style B2 fill:#f9f9f9,stroke:#333
    style B3 fill:#f9f9f9,stroke:#333
```

Here's how to use the binomial tree approach to price American options:

```python
# Define option parameters
dtype = tf.float64
spots = tf.constant(110.0, dtype=dtype)
strikes = tf.constant(100.0, dtype=dtype)
expiry = tf.constant(1.0, dtype=dtype)
discount_rate = tf.constant(0.03, dtype=dtype)
volatility = tf.constant(0.2, dtype=dtype)
is_call_option = tf.constant(True, dtype=tf.bool)

# Price the American option
price = tff.black_scholes.option_price_binomial(
    volatilities=volatility,
    strikes=strikes,
    expiries=expiry,
    spots=spots,
    discount_rates=discount_rate,
    is_call_options=is_call_option,
    is_american=True,
    dtype=dtype)
```

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:275-391]()

### Batched Computation

One of the advantages of TF Quant Finance is the ability to efficiently price multiple options in a single batch:

```python
# Generate multiple options
num_options = 10
spots = 110 + tf.random.uniform(shape=[num_options, 1], dtype=dtype)
volatility = tf.random.uniform(shape=(num_options, 1), dtype=dtype) * 0.1 + 0.3
risk_free_rate = tf.constant(np.random.rand(num_options, 1) * 0.05, dtype)
strike = tf.constant(np.random.rand(num_options, 1) * 100 + 50, dtype)

# Price all options in one batch
prices = tff.black_scholes.option_price_binomial(
    volatilities=volatility,
    strikes=strike,
    expiries=expiry,
    spots=spots,
    discount_rates=risk_free_rate,
    is_call_options=is_call_option,
    is_american=True,
    dtype=dtype)
```

This batched computation dramatically improves performance compared to pricing options individually.

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:410-450]()
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:184-215]()

## Monte Carlo Option Pricing

Monte Carlo simulation is particularly valuable for pricing complex options where closed-form solutions are not available.

### Setting Up the Simulation

```mermaid
flowchart TD
    A["Define Option Parameters"] --> B["Define Process Parameters"]
    B --> C["Create Process Instance"]
    C --> D["Generate Paths"]
    D --> E["Calculate Option Payoffs"]
    E --> F["Discount and Average"]
    
    A1["Spots\nStrikes\nExpiries"] --> A
    B1["Drift Function\nVolatility Function"] --> B
    C1["GenericItoProcess"] --> C
    D1["sample_paths()"] --> D
    E1["max(spots - strikes, 0)"] --> E
    F1["discount_factors * mean(payoffs)"] --> F
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Setting up a Monte Carlo simulation for option pricing involves:

1. Defining the stochastic process
2. Generating sample paths
3. Calculating payoffs
4. Applying discounting

Example implementation:

```python
def price_eu_options(strikes, spot, sigma):
    # Define drift and volatility functions
    def drift_fn(t, x):
        del t, x
        return rate - 0.5 * sigma**2
    
    def vol_fn(t, x):
        del t, x
        return tf.reshape(sigma, [1, 1])
    
    # Use GenericItoProcess to set up the process
    process = tff.models.GenericItoProcess(
        dim=1,
        drift_fn=drift_fn,
        volatility_fn=vol_fn,
        dtype=dtype)
    
    log_spot = tf.math.log(tf.reduce_mean(spot))
    paths = process.sample_paths(
        expiries, 
        num_samples=num_samples,
        initial_state=log_spot,
        random_type=tff.math.random.RandomType.PSEUDO_ANTITHETIC,
        time_step=dt)
    
    # Calculate option prices
    prices = (tf.exp(-tf.expand_dims(rate * expiries, axis=-1))
              * tf.reduce_mean(tf.nn.relu(tf.math.exp(paths) - strikes), 0))
    return prices
```

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:220-278]()

### Performance Optimization

TF Quant Finance supports several performance optimizations for Monte Carlo simulations:

1. **Vectorization**: Processing multiple options in parallel
2. **XLA Compilation**: Using the XLA compiler to optimize computation
3. **GPU Acceleration**: Leveraging GPU hardware for faster simulation

Example of using XLA compilation:

```python
# Define the pricing function
price_eu_options = tf.function(set_up_pricer(expiries), jit_compile=True)

# Price options with XLA compilation on CPU
with tf.device('/cpu:0'):
    prices = price_eu_options_xla(strikes, spot, sigma)
```

XLA compilation can provide significant performance improvements, especially for computationally intensive Monte Carlo simulations.

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:343-398]()
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:250-280]()

## Performance Comparison

The following table illustrates typical performance gains from different optimization techniques:

| Method | Relative Speed | Notes |
|--------|---------------|-------|
| Sequential (one-by-one) | 1x | Baseline performance |
| Batched computation | 10-100x | Processing multiple options together |
| XLA compilation (CPU) | 5-10x | Additional speedup from XLA |
| GPU acceleration | 10-1000x | Depends on hardware and problem size |

For the best performance, combine batched computation with XLA compilation and GPU acceleration when available.

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:300-398]()
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:330-398]()

## Practical Example: Pricing Options with Different Methods

Here's a complete example that demonstrates pricing options using both Black-Scholes and Monte Carlo methods:

```python
import tensorflow as tf
import tf_quant_finance as tff
import numpy as np

# Set up parameters
dtype = tf.float64
spots = tf.constant([100.0, 110.0, 120.0], dtype=dtype)
strikes = tf.constant([100.0, 110.0, 120.0], dtype=dtype)
expiries = tf.constant([1.0, 1.0, 1.0], dtype=dtype)
rates = tf.constant([0.03, 0.03, 0.03], dtype=dtype)
volatilities = tf.constant([0.2, 0.2, 0.2], dtype=dtype)
is_call_options = tf.constant([True, True, True])

# Black-Scholes pricing
bs_prices = tff.black_scholes.option_price(
    volatilities=volatilities,
    strikes=strikes,
    expiries=expiries,
    spots=spots,
    discount_rates=rates,
    is_call_options=is_call_options,
    dtype=dtype)

# Monte Carlo pricing setup
num_samples = 50000
dt = 0.01

def mc_price_options():
    # Create the process
    def drift_fn(t, x):
        return tf.expand_dims(rates, -1) - 0.5 * tf.expand_dims(volatilities, -1)**2
    
    def vol_fn(t, x):
        return tf.expand_dims(volatilities, -1)
    
    process = tff.models.GenericItoProcess(
        dim=1,
        drift_fn=drift_fn,
        volatility_fn=vol_fn,
        dtype=dtype)
    
    # Generate paths
    log_spots = tf.math.log(spots)
    paths = process.sample_paths(
        expiries,
        num_samples=num_samples,
        initial_state=log_spots,
        time_step=dt)
    
    # Calculate payoffs
    spot_at_maturity = tf.math.exp(paths[:, -1, :])
    payoffs = tf.maximum(spot_at_maturity - strikes, 0.0)
    
    # Discount and average
    discount_factors = tf.math.exp(-rates * expiries)
    mc_prices = discount_factors * tf.reduce_mean(payoffs, axis=0)
    
    return mc_prices

# Apply XLA compilation
mc_price_options_jit = tf.function(mc_price_options, jit_compile=True)
mc_prices = mc_price_options_jit()

# Compare results
print("Black-Scholes prices:", bs_prices.numpy())
print("Monte Carlo prices:", mc_prices.numpy())
```

Sources:
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:200-350]()
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:150-200]()

## Conclusion

TF Quant Finance provides powerful tools for option pricing that leverage TensorFlow's computational capabilities. By using batched computation, XLA compilation, and GPU acceleration, you can achieve significant performance improvements over traditional implementations.

The examples covered in this document demonstrate how to:

1. Price European options using the Black-Scholes model
2. Calculate implied volatilities from market prices
3. Price American options using binomial trees
4. Implement Monte Carlo simulations for option pricing
5. Optimize performance using various TensorFlow techniques

These techniques can be extended to more complex derivatives and pricing models.

---

# Page: Monte Carlo Simulation Examples

# Monte Carlo Simulation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/examples/README.md](tf_quant_finance/examples/README.md)
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb](tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb](tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb](tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb](tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb)

</details>



This document provides practical examples of using Monte Carlo simulations with TF Quant Finance for pricing financial derivatives and simulating stochastic processes. We'll explore how to implement Monte Carlo methods using the Euler scheme, examine performance optimization techniques like vectorization and XLA compilation, and demonstrate how to leverage GPUs for accelerated computation.

For information about option pricing with Black-Scholes models, see [Option Pricing Examples](#7.1).

## Overview of Monte Carlo Simulation in Finance

Monte Carlo simulation is a widely used technique in finance for pricing derivatives and estimating risk metrics. At its core, Monte Carlo methods involve simulating many possible paths of underlying assets and then calculating the average outcome to estimate the expected value of a derivative.

In the context of quantitative finance, Monte Carlo simulations typically involve:

1. Simulating stochastic processes (most commonly using stochastic differential equations)
2. Generating multiple random paths
3. Calculating the derivative payoff for each path
4. Averaging the discounted payoffs to estimate the price

TF Quant Finance provides efficient tools for implementing Monte Carlo simulations with the added benefits of:
- Automatic differentiation for computing greeks
- GPU acceleration for faster computation
- Vectorized operations for processing multiple simulations simultaneously

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:140-166]()

## Mathematical Background

Monte Carlo simulation in finance typically involves solving stochastic differential equations (SDEs) of the form:

$$dS_i = a_i(t, S) dt + \sum_{j=1}^n S_{ij} (t, S) dW_j,\ i \in \{1,.., n\},$$

where $n$ is the dimensionality of the diffusion, $\{W_j\}_{j=1}^n$ is $n$-dimensional Brownian motion, $a_i(t, S)$ is the instantaneous drift rate, and $S_{ij}(t)$ is the volatility matrix.

The Euler scheme is a common numerical method for approximating solutions to these SDEs. For a time interval $[0, T]$ divided into $N$ steps, the Euler discretization is:

$$S(t_{i+1}) \approx S(t_i) + a(t_i, S(t_i))Δt + b(t_i, S(t_i))ΔW_i$$

where $ΔW_i$ represents the Brownian motion increment.

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:159-166]()

## Simulation Architecture

```mermaid
flowchart TD
    A["Stochastic Process Definition"] --> B{"Process Type"}
    B -->|"Generic"| C["GenericItoProcess"]
    B -->|"Hull-White"| D["HullWhiteModel1F"]
    B -->|"HJM"| E["QuasiGaussianHJM"]
    B -->|"Local Vol"| F["LocalVolatilityModel"]
    
    C --> G["sample_paths()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["euler_sampling.sample()"]
    
    H --> I["Generate Paths"]
    
    I --> J["Payoff Calculation"]
    J --> K["Price Estimation"]
    
    subgraph "Process Parameters"
        L["drift_fn"] -.-> A
        M["volatility_fn"] -.-> A
        N["correlation_matrix"] -.-> A
    end
    
    subgraph "Sampling Parameters"
        O["num_samples"] -.-> G
        P["times"] -.-> G
        Q["time_step"] -.-> G
        R["random_type"] -.-> G
    end
```

TF Quant Finance provides a flexible architecture for implementing Monte Carlo simulations. The core component is the `GenericItoProcess` class, which allows for simulating general stochastic processes. More specialized models like Hull-White and Heath-Jarrow-Morton are also available.

The Monte Carlo simulation flow typically follows these steps:
1. Define the stochastic process by specifying drift and volatility functions
2. Create an instance of `GenericItoProcess` or a specialized model class
3. Generate sample paths using `sample_paths()` method
4. Calculate payoffs based on the simulated paths
5. Estimate the price by averaging discounted payoffs

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:194-279]()

## European Option Pricing Example

Below is a practical example of pricing European call options using Monte Carlo simulation with the Euler scheme.

```mermaid
flowchart LR
    A["Define Process Parameters"] --> B["Create GenericItoProcess"]
    B --> C["Generate Sample Paths"]
    C --> D["Calculate Payoffs"]
    D --> E["Discount and Average"]
    E --> F["Final Price"]

    subgraph "Process Definition"
        G["drift_fn = rate - 0.5 * sigma**2"] -.-> A
        H["volatility_fn = sigma"] -.-> A
    end

    subgraph "Monte Carlo Parameters"
        I["num_samples = 200000"] -.-> C
        J["num_timesteps = 100"] -.-> C
        K["random_type = PSEUDO_ANTITHETIC"] -.-> C
    end

    subgraph "Pricing Components"
        L["paths = tf.math.exp(paths)"] -.-> D
        M["tf.nn.relu(paths - strikes)"] -.-> D
        N["tf.exp(-rate * expiries) * mean"] -.-> E
    end
```

### Code Structure

Let's examine the key components of European option pricing with Monte Carlo simulation:

1. **Parameter setup**:
   - Asset parameters: spot price, strike, risk-free rate, volatility
   - Simulation parameters: number of samples, time steps, expiry
   
2. **Process definition**:
   - Define drift and volatility functions for the stochastic process
   - Create a `GenericItoProcess` with these functions

3. **Path generation**:
   - Use the `sample_paths` method to generate random paths
   - Specify random number generator (e.g., pseudo-random, quasi-random, antithetic)
   
4. **Price calculation**:
   - Calculate payoff for each path
   - Discount to present value
   - Average to get final price

The code setup follows this structure:

```python
def price_eu_options(strikes, spot, sigma):
    # Define drift and volatility functions
    def drift_fn(t, x):
        del t, x
        return rate - 0.5 * sigma**2
    def vol_fn(t, x):
        del t, x
        return tf.reshape(sigma, [1, 1])
        
    # Create process
    process = tff.models.GenericItoProcess(
        dim=1,
        drift_fn=drift_fn,
        volatility_fn=vol_fn,
        dtype=dtype)
        
    # Generate paths
    paths = process.sample_paths(
        expiries, num_samples=num_samples,
        initial_state=log_spot, 
        random_type=tff.math.random.RandomType.PSEUDO_ANTITHETIC,
        time_step=dt)
        
    # Calculate price
    prices = (tf.exp(-tf.expand_dims(rate * expiries, axis=-1))
              * tf.reduce_mean(tf.nn.relu(tf.math.exp(paths) - strikes), 0))
    return prices
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:219-278]()

## Performance Optimization

Monte Carlo simulations are computationally intensive, especially with a large number of paths. TF Quant Finance offers several optimization techniques:

### 1. Vectorization

Instead of simulating one option at a time, you can price multiple options simultaneously by vectorizing the operations:

```python
# Pricing multiple options with different strikes
strikes = tf.constant([600, 650, 680], dtype=dtype)
prices = price_eu_options(strikes, spot, sigma)
```

This leverages TensorFlow's efficient batch operations to accelerate computation.

### 2. XLA Compilation

XLA (Accelerated Linear Algebra) is a domain-specific compiler for linear algebra that optimizes TensorFlow computations. You can enable XLA compilation to improve performance:

```python
# Enable XLA compilation
price_eu_options_xla = tf.function(price_eu_options, jit_compile=True)
```

XLA compilation significantly reduces the overhead of the TensorFlow graph by fusing operations, resulting in faster execution.

### 3. GPU Acceleration

Monte Carlo simulations are highly parallelizable, making them well-suited for GPU acceleration:

```python
# Run on GPU
with tf.device('/gpu:0'):
    prices = price_eu_options(strikes, spot, sigma)
```

The performance comparison below shows the advantage of using GPU acceleration with XLA compilation:

| Configuration             | Time (ms) |
|---------------------------|-----------|
| CPU (no XLA)              | 2,161     |
| CPU (with XLA)            | 715       |
| GPU (no XLA)              | 6,660     |
| GPU (with XLA)            | 328       |

Note: For this specific example, the GPU without XLA is slower than CPU due to the overhead of transferring data between CPU and GPU, but when combined with XLA, the GPU provides the best performance.

Sources: 
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:302-399]()
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:93-115]()

## Code Implementation Details

Let's look at a more detailed breakdown of the Monte Carlo simulation implementation:

### Initializing Process Parameters

```python
# Set up parameters
dtype = np.float64
num_samples = 200000
num_timesteps = 100
expiries = [1.0] 
dt = 1. / num_timesteps
rate = tf.constant(0.03, dtype=dtype)
sigma = tf.constant(0.1, dtype=dtype)
spot = tf.constant(700, dtype=dtype)
strikes = tf.constant([600, 650, 680], dtype=dtype)
```

### Process Definition

```python
# Define stochastic process
def drift_fn(t, x):
    del t, x
    return rate - 0.5 * sigma**2
    
def vol_fn(t, x):
    del t, x
    return tf.reshape(sigma, [1, 1])
    
process = tff.models.GenericItoProcess(
    dim=1,
    drift_fn=drift_fn,
    volatility_fn=vol_fn,
    dtype=dtype)
```

### Path Generation

```python
# Sample paths
log_spot = tf.math.log(spot)
paths = process.sample_paths(
    expiries, 
    num_samples=num_samples,
    initial_state=log_spot, 
    random_type=tff.math.random.RandomType.PSEUDO_ANTITHETIC,
    time_step=dt)
```

### Price Calculation

```python
# Calculate option prices
prices = (tf.exp(-tf.expand_dims(rate * expiries, axis=-1))
          * tf.reduce_mean(tf.nn.relu(tf.math.exp(paths) - strikes), 0))
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:219-278]()

## Advanced Techniques

### Using Different Random Number Generators

TF Quant Finance provides various random number generators:

```python
# Available random types
random_types = [
    tff.math.random.RandomType.PSEUDO,           # Standard pseudo-random
    tff.math.random.RandomType.PSEUDO_ANTITHETIC, # Antithetic variables
    tff.math.random.RandomType.SOBOL,            # Sobol low-discrepancy sequence
    tff.math.random.RandomType.HALTON            # Halton low-discrepancy sequence
]
```

### Watch Parameters for Automatic Differentiation

To calculate sensitivities (e.g., delta, vega), you can use automatic differentiation:

```python
# Enable watching parameters for gradient calculation
paths = process.sample_paths(
    expiries, 
    num_samples=num_samples,
    initial_state=log_spot, 
    watch_params=[sigma],  # Watch sigma for vega calculation
    random_type=tff.math.random.RandomType.PSEUDO_ANTITHETIC,
    time_step=dt)
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:245-270]()

## Best Practices and Tips

1. **Sample Size**: Use a sufficiently large number of paths (e.g., 100,000+) for accurate pricing. For calculating greeks (sensitivities), you may need even more samples.

2. **Time Steps**: Balance between accuracy and speed. More time steps provide better accuracy but slower computation. For simple dynamics like Black-Scholes, 50-100 steps are often sufficient.

3. **Random Generators**: Use low-discrepancy sequences (Sobol, Halton) for faster convergence, especially for higher-dimensional problems.

4. **Variance Reduction**: Apply variance reduction techniques like antithetic variates to improve accuracy with fewer samples.

5. **Precision**: Use `tf.float64` for financial calculations to maintain numerical stability, especially for longer-dated options.

6. **Performance Optimization**:
   - For single options or small batches, CPU with XLA often performs well
   - For large batches, GPU with XLA typically provides the best performance
   - Always benchmark your specific use case as performance characteristics vary

7. **Memory Management**: For extremely large simulations, consider using smaller batches or streaming approaches to avoid memory issues.

Sources: 
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:302-399]()
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:182-225]()

## Comparison with Other Libraries

TF Quant Finance Monte Carlo implementation offers several advantages over more traditional libraries like QuantLib:

| Feature | TF Quant Finance | QuantLib |
|---------|------------------|----------|
| Performance | 0.7s (CPU+XLA) / 0.3s (GPU+XLA) | 11.3s |
| Auto differentiation | Yes | No |
| GPU acceleration | Yes | No |
| Vectorization | Yes | Limited |
| Parallelization | Automatic | Manual |

*Note: Performance measurements based on pricing a European option with 200,000 paths and 100 time steps.

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:440-495]()

## Conclusion

Monte Carlo simulation in TF Quant Finance provides a powerful, flexible framework for pricing financial derivatives and simulating stochastic processes. By leveraging TensorFlow's automatic differentiation, vectorization capabilities, and hardware acceleration, you can implement efficient simulations that scale well with problem complexity.

The examples in this guide demonstrate how to use the library for European option pricing, but the same principles apply to more complex instruments and models. Advanced techniques like variance reduction, different random number generators, and performance optimizations can be applied to customize the simulation to your specific needs.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/examples/README.md](tf_quant_finance/examples/README.md)
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb](tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb](tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb](tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb](tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb)

</details>



This page provides guidance on optimizing the performance of TF Quant Finance calculations through vectorization, hardware acceleration, and compilation techniques. These techniques are essential for efficiently processing computationally intensive financial calculations, especially when dealing with large-scale simulations or real-time pricing requirements.

## Overview of Performance Optimization Techniques

TF Quant Finance leverages TensorFlow's performance optimization capabilities to enable significant speedups for quantitative finance calculations. The library is designed to take advantage of three key optimization methods:

1. **Vectorization** - Processing multiple calculations simultaneously
2. **Hardware Acceleration** - Utilizing multi-threaded CPUs and GPUs 
3. **XLA (Accelerated Linear Algebra) Compilation** - Optimizing computational graphs

These techniques can be combined to achieve dramatic performance improvements, often yielding 10-100x speedups compared to traditional implementations.

```mermaid
flowchart LR
    A["TF Quant Finance Code"] --> B["Vectorization"]
    A --> C["Hardware Acceleration"]
    A --> D["XLA Compilation"]
    
    B --> E["Performance\nOptimized Code"]
    C --> E
    D --> E
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb]()

## Vectorization and Batching

Instead of processing calculations one at a time in a loop, TF Quant Finance utilizes TensorFlow's vectorized operations to process multiple calculations simultaneously. This is particularly powerful for financial applications where the same calculation needs to be performed with different parameters (e.g., pricing a portfolio of options).

### Benefits of Vectorization

- Eliminates Python loop overhead
- Enables efficient parallelization
- Reduces memory transfer overhead
- Improves cache utilization

### Vectorization Examples

#### Option Pricing

The library allows simultaneous pricing of multiple options by accepting arrays of input parameters:

```mermaid
flowchart LR
    subgraph "Sequential Processing"
    A1["Option 1\nParameters"] --> B1["Price\nCalculation"] --> C1["Option 1\nPrice"]
    A2["Option 2\nParameters"] --> B2["Price\nCalculation"] --> C2["Option 2\nPrice"]
    A3["Option 3\nParameters"] --> B3["Price\nCalculation"] --> C3["Option 3\nPrice"]
    end
    
    subgraph "Vectorized Processing"
    D["Batched Option\nParameters"] --> E["Vectorized\nCalculation"] --> F["Batched Option\nPrices"]
    end
```

In the sequential approach, each option is priced individually, requiring separate function calls and computation. With vectorization, multiple options are processed in a single operation, dramatically improving performance.

Sources: [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb]()

#### Monte Carlo Simulation

Vectorization is particularly powerful for Monte Carlo simulations, allowing for efficient processing of multiple paths simultaneously:

```mermaid
flowchart TD
    A["Simulation Parameters"] --> B["Generate Random\nNumbers"]
    B --> C["Compute Paths\nin Parallel"]
    C --> D["Aggregate Results"]
    D --> E["Final Prices"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb]()

### Implementation Example

For option pricing, instead of pricing each option separately, you can price hundreds or thousands of options simultaneously by providing arrays of strikes, expiries, etc.:

```python
# Vectorized option pricing
option_prices = tff.black_scholes.option_price(
    volatilities=volatilities,  # shape [num_options]
    strikes=strikes,            # shape [num_options]
    expiries=expiries,          # shape [num_options]
    forwards=forwards,          # shape [num_options]
    discount_factors=discount_factors,  # shape [num_options]
    is_call_options=is_call_options)    # shape [num_options]
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb]()

## Hardware Acceleration

TF Quant Finance leverages TensorFlow's hardware acceleration capabilities, allowing computations to run efficiently on both multi-core CPUs and GPUs without code changes.

### CPU Multi-threading

The library automatically utilizes multiple CPU cores for tensor operations and vectorized calculations. This parallel execution happens without any explicit threading code, making it easy to achieve performance improvements on multi-core systems.

### GPU Acceleration

For compute-intensive tasks, GPU acceleration can provide substantial performance improvements:

```mermaid
flowchart LR
    A["TF Quant\nFinance Code"] --> B["CPU Execution"]
    A --> C["GPU Execution"]
    
    B --> D["10-100x\nSlower"]
    C --> E["10-100x\nFaster"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

By simply specifying a GPU device, the same code can run much faster:

```python
# Run on CPU
with tf.device('/cpu:0'):
    prices = option_price(...)

# Run on GPU
with tf.device('/gpu:0'):
    prices = option_price(...)
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb]()

## XLA Compilation

XLA (Accelerated Linear Algebra) is a domain-specific compiler for linear algebra that optimizes TensorFlow computations. It can provide significant performance improvements by:

1. Fusing multiple operations to reduce memory overhead
2. Eliminating intermediate results
3. Specializing code for specific input shapes and types
4. Optimizing memory access patterns

### Enabling XLA Compilation

XLA can be enabled by using the `tf.function` decorator with the `jit_compile=True` parameter:

```python
@tf.function(jit_compile=True)
def optimized_calculation(params):
    # Your calculation code here
    return result
```

For existing functions, you can wrap them with `tf.function`:

```python
optimized_price = tf.function(
    tff.black_scholes.option_price_binomial, 
    jit_compile=True)
```

### XLA Performance Impact

XLA compilation can provide 2-10x speedups on both CPU and GPU:

```mermaid
flowchart TD
    A["TF Quant Finance\nCalculation"] --> B["Without XLA"]
    A --> C["With XLA"]
    
    B --> D["Baseline\nPerformance"]
    C --> E["2-10x\nSpeedup"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb]()

## Performance Optimization Pattern

When implementing financial calculations with TF Quant Finance, the following pattern typically yields the best performance:

```mermaid
flowchart LR
    A["Vectorize\nCalculation"] --> B["Apply\ntf.function"]
    B --> C["Enable XLA\nCompilation"]
    C --> D["Run on\nGPU"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
```

1. **Vectorize the calculation** to process multiple inputs simultaneously
2. **Apply `tf.function`** to optimize the computational graph
3. **Enable XLA compilation** by setting `jit_compile=True`
4. **Run on GPU** when available by specifying the device

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb]()

## Benchmarks and Performance Comparisons

### Option Pricing Performance

This table shows relative performance for pricing 1,000 American options using the binomial tree method:

| Method | CPU Time | GPU Time | GPU+XLA Time |
|--------|----------|----------|--------------|
| Sequential | 11,126 ms | 10,820 ms | 10,500 ms |
| Batched | 122 ms | 30 ms | 12 ms |
| Speedup | 91x | 360x | 875x |

Sources: [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb]()

### Monte Carlo Simulation Performance

For Monte Carlo simulations using Euler scheme (200,000 paths, 100 time steps):

| Method | Time |
|--------|------|
| QuantLib | 11,274 ms |
| TFF CPU | 2,162 ms |
| TFF CPU+XLA | 715 ms |
| TFF GPU | 62 ms |
| TFF GPU+XLA | 19 ms |

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb]()

### Root Finding Performance

For interest rate finding algorithm (Brent's method):

| Method | Time |
|--------|------|
| CPU | 3.36 ms |
| CPU+XLA | 0.46 ms |
| GPU | 6.66 ms |
| GPU+XLA | 0.24 ms |

Note: Small calculations may run faster on CPU than GPU due to data transfer overhead, but XLA compilation helps in all cases.

Sources: [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb]()

## Code and Implementation Mapping

The following diagram shows how performance optimization techniques map to specific components in the TF Quant Finance codebase:

```mermaid
flowchart TD
    A["TF Quant Finance"] --> B["black_scholes\nModule"]
    A --> C["math\nModule"]
    A --> D["models\nModule"]
    
    B --> E["option_price()"]
    B --> F["option_price_binomial()"]
    
    C --> G["root_search.brentq()"]
    C --> H["optimizer.conjugate_gradient_minimize()"]
    
    D --> I["generic_ito_process.sample_paths()"]
    
    E -.-> J["Vectorization"]
    F -.-> J
    G -.-> J
    I -.-> J
    
    E -.-> K["XLA Compilation\nwith tf.function"]
    F -.-> K
    G -.-> K
    H -.-> K
    I -.-> K
    
    E -.-> L["GPU\nAcceleration"]
    F -.-> L
    G -.-> L
    H -.-> L
    I -.-> L
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [tf_quant_finance/examples/README.md](), [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb]()

## Best Practices and Guidelines

1. **Vectorize calculations** whenever possible
   - Use array inputs instead of loops
   - Leverage broadcasting for efficient tensor operations

2. **Use `tf.function` for all computational code**
   - Wrap functions with `@tf.function`
   - Enable XLA with `jit_compile=True` for numerical calculations

3. **Consider device placement**
   - For large calculations, use GPU when available
   - For small calculations, CPU may be faster due to transfer overhead
   - Test both CPU and GPU with your specific workload

4. **Minimize Python overhead**
   - Keep as much computation as possible within TensorFlow operations
   - Avoid frequent transitions between TensorFlow and Python

5. **Test performance with realistic data sizes**
   - Performance characteristics can change with data size
   - Profile your specific use case to determine optimal settings

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb](), [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb]()