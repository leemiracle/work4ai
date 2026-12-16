<!-- source: DeepWiki mcp.deepwiki.com · repo wilsonfreitas/awesome-quant · page 3 Website Generation System · fetched 2026-11-12 -->

# Website Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [parse.py](parse.py)
- [site/generate.py](site/generate.py)

</details>



This document explains the automated system that generates the `awesome-quant` website from the repository content. It covers the complete pipeline from parsing the `README.md` to the deployment of the static website.

For detailed information on how project metadata is extracted and enriched, see [Data Processing Pipeline](#3.1). For details on the HTML generation and site features, see [Website Structure and Rendering](#3.2).

## Overview

The Website Generation System transforms the curated list in `README.md` into a searchable, filterable static website. The process is automated via GitHub Actions, running on a schedule and on every push to the `main` branch.

**High-Level Website Generation Workflow**

```mermaid
flowchart TD
    subgraph "Input Space"
        README["README.md"]
    end

    subgraph "Logic Space (Code Entities)"
        Parser["parse.py"]
        Generator["site/generate.py"]
    end

    subgraph "Data Space"
        CSV["projects.csv"]
    end

    subgraph "Deployment Space"
        GHA[".github/workflows/build.yml"]
        GHPages["GitHub Pages"]
    end

    README -->|"Parsed by"| Parser
    Parser -->|"Enriches via APIs"| CSV
    CSV -->|"Read by"| Generator
    README -.->|"Fallback if no CSV"| Generator
    Generator -->|"Writes HTML to"| SiteDir["/site folder"]
    GHA -->|"Triggers"| Parser
    GHA -->|"Triggers"| Generator
    SiteDir -->|"Deployed to"| GHPages
```

Sources: [.github/workflows/build.yml:1-41](), [parse.py:157-215](), [site/generate.py:2-7]()

## Build Pipeline Orchestration

The build workflow defined in `.github/workflows/build.yml` orchestrates the environment setup and script execution. It utilizes `uv` for fast Python dependency management and execution.

**Pipeline Execution Sequence**

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions (ubuntu-latest)"
    participant UV as "uv (Package Manager)"
    participant P as "parse.py"
    participant G as "site/generate.py"
    participant DP as "peaceiris/actions-gh-pages"

    GHA->>UV: uv sync --no-install-project
    GHA->>P: uv run python parse.py
    Note over P: Fetches GitHub Stars/Commits
    P-->>GHA: Output: projects.csv
    GHA->>G: uv run python site/generate.py
    Note over G: Generates index.html & assets
    G-->>GHA: Output: /site/index.html
    GHA->>DP: Deploy /site to gh-pages
```

The workflow performs these critical steps:
1. **Environment Setup**: Installs Python 3.x and the `uv` tool [.github/workflows/build.yml:22-25]().
2. **Data Extraction**: Executes `parse.py` while providing a `GITHUB_TOKEN` for API rate-limiting compliance [.github/workflows/build.yml:31-32]().
3. **Site Generation**: Executes `site/generate.py` to build the final static assets [.github/workflows/build.yml:35]().
4. **Deployment**: Uses the `peaceiris/actions-gh-pages` action to push the `site` directory to the `gh-pages` branch [.github/workflows/build.yml:37-40]().

Sources: [.github/workflows/build.yml:18-41]()

## Key System Components

### Metadata Extraction (`parse.py`)
The extraction logic resides in `parse.py`. It uses a multi-threaded approach via the `Project` class (extending `threading.Thread`) to concurrently fetch metadata from the GitHub API, CRAN, and PyPI.

- **Input**: `README.md` content.
- **Processing**: Identifies repository URLs using `extract_repo` [parse.py:16-22]() and fetches star counts/last commit dates via `get_repo_info` [parse.py:141-155]().
- **Output**: A structured `projects.csv` file containing enriched project data.

For more details, see [Data Processing Pipeline](#3.1).

Sources: [parse.py:157-166](), [parse.py:192-194]()

### Static Site Generation (`site/generate.py`)
The rendering logic in `site/generate.py` handles the conversion of structured data into a single-page application (SPA) style interface.

- **Dual Mode**: It can read from `projects.csv` (for full metadata) or parse `README.md` directly for quick local previews [site/generate.py:4-7]().
- **HTML Construction**: It uses `generate_html` to produce the complete HTML document, including embedded CSS and JavaScript for search/filtering [site/generate.py:194-203]().
- **Features**: Implements dark mode, tag-based filtering (GitHub, CRAN, PyPI), and real-time search [site/generate.py:146-191]().

For more details, see [Website Structure and Rendering](#3.2).

Sources: [site/generate.py:110-136](), [site/generate.py:194-203]()

## Deployment Environment

The system is configured to maintain high availability and up-to-date data:

| Feature | Implementation |
| :--- | :--- |
| **Automation** | GitHub Actions Workflow [`.github/workflows/build.yml`]() |
| **Schedule** | Daily at 01:00 UTC [`0 1 * * *`]() |
| **Triggers** | On push to `main` branch or changes to `README.md`, `parse.py`, or `site/` [`.github/workflows/build.yml:3-11`]() |
| **Hosting** | GitHub Pages [`.github/workflows/build.yml:36-40`]() |
| **Concurrency** | `cancel-in-progress: true` to prevent redundant builds [`.github/workflows/build.yml:13-15`]() |

Sources: [.github/workflows/build.yml:3-15]()

---

