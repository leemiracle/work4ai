<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 8 Additional Skills · fetched 2026-12-07 -->

# Additional Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [zip-packages/theme-detector.zip](zip-packages/theme-detector.zip)

</details>



This page documents the skills in the `claude-trading-skills` repository that are not covered by dedicated top-level wiki sections. It covers three primary skills with non-trivial scripted logic — Options Strategy Advisor, Pair Trade Screener, and Portfolio Manager — followed by a reference catalog of lighter-weight utility skills (chart analysts, research assistants, calendar tools, and timing detectors).

For skills covered elsewhere: stock screeners (VCP, CANSLIM, Dividend, Theme, Earnings Trade) are documented in [Stock Screening Skills](#2); market breadth, bubble, and regime tools are in [Market Analysis Skills](#3); the edge pipeline is in [Edge Strategy Pipeline](#4); the Kanchi dividend system is in [Kanchi Dividend System](#5); the institutional flow tracker is in [Institutional Flow Tracker](#6); and quality/review infrastructure is in [Skill Quality and Improvement](#7).

---

## Skill-to-Code Reference Map

The following diagram maps each skill covered in this page to its folder name and primary scripts. Skills are organized by API dependency.

**Diagram: Additional Skills — Folders and Key Scripts**

```mermaid
graph TD
  subgraph "FMP API Optional"
    OSA["options-strategy-advisor/"] --> BSPY["scripts/black_scholes.py"]
  end
  subgraph "FMP API Required"
    PTS["pair-trade-screener/"] --> FPY["scripts/find_pairs.py"]
    PTS --> ASPY["scripts/analyze_spread.py"]
    EC["earnings-calendar/"] --> FEMP["scripts/fetch_earnings_fmp.py"]
    FTDD["ftd-detector/"] --> FTDS["scripts/detect_ftd.py"]
    PEAD["pead-screener/"] --> SPEADPY["scripts/screen_pead.py"]
  end
  subgraph "Alpaca MCP Required"
    PM["portfolio-manager/"] --> TAPY["scripts/test_alpaca_connection.py"]
    PM --> AMCPREF["references/alpaca-mcp-setup.md"]
  end
  subgraph "No API Required"
    SA["sector-analyst/"] --> SAREFS["references/"]
    BCA["breadth-chart-analyst/"] --> BCAREFS["references/"]
    TA["technical-analyst/"] --> TAREFS["references/"]
    MNA["market-news-analyst/"] --> MNAREFS["references/"]
    MEA["market-environment-analysis/"] --> MEAUTILS["scripts/market_utils.py"]
    USA["us-stock-analysis/"] --> USAREFS["references/"]
    SCNA["scenario-analyzer/"] --> SCNAREFS["references/"]
    BE["backtest-expert/"] --> BEREFS["references/"]
    SDI["stanley-druckenmiller-investment/"] --> SDIREFS["references/"]
    UA["uptrend-analyzer/"] --> UAREFS["references/"]
  end
```

Sources: [README.md:144-270](), [CLAUDE.md:115-342]()

---

## Options Strategy Advisor

**Folder:** `options-strategy-advisor/`  
**Primary Script:** `scripts/black_scholes.py`  
**API:** FMP (optional, for live stock price data)

### Purpose

An educational options tool that computes theoretical option prices and Greeks using the Black-Scholes model. It does not require real-time options data (which typically costs $99–500/month from brokers); instead it derives theoretical prices from stock price, strike, time-to-expiry, and implied volatility inputs.

### Supported Strategies

The skill covers 17+ options strategies including:

| Category | Examples |
|---|---|
| Single-leg | Long call, long put, covered call |
| Vertical spreads | Bull call spread, bear put spread |
| Multi-leg | Iron condor, straddle, strangle |
| Income | Cash-secured put, covered call |

### Greeks Computed

| Greek | Measures |
|---|---|
| Delta | Price sensitivity to underlying move |
| Gamma | Rate of delta change |
| Theta | Time decay per day |
| Vega | Sensitivity to implied volatility |
| Rho | Sensitivity to interest rate |

### CLI Interface

The `black_scholes.py` script accepts ticker, strike, expiry, and option type:

```bash
# Price a single option and compute Greeks
python3 options-strategy-advisor/scripts/black_scholes.py \
  --ticker AAPL \
  --strike 150 \
  --days-to-expiry 30 \
  --option-type call

# Analyze a covered call strategy with current stock price
python3 options-strategy-advisor/scripts/black_scholes.py \
  --ticker AAPL \
  --strategy covered_call \
  --stock-price 155
```

When FMP API key is available (via `FMP_API_KEY` env var), the script fetches the current stock price automatically. Without it, `--stock-price` must be supplied manually.

### Data Flow

**Diagram: Options Strategy Advisor — Pricing Pipeline (black_scholes.py)**

```mermaid
flowchart LR
  A["User Input\n(ticker, strike, DTE, type)"] --> B["black_scholes.py"]
  C["FMP API\n(optional stock price)"] --> B
  B --> D["Black-Scholes\nPricing Engine"]
  D --> E["Theoretical Price\n(call/put)"]
  D --> F["Greeks\n(Delta,Gamma,Theta,Vega,Rho)"]
  E --> G["P/L Simulation\nby underlying price"]
  F --> G
  G --> H["Strategy Comparison\nReport (Markdown)"]
```

Sources: [README.md:144-151](), [CLAUDE.md:307-321]()

---

## Pair Trade Screener

**Folder:** `pair-trade-screener/`  
**Primary Scripts:** `scripts/find_pairs.py`, `scripts/analyze_spread.py`  
**API:** FMP (required)

### Purpose

A statistical arbitrage tool that identifies pairs of stocks with a long-term cointegrated price relationship. The approach is market-neutral: profit comes from relative price convergence rather than directional market movement.

### Statistical Methods

| Method | Role |
|---|---|
| Pearson correlation | Initial filter for related stocks |
| Augmented Dickey-Fuller (ADF) test | Cointegration significance test |
| OLS regression | Hedge ratio estimation |
| Half-life calculation | Mean-reversion speed estimate |
| Z-score | Entry/exit signal generation |

A pair passes screening when the ADF test rejects the null hypothesis of no cointegration, indicating the spread is stationary and will revert to its mean.

### CLI Interface

```bash
# Screen all pairs within a sector
python3 pair-trade-screener/scripts/find_pairs.py --sector Technology

# Analyze a specific pair
python3 pair-trade-screener/scripts/analyze_spread.py AAPL MSFT

# Custom cointegration parameters
python3 pair-trade-screener/scripts/find_pairs.py \
  --sector Financials \
  --min-correlation 0.7 \
  --lookback-days 365
```

### Pipeline Architecture

**Diagram: Pair Trade Screener — Two-Stage Pipeline**

```mermaid
flowchart TD
  A["Input: sector or ticker list"] --> B["find_pairs.py"]
  B --> C["FMP API\n(historical price data)"]
  C --> D["Correlation matrix\n(min-correlation filter)"]
  D --> E["ADF cointegration test\nper candidate pair"]
  E --> F{{"Cointegrated?"}}
  F -- "Yes" --> G["Compute hedge ratio\n(OLS regression)"]
  G --> H["Compute half-life\n(mean-reversion speed)"]
  H --> I["JSON output\n(ranked pairs)"]
  F -- "No" --> J["Discard pair"]
  I --> K["analyze_spread.py\n(single pair deep-dive)"]
  K --> L["Rolling z-score\n(spread standardized)"]
  L --> M["Entry signal: z < -2\nExit signal: z > 0\nStop: z < -3"]
```

Sources: [README.md:265-271](), [CLAUDE.md:267-280]()

### Output

`find_pairs.py` produces structured JSON output with pair metadata: cointegration p-value, hedge ratio, spread half-life, and current z-score. `analyze_spread.py` produces a detailed time-series report on one pair with entry/exit signal history.

---

## Portfolio Manager

**Folder:** `portfolio-manager/`  
**Script:** `scripts/test_alpaca_connection.py`  
**Reference:** `references/alpaca-mcp-setup.md`  
**API:** Alpaca (required via MCP Server)

### Purpose

Portfolio analysis and rebalancing using live or paper trading account data fetched via the Alpaca MCP Server. The skill does not use FMP or FINVIZ — all holdings data comes from Alpaca's API through Claude Code's MCP tool integration.

### Alpaca MCP Architecture

**Diagram: Portfolio Manager — Alpaca MCP Integration**

```mermaid
flowchart LR
  A["Claude Code\nconversation"] --> B["portfolio-manager\nSKILL.md"]
  B --> C["Alpaca MCP Server\n(configured in Claude Code settings)"]
  C --> D["Alpaca Trading API\n(paper or live account)"]
  D --> E["Holdings data\n(positions, P/L, allocation)"]
  E --> B
  B --> F["Asset allocation\nanalysis"]
  B --> G["Risk metrics\n(beta, volatility, drawdown)"]
  B --> H["HOLD/ADD/TRIM/SELL\nrecommendations"]
  H --> I["Rebalancing plan\n(Markdown report)"]
```

### Environment Setup

Three environment variables are required before using the Portfolio Manager:

```bash
export ALPACA_API_KEY="your_api_key_id"
export ALPACA_SECRET_KEY="your_secret_key"
export ALPACA_PAPER="true"   # or "false" for live trading
```

The Alpaca MCP Server must also be configured in Claude Code settings. Setup details are in `portfolio-manager/references/alpaca-mcp-setup.md`.

### Analysis Dimensions

| Dimension | Output |
|---|---|
| Asset allocation | Current vs target weights by asset class |
| Sector diversification | Concentration heatmap |
| Risk metrics | Portfolio beta, volatility, max drawdown |
| Position evaluation | Per-position HOLD/ADD/TRIM/SELL recommendation |
| Model comparison | Conservative / Moderate / Growth / Aggressive benchmarks |
| Rebalancing plan | Specific buy/sell actions with quantities |

### Connection Testing

`test_alpaca_connection.py` verifies API credentials and MCP connectivity before running full analysis:

```bash
python3 portfolio-manager/scripts/test_alpaca_connection.py
```

Sources: [README.md:152-159](), [CLAUDE.md:337-344]()

---

## PEAD Screener

**Folder:** `pead-screener/`  
**Primary Script:** `scripts/screen_pead.py`  
**API:** FMP (required)

### Purpose

Screens post-earnings gap-up stocks for Post-Earnings Announcement Drift (PEAD) patterns using weekly candle analysis. The skill is designed to operate as a pipeline stage downstream from the Earnings Trade Analyzer (see [Stock Screening Skills](#2)), though it also runs standalone.

### Operating Modes

| Mode | Input | Use Case |
|---|---|---|
| Mode A | FMP earnings calendar | Standalone screening |
| Mode B | `earnings-trade-analyzer` JSON output | Pipeline integration |

### State Machine

Stocks move through stages after a qualifying earnings gap:

```
MONITORING → SIGNAL_READY → BREAKOUT → EXPIRED
```

- **MONITORING**: gap-up identified, watching for pullback red candle
- **SIGNAL_READY**: first red weekly candle detected (defines stop level)
- **BREAKOUT**: price breaks above the red candle's high (entry trigger)
- **EXPIRED**: no signal after 5 weeks; stage exits

### Scoring Components

| Component | Weight |
|---|---|
| Setup Quality | 30% |
| Breakout Strength | 25% |
| Liquidity | 25% |
| Risk/Reward | 20% |

### Liquidity Filters

Applied before scoring:
- ADV20 ≥ $25M
- Average volume ≥ 1M shares
- Price ≥ $10

### CLI Interface

```bash
# Mode A: standalone FMP calendar scan
python3 skills/pead-screener/scripts/screen_pead.py \
  --lookback-days 14 --min-gap 3.0 --max-api-calls 200 \
  --output-dir reports/

# Mode B: consume earnings-trade-analyzer output
python3 skills/pead-screener/scripts/screen_pead.py \
  --candidates-json reports/earnings_trade_*.json \
  --min-grade B --output-dir reports/
```

Sources: [README.md:200-208](), [CLAUDE.md:294-305]()

---

## FTD Detector

**Folder:** `ftd-detector/`  
**API:** FMP (required)

### Purpose

Detects Follow-Through Day (FTD) signals for confirming market bottoms using William O'Neil's methodology. Operates as a complement to the Market Top Detector (see [Market Analysis Skills](#3)): the Market Top Detector is defensive (identifying distribution), while the FTD Detector is offensive (confirming re-entry points after corrections).

### Detection Logic

The skill tracks a state machine across dual indices (S&P 500 + NASDAQ):

| State | Condition |
|---|---|
| Watching | Market in decline |
| Rally Attempt | Index closes up from a low; day 1 of attempt |
| FTD Qualified | Day 4+ of rally attempt: index surges ≥1.7% on higher volume than prior day |
| FTD Failed | Index undercuts rally attempt low |

### Output

Produces a quality score (0–100) with exposure guidance for re-entering the market after corrections. Higher scores indicate stronger FTD signals with broader confirmation.

Sources: [README.md:182-188]()

---

## Earnings Calendar

**Folder:** `earnings-calendar/`  
**Primary Script:** `scripts/fetch_earnings_fmp.py`  
**API:** FMP (required)

### Purpose

Retrieves upcoming earnings announcements for US stocks via FMP API, filtered to mid-cap+ companies (market cap > $2B). Organizes results by date and reporting timing.

### CLI Interface

```bash
# Default: next 7 days, market cap > $2B
python3 earnings-calendar/scripts/fetch_earnings_fmp.py --api-key YOUR_KEY

# Custom date range
python3 earnings-calendar/scripts/fetch_earnings_fmp.py \
  --from 2025-11-01 --to 2025-11-07 \
  --api-key YOUR_KEY
```

### Output Format

Results are rendered as a Markdown table organized by date, with columns for ticker, company name, market cap, reporting time (BMO/AMC/DMH), and EPS estimate.

Sources: [README.md:110-115](), [CLAUDE.md:226-234]()

---

## Uptrend Analyzer

**Folder:** `uptrend-analyzer/`  
**API:** None (uses free GitHub CSV data)

### Purpose

Diagnoses market breadth health using Monty's Uptrend Ratio Dashboard, which tracks approximately 2,800 US stocks across 11 sectors. Related to the Market Breadth Analyzer (see [Market Analysis Skills](#3)), but uses a different underlying dataset (the Uptrend Ratio Dashboard rather than the S&P Breadth Index CSV).

### Scoring

Five-component composite score (0–100):

| Component | Description |
|---|---|
| Market Breadth | Overall uptrend ratio level |
| Sector Participation | Number of sectors above threshold |
| Sector Rotation | Rate of sector participation change |
| Momentum | Short-term breadth trend direction |
| Historical Context | Percentile vs 52-week range |

### Warning Overlays

Two flags tighten exposure guidance when active:

- **Late Cycle**: elevated breadth with deteriorating internals
- **High Selectivity**: few sectors carrying the rally

### Fallback Logic

When `sector_summary.csv` is unavailable, the skill automatically constructs sector-level summaries from the timeseries data.

Sources: [README.md:70-76]()

---

## Chart Analysis Skills (Image-Based)

Three skills operate exclusively on uploaded chart images, with no scripts and no API requirements. Claude performs all analysis by reading the image and applying the frameworks documented in each skill's `references/` directory.

| Skill | Folder | Analysis Type |
|---|---|---|
| Sector Analyst | `sector-analyst/` | Sector/industry rotation charts; market cycle positioning |
| Breadth Chart Analyst | `breadth-chart-analyst/` | S&P 500 Breadth Index; uptrend ratio charts |
| Technical Analyst | `technical-analyst/` | Weekly price charts; stocks, indices, crypto, forex |

**Workflow (all three skills):**
1. User uploads a chart screenshot.
2. Skill loads the relevant reference framework from `references/`.
3. Claude generates scenario-based probability assessments with specific trigger levels.
4. Report saved to `reports/`.

### Reference Frameworks by Skill

| Skill | Key References |
|---|---|
| Sector Analyst | Sector rotation patterns across all market cycle phases |
| Breadth Chart Analyst | Bull market phase identification (Healthy / Narrowing / Distribution) |
| Technical Analyst | Elliott Wave, Dow Theory, Japanese candlesticks, indicator interpretation |

Sources: [README.md:28-47](), [CLAUDE.md:405-418]()

---

## Research and Analysis Skills (Knowledge-Based)

These skills primarily use Claude's language capabilities, WebSearch/WebFetch tools, or user-supplied data. They do not require external API keys.

### Market News Analyst

**Folder:** `market-news-analyst/`

Collects recent market-moving news via WebSearch/WebFetch and ranks events using the formula:

```
Impact Score = (Price Impact × Breadth) × Forward Significance
```

Focus areas: FOMC decisions, central bank policy, mega-cap earnings, geopolitical events, commodity drivers.

Key reference files:
- `references/trusted_news_sources.md` — source credibility tiers
- `references/market_event_patterns.md` — historical reaction patterns
- `references/geopolitical_commodity_correlations.md` — event-commodity relationships

### US Stock Analysis

**Folder:** `us-stock-analysis/`

Comprehensive equity research covering fundamentals, technicals, peer comparisons, and investment memo generation. User supplies financial data; Claude applies the analytical frameworks.

Reference files:
- `references/fundamental-analysis.md`
- `references/technical-analysis.md`
- `references/financial-metrics.md`
- `references/report-template.md`

### Market Environment Analysis

**Folder:** `market-environment-analysis/`

Guides comprehensive global macro briefings across equity indices, FX, commodities, yields, and sentiment.

Includes `scripts/market_utils.py` for report formatting and data visualization, and `references/indicators.md` as an indicator cheat sheet.

### Scenario Analyzer

**Folder:** `scenario-analyzer/`

Analyzes news headlines to build 18-month scenario projections. Uses a dual-agent architecture:
- `scenario-analyst`: primary scenario analysis with 1st/2nd/3rd-order effects
- `strategy-reviewer`: second opinion and critical review

No API key required; uses WebSearch for news gathering.

### Backtest Expert

**Folder:** `backtest-expert/`

Framework for professional-grade strategy validation. Key references:
- `references/methodology.md` — walk-forward testing, slippage modeling, survivorship bias
- `references/failed_tests.md` — documented failure post-mortems

### Stanley Druckenmiller Investment Advisor

**Folder:** `stanley-druckenmiller-investment/`

Encodes Druckenmiller's macro positioning philosophy: liquidity analysis, asymmetric risk/reward assessment, and conviction-based position sizing. Reference pack includes content in both English and Japanese.

Sources: [README.md:48-68](), [README.md:118-134](), [CLAUDE.md:406-430]()

---

## API Requirements Summary

The following table consolidates all skills documented on this page:

| Skill | FMP API | FINVIZ Elite | Alpaca | Notes |
|---|---|---|---|---|
| Options Strategy Advisor | Optional | — | — | FMP for live stock price; Black-Scholes works without |
| Pair Trade Screener | Required | — | — | Free tier sufficient for sector scans |
| Portfolio Manager | — | — | Required | Alpaca MCP Server must be configured |
| PEAD Screener | Required | — | — | Free tier sufficient for 14-day lookback |
| FTD Detector | Required | — | — | Index price data |
| Earnings Calendar | Required | — | — | Free tier sufficient |
| Uptrend Analyzer | — | — | — | Free GitHub CSV data |
| Sector Analyst | — | — | — | Image input only |
| Breadth Chart Analyst | — | — | — | Image input only |
| Technical Analyst | — | — | — | Image input only |
| Market News Analyst | — | — | — | WebSearch/WebFetch |
| US Stock Analysis | — | — | — | User-supplied data |
| Market Environment Analysis | — | — | — | User-supplied data; `market_utils.py` for formatting |
| Scenario Analyzer | — | — | — | WebSearch for news |
| Backtest Expert | — | — | — | User-supplied strategy parameters |
| Stanley Druckenmiller Investment Advisor | — | — | — | Knowledge-only |

Sources: [README.md:415-436](), [CLAUDE.md:121-141]()