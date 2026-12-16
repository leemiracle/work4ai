<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Linear Programming Solver Implementations · fetched 2026-11-19 -->

# Linear Programming Solver Implementations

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
- [scipy/optimize/__init__.py](scipy/optimize/__init__.py)
- [scipy/optimize/_linprog.py](scipy/optimize/_linprog.py)
- [scipy/optimize/_linprog_ip.py](scipy/optimize/_linprog_ip.py)
- [scipy/optimize/_linprog_rs.py](scipy/optimize/_linprog_rs.py)
- [scipy/optimize/_linprog_simplex.py](scipy/optimize/_linprog_simplex.py)
- [scipy/optimize/_linprog_util.py](scipy/optimize/_linprog_util.py)
- [scipy/optimize/_remove_redundancy.py](scipy/optimize/_remove_redundancy.py)
- [scipy/optimize/tests/test__linprog_clean_inputs.py](scipy/optimize/tests/test__linprog_clean_inputs.py)
- [scipy/optimize/tests/test__remove_redundancy.py](scipy/optimize/tests/test__remove_redundancy.py)
- [scipy/optimize/tests/test_linprog.py](scipy/optimize/tests/test_linprog.py)

</details>



## Purpose and Scope

This document describes the different solver implementations available in `scipy.optimize.linprog()` for solving linear programming problems. It covers the algorithm characteristics, implementation details, and performance trade-offs of each method. For information about the preprocessing pipeline and problem transformation, see [Linear Programming Presolve Pipeline](#5.2.1). For the general linear programming interface, see [Linear Programming](#5.2).

## Available Solvers

SciPy provides six solver methods for linear programming problems, divided into modern HiGHS-based solvers (recommended) and legacy methods (deprecated as of SciPy 1.9.0):

| Method | Type | Status | Performance | Features |
|--------|------|--------|-------------|----------|
| `highs` | Auto-select | Recommended | Fastest overall | Auto-chooses between DS and IPM; supports MILP |
| `highs-ds` | Dual revised simplex | Recommended | Fastest for sparse | Exact solutions at vertices |
| `highs-ipm` | Interior-point + crossover | Recommended | Fast for large problems | Exact solutions via crossover |
| `interior-point` | Primal-dual IPM | Deprecated | Moderate | Supports sparse; solutions may be off-vertex |
| `revised simplex` | Revised simplex | Deprecated | Moderate | BGLU factorization |
| `simplex` | Full-tableau simplex | Deprecated | Slow | Educational purposes |

Sources: [scipy/optimize/_linprog.py:37-39](), [scipy/optimize/_linprog.py:424-444]()

## Solver Dispatch Flow

```mermaid
graph TB
    linprog["linprog(c, A_ub, b_ub, A_eq, b_eq, bounds, method)"]
    
    check_method{"method.startswith('highs')?"}
    
    highs_dispatch["HiGHS Dispatch"]
    legacy_presolve["Legacy Preprocessing Pipeline"]
    
    highs_auto{"method == 'highs'?"}
    highs_ds["_linprog_highs(solver='simplex')"]
    highs_ipm["_linprog_highs(solver='ipm')"]
    highs_select["_linprog_highs(solver=None)<br/>Auto-select dual simplex or IPM"]
    
    legacy_method{"method?"}
    simplex["_linprog_simplex()"]
    interior["_linprog_ip()"]
    revised["_linprog_rs()"]
    
    result["OptimizeResult"]
    
    linprog --> check_method
    check_method -->|"Yes"| highs_dispatch
    check_method -->|"No"| legacy_presolve
    
    highs_dispatch --> highs_auto
    highs_auto -->|"'highs'"| highs_select
    highs_auto -->|"'highs-ds'"| highs_ds
    highs_auto -->|"'highs-ipm'"| highs_ipm
    
    legacy_presolve --> legacy_method
    legacy_method -->|"'simplex'"| simplex
    legacy_method -->|"'interior-point'"| interior
    legacy_method -->|"'revised simplex'"| revised
    
    highs_select --> result
    highs_ds --> result
    highs_ipm --> result
    simplex --> result
    interior --> result
    revised --> result
```

**Diagram: Method Dispatch in linprog()**

Sources: [scipy/optimize/_linprog.py:627-710]()

## HiGHS Solvers (Modern, Recommended)

The HiGHS methods are C++ implementations wrapped by SciPy, providing state-of-the-art performance for linear and mixed-integer programming. These methods bypass the legacy presolve pipeline and pass the problem directly to the HiGHS library.

### Key Characteristics

- **No legacy preprocessing**: Problems are sent directly to HiGHS with its own presolve [scipy/optimize/_linprog.py:652-667]()
- **MILP support**: The `highs` method supports mixed-integer linear programming via the `integrality` parameter
- **Callbacks not supported**: HiGHS methods do not support the callback interface [scipy/optimize/_linprog.py:654-656]()
- **Status mapping**: HiGHS status codes are mapped to SciPy status codes [scipy/optimize/_linprog.py:662-666]()

### HiGHS-DS: Dual Revised Simplex

The dual revised simplex method maintains a factorization of the basis matrix and uses dual simplex iterations. It is particularly efficient for sparse problems.

**Algorithm**: HSOL (High-performance Simplex Solver) dual revised simplex implementation

**Best for**: Sparse problems, problems requiring exact vertex solutions

### HiGHS-IPM: Interior-Point Method

The interior-point method uses a primal-dual predictor-corrector algorithm followed by a crossover procedure to obtain an exact basic solution.

**Algorithm**: Interior-point method with crossover to vertex solution

**Best for**: Large dense problems, problems where crossover to exact solution is needed

### HiGHS: Auto-Select

Automatically chooses between dual simplex and interior-point based on problem characteristics.

**Selection criteria**: Internal HiGHS heuristics based on problem size and structure

Sources: [scipy/optimize/_linprog.py:436-444](), [scipy/optimize/_linprog.py:657-661]()

## Legacy Solver Implementations

### Interior-Point Method

The interior-point method implements the primal-dual path-following algorithm with Mehrotra predictor-corrector step.

```mermaid
graph TB
    start["_linprog_ip(c, A, b, ...)"]
    
    init["Initialize x0, y0, z0, tau0, kappa0<br/>_get_blind_start()"]
    
    iteration["Iteration Loop"]
    
    check_termination{"Check Termination<br/>_indicators()<br/>rho_p, rho_d, rho_mu < tol?"}
    
    get_solver["Select Linear System Solver<br/>_get_solver()<br/>Cholesky/LU/lstsq"]
    
    predictor["Predictor Step<br/>_get_delta(pc=True, gamma=0)"]
    
    step_size["Compute Step Size<br/>_get_step(alpha0=beta3)"]
    
    corrector["Corrector Step<br/>_get_delta(pc=True, gamma=(1-alpha)^2)"]
    
    do_step["Update Variables<br/>_do_step(x, y, z, tau, kappa, alpha)"]
    
    success["Status = 0<br/>Optimal Solution"]
    iteration_limit["Status = 1<br/>Iteration Limit"]
    
    start --> init
    init --> iteration
    iteration --> check_termination
    check_termination -->|"No"| get_solver
    get_solver --> predictor
    predictor --> step_size
    step_size --> corrector
    corrector --> do_step
    do_step --> iteration
    
    check_termination -->|"Yes"| success
    iteration -->|"maxiter"| iteration_limit
```

**Diagram: Interior-Point Method Algorithm Flow**

#### Key Implementation Details

**Linear System Solver Selection** [scipy/optimize/_linprog_ip.py:44-144]():
- Tries solvers in sequence: Cholesky → LU → Least Squares
- Dense: `scipy.linalg.cho_factor` / `scipy.linalg.solve` / `scipy.linalg.lstsq`
- Sparse: `sksparse.cholmod` / `scipy.sparse.linalg.splu` / `scipy.sparse.linalg.lsqr`

**Search Direction Computation** [scipy/optimize/_linprog_ip.py:147-345]():

The search direction is computed by solving the system:
```
M * dy = r
where M = A * diag(x/z) * A^T
```

The function `_get_delta()` implements Equations 8.28-8.29 from Andersen & Andersen [2000]:
1. Compute residuals: `r_P = b*tau - A*x`, `r_D = c*tau - A^T*y - z`, `r_G = c*x - b^T*y + kappa`
2. Assemble matrix `M = A * diag(x/z) * A^T`
3. Solve for `p, q` and `u, v` using `_sym_solve()`
4. Compute step directions: `d_x, d_y, d_z, d_tau, d_kappa`

**Predictor-Corrector** [scipy/optimize/_linprog_ip.py:235-343]():
- Predictor: Sets `gamma=0` to compute affine scaling direction
- Corrector: Uses `gamma=(1-alpha)^2 * min(0.1, 1-alpha)` for centering
- Reuses factorization from predictor step for efficiency

Sources: [scipy/optimize/_linprog_ip.py:1-808]()

### Revised Simplex Method

The revised simplex method maintains a factorization of the basis matrix rather than explicitly storing the inverse. This improves numerical stability compared to the full-tableau method.

```mermaid
graph TB
    start["_linprog_rs(c, A, b, x0, ...)"]
    
    phase1_check{"x0 provided and<br/>feasible?"}
    
    phase1["Phase 1: Find Initial BFS<br/>_phase_one()"]
    
    aux_problem["Generate Auxiliary Problem<br/>_generate_auxiliary_problem()<br/>Add artificial variables"]
    
    solve_aux["Solve Auxiliary Problem<br/>_phase_two(auxiliary)"]
    
    check_feas{"Residual > tol?"}
    
    infeasible["Status = 2<br/>Infeasible"]
    
    drive_out["Drive Artificial Variables<br/>Out of Basis"]
    
    phase2["Phase 2: Optimize Original Problem<br/>_phase_two()"]
    
    basis_factor["Initialize Basis Factorization<br/>BGLU(A, basis) or LU(A, basis)"]
    
    iteration["Simplex Iteration Loop"]
    
    reduced_cost["Compute Reduced Costs<br/>c_hat = c - v^T * A<br/>where v = B^(-T) * c_b"]
    
    check_optimal{"All c_hat >= 0?"}
    
    select_enter["Select Entering Variable<br/>_select_enter_pivot()<br/>Bland's rule or MRC"]
    
    solve_direction["Solve B * d = A_j<br/>Using BGLU.solve()"]
    
    check_unbounded{"All d_i <= 0?"}
    
    select_leave["Select Leaving Variable<br/>Minimum ratio test"]
    
    update_basis["Update Basis Factorization<br/>BGLU.update() or refactor"]
    
    optimal["Status = 0<br/>Optimal"]
    unbounded["Status = 3<br/>Unbounded"]
    
    start --> phase1_check
    phase1_check -->|"No"| phase1
    phase1_check -->|"Yes"| phase2
    
    phase1 --> aux_problem
    aux_problem --> solve_aux
    solve_aux --> check_feas
    check_feas -->|"Yes"| infeasible
    check_feas -->|"No"| drive_out
    drive_out --> phase2
    
    phase2 --> basis_factor
    basis_factor --> iteration
    
    iteration --> reduced_cost
    reduced_cost --> check_optimal
    check_optimal -->|"Yes"| optimal
    check_optimal -->|"No"| select_enter
    
    select_enter --> solve_direction
    solve_direction --> check_unbounded
    check_unbounded -->|"Yes"| unbounded
    check_unbounded -->|"No"| select_leave
    
    select_leave --> update_basis
    update_basis --> iteration
```

**Diagram: Revised Simplex Method Algorithm Flow**

#### Key Implementation Details

**BGLU Factorization** [scipy/optimize/_linprog_rs.py:352-356]():
- `BGLU` class maintains LU factorization with Bartels-Golub updates
- Refactors when update count exceeds `maxupdate` parameter
- Fallback to `LU` class if `maxupdate=0`

**Phase 1: Finding Initial BFS** [scipy/optimize/_linprog_rs.py:31-98]():
1. Generate auxiliary problem with artificial variables [scipy/optimize/_linprog_rs.py:136-236]()
2. Minimize sum of artificial variables using Phase 2
3. If residual > tol, problem is infeasible
4. Drive artificial variables out of basis and remove redundant rows [scipy/optimize/_linprog_rs.py:73-97]()

**Phase 2: Optimization** [scipy/optimize/_linprog_rs.py:334-486]():
1. Solve `B^T * v = c_b` for dual variables
2. Compute reduced costs: `c_hat = c - A^T * v`
3. Select entering variable (Bland's rule by default) [scipy/optimize/_linprog_rs.py:279-287]()
4. Solve `B * d = A_j` for direction
5. Minimum ratio test to select leaving variable
6. Update basis factorization

**Pivot Selection** [scipy/optimize/_linprog_rs.py:279-287]():
- Default: Bland's rule (smallest index with negative reduced cost)
- Alternative: MRC (minimum reduced cost)

Sources: [scipy/optimize/_linprog_rs.py:1-602]()

### Simplex Method (Full Tableau)

The simplex method maintains a full tableau representation of the problem, which is less memory efficient than revised simplex but easier to understand for educational purposes.

#### Key Implementation Details

**Pivot Column Selection** [scipy/optimize/_linprog_simplex.py:37-95]():
- Selects column with most negative reduced cost (unless Bland's rule enabled)
- Bland's rule: Select first column with negative reduced cost

**Pivot Row Selection** [scipy/optimize/_linprog_simplex.py:98-166]():
- Minimum ratio test: `min(b[i] / A[i,j])` for `A[i,j] > tol`
- Bland's rule tie-breaking: Choose row with smallest basic variable index

**Pivot Operation** [scipy/optimize/_linprog_simplex.py:169-242]():
- Normalizes pivot row by pivot element
- Eliminates pivot column in all other rows
- Updates basis indices

**Two-Phase Method** [scipy/optimize/_linprog_simplex.py:244-412]():
- Phase 1: Minimize sum of artificial variables
- Phase 2: Optimize original objective

Sources: [scipy/optimize/_linprog_simplex.py:1-412]()

## Solver Selection and Comparison

### Performance Characteristics

```mermaid
graph LR
    subgraph "Problem Characteristics"
        size["Problem Size<br/>Small/Medium/Large"]
        density["Sparsity<br/>Dense/Sparse"]
        structure["Structure<br/>Well-conditioned/<br/>Ill-conditioned"]
    end
    
    subgraph "Recommended Solvers"
        small_dense["Small Dense<br/>→ highs"]
        large_sparse["Large Sparse<br/>→ highs-ds"]
        large_dense["Large Dense<br/>→ highs-ipm"]
        ill_cond["Ill-conditioned<br/>→ highs-ipm<br/>(more robust)"]
    end
    
    size --> small_dense
    size --> large_sparse
    size --> large_dense
    
    density --> large_sparse
    density --> large_dense
    
    structure --> ill_cond
```

**Diagram: Solver Selection Based on Problem Characteristics**

### Numerical Accuracy

| Method | Vertex Solution | Numerical Stability | Notes |
|--------|----------------|---------------------|-------|
| `highs-ds` | Exact | Excellent | Always returns vertex solution |
| `highs-ipm` | Exact (with crossover) | Excellent | Crossover ensures vertex solution |
| `highs` | Exact | Excellent | Auto-selects between DS and IPM |
| `interior-point` | Approximate | Good | May not be at vertex; less accurate than HiGHS |
| `revised simplex` | Exact | Moderate | Can encounter numerical issues near optimum |
| `simplex` | Exact | Poor | Prone to numerical instability |

### Legacy Method Options

The legacy methods (`interior-point`, `revised simplex`, `simplex`) support additional preprocessing options not available with HiGHS:

**Common Options** [scipy/optimize/_linprog.py:289-346]():
- `presolve` (bool): Enable presolve simplification (default: True)
- `autoscale` (bool): Automatic equilibration (default: False)
- `rr` (bool): Redundancy removal (default: True)
- `rr_method` (str): Method for redundancy removal ('SVD', 'pivot', 'ID', or None)

**Method-Specific Options**:
- Interior-Point: `sparse`, `lstsq`, `sym_pos`, `cholesky`, `pc`, `ip`, `permc_spec`
- Revised Simplex: `maxupdate`, `mast`, `pivot`
- Simplex: `bland`

Sources: [scipy/optimize/_linprog.py:289-346]()

## Algorithm Complexity and Performance

### Theoretical Complexity

| Method | Best Case | Average Case | Worst Case |
|--------|-----------|--------------|------------|
| Simplex | O(m+n) per iteration | Polynomial empirically | Exponential |
| Dual Simplex | O(m+n) per iteration | Polynomial empirically | Exponential |
| Interior-Point | O(√n) iterations | O(√n) iterations | O(√n) iterations |

Where m = number of constraints, n = number of variables.

### Practical Performance

From benchmark results [benchmarks/benchmarks/optimize_linprog.py:17-149]():

**Small Problems** (< 100 variables): All methods perform similarly

**Medium Problems** (100-1000 variables): HiGHS methods 2-5x faster than legacy

**Large Sparse Problems** (> 1000 variables, sparse): `highs-ds` significantly faster

**Large Dense Problems** (> 1000 variables, dense): `highs-ipm` competitive with `highs-ds`

### Memory Usage

| Method | Memory | Reason |
|--------|--------|--------|
| `simplex` | O(mn) | Full tableau |
| `revised simplex` | O(mn) | Stores A and basis factorization |
| `interior-point` | O(mn) or O(nnz) | Dense or sparse matrix storage |
| `highs-ds` | O(nnz) | Efficient sparse storage |
| `highs-ipm` | O(nnz) | Efficient sparse storage |

## Deprecation and Migration

As of SciPy 1.9.0, the legacy methods (`interior-point`, `revised simplex`, `simplex`) are deprecated and will be removed in SciPy 1.11.0 [scipy/optimize/_linprog.py:669-671]().

**Migration Guide**:
- `method='interior-point'` → `method='highs-ipm'`
- `method='revised simplex'` → `method='highs-ds'`
- `method='simplex'` → `method='highs-ds'`
- General recommendation: Use `method='highs'` for automatic selection

**Limitations of HiGHS methods**:
- No callback support [scipy/optimize/_linprog.py:654-656]()
- Different option names (HiGHS-specific options)

Sources: [scipy/optimize/_linprog.py:669-671](), [scipy/optimize/_linprog.py:654-656]()

---

