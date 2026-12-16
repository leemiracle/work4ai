<!-- source: DeepWiki mcp.deepwiki.com · repo scipy/scipy · page 9 scipy.interpolate - Interpolation · fetched 2026-11-19 -->

# scipy.interpolate - Interpolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scipy/integrate/tests/test_banded_ode_solvers.py](scipy/integrate/tests/test_banded_ode_solvers.py)
- [scipy/interpolate/__init__.py](scipy/interpolate/__init__.py)
- [scipy/interpolate/_bary_rational.py](scipy/interpolate/_bary_rational.py)
- [scipy/interpolate/_bsplines.py](scipy/interpolate/_bsplines.py)
- [scipy/interpolate/_cubic.py](scipy/interpolate/_cubic.py)
- [scipy/interpolate/_fitpack2.py](scipy/interpolate/_fitpack2.py)
- [scipy/interpolate/_fitpack_impl.py](scipy/interpolate/_fitpack_impl.py)
- [scipy/interpolate/_fitpack_py.py](scipy/interpolate/_fitpack_py.py)
- [scipy/interpolate/_fitpack_repro.py](scipy/interpolate/_fitpack_repro.py)
- [scipy/interpolate/_interpnd.pyx](scipy/interpolate/_interpnd.pyx)
- [scipy/interpolate/_interpolate.py](scipy/interpolate/_interpolate.py)
- [scipy/interpolate/_ndbspline.py](scipy/interpolate/_ndbspline.py)
- [scipy/interpolate/_ndgriddata.py](scipy/interpolate/_ndgriddata.py)
- [scipy/interpolate/_polyint.py](scipy/interpolate/_polyint.py)
- [scipy/interpolate/_ppoly.pyx](scipy/interpolate/_ppoly.pyx)
- [scipy/interpolate/_rbf.py](scipy/interpolate/_rbf.py)
- [scipy/interpolate/_rgi.py](scipy/interpolate/_rgi.py)
- [scipy/interpolate/_rgi_cython.pyx](scipy/interpolate/_rgi_cython.pyx)
- [scipy/interpolate/fitpack.py](scipy/interpolate/fitpack.py)
- [scipy/interpolate/fitpack/pardtc.f](scipy/interpolate/fitpack/pardtc.f)
- [scipy/interpolate/fitpack/splder.f](scipy/interpolate/fitpack/splder.f)
- [scipy/interpolate/fitpack/splev.f](scipy/interpolate/fitpack/splev.f)
- [scipy/interpolate/fitpack2.py](scipy/interpolate/fitpack2.py)
- [scipy/interpolate/interpolate.py](scipy/interpolate/interpolate.py)
- [scipy/interpolate/polyint.py](scipy/interpolate/polyint.py)
- [scipy/interpolate/rbf.py](scipy/interpolate/rbf.py)
- [scipy/interpolate/src/__fitpack.cc](scipy/interpolate/src/__fitpack.cc)
- [scipy/interpolate/src/__fitpack.h](scipy/interpolate/src/__fitpack.h)
- [scipy/interpolate/src/_dierckxmodule.cc](scipy/interpolate/src/_dierckxmodule.cc)
- [scipy/interpolate/src/_fitpackmodule.c](scipy/interpolate/src/_fitpackmodule.c)
- [scipy/interpolate/tests/test_bary_rational.py](scipy/interpolate/tests/test_bary_rational.py)
- [scipy/interpolate/tests/test_bsplines.py](scipy/interpolate/tests/test_bsplines.py)
- [scipy/interpolate/tests/test_fitpack.py](scipy/interpolate/tests/test_fitpack.py)
- [scipy/interpolate/tests/test_fitpack2.py](scipy/interpolate/tests/test_fitpack2.py)
- [scipy/interpolate/tests/test_interpolate.py](scipy/interpolate/tests/test_interpolate.py)
- [scipy/interpolate/tests/test_polyint.py](scipy/interpolate/tests/test_polyint.py)
- [scipy/interpolate/tests/test_rbf.py](scipy/interpolate/tests/test_rbf.py)
- [scipy/interpolate/tests/test_rgi.py](scipy/interpolate/tests/test_rgi.py)

</details>



## Purpose and Scope

The `scipy.interpolate` module provides a comprehensive suite of tools for interpolating and approximating functions in one and multiple dimensions. It offers methods ranging from simple polynomial interpolation to sophisticated B-splines and tensor product splines, catering to both structured (gridded) and unstructured data.

This document covers:
- **Univariate interpolation**: B-splines, cubic splines, polynomial interpolators
- **Multivariate interpolation**: Grid-based and scattered data interpolation
- **Spline construction and manipulation**: Fitting, smoothing, differentiation, integration
- **Legacy FITPACK interfaces**: Wrapper functions for classical Fortran routines

For multivariate scattered data interpolation (Delaunay-based methods, RBF), see the related functionality. For optimization-based curve fitting, see [scipy.optimize](#5).

Sources: [scipy/interpolate/__init__.py:1-229]()

---

## Module Organization and Main Components

The module is organized into functional groups based on interpolation methodology:

```mermaid
graph TB
    subgraph "Public API Layer"
        bspline["BSpline<br/>B-spline basis representation"]
        ppoly["PPoly, BPoly<br/>Power/Bernstein basis"]
        ndppoly["NdPPoly<br/>N-D piecewise polynomials"]
        ndbspline["NdBSpline<br/>N-D tensor product B-splines"]
        
        make_interp["make_interp_spline<br/>Interpolating B-splines"]
        make_lsq["make_lsq_spline<br/>Least-squares splines"]
        make_smooth["make_smoothing_spline<br/>Smoothing splines"]
        
        cubic["CubicSpline<br/>Natural/clamped/not-a-knot"]
        pchip["PchipInterpolator<br/>Shape-preserving"]
        akima["Akima1DInterpolator<br/>Visually pleasing"]
        hermite["CubicHermiteSpline<br/>C1 with derivatives"]
        
        krogh["KroghInterpolator<br/>Polynomial + derivatives"]
        bary["BarycentricInterpolator<br/>Barycentric form"]
        
        rgi["RegularGridInterpolator<br/>N-D gridded data"]
        
        interp1d["interp1d<br/>(legacy, deprecated)"]
    end
    
    subgraph "Implementation Layer"
        _bsplines["_bsplines.py<br/>BSpline core"]
        _cubic["_cubic.py<br/>Cubic variants"]
        _interpolate["_interpolate.py<br/>PPoly, BPoly, legacy"]
        _polyint["_polyint.py<br/>Polynomial interpolators"]
        _rgi_impl["_rgi.py<br/>Grid interpolation"]
        _ndbspline_impl["_ndbspline.py<br/>Tensor product splines"]
        
        _ppoly_pyx["_ppoly.pyx<br/>Cython evaluation"]
        _dierckx["_dierckx (C++)<br/>B-spline evaluation"]
        
        fitpack_impl["_fitpack_impl.py<br/>FITPACK wrappers"]
        fitpack2["_fitpack2.py<br/>OOP FITPACK interface"]
    end
    
    subgraph "External Dependencies"
        fitpack_fortran["FITPACK (Fortran)<br/>curfit, parcur, surfit"]
        lapack["LAPACK<br/>Banded solvers"]
    end
    
    bspline --> _bsplines
    make_interp --> _bsplines
    make_lsq --> _bsplines
    make_smooth --> _bsplines
    
    cubic --> _cubic
    pchip --> _cubic
    akima --> _cubic
    hermite --> _cubic
    
    ppoly --> _interpolate
    ndppoly --> _interpolate
    interp1d --> _interpolate
    
    krogh --> _polyint
    bary --> _polyint
    
    rgi --> _rgi_impl
    ndbspline --> _ndbspline_impl
    
    _bsplines --> _dierckx
    _cubic --> _ppoly_pyx
    _interpolate --> _ppoly_pyx
    _rgi_impl --> _ppoly_pyx
    
    _bsplines --> lapack
    fitpack_impl --> fitpack_fortran
    fitpack2 --> fitpack_fortran
```

**Key architectural features:**
1. **Basis representations**: B-spline basis (`BSpline`) vs. power basis (`PPoly`) vs. Bernstein basis (`BPoly`)
2. **Construction methods**: Separate factory functions for different constraints (interpolation, LSQ, smoothing)
3. **Performance layer**: Python for validation/dispatch, Cython for loops, Fortran for linear algebra
4. **Array API compatibility**: Support for NumPy, CuPy, JAX arrays via `scipy._lib._array_api`

Sources: [scipy/interpolate/__init__.py:1-229](), [scipy/interpolate/_bsplines.py:1-1200](), [scipy/interpolate/_cubic.py:1-700](), [scipy/interpolate/_interpolate.py:1-1500]()

---

## B-spline Framework

The `BSpline` class is the core univariate B-spline object, representing splines in the B-spline basis:

$$S(x) = \sum_{j=0}^{n-1} c_j B_{j,k;t}(x)$$

where $B_{j,k;t}$ are B-spline basis functions of degree $k$ defined by knot vector $t$.

```mermaid
graph TB
    subgraph "BSpline Class"
        bspline_init["BSpline(t, c, k)<br/>t: knots (n+k+1,)<br/>c: coefficients (n, ...)<br/>k: degree"]
        bspline_call["__call__(x, nu=0)<br/>Evaluate at points x<br/>nu: derivative order"]
        bspline_deriv["derivative(nu=1)<br/>Return derivative as BSpline"]
        bspline_antideriv["antiderivative(nu=1)<br/>Return antiderivative as BSpline"]
        bspline_integrate["integrate(a, b)<br/>Definite integral"]
        bspline_insert["insert_knot(x, m=1)<br/>Knot insertion"]
        bspline_design["design_matrix(x, t, k)<br/>Basis function values"]
        bspline_basis["basis_element(t)<br/>Single basis function"]
    end
    
    subgraph "Construction Methods"
        make_interp["make_interp_spline(x, y, k=3)<br/>Interpolating spline<br/>S(x[i]) = y[i]"]
        make_lsq["make_lsq_spline(x, y, t, k=3)<br/>Least-squares fit<br/>Given knots t"]
        make_smooth["make_smoothing_spline(x, y, lam=None)<br/>Penalized smoothing<br/>Balance fit vs smoothness"]
        
        bc_types["Boundary conditions:<br/>natural, clamped, periodic<br/>not-a-knot"]
    end
    
    subgraph "Evaluation Pipeline"
        validate["Input validation<br/>Check shapes, finiteness"]
        find_interval["find_interval(x)<br/>Locate x in knot vector"]
        deboor["de Boor's algorithm<br/>Stable evaluation"]
        extrapolate["Extrapolation<br/>Linear or periodic"]
    end
    
    make_interp --> bspline_init
    make_lsq --> bspline_init
    make_smooth --> bspline_init
    
    bc_types --> make_interp
    
    bspline_call --> validate
    validate --> find_interval
    find_interval --> deboor
    deboor --> extrapolate
    
    style bspline_init fill:#f9f9f9
    style make_interp fill:#f9f9f9
```

**BSpline lifecycle:**

1. **Construction**: Factory functions (`make_interp_spline`, `make_lsq_spline`, `make_smoothing_spline`) set up knot vectors and solve for coefficients
2. **Evaluation**: `__call__(x)` uses de Boor's algorithm for numerical stability
3. **Manipulation**: Derivatives, antiderivatives, knot insertion preserve B-spline form
4. **Integration**: Exact integration via antiderivative evaluation

**Key implementation details:**
- Knot vector `t` has length `n + k + 1` for `n` coefficients and degree `k`
- Base interval is `[t[k], t[n]]` with multiplicity `k+1` at endpoints
- Evaluation uses Cython extension `_dierckx.evaluate_spline()` for performance
- Design matrix returns sparse CSR array for efficient linear algebra

Sources: [scipy/interpolate/_bsplines.py:70-730](), [scipy/interpolate/tests/test_bsplines.py:49-722]()

---

## B-spline Construction Pipeline

The three primary construction methods differ in their constraints and solution methods:

```mermaid
graph TB
    subgraph "make_interp_spline"
        interp_input["Input: x, y, k, bc_type"]
        interp_knots["Construct knots:<br/>- augmented: [x[0]]*k, x, [x[-1]]*k<br/>- adjust for bc_type"]
        interp_colloc["Collocation matrix:<br/>B(x[i]; j, t) for all i, j"]
        interp_bc["Apply boundary conditions:<br/>natural, clamped, periodic<br/>not-a-knot"]
        interp_solve["Solve linear system:<br/>solve_banded() or cho_solve_banded()"]
        interp_output["Output: BSpline(t, c, k)"]
        
        interp_input --> interp_knots
        interp_knots --> interp_colloc
        interp_colloc --> interp_bc
        interp_bc --> interp_solve
        interp_solve --> interp_output
    end
    
    subgraph "make_lsq_spline"
        lsq_input["Input: x, y, t, k<br/>User provides knots t"]
        lsq_design["Design matrix:<br/>BSpline.design_matrix(x, t, k)"]
        lsq_lstsq["Least-squares:<br/>Minimize ||B*c - y||^2"]
        lsq_solve["Solve: ssl.lsqr() or linalg.lstsq()"]
        lsq_output["Output: BSpline(t, c, k)"]
        
        lsq_input --> lsq_design
        lsq_design --> lsq_lstsq
        lsq_lstsq --> lsq_solve
        lsq_solve --> lsq_output
    end
    
    subgraph "make_smoothing_spline"
        smooth_input["Input: x, y, lam=None"]
        smooth_knots["Knots at unique x values"]
        smooth_penalty["Penalized objective:<br/>||B*c - y||^2 + lam * ||D^2*c||^2"]
        smooth_gcv["If lam=None:<br/>Minimize GCV score"]
        smooth_solve["Solve banded system:<br/>Woodbury algorithm"]
        smooth_output["Output: BSpline(t, c, k=3)"]
        
        smooth_input --> smooth_knots
        smooth_knots --> smooth_penalty
        smooth_penalty --> smooth_gcv
        smooth_gcv --> smooth_solve
        smooth_solve --> smooth_output
    end
    
    style interp_solve fill:#f9f9f9
    style lsq_solve fill:#f9f9f9
    style smooth_solve fill:#f9f9f9
```

**Algorithm selection:**

| Method | Constraints | Solver | Use case |
|--------|-------------|--------|----------|
| `make_interp_spline` | Exact interpolation at knots | Banded linear system | Smooth curve through all points |
| `make_lsq_spline` | User-specified knots | Sparse least-squares | Control knot placement for fitting |
| `make_smoothing_spline` | Penalized smoothness | Regularized system + GCV | Noisy data, automatic smoothing |

**Boundary condition handling in `make_interp_spline`:**
- **natural**: Second derivative = 0 at endpoints (cubic only)
- **clamped**: Specified first derivative at endpoints
- **periodic**: `y[0] == y[-1]`, continuous derivatives
- **not-a-knot**: Third derivative continuous at `x[1]` and `x[-2]`

**Implementation notes:**
- `_not_a_knot()` function constructs constraint rows for not-a-knot BC
- Periodic splines use `_periodic_knots()` for circular knot vector
- Smoothing uses `_woodbury_algorithm()` for efficient banded+rank-k solver
- GCV cross-validation in `make_smoothing_spline` uses golden section search

Sources: [scipy/interpolate/_bsplines.py:731-1200](), [scipy/interpolate/tests/test_bsplines.py:513-548]()

---

## Cubic Spline Variants

The `_cubic.py` module provides specialized cubic interpolators with different continuity and shape-preservation properties:

```mermaid
graph TB
    subgraph "Cubic Spline Hierarchy"
        base["PPoly<br/>Base piecewise polynomial"]
        hermite["CubicHermiteSpline<br/>C1 smooth<br/>Given y and dy/dx"]
        
        pchip["PchipInterpolator<br/>Shape-preserving<br/>Auto derivatives"]
        akima["Akima1DInterpolator<br/>Visually pleasing<br/>Auto derivatives"]
        cubicspline["CubicSpline<br/>C2 smooth<br/>Boundary conditions"]
        
        hermite --> base
        pchip --> hermite
        akima --> hermite
        cubicspline --> base
    end
    
    subgraph "Derivative Selection"
        pchip_algo["PCHIP algorithm:<br/>Weighted harmonic mean<br/>Preserve monotonicity"]
        akima_algo["Akima algorithm:<br/>Weight by curvature<br/>Reduce overshoot"]
        cubic_algo["Natural/clamped/<br/>not-a-knot BC<br/>Solve tridiagonal"]
        
        pchip --> pchip_algo
        akima --> akima_algo
        cubicspline --> cubic_algo
    end
    
    subgraph "Characteristics"
        pchip_props["PCHIP:<br/>- Monotonic if data is<br/>- No overshoot<br/>- C1 continuous"]
        akima_props["Akima:<br/>- Less oscillation<br/>- Visual smoothness<br/>- C1 continuous"]
        cubic_props["CubicSpline:<br/>- Minimal curvature<br/>- C2 continuous<br/>- Can overshoot"]
    end
```

**Algorithm comparison:**

| Class | Continuity | Derivative choice | Key property |
|-------|-----------|-------------------|--------------|
| `CubicHermiteSpline` | C1 | User-specified | Full control over slopes |
| `PchipInterpolator` | C1 | Weighted harmonic mean | Monotonicity-preserving |
| `Akima1DInterpolator` | C1 | Weighted by curvature | Reduced oscillation |
| `CubicSpline` | C2 | Minimize curvature | Natural cubic spline |

**PCHIP derivative formula:**

For interior points, if slopes $m_k = (y_{k+1} - y_k) / h_k$ have consistent sign:
$$\frac{w_1 + w_2}{f'_k} = \frac{w_1}{m_{k-1}} + \frac{w_2}{m_k}$$
where $w_1 = 2h_k + h_{k-1}$ and $w_2 = h_k + 2h_{k-1}$.

If signs differ or either is zero, set $f'_k = 0$.

**Akima derivative formula:**

$$d_k = \frac{|m_{k+1} - m_k| \cdot m_{k-1} + |m_{k-1} - m_{k-2}| \cdot m_k}{|m_{k+1} - m_k| + |m_{k-1} - m_{k-2}|}$$

This weights by the difference in adjacent slopes to reduce influence of outliers.

**CubicSpline boundary conditions:**
- **natural**: Second derivative = 0 (default)
- **clamped**: Specify first derivative values
- **periodic**: Continuous through wraparound
- **not-a-knot**: Remove discontinuity in third derivative

**Implementation:**
- All cubic variants inherit from `PPoly` for evaluation
- Coefficients stored in power basis: $c_0 + c_1(x-x_i) + c_2(x-x_i)^2 + c_3(x-x_i)^3$
- Evaluation uses Cython `_ppoly.evaluate()` for performance
- `prepare_input()` helper validates and normalizes x, y arrays

Sources: [scipy/interpolate/_cubic.py:1-700](), [scipy/interpolate/tests/test_polyint.py:149-161]()

---

## Piecewise Polynomial Representation

The `PPoly`, `BPoly`, and `NdPPoly` classes represent piecewise polynomials in different bases:

```mermaid
graph TB
    subgraph "PPoly: Power Basis"
        ppoly_def["PPoly(c, x)<br/>c: (k, m, ...) coefficients<br/>x: (m+1,) breakpoints"]
        ppoly_eval["Evaluation:<br/>sum(c[j] * (x-x[i])^(k-1-j))"]
        ppoly_ops["Operations:<br/>derivative, antiderivative<br/>integrate, solve, roots"]
    end
    
    subgraph "BPoly: Bernstein Basis"
        bpoly_def["BPoly(c, x)<br/>Bernstein polynomials"]
        bpoly_convert["from_power_basis<br/>from_derivatives"]
        bpoly_stable["Numerically stable<br/>for degree elevation"]
    end
    
    subgraph "NdPPoly: Tensor Product"
        ndppoly_def["NdPPoly(c, x, x2, ...)<br/>N-dimensional"]
        ndppoly_eval["Tensor product evaluation<br/>Iterate over dimensions"]
    end
    
    subgraph "Evaluation Engine (Cython)"
        ppoly_pyx["_ppoly.pyx<br/>evaluate(c, x, xp, dx)<br/>Fast interval search<br/>Horner's method"]
        ndppoly_pyx["_ppoly.pyx<br/>evaluate_nd(c, xs, xp)<br/>Nested evaluation"]
    end
    
    ppoly_eval --> ppoly_pyx
    ndppoly_eval --> ndppoly_pyx
    
    ppoly_def --> ppoly_ops
    bpoly_def --> bpoly_convert
    
    style ppoly_pyx fill:#f9f9f9
```

**PPoly coefficients structure:**
- Shape: `(k, m, ...)` for degree `k-1` polynomials in `m` intervals
- Coefficient `c[j, i]` multiplies $(x - x_i)^{k-1-j}$
- Highest degree term comes first
- Trailing dimensions allow vectorized evaluation

**Key operations:**
- `derivative(nu)`: Differentiate each piece, reduce degree by `nu`
- `antiderivative(nu)`: Integrate each piece, increase degree by `nu`
- `integrate(a, b)`: Definite integral via antiderivative
- `solve(y)`: Find roots of `P(x) - y = 0` using companion matrices
- `roots()`: Eigenvalues of companion matrix per interval

**BPoly advantages:**
- Bernstein basis: $\sum_{j=0}^k c_j \binom{k}{j} t^j (1-t)^{k-j}$ where $t = (x-a)/(b-a)$
- Convex hull property: polynomial lies in convex hull of control points
- Stable under degree elevation
- `from_derivatives()`: Construct from values and derivatives (Hermite interpolation)

**NdPPoly tensor product:**
- Represents $P(x_1, ..., x_n) = \sum_{i_1,...,i_n} c_{i_1,...,i_n} \prod_j \phi_j(x_j)$
- Evaluation iterates over dimensions using 1D polynomial evaluation
- Used internally by `RegularGridInterpolator` for cubic/quintic methods

Sources: [scipy/interpolate/_interpolate.py:400-1500](), [scipy/interpolate/_ppoly.pyx:1-500]()

---

## Grid-Based Interpolation

`RegularGridInterpolator` handles interpolation on structured grids in arbitrary dimensions:

```mermaid
graph TB
    subgraph "RegularGridInterpolator"
        rgi_init["RegularGridInterpolator(points, values)<br/>points: tuple of 1-D arrays<br/>values: n-D array on grid"]
        
        rgi_methods["Methods:<br/>- linear: multilinear<br/>- nearest: nearest neighbor<br/>- slinear: linear spline<br/>- cubic: cubic spline<br/>- quintic: quintic spline<br/>- pchip: PCHIP per axis"]
        
        rgi_eval["__call__(xi)<br/>xi: (N, ndim) query points"]
        rgi_bc["bounds_error, fill_value<br/>Extrapolation control"]
    end
    
    subgraph "Implementation Dispatch"
        linear_path["Linear method<br/>_evaluate_linear()"]
        spline_path["Spline methods<br/>NdBSpline or NdPPoly"]
        nearest_path["Nearest method<br/>_evaluate_nearest()"]
        
        linear_cython["_rgi_cython.pyx<br/>evaluate_linear_2d<br/>Fast 2D case"]
        
        ndbspline["NdBSpline<br/>Tensor product B-spline"]
        ndppoly["NdPPoly<br/>Tensor product PPoly"]
    end
    
    subgraph "Interpolation Quality"
        linear_props["Linear:<br/>- Fast<br/>- C0 continuous<br/>- Exact at nodes"]
        
        cubic_props["Cubic:<br/>- Smooth<br/>- C2 continuous<br/>- Can overshoot"]
        
        pchip_props["PCHIP:<br/>- Shape-preserving<br/>- C1 continuous<br/>- No overshoot"]
    end
    
    rgi_eval --> linear_path
    rgi_eval --> spline_path
    rgi_eval --> nearest_path
    
    linear_path --> linear_cython
    spline_path --> ndbspline
    spline_path --> ndppoly
    
    style linear_cython fill:#f9f9f9
```

**Method selection criteria:**

| Method | Speed | Continuity | Overshoot | Best for |
|--------|-------|-----------|-----------|----------|
| `nearest` | Fastest | C-1 (discontinuous) | None | Categorical data |
| `linear` | Fast | C0 | Some | Quick approximation |
| `slinear` | Medium | C1 | Moderate | Smooth approximation |
| `cubic` | Slow | C2 | Yes | Very smooth functions |
| `pchip` | Slow | C1 | Minimal | Monotonic data |
| `quintic` | Slowest | C4 | Yes | Highest smoothness |

**2D linear interpolation optimization:**
- Cython implementation `_rgi_cython.evaluate_linear_2d()` for 2D case
- Direct computation without forming NdPPoly object
- Significant speedup for common use case

**Tensor product spline construction:**
- For `cubic`/`quintic`: Fit 1D splines along each axis separately
- Coefficients form an `n`-dimensional array
- Evaluation uses nested 1D spline evaluation
- `NdBSpline` for B-spline basis, `NdPPoly` for power basis

**Boundary handling:**
- `bounds_error=True`: Raise `ValueError` for out-of-bounds points
- `bounds_error=False`: Use `fill_value` (default `np.nan`)
- Extrapolation based on edge intervals when allowed

Sources: [scipy/interpolate/_rgi.py:1-800](), [scipy/interpolate/tests/test_rgi.py:1-1000]()

---

## N-Dimensional B-splines

`NdBSpline` extends B-splines to multiple dimensions via tensor products:

```mermaid
graph TB
    subgraph "NdBSpline Structure"
        ndbs_init["NdBSpline(t, c, k)<br/>t: tuple of knot vectors<br/>c: (n1, n2, ..., nN, ...)<br/>k: tuple of degrees"]
        
        ndbs_eval["__call__(xi)<br/>xi: (M, ndim) points"]
        
        ndbs_deriv["derivative(nu)<br/>nu: tuple of orders<br/>per dimension"]
        
        ndbs_design["design_matrix(xi, t, k)<br/>Kronecker product of<br/>1D design matrices"]
    end
    
    subgraph "Construction"
        make_ndbspl["make_ndbspl(points, values, k)<br/>Wrapper for tensor product"]
        
        construct_1d["For each dimension:<br/>Construct 1D BSpline"]
        
        tensor_coef["Solve tensor problem:<br/>Kronecker products"]
    end
    
    subgraph "Evaluation"
        basis_eval["Evaluate each dimension:<br/>B_i(x_i) for i=1..N"]
        
        tensor_prod["Tensor product:<br/>sum over all (i1,...,iN):<br/>c[i1,...,iN] * prod(B_ij(x_j))"]
        
        dierckx_call["_dierckx.data_matrix_vector<br/>Vectorized evaluation"]
    end
    
    ndbs_eval --> basis_eval
    basis_eval --> tensor_prod
    tensor_prod --> dierckx_call
    
    make_ndbspl --> construct_1d
    construct_1d --> tensor_coef
    tensor_coef --> ndbs_init
    
    style dierckx_call fill:#f9f9f9
```

**Tensor product formula:**
$$S(x_1, ..., x_N) = \sum_{i_1=0}^{n_1-1} ... \sum_{i_N=0}^{n_N-1} c_{i_1,...,i_N} \prod_{j=1}^N B_{i_j, k_j; t_j}(x_j)$$

**Design matrix construction:**
- 1D design matrices $D_j$ for each dimension
- Full design matrix: $D = D_1 \otimes D_2 \otimes ... \otimes D_N$ (Kronecker product)
- Sparse CSR format maintained throughout
- Used for least-squares fitting on grids

**Derivative computation:**
- Derivative in dimension $j$: Apply 1D derivative operator to that dimension's basis
- Mixed derivatives: Apply operators sequentially
- Returns new `NdBSpline` with adjusted coefficients

**Memory efficiency:**
- Coefficients stored as C-contiguous array
- Vectorized evaluation over multiple query points
- Lazy construction of design matrices

**Use cases:**
- Interpolation on regular grids (via `make_ndbspl`)
- Least-squares fitting with tensor product bases
- Smoothing on structured data

Sources: [scipy/interpolate/_ndbspline.py:1-550](), [scipy/interpolate/tests/test_bsplines.py:1200-1400]()

---

## Polynomial Interpolators

Classical polynomial interpolators for exact interpolation at specified points:

```mermaid
graph TB
    subgraph "KroghInterpolator"
        krogh_init["KroghInterpolator(xi, yi)<br/>Hermite interpolation"]
        krogh_call["__call__(x)<br/>Evaluate polynomial"]
        krogh_deriv["derivative(x, der=1)<br/>Single derivative"]
        krogh_derivs["derivatives(x, der=None)<br/>All derivatives"]
        
        krogh_algo["Newton's divided<br/>differences"]
        krogh_matrix["Triangular matrix<br/>of differences"]
    end
    
    subgraph "BarycentricInterpolator"
        bary_init["BarycentricInterpolator(xi, yi)<br/>Lagrange form"]
        bary_call["__call__(x)<br/>Barycentric formula"]
        bary_add["add_xi(xi, yi)<br/>Incremental addition"]
        bary_weights["Barycentric weights<br/>w_i = 1/prod(xi - xj)"]
        
        bary_formula["P(x) = sum(w_i * yi / (x - xi)) /<br/>sum(w_i / (x - xi))"]
    end
    
    subgraph "Properties"
        krogh_props["Krogh:<br/>- Exact fit<br/>- Supports derivatives<br/>- Numerically unstable<br/>for n > 20"]
        
        bary_props["Barycentric:<br/>- Exact fit<br/>- Numerically stable<br/>- Efficient updates<br/>- O(n) evaluation"]
    end
    
    krogh_call --> krogh_algo
    krogh_algo --> krogh_matrix
    
    bary_call --> bary_weights
    bary_weights --> bary_formula
    
    style krogh_matrix fill:#f9f9f9
    style bary_formula fill:#f9f9f9
```

**KroghInterpolator algorithm:**
1. Construct divided difference table
2. Represent polynomial in Newton form: $P(x) = a_0 + a_1(x-x_0) + a_2(x-x_0)(x-x_1) + ...$
3. Evaluate using nested multiplication (Horner-like)
4. Derivatives computed by differentiating Newton form

**BarycentricInterpolator formula:**
$$P(x) = \frac{\sum_{i=0}^n \frac{w_i}{x - x_i} y_i}{\sum_{i=0}^n \frac{w_i}{x - x_i}}$$
where $w_i = \frac{1}{\prod_{j \neq i}(x_i - x_j)}$

**Advantages of barycentric form:**
- Numerically stable for well-conditioned point sets
- O(n) evaluation after O(n²) weight precomputation
- Easy to add new interpolation points incrementally
- No polynomial root-finding required

**Limitations:**
- Both methods suffer from Runge phenomenon for equally-spaced points
- High-degree polynomials (n > 20) are numerically unstable
- Prefer splines for most practical applications
- Useful for theoretical work and when exact polynomial fit is required

**Special case - Lagrange polynomial:**
The `lagrange()` function constructs a polynomial using Newton's divided differences but returns a `numpy.poly1d` object (legacy interface).

Sources: [scipy/interpolate/_polyint.py:1-800](), [scipy/interpolate/tests/test_polyint.py:163-332]()

---

## FITPACK Legacy Interface

SciPy provides wrappers for the FITPACK Fortran library (Dierckx, 1980s), offering both functional and object-oriented interfaces:

```mermaid
graph TB
    subgraph "Functional Interface (fitpack_py)"
        splrep["splrep(x, y, k=3, s=0)<br/>Compute spline representation"]
        splev["splev(x, tck, der=0)<br/>Evaluate spline"]
        splint["splint(a, b, tck)<br/>Integrate spline"]
        sproot["sproot(tck)<br/>Find roots (k=3 only)"]
        spalde["spalde(x, tck)<br/>All derivatives at x"]
        splder["splder(tck, n=1)<br/>Derivative representation"]
        splantider["splantider(tck, n=1)<br/>Antiderivative representation"]
        insert["insert(x, tck, m=1)<br/>Insert knot"]
        
        splprep["splprep(u, k=3, s=0)<br/>Parametric curve"]
    end
    
    subgraph "OOP Interface (fitpack2)"
        univariate["UnivariateSpline(x, y, k=3)<br/>Smoothing spline"]
        interp_uni["InterpolatedUnivariateSpline<br/>Interpolating (s=0)"]
        lsq_uni["LSQUnivariateSpline(x, y, t)<br/>Explicit knots"]
        
        bivariate["BivariateSpline<br/>Abstract base"]
        smooth_biv["SmoothBivariateSpline<br/>Smoothing on scatter"]
        rect_biv["RectBivariateSpline<br/>Gridded data"]
        lsq_biv["LSQBivariateSpline<br/>Explicit knots"]
    end
    
    subgraph "Fortran Backend"
        curfit["curfit.f<br/>1D spline fitting"]
        parcur["parcur.f<br/>Parametric curves"]
        surfit["surfit.f<br/>2D surface fitting"]
        fpchec["fpchec.f<br/>Input validation"]
        fpbspl["fpbspl.f<br/>B-spline evaluation"]
    end
    
    splrep --> curfit
    splprep --> parcur
    
    univariate --> curfit
    smooth_biv --> surfit
    
    splev --> fpbspl
    
    style curfit fill:#f9f9f9
    style fpbspl fill:#f9f9f9
```

**FITPACK vs Modern Interface:**

| Feature | FITPACK | Modern (`make_*_spline`) |
|---------|---------|--------------------------|
| **Return type** | Tuple `(t, c, k)` | `BSpline` object |
| **Smoothing** | `s` parameter | `make_smoothing_spline(lam)` |
| **Knot selection** | Automatic | Explicit control |
| **Array API** | NumPy only | NumPy, CuPy, JAX, etc. |
| **Recommended** | No (legacy) | Yes |

**Key FITPACK functions:**

- `splrep()`: Calls `curfit.f` driver, which calls `fpcurf.f` for actual fitting
- Smoothing parameter `s`: Target for sum of squared residuals
- Knot selection: Automatic via Newton iteration to achieve smoothing level
- Weight parameter `w`: Per-point weights for weighted least-squares

**Migration path:**
- `splrep(x, y, s=0)` → `make_interp_spline(x, y)`
- `splrep(x, y, s=s)` → `make_smoothing_spline(x, y, lam=...)`
- `splrep(x, y, t=t)` → `make_lsq_spline(x, y, t)`
- Object-oriented interfaces are thin wrappers around FITPACK

**2D FITPACK:**
- `bisplrep()` / `bisplev()`: Functional interface for bivariate splines
- `RectBivariateSpline`: For data on rectangular grids
- `SmoothBivariateSpline`: For scattered 2D data
- Internally calls `surfit.f` and related routines

**Limitations:**
- FITPACK uses Fortran integer indexing (32-bit or 64-bit depending on BLAS)
- No support for periodic boundary conditions in some routines
- Extrapolation behavior differs from modern interface
- Limited to degrees k ≤ 5

Sources: [scipy/interpolate/_fitpack_py.py:1-1000](), [scipy/interpolate/_fitpack2.py:1-1500](), [scipy/interpolate/tests/test_fitpack.py:1-500]()

---

## Implementation Architecture

The module employs a multi-layered architecture for performance and maintainability:

```mermaid
graph TB
    subgraph "Layer 1: Python API"
        public["Public functions<br/>make_interp_spline<br/>CubicSpline, etc."]
        validate["Input validation<br/>Type checking<br/>Shape checking"]
        dispatch["Method dispatch<br/>Array API namespace"]
    end
    
    subgraph "Layer 2: Python Logic"
        bsplines_py["_bsplines.py<br/>Knot construction<br/>Collocation setup"]
        cubic_py["_cubic.py<br/>Derivative selection<br/>Coefficient solving"]
        rgi_py["_rgi.py<br/>Grid indexing<br/>Method routing"]
    end
    
    subgraph "Layer 3: Cython Extensions"
        ppoly_pyx["_ppoly.pyx<br/>evaluate()<br/>evaluate_nd()"]
        rgi_pyx["_rgi_cython.pyx<br/>evaluate_linear_2d()<br/>find_indices()"]
    end
    
    subgraph "Layer 4: C++ Extensions"
        dierckx_cc["_dierckxmodule.cc<br/>evaluate_spline()<br/>data_matrix()"]
        fitpack_cc["__fitpack.cc<br/>Givens rotations<br/>Banded solvers"]
    end
    
    subgraph "Layer 5: Fortran Libraries"
        fitpack_f["FITPACK<br/>curfit.f, surfit.f<br/>fpbspl.f"]
        lapack["LAPACK<br/>Banded solvers<br/>Cholesky, LDLT"]
    end
    
    public --> validate
    validate --> dispatch
    dispatch --> bsplines_py
    dispatch --> cubic_py
    dispatch --> rgi_py
    
    bsplines_py --> dierckx_cc
    cubic_py --> ppoly_pyx
    rgi_py --> rgi_pyx
    
    dierckx_cc --> fitpack_cc
    bsplines_py --> lapack
    fitpack_cc --> fitpack_f
    
    style ppoly_pyx fill:#f9f9f9
    style dierckx_cc fill:#f9f9f9
    style fitpack_f fill:#f9f9f9
```

**Performance optimization strategies:**

1. **Fast paths for common cases:**
   - 2D linear interpolation: Direct Cython implementation
   - Degree-0 B-splines: Simplified evaluation
   - Uniform grids: Optimized interval search

2. **Efficient data structures:**
   - C-contiguous arrays for cache efficiency
   - Sparse CSR matrices for design matrices
   - Banded matrix solvers for spline fitting

3. **Parallelization:**
   - `evaluate_spline()` releases GIL for multi-threading
   - Vectorized evaluation over multiple points
   - Concurrent thread testing in test suite

**Array API compatibility:**
- `array_namespace(x, y)` detects input array library
- Returns namespace object (e.g., `numpy`, `cupy`, `jax.numpy`)
- `@xp_capabilities()` decorator marks compatible functions
- Automatic conversion between namespaces where needed

**Example - BSpline evaluation:**
1. Python: Validate inputs, handle extrapolation mode
2. Python: Convert to C-contiguous float64 if needed
3. Cython: `_dierckx.evaluate_spline()` - fast interval search + evaluation
4. C++: De Boor's algorithm for stable basis evaluation
5. Return: Convert back to input array namespace

**Testing strategy:**
- Parametric tests across all interpolation methods
- Reference data from FITPACK, R, MATLAB
- High-precision validation using `mpmath`
- Concurrent execution tests for thread safety
- Array API compatibility tests via `make_xp_test_case`

Sources: [scipy/interpolate/_bsplines.py:509-576](), [scipy/interpolate/src/_dierckxmodule.cc:1-1000](), [scipy/interpolate/_ppoly.pyx:1-200]()

---

