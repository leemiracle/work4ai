<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Root Finding Methods · fetched 2026-11-19 -->

# Root Finding Methods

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

This page documents root finding methods in `scipy.optimize`, which locate solutions to equations of the form `f(x) = 0`. The page covers both **scalar root finding** (one-dimensional functions) and **vector root finding** (systems of nonlinear equations). For general function minimization, see [General Optimization Framework](#5.1). For constraint handling in optimization, see [Constraints and Bounds Processing](#5.1.3).

Root finding in SciPy provides:
- **Scalar methods**: Bracketing algorithms and derivative-based methods for univariate functions
- **Vector methods**: Solvers for systems of nonlinear equations, including MINPACK algorithms and quasi-Newton methods
- **Unified interfaces**: `root_scalar()` and `root()` functions that dispatch to appropriate algorithms
- **Legacy interfaces**: Individual functions like `newton()`, `fsolve()` for backwards compatibility

---

## Architecture Overview

```mermaid
graph TB
    subgraph "User Entry Points"
        root_scalar["root_scalar()<br/>Scalar unified interface"]
        root["root()<br/>Vector unified interface"]
        fsolve["fsolve()<br/>Legacy MINPACK wrapper"]
        newton_func["newton()<br/>Legacy Newton/secant"]
        bisect_func["bisect(), brentq()<br/>Legacy bracket methods"]
    end
    
    subgraph "Scalar Root Finding (_zeros_py.py)"
        bracket_c["C implementations<br/>bisect, brentq, brenth<br/>ridder, toms748"]
        newton_impl["newton()<br/>Newton-Raphson, secant<br/>Halley's method"]
        RootResults["RootResults<br/>Convergence information"]
    end
    
    subgraph "Vector Root Finding"
        minpack["_root_hybr()<br/>MINPACK hybrd/hybrj<br/>methods: hybr, lm"]
        nonlin["_nonlin.py<br/>Quasi-Newton solvers<br/>broyden1/2, anderson<br/>krylov, df-sane"]
    end
    
    root_scalar --> bracket_c
    root_scalar --> newton_impl
    root --> minpack
    root --> nonlin
    fsolve --> minpack
    newton_func --> newton_impl
    bisect_func --> bracket_c
    
    newton_impl --> RootResults
    bracket_c --> RootResults
    minpack --> OptimizeResult
    nonlin --> OptimizeResult

    style root_scalar fill:#e8f4f8
    style root fill:#e8f4f8
    style minpack fill:#fff4e6
    style nonlin fill:#fff4e6
```

**Sources:** [scipy/optimize/_zeros_py.py:1-589](), [scipy/optimize/_root_scalar.py:1-366](), [scipy/optimize/_root.py:1-270](), [scipy/optimize/_minpack_py.py:1-385](), [scipy/optimize/_nonlin.py:1-1400]()

---

## Scalar Root Finding Methods

Scalar root finding locates zeros of univariate functions `f(x) = 0`. Methods are categorized by whether they require derivatives and whether they need a bracketing interval.

### Method Categories and Selection

| Method | Type | Requires Bracket | Requires Derivative | Convergence Order | Use Case |
|--------|------|------------------|---------------------|-------------------|----------|
| `bisect` | Bracketing | Yes | No | Linear | Robust, guaranteed convergence |
| `brentq` | Bracketing | Yes | No | Superlinear | Recommended general-purpose |
| `brenth` | Bracketing | Yes | No | Superlinear | Alternative to brentq |
| `ridder` | Bracketing | Yes | No | Superlinear | Good for smooth functions |
| `toms748` | Bracketing | Yes | No | Superlinear | Best for expensive functions |
| `secant` | Open | No | No | Superlinear | Two initial guesses |
| `newton` | Open | No | Yes (fprime) | Quadratic | Fast with good initial guess |
| `halley` | Open | No | Yes (fprime, fprime2) | Cubic | Fastest but needs 2nd derivative |

**Sources:** [scipy/optimize/_root_scalar.py:16-17](), [scipy/optimize/_zeros_py.py:13-14](), [scipy/optimize/tests/test_zeros.py:27-30]()

### Bracketing Methods Implementation

Bracketing methods require an interval `[a, b]` where `f(a)` and `f(b)` have opposite signs, guaranteeing a root exists by the intermediate value theorem.

```mermaid
graph LR
    input["User provides<br/>f, bracket=[a,b]"]
    validate["Validate:<br/>f(a)*f(b) < 0"]
    c_impl["C implementation<br/>_zeros module<br/>bisect/brentq/etc"]
    converge["Iterative refinement<br/>until |b-a| < xtol"]
    result["RootResults<br/>root, iterations<br/>function_calls"]
    
    input --> validate
    validate -->|"SIGNERR if same sign"| error["Raise ValueError"]
    validate -->|"valid bracket"| c_impl
    c_impl --> converge
    converge --> result
```

The bracketing methods are implemented in C for performance [scipy/optimize/_zeros.c]() and wrapped by Python functions in `_zeros_py.py`. The wrapper function `results_c()` converts C return values to `RootResults` objects:

```python
def results_c(full_output, r, method):
    if full_output:
        x, funcalls, iterations, flag = r
        results = RootResults(root=x,
                              iterations=iterations,
                              function_calls=funcalls,
                              flag=flag, method=method)
        return x, results
    else:
        return r
```

**Key implementation details:**
- **Bisection** [scipy/optimize/_zeros_py.py:67-77](): Simple midpoint refinement, slowest but most robust
- **Brentq** (Brent's method): Combines bisection with inverse quadratic interpolation, recommended default
- **Brenth**: Hybrid of bisection and secant method, alternative to brentq
- **Ridder**: Uses exponential function to improve convergence
- **TOMS748**: Most sophisticated bracketing method, minimizes function evaluations

**Sources:** [scipy/optimize/_zeros_py.py:67-89](), [scipy/optimize/tests/test_zeros.py:166-232]()

### Newton-Type Methods Implementation

Newton-type methods use derivatives to achieve faster convergence but require a good initial guess and may diverge if started too far from the root.

```mermaid
graph TB
    start["newton(func, x0, fprime, fprime2)"]
    check_fprime{"fprime<br/>provided?"}
    check_fprime2{"fprime2<br/>provided?"}
    check_x1{"x1<br/>provided?"}
    
    newton_method["Newton-Raphson:<br/>x_new = x - f(x)/f'(x)"]
    halley_method["Halley's method:<br/>x_new = x - f/f' / (1-0.5*f*f''/f'^2)"]
    secant_method["Secant method:<br/>x_new = x - f(x)*(x-x_prev)/(f(x)-f(x_prev))"]
    secant_default["Auto secant:<br/>x1 = x0 + epsilon"]
    
    iterate["Iterate until<br/>|x_new - x| < tol<br/>or maxiter reached"]
    check_converge{"Converged?"}
    
    start --> check_fprime
    check_fprime -->|Yes| check_fprime2
    check_fprime -->|No| check_x1
    
    check_fprime2 -->|Yes| halley_method
    check_fprime2 -->|No| newton_method
    
    check_x1 -->|Yes| secant_method
    check_x1 -->|No| secant_default
    secant_default --> secant_method
    
    newton_method --> iterate
    halley_method --> iterate
    secant_method --> iterate
    
    iterate --> check_converge
    check_converge -->|Yes| success["Return root<br/>with converged=True"]
    check_converge -->|No| failure["Return last x<br/>with converged=False"]
```

The `newton()` function in [scipy/optimize/_zeros_py.py:109-346]() implements all three methods in a single function with method selection based on which derivatives are provided:

**Newton-Raphson** [scipy/optimize/_zeros_py.py:303-327]():
```python
# Newton-Raphson method
method = "newton"
for itr in range(maxiter):
    fval = func(p0, *args)
    funcalls += 1
    if fval == 0:
        return _results_select(full_output, (p0, funcalls, itr, _ECONVERGED), method)
    fder = fprime(p0, *args)
    funcalls += 1
    if fder == 0:
        # Derivative is zero, cannot continue
        warnings.warn("Derivative was zero.", RuntimeWarning)
        return _results_select(full_output, (p0, funcalls, itr + 1, _ECONVERR), method)
    newton_step = fval / fder
```

**Halley's method** [scipy/optimize/_zeros_py.py:328-340](): Uses second derivative for cubic convergence
```python
if fprime2:
    fder2 = fprime2(p0, *args)
    funcalls += 1
    method = "halley"
    # Halley's method: newton_step /= (1.0 - 0.5 * newton_step * fder2 / fder)
    adj = newton_step * fder2 / fder / 2
    if np.abs(adj) < 1:
        newton_step /= 1.0 - adj
```

**Secant method** [scipy/optimize/_zeros_py.py:347-402](): Uses finite difference approximation when `fprime` is not provided

**Sources:** [scipy/optimize/_zeros_py.py:109-446](), [scipy/optimize/tests/test_zeros.py:234-354]()

### The root_scalar() Unified Interface

The `root_scalar()` function [scipy/optimize/_root_scalar.py:62-366]() provides a unified entry point that dispatches to the appropriate algorithm based on the problem characteristics:

```mermaid
graph TB
    input["root_scalar(f, method, bracket, x0, x1, fprime, fprime2)"]
    
    method_dispatch{"method<br/>specified?"}
    auto_select{"Auto-select<br/>based on args"}
    
    bracket_check{"bracket<br/>provided?"}
    fprime_check{"fprime<br/>provided?"}
    x1_check{"x1<br/>provided?"}
    
    bisect_path["Method: bisect/brentq/etc<br/>Call bracketing method"]
    newton_path["Method: newton<br/>Call newton() with fprime"]
    secant_path["Method: secant<br/>Call newton() with x1"]
    halley_path["Method: halley<br/>Call newton() with fprime2"]
    
    input --> method_dispatch
    method_dispatch -->|No| auto_select
    method_dispatch -->|Yes| dispatch_method["Dispatch to<br/>specified method"]
    
    auto_select --> bracket_check
    bracket_check -->|Yes| bisect_path
    bracket_check -->|No| fprime_check
    fprime_check -->|Yes| newton_path
    fprime_check -->|No| x1_check
    x1_check -->|Yes| secant_path
    x1_check -->|No| newton_path
    
    dispatch_method --> execute["Execute<br/>selected method"]
    bisect_path --> execute
    newton_path --> execute
    secant_path --> execute
    halley_path --> execute
```

**Method selection logic** [scipy/optimize/_root_scalar.py:168-282]():
1. If `method` is specified explicitly, validate required arguments and dispatch
2. Otherwise, auto-select based on available inputs:
   - If `bracket` provided → use `brentq` (most robust bracketing method)
   - If `fprime` provided → use `newton`
   - If `x1` provided → use `secant`
   - Default → use `newton` with numerical derivatives

**Derivative caching:** The `MemoizeDer` class [scipy/optimize/_root_scalar.py:20-59]() caches function and derivative evaluations to avoid redundant calculations when the same `x` is evaluated multiple times.

**Sources:** [scipy/optimize/_root_scalar.py:62-366](), [scipy/optimize/tests/test_zeros.py:262-295]()

---

## Vector Root Finding Methods

Vector root finding solves systems of nonlinear equations `F(x) = 0` where `x` and `F` are both n-dimensional. This is more complex than scalar root finding due to the need for Jacobian approximations and multi-dimensional search strategies.

### Method Classification

```mermaid
graph TB
    subgraph "MINPACK Methods (_minpack_py.py)"
        hybr["hybr<br/>Modified Powell hybrid<br/>Trust region dogleg"]
        lm["lm<br/>Levenberg-Marquardt<br/>Least squares formulation"]
    end
    
    subgraph "Quasi-Newton Methods (_nonlin.py)"
        broyden["broyden1/broyden2<br/>Broyden's good/bad methods<br/>Jacobian approximation updates"]
        anderson_m["anderson<br/>Anderson mixing<br/>Extended acceleration"]
        krylov_m["krylov (newton_krylov)<br/>Inexact Newton<br/>Krylov solver for linear system"]
        other["diagbroyden, linearmixing<br/>excitingmixing<br/>Specialized Jacobian approx"]
    end
    
    subgraph "Derivative-Free"
        df_sane["df-sane<br/>Spectral residual method<br/>No Jacobian required"]
    end
    
    root_interface["root(fun, x0, method)"]
    root_interface --> hybr
    root_interface --> lm
    root_interface --> broyden
    root_interface --> anderson_m
    root_interface --> krylov_m
    root_interface --> other
    root_interface --> df_sane
    
    style hybr fill:#fff4e6
    style lm fill:#fff4e6
    style broyden fill:#e8f4f8
    style krylov_m fill:#e8f4f8
```

| Method | Source | Jacobian Required | Best For | Convergence |
|--------|--------|-------------------|----------|-------------|
| `hybr` | MINPACK | Optional | General purpose, moderate size | Good robustness |
| `lm` | MINPACK | Optional | Overdetermined systems | Stable for least squares |
| `broyden1` | _nonlin | No | Large sparse systems | Superlinear |
| `broyden2` | _nonlin | No | Alternative to broyden1 | Superlinear |
| `anderson` | _nonlin | No | Fixed-point iterations | Linear to superlinear |
| `krylov` | _nonlin | No | Very large systems | Superlinear |
| `df-sane` | _spectral | No | Derivative-free | Depends on problem |

**Sources:** [scipy/optimize/_root.py:20-22](), [scipy/optimize/_minpack_py.py:194-385](), [scipy/optimize/_nonlin.py:1-1400]()

### MINPACK Methods (hybr and lm)

MINPACK methods wrap Fortran implementations of well-established algorithms. The `_root_hybr()` function [scipy/optimize/_minpack_py.py:194-385]() provides the interface:

```mermaid
graph TB
    setup["Setup phase:<br/>Validate inputs<br/>Initialize diag, factor"]
    
    jac_check{"Jacobian<br/>provided?"}
    
    hybrj["Call _minpack.hybrj<br/>with analytical Jacobian"]
    hybrd["Call _minpack.hybrd<br/>with numerical Jacobian"]
    
    fortran["Fortran MINPACK library<br/>Iterative solution:<br/>- Form trust region<br/>- Solve linear system<br/>- Update x"]
    
    check_status{"Check<br/>return code"}
    
    success["status=1<br/>Solution found<br/>converged=True"]
    maxiter["status=0<br/>Max iterations<br/>converged=False"]
    other_err["status=2-5<br/>Various errors<br/>converged=False"]
    
    setup --> jac_check
    jac_check -->|Yes| hybrj
    jac_check -->|No| hybrd
    hybrj --> fortran
    hybrd --> fortran
    fortran --> check_status
    check_status --> success
    check_status --> maxiter
    check_status --> other_err
```

**Key characteristics:**
- **hybr method** [scipy/optimize/_minpack_py.py:194-385](): Modified Powell hybrid algorithm with dogleg trust region strategy
  - Forms Jacobian (analytical or finite difference)
  - Constructs quadratic model of the function
  - Solves trust region subproblem with dogleg method
  - Updates trust region radius based on agreement with model
  
- **lm method**: Levenberg-Marquardt, treats the system as a nonlinear least squares problem
  - Particularly effective for overdetermined systems (more equations than unknowns)
  - Interpolates between Gauss-Newton and gradient descent

**Integration with fsolve():** The legacy `fsolve()` function [scipy/optimize/_minpack_py.py:46-191]() is a simple wrapper around `_root_hybr()`:

```python
def fsolve(func, x0, args=(), fprime=None, full_output=0, ...):
    """Find the roots of a function."""
    def _wrapped_func(*fargs):
        _wrapped_func.nfev += 1
        return func(*fargs)
    _wrapped_func.nfev = 0
    
    res = _root_hybr(_wrapped_func, x0, args, jac=fprime, **options)
    res.nfev = _wrapped_func.nfev
    
    if full_output:
        # Return x, infodict, ier, mesg
    else:
        # Just return x
```

**Sources:** [scipy/optimize/_minpack_py.py:46-385](), [scipy/optimize/tests/test_minpack.py:111-249]()

### Quasi-Newton Methods (Broyden, Anderson, Krylov)

Quasi-Newton methods in [scipy/optimize/_nonlin.py:1-1400]() avoid computing or storing the full Jacobian matrix. Instead, they maintain and update approximations:

```mermaid
graph TB
    init["Initialize:<br/>x0, J0 (identity or guess)"]
    
    iteration["Iteration k:<br/>Evaluate F(x_k)"]
    
    check_conv{"||F(x_k)||<br/>< tol?"}
    
    solve_system["Solve for step:<br/>J_k * s_k = -F(x_k)"]
    
    line_search["Optional line search:<br/>Find alpha to reduce ||F||"]
    
    update_x["Update position:<br/>x_{k+1} = x_k + alpha*s_k"]
    
    update_jac["Update Jacobian approx:<br/>Based on method:<br/>- Broyden: rank-1 update<br/>- Anderson: mixing vectors<br/>- Krylov: solve via GMRES"]
    
    init --> iteration
    iteration --> check_conv
    check_conv -->|Yes| converged["Return x as solution"]
    check_conv -->|No| solve_system
    solve_system --> line_search
    line_search --> update_x
    update_x --> update_jac
    update_jac --> iteration
```

#### Broyden Methods

**Broyden's methods** maintain a Jacobian approximation that is updated using the secant condition. Two variants exist:

**broyden1** ("good" Broyden) [scipy/optimize/_nonlin.py:1000-1050]():
```python
class BroydenFirst(GenericBroyden):
    """Broyden's first Jacobian approximation (good Broyden)"""
    def update(self, x, f, dx, df):
        # Rank-1 update: J += (df - J@dx) @ dx.T / (dx.T @ dx)
        self.Gm += np.outer((df - self.Gm @ dx), dx) / np.dot(dx, dx)
```

**broyden2** ("bad" Broyden): Updates the inverse Jacobian directly instead of the Jacobian
- More efficient when solving linear systems is expensive
- May be less stable than broyden1

Both methods achieve superlinear convergence near the solution.

#### Anderson Mixing

**anderson** [scipy/optimize/_nonlin.py:1200-1300]() accelerates fixed-point iterations by mixing previous iterates:
- Maintains a history of `M` previous iterates and residuals
- Forms a linear combination that minimizes the residual
- Particularly effective for problems that can be written as fixed-point iterations

#### Krylov Method (newton_krylov)

**newton_krylov** [scipy/optimize/_nonlin.py:1350-1450]() implements an inexact Newton method:
- At each iteration, solves `J(x_k) * s = -F(x_k)` approximately using GMRES or another Krylov subspace method
- Does not form the Jacobian explicitly; only requires Jacobian-vector products
- Suitable for very large systems where storing the Jacobian is prohibitive
- Uses finite differences for Jacobian-vector products: `J*v ≈ (F(x+εv) - F(x))/ε`

**Jacobian approximation classes** [scipy/optimize/_nonlin.py:400-900]():
- `KrylovJacobian`: Wraps Krylov solvers (GMRES, etc.) as Jacobian operators
- `BroydenFirst`: Implements Broyden's good method
- `InverseJacobian`: Base class for inverse Jacobian approximations

**Sources:** [scipy/optimize/_nonlin.py:1-1400](), [scipy/optimize/tests/test_nonlin.py:1-400]()

### The root() Unified Interface

The `root()` function [scipy/optimize/_root.py:25-270]() provides a unified interface to all vector root finding methods:

```mermaid
graph LR
    input["root(fun, x0, args,<br/>method, jac, tol,<br/>callback, options)"]
    
    validate["Validate inputs:<br/>- x0 shape<br/>- method in ROOT_METHODS<br/>- jac consistency"]
    
    dispatch{"Dispatch<br/>by method"}
    
    minpack["MINPACK methods<br/>hybr → _root_hybr()<br/>lm → leastsq()"]
    
    nonlin["Nonlinear methods<br/>broyden1/2/anderson<br/>krylov/diagbroyden<br/>linearmixing/excitingmixing"]
    
    spectral["Spectral method<br/>df-sane → _root_df_sane()"]
    
    result["Return OptimizeResult:<br/>- x (solution)<br/>- success (bool)<br/>- message (str)<br/>- nfev, njev, nit"]
    
    input --> validate
    validate --> dispatch
    dispatch --> minpack
    dispatch --> nonlin
    dispatch --> spectral
    minpack --> result
    nonlin --> result
    spectral --> result
```

**Method dispatch implementation** [scipy/optimize/_root.py:100-200]():
```python
def root(fun, x0, args=(), method='hybr', jac=None, tol=None, callback=None, options=None):
    if options is None:
        options = {}
        
    meth = method.lower()
    
    if meth == 'hybr':
        sol = _root_hybr(fun, x0, args=args, jac=jac, **options)
    elif meth == 'lm':
        sol = _root_leastsq(fun, x0, args=args, jac=jac, **options)
    elif meth in ['broyden1', 'broyden2', 'anderson', 'linearmixing',
                   'diagbroyden', 'excitingmixing', 'krylov']:
        sol = _root_nonlin_solve(fun, x0, args=args, jac=jac, method=meth, **options)
    elif meth == 'df-sane':
        sol = _root_df_sane(fun, x0, args=args, **options)
    
    return sol
```

**Jacobian handling:**
- If `jac=True`: Assumes `fun` returns `(f, J)` tuple
- If `jac` is callable: Separate Jacobian function
- If `jac=None`: Numerical approximation via finite differences

**Sources:** [scipy/optimize/_root.py:25-270](), [scipy/optimize/tests/test_nonlin.py:1-400]()

---

## Result Objects and Convergence

All root finding methods return result objects containing solution information and convergence diagnostics.

### RootResults for Scalar Methods

The `RootResults` class [scipy/optimize/_zeros_py.py:35-64]() is returned by scalar root finders:

```python
class RootResults(OptimizeResult):
    """Represents the root finding result.
    
    Attributes
    ----------
    root : float
        Estimated root location.
    iterations : int
        Number of iterations needed to find the root.
    function_calls : int
        Number of times the function was called.
    converged : bool
        True if the routine converged.
    flag : str
        Description of the cause of termination.
    method : str
        Root finding method used.
    """
```

**Convergence flags** [scipy/optimize/_zeros_py.py:16-32]():
- `_ECONVERGED` (0): Converged successfully
- `_ESIGNERR` (-1): Sign error (bracket has same sign at both ends)
- `_ECONVERR` (-2): Convergence error
- `_EVALUEERR` (-3): Function evaluation error (NaN returned)

### OptimizeResult for Vector Methods

Vector root finders return `OptimizeResult` objects [scipy/optimize/_optimize.py:112-153]() with these attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `x` | ndarray | Solution array |
| `success` | bool | Whether algorithm converged |
| `status` | int | Termination status code |
| `message` | str | Description of termination |
| `fun` | ndarray | Function value at solution `F(x)` |
| `jac` | ndarray | Jacobian at solution (if available) |
| `nfev` | int | Number of function evaluations |
| `njev` | int | Number of Jacobian evaluations |
| `nit` | int | Number of iterations |

### Convergence Criteria

Different methods use different convergence criteria:

**Bracketing methods:**
- Stop when interval width `|b - a| < xtol + rtol * |x|`
- Guaranteed to find a root within the bracket

**Newton-type methods:**
- Stop when `|x_new - x_old| < tol` (absolute tolerance)
- Or when `|x_new - x_old| < rtol * |x_new|` (relative tolerance)
- May not converge if initial guess is poor

**Vector methods:**
- Stop when `||F(x)|| < tol` (residual norm below tolerance)
- Or when `||x_new - x_old|| < xtol` (step size below tolerance)
- Maximum iterations (`maxiter`) prevents infinite loops

**Sources:** [scipy/optimize/_zeros_py.py:35-89](), [scipy/optimize/_optimize.py:112-153](), [scipy/optimize/_root.py:25-270]()

---

## Method Selection Guidelines

### For Scalar Root Finding

**Decision tree:**

```mermaid
graph TB
    start["Need to find root<br/>of scalar function f(x)"]
    
    bracket{"Can you bracket<br/>the root?<br/>(find a,b where<br/>f(a)*f(b)<0)"}
    
    expensive{"Is function<br/>evaluation<br/>expensive?"}
    
    derivative{"Can you provide<br/>derivative f'(x)?"}
    
    second_deriv{"Can you provide<br/>second derivative<br/>f''(x)?"}
    
    bracket -->|Yes| expensive
    bracket -->|No| derivative
    
    expensive -->|Yes| toms748["Use: toms748<br/>Minimizes evaluations"]
    expensive -->|No| brentq["Use: brentq<br/>Fast, robust default"]
    
    derivative -->|Yes| second_deriv
    derivative -->|No| secant["Use: secant<br/>No derivative needed<br/>Provide x0, x1"]
    
    second_deriv -->|Yes| halley["Use: halley<br/>Cubic convergence<br/>Fastest near root"]
    second_deriv -->|No| newton["Use: newton<br/>Quadratic convergence<br/>Fast near root"]
    
    style brentq fill:#d4edda
    style toms748 fill:#d4edda
    style newton fill:#fff3cd
    style halley fill:#fff3cd
```

**Recommendations:**
1. **First choice:** `brentq` if you can bracket the root (most reliable)
2. **Expensive functions:** `toms748` (minimizes function calls)
3. **Good initial guess:** `newton` with derivative (fast convergence)
4. **No derivative:** `secant` method (provide two initial guesses)
5. **Maximum speed:** `halley` if you can compute second derivative

### For Vector Root Finding

**Method selection based on problem characteristics:**

| Problem Type | System Size | Jacobian Available | Recommended Method |
|--------------|-------------|-------------------|-------------------|
| General purpose | Small-medium (<1000) | Optional | `hybr` (default) |
| Overdetermined | Any | Optional | `lm` |
| Large sparse | Large (>1000) | No | `krylov` or `broyden1` |
| Fixed-point formulation | Any | No | `anderson` |
| Expensive function | Any | No | `df-sane` |
| Dense Jacobian | Small (<100) | Yes | `hybr` with jac |

**Performance considerations:**
- **hybr**: Best general-purpose choice, robust convergence
- **lm**: Use for overdetermined systems or when formulating as least squares
- **broyden1**: Good for large systems, builds Jacobian approximation incrementally
- **krylov**: Best for very large systems (>10,000 variables)
- **anderson**: Try for problems with fixed-point structure
- **df-sane**: Last resort when gradients unavailable and other methods fail

**Example usage patterns** from tests [scipy/optimize/tests/test_nonlin.py:200-300]():

```python
# For general systems: use hybr
sol = root(pressure_network, x0, args=(Qtot, k), method='hybr')

# For large sparse systems: use krylov
sol = root(large_sparse_system, x0, method='krylov')

# With analytical Jacobian: use hybr with jac
sol = root(fun, x0, jac=jacobian_func, method='hybr')
```

**Sources:** [scipy/optimize/_root.py:89-128](), [scipy/optimize/_root_scalar.py:168-282](), [scipy/optimize/tests/test_zeros.py:166-295](), [scipy/optimize/tests/test_nonlin.py:1-400]()

---

