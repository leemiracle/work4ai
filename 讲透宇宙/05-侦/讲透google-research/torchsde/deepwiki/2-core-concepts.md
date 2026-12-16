<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/torchsde · page 2 Core Concepts · fetched 2026-11-24 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [tests/test_sdeint.py](tests/test_sdeint.py)
- [torchsde/_core/base_sde.py](torchsde/_core/base_sde.py)

</details>



This document explains the mathematical foundations and key abstractions that underpin the torchsde library. It covers the mathematical formulation of stochastic differential equations (SDEs), the different types of SDEs and noise structures supported, and how these concepts map to the library's core classes and architecture.

For practical usage guidance, see [User Guide](#3). For implementation details of specific numerical methods, see [Numerical Methods](#3.3).

## Mathematical Foundation of SDEs

The torchsde library solves stochastic differential equations of the general form:

```
dy(t) = f(t, y(t)) dt + g(t, y(t)) dW(t)    with    y(t₀) = y₀
```

Where:
- `y(t)` is the **state vector** of dimension `d` 
- `f(t, y(t))` is the **drift function** returning a vector of size `d`
- `g(t, y(t))` is the **diffusion function** returning a matrix of size `d × m`
- `W(t)` is **Brownian motion** of dimension `m`
- `t` is time (scalar)

### SDE Mathematical Components to Code Mapping

```mermaid
graph TB
    subgraph "Mathematical SDE"
        MATH_Y["y(t)<br/>State Vector"]
        MATH_F["f(t,y)<br/>Drift Function"]
        MATH_G["g(t,y)<br/>Diffusion Function"] 
        MATH_W["W(t)<br/>Brownian Motion"]
        MATH_SDE["dy = f dt + g dW"]
    end
    
    subgraph "torchsde Code Entities"
        CODE_Y0["y0: Tensor<br/>Initial state"]
        CODE_F_METHOD["sde.f(t, y)<br/>Method implementation"]
        CODE_G_METHOD["sde.g(t, y)<br/>Method implementation"]
        CODE_BM["BrownianInterval<br/>BrownianPath<br/>BrownianTree"]
        CODE_SDEINT["sdeint(sde, y0, ts)<br/>Integration function"]
    end
    
    subgraph "Core Classes"
        BASESDE["BaseSDE<br/>Abstract base class"]
        SDEITO["SDEIto<br/>Ito interpretation"]
        SDESTRAT["SDEStratonovich<br/>Stratonovich interpretation"]
    end
    
    MATH_Y --> CODE_Y0
    MATH_F --> CODE_F_METHOD
    MATH_G --> CODE_G_METHOD
    MATH_W --> CODE_BM
    MATH_SDE --> CODE_SDEINT
    
    CODE_F_METHOD --> BASESDE
    CODE_G_METHOD --> BASESDE
    BASESDE --> SDEITO
    BASESDE --> SDESTRAT
    
    CODE_SDEINT --> BASESDE
```

Sources: [DOCUMENTATION.md:3-12](), [torchsde/_core/base_sde.py:25-40]()

## SDE Types and Interpretations

The library supports two fundamental interpretations of stochastic calculus, each with different mathematical properties and numerical requirements.

| SDE Type | Code Class | Mathematical Interpretation | Use Cases |
|----------|------------|----------------------------|-----------|
| **Ito** | `SDEIto` | Forward-looking stochastic integral | Most common in finance, filtering |
| **Stratonovich** | `SDEStratonovich` | Symmetric stochastic integral | Physics, chain rule preservation |

### SDE Type Classification in Code

```mermaid
graph TB
    subgraph "SDE_TYPES Enum"
        ITO_ENUM["SDE_TYPES.ito"]
        STRAT_ENUM["SDE_TYPES.stratonovich"]
    end
    
    subgraph "Base Classes"
        BASESDE["BaseSDE<br/>Abstract base<br/>noise_type + sde_type"]
        SDEITO["SDEIto<br/>sde_type = ito"]
        SDESTRAT["SDEStratonovich<br/>sde_type = stratonovich"]
    end
    
    subgraph "Numerical Methods"
        ITO_SOLVERS["Ito Solvers:<br/>euler<br/>milstein<br/>srk"]
        STRAT_SOLVERS["Stratonovich Solvers:<br/>midpoint<br/>heun<br/>reversible_heun"]
    end
    
    ITO_ENUM --> SDEITO
    STRAT_ENUM --> SDESTRAT
    BASESDE --> SDEITO
    BASESDE --> SDESTRAT
    
    SDEITO --> ITO_SOLVERS
    SDESTRAT --> STRAT_SOLVERS
```

Sources: [torchsde/_core/base_sde.py:227-236](), [torchsde/settings.py](), [DOCUMENTATION.md:70-83]()

## Noise Types and Structure

The diffusion function `g(t, y(t))` can have different structural forms, each enabling specific optimizations and solver choices. The `noise_type` attribute determines the shape and interpretation of the diffusion output.

| Noise Type | Diffusion Output Shape | Brownian Dimension | Description |
|------------|----------------------|-------------------|-------------|
| **scalar** | `(batch, d, 1)` | 1 | Single Brownian drives all dimensions |
| **diagonal** | `(batch, d)` | `d` | Element-wise multiplication |
| **additive** | `(batch, d, m)` | `m` | State-independent diffusion |
| **general** | `(batch, d, m)` | `m` | Full matrix diffusion |

### Noise Type Impact on Computation

```mermaid
graph TB
    subgraph "NOISE_TYPES Enum"
        SCALAR["NOISE_TYPES.scalar"]
        DIAGONAL["NOISE_TYPES.diagonal"] 
        ADDITIVE["NOISE_TYPES.additive"]
        GENERAL["NOISE_TYPES.general"]
    end
    
    subgraph "Computational Complexity"
        SCALAR_COMP["O(d) operations<br/>Shared Brownian motion"]
        DIAG_COMP["O(d) operations<br/>Element-wise products"]
        ADD_COMP["O(dm) operations<br/>Matrix-vector products<br/>No state dependence"]
        GEN_COMP["O(dm) operations<br/>Full matrix products<br/>State-dependent diffusion"]
    end
    
    subgraph "Solver Compatibility"
        SCALAR_SOLVERS["All solvers available"]
        DIAG_SOLVERS["All solvers available<br/>Optimized implementations"]
        ADD_SOLVERS["Most solvers available<br/>Special optimizations"]
        GEN_SOLVERS["Limited solver support<br/>No Milstein/SRK"]
    end
    
    SCALAR --> SCALAR_COMP --> SCALAR_SOLVERS
    DIAGONAL --> DIAG_COMP --> DIAG_SOLVERS  
    ADDITIVE --> ADD_COMP --> ADD_SOLVERS
    GENERAL --> GEN_COMP --> GEN_SOLVERS
```

Sources: [DOCUMENTATION.md:35-41](), [torchsde/_core/base_sde.py:62-74](), [tests/test_sdeint.py:131-132]()

## Core Library Architecture

The library uses a layered architecture with abstract base classes, wrapper classes for internal processing, and specialized implementations for different SDE and noise type combinations.

### Core Class Hierarchy and Responsibilities

```mermaid
graph TB
    subgraph "User Interface Layer"
        BASESDE["BaseSDE<br/>Abstract base class<br/>Validates noise_type + sde_type"]
        SDEITO["SDEIto<br/>User inherits for Ito SDEs"]
        SDESTRAT["SDEStratonovich<br/>User inherits for Stratonovich SDEs"]
    end
    
    subgraph "Internal Wrapper Layer"
        FORWARDSDE["ForwardSDE<br/>Performance optimizations<br/>Method dispatch<br/>Specialized implementations"]
        SDELOGQP["SDELogqp<br/>KL divergence calculation<br/>Augmented state space"]
        RENAMEMETHODS["RenameMethodsSDE<br/>Method name remapping<br/>API flexibility"]
    end
    
    subgraph "Core Methods (User Implements)"
        F_METHOD["f(t, y)<br/>Drift function"]
        G_METHOD["g(t, y)<br/>Diffusion function"]  
        H_METHOD["h(t, y)<br/>Prior drift (optional)"]
        SPECIALIZED["f_and_g(t, y)<br/>g_prod(t, y, v)<br/>f_and_g_prod(t, y, v)"]
    end
    
    BASESDE --> SDEITO
    BASESDE --> SDESTRAT
    
    SDEITO --> FORWARDSDE
    SDESTRAT --> FORWARDSDE
    BASESDE --> SDELOGQP
    BASESDE --> RENAMEMETHODS
    
    SDEITO -.-> F_METHOD
    SDEITO -.-> G_METHOD
    SDESTRAT -.-> F_METHOD
    SDESTRAT -.-> G_METHOD
    
    FORWARDSDE --> SPECIALIZED
    SDELOGQP --> H_METHOD
```

Sources: [torchsde/_core/base_sde.py:25-307]()

### Integration Processing Pipeline

The integration process transforms user-defined SDEs through multiple wrapper layers before numerical solution, enabling optimizations and special features like KL divergence calculation.

```mermaid
graph LR
    subgraph "User Definition"
        USER_SDE["User SDE Class<br/>extends SDEIto/SDEStratonovich<br/>implements f(), g()"]
    end
    
    subgraph "Wrapper Processing"
        VALIDATION["Contract Validation<br/>noise_type ∈ NOISE_TYPES<br/>sde_type ∈ SDE_TYPES"]
        FORWARDING["ForwardSDE Wrapping<br/>Method optimization<br/>Performance dispatch"]
        RENAMING["RenameMethodsSDE<br/>names parameter handling"]
        LOGQP["SDELogqp<br/>KL divergence augmentation"]
    end
    
    subgraph "Numerical Integration"
        METHOD_SELECT["Method Selection<br/>Based on sde_type + noise_type"]
        SOLVER_EXEC["Solver Execution<br/>BaseSDESolver concrete class"]
    end
    
    USER_SDE --> VALIDATION
    VALIDATION --> FORWARDING
    FORWARDING --> RENAMING
    RENAMING --> LOGQP
    LOGQP --> METHOD_SELECT
    METHOD_SELECT --> SOLVER_EXEC
```

Sources: [torchsde/_core/base_sde.py:42-210](), [torchsde/_core/sdeint.py]()

## Key Implementation Details

### Performance Optimizations in ForwardSDE

The `ForwardSDE` wrapper class implements several performance optimizations based on noise type and available methods:

- **Method dispatch**: One-time cost setup of optimal function calls based on available SDE methods
- **Noise-type specialization**: Different implementations for `prod()`, `g_prod_and_gdg_prod()` based on `noise_type`
- **Specialized method support**: Automatic detection and use of `f_and_g()`, `g_prod()`, `f_and_g_prod()` if provided

### Memory and Computational Trade-offs

The choice of `noise_type` significantly impacts both memory usage and computational complexity:

- `scalar` and `diagonal` noise enable the most efficient solvers and memory usage
- `general` noise requires full matrix operations but provides maximum flexibility  
- `additive` noise offers a middle ground with specialized optimizations for state-independent diffusion

Sources: [torchsde/_core/base_sde.py:44-74](), [DOCUMENTATION.md:35-41]()

---

