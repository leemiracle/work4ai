<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · extra page Linear Programming Presolve Pipeline · fetched 2026-11-19 -->

# Linear Programming Presolve Pipeline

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

This document describes the multi-stage preprocessing pipeline used by the legacy linear programming solvers (`interior-point`, `revised simplex`, `simplex`) in `scipy.optimize.linprog`. The presolve pipeline simplifies the problem before solving and transforms the solution back to the original problem space afterward.

**Note**: The HiGHS solvers (`highs`, `highs-ds`, `highs-ipm`) do not use this preprocessing pipeline; they have their own internal presolve routines. For information about the HiGHS solvers themselves, see [5.2.2](#5.2.2).

The pipeline consists of four main stages:
1. **Presolve** (`_presolve`) - Problem simplification and early termination detection
2. **Standard Form Conversion** (`_get_Abc`) - Transform to canonical LP form
3. **Redundancy Removal** (`_remove_redundancy_*`) - Eliminate linearly dependent constraints
4. **Postsolve** (`_postsolve`) - Transform solution back to original problem

## Pipeline Overview

```mermaid
flowchart TD
    Input["Original LP Problem<br/>min c^T x<br/>s.t. A_ub x ≤ b_ub<br/>A_eq x = b_eq<br/>lb ≤ x ≤ ub"]
    
    Presolve["_presolve()<br/>Simplification & Early Detection"]
    
    CheckComplete{"Problem<br/>Solved?"}
    
    GetAbc["_get_Abc()<br/>Standard Form Conversion"]
    
    RemoveRedundancy["_remove_redundancy()<br/>Eliminate Dependent Rows"]
    
    Solve["Solver<br/>(simplex/revised simplex/<br/>interior-point)"]
    
    Postsolve["_postsolve()<br/>Transform Solution Back"]
    
    Output["Solution<br/>x, fun, slack, con"]
    
    Input --> Presolve
    Presolve --> CheckComplete
    CheckComplete -->|"complete=True"| Postsolve
    CheckComplete -->|"complete=False"| GetAbc
    GetAbc --> RemoveRedundancy
    RemoveRedundancy --> Solve
    Solve --> Postsolve
    Postsolve --> Output
```

**Sources**: [scipy/optimize/_linprog.py:673-720]()

## Stage 1: Problem Simplification (_presolve)

The `_presolve` function performs multiple passes of simplification to reduce problem size and detect trivial infeasibility or unboundedness.

### Key Operations

```mermaid
flowchart TD
    Start["Input: LP Problem"]
    
    Trivial["Check Trivial Cases<br/>• Empty constraints?<br/>• Infeasible bounds?"]
    
    TrivialResult{"Detected?"}
    
    Fixed["Identify Fixed Variables<br/>• lb[i] == ub[i]<br/>• Record in undo list"]
    
    Tighten["Tighten Bounds<br/>• From equality constraints<br/>• From inequality constraints"]
    
    ZeroRows["Remove Zero Rows<br/>• Check b[i] == 0<br/>• Detect infeasibility"]
    
    ZeroCols["Remove Zero Columns<br/>• Unconstrained variables<br/>• Check cost coefficient"]
    
    Singleton["Handle Singleton Columns<br/>• A_eq: fix variable<br/>• A_ub: update bounds"]
    
    Redundancy["Remove Redundancy<br/>• Call _remove_redundancy<br/>• if rr=True"]
    
    Output["Output: Simplified Problem<br/>+ undo operations"]
    
    Start --> Trivial
    Trivial --> TrivialResult
    TrivialResult -->|"Yes"| Output
    TrivialResult -->|"No"| Fixed
    Fixed --> Tighten
    Tighten --> ZeroRows
    ZeroRows --> ZeroCols
    ZeroCols --> Singleton
    Singleton --> Redundancy
    Redundancy --> Output
```

### Implementation Details

The `_presolve` function maintains an `undo` list that records all transformations applied to the problem. Each transformation is stored as a tuple that can be reversed during postsolve.

| Operation | Detection Condition | Action | Undo Record |
|-----------|-------------------|---------|-------------|
| Fixed Variable | `bounds[i][0] == bounds[i][1]` | Remove variable | `("fixed", i, value)` |
| Zero Row in A_eq | `sum(abs(A_eq[i, :])) == 0` | Check `b_eq[i] == 0` | N/A (infeasible if nonzero) |
| Zero Column | `sum(abs(A_ub[:, j])) + sum(abs(A_eq[:, j])) == 0` | Fix to bound minimizing cost | `("fixed", j, value)` |
| Singleton in A_eq | `sum(A_eq[i, :] != 0) == 1` | Solve for variable | `("fixed", j, value)` |
| Singleton in A_ub | `sum(A_ub[i, :] != 0) == 1` | Update bounds | `("lb"/"ub", j, value)` |

**Early Termination Conditions**:
- **Unbounded**: Zero column with negative cost and unbounded
- **Infeasible**: Zero row with nonzero RHS, or contradictory bounds

**Sources**: [scipy/optimize/_linprog_util.py:602-987]()

### Undo List Structure

The undo list is a sequence of operations that must be applied in **reverse order** during postsolve:

```python
undo = [
    ("fixed", var_index, fixed_value),
    ("lb", var_index, old_lower_bound),
    ("ub", var_index, old_upper_bound),
    ...
]
```

Each tuple describes one transformation:
- First element: operation type (`"fixed"`, `"lb"`, `"ub"`, etc.)
- Remaining elements: operation-specific data for reversal

**Sources**: [scipy/optimize/_linprog_util.py:628-640]()

## Stage 2: Standard Form Conversion (_get_Abc)

The `_get_Abc` function converts the simplified problem from inequality form to standard form suitable for simplex and interior-point solvers.

### Conversion Steps

```mermaid
flowchart LR
    Input["Inequality Form<br/>A_ub x ≤ b_ub<br/>A_eq x = b_eq<br/>lb ≤ x ≤ ub"]
    
    Bounds["Convert Bounds to Constraints<br/>x_i ≤ ub_i → add to A_ub"]
    
    Slack["Add Slack Variables<br/>A_ub x + s = b_ub<br/>s ≥ 0"]
    
    Split["Split Unbounded Variables<br/>x_i = x_i^+ - x_i^-<br/>x_i^+, x_i^- ≥ 0"]
    
    Standard["Standard Form<br/>min c^T x<br/>s.t. A x = b<br/>x ≥ 0"]
    
    Input --> Bounds
    Bounds --> Slack
    Slack --> Split
    Split --> Standard
```

### Detailed Transformations

| Original Constraint | Standard Form Representation |
|-------------------|---------------------------|
| `A_ub[i] @ x <= b_ub[i]` | `A_ub[i] @ x + s[i] = b_ub[i]`, `s[i] >= 0` |
| `x[j] <= ub[j]` | Add row to A_ub: `e_j @ x <= ub[j]` |
| `-inf < x[j] < inf` | `x[j] = x+[j] - x-[j]`, both `>= 0` |
| `-inf < x[j] <= ub[j]` | `x[j] = ub[j] - x'[j]`, `x'[j] >= 0`, negate cost |

**Variable Index Mapping**:
- Original variables: indices `0` to `n-1`
- Slack variables: indices `n` to `n + m_ub - 1`
- Split variable pairs: expand as needed

**Sources**: [scipy/optimize/_linprog_util.py:1028-1125]()

### Example Transformation

Original problem:
```
min    [1, 2] @ x
s.t.   [[1, 1]] @ x <= [3]     (inequality)
       [[-1 <= x[0] <= 2], [0 <= x[1] <= inf]]
```

After `_get_Abc`:
```
min    [1, 2, 0] @ x_std
s.t.   [[1, 1, 1]] @ x_std = [3]
       x_std >= 0
```
Where `x_std[2]` is the slack variable for the inequality constraint.

**Sources**: [scipy/optimize/_linprog_util.py:1054-1096]()

## Stage 3: Redundancy Removal (_remove_redundancy)

After presolve simplification, linearly dependent rows in `A_eq` are removed to avoid numerical issues and improve solver efficiency. The `rr_method` option selects the algorithm.

### Available Methods

```mermaid
flowchart TD
    Input["A_eq matrix after presolve"]
    
    Dispatch{"rr_method"}
    
    SVD["_remove_redundancy_svd<br/>• Singular Value Decomposition<br/>• Detect zero singular values<br/>• Fast for nearly full-rank"]
    
    Pivot["_remove_redundancy_pivot_dense<br/>• LU factorization with pivoting<br/>• Andersen's algorithm<br/>• Bartels-Golub updates"]
    
    ID["_remove_redundancy_id<br/>• Interpolative Decomposition<br/>• Randomized algorithm<br/>• Good for large problems"]
    
    Sparse["_remove_redundancy_pivot_sparse<br/>• Sparse LU factorization<br/>• Same algorithm as pivot_dense<br/>• For sparse matrices"]
    
    Output["Reduced A_eq matrix<br/>Independent rows only"]
    
    Input --> Dispatch
    Dispatch -->|"'svd'"| SVD
    Dispatch -->|"'pivot'"| Pivot
    Dispatch -->|"'ID'"| ID
    Dispatch -->|"sparse input"| Sparse
    Dispatch -->|"None (auto)"| Auto["Choose based on<br/>rank deficiency"]
    Auto --> SVD
    Auto --> Pivot
    
    SVD --> Output
    Pivot --> Output
    ID --> Output
    Sparse --> Output
```

### Method Selection Logic

From the `_remove_redundancy` function in `_linprog_util.py`:

```python
if sps.issparse(A):
    return _remove_redundancy_pivot_sparse(A, rhs)
elif rr_method == "svd":
    return _remove_redundancy_svd(A, rhs)
elif rr_method == "pivot":
    return _remove_redundancy_pivot_dense(A, rhs, true_rank)
elif rr_method == "ID":
    return _remove_redundancy_id(A, rhs)
else:  # None - automatic selection
    # Use SVD if nearly full rank, else pivot
    rank_deficiency = m - rank
    if rank_deficiency < 5:
        return _remove_redundancy_svd(A, rhs)
    else:
        return _remove_redundancy_pivot_dense(A, rhs, true_rank)
```

**Sources**: [scipy/optimize/_linprog_util.py:989-1026]()

### Pivot-Based Method (Andersen's Algorithm)

The pivot method implements the algorithm from Andersen (1995) for finding all linearly dependent rows:

```mermaid
flowchart TD
    Init["Initialize<br/>• Augment with identity: [I | A]<br/>• Basis b = artificial columns<br/>• Dependent rows d = []"]
    
    Loop["For each row i"]
    
    Solve["Solve B^T π = e_i<br/>• e_i = unit vector<br/>• B = current basis matrix"]
    
    Search["Search structural columns<br/>c_j = |π^T A[:, j]|<br/>Find j where c_j > tol"]
    
    Found{"Column<br/>found?"}
    
    Update["Update basis<br/>b[i] = j<br/>(replace artificial)"]
    
    Dependent["Mark row dependent<br/>d.append(i)<br/>Check consistency"]
    
    Next["Next row"]
    
    Done["Remove dependent rows<br/>Return A[keep_rows, :]"]
    
    Init --> Loop
    Loop --> Solve
    Solve --> Search
    Search --> Found
    Found -->|"Yes"| Update
    Found -->|"No"| Dependent
    Update --> Next
    Dependent --> Next
    Next --> Loop
    Loop --> Done
```

**Key Parameters**:
- `tolapiv = 1e-8`: Minimum pivot magnitude for linear independence
- `tolprimal = 1e-8`: Tolerance for infeasibility detection

**Consistency Check**: If no pivot found and `|π^T b| / (1 + ||b||) > tolprimal`, the problem is infeasible.

**Sources**: [scipy/optimize/_remove_redundancy.py:108-233]()

### SVD Method

Uses Singular Value Decomposition to identify redundant rows:

1. Compute `U, s, Vt = svd(A_eq)`
2. Find indices where `s[i] < tol * s[0]` (zero singular values)
3. Check left singular vectors `U[:, i]` corresponding to zero singular values
4. If `U[:, i]^T @ b != 0`, problem is infeasible
5. Otherwise, remove rows with highest coefficients in those vectors

**Advantages**: Fast when matrix is nearly full rank (rank deficiency < 5)

**Disadvantages**: Slower for rank-deficient matrices

**Sources**: [scipy/optimize/_remove_redundancy.py]() (function not shown in excerpt, but referenced)

### Interpolative Decomposition Method

Uses randomized interpolative decomposition:

1. Compute `idx, proj = interp_decomp(A.T, tol)`
2. Columns not in `idx` correspond to dependent rows
3. Remove those rows from `A_eq` and `b_eq`

**Advantages**: Efficient for large matrices, randomized algorithm

**Sources**: [scipy/optimize/_remove_redundancy.py]() (function not shown in excerpt, but referenced)

## Stage 4: Solution Transformation (_postsolve)

After the solver returns a solution for the standard form problem, `_postsolve` reverses all transformations to produce the solution in the original problem space.

### Postsolve Process

```mermaid
flowchart TD
    Input["Standard Form Solution<br/>x_std from solver"]
    
    Unscale["Reverse Autoscaling<br/>x = C @ x_std<br/>if autoscale was used"]
    
    RemoveSlack["Remove Slack Variables<br/>x = x_std[0:n]<br/>Drop artificial variables"]
    
    UndoSplit["Reverse Variable Splits<br/>x_unbounded = x^+ - x^-<br/>Combine split pairs"]
    
    ApplyUndo["Apply Undo List in Reverse<br/>for op in reversed(undo):<br/>    restore variable"]
    
    ComputeSlack["Compute Slack Variables<br/>slack = b_ub - A_ub @ x"]
    
    ComputeCon["Compute Constraint Residuals<br/>con = b_eq - A_eq @ x"]
    
    Output["Original Space Solution<br/>x, fun, slack, con"]
    
    Input --> Unscale
    Unscale --> RemoveSlack
    RemoveSlack --> UndoSplit
    UndoSplit --> ApplyUndo
    ApplyUndo --> ComputeSlack
    ComputeSlack --> ComputeCon
    ComputeCon --> Output
```

### Undo Operations

The undo list is processed in **reverse order** (LIFO - last in, first out):

```python
for i in range(len(undo) - 1, -1, -1):
    op_type = undo[i][0]
    if op_type == "fixed":
        var_index, fixed_value = undo[i][1:]
        # Insert fixed value back into solution
        x = np.insert(x, var_index, fixed_value)
    elif op_type == "ub":
        var_index, old_ub = undo[i][1:]
        # Restore original upper bound
        bounds[var_index] = (bounds[var_index][0], old_ub)
    # ... other operations
```

**Sources**: [scipy/optimize/_linprog_util.py:1128-1248]()

### Computing Solution Components

After reversing transformations, compute solution quality metrics:

| Component | Formula | Description |
|-----------|---------|-------------|
| `x` | Transformed solution | Decision variables in original space |
| `fun` | `c @ x + c0` | Objective function value (includes constant term `c0`) |
| `slack` | `b_ub - A_ub @ x` | Slack in inequality constraints (should be ≥ 0) |
| `con` | `b_eq - A_eq @ x` | Residual of equality constraints (should be ≈ 0) |

**Sources**: [scipy/optimize/_linprog_util.py:1193-1248]()

## Integration with Main linprog Function

The pipeline is invoked from the main `linprog` function for legacy methods:

```mermaid
flowchart TD
    Start["linprog() called"]
    
    Parse["_parse_linprog<br/>Validate inputs"]
    
    CheckHiGHS{"method is<br/>HiGHS?"}
    
    HiGHSPath["Call _linprog_highs<br/>(internal presolve)"]
    
    LegacyWarning["Emit deprecation warning<br/>for legacy methods"]
    
    Presolve["_presolve<br/>(if presolve=True)"]
    
    Complete{"complete<br/>flag?"}
    
    GetAbc["_get_Abc<br/>Standard form conversion"]
    
    Autoscale["_autoscale<br/>(if autoscale=True)"]
    
    Solve["Call solver method<br/>_linprog_simplex<br/>_linprog_rs<br/>_linprog_ip"]
    
    Postsolve["_postsolve<br/>Transform back"]
    
    Check["_check_result<br/>Validate solution"]
    
    Return["Return OptimizeResult"]
    
    Start --> Parse
    Parse --> CheckHiGHS
    CheckHiGHS -->|"Yes"| HiGHSPath
    CheckHiGHS -->|"No"| LegacyWarning
    HiGHSPath --> Return
    LegacyWarning --> Presolve
    Presolve --> Complete
    Complete -->|"True"| Postsolve
    Complete -->|"False"| GetAbc
    GetAbc --> Autoscale
    Autoscale --> Solve
    Solve --> Postsolve
    Postsolve --> Check
    Check --> Return
```

**Key Code Locations**:
- Main dispatcher: [scipy/optimize/_linprog.py:626-722]()
- Presolve invocation: [scipy/optimize/_linprog.py:685-688]()
- Standard form conversion: [scipy/optimize/_linprog.py:694]()
- Postsolve invocation: [scipy/optimize/_linprog.py:715]()

**Sources**: [scipy/optimize/_linprog.py:178-722]()

## Performance Considerations

### When Presolve Helps

Presolve is most beneficial when:
- Problem has many fixed variables or tight bounds
- Constraint matrix has zero rows/columns
- Many singleton columns exist
- Equality constraints are redundant

### When to Disable Presolve

Set `options={'presolve': False}` when:
- Problem is already in optimal form
- Numerical issues suspected in redundancy removal
- Very small problems (overhead > benefit)
- Need exact constraint formulation (presolve may remove nearly-dependent constraints)

### Redundancy Removal Method Selection

| Method | Best For | Time Complexity |
|--------|----------|----------------|
| `'svd'` | Nearly full-rank dense matrices | O(mn²) |
| `'pivot'` | Rank-deficient dense matrices | O(m²n) |
| `'ID'` | Large matrices | O(mn log n) (randomized) |
| (auto) | Automatic selection | Chooses based on rank deficiency |

**Note**: Sparse problems automatically use pivot-based sparse method regardless of `rr_method`.

**Sources**: [scipy/optimize/_linprog.py:299-344](), [scipy/optimize/_remove_redundancy.py:1-12]()

## Testing and Validation

The presolve pipeline is extensively tested:

- **Unit tests**: [scipy/optimize/tests/test__remove_redundancy.py]() 
  - Tests for each redundancy removal method
  - Infeasibility detection
  - Zero row/column handling

- **Integration tests**: [scipy/optimize/tests/test_linprog.py]()
  - Tests with `presolve=True/False`
  - Fixed variable detection (`test_bounds_fixed`)
  - Zero row/column tests
  - Singleton row tests
  - Full Netlib problem suite

- **Benchmarks**: [benchmarks/benchmarks/optimize_linprog.py]()
  - Performance on Netlib problems
  - Magic square generation
  - Klee-Minty examples

**Sources**: [scipy/optimize/tests/test__remove_redundancy.py:1-20](), [scipy/optimize/tests/test_linprog.py:365-1027]()

---

