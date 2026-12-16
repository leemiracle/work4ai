<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · extra page Chart Scanner (trader-scanner) · fetched 2026-11-12 -->

# Chart Scanner (trader-scanner)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json](tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json)
- [tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt](tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt)
- [trader-scanner/SKILL.md](trader-scanner/SKILL.md)
- [trader-scanner/scan.py](trader-scanner/scan.py)

</details>



## Purpose and Scope

The Chart Scanner (`trader-scanner`) is the foundational discovery module of the day-trading pipeline. Its primary responsibility is to ingest thousands of US-listed ticker symbols from Nasdaq Trader directories, filter them down to tradable common equities and ADRs, and evaluate them against pre-market daily close rules and intraday Opening-Range Breakout (ORB) rules using free Yahoo Finance endpoints (`spark` and `v8`). It eliminates manual chart-flipping by outputting structured JSON watchlists (`trader/watchlist.json`) consumed by downstream execution and news-monitoring skills (`trader-news` and `trader-entry`).

Sources: `trader-scanner/SKILL.md:20-36` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:2-69` [trader-scanner/scan.py]()

---

## Symbol Directory Ingestion (`universe` mode)

The `universe` mode builds the local tradable stock directory by fetching official exchange files (`nasdaqlisted.txt` and `otherlisted.txt`) from Nasdaq Trader (`https://www.nasdaqtrader.com/dynamic/SymDir/`). 

### Filtering Rules
When parsing the raw text files, tickers undergo a multi-step filtration pipeline:
1. **Exclusions**: Test issues, ETFs, and NextShares are immediately discarded [trader-scanner/scan.py:11-14]().
2. **Ticker Format**: Tickers must be plain 1-5 letter symbols, or 1-4 letters plus one class letter after a dot (e.g., `BRK.B`). Preferred shares with `$` (e.g., `ABR$D`) and unit/warrant/right suffixes (`.U`, `.W`, `.R`) are excluded [trader-scanner/scan.py:15-17]().
3. **Keyword Exclusions**: Securities identified in their security name as warrants, SPAC units/rights, notes, ETNs, debentures, percentage coupons, or non-American/Global depositary shares are excluded [trader-scanner/scan.py:18-21]().
4. **Inclusions**: Securities explicitly described as common stock, common shares, ordinary shares, shares of beneficial interest, ADS/ADR, American/Global depositary shares, or partnership/trust units are retained [trader-scanner/scan.py:22-24]().

The resulting parsed symbols are written to `trader/universe.txt` in a `SYMBOL|Name` format [trader-scanner/SKILL.md:49]().

```mermaid
graph TD
    A["nasdaqlisted.txt and otherlisted.txt"] --> B["fetch_symbol_directories()"]
    B --> C["Filter: Drop ETFs, Test Issues, NextShares"]
    C --> D["Filter: Validate Ticker Format 1-5 chars or class dot"]
    D --> E["Filter: Exclude Warrants, SPAC Units, Rights, Notes"]
    E --> F["Filter: Retain Common Stock, ADRs, Ordinary Shares"]
    F --> G["Write trader/universe.txt"]

    sub5["Sources: trader-scanner/scan.py:11-26"]
    style sub5 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:53-76` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:11-27` [trader-scanner/scan.py](), `tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt:1-21` [tests/fixtures/trader-scanner/symdir/nasdaqlisted.txt]()

---

## Daily Scan Mode (`daily` mode)

The `daily` mode executes a pre-market scan of daily closes by querying Yahoo Finance's `spark` endpoint in batches of 20 symbols per request to respect endpoint limitations (`SPARK_MAX = 20`) [trader-scanner/scan.py:28-29, 86]().

### Liquidity & Setups
Liquidity filters check that `regularMarketPrice >= --min-price` (default `5`) and `regularMarketVolume >= --min-volume` (default `1,000,000`) [trader-scanner/scan.py:29-30](). Today's daily bar is excluded until the session closes [trader-scanner/scan.py:38]().

The following setups are evaluated purely on daily closing prices:
* `breakout_20d`: The last close exceeds every close of the preceding 20 sessions [trader-scanner/scan.py:32]().
* `bull_flag`: Up more than 10% over the 10 sessions before the last 5, with the final 5 closes contained within a 5% price range [trader-scanner/scan.py:33-34]().
* `reclaim_ma20`: The previous close was below the 20-day moving average, and the current close is above it [trader-scanner/scan.py:35]().
* `oversold`: Wilder's 14-period RSI is under 30 [trader-scanner/scan.py:36]().
* `oversold_bounce`: RSI 14 was under 30 yesterday and closed higher today [trader-scanner/scan.py:37]().

```mermaid
graph TD
    A["trader/universe.txt"] --> B["scan_daily() batch requests 20 symbols"]
    B --> C["Yahoo Spark Endpoint query1/query2"]
    C --> D["Apply Liquidity Filters: min-price & min-volume"]
    D --> E["Evaluate Daily Setups: breakout_20d, bull_flag, reclaim_ma20, oversold, oversold_bounce"]
    E --> F["Write trader/watchlist.json"]

    sub4["Sources: trader-scanner/scan.py:28-38"]
    style sub4 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:77-101` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:28-39` [trader-scanner/scan.py]()

---

## Opening-Range Breakout Mode (`orb` mode)

The `orb` mode runs during the active trading session (after 9:50 AM ET) to detect Opening-Range Breakouts on 5-minute bars (`BAR_MIN = 5`) [trader-scanner/SKILL.md:33, 102-106](). The opening range duration is defined by `--or-minutes` (default `15` minutes, corresponding to the 9:30, 9:35, and 9:40 5-minute bars) [trader-scanner/scan.py:40-41]().

### Two-Stage Detection Architecture
1. **Stage 1 (Spark Screen)**: Fetches 1-day 5-minute bar spark closes in batches of 20. A symbol advances only if a completed bar *after* the range closed at or above the highest close of the range (a necessary condition to eliminate false positives efficiently) [trader-scanner/scan.py:41-44]().
2. **Stage 2 (V8 Chart Confirmation)**: Fetches full v8 chart objects containing real high and low prices for candidates. Range high is established as the highest high of the range bars. A hit is flagged on the *first* completed bar to close above that range high. To maintain performance, Stage 2 caps verification at `--max-confirm` (default `200`) symbols, prioritizing the most traded candidates (`price * volume so far`) [trader-scanner/scan.py:44-48]().

```mermaid
graph TD
    A["Active Session 5-m Bars"] --> B["Stage 1: scan_orb_stage1() spark batch checks"]
    B --> C{"Completed bar close >= range high close?"}
    C -->|No| D["Discard Symbol"]
    C -->|Yes| E["Candidate Added"]
    E --> F["Sort Candidates by Liquidity: price * volume"]
    F --> G["Stage 2: scan_orb_stage2() v8 chart fetch (max-confirm cap)"]
    G --> H["Check High/Low Realized Breakout"]
    H --> I["Write trader/watchlist.json"]

    sub3["Sources: trader-scanner/scan.py:40-51"]
    style sub3 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:102-128` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:40-52` [trader-scanner/scan.py](), `tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json:1-50` [tests/fixtures/trader-scanner/spark-5m-live-2026-10-20-1001.json]()

---

## Output Artifacts & Data Flow

The scanner writes structured state files into the local `trader/` directory, acting as the upstream provider for downstream pipeline consumers like `trader-news` and `trader-entry` [trader-scanner/SKILL.md:45-52]().

| Artifact Path | Format | Description | Consumer Skills |
| --- | --- | --- | --- |
| `trader/universe.txt` | Plain Text | One `SYMBOL\|Name` per line representing validated US common equities and ADRs. | `daily`, `orb` modes |
| `trader/watchlist.json` | JSON | Contains `mode`, `as_of`, `universe`, `scanned`, `failed`, and `hits[]` array holding ticker metadata and setup types. | `trader-news`, `trader-entry` |
| `trader/config.json` | JSON | Configuration options such as `no_entries_after` time limits. | `orb` mode |

```mermaid
graph TD
    A["trader-scanner/scan.py"] -->|"writes"| B["trader/universe.txt"]
    A -->|"writes"| C["trader/watchlist.json"]
    B -->|"ingests"| A
    C -->|"reads hits[].symbol"| D["trader-news (News Monitor)"]
    C -->|"reads hits[].symbol"| E["trader-entry (Entry Timer)"]

    sub2["Sources: trader-scanner/SKILL.md:45-52"]
    style sub2 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:45-52` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:4-9` [trader-scanner/scan.py]()

---

## Natural Language to Code Mapping

This mapping bridges natural language user requests to the concrete Python classes and entry-point functions within `trader-scanner`.

```mermaid
graph TD
    NL1["User: 'scan the market / build my universe'"] --> CLI1["python3 scan.py universe"]
    CLI1 --> Code1["fetch_symbol_directories() in trader-scanner/scan.py"]

    NL2["User: 'pre-market scan / daily setups'"] --> CLI2["python3 scan.py daily"]
    CLI2 --> Code2["scan_daily() in trader-scanner/scan.py"]

    NL3["User: 'opening range breakouts / what is breaking out'"] --> CLI3["python3 scan.py orb"]
    CLI3 --> Code3["scan_orb_stage1() & scan_orb_stage2() in trader-scanner/scan.py"]

    sub1["Sources: trader-scanner/SKILL.md:11-15, 30-35"]
    style sub1 fill:none,stroke:none
```
Sources: `trader-scanner/SKILL.md:11-15, 30-35` [trader-scanner/SKILL.md](), `trader-scanner/scan.py:4-9` [trader-scanner/scan.py]()

---

