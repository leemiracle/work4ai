<!-- source: DeepWiki mcp.deepwiki.com · repo SubmitGame/awesome-decomp-games · page 2 Data Pipeline · fetched 2026-11-16 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build.py](scripts/build.py)
- [scripts/collect.py](scripts/collect.py)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



The data pipeline transforms heterogeneous upstream lists, third-party APIs, and manual curation files into a fully validated, enriched, and scored dataset (`data/games.json`), which drives the presentation layer. The entire workflow is fully automated and orchestrated sequentially by the `scripts/refresh` script [scripts/refresh:1-28]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Upstream Repositories & Lists"] --> B["Raw Data Ingestion"]
        B --> C["Deduplication & Normalization"]
        C --> D["Metadata Enrichment & Link Checking"]
        D --> E["Classification & Scoring"]
        E --> F["Published Dataset"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
        ScriptRefresh["scripts/refresh"] --> FetchScripts["scripts/fetch_sources.sh\nscripts/fetch_portsdr.py\nscripts/fetch_unbaked.py"]
        FetchScripts --> CollectScript["scripts/collect.py"]
        CollectScript --> EnrichScript["scripts/enrich.py"]
        EnrichScript --> BuildScript["scripts/build.py"]
        BuildScript --> GamesJson["data/games.json"]
    end
    B -.-> FetchScripts
    C -.-> CollectScript
    D -.-> EnrichScript
    E -.-> BuildScript
    F -.-> GamesJson
```
*Sources: [scripts/refresh:1-28](), [scripts/fetch_portsdr.py:1-37](), [scripts/fetch_unbaked.py:1-45](), [scripts/collect.py:1-66](), [scripts/build.py:1-114]()*

---

## 2.1. Source Ingestion

The ingestion stage pulls upstream markdown lists, registry APIs, and HTML catalogs, saving raw artifacts into the `raw/` directory. This is driven by shell scripts and Python fetchers that handle network requests, User-Agent headers, and graceful fallback behaviors when third-party endpoints fail [scripts/refresh:7-10]().

For details, see [Source Ingestion](#2.1).

Sources: [scripts/refresh:7-10](), [scripts/fetch_portsdr.py:1-37](), [scripts/fetch_unbaked.py:1-45]()

---

## 2.2. Collection & Enrichment

Once raw data files are populated in `raw/`, `scripts/collect.py` parses, cleans titles, normalizes platform names, and merges duplicate project records by URL keys [scripts/collect.py:30-66](). Subsequently, `scripts/enrich.py` queries the GitHub GraphQL API, fetches progress metrics from `decomp.dev`, and performs HTTP status checks to produce `data/enriched.json`.

For details, see [Collection & Enrichment](#2.2).

Sources: [scripts/collect.py:1-133]()

---

## 2.3. Build, Classification & Rating

The build phase is orchestrated by `scripts/build.py`, which loads `data/enriched.json`, applies exclusion filters and drop reasons, classifies projects into canonical topics using `classify()`, and computes multi-axis metrics via `rate()` [scripts/build.py:30-93](). Surviving entries are merged with manual overrides and written out to `data/games.json` [scripts/build.py:2]().

```mermaid
graph TD
    EnrichedJson["data/enriched.json"] --> FilterCheck["scripts/build.py\n(Exclusion & Drop Logic)"]
    FilterCheck -->|"Passed"| ClassifyFn["classify()\n(Topic Taxonomy)"]
    ClassifyFn --> RateFn["rate()\n(Scoring Model)"]
    RateFn --> GamesJson["data/games.json"]
    FilterCheck -->|"Failed"| DroppedJson["data/dropped.json"]
```
*Sources: [scripts/build.py:2](), [scripts/build.py:30-114]() *

For details, see [Build, Classification & Rating](#2.3).

Sources: [scripts/build.py:1-114]()

---

## 2.4. Media & Screenshot Pipeline

Visual assets are managed by `media.py` and `browser_media.py`, which capture, score, review, and lock screenshots. These files are stored in the `screenshots/` directory and referenced by entries in the dataset to provide visual previews across the generated README and single-page application.

For details, see [Media & Screenshot Pipeline](#2.4).

Sources: [scripts/refresh:14-17]()

---

## 2.5. Browser Playability Checks

The browser health-check stage runs `scripts/browser_check.py` to validate web-based ports and browser-playable games. The resulting health ledger is stored in `data/browser_status.json`, tracking attributes like HTTP status codes, error reasons, page titles, and Cloudflare/SSL failure modes.

For details, see [Browser Playability Checks](#2.5).

Sources: [scripts/refresh:15]()

---

