<!-- source: DeepWiki mcp.deepwiki.com · repo cybergeekgyan/Quant-Developers-Resources · extra page Bollinger Bands Trading Strategy · fetched 2026-11-12 -->

# Bollinger Bands Trading Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Projects/Bollinger Bands Trading Strategy/readme.md](Projects/Bollinger Bands Trading Strategy/readme.md)
- [Technical_Indicators/readme.md](Technical_Indicators/readme.md)

</details>



This page documents the standalone Bollinger Bands trading strategy project located at `Projects/Bollinger Bands Trading Strategy/`. It covers the strategy's signal logic, risk management rules, and implementation details.

This project is a pure mean-reversion strategy driven solely by Bollinger Bands. For the combined strategy that pairs Bollinger Bands with an EMA trend filter and includes AWS deployment, see [EMA and Bollinger Bands Strategy](#9.2.1). For background on Bollinger Bands as a technical indicator, see [Technical Indicators](#4.4).

---

## Strategy Overview

The strategy implements a **mean-reversion** approach: it assumes prices tend to return toward a central moving average after touching the outer bands. Entry and exit decisions are governed by two Bollinger Band components — the band position itself and the `%B` oscillator — along with a volatility filter that suppresses signals in low-volatility regimes.

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:1-18]()

---

## Bollinger Band Construction

Bollinger Bands are built on top of a 20-period simple moving average (SMA) with upper and lower bands placed two standard deviations away.

| Component | Formula | Default Parameters |
|---|---|---|
| Middle Band | `SMA(close, N)` | N = 20 periods |
| Upper Band | `SMA + k × σ` | k = 2 |
| Lower Band | `SMA − k × σ` | k = 2 |
| `%B` Oscillator | `(Price − Lower) / (Upper − Lower)` | Ranges 0–1 (can exceed) |

The `%B` oscillator is the primary signal gate: it quantifies where price sits within the band envelope.

Sources: [Technical_Indicators/readme.md:16-16](), [Projects/Bollinger Bands Trading Strategy/readme.md:7-9]()

---

## Signal Generation Logic

**Bollinger Bands Strategy — Signal Flow**

```mermaid
flowchart TD
    A["Price Data Input"] --> B["Compute 20-period SMA"]
    B --> C["Compute 2-SD Upper Band"]
    B --> D["Compute 2-SD Lower Band"]
    C --> E["Compute %B Oscillator"]
    D --> E
    E --> F{"Volatility Filter\n(avoid low-vol regimes)"}
    F -->|"Low volatility"| G["No Trade"]
    F -->|"Sufficient volatility"| H{"%B threshold check"}
    H -->|"%B <= 0.1\n(price near lower band)"| I["Long Signal"]
    H -->|"%B >= 0.9\n(price near upper band)"| J["Short Signal"]
    H -->|"0.1 < %B < 0.9"| K["No Signal"]
```

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:6-10]()

### Entry Rules

| Signal | Condition | Interpretation |
|---|---|---|
| **Long** | Price touches lower band AND `%B ≤ 0.1` | Price at extreme low; reversion to mean expected |
| **Short** | Price touches upper band AND `%B ≥ 0.9` | Price at extreme high; reversion to mean expected |
| **No Trade** | Low volatility environment | Band width insufficient to support reliable signals |

The `%B` threshold tightens the trigger: a value of `≤ 0.1` means price is at or below 10% of the band width from the lower edge. Similarly, `≥ 0.9` places price within 10% of the upper edge.

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:7-10]()

---

## Risk Management

**Trade Lifecycle with Risk Controls**

```mermaid
flowchart LR
    S["Signal Generated"] --> PS["Position Sizing\n(Kelly-inspired, volatility-adjusted)"]
    PS --> C["Capital Cap\n(max 95% allocation)"]
    C --> E["Trade Entry"]
    E --> SL{"Stop-Loss Check\n(2% adverse move)"}
    SL -->|"Triggered"| X1["Exit at Stop-Loss"]
    E --> PT{"Profit Target Check\n(4% favorable move)"}
    PT -->|"Triggered"| X2["Exit at Target"]
```

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:13-17]()

### Risk Parameters

| Parameter | Value | Notes |
|---|---|---|
| Stop-loss | 2% from entry | Hard floor on loss per trade |
| Profit target | 4% from entry | Systematic exit; 1:2 risk-to-reward ratio |
| Max capital per trade | 95% | Prevents full account lock-up |
| Position sizing | Volatility-adjusted | Kelly criterion-inspired sizing |

The 1:2 risk-to-reward ratio (2% stop, 4% target) means the strategy only needs to be correct more than one-third of the time to be profitable in expectation.

The **volatility filter** serves a dual purpose: it avoids trading when bands are too narrow (low `σ`, bands compressed together) and it informs position sizing — higher volatility environments reduce position size to keep dollar risk constant.

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:13-17]()

---

## Relationship Between `%B` and Band Position

```mermaid
xychart-beta
    title "% B Value vs Price Position"
    x-axis ["Far Below Lower", "At Lower Band", "10% of Range", "Middle (SMA)", "90% of Range", "At Upper Band", "Far Above Upper"]
    y-axis "% B Value" -0.2 --> 1.2
    line [-0.2, 0, 0.1, 0.5, 0.9, 1.0, 1.2]
```

> **Long entry zone**: `%B ≤ 0.1` (far left of the range).
> **Short entry zone**: `%B ≥ 0.9` (far right of the range).
> **Neutral zone**: `0.1 < %B < 0.9` — no signal generated.

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:7-9](), [Technical_Indicators/readme.md:16-16]()

---

## Comparison: Standalone vs. Combined Strategy

This project deliberately excludes the EMA trend filter that appears in the [EMA and Bollinger Bands Strategy](#9.2.1). The table below contrasts the two.

| Dimension | This Project (9.2.2) | EMA + BB Strategy (9.2.1) |
|---|---|---|
| **Signal type** | Mean reversion only | Trend-following + mean reversion |
| **Entry filter** | `%B` oscillator threshold | EMA direction + Bollinger Band touch |
| **Deployment** | Not specified | AWS deployment documented |
| **Implementation** | Python | Python and R |
| **Position sizing** | Kelly-inspired, volatility-adjusted | Not specified separately |
| **Risk controls** | Explicit stop-loss and profit target | Bands used for exits |

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:1-18]()

---

## Strategy Design Decisions

### Why Mean Reversion?

Bollinger Bands encode a statistical assumption: prices follow a roughly normal distribution around the moving average over the lookback window. When `%B` approaches 0 or 1, price is statistically distant from its recent mean, making reversion probable.

### Why `%B` as a Gate?

The raw band touch condition alone can be triggered too frequently. Using `%B ≤ 0.1` or `%B ≥ 0.9` as an additional gate selects only the most extreme deviations, reducing false signals.

### Why a Volatility Filter?

In a low-volatility environment, the bands compress. A price touching the lower band in this regime may simply be drifting, not reverting. The volatility filter avoids these false positives by requiring a minimum band width before entering any trade.

Sources: [Projects/Bollinger Bands Trading Strategy/readme.md:6-17](), [Technical_Indicators/readme.md:16-16]()

---

## Related Pages

- [Technical Indicators — Bollinger Bands definition](#4.4): Full formula, parameter choices, and indicator context.
- [EMA and Bollinger Bands Strategy](#9.2.1): The combined trend + mean-reversion strategy with AWS deployment.
- [ARIMA and GARCH Trading Strategy](#9.2.3): Another project using statistical models for signal generation.
- [Algorithmic Trading Strategies](#9.2): Parent page summarizing the common project structure shared across all strategy projects.

---

