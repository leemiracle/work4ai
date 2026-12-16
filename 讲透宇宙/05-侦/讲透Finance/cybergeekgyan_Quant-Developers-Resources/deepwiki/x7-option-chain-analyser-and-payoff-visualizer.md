<!-- source: DeepWiki mcp.deepwiki.com · repo cybergeekgyan/Quant-Developers-Resources · extra page Option Chain Analyser and Payoff Visualizer · fetched 2026-11-12 -->

# Option Chain Analyser and Payoff Visualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Financial Theory/readme.md](Financial Theory/readme.md)
- [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md](Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md)

</details>



This page documents the **Option Chain Analyser and Payoff Visualizer** project, located at `Projects/Option Chain Analyser and Payoff Visualizer Using Python/`. It covers the real-time data ingestion from the KiteConnect API, the logic for classifying option strikes, payoff diagram generation, 3D Greeks visualizations, and Streamlit deployment.

For the mathematical derivation of the Black-Scholes model that underpins pricing calculations in this project, see [Black-Scholes PDE Implementation](#9.3.1). For the theoretical background on options, Greeks, and derivatives more broadly, see [Derivatives and Options Pricing](#4.2).

---

## Options Moneyness: ATM, ITM, and OTM

Before processing option chain data, each strike is classified by its relationship to the current spot price. This is the foundational classification the analyser uses to filter and label every row in the fetched chain.

| Classification | Abbreviation | Condition (Call) | Condition (Put) | Meaning |
|---|---|---|---|---|
| At The Money | ATM | Strike ≈ Spot | Strike ≈ Spot | No intrinsic value, neutral starting point |
| In The Money | ITM | Strike < Spot | Strike > Spot | Has intrinsic value; already profitable |
| Out of The Money | OTM | Strike > Spot | Strike < Spot | No intrinsic value; only time value |

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:4-12]()

---

## System Architecture

The following diagram maps the major components of the system from data source through to output artifacts, using the actual technology names and categories referenced in the project.

**Diagram: Component Architecture**

```mermaid
flowchart TD
    A["KiteConnect API\n(Live NSE Option Chain)"] -->|"CE/PE strikes + prices"| B["Option Chain Fetcher"]
    B --> C["Strike Classifier\n(ATM / ITM / OTM logic)"]
    C --> D["Pandas DataFrame\n(classified option chain)"]
    D --> E["Payoff Calculator\n(NumPy / SciPy Black-Scholes)"]
    D --> F["Greeks Calculator\n(Theta, IV Surface)"]
    E --> G["Payoff Diagram\n(Matplotlib 2D)"]
    F --> H["3D Visualizer\n(Option Price vs Stock Price vs Time)"]
    F --> I["Implied Volatility Surface"]
    G --> J["Streamlit App"]
    H --> J
    I --> J
    D --> K["Backtesting Harness"]
    K --> J
```

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:15-42]()

---

## Data Ingestion: KiteConnect API

The live data source is the **KiteConnect API**, which provides real-time option chain data from the NSE (National Stock Exchange of India). The fetcher retrieves both call (CE) and put (PE) legs across all available strikes for a given underlying and expiry.

- Automatic expiry selection is listed as a planned feature — the harness is built to accommodate multiple expiry dates.
- The raw data is loaded into a `Pandas` DataFrame, with one row per strike × option type combination.

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:17-18]()

---

## Strike Classification Logic

After fetching the option chain, each strike is labeled ATM, ITM, or OTM based on the rules in the table above. The classification is applied separately to the CE (call) and PE (put) columns.

**Diagram: Strike Classification Decision Flow**

```mermaid
flowchart TD
    S["Input: strike_price, spot_price, option_type"]
    S --> Q1{"option_type == CE?"}
    Q1 -->|"Yes"| Q2{"strike < spot?"}
    Q1 -->|"No (PE)"| Q3{"strike > spot?"}
    Q2 -->|"Yes"| ITM_C["Label: ITM"]
    Q2 -->|"No"| Q4{"strike ≈ spot?"}
    Q4 -->|"Yes"| ATM_C["Label: ATM"]
    Q4 -->|"No"| OTM_C["Label: OTM"]
    Q3 -->|"Yes"| ITM_P["Label: ITM"]
    Q3 -->|"No"| Q5{"strike ≈ spot?"}
    Q5 -->|"Yes"| ATM_P["Label: ATM"]
    Q5 -->|"No"| OTM_P["Label: OTM"]
```

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:4-12]()

---

## Payoff Diagram Generation

Payoff diagrams visualize the profit/loss profile of an option position at expiry as a function of the underlying price. The project generates these for both calls and puts using `Matplotlib`.

| Option Type | Payoff at Expiry | Shape |
|---|---|---|
| Long Call | `max(S - K, 0) - Premium` | Hockey stick, upward |
| Long Put | `max(K - S, 0) - Premium` | Hockey stick, downward |
| Short Call | `Premium - max(S - K, 0)` | Inverted hockey stick |
| Short Put | `Premium - max(K - S, 0)` | Inverted hockey stick |

Where `S` = stock price at expiry, `K` = strike price.

These payoffs are computed with `NumPy` vectorized operations over a range of underlying prices and plotted with `Matplotlib`.

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:19-20]()

---

## 3D Visualization: Option Price vs Stock Price vs Time

The project generates a 3D surface plot showing how option price evolves as both the underlying price and time to expiry vary simultaneously. This directly visualizes two key Greeks:

- **Theta decay**: the erosion of time value as expiry approaches (the time axis of the surface).
- **Implied Volatility surface**: variation of IV across strikes and maturities.

The pricing engine uses `SciPy` to compute Black-Scholes prices across a grid of `(S, T)` pairs, then `Matplotlib` to render the 3D surface.

**Diagram: 3D Surface Computation Pipeline**

```mermaid
flowchart LR
    A["Strike grid K\n(from option chain)"] --> C["Black-Scholes pricer\n(SciPy / NumPy)"]
    B["Stock price range S\n(NumPy linspace)"] --> C
    T["Time to expiry range T\n(NumPy linspace)"] --> C
    IV["Implied Volatility\n(per strike)"] --> C
    C --> D["Price surface array\n(2D NumPy array)"]
    D --> E["Matplotlib 3D surface plot\n(Option Price vs S vs T)"]
```

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:20-21]()

---

## Greeks Analysis

The analyser exposes the following Greeks for each option in the chain:

| Greek | Description | Visualization |
|---|---|---|
| Theta | Rate of time value decay per day | 3D surface; also 2D decay curve |
| Implied Volatility (IV) | Market-implied volatility per strike | IV surface across strikes and expiries |
| Delta | Sensitivity to underlying price change | Derivable from BS formula |
| Gamma | Rate of change of Delta | Derivable from BS formula |

The IV surface shows the **volatility smile / skew** — the empirical phenomenon where OTM and ITM options carry higher IV than ATM options. This is calculated by inverting the Black-Scholes formula numerically (`SciPy` root-finding) for each market price.

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:25-27]()

---

## Supported Trading Strategies

The classification and payoff infrastructure is designed to be composable. The following multi-leg strategies are supported or planned:

| Strategy | Legs | Direction | Notes |
|---|---|---|---|
| Hedged Selling | Short option + hedge leg | Neutral / slight directional | Reduces naked exposure |
| Debit Spread | Long closer strike + Short farther strike | Directional | Net premium paid |
| Credit Spread | Short closer strike + Long farther strike | Neutral / range-bound | Net premium received |
| Straddle | Long Call + Long Put (same strike) | Non-directional / volatility play | Profits from large moves |

Each strategy's net payoff is computed by summing the individual leg payoffs over the same underlying price range.

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:21-24]()

---

## Backtesting Harness

A backtesting harness is included to evaluate how a given options strategy would have performed over historical data. The general structure is:

```mermaid
flowchart TD
    H["Historical Price Data"] --> E["Entry Signal\n(strategy rules)"]
    E --> PL["P&L Calculation\n(payoff functions)"]
    PL --> EX["Exit Signal\n(expiry or stop-loss)"]
    EX --> M["Performance Metrics\n(total P&L, win rate, Sharpe)"]
    M --> R["Backtesting Report\n(Streamlit)"]
```

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:27]()

---

## Tech Stack

| Component | Library / Tool | Role |
|---|---|---|
| Data ingestion | `KiteConnect` API | Live NSE CE/PE option chain |
| Data manipulation | `Pandas` | DataFrame operations, strike classification |
| Numerical computation | `NumPy` | Vectorized payoff and price grid calculations |
| Options pricing | `SciPy` | Black-Scholes formula, IV root-finding |
| Visualization | `Matplotlib` | 2D payoff diagrams, 3D surface plots |
| Deployment | `Streamlit` | Interactive web app |

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:36-42]()

---

## Deployment: Streamlit App

The entire analysis suite — chain viewer, payoff diagrams, 3D surfaces, and backtest reports — is packaged as a **Streamlit** application. Streamlit allows interactive widgets (strike selector, expiry selector, strategy builder) without requiring a separate frontend framework.

The deployment pattern is consistent with other projects in this repository that use Python data pipelines with visual output. For comparison, see the LSTM trading project ([LSTM Time-Series Forecasting](#9.2.4)) and the Bollinger Bands strategy ([Bollinger Bands Trading Strategy](#9.2.2)), which follow a similar pipeline-to-visualization structure.

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:28]()

---

## Relationship to the Broader Options Curriculum

This project is the applied counterpart to the Black-Scholes PDE project ([9.3.1](#9.3.1)). The two projects together cover the full options workflow:

| Project | Focus | Approach |
|---|---|---|
| [Black-Scholes PDE Implementation](#9.3.1) | Analytical derivation and numerical PDE solution | Finite Difference Method, boundary conditions |
| **Option Chain Analyser** (this page) | Real market data, live pricing, strategy visualization | KiteConnect API, SciPy Black-Scholes, Streamlit |

The theoretical foundations for options (Greeks, risk-neutral valuation, implied volatility) are documented in [Derivatives and Options Pricing](#4.2), and the stochastic calculus underpinning Black-Scholes is covered in [Stochastic Calculus](#3.5).

Sources: [Projects/Option Chain Analyser and Payoff Visualizer Using Python/readme.md:1-46]()