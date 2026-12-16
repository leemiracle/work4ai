# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.html](index.html)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_sources.sh](scripts/fetch_sources.sh)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



`awesome-decomp-games` is an auto-generated, rated index of game decompilations, static recompilations, source ports, engine remakes, disassemblies, and browser ports [README.md:1-12](). The project aggregates upstream registries, normalizes and enriches repository metadata via the GitHub GraphQL API and external trackers, computes playability/completeness/activity/popularity scores, and automatically publishes both a client-side single-page application (`index.html`) and a synchronized Markdown catalog (`README.md`).

As of recent updates, the registry tracks thousands of projects covering a wide array of gaming platforms, keeping daily sync via automated workflows [README.md:1-12]().

Sources: [README.md:1-12](), [index.html:1-10]()

---

## Repository Layout & Core Architecture

The codebase is organized around a core data transformation pipeline that executes daily or on-demand via a master shell entrypoint [scripts/refresh:1-28](). The physical layout of the repository separates raw ingestion caches, enriched intermediate states, published JSON datasets, presentation layers, and verification binaries.

For detailed instructions on local setup, environment prerequisites (`gh`, `python3`, `requests`, `Pillow`), and GitHub Pages deployment settings (`.nojekyll`, raw directory handling), see [Repository Layout & Getting Started](#1.1).

### Diagram: System Pipeline & Code Entities
The following diagram maps the high-level operational stages of the project to their underlying script execution entries in `scripts/`.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Source Ingestion"] --> B["Collection & Enrichment"]
        B --> C["Scoring & Build"]
        C --> D["Media & Browser Check"]
        D --> E["Artifact Generation"]
    end

    subgraph CodeEntity["Code Entity Space"]
        SF["scripts/fetch_sources.sh\nscripts/fetch_quiver.py\nscripts/fetch_unbaked.py\nscripts/fetch_portsdr.py"] --> CL["scripts/collect.py\nscripts/enrich.py"]
        CL --> BL["scripts/build.py"]
        BL --> MC["scripts/media.py\nscripts/browser_media.py\nscripts/browser_check.py"]
        MC --> GN["scripts/gen_readme.py\nindex.html"]
    end

    A -.-> SF
    B -.-> CL
    C -.-> BL
    D -.-> MC
    E -.-> GN
```
Sources: [scripts/refresh:1-28](), [scripts/fetch_portsdr.py:1-37](), [scripts/fetch_unbaked.py:1-45](), [scripts/fetch_sources.sh:1-15]()

### Diagram: Repository File Layout
The directory structure establishes clear boundaries between raw inputs, generated outputs, and static assets.

```mermaid
graph TD
    Root["awesome-decomp-games/"] --> Data["data/\n- games.json\n- overrides.json\n- dropped.json\n- browser_status.json"]
    Root --> Scripts["scripts/\n- refresh\n- build.py\n- enrich.py\n- collect.py"]
    Root --> Screens["screenshots/\n- browser-*.jpg\n- owner-repo.jpg"]
    Root --> Assets["assets/\n- play-decomp-games.svg"]
    Root --> Html["index.html"]
    Root --> Readme["README.md"]
```
Sources: [README.md:1-8](), [index.html:1-10](), [scripts/refresh:1-28]()

---

## Sub-Topics and Child Pages

The architecture of `awesome-decomp-games` divides responsibilities across distinct operational modules. Because this is a parent overview page, detailed information for specific subsystems is delegated to child pages:

- **[Repository Layout & Getting Started](#1.1)**: Covers local pipeline execution prerequisites (`gh` CLI authentication, python dependencies `requests` and `Pillow`), the main orchestrator script `scripts/refresh`, `.gitignore` management for the `raw/` directory, and `.nojekyll` publishing configurations.
- **[Contributing & Curation Policy](#1.2)**: Details project submission workflows, inclusion criteria, star thresholds, automated drop rules, manual override configurations via `data/overrides.json`, and the strict Bring-Your-Own (BYO) asset and legal policies.

Sources: [scripts/refresh:1-28](), [index.html:14-14]()

---

# Page: Repository Layout & Getting Started

# Repository Layout & Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.nojekyll](.nojekyll)
- [LICENSE](LICENSE)
- [LICENSE-CODE](LICENSE-CODE)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



## Purpose & Scope
This page details how to run the `awesome-decomp-games` data processing and site generation pipeline locally. It covers required system and Python dependencies, the `scripts/refresh` [scripts/refresh:1-28]() entrypoint orchestration, transient directories managed by `.gitignore`, static hosting configuration via `.nojekyll`, and the project's dual-licensing model.

Sources: `scripts/refresh`, `.gitignore`, `.nojekyll`, `LICENSE`, `LICENSE-CODE`

---

## Prerequisites & Environment Setup
Before executing the local pipeline, ensure the following prerequisites are installed and configured on your host environment:

1. **GitHub CLI (`gh`)**: Must be installed and authenticated (`gh auth login`). The enrichment phase queries the GitHub GraphQL API using authenticated requests to bypass strict anonymous rate limits.
2. **Python 3 (`python3`)**: Required to execute all parsing, data-cleaning, scoring, and rendering scripts under the `scripts/` directory.
3. **Python Dependencies**:
   - `requests`: Used across fetchers and enrichers (e.g., `scripts/fetch_unbaked.py` [scripts/fetch_unbaked.py:8](), `scripts/fetch_portsdr.py` [scripts/fetch_portsdr.py:6]()) to query upstream APIs and HTML pages.
   - `Pillow`: Required by media processing scripts to manipulate, crop, and evaluate captured screenshots.

Sources: `scripts/refresh`, `scripts/fetch_unbaked.py`, `scripts/fetch_portsdr.py`

---

## Pipeline Entrypoint & Local Execution (`scripts/refresh`)
The core orchestrator for updating the dataset, checking browser playability, capturing media, and rebuilding documentation is `scripts/refresh` [scripts/refresh:1-28](). 

### Execution Flow
Invoking `scripts/refresh` sequentially triggers upstream ingestion, collection, enrichment, build grading, media acquisition, browser verification, and README generation.

```mermaid
graph TD
    subgraph "Execution Script"
        A["scripts/refresh"]
    end

    subgraph "Ingestion Stage"
        B["scripts/fetch_sources.sh"]
        C["scripts/fetch_quiver.py"]
        D["scripts/fetch_unbaked.py"]
        E["scripts/fetch_portsdr.py"]
    end

    subgraph "Processing Stage"
        F["scripts/collect.py"]
        G["scripts/enrich.py"]
        H["scripts/build.py"]
    end

    subgraph "Media & Verification Stage"
        I["scripts/media.py"]
        J["scripts/browser_check.py"]
        K["scripts/browser_media.py"]
    end

    subgraph "Presentation Stage"
        L["scripts/gen_readme.py"]
    end

    A --> B
    A --> C
    A --> D
    A --> E
    B --> F
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> H
    H --> L
```
*Diagram 1: Pipeline orchestration linking `scripts/refresh` to ingestion, collection, enrichment, build, and presentation components.*

Sources: `scripts/refresh`, `scripts/fetch_unbaked.py`, `scripts/fetch_portsdr.py`

### Usage Modes
- **Dry Run / Local Testing**: Run without arguments to regenerate all local data files and build artifacts without modifying git state:
  ```bash
  scripts/refresh
  ```
- **Automated Commit & Push**: Pass the `--commit` flag to automatically stage modified data files, generated READMEs, and screenshots, commit them with a dated message, and push to the remote repository [scripts/refresh:20-28]():
  ```bash
  scripts/refresh --commit
  ```

Sources: `scripts/refresh`

---

## Repository Layout, `.gitignore`, and Raw Directory
The repository houses raw scraped payloads, source code, data schemas, and presentation layers. Transient runtime files and intermediate caches are excluded from version control via `.gitignore` [.gitignore:1-6]().

```mermaid
graph TD
    subgraph "Version Controlled"
        ROOT["Repository Root"] --> SCRIPTS["scripts/"]
        ROOT --> DATA["data/ (games.json, overrides.json)"]
        ROOT --> SCREENSHOTS["screenshots/"]
        ROOT --> INDEX["index.html"]
        ROOT --> README["README.md"]
    end

    subgraph "Ignored (.gitignore)"
        ROOT --> RAW["raw/"]
        ROOT --> COLLECTED["data/collected.json"]
        ROOT --> ENRICHED["data/enriched.json"]
        ROOT --> CACHE[".cache/ & __pycache__/"]
    end
```
*Diagram 2: Directory layout mapping persistent tracked assets against ignored pipeline artifacts defined in `.gitignore`.*

Sources: `.gitignore`

### The `raw/` Directory
Files stored in `raw/` (such as `raw/unbaked.json` [scripts/fetch_unbaked.py:43]() and `raw/portsdr.json` [scripts/fetch_portsdr.py:35]()) represent raw API dumps and scraper outputs retrieved during the ingestion phase. These files are git-ignored because they are transiently overwritten on every refresh run. If an upstream fetch fails (e.g., network timeout), non-fatal fallback handling in `scripts/refresh` preserves existing raw files [scripts/refresh:8-10]().

Sources: `scripts/refresh`, `scripts/fetch_unbaked.py`, `scripts/fetch_portsdr.py`, `.gitignore`

---

## GitHub Pages Hosting & `.nojekyll`
The repository is published directly via GitHub Pages. To prevent GitHub's default Jekyll static site generator from ignoring files starting with underscores or processing custom client-side assets incorrectly, an empty `.nojekyll` file [.nojekyll:1-1]() is placed at the repository root. This ensures `index.html`, `games.json`, and all associated SVG/image assets are served verbatim without template processing.

Sources: `.nojekyll`

---

## Licensing
The repository employs a dual-licensing model to separate code contributions from data curation rights:

1. **Data & Content (`LICENSE`)**: Licensed under the **Creative Commons CC0 1.0 Universal (CC0)** public domain dedication [LICENSE:3-4](). This ensures that the curated indexes, metadata databases (`games.json`), and generated documentation can be freely reused, modified, and redistributed by the public without restriction.
2. **Source Code (`LICENSE-CODE`)**: Licensed under the **MIT License** [LICENSE-CODE:1-3](), covering all Python automation scripts under `scripts/`, client-side JavaScript logic in `index.html`, and repository tooling.

Sources: `LICENSE`, `LICENSE-CODE`

---

# Page: Contributing & Curation Policy

# Contributing & Curation Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [data/additions.json](data/additions.json)
- [data/overrides.json](data/overrides.json)

</details>



## Purpose and Scope
This document outlines the operational rules, submission workflows, inclusion thresholds, and curation policies governing `awesome-decomp-games`. The project enforces a strict separation between manual curation inputs (`data/additions.json`, `data/overrides.json`) and the auto-generated dataset (`data/games.json` and `README.md`) [CONTRIBUTING.md:1-4](). Direct edits to generated outputs are prohibited; all curation must flow through structured JSON manifests processed by the automation pipeline [CONTRIBUTING.md:1-4]().

Sources: `CONTRIBUTING.md:1-4`, `data/additions.json:1-10`

---

## Entry Submission Workflow & `data/additions.json`
New entries are contributed by submitting a Pull Request that appends a JSON object to `data/additions.json` [CONTRIBUTING.md:5-10](). Each submission must declare specific metadata fields that guide categorization, enrichment, and rendering.

```json
{
  "title": "Quiver Launcher",
  "url": "https://github.com/tgeorgiadis/quiver-launcher",
  "info_url": "https://quiverlauncher.com",
  "platform": "PC",
  "type": "tool",
  "source": "quiver",
  "description": "MIT-licensed launcher (Windows/macOS/Linux/Android) that installs and updates upstream releases."
}
```

The `type` field acts as a classification hint for downstream scripts, accepting values such as `decomp`, `recomp`, `port`, `remake`, `browser`, or `tool` [CONTRIBUTING.md:12](). 

```mermaid
graph TD
    UserPR["UserPR"] --> AdditionsJson["data/additions.json"]
    AdditionsJson --> CollectPy["collect.py"]
    CollectPy --> EnrichedJson["data/enriched.json"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Submission processing pipeline from additions to enrichment.*

Sources: `CONTRIBUTING.md:5-13`, `data/additions.json:70-77`

---

## Inclusion Thresholds and Quality Standards
To be accepted into the index, projects must satisfy specific technical and domain criteria:
- **Project Scope**: Must be a decompilation, disassembly, static recompilation, source port, engine reimplementation/remake, or browser port of a commercially released game or a notable freeware title [CONTRIBUTING.md:14-15]().
- **Source Availability**: Public source code or a dedicated project/launch page must be accessible [CONTRIBUTING.md:16]().
- **Exclusions**: Standard mods, ROM hacks, and fan games are generally rejected unless they constitute significant engine-level projects (such as `libsm64` mashups) [CONTRIBUTING.md:17]().
- **AI-Generated Flagging**: Projects flagged by upstream discovery lists as AI-generated receive an `ai_flag: true` attribute and are badged accordingly [CONTRIBUTING.md:17](), [data/additions.json:36-36]().

Sources: `CONTRIBUTING.md:14-18`, `data/additions.json:30-38`

---

## Manual Overrides and Exclusions (`data/overrides.json`)
The `data/overrides.json` file serves as the administrative control plane for correcting automated pipeline classification errors, dropping false positives, and enforcing canonical metadata [data/overrides.json:1-184]().

It contains two primary keys:
1. `exclude`: An array of repository URLs or deployment endpoints that must be filtered out during the build stage [data/overrides.json:2-80]().
2. `set`: A dictionary mapping URLs to metadata overrides (e.g., forcing `type`, `platform`, `title`, or `game_key`) [data/overrides.json:81-184]().

```mermaid
graph TD
    OverridesJson["data/overrides.json"] --> ExcludeList["exclude[]"]
    OverridesJson --> SetDict["set{}"]
    ExcludeList --> BuildPy["scripts/build.py"]
    SetDict --> BuildPy
    BuildPy --> GamesJson["data/games.json"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Override application during dataset compilation.*

Sources: `data/overrides.json:1-184`, `CONTRIBUTING.md:23-29`

---

## Legal Policy, BYO-Asset Policy, and Rights Holders
`awesome-decomp-games` enforces a strict **Bring-Your-Own (BYO) Asset** policy:
- **No ROMs or ISOs**: The repository and its dataset will never host, link to, or distribute proprietary ROMs, ISOs, BIOS files, or extracted game assets [CONTRIBUTING.md:19-20]().
- **Clean Room Implementations**: Listed repositories must provide only engine code, patches, or compiler toolchains; users must supply their legally acquired retail media [CONTRIBUTING.md:21]().
- **Takedown Requests**: Rights holders seeking removal of an entry can open a GitHub issue; valid requests are processed immediately by adding the target URL to `data/overrides.json`'s `exclude` list [CONTRIBUTING.md:38-39](), [data/overrides.json:2-80]().

Sources: `CONTRIBUTING.md:19-22`, `CONTRIBUTING.md:38-40`, `data/overrides.json:2-80`

---

# Page: Data Pipeline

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

# Page: Source Ingestion

# Source Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/source_tags.json](data/source_tags.json)
- [index.html](index.html)
- [screenshots/browser-call-of-duty-black-ops-zombies.jpg](screenshots/browser-call-of-duty-black-ops-zombies.jpg)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_quiver.py](scripts/fetch_quiver.py)
- [scripts/fetch_sources.sh](scripts/fetch_sources.sh)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



The source ingestion stage forms the foundation of the `awesome-decomp-games` data pipeline. Orchestrated via entrypoints like `scripts/refresh` [scripts/refresh:7-10](), this phase pulls raw datasets, community markdown lists, API endpoints, and scraped web portals into the local, uncommitted `raw/` directory. These raw payloads are subsequently read, normalized, and unified during the collection and enrichment phases.

---

## 1. Static and Community Source Ingestion (`fetch_sources.sh`)

The shell script `scripts/fetch_sources.sh` [scripts/fetch_sources.sh:1-15]() downloads a curated set of community-maintained decompilation markdown registries and web-based static indexes using `gh api` and `curl`.

### Implementation Details
- **GitHub README Fetcher (`raw()`)**: Uses `gh api` with the `application/vnd.github.raw` accept header to pull repository README markdown files directly into temporary files before moving them to their target destinations [scripts/fetch_sources.sh:6]().
- **HTTP Fetcher (`get()`)**: Uses `curl` with a custom user-agent (`Mozilla/5.0 awesome-decomp-games-refresh`) and timeouts to pull JSON and HTML endpoints [scripts/fetch_sources.sh:7]().

Target files downloaded to `raw/`:
- `samidy.md`: `SamidyFR/Game-Decompilations` [scripts/fetch_sources.sh:8]()
- `charlotte.md`: `CharlotteCross1998/awesome-game-decompilations` [scripts/fetch_sources.sh:9]()
- `blueinterlude.md`: `BlueInterlude/awesome-recompilations` [scripts/fetch_sources.sh:10]()
- `remakes.md`: `radek-sprta/awesome-game-remakes` [scripts/fetch_sources.sh:11]()
- `decompdev.json`: `https://decomp.dev/projects.json` [scripts/fetch_sources.sh:12]()
- `recompiledgames.html`: `https://recompiledgames.com/` [scripts/fetch_sources.sh:13]()
- `recompfyi.html`: `https://recomp.fyi/` [scripts/fetch_sources.sh:14]()

Sources: `scripts/fetch_sources.sh:1-15`

---

## 2. API Catalogs and Web Scrapers (`fetch_quiver.py`, `fetch_unbaked.py`, `fetch_portsdr.py`)

In addition to static lists, dynamic registries and portals are queried via dedicated Python ingestion scripts.

### Quiver Launcher Catalog (`fetch_quiver.py`)
`scripts/fetch_quiver.py` [scripts/fetch_quiver.py:1-32]() consumes the cursor-paginated public Quiver Launcher API (`https://api.quiverlauncher.com/api/v1`) [scripts/fetch_quiver.py:4-17]().
- **Filtering**: Reads `data/overrides.json` for the `quiver_exclude` key to skip emulators, general engines, tools, or legally questionable ports [scripts/fetch_quiver.py:10-11]().
- **Detail Walk**: Walks `/apps` to collect slugs, then queries `/apps/{slug}` to extract GitHub repository URLs (`p["repository"]`) [scripts/fetch_quiver.py:13-28]().
- **Output**: Writes the validated array of entries to `raw/quiver.json` [scripts/fetch_quiver.py:30]().

Sources: `scripts/fetch_quiver.py:1-32`

### Unbaked Registry (`fetch_unbaked.py`)
`scripts/fetch_unbaked.py` [scripts/fetch_unbaked.py:1-45]() interacts with the public `unbaked.games` API (`https://unbaked.games/api`) [scripts/fetch_unbaked.py:10]().
- **Initial Scan**: Fetches `/api/games.json` and filters for games with public code, $\ge 10$ stars, valid categorization methods, and exclusion checks from `overrides.json` (`unbaked_exclude`) [scripts/fetch_unbaked.py:16-21]().
- **Project Validation**: Queries `/api/games/{slug}.json`, verifying that project URLs map to GitHub repositories and rejecting general tools, covers-games entries, unvetted items, and archived repositories [scripts/fetch_unbaked.py:25-31]().
- **Exclusion Filters**: Drops projects matching regular expressions for emulators, launchers, toolkits, and ROM hacks (`BAD` regex pattern) [scripts/fetch_unbaked.py:14]().
- **Output**: Writes filtered projects to `raw/unbaked.json` [scripts/fetch_unbaked.py:43]().

Sources: `scripts/fetch_unbaked.py:1-45`

### PortsDR Scraper (`fetch_portsdr.py`)
`scripts/fetch_portsdr.py` [scripts/fetch_portsdr.py:1-37]() scrapes port cards directly from the `portsdr.com` homepage without relying on an official API [scripts/fetch_portsdr.py:2]().
- **DOM Parsing**: Uses regular expressions to extract `<article class="port-card">` elements, parsing data attributes (`data-platforms`, `data-original-platform`, `data-ai-assisted`, `data-updated-at`) and inner HTML text [scripts/fetch_portsdr.py:16-25]().
- **URL Normalization**: The `norm()` helper function matches and normalizes GitHub URLs to the canonical format `https://github.com/owner/repo` while stripping `.git` suffixes [scripts/fetch_portsdr.py:10-12]().
- **Deduplication**: Drops non-GitHub links, release-tag duplicates, launchers, and Android-only ports when a desktop card for the same game already exists [scripts/fetch_portsdr.py:26-33]().
- **Output**: Serializes the resulting list of cards to `raw/portsdr.json` [scripts/fetch_portsdr.py:35]().

Sources: `scripts/fetch_portsdr.py:1-37`

---

## 3. Data Ingestion Architecture & Flow

The following diagrams illustrate how upstream external sources flow through ingestion scripts into the local `raw/` directory, bridging natural language descriptions of the pipeline to concrete code entities.

```mermaid
graph TD
    subgraph "External Upstreams"
        GH_MARKDOWN["Community Markdown Repos"]
        DECOMP_API["decomp.dev JSON API"]
        QUIVER_API["Quiver Launcher API"]
        UNBAKED_API["unbaked.games Registry"]
        PORTSDR_WEB["portsdr.com Homepage"]
    end

    subgraph "Ingestion Scripts"
        FETCH_SH["scripts/fetch_sources.sh"]
        FETCH_Q["scripts/fetch_quiver.py"]
        FETCH_U["scripts/fetch_unbaked.py"]
        FETCH_P["scripts/fetch_portsdr.py"]
    end

    subgraph "Local Raw Store"
        RAW_DIR["raw/ Directory"]
    end

    GH_MARKDOWN -->|raw() curl| FETCH_SH
    DECOMP_API -->|get() curl| FETCH_SH
    QUIVER_API -->|requests.get| FETCH_Q
    UNBAKED_API -->|requests.get| FETCH_U
    PORTSDR_WEB -->|requests.get scraping| FETCH_P

    FETCH_SH -->|samidy.md charlotte.md decompdev.json| RAW_DIR
    FETCH_Q -->|quiver.json| RAW_DIR
    FETCH_U -->|unbaked.json| RAW_DIR
    FETCH_P -->|portsdr.json| RAW_DIR
```

Sources: `scripts/fetch_sources.sh:1-15`, `scripts/fetch_quiver.py:1-32`, `scripts/fetch_unbaked.py:1-45`, `scripts/fetch_portsdr.py:1-37`

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Execution Entrypoint"
        REFRESH["scripts/refresh"]
    end

    subgraph "Python Modules & Shell Routines"
        F_SH["fetch_sources.sh"]
        F_QUIV["fetch_quiver.py:main()"]
        F_UNB["fetch_unbaked.py:main()"]
        F_PORT["fetch_portsdr.py:main()"]
    end

    subgraph "Output Files in raw/"
        R_MD["samidy.md & charlotte.md"]
        R_JSON["decompdev.json"]
        R_QJSON["quiver.json"]
        R_UJSON["unbaked.json"]
        R_PJSON["portsdr.json"]
    end

    REFRESH -->|sources step| F_SH
    REFRESH -->|quiver fetch| F_QUIV
    REFRESH -->|unbaked fetch| F_UNB
    REFRESH -->|portsdr fetch| F_PORT

    F_SH --> R_MD
    F_SH --> R_JSON
    F_QUIV --> R_QJSON
    F_UNB --> R_UJSON
    F_PORT --> R_PJSON
```

Sources: `scripts/refresh:7-10`, `scripts/fetch_sources.sh:1-15`, `scripts/fetch_quiver.py:1-32`, `scripts/fetch_unbaked.py:1-45`, `scripts/fetch_portsdr.py:1-37`

---

# Page: Collection & Enrichment

# Collection & Enrichment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/refresh.yml](.github/workflows/refresh.yml)
- [scripts/collect.py](scripts/collect.py)
- [scripts/enrich.py](scripts/enrich.py)

</details>



## Purpose & Scope
This page details the implementation of the second stage of the data pipeline: collection and enrichment. Orchestrated by `scripts/collect.py` and `scripts/enrich.py`, this phase ingests heterogeneous raw files from the `raw/` directory (Markdown lists, JSON exports, and HTML pages), normalizes metadata, deduplicates projects by URL key, queries the GitHub GraphQL API for repository metrics, pulls progress metrics from `decomp.dev`, and performs concurrent HTTP link validation [scripts/collect.py:1-4](), [scripts/enrich.py:1-4](). The resulting dataset is written to `data/enriched.json` for subsequent classification, rating, and building [scripts/enrich.py:2]().

Sources: [scripts/collect.py:1-4](), [scripts/enrich.py:1-4]()

---

## Pipeline Stage Overview
The collection and enrichment phase bridges raw, unstructured inputs from multiple upstream aggregators into a structured, validated intermediate data store (`data/enriched.json`).

```mermaid
graph TD
    subgraph "Natural Language & External Sources"
        RawFiles["Raw Files (raw/*.md, raw/*.json, raw/*.html)"]
        DecompDev["decomp.dev API"]
        GitHubAPI["GitHub GraphQL API"]
    end

    subgraph "Code Entity Space"
        Collect["scripts/collect.py"]
        ParseMD["parse_md()"]
        AddFunc["add()"]
        CollectedJSON["data/collected.json"]
        Enrich["scripts/enrich.py"]
        FetchGH["fetch_github()"]
        GQL["gql()"]
        CheckURL["check_url()"]
        EnrichedJSON["data/enriched.json"]
    end

    RawFiles --> Collect
    Collect --> ParseMD
    Collect --> AddFunc
    ParseMD --> CollectedJSON
    AddFunc --> CollectedJSON
    DecompDev --> Collect
    
    CollectedJSON --> Enrich
    Enrich --> FetchGH
    FetchGH --> GQL
    GQL --> GitHubAPI
    Enrich --> CheckURL
    CheckURL --> EnrichedJSON
    FetchGH --> EnrichedJSON
```
*Figure 1: Pipeline flow bridging external sources to `data/enriched.json` via `collect.py` and `enrich.py`.*

Sources: [scripts/collect.py:70-88](), [scripts/enrich.py:18-54]()

---

## Normalization & Deduplication (`scripts/collect.py`)
`scripts/collect.py` reads raw source lists and converts them into standardized JSON records. It relies on deterministic normalization functions to clean titles, unify platform strings, and key URLs for robust deduplication.

### Key Normalization Utilities
- **Platform Normalization (`norm_plat`)**: Maps variant platform strings (e.g., `"gc"`, `"nintendo gamecube"`, `"gcn"`) to canonical display strings using the `PLAT` lookup dictionary [scripts/collect.py:8-28]().
- **URL Keying (`url_key`)**: Normalizes project URLs by stripping trailing slashes, unquoting percent-encoded sequences, removing schemes (`http://`, `https://`), dropping `www.` subdomains, removing `.git` suffixes, and stripping URL fragments [scripts/collect.py:30-35]().
- **Title Cleaning (`clean_title`)**: Unescapes HTML entities, strips warning emojis (`⚠️`), removes markdown emphasis stars, and normalizes whitespaces [scripts/collect.py:37-40]().
- **Game Key Generation (`game_key`)**: Normalizes game titles for fuzzy matching and identification by lowercasing, stripping platform/type parentheticals, replacing accents, and removing non-alphanumeric characters [scripts/collect.py:42-47]().

```python
# Core deduplication helper in scripts/collect.py
def url_key(u):
    u = unquote(u.strip()).rstrip("/")
    u = re.sub(r"^https?://(www\.)?", "", u, flags=re.I)
    u = re.sub(r"\.git$", "", u)
    u = re.sub(r"#.*$", "", u)
    return u.lower()
```

Sources: [scripts/collect.py:8-48]()

---

## Source-Specific Parsing Strategies
The collection script implements distinct parsers for each file type present in the `raw/` directory:

1. **Markdown Lists (`parse_md`)**: Parses standard Markdown link lists (`- [Title](URL) - Description`), extracting platforms from section headings when `plat_from_section=True`, detecting AI flags (`⚠`), and assigning hints [scripts/collect.py:68-88]().
2. **JSON Sources (`decompdev.json`)**: Ingests project data from `decomp.dev`, recording matched code percentage, matched functions percentage, and constructing `decompdev_url` links [scripts/collect.py:116-122]().
3. **HTML Sources (`recompiledgames.html`)**: Extracts browser ports using regex extraction of `data-*` attributes from list elements [scripts/collect.py:123-133]().

```mermaid
graph TD
    subgraph "Parser Implementations in collect.py"
        MD["parse_md() (samidy.md, charlotte.md, remakes.md)"]
        BL["blueinterlude.md Parser"]
        DD["decompdev.json Ingestion"]
        RH["recompiledgames.html Parser"]
    end

    subgraph "Record Management"
        Add["add(src, title, url, platform, hint, desc, extra)"]
        Records["records dict (keyed by url_key)"]
    end

    MD --> Add
    BL --> Add
    DD --> Add
    RH --> Add
    Add --> Records
```
*Parser routing and record accumulation flow.*

Sources: [scripts/collect.py:70-133]()

---

## GitHub GraphQL Enrichment (`scripts/enrich.py`)
Once `data/collected.json` is generated, `scripts/enrich.py` identifies GitHub repository URLs, extracts owner and repository names using the regular expression `GH`, and queries the GitHub GraphQL API in parallel batches [scripts/enrich.py:8-16, 48-54]().

### GraphQL Query Structure
The GraphQL query fetches comprehensive repository metadata required for scoring and status evaluation:

```graphql
query {
  r0: repository(owner: "SubmitGame", name: "awesome-decomp-games"){
    nameWithOwner url stargazerCount forkCount isArchived isFork isDisabled pushedAt description homepageUrl
    openGraphImageUrl usesCustomOpenGraphImage licenseInfo{spdxId}
    repositoryTopics(first:10){nodes{topic{name}}}
    latestRelease{tagName publishedAt url}
    releases{totalCount}
    defaultBranchRef{target{... on Commit{committedDate}}}
  }
  rateLimit{remaining}
}
```

### Execution Flow & Resiliency
- **Batching & Thread Pools**: Repositories are processed in chunks of 30 using `concurrent.futures.ThreadPoolExecutor` [scripts/enrich.py:48-54]().
- **Bisecting Retry (`_fetch`)**: If a batch query fails entirely, `_fetch` recursively bisects the chunk to isolate and bypass malformed or problematic queries [scripts/enrich.py:38-47]().
- **Rate-Limit Handling**: If rate limits are encountered (`rate limit` in error output), the script sleeps for 60 seconds before retrying [scripts/enrich.py:28]().

```mermaid
graph TD
    subgraph "GitHub Enrichment Entity Flow"
        CollectedJSON["data/collected.json"] --> MatchGH["GH = re.compile(...)"]
        MatchGH --> FetchGH["fetch_github()"]
        FetchGH --> Chunk["Chunk batch (size 30)"]
        Chunk --> GQLCall["_query() via gh api graphql"]
        GQLCall --> Bisect["_fetch() bisect on error"]
        GQLCall --> GHAPI["GitHub GraphQL API"]
        GHAPI --> EnrichRecord["Populate r['github'] metadata"]
        EnrichRecord --> EnrichedJSON["data/enriched.json"]
    end
```
*Figure 2: GitHub GraphQL query batching and enrichment pipeline.*

Sources: [scripts/enrich.py:8-54, 88-103]()

---

## Concurrent HTTP Link Verification
For non-GitHub URLs (such as project homepages, web ports, and `decomp.dev` links), `scripts/enrich.py` performs concurrent HTTP status checks using `requests` [scripts/enrich.py:58-74, 112-114]().

### Link Checking Mechanics (`check_url`)
- **HEAD with GET Fallback**: The script first attempts a `HEAD` request with a standard User-Agent. If blocked or returning error codes (403, 405, 400, 404, 429, 501, or $\ge 500$), it falls back to a streaming `GET` request using a browser-like User-Agent (`BROWSER_UA`) [scripts/enrich.py:56-74]().
- **HTTPS Upgrade**: If a plain `http://` URL fails or returns an error status, the script automatically tests an upgraded `https://` equivalent [scripts/enrich.py:61-64]().
- **Concurrency**: Link verification across all extracted URLs is executed concurrently using a `ThreadPoolExecutor` with 24 workers [scripts/enrich.py:113-114]().

Sources: [scripts/enrich.py:56-124]()

---

# Page: Build, Classification & Rating

# Build, Classification & Rating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dropped.json](data/dropped.json)
- [data/games.json](data/games.json)
- [scripts/build.py](scripts/build.py)

</details>



## Purpose & Scope
This section covers the final stage of the data processing pipeline implemented in `scripts/build.py`. The build script takes enriched project data from `data/enriched.json`, integrates media metadata (`data/media.json`) and manual curation inputs (`data/overrides.json`), applies classification logic, computes playability/completeness/activity/popularity ratings, filters out dead or disqualified links, and writes the published dataset to `data/games.json`.

As this is a parent page, it provides a high-level architectural overview. For deep technical details, refer to the child pages:
- For taxonomy definitions, platform inference rules, and the weighted score formula, see [Scoring Model & Topic Taxonomy](#2.3.1).
- For rejection criteria, star thresholds, and audit logs, see [Exclusion & Drop Logic](#2.3.2).

---

## Build Pipeline Architecture

The build pipeline orchestrates data transformation from raw scraped attributes into a normalized, scored game entry. It reads enriched repository states and cross-references them against local overrides and browser health statuses before generating the final JSON artifact consumed by the frontend and README generator.

```mermaid
graph TD
  subgraph "Code Entity Space"
    E["data/enriched.json"] --> S["scripts/build.py"]
    M["data/media.json"] --> S
    O["data/overrides.json"] --> S
    BS["data/browser_status.json"] --> S
    S --> |"classify()"| C["Topic Assignment"]
    S --> |"rate()"| R["Rating & Scoring"]
    S --> |"Filter / Dedup"| D["data/dropped.json"]
    S --> OUT["data/games.json"]
  end
```
*Figure 1: Data flow and transformation stages within `scripts/build.py`.*

Sources: `scripts/build.py:1-114`, `data/games.json:1-172`

---

## Classification & Topic Assignment

Every candidate entry is categorized into one of several predefined topic groups using `scripts/build.py`'s `classify()` function [scripts/build.py:30-44] and the `TOPICS` registry [scripts/build.py:11-19]. 

Platforms are inferred via regular expression matching rules defined in `PLAT_GUESS` [scripts/build.py:23-28], scanning repository descriptions, titles, and URLs for target console or system keywords (e.g., N64, GameCube, PS2, Windows).

For a complete breakdown of topic structures, mod groups, and platform detection patterns, see [Scoring Model & Topic Taxonomy](#2.3.1).

Sources: `scripts/build.py:11-44`

---

## Rating & Scoring Model

Once classified, entries are passed through the `rate()` function [scripts/build.py:51-92], which evaluates four distinct axes on a 1-to-5 scale:
1. **Playability**: Can an end user run the project right now?
2. **Completeness**: How close is the project to 100% matching/functional status?
3. **Activity**: Recency of commits and release velocity.
4. **Popularity**: GitHub star counts, release frequency, and ecosystem footprint.

```mermaid
graph LR
  subgraph "scripts/build.py:rate()"
    E[Enriched Entry] --> PL["playability (35%)"]
    E --> CP["completeness (25%)"]
    E --> AC["activity (20%)"]
    E --> PO["popularity (20%)"]
    PL --> SC["Composite score = 0.35*play + 0.25*comp + 0.2*act + 0.2*pop"]
    CP --> SC
    AC --> SC
    PO --> SC
    SC --> |"ai_flag penalty (-0.2)"| FN[Final Score]
  end
```
*Figure 2: Weight distribution and calculation path of the composite score in `rate()`.*

For a comprehensive explanation of rating algorithms, thresholds, and weighting formulas, see [Scoring Model & Topic Taxonomy](#2.3.1).

Sources: `scripts/build.py:51-92`

---

## Filtering, Deduplication & Exclusion Logic

Before an entry is added to `data/games.json`, `scripts/build.py` subjects it to strict validation criteria [scripts/build.py:94-114]:
- **Link Validation**: HTTP status codes are checked. Dead links (status $\ge 400$) are discarded unless protected by bot-mitigation (e.g., 403/429) or explicitly whitelisted via `overrides.json` [scripts/build.py:105-110].
- **Star Thresholds & Source Restrictions**: Entries sourced solely from specific platform catalogs (such as `quiver`, `unbaked`, or `portsdr`) must clear predefined star minimums or risk exclusion [data/dropped.json:1-224].
- **Drop Auditing**: Excluded items are logged into `data/dropped.json` alongside rejection reasons such as `"quiver-only, <100 stars"` or `"dead link"` [data/dropped.json:1-224].

For details on exclusion rules, star cutoffs, and audit logging, see [Exclusion & Drop Logic](#2.3.2).

Sources: `data/dropped.json:1-224`, `scripts/build.py:94-114`

---

# Page: Scoring Model & Topic Taxonomy

# Scoring Model & Topic Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build.py](scripts/build.py)

</details>



## Purpose and Scope
This page provides a comprehensive technical breakdown of how entries in `awesome-decomp-games` are categorized, classified, and scored. It details the topic taxonomy (`TOPICS`), mod grouping structures (`MOD_GROUPS`), heuristic platform inference (`PLAT_GUESS`), and the multi-axis weighted scoring formula implemented in `scripts/build.py`.

---

## 1. Topic Taxonomy (`TOPICS`)

The codebase organizes repositories and projects into distinct categorical buckets defined in the `TOPICS` dictionary. Each topic contains a canonical slug key, a human-readable title, and a descriptive summary.

| Slug Key | Title | Description |
| :--- | :--- | :--- |
| `static-recomp` | Static recompilations | Console/PC binaries statically recompiled to native code (`N64Recomp`, `XenonRecomp`, `ReXGlue`, `ps1`/`ps2` recomp, etc.) [scripts/build.py:12-12]() |
| `source-port` | Source ports | Native PC/handheld ports built on top of a decompilation or released source code [scripts/build.py:13-13]() |
| `engine-remake` | Engine remakes & reimplementations | Clean-room or reverse-engineered reimplementations of a game's engine; usually need original assets [scripts/build.py:14-14]() |
| `browser-port` | Browser ports | Games that run in a browser tab (WebAssembly / JS ports) [scripts/build.py:15-15]() |
| `decompilation` | Decompilations | Source-code reconstructions (matching or functional) of the original game binary [scripts/build.py:16-16]() |
| `disassembly` | Disassemblies | Annotated assembly that rebuilds the original ROM, mostly 8/16-bit games [scripts/build.py:17-17]() |
| `tool` | Tools & launchers | Recompilers, launchers, and helpers around these projects [scripts/build.py:18-18]() |

The rendering and sorting order is strictly maintained by the `ORDER` array, which converts the keys of `TOPICS` into an ordered list [scripts/build.py:20-20]().

### Classification Engine (`classify`)
The function `classify(r, text, tu)` determines an entry's topic using repository metadata hints, search strings, and regular expression matching against the combined text blob `tu` and project description `text` [scripts/build.py:30-44]().

```mermaid
graph TD
    Input["Project Data & Hints"] --> CheckHints{"Check Hints / Tags"}
    CheckHints -->|mod| Mod["mod"]
    CheckHints -->|tool| Tool["tool"]
    CheckHints -->|browser| Browser["browser-port"]
    CheckHints -->|Other| RegExMatch["Regex Analysis classify()"]
    
    RegExMatch -->|recomp| StaticRecomp["static-recomp"]
    RegExMatch -->|wasm/emscripten| BrowserPort["browser-port"]
    RegExMatch -->|port/pc-port| SourcePort["source-port"]
    RegExMatch -->|remake/re-implement| EngineRemake["engine-remake"]
    RegExMatch -->|disassembl| Disassembly["disassembly"]
    RegExMatch -->|decomp| Decompilation["decompilation"]
```
*Figure 1: Mapping natural language hints and metadata to topic code entities via `classify()`.*

Sources: `[scripts/build.py:11-44]()`

---

## 2. Mod Groups (`MOD_GROUPS`)

Beyond primary topics, projects identified as modifications or community mashups are clustered into specific mod groups using the `MOD_GROUPS` collection [scripts/build.py:21-21]():

* `libsm64 / SM64 decomp`
* `Doom ports`
* `Rust rewrites`
* `Other mods & mashups`

These groups allow the presentation layer and README generator to segregate total conversion projects, engine mods, and alternative language rewrites from standard standalone engine ports.

Sources: `[scripts/build.py:21-21]()`

---

## 3. Platform Inference (`PLAT_GUESS`)

To automatically associate projects with their original target hardware platforms without manual tagging, `scripts/build.py` evaluates strings against `PLAT_GUESS`, an ordered list of regular expression tuples [scripts/build.py:23-28]().

| Target Platform | Regex Patterns (`PLAT_GUESS`) |
| :--- | :--- |
| `N64` | `\bn64\b|nintendo ?64|majora|ocarina` [scripts/build.py:23-23]() |
| `GameCube` | `gamecube|\bgcn?\b|dolphin` [scripts/build.py:23-23]() |
| `Wii U` | `\bwii ?u\b` [scripts/build.py:24-24]() |
| `Wii` | `\bwii\b` [scripts/build.py:24-24]() |
| `3DS` | `\b3ds\b` [scripts/build.py:24-24]() |
| `DS` | `\bnds\b|nintendo ds` [scripts/build.py:24-24]() |
| `GBA` | `\bgba\b` [scripts/build.py:24-24]() |
| `Game Boy Color` | `\bgbc\b` [scripts/build.py:25-25]() |
| `SNES` | `\bsnes\b` [scripts/build.py:25-25]() |
| `NES` | `\bnes\b|famicom` [scripts/build.py:25-25]() |
| `PS2` | `\bps2\b|playstation ?2` [scripts/build.py:25-25]() |
| `PS1` | `\bps1\b|\bpsx\b|playstation ?1?\b` [scripts/build.py:26-26]() |
| `PS3` | `\bps3\b` [scripts/build.py:26-26]() |
| `PSP` | `\bpsp\b` [scripts/build.py:26-26]() |
| `Xbox 360` | `xbox ?360|\bx360\b|xenon` [scripts/build.py:26-26]() |
| `Xbox` | `\bxbox\b` [scripts/build.py:27-27]() |
| `Switch` | `switch` [scripts/build.py:27-27]() |
| `Dreamcast` | `dreamcast` [scripts/build.py:27-27]() |
| `Saturn` | `saturn` [scripts/build.py:27-27]() |
| `Genesis` | `genesis|mega ?drive` [scripts/build.py:27-27]() |
| `DOS` | `\bdos\b` [scripts/build.py:28-28]() |
| `Mobile` | `android|\bios\b|mobile|j2me` [scripts/build.py:28-28]() |
| `PC` | `windows|\bpc\b|win32|directx` [scripts/build.py:28-28]() |

Sources: `[scripts/build.py:23-28]()`

---

## 4. Weighted Score Formula (`rate`)

The function `rate(e)` computes four separate rating axes on a 1-to-5 integer scale, which are then aggregated into a single floating-point score [scripts/build.py:51-92]().

### Rating Axes
1. **Activity (`act`)**: Evaluated via commit age (`last_commit`) calculated through `years_since()` or archival status (`archived`) [scripts/build.py:46-57]().
2. **Popularity (`pop`)**: Scaled against total GitHub star counts (`stars`), with adjustments for browser ports lacking direct code repositories [scripts/build.py:58-60]().
3. **Completeness (`comp`)**: Derived from parsed progress percentages (`progress`), release presence, star thresholds, and keyword heuristics checking for work-in-progress indicators [scripts/build.py:62-73]().
4. **Playability (`play`)**: Evaluates whether an end user can actively run the project based on topic type, build artifacts, release counts, and browser validation status [scripts/build.py:74-89]().

### Final Score Computation
The final score is calculated as a weighted sum of the four axes, applying a minor penalty if an AI flag is present (`ai_flag`) [scripts/build.py:90-91]():

$$\text{score} = \text{round}(0.35 \cdot \text{play} + 0.25 \cdot \text{comp} + 0.2 \cdot \text{act} + 0.2 \cdot \text{pop}, 2)$$

```mermaid
graph TD
    RawEntity["Enriched Game Record e"] --> EvalPlay["playability play (35%)"]
    RawEntity --> EvalComp["completeness comp (25%)"]
    RawEntity --> EvalAct["activity act (20%)"]
    RawEntity --> EvalPop["popularity pop (20%)"]

    EvalPlay --> WeightedSum["score = 0.35*play + 0.25*comp + 0.2*act + 0.2*pop"]
    EvalComp --> WeightedSum
    EvalAct --> WeightedSum
    EvalPop --> WeightedSum

    WeightedSum --> CheckAI{"e.get('ai_flag')?"}
    CheckAI -->|Yes| SubAI["score = score - 0.2"]
    CheckAI -->|No| FinalScore["Final Float Score"]
    SubAI --> FinalScore
```
*Figure 2: Data flow and calculation of rating axes and final score within `rate()`.*

Sources: `[scripts/build.py:46-92]()`

---

# Page: Exclusion & Drop Logic

# Exclusion & Drop Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dropped.json](data/dropped.json)
- [data/overrides.json](data/overrides.json)

</details>



## Purpose and Scope

The exclusion and drop logic subsystem of `awesome-decomp-games` is responsible for filtering out low-quality entries, forks, dead links, and repositories that fail to meet source-specific popularity thresholds. Executed during the build phase [2.3](), this subsystem ensures that only active, legitimate, and substantial decompilations, static recompilations, source ports, and browser ports make it into the final published dataset (`data/games.json`) while maintaining a comprehensive audit log (`data/dropped.json`) of all rejected candidates.

Sources: `data/dropped.json:1-224`(), `data/overrides.json:1-80`()

---

## Rejection Criteria & Source-Specific Star Thresholds

The pipeline applies strict, tiered filtering rules depending on where an entry was ingested from (e.g., automated discovery sources like Quiver, Unbaked, PortsDR, or `recomp.fyi`). Entries failing these conditions are immediately pruned from the active candidate pool and appended to the drop ledger with a specific reason string.

The primary rejection vectors include:
1. **Source-Specific Star Thresholds & Origin Filters**:
   - **Quiver-sourced entries**: Rejected if star counts fall below 100 stars (`"quiver-only, <100 stars"`). [data/dropped.json:6]()
   - **Game Remakes**: Entries from sources like `awesome-game-remakes` require a minimum of 20 stars (`"awesome-game-remakes-only, <20 stars"`). [data/dropped.json:36]()
   - **Recomp.fyi-sourced entries**: Rejected if under 10 stars or identified as a fork (`"recomp.fyi-only, <10 stars or fork"`). [data/dropped.json:102]()
   - **Unbaked-sourced entries**: Rejected if under 10 stars, a fork, or hosted off-GitHub (`"unbaked-only, <10 stars, fork or not on GitHub"`). [data/dropped.json:180]()

2. **HTTP Health Status**:
   - Links returning non-200 HTTP status codes (such as `404 Not Found`) are classified as dead links (`"dead link"`). [data/dropped.json:120]()

3. **Manual Curation & Exclusion Lists**:
   - Repositories and URLs explicitly blacklisted via `data/overrides.json` under the `exclude` key are unconditionally filtered out. [data/overrides.json:2-80]()

### Drop Reason Matrix

| Drop Reason Category | Condition / Threshold | Example Entry | Source Citation |
| :--- | :--- | :--- | :--- |
| `quiver-only, <100 stars` | Ingested via Quiver with `< 100` GitHub stars | `007: Agent Under Fire` | `data/dropped.json:6`() |
| `awesome-game-remakes-only, <20 stars` | Ingested via remakes list with `< 20` stars | `2004scape` | `data/dropped.json:36`() |
| `recomp.fyi-only, <10 stars or fork` | Ingested via recomp.fyi with `< 10` stars or fork flag | `Advance Wars: Days of Ruin` | `data/dropped.json:102`() |
| `unbaked-only, <10 stars, fork or not on GitHub` | Ingested via unbaked list under criteria | `Amnesia: The Dark Descent` | `data/dropped.json:180`() |
| `dead link` | HTTP status code != 200 (e.g., 404) | `aeon` | `data/dropped.json:120`() |

Sources: `data/dropped.json:1-224`()

---

## Manual Overrides (`data/overrides.json`)

The `data/overrides.json` file controls manual curation bypasses. The `exclude` array contains explicit URLs (both GitHub repositories and web domains) that are systematically dropped regardless of their upstream discovery or star counts.

```json
{
 "exclude": [
  "https://github.com/endless-sky/endless-sky",
  "https://github.com/Anuken/Mindustry",
  "https://github.com/ClassiCube/ClassiCube",
  "https://github.com/ZDoom/gzdoom",
  "https://github.com/mgba-emu/mgba"
 ],
 "set": {
  ...
 }
}
```

Sources: `data/overrides.json:1-80`()

---

## The Audit Log (`data/dropped.json`)

Every item filtered out during the build and collection phases is recorded in `data/dropped.json`. This file acts as an immutable audit log, preserving the title, target URL, HTTP status code at time of check, and the exact drop rationale.

```mermaid
title "Exclusion Data Flow Architecture"
graph TD
    subgraph "Natural Language & Upstream Sources"
        A["Quiver API"] --> C["collect.py / enrich.py"]
        B["recomp.fyi"] --> C
    end

    subgraph "Code Entity Space"
        C --> D["scripts/build.py"]
        E["data/overrides.json"] --> D
        D -->|"Check Stars & Status"| F{{"Evaluate Criteria"}}
        F -->|Passes All Checks| G["data/games.json"]
        F -->|Fails Threshold / Dead| H["data/dropped.json"]
    end
```

Sources: `data/dropped.json:1-224`(), `data/overrides.json:1-80`()

---

## Detailed Drop Evaluation Logic

```mermaid
title "Drop Evaluation State Machine"
graph TD
    Start["Candidate Entry"] --> CheckOverride["Check data/overrides.json exclude"]
    CheckOverride -->|Matched| DropOverride["Drop: Manual Exclude"]
    CheckOverride -->|Not Matched| CheckLink["Verify HTTP Status"]
    
    CheckLink -->|Status != 200| DropDead["Drop: dead link"]
    CheckLink -->|Status == 200| CheckSource["Evaluate Source Origin"]
    
    CheckSource -->|quiver & stars < 100| DropQuiver["Drop: quiver-only, <100 stars"]
    CheckSource -->|remakes & stars < 20| DropRemakes["Drop: awesome-game-remakes-only, <20 stars"]
    CheckSource -->|recomp.fyi & stars < 10 or fork| DropRecomp["Drop: recomp.fyi-only, <10 stars or fork"]
    CheckSource -->|unbaked & conditions met| DropUnbaked["Drop: unbaked-only, <10 stars, fork or not on GitHub"]
    
    CheckSource -->|Passes All Thresholds| Keep["Retain in games.json"]
```

Sources: `data/dropped.json:1-185`(), `data/overrides.json:1-80`()

---

# Page: Media & Screenshot Pipeline

# Media & Screenshot Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/media.json](data/media.json)
- [screenshots/browser-fortnite-og-fortniteog-lol.jpg](screenshots/browser-fortnite-og-fortniteog-lol.jpg)
- [screenshots/browser-grand-theft-auto-v.jpg](screenshots/browser-grand-theft-auto-v.jpg)
- [screenshots/browser-lego-island.jpg](screenshots/browser-lego-island.jpg)
- [screenshots/browser-minecraft-1-8-8-eaglercraftx.jpg](screenshots/browser-minecraft-1-8-8-eaglercraftx.jpg)
- [screenshots/browser-troyedwardsjr-z2rs.jpg](screenshots/browser-troyedwardsjr-z2rs.jpg)
- [screenshots/harbourmasters-shipwright.jpg](screenshots/harbourmasters-shipwright.jpg)
- [scripts/backup_browser.py](scripts/backup_browser.py)
- [scripts/backup_browser.sh](scripts/backup_browser.sh)
- [scripts/browser_media.py](scripts/browser_media.py)
- [scripts/media.py](scripts/media.py)

</details>



The Media & Screenshot Pipeline is responsible for discovering, capturing, filtering, scoring, reviewing, and locking visual assets (screenshots and video links) for game entries in `awesome-decomp-games`. It manages 83+ screenshot files stored in the `screenshots/` directory, backed by metadata stored in `data/media.json`, and coordinates browser-playable mirrors via `scripts/backup_browser.py` and `scripts/backup_browser.sh`.

Sources: `data/media.json` [data/media.json:1-16](), `scripts/media.py` [scripts/media.py:1-8](), `scripts/browser_media.py` [scripts/browser_media.py:1-10](), `scripts/backup_browser.py` [scripts/backup_browser.py:1-5]()

---

## 1. Core Media Extraction (`scripts/media.py`)

The primary screenshot harvesting script is `scripts/media.py`, which targets repositories designated as top picks or high-playability candidates (`playability >= 4`) [scripts/media.py:58-65](). 

### Implementation Details
* **README Fetching (`readme`)**: Uses the GitHub CLI (`gh api`) to fetch repository README contents in raw format [scripts/media.py:14-20]().
* **Candidate Extraction (`candidates`)**: Extracts image URLs from Markdown image syntax `![alt](url)` and HTML `<img>` tags [scripts/media.py:22-25]() while filtering out non-game graphics like badges, shields, sponsor icons, logos, and avatars using a regular expression filter `SKIP` [scripts/media.py:11-12, 28]().
* **Image Retrieval & Quality Scoring (`fetch_img`, `quality`)**: Downloads candidate URLs with a custom User-Agent header, checks that payload sizes exceed 8KB [scripts/media.py:32-35](), opens them via Pillow (`PIL.Image`), and scores quality on a scale from 2 to 5 based on aspect ratio (`1.1 <= ar <= 2.1`) and resolution width [scripts/media.py:41-46]().
* **JPEG Optimization (`save_jpeg`)**: Resizes images exceeding 1280px width using LANCZOS resampling, compresses them progressively with optimized tables targeting under 300KB, and falls back to 960px width if necessary [scripts/media.py:48-56]().
* **Fallback Mechanisms**: If repository README candidates yield no high-quality screenshot (`q < 3`), the pipeline falls back to `og_image` fields, thumbnail sources (`thumb_src`), or YouTube video thumbnail scraping (`maxresdefault.jpg`, `sddefault.jpg`, `hqdefault.jpg`) [scripts/media.py:83-96]().

### Pipeline Data Flow

```mermaid
graph TD
    A["games.json"] -->|Select Top Picks & High Playability| B[scripts/media.py]
    B -->|readme repo| C[readme]
    C -->|Extract URLs| D[candidates]
    D -->|Filter SKIP regex| E[fetch_img]
    E -->|Evaluate dimensions & aspect ratio| F[quality]
    F -->|Resize & compress <300KB| G[save_jpeg]
    G -->|Output JPEG| H["screenshots/"]
    G -->|Update Metadata| I["data/media.json"]

    sub-1["Sources: scripts/media.py"]
    style sub-1 fill:none,stroke:none
```
Sources: `scripts/media.py` [scripts/media.py:1-108]()

---

## 2. Browser Media Pipeline (`scripts/browser_media.py`)

For browser-playable entries, `scripts/browser_media.py` handles screenshot collection specifically tailored to web ports [scripts/browser_media.py:1-4]().

### Fallback Strategy & Live Capture
1. **Source Check**: Checks if the game provides a `thumb_src` field in `games.json`, cleaning up thumbnail paths (`/thumbs/` to `/`) [scripts/browser_media.py:50-51]().
2. **OpenGraph Extraction (`og_image`)**: Scrapes the play page URL for OpenGraph metadata (`og:image`) using `requests` and `re` [scripts/browser_media.py:11-17]().
3. **Playwright Live Capture (`capture`)**: If static images are unavailable, the script initializes a headless Chromium browser instance via Playwright (`playwright.sync_api`), sets a `1280x720` viewport, navigates to `play_url` with a 45-second timeout, waits for DOM content and network settle, and captures a live screenshot (`_cap.png`) [scripts/browser_media.py:19-39]().

### Browser Capture Flow

```mermaid
graph TD
    A["games.json entry"] -->|browser_playable == true| B[browser_media.py main]
    B --> C{thumb_src exists?}
    C -->|Yes| D[fetch_img]
    C -->|No| E{og_image exists?}
    E -->|Yes| F[fetch_img]
    E -->|No| G{Playwright available?}
    G -->|Yes| H["capture play_url (1280x720)"]
    G -->|No| I[Log missing image]
    D --> J[save]
    F --> J
    H --> J
    J --> K["screenshots/browser-*.jpg"]
    J --> L["data/media.json"]

    sub-2["Sources: scripts/browser_media.py"]
    style sub-2 fill:none,stroke:none
```
Sources: `scripts/browser_media.py` [scripts/browser_media.py:1-69]()

---

## 3. Browser Mirroring & Backup (`backup_browser.py` & `.sh`)

To preserve web ports locally, the backup infrastructure mirrors browser-playable entries into `/workspace/sites` under tight disk constraints and verification rules [scripts/backup_browser.py:1-10]().

### Operational Workflow
* **Scheduler Shell Script (`scripts/backup_browser.sh`)**: Runs daily after the GitHub Actions refresh at 03:17 UTC. It executes an exclusive file lock (`flock`) on `/tmp/backup_browser.lock`, pulls the latest Git updates, and invokes the Python backup orchestrator [scripts/backup_browser.sh:1-6]().
* **Mirroring & Capping (`backup`)**: Checks available disk space (`MIN_FREE = 10GB`) [scripts/backup_browser.py:55-56](). If storage is adequate, it invokes `mirror.sh`, `fill.py`, `localize.py`, and `repair.py` iteratively to mirror external assets (WASM, data packs, scripts) up to a 6GB per-site cap (`CAP = 6 * 1024**3`) [scripts/backup_browser.py:6-8, 62-83]().
* **Status Tracking**: Appends result records to `/workspace/sites/logs/backup_status.jsonl` noting status (`ok`, `partial`, `failed`, `skipped`), bytes used, detected asset categories, and external host errors [scripts/backup_browser.py:82-90]().

Sources: `scripts/backup_browser.py` [scripts/backup_browser.py:1-122](), `scripts/backup_browser.sh` [scripts/backup_browser.sh:1-6]()

---

## 4. Metadata Schema & Curation (`data/media.json`)

The `data/media.json` file serves as the single source of truth linking game repositories to their presentation assets. 

### Schema Attributes
Each entry keyed by repository URL contains the following fields:
* `top_pick`: Integer ranking for top-tier entries (1 through N).
* `note`: Curation summary describing port features and engine requirements.
* `screenshot`: Relative path to the stored JPEG file in `screenshots/`.
* `screenshot_score`: Quality rating (2 to 5) determined by `quality()`.
* `screenshot_source`: Origin URL (README asset, YouTube thumbnail, or OpenGraph image).
* `screenshot_size`: Array representing `[width, height]` in pixels.
* `checked`: Boolean flag indicating validation by the pipeline (`true`).
* `video`: Canonical YouTube walkthrough or trailer URL.
* `locked`: Boolean protection flag preventing automated overwrites.
* `screenshot_reviewed`: Boolean audit flag confirming human review.

```json
{
 "https://github.com/HarbourMasters/Shipwright": {
  "top_pick": 1,
  "note": "The definitive way to play Ocarina of Time on PC, Switch, Wii U and Android...",
  "screenshot": "screenshots/harbourmasters-shipwright.jpg",
  "screenshot_score": 4,
  "screenshot_source": "https://i.ytimg.com/vi/u-EhRErOpHE/maxresdefault.jpg",
  "screenshot_size": [1280, 720],
  "checked": true,
  "video": "https://www.youtube.com/watch?v=u-EhRErOpHE",
  "locked": true,
  "screenshot_reviewed": true
 }
}
```

Sources: `data/media.json` [data/media.json:1-16]()

---

# Page: Browser Playability Checks

# Browser Playability Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/browser_status.json](data/browser_status.json)
- [scripts/browser_check.py](scripts/browser_check.py)

</details>



## Purpose and Scope

The browser playability verification subsystem ensures that web-based source ports and browser-compiled WebAssembly (WASM) games listed in the dataset remain active and accessible. Orchestrated by `scripts/browser_check.py`, this module runs headless browser inspections across all unique play URLs (`play_url`) extracted from `data/games.json`. It captures HTTP/network level errors, page titles, and inspects DOM content against a regex signature list to identify copyright takedowns, SSL cipher mismatches, Cloudflare security challenges, and dead deployments. Results are persisted to `data/browser_status.json` and consumed downstream by `scripts/build.py` to filter out broken web ports from the rendered interface.

Sources: [scripts/browser_check.py:1-36](), [data/browser_status.json:1-235]()

---

## Architecture & Pipeline Integration

To bridge conceptual requirements with technical execution, the subsystem maps high-level playability verification goals directly to Python script functions and data ledger stores.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Web Port Health Verification"]
        B["Cloudflare & Takedown Detection"]
        C["Browser Status Ledger"]
    end

    subgraph "Code Entity Space"
        D["scripts/browser_check.py:main()"]
        E["scripts/browser_check.py:BAD"]
        F["data/browser_status.json"]
        G["scripts/build.py"]
    end

    A -->|"orchestrated by"| D
    B -->|"evaluated via"| E
    C -->|"persisted to"| F
    F -->|"consumed by"| G
```

Sources: [scripts/browser_check.py:1-36](), [data/browser_status.json:1-235]()

---

## Execution Flow & Implementation

The browser check script initializes a Playwright-controlled Chromium instance, iterates through unique game play URLs, loads each page in headless mode, and evaluates the resulting document.

```mermaid
graph TD
    Start["main()"] --> LoadGames["Load data/games.json"]
    LoadGames --> ExtractURLs["Extract unique play_url set"]
    ExtractURLs --> InitBrowser["Launch Chromium via sync_playwright()"]
    InitBrowser --> LoopURL{"For each URL"}
    
    LoopURL -->|Next URL| NewPage["b.new_page()"]
    NewPage --> Navigate["pg.goto(u, timeout=45000)"]
    Navigate --> Wait["pg.wait_for_timeout(7000)"]
    
    Wait --> ExtractData["pg.title() & pg.inner_text('body')"]
    ExtractData --> MatchRegex["BAD.search(title + body)"]
    
    MatchRegex -->|Match Found| MarkBad["status[u] = ok: false, reason: match"]
    MatchRegex -->|No Match| MarkOk["status[u] = ok: true, reason: null"]
    
    Navigate -->|Exception Caught| MarkErr["status[u] = ok: false, error: ex"]
    
    MarkBad --> ClosePage["pg.close()"]
    MarkOk --> ClosePage
    MarkErr --> ClosePage
    
    ClosePage --> LoopURL
    LoopURL -->|Completed| DumpJSON["Write data/browser_status.json"]
    DumpJSON --> End["Exit"]
```

### Key Functions and Control Flow

1. **Initialization & Playwright Hook**: `main()` imports `sync_playwright` from `playwright.sync_api`. If Playwright is missing in the execution environment, the script exits silently [scripts/browser_check.py:10-13]().
2. **URL Harvesting**: The script loads `data/games.json` and harvests a sorted, unique set of all non-empty `play_url` values [scripts/browser_check.py:14-15](). It loads any existing historical state from `data/browser_status.json` [scripts/browser_check.py:16-17]().
3. **Browser Binary Resolution**: It checks for system Chrome or Chromium binaries via `shutil.which("google-chrome")` or `shutil.which("chromium")`, launching Playwright with `--no-sandbox` flags if found [scripts/browser_check.py:18-20]().
4. **Navigation & Inspection**: For each URL, it opens a page context, navigates with a 45-second timeout (`wait_until="domcontentloaded"`), and sleeps for an additional 7,000 milliseconds to allow WASM runtimes and assets to initialize [scripts/browser_check.py:21-24]().
5. **Content Evaluation**: It extracts the page title and the first 1,500 characters of the inner body text, running them against the compiled regular expression pattern `BAD` [scripts/browser_check.py:25-26]().

Sources: [scripts/browser_check.py:1-36]()

---

## Failure Modes & Regex Detection Heuristics

The core detection mechanism relies on case-insensitive regular expression matching defined in `scripts/browser_check.py` [scripts/browser_check.py:7-8](). 

```python
BAD = re.compile(r"content removed|taken down|copyright notice|dmca takedown|error 10\d\d|cname cross-user|site not found|"
                 r"deployment not found|application error|404 not found|this site can.t be reached|domain .* for sale|suspended|worker threw exception|redirecting\s*\.\.\.", re.I)
```

### Categorized Failure Modes

| Failure Category | Trigger Pattern | Observed Examples in Ledger |
| :--- | :--- | :--- |
| **Takedowns & Copyright** | `content removed`, `taken down`, `copyright notice`, `dmca takedown` | `"Content removed"` [data/browser_status.json:10](), `"content removed (copyright notice)"` [data/browser_status.json:204]() |
| **Cloudflare & Gateway Errors** | `error 10\d\d`, `cname cross-user`, `worker threw exception` | `"CNAME Cross-User Banned | Cloudflare"` [data/browser_status.json:100]() |
| **Hosting & Deployment Failures** | `site not found`, `deployment not found`, `application error`, `404 not found`, `suspended` | Static hosting sinkholes and dead Pages projects. |
| **Network & SSL Exceptions** | Caught via `try/except` block on `pg.goto()` | `net::ERR_SSL_VERSION_OR_CIPHER_MISMATCH` [data/browser_status.json:201]() |

Sources: [scripts/browser_check.py:7-31](), [data/browser_status.json:1-235]()

---

## Ledger Data Schema (`data/browser_status.json`)

The output store `data/browser_status.json` maps each tested `play_url` string to a JSON object detailing its health state.

### Schema Fields

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `ok` | `boolean` | `true` if the page loaded without throwing a navigation exception and matched no failure heuristics; `false` otherwise. |
| `title` | `string` | The extracted HTML document title (truncated to 120 characters). |
| `reason` | `string` or `null` | The matched substring from the `BAD` regex pattern, or `"load error"` when navigation fails. |
| `error` | `string` (optional) | The raw exception trace substring (truncated to 120 characters) when a network/browser error occurs. |
| `checked` | `string` | UTC timestamp in ISO 8601 format (`YYYY-MM-DDTHH:MM:SSZ`) representing when the check occurred. |

### Sample Ledger Entries

```json
{
 "https://bunnyhop.lol": {
  "ok": true,
  "title": "bunnyhop.lol · Play CS:S bhop online in your browser",
  "reason": null,
  "checked": "2026-11-11T11:14:15Z"
 },
 "https://pepsiman.ol.mr/": {
  "ok": false,
  "title": "CNAME Cross-User Banned | Cloudflare",
  "reason": "CNAME Cross-User",
  "checked": "2026-10-11T15:08:18Z"
 },
 "https://vibeslops.luckeysystems.com": {
  "error": "Page.goto: net::ERR_SSL_VERSION_OR_CIPHER_MISMATCH at https://vibeslops.luckeysystems.com/\nCall log:\n  - navigating to \"",
  "checked": "2026-10-09T23:27:36Z",
  "ok": false,
  "reason": "content removed (copyright notice)"
 }
}
```

Sources: [data/browser_status.json:1-235]()

---

# Page: Data Files Reference

# Data Files Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/games.json](data/games.json)
- [data/media.json](data/media.json)

</details>



## Purpose and Scope

The `data/` directory serves as the centralized persistence layer for `awesome-decomp-games`, storing both raw collection state, curated inputs, and the final generated datasets consumed by the presentation layer. The data layer acts as the single source of truth for downstream processes such as README generation [scripts/gen_readme.py]() and the single-page web interface [index.html]().

As a parent page, this document provides a high-level overview of the data files schema groups. For granular field-level specifications, refer to the child pages:
- For the published dataset schema, see [games.json — Generated Dataset](#3.1)
- For human curation and override files, see [Manual Curation Inputs](#3.2)
- For screenshot and browser health states, see [media.json & browser_status.json](#3.3)

```mermaid
graph TD
    sub5["Manual Inputs"]
    sub5 -->|overrides.json| b1["scripts/build.py"]
    sub5 -->|additions.json| b1
    sub5 -->|source_tags.json| b1
    
    sub6["Pipeline States"]
    sub6 -->|media.json| b1
    sub6 -->|browser_status.json| b1
    
    b1 -->|Writes| o1["data/games.json"]
    o1 -->|Consumed by| p1["index.html"]
    o1 -->|Consumed by| p2["scripts/gen_readme.py"]

    style b1 fill:none,stroke:#000,stroke-width:2px
    style o1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/games.json:1-111](), [data/media.json:1-16]*

---

## 3.1 games.json — Generated Dataset

The `data/games.json` file is the primary output artifact of the ingestion and build pipeline [data/games.json:1-111](). It aggregates all discovered repositories, normalizes their metadata, computes scores, and assigns categorization tags. This file is read directly by the static site interface and the README generator.

For full schema documentation, field descriptions, indexing rules, and counter structures, refer to [games.json — Generated Dataset](#3.1).

```mermaid
graph TD
    sub7["Build Engine"]
    sub7 -->|scripts/build.py| d1["data/games.json"]
    d1 -->|Entries & Ratings| n1["frontend/index.html"]
    d1 -->|Counters & Topics| n2["scripts/gen_readme.py"]

    style d1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/games.json:1-172]()*

---

## 3.2 Manual Curation Inputs

Human oversight is managed through static JSON configuration files stored under the `data/` directory. These files allow maintainers to inject unindexed homebrew, force classification overrides, manage exclusion patterns, and tag custom source classifications without modifying pipeline logic.

For details on override rule formatting, addition entries schema, and source tagging structures, see [Manual Curation Inputs](#3.2).

```mermaid
graph TD
    sub8["Curators"] -->|Edits| f1["data/overrides.json"]
    sub8 -->|Edits| f2["data/additions.json"]
    sub8 -->|Edits| f3["data/source_tags.json"]
    
    f1 -->|Parsed by| s1["scripts/build.py"]
    f2 -->|Parsed by| s1
    f3 -->|Parsed by| s1

    style s1 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/games.json:57-110]*

---

## 3.3 media.json & browser_status.json

Auxiliary metadata files track visual assets and web compatibility states independently of the main repository registry. `data/media.json` maps upstream repository URLs to locked screenshots, scores, and editorial notes [data/media.json:1-31], while `data/browser_status.json` maintains the HTTP and JavaScript execution health status of browser-playable ports.

For deep dives into screenshot locking workflows, scoring criteria, and browser health ledger schemas, see [media.json & browser_status.json](#3.3).

```mermaid
graph TD
    sub9["Media Scrapers"] -->|Updates| m1["data/media.json"]
    sub10["Browser Health Checks"] -->|Updates| m2["data/browser_status.json"]
    
    m1 -->|Merged by| b2["scripts/build.py"]
    m2 -->|Merged by| b2

    style b2 fill:none,stroke:#000,stroke-width:2px
```
*Sources: [data/media.json:1-16]*

---

# Page: games.json — Generated Dataset

# games.json — Generated Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/games.json](data/games.json)
- [scripts/build.py](scripts/build.py)

</details>



## Purpose and Scope

The `data/games.json` file is the primary published dataset of `awesome-decomp-games`. It aggregates, normalizes, classifies, and scores all collected game decompilations, static recompilations, source ports, engine remakes, and browser ports into a unified JSON structure. This file acts as the downstream artifact consumed directly by the client-side single-page application (`index.html`) and the README documentation generator (`gen_readme.py`). 

This document details the schema of `data/games.json`, its top-level metadata counters, individual game entry fields, rating metrics, and how `scripts/build.py` constructs it from enriched intermediary files and manual overrides.

Sources: [data/games.json:1-172](), [scripts/build.py:1-114]()

---

## Schema Architecture & Top-Level Structure

The root of `data/games.json` contains aggregate statistics, platform definitions, active/inactive demarcations, upstream source lineage, and the full array of processed game entries (`games`).

```json
{
  "generated_at": "2026-11-11T11:18:19Z",
  "total": 2798,
  "browser_playable": 42,
  "unique_games": 2701,
  "counts": { ... },
  "inactive_counts": { ... },
  "inactive_cutoff": "2024-11-10",
  "active": 2441,
  "inactive": 357,
  "topics": { ... },
  "sources": [ ... ],
  "games": [ ... ]
}
```

### Top-Level Keys Reference

| Key | Type | Description |
| :-- | :-- | :-- |
| `generated_at` | string (ISO 8601) | Timestamp indicating when `scripts/build.py` executed the build pipeline. |
| `total` | integer | Total number of valid entries passing filter and drop logic. |
| `browser_playable` | integer | Count of entries running natively inside web browsers. |
| `unique_games` | integer | Count of distinct logical games (deduplicated by `game_key`). |
| `counts` | object | Dictionary mapping topic keys (`static-recomp`, `source-port`, etc.) to total counts. |
| `inactive_counts` | object | Dictionary mapping topic keys to counts of inactive projects. |
| `inactive_cutoff` | string (YYYY-MM-DD) | Date threshold marking projects with no commits as inactive. |
| `active` | integer | Total count of active projects. |
| `inactive` | integer | Total count of inactive projects. |
| `topics` | object | Category metadata dictionary defining title and description for each topic. |
| `sources` | array | Upstream tracking sources, scrapers, and curated lists ingested by the pipeline. |
| `games` | array | Full list of individual game records objects. |

Sources: [data/games.json:1-110]()

---

## Game Entry Entity Schema (`games[]`)

Each item inside the `games` array represents a verified software project mapped to a target game title. 

### Entity Field Reference Table

| Field Name | Type | Description |
| :-- | :-- | :-- |
| `id` | string | Unique machine slug derived from repository or URL (`owner-repo`). |
| `title` | string | Canonical human-readable title of the game and project. |
| `game_key` | string | Normalized lowercase string used to group forks and alternate ports of the same game. |
| `platform` | string | Inferred host platform (e.g., `N64`, `PS2`, `GameCube`, `DOS`, `PC`). |
| `type` | string | Classified topic category (`decompilation`, `static-recomp`, `source-port`, `engine-remake`, `browser-port`, `disassembly`, `tool`). |
| `url` | string | Primary upstream URL (GitHub repository or web portal). |
| `repo` | string \| null | GitHub `owner/repo` identifier if hosted on GitHub. |
| `description` | string | Project summary description. |
| `stars` | integer | GitHub stargazers count at time of enrichment. |
| `forks` | integer | GitHub forks count. |
| `last_commit` | string \| null | ISO timestamp of the most recent commit. |
| `archived` | boolean | Flag indicating if the GitHub repository is archived. |
| `license` | string \| null | Detected software license identifier (e.g., `GPL-3.0`, `MIT`). |
| `release` | string \| null | Latest release tag name. |
| `release_date` | string \| null | ISO timestamp of the latest release. |
| `release_url` | string \| null | URL pointing to the latest release page. |
| `releases` | integer | Total count of releases published. |
| `homepage` | string \| null | Project homepage URL. |
| `ratings` | object | Calculated scoring axes (`playability`, `completeness`, `activity`, `popularity`). |
| `score` | float | Weighted aggregate score (0.0 to 5.0). |
| `screenshot` | string \| null | Path to verified screenshot asset stored under `screenshots/`. |
| `video` | string \| null | Reference gameplay video URL (YouTube, etc.). |
| `screenshot_score` | integer | Quality rating score assigned to the screenshot asset. |
| `note` | string \| null | Curated summary note explaining curation highlights or setup requirements. |
| `browser_playable` | boolean | True if the port executes directly in browser runtimes. |
| `inactive` | boolean | True if `last_commit` predates `inactive_cutoff`. |
| `top_pick` | integer \| null | Ranking integer if designated as a top pick recommendation. |

Sources: [data/games.json:111-172](), [scripts/build.py:51-92]()

---

## Data Pipeline & Build Generation (`scripts/build.py`)

The dataset is assembled by `scripts/build.py`, which reads intermediary files (`data/enriched.json`, `data/media.json`, `data/overrides.json`, `data/browser_status.json`), applies filters and overrides, computes scores, and outputs `data/games.json`.

```mermaid
title "Data Pipeline Flow from Enrichment Inputs to games.json"
graph TD
    A["data/enriched.json"] --> D["scripts/build.py main()"]
    B["data/media.json"] --> D
    C["data/overrides.json"] --> D
    E["data/browser_status.json"] --> D
    D --> F["classify() & rate()"]
    F --> G["data/games.json"]
    F --> H["data/dropped.json"]
```
Sources: [scripts/build.py:94-114]()

---

## Scoring Model and Classification Logic

The build engine performs two critical transformations on every candidate record: **Classification** via `classify()` and **Multi-Axis Rating** via `rate()`.

### Classification Logic (`classify`)

The function `classify(r, text, tu)` inspects metadata hints, repository descriptions, and URLs to assign one of the primary topic categories. It checks for explicit override hints (`mod`, `tool`, `browser`), keyword matches for recompilers (`recomp`, `xenonrecomp`, `n64recomp`), WebAssembly identifiers (`wasm`, `webassembly`, `browser`), source ports (`port`), and engine remakes (`remake`, `re-implement`).

```mermaid
title "Classification Routing inside classify()"
graph TD
    I["Candidate Record r"] --> J{"Hint in r.hints?"}
    J -- "browser / tool / mod" --> K["Assign Category"]
    J -- "No Hint Match" --> L{"Regex Match tu / text"}
    L -- "recomp / n64recomp" --> M["static-recomp"]
    L -- "wasm / browser" --> N["browser-port"]
    L -- "port / pc-port" --> O["source-port"]
    L -- "remake / engine" --> P["engine-remake"]
    L -- "decomp / matching" --> Q["decompilation"]
    L -- "Default Fallback" --> Q
```
Sources: [scripts/build.py:30-44]()

### Multi-Axis Rating Model (`rate`)

The `rate(e)` function computes four distinct axes (each scaled 1 to 5):
1. **Activity (`act`)**: Evaluated using `last_commit` age, archived state, and release frequency.
2. **Popularity (`pop`)**: Logarithmic scale determined primarily by GitHub `stars`.
3. **Completeness (`comp`)**: Derived from progress percentages (`progress`), release counts, and descriptive keyword analysis (e.g., matching 100% or work-in-progress warnings).
4. **Playability (`play`)**: Assesses whether an end-user can readily play or run the software given its current build status, release availability, and browser status.

The final composite `score` is calculated as a weighted linear combination:
$$\text{score} = \text{round}(0.35 \cdot \text{play} + 0.25 \cdot \text{comp} + 0.2 \cdot \text{act} + 0.2 \cdot \text{pop}, 2)$$
If an entry carries an `ai_flag`, a penalty of $0.2$ is subtracted from the score.

Sources: [scripts/build.py:51-92]()

---

# Page: Manual Curation Inputs

# Manual Curation Inputs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/additions.json](data/additions.json)
- [data/overrides.json](data/overrides.json)
- [data/source_tags.json](data/source_tags.json)
- [screenshots/browser-call-of-duty-black-ops-zombies.jpg](screenshots/browser-call-of-duty-black-ops-zombies.jpg)

</details>



The manual curation subsystem allows maintainers to inject human-verified metadata, enforce project inclusion/exclusion rules, handle custom third-party mirrors, and supplement automated scrapers with entries that lack standard repository metadata. These inputs reside entirely within the `data/` directory and act as authoritative overrides during the collection, enrichment, and build pipeline stages.

Sources: `data/overrides.json` [data/overrides.json:1-184](), `data/additions.json` [data/additions.json:1-160](), `data/source_tags.json` [data/source_tags.json:1-28]()

---

## 1. `overrides.json` Architecture & Schema

The `data/overrides.json` file controls pipeline filtering exemptions and direct metadata patching. It contains two primary top-level keys: `exclude` and `set`.

### The `exclude` Array
The `exclude` array contains a list of canonical repository or web URLs that must be systematically dropped by `scripts/build.py`, regardless of star counts, fork status, or upstream scraper results. This is used to filter out engines, generic tool repositories, non-game projects, or items failing legal/curation policies.

Examples of entries filtered out via `exclude` include non-target games or tooling:
- General tools and frameworks like `ericw-tools` [data/overrides.json:9] or `bwapi` [data/overrides.json:77].
- Unofficial or prohibited mirrors [data/overrides.json:68-71].
- The project's own repository (`https://github.com/SubmitGame/awesome-decomp-games`) [data/overrides.json:74].

### The `set` Object
The `set` object provides a dictionary of key-value overrides mapped by repository URL or web URL. When an entry is processed, matching URLs have their properties updated or explicitly declared. This corrects misclassifications made by scrapers (e.g., forcing a project type from `remake` to `source-port`), or injects clean human-formatted titles, custom platform strings, and `game_key` associations.

```json
{
 "https://github.com/HarbourMasters/SpaghettiKart": {
  "type": "source-port",
  "title": "Mario Kart 64 (SpaghettiKart)",
  "platform": "N64",
  "game_key": "mariokart64"
 }
}
```

Sources: `data/overrides.json` [data/overrides.json:1-184]()

```mermaid
Title: "Overrides_Pipeline_Data_Flow"
graph TD
  A["data/overrides.json"] -->| "exclude list" | B["scripts/build.py:filter_dropped()"]
  A -->| "set object patches" | C["scripts/build.py:apply_overrides()"]
  B --> D["data/dropped.json"]
  C --> E["data/games.json"]
```

Sources: `data/overrides.json` [data/overrides.json:1-184](), `scripts/build.py`

---

## 2. `additions.json` Manual Entry Schema

The `data/additions.json` file contains manually curated JSON objects representing projects that cannot be discovered automatically via standard GitHub scrapers. This includes standalone web apps, proprietary-dependent tools, specialized launchers, and cross-engine mashups (such as `libsm64` modifications).

Each object in `additions.json` adheres to a strict schema supporting categorization, platform attribution, and specific mod taxonomy markers:

- `title`: Display name of the project [data/additions.json:3].
- `url`: Primary upstream or project repository URL [data/additions.json:4].
- `play_url`: Direct web-playable URL (if applicable) [data/additions.json:5].
- `platform`: Target system or runtime platform (e.g., `PC`, `N64`, `Xbox`, `Xbox 360`) [data/additions.json:6].
- `type`: Category descriptor (e.g., `browser`, `tool`, `remake`, `mod`, `source-port`) [data/additions.json:7].
- `source`: Origin tracker or ingestion tag (e.g., `quiver`, `game-mashups`, `x:2108068632991256995`) [data/additions.json:8].
- `description`: Human-written summary of the project's state and requirements [data/additions.json:9].
- `ai_flag`: Boolean value indicating if the project relies on AI-generated/Three.js reconstruction codebases [data/additions.json:36].
- `mod_group`: Classification bucket for game mashups and engine modifications (e.g., `libsm64 / SM64 decomp`) [data/additions.json:116].
- `host` / `guest`: Specific interoperability properties for mods, denoting the host game environment and the guest decompiled source code [data/additions.json:118-119].

Sources: `data/additions.json` [data/additions.json:1-160]()

```mermaid
Title: "Natural_Language_To_Code_Additions"
graph TD
  subgraph "Natural Language Space"
    NL1["User Submissions & Manual Research"] -->| "Authoring JSON" | AL1["data/additions.json"]
  end
  subgraph "Code Entity Space"
    AL1 -->| "scripts/collect.py:load_additions()" | CE1["candidates.json"]
    CE1 -->| "scripts/build.py" | CE2["games.json"]
  end
```

Sources: `data/additions.json` [data/additions.json:1-160](), `scripts/collect.py`, `scripts/build.py`

---

## 3. `source_tags.json` Tagging Ledger

The `data/source_tags.json` file maps specific ingestion identifiers (such as social media scraper tags or unique reference handles like `x:2108068632991256995`) to flat arrays of verified target URLs. 

```json
{
 "x:2108068632991256995": [
  "https://vel.gg/bo1z",
  "https://moon-zombies.pages.dev",
  "https://q3.pieter.com",
  "https://wasmarcade.com/"
 ]
}
```

This ledger is consumed during ingestion phases to group scattered web links, mirrors, and proprietary source ports under coherent curation categories without modifying individual addition records.

Sources: `data/source_tags.json` [data/source_tags.json:1-28]()

---

## 4. Integration and Lifecycle Flow

Manual curation inputs are merged early in the pipeline execution lifecycle. During collection (`scripts/collect.py`), manual entries from `data/additions.json` are appended to the candidate pool alongside ingested APIs. During build (`scripts/build.py`), the curation filters run sequentially to clean and patch datasets.

```mermaid
Title: "Curation_Integration_Lifecycle"
graph TD
  A["data/additions.json"] -->| "Load Manual Entries" | C["scripts/collect.py"]
  B["data/source_tags.json"] -->| "Resolve Source Tags" | C
  C --> D["Candidates Pool"]
  D --> E["scripts/build.py"]
  F["data/overrides.json"] -->| "Apply exclude & set" | E
  E --> G["data/games.json"]
  E --> H["data/dropped.json"]
```

Sources: `data/overrides.json` [data/overrides.json:1-184](), `data/additions.json` [data/additions.json:1-160](), `data/source_tags.json` [data/source_tags.json:1-28](), `scripts/collect.py`, `scripts/build.py`

---

# Page: media.json & browser_status.json

# media.json & browser_status.json

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/browser_status.json](data/browser_status.json)
- [data/media.json](data/media.json)

</details>



## Purpose and Scope

The `data/media.json` and `data/browser_status.json` files act as persistent state stores and metadata registries within the `awesome-decomp-games` data pipeline. `media.json` governs visual enrichment, holding curation notes, YouTube video links, screenshot paths, and validation flags (`locked`, `screenshot_reviewed`) keyed by repository URL [data/media.json:1-187](). Conversely, `browser_status.json` serves as a health-check ledger for web-based ports and browser-playable decompilations, recording HTTP/Playwright liveness checks, page titles, failure reasons, and timestamps [data/browser_status.json:1-235](). 

Sources: [data/media.json:1-187](), [data/browser_status.json:1-235]()

---

## media.json Schema & Architecture

The `data/media.json` file uses a JSON dictionary structure mapping canonical repository URLs to media metadata objects. This file prevents redundant scraping and locks manual curation choices against automated overwrites during the daily refresh cycle.

### Record Structure

Each entry in `media.json` implements the following schema fields:
* `top_pick`: An integer ranking for featured entries (e.g., `1` through `13+`), establishing priority order in presentation layers.
* `note`: A human-curated description summarizing platform support, framerate targets, and prerequisite asset requirements (e.g., bringing your own ROM).
* `screenshot`: Relative file path to the local asset storage (e.g., `screenshots/harbourmasters-shipwright.jpg`).
* `screenshot_score`: Numerical rating evaluating visual fidelity and representation quality.
* `screenshot_source`: Upstream URL or raw asset reference used to acquire the image.
* `screenshot_size`: Array containing pixel dimensions `[width, height]`.
* `checked`: Boolean validation flag indicating pipeline verification.
* `video`: Outbound URL to a demonstration or trailer (typically YouTube).
* `locked`: Boolean preservation flag protecting manual curation choices from scraper mutation.
* `screenshot_reviewed`: Boolean confirmation indicating manual visual inspection.

```json
{
 "https://github.com/HarbourMasters/Shipwright": {
  "top_pick": 1,
  "note": "The definitive way to play Ocarina of Time on PC...",
  "screenshot": "screenshots/harbourmasters-shipwright.jpg",
  "screenshot_score": 4,
  "screenshot_source": "https://i.ytimg.com/vi/u-EhRErOpHE/maxresdefault.jpg",
  "screenshot_size": [1280, 720],
  "checked": true,
  "video": "https://www.youtube.com/watch?v=u-EhRErOpHE",
  "locked": true,
  "screenshot_reviewed": true
 }
}
```

```mermaid
title "Media Metadata Resolution Flow"
graph TD
    A["RawInput"] --> B["scripts/media.py"]
    B --> C["data/media.json"]
    C --> D["screenshots/ Asset Directory"]
    C --> E["index.html & README.md Generation"]
```

Sources: [data/media.json:1-16]()

---

## browser_status.json Schema & Architecture

The `data/browser_status.json` file is a state ledger maintaining the operational health of browser ports, WebAssembly (WASM) deployments, and web-hosted source ports. It is programmatically updated by browser verification routines (such as Playwright-based health check scripts) to filter out dead links, expired certificates, or removed content.

### Record Structure

Each entry in `browser_status.json` maps a target URL to a health status object:
* `ok`: Boolean indicating whether the target URL successfully loaded without critical errors.
* `title`: String extracted from the page's HTML `<title>` tag during the check.
* `reason`: Null on success, or a descriptive error string (e.g., `"Content removed"`, `"CNAME Cross-User"`, or SSL handshake exceptions).
* `checked`: ISO 8601 timestamp recording the precise moment of verification.

```json
{
 "https://bunnyhop.lol": {
  "ok": true,
  "title": "bunnyhop.lol · Play CS:S bhop online in your browser",
  "reason": null,
  "checked": "2026-11-11T11:14:15Z"
 },
 "https://pepsiman.ol.mr/": {
  "ok": false,
  "title": "CNAME Cross-User Banned | Cloudflare",
  "reason": "CNAME Cross-User",
  "checked": "2026-10-11T15:08:18Z"
 }
}
```

Common failure modes logged in this file include:
* **Cloudflare Interception**: Title evaluating to `"Just a moment..."` or challenge screens [data/browser_status.json:16-16]().
* **Content Removal**: Explicit removal notices flagged via `"Content removed"` [data/browser_status.json:10-11]().
* **SSL/TLS Mismatches**: Python/Playwright network errors such as `net::ERR_SSL_VERSION_OR_CIPHER_MISMATCH` [data/browser_status.json:201-201]().

```mermaid
title "Browser Health Check Architecture"
graph TD
    F["Target URL List"] --> G["scripts/browser_check.py"]
    G --> H["data/browser_status.json"]
    H --> I["UI Filtering & Warnings"]
```

Sources: [data/browser_status.json:1-235]()

---

## Pipeline Integration & Data Flow

Both `media.json` and `browser_status.json` interface directly with the central orchestration script (`scripts/refresh`) and downstream builders (`scripts/build.py`, `gen_readme.py`). 

```mermaid
title "Code Entity Space to Pipeline Integration"
graph TD
    SubA["scripts/refresh"] --> SubB["scripts/media.py"]
    SubA --> SubC["scripts/browser_check.py"]
    SubB --> StoreMedia["data/media.json"]
    SubC --> StoreStatus["data/browser_status.json"]
    StoreMedia --> SubD["scripts/build.py"]
    StoreStatus --> SubD
    SubD --> SubE["data/games.json"]
```

During execution, automation scripts read `media.json` to inject rich notes, promotional videos, and curated screenshot paths into the canonical dataset (`data/games.json`). Simultaneously, `browser_status.json` supplies liveness properties that allow the presentation layer to flag or suppress inaccessible web ports without dropping the core project records.

Sources: [data/media.json:1-187](), [data/browser_status.json:1-235]()

---

# Page: Presentation Layer

# Presentation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/play-decomp-games.svg](assets/play-decomp-games.svg)
- [index.html](index.html)
- [scripts/fetch_sources.sh](scripts/fetch_sources.sh)
- [scripts/gen_readme.py](scripts/gen_readme.py)

</details>



The Presentation Layer is responsible for transforming the processed, enriched, and scored dataset (`data/games.json`) into human-readable formats: a feature-rich, interactive single-page web application (`index.html`) and an auto-generated, richly structured documentation file (`README.md`). 

The system provides dual output channels to cater to different user needs: browser visitors benefit from client-side search, filtering, and tabbed browsing via `index.html`, while GitHub repository visitors see a comprehensive, markdown-formatted directory generated by `scripts/gen_readme.py`. Both renderers rely directly on the schema defined in `data/games.json` and incorporate visual assets from `assets/`.

For details on client-side rendering, see [index.html Single-Page Site](#4.1).
For details on markdown documentation generation, see [README Generation](#4.2).

```mermaid
graph TD
    subgraph "Data Storage"
        DJ["data/games.json"]
    end

    subgraph "Presentation Layer"
        IH["index.html"]
        GR["scripts/gen_readme.py"]
    end

    subgraph "Outputs"
        WS["Static Web Site / GitHub Pages"]
        RM["Repository README.md"]
    end

    DJ --> IH
    DJ --> GR
    IH --> WS
    GR --> RM

    style DJ fill:none,stroke:#000,stroke-width:2px
    style IH fill:none,stroke:#000,stroke-width:2px
    style GR fill:none,stroke:#000,stroke-width:2px
    style WS fill:none,stroke:#000,stroke-width:2px
    style RM fill:none,stroke:#000,stroke-width:2px
```
Sources: `index.html:1-114`, `scripts/gen_readme.py:1-96`, `data/games.json`

---

## 4.1 index.html Single-Page Site

The single-page web interface (`index.html`) acts as the client-side front-end hosted via GitHub Pages. Upon loading, it fetches `data/games.json` asynchronously [index.html:74-78]() and dynamically constructs the user interface in the browser. 

Key presentation mechanics implemented in `index.html` include:
- **Client-Side Filtering & Sorting**: Real-time filtering by search queries (`#q`), platform dropdowns (`#plat`), and playability toggles (`#playable`), alongside multi-criteria sorting (score, stars, recent commits, progress, and title) [index.html:56-62]().
- **Tabbed Topic Navigation**: Generates interactive filter tabs (`#tabs`) corresponding to project types (e.g., source ports, decompilations, static recompilations) [index.html:29-31, 55]().
- **Dedicated Grids**: Specialized rendering for browser-playable games (`#browser`) complete with embedded screenshot previews, top playable picks (`#picks`), community mods & mashups (`#modlist`), and a collapsible unmaintained section (`#oldsec`) [index.html:49-71]().
- **Branding Integration**: Incorporates vector branding elements from the `assets/` directory, such as the animated SVG banner `assets/play-decomp-games.svg` [assets/play-decomp-games.svg:1-57]().

For deep technical details on client-side execution, template rendering, and pagination limits, see [index.html Single-Page Site](#4.1).

```mermaid
graph TD
    subgraph "Code Entity Space"
        AJAX["fetch() data/games.json"]
        RENDER["render() function"]
        DOM["DOM Elements #browser, #picks, #rows"]
    end

    subgraph "Natural Language Space"
        JSON["Games Dataset"]
        UI["Interactive Browser UI"]
    end

    JSON --> AJAX
    AJAX --> RENDER
    RENDER --> DOM
    DOM --> UI

    style AJAX fill:none,stroke:#000,stroke-width:2px
    style RENDER fill:none,stroke:#000,stroke-width:2px
    style DOM fill:none,stroke:#000,stroke-width:2px
    style JSON fill:none,stroke:#000,stroke-width:2px
    style UI fill:none,stroke:#000,stroke-width:2px
```
Sources: `index.html:1-114`, `assets/play-decomp-games.svg:1-58`

---

## 4.2 README Generation

The documentation pipeline script `scripts/gen_readme.py` reads `data/games.json` and programmatically builds the repository's `README.md` file [scripts/gen_readme.py:1-6](). Because `README.md` is auto-generated during the refresh cycle, manual edits to the markdown file are overwritten; all structural modifications must occur within the generation script or data files [scripts/gen_readme.py:2]().

The generation script executes a sequential section pipeline:
1. **Header & Branding**: Emits metadata badges, legal disclaimers, and centers the vector graphic element `assets/play-decomp-games.svg` [scripts/gen_readme.py:30-40]().
2. **Table of Contents**: Dynamically calculates counts for browser-playable projects, topics, mods, and inactive entries [scripts/gen_readme.py:41-46]().
3. **Browser Grid**: Renders a markdown table displaying projects playable directly in web browsers [scripts/gen_readme.py:48-59]().
4. **Top Playable Picks**: Iterates over top-rated entries, formatting metadata, notes, links, and associated screenshots [scripts/gen_readme.py:60-72]().
5. **Topic Tables**: Groups projects by classification type, sorting them by score and alphabetical title into markdown tables [scripts/gen_readme.py:75-83]().
6. **Mods, Mashups & Inactive Sections**: Appends categorized community mods (`doc["mods"]`) and unmaintained repositories based on age cutoffs [scripts/gen_readme.py:84-96]().

For detailed script logic, string escaping helpers (`esc`), and markdown formatting rules, see [README Generation](#4.2).

```mermaid
graph TD
    subgraph "Code Entity Space"
        GEN["scripts/gen_readme.py"]
        LOAD["json.load(data/games.json)"]
        HTML_EMIT["Markdown String Building"]
    end

    subgraph "Natural Language Space"
        DATA["Game Registry Dataset"]
        README["Repository README.md"]
    end

    DATA --> LOAD
    LOAD --> GEN
    GEN --> HTML_EMIT
    HTML_EMIT --> README

    style GEN fill:none,stroke:#000,stroke-width:2px
    style LOAD fill:none,stroke:#000,stroke-width:2px
    style HTML_EMIT fill:none,stroke:#000,stroke-width:2px
    style DATA fill:none,stroke:#000,stroke-width:2px
    style README fill:none,stroke:#000,stroke-width:2px
```
Sources: `scripts/gen_readme.py:1-96`

---

# Page: index.html Single-Page Site

# index.html Single-Page Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/play-decomp-games.svg](assets/play-decomp-games.svg)
- [index.html](index.html)
- [scripts/fetch_sources.sh](scripts/fetch_sources.sh)
- [scripts/gen_readme.py](scripts/gen_readme.py)

</details>



The single-page web interface (`index.html`) serves as the primary browser-based front-end for `awesome-decomp-games`. Hosted statically via GitHub Pages, it fetches the pre-built dataset from `data/games.json`, constructs a reactive filterable table, renders interactive grid cards for browser-playable titles and top picks, and manages tabs, pagination, and collapsed sections completely client-side without external frameworks.

Sources: `index.html:1-114` [index.html:1-113]()

---

## Client-Side Architecture & Data Lifecycle

Upon loading, the application initiates an asynchronous fetch for the published dataset located at `data/games.json`. The retrieved JSON document populates the global runtime variable `D`, which holds all project entries, topic taxonomies, statistics, and category metadata.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Static Hosting (GitHub Pages)"]
      B["JSON Dataset Payload"]
    end
    subgraph "Code Entity Space"
      C["index.html:DOMContentLoaded"] -->|fetch|"data/games.json"
      D["let D, topic, limit=150"] --> E["render()"]
      E --> F["DOM Updates: #stats, #browser, #picks, #tabs, #rows"]
    end
    A --> C
    B --> C
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Client-side initialization lifecycle mapping data ingestion to DOM rendering targets.*

Sources: `index.html:44-79` [index.html:44-79]()

---

## State Management & Interactive Controls

The interface exposes a sticky control bar (`.controls`) containing search inputs, platform filters, sorting criteria, and playability toggles. User inputs instantly trigger state re-evaluations and DOM re-renders without full-page reloads.

| Control Element | DOM Selector | Function / Action |
|---|---|---|
| Search Bar | `#q` | Filters entries by title, platform, or repository metadata (`search` event handler) |
| Platform Dropdown | `#plat` | Filters projects by target engine platform (`change` event handler) |
| Sort Selector | `#sort` | Reorders rows by score, stars, recent activity, progress, or name |
| Playable Checkbox | `#playable` | Restricts results to projects with `browser_playable: true` |
| Pagination Button | `#more` | Increments `limit` by 150 to reveal additional rows |

Sources: `index.html:56-64` [index.html:56-64](), `index.html:75-114` [index.html:75-113]()

---

## DOM Rendering & Section Pipeline

The core rendering engine processes the dataset across distinct thematic sections of the single-page application:

```mermaid
graph TD
    subgraph "Code Entity Space"
      G["games.json Payload"] --> H["filterAndSort()"]
      H --> I["renderBrowserGrid()"]
      H --> J["renderTopPicks()"]
      H --> K["renderTabs()"]
      H --> L["renderTableRows()"]
      H --> M["renderMods()"]
      H --> N["renderInactive()"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 2: Component rendering pipeline translating filtered dataset records into UI DOM fragments.*

### 1. Browser-Playable Grid (`#browser`)
Extracted from entries where `browser_playable` is true. Sorted by screenshot availability, score, and alphabetical title. Displayed as responsive cards with embedded thumbnail previews, direct play links, and platform badges.
Sources: `index.html:49-51` [index.html:49-51]()

### 2. Top Playable Picks (`#picks`)
Renders projects tagged with `top_pick`. Highlights high-scoring entries featuring complete or near-complete playability across standard architectures.
Sources: `index.html:52-53` [index.html:52-53]()

### 3. Dynamic Topic Tabs (`#tabs`) & Main Table (`#rows`)
Projects are partitioned into categorical tabs defined by the topic taxonomy (`T`). Selecting a tab updates the active `topic` state filter, restricting the main table (`#rows`) to matching entries while supporting search query and platform restrictions. Pagination is enforced via the `limit` counter (defaulting to 150 rows), revealing the `#more` button when records exceed the threshold.
Sources: `index.html:54-64` [index.html:54-64]()

### 4. Mods, Mashups & Inactive Sections (`#modlist`, `#oldsec`)
Mod groups and crossovers (curated from external community data) are rendered in dedicated sub-grids (`#modlist`). Unmaintained or archived projects are isolated within a collapsible `<details>` element (`#oldsec`) to keep primary lists focused on active engineering efforts.
Sources: `index.html:65-71` [index.html:65-71]()

---

## Client-Side Utility Functions

The script block implements a set of safe-formatting helpers to prevent XSS vulnerabilities and format raw metrics:

* `esc(s)`: Sanitizes strings by replacing HTML special characters (`&`, `<`, `>`, `"`) with corresponding HTML entities [index.html:76-76]().
* `fmt(n)`: Normalizes large numbers into compact representations (e.g., `1400` → `1.4k`) [index.html:77-77]().
* `safe(u)`: Validates URL strings against `^https?://` regex patterns before rendering link attributes [index.html:78-78]().
* `links(e)`: Constructs formatted HTML anchor sets for project play links, release pages, progress trackers, video links, and Reddit thread telemetry [index.html:79-79]().

Sources: `index.html:75-79` [index.html:75-79]()

---

## SVG Branding & Responsive Styling

Visual branding is anchored by a responsive, layered vector graphic loaded in the header: `assets/play-decomp-games.svg`. 

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 280" width="800" height="280" data-motion="enabled" role="img" aria-labelledby="title desc">
```

The SVG features embedded CSS animations (`@keyframes glimmer`, `leap`, `drift`, `rise`, `twinkle`, `spin`) across multiple independent depth layers (`data-depth`), styled with custom linear and radial gradients (`#face`, `#rim`, `#manaGlow`, `#runeGold`) [assets/play-decomp-games.svg:1-24]().

The base stylesheet (`index.html`) establishes a dark-mode palette using CSS custom properties (`--bg: #0e1116`, `--panel: #161b22`, `--acc: #58a6ff`, `--good: #3fb950`, `--mut: #8b949e`), media queries for mobile viewports (`@media(max-width: 700px)` hiding secondary columns), and sticky element positioning for control bars [index.html:8-39]().

Sources: `index.html:8-39` [index.html:8-39](), `assets/play-decomp-games.svg:1-54` [assets/play-decomp-games.svg:1-54]()

---

# Page: README Generation

# README Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/play-decomp-games.svg](assets/play-decomp-games.svg)
- [scripts/gen_readme.py](scripts/gen_readme.py)

</details>



The purpose of this page is to document the implementation and architecture of `scripts/gen_readme.py`, the script responsible for automatically generating the root `README.md` file from the structured dataset stored in `data/games.json`. This automation ensures that the public repository documentation remains synchronized with daily data refreshes without manual editing.

---

## 1. Pipeline Architecture & Data Flow

`scripts/gen_readme.py` acts as a deterministic presentation renderer. It reads the consolidated JSON database, extracts game entries (`G`) and topic definitions (`T`), and sequentially constructs the markdown document structure.

```mermaid
graph TD
    sub-graph["Data Input Space"]
        GJ["data/games.json"] -->|json.load| LD[scripts/gen_readme.py]
    end

    sub-graph["Code Entity Space"]
        LD -->|extracts| G[games_array]
        LD -->|extracts| T[topics_dict]
        LD -->|helpers| HL["esc(), stars(), date(), anchor(), links(), title()"]
        
        HL --> BR["browser grid generation"]
        HL --> TP["top picks generation"]
        HL --> TT["topic tables generation"]
        HL --> MM["mods & mashups generation"]
        HL --> IN["inactive section generation"]
    end

    sub-graph["Output Space"]
        BR --> RM[README.md]
        TP --> RM
        TT --> RM
        MM --> RM
        IN --> RM
    end
```

Sources: [scripts/gen_readme.py:3-8](), [README.md:1-1]()

---

## 2. Helper Utilities and Formatting Functions

Before assembling sections, `scripts/gen_readme.py` defines core normalization and formatting primitives to sanitize strings, format GitHub stars, parse dates, and construct badge or link markdown snippets [scripts/gen_readme.py:10-27]():

* `esc(s)` [scripts/gen_readme.py:10]() — Sanitizes pipe characters (`|`) for markdown table safety, strips newlines, and trims whitespace.
* `stars(n)` [scripts/gen_readme.py:11]() — Converts integer star counts into abbreviated strings (e.g., `1500` becomes `1.5k`).
* `date(s)` [scripts/gen_readme.py:12]() — Truncates ISO timestamps to `YYYY-MM-DD`.
* `anchor(name)` [scripts/gen_readme.py:13]() — Normalizes header names into URL-compatible slugs using regular expressions.
* `links(e)` [scripts/gen_readme.py:14-21]() — Inspects entry dictionaries for `play_url`, `release_url`, `decompdev_url`, `video`, and `reddit_post`, generating a concatenated markdown link string.
* `title(e)` [scripts/gen_readme.py:22-27]() — Builds the project title link, appending status flags like `⚠️` for AI flags, `🗄️` for archived repositories, and `🕰️` for older projects.

```mermaid
graph TD
    sub-graph["Code Entity Space"]
        E[e: entry_dict] --> H1[esc]
        E --> H2[stars]
        E --> H3[date]
        E --> H4[links]
        E --> H5[title]
        
        H1 -->|"sanitize pipe/newline"| OUT1[Safe String]
        H2 -->|"threshold >= 1000"| OUT2[1.5k format]
        H3 -->|"[:10] slice"| OUT3[YYYY-MM-DD]
        H4 -->|"eval keys: play_url, video, reddit"| OUT4[Markdown Links]
        H5 -->|"append ai_flag/archived"| OUT5[Formatted Title]
    end
```

Sources: [scripts/gen_readme.py:10-27]()

---

## 3. Section Generators

The script appends sections to a markdown string accumulator list (`L`) in a fixed order. Each section queries specific subsets of `doc["games"]` (`G`).

### 3.1. Browser Grid
The browser grid section targets games that can be launched directly within a browser tab [scripts/gen_readme.py:48-59](). Entries where `browser_playable` evaluates to true are sorted by screenshot availability, score descending, and title alphabetically [scripts/gen_readme.py:48](). The layout is rendered as a 3-column HTML table containing thumbnails, play buttons, and asset requirements [scripts/gen_readme.py:51-59]().

Sources: [scripts/gen_readme.py:48-59]()

### 3.2. Top Playable Picks
Filtered by `top_pick` attributes, top picks are sorted numerically by their `top_pick` rank index [scripts/gen_readme.py:60](). Each pick outputs a dedicated header block containing the project type, platform, star count, score, description, links, and an optional 480px-wide screenshot preview [scripts/gen_readme.py:62-72]().

Sources: [scripts/gen_readme.py:60-72]()

### 3.3. Topic Tables
Iterating through topic categories (`T`), the script extracts active entries matching `e["type"] == k and not e.get("inactive")`, sorted by score descending [scripts/gen_readme.py:75-76](). Each topic builds a markdown table tracking game titles, platforms, scores, star counts, commit dates, decompilation progress percentages, and external links [scripts/gen_readme.py:78-82]().

Sources: [scripts/gen_readme.py:75-83]()

### 3.4. Mods & Mashups and Inactive Sections
* **Mods & Mashups:** Pulls from `doc.get("mods", [])`, grouping entries by their `mod_group` attribute (defaulting to `"Other mods & mashups"`) into sub-tables detailing host engines, guest games, and repository stats [scripts/gen_readme.py:85-92]().
* **Inactive / Unmaintained:** Evaluates entries marked with `inactive: true`, summarizing unmaintained projects older than the configured cutoff threshold (`doc['inactive_cutoff']`) [scripts/gen_readme.py:94-96]().

Sources: [scripts/gen_readme.py:85-96]()

---

# Page: Automation & Operations

# Automation & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/refresh.yml](.github/workflows/refresh.yml)
- [scripts/enrich.py](scripts/enrich.py)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



This page covers the operational orchestration and scheduled automation workflows of `awesome-decomp-games`. The system relies on a daily automated execution loop (`scripts/refresh`) triggered via GitHub Actions (`.github/workflows/refresh.yml`) to fetch, enrich, rate, build, capture media, and commit updated datasets, readmes, and screenshot assets back into the repository. 

For deep technical details on specific operational facets, refer to the following child pages:
- [GitHub Actions refresh.yml](#5.1) — Daily workflow: secrets, dependencies, running `scripts/refresh --commit`, committing `data/`, `README.md`, and `screenshots/`.
- [Screenshot Asset Management](#5.2) — Naming conventions (`browser-*.jpg` vs `owner-repo.jpg`), mirrors, backups, and how screenshots map to data entries.

```mermaid
graph TD
    subgraph "Automation & Operations Space"
        GHA[".github/workflows/refresh.yml"] -->|triggers| REF["scripts/refresh"]
        REF -->|sources| FS["scripts/fetch_sources.sh"]
        REF -->|enrich| EN["scripts/enrich.py"]
        REF -->|build| BLD["scripts/build.py"]
        REF -->|media| MED["scripts/media.py"]
        REF -->|browser| BRW["scripts/browser_check.py"]
        REF -->|readme| RMD["scripts/gen_readme.py"]
        REF -->|commit| GIT["git commit & push"]
    end
```
Title: Automation Pipeline Architecture

Sources: `scripts/refresh:1-29`, `.github/workflows/refresh.yml:1-22`

---

## 5.1. GitHub Actions refresh.yml

The core orchestration of daily execution is handled by a scheduled GitHub Actions workflow defined in `.github/workflows/refresh.yml`. It runs automatically via a cron schedule or via manual dispatch, executing the main orchestration script `scripts/refresh` with the `--commit` flag [scripts/refresh:20-28, .github/workflows/refresh.yml:1-22].

For full implementation details, environment secrets configuration, and dependency management (`requests`, `Pillow`, `playwright`), see [GitHub Actions refresh.yml](#5.1).

Sources: `scripts/refresh:20-28`, `.github/workflows/refresh.yml:1-22`

---

## 5.2. Screenshot Asset Management

Visual assets are a critical component of the presentation layer, validating playability and visual fidelity for games and browser ports. The pipeline captures, processes, and stores screenshots within the `screenshots/` directory, associating them with corresponding game records.

For complete coverage of naming conventions (`browser-*.jpg` versus `owner-repo.jpg`), upstream mirrors, backup mechanisms, and asset mapping rules, see [Screenshot Asset Management](#5.2).

Sources: `scripts/refresh:14-17`

---

# Page: GitHub Actions refresh.yml

# GitHub Actions refresh.yny

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/refresh.yml](.github/workflows/refresh.yml)
- [scripts/enrich.py](scripts/enrich.py)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



The automated refresh workflow serves as the heartbeat of the `awesome-decomp-games` repository. Orchestrated via GitHub Actions and executed daily or on-demand, it runs a multi-stage data ingestion, enrichment, rating, media capture, and publication pipeline, committing updated datasets, documentation, and screenshots directly back to the main branch.

---

## 1. Workflow Configuration and Runner Environment

The workflow is defined in [.github/workflows/refresh.yml](). It triggers automatically via a cron schedule (`17 3 * * *`, daily at 03:17 UTC) or manually through the GitHub Actions UI via `workflow_dispatch` [.github/workflows/refresh.yml:1-5]().

The job runs on an `ubuntu-latest` runner and requires explicit repository write permissions (`contents: write`) to push changes back to the repository [.github/workflows/refresh.yml:6-10](). 

### Environment Setup Steps
1. **Repository Checkout**: Checks out the repository code using `actions/checkout@v4` [.github/workflows/refresh.yml:12]().
2. **Python Environment**: Sets up Python 3.12 using `actions/setup-python@v5` [.github/workflows/refresh.yml:13-14]().
3. **Python Dependencies**: Installs HTTP libraries, image processing tools, and Playwright for browser screenshot automation (`pip install requests Pillow playwright`), followed by installing the Playwright Chromium browser binary and its system dependencies (`python -m playwright install --with-deps chromium`) [.github/workflows/refresh.yml:15]().
4. **Git Identity**: Configures the local Git user profile to attribute automated commits to `github-actions[bot]` [.github/workflows/refresh.yml:16-18]().
5. **Execution**: Invokes the main orchestration script with the `--commit` flag, passing the GitHub Actions built-in token (`GH_TOKEN`) for authenticated GitHub GraphQL queries [.github/workflows/refresh.yml:19-21]().

```mermaid
graph TD
    sub51_trigger["Schedule / Dispatch"] --> sub51_runner["ubuntu-latest Runner"]
    sub51_runner --> sub51_checkout["actions/checkout@v4"]
    sub51_checkout --> sub51_py["actions/setup-python@v5 (Python 3.12)"]
    sub51_py --> sub51_pip["pip install requests Pillow playwright"]
    sub51_pip --> sub51_pw["python -m playwright install --with-deps chromium"]
    sub51_pw --> sub51_git["git config user.name github-actions[bot]"]
    sub51_git --> sub51_exec["scripts/refresh --commit"]
    
    sub51_exec --> sub51_api["GH_TOKEN: secrets.GITHUB_TOKEN"]
```
*Sources: [.github/workflows/refresh.yml:1-21]()*

---

## 2. Pipeline Orchestration via `scripts/refresh`

The entry point script [scripts/refresh]() coordinates the complete end-to-end data processing lifecycle. It enforces strict shell execution flags (`set -euo pipefail`) and establishes the working directory relative to the repository root [scripts/refresh:1-6]().

### Orchestration Sequence

```mermaid
graph TD
    sub51_start([Start scripts/refresh]) --> sub51_sources["scripts/fetch_sources.sh"]
    sub51_sources --> sub51_quiver["scripts/fetch_quiver.py (non-fatal)"]
    sub51_quiver --> sub51_unbaked["scripts/fetch_unbaked.py (non-fatal)"]
    sub51_unbaked --> sub51_portsdr["scripts/fetch_portsdr.py (non-fatal)"]
    sub51_portsdr --> sub51_collect["scripts/collect.py"]
    sub51_collect --> sub51_enrich["scripts/enrich.py"]
    sub51_enrich --> sub51_build1["scripts/build.py"]
    sub51_build1 --> sub51_media["scripts/media.py (non-fatal)"]
    sub51_media --> sub51_browser["scripts/browser_check.py (non-fatal)"]
    sub51_browser --> sub51_build2["scripts/build.py"]
    sub51_build2 --> sub51_bmedia["scripts/browser_media.py (non-fatal)"]
    sub51_bmedia --> sub51_build3["scripts/build.py"]
    sub51_build3 --> sub51_readme["scripts/gen_readme.py"]
    sub51_readme --> sub51_commit{"--commit flag present?"}
    
    sub51_commit -->|Yes| sub51_git_op["git add data README.md screenshots"]
    sub51_git_op --> sub51_diff{"git diff --cached --quiet?"}
    sub51_diff -->|Changes exist| sub51_push["git commit & git push"]
    sub51_diff -->|No changes| sub51_done([Done: no changes])
    sub51_commit -->|No| sub51_done
```
*Sources: [scripts/refresh:1-28]()*

1. **Source Ingestion**: Executes shell and Python scrapers to pull upstream listings into the `raw/` directory. External registry fetchers (Quiver, Unbaked, PortsDR) are marked as non-fatal to ensure temporary upstream outages do not break the entire pipeline [scripts/refresh:7-10]().
2. **Collection & Normalization**: [scripts/collect.py]() merges raw records into normalized candidates.
3. **Enrichment**: [scripts/enrich.py]() queries GitHub via GraphQL and validates external HTTP links.
4. **Build & Rating Iterations**: [scripts/build.py]() is invoked multiple times throughout the pipeline to compile `data/games.json` after intermediate enrichment steps [scripts/refresh:13,16,18]().
5. **Media & Health Checks**: Captures missing screenshots via [scripts/media.py]() and [scripts/browser_media.py]() [scripts/refresh:14,17](), and verifies web port health via [scripts/browser_check.py]() [scripts/refresh:15]().
6. **Documentation Generation**: Updates the main repository documentation via [scripts/gen_readme.py]() [scripts/refresh:19]().

---

## 3. Upstream Data Ingestion Subsystems

The pipeline relies on specialized scrapers to ingest data from external directories and web platforms into the `raw/` folder before normalization:

- **PortsDR Scraper**: [scripts/fetch_portsdr.py]() scrapes port cards from `portsdr.com`, normalizing GitHub links, filtering out Android-only duplicates of desktop titles, and recording AI-assistance flags into `raw/portsdr.json` [scripts/fetch_portsdr.py:1-37]().
- **Unbaked Registry**: [scripts/fetch_unbaked.py]() queries the `unbaked.games` REST API (`/api/games.json` and `/api/games/{slug}.json`), applying project method filters (decomp, recomp, port) and threshold checks before outputting to `raw/unbaked.json` [scripts/fetch_unbaked.py:1-45]().

```mermaid
graph TD
    sub51_portsdr_web["portsdr.com"] -->|scripts/fetch_portsdr.py| sub51_raw_portsdr["raw/portsdr.json"]
    sub51_unbaked_api["unbaked.games/api"] -->|scripts/fetch_unbaked.py| sub51_raw_unbaked["raw/unbaked.json"]
    sub51_sources_sh["scripts/fetch_sources.sh"] -->|Curated Lists| sub51_raw_other["raw/ sources"]
    
    sub51_raw_portsdr --> sub51_collect_py["scripts/collect.py"]
    sub51_raw_unbaked --> sub51_collect_py
    sub51_raw_other --> sub51_collect_py
```
*Sources: [scripts/fetch_portsdr.py:1-37](), [scripts/fetch_unbaked.py:1-45]()*

---

## 4. Enrichment and Validation (`scripts/enrich.py`)

Once raw records are collected, [scripts/enrich.py]() executes batch GitHub GraphQL queries (`gh api graphql`) to extract repository metadata such as star counts, fork counts, archive status, topics, and latest release information [scripts/enrich.py:1-47](). 

It also performs concurrent HTTP HEAD/GET health checks on non-GitHub URLs (play links, info links, and custom homepages) using thread pools, handling HTTP-to-HTTPS redirects and error status codes [scripts/enrich.py:58-123](). The enriched dataset is written to `data/enriched.json` [scripts/enrich.py:124]().

```mermaid
graph TD
    sub51_collected["data/collected.json"] -->|scripts/enrich.py| sub51_gql["Batched GitHub GraphQL API"]
    sub51_collected -->|scripts/enrich.py| sub51_http["Concurrent HTTP Link Checks"]
    
    sub51_gql --> sub51_enriched["data/enriched.json"]
    sub51_http --> sub51_enriched
```
*Sources: [scripts/enrich.py:1-128]()*

---

## 5. Git Automation and Commit Logic

When `scripts/refresh` is invoked with the `--commit` argument, it automates the publication of generated assets:
- Stages all modifications inside `data/`, `README.md`, and `screenshots/` via `git add -A` [scripts/refresh:20-21]().
- Evaluates whether cached changes exist using `git diff --cached --quiet` [scripts/refresh:22]().
- If changes are detected, it commits them with a standardized message (`chore: daily refresh YYYY-MM-DD`) and pushes them to the remote repository [scripts/refresh:23-24]().
- If the dataset has not changed, it logs `no changes` and exits cleanly without creating an empty commit [scripts/refresh:25-27]().

Sources: [scripts/refresh:20-28]()

---

# Page: Screenshot Asset Management

# Screenshot Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/media.json](data/media.json)
- [screenshots/browser-claude-of-duty-vibe-slops-ii-froydinger-mirror.jpg](screenshots/browser-claude-of-duty-vibe-slops-ii-froydinger-mirror.jpg)
- [screenshots/browser-claude-of-duty-vibe-slops-ii-goofyahhbro69420-mirr.jpg](screenshots/browser-claude-of-duty-vibe-slops-ii-goofyahhbro69420-mirr.jpg)
- [screenshots/browser-cuphead.jpg](screenshots/browser-cuphead.jpg)
- [screenshots/browser-kino-der-toten-goofyahhbro69420-mirror.jpg](screenshots/browser-kino-der-toten-goofyahhbro69420-mirror.jpg)
- [screenshots/browser-kino-der-toten-theeagler1234-mirror.jpg](screenshots/browser-kino-der-toten-theeagler1234-mirror.jpg)
- [screenshots/browser-troyedwardsjr-z2rs.jpg](screenshots/browser-troyedwardsjr-z2rs.jpg)
- [scripts/backup_browser.py](scripts/backup_browser.py)
- [scripts/backup_browser.sh](scripts/backup_browser.sh)

</details>



## Purpose and Scope
This page details the technical architecture, naming conventions, and data flow governing screenshot and asset management within `awesome-decomp-games`. It covers how visual assets are organized in the `screenshots/` directory, how they map through `data/media.json`, and how browser mirrors and backups are orchestrated via `scripts/backup_browser.py` and supporting shell utilities.

Sources: [data/media.json:1-187](), [scripts/backup_browser.py:1-122]()

---

## 1. Naming Conventions & File Organization

Visual assets are stored centrally in the `screenshots/` directory at the repository root. The pipeline employs two primary naming conventions to distinguish between native decompilation/source port entries and web-based browser ports:

1. **Repository/Native Entries (`owner-repo.jpg`)**:
   Derived from the normalized GitHub owner and repository name of the target project. For example, HarbourMasters' Shipwright maps to `screenshots/harbourmasters-shipwright.jpg` [data/media.json:2-5](), and Zelda64Recomp maps to `screenshots/zelda64recomp-zelda64recomp.jpg` [data/media.json:17-20]().
2. **Browser Port Entries (`browser-*.jpg`)**:
   Reserved for web ports, emulation sites, or mirrored browser experiences. These often include specific identifiers or mirror suffixes, such as `screenshots/browser-cuphead.jpg` [screenshots/browser-cuphead.jpg:1-22](), `screenshots/browser-kino-der-toten-theeagler1234-mirror.jpg` [screenshots/browser-kino-der-toten-theeagler1234-mirror.jpg:1-20](), or `screenshots/browser-troyedwardsjr-z2rs.jpg` [screenshots/browser-troyedwardsjr-z2rs.jpg:1-2()/].

Sources: [data/media.json:1-187](), [screenshots/browser-cuphead.jpg:1-22](), [screenshots/browser-kino-der-toten-theeagler1234-mirror.jpg:1-20]()

---

## 2. Media Mapping and Metadata Schema

Screenshots are not mapped directly inside raw game lists; instead, they are bound via `data/media.json`, which indexes entries by their primary upstream repository URL [data/media.json:1-16]. 

Each entry in `data/media.json` maintains a strict metadata schema containing scoring, review status, dimensions, and source tracing:
- `top_pick`: Integer ranking for featured entries (e.g., `1` for Shipwright) [data/media.json:3]().
- `note`: Curated description [data/media.json:4]().
- `screenshot`: Relative path to the local asset in `screenshots/` [data/media.json:5]().
- `screenshot_score`: Quality metric assigned to the asset [data/media.json:6]().
- `screenshot_source`: Upstream URL or CDN from which the image was harvested [data/media.json:7]().
- `screenshot_size`: Resolution array `[width, height]` [data/media.json:8-11]().
- `locked`: Boolean flag preventing automated overwrites [data/media.json:14]().
- `screenshot_reviewed`: Boolean confirming human or pipeline verification [data/media.json:15]().

### Diagram: Media Mapping Architecture (Natural Language to Code Entity)
```mermaid
graph TD
    A["UpstreamRepositoryURL"] --> B["data/media.json"]
    B --> C["screenshots/harbourmasters-shipwright.jpg"]
    B --> D["screenshots/browser-cuphead.jpg"]
    B --> E["MetadataStore"]
    
    sub:CodeEntities
    E --> F["screenshot_score"]
    E --> G["screenshot_size"]
    E --> H["locked_flag"]
    E --> I["screenshot_reviewed"]
```
Sources: [data/media.json:1-187]()

---

## 3. Browser Backups and Mirroring Pipeline

For web-based ports, local asset archiving and container mirroring are handled by `scripts/backup_browser.py` [scripts/backup_browser.py:1-122]() and invoked via `scripts/backup_browser.sh` [scripts/backup_browser.sh:1-6](). 

### Pipeline Data Flow and Execution
1. **Target Discovery**: `main()` loads `data/games.json` and filters for browser-playable entries lacking a local backup in `/workspace/sites` [scripts/backup_browser.py:93-98]().
2. **Disk Safety Checks**: Before mirroring, `free()` checks available disk space against `MIN_FREE` (10 GB) to prevent filling the host environment [scripts/backup_browser.py:55-61]().
3. **Mirroring and Localization**: `backup()` executes local mirroring scripts, tracks asset sizes (`du()`), analyzes resource types (`assets()`), and localizes dependencies [scripts/backup_browser.py:58-91]().
4. **Status Ledger**: Results, errors, asset sizes, and external hosts are written as JSON lines to `${SITES}/logs/backup_status.jsonl` [scripts/backup_browser.py:89-90]().

### Diagram: Backup Pipeline Control Flow
```mermaid
graph TD
    A["scripts/backup_browser.sh"] --> B["scripts/backup_browser.py"]
    B --> C["games.json"]
    B --> D["free()"]
    B --> E["backup()"]
    E --> F["mirror.sh"]
    E --> G["fill.py"]
    E --> H["localize.py"]
    E --> I["repair.py"]
    I --> J["backup_status.jsonl"]
```
Sources: [scripts/backup_browser.sh:1-6](), [scripts/backup_browser.py:1-122]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/additions.json](data/additions.json)
- [data/browser_status.json](data/browser_status.json)
- [data/dropped.json](data/dropped.json)
- [data/overrides.json](data/overrides.json)
- [scripts/build.py](scripts/build.py)

</details>



## Purpose and Scope
This page defines domain terminology, architecture jargon, scoring keys, dataset schema attributes, and automated curation drop reasons used across the `awesome-decomp-games` codebase. It serves as a technical reference linking high-level community concepts to specific implementation functions and data structures in files such as `scripts/build.py`, `data/games.json`, and `data/dropped.json`.

Sources: [scripts/build.py:1-114](), [data/dropped.json:1-224]()

---

## Core Domain & Technical Jargon

### Decompilation
The process of translating compiled machine code (binaries, ROMs, or executables) back into human-readable source code (usually C or C++) using reverse engineering tools like Ghidra or IDA Pro. In the dataset, decompilations are classified via `classify()` when matching hints or keywords are detected [scripts/build.py:41]().

Sources: [scripts/build.py:30-44]()

### Static Recompilation (Static Recomp)
A technique where console or PC binaries are statically translated into native machine code (x86-64/ARM) ahead of time, rather than emulated instruction-by-instruction at runtime. Frameworks like `N64Recomp`, `XenonRecomp`, and `ReXGlue` are categorized under the `static-recomp` topic [scripts/build.py:11-12]().

Sources: [scripts/build.py:11-19]()

### Source Port
A native application built on top of recovered game source code or a completed decompilation, refactored to run natively on modern operating systems and hardware platforms with improved rendering, input handling, and bug fixes [scripts/build.py:13]().

Sources: [scripts/build.py:11-19]()

### Engine Remake
A clean-room or reverse-engineered reimplementation of a game's engine written from scratch. These projects implement modern graphics pipelines (such as Vulkan, Wgpu, or modern OpenGL) and typically require the end user to supply original game assets ("BYO assets") [scripts/build.py:14]().

Sources: [scripts/build.py:11-19]()

### Browser Port & WASM
A version of a game or engine port compiled to WebAssembly (`WASM`) and JavaScript via Emscripten or similar toolchains, allowing execution directly inside web browsers without external installations. Browser ports are checked for health via `browser_check.py` and indexed in `data/browser_status.json` [data/browser_status.json:1-235]().

Sources: [scripts/browser_status.json:1-235](), [scripts/build.py:34-36]()

### BYO Assets (Bring Your Own Assets)
A legal and architectural pattern where source ports, engine remakes, and static recompilers provide only the executable engine code while requiring the user to legally extract and supply proprietary asset files (ROMs, WADs, `.big` files, or `.pck` files) from an officially purchased copy of the game.

Sources: [data/additions.json:70-101]()

---

## Ecosystem Projects & Integrations

### libsm64
`libsm64` is an integration library derived from the *Super Mario 64* decompilation project (`sm64-port`). It encapsulates Mario's character controller, movement physics, animations, and collision code so that external game engines and mods (such as Minecraft, Garry's Mod, Elden Ring, and GTA San Andreas) can embed Mario as a playable guest character [data/additions.json:103-160]().

Sources: [data/additions.json:103-160]()

### Quiver
An upstream metadata aggregator and launcher ecosystem (`quiver-launcher`) that indexes modern decompilation, recompilation, and source-port releases [data/additions.json:70-77](). Projects ingested exclusively from Quiver with low star counts are subject to strict filtering rules in `scripts/build.py` [data/dropped.json:1-224]().

Sources: [data/dropped.json:1-224](), [data/additions.json:70-77]()

### Unbaked
An upstream source directory or tracker index of early-stage or unpolished game decompilations and ports. Entries sourced solely from unbaked lists are filtered out if they have fewer than 10 stars or lack repository metadata [data/dropped.json:180]().

Sources: [data/dropped.json:180]()

### portsdr
An upstream source repository or registry containing community-curated lists of game source ports and native ports, integrated into the pipeline during source ingestion phases.

Sources: [scripts/refresh]()

### recomp.fyi
An external tracking directory for static recompilation projects. Entries sourced only from `recomp.fyi` that fail star thresholds (<10 stars) or represent forks are pruned during classification [data/dropped.json:102]().

Sources: [data/dropped.json:102]()

---

## Metadata Schema & Rating Metrics

### `top_pick`
A boolean curation flag assigned to exceptional, highly stable, and fully playable projects. Top picks receive prominent placement in generated documentation and the web interface [scripts/build.py:1-114]().

Sources: [scripts/build.py:1-114]()

### `inactive_cutoff`
A time-based threshold calculated using `years_since()` [scripts/build.py:46-49]() that determines when a project's lack of recent git commits pushes it into the inactive section of the index and README.

Sources: [scripts/build.py:46-49]()

### Ratings Axes
The scoring function `rate(e)` evaluates four distinct axes, normalized from 1 to 5, combining them into a weighted composite `score` [scripts/build.py:51-92]():
- **`playability`**: Assesses whether an end user can successfully run and play the game based on release status, progress percentages, and link health [scripts/build.py:74-89]().
- **`completeness`**: Measures development progress, percentage milestones, and match ratios against original binaries [scripts/build.py:62-73]().
- **`activity`**: Quantifies maintenance velocity using the time elapsed since the last commit (`last_commit`) [scripts/build.py:55-57]().
- **`popularity`**: Tiered metric based on GitHub stargazer counts (`stars`) [scripts/build.py:58-60]().

The final score formula is computed as:
$$\text{score} = \text{round}(0.35 \times \text{play} + 0.25 \times \text{comp} + 0.2 \times \text{act} + 0.2 \times \text{pop}, 2)$$
With an AI-generated penalty applied if applicable [scripts/build.py:90-91]().

Sources: [scripts/build.py:51-92]()

### `mod_group`
A categorization string grouping mods and game mashups by their underlying technology or host framework (e.g., `"libsm64 / SM64 decomp"`, `"Doom ports"`, `"Rust rewrites"`) [scripts/build.py:21](), [data/additions.json:116]().

Sources: [scripts/build.py:21](), [data/additions.json:116]()

### `game_key`
A normalized string identifier used in overrides (`data/overrides.json`) and dataset entries to uniquely link source ports or recompilations back to their canonical parent game title (e.g., `"mariokart64"`, `"thelegendofzeldatwilightprincess"`) [data/overrides.json:149-160]().

Sources: [data/overrides.json:149-160]()

### `screenshot_score` & `locked`
Screenshot metadata properties where `screenshot_score` rates visual quality and representation, and `locked` prevents automated media refresh pipelines from overwriting a manually curated screenshot [scripts/build.py:1-114]().

Sources: [scripts/build.py:1-114]()

### `ai_flag`
A boolean property assigned to entries generated, assisted, or reconstructed via AI tools (such as LLM-generated Three.js web ports), which incurs a score penalty (`score = round(score - 0.2, 2)`) in `rate()` [data/additions.json:36](), [scripts/build.py:91]().

Sources: [data/additions.json:36](), [scripts/build.py:91]()

---

## Curation Audit Ledger & Drop Reasons

The pipeline logs rejected candidate repositories into `data/dropped.json` [data/dropped.json:1-224](). Common drop reasons include:
- **`quiver-only, <100 stars`**: The project was found solely via the Quiver aggregator but failed to meet the 100-star visibility threshold [data/dropped.json:6]().
- **`awesome-game-remakes-only, <20 stars`**: Excluded because it belongs to general remake lists and has fewer than 20 stars [data/dropped.json:36]().
- **`recomp.fyi-only, <10 stars or fork`**: Rejected because it was listed only on `recomp.fyi` and is either an inactive fork or lacks sufficient community traction (<10 stars) [data/dropped.json:102]().
- **`dead link`**: The repository URL returned an HTTP error status (such as `404 Not Found`) and could not be verified [data/dropped.json:120]().
- **`unbaked-only, <10 stars, fork or not on GitHub`**: Disqualified for being unbaked-only with negligible stars or missing standard repository hosting [data/dropped.json:180]().

Sources: [data/dropped.json:1-224]()

---

## Architecture-to-Code Mapping Diagrams

### Diagram 1: Classification & Rating Pipeline Mapping
Bridging natural language classification terms to Python functions in `scripts/build.py`.

```mermaid
graph TD
    A["Raw Enriched Records"] --> B["classify(r, text, tu)"]
    B --> C["Static Recomp ('static-recomp')"]
    B --> D["Source Port ('source-port')"]
    B --> E["Engine Remake ('engine-remake')"]
    B --> F["Browser Port ('browser-port')"]
    B --> G["Decompilation ('decompilation')"]
    
    C --> H["rate(e) Function"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["Axis 1: playability"]
    H --> J["Axis 2: completeness"]
    H --> K["Axis 3: activity"]
    H --> L["Axis 4: popularity"]
    
    I --> M["Weighted Score Formula"]
    J --> M
    K --> M
    L --> M
    
    M --> N["data/games.json Output"]

    subnote1[scripts/build.py:30-44]
    subnote2[scripts/build.py:51-92]
```
Sources: [scripts/build.py:30-92]()

### Diagram 2: Upstream Source Ingestion to Drop Ledger Mapping
Mapping upstream metadata feeds and drop reasons to audit structures.

```mermaid
graph TD
    A["Upstream Feeds"] --> B["fetch_quiver.py"]
    A --> C["fetch_unbaked.py"]
    A --> D["fetch_portsdr.py"]
    
    B --> E["raw/ Directory"]
    C --> E
    D --> E
    
    E --> F["collect.py & enrich.py"]
    F --> G["scripts/build.py Validation"]
    
    G --> H{"Pass Curation Criteria?"}
    
    H -->|Yes| I["data/enriched.json -> data/games.json"]
    H -->|No| J["data/dropped.json Audit Log"]
    
    J --> K["quiver-only, <100 stars"]
    J --> L["awesome-game-remakes-only, <20 stars"]
    J --> M["recomp.fyi-only, <10 stars or fork"]
    J --> N["dead link"]

    subnote3[data/dropped.json:1-224]
    subnote4[scripts/build.py:94-114]
```
Sources: [data/dropped.json:1-224](), [scripts/build.py:94-114]()