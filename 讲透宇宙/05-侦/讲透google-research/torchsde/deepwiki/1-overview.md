<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/torchsde · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [examples/latent_sde.py](examples/latent_sde.py)
- [examples/latent_sde_lorenz.py](examples/latent_sde_lorenz.py)
- [examples/sde_gan.py](examples/sde_gan.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The torchsde library is a PyTorch-based implementation of differentiable stochastic differential equation (SDE) solvers with GPU support and efficient backpropagation. This library enables researchers and practitioners to solve SDEs numerically while maintaining full differentiability for machine learning applications.

This document provides a high-level overview of the library's architecture, core components, and integration workflow. For detailed usage instructions, see [User Guide](#3). For specific API documentation, see [API Reference](#6). For advanced features like adjoint methods and custom solvers, see [Advanced Features](#4).

## Core Architecture

The torchsde library follows a modular architecture with clear separation between the public API, core integration engines, numerical methods, and stochastic processes:

```mermaid
graph TB
    subgraph "Public API Layer"
        INIT["torchsde.__init__.py<br/>Package Interface"]
        SDEINT["sdeint / sdeint_adjoint<br/>Core Functions"]
        BROWNIAN["BrownianInterval<br/>BrownianPath<br/>BrownianTree"]
        BASESDE["BaseSDE<br/>SDEIto<br/>SDEStratonovich"]
    end
    
    subgraph "Core Integration Engine"
        CORE_SDEINT["_core/sdeint.py<br/>Forward Integration"]
        CORE_ADJOINT["_core/adjoint.py<br/>Adjoint Integration"]
        ADJOINT_SDE["_core/adjoint_sde.py<br/>Adjoint SDE Dynamics"]
    end
    
    subgraph "Numerical Methods"
        METHODS["_core/methods/<br/>Solver Registry"]
        EULER["euler<br/>Euler-Maruyama"]
        MILSTEIN["milstein<br/>Milstein Method"]
        SRK["srk<br/>Stochastic Runge-Kutta"]
        HEUN["heun<br/>Heun Method"]
        REVERSIBLE["reversible_heun<br/>Reversible Heun"]
    end
    
    subgraph "Stochastic Processes"
        BROWNIAN_INTERVAL["_brownian/brownian_interval.py<br/>Efficient Brownian Motion"]
        BASE_BROWNIAN["_brownian/base_brownian.py<br/>Base Classes"]
    end
    
    subgraph "SDE Problem Definition"
        BASE_SDE_IMPL["_core/base_sde.py<br/>SDE Abstractions"]
        FORWARD_SDE["ForwardSDE Wrapper"]
        LOGQP_SDE["SDELogqp Wrapper"]
    end
    
    INIT --> SDEINT
    INIT --> BROWNIAN
    INIT --> BASESDE
    
    SDEINT --> CORE_SDEINT
    SDEINT --> CORE_ADJOINT
    
    CORE_SDEINT --> METHODS
    CORE_ADJOINT --> METHODS
    CORE_ADJOINT --> ADJOINT_SDE
    
    METHODS --> EULER
    METHODS --> MILSTEIN
    METHODS --> SRK
    METHODS --> HEUN
    METHODS --> REVERSIBLE
    
    BROWNIAN --> BROWNIAN_INTERVAL
    BROWNIAN --> BASE_BROWNIAN
    
    BASESDE --> BASE_SDE_IMPL
    BASE_SDE_IMPL --> FORWARD_SDE
    BASE_SDE_IMPL --> LOGQP_SDE
    
    CORE_SDEINT --> BROWNIAN_INTERVAL
    CORE_ADJOINT --> BROWNIAN_INTERVAL
```

Sources: [torchsde/__init__.py](), [_core/sdeint.py](), [_core/adjoint.py](), [_core/methods/__init__.py](), [_brownian/brownian_interval.py](), [_core/base_sde.py]()

## Main Components

### Public API Functions

The library exposes two primary integration functions:

| Function | Purpose | Memory Usage | Computation Time |
|----------|---------|--------------|------------------|
| `sdeint` | Forward SDE integration | Higher | Faster |
| `sdeint_adjoint` | Memory-efficient adjoint integration | Lower | Slower |

Both functions accept the same core parameters: an SDE object, initial conditions `y0`, and time points `ts`, returning the integrated solution.

### SDE Base Classes

The library provides base classes for defining stochastic differential equations:

```mermaid
graph TB
    BASESDE["BaseSDE<br/>Abstract Base Class"]
    SDEITO["SDEIto<br/>Ito Interpretation"]
    SDESTRATONOVICH["SDEStratonovich<br/>Stratonovich Interpretation"]
    
    USER_SDE["User SDE Class<br/>Extends SDEIto/SDEStratonovich"]
    
    BASESDE --> SDEITO
    BASESDE --> SDESTRATONOVICH
    SDEITO --> USER_SDE
    SDESTRATONOVICH --> USER_SDE
    
    METHODS_REQ["Required Methods:<br/>f(t, y) - drift<br/>g(t, y) - diffusion"]
    ATTRIBUTES_REQ["Required Attributes:<br/>sde_type<br/>noise_type"]
    
    USER_SDE --> METHODS_REQ
    USER_SDE --> ATTRIBUTES_REQ
```

Sources: [_core/base_sde.py](), [README.md:28-47]()

### Noise Types and Solver Compatibility

The library supports different noise structures that affect computational efficiency and solver availability:

| Noise Type | Description | Solver Compatibility | Use Case |
|------------|-------------|---------------------|----------|
| `scalar` | Single Brownian motion | All solvers | Simple 1D noise |
| `diagonal` | Element-wise diffusion | All solvers | Independent noise per state |
| `additive` | State-independent diffusion | All solvers | Constant noise |
| `general` | Full diffusion matrix | Limited solvers | Complex noise interactions |

### Brownian Motion Generation

The library provides multiple implementations for generating Brownian motion:

```mermaid
graph TB
    BROWNIAN_BASE["Base Brownian Motion"]
    BROWNIAN_INTERVAL["BrownianInterval<br/>Efficient tree-based sampling"]
    BROWNIAN_PATH["BrownianPath<br/>Fixed path storage"]
    BROWNIAN_TREE["BrownianTree<br/>Tree-based legacy"]
    
    BROWNIAN_BASE --> BROWNIAN_INTERVAL
    BROWNIAN_BASE --> BROWNIAN_PATH
    BROWNIAN_BASE --> BROWNIAN_TREE
    
    FEATURES_INTERVAL["Features:<br/>Memory efficient<br/>Adaptive querying<br/>Levy area support"]
    FEATURES_PATH["Features:<br/>Fixed randomness<br/>Simple interface<br/>Memory intensive"]
    FEATURES_TREE["Features:<br/>Tree structure<br/>Legacy support<br/>Deterministic"]
    
    BROWNIAN_INTERVAL --> FEATURES_INTERVAL
    BROWNIAN_PATH --> FEATURES_PATH
    BROWNIAN_TREE --> FEATURES_TREE
```

Sources: [_brownian/brownian_interval.py](), [_brownian/brownian_path.py](), [_brownian/brownian_tree.py](), [DOCUMENTATION.md:146-230]()

## Integration Workflow

The SDE integration process follows a well-defined pipeline:

```mermaid
graph TD
    USER_INPUT["User Input:<br/>SDE class, y0, ts"]
    VALIDATION["Input Validation<br/>sde_type, noise_type"]
    WRAPPER["SDE Wrapping<br/>ForwardSDE, SDELogqp"]
    METHOD_SELECT["Method Selection<br/>Based on SDE properties"]
    BM_SETUP["Brownian Motion Setup<br/>BrownianInterval creation"]
    SOLVER_INIT["Solver Initialization<br/>BaseSDESolver instance"]
    INTEGRATION["Integration Loop<br/>Repeated solver.step()"]
    INTERPOLATION["Output Interpolation<br/>Match requested time points"]
    RESULT["Solution Tensor<br/>Shape: (t_size, batch_size, state_size)"]
    
    USER_INPUT --> VALIDATION
    VALIDATION --> WRAPPER
    WRAPPER --> METHOD_SELECT
    METHOD_SELECT --> BM_SETUP
    BM_SETUP --> SOLVER_INIT
    SOLVER_INIT --> INTEGRATION
    INTEGRATION --> INTERPOLATION
    INTERPOLATION --> RESULT
    
    ADJOINT_BRANCH["Adjoint Method<br/>Memory-efficient gradients"]
    ADAPTIVE_BRANCH["Adaptive Stepping<br/>Error control"]
    
    INTEGRATION -.-> ADJOINT_BRANCH
    INTEGRATION -.-> ADAPTIVE_BRANCH
```

Sources: [_core/sdeint.py](), [_core/adjoint.py](), [_core/base_solver.py]()

## Key Applications

The library supports several important application domains:

### Machine Learning Applications

```mermaid
graph TB
    TORCHSDE["torchsde Library"]
    
    LATENT_SDE["Latent SDEs<br/>examples/latent_sde.py<br/>Variational time series modeling"]
    SDE_GAN["Neural SDE GANs<br/>examples/sde_gan.py<br/>Generative modeling"]
    CONT_DDPM["Continuous Diffusion<br/>examples/cont_ddpm.py<br/>Score-based models"]
    
    TORCHSDE --> LATENT_SDE
    TORCHSDE --> SDE_GAN
    TORCHSDE --> CONT_DDPM
    
    FEATURES_LATENT["Features:<br/>Uncertainty quantification<br/>Irregularly sampled data<br/>Posterior inference"]
    FEATURES_GAN["Features:<br/>Continuous-time generation<br/>Neural CDE discriminator<br/>Reversible integration"]
    FEATURES_DDPM["Features:<br/>Score matching<br/>Reverse-time SDEs<br/>High-quality sampling"]
    
    LATENT_SDE --> FEATURES_LATENT
    SDE_GAN --> FEATURES_GAN
    CONT_DDPM --> FEATURES_DDPM
```

Sources: [examples/latent_sde.py](), [examples/sde_gan.py](), [README.md:61-78]()

### Research and Development

The library includes comprehensive tools for research:

| Component | Purpose | Location |
|-----------|---------|----------|
| Diagnostics | Convergence analysis and method validation | `diagnostics/` |
| Benchmarks | Performance analysis and comparison | `benchmarks/` |
| Test Problems | Analytical and neural SDE test cases | `tests/problems.py` |
| Testing Framework | Gradient checking and validation | `tests/` |

## System Requirements and Installation

The library requires Python ≥3.8 and PyTorch ≥1.6.0, with additional dependencies on NumPy, SciPy, and trampoline for internal operations. Installation is available through pip:

```bash
pip install torchsde
```

The library is designed as a research project rather than a production system, with ongoing development focused on advancing the state of differentiable SDE solving.

Sources: [setup.py:42-53](), [README.md:9-14](), [README.md:112]()

---

