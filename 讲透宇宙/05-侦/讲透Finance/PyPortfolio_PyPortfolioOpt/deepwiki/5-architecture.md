<!-- source: DeepWiki mcp.deepwiki.com · repo PyPortfolio/PyPortfolioOpt · page 5 Architecture · fetched 2026-11-12 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypfopt/__init__.py](pypfopt/__init__.py)
- [pypfopt/base_optimizer.py](pypfopt/base_optimizer.py)
- [pypfopt/exceptions.py](pypfopt/exceptions.py)

</details>



## Purpose and Scope

This page describes the internal architecture of PyPortfolioOpt, including the base class hierarchy, design patterns, module organization, and extension mechanisms. This is a technical reference for developers who want to understand how the library is structured internally, or who wish to extend the library with custom optimizers.

For detailed documentation on abstract base classes, interface contracts, and extension points, see [Base Classes](#5.1). For an advanced guide on implementing custom objective functions and constraints with `cvxpy`, see [Custom Objectives and Constraints](#5.2). For information on how to use the library as an end-user, see [Getting Started](#1.1).

Sources: [pypfopt/base_optimizer.py:1-9]()

---

## Architectural Overview

PyPortfolioOpt follows a layered architecture with clear separation of concerns between user-facing optimizers, base infrastructure, mathematical solvers, and utility functions.

```mermaid
graph TB
    subgraph "User API Layer"
        EF["EfficientFrontier"]
        ES["EfficientSemivariance"]
        EC["EfficientCVaR"]
        ED["EfficientCDaR"]
        BL["BlackLittermanModel"]
        HRP["HRPOpt"]
        CLA["CLA"]
    end
    
    subgraph "Base Infrastructure Layer"
        BO["BaseOptimizer"]
        BCO["BaseConvexOptimizer"]
    end
    
    subgraph "Framework Layer"
        CVXPY["cvxpy"]
        SciPy["scipy.optimize"]
    end
    
    subgraph "Utilities Layer"
        Except["exceptions.py"]
    end
    
    EF --> BCO
    ES --> EF
    EC --> EF
    ED --> EF
    BL --> BCO
    HRP --> BO
    CLA --> BO
    
    BCO --> BO
    BCO --> CVXPY
    BO --> SciPy
    
    BO --> Except
    BCO --> Except
```

The architecture consists of four main layers:
1. **User API Layer**: Concrete optimizer implementations that users interact with.
2. **Base Infrastructure Layer**: Abstract base classes providing common weight management and convex optimization infrastructure. For details, see [Base Classes](#5.1).
3. **Framework Layer**: External mathematical optimization frameworks (`cvxpy`, `scipy`).
4. **Utilities Layer**: Helper functions and custom exceptions defined in `[pypfopt/exceptions.py:1-27]()`.

Sources: [pypfopt/base_optimizer.py:1-9](), [pypfopt/exceptions.py:1-27]()

---

## Base Class Hierarchy and Extension Points

The library's class hierarchy is anchored by `BaseOptimizer`, which handles portfolio weight management, tickers, and weight output formatting (`[pypfopt/base_optimizer.py:1-9]()`). Subclassing `BaseConvexOptimizer` enables integration with `cvxpy` for convex portfolio optimization problems.

```mermaid
classDiagram
    class BaseOptimizer {
        +int n_assets
        +list tickers
        +ndarray weights
        +set_weights(input_weights)
        +clean_weights(cutoff, rounding)
    }
    
    class BaseConvexOptimizer {
        +Variable _w
        +Expression _objective
        +add_objective(new_objective, kwargs)
        +add_constraint(new_constraint)
        +convex_objective(custom_objective, weights_sum_to_one)
    }
    
    class EfficientFrontier {
        +min_volatility()
        +max_sharpe(risk_free_rate)
        +efficient_risk(target_volatility)
        +efficient_return(target_return)
    }
    
    BaseOptimizer <|-- BaseConvexOptimizer
    BaseConvexOptimizer <|-- EfficientFrontier
```

For comprehensive documentation on interface contracts, common methods like `portfolio_performance()` and `clean_weights()`, and extension guidelines, see [Base Classes](#5.1).

Sources: [pypfopt/base_optimizer.py:1-9]()

---

## Custom Objectives and Constraints

PyPortfolioOpt allows advanced users to inject custom behavior into optimization routines. Objectives and constraints are formulated using `cvxpy` expressions and variables tied to the portfolio weight vector `_w` (`[pypfopt/base_optimizer.py:1-9]()`).

```mermaid
graph LR
    USER["User Code"] --> ADD_OBJ["add_objective() / convex_objective()"]
    USER --> ADD_CON["add_constraint()"]
    ADD_OBJ --> BCO["BaseConvexOptimizer"]
    ADD_CON --> BCO
    BCO --> SOLVER["cvxpy Backend Solver"]
```

For detailed explanations of `cvxpy` integration, constraint validation, immutability safeguards, and complete code examples of custom objectives and constraints, see [Custom Objectives and Constraints](#5.2).

Sources: [pypfopt/base_optimizer.py:1-9]()

---

## Exception Handling Architecture

The library defines custom domain-specific exceptions in `[pypfopt/exceptions.py:1-27]()` to handle optimization failures and incorrect usage patterns.

```mermaid
graph TB
    Exception["Exception"]
    OptError["OptimizationError"]
    InstError["InstantiationError"]
    
    Exception --> OptError
    Exception --> InstError
```

- `OptimizationError` (`[pypfopt/exceptions.py:8-19]()`): Raised when an optimization routine fails or when `cvxpy` does not return an optimal flag.
- `InstantiationError` (`[pypfopt/exceptions.py:21-27]()`): Raised when objects are instantiated incorrectly, such as attempting to add constraints or objectives to an already-solved problem instance.

Sources: [pypfopt/exceptions.py:1-27]()

---

