<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 3 Market Analysis Skills · fetched 2026-12-07 -->

# Market Analysis Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/revisions/bubble-detector-v2.0-revision.md](docs/revisions/bubble-detector-v2.0-revision.md)
- [skills/economic-calendar-fetcher/SKILL.md](skills/economic-calendar-fetcher/SKILL.md)
- [skills/economic-calendar-fetcher/scripts/tests/__init__.py](skills/economic-calendar-fetcher/scripts/tests/__init__.py)
- [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py](skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py)
- [skills/macro-regime-detector/scripts/report_generator.py](skills/macro-regime-detector/scripts/report_generator.py)
- [skills/macro-regime-detector/scripts/scorer.py](skills/macro-regime-detector/scripts/scorer.py)
- [skills/macro-regime-detector/scripts/tests/test_report_generator.py](skills/macro-regime-detector/scripts/tests/test_report_generator.py)
- [skills/macro-regime-detector/scripts/tests/test_scorer.py](skills/macro-regime-detector/scripts/tests/test_scorer.py)
- [skills/market-breadth-analyzer/scripts/calculators/__init__.py](skills/market-breadth-analyzer/scripts/calculators/__init__.py)
- [skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py](skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py](skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py)
- [skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py](skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py)
- [skills/market-breadth-analyzer/scripts/csv_client.py](skills/market-breadth-analyzer/scripts/csv_client.py)
- [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py](skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py)
- [skills/market-top-detector/SKILL.md](skills/market-top-detector/SKILL.md)
- [skills/market-top-detector/scripts/breadth_csv_client.py](skills/market-top-detector/scripts/breadth_csv_client.py)
- [skills/market-top-detector/scripts/market_top_detector.py](skills/market-top-detector/scripts/market_top_detector.py)
- [skills/market-top-detector/scripts/report_generator.py](skills/market-top-detector/scripts/report_generator.py)
- [skills/market-top-detector/scripts/tests/conftest.py](skills/market-top-detector/scripts/tests/conftest.py)
- [skills/market-top-detector/scripts/tests/test_breadth.py](skills/market-top-detector/scripts/tests/test_breadth.py)
- [skills/market-top-detector/scripts/tests/test_breadth_csv_client.py](skills/market-top-detector/scripts/tests/test_breadth_csv_client.py)
- [skills/market-top-detector/scripts/tests/test_index_technical.py](skills/market-top-detector/scripts/tests/test_index_technical.py)
- [zip-packages/us-market-bubble-detector.zip](zip-packages/us-market-bubble-detector.zip)

</details>



## Purpose and Scope

This page covers the five skills in the repository that evaluate aggregate market conditions rather than individual stocks. They span a range of analytical timeframes—from upcoming event risk (days) to structural macro regime transitions (years)—and are designed to be used in combination.

For stock-level screening skills (VCP, CANSLIM, dividend, themes, earnings), see [Stock Screening Skills](#2). For the edge strategy pipeline that ingests market observations as structured inputs, see [Edge Strategy Pipeline](#4). Full documentation for each skill is in the child pages: [Market Breadth Analyzer](#3.1), [Market Top Detector](#3.2), [Macro Regime Detector](#3.3), [US Market Bubble Detector](#3.4), and [Economic Calendar Fetcher](#3.5).

---

## Skill Overview

| Skill | Score | Timeframe | Components | API Dependency |
|-------|-------|-----------|------------|----------------|
| Market Breadth Analyzer | 0–100 | Days–Weeks | 6 weighted | None (TraderMonty CSV) |
| Market Top Detector | 0–100 | 2–8 Weeks | 6 weighted | FMP API + TraderMonty CSV (auto) + WebSearch |
| Macro Regime Detector | 0–100 | 1–2 Years | 6 weighted | FMP API |
| US Market Bubble Detector | 0–17 pts | Months–Years | 3-phase | FMP API + qualitative judgment |
| Economic Calendar Fetcher | Calendar | Days–Weeks | N/A | FMP API |

**Diagram: Market Analysis Skills by Analytical Layer**

```mermaid
graph LR
    subgraph long["Long Horizon - Months to Years"]
        UBD["US Market Bubble Detector\n0-17 point score\nMinsky/Kindleberger framework\nbubble_framework.md"]
        MRD["Macro Regime Detector\n0-100 transition score\nclassify_regime() - 5 regimes\nREGIME_DESCRIPTIONS dict"]
    end
    subgraph medium["Medium Horizon - 2 to 8 Weeks"]
        MTD["Market Top Detector\n0-100 composite\nmarket_top_detector.py\nO'Neil + Minervini + Monty"]
        MBA["Market Breadth Analyzer\n0-100 composite\nmarket_breadth_analyzer.py\nTraderMonty CSV only"]
    end
    subgraph short["Short Horizon - Days to Weeks"]
        ECF["Economic Calendar Fetcher\nget_economic_calendar.py\nFMP economic_calendar endpoint\nHigh / Medium / Low impact"]
    end
```

Sources: [skills/market-top-detector/SKILL.md:36-45](), [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:1-24](), [skills/macro-regime-detector/scripts/scorer.py:1-25](), [skills/economic-calendar-fetcher/SKILL.md:1-20]()

---

## Data Sources and Dependencies

**Diagram: Data Sources to Skill Script Dependencies**

```mermaid
graph TD
    CSV["TraderMonty CSV\nmarket_breadth_data.csv\nmarket_breadth_summary.csv\npublic GitHub Pages - no auth"]
    FMP["FMP API\nFMP_API_KEY env var\nor --api-key argument"]
    WS["WebSearch (manual)\nbreadth pct and sentiment\npassed as CLI arguments"]

    MBA_s["market_breadth_analyzer.py\ncalls csv_client.fetch_detail_csv()\ncalls csv_client.fetch_summary_csv()"]
    MTD_s["market_top_detector.py\nbreadth_csv_client.fetch_breadth_200dma()\nfmp_client.FMPClient"]
    MRD_s["macro-regime-detector\nFMPClient - ETF ratio data"]
    UBD_s["us-market-bubble-detector\nFMP API + qualitative inputs"]
    ECF_s["get_economic_calendar.py\nFMP_API_KEY via get_api_key()"]

    CSV --> MBA_s
    CSV -->|"auto-fetches 200DMA breadth"| MTD_s
    FMP --> MTD_s
    WS -->|"--breadth-50dma\n--put-call\n--margin-debt-yoy"| MTD_s
    FMP --> MRD_s
    FMP --> UBD_s
    FMP --> ECF_s
```

Sources: [skills/market-breadth-analyzer/scripts/csv_client.py:1-40](), [skills/market-top-detector/scripts/breadth_csv_client.py:1-50](), [skills/market-top-detector/scripts/market_top_detector.py:61-100](), [skills/economic-calendar-fetcher/SKILL.md:56-59]()

Key notes:
- **Market Breadth Analyzer** requires no API key. `csv_client.py` reads two public URLs under `tradermonty.github.io/market-breadth-analysis/`.
- **Market Top Detector** auto-fetches `Breadth_Index_Raw × 100` (% stocks above 200DMA) via `breadth_csv_client.fetch_breadth_200dma()`. Pass `--no-auto-breadth` to disable; use `--breadth-200dma` to override with a manual value.
- All FMP-connected skills read `FMP_API_KEY` from the environment or a `--api-key` CLI flag.

---

## Common Architecture Pattern

The three scored skills (Market Breadth Analyzer, Market Top Detector, Macro Regime Detector) share an identical structural pattern.

**Diagram: Common 6-Component Scoring Architecture**

```mermaid
graph LR
    ext["External Data\nCSV rows or FMP API responses"]
    calcs["calculators/*.py\none module per component\ncalculate_*(rows) -> score dict\nfields: score, signal, data_available"]
    scorer_f["scorer.py\ncalculate_composite_score(\n  component_scores,\n  data_availability\n)"]
    zone_f["Zone Classification\ninside scorer.py\nmaps 0-100 to named zone"]
    rpt["report_generator.py\ngenerate_json_report()\ngenerate_markdown_report()"]
    json_out["Timestamped .json"]
    md_out["Timestamped .md"]

    ext --> calcs
    calcs --> scorer_f
    scorer_f --> zone_f
    scorer_f --> rpt
    zone_f --> rpt
    rpt --> json_out
    rpt --> md_out
```

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:149-244](), [skills/macro-regime-detector/scripts/scorer.py:48-137](), [skills/macro-regime-detector/scripts/report_generator.py:11-15]()

Each `calculate_*()` function returns a dict with at minimum `score` (int, 0–100), `signal` (str), and `data_available` (bool). When `data_available` is `False` for any component, `calculate_composite_score()` redistributes that component's weight proportionally among the remaining available components.

---

## Market Breadth Analyzer

> Full documentation: [Market Breadth Analyzer](#3.1)

**Entry point:** `skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py`  
**Outputs:** `market_breadth_YYYY-MM-DD_HHMMSS.json`, `market_breadth_YYYY-MM-DD_HHMMSS.md`, `market_breadth_history.json`

**Diagram: Market Breadth Analyzer Module Map**

```mermaid
graph TD
    mba_main["market_breadth_analyzer.py\nmain()"]
    csv_c["csv_client.py\nfetch_detail_csv()\nfetch_summary_csv()\ncheck_data_freshness()"]
    comp1["trend_level_calculator.py\ncalculate_breadth_level_trend()"]
    comp2["ma_crossover_calculator.py\ncalculate_ma_crossover()"]
    comp3["cycle_calculator.py\ncalculate_cycle_position()"]
    comp4["bearish_signal_calculator.py\ncalculate_bearish_signal()"]
    comp5["historical_context_calculator.py\ncalculate_historical_percentile()"]
    comp6["divergence_calculator.py\ncalculate_divergence()"]
    scorer_mba["scorer.py\ncalculate_composite_score()"]
    hist_mba["history_tracker.py\nappend_history()\nget_trend_summary()"]
    report_mba["report_generator.py\ngenerate_json_report()\ngenerate_markdown_report()"]

    mba_main --> csv_c
    mba_main --> comp1
    mba_main --> comp2
    mba_main --> comp3
    mba_main --> comp4
    mba_main --> comp5
    mba_main --> comp6
    mba_main -->|"component_scores dict"| scorer_mba
    mba_main --> hist_mba
    mba_main --> report_mba
```

Sources: [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:33-50](), [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:85-204]()

**6 Components:**

| # | Component | Weight | Calculator Module | Key CSV Columns |
|---|-----------|--------|-------------------|-----------------|
| 1 | Breadth Level & Trend | 25% | `trend_level_calculator.py` | `Breadth_Index_8MA`, `Breadth_Index_Raw` |
| 2 | 8MA vs 200MA Crossover | 20% | `ma_crossover_calculator.py` | `Breadth_Index_8MA`, `Breadth_Index_200MA` |
| 3 | Peak/Trough Cycle Position | 20% | `cycle_calculator.py` | `Is_Peak`, `Is_Trough`, `Is_Trough_8MA_Below_04` |
| 4 | Bearish Signal Status | 15% | `bearish_signal_calculator.py` | `Bearish_Signal`, `Breadth_200MA_Trend` |
| 5 | Historical Percentile | 10% | `historical_context_calculator.py` | All `Breadth_Index_8MA` rows + summary CSV |
| 6 | S&P 500 vs Breadth Divergence | 10% | `divergence_calculator.py` | `S&P500_Price`, `Breadth_Index_8MA` |

Notable behaviors:
- The **Pink Zone** (detected inside `calculate_bearish_signal()`) activates when `Breadth_200MA_Trend == -1` AND `Breadth_Index_8MA < Breadth_Index_200MA`. It applies a −10 point adjustment to component 4's score even when `Bearish_Signal` is `False`, flagging structural weakness without a formal bearish signal.
- `history_tracker.append_history()` appends composite scores to `market_breadth_history.json`, enabling `get_trend_summary()` to report trend direction and delta across runs.

Sources: [skills/market-breadth-analyzer/scripts/calculators/bearish_signal_calculator.py:50-100](), [skills/market-breadth-analyzer/scripts/calculators/ma_crossover_calculator.py:21-75](), [skills/market-breadth-analyzer/scripts/calculators/historical_context_calculator.py:22-82]()

---

## Market Top Detector

> Full documentation: [Market Top Detector](#3.2)

**Entry point:** `skills/market-top-detector/scripts/market_top_detector.py`  
**Outputs:** `market_top_YYYY-MM-DD_HHMMSS.json`, `market_top_YYYY-MM-DD_HHMMSS.md`

The skill combines three methodologies: O'Neil (distribution days), Minervini (leading stock deterioration), and Monty (defensive sector rotation).

**Workflow:** Before running the script, Claude uses WebSearch to collect 50DMA breadth, CBOE equity put/call ratio, and optionally margin debt YoY % and VIX term structure. These are passed as CLI arguments. The 200DMA breadth is auto-fetched from the TraderMonty CSV by the script itself.

**Diagram: Market Top Detector Module Map**

```mermaid
graph TD
    mtd_main["market_top_detector.py\nmain()"]
    fmp_c["fmp_client.py\nFMPClient\nget_quote()\nget_historical_prices()\nget_batch_quotes()\nget_batch_historical()\nget_vix_term_structure()"]
    bcsv_c["breadth_csv_client.py\nfetch_breadth_200dma()"]
    calcs_grp["calculators/ - 6 modules\ndistribution_day_calculator\nleading_stock_calculator\ndefensive_rotation_calculator\nbreadth_calculator\nindex_technical_calculator\nsentiment_calculator"]
    scorer_mtd["scorer.py\ncalculate_composite_score()\ndetect_follow_through_day()"]
    extras["historical_comparator.py\ncompare_to_historical()\nscenario_engine.py\ngenerate_scenarios()\n_compute_deltas()\n_load_previous_report()"]
    report_mtd["report_generator.py\ngenerate_json_report()\ngenerate_markdown_report()"]

    mtd_main --> fmp_c
    mtd_main --> bcsv_c
    mtd_main --> calcs_grp
    mtd_main --> scorer_mtd
    mtd_main --> extras
    mtd_main --> report_mtd
```

Sources: [skills/market-top-detector/scripts/market_top_detector.py:36-58](), [skills/market-top-detector/scripts/market_top_detector.py:266-542](), [skills/market-top-detector/scripts/breadth_csv_client.py:24-50]()

**6 Components:**

| # | Component | Weight | Calculator | Primary Data |
|---|-----------|--------|------------|--------------|
| 1 | Distribution Day Count | 25% | `distribution_day_calculator.py` | S&P 500 + QQQ price/volume (FMP) |
| 2 | Leading Stock Health | 20% | `leading_stock_calculator.py` | Growth ETF basket via `select_dynamic_basket()` (FMP) |
| 3 | Defensive Sector Rotation | 15% | `defensive_rotation_calculator.py` | `DEFENSIVE_ETFS` vs `OFFENSIVE_ETFS` returns (FMP) |
| 4 | Market Breadth Divergence | 15% | `breadth_calculator.py` | 200DMA auto-fetch + `--breadth-50dma` CLI |
| 5 | Index Technical Condition | 15% | `index_technical_calculator.py` | S&P 500 + QQQ history (FMP) |
| 6 | Sentiment & Speculation | 10% | `sentiment_calculator.py` | VIX (FMP), `--put-call`, `--margin-debt-yoy` |

**Risk Zone Mapping:**

| Score | Zone | Risk Budget | Action |
|-------|------|-------------|--------|
| 0–20 | Green (Normal) | 100% | Normal operations |
| 21–40 | Yellow (Early Warning) | 80–90% | Tighten stops |
| 41–60 | Orange (Elevated Risk) | 60–75% | Profit-taking on weak positions |
| 61–80 | Red (High Probability Top) | 40–55% | Aggressive profit-taking |
| 81–100 | Critical (Top Formation) | 20–35% | Maximum defense, hedging |

Additional capabilities beyond the basic score:
- **Delta tracking:** `_load_previous_report()` finds the most recent `market_top_*.json` by lexicographic sort. `_compute_deltas()` produces per-component direction labels (`worsening` / `improving` / `stable` / `first_run`) using a ±3-point dead band.
- **Historical comparison:** `historical_comparator.compare_to_historical()` computes sum-of-squared-distances against 2000, 2007, 2018, and 2022 tops.
- **Scenario engine:** `scenario_engine.generate_scenarios()` produces a what-if table showing score changes under hypothetical input changes.
- **Follow-Through Day:** `scorer.detect_follow_through_day()` monitors the O'Neil FTD pattern during attempted market rallies.

Sources: [skills/market-top-detector/SKILL.md:129-147](), [skills/market-top-detector/scripts/market_top_detector.py:193-264](), [skills/market-top-detector/scripts/report_generator.py:35-170]()

---

## Macro Regime Detector

> Full documentation: [Macro Regime Detector](#3.3)

**Data:** Monthly FMP API data for six cross-asset ETF ratio pairs  
**Outputs:** Timestamped JSON + Markdown reports

**Diagram: Macro Regime Detector Scoring and Classification**

```mermaid
graph TD
    mrd_comps["6 Component Results\ndicts with score, direction,\ncrossover, roc_3m, data_available"]
    composite_f["calculate_composite_score()\nCOMPONENT_WEIGHTS dict\nWeighted sum 0-100\n_interpret_zone() for zone label"]
    classify_f["classify_regime()\n_score_concentration_regime()\n_score_broadening_regime()\n_score_contraction_regime()\n_score_inflationary_regime()"]
    regimes["REGIME_DESCRIPTIONS dict\nconcentration / broadening /\ncontraction / inflationary /\ntransitional\nwith portfolio_posture per regime"]
    trans_f["_calculate_transition_probability()\nlevel: minimal/low/moderate/high\nprobability_range percent\nfrom_regime and to_regime"]
    consist_f["check_regime_consistency()\nREGIME_CONSISTENCY dict\nconsistent / contradicting / neutral\nper component"]
    report_mrd["report_generator.py\ngenerate_markdown_report()\n5-section structured report"]

    mrd_comps --> composite_f
    mrd_comps --> classify_f
    classify_f --> regimes
    classify_f --> trans_f
    regimes --> consist_f
    composite_f --> report_mrd
    regimes --> report_mrd
    trans_f --> report_mrd
    consist_f --> report_mrd
```

Sources: [skills/macro-regime-detector/scripts/scorer.py:29-137](), [skills/macro-regime-detector/scripts/scorer.py:140-277](), [skills/macro-regime-detector/scripts/scorer.py:280-466](), [skills/macro-regime-detector/scripts/report_generator.py:18-369]()

**6 Components (from `COMPONENT_WEIGHTS` in `scorer.py`):**

| Component Key | Weight | Ratio / Instrument | Direction Values |
|---------------|--------|--------------------|-----------------|
| `concentration` | 25% | RSP/SPY | `concentrating` / `broadening` |
| `yield_curve` | 20% | 10Y–2Y spread (SHY/TLT proxy if unavailable) | `steepening` / `flattening` / `inverted` |
| `credit_conditions` | 15% | HYG/LQD | `easing` / `stable` / `tightening` |
| `size_factor` | 15% | IWM/SPY | `small_cap_leading` / `large_cap_leading` |
| `equity_bond` | 15% | SPY/TLT + 6M/12M correlation | `risk_on` / `risk_off` |
| `sector_rotation` | 10% | XLY/XLP | `risk_on` / `risk_off` |

**5 Regimes (from `REGIME_DESCRIPTIONS` in `scorer.py`):**

| Regime Key | Classification Criteria | Portfolio Posture |
|------------|------------------------|-------------------|
| `concentration` | RSP/SPY concentrating + IWM/SPY large-cap leading + credit stable | Mega-cap tech/growth |
| `broadening` | RSP/SPY broadening + IWM/SPY small-cap leading + credit easing/stable | Small/mid-cap, equal-weight, value |
| `contraction` | HYG/LQD tightening + XLY/XLP risk-off + SPY/TLT risk-off | Raise cash, Treasuries, defensives |
| `inflationary` | `correlation_regime == "positive"` for SPY/TLT | Real assets, short-duration, TIPS |
| `transitional` | 3+ components signaling but no clear pattern; or tied top two at low composite | Diversify, gradual repositioning |

`_score_contraction_regime()` applies a −1 penalty when `size_dir == "small_cap_leading"` (small-cap strength contradicts contraction). Regime confidence (`high` / `moderate` / `low` / `very_low`) is capped to `very_low` when fewer than 4 of 6 components have `data_available == True`.

**Transition Zones:**

| Composite Score | Zone | Monitoring Cadence |
|----------------|------|-------------------|
| 0–20 | Stable (No Transition) | Monthly |
| 21–40 | Early Signal (Monitoring) | Bi-weekly |
| 41–60 | Transition Zone (Preparing) | Weekly |
| 61–80 | Active Transition (Repositioning) | Daily |
| 81–100 | Confirmed Transition (Completing) | Daily |

Sources: [skills/macro-regime-detector/scripts/scorer.py:319-378](), [skills/macro-regime-detector/scripts/scorer.py:530-593]()

---

## US Market Bubble Detector

> Full documentation: [US Market Bubble Detector](#3.4)

**Framework:** Minsky / Kindleberger bubble lifecycle  
**Scoring:** 0–12 mechanical points (Phase 2) + capped 0–5 qualitative (Phase 3) = 0–17 max  
**Key reference:** `skills/us-market-bubble-detector/references/bubble_framework.md`

| Phase | Description | Subjectivity |
|-------|-------------|-------------|
| 1 — Data Collection | Gather quantitative bubble indicators via FMP API | None |
| 2 — Mechanical Scoring | Apply fixed numeric thresholds; total 0–12 pts | None |
| 3 — Qualitative Adjustment | Context-sensitive additions, strictly capped at +5 | Limited |

The v2.0 revision (documented in `docs/revisions/bubble-detector-v2.0-revision.md`) addressed four identified problems in v1: confirmation bias in narrative construction, anchoring to prior scores, selective indicator use, and recency bias. The qualitative score can only add to the mechanical total—it cannot mask genuine quantitative signals—and the +5 cap prevents it from dominating the result.

Sources: `skills/us-market-bubble-detector/SKILL.md` (in `zip-packages/us-market-bubble-detector.zip`), [docs/README.md:24-29]()

---

## Economic Calendar Fetcher

> Full documentation: [Economic Calendar Fetcher](#3.5)

**Entry point:** `skills/economic-calendar-fetcher/scripts/get_economic_calendar.py`  
**API endpoint:** `https://financialmodelingprep.com/api/v3/economic_calendar`  
**Output:** Markdown report (optionally JSON via `--format json`)

**CLI interface** (uses only Python standard library — no third-party packages):

| Argument | Default | Validation in `validate_date_range()` |
|----------|---------|---------------------------------------|
| `--from` | Today | Must be YYYY-MM-DD; must be ≤ `--to` |
| `--to` | Today + 7 days | Must be YYYY-MM-DD; max 90 days from `--from` |
| `--api-key` | `$FMP_API_KEY` | `get_api_key()` reads env var |
| `--format` | `json` | `json` or `text`; dispatched in `format_event_output()` |
| `--output` | stdout | Optional file path |

`validate_date_range()` raises `ValueError` for invalid formats, date inversions, and ranges exceeding 90 days. It emits a stderr warning when both dates are in the past.

**FMP `impact` field classification:**

| Impact Level | Representative Events | Typical Market Effect |
|---|---|---|
| `High` | FOMC decisions, NFP, CPI, GDP | 0.5–2%+ intraday moves |
| `Medium` | Retail Sales, PMI, Durable Goods, Consumer Confidence | Moderate |
| `Low` | Regional surveys, weekly jobless claims, minor auctions | Minor |

After the script produces raw JSON, the SKILL.md workflow (Steps 4–6) instructs Claude to filter events by impact, country, or event type, and to produce an enhanced Markdown report with market implication analysis beyond what `format_event_output()` alone generates.

Sources: [skills/economic-calendar-fetcher/SKILL.md:103-145](), [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:13-17](), [skills/economic-calendar-fetcher/scripts/tests/test_get_economic_calendar.py:56-95]()

---

## Using the Skills Together

The five skills form a natural layered analysis sequence.

**Diagram: Layered Market Analysis Workflow**

```mermaid
graph TD
    s1["1. Macro Regime Detector\nclassify_regime()\ncheck_regime_consistency()\nEstablish structural regime and posture"]
    s2["2. US Market Bubble Detector\nPhase 2 mechanical 0-12 pt score\nPhase 3 qualitative cap +5\nCheck valuation and sentiment extremes"]
    s3["3. Market Breadth Analyzer\ncalculate_composite_score()\nHealth Zone + equity exposure guidance\nStrong breadth undermines top signals"]
    s4["4. Market Top Detector\ncalculate_composite_score()\ndetect_follow_through_day()\ncompare_to_historical()\nTactical 2-8 week risk and delta"]
    s5["5. Economic Calendar Fetcher\nget_economic_calendar.py\nvalidate_date_range()\nformat_event_output()\nEvent timing and impact filter"]

    s1 -->|"regime posture context"| s2
    s2 -->|"baseline risk level"| s3
    s3 -->|"breadth filter"| s4
    s4 -->|"position timing"| s5
```

Sources: [skills/macro-regime-detector/scripts/scorer.py:140-180](), [skills/market-breadth-analyzer/scripts/market_breadth_analyzer.py:76-200](), [skills/market-top-detector/scripts/market_top_detector.py:461-541](), [skills/economic-calendar-fetcher/SKILL.md:174-213]()

Practical guidance:
- A **high Macro Regime transition score**

---

**Note: This wiki page content was truncated due to reaching the token limit.**

---

