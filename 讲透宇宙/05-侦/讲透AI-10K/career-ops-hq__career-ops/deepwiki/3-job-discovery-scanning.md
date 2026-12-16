<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 3 Job Discovery & Scanning · fetched 2026-11-19 -->

# Job Discovery & Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SUPPORTED_JOB_BOARDS.md](docs/SUPPORTED_JOB_BOARDS.md)
- [modes/pipeline.md](modes/pipeline.md)
- [modes/scan.md](modes/scan.md)
- [providers/echojobs.mjs](providers/echojobs.mjs)
- [providers/gem.mjs](providers/gem.mjs)
- [providers/getonbrd.mjs](providers/getonbrd.mjs)
- [providers/glints.mjs](providers/glints.mjs)
- [providers/jobstreet.mjs](providers/jobstreet.mjs)
- [scan.mjs](scan.mjs)
- [templates/portals.example.yml](templates/portals.example.yml)
- [tests/pipeline-output-format-parity.test.mjs](tests/pipeline-output-format-parity.test.mjs)
- [tests/providers/echojobs.test.mjs](tests/providers/echojobs.test.mjs)
- [tests/providers/gem.test.mjs](tests/providers/gem.test.mjs)
- [tests/providers/getonbrd.test.mjs](tests/providers/getonbrd.test.mjs)
- [tests/providers/jobstreet.test.mjs](tests/providers/jobstreet.test.mjs)

</details>



The Job Discovery engine is a **zero-token** system designed to discover and ingest job postings without incurring LLM costs [`scan.mjs:4-21]()`. It coordinates a multi-layered discovery strategy that prioritizes structured data sources (APIs and local parsers) over expensive or noisy methods like browser automation and web search [`templates/portals.example.yml:4-8]`, [`modes/scan.md:5-7`]().

The overall workflow is orchestrated by `scan.mjs`, which loads plugin-based provider modules from `providers/` [`scan.mjs:4-15]()` and applies the [Keyword Filtering Engine](#35) via `title-keywords.mjs` to ensure only relevant postings reach the candidate's pipeline [`scan.mjs:66-71`]().

### Discovery Strategy (4 Levels)

The discovery engine follows a strict performance and cost hierarchy:

1. **Level 0: Local Parsers (Cheapest)** — Executable scripts defined in `portals.yml` that extract listings from static or SSR career pages without network overhead or agent inference [`modes/scan.md:35-52`]().
2. **Level 1: Direct Playwright (Primary Browser Fallback)** — Real-time browser navigation to `careers_url` for SPAs or pages lacking an explicit API [`modes/scan.md:112-118`]().
3. **Level 2: ATS APIs (Zero-Token)** — Direct integration with public unauthenticated JSON endpoints for systems like Greenhouse, Ashby, and Lever [`modes/scan.md:5-7`]().
4. **Level 3: WebSearch (Broad Discovery)** — Keyword queries using `site:` filters to discover new postings across boards [`templates/portals.example.yml:8`]().

**Discovery Flow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["portals.yml"]
        History["Scan History"]
        Inbox["Job Pipeline"]
    end

    subgraph "Code Entity Space"
        Scanner["scan.mjs"]
        Registry["providers/_registry.mjs"]
        HTTP["providers/_http.mjs"]
        HistoryFile["data/scan-history.tsv"]
        PipelineFile["data/pipeline.md"]
        
        subgraph "Providers"
            GH["greenhouse.mjs"]
            WD["workday.mjs"]
            Local["local-parser.mjs"]
        end
    end

    UserConfig --> Scanner
    Scanner --> Registry
    Registry --> GH
    Registry --> WD
    Registry --> Local
    
    GH & WD & Local --> HTTP
    Scanner --> HistoryFile
    Scanner --> PipelineFile
    
    HistoryFile -.-> History
    PipelineFile -.-> Inbox
```
**Sources:** [scan.mjs:4-15](), [scan.mjs:107-108](), [templates/portals.example.yml:1-22]()

---

## Child Pages

### 3.1 Portal Scanner (scan.mjs) & portals.yml
For details, see [Portal Scanner (scan.mjs) & portals.yml](#3.1). Deep dive into `scan.mjs` and `portals.yml` configuration (`tracked_companies`, `job_boards`), deduplication via `scan-history.tsv`, SimHash fingerprinting, and URL liveness validation via `--verify` [`scan.mjs:23-38]`, [`templates/portals.example.yml:17-22`]().
**Sources:** [scan.mjs:23-38](), [templates/portals.example.yml:17-22]()

### 3.2 Provider Modules
For details, see [Provider Modules](#3.2). Technical overview of the `providers/` architecture, the `Provider` interface (`_types.js`), the `_http.mjs` transport layer with SSRF/IP guards, and a tour of supported ATS and aggregator modules [`docs/SUPPORTED_JOB_BOARDS.md:3-26]`, [`providers/jobstreet.mjs:1-14`]().
**Sources:** [docs/SUPPORTED_JOB_BOARDS.md:3-26](), [providers/jobstreet.mjs:1-14]()

### 3.3 Reverse ATS Discovery & Specialized Scanners
For details, see [Reverse ATS Discovery & Specialized Scanners](#3.3). Covers board-wide traversal scripts like `scan-ats-full.mjs`, `discover-ats.mjs`, specialized scrapers (`scan-hn.mjs`, `scan-interamt.mjs`), and `dead-boards.mjs` portal health locking.
**Sources:** [scan.mjs:73-73]()

### 3.4 Liveness Checking
For details, see [Liveness Checking](#3.4). Explains the two-tier liveness verification system (`liveness-core.mjs`, `liveness-api.mjs`, `liveness-browser.mjs`) used to prune expired URLs from the pipeline before evaluation [`modes/pipeline.md:5-17`]().
**Sources:** [modes/pipeline.md:5-17]()

### 3.5 Keyword Filtering Engine
For details, see [Keyword Filtering Engine](#3.5). Details on `title-keywords.mjs`, Unicode boundary matching, location filter tiers (`always_allow`, `block`, `block_hard`), and trust validation logic [`templates/portals.example.yml:76-102`]().
**Sources:** [templates/portals.example.yml:76-102]()

---

### Data Lifecycle Diagram

This diagram shows the transition of a job URL from discovery execution to ingestion in the application pipeline.

**Job Data Lifecycle**
```mermaid
sequenceDiagram
    participant S as scan.mjs
    participant P as providers/*.mjs
    participant F as title-keywords.mjs
    participant H as data/scan-history.tsv
    participant L as data/pipeline.md
    participant T as data/applications.md

    S->>P: fetch(entry, ctx)
    P-->>S: List of {title, url, company}
    S->>F: buildTitleFilter() / buildLocationFilter()
    F-->>S: Filter Results
    S->>H: Check for URL existence
    H-->>S: Dedup status
    S->>L: appendToPipeline() (as Pending)
    Note over L,T: User runs /career-ops pipeline
    L->>T: add-entry.mjs (on evaluation)
```
**Sources:** [scan.mjs:10-15](), [scan.mjs:66-71](), [modes/pipeline.md:31-38]()

---

