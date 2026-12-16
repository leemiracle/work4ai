<!-- source: DeepWiki mcp.deepwiki.com · repo vinta/awesome-python · page 4 Website Infrastructure · fetched 2026-11-19 -->

# Website Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [Makefile](Makefile)
- [website/build.py](website/build.py)

</details>



## Purpose and Scope

This document describes the technical infrastructure for the **awesome-python.com** website. The site is a high-performance static website generated from the repository's `README.md` and enriched with live data from the GitHub API. It covers the build pipeline, the frontend architecture, and the automated CI/CD workflows that maintain the site.

For details on contributing to the list content, see [Contribution Guide](#3).

## System Overview

The infrastructure transforms the curated Markdown list into a searchable, categorized, and star-ranked web application. The process involves parsing Markdown, fetching external metadata, and rendering templates into a static structure suitable for GitHub Pages hosting.

```mermaid
flowchart TD
    subgraph "Data Sources"
        README["README.md (Curated List)"]
        STARS_JSON["github_stars.json (API Cache)"]
    end

    subgraph "Build Engine"
        BUILD_PY["build.py (Main Script)"]
        PARSER["readme_parser.py"]
        JINJA["Jinja2 Templates"]
    end

    subgraph "Output"
        HTML["Static HTML Files"]
        SITEMAP["sitemap.xml"]
        LLMS["llms.txt"]
    end

    README --> PARSER
    PARSER --> BUILD_PY
    STARS_JSON --> BUILD_PY
    BUILD_PY --> JINJA
    JINJA --> HTML
    BUILD_PY --> SITEMAP
    BUILD_PY --> LLMS
```

Sources: [website/build.py:2-15](), [website/build.py:227-228]()

## Core Infrastructure Components

The website is powered by a custom Python-based static site generator rather than generic tools like MkDocs.

| Component | Logic Provider | Purpose |
|-----------|----------------|---------|
| **Build Engine** | `build.py` | Orchestrates parsing, data merging, and HTML generation. |
| **Parser** | `readme_parser.py` | Converts Markdown sections and bullet points into structured objects. |
| **Metadata Fetcher** | `fetch_github_stars.py` | Queries GitHub API for repository stars and commit dates. |
| **Frontend** | Jinja2 + CSS/JS | Provides the UI, including search and responsive layouts. |
| **CI/CD** | GitHub Actions | Automates nightly builds and PR validation. |

Sources: [website/build.py:14-15](), [Makefile:7-33]()

## Static Site Generator

The build process is managed by `website/build.py`. It uses `readme_parser.py` to transform `README.md` into a collection of `ParsedSection` and `ParsedGroup` objects [website/build.py:15](). These are then mapped to `TemplateEntry` and `TemplateCategory` models for the frontend [website/build.py:46-67]().

For details, see [Static Site Generator](#4.1).

### Star-Ranking and Sorting
The build engine implements a three-tier sorting logic in `sort_entries` to ensure high-quality resources appear first:
1. **Starred entries**: Sorted by GitHub star count (descending).
2. **Built-ins**: Standard library modules or Python-internal docs.
3. **Others**: Non-starred external links, sorted alphabetically.

```mermaid
flowchart TD
    ENTRY["TemplateEntry"] --> IS_STARRED{"Has Stars?"}
    IS_STARRED -- "Yes" --> TIER0["Tier 0: Sort by Stars DESC"]
    IS_STARRED -- "No" --> IS_BUILTIN{"Is Built-in?"}
    IS_BUILTIN -- "Yes" --> TIER1["Tier 1: Sort by Name ASC"]
    IS_BUILTIN -- "No" --> TIER2["Tier 2: Sort by Name ASC"]
```

Sources: [website/build.py:98-114]()

## Frontend: Templates and Styles

The website uses a modern, responsive design defined in `website/templates/`. The layout is built around a "shell" concept with a persistent sidebar and a main content area.

- **Jinja2 Hierarchy**: A `base.html` defines the shell, while `index.html` and `category.html` extend it.
- **Design System**: Uses an editorial typography pairing (Cormorant Garamond and Manrope) and a warm OKLCH-based color palette.
- **Client-side Interactivity**: A JavaScript controller handles real-time search filtering and sorting without page reloads.

For details, see [Frontend: Templates and Styles](#4.2).

## GitHub Stars Data Pipeline

To provide social proof, the build pipeline integrates live GitHub metrics. The script `fetch_github_stars.py` iterates through all repository URLs found in the README, fetches their star counts via the GitHub API, and caches them in `website/data/github_stars.json`.

- **Caching**: GitHub Actions caches this JSON file to stay within API rate limits [ .github/workflows/deploy-website.yml:44-51]().
- **Source Detection**: `detect_source_type` identifies if a link is GitHub, GitLab, Bitbucket, or a "Built-in" Python doc [website/build.py:70-80]().

For details, see [GitHub Stars Fetcher and Data Pipeline](#4.3).

## CI/CD and Developer Tooling

The infrastructure is fully automated using GitHub Actions and a `Makefile`.

### Deployment Pipeline
The `deploy-website.yml` workflow runs on every push to `master` and on a nightly schedule (`0 0 * * *`) [ .github/workflows/deploy-website.yml:3-7]().

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant API as GitHub API
    participant Build as build.py
    participant Pages as GitHub Pages

    GHA->>GHA: Restore stars cache
    GHA->>API: fetch_github_stars.py (Update metrics)
    GHA->>GHA: Save updated stars cache
    GHA->>Build: make build (Generate HTML)
    GHA->>Pages: Upload & Deploy website/output/
```

### Developer Commands
The `Makefile` provides a standard interface for local development:
- `make build`: Runs the static site generator [Makefile:22-23]().
- `make preview`: Starts a local server with file watching for live updates [Makefile:25-32]().
- `make test`: Runs the test suite using `pytest` [Makefile:10-11]().

For details, see [CI/CD and Developer Tooling](#4.4).

Sources: [Makefile:1-33](), [.github/workflows/deploy-website.yml:1-84]()

---

