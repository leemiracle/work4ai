<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 6 Utilities · fetched 2026-12-07 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/util/control.py](src/mpcrl/util/control.py)
- [src/mpcrl/util/iters.py](src/mpcrl/util/iters.py)
- [src/mpcrl/util/math.py](src/mpcrl/util/math.py)
- [tests/test_util.py](tests/test_util.py)

</details>



The utilities module provides foundational mathematical, control-theoretic, and system helper functions that support the core MPC-RL algorithms. These utilities handle low-level operations like LQR solving, numerical integration, basis function generation, and matrix factorization that are essential for implementing model predictive control and reinforcement learning algorithms.

The utilities are organized into specialized submodules covering control theory, mathematics, iterators, object naming, and random seeding. For information about optimization algorithms that update learnable parameters, see [Optimization](#5). For details about MPC integration and warm start strategies, see [MPC Integration](#4).

## Utilities Module Organization

```mermaid
graph TB
    subgraph "mpcrl.util Package"
        CONTROL["control.py<br/>Control Theory Functions"]
        MATH["math.py<br/>Mathematical Operations"]
        ITERS["iters.py<br/>Iterator Utilities"]
        NAMED["named.py<br/>Named Base Class"]
        SEEDING["seeding.py<br/>Random Seeding"]
    end
    
    subgraph "Control Theory Functions"
        LQR["lqr()"]
        DLQR["dlqr()"]
        RK4["rk4()"]
        CBF["cbf()"]
        DCBF["dcbf()"]
        ICCBF["iccbf()"]
    end
    
    subgraph "Mathematical Functions"
        CHOL["cholesky_added_multiple_identity()"]
        MONO_POW["monomial_powers()"]
        MONO_BASIS["monomials_basis_function()"]
        DUAL_NORM["dual_norm()"]
        LIE_DERIV["lie_derivative()"]
        CLIP["clip()"]
        SUMMARIZE["summarize_array()"]
    end
    
    subgraph "Other Utilities"
        BOOL_CYCLE["bool_cycle()"]
        NAMED_BASE["Named"]
        MK_SEED["mk_seed()"]
    end
    
    CONTROL --> LQR
    CONTROL --> DLQR
    CONTROL --> RK4
    CONTROL --> CBF
    CONTROL --> DCBF
    CONTROL --> ICCBF
    
    MATH --> CHOL
    MATH --> MONO_POW
    MATH --> MONO_BASIS
    MATH --> DUAL_NORM
    MATH --> LIE_DERIV
    MATH --> CLIP
    MATH --> SUMMARIZE
    
    ITERS --> BOOL_CYCLE
    NAMED --> NAMED_BASE
    SEEDING --> MK_SEED
```

*Sources: [tests/test_util.py:9](), [src/mpcrl/util/control.py](), [src/mpcrl/util/math.py](), [src/mpcrl/util/iters.py]()*

## Utilities Integration in MPC-RL Framework

```mermaid
graph TD
    subgraph "MPC-RL Agents"
        LSTD_Q["LstdQLearningAgent"]
        LSTD_DPG["LstdDpgAgent"]
        GLOBOPT["GlobOptLearningAgent"]
    end
    
    subgraph "MPC Controllers"
        MPC["csnlp.Mpc"]
        NLP["NLP Solver"]
    end
    
    subgraph "Optimization System"
        OPTIM["GradientBasedOptimizer"]
        NEWTON["NewtonMethod"]
    end
    
    subgraph "Control Utilities"
        LQR_UTIL["lqr(), dlqr()"]
        RK4_UTIL["rk4()"]
        CBF_UTIL["cbf(), dcbf(), iccbf()"]
    end
    
    subgraph "Math Utilities"
        CHOL_UTIL["cholesky_added_multiple_identity()"]
        MONO_UTIL["monomials_basis_function()"]
        NORM_UTIL["dual_norm()"]
        LIE_UTIL["lie_derivative()"]
    end
    
    subgraph "System Utilities"
        NAMED_UTIL["Named"]
        ITER_UTIL["bool_cycle()"]
        SEED_UTIL["mk_seed()"]
    end
    
    %% Agent connections to utilities
    LSTD_Q --> MONO_UTIL
    LSTD_DPG --> MONO_UTIL
    
    %% MPC connections
    MPC --> LQR_UTIL
    MPC --> RK4_UTIL
    MPC --> CBF_UTIL
    
    %% Optimization connections
    NEWTON --> CHOL_UTIL
    OPTIM --> NORM_UTIL
    
    %% Control barrier functions use Lie derivatives
    CBF_UTIL --> LIE_UTIL
    CBF_UTIL --> NORM_UTIL
    
    %% Agents use named base class
    LSTD_Q --> NAMED_UTIL
    LSTD_DPG --> NAMED_UTIL
    GLOBOPT --> NAMED_UTIL
```

*Sources: [src/mpcrl/util/control.py:1-7](), [src/mpcrl/util/math.py:1-4](), [tests/test_util.py:12](), [tests/test_util.py:15-34]()*

## Control Theory Utilities

The control utilities provide fundamental algorithms for optimal control and safety-critical systems. These functions support both continuous-time and discrete-time formulations and are essential for MPC implementations.

### LQR Solvers

| Function | Purpose | Returns |
|----------|---------|---------|
| `lqr()` | Continuous-time Linear Quadratic Regulator | Optimal feedback gain `K`, cost-to-go matrix `P` |
| `dlqr()` | Discrete-time Linear Quadratic Regulator | Optimal feedback gain `K`, cost-to-go matrix `P` |

Both functions solve the infinite-horizon optimal control problem for linear systems with quadratic costs. The `lqr()` function handles continuous-time systems with dynamics `ẋ = Ax + Bu`, while `dlqr()` handles discrete-time systems with dynamics `x_{t+1} = Ax_t + Bu_t`.

```mermaid
graph TD
    subgraph "LQR Problem Formulation"
        SYSTEM["Linear System<br/>ẋ = Ax + Bu (continuous)<br/>x+ = Ax + Bu (discrete)"]
        COST["Quadratic Cost<br/>∫(x'Qx + u'Ru + 2x'Mu)dt"]
        SOLUTION["Optimal Control<br/>u = -Kx"]
    end
    
    subgraph "Implementation"
        LQR_FUNC["lqr(A, B, Q, R, M=None)"]
        DLQR_FUNC["dlqr(A, B, Q, R, M=None)"]
        
        CONT_ARE["solve_continuous_are()"]
        DISC_ARE["solve_discrete_are()"]
    end
    
    SYSTEM --> COST
    COST --> SOLUTION
    
    LQR_FUNC --> CONT_ARE
    DLQR_FUNC --> DISC_ARE
    
    CONT_ARE --> SOLUTION
    DISC_ARE --> SOLUTION
```

*Sources: [src/mpcrl/util/control.py:23-74](), [src/mpcrl/util/control.py:77-128](), [tests/test_util.py:135-199]()*

### Numerical Integration

The `rk4()` function implements fourth-order Runge-Kutta integration for discretizing continuous-time dynamics. This is particularly useful for converting continuous-time system models into discrete-time equivalents for MPC formulations.

```mermaid
graph LR
    subgraph "Runge-Kutta 4 Integration"
        CONT_DYN["Continuous Dynamics<br/>ẋ = f(x)"]
        RK4_FUNC["rk4(f, x0, dt, M)"]
        DISC_DYN["Discrete Dynamics<br/>x_{k+1} = f_d(x_k)"]
    end
    
    subgraph "RK4 Steps"
        K1["k1 = f(x)"]
        K2["k2 = f(x + k1*dt/2)"]
        K3["k3 = f(x + k2*dt/2)"]
        K4["k4 = f(x + k3*dt)"]
        UPDATE["x+ = x + (k1+2k2+2k3+k4)*dt/6"]
    end
    
    CONT_DYN --> RK4_FUNC
    RK4_FUNC --> DISC_DYN
    
    RK4_FUNC --> K1
    K1 --> K2
    K2 --> K3
    K3 --> K4
    K4 --> UPDATE
    UPDATE --> DISC_DYN
```

*Sources: [src/mpcrl/util/control.py:131-169](), [tests/test_util.py:201-214]()*

### Control Barrier Functions

Control Barrier Functions (CBFs) provide mathematical tools for ensuring safety constraints in control systems. The utilities include implementations for continuous-time (`cbf`), discrete-time (`dcbf`), and input-constrained (`iccbf`) variants.

| Function | Domain | Constraint Form | Purpose |
|----------|--------|-----------------|---------|
| `cbf()` | Continuous-time | `h(x) ≥ 0` | Safety constraint enforcement |
| `dcbf()` | Discrete-time | `h(x) ≥ 0` | Safety constraint enforcement |
| `iccbf()` | Continuous-time | `h(x) ≥ 0`, `‖u‖_p ≤ b` | Safety with input constraints |

*Sources: [src/mpcrl/util/control.py:172-244](), [src/mpcrl/util/control.py:247-318](), [src/mpcrl/util/control.py:321-415](), [tests/test_util.py:216-354]()*

## Mathematical Utilities

The mathematical utilities provide numerical algorithms and basis functions that support function approximation, optimization, and numerical stability in MPC-RL algorithms.

### Matrix Operations

The `cholesky_added_multiple_identity()` function ensures positive definiteness of Hessian matrices by adding multiples of the identity matrix until Cholesky factorization succeeds. This is critical for second-order optimization methods.

```mermaid
graph TD
    subgraph "Cholesky Factorization with Regularization"
        INPUT["Matrix A"]
        CHECK["A positive definite?"]
        ADD_ID["A' = A + τI"]
        CHOL["Cholesky: L = chol(A')"]
        SUCCESS["Return L"]
        
        INPUT --> CHECK
        CHECK -->|No| ADD_ID
        ADD_ID --> CHOL
        CHOL -->|Success| SUCCESS
        CHOL -->|Failure| ADD_ID
        CHECK -->|Yes| CHOL
    end
    
    subgraph "Algorithm Parameters"
        BETA["β = 1e-3 (initial tolerance)"]
        TAU["τ = max(1.05*τ, β)"]
        MAXITER["maxiter = 1000"]
    end
    
    ADD_ID --> TAU
    TAU --> BETA
    CHOL --> MAXITER
```

*Sources: [src/mpcrl/util/math.py:56-94](), [tests/test_util.py:37-49]()*

### Basis Functions

The monomial utilities create polynomial basis functions for value function approximation in reinforcement learning:

| Function | Purpose | Output |
|----------|---------|--------|
| `monomial_powers()` | Generate power combinations for degree-k monomials | Matrix of powers |
| `monomials_basis_function()` | Create CasADi function for monomial basis | `casadi.Function` |

The `monomials_basis_function()` creates a function `Φ(s)` that maps input vectors to polynomial features, enabling linear function approximation of nonlinear value functions.

*Sources: [src/mpcrl/util/math.py:124-222](), [tests/test_util.py:51-105]()*

### Norm Calculations

The `dual_norm()` function computes dual norms essential for control barrier functions with input constraints. For a given norm order `p`, it computes the conjugate norm `q` where `1/p + 1/q = 1`.

```mermaid
graph TD
    subgraph "Dual Norm Computation"
        INPUT["Vector x, Order p"]
        CHECK_ORDER["Check norm order"]
        
        CASE_1["p = 1 → ‖x‖_∞"]
        CASE_2["p = 2 → ‖x‖_2"]
        CASE_INF["p = ∞ → ‖x‖_1"]
        CASE_GEN["General: q = p/(p-1)<br/>‖x‖_q"]
        
        INPUT --> CHECK_ORDER
        CHECK_ORDER --> CASE_1
        CHECK_ORDER --> CASE_2
        CHECK_ORDER --> CASE_INF
        CHECK_ORDER --> CASE_GEN
    end
```

*Sources: [src/mpcrl/util/math.py:274-305](), [tests/test_util.py:107-124]()*

## System Utilities

### Named Base Class

The `Named` class provides automatic naming functionality for agents and other objects, ensuring unique identifiers for debugging and logging purposes.

```mermaid
graph TD
    subgraph "Named Class Functionality"
        INIT["__init__(name=None)"]
        CHECK["name provided?"]
        AUTO_NAME["Generate: ClassName + counter"]
        SET_NAME["Set provided name"]
        
        INIT --> CHECK
        CHECK -->|No| AUTO_NAME
        CHECK -->|Yes| SET_NAME
    end
    
    subgraph "Usage Example"
        AGENT1["DummyAgent() → 'DummyAgent0'"]
        AGENT2["DummyAgent() → 'DummyAgent1'"]
        AGENT3["DummyAgent('custom') → 'custom'"]
    end
```

*Sources: [tests/test_util.py:12](), [tests/test_util.py:15-34]()*

### Iterator Utilities

The `bool_cycle()` function creates infinite iterators for controlling update frequencies and scheduling in RL algorithms.

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `frequency` | How often `True` appears | `frequency=3` → `[False, False, True, False, False, True, ...]` |
| `starts_with` | Initial value | `starts_with=True` → `[True, False, False, True, ...]` |

*Sources: [src/mpcrl/util/iters.py:7-31](), [tests/test_util.py:357-366]()*

### Random Seeding

The `mk_seed()` function generates random seeds for reproducible experiments, ensuring seeds are within the valid range `[0, 2^32)`.

*Sources: [tests/test_util.py:368-372]()*

## Utility Functions Summary

| Category | Key Functions | Primary Use Cases |
|----------|---------------|-------------------|
| **Control** | `lqr`, `dlqr`, `rk4`, `cbf`, `dcbf` | MPC controller design, safety constraints |
| **Mathematics** | `cholesky_added_multiple_identity`, `monomials_basis_function`, `dual_norm` | Optimization stability, function approximation |
| **System** | `Named`, `bool_cycle`, `mk_seed` | Object management, scheduling, reproducibility |

These utilities form the mathematical and algorithmic foundation that enables the higher-level MPC-RL algorithms to operate reliably and efficiently across different problem domains.

*Sources: [src/mpcrl/util/control.py](), [src/mpcrl/util/math.py](), [src/mpcrl/util/iters.py](), [tests/test_util.py]()*

---

