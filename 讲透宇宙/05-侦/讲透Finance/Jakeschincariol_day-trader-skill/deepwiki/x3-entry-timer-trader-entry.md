<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · extra page Entry Timer (trader-entry) · fetched 2026-11-12 -->

# Entry Timer (trader-entry)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-entry/TSLA-2026-10-19-5m.json](tests/fixtures/trader-entry/TSLA-2026-10-19-5m.json)
- [trader-entry/SKILL.md](trader-entry/SKILL.md)
- [trader-entry/entry.py](trader-entry/entry.py)

</details>



## Purpose and Scope

The `trader-entry` skill functions as the execution timing component of the day trading pipeline. It ingests free Yahoo Finance 1-minute or 5-minute bar data (or offline fixtures), computes opening ranges or monitors custom price levels, and evaluates market conditions bar-by-bar to identify breakout triggers [trader-entry/SKILL.md:1-16](), [trader-entry/entry.py:2-48](). 

Key characteristics of `trader-entry`:
- **Long Side Only**: Version 2 plans restrict executions exclusively to the long side [trader-entry/SKILL.md:10](), [trader-entry/entry.py:12]().
- **No Order Execution**: The skill never places orders or interacts with brokers; it produces informational signals and writes `trader/entry.json` for downstream consumption by `/trader-exit` [trader-entry/SKILL.md:10-11](), [trader-entry/entry.py:3]().
- **Closed-Bar Prudence**: Intraday wicks that temporarily breach levels do not trigger signals. Only fully completed bars that close beyond the target level are evaluated [trader-entry/SKILL.md:20-23](), [trader-entry/entry.py:15-16]().

Sources: [trader-entry/SKILL.md:1-16](), [trader-entry/entry.py:2-48]()

---

## Command-Line Interface & Commands

The skill is driven via standalone Python standard library CLI located at `trader-entry/entry.py` [trader-entry/SKILL.md:29-36](), [trader-entry/entry.py:1-3](). It accepts several subcommands and flags:

- `check SYMBOL`: Evaluates the current state of a ticker against a setup (default: opening range breakout using 5-minute bars) [trader-entry/SKILL.md:30](), [trader-entry/entry.py:5]()
- `check SYMBOL --write`: Evaluates the setup and persists output artifacts to `trader/entry.json` [trader-entry/SKILL.md:31](), [trader-entry/entry.py:8]()
- `check SYMBOL --setup level --level PRICE`: Evaluates the first completed bar closing above a specific custom price level [trader-entry/SKILL.md:32](), [trader-entry/entry.py:7]()
- `check SYMBOL --interval 1m --min-volume-x MULTIPLIER`: Configures timeframe granularity and volume filters [trader-entry/SKILL.md:33](), [trader-entry/entry.py:8]()
- `watch SYMBOL --until TIME`: Polls bar data continuously, printing one line per closed bar until a trigger or expiration occurs [trader-entry/SKILL.md:34](), [trader-entry/entry.py:9]()
- `watchlist`: Iterates over symbols cataloged in `trader/watchlist.json` to check for hits [trader-entry/SKILL.md:35](), [trader-entry/entry.py:10]()

Global options include `--or-minutes N` (default `15`), `--json`, `--offline FILE` (for local Yahoo chart JSON/gzip files), and `--now "YYYY-MM-DD HH:MM"` for deterministic time-travel and backtesting [trader-entry/SKILL.md:38-42](), [trader-entry/entry.py:6-47]().

Sources: [trader-entry/SKILL.md:29-42](), [trader-entry/entry.py:5-51]()

---

## Setup Types & Bar-by-Bar Trigger Logic

The skill recognizes two primary setup configurations and enforces strict chronological and price constraints before declaring a trigger:

1. **Opening Range Breakout (`orb`)**: Computes the high and low of the initial opening window (default: first 15 minutes of the session, such as 9:30, 9:35, and 9:40 5-minute bars) [trader-entry/SKILL.md:55-57](), [trader-entry/entry.py:12-16](). The active threshold is the range high [trader-entry/SKILL.md:57]().
2. **Custom Level (`level`)**: Compares bar closes against an explicitly provided price point (e.g., a 20-day high sourced from `/trader-scanner`) [trader-entry/SKILL.md:58](), [trader-entry/entry.py:17-18]().

### Trigger Evaluation Rules
- **Closed-Bar Requirement**: A bar is finalized only when the session clock passes its start timestamp plus its interval (e.g., 5 minutes) and Yahoo data availability has settled [trader-entry/SKILL.md:64-66](), [trader-entry/entry.py:23-26]().
- **Close Condition**: The trigger requires a bar `close` strictly greater than the target level (`range high` or `--level`). Wicks exceeding the level or exact equality do not qualify [trader-entry/SKILL.md:59-61](), [trader-entry/entry.py:15-16]().
- **Volume Validation**: Optional constraints via `--min-volume-x X` require the trigger bar's volume to equal or exceed $X$ times the average volume of the opening range bars [trader-entry/SKILL.md:67-69](), [trader-entry/entry.py:19-21]().
- **Time Windows**: Entries are restricted between configured bounds (default: no entries before `09:45` or after `15:30` Eastern Time, adjusting dynamically on early-close days) [trader-entry/SKILL.md:70-71](), [trader-entry/entry.py:28-34]().

Sources: [trader-entry/SKILL.md:53-75](), [trader-entry/entry.py:12-34]()

---

## Code Implementation & Data Flow

The script `trader-entry/entry.py` provides modular helper functions for time calculations, API fallback handling, and output generation.

```mermaid
graph TD
    A["CLI Entry Point (entry.py)"] --> B["Time Parsing & NYSE Calendar (parse_now / eastern_offset)"]
    A --> C["Data Ingestion (Yahoo API / --offline)"]
    C --> D["Bar Validation & Grid Alignment (INTERVALS)"]
    D --> E["Setup Evaluation (orb / level / volume)"]
    E --> F{"Trigger Met?"}
    F -->|Yes| G["Write trader/entry.json & Exit 0"]
    F -->|No| H["Output Status: Waiting / Expired / No-Data"]

    sub5["Sources: trader-entry/entry.py"]
```
Sources: [trader-entry/entry.py:53-169]()

### Key Classes and Functions
- `EntryError`: Custom exception class used across evaluation routines to raise validation or data errors [trader-entry/entry.py:107-108]().
- `eastern_offset(utc)` and `to_eastern(utc)`: Handle Eastern Time conversions accounting for US daylight saving rules (second Sunday in November / first Sunday in March transitions) [trader-entry/SKILL.md:38](), [trader-entry/entry.py:113-140]().
- `parse_now(text)`: Converts human-readable time strings or ISO timestamps into naive UTC datetimes for simulation [trader-entry/entry.py:159-169]().

```mermaid
graph TD
    subgraph Natural Language Space
        NL1["Opening Range Breakout"]
        NL2["Custom Level Check"]
        NL3["Save Entry Artifact"]
    end

    subgraph Code Entity Space
        CE1["entry.py: check() / setup == 'orb'"]
        CE2["entry.py: check() / setup == 'level'"]
        CE3["entry.py: write_entry_json() / trader/entry.json"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3

    sub6["Sources: trader-entry/SKILL.md, trader-entry/entry.py"]
```
Sources: [trader-entry/SKILL.md:1-137](), [trader-entry/entry.py:1-169]()

---

