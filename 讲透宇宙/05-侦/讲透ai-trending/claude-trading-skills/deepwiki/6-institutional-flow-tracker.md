<!-- source: DeepWiki mcp.deepwiki.com · repo tradermonty/claude-trading-skills · page 6 Institutional Flow Tracker · fetched 2026-12-07 -->

# Institutional Flow Tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/institutional-flow-tracker/SKILL.md](skills/institutional-flow-tracker/SKILL.md)
- [skills/institutional-flow-tracker/scripts/analyze_single_stock.py](skills/institutional-flow-tracker/scripts/analyze_single_stock.py)
- [skills/institutional-flow-tracker/scripts/data_quality.py](skills/institutional-flow-tracker/scripts/data_quality.py)
- [skills/institutional-flow-tracker/scripts/tests/__init__.py](skills/institutional-flow-tracker/scripts/tests/__init__.py)
- [skills/institutional-flow-tracker/scripts/tests/conftest.py](skills/institutional-flow-tracker/scripts/tests/conftest.py)
- [skills/institutional-flow-tracker/scripts/tests/test_filters.py](skills/institutional-flow-tracker/scripts/tests/test_filters.py)
- [skills/institutional-flow-tracker/scripts/tests/test_matching.py](skills/institutional-flow-tracker/scripts/tests/test_matching.py)
- [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py](skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py)
- [skills/institutional-flow-tracker/scripts/tests/test_single_stock.py](skills/institutional-flow-tracker/scripts/tests/test_single_stock.py)
- [skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py](skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py)
- [skills/institutional-flow-tracker/scripts/track_institution_portfolio.py](skills/institutional-flow-tracker/scripts/track_institution_portfolio.py)
- [skills/institutional-flow-tracker/scripts/track_institutional_flow.py](skills/institutional-flow-tracker/scripts/track_institutional_flow.py)

</details>



This page documents the Institutional Flow Tracker skill, which analyzes SEC 13F quarterly filings to identify stocks where institutional investors ("smart money") are accumulating or distributing positions. It covers the data pipeline from FMP API calls through the `data_quality` module, the `InstitutionalFlowTracker` screening class, the `SingleStockAnalyzer` single-stock deep dive, and the markdown report output.

For general API key setup and FMP endpoint conventions shared across skills, see [API Integrations](#1.2). For the skill packaging format and how Claude loads this skill, see [Skill System Architecture](#1.1).

---

## Overview

The skill analyzes 13F filing data provided by the FMP API to compute quarter-over-quarter changes in institutional ownership. Because FMP returns highly asymmetric holder counts across quarters (e.g., 5,415 holders one quarter vs. 201 the next), a dedicated `data_quality` module classifies each holder record before computing any metrics. Stocks with unreliable data are excluded from screening results entirely.

**Key constraint:** 13F filings have a 45-day reporting lag after each quarter end. The skill is designed for 3–12 month horizon use, not real-time or intraday signals.

Sources: [skills/institutional-flow-tracker/SKILL.md:1-30]()

---

## High-Level Architecture

**Skill component map**

```mermaid
flowchart TD
    A["SKILL.md\n(frontmatter + workflow)"] --> B["track_institutional_flow.py\nInstitutionalFlowTracker"]
    A --> C["analyze_single_stock.py\nSingleStockAnalyzer"]
    A --> D["track_institution_portfolio.py\n(not implemented)"]

    B --> E["data_quality.py\nShared module"]
    C --> E

    B --> F["FMP API\n/v3/stock-screener\n/v3/institutional-holder/{symbol}"]
    C --> G["FMP API\n/v3/institutional-holder/{symbol}\n/v3/profile/{symbol}"]

    E --> H["classify_holder()"]
    E --> I["calculate_filtered_metrics()"]
    E --> J["reliability_grade()"]
    E --> K["is_tradable_stock()"]
    E --> L["deduplicate_share_classes()"]

    B --> M["Markdown report\ninstitutional_flow_screening_DATE.md"]
    C --> N["Markdown report\ninstitutional_analysis_SYMBOL_DATE.md"]
```

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:1-50](), [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:1-45](), [skills/institutional-flow-tracker/scripts/data_quality.py:1-30]()

---

## The `data_quality` Module

The core problem this module solves: FMP's `/v3/institutional-holder/{symbol}` endpoint returns different numbers of holders each quarter. Without filtering, computing a simple percentage change from aggregate totals produces numbers like +400%, which are meaningless artifacts of data asymmetry rather than actual accumulation.

**Module file:** `skills/institutional-flow-tracker/scripts/data_quality.py`

### Holder Classification: `classify_holder()`

Every holder record in a quarter is classified into one of four categories before any metric is computed.

[skills/institutional-flow-tracker/scripts/data_quality.py:29-53]()

| Classification | Condition | Meaning |
|---|---|---|
| `"genuine"` | `shares > 0` and `change != shares` | Partial position change from prior quarter |
| `"new_full"` | `shares > 0` and `change == shares` | First-time appearance; entire position is the change |
| `"exited"` | `shares == 0` | Holder has fully sold their position |
| `"unknown"` | `"change"` key absent | Missing FMP field; cannot classify |

Only `"genuine"` holders are used in percent-change calculations. `"new_full"` and `"exited"` holders are excluded to prevent inflated metrics.

**FMP field contract:** The module uses `"shares"` and `"change"` fields from the FMP v3 schema. The nonexistent fields `"totalShares"` and `"totalInvested"` are never referenced.

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:29-53](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:1-57]()

---

### Filtered Metrics: `calculate_filtered_metrics()`

[skills/institutional-flow-tracker/scripts/data_quality.py:92-129]()

Computes the following from the genuine-holder subset only:

| Field | Calculation |
|---|---|
| `genuine_count` | Count of genuine-classified holders |
| `net_change` | `sum(change)` for genuine holders |
| `total_shares_genuine` | `sum(shares)` for genuine holders |
| `previous_total` | `total_shares_genuine - net_change` |
| `pct_change` | `net_change / previous_total * 100` |
| `buyers` | Genuine holders where `change > 0` |
| `sellers` | Genuine holders where `change < 0` |

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:92-129](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:64-105]()

---

### Reliability Grading: `reliability_grade()`

[skills/institutional-flow-tracker/scripts/data_quality.py:132-147]()

Takes three ratios computed across current and previous quarter data:

- **`coverage_ratio`**: `len(current_holders) / len(previous_holders)` — a high ratio (e.g., 27×) flags asymmetric data
- **`match_ratio`**: fraction of current holder names that also appear in the previous quarter
- **`genuine_ratio`**: `genuine_count / total_holder_count`

**Grade assignment (evaluated in order):**

```
Grade A: coverage_ratio < 3  AND  match_ratio >= 0.5  AND  genuine_ratio >= 0.7
Grade B: genuine_ratio >= 0.3   (fails A criteria)
Grade C: everything else        → EXCLUDED from all screening outputs
```

**Grade A** is safe for investment decisions. **Grade B** is displayed with a caution warning. **Grade C** stocks are silently dropped from `screen_stocks()` results and prominently flagged in single-stock reports.

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:132-147](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:108-143](), [skills/institutional-flow-tracker/scripts/tests/test_matching.py:119-154]()

---

### Stock Universe Filters

**`is_tradable_stock(profile)`** [skills/institutional-flow-tracker/scripts/data_quality.py:150-169]()

Returns `False` for:
- Empty profiles or missing `"symbol"`
- ETFs (`isEtf == True`)
- Funds (`isFund == True`)
- Inactive/delisted stocks (`isActivelyTrading == False`)

Missing fields default to tradable (avoids over-filtering new tickers).

---

**`deduplicate_share_classes(results)`** [skills/institutional-flow-tracker/scripts/data_quality.py:180-212]()

Removes duplicate share class entries from results lists. Known groups are defined in `SHARE_CLASS_GROUPS` — a list of `(regex_pattern, group_key)` tuples. When multiple symbols from the same group appear, the one with the highest `market_cap` is kept.

Covered groups include: `BRK-A/B`, `GOOG/GOOGL`, `PBR/PBR-A`, `LBTYA/B/K`, `DISCA/B/K`, `GOOG/GOOGL`, `VIACA/VIAC`, and others.

Sources: [skills/institutional-flow-tracker/scripts/data_quality.py:13-26](), [skills/institutional-flow-tracker/scripts/data_quality.py:172-212](), [skills/institutional-flow-tracker/scripts/tests/test_filters.py:66-162]()

---

## Screening Pipeline: `InstitutionalFlowTracker`

**Class:** `InstitutionalFlowTracker` in `skills/institutional-flow-tracker/scripts/track_institutional_flow.py`

**Screening pipeline diagram**

```mermaid
flowchart TD
    S1["get_stock_screener()\nFMP /v3/stock-screener\nmarketCapMoreThan, limit"] --> S2["sector filter\n(if --sector passed)"]
    S2 --> S3["is_tradable_stock()\nETF / fund / inactive filter\n(saves API calls)"]
    S3 --> S4["Loop: calculate_ownership_metrics()\nper symbol"]
    S4 --> S5["get_institutional_holders()\nFMP /v3/institutional-holder/{symbol}"]
    S5 --> S6["Group holders by dateReported\nSort quarters descending"]
    S6 --> S7["calculate_filtered_metrics()\ngenuine holders only"]
    S7 --> S8["calculate_coverage_ratio()\ncalculate_match_ratio()"]
    S8 --> S9["reliability_grade()"]
    S9 -->|"Grade C"| DROP["return None\n(excluded)"]
    S9 -->|"Grade A or B"| S10["Apply filters:\nabs(percent_change) >= min_change_percent\ncurrent_institution_count >= min_institutions"]
    S10 --> S11["deduplicate_share_classes()"]
    S11 --> S12["Sort by sort_by param\nSlice to top N"]
    S12 --> S13["generate_report()\nMarkdown output"]
```

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:47-254]()

### `screen_stocks()` Parameters

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:178-254]()

| Parameter | Default | Description |
|---|---|---|
| `min_market_cap` | `1_000_000_000` | Minimum market cap passed to FMP screener |
| `min_change_percent` | `10.0` | Minimum absolute `percent_change` to include |
| `min_institutions` | `10` | Minimum `current_institution_count` |
| `sector` | `None` | Case-insensitive sector filter applied before API calls |
| `top` | `50` | Maximum results returned after all filtering |
| `sort_by` | `"ownership_change"` | Sort key: `"ownership_change"` or `"institution_count_change"` |
| `limit` | `100` | Number of stocks fetched from FMP screener (controls API usage) |

**Rate limiting:** A `time.sleep(0.2)` delay is inserted between each `get_institutional_holders()` call, capping the request rate at ~5/second.

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:224-234]()

### `calculate_ownership_metrics()` Output Fields

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:81-176]()

| Field | Type | Notes |
|---|---|---|
| `symbol` | `str` | Ticker |
| `company_name` | `str` | From FMP screener |
| `market_cap` | `float` | From FMP screener |
| `current_quarter` | `str` | Most recent `dateReported` value |
| `previous_quarter` | `str` | Second most recent `dateReported` |
| `current_total_shares` | `int` | Sum of `shares` across all current holders |
| `previous_total_shares` | `int` | `total_shares_genuine - net_change` (genuine-based estimate) |
| `shares_change` | `int` | `net_change` from genuine holders only |
| `percent_change` | `float` | `pct_change` from `calculate_filtered_metrics()` |
| `current_institution_count` | `int` | Raw count of all current-quarter holders |
| `buyers` / `sellers` / `unchanged` | `int` | Genuine-holder breakdown |
| `top_holders` | `list[dict]` | Top 10 by shares: `{name, shares, change}` |
| `reliability_grade` | `str` | `"A"` or `"B"` (C is never returned, filtered out) |
| `genuine_ratio` | `float` | Rounded to 4 decimal places |

Removed fields (not present in output): `value_change`, `current_value`, `previous_value` — previously computed from nonexistent FMP fields.

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:157-176](), [skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py:200-265]()

---

## Single-Stock Analysis: `SingleStockAnalyzer`

**Class:** `SingleStockAnalyzer` in `skills/institutional-flow-tracker/scripts/analyze_single_stock.py`

Performs a deep-dive analysis of one ticker covering up to `N` quarters of history (default 8, i.e., two years).

**Single stock analysis flow**

```mermaid
flowchart TD
    A["analyze_stock(symbol, quarters)"] --> B["get_company_profile()\nFMP /v3/profile/{symbol}"]
    A --> C["get_institutional_holders()\nFMP /v3/institutional-holder/{symbol}"]
    C --> D["Group by dateReported\nSort descending, take top N quarters"]
    D --> E["Per quarter:\nsum shares, count holders\nbuild top_holders[:20]"]
    E --> F["Data quality for most recent quarter:\ncalculate_filtered_metrics(current_all)\ncalculate_coverage_ratio(current, previous)\ncalculate_match_ratio(current, previous)\nreliability_grade()"]
    F --> G{"genuine_ratio >= 0.7\n(current AND oldest quarter)"}
    G -->|"Yes"| H["Calculate shares_trend\n(total shares change over N quarters)"]
    G -->|"No"| I["shares_trend = None\n('insufficient data quality')"]
    E --> J["Classify ALL current holders\nclassify_holder() for each"]
    J --> K["new_positions: new_full holders\nincreased_positions: genuine with change > 0\ndecreased_positions: genuine with change < 0"]
    K --> L["Sort by change magnitude"]
    L --> M["generate_report()\nMarkdown with grade-appropriate warnings"]
```

Sources: [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:79-249]()

### `analyze_stock()` Output Structure

[skills/institutional-flow-tracker/scripts/analyze_single_stock.py:237-249]()

| Key | Description |
|---|---|
| `symbol`, `company_name`, `sector`, `market_cap` | From FMP profile endpoint |
| `quarterly_metrics` | List of per-quarter dicts: `{quarter, total_shares, num_holders, top_holders}` |
| `shares_trend` | `float` (percent change over N quarters) or `None` if data quality is insufficient |
| `holders_trend` | `int` — difference in holder count between most recent and oldest quarter |
| `new_positions` | `list[{name, shares}]` — `new_full` classified holders |
| `increased_positions` | `list[{name, current_shares, change, pct_change}]` — sorted descending by `change` |
| `decreased_positions` | `list[{name, current_shares, change, pct_change}]` — sorted ascending by `change` |
| `data_quality` | `{grade, genuine_ratio, coverage_ratio, match_ratio, genuine_count, total_holders}` |

Note: `closed_positions` is intentionally absent — exits are unreliable with asymmetric quarter data, so the key does not appear in the output dict.

Sources: [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:237-249](), [skills/institutional-flow-tracker/scripts/tests/test_single_stock.py:139-143]()

---

## Report Output Format

Both scripts generate Markdown reports. Filename conventions:

| Script | Filename |
|---|---|
| `track_institutional_flow.py` | `institutional_flow_screening_YYYYMMDD.md` |
| `analyze_single_stock.py` | `institutional_analysis_SYMBOL_YYYYMMDD.md` |

Output directory defaults to `reports/` (created if it doesn't exist). Both scripts accept `--output FILE` and `--output-dir DIR` overrides.

### Screening Report Sections (`generate_report()` in `InstitutionalFlowTracker`)

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:256-403]()

1. **Summary** — Top Accumulators table + Top Distributors table, each showing symbol, company, `percent_change`, grade, institution count change, top holder
2. **Detailed Results** — Per-stock block for top 20: signal direction, data reliability grade, metrics table, top 5 holders list
3. **Methodology** — Explanation of holder classification, grade thresholds, and interpretation guide

Grade C stocks are excluded from all sections. Grade B stocks are labeled "(Reference Only)".

### Single-Stock Report Sections (`generate_report()` in `SingleStockAnalyzer`)

[skills/institutional-flow-tracker/scripts/analyze_single_stock.py:251-482]()

1. **Data quality warning** — "WARNING: UNRELIABLE DATA" for Grade C; "CAUTION: Reference Only" for Grade B
2. **Executive Summary** — Signal label (Strong Accumulation / Moderate Accumulation / Neutral / Moderate Distribution / Strong Distribution) with thresholds based on `shares_trend` and `holders_trend`
3. **Data Quality Assessment** — Table with grade, genuine ratio, coverage ratio, match ratio, genuine count
4. **Historical Institutional Ownership Trend** — Quarter-by-quarter table with QoQ change column
5. **Recent Quarter Changes** — New Positions, Increased Positions (top 10), Decreased Positions (top 10)
6. **Top 20 Current Holders** — Ranked table with shares held, percent of institutional total, latest change
7. **Concentration Analysis** — Top 10 holders' share of total institutional ownership
8. **Methodology Note** — Explains genuine/new_full/exited classification used

---

## CLI Reference

### `track_institutional_flow.py`

[skills/institutional-flow-tracker/scripts/track_institutional_flow.py:406-530]()

```
python3 track_institutional_flow.py [OPTIONS]

Required (one of):
  --api-key KEY         FMP API key
  FMP_API_KEY env var

Options:
  --top N               Max results returned (default: 50)
  --min-change-percent  Minimum |percent_change| (default: 10.0)
  --min-market-cap      Minimum market cap in dollars (default: 1B)
  --sector NAME         Filter by sector name
  --min-institutions N  Minimum holder count (default: 10)
  --sort-by FIELD       ownership_change | institution_count_change
  --limit N             Stocks to fetch from screener (default: 100)
  --output FILE         JSON output path
  --output-dir DIR      Report directory (default: reports/)
```

### `analyze_single_stock.py`

[skills/institutional-flow-tracker/scripts/analyze_single_stock.py:485-546]()

```
python3 analyze_single_stock.py SYMBOL [OPTIONS]

Required:
  SYMBOL                Ticker symbol (positional)

Required (one of):
  --api-key KEY         FMP API key
  FMP_API_KEY env var

Options:
  --quarters N          Quarters of history (default: 8)
  --output FILE         Markdown output path
  --output-dir DIR      Report directory (default: reports/)
  --compare-to TICKER   (future feature, not yet implemented)
```

### `track_institution_portfolio.py`

**Status: Not implemented.** This script prints a message directing users to external resources (WhaleWisdom, SEC EDGAR, DataRoma) and exits with code 1. The FMP API organizes institutional data by stock rather than by institution, making full portfolio reconstruction impractical via this API alone.

Sources: [skills/institutional-flow-tracker/scripts/track_institution_portfolio.py:1-107]()

---

## Data Quality: The Asymmetry Problem

The following illustrates why the `data_quality` module is necessary.

**AAPL vs. NFLX data asymmetry comparison**

```mermaid
flowchart LR
    subgraph "AAPL-like (Grade A)"
        A1["~910 genuine holders\nchange << shares"]
        A2["~50 new_full\n~40 exited"]
        A3["genuine_ratio ~0.91\ncoverage_ratio ~1.0\nGrade A"]
        A1 --> A3
        A2 --> A3
    end

    subgraph "NFLX-like (Grade C)"
        N1["~50 genuine holders"]
        N2["~5365 new_full\nchange == shares"]
        N3["genuine_ratio ~0.009\ncoverage_ratio ~27x\nGrade C → excluded"]
        N1 --> N3
        N2 --> N3
    end
```

Without filtering, a stock with 5,415 holders in Q4 and only 201 in Q3 would show a +2,594% change in total shares held — purely an artifact of FMP returning different holder populations per quarter. The `classify_holder()` + `calculate_filtered_metrics()` pipeline reduces this to a reliable percent change derived only from institutions that appear in both quarters.

Sources: [skills/institutional-flow-tracker/scripts/tests/test_matching.py:119-154](), [skills/institutional-flow-tracker/SKILL.md:205-218]()

---

## FMP API Endpoints Used

| Endpoint | Used By | Purpose |
|---|---|---|
| `GET /v3/stock-screener` | `InstitutionalFlowTracker.get_stock_screener()` | Initial universe fetch with `marketCapMoreThan` |
| `GET /v3/institutional-holder/{symbol}` | Both `get_institutional_holders()` methods | All quarterly holder data for a stock |
| `GET /v3/profile/{symbol}` | `SingleStockAnalyzer.get_company_profile()` | Company name, sector, market cap |

All requests use a 30-second timeout. API key is passed via `apikey` query parameter. The free FMP tier allows 250 requests/day, sufficient for analyzing 20–30 stocks in a single screening run.

Sources: [skills/institutional-flow-tracker/scripts/track_institutional_flow.py:54-79](), [skills/institutional-flow-tracker/scripts/analyze_single_stock.py:51-77]()

---

## Integration With Other Skills

The `SKILL.md` describes three recommended skill combinations:

- **Value Dividend Screener → Institutional Flow Tracker**: Screen for dividend candidates first, then validate with institutional ownership trends. See [Dividend Screeners](#2.3).
- **Portfolio Manager → Institutional Flow Tracker**: Fetch current Alpaca portfolio, run institutional analysis on each holding, flag positions with deteriorating institutional support. See [Additional Skills](#8).
- **Technical Analyst → Institutional Flow Tracker**: Identify technical setups (e.g., VCP breakout), then confirm with institutional accumulation. See [VCP Screener](#2.1).

Sources: [skills/institutional-flow-tracker/SKILL.md:323-353]()

---

## Test Coverage Summary

Tests are located in `skills/institutional-flow-tracker/scripts/tests/` and are imported via `conftest.py` which inserts the `scripts/` directory into `sys.path`.

| Test File | What It Covers |
|---|---|
| `test_filters.py` | `is_tradable_stock()`, `deduplicate_share_classes()`, `_get_share_class_group()` regex anchoring |
| `test_parser_contract.py` | `classify_holder()` field contract (must use `shares`/`change`, not `totalShares`), `calculate_filtered_metrics()`, `reliability_grade()` boundary conditions |
| `test_matching.py` | `calculate_coverage_ratio()`, `calculate_match_ratio()`, AAPL-like and NFLX-like scenario validation |
| `test_single_stock.py` | `SingleStockAnalyzer.analyze_stock()` output structure, source code contract (no `totalShares` references), data quality propagation, `shares_trend = None` when `genuine_ratio < 0.7` |
| `test_tracker_integration.py` | End-to-end `InstitutionalFlowTracker.screen_stocks()`: Grade C exclusion, ETF filtering, missing screener fields, BRK deduplication, output field cleanliness, report generation |

Sources: [skills/institutional-flow-tracker/scripts/tests/test_filters.py:1-163](), [skills/institutional-flow-tracker/scripts/tests/test_parser_contract.py:1-143](), [skills/institutional-flow-tracker/scripts/tests/test_matching.py:1-154](), [skills/institutional-flow-tracker/scripts/tests/test_single_stock.py:1-253](), [skills/institutional-flow-tracker/scripts/tests/test_tracker_integration.py:1-344]()

---

