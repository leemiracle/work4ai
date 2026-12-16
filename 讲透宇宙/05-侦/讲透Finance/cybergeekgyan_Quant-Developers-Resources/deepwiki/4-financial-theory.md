<!-- source: DeepWiki mcp.deepwiki.com · repo cybergeekgyan/Quant-Developers-Resources · page 4 Financial Theory · fetched 2026-11-12 -->

# Financial Theory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Financial Theory/Portfolio Theory/readme.md](Financial Theory/Portfolio Theory/readme.md)
- [Financial Theory/readme.md](Financial Theory/readme.md)

</details>



This page is the top-level entry point for financial theory content in the Quant-Developers-Resources repository. It covers the structure of financial markets and the five major sub-domains: portfolio theory, derivatives and options pricing, fixed income and risk management, technical indicators, econometrics, and game theory. For the mathematical tools that underpin these topics (stochastic calculus, probability theory, optimization), see [Mathematical Foundations](#3). For hands-on implementations, see [Projects](#9).

---

## Purpose and Scope

The Financial Theory section defines the conceptual knowledge base expected of quant analysts, researchers, and traders. It is organized around the types of instruments and analytical frameworks encountered in practice:

| Sub-domain | Core Questions Answered |
|---|---|
| [Portfolio Theory](#4.1) | How do you construct and optimize a portfolio? |
| [Derivatives and Options Pricing](#4.2) | How are options, futures, and swaps valued and hedged? |
| [Fixed Income and Risk Management](#4.3) | How are bonds priced, and how is risk measured and managed? |
| [Technical Indicators](#4.4) | Which quantitative signals are used in rule-based trading systems? |
| [Econometrics](#4.5) | How are statistical models fitted to economic and market data? |
| [Game Theory and Poker Theory](#4.6) | How do strategic interactions and probability under uncertainty apply to trading? |

---

## Financial Markets Structure

Before entering any sub-domain, it is useful to understand how the major instrument types relate to each other and to the analytical frameworks applied to them.

**Diagram: Financial Instrument Taxonomy**

```mermaid
graph TD
    FM["Financial Markets"]
    FM --> EQ["Equity"]
    FM --> FI["Fixed Income"]
    FM --> DV["Derivatives"]
    FM --> FX["Foreign Exchange"]
    FM --> AL["Alternative Assets"]

    EQ --> ST["Stocks / ETFs"]
    FI --> BN["Government Bonds"]
    FI --> CB["Corporate Bonds"]
    FI --> ST2["Structured Products (ABS, MBS)"]
    DV --> OP["Options (Calls / Puts)"]
    DV --> FUT["Futures"]
    DV --> FWD["Forwards"]
    DV --> SW["Swaps"]
    DV --> EX["Exotic Derivatives"]
    AL --> HF["Hedge Funds"]
    AL --> RE["Real Estate"]
```

Sources: [Financial Theory/readme.md:3-11]()

---

## Sub-Domain Overview

### Portfolio Theory

Portfolio theory answers how to combine assets to achieve a target return for a given level of risk. The key frameworks are:

- **Mean-variance optimization** — minimize variance for a target expected return
- **Efficient Frontier** — the set of optimal portfolios
- **Capital Asset Pricing Model (CAPM)** — single-factor equilibrium model
- **Fama-French 3-Factor and 5-Factor Models** — multifactor extensions
- **Arbitrage Pricing Theory (APT)** — generalized multifactor framework
- **Performance measures** — Sharpe ratio, Treynor ratio, Jensen's Alpha

See [Portfolio Theory](#4.1) for full coverage.

Sources: [Financial Theory/Portfolio Theory/readme.md:1-17]()

---

### Derivatives and Options Pricing

Derivatives are instruments whose value derives from an underlying asset. The sub-domain covers:

- **Instrument types** — European and American options, futures, forwards, swaps, exotic derivatives
- **Pricing models** — Black-Scholes PDE, binomial tree
- **The Greeks** — delta, gamma, theta, vega, rho
- **Risk-neutral valuation** — change of measure, martingale pricing
- **Hedging strategies** — delta hedging, delta-gamma hedging

See [Derivatives and Options Pricing](#4.2) for full coverage and [Black-Scholes PDE Implementation](#9.3.1) for a numerical project.

---

### Fixed Income and Risk Management

Fixed income covers debt instruments and their associated risk:

- **Instruments** — Treasury Bills, Notes, Bonds; ABS; MBS
- **Pricing mechanics** — bond pricing, yield curves, day count conventions
- **Risk measures** — duration, convexity, interest rate sensitivity
- **Interest rate models** — used for pricing and hedging

Risk management covers:

- **Value at Risk (VaR)** — quantile-based loss estimate
- **Expected Shortfall (ES / CVaR)** — tail-risk measure beyond VaR
- **Stress testing** — scenario-based analysis
- **Risk categories** — credit risk, market risk, operational risk

See [Fixed Income and Risk Management](#4.3) for full coverage.

Sources: [Financial Theory/readme.md:9-11]()

---

### Technical Indicators

Technical indicators are mathematical transformations of price and volume data used to generate trading signals. They are grouped into three categories:

| Category | Examples |
|---|---|
| Trend | SMA, EMA, MACD, Parabolic SAR, Ichimoku Cloud, ADX |
| Momentum | RSI, Stochastic Oscillator, CCI, ROC, Williams %R |
| Volatility | Bollinger Bands, ATR, Chaikin Volatility, Keltner Channels |

See [Technical Indicators](#4.4) for formulas and trading applications, and [EMA and Bollinger Bands Strategy](#9.2.1) for a project applying these indicators.

---

### Econometrics

Econometrics provides the statistical machinery for estimating and testing financial models from data:

- **Core methods** — OLS regression, MLE, GMM
- **Assumption violations** — multicollinearity, heteroskedasticity, autocorrelation
- **Time-series models** — ARIMA, ARCH/GARCH, VAR, cointegration
- **Panel data methods** and **causal inference**

See [Econometrics](#4.5) for full coverage and [ARIMA and GARCH Trading Strategy](#9.2.3) for a project applying these models.

---

### Game Theory and Poker Theory

Game theory formalizes strategic decision-making under uncertainty:

- **Core concepts** — Nash equilibrium, zero-sum games, mechanism design
- **Poker theory** — hand probabilities, expected value, pot odds, game-theoretic optimal (GTO) play
- **Interview relevance** — market-making games and probability rounds in quant hiring pipelines

See [Game Theory and Poker Theory](#4.6) and [The Hiring Process](#2.1) for context.

---

## Relationships Between Sub-Domains

The following diagram shows how the financial theory sub-domains relate to each other and to the mathematical foundations.

**Diagram: Financial Theory Dependency Map**

```mermaid
graph LR
    PROB["Probability Theory (3.3)"]
    STOC["Stochastic Calculus (3.5)"]
    OPT["Optimization (3.6)"]
    STAT["Statistics (3.4)"]
    NM["Numerical Methods (3.7)"]

    PT["Portfolio Theory (4.1)"]
    DER["Derivatives & Options Pricing (4.2)"]
    FI["Fixed Income & Risk Mgmt (4.3)"]
    TI["Technical Indicators (4.4)"]
    EC["Econometrics (4.5)"]
    GT["Game Theory & Poker (4.6)"]

    PROB --> PT
    PROB --> DER
    PROB --> FI
    PROB --> GT
    STOC --> DER
    STOC --> FI
    OPT --> PT
    STAT --> EC
    STAT --> PT
    NM --> DER
    NM --> FI
    EC --> DER
    EC --> FI
```

Sources: [Financial Theory/readme.md:1-12]()

---

## Mapping Theory to Repository Content

The diagram below maps the conceptual sub-domains to the directories and files where their content lives, connecting the financial theory namespace to concrete file paths.

**Diagram: Financial Theory Content Map**

```mermaid
graph TD
    ROOT["Financial Theory/readme.md"]

    ROOT --> PT_DIR["Financial Theory/Portfolio Theory/readme.md"]
    ROOT --> DER_DIR["Financial Theory/Derivatives (4.2)"]
    ROOT --> FI_DIR["Financial Theory/Fixed Income (4.3)"]
    ROOT --> TI_DIR["Financial Theory/Technical Indicators (4.4)"]
    ROOT --> EC_DIR["Financial Theory/Econometrics (4.5)"]
    ROOT --> GT_DIR["Financial Theory/Game Theory (4.6)"]

    PT_DIR --> MPT["Modern Portfolio Theory Topics"]
    MPT --> MPT1["Expected Return and Variance"]
    MPT --> MPT2["Efficient Frontier"]
    MPT --> MPT3["CAPM / SML / CML"]
    MPT --> MPT4["Beta, APT, Performance Measures"]
```

Sources: [Financial Theory/readme.md:1-12](), [Financial Theory/Portfolio Theory/readme.md:1-17]()

---

## Navigation Guide

Use this table to find the right sub-page based on your goal:

| Goal | Page |
|---|---|
| Understand mean-variance optimization and CAPM | [Portfolio Theory](#4.1) |
| Learn Black-Scholes, the Greeks, hedging | [Derivatives and Options Pricing](#4.2) |
| Study bond pricing, VaR, credit risk | [Fixed Income and Risk Management](#4.3) |
| Reference trading signal formulas | [Technical Indicators](#4.4) |
| Study time-series modeling and OLS | [Econometrics](#4.5) |
| Prepare for market-making interview rounds | [Game Theory and Poker Theory](#4.6) |
| Implement Black-Scholes numerically | [Black-Scholes PDE Implementation](#9.3.1) |
| Implement portfolio theory in Python | [Python for Quantitative Finance](#5.1) |

---

