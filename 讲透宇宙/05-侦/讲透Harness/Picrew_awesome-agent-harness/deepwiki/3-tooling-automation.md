<!-- source: DeepWiki mcp.deepwiki.com · repo Picrew/awesome-agent-harness · page 3 Tooling & Automation · fetched 2026-11-13 -->

# Tooling & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/verification/2026-04-08.md](reports/verification/2026-04-08.md)
- [scripts/render_readme.py](scripts/render_readme.py)
- [scripts/sync_github_metadata.py](scripts/sync_github_metadata.py)
- [scripts/verify_catalog.py](scripts/verify_catalog.py)

</details>



The **Awesome Agent Harness** repository employs a data-driven pipeline to manage its curated catalog. Rather than manually editing Markdown files, maintainers update a central YAML database, and a suite of Python scripts handles documentation rendering, integrity verification, and metadata synchronization.

This automation ensures that the bilingual READMEs stay in sync, GitHub star counts remain fresh, and all links are periodically checked for rot.

## Pipeline Overview

The automation pipeline revolves around `data/projects.yaml` [scripts/render_readme.py:12-12](). The following diagram illustrates the flow of data from the source YAML through the various scripts to the final output artifacts.

### Data Flow & System Components
```mermaid
graph TD
    subgraph "Natural Language Space"
        PY["data/projects.yaml"]
        RM_EN["README.md"]
        RM_ZH["README_zh.md"]
        REPORTS["reports/verification/*.md"]
    end

    subgraph "Code Entity Space (scripts/)"
        SYNC["sync_github_metadata.py"]
        VERIFY["verify_catalog.py"]
        RENDER["render_readme.py"]
    end

    subgraph "External Sources"
        GH_API["GitHub API / gh CLI"]
        WEB["External URLs"]
    end

    PY -->|"loads data"| SYNC
    GH_API -->|"provides metadata"| SYNC
    SYNC -->|"updates stars/dates"| PY

    PY -->|"validates schema"| VERIFY
    VERIFY -->|"checks reachability"| WEB
    VERIFY -->|"generates"| REPORTS

    PY -->|"reads entries"| RENDER
    RENDER -->|"generates EN"| RM_EN
    RENDER -->|"generates ZH"| RM_ZH
    
    VERIFY -.->|"calls render_readmes()"| RENDER
```
**Sources:** [scripts/render_readme.py:11-15](), [scripts/verify_catalog.py:17-27](), [scripts/sync_github_metadata.py:19-21]()

---

## Core Automation Scripts

### 3.1. render_readme.py — Documentation Generator
This script is the primary renderer for the repository. It transforms the structured data in `projects.yaml` into the user-facing `README.md` (English) and `README_zh.md` (Chinese). 

Key responsibilities include:
*   **Bilingual Rendering:** Generating synchronized documentation in two languages [scripts/render_readme.py:118-118]().
*   **Star Badges:** Converting numeric star counts into visual Shields.io badges [scripts/render_readme.py:106-115]().
*   **Deterministic Sorting:** Sorting entries by star count (descending) within their respective categories [scripts/render_readme.py:84-84]().
*   **Featured Blogs:** Promoting specific high-value readings to the "Featured Harness Blogs" section [scripts/render_readme.py:89-98]().

For details, see [render_readme.py — Documentation Generator](#3.1).

### 3.2. verify_catalog.py — Integrity & Link Checker
The verification script acts as a gatekeeper for data quality. It is used both locally by maintainers and in CI/CD environments to ensure the catalog meets strict structural and health standards.

Key responsibilities include:
*   **Schema Validation:** Ensuring every entry contains the `REQUIRED_ENTRY_FIELDS` [scripts/verify_catalog.py:112-115]().
*   **URL Health:** Using a `ThreadPoolExecutor` to perform multi-threaded reachability checks on all links [scripts/verify_catalog.py:179-182]().
*   **Ratio Enforcement:** Verifying that at least 90% of entries in project categories are hosted on GitHub [scripts/verify_catalog.py:154-158]().
*   **Report Generation:** Outputting detailed Markdown reports to `reports/verification/` [scripts/verify_catalog.py:27-27]().

For details, see [verify_catalog.py — Integrity & Link Checker](#3.2).

### 3.3. sync_github_metadata.py — Metadata Sync
This script keeps the catalog's metrics current by interfacing with the GitHub ecosystem. It ensures that the `stars_snapshot` and `updated_at` fields reflect the actual state of the upstream repositories.

Key responsibilities include:
*   **API Integration:** Fetching data via the GitHub API with a fallback to the `gh` CLI for local environments [scripts/sync_github_metadata.py:88-102]().
*   **Status Tracking:** Detecting if a repository has been archived or made private [scripts/sync_github_metadata.py:163-166]().
*   **License Normalization:** Extracting and standardizing SPDX license identifiers [scripts/sync_github_metadata.py:105-109]().
*   **In-place Updates:** Modifying `projects.yaml` while maintaining a deterministic sort order [scripts/sync_github_metadata.py:170-183]().

For details, see [sync_github_metadata.py — Metadata Sync](#3.3).

---

## Automation Logic & Constraints

The tooling enforces several logic constraints to maintain the "Awesome" list's quality bar. The following diagram maps these logical checks to the functions and variables defined in the scripts.

### Logic Mapping: Natural Language to Code Entities
| Constraint / Requirement | Code Entity (Function/Variable) | File Path |
| :--- | :--- | :--- |
| **Minimum Quality Bar** | `REQUIRED_ENTRY_FIELDS` | [scripts/render_readme.py:25-35]() |
| **Bilingual Support** | `render_readmes(catalog)` | [scripts/render_readme.py:118-118]() |
| **GitHub Dominance** | `github_ratio(entries)` | [scripts/render_readme.py:66-70]() |
| **Link Health** | `check_url(url, timeout)` | [scripts/verify_catalog.py:44-44]() |
| **Stale Detection** | `threshold = today - timedelta(days=365)` | [scripts/verify_catalog.py:130-131]() |
| **API Resilience** | `fetch_repo_with_retry(owner, repo, token)` | [scripts/sync_github_metadata.py:88-88]() |

**Sources:** [scripts/render_readme.py:25-118](), [scripts/verify_catalog.py:44-131](), [scripts/sync_github_metadata.py:88-88]()

---

