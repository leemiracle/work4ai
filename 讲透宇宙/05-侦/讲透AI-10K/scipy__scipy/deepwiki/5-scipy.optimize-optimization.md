<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 5 scipy.optimize - Optimization · fetched 2026-11-19 -->

# scipy.optimize - Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/benchmarks/linprog_benchmark_files/__init__.py](benchmarks/benchmarks/linprog_benchmark_files/__init__.py)
- [benchmarks/benchmarks/linprog_benchmark_files/milp_benchmarks.npz](benchmarks/benchmarks/linprog_benchmark_files/milp_benchmarks.npz)
- [benchmarks/benchmarks/linprog_benchmark_files/summary.txt](benchmarks/benchmarks/linprog_benchmark_files/summary.txt)
- [benchmarks/benchmarks/optimize_linprog.py](benchmarks/benchmarks/optimize_linprog.py)
- [benchmarks/benchmarks/optimize_milp.py](benchmarks/benchmarks/optimize_milp.py)
- [doc/source/tutorial/stats/plots/mgc_plot1.py](doc/source/tutorial/stats/plots/mgc_plot1.py)
- [doc/source/tutorial/stats/plots/mgc_plot2.py](doc/source/tutorial/stats/plots/mgc_plot2.py)
- [doc/source/tutorial/stats/plots/mgc_plot3.py](doc/source/tutorial/stats/plots/mgc_plot3.py)
- [doc/source/tutorial/stats/plots/mgc_plot4.py](doc/source/tutorial/stats/plots/mgc_plot4.py)
- [scipy/linalg/_testutils.py](scipy/linalg/_testutils.py)
- [scipy/optimize/__init__.py](scipy/optimize/__init__.py)
- [scipy/optimize/_lbfgsb_py.py](scipy/optimize/_lbfgsb_py.py)
- [scipy/optimize/_linprog.py](scipy/optimize/_linprog.py)
- [scipy/optimize/_linprog_ip.py](scipy/optimize/_linprog_ip.py)
- [scipy/optimize/_linprog_rs.py](scipy/optimize/_linprog_rs.py)
- [scipy/optimize/_linprog_simplex.py](scipy/optimize/_linprog_simplex.py)
- [scipy/optimize/_linprog_util.py](scipy/optimize/_linprog_util.py)
- [scipy/optimize/_minimize.py](scipy/optimize/_minimize.py)
- [scipy/optimize/_minpack_py.py](scipy/optimize/_minpack_py.py)
- [scipy/optimize/_nonlin.py](scipy/optimize/_nonlin.py)
- [scipy/optimize/_optimize.py](scipy/optimize/_optimize.py)
- [scipy/optimize/_remove_redundancy.py](scipy/optimize/_remove_redundancy.py)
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
- [scipy/optimize/tests/test__linprog_clean_inputs.py](scipy/optimize/tests/test__linprog_clean_inputs.py)
- [scipy/optimize/tests/test__remove_redundancy.py](scipy/optimize/tests/test__remove_redundancy.py)
- [scipy/optimize/tests/test__spectral.py](scipy/optimize/tests/test__spectral.py)
- [scipy/optimize/tests/test_cobyla.py](scipy/optimize/tests/test_cobyla.py)
- [scipy/optimize/tests/test_lbfgsb_hessinv.py](scipy/optimize/tests/test_lbfgsb_hessinv.py)
- [scipy/optimize/tests/test_linesearch.py](scipy/optimize/tests/test_linesearch.py)
- [scipy/optimize/tests/test_linprog.py](scipy/optimize/tests/test_linprog.py)
- [scipy/optimize/tests/test_minpack.py](scipy/optimize/tests/test_minpack.py)
- [scipy/optimize/tests/test_nonlin.py](scipy/optimize/tests/test_nonlin.py)
- [scipy/optimize/tests/test_optimize.py](scipy/optimize/tests/test_optimize.py)
- [scipy/optimize/tests/test_slsqp.py](scipy/optimize/tests/test_slsqp.py)
- [scipy/optimize/tests/test_tnc.py](scipy/optimize/tests/test_tnc.py)
- [scipy/optimize/tests/test_zeros.py](scipy/optimize/tests/test_zeros.py)
- [scipy/optimize/tnc.py](scipy/optimize/tnc.py)
- [scipy/optimize/zeros.py](scipy/optimize/zeros.py)

</details>



## Purpose and Scope

The `scipy.optimize` module provides a comprehensive suite of optimization and root-finding algorithms for Python. This page documents the high-level architecture of the optimization module, including its unified interfaces (`minimize`, `root`, `linprog`), method dispatch mechanisms, constraint handling infrastructure, and the relationships between different optimization subsystems.

For detailed information about specific optimization subsystems:
- General optimization framework and method dispatch: see [5.1](#5.1)
- Linear programming solvers and preprocessing: see [5.2](#5.2)

## Module Architecture Overview

The `scipy.optimize` module is organized around several unified interfaces that dispatch to specialized solver implementations. The architecture follows a consistent pattern: high-level interface functions accept problem definitions and method selection parameters, then delegate to method-specific implementations.

### High-Level API Organization

```mermaid
graph TB
    subgraph "User-Facing Interfaces"
        minimize["minimize()<br/>Multivariate minimization"]
        minimize_scalar["minimize_scalar()<br/>Univariate minimization"]
        root["root()<br/>Multivariate root finding"]
        root_scalar["root_scalar()<br/>Scalar root finding"]
        linprog["linprog()<br/>Linear programming"]
    end
    
    subgraph "Method Dispatch Layer"
        min_dispatch["Method Dispatch<br/>MINIMIZE_METHODS"]
        root_dispatch["Method Dispatch<br/>ROOT_METHODS"]
        lp_dispatch["Method Dispatch<br/>LINPROG_METHODS"]
    end
    
    subgraph "Solver Implementations"
        unconstrained["Unconstrained Solvers<br/>BFGS, CG, Newton-CG<br/>Powell, Nelder-Mead"]
        bounded["Bounded Solvers<br/>L-BFGS-B, TNC"]
        constrained["Constrained Solvers<br/>SLSQP, COBYLA, COBYQA<br/>trust-constr"]
        trust_region["Trust Region Solvers<br/>dogleg, trust-ncg<br/>trust-krylov, trust-exact"]
        
        hybr["hybr (MINPACK)"]
        lm["Levenberg-Marquardt"]
        nonlin_solvers["Nonlinear Solvers<br/>broyden1, broyden2<br/>anderson, krylov"]
        
        highs["HiGHS Solver"]
        interior_point["Interior-Point Method"]
        simplex_methods["Simplex Methods<br/>simplex, revised simplex"]
    end
    
    subgraph "Supporting Infrastructure"
        scalar_func["ScalarFunction<br/>Gradient/Hessian computation"]
        constraints_mod["Constraint Classes<br/>Bounds, LinearConstraint<br/>NonlinearConstraint"]
        optimize_result["OptimizeResult<br/>Result container"]
    end
    
    minimize --> min_dispatch
    min_dispatch --> unconstrained
    min_dispatch --> bounded
    min_dispatch --> constrained
    min_dispatch --> trust_region
    
    root --> root_dispatch
    root_dispatch --> hybr
    root_dispatch --> lm
    root_dispatch --> nonlin_solvers
    
    linprog --> lp_dispatch
    lp_dispatch --> highs
    lp_dispatch --> interior_point
    lp_dispatch --> simplex_methods
    
    minimize --> scalar_func
    minimize --> constraints_mod
    minimize --> optimize_result
    root --> optimize_result
    linprog --> optimize_result
```

**Sources:** [scipy/optimize/__init__.py:1-321](), [scipy/optimize/_minimize.py:1-50](), [scipy/optimize/_root.py:1-22](), [scipy/optimize/_linprog.py:37-39]()

### Core Classes and Result Objects

The module defines several core classes used across different optimization types:

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `OptimizeResult` | Container for optimization results | `x`, `fun`, `success`, `status`, `message`, `nit`, `nfev` |
| `OptimizeWarning` | Warning for optimization issues | Issued when convergence problems occur |
| `Bounds` | Simple bound constraints | `lb`, `ub` arrays for lower/upper bounds |
| `LinearConstraint` | Linear constraint definition | `A`, `lb`, `ub` for constraints `lb <= A@x <= ub` |
| `NonlinearConstraint` | Nonlinear constraint definition | `fun`, `lb`, `ub`, `jac`, `hess` |
| `ScalarFunction` | Function evaluation wrapper | Caches function, gradient, and Hessian evaluations |

**Sources:** [scipy/optimize/_optimize.py:112-154](), [scipy/optimize/_optimize.py:157-159](), [scipy/optimize/_constraints.py:1-600](), [scipy/optimize/_differentiable_functions.py:1-500]()

## Method Dispatch and Selection

### Minimize Method Dispatch

The `minimize()` function supports 15 different methods, automatically selecting an appropriate method based on problem characteristics when `method=None`:

```mermaid
graph TD
    minimize_call["minimize(fun, x0, method=None, ...)"]
    
    has_constraints{{"Has constraints?"}}
    has_bounds{{"Has bounds?"}}
    has_jac{{"Has jacobian?"}}
    
    trust_constr["method='trust-constr'<br/>General constrained optimizer"]
    slsqp["method='SLSQP'<br/>Sequential least squares"]
    lbfgsb["method='L-BFGS-B'<br/>Bounded quasi-Newton"]
    bfgs["method='BFGS'<br/>Unconstrained quasi-Newton"]
    
    minimize_call --> has_constraints
    has_constraints -->|"Yes"| trust_constr
    has_constraints -->|"No"| has_bounds
    has_bounds -->|"Yes"| lbfgsb
    has_bounds -->|"No"| has_jac
    has_jac -->|"Yes"| bfgs
    has_jac -->|"No"| bfgs
```

The actual method dispatch occurs in [scipy/optimize/_minimize.py:544-608]():

```python
MINIMIZE_METHODS = ['nelder-mead', 'powell', 'cg', 'bfgs', 'newton-cg',
                    'l-bfgs-b', 'tnc', 'cobyla', 'cobyqa', 'slsqp',
                    'trust-constr', 'dogleg', 'trust-ncg', 'trust-exact',
                    'trust-krylov']
```

Each method is implemented in a separate module and follows a consistent signature pattern.

**Sources:** [scipy/optimize/_minimize.py:42-50](), [scipy/optimize/_minimize.py:544-608]()

### Root Finding Method Dispatch

The `root()` function provides a unified interface for multivariate root finding:

```mermaid
graph TB
    root_call["root(fun, x0, method, jac, ...)"]
    
    method_select{{"method"}}
    
    hybr["hybr<br/>Modified Powell hybrid<br/>MINPACK implementation"]
    lm["lm<br/>Levenberg-Marquardt<br/>MINPACK implementation"]
    broyden["broyden1, broyden2<br/>Quasi-Newton methods"]
    anderson["anderson<br/>Anderson mixing"]
    krylov["krylov<br/>Krylov approximation"]
    dfsane["df-sane<br/>Derivative-free spectral"]
    
    root_call --> method_select
    method_select -->|"'hybr' (default)"| hybr
    method_select -->|"'lm'"| lm
    method_select -->|"'broyden1/2'"| broyden
    method_select -->|"'anderson'"| anderson
    method_select -->|"'krylov'"| krylov
    method_select -->|"'df-sane'"| dfsane
```

**Sources:** [scipy/optimize/_root.py:20-22](), [scipy/optimize/_root.py:25-340]()

### Linear Programming Method Dispatch

The `linprog()` function supports multiple LP solvers, with HiGHS as the default:

```mermaid
graph TB
    linprog_call["linprog(c, A_ub, b_ub, A_eq, b_eq,<br/>bounds, method, ...)"]
    
    method_select{{"method"}}
    
    highs["highs (default)<br/>Auto-select HiGHS solver"]
    highs_ds["highs-ds<br/>Dual simplex"]
    highs_ipm["highs-ipm<br/>Interior-point method"]
    interior["interior-point (legacy)<br/>Primal-dual path following"]
    revised["revised simplex (legacy)<br/>BGLU factorization"]
    simplex["simplex (legacy)<br/>Full tableau"]
    
    linprog_call --> method_select
    method_select -->|"'highs'"| highs
    method_select -->|"'highs-ds'"| highs_ds
    method_select -->|"'highs-ipm'"| highs_ipm
    method_select -->|"'interior-point'"| interior
    method_select -->|"'revised simplex'"| revised
    method_select -->|"'simplex'"| simplex
```

**Sources:** [scipy/optimize/_linprog.py:37-39](), [scipy/optimize/_linprog.py:178-690]()

## Constraint Handling Infrastructure

The module provides a sophisticated constraint handling system that converts between "old-style" dictionary constraints (for COBYLA/SLSQP) and "new-style" constraint objects (for trust-constr):

```mermaid
graph TB
    subgraph "Constraint Input Formats"
        old_dict["Old-Style Dict<br/>{'type': 'eq'/'ineq',<br/>'fun': callable,<br/>'jac': callable}"]
        new_bounds["Bounds Object<br/>lb, ub arrays"]
        new_linear["LinearConstraint<br/>A, lb, ub"]
        new_nonlinear["NonlinearConstraint<br/>fun, lb, ub, jac, hess"]
    end
    
    subgraph "Constraint Conversion"
        converter["old_constraint_to_new()<br/>new_constraint_to_old()"]
        standardizer["PreparedConstraint<br/>Standardizes format"]
    end
    
    subgraph "Method-Specific Handling"
        trust_constr_handler["trust-constr<br/>Uses PreparedConstraint"]
        slsqp_handler["SLSQP/COBYLA<br/>Uses dict format"]
        bounds_handler["L-BFGS-B/TNC/Powell<br/>Fixed variable removal"]
    end
    
    old_dict --> converter
    new_bounds --> standardizer
    new_linear --> standardizer
    new_nonlinear --> standardizer
    
    converter --> new_linear
    converter --> new_nonlinear
    
    standardizer --> trust_constr_handler
    old_dict --> slsqp_handler
    new_bounds --> bounds_handler
```

### Bounds Processing

Bounds are handled specially by several methods. The bounds processing includes:

1. **Conversion to standard form**: [scipy/optimize/_constraints.py:100-200]()
2. **Fixed variable detection**: Variables where `lb == ub` are detected and eliminated
3. **Infinite bounds handling**: `-np.inf` and `np.inf` are converted appropriately

**Sources:** [scipy/optimize/_constraints.py:1-600](), [scipy/optimize/_minimize.py:54-234]()

## ScalarFunction Infrastructure

The `ScalarFunction` class provides a unified interface for function evaluation with automatic gradient and Hessian computation:

```mermaid
graph LR
    subgraph "User Input"
        fun["fun(x, *args)"]
        jac["jac(x, *args)<br/>or '2-point', '3-point', 'cs'"]
        hess["hess(x, *args)<br/>or '2-point', '3-point', 'cs'"]
    end
    
    subgraph "ScalarFunction"
        cache["Function Value Cache"]
        grad_cache["Gradient Cache"]
        hess_cache["Hessian Cache"]
        fd_methods["Finite Difference Methods<br/>FD_METHODS"]
    end
    
    subgraph "Output to Solvers"
        f_val["fun(x)"]
        grad_val["grad(x)"]
        hess_val["hess(x)"]
        hessp_val["hessp(x, p)"]
    end
    
    fun --> cache
    jac --> grad_cache
    hess --> hess_cache
    
    jac -->|"string"| fd_methods
    hess -->|"string"| fd_methods
    
    cache --> f_val
    grad_cache --> grad_val
    hess_cache --> hess_val
    hess_cache --> hessp_val
```

The `ScalarFunction` is created by `_prepare_scalar_function()` in [scipy/optimize/_optimize.py:204-314]() and provides:

- **Caching**: Reuses function evaluations when computing gradients
- **Automatic differentiation**: Via finite differences when analytical derivatives not provided
- **Method selection**: `'2-point'`, `'3-point'`, `'cs'` (complex step)
- **Bounds awareness**: Finite difference steps respect bounds

**Sources:** [scipy/optimize/_optimize.py:204-314](), [scipy/optimize/_differentiable_functions.py:1-500]()

## Common Optimization Patterns

### Callback Handling

The module supports two callback signatures, detected via introspection:

1. **Legacy callback**: `callback(xk)` - receives current parameter vector
2. **New callback**: `callback(intermediate_result: OptimizeResult)` - receives full result object

Methods supporting the new callback are listed in `MINIMIZE_METHODS_NEW_CB` [scipy/optimize/_minimize.py:48-50]().

The callback wrapper is implemented in [scipy/optimize/_optimize.py:88-109]() and handles:
- Signature detection
- `StopIteration` exception for early termination
- Copying of arrays to prevent user modification

### Result Standardization

All optimizers return an `OptimizeResult` object with consistent fields:

```python
class OptimizeResult(_RichResult):
    """
    x : ndarray - The solution
    success : bool - Whether optimizer exited successfully
    status : int - Termination status
    message : str - Description of termination cause
    fun : float - Objective function value at x
    jac : ndarray - Jacobian at x (if available)
    hess : ndarray - Hessian at x (if available)
    nfev : int - Number of function evaluations
    njev : int - Number of Jacobian evaluations
    nit : int - Number of iterations
    """
```

**Sources:** [scipy/optimize/_optimize.py:112-154]()

## Module Organization and Deprecation

The module follows the public/private organization pattern described in [2.1](#2.1):

| Public Module | Private Implementation | Purpose |
|---------------|------------------------|---------|
| `optimize.py` | `_optimize.py` | Core optimization routines |
| `minpack.py` | `_minpack_py.py` | MINPACK wrappers (fsolve, leastsq) |
| `zeros.py` | `_zeros_py.py` | Scalar root finding |
| `lbfgsb.py` | `_lbfgsb_py.py` | L-BFGS-B implementation |
| `slsqp.py` | `_slsqp_py.py` | SLSQP implementation |
| `cobyla.py` | `_cobyla_py.py` | COBYLA implementation |
| `tnc.py` | `_tnc.py` | TNC implementation |
| `nonlin.py` | `_nonlin.py` | Nonlinear system solvers |

The public modules use `_sub_module_deprecation()` to issue warnings when importing from deprecated locations, guiding users to import from the `scipy.optimize` namespace.

**Sources:** [scipy/optimize/optimize.py:1-41](), [scipy/optimize/minpack.py:1-28](), [scipy/optimize/zeros.py:1-27]()

## Testing Strategy

The optimize module employs comprehensive testing across multiple dimensions:

1. **Known exact solutions**: Test problems with analytically known solutions
2. **External references**: Comparison with R, MATLAB, Boost implementations
3. **Method comparison**: Comparing multiple methods on the same problem
4. **Edge cases**: Infeasible problems, unbounded problems, degenerate cases
5. **Callback functionality**: Verifying callback invocation and termination
6. **Thread safety**: Testing concurrent optimization calls

The test suite for `minimize` is in [scipy/optimize/tests/test_optimize.py:1-12000](), using a base class `CheckOptimize` that defines standard test problems and verifies:
- Convergence to correct solution
- Function evaluation counts don't exceed known values
- Solution trajectory matches expected behavior

**Sources:** [scipy/optimize/tests/test_optimize.py:105-694](), [scipy/optimize/tests/test_linprog.py:1-5000](), [scipy/optimize/tests/test_zeros.py:1-1500]()

---

