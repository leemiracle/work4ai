<!-- source: DeepWiki mcp.deepwiki.com · repo wilsonfreitas/awesome-quant · page 4 Development and Contribution · fetched 2026-11-19 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides technical guidance for developers and contributors to the **awesome-quant** repository. It covers the local development environment, entry format rules, automated maintenance tooling, and the CI/CD workflow that keeps the curated list and its companion website synchronized.

## Local Development Setup

The project has transitioned to using `uv` for Python package management, requiring Python 3.11 or newer.

### Prerequisites
- **Python 3.11+**: [pyproject.toml:7-7]()
- **uv**: The project uses `uv` for fast dependency resolution and environment management. [CLAUDE.md:27-28]()

### Installation and Execution
To set up the environment and run the core pipeline components:

```bash
# Install dependencies
uv sync --no-install-project

# Run the parser (requires a GitHub token for API calls)
export GITHUB_ACCESS_TOKEN=<your_token>
uv run python parse.py

# Generate the static site locally
uv run python site/generate.py
```
Sources: [CLAUDE.md:26-35](), [.github/workflows/build.yml:22-35]()

### Core Dependencies
The system relies on a minimal set of libraries for data processing and API interaction:
- `PyGithub`: For interacting with the GitHub API to fetch stars and commit dates. [pyproject.toml:9-9]()
- `pandas`: For data manipulation and generating the `projects.csv` intermediate file. [pyproject.toml:10-10]()
- `mypy`: For static type checking. [pyproject.toml:11-11]()

## Project Architecture and Code Entities

The following diagram maps the high-level system components to the specific code entities that implement them.

**System to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language / Content Space"
        README["README.md (Source of Truth)"]
        Guidelines["CONTRIBUTING.md (Rules)"]
    end

    subgraph "Logic & Automation Space"
        Parser["parse.py (Metadata Extractor)"]
        Scraper["cranscrape.py (CRAN-to-GitHub)"]
        SiteGen["site/generate.py (HTML Builder)"]
        TopicSearch["topic.py (Discovery)"]
    end

    subgraph "Data & Output Space"
        ProjCSV["site/projects.csv (Structured Data)"]
        CranCSV["cran.csv (R Metadata)"]
        StaticHTML["site/*.html (Web Content)"]
    end

    README -- "Regex Parsing" --> Parser
    Parser -- "GitHub API" --> ProjCSV
    Scraper -- "Web Scraping" --> CranCSV
    ProjCSV -- "Reads" --> SiteGen
    SiteGen -- "Writes" --> StaticHTML
```
Sources: [CLAUDE.md:11-23](), [parse.py:1-10]() (implied), [site/generate.py:1-10]() (implied)

## Entry Format Rules

The repository enforces strict formatting for entries to ensure the `parse.py` script can correctly extract metadata. The parser uses a specific regex pattern: `^\s*- \[(.*)\]\((.*)\) - (.*)$`. [CLAUDE.md:52-52]()

### Accepted Formats
| Type | Format Requirement |
| :--- | :--- |
| **GitHub** | `- [Name](https://github.com/user/repo) - Description.` |
| **Website + GitHub** | `- [Name](https://site.com) - Description. [GitHub](https://github.com/user/repo)` |
| **CRAN (R)** | `- [Name](https://cran.r-project.org/package=pkg) - Description.` |
| **PyPI (Python)** | `- [name](https://pypi.org/project/pkg/) - Description.` |

**Key Constraints:**
- Descriptions **must** end with a period. [CONTRIBUTING.md:45-45]()
- GitHub URLs are strongly preferred for automated tracking. [CONTRIBUTING.md:44-44]()
- One project per Pull Request. [CONTRIBUTING.md:64-66]()

For more details on entry rules, see [Contributing Guidelines](#4.1).

## Automation and CI/CD Workflow

The project utilizes GitHub Actions and Claude-powered "skills" to maintain the list with minimal manual intervention.

### CI/CD Pipeline (`build.yml`)
The site is automatically updated daily via a cron job or on every push to the `main` branch.

```mermaid
flowchart LR
    Trigger["Push to main / Daily Cron"] --> Setup["Setup Python & uv"]
    Setup --> Parse["Run parse.py (Fetch API Metadata)"]
    Parse --> Generate["Run site/generate.py (Build HTML)"]
    Generate --> Deploy["Deploy to GitHub Pages (gh-pages)"]
```
Sources: [.github/workflows/build.yml:1-41]()

### Maintenance Tools
- **`parse.py`**: The primary engine that converts the markdown list into `site/projects.csv`. [CLAUDE.md:16-16]()
- **`cranscrape.py`**: Maps CRAN packages to their GitHub repositories to enable star/activity tracking. [CLAUDE.md:21-21]()
- **Automation Skills**: Custom tools like `review-pr` and `update-pypi-dates` assist maintainers in validating entries and keeping metadata fresh.

For details on these tools, see [Automation and Maintenance Skills](#4.2).

## Contributing Guidelines
The project maintains high quality standards. Projects must be **active** (commits within 12 months) and **well-documented**. [CONTRIBUTING.md:48-52]()

Detailed rules for submission, including section placement logic and automatic rejection criteria, are documented in the child page:
- **[Contributing Guidelines](#4.1)**

## Automation and Maintenance Skills
Technical documentation for the Claude MCP tools and maintenance scripts used to automate repository tasks can be found here:
- **[Automation and Maintenance Skills](#4.2)**

Sources: [CONTRIBUTING.md:1-83](), [CLAUDE.md:1-53](), [pyproject.toml:1-13]()

---

