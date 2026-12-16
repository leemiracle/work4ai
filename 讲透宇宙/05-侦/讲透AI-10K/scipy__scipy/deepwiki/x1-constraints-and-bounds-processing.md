<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Constraints and Bounds Processing · fetched 2026-11-19 -->

# Constraints and Bounds Processing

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



## Purpose and Scope

This document describes the constraint and bounds processing subsystem within scipy.optimize's minimization framework. It covers:
- Dual representation systems (old-style vs. new-style formats)
- Conversion utilities between formats
- Constraint standardization via `PreparedConstraint`
- Method-specific handling and compatibility
- Fixed variable removal optimization

For information about the overall `minimize()` dispatch mechanism, see [minimize() Method Dispatch and Options](#5.1.1). For root finding methods, see [Root Finding Methods](#5.1.2).

Sources: [scipy/optimize/_minimize.py:1-60]()

## Bounds and Constraints: Dual Format System

The optimization framework supports two parallel systems for specifying bounds and constraints to maintain backward compatibility while enabling modern features.

```mermaid
graph TB
    subgraph "Old-Style Format (Legacy)"
        OldBounds["Bounds: List of tuples<br/>[(min, max), ...]"]
        OldConstraints["Constraints: List of dicts<br/>[{'type': 'eq'/'ineq', 'fun': ...}]"]
    end
    
    subgraph "New-Style Format (Modern)"
        NewBounds["Bounds: Bounds class<br/>Bounds(lb, ub, keep_feasible)"]
        NewConstraints["Constraints: Constraint objects<br/>LinearConstraint, NonlinearConstraint"]
    end
    
    subgraph "Conversion Layer"
        old_bound_to_new["old_bound_to_new()"]
        new_bounds_to_old["new_bounds_to_old()"]
        old_constraint_to_new["old_constraint_to_new()"]
        new_constraint_to_old["new_constraint_to_old()"]
    end
    
    OldBounds --> old_bound_to_new
    old_bound_to_new --> NewBounds
    NewBounds --> new_bounds_to_old
    new_bounds_to_old --> OldBounds
    
    OldConstraints --> old_constraint_to_new
    old_constraint_to_new --> NewConstraints
    NewConstraints --> new_constraint_to_old
    new_constraint_to_old --> OldConstraints
    
    subgraph "Method Implementations"
        Legacy["COBYLA, SLSQP<br/>(use old-style)"]
        Modern["trust-constr<br/>(use new-style)"]
        BoundsOnly["L-BFGS-B, TNC, Powell<br/>(bounds only)"]
    end
    
    OldConstraints --> Legacy
    NewConstraints --> Modern
    OldBounds --> BoundsOnly
    NewBounds --> BoundsOnly
```

Sources: [scipy/optimize/_minimize.py:36-39](), [scipy/optimize/_minimize.py:158-191]()

## Bounds Representation and Processing

### Bounds Class and Format Conversion

**Old-Style Bounds Format**
```python
# Sequence of (min, max) tuples
bounds = [(x0_min, x0_max), (x1_min, x1_max), ...]
# Use None or ±np.inf for unbounded
bounds = [(0, 1), (None, 5), (-np.inf, np.inf)]
```

**New-Style Bounds Class**
```python
from scipy.optimize import Bounds
bounds = Bounds(lb=[x0_min, x1_min, ...], 
                ub=[x0_max, x1_max, ...],
                keep_feasible=[True, False, ...])
```

The `Bounds` class provides:
- **Array-based specification**: More efficient for large problems
- **keep_feasible flag**: Ensures iterates remain strictly within bounds
- **Vectorized operations**: Easier manipulation and validation

Sources: [scipy/optimize/_minimize.py:158-166](), [scipy/optimize/_constraints.py]() (referenced via import)

### Bounds Processing Flow

```mermaid
graph TB
    Input["User specifies bounds<br/>(tuple list or Bounds object)"]
    
    Detect{"Detect format"}
    
    OldPath["Old-style:<br/>[(min, max), ...]"]
    NewPath["New-style:<br/>Bounds(lb, ub)"]
    
    NeedNew{"Method needs<br/>new format?"}
    NeedOld{"Method needs<br/>old format?"}
    
    ConvertToNew["old_bound_to_new()"]
    ConvertToOld["new_bounds_to_old()"]
    
    FixedVarCheck{"Check for fixed<br/>variables"}
    
    RemoveFixed["Remove fixed variables<br/>(lb[i] == ub[i])"]
    KeepAll["Keep all variables"]
    
    MethodImpl["Pass to method<br/>implementation"]
    
    Input --> Detect
    Detect --> OldPath
    Detect --> NewPath
    
    OldPath --> NeedNew
    NewPath --> NeedOld
    
    NeedNew -->|"Yes"| ConvertToNew
    NeedNew -->|"No"| FixedVarCheck
    NeedOld -->|"Yes"| ConvertToOld
    NeedOld -->|"No"| FixedVarCheck
    
    ConvertToNew --> FixedVarCheck
    ConvertToOld --> FixedVarCheck
    
    FixedVarCheck -->|"Has fixed vars"| RemoveFixed
    FixedVarCheck -->|"All free"| KeepAll
    
    RemoveFixed --> MethodImpl
    KeepAll --> MethodImpl
```

Sources: [scipy/optimize/_minimize.py:588-650]()

### Fixed Variable Removal Optimization

Some optimization algorithms (particularly L-BFGS-B and TNC) handle fixed variables inefficiently. The framework can remove variables where `lb[i] == ub[i]`, solve the reduced problem, and reconstruct the full solution.

```mermaid
graph LR
    FullProblem["Full Problem<br/>x ∈ ℝⁿ<br/>some variables fixed"]
    
    Analyze["Identify fixed variables:<br/>I_fixed = {i : lb[i] = ub[i]}<br/>I_free = {i : lb[i] < ub[i]}"]
    
    Reduce["Reduced Problem<br/>x_free ∈ ℝⁿ⁻ᵏ<br/>k = |I_fixed|"]
    
    Solve["Solve for x_free"]
    
    Reconstruct["Reconstruct full solution:<br/>x[I_fixed] = fixed_values<br/>x[I_free] = x_free"]
    
    FullProblem --> Analyze
    Analyze --> Reduce
    Reduce --> Solve
    Solve --> Reconstruct
```

**Benefits:**
- Reduced memory footprint
- Fewer function evaluations
- Better conditioning (no singular directions)
- Particularly effective for L-BFGS-B's limited-memory Hessian approximation

Sources: [scipy/optimize/_lbfgsb_py.py:94-276]()

## Constraint Representation and Processing

### Old-Style Constraint Format (Dictionary-Based)

Used by COBYLA and SLSQP methods:

```python
constraints = [
    {'type': 'eq', 'fun': constraint_function},      # equality
    {'type': 'ineq', 'fun': constraint_function},    # inequality
    {'type': 'eq', 'fun': f, 'jac': jacobian_f},    # with Jacobian
    {'type': 'ineq', 'fun': g, 'args': (a, b)}      # with args
]
```

**Dictionary Fields:**
- `type`: `'eq'` for equality (`fun(x) = 0`), `'ineq'` for inequality (`fun(x) ≥ 0`)
- `fun`: Callable that returns constraint value(s)
- `jac`: (Optional) Callable that returns Jacobian of constraint
- `args`: (Optional) Extra arguments passed to `fun` and `jac`

**Interpretation:**
- Equality: Constraint satisfied when `fun(x) == 0`
- Inequality: Constraint satisfied when `fun(x) >= 0`

Sources: [scipy/optimize/_minimize.py:167-191]()

### New-Style Constraint Format (Class-Based)

Used by trust-constr, COBYQA, and COBYLA (newer interface):

```python
from scipy.optimize import LinearConstraint, NonlinearConstraint

# Linear constraint: lb <= A @ x <= ub
lc = LinearConstraint(A, lb, ub, keep_feasible=False)

# Nonlinear constraint: lb <= fun(x) <= ub
nc = NonlinearConstraint(fun, lb, ub, jac=jac, hess=hess, 
                         keep_feasible=False)
```

**Advantages:**
- Unified representation for equality and inequality via bounds
- Supports **bounded constraints**: `lb ≤ c(x) ≤ ub`
- Explicit Hessian support for second-order methods
- Sparse matrix support for large-scale problems
- `keep_feasible` flag for strict feasibility maintenance

Sources: [scipy/optimize/_minimize.py:167-176]()

### Constraint Type Mapping

```mermaid
graph TB
    subgraph "Old-Style<br/>Dictionary Format"
        OldEq["type='eq'<br/>fun(x) = 0"]
        OldIneq["type='ineq'<br/>fun(x) >= 0"]
    end
    
    subgraph "New-Style<br/>Constraint Objects"
        NewEq["NonlinearConstraint<br/>fun, lb=0, ub=0"]
        NewIneq["NonlinearConstraint<br/>fun, lb=0, ub=∞"]
        NewBounded["NonlinearConstraint<br/>fun, lb=a, ub=b"]
        NewLinEq["LinearConstraint<br/>A, lb=b, ub=b"]
        NewLinIneq["LinearConstraint<br/>A, lb=c, ub=∞"]
    end
    
    OldEq -->|"old_constraint_to_new()"| NewEq
    OldIneq -->|"old_constraint_to_new()"| NewIneq
    
    NewEq -->|"new_constraint_to_old()"| OldEq
    NewIneq -->|"new_constraint_to_old()"| OldIneq
    
    NewBounded -.->|"CANNOT CONVERT<br/>to old format"| X["❌"]
```

**Key Limitation:** Bounded constraints (`1 ≤ c(x) ≤ 5`) cannot be represented in old-style format, which only supports equalities and one-sided inequalities.

Sources: [scipy/optimize/_constraints.py]() (via import at [scipy/optimize/_minimize.py:36-39]())

### PreparedConstraint Standardization

The `PreparedConstraint` class provides a uniform interface for constraint evaluation regardless of the original format.

```mermaid
graph TB
    subgraph "Input Formats"
        OldDict["Old-style dict<br/>{'type': 'eq'/'ineq', 'fun': ...}"]
        LinCon["LinearConstraint<br/>(A, lb, ub)"]
        NonlinCon["NonlinearConstraint<br/>(fun, lb, ub, jac, hess)"]
    end
    
    Prepare["PreparedConstraint<br/>Standardization"]
    
    OldDict --> Prepare
    LinCon --> Prepare
    NonlinCon --> Prepare
    
    subgraph "Standardized Interface"
        Fun["fun(x)<br/>Evaluate constraint"]
        Jac["jac(x)<br/>Evaluate Jacobian"]
        Hess["hess(x, v)<br/>Evaluate Hessian"]
        Bounds["lb, ub<br/>Constraint bounds"]
        Sparse["sparse_jacobian<br/>Use sparse matrices?"]
    end
    
    Prepare --> Fun
    Prepare --> Jac
    Prepare --> Hess
    Prepare --> Bounds
    Prepare --> Sparse
```

**PreparedConstraint Features:**
- **Unified API**: Same interface regardless of input format
- **Lazy evaluation**: Caches function/Jacobian/Hessian values
- **Finite differences**: Automatically approximates derivatives if not provided
- **Sparse support**: Efficient handling of sparse Jacobians and Hessians
- **Bounds normalization**: Converts equality/inequality to bound format

Sources: [scipy/optimize/_minimize.py:39]() (import), [scipy/optimize/_constraints.py]() (implementation)

## Method-Specific Constraint Support

Different optimization methods support different types of constraints. The framework validates compatibility and issues warnings when constraints are unsupported.

### Constraint Support Matrix

| Method | Bounds | Linear Eq | Linear Ineq | Nonlinear Eq | Nonlinear Ineq | Format |
|--------|:------:|:---------:|:-----------:|:------------:|:--------------:|--------|
| `nelder-mead` | ✓ | ✗ | ✗ | ✗ | ✗ | Bounds only |
| `powell` | ✓ | ✗ | ✗ | ✗ | ✗ | Bounds only |
| `cg` | ✗ | ✗ | ✗ | ✗ | ✗ | Unconstrained |
| `bfgs` | ✗ | ✗ | ✗ | ✗ | ✗ | Unconstrained |
| `newton-cg` | ✗ | ✗ | ✗ | ✗ | ✗ | Unconstrained |
| `l-bfgs-b` | ✓ | ✗ | ✗ | ✗ | ✗ | Bounds only |
| `tnc` | ✓ | ✗ | ✗ | ✗ | ✗ | Bounds only |
| `cobyla` | ✓ | ✓ | ✓ | ✓ | ✓ | Old or new |
| `cobyqa` | ✓ | ✓ | ✓ | ✓ | ✓ | New preferred |
| `slsqp` | ✓ | ✓ | ✓ | ✓ | ✓ | Old or new |
| `trust-constr` | ✓ | ✓ | ✓ | ✓ | ✓ | New only |
| `dogleg` | ✗ | ✗ | ✗ | ✗ | ✗ | Unconstrained |
| `trust-ncg` | ✗ | ✗ | ✗ | ✗ | ✗ | Unconstrained |
| `trust-krylov` | ✗ | ✗ | ✗ | ✗ | ✗ | Unconstrained |
| `trust-exact` | ✗ | ✗ | ✗ | ✗ | ✗ | Unconstrained |

Sources: [scipy/optimize/_minimize.py:42-45](), [scipy/optimize/_minimize.py:632-641]()

### Constraint Validation and Warnings

```mermaid
graph TB
    Input["minimize(fun, x0, method,<br/>bounds, constraints)"]
    
    ParseMethod{"Parse method name"}
    
    CheckBounds{"Method in<br/>bounds_methods?"}
    CheckCons{"Method in<br/>constraint_methods?"}
    
    ValidBounds["Accept bounds"]
    WarnBounds["Issue RuntimeWarning:<br/>'Method cannot handle bounds'"]
    
    ValidCons["Accept constraints"]
    WarnCons["Issue RuntimeWarning:<br/>'Method cannot handle constraints'"]
    
    Proceed["Proceed to method<br/>(may ignore constraints/bounds)"]
    
    Input --> ParseMethod
    ParseMethod --> CheckBounds
    ParseMethod --> CheckCons
    
    CheckBounds -->|"Yes"| ValidBounds
    CheckBounds -->|"No"| WarnBounds
    
    CheckCons -->|"Yes"| ValidCons
    CheckCons -->|"No"| WarnCons
    
    ValidBounds --> Proceed
    WarnBounds --> Proceed
    ValidCons --> Proceed
    WarnCons --> Proceed
```

**Validation Logic:**
```python
# Bounds-supporting methods
bounds_methods = {'nelder-mead', 'powell', 'l-bfgs-b', 'tnc', 
                  'slsqp', 'trust-constr', 'cobyla', 'cobyqa'}

# Constraint-supporting methods  
constraint_methods = {'cobyla', 'cobyqa', 'slsqp', 'trust-constr'}

# Warning issued if:
if bounds is not None and method not in bounds_methods:
    warn(f'Method {method} cannot handle bounds.')
    
if constraints and method not in constraint_methods:
    warn(f'Method {method} cannot handle constraints.')
```

Sources: [scipy/optimize/_minimize.py:632-646]()

## Complete Constraint and Bounds Processing Pipeline

```mermaid
graph TB
    UserCall["minimize(fun, x0, method,<br/>bounds=..., constraints=...)"]
    
    Validate["Validate inputs:<br/>- x0 is 1-D array<br/>- args is tuple<br/>- method is valid"]
    
    AutoSelect{"method is None?"}
    SelectMethod["Auto-select method:<br/>- constraints → SLSQP<br/>- bounds → L-BFGS-B<br/>- unconstrained → BFGS"]
    
    ParseBounds["Parse bounds:<br/>- Detect old vs new style<br/>- Convert to arrays"]
    
    ParseCons["Parse constraints:<br/>- Single → list<br/>- Detect old vs new style"]
    
    MethodCheck["Check method<br/>compatibility"]
    
    ConvertFormat{"Need format<br/>conversion?"}
    
    Convert["Apply conversion:<br/>- old_bound_to_new()<br/>- old_constraint_to_new()<br/>or reverse"]
    
    PrepCons["Wrap in PreparedConstraint:<br/>- Standardized interface<br/>- Setup finite differences<br/>- Validate bounds"]
    
    FixedVars{"Has fixed<br/>variables?"}
    
    RemoveFixed["Remove fixed variables:<br/>- Create index mapping<br/>- Reduce problem size"]
    
    NoRemove["Keep full problem"]
    
    Dispatch["Dispatch to<br/>method implementation"]
    
    Reconstruct["Post-process:<br/>- Reconstruct full solution<br/>- Evaluate final constraints"]
    
    UserCall --> Validate
    Validate --> AutoSelect
    
    AutoSelect -->|"Yes"| SelectMethod
    AutoSelect -->|"No"| ParseBounds
    SelectMethod --> ParseBounds
    
    ParseBounds --> ParseCons
    ParseCons --> MethodCheck
    MethodCheck --> ConvertFormat
    
    ConvertFormat -->|"Yes"| Convert
    ConvertFormat -->|"No"| PrepCons
    Convert --> PrepCons
    
    PrepCons --> FixedVars
    
    FixedVars -->|"Yes (L-BFGS-B/TNC)"| RemoveFixed
    FixedVars -->|"No"| NoRemove
    
    RemoveFixed --> Dispatch
    NoRemove --> Dispatch
    
    Dispatch --> Reconstruct
```

Sources: [scipy/optimize/_minimize.py:588-797]()

## Method-Specific Implementation Details

### trust-constr: Modern Constraint Framework

The `trust-constr` method uses the new-style constraint format exclusively and implements sophisticated constraint handling.

```mermaid
graph TB
    Input["LinearConstraint /<br/>NonlinearConstraint"]
    
    Canonical["canonical_constraint:<br/>- Normalize to standard form<br/>- Setup sparse structures"]
    
    Prepare["PreparedConstraint"]
    
    Lagrangian["Form augmented Lagrangian:<br/>L(x, λ, μ) = f(x) + λᵀc_eq(x)<br/>+ μᵀ[c_ineq(x) - s]<br/>+ ρ/2||c||²"]
    
    QPSolve["Solve trust-region QP:<br/>min ½pᵀHp + gᵀp<br/>s.t. ||p|| ≤ Δ<br/>     Ap = b (linear eq)<br/>     Cp ≥ d (linear ineq)"]
    
    BarrierUpdate["Update barrier parameter:<br/>- Decrease μ as x → x*<br/>- Interior point approach"]
    
    MultiplierUpdate["Update multipliers:<br/>λ ← λ + ρc_eq(x)<br/>μ ← max(0, μ + ρc_ineq(x))"]
    
    Input --> Canonical
    Canonical --> Prepare
    Prepare --> Lagrangian
    Lagrangian --> QPSolve
    QPSolve --> BarrierUpdate
    BarrierUpdate --> MultiplierUpdate
```

**Key Features:**
- Byrd-Omojokun SQP method for equality constraints
- Interior-point method for inequality constraints with barrier approach
- Handles sparse Jacobians and Hessians efficiently
- Supports degenerate and dependent constraints
- Most robust method for constrained optimization

Sources: [scipy/optimize/_trustregion_constr/]() (directory)

### SLSQP: Sequential Least Squares Programming

SLSQP accepts both formats, converting new-style to old-style internally, then linearizing constraints at each iteration.

```mermaid
graph TB
    BothFormats["Old-style dicts<br/>or<br/>New-style Constraint objects"]
    
    Convert["Convert to old-style internally<br/>(new_constraint_to_old)"]
    
    CurrentPoint["Current iterate x_k"]
    
    Linearize["Linearize constraints:<br/>c(x) ≈ c(x_k) + ∇c(x_k)ᵀ(x - x_k)"]
    
    FormQP["Form QP subproblem:<br/>min ½(x - x_k)ᵀB_k(x - x_k) + ∇f(x_k)ᵀ(x - x_k)<br/>s.t. linear constraints"]
    
    SolveQP["Solve QP with SLSQP Fortran code"]
    
    LineSearch["Line search:<br/>Find α such that f(x_k + αp_k) sufficient decrease"]
    
    UpdateHessian["Update Hessian approximation B_k:<br/>BFGS update"]
    
    BothFormats --> Convert
    Convert --> CurrentPoint
    CurrentPoint --> Linearize
    Linearize --> FormQP
    FormQP --> SolveQP
    SolveQP --> LineSearch
    LineSearch --> UpdateHessian
```

**Implementation Details:**
- Uses Fortran SLSQP code (originally by Dieter Kraft)
- BFGS Hessian approximation
- Linearizes constraints at each iteration (SQP approach)
- Cannot handle bounded constraints in new format (only `==` or `>=`)
- Requires constraint Jacobians; uses finite differences if not provided

Sources: [scipy/optimize/_slsqp_py.py:1-500]()

### L-BFGS-B: Limited-Memory BFGS with Bounds

L-BFGS-B only supports simple bounds, with specialized handling for fixed variables.

```mermaid
graph TB
    Bounds["Bounds: [(min, max), ...]<br/>or Bounds(lb, ub)"]
    
    ConvertArrays["Convert to arrays:<br/>lb = [lb_0, ..., lb_n-1]<br/>ub = [ub_0, ..., ub_n-1]"]
    
    IdentifyFixed["Identify fixed variables:<br/>nbd[i] = -1 if lb[i] = ub[i]<br/>nbd[i] = 0 if unbounded<br/>nbd[i] = 1 if lower only<br/>nbd[i] = 2 if upper only<br/>nbd[i] = 3 if both bounds"]
    
    OptionalRemove{"Remove fixed<br/>variables?"}
    
    ReduceDim["Create reduced problem:<br/>x_free = x[free_indices]<br/>fun_reduced(x_free)"]
    
    FullDim["Keep all variables"]
    
    LBFGSBSolver["L-BFGS-B Fortran solver:<br/>- Limited-memory BFGS<br/>- Gradient projection<br/>- Cauchy point computation"]
    
    Reconstruct["Reconstruct solution:<br/>x[fixed_indices] = fixed_values<br/>x[free_indices] = x_free_opt"]
    
    Bounds --> ConvertArrays
    ConvertArrays --> IdentifyFixed
    IdentifyFixed --> OptionalRemove
    
    OptionalRemove -->|"Yes (beneficial)"| ReduceDim
    OptionalRemove -->|"No"| FullDim
    
    ReduceDim --> LBFGSBSolver
    FullDim --> LBFGSBSolver
    
    LBFGSBSolver --> Reconstruct
```

**Internal Bound Encoding (nbd array):**
- `nbd[i] = -1`: Fixed variable (`lb[i] == ub[i]`)
- `nbd[i] = 0`: Unbounded
- `nbd[i] = 1`: Lower bound only
- `nbd[i] = 2`: Upper bound only  
- `nbd[i] = 3`: Both bounds

**Fixed Variable Removal:** Particularly beneficial because:
- L-BFGS limited-memory Hessian approximation works better in lower dimensions
- Reduces number of gradient evaluations
- Eliminates singular directions from search space

Sources: [scipy/optimize/_lbfgsb_py.py:94-276]()

## Practical Usage Examples

### Example 1: Bounds-Only Optimization (L-BFGS-B)

```python
from scipy.optimize import minimize

def rosenbrock(x):
    return sum(100*(x[1:]-x[:-1]**2)**2 + (1-x[:-1])**2)

# Old-style bounds
bounds_old = [(0, 2), (0, 2), (0, 2)]

# New-style bounds (equivalent)
from scipy.optimize import Bounds
bounds_new = Bounds(lb=[0, 0, 0], ub=[2, 2, 2])

# Both work identically
result1 = minimize(rosenbrock, [0.5, 0.5, 0.5], method='L-BFGS-B', 
                   bounds=bounds_old)
result2 = minimize(rosenbrock, [0.5, 0.5, 0.5], method='L-BFGS-B',
                   bounds=bounds_new)
```

### Example 2: Equality and Inequality Constraints (SLSQP)

```python
def objective(x):
    return (x[0] - 1)**2 + (x[1] - 2.5)**2

# Old-style constraints (native for SLSQP)
constraints_old = [
    {'type': 'ineq', 'fun': lambda x: x[0] - 2*x[1] + 2},    # x[0] - 2x[1] + 2 >= 0
    {'type': 'ineq', 'fun': lambda x: -x[0] - 2*x[1] + 6},   # -x[0] - 2x[1] + 6 >= 0
    {'type': 'ineq', 'fun': lambda x: -x[0] + 2*x[1] + 2}    # -x[0] + 2x[1] + 2 >= 0
]

result = minimize(objective, [2, 0], method='SLSQP', 
                  constraints=constraints_old)
```

### Example 3: Bounded Constraints (trust-constr)

```python
from scipy.optimize import NonlinearConstraint

def constraint_fun(x):
    # Return constraint value (can be vector)
    return x[0]**2 + x[1]**2

# Bounded constraint: 1 <= x[0]^2 + x[1]^2 <= 4
# (annulus constraint - cannot express in old-style!)
constraint = NonlinearConstraint(constraint_fun, lb=1, ub=4)

result = minimize(objective, [2, 1], method='trust-constr',
                  constraints=constraint)
```

### Example 4: Linear Constraints with Sparse Jacobian

```python
from scipy.optimize import LinearConstraint
from scipy.sparse import csr_matrix

# Large-scale problem with sparse linear constraints
# Ax = b where A is sparse
n = 1000
A_sparse = csr_matrix(...)  # n x n sparse matrix
b = np.ones(n)

# Efficient: uses sparse matrices internally
eq_constraint = LinearConstraint(A_sparse, b, b)

result = minimize(objective, x0, method='trust-constr',
                  constraints=eq_constraint)
```

Sources: [scipy/optimize/tests/test_optimize.py:787-882](), [scipy/optimize/tests/test_slsqp.py:113-250]()

## Best Practices and Common Pitfalls

### Choosing the Right Format

**Use old-style format when:**
- Working exclusively with COBYLA or SLSQP
- Constraints are simple equality (`c(x) = 0`) or inequality (`c(x) ≥ 0`)
- Maintaining legacy code compatibility

**Use new-style format when:**
- Using trust-constr (required for new-style)
- Need bounded constraints: `lb ≤ c(x) ≤ ub`
- Providing Hessian information for second-order convergence
- Working with sparse Jacobians in large-scale problems
- Writing new code (future-proof)

### Performance Optimization Tips

**Fixed Variables:**
```python
# If many variables are fixed (lb[i] == ub[i]):
# 1. L-BFGS-B and TNC automatically handle this efficiently
# 2. Or manually reduce problem dimension before calling minimize

# Example: 100 variables, 80 fixed
lb = np.concatenate([np.ones(80), -np.inf * np.ones(20)])
ub = np.concatenate([np.ones(80), np.inf * np.ones(20)])
# L-BFGS-B will internally work with only 20 free variables
```

**Constraint Jacobians:**
```python
# ALWAYS provide analytical Jacobians when possible
def constraint(x):
    return x[0]**2 + x[1]**2 - 1

def constraint_jac(x):
    return [2*x[0], 2*x[1]]

# Much faster than finite differences:
nc = NonlinearConstraint(constraint, 0, 0, jac=constraint_jac)
```

**Sparse Constraints:**
```python
# For large problems with sparse structure:
from scipy.sparse import csr_matrix

# Use sparse matrices for A in LinearConstraint
A_sparse = csr_matrix(A_dense)  
lc = LinearConstraint(A_sparse, lb, ub)

# trust-constr will use sparse linear algebra → huge speedup
```

### Debugging Constraint Violations

**Check constraint evaluation at initial point:**
```python
def debug_constraints(x0, constraints):
    """Evaluate all constraints at x0 to check formulation."""
    for i, con in enumerate(constraints):
        if isinstance(con, dict):
            val = con['fun'](x0)
            if con['type'] == 'eq':
                print(f"Constraint {i} (eq): value = {val} (should be 0)")
            else:
                print(f"Constraint {i} (ineq): value = {val} (should be >= 0)")
        else:
            val = con.fun(x0)
            print(f"Constraint {i}: value = {val}, bounds = [{con.lb}, {con.ub}]")

# Common error: forgetting that old-style ineq means >= 0, not <= 0
```

**Verify bounds consistency:**
```python
# Check that initial point is feasible
x0 = np.array([1, 2, 3])
lb = np.array([0, 0, 0])
ub = np.array([2, 3, 4])

assert np.all(lb <= x0) and np.all(x0 <= ub), "x0 violates bounds!"
```

**Method compatibility warnings:**
```python
# These will issue warnings but continue (constraints ignored):
minimize(f, x0, method='BFGS', bounds=bounds)      # BFGS ignores bounds
minimize(f, x0, method='CG', constraints=cons)     # CG ignores constraints

# Use appropriate method:
minimize(f, x0, method='L-BFGS-B', bounds=bounds)  # ✓ Supports bounds
minimize(f, x0, method='SLSQP', constraints=cons)  # ✓ Supports constraints
```

Sources: [scipy/optimize/_minimize.py:632-646](), [scipy/optimize/tests/test_optimize.py:1-900]()

---

