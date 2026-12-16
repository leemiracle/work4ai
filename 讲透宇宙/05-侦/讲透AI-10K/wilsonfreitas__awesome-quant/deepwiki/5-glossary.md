<!-- source: DeepWiki mcp.deepwiki.com · repo wilsonfreitas/awesome-quant · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/review-pr/SKILL.md](.claude/skills/review-pr/SKILL.md)
- [.claude/skills/update-pypi-dates/README.md](.claude/skills/update-pypi-dates/README.md)
- [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py](.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [parse.py](parse.py)
- [site/generate.py](site/generate.py)

</details>



This glossary defines codebase-specific terms, quantitative finance jargon, and domain concepts used within the `awesome-quant` repository. It serves as a technical reference for engineers onboarding to the project's data pipeline and website generation system.

## Core Project Terms

### Entry
A single resource (library, framework, or book) listed in the `README.md`. An entry must follow a specific Markdown format to be correctly parsed by the automation tools.
*   **Implementation**: Parsed using regex in `parse.py` [parse.py:157-170]() and `site/generate.py` [site/generate.py:34-34]().
*   **Validation**: The `review-pr` skill enforces strict formatting rules (e.g., descriptions must end with a period) [ .claude/skills/review-pr/SKILL.md:67-75]().

### Slug / Slugify
The process of converting a human-readable string (like a category name "Trading & Backtesting") into a URL-friendly, lowercase, hyphenated string ("trading-backtesting").
*   **Functions**: `slugify(text)` is implemented in both the parser [parse.py:131-138]() and the site generator [site/generate.py:16-23]().

### Project Thread
A worker class used to parallelize the fetching of metadata (GitHub stars, last commit dates) for multiple entries simultaneously.
*   **Class**: `Project(Thread)` in [parse.py:157-159]().
*   **Data Flow**: The `run()` method extracts URLs, determines the source (GitHub, CRAN, PyPI), and populates a dictionary of metadata [parse.py:166-210]().

---

## Technical Domain Concepts

### CRAN (Comprehensive R Archive Network)
The primary package repository for the R programming language. The pipeline scrapes CRAN pages to find "Published" dates and associated GitHub repositories for R-based quant tools.
*   **Logic**: Handled by the `CranParser(HTMLParser)` class [parse.py:50-89]().
*   **Function**: `get_cran_info(url)` [parse.py:34-44]().

### PyPI (Python Package Index)
The official software repository for Python. The pipeline uses the PyPI JSON API to synchronize "Last Updated" metadata for Python libraries.
*   **API Interaction**: `get_pypi_last_updated(url)` [parse.py:100-112]().
*   **Automation**: A dedicated skill `check_pypi_dates.py` monitors specific packages like `tushare` and `qfrm` to update the README automatically [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:16-21]().

### GitHub Metadata
Data retrieved via the GitHub API, specifically `stargazers_count` and the date of the most recent commit.
*   **Logic**: `get_repo_info(repo)` uses the `PyGithub` library to fetch these metrics [parse.py:141-155]().

---

## System Architecture Diagrams

### Data Extraction Flow
The following diagram illustrates how the system bridges natural language entries in `README.md` to structured data entities used in the pipeline.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "README.md (Markdown Space)"
        A["- [Project](URL) - Description."] --> B["Markdown String"]
    end

    subgraph "parse.py (Code Entity Space)"
        B --> C["re_entry / _match"]
        C --> D["Project(Thread) Class"]
        D --> E["get_repo_info()"]
        D --> F["get_cran_info()"]
        D --> G["get_pypi_last_updated()"]
    end

    subgraph "Output Space"
        E & F & G --> H["projects.csv"]
    end
```
**Sources**: [README.md:32-42](), [parse.py:157-210](), [site/generate.py:34-34]()

### Website Generation Pipeline
This diagram shows the relationship between the data processing scripts and the final static site output.

**Site Generation Entity Relationship**
```mermaid
graph LR
    subgraph "Input Data"
        R["README.md"]
        C["projects.csv"]
    end

    subgraph "Processing Logic (site/generate.py)"
        R --> P["parse_readme()"]
        C --> L["load_csv()"]
        P & L --> G["generate_html()"]
        G --> B["build_tags_html()"]
    end

    subgraph "Deployment"
        B --> S["site/index.html"]
        S --> GH["GitHub Pages"]
    end
```
**Sources**: [site/generate.py:26-28](), [site/generate.py:110-111](), [site/generate.py:194-195](), [.github/workflows/build.yml:33-40]()

---

## Quant Finance Jargon in Codebase

| Term | Context in Codebase | Reference |
| :--- | :--- | :--- |
| **Backtesting** | A major category for Python and R resources. | [README.md:83-83]() |
| **Greeks** | Mentioned in descriptions for pricing libraries like `vollib`. | [README.md:50-50]() |
| **Implied Volatility** | Targeted by libraries such as `Pyderivatives` and `fypy`. | [README.md:71-72]() |
| **Fixed Income** | Category for pricing bonds and IRS (Interest Rate Swaps). | [README.md:70-70]() |
| **SABR Model** | Specifically implemented in the `pysabr` library. | [README.md:56-56]() |

**Sources**: [README.md:50-83]()

---

## Automation Skills

### review-pr
A Claude-powered automation that validates incoming Pull Requests against repository standards.
*   **File**: [.claude/skills/review-pr/SKILL.md:1-7]()
*   **Key Tool**: Uses `mcp__github__pull_request_read` to analyze diffs [.claude/skills/review-pr/SKILL.md:22-24]().

### update-pypi-dates
A maintenance script that ensures PyPI-hosted projects reflect their latest activity in the README.
*   **File**: [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:1-4]()
*   **Logic**: Compares `upload_time_iso_8601` from PyPI with the existing `(Last updated: ...)` string in the README [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:88-105]().

**Sources**: [.claude/skills/review-pr/SKILL.md](), [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py]()