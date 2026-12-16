<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 5 Automated Update Pipeline · fetched 2026-11-12 -->

# Automated Update Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/database_update.yml](.github/workflows/database_update.yml)
- [.github/workflows/linting.yml](.github/workflows/linting.yml)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_invariants.py](tests/test_invariants.py)
- [uv.lock](uv.lock)

</details>



The Automated Update Pipeline is a GitHub Actions-based system that maintains the freshness and quality of the FinanceDatabase through weekly automated data updates, compression, categorization, and validation. This pipeline ensures that the database remains current with US stock market changes while enforcing data quality standards through multiple validation gates.

**Scope**: This page provides an overview of the automation architecture, job sequencing, and trigger patterns. For detailed information about specific components:
- Database update logic and GICS inference: see [Database Update Workflow](#5.1)
- Compression and categorization file generation: see [Data Processing Jobs](#5.2)
- Quality validation and linting: see [Quality Assurance](#5.3)

## Workflow Architecture

The pipeline consists of three GitHub Actions workflows that execute on different triggers to maintain database integrity and code quality:

```mermaid
graph TB
    subgraph "Triggers"
        CRON["Sunday 12:00 UTC<br/>(schedule)"]
        PUSH["Push to main<br/>(manual)"]
        PR["Pull Request<br/>(code review)"]
    end
    
    subgraph "Database Update Workflow<br/>.github/workflows/database_update.yml"
        JOB1["Add-New-Ticker<br/>Fetch & Process Data"]
        JOB2["Update-Compression-Files<br/>Generate .bz2 files"]
        JOB3["Update-Categorization-Files<br/>Generate .gzip files"]
        JOB4["Check-GICS-Categorisation<br/>Validate GICS hierarchy"]
    end
    
    subgraph "Linting Workflow<br/>.github/workflows/linting.yml"
        LINT1["code-linting<br/>black, ruff"]
        LINT2["markdown-link-check<br/>Markdown validation"]
    end
    
    subgraph "Testing Workflow<br/>.github/workflows/testing.yml"
        TEST["test<br/>pytest suite"]
        VALIDATE_IDENTIFIERS["validate-identifiers<br/>stdnum validation"]
    end
    
    CRON --> JOB1
    PUSH --> JOB1
    PUSH --> LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS
    PR --> LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS
    
    JOB1 --> JOB2
    JOB2 --> JOB3
    JOB3 --> JOB4
    
    JOB4 -->|Pass| COMMIT["Commit to main"]
    JOB4 -->|Fail| ABORT["Pipeline Abort"]
    
    LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS -->|All Pass| MERGE["Allow Merge"]
    LINT1 & LINT2 & TEST & VALIDATE_IDENTIFIERS -->|Any Fail| BLOCK["Block Merge"]
```

**Sources**: [.github/workflows/database_update.yml:1-393](), [.github/workflows/linting.yml:1-45](), [.github/workflows/testing.yml:1-57]()

## Job Dependency Chain

The `database_update.yml` workflow orchestrates four sequential jobs with explicit dependencies to ensure data flows correctly through the transformation pipeline:

| Job Name | Dependencies | Purpose | Outputs |
|----------|-------------|---------|---------|
| `Add-New-Ticker` | None | Fetch data from external APIs, calculate market caps, infer GICS categories | Updated `database/equities.csv` |
| `Update-Compression-Files` | `Add-New-Ticker` | Compress all CSV files to bzip2 format | Seven `*.bz2` files in `compression/` |
| `Update-Categorization-Files` | `Add-New-Ticker`, `Update-Compression-Files` | Extract unique category values from each asset class | Seven `*_categories.gzip` files in `compression/categories/` |
| `Check-GICS-Categorisation` | All previous jobs | Validate GICS hierarchy against authoritative schema | Pass/Fail gate |

The dependency chain is explicitly declared in the workflow YAML using the `needs` keyword:

- `Update-Compression-Files`: `needs: Add-New-Ticker` [.github/workflows/database_update.yml:181]()
- `Update-Categorization-Files`: `needs: [Add-New-Ticker, Update-Compression-Files]` [.github/workflows/database_update.yml:233]()
- `Check-GICS-Categorisation`: `needs: [Add-New-Ticker, Update-Compression-Files, Update-Categorization-Files]` [.github/workflows/database_update.yml:349]()

**Sources**: [.github/workflows/database_update.yml:8-393]()

## Data Transformation Flow

The pipeline transforms external data sources into the compressed formats consumed by the Python package:

```mermaid
flowchart LR
    subgraph "External APIs"
        API1["rreichel3/US-Stock-Symbols<br/>NASDAQ JSON"]
        API2["rreichel3/US-Stock-Symbols<br/>NYSE JSON"]
        API3["rreichel3/US-Stock-Symbols<br/>AMEX JSON"]
    end
    
    subgraph "Add-New-Ticker Job"
        FETCH["pd.read_json()<br/>Fetch exchange data"]
        CALC["calculate_market_cap()<br/>Lines 43-56"]
        INFER["lookup_industry(), lookup_industry_group(), lookup_sector()<br/>Lines 60-110"]
        BUILD["build_new_ticker()<br/>Lines 113-159"]
        MERGE["Update equities DataFrame<br/>Lines 167-175"]
    end
    
    subgraph "Update-Compression-Files Job"
        COMP1["pd.to_csv()<br/>compression='bz2'"]
    end
    
    subgraph "Update-Categorization-Files Job"
        EXTRACT["Extract unique values<br/>per column"]
        COMP2["pd.to_csv()<br/>compression='gzip'"]
    end
    
    subgraph "Check-GICS-Categorisation Job"
        LOAD["Load categories.json<br/>Line 368"]
        VALIDATE["Validate hierarchy<br/>Lines 372-381"]
    end
    
    subgraph "Outputs"
        CSV["database/equities.csv"]
        BZ2["compression/equities.bz2"]
        GZIP["compression/categories/<br/>equities_categories.gzip"]
    end
    
    API1 & API2 & API3 --> FETCH
    FETCH --> CALC
    CALC --> INFER
    INFER --> BUILD
    BUILD --> MERGE
    MERGE --> CSV
    
    CSV --> COMP1
    COMP1 --> BZ2
    
    CSV --> EXTRACT
    EXTRACT --> COMP2
    COMP2 --> GZIP
    
    CSV --> VALIDATE
    LOAD --> VALIDATE
    
    VALIDATE -->|Pass| SUCCESS["Push to GitHub"]
    VALIDATE -->|Fail| FAIL["Raise ValueError"]
```

**Sources**: [.github/workflows/database_update.yml:24-167](), [.github/workflows/database_update.yml:196-219](), [.github/workflows/database_update.yml:248-334](), [.github/workflows/database_update.yml:362-392]()

## Trigger Patterns

The pipeline supports three trigger patterns, each serving a different operational need:

### Weekly Automated Update

The primary trigger is a cron schedule that runs every Sunday at 12:00 UTC:

```yaml
schedule:
  - cron: '0 12 * * SUN'
```

This weekly cadence balances data freshness with API rate limits and computational costs. The Sunday timing ensures updates complete before the start of the trading week.

**Sources**: [.github/workflows/database_update.yml:5-6]()

### Manual Push Trigger

The workflow also runs on every push to the repository:

```yaml
on:
  push:
```

This enables immediate validation when maintainers manually update CSV files or make workflow changes. The same four-job sequence executes to ensure consistency.

**Sources**: [.github/workflows/database_update.yml:4]()

### Pull Request Quality Gates

The linting and testing workflows execute on pull requests to enforce code quality before merge:

```yaml
on:
  pull_request:
    types: [opened, synchronize, edited]
```

This gate-keeping approach prevents broken code or invalid data from entering the main branch. The following checks must pass:
- `black` code formatting [.github/workflows/linting.yml:33-34]()
- `ruff` linting [.github/workflows/linting.yml:36-37]()
- `codespell` spelling verification (via `uv sync` and `pyproject.toml`) [.pyproject.toml:93-94]()
- `pytest` test suite [.github/workflows/testing.yml:32-34]()
- `validate-identifiers` for ISIN/CUSIP/FIGI consistency [.github/workflows/testing.yml:55-57]()

**Sources**: [.github/workflows/linting.yml:3-6](), [.github/workflows/testing.yml:7-9]()

## Quality Gates

The pipeline implements multiple quality gates to prevent invalid data from being deployed:

### GICS Validation Gate

The most critical gate validates that all GICS categorizations adhere to the authoritative hierarchy defined in `compression/categories/categories.json`. The validation logic:

1. Loads the GICS schema from `categories.json` [.github/workflows/database_update.yml:368]()
2. Filters equities with complete GICS data (non-null sector, industry_group, industry) [.github/workflows/database_update.yml:370]()
3. Attempts to traverse the hierarchy: `gics[sector][industry_group][industry]` [.github/workflows/database_update.yml:377]()
4. Collects any `KeyError` exceptions into an `invalid_rows` DataFrame [.github/workflows/database_update.yml:378-381]()
5. Raises `ValueError` if any invalid rows exist, halting the pipeline [.github/workflows/database_update.yml:391-392]()

This fail-fast approach ensures that structural errors in GICS categorization are caught before compressed files are generated and distributed.

**Sources**: [.github/workflows/database_update.yml:348-393]()

### Code Quality Gates

Two primary tools enforce code quality on pull requests:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | `pyproject.toml` [.pyproject.toml:74-75]() |
| `ruff` | Fast linting | `pyproject.toml` [.pyproject.toml:77-82]() |
| `codespell` | Spelling verification | `pyproject.toml` [.pyproject.toml:93-94]() |

All tools must pass for a pull request to be mergeable. This layered approach catches different error classes, from simple formatting issues to common linting issues.

**Sources**: [.github/workflows/linting.yml:33-37](), [.pyproject.toml:74-94]()

### Test Suite Gate

The `pytest` test suite executes on all pull requests and pushes to main:

```bash
uv run pytest tests/
```

Tests validate core functionality including data loading, filtering, searching, and DataFrame operations. The pipeline blocks merge if any test fails.

**Sources**: [.github/workflows/testing.yml:32-34]()

### Identifier Validation Gate

A dedicated job `validate-identifiers` runs as part of the testing workflow to ensure the integrity of financial identifiers (ISIN, CUSIP, FIGI). This job uses `python-stdnum` to validate check digits and format, and also checks for consistency between ISIN and CUSIP where applicable.

```bash
uv run pytest -v tests/test_validate_identifiers.py::test_database_identifiers_have_no_actionable_issues
```

This validation is crucial for data quality, as incorrect identifiers can lead to issues in data integration and analysis. For more details on identifier validation, see [CONTRIBUTING.md:44-93]().

**Sources**: [.github/workflows/testing.yml:36-57](), [CONTRIBUTING.md:44-93]()

## Authentication and Secrets

The pipeline uses a Personal Access Token (PAT) for authenticated operations:

```bash
git pull https://${{secrets.PAT}}@github.com/JerBouma/FinanceDatabase.git main
```

This token enables the GitHub Action to:
- Pull the latest changes before starting each job [.github/workflows/database_update.yml:15]()
- Push commits back to the main branch [.github/workflows/database_update.yml:175]()

The PAT must have `repo` scope to read and write repository contents.

**Sources**: [.github/workflows/database_update.yml:15](), [.github/workflows/database_update.yml:175]()

## Commit Strategy

Each job that modifies files uses a three-step commit strategy:

1. **Configure Git identity**: Sets GitHub Action as the committer [.github/workflows/database_update.yml:170-171]()
2. **Stage changes**: Adds all modified files with `git add -A` [.github/workflows/database_update.yml:172]()
3. **Conditional commit**: Only commits if changes exist using `git diff-index --quiet HEAD` [.github/workflows/database_update.yml:174]()

This conditional logic prevents empty commits when no data has changed, reducing noise in the commit history.

**Sources**: [.github/workflows/database_update.yml:168-175](), [.github/workflows/database_update.yml:220-227](), [.github/workflows/database_update.yml:336-343]()

## Python Environment Setup

All jobs use a consistent Python environment setup pattern:

1. **Checkout repository**: `actions/checkout@v6`
2. **Install uv**: `astral-sh/setup-uv@v7`
3. **Setup Python**: `actions/setup-python@v6`
4. **Install dependencies**: `uv sync`

The `uv sync` command installs dependencies defined in `pyproject.toml` [.pyproject.toml:36-53](), ensuring all necessary packages are available.

**Sources**: [.github/workflows/database_update.yml:12-20](), [.github/workflows/database_update.yml:184-192](), [.github/workflows/database_update.yml:236-244](), [.github/workflows/linting.yml:17-30](), [.github/workflows/testing.yml:17-30]()

## Failure Handling

The pipeline implements a fail-fast strategy at multiple levels:

### Job-Level Failure

If any job fails, subsequent dependent jobs are skipped. The workflow status becomes "failed" and no commits are pushed. This prevents partially-updated data from being deployed.

### Status Check

Each job includes a final status check step:

```bash
if: steps.run.outputs.status != '0'
run: exit "${{ steps.run.outputs.status }}"
```

This ensures non-zero exit codes propagate correctly and mark the workflow as failed.

**Sources**: [.github/workflows/database_update.yml:176-178](), [.github/workflows/database_update.yml:228-230](), [.github/workflows/database_update.yml:344-346]()

### Validation Failure

The GICS validation job explicitly raises a `ValueError` with a descriptive message when invalid data is detected:

```python
raise ValueError("There are invalid sector, industry groups and/or industries found. "
                 "Please check if it adheres to compression/categories/categories.json")
```

This provides clear feedback to maintainers about what went wrong and how to fix it.

**Sources**: [.github/workflows/database_update.yml:391-392]()

---

