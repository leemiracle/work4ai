<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page minimize() Method Dispatch and Options · fetched 2026-11-19 -->

# minimize() Method Dispatch and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scipy/linalg/_testutils.py](scipy/linalg/_testutils.py)
- [scipy/optimize/_lbfgsb_py.py](scipy/optimize/_lbfgsb_py.py)
- [scipy/optimize/_minimize.py](scipy/optimize/_minimize.py)
- [scipy/optimize/_minpack_py.py](scipy/optimize/_minpack_py.py)
- [scipy/optimize/_nonlin.py](scipy/optimize/_nonlin.py)
- [scipy/optimize/_optimize.py](scipy/optimize/_optimize.py)
- [scipy/optimize/_root.py](scipy/optimize/_root.py)
- [scipy/optimize/_root_scalar.py](scipy/optimize/_root_scalar.py)
- [scipy/optimize/_slsqp_py.py](scipy/optimize/_slsqp_py.py)
- [scipy/optimize/_spectral.py](scipy/optimize/_spectral.py)
- [scipy/optimize/_tnc.py](scipy/optimize/_tnc.py)
- [scipy/optimize/_tstutils.py](scipy/optimize/_tstutils.py)
- [scipy/optimize/_zeros_py.py](scipy/optimize/_zeros_py.py)
- [scipy/optimize/cobyla.py](scipy/optimize/cobyla.py)
- [scipy/optimize/lbfgsb.py](scipy/optimize/lbfgsb.py)
- [scipy/optimize/linesearch.py](scipy/optimize/linesearch.py)
- [scipy/optimize/minpack.py](scipy/optimize/minpack.py)
- [scipy/optimize/nonlin.py](scipy/optimize/nonlin.py)
- [scipy/optimize/optimize.py](scipy/optimize/optimize.py)
- [scipy/optimize/slsqp.py](scipy/optimize/slsqp.py)
- [scipy/optimize/tests/test__spectral.py](scipy/optimize/tests/test__spectral.py)
- [scipy/optimize/tests/test_cobyla.py](scipy/optimize/tests/test_cobyla.py)
- [scipy/optimize/tests/test_lbfgsb_hessinv.py](scipy/optimize/tests/test_lbfgsb_hessinv.py)
- [scipy/optimize/tests/test_linesearch.py](scipy/optimize/tests/test_linesearch.py)
- [scipy/optimize/tests/test_minpack.py](scipy/optimize/tests/test_minpack.py)
- [scipy/optimize/tests/test_nonlin.py](scipy/optimize/tests/test_nonlin.py)
- [scipy/optimize/tests/test_optimize.py](scipy/optimize/tests/test_optimize.py)
- [scipy/optimize/tests/test_slsqp.py](scipy/optimize/tests/test_slsqp.py)
- [scipy/optimize/tests/test_tnc.py](scipy/optimize/tests/test_tnc.py)
- [scipy/optimize/tests/test_zeros.py](scipy/optimize/tests/test_zeros.py)
- [scipy/optimize/tnc.py](scipy/optimize/tnc.py)
- [scipy/optimize/zeros.py](scipy/optimize/zeros.py)

</details>



This page documents the method dispatch mechanism and available options for the `minimize()` unified interface to scalar function minimization in SciPy. For root finding (solving F(x) = 0), see [Root Finding Methods](#5.1.2). For constraint standardization, see [Constraints and Bounds Processing](#5.1.3).

## Overview

The `minimize()` function provides a unified interface to 15 different minimization algorithms, automatically selecting an appropriate method based on problem characteristics or dispatching to a user-specified method. The function accepts a common set of parameters (objective function, initial guess, bounds, constraints) and routes them to the appropriate solver implementation.

Sources: [scipy/optimize/_minimize.py:54-587]()

## Method Dispatch Architecture

```mermaid
graph TB
    minimize["minimize(fun, x0, method=None)"]
    
    subgraph "Automatic Selection Logic"
        auto_check{"method is None?"}
        has_constraints{"Has constraints?"}
        has_bounds{"Has bounds?"}
        select_slsqp["method = 'SLSQP'"]
        select_lbfgsb["method = 'L-BFGS-B'"]
        select_bfgs["method = 'BFGS'"]
    end
    
    subgraph "Method Normalization"
        check_callable{"callable(method)?"}
        custom["meth = '_custom'"]
        normalize["meth = method.lower()"]
    end
    
    subgraph "Parameter Validation"
        validate_jac["Check if method supports jac"]
        validate_hess["Check if method supports hess"]
        validate_hessp["Check if method supports hessp"]
        validate_constraints["Check if method supports constraints"]
        validate_bounds["Check if method supports bounds"]
    end
    
    subgraph "Dispatch to Implementation"
        dispatch_table["Method dispatch table"]
        call_custom["Call custom callable"]
        call_minimizer["Call _minimize_* function"]
    end
    
    minimize --> auto_check
    auto_check -->|"Yes"| has_constraints
    auto_check -->|"No"| check_callable
    
    has_constraints -->|"Yes"| select_slsqp
    has_constraints -->|"No"| has_bounds
    has_bounds -->|"Yes"| select_lbfgsb
    has_bounds -->|"No"| select_bfgs
    
    select_slsqp --> check_callable
    select_lbfgsb --> check_callable
    select_bfgs --> check_callable
    
    check_callable -->|"Yes"| custom
    check_callable -->|"No"| normalize
    
    custom --> validate_jac
    normalize --> validate_jac
    
    validate_jac --> validate_hess
    validate_hess --> validate_hessp
    validate_hessp --> validate_constraints
    validate_constraints --> validate_bounds
    
    validate_bounds --> dispatch_table
    dispatch_table -->|"_custom"| call_custom
    dispatch_table -->|"other"| call_minimizer
```

Sources: [scipy/optimize/_minimize.py:599-650]()

### Automatic Method Selection

When `method=None`, the function selects an appropriate default based on problem structure:

| Problem Type | Selected Method | Reason |
|--------------|----------------|---------|
| Has constraints | `SLSQP` | Sequential Least Squares Programming handles general nonlinear constraints |
| Has bounds only | `L-BFGS-B` | Limited-memory BFGS efficient for bound-constrained problems |
| Unconstrained | `BFGS` | Quasi-Newton method with good general performance |

Sources: [scipy/optimize/_minimize.py:599-607]()

## Method Categories and Capabilities

```mermaid
graph LR
    subgraph "Derivative-Free Methods"
        nm["nelder-mead<br/>_minimize_neldermead"]
        powell["powell<br/>_minimize_powell"]
        cobyla["cobyla<br/>_minimize_cobyla"]
        cobyqa["cobyqa<br/>_minimize_cobyqa"]
    end
    
    subgraph "Gradient-Based Methods"
        cg["cg<br/>_minimize_cg"]
        bfgs["bfgs<br/>_minimize_bfgs"]
        lbfgsb["l-bfgs-b<br/>_minimize_lbfgsb"]
        tnc["tnc<br/>_minimize_tnc"]
        ncg["newton-cg<br/>_minimize_newtoncg"]
        slsqp["slsqp<br/>_minimize_slsqp"]
    end
    
    subgraph "Trust-Region Methods"
        dogleg["dogleg<br/>_minimize_dogleg"]
        trustncg["trust-ncg<br/>_minimize_trust_ncg"]
        trustkrylov["trust-krylov<br/>_minimize_trust_krylov"]
        trustexact["trust-exact<br/>_minimize_trustregion_exact"]
        trustconstr["trust-constr<br/>_minimize_trustregion_constr"]
    end
    
    supports_bounds["Supports Bounds"]
    supports_constraints["Supports Constraints"]
    requires_gradient["Requires Gradient"]
    requires_hessian["Requires Hessian"]
    
    nm --> supports_bounds
    powell --> supports_bounds
    lbfgsb --> supports_bounds
    tnc --> supports_bounds
    
    cobyla --> supports_constraints
    cobyqa --> supports_constraints
    slsqp --> supports_constraints
    trustconstr --> supports_constraints
    
    cg --> requires_gradient
    bfgs --> requires_gradient
    lbfgsb --> requires_gradient
    tnc --> requires_gradient
    ncg --> requires_gradient
    slsqp --> requires_gradient
    
    dogleg --> requires_hessian
    trustexact --> requires_hessian
```

Sources: [scipy/optimize/_minimize.py:42-50](), [scipy/optimize/_minimize.py:617-641]()

### Method Capabilities Matrix

| Method | Bounds | Constraints | Gradient | Hessian | Best For |
|--------|--------|------------|----------|---------|----------|
| `nelder-mead` | Yes | No | No | No | Derivative-free, small-scale |
| `powell` | Yes | No | No | No | Derivative-free, function discontinuities |
| `cg` | No | No | Yes | No | Large-scale unconstrained |
| `bfgs` | No | No | Yes | No | General unconstrained, moderate size |
| `newton-cg` | No | No | Yes | Optional | Large-scale, Hessian available |
| `l-bfgs-b` | Yes | No | Yes | No | Large-scale bound-constrained |
| `tnc` | Yes | No | Yes | No | Bound-constrained, truncated Newton |
| `cobyla` | Yes | Yes | No | No | Derivative-free, nonlinear constraints |
| `cobyqa` | Yes | Yes | No | No | Derivative-free, better than COBYLA |
| `slsqp` | Yes | Yes | Yes | No | Small/medium nonlinear programming |
| `trust-constr` | Yes | Yes | Yes | Optional | Versatile, large-scale constrained |
| `dogleg` | No | No | Yes | Yes | Small-scale, positive definite Hessian |
| `trust-ncg` | No | No | Yes | Yes/hessp | Large-scale unconstrained |
| `trust-krylov` | No | No | Yes | Yes/hessp | Large-scale, indefinite Hessian |
| `trust-exact` | No | No | Yes | Yes | Most accurate for medium-scale |

Sources: [scipy/optimize/_minimize.py:249-376]()

## Method-Specific Options

Each minimization method accepts a set of common options plus method-specific options through the `options` dictionary parameter.

### Common Options

All methods except TNC accept:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `maxiter` | int | Varies | Maximum number of iterations |
| `disp` | bool | False | Print convergence messages |

TNC uses `maxfun` instead of `maxiter` for historical reasons.

Sources: [scipy/optimize/_minimize.py:197-209]()

### Derivative-Free Methods Options

#### Nelder-Mead

```mermaid
graph LR
    nm_options["Nelder-Mead Options"]
    
    nm_options --> xatol["xatol: float<br/>Absolute x tolerance<br/>Default: 1e-4"]
    nm_options --> fatol["fatol: float<br/>Absolute f tolerance<br/>Default: 1e-4"]
    nm_options --> adaptive["adaptive: bool<br/>Use adaptive parameters<br/>for high dimensions<br/>Default: False"]
    nm_options --> initial_simplex["initial_simplex: ndarray<br/>User-provided initial<br/>simplex (N+1, N)"]
    
    style nm_options fill:#f9f9f9
```

The `adaptive` parameter is crucial for high-dimensional problems (>10 dimensions) as it adjusts the simplex expansion/contraction parameters based on dimensionality.

Sources: [scipy/optimize/_optimize.py:700-704]()

#### Powell

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `xtol` | float | 1e-4 | Relative tolerance in x |
| `ftol` | float | 1e-4 | Relative tolerance in f |
| `direc` | ndarray | Identity basis | Initial direction set for search |

When `bounds` are provided, Powell performs bounded line searches. If starting point is outside bounds and `direc` does not span the space, convergence may fail.

Sources: [scipy/optimize/_optimize.py:1814-1829]()

### Gradient-Based Methods Options

#### CG (Conjugate Gradient)

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `gtol` | float | 1e-5 | Gradient norm stopping criterion |
| `norm` | float | inf | Order of vector norm for convergence check |
| `eps` | float | sqrt(machine_eps) | Step size for finite difference gradient |
| `c1` | float | 1e-4 | Armijo condition parameter |
| `c2` | float | 0.4 | Wolfe condition parameter (must be > c1) |

The Polak-Ribiere variant of CG is used with automatic restarts when search direction becomes poorly conditioned.

Sources: [scipy/optimize/_optimize.py:1221-1234]()

#### BFGS

```mermaid
graph TB
    bfgs_opts["BFGS Options"]
    
    subgraph "Convergence Control"
        gtol["gtol: float = 1e-5<br/>Gradient norm tolerance"]
        xrtol["xrtol: float = 0<br/>Relative x change tolerance"]
    end
    
    subgraph "Line Search Control"
        c1["c1: float = 1e-4<br/>Armijo parameter"]
        c2["c2: float = 0.9<br/>Wolfe curvature parameter"]
    end
    
    subgraph "Initial Approximation"
        hess_inv0["hess_inv0: ndarray<br/>Initial inverse Hessian<br/>Must be positive definite"]
    end
    
    subgraph "Numerical Gradient"
        eps["eps: float<br/>Finite difference step"]
    end
    
    bfgs_opts --> gtol
    bfgs_opts --> xrtol
    bfgs_opts --> c1
    bfgs_opts --> c2
    bfgs_opts --> hess_inv0
    bfgs_opts --> eps
```

The `hess_inv0` parameter allows providing an initial inverse Hessian approximation. It must be positive definite (checked via Cholesky decomposition). A smaller value (e.g., `0.01 * np.eye(n)`) makes the algorithm more conservative initially.

The `xrtol` parameter (added in recent versions) provides an alternative stopping criterion based on relative change in x rather than gradient norm.

Sources: [scipy/optimize/_optimize.py:1419-1449](), [scipy/optimize/tests/test_optimize.py:241-273]()

#### L-BFGS-B

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `ftol` | float | 2.22e-9 | Function value tolerance (factr * machine_eps) |
| `gtol` | float | 1e-5 | Projected gradient tolerance |
| `maxcor` | int | 10 | Maximum variable metric corrections (memory) |
| `maxls` | int | 20 | Maximum line search steps per iteration |
| `eps` | float | 1e-8 | Finite difference step for numerical gradient |

The `maxcor` parameter controls memory usage: higher values store more correction pairs for better Hessian approximation but use more memory. Typical values range from 3-20.

Sources: [scipy/optimize/_lbfgsb_py.py:94-170]()

#### Newton-CG

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `xtol` | float | 1e-5 | Average relative error in solution |
| `eps` | float | sqrt(machine_eps) | Finite difference step for gradient/Hessian |

Requires gradient. Can accept Hessian (`hess`) or Hessian-vector product (`hessp`). If neither provided, uses finite differences on gradient to compute Hessian-vector products.

Sources: [scipy/optimize/_optimize.py:2088-2117]()

#### TNC

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `eps` | float | 1e-8 | Finite difference step size |
| `scale` | list | None | Scaling factors for variables |
| `offset` | float | None | Value to subtract from each variable |
| `mesg_num` | int | None | Bit-encoded message control |
| `maxCGit` | int | -1 | Maximum CG iterations per main iteration (-1=auto) |
| `eta` | float | -1 | Line search severity (-1=auto) |
| `stepmx` | float | 0 | Maximum step size |
| `accuracy` | float | 0 | Relative precision (0=machine precision) |
| `minfev` | float | 0 | Minimum function value estimate |
| `ftol` | float | -1 | Function tolerance (-1=auto) |
| `xtol` | float | -1 | x tolerance (-1=auto) |
| `gtol` | float | -1 | Gradient tolerance (-1=auto) |
| `rescale` | float | -1 | Rescaling frequency (-1=auto) |
| `maxfun` | int | Varies | Maximum function evaluations |

TNC is unique in using `maxfun` instead of `maxiter` and having extensive parameter tuning options that are usually left at default (-1 for auto).

Sources: [scipy/optimize/_tnc.py:73-193]()

### Constrained Methods Options

#### COBYLA

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `rhobeg` | float | 1.0 | Initial trust region radius |
| `rhoend` | float | 1e-4 | Final trust region radius |
| `catol` | float | 2e-4 | Constraint absolute tolerance |

Uses PRIMA implementation. Trust region radius decreases from `rhobeg` to `rhoend` during optimization. Smaller `rhoend` gives more accurate but slower convergence.

Sources: [scipy/optimize/_cobyla_py.py:13-110]()

#### COBYQA

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `rhobeg` | float | 1.0 | Initial trust region radius |
| `rhoend` | float | 1e-6 | Final trust region radius |
| `f_target` | float | -inf | Target function value |

Newer derivative-free method with quadratic approximations, generally better than COBYLA.

Sources: [scipy/optimize/_cobyqa_py.py:13-72]()

#### SLSQP

```mermaid
graph TB
    slsqp_opts["SLSQP Options"]
    
    slsqp_opts --> ftol["ftol: float = 1e-6<br/>Function precision goal"]
    slsqp_opts --> eps["eps: float = 1.49e-8<br/>Finite difference step"]
    slsqp_opts --> finite_diff_rel_step["finite_diff_rel_step<br/>Relative FD step for jac"]
    
    constraint_types["Constraint Types"]
    constraint_types --> eq["type: 'eq'<br/>Equality: c(x) = 0"]
    constraint_types --> ineq["type: 'ineq'<br/>Inequality: c(x) >= 0"]
    
    constraint_dict["Constraint Dict"]
    constraint_dict --> fun["fun: callable<br/>Constraint function"]
    constraint_dict --> jac_c["jac: callable<br/>Constraint Jacobian"]
    constraint_dict --> args["args: tuple<br/>Extra arguments"]
```

SLSQP accepts both old-style constraint dictionaries and new-style `LinearConstraint`/`NonlinearConstraint` objects. Old-style constraints are converted internally.

Sources: [scipy/optimize/_slsqp_py.py:204-344]()

#### trust-constr

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `gtol` | float | 1e-8 | Gradient tolerance |
| `xtol` | float | 1e-8 | x tolerance |
| `barrier_tol` | float | 1e-8 | Barrier parameter tolerance |
| `sparse_jacobian` | bool | None | Enable sparse Jacobian |
| `initial_constr_penalty` | float | 1.0 | Initial constraint penalty |
| `initial_tr_radius` | float | 1.0 | Initial trust region radius |
| `initial_barrier_parameter` | float | 0.1 | Initial barrier parameter |
| `initial_barrier_tolerance` | float | 0.1 | Initial barrier tolerance |
| `factorization_method` | str | None | Jacobian factorization method |
| `maxiter` | int | 1000 | Maximum iterations |
| `verbose` | int | 0 | Verbosity level (0-3) |
| `finite_diff_rel_step` | array | None | Relative finite difference step |

Most versatile constrained optimizer. Switches between Byrd-Omojokun Trust-Region SQP (equality constraints) and trust-region interior point method (inequality constraints).

Sources: [scipy/optimize/_trustregion_constr/minimize_trustregion_constr.py:97-180]()

### Trust-Region Methods Options

#### Dogleg

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `initial_trust_radius` | float | 1.0 | Initial trust region radius |
| `max_trust_radius` | float | 1000.0 | Maximum trust region radius |
| `eta` | float | 0.15 | Trust region update threshold |
| `gtol` | float | 1e-5 | Gradient norm tolerance |

Requires positive definite Hessian. Faster than `trust-exact` but less robust.

Sources: [scipy/optimize/_trustregion_dogleg.py:10-60]()

#### trust-ncg

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `initial_trust_radius` | float | 1.0 | Initial trust region radius |
| `max_trust_radius` | float | 1000.0 | Maximum trust region radius |
| `eta` | float | 0.15 | Trust region update threshold |
| `gtol` | float | 1e-5 | Gradient norm tolerance |

Uses Newton-CG to solve trust region subproblem. Suitable for large-scale problems.

Sources: [scipy/optimize/_trustregion_ncg.py:10-45]()

#### trust-krylov

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `initial_trust_radius` | float | 1.0 | Initial trust region radius |
| `max_trust_radius` | float | 1000.0 | Maximum trust region radius |
| `eta` | float | 0.15 | Trust region update threshold |
| `gtol` | float | 1e-5 | Gradient norm tolerance |
| `inexact` | bool | True | Use inexact Krylov solve |

Uses Generalized Lanczos Trust-Region (GLTR) method. Handles indefinite Hessians better than `trust-ncg`, recommended for medium/large-scale problems.

Sources: [scipy/optimize/_trustregion_krylov.py:13-70]()

#### trust-exact

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `initial_trust_radius` | float | 1.0 | Initial trust region radius |
| `max_trust_radius` | float | 1000.0 | Maximum trust region radius |
| `eta` | float | 0.15 | Trust region update threshold |
| `gtol` | float | 1e-5 | Gradient norm tolerance |

Solves trust region subproblem almost exactly. Most accurate but computationally expensive. Recommended for small/medium problems where high accuracy is needed.

Sources: [scipy/optimize/_trustregion_exact.py:14-75]()

## Method Dispatch Implementation

```mermaid
graph TB
    dispatch_start["Method Dispatch Start<br/>meth = method.lower()"]
    
    subgraph "Unconstrained Methods"
        nm_check{"meth == 'nelder-mead'?"}
        powell_check{"meth == 'powell'?"}
        cg_check{"meth == 'cg'?"}
        bfgs_check{"meth == 'bfgs'?"}
        ncg_check{"meth == 'newton-cg'?"}
        
        nm_call["_minimize_neldermead(...)"]
        powell_call["_minimize_powell(...)"]
        cg_call["_minimize_cg(...)"]
        bfgs_call["_minimize_bfgs(...)"]
        ncg_call["_minimize_newtoncg(...)"]
    end
    
    subgraph "Bound-Constrained Methods"
        lbfgsb_check{"meth == 'l-bfgs-b'?"}
        tnc_check{"meth == 'tnc'?"}
        
        lbfgsb_call["_minimize_lbfgsb(...)"]
        tnc_call["_minimize_tnc(...)"]
    end
    
    subgraph "Constrained Methods"
        cobyla_check{"meth == 'cobyla'?"}
        cobyqa_check{"meth == 'cobyqa'?"}
        slsqp_check{"meth == 'slsqp'?"}
        trustconstr_check{"meth == 'trust-constr'?"}
        
        cobyla_call["_minimize_cobyla(...)"]
        cobyqa_call["_minimize_cobyqa(...)"]
        slsqp_call["_minimize_slsqp(...)"]
        trustconstr_call["_minimize_trustregion_constr(...)"]
    end
    
    subgraph "Trust-Region Methods"
        dogleg_check{"meth == 'dogleg'?"}
        trustncg_check{"meth == 'trust-ncg'?"}
        trustkrylov_check{"meth == 'trust-krylov'?"}
        trustexact_check{"meth == 'trust-exact'?"}
        
        dogleg_call["_minimize_dogleg(...)"]
        trustncg_call["_minimize_trust_ncg(...)"]
        trustkrylov_call["_minimize_trust_krylov(...)"]
        trustexact_call["_minimize_trustregion_exact(...)"]
    end
    
    dispatch_start --> nm_check
    nm_check -->|Yes| nm_call
    nm_check -->|No| powell_check
    powell_check -->|Yes| powell_call
    powell_check -->|No| cg_check
    cg_check -->|Yes| cg_call
    cg_check -->|No| bfgs_check
    bfgs_check -->|Yes| bfgs_call
    bfgs_check -->|No| ncg_check
    ncg_check -->|Yes| ncg_call
    ncg_check -->|No| lbfgsb_check
    lbfgsb_check -->|Yes| lbfgsb_call
    lbfgsb_check -->|No| tnc_check
    tnc_check -->|Yes| tnc_call
    tnc_check -->|No| cobyla_check
    cobyla_check -->|Yes| cobyla_call
    cobyla_check -->|No| cobyqa_check
    cobyqa_check -->|Yes| cobyqa_call
    cobyqa_check -->|No| slsqp_check
    slsqp_check -->|Yes| slsqp_call
    slsqp_check -->|No| trustconstr_check
    trustconstr_check -->|Yes| trustconstr_call
    trustconstr_check -->|No| dogleg_check
    dogleg_check -->|Yes| dogleg_call
    dogleg_check -->|No| trustncg_check
    trustncg_check -->|Yes| trustncg_call
    trustncg_check -->|No| trustkrylov_check
    trustkrylov_check -->|Yes| trustkrylov_call
    trustkrylov_check -->|No| trustexact_check
    trustexact_check -->|Yes| trustexact_call
```

The dispatch mechanism follows a simple if-elif chain that checks the normalized method string and calls the corresponding implementation function with appropriate parameters.

Sources: [scipy/optimize/_minimize.py:650-890]()

## Gradient Approximation

When the user does not provide an analytical gradient, several methods support automatic gradient approximation via finite differences:

```mermaid
graph TB
    jac_param["jac Parameter Value"]
    
    jac_param -->|"None or False"| auto["Automatic FD<br/>2-point absolute step"]
    jac_param -->|"'2-point'"| fd2["2-point FD<br/>relative step"]
    jac_param -->|"'3-point'"| fd3["3-point FD<br/>relative step"]
    jac_param -->|"'cs'"| cs["Complex-step<br/>differentiation"]
    jac_param -->|"callable"| user["User-provided<br/>gradient function"]
    jac_param -->|"True"| combined["Function returns<br/>(f, g) tuple"]
    
    scalar_func["ScalarFunction<br/>_prepare_scalar_function()"]
    
    auto --> scalar_func
    fd2 --> scalar_func
    fd3 --> scalar_func
    cs --> scalar_func
    user --> scalar_func
    combined --> memoize["MemoizeJac<br/>wrapper"]
    memoize --> scalar_func
```

The `ScalarFunction` class in `_differentiable_functions.py` handles gradient (and Hessian) approximation uniformly. The complex-step method (`'cs'`) requires that the objective function can handle complex inputs and is potentially more accurate than finite differences.

Sources: [scipy/optimize/_optimize.py:204-314](), [scipy/optimize/_differentiable_functions.py:1-300]()

## Callback Interface

Most methods support two callback interfaces:

```mermaid
graph TB
    callback["callback Parameter"]
    
    callback --> inspect["Introspect callback<br/>signature"]
    
    inspect -->|"Has 'intermediate_result'<br/>parameter"| new_style["New-Style Callback<br/>callback(intermediate_result=res)"]
    inspect -->|"No special parameters"| old_style["Old-Style Callback<br/>callback(xk)"]
    
    new_style --> receives_result["Receives OptimizeResult<br/>with .x and .fun attributes"]
    old_style --> receives_x["Receives current<br/>parameter vector xk"]
    
    both --> can_halt["Callback can raise<br/>StopIteration to halt"]
    
    receives_result --> both
    receives_x --> both
    
    exception["TNC, COBYLA, COBYQA"]
    exception --> no_new_style["Do not support<br/>new-style callbacks"]
```

The new-style callback interface (with `intermediate_result` parameter) provides more information and is recommended. The old-style interface is maintained for backward compatibility.

Sources: [scipy/optimize/_optimize.py:88-109](), [scipy/optimize/_minimize.py:210-233]()

## Tolerance and Stopping Criteria

Different methods use different stopping criteria:

| Method Category | Primary Criterion | Secondary Criterion |
|-----------------|-------------------|---------------------|
| Derivative-free | `xatol`, `fatol` (absolute tolerances) | `maxfev`, `maxiter` |
| Gradient-based | `gtol` (gradient norm) | `ftol`, `xtol`, `xrtol` |
| Trust-region | `gtol` (gradient norm) | Trust region radius threshold |
| Constrained | Constraint satisfaction + optimality | KKT conditions approximation |

The `tol` parameter in `minimize()` sets multiple solver-specific tolerances to the same value, but for fine control, use method-specific options.

Sources: [scipy/optimize/_minimize.py:192-196]()

## Performance Considerations

### Method Selection Guidelines

1. **Small problems (<100 variables), no derivatives**: `nelder-mead`, `powell`
2. **Small problems, gradient available**: `bfgs`, `trust-exact`
3. **Large problems, gradient only**: `cg`, `l-bfgs-b` (if bounded)
4. **Large problems, Hessian-vector product**: `trust-ncg`, `trust-krylov`
5. **Nonlinear constraints**: `trust-constr` (best), `slsqp` (faster but less robust)
6. **Derivative-free with constraints**: `cobyqa` (recommended), `cobyla` (legacy)

### Memory Usage

- **BFGS**: Stores full n×n approximate Hessian (O(n²) memory)
- **L-BFGS-B**: Stores only `maxcor` correction pairs (O(n×maxcor) memory)
- **Trust-region**: Memory depends on subproblem solver and Hessian representation
- **Derivative-free**: Memory for simplex or interpolation model

Sources: [scipy/optimize/_minimize.py:249-376](), [scipy/optimize/_lbfgsb_py.py:94-126]()

## Return Value Structure

All methods return an `OptimizeResult` object with standardized attributes:

```mermaid
graph TB
    result["OptimizeResult"]
    
    result --> common["Common Attributes"]
    result --> method_specific["Method-Specific Attributes"]
    
    common --> x["x: ndarray<br/>Solution vector"]
    common --> success["success: bool<br/>Convergence flag"]
    common --> status["status: int<br/>Status code"]
    common --> message["message: str<br/>Termination description"]
    common --> fun["fun: float<br/>Objective value at x"]
    common --> nfev["nfev: int<br/>Function evaluations"]
    common --> nit["nit: int<br/>Iterations"]
    
    method_specific --> jac["jac: ndarray<br/>Gradient at x<br/>(gradient methods)"]
    method_specific --> hess_inv["hess_inv: ndarray/LinearOperator<br/>Inverse Hessian approx<br/>(BFGS, L-BFGS-B)"]
    method_specific --> njev["njev: int<br/>Gradient evaluations"]
    method_specific --> nhev["nhev: int<br/>Hessian evaluations"]
    method_specific --> maxcv["maxcv: float<br/>Max constraint violation<br/>(constrained methods)"]
```

Sources: [scipy/optimize/_optimize.py:112-154]()

---

