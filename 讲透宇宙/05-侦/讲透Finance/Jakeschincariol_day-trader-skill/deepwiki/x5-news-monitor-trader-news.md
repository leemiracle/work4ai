<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · extra page News Monitor (trader-news) · fetched 2026-11-12 -->

# News Monitor (trader-news)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/fixtures/trader-news/company_tickers.json](tests/fixtures/trader-news/company_tickers.json)
- [tests/fixtures/trader-news/sec-8-K-0000320193.xml](tests/fixtures/trader-news/sec-8-K-0000320193.xml)
- [trader-news/SKILL.md](trader-news/SKILL.md)
- [trader-news/news.py](trader-news/news.py)

</details>



## Purpose and Scope

The `trader-news` skill (`trader-news/SKILL.md` [trader-news/SKILL.md:1-14]()) acts as a catalyst and news monitor within the day-trading pipeline. Before a technical setup on a chart is traded, `trader-news` gathers intelligence from two primary external feeds for every active stock: Yahoo Finance headline RSS feeds and SEC EDGAR 8-K filing Atom feeds (`trader-news/news.py` [trader-news/news.py:18-26]()). 

Its core responsibilities include:
- Parsing Yahoo Finance RSS headlines per ticker (`trader-news/news.py` [trader-news/news.py:19-20]()).
- Mapping ticker symbols to SEC CIK numbers using `company_tickers.json` to query EDGAR 8-K filings (`trader-news/news.py` [trader-news/news.py:21-23]()).
- Monitoring price-move contexts against yesterday's close using Yahoo Finance chart endpoints (`trader-news/news.py` [trader-news/news.py:28-30]()).
- Tracking historical views using local state storage (`trader/state/news.json`) to prevent duplicate alerts over a 30-day window (`trader-news/news.py` [trader-news/news.py:32-33]()).

Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:1-14](), `trader-news/news.py` [trader-news/news.py:1-40]()

---

## Data Ingestion & External Feeds

The `news.py` script operates entirely on Python's standard library (`trader-news/news.py` [trader-news/news.py:2]()), executing HTTP requests to three distinct endpoints per ticker:

1. **Yahoo Finance Headline RSS**:
   `https://feeds.finance.yahoo.com/rss/2.0/headline?s=<TICKER>&region=US&lang=en-US` (`trader-news/news.py` [trader-news/news.py:19-20]())
2. **SEC EDGAR Atom Feed**:
   `https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=<CIK>&type=8-K&count=10&output=atom` (`trader-news/news.py` [trader-news/news.py:21-23]())
3. **Yahoo Finance Chart Endpoint** (for price movement calculations):
   `https://query2.finance.yahoo.com/v8/finance/chart/<TICKER>?range=1d&interval=5m` (`trader-news/news.py` [trader-news/news.py:28-30]())

SEC EDGAR requests require a compliant `User-Agent` containing a valid email address (configured via `sec_user_agent` in `trader/config.json` or the `SEC_USER_AGENT` environment variable). If missing, SEC EDGAR fetching is safely bypassed while Yahoo RSS headlines continue to function (`trader-news/news.py` [trader-news/news.py:24-26]()).

Sources: `trader-news/news.py` [trader-news/news.py:18-40]()

---

## Ticker-to-CIK Mapping and SEC 8-K Processing

To query SEC filings, tickers must be mapped to their corresponding Central Index Key (CIK). The system references SEC's official mapping file (`tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-37]()), linking identifiers like `AAPL` to CIK `320193`.

```json
{
  "1": {
    "cik_str": 320193,
    "ticker": "AAPL",
    "title": "Apple Inc."
  }
}
```
*Sources: `tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-10]()ing*

SEC Atom feeds (`tests/fixtures/trader-news/sec-8-K-0000320193.xml` [tests/fixtures/trader-news/sec-8-K-0000320193.xml:1-117]()) contain `<entry>` nodes detailing 8-K submissions. Important 8-K items are flagged with `!` in the output according to predefined category codes (`trader-news/news.py` [trader-news/news.py:65-76]()):

| 8-K Item | Description | Important (`!`) Flag |
| --- | --- | --- |
| `1.03` | Bankruptcy or Receivership | Yes (`trader-news/news.py` [trader-news/news.py:66]()) |
| `1.05` | Cybersecurity Incident | Yes (`trader-news/news.py` [trader-news/news.py:67]()) |
| `2.02` | Results of Operations and Financial Condition (Earnings) | Yes (`trader-news/news.py` [trader-news/news.py:68]()) |
| `5.02` | Departure/Election of Directors or Officers | Yes (`trader-news/news.py` [trader-news/news.py:72]()) |

Sources: `tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-37](), `tests/fixtures/trader-news/sec-8-K-0000320193.xml` [tests/fixtures/trader-news/sec-8-K-0000320193.xml:48-92](), `trader-news/news.py` [trader-news/news.py:65-76]()

---

## Price Movement Context & Tagging Engine

The monitor calculates intraday price variation relative to yesterday's close (`trader-news/news.py` [trader-news/news.py:28-30]()). Stocks exhibiting a price move equal to or exceeding `MOVE_PCT` (default `3.0%`) are explicitly marked as `MOVING` (`trader-news/news.py` [trader-news/news.py:63]()):

```python
MOVE_PCT = 3.0  # a stock this far from yesterday's close is flagged as moving
```
*Sources: `trader-news/news.py` [trader-news/news.py:63-63]()*

Headlines are scanned using regular expression keyword tuples to assign semantic tags (`trader-news/news.py` [trader-news/news.py:77-88]()):
- `earnings`: `\bearnings\b|\bresults\b|\bEPS\b|\bguidance\b|\bforecast\b`
- `analyst`: `\bupgrade[sd]?\b|\bdowngrade[sd]?\b|price target|\boutperform\b`
- `legal`: `\blawsuit\b|\bsued\b|\bprobe\b|\binvestigation\b`
- `halt`: `\bhalt(?:s|ed)?\b|\btrading (?:pause|suspen)`

Sources: `trader-news/news.py` [trader-news/news.py:63-88]()

---

## State Management and CLI Interface

The script `trader-news/news.py` reads watchlists dynamically from three pipeline files if explicit `--tickers` arguments are omitted (`trader-news/news.py` [trader-news/news.py:14-16]()):
- `trader/watchlist.json` (produced by `trader-scanner`)
- `trader/plan.json` (produced by `trader-exit`)
- `trader/portfolio.json` (updated by `trader-broker`)

Seen items are tracked in `trader/state/news.json` with a retention window of `KEEP_DAYS = 30` (`trader-news/news.py` [trader-news/news.py:32-33](), [trader-news/news.py:62]()).

CLI Options:
```bash
python3 "${CLAUDE_SKILL_DIR}/news.py"                         # watchlist + plan + portfolio
python3 "${CLAUDE_SKILL_DIR}/news.py" --tickers TSLA NVDA --hours 12
python3 "${CLAUDE_SKILL_DIR}/news.py" --no-sec --json
```
*Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:26-30](), `trader-news/news.py` [trader-news/news.py:8-16]()*

Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:24-43](), `trader-news/news.py` [trader-news/news.py:1-40]()

---

## Architecture and Data Flow Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (News Pipeline)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User asks: 'Any news on TSLA?' or 'Why is this moving?'"] --> B["Claude invokes /trader-news skill"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B --> C["CLI Entrypoint: trader-news/news.py"]
        C --> D["Watchlist Resolver: watch_from_files()"]
        D --> E["Feed Fetcher: Yahoo RSS & SEC Atom XML"]
        E --> F["CIK Matcher: tests/fixtures/trader-news/company_tickers.json"]
        E --> G["Price Move Checker: Yahoo Chart Endpoint"]
        F & G --> H["Keyword Tagger & Important 8-K Filter: IMPORTANT_ITEMS"]
        H --> I["State Persister: trader/state/news.json"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```
*Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:1-14](), `trader-news/news.py` [trader-news/news.py:120-157]()*, `tests/fixtures/trader-news/company_tickers.json` [tests/fixtures/trader-news/company_tickers.json:1-37]()

### Diagram 2: Execution Sequence & Data Artifact Flow

```mermaid
sequenceDiagram
    autonumber
    participant User as "User / Claude"
    participant Script as "news.py"
    participant Artifacts as "trader/watchlist.json"
    participant SEC as "SEC EDGAR / Yahoo RSS"
    participant State as "trader/state/news.json"

    User->>Script: "python3 news.py"
    Script->>Artifacts: "Load watchlist, plan, and portfolio"
    Artifacts-->>Script: "Return ticker symbols (e.g. TSLA, AAPL)"
    
    loop For each ticker
        Script->>SEC: "Fetch Yahoo RSS & SEC 8-K Atom feed"
        SEC-->>Script: "Return XML feed entries"
        Script->>SEC: "Query Yahoo chart endpoint for price delta"
        SEC-->>Script: "Return intraday prices vs close"
    end

    Script->>State: "Check seen items (30-day window)"
    State-->>Script: "Filter out previously displayed items"
    Script->>User: "Output new headlines, MOVING flags, & 8-K alerts"
    Script->>State: "Update seen items state file"
```
*Sources: `trader-news/SKILL.md` [trader-news/SKILL.md:62-75](), `trader-news/news.py` [trader-news/news.py:18-40]()*, `tests/fixtures/trader-news/sec-8-K-0000320193.xml` [tests/fixtures/trader-news/sec-8-K-0000320193.xml:1-117]()

---

