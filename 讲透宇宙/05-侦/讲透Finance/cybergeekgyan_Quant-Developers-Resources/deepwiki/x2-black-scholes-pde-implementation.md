<!-- source: DeepWiki mcp.deepwiki.com · repo cybergeekgyan/Quant-Developers-Resources · extra page Black-Scholes PDE Implementation · fetched 2026-11-12 -->

# Black-Scholes PDE Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Financial Theory/readme.md](Financial Theory/readme.md)
- [Mathematics/Stochastic Calculus/readme.md](Mathematics/Stochastic Calculus/readme.md)
- [Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md](Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md)

</details>



## Purpose and Scope

This page documents the Black-Scholes PDE derivation and numerical solution project located at `Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/`. The project bridges mathematical theory and computational practice: it derives the Black-Scholes PDE from first principles, solves it numerically using the Finite Difference Method (FDM) explicit scheme, and validates the result against the closed-form analytical solution.

This page covers the mathematical structure, numerical method, Python implementation, and validation approach. For the theoretical stochastic calculus background (Brownian motion, Itô's lemma, martingales), see [Stochastic Calculus](#3.5). For how Black-Scholes pricing fits within the broader derivatives theory covered in the repo, see [Derivatives and Options Pricing](#4.2). For the companion project that applies Black-Scholes to live option chain data, see [Option Chain Analyser and Payoff Visualizer](#9.3.2).

---

## Mathematical Foundation

The Black-Scholes PDE is derived from two inputs: a model for the underlying asset price and an arbitrage-free replication argument.

### Underlying Price Model

The stock price $S$ is assumed to follow a geometric Brownian motion:

$$dS = \mu S \, dt + \sigma S \, dW_t$$

where $\mu$ is the drift, $\sigma$ is the volatility, and $W_t$ is a standard Wiener process.

### Itô's Lemma and Risk-Neutral Valuation

Applying **Itô's Lemma** to the option price $V(S, t)$ and constructing a delta-hedged portfolio eliminates the stochastic term. Under the **risk-neutral measure**, the resulting PDE is:

$$\frac{\partial V}{\partial t} + \frac{1}{2}\sigma^2 S^2 \frac{\partial^2 V}{\partial S^2} + rS \frac{\partial V}{\partial S} - rV = 0$$

This is a **parabolic PDE** — the same class as the heat equation — and is solved backwards in time from the terminal payoff condition.

**Derivation Flow:**

```mermaid
flowchart TD
    GBM["Geometric Brownian Motion\n dS = μS dt + σS dW"]
    ITO["Itô's Lemma\n applied to V(S,t)"]
    HEDGE["Delta Hedge Portfolio\n eliminates dW term"]
    RNV["Risk-Neutral Valuation\n substitute r for μ"]
    BS_PDE["Black-Scholes PDE\n ∂V/∂t + ½σ²S²∂²V/∂S² + rS∂V/∂S - rV = 0"]

    GBM --> ITO
    ITO --> HEDGE
    HEDGE --> RNV
    RNV --> BS_PDE
```

Sources: [Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md:14-18]()

---

### Boundary Conditions

The PDE must be supplemented with terminal and boundary conditions to produce a unique solution for European options.

| Option Type | Terminal Condition (at $t = T$) | Boundary at $S = 0$ | Boundary at $S \to \infty$ |
|---|---|---|---|
| **European Call** | $\max(S - K, 0)$ | $V = 0$ | $V \approx S - Ke^{-r(T-t)}$ |
| **European Put**  | $\max(K - S, 0)$ | $V = Ke^{-r(T-t)}$ | $V \approx 0$ |

Where $K$ is the strike price and $r$ is the risk-free rate.

---

## Numerical Solution: Finite Difference Method (Explicit Scheme)

Because the Black-Scholes PDE has a closed-form solution only for simple European options, the project implements the **Finite Difference Method (FDM)** as a general numerical solver. The **explicit (forward-time, centered-space) scheme** is used.

### Grid Discretization

The solution domain is discretized into a 2D grid:

- **Asset price axis ($S$):** from $S = 0$ to $S = S_{\max}$, divided into $N$ steps of size $\Delta S$.
- **Time axis ($t$):** from $t = 0$ to $t = T$, divided into $M$ steps of size $\Delta t$.

The PDE is solved backwards from $t = T$ (terminal payoff) to $t = 0$ (current price).

**FDM Grid Structure:**

```mermaid
graph LR
    subgraph "Time Axis (backward)"
        T["t = T\n(Terminal Payoff)"] --> T1["t = T - Δt"] --> T2["t = T - 2Δt"] --> T0["t = 0\n(Current Price)"]
    end
    subgraph "Asset Price Axis"
        S0["S = 0\n(Lower BC)"]
        Si["S = i·ΔS\n(Interior)"]
        Smax["S = S_max\n(Upper BC)"]
    end
```

Sources: [Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md:1-36]()

### Explicit Scheme Coefficients

At each interior grid point $(i, j)$ — representing asset price $S_i = i \cdot \Delta S$ and time step $j$ — the discrete update equation expresses $V_i^j$ in terms of values at the previous time step:

$$V_i^j = \alpha_i V_{i-1}^{j+1} + \beta_i V_i^{j+1} + \gamma_i V_{i+1}^{j+1}$$

The coefficients $\alpha_i$, $\beta_i$, $\gamma_i$ are functions of $\sigma$, $r$, $\Delta t$, $\Delta S$, and the grid index $i$.

### Stability and Convergence

The explicit scheme is **conditionally stable**. The stability criterion (analogous to the CFL condition for the heat equation) requires:

$$\Delta t \leq \frac{(\Delta S)^2}{\sigma^2 S_{\max}^2}$$

Violating this condition causes oscillations in the numerical solution. The project grid parameters must respect this constraint.

---

## Project Architecture and Implementation

The project is implemented in Python using three libraries.

**Component Map:**

```mermaid
flowchart TD
    subgraph "numpy"
        GRID["Grid Arrays\n linspace, zeros, meshgrid"]
        COEFF["Coefficient Computation\n vectorized operations"]
        TIMELOOP["Time-stepping Loop\n array slicing"]
    end

    subgraph "scipy"
        ANALYTICAL["Analytical BS Formula\n scipy.stats.norm.cdf"]
        VALIDATE["Validation\n numerical vs analytical"]
    end

    subgraph "matplotlib"
        SURFACE["Surface Plot\n option price vs S vs t"]
        COMPARE["Comparison Plot\n numerical vs analytical at t=0"]
    end

    BS_PDE_IMPL["BS PDE Solver\n explicit FDM"] --> GRID
    BS_PDE_IMPL --> COEFF
    BS_PDE_IMPL --> TIMELOOP
    TIMELOOP --> SURFACE
    TIMELOOP --> VALIDATE
    ANALYTICAL --> VALIDATE
    VALIDATE --> COMPARE
```

Sources: [Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md:22-28]()

### Tech Stack

| Library | Role |
|---|---|
| `numpy` | Grid construction, vectorized coefficient calculation, time-stepping loop |
| `matplotlib` | Surface plots of option price evolution; comparison plots vs analytical |
| `scipy` | `scipy.stats.norm.cdf` used to compute the closed-form Black-Scholes price for validation |

### Key Parameters

The solver is parameterized by the standard Black-Scholes inputs:

| Parameter | Symbol | Description |
|---|---|---|
| Strike price | $K$ | Exercise price of the option |
| Time to expiry | $T$ | Time remaining until expiration (years) |
| Risk-free rate | $r$ | Continuously compounded risk-free rate |
| Volatility | $\sigma$ | Annualized implied or historical volatility |
| $S_{\max}$ | — | Upper bound of the asset price grid (typically $3K$ to $5K$) |
| $N$ | — | Number of asset price steps |
| $M$ | — | Number of time steps |

---

## Validation Against Analytical Solution

For European vanilla options, the Black-Scholes PDE has a closed-form solution:

**Call:**
$$C = S_0 N(d_1) - K e^{-rT} N(d_2)$$

**Put:**
$$P = K e^{-rT} N(-d_2) - S_0 N(-d_1)$$

where:
$$d_1 = \frac{\ln(S_0/K) + (r + \sigma^2/2)T}{\sigma\sqrt{T}}, \quad d_2 = d_1 - \sigma\sqrt{T}$$

and $N(\cdot)$ is the standard normal CDF, computed via `scipy.stats.norm.cdf`.

The project computes both the FDM solution and the analytical solution across the asset price grid at $t = 0$, then plots them together to confirm numerical accuracy.

**Validation Flow:**

```mermaid
flowchart LR
    FDM_RESULT["FDM Solution\n V_i at t=0\n (numpy array)"]
    ANALYTICAL_RESULT["Analytical Solution\n C or P via scipy.stats.norm.cdf"]
    COMPARE_PLOT["matplotlib Comparison Plot\n numerical vs analytical"]
    ERROR["Pointwise Error\n max absolute deviation"]

    FDM_RESULT --> COMPARE_PLOT
    ANALYTICAL_RESULT --> COMPARE_PLOT
    FDM_RESULT --> ERROR
    ANALYTICAL_RESULT --> ERROR
```

Sources: [Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md:32-35]()

---

## Visualization: Option Price Evolution

A key output of the project is a **surface plot** (via `matplotlib`) showing how the option price evolves over the $(S, t)$ domain. This visualization makes the following dynamics observable:

- **Time decay (theta):** As $t \to T$, the time value of the option erodes toward intrinsic value.
- **Delta profile:** The slope of the price surface with respect to $S$ corresponds to delta $\Delta$.
- **Gamma profile:** Curvature of the price surface with respect to $S$ corresponds to gamma $\Gamma$.

---

## Relationship to Other Repository Content

```mermaid
flowchart TD
    SC["Stochastic Calculus\n (Section 3.5)\n Itô's Lemma, GBM"]
    NM["Numerical Methods\n (Section 3.7)\n FDM, Stability"]
    DERIV["Derivatives and Options Pricing\n (Section 4.2)\n Black-Scholes, Greeks"]
    BSPDE["Black-Scholes PDE Implementation\n (Section 9.3.1)\n numpy, scipy, matplotlib"]
    OCA["Option Chain Analyser\n (Section 9.3.2)\n KiteConnect, Streamlit"]

    SC --> BSPDE
    NM --> BSPDE
    DERIV --> BSPDE
    BSPDE --> OCA
```

Sources: [Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md:1-36](), [Financial Theory/readme.md:7-11]()

---

## Learning Outcomes

| Skill Area | What the Project Develops |
|---|---|
| Stochastic Calculus | Applying Itô's Lemma to derive the BS PDE from GBM |
| PDE Theory | Identifying boundary conditions for parabolic PDEs |
| Numerical Methods | Implementing and stabilizing the FDM explicit scheme |
| Scientific Python | Using `numpy` for vectorized grid operations, `scipy` for analytical benchmarks, `matplotlib` for surface visualization |
| Model Validation | Comparing numerical output against closed-form results to measure discretization error |

Sources: [Projects/Deriving & Numerically Solving the Black-Scholes PDE using Python/README.md:31-35]()

---

