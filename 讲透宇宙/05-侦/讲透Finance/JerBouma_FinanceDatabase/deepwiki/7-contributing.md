<!-- source: DeepWiki mcp.deepwiki.com · repo JerBouma/FinanceDatabase · page 7 Contributing · fetched 2026-11-12 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/data.md](.github/ISSUE_TEMPLATE/data.md)
- [.github/ISSUE_TEMPLATE/enhancement.md](.github/ISSUE_TEMPLATE/enhancement.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [financedatabase/validation/validate_identifiers.py](financedatabase/validation/validate_identifiers.py)
- [tests/test_validate_identifiers.py](tests/test_validate_identifiers.py)

</details>



This document provides a comprehensive guide for contributing to the FinanceDatabase project. It covers both simple contribution methods for users with minimal coding experience (CSV file editing and GitHub Issues) and advanced workflows for developers (Git and Pull Requests). For information about the automated update pipeline that processes contributions, see [Automated Update Pipeline](#5).

## Purpose and Community Role

The FinanceDatabase is a community-maintained database of 300,000+ financial instruments. Unlike proprietary databases that rely on paid subscriptions, this project depends entirely on community involvement to keep data accurate and current. The database design explicitly supports community contributions by storing data in CSV files that can be edited with Excel or any spreadsheet application.

As stated in [README.md:11-14]():
> The **FinanceDatabase** serves the role of providing anyone with any type of financial product categorization entirely for free. To achieve this, the FinanceDatabase relies on community involvement to add, edit, and remove tickers over time. This is made easy enough that anyone, even with a lack of coding experience, can contribute because of the use of CSV files that can be manually edited.

**Sources:** [README.md:11-18](), [CONTRIBUTING.md:1-6]()

## Contribution Methods Overview

The FinanceDatabase provides two primary contribution pathways, designed for different levels of technical expertise:

```mermaid
graph TB
    subgraph "Simple Path - No Git Required"
        USER1["Contributor<br/>(Non-Technical)"]
        DOWNLOAD["Download CSV Files<br/>download-directory.github.io"]
        EDIT["Edit with Excel/Sheets<br/>database/*.csv"]
        ISSUE["Create GitHub Issue<br/>[DATA] template"]
        MAINTAINER["Maintainer Review<br/>@JerBouma"]
        MERGE1["Database Update<br/>Visible within minutes"]
    end
    
    subgraph "Advanced Path - Git Workflow"
        USER2["Contributor<br/>(Developer)"]
        FORK["Fork Repository<br/>git fork"]
        BRANCH["Create Feature Branch<br/>git checkout -b"]
        COMMIT["Commit Changes<br/>git commit"]
        PR["Create Pull Request<br/>github.com"]
        CI["Automated Checks<br/>Linters + Validation"]
        MERGE2["Merge to main<br/>Database Update"]
    end
    
    USER1 --> DOWNLOAD
    DOWNLOAD --> EDIT
    EDIT --> ISSUE
    ISSUE --> MAINTAINER
    MAINTAINER --> MERGE1
    
    USER2 --> FORK
    FORK --> BRANCH
    BRANCH --> COMMIT
    COMMIT --> PR
    PR --> CI
    CI -->|Pass| MERGE2
    CI -->|Fail| COMMIT
```

**Sources:** [CONTRIBUTING.md:16-36](), [CONTRIBUTING.md:77-109]()

## Updating CSV Files (Simple Path)

### Downloading the Database Files

The database files are located in the `database/` directory and can be downloaded without Git:

**Download Link:** https://download-directory.github.io/?url=https%3A%2F%2Fgithub.com%2FJerBouma%2FFinanceDatabase%2Ftree%2Fmain%2Fdatabase

This downloads all CSV files including:
- `equities.csv` - 112,638 equity instruments [README.md:25]()
- `etfs.csv` - 36,480 ETF instruments [README.md:30]()
- `funds.csv` - 57,853 fund instruments [README.md:31]()
- `indices.csv` - 91,181 index instruments [README.md:37]()
- `currencies.csv` - 2,556 currency pairs [README.md:35]()
- `cryptocurrencies.csv` - 3,367 cryptocurrencies [README.md:36]()
- `moneymarkets.csv` - 1,367 money market instruments [README.md:38]()

**Sources:** [CONTRIBUTING.md:16-21](), [README.md:22-35]()

### Editing CSV Files

CSV files can be edited in multiple ways depending on contributor skill level:

| Method | Tool | Best For | Search Capability |
|--------|------|----------|-------------------|
| Excel/LibreOffice | Desktop spreadsheet | Non-technical users | CTRL+F for find/replace |
| Google Sheets | Browser-based | Quick edits | Built-in search |
| pandas DataFrame | Python | Bulk updates | Programmatic filtering |

For programmatic editing using pandas, contributors can load files directly. Note that `Equities`, `ETFs`, and `Funds` are split into individual files per exchange (e.g., `database/equities/NMS.csv`), while other asset classes remain single files (e.g., `database/cryptos.csv`).

```python
import pandas as pd

# Example for Equities (per-exchange file)
# Remote loading
df_equities_remote = pd.read_csv("https://raw.githubusercontent.com/JerBouma/FinanceDatabase/main/database/equities/NMS.csv", index_col=0)

# Local loading (if repository cloned)
df_equities_local = pd.read_csv("database/equities/NMS.csv", index_col=0)

# Example for Cryptos (single file)
# Remote loading
df_cryptos_remote = pd.read_csv("https://github.com/JerBouma/FinanceDatabase/blob/main/database/cryptos.csv?raw=true", delimiter=",", index_col=0)

# Local loading
df_cryptos_local = pd.read_csv("database/cryptos.csv", delimiter=",", index_col=0)

# After edits, save back to CSV
# For per-exchange files:
df_equities_local.to_csv('database/equities/NMS.csv', sep=',')
# For single files:
df_cryptos_local.to_csv('database/cryptos.csv', sep=',')
```

**Sources:** [CONTRIBUTING.md:30-42]()

### Category Definitions and Validation

Each asset class has specific required and optional fields. For equities, the schema is:

| Column | Required | Description | Validation |
|--------|----------|-------------|------------|
| `symbol` | Yes | Ticker symbol | Unique identifier |
| `name` | Yes | Full company name | Free text |
| `currency` | Yes | Denominated currency | ISO currency code |
| `sector` | Yes | GICS sector | Must match [categories.json]() |
| `industry_group` | Yes | GICS industry group | Must match [categories.json]() |
| `industry` | Yes | GICS industry | Must match [categories.json]() |
| `exchange` | Yes | Exchange code | Standardized codes |
| `market` | Yes | Market name | Related to exchange |
| `country` | Yes | Headquarters country | ISO country code |
| `state` | No | US state (if applicable) | US state codes |
| `city` | No | Headquarters city | Free text |
| `zipcode` | No | Postal code | Free text |
| `website` | No | Company website | URL format |
| `market_cap` | Yes | Market cap category | Nano/Micro/Small/Mid/Large/Mega Cap |
| `isin` | No | International Securities Identification Number | ISO 6166 format, check digit [financedatabase/validation/validate_identifiers.py:71-77]() |
| `cusip` | No | Committee on Uniform Securities Identification Procedures | 9-character format, check digit [financedatabase/validation/validate_identifiers.py:80-86]() |
| `figi` | No | Financial Instrument Global Identifier | 12-character format, check digit [financedatabase/validation/validate_identifiers.py:89-95]() |
| `composite_figi` | No | Composite FIGI | 12-character format, check digit [financedatabase/validation/validate_identifiers.py:89-95]() |
| `shareclass_figi` | No | Share Class FIGI | 12-character format, check digit [financedatabase/validation/validate_identifiers.py:89-95]() |

The GICS categorization (sector, industry_group, industry) must match the authoritative schema stored in [database/categories/categories.json](). This file defines the valid 11 sectors, 24 industry groups, and 63 industries. Invalid GICS values will cause the validation pipeline to fail.

As noted in [CONTRIBUTING.md:75]():
> The sectors, industry groups and industries loosely approximate to the [The Global Industry Classification Standard (GICS®)](https://www.msci.com/our-solutions/indexes/gics) as created by MSCI. No actual data is collected from this source and this database merely tries to reflect the sectors and industries as best as possible.

**Identifier Validation:**
Populated ISIN, CUSIP, and FIGI fields are audited by the test suite. Running `uv run pytest` will flag issues. To automatically fix repairable identifiers, use `uv run python -m financedatabase.validation.validate_identifiers database --apply`. This script uses the `python-stdnum` library to validate check digits and formats, and can correct common errors like `.0` suffixes or inconsistent CUSIPs derived from ISINs. [CONTRIBUTING.md:44-93]()

**Sources:** [CONTRIBUTING.md:55-75](), [CONTRIBUTING.md:44-93](), [financedatabase/validation/validate_identifiers.py:71-95]()

## GitHub Issue Workflow

After editing CSV files, non-technical contributors submit changes via GitHub Issues using structured templates.

```mermaid
sequenceDiagram
    participant C as Contributor
    participant GH as GitHub Issues
    participant T as Issue Template
    participant M as Maintainer
    participant CI as CI/CD Pipeline
    participant DB as Database
    
    C->>GH: Navigate to issues/new/choose
    GH->>T: Select "Database Update"
    T->>C: Populate template
    Note over T: .github/ISSUE_TEMPLATE/data.md
    C->>GH: Attach CSV files<br/>Add description
    GH->>M: Auto-assign @JerBouma
    M->>DB: Review and merge changes
    M->>CI: Trigger compression/categorization
    CI->>DB: Update .bz2 and .gzip files
    DB->>C: Changes visible within minutes
```

### Available Issue Templates

Three issue templates are available at `.github/ISSUE_TEMPLATE/`:

| Template | File | Label | Purpose | Auto-Assign |
|----------|------|-------|---------|-------------|
| Database Update | `data.md` | `type:update` | Submit CSV file changes | @JerBouma |
| Improvements & Bugs | `enhancement.md` | `type:enhancement` | Report bugs or suggest improvements | None |
| Feature Request | `feature_request.md` | `type:feature` | Propose new features | None |

**Database Update Template Structure:**
```yaml
---
name: Database Update
title: "[DATA]"
labels: 'type:update'
assignees: 'JerBouma'
---

**What did you improve in the Database?**
A description of what data you improved, deleted or added, and a bit of context (why is that).

**Drop the files you have updated below (compress to zip if file size too large)**
```

For large files (>25MB), contributors should compress to ZIP format before uploading. [CONTRIBUTING.md:13-14]()

**Sources:** [.github/ISSUE_TEMPLATE/data.md:1-13](), [.github/ISSUE_TEMPLATE/enhancement.md:1-20](), [.github/ISSUE_TEMPLATE/feature_request.md:1-20](), [CONTRIBUTING.md:25-28]()

## Common Contribution Patterns

The following table describes typical contribution scenarios:

| Contribution Type | Action | Example | Files Affected |
|------------------|--------|---------|----------------|
| Add missing identifiers | Fill empty ISIN, CUSIP, FIGI columns | Add ISIN for existing symbols | 1 CSV file |
| Test symbol validity | Research if companies still exist | Remove delisted companies | 1 CSV file |
| Update categories | Correct sector/industry assignments | Fix miscategorized companies | 1 CSV file |
| Standardize duplicates | Ensure consistent data across exchanges | ASML, ASML.DE, ASML.AS consistency | 1 CSV file |
| Fix naming inconsistencies | Standardize company names | "TESLA INC" → "Tesla Inc." | 1 CSV file |
| Add new instruments | Insert rows for new listings | Add newly IPO'd companies | 1 CSV file |

As explained in [CONTRIBUTING.md:41-53]():
> There are a variety of ways you can help out, these can be: Adding ISIN, CIK, FIGI, CUSIP, SEDOL and more; Testing Symbols; Updating Categories; Update Identical Symbols; Update Naming

**Sources:** [CONTRIBUTING.md:41-53]()

## Advanced Git Workflow (Developers)

Developers familiar with Git should use Pull Requests, which trigger automated validation and are the preferred contribution method.

### Prerequisites and Setup

Required tools and knowledge:
- Git installed locally
- GitHub account
- Basic understanding of branches, commits, and pull requests

Resources for learning Git workflow:
- [Finding ways to contribute to open source on GitHub](https://docs.github.com/en/get-started/exploring-projects-on-github/finding-ways-to-contribute-to-open-source-on-github)
- [Set up Git](https://docs.github.com/en/get-started/quickstart/set-up-git)
- [Collaborating with pull requests](https://docs.github.com/en/github/collaborating-with-pull-requests)

**Sources:** [CONTRIBUTING.md:77-87]()

### Pull Request Workflow

```mermaid
stateDiagram-v2
    [*] --> Fork: Fork repository
    Fork --> Clone: git clone
    Clone --> Branch: git checkout -b feature/contribution
    Branch --> Edit: Modify database/*.csv files
    Edit --> Stage: git add .
    Stage --> Commit: git commit -m 'message'
    Commit --> Push: git push origin feature/contribution
    Push --> PR: Open Pull Request on GitHub
    
    PR --> Linters: GitHub Actions triggered
    Linters --> GICS_Validation: Validate categories
    GICS_Validation --> Compression: Check compression
    Compression --> Pass: All checks pass
    Compression --> Fail: Checks fail
    
    Pass --> Merge: Maintainer merges
    Fail --> Edit: Fix issues
    
    Merge --> [*]
```

**Step-by-step Git commands:**

```bash
# 1. Fork the project on GitHub UI
# 2. Clone your fork locally
git clone https://github.com/YOUR_USERNAME/FinanceDatabase.git
cd FinanceDatabase

# 3. Create feature branch
git checkout -b feature/contribution

# 4. Make your changes to database/*.csv files

# 5. Stage changes
git add .

# 6. Commit with descriptive message
git commit -m 'Update insurance companies in Netherlands'

# 7. Push to your fork
git push origin feature/contribution

# 8. Open Pull Request on GitHub
```

**File locations:**
- Database source files: `database/*.csv`
- Compressed data (auto-generated): `compression/*.bz2`
- Compressed categories (auto-generated): `compression/categories/*.gzip`

**Sources:** [CONTRIBUTING.md:90-109]()

### Automated Quality Gates

Every Pull Request triggers GitHub Actions workflows that validate contributions:

```mermaid
graph LR
    PR["Pull Request<br/>Created"]
    
    subgraph "Code Quality"
        BLACK["black formatter<br/>122 char lines"]
        RUFF["ruff linter<br/>Fast checks"]
        PYLINT["pylint<br/>Deep analysis"]
        SPELL["codespell<br/>Typo detection"]
    end
    
    subgraph "Data Quality"
        GICS["GICS Validation<br/>vs categories.json"]
        IDENTIFIER_VALIDATION["Identifier Validation<br/>ISIN, CUSIP, FIGI"]
        COMPRESS["Compression Check<br/>bzip2/gzip integrity"]
        CATEGORY["Categorization<br/>Unique value extraction"]
    end
    
    PR --> BLACK
    PR --> RUFF
    PR --> PYLINT
    PR --> SPELL
    PR --> GICS
    PR --> IDENTIFIER_VALIDATION
    PR --> COMPRESS
    PR --> CATEGORY
    
    BLACK --> RESULT
    RUFF --> RESULT
    PYLINT --> RESULT
    SPELL --> RESULT
    GICS --> RESULT
    IDENTIFIER_VALIDATION --> RESULT
    COMPRESS --> RESULT
    CATEGORY --> RESULT
    
    RESULT{All Pass?}
    RESULT -->|Yes| MERGE["Ready to Merge"]
    RESULT -->|No| FEEDBACK["Feedback to Contributor"]
```

The GICS validation workflow is particularly important for database contributions. It checks that all sector, industry_group, and industry values in CSV files match the authoritative schema in [database/categories/categories.json](). This prevents invalid categorizations from being deployed. Additionally, the `financedatabase.validation.validate_identifiers` module is run to ensure the correctness of ISIN, CUSIP, and FIGI values. [CONTRIBUTING.md:44-93]()

**Sources:** [CONTRIBUTING.md:88](), [README.md:1-109](), [financedatabase/validation/validate_identifiers.py:1-29]()

## Package Development Contributions

Contributors can also improve the Python package itself (not just the database). The package source code resides in `financedatabase/` directory.

**Key package files:**
- `financedatabase/__init__.py` - Package initialization
- `financedatabase/equities.py` - Equities class implementation
- `financedatabase/etfs.py` - ETFs class implementation
- `financedatabase/funds.py` - Funds class implementation
- `financedatabase/indices.py` - Indices class implementation
- `financedatabase/currencies.py` - Currencies class implementation
- `financedatabase/cryptos.py` - Cryptocurrencies class implementation
- `financedatabase/moneymarkets.py` - Money markets class implementation

When proposing package improvements, follow the same Git workflow but note that code changes undergo additional linting beyond database changes.

**Sources:** [CONTRIBUTING.md:106-109]()

## Funding and Support

Contributors can support the project financially if they wish to sponsor ongoing maintenance and development.

### Funding Options

The project accepts funding through GitHub Sponsors:

```mermaid
graph TB
    PROJECT["FinanceDatabase<br/>Open Source Project"]
    
    SPONSOR["GitHub Sponsors<br/>@JerBouma"]
    
    COFFEE["Buy Me a Coffee<br/>www.buymeacoffee.com/jerbouma"]
    
    USER["Contributors<br/>& Users"]
    
    USER -->|Monthly/One-time| SPONSOR
    USER -->|One-time| COFFEE
    
    SPONSOR --> PROJECT
    COFFEE --> PROJECT
```

**Funding configuration:** [.github/FUNDING.yml:1-3]()

```yaml
github: [JerBouma]
```

Badges displayed in README:
- [![GitHub Sponsors](https://img.shields.io/badge/Sponsor_this_Project-grey?logo=github)](https://github.com/sponsors/JerBouma) [README.md:3]()
- [![Buy Me a Coffee](https://img.shields.io/badge/Buy_Me_a_Coffee-grey?logo=buymeacoffee)](https://www.buymeacoffee.com/jerbouma) [README.md:4]()

**Sources:** [.github/FUNDING.yml:1-12](), [README.md:3-4]()

## Contribution Impact

Understanding the scale and impact of contributions:

**Database Statistics:**

| Asset Class | Instruments | Unique Categorizations |
|-------------|-------------|------------------------|
| Equities | 112,638 | 11 sectors, 80 industries, 117 countries, 84 exchanges [README.md:25]() |
| ETFs | 36,480 | 313 families, 44 categories, 51 exchanges [README.md:30]() |
| Funds | 57,853 | 1,540 families, 74 categories, 33 exchanges [README.md:31]() |
| Currencies | 2,556 | 175 Currencies [README.md:35]() |
| Cryptocurrencies | 3,367 | 351 Cryptocurrencies [README.md:36]() |
| Indices | 91,181 | 63 Exchanges [README.md:37]() |
| Money Markets | 1,367 | 2 Exchanges [README.md:38]() |

**Total instruments:** 300,000+ [README.md:17]()

**Update frequency:** Weekly automated updates run Sunday 12:00 UTC for US equity data from NASDAQ/NYSE/AMEX APIs. Community contributions are processed ad-hoc upon submission.

**Visibility:** After maintainer approval, CSV changes trigger compression and categorization jobs. Updated `.bz2` and `.gzip` files are committed to the repository and become immediately available via the package and GitHub CDN.

**Sources:** [README.md:22-39]()

## Summary

Contributing to FinanceDatabase is designed to be accessible at multiple skill levels. Non-technical users can download CSV files, edit in Excel, and submit via GitHub Issues. Developers can fork the repository, make changes, and submit Pull Requests that undergo automated validation. All contributions help maintain the database's goal of providing free, comprehensive financial instrument categorization for the global community.

For technical details on how contributions are processed automatically, see [Automated Update Pipeline](#5) and [Quality Assurance](#5.3).

---

