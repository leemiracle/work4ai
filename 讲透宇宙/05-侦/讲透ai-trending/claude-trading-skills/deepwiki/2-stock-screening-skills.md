<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 2 Stock Screening Skills · fetched 2026-12-07 -->

# Stock Screening Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/canslim-screener/SKILL.md](skills/canslim-screener/SKILL.md)
- [skills/canslim-screener/references/fmp_api_endpoints.md](skills/canslim-screener/references/fmp_api_endpoints.md)
- [skills/canslim-screener/references/interpretation_guide.md](skills/canslim-screener/references/interpretation_guide.md)
- [skills/canslim-screener/references/scoring_system.md](skills/canslim-screener/references/scoring_system.md)
- [skills/canslim-screener/scripts/calculators/institutional_calculator.py](skills/canslim-screener/scripts/calculators/institutional_calculator.py)
- [skills/canslim-screener/scripts/calculators/leadership_calculator.py](skills/canslim-screener/scripts/calculators/leadership_calculator.py)
- [skills/canslim-screener/scripts/finviz_stock_client.py](skills/canslim-screener/scripts/finviz_stock_client.py)
- [skills/canslim-screener/scripts/report_generator.py](skills/canslim-screener/scripts/report_generator.py)
- [skills/canslim-screener/scripts/scorer.py](skills/canslim-screener/scripts/scorer.py)
- [skills/canslim-screener/scripts/screen_canslim.py](skills/canslim-screener/scripts/screen_canslim.py)
- [skills/canslim-screener/tests/__init__.py](skills/canslim-screener/tests/__init__.py)
- [skills/canslim-screener/tests/test_canslim_fixes.py](skills/canslim-screener/tests/test_canslim_fixes.py)
- [skills/earnings-trade-analyzer/SKILL.md](skills/earnings-trade-analyzer/SKILL.md)
- [skills/earnings-trade-analyzer/references/scoring_methodology.md](skills/earnings-trade-analyzer/references/scoring_methodology.md)
- [skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py](skills/earnings-trade-analyzer/scripts/analyze_earnings_trades.py)
- [skills/earnings-trade-analyzer/scripts/calculators/__init__.py](skills/earnings-trade-analyzer/scripts/calculators/__init__.py)
- [skills/earnings-trade-analyzer/scripts/calculators/gap_size_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/gap_size_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/ma200_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/ma200_calculator.py)
- [skills/earnings-trade-analyzer/scripts/calculators/ma50_calculator.py](skills/earnings-trade-analyzer/scripts/calculators/ma50_calculator.py)
- [skills/theme-detector/scripts/calculators/industry_ranker.py](skills/theme-detector/scripts/calculators/industry_ranker.py)
- [skills/theme-detector/scripts/calculators/lifecycle_calculator.py](skills/theme-detector/scripts/calculators/lifecycle_calculator.py)
- [skills/theme-detector/scripts/etf_scanner.py](skills/theme-detector/scripts/etf_scanner.py)
- [skills/theme-detector/scripts/finviz_performance_client.py](skills/theme-detector/scripts/finviz_performance_client.py)
- [skills/theme-detector/scripts/scorer.py](skills/theme-detector/scripts/scorer.py)
- [skills/theme-detector/scripts/tests/test_etf_scanner.py](skills/theme-detector/scripts/tests/test_etf_scanner.py)
- [skills/theme-detector/scripts/theme_detector.py](skills/theme-detector/scripts/theme_detector.py)
- [skills/theme-detector/tests/__init__.py](skills/theme-detector/tests/__init__.py)
- [skills/vcp-screener/SKILL.md](skills/vcp-screener/SKILL.md)
- [skills/vcp-screener/scripts/calculators/relative_strength_calculator.py](skills/vcp-screener/scripts/calculators/relative_strength_calculator.py)
- [skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py](skills/vcp-screener/scripts/calculators/vcp_pattern_calculator.py)
- [skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py](skills/vcp-screener/scripts/calculators/volume_pattern_calculator.py)
- [skills/vcp-screener/scripts/screen_vcp.py](skills/vcp-screener/scripts/screen_vcp.py)
- [skills/vcp-screener/scripts/tests/test_vcp_screener.py](skills/vcp-screener/scripts/tests/test_vcp_screener.py)
- [zip-packages/dividend-growth-pullback-screener.zip](zip-packages/dividend-growth-pullback-screener.zip)
- [zip-packages/value-dividend-screener.zip](zip-packages/value-dividend-screener.zip)

</details>



This page introduces the five stock screening skills in the `claude-trading-skills` repository and compares them at a high level. It covers their investment philosophy, data sources, screening pipeline structure, and output formats — enough to select the right skill for a given task. For implementation details of each individual skill, see the dedicated sub-pages: [VCP Screener](#2.1), [CANSLIM Screener](#2.2), [Dividend Screeners](#2.3), [Theme Detector](#2.4), and [Earnings Trade Analyzer](#2.5). For market-wide analysis skills (breadth, regime, bubble detection), see [Market Analysis Skills](#3).

---

## Skills at a Glance

| Skill | Entry Point | Style | Primary Signal | Universe |
|---|---|---|---|---|
| VCP Screener | `screen_vcp.py` | Technical momentum | Volatility contraction near pivot | S&P 500 or custom |
| CANSLIM Screener | `screen_canslim.py` | Fundamental + technical | Earnings growth + RS rank | Top 40 S&P 500 by market cap |
| Value Dividend Screener | `screen_dividend_stocks.py` | Income / value | Yield, payout ratio, FCF | Custom |
| Dividend Growth Pullback | `screen_dividend_growth_rsi.py` | Income + technical | Dividend growth + RSI oversold | Custom |
| Theme Detector | `theme_detector.py` | Macro / thematic | Industry momentum + ETF volume | FINVIZ industry universe |
| Earnings Trade Analyzer | `analyze_earnings_trades.py` | Event-driven | Post-earnings momentum | Custom |

Sources: [skills/vcp-screener/SKILL.md:1-8](), [skills/canslim-screener/SKILL.md:1-15](), [skills/theme-detector/scripts/theme_detector.py:1-15]()

---

## Data Source Dependencies

Each skill draws from a different combination of external APIs. Understanding these dependencies determines which API keys are required before invoking a skill.

**Skills and their data sources:**

| Skill | FMP API | FINVIZ Elite | yfinance | Web Scraping |
|---|---|---|---|---|
| VCP Screener | ✓ Required | — | — | — |
| CANSLIM Screener | ✓ Required | — | — | ✓ Finviz (I component fallback) |
| Value Dividend Screener | ✓ Required | — | — | — |
| Dividend Growth Pullback | ✓ Required | — | — | — |
| Theme Detector | Optional | Optional | ✓ Fallback | — |
| Earnings Trade Analyzer | ✓ Required | — | — | — |

The Theme Detector is the only skill that can operate without any paid API key (using `finvizfinance` public data + yfinance). All other skills require a valid `FMP_API_KEY` environment variable. See [API Integrations](#1.2) for rate limits and key management.

Sources: [skills/vcp-screener/scripts/screen_vcp.py:409-414](), [skills/canslim-screener/SKILL.md:63-65](), [skills/theme-detector/scripts/theme_detector.py:437-446]()

---

## Skills Overview Diagram

**Mapping of skill names to script files, APIs, and output artifacts:**

```mermaid
flowchart LR
    subgraph "screening_skills"
        VCP["vcp-screener\nscreen_vcp.py"]
        CANSLIM["canslim-screener\nscreen_canslim.py"]
        DIVV["value-dividend-screener\nscreen_dividend_stocks.py"]
        DIVG["dividend-growth-pullback\nscreen_dividend_growth_rsi.py"]
        THEME["theme-detector\ntheme_detector.py"]
        EARN["earnings-trade-analyzer\nanalyze_earnings_trades.py"]
    end

    subgraph "external_apis"
        FMP["FMP API\nFMP_API_KEY"]
        FINVIZ_E["FINVIZ Elite\nFINVIZ_API_KEY"]
        YF["yfinance\nno key"]
        FVZ["finviz.com\nweb scrape"]
    end

    subgraph "outputs"
        JSON["screener_TIMESTAMP.json"]
        MD["screener_TIMESTAMP.md"]
    end

    FMP --> VCP & CANSLIM & DIVV & DIVG & EARN
    FMP --> THEME
    FINVIZ_E --> THEME
    YF --> THEME
    FVZ --> CANSLIM

    VCP & CANSLIM & DIVV & DIVG & THEME & EARN --> JSON & MD
```

Sources: [skills/vcp-screener/scripts/screen_vcp.py:617-653](), [skills/canslim-screener/scripts/screen_canslim.py:1-15](), [skills/theme-detector/scripts/theme_detector.py:418-430]()

---

## VCP Screener

The VCP Screener ([VCP Screener](#2.1)) identifies stocks forming Mark Minervini's Volatility Contraction Pattern — a Stage 2 uptrend base with successively tighter price swings approaching a breakout pivot.

### Three-Phase Pipeline

The main orchestrator in `screen_vcp.py` runs stocks through three sequentially narrowing phases. Each phase eliminates candidates before more expensive computations are applied.

**VCP Screener pipeline and code entities:**

```mermaid
flowchart TD
    UNIV["S&P 500 constituents\nor --universe custom list"]

    subgraph "phase1 [Phase 1: Pre-Filter]"
        direction LR
        BQ["FMPClient.get_batch_quotes()"]
        PF["pre_filter_stock()\nprice > 10, avg_vol > 200k\n20% above 52w low\nWithin 30% of 52w high"]
    end

    subgraph "phase2 [Phase 2: Trend Template]"
        direction LR
        SPY["FMPClient.get_historical_prices('SPY', 260)"]
        RS0["calculate_relative_strength()"]
        TT["calculate_trend_template()\nraw_score >= trend_min_score (85)"]
        STALE["is_stale_price()\nfilter acquired/pinned stocks"]
    end

    subgraph "phase3 [Phase 3: VCP Detection and Scoring]"
        direction TB
        RS["calculate_relative_strength()"]
        TT2["calculate_trend_template()"]
        VCP["calculate_vcp_pattern()\nZigZag swing detection"]
        VOL["calculate_volume_pattern()\ndry-up ratio, zone analysis"]
        PIV["calculate_pivot_proximity()\ntrade_status, risk_pct"]
        COMP["calculate_composite_score()\nvalid_vcp gate"]
        ENTRY["compute_entry_ready()\nmax_above_pivot, max_risk"]
    end

    subgraph "reporting"
        JRPT["generate_json_report()"]
        MRPT["generate_markdown_report()"]
    end

    UNIV --> phase1 --> phase2 --> phase3 --> reporting
```

Sources: [skills/vcp-screener/scripts/screen_vcp.py:185-226](), [skills/vcp-screener/scripts/screen_vcp.py:419-517](), [skills/vcp-screener/scripts/screen_vcp.py:524-613]()

### Composite Scoring and Rating Bands

The composite score in `scorer.py` weights five components and applies a `valid_vcp` gate: if `valid_vcp=False`, composite scores ≥ 70 are capped at `"Developing VCP"` rather than `"Good VCP"`.

| Component | Weight | Calculator Module |
|---|---|---|
| Trend Template | 25% | `trend_template_calculator.py` |
| VCP Contraction | 25% | `vcp_pattern_calculator.py` |
| Volume Pattern | 20% | `volume_pattern_calculator.py` |
| Pivot Proximity | 15% | `pivot_proximity_calculator.py` |
| Relative Strength | 15% | `relative_strength_calculator.py` |

| Score Range | Rating |
|---|---|
| 90–100 | Textbook VCP |
| 80–89 | Strong VCP |
| 70–79 | Good VCP |
| 60–69 | Developing VCP |
| 50–59 | Weak VCP |
| < 50 | No VCP |

The Relative Strength calculator uses Minervini's four-period weighting: 40% last 3 months, 20% each for 6, 9, and 12 months ([`relative_strength_calculator.py:27-32`]()).

Sources: [skills/vcp-screener/scripts/tests/test_vcp_screener.py:424-465](), [skills/vcp-screener/scripts/calculators/relative_strength_calculator.py:27-32]()

### Entry-Ready Condition

`compute_entry_ready()` ([`screen_vcp.py:363-392`]()) applies configurable thresholds to flag which VCP candidates are actionable:

- `valid_vcp` must be `True` (unless `--no-require-valid-vcp` is set)
- `distance_from_pivot_pct` must be between –8% and `--max-above-pivot` (default 3%)
- `dry_up_ratio` ≤ 1.0
- `risk_pct` ≤ `--max-risk` (default 15%)

---

## CANSLIM Screener

The CANSLIM Screener ([CANSLIM Screener](#2.2)) implements William O'Neil's seven-factor methodology, producing a 0–100 composite score from both fundamental and technical inputs.

### Seven-Component Architecture

**CANSLIM component mapping to calculator modules:**

```mermaid
flowchart LR
    subgraph "fmp_data [FMP Data Calls]"
        PROF["get_profile()"]
        QUOT["get_quote()"]
        INC["get_income_statement()"]
        HIST365["get_historical_prices(365d)"]
        HIST90["get_historical_prices(90d)"]
        INSTH["get_institutional_holders()"]
        MKTD["SP500 quote + history\n(market data)"]
    end

    subgraph "calculators [Calculator Modules]"
        C["earnings_calculator.py\nC: Quarterly EPS/Revenue YoY"]
        A["growth_calculator.py\nA: 3yr EPS CAGR"]
        N["new_highs_calculator.py\nN: Distance from 52w high"]
        S["supply_demand_calculator.py\nS: Up/Down Volume Ratio"]
        L["leadership_calculator.py\nL: 52wk RS vs SP500"]
        I_calc["institutional_calculator.py\nI: Holder count + ownership pct"]
        M["market_calculator.py\nM: SP500 vs 50d EMA + VIX"]
    end

    subgraph "scoring [Scoring and Output]"
        FINVIZ_FB["finviz_stock_client.py\nFallback for I component"]
        SCORER["calculate_composite_score_phase3()\nscorer.py"]
        RPTG["generate_json_report()\ngenerate_markdown_report()"]
    end

    INC --> C & A
    QUOT --> N
    HIST90 --> S
    HIST365 --> L
    INSTH --> I_calc
    FINVIZ_FB --> I_calc
    MKTD --> M
    PROF --> I_calc

    C & A & N & S & L & I_calc & M --> SCORER --> RPTG
```

Sources: [skills/canslim-screener/scripts/screen_canslim.py:26-38](), [skills/canslim-screener/SKILL.md:367-410](), [skills/canslim-screener/scripts/calculators/institutional_calculator.py:62-77]()

### Phase 3 Weights

| Component | Letter | Weight | Scoring Range |
|---|---|---|---|
| Current Earnings (QoQ EPS growth) | C | 15% | 50%+ EPS → 100 pts |
| Annual Growth (3yr EPS CAGR) | A | 20% | 40%+ CAGR → 90 pts |
| Newness (distance from 52w high) | N | 15% | At high + breakout → 100 pts |
| Supply/Demand (vol accumulation) | S | 15% | Up/down ratio ≥ 2.0 → 100 pts |
| Leadership (RS vs S&P 500) | L | 20% | RS rank 90+ → 100 pts |
| Institutional Sponsorship | I | 10% | 50–100 holders, 30–60% owned → 100 pts |
| Market Direction | M | 5% | S&P above 50d EMA → 100 pts |

The `finviz_stock_client.py` fallback triggers automatically when FMP `sharesOutstanding` is unavailable, scraping institutional ownership from Finviz.com at a 2-second rate limit. If both sources fail, the I component score is capped.

Sources: [skills/canslim-screener/scripts/scorer.py:8-26](), [skills/canslim-screener/SKILL.md:26-37](), [skills/canslim-screener/scripts/finviz_stock_client.py:1-30]()

### Rating Bands

| Score | Rating | Position Guidance |
|---|---|---|
| 90–100 | Exceptional+ | 15–20% of portfolio |
| 80–89 | Exceptional | 10–15% of portfolio |
| 70–79 | Strong | 8–12% of portfolio |
| 60–69 | Above Average | 5–8% on pullback |
| < 60 | Average / Weak | No action or flat |

A bear market (M = 0) overrides all other scores: `screen_canslim.py` emits a raise-cash warning regardless of composite score.

Sources: [skills/canslim-screener/references/interpretation_guide.md:13-20]()

---

## Dividend Screeners

The two dividend screening skills ([Dividend Screeners](#2.3)) serve income-oriented investors. They share FMP as their sole data source but differ in screening logic.

### Value Dividend Screener (`screen_dividend_stocks.py`)

Applies a single-stage filter across a custom universe. Criteria focus on yield floors, payout ratio ceilings, earnings coverage, and balance sheet health. Outputs a ranked list of dividend payers meeting value thresholds.

### Dividend Growth Pullback Screener (`screen_dividend_growth_rsi.py`)

Uses a two-stage pipeline:

1. **Stage 1 — Fundamental filter**: Screens for dividend growth history, yield sustainability, and consecutive dividend increases.
2. **Stage 2 — Technical filter**: Applies an RSI oversold filter to identify pullback entry points within the fundamentally qualified set.

This two-stage approach restricts the RSI scan to only quality dividend growers, avoiding the RSI-oversold trap of fundamentally weak stocks.

**Comparison of dividend screeners:**

| Attribute | Value Dividend Screener | Growth Pullback Screener |
|---|---|---|
| Script | `screen_dividend_stocks.py` | `screen_dividend_growth_rsi.py` |
| Stages | Single-stage | Two-stage |
| Entry signal | Value thresholds | RSI oversold on quality stocks |
| Primary use | Income portfolio construction | Tactical entry on pullbacks |
| Data source | FMP API | FMP API |

Sources: [zip-packages/value-dividend-screener.zip:1-5](), [zip-packages/dividend-growth-pullback-screener.zip:1-5]()

---

## Theme Detector

The Theme Detector ([Theme Detector](#2.4)) identifies macro investment themes by aggregating industry performance data from FINVIZ, matching it against a configurable theme taxonomy in `themes.yaml`, and scoring detected themes by heat, maturity, and confidence.

### Eight-Step Pipeline

**Theme Detector pipeline mapped to source modules:**

```mermaid
flowchart TD
    subgraph "step1 [Step 1: Industry Data]"
        FPERF["get_industry_performance()\nfinviz_performance_client.py\n(public or Elite mode)"]
        CAP["cap_outlier_performances()"]
    end

    subgraph "step2 [Step 2: Ranking]"
        RANK["rank_industries()\nindustry_ranker.py"]
        TOP["get_top_bottom_industries(n=15)"]
    end

    subgraph "step3 [Step 3: Theme Classification]"
        YAML["load_themes_config()\nconfig_loader.py\nthemes.yaml"]
        CLASSIFY["classify_themes()\ntheme_classifier.py"]
        ENRICH["enrich_vertical_themes()"]
        DEDUP["deduplicate_themes()"]
        DISCO["discover_themes()\ntheme_discoverer.py\n(--discover-themes flag)"]
    end

    subgraph "step4_6 [Steps 4-6: Stock and ETF Data]"
        REPSEL["RepresentativeStockSelector\n(--dynamic-stocks flag)\nor static_stocks fallback"]
        SCANSTK["ETFScanner.batch_stock_metrics()\nFMP preferred + yfinance fallback"]
        SCANETF["ETFScanner.batch_etf_volume_ratios()\nproxy ETFs per theme"]
    end

    subgraph "step7 [Step 7: Breadth Data]"
        UPTR["fetch_sector_uptrend_data()\nuptrend_client.py\nTraderMonty public CSV"]
    end

    subgraph "step8 [Step 8: Scoring]"
        HEAT["calculate_theme_heat()\nheat_calculator.py"]
        LIFE["calculate_lifecycle_maturity()\nlifecycle_calculator.py"]
        CONF["calculate_confidence()\nscorer.py"]
        MODE["determine_data_mode()\nscorer.py"]
        SCORE["score_theme()\nscorer.py"]
    end

    RPTG["generate_json_report()\ngenerate_markdown_report()\nreport_generator.py"]

    step1 --> step2 --> step3 --> step4_6
    step4_6 --> step8
    step7 --> step8
    YAML --> step3
    step8 --> RPTG
```

Sources: [skills/theme-detector/scripts/theme_detector.py:418-758](), [skills/theme-detector/scripts/etf_scanner.py:77-111](), [skills/theme-detector/scripts/finviz_performance_client.py:1-30]()

### Data Mode Detection

`determine_data_mode()` in `scorer.py` checks which APIs are available and adjusts scoring confidence accordingly. Three modes exist: full (FMP + FINVIZ Elite), partial (one API), and minimal (yfinance only). The mode is recorded in the report metadata under `data_mode`.

### Theme Configuration

Themes are defined in `themes.yaml` (loaded via `config_loader.py`). Each theme entry specifies:
- `theme_name` and `direction` (bullish or bearish)
- `matching_industries`: list of FINVIZ industry names
- `proxy_etfs`: ETF tickers used for volume confirmation
- `static_stocks`: fallback representative tickers
- `sector_weights`: for uptrend signal scoring

When `--discover-themes` is enabled, `discover_themes()` in `theme_discoverer.py` auto-creates additional themes from industries not matched by the YAML configuration.

Sources: [skills/theme-detector/scripts/theme_detector.py:431-433](), [skills/theme-detector/scripts/theme_detector.py:488-511]()

---

## Earnings Trade Analyzer

The Earnings Trade Analyzer ([Earnings Trade Analyzer](#2.5)) scans recent post-earnings stocks for momentum continuation setups. The main entry point is `analyze_earnings_trades.py`, which pulls earnings history via FMP, computes pre-earnings trend and volume trend scores, and grades each candidate. Output is a JSON + Markdown report with scored candidates ranked by setup quality.

---

## Output Format Comparison

All six skills produce a consistent pair of output files: a timestamped JSON file for programmatic use and a Markdown file for human review.

| Skill | JSON Key Structure | Markdown Sections |
|---|---|---|
| VCP Screener | `results[]`, `summary`, `metadata.funnel` | Pre-Breakout Watchlist, Extended VCP, Sector Distribution |
| CANSLIM Screener | `results[]`, `summary`, `metadata` | Market Condition, Top N Candidates, Component Breakdown |
| Value Dividend | `results[]`, `summary` | Screened Stocks, Methodology |
| Dividend Growth Pullback | `results[]`, `summary` | Fundamentally Qualified, RSI Oversold Candidates |
| Theme Detector | `themes[]`, `metadata.data_sources` | Top Themes, Industry Breakdown, Stock Lists |
| Earnings Trade Analyzer | `results[]`, `summary` | Graded Candidates, Setup Details |

The VCP report splits results into two Markdown sections: **Pre-Breakout Watchlist** (stocks with `entry_ready=True`) and **Extended / Quality VCP** (stocks with valid patterns but `entry_ready=False`). The CANSLIM report gates output on the M component: a bear market triggers a capital-preservation warning above the candidate table.

Sources: [skills/vcp-screener/scripts/tests/test_vcp_screener.py:588-613](), [skills/canslim-screener/scripts/report_generator.py:1-40](), [skills/canslim-screener/SKILL.md:282-342]()

---

