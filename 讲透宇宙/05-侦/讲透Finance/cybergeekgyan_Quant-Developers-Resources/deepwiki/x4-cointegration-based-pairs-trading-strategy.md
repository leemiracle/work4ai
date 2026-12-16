<!-- source: DeepWiki mcp.deepwiki.com · repo cybergeekgyan/Quant-Developers-Resources · extra page Cointegration-Based Pairs Trading Strategy · fetched 2026-11-12 -->

# Cointegration-Based Pairs Trading Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Econometrics/readme.md](Econometrics/readme.md)
- [Projects/CoIntegration-Based Pairs Trading Strategy/readme.md](Projects/CoIntegration-Based Pairs Trading Strategy/readme.md)

</details>



## Purpose and Scope

This page documents the cointegration-based pairs trading strategy project located in `Projects/CoIntegration-Based Pairs Trading Strategy/`. It covers the statistical theory of cointegration as it applies to identifying tradeable pairs, the method for computing and normalizing the spread, the mean-reversion signal logic, and the backtesting framework used to evaluate the strategy.

This project is one of five algorithmic trading strategy projects under section [9.2](#9.2). For the time-series econometrics theory underpinning this strategy (unit-root tests, cointegration, error-correction models), see [4.5 Econometrics](#4.5). For a related time-series forecasting strategy, see [9.2.3 ARIMA and GARCH Trading Strategy](#9.2.3).

---

## Statistical Foundation

Pairs trading exploits a long-run equilibrium relationship between two assets. The core statistical requirement is **cointegration**: two price series $P_t^A$ and $P_t^B$ are cointegrated if each is individually non-stationary (typically I(1) — integrated of order 1), yet a linear combination

$$S_t = P_t^A - \beta P_t^B$$

is stationary (I(0)). The coefficient $\beta$ is the **hedge ratio**. A stationary spread implies that any divergence from the mean is temporary, which creates a mean-reversion trading signal.

This contrasts with pure correlation-based approaches: two assets can be highly correlated without being cointegrated, and correlation does not guarantee mean reversion.

The Engle-Granger two-step method and the Johansen test are the two standard procedures for detecting cointegration. Both are referenced in the econometrics curriculum under [Econometrics/readme.md:53-54]().

---

## Strategy Pipeline Overview

**Diagram: End-to-End Pairs Trading Pipeline**

```mermaid
flowchart TD
    A["Universe of Assets\n(Price Series)"] --> B["Step 1: Stationarity Testing\nADF / KPSS Test per Series"]
    B --> C["Step 2: Pair Screening\nAll I(1) Series Pairs"]
    C --> D["Step 3: Cointegration Test\nEngle-Granger or Johansen"]
    D --> E{"Cointegrated?\np-value < threshold"}
    E -- "No" --> F["Discard Pair"]
    E -- "Yes" --> G["Step 4: Hedge Ratio Estimation\nOLS Regression"]
    G --> H["Step 5: Spread Computation\nS_t = P_A - beta * P_B"]
    H --> I["Step 6: Z-Score Normalization\nz_t = (S_t - mu) / sigma"]
    I --> J["Step 7: Signal Generation\nEntry / Exit Rules"]
    J --> K["Step 8: Backtesting\nPnL, Sharpe, Drawdown"]
    K --> L["Step 9: Performance Evaluation"]
```

Sources: [Projects/CoIntegration-Based Pairs Trading Strategy/readme.md:1-2](), [Econometrics/readme.md:53-54](), [Econometrics/readme.md:144]()

---

## Pair Selection Methodology

### Step 1 — Unit Root Testing

Before testing for cointegration, each individual price series must be confirmed as I(1). A series is I(1) if:

- The level series fails to reject the null of a unit root (ADF test, p > 0.05).
- The first-differenced series rejects the null (p < 0.05).

| Test | Null Hypothesis | Reject If |
|------|-----------------|-----------|
| ADF (Augmented Dickey-Fuller) | Unit root present (non-stationary) | p-value < significance level |
| KPSS | Series is stationary | test statistic > critical value |

Only series confirmed as I(1) proceed to pair screening.

### Step 2 — Cointegration Testing

**Engle-Granger Two-Step Method:**

1. Run OLS regression: $P_t^A = \alpha + \beta P_t^B + \epsilon_t$
2. Apply ADF test to the residuals $\hat{\epsilon}_t$.
3. If residuals are stationary, the pair is cointegrated.

**Johansen Test** (preferred for multi-asset universes):

- Tests the rank of the cointegration matrix directly.
- Returns the number of cointegrating relationships (rank).
- Uses trace statistic and maximum eigenvalue statistic.

In Python, both are available through `statsmodels.tsa.stattools.coint` (Engle-Granger wrapper) and `statsmodels.tsa.vector_ar.vecm.coint_johansen`.

**Diagram: Cointegration Test Decision Logic**

```mermaid
flowchart LR
    PA["Series A\nPrice levels"] --> ADF_A["ADF Test\non A"]
    PB["Series B\nPrice levels"] --> ADF_B["ADF Test\non B"]
    ADF_A --> Check_A{"A is I(1)?"}
    ADF_B --> Check_B{"B is I(1)?"}
    Check_A -- "Yes" --> OLS
    Check_B -- "Yes" --> OLS["OLS Regression\nP_A = alpha + beta * P_B + eps"]
    OLS --> Resid["Residuals\neps_hat"]
    Resid --> ADF_R["ADF Test\non Residuals"]
    ADF_R --> Coint{"p-value < 0.05?"}
    Coint -- "Yes" --> Accept["Pair Accepted\nBeta = hedge ratio"]
    Coint -- "No" --> Reject["Pair Rejected"]
```

Sources: [Econometrics/readme.md:53-54](), [Econometrics/readme.md:144]()

---

## Hedge Ratio Estimation

The hedge ratio $\beta$ determines how many units of asset B offset one unit of asset A. It is estimated via OLS regression on the training window:

$$P_t^A = \alpha + \beta P_t^B + \epsilon_t$$

The resulting $\hat{\beta}$ is used to construct the spread for the entire backtesting period. Some implementations use a **rolling OLS** or **Kalman filter** approach to allow $\beta$ to evolve over time, reducing the risk of a stale hedge ratio.

| Approach | Description | Tradeoff |
|----------|-------------|----------|
| Static OLS | Single $\beta$ estimated on training set | Simple; may become stale |
| Rolling OLS | $\beta$ recomputed over a sliding window | Adaptive; introduces lag |
| Kalman Filter | $\beta$ updated dynamically each period | Most adaptive; higher complexity |

---

## Spread Calculation and Z-Score

Once the hedge ratio $\hat{\beta}$ is known, the spread series is:

$$S_t = P_t^A - \hat{\beta} \cdot P_t^B$$

Because $S_t$ is stationary (by cointegration), it fluctuates around a long-run mean. To generate consistent signals, the spread is normalized into a **z-score**:

$$z_t = \frac{S_t - \mu_S}{\sigma_S}$$

where $\mu_S$ and $\sigma_S$ are the mean and standard deviation of the spread, typically estimated over the training window or a rolling window.

---

## Signal Generation and Entry/Exit Rules

The z-score is the primary signal driver. Standard thresholds are ±2 for entry and 0 (or ±0.5) for exit, though these are tunable parameters.

| Condition | Action | Interpretation |
|-----------|--------|----------------|
| $z_t < -\text{entry\_threshold}$ | **Long spread**: buy A, short B | Spread is below mean; expect reversion up |
| $z_t > +\text{entry\_threshold}$ | **Short spread**: short A, buy B | Spread is above mean; expect reversion down |
| $\|z_t\| < \text{exit\_threshold}$ | **Close position** | Spread has reverted to mean |
| $\|z_t\| > \text{stop\_threshold}$ | **Stop-loss exit** | Spread diverging further; cointegration may have broken |

**Diagram: Signal State Machine**

```mermaid
stateDiagram-v2
    [*] --> Flat
    Flat --> LongSpread : "z < -entry_threshold\n(buy A, short B)"
    Flat --> ShortSpread : "z > +entry_threshold\n(short A, buy B)"
    LongSpread --> Flat : "z > -exit_threshold\n(close position)"
    LongSpread --> StopLoss : "z < -stop_threshold"
    ShortSpread --> Flat : "z < +exit_threshold\n(close position)"
    ShortSpread --> StopLoss : "z > +stop_threshold"
    StopLoss --> Flat : "Position closed"
```

Sources: [Projects/CoIntegration-Based Pairs Trading Strategy/readme.md:1-2](), [Econometrics/readme.md:144]()

---

## Backtesting Methodology

The strategy uses a **train/test split** to avoid look-ahead bias:

- **Training window**: Used to run cointegration tests, estimate $\hat{\beta}$, and compute $\mu_S$, $\sigma_S$.
- **Testing window**: Signals and PnL are computed only on out-of-sample data.

An alternative is **walk-forward validation**: the training window rolls forward in time, re-estimating the cointegration relationship and hedge ratio at each step. This is consistent with the approach used in the ARIMA/GARCH strategy described in [9.2.3](#9.2.3).

**Key backtesting considerations:**

| Factor | Notes |
|--------|-------|
| Transaction costs | Bid-ask spread, commission per trade |
| Slippage | Market impact, particularly relevant for illiquid pairs |
| Position sizing | Dollar-neutral (equal notional on each leg) |
| Rebalancing frequency | Daily or at each signal change |
| Cointegration breakdown | Re-test cointegration periodically and drop pairs that fail |

---

## Implementation Details

The project directory is at `Projects/CoIntegration-Based Pairs Trading Strategy/` and the entry point is [Projects/CoIntegration-Based Pairs Trading Strategy/readme.md:1-2]().

The standard Python implementation draws on the following library stack:

| Library | Role |
|---------|------|
| `pandas` | Price data loading, spread computation, signal storage |
| `numpy` | Numerical operations, z-score calculation |
| `statsmodels.tsa.stattools` | `adfuller` for unit root testing, `coint` for Engle-Granger |
| `statsmodels.tsa.vector_ar.vecm` | `coint_johansen` for Johansen test |
| `statsmodels.regression.linear_model` | OLS for hedge ratio estimation |
| `matplotlib` | Spread, z-score, and equity curve visualization |
| `yfinance` / `pandas_datareader` | Historical price data download |

In R, equivalent functionality is provided by the `tseries` package (`adf.test`, `po.test`) and the `urca` package (`ur.df`, `ca.jo` for Johansen). The `PerformanceAnalytics` package covers backtesting metrics.

The econometrics curriculum confirms these tools under the tech stack at [Econometrics/readme.md:99-116]().

**Diagram: Code-Level Component Map**

```mermaid
flowchart TD
    subgraph "Data Layer"
        YF["yfinance.download()\nor pandas_datareader"]
    end

    subgraph "Testing Layer"
        ADF["statsmodels.tsa.stattools\n.adfuller()"]
        COINT["statsmodels.tsa.stattools\n.coint()"]
        JOH["statsmodels.tsa.vector_ar\n.vecm.coint_johansen()"]
    end

    subgraph "Estimation Layer"
        OLS["statsmodels.OLS\n.fit() -> hedge ratio beta"]
        SPREAD["pandas.Series\nS_t = P_A - beta * P_B"]
        ZSCORE["numpy\nz_t = (S_t - mu) / sigma"]
    end

    subgraph "Signal Layer"
        SIG["signal logic\nlong/short/flat\nbased on z_t thresholds"]
    end

    subgraph "Backtesting Layer"
        RET["position returns\n= signal * spread_return"]
        METRICS["Sharpe, CAGR\nMax Drawdown, Win Rate"]
    end

    subgraph "Visualization Layer"
        PLT["matplotlib.pyplot\nspread plot, z-score plot\nequity curve"]
    end

    YF --> ADF
    ADF --> COINT
    COINT --> JOH
    JOH --> OLS
    OLS --> SPREAD
    SPREAD --> ZSCORE
    ZSCORE --> SIG
    SIG --> RET
    RET --> METRICS
    RET --> PLT
```

Sources: [Econometrics/readme.md:99-116](), [Projects/CoIntegration-Based Pairs Trading Strategy/readme.md:1-2]()

---

## Performance Metrics

Standard metrics used to evaluate the strategy:

| Metric | Description |
|--------|-------------|
| **CAGR** | Compound Annual Growth Rate of the strategy equity curve |
| **Sharpe Ratio** | Risk-adjusted return: annualized mean return / annualized std of returns |
| **Maximum Drawdown** | Largest peak-to-trough decline in equity |
| **Win Rate** | Fraction of closed trades that were profitable |
| **Average holding period** | Mean number of bars a position is held |
| **Number of trades** | Total round-trips executed in the test window |

A market-neutral pairs strategy ideally shows a Sharpe ratio uncorrelated with broad equity market returns, since each leg partially hedges the other.

---

## Relationship to Other Repository Content

| Topic | Relevant Section |
|-------|------------------|
| Cointegration and Error-Correction Models (theory) | [4.5 Econometrics](#4.5) |
| ADF tests, unit roots, ARIMA background | [9.2.3 ARIMA and GARCH Strategy](#9.2.3) |
| LSTM-based signal generation (alternative approach) | [9.2.4 LSTM Time-Series Forecasting](#9.2.4) |
| Statistical prerequisites (stationarity, regression) | [3.4 Statistics](#3.4) |
| Python time-series modeling tools | [5.1 Python for Quantitative Finance](#5.1) |
| R time-series tools (`tseries`, `urca`) | [5.3 R Programming](#5.3) |

The project is also listed among the suggested econometrics projects at [Econometrics/readme.md:144]() as *"Identify cointegrated pairs of stocks for pairs trading strategies."*

---

