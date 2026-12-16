<!-- source: DeepWiki mcp.deepwiki.com · repo hesreallyhim/awesome-claude-code · page 5 Repo Ticker System · fetched 2026-11-13 -->

# Repo Ticker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-repo-ticker.yml](.github/workflows/update-repo-ticker.yml)
- [assets/repo-ticker.svg](assets/repo-ticker.svg)
- [data/repo-ticker-previous.csv](data/repo-ticker-previous.csv)
- [data/repo-ticker.csv](data/repo-ticker.csv)
- [ticker/generate_recently_added_svg.py](ticker/generate_recently_added_svg.py)

</details>



## Purpose and Scope

The Repo Ticker System generates animated SVG tickers that display real-time GitHub repository metrics for Claude Code-related projects. This system operates independently from the main README generation pipeline, running on an automated schedule to fetch repository statistics, calculate daily deltas, and produce three themed SVG files for embedding in documentation.

For information about the main documentation generation process, see [Documentation Generation Pipeline](#4). For details on resource data management, see [Resource Data Management](#3).

---

## System Architecture

The ticker system implements a continuous monitoring workflow that tracks repositories matching Claude Code search criteria, calculating engagement metrics and producing animated visualizations.

### Ticker Data Flow

```mermaid
graph TB
    subgraph "Data Layer"
        CSV_CURRENT["data/repo-ticker.csv"]
        CSV_PREVIOUS["data/repo-ticker-previous.csv"]
    end
    
    subgraph "Automation Layer"
        WORKFLOW[".github/workflows/update-repo-ticker.yml"]
        FETCH["ticker/fetch_repo_ticker_data.py"]
        GENERATE["ticker/generate_ticker_svg.py"]
    end
    
    subgraph "Output Layer"
        SVG_DARK["assets/repo-ticker.svg"]
        SVG_LIGHT["assets/repo-ticker-light.svg"]
        SVG_AWESOME["assets/repo-ticker-awesome.svg"]
    end
    
    subgraph "External APIs"
        GITHUB_API["GitHub Search API"]
    end
    
    WORKFLOW -->|"Every 3 hours"| FETCH
    FETCH -->|"Backup current"| CSV_PREVIOUS
    GITHUB_API -->|"Fetch metrics"| FETCH
    FETCH -->|"Write updated"| CSV_CURRENT
    CSV_CURRENT -->|"Calculate deltas"| GENERATE
    CSV_PREVIOUS -->|"Compare with"| GENERATE
    GENERATE --> SVG_DARK
    GENERATE --> SVG_LIGHT
    GENERATE --> SVG_AWESOME
```

**Sources:** [.github/workflows/update-repo-ticker.yml:1-57](), [data/repo-ticker.csv:1-10]()

---

## Data Collection and Storage

For a deep dive into data management, see [Data Collection Workflow](#5.2).

### CSV Data Schema

The ticker system maintains two CSV files with identical schemas. The `repo-ticker.csv` file stores current metrics while `repo-ticker-previous.csv` holds the previous snapshot for delta calculation [data/repo-ticker.csv:1-75](), [data/repo-ticker-previous.csv:1-75]().

| Column | Type | Description |
|--------|------|-------------|
| `full_name` | string | Repository identifier (owner/repo) |
| `stars` | integer | Current star count |
| `watchers` | integer | Current watcher count |
| `forks` | integer | Current fork count |
| `stars_delta` | integer | Change in stars since previous run |
| `watchers_delta` | integer | Change in watchers since previous run |
| `forks_delta` | integer | Change in forks since previous run |
| `url` | string | GitHub repository URL |

**Sources:** [data/repo-ticker.csv:1-10](), [.github/workflows/update-repo-ticker.yml:32-38]()

---

## SVG Ticker Generation

For a deep dive into the rendering process, see [SVG Generation and Theming](#5.3).

### Three Theme Variants

The system generates three themed SVG files, each with distinct visual styling while maintaining identical animation behavior and data display logic.

| Theme | File | Color Scheme | Target Use Case |
|-------|------|--------------|-----------------|
| Light | `repo-ticker.svg` | Gray/Black on white background [assets/repo-ticker.svg:15-33]() | Default theme, high contrast |
| Dark | `repo-ticker-dark.svg` | White/Gray on dark background | Dark mode documentation |
| Awesome | `repo-ticker-awesome.svg` | Themed palette | Matches Awesome list aesthetic |

### SVG Structure and Animation

Each ticker SVG follows a consistent 900×150px layout with three primary sections:

1.  **Label Panel** (x=0-120): Contains static text "CLAUDE CODE", "PROJECTS", and "Daily Δ" [assets/repo-ticker.svg:26-34]().
2.  **Status Indicator**: A green dot representing live data status [assets/repo-ticker.svg:35-36]().
3.  **Scrolling Ticker Area**: A clipped group using `animateTransform` to move repository items horizontally [assets/repo-ticker.svg:42-56]().

The scrolling content uses a seamless loop by repeating items at the end of the strip [assets/repo-ticker.svg:47-56]().

### Repository Display Pattern

The ticker uses an alternating layout to maximize vertical space:

*   **Pattern A (Top-aligned)**: Repo name at y=32, Owner and Stars at y=64 [assets/repo-ticker.svg:58-68]().
*   **Pattern B (Bottom-aligned)**: Owner and Stars at y=102, Repo name at y=132 [assets/repo-ticker.svg:69-79]().

**Sources:** [assets/repo-ticker.svg:1-130]()

---

## Automation via GitHub Actions

For a deep dive into the automation logic, see [Automation via GitHub Actions](#5.4).

### Workflow Configuration

The `update-repo-ticker.yml` workflow orchestrates the entire ticker update process on a 3-hour schedule [.github/workflows/update-repo-ticker.yml:1-7]().

### Execution Flow

```mermaid
stateDiagram-v2
    [*] --> Checkout
    Checkout --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> BackupData: cp repo-ticker.csv to previous
    
    BackupData --> FetchData: fetch_repo_ticker_data.py
    note right of FetchData: Queries GitHub API
    
    FetchData --> GenerateSVGs: generate_ticker_svg.py
    note right of GenerateSVGs: Updates SVG assets
    
    GenerateSVGs --> CommitPush: git commit [skip ci]
    note right of CommitPush: Commits CSVs and SVGs
    
    CommitPush --> [*]
```

**Sources:** [.github/workflows/update-repo-ticker.yml:13-57]()

### Job Steps

1.  **Backup**: Before fetching new data, the current `repo-ticker.csv` is copied to `repo-ticker-previous.csv` to ensure deltas represent the change since the last successful run [.github/workflows/update-repo-ticker.yml:31-38]().
2.  **Fetch**: The `fetch_repo_ticker_data.py` script is executed to retrieve fresh metrics [.github/workflows/update-repo-ticker.yml:40-44]().
3.  **Commit**: Changes are committed by `github-actions[bot]`. The `[skip ci]` tag is used to prevent recursive workflow triggers [.github/workflows/update-repo-ticker.yml:52-57]().

---

## Integration and Performance

### Performance Characteristics

*   **GitHub API Usage**: The system fetches results by running `ticker/fetch_repo_ticker_data.py` [.github/workflows/update-repo-ticker.yml:44]().
*   **Animation**: The SVG `animateTransform` uses a 54s duration for a smooth, low-CPU scrolling effect [assets/repo-ticker.svg:55]().
*   **Related Carousel**: A separate script `ticker/generate_recently_added_svg.py` generates a stop-slide-stop carousel for recently added resources using a `HOLD_RATIO` of 0.90 [ticker/generate_recently_added_svg.py:33-40]().

**Sources:** [assets/repo-ticker.svg:48-56](), [ticker/generate_recently_added_svg.py:1-40]()

---

