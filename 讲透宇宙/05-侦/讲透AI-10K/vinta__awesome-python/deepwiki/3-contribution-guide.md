<!-- source: DeepWiki mcp.deepwiki.com · repo vinta/awesome-python · page 3 Contribution Guide · fetched 2026-11-19 -->

# Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of how to contribute to the Awesome Python repository. It outlines the quality standards, technical requirements, and the workflow for submitting new resources to the curated list. The repository serves as a high-quality index of the Python ecosystem, maintained through rigorous peer review and automated validation.

For details on specific quality tiers, see [Contribution Standards](#3.1). For a step-by-step guide to the submission process, see [Pull Request Workflow](#3.2).

## Contribution Workflow Overview

The contribution process is designed to filter for high-quality, stable, and well-documented Python projects. Every submission undergoes both automated checks and manual maintainer review.

**System Submission Pipeline**

```mermaid
sequenceDiagram
    participant C as Contributor
    participant G as GitHub (PR Template)
    participant A as Automated Checks
    participant M as Maintainer Review
    participant R as README.md

    C->>G: Create PR (Add project-name)
    Note over G: Uses .github/PULL_REQUEST_TEMPLATE.md
    G->>A: Trigger Validation
    A->>A: Check Format, Activity, & Duplicates
    alt Fails Checks
        A->>C: Automatic Rejection
    else Passes Checks
        A->>M: Notify Maintainer
        M->>M: Verify Quality Tiers (Industry/Star/Gem)
        alt Approved
            M->>R: Merge into README.md
        else Changes Requested
            M->>C: Feedback Loop
        end
    end
```

Sources: [CONTRIBUTING.md:87-97](), [.github/PULL_REQUEST_TEMPLATE.md:1-25]()

## Core Requirements

All submissions must adhere to a strict set of baseline criteria before they are considered for a specific quality tier.

### Quality Standards
- **Python-first**: The codebase must be >50% Python [CONTRIBUTING.md:7]().
- **Active & Stable**: Must have commits within the last 12 months and be production-ready [CONTRIBUTING.md:8-9]().
- **Established**: Repositories must be at least 1 month old (3 months for "Hidden Gems") [CONTRIBUTING.md:12](), [CONTRIBUTING.md:37]().
- **Unique Value**: The tool must solve a problem in a distinct way, avoiding "yet another X" submissions [CONTRIBUTING.md:11]().

For details on the "Industry Standard", "Rising Star", and "Hidden Gem" tiers, see [Contribution Standards](#3.1).

### Formatting Rules
The list uses a standardized Markdown format to ensure the [awesome-python.com](https://awesome-python.com/) website can parse and display entries correctly.

| Component | Rule | Code Reference |
|-----------|------|----------------|
| **Display Name** | Use the canonical **PyPI package name** | [CONTRIBUTING.md:44-46]() |
| **URL** | Prefer GitHub repository URLs for star-ranking | [CONTRIBUTING.md:42]() |
| **Description** | Concise, short, and must end with a period | [CONTRIBUTING.md:51](), [.github/PULL_REQUEST_TEMPLATE.md:10]() |
| **Ordering** | Entries must be in alphabetical order within categories | [CONTRIBUTING.md:85]() |

Sources: [CONTRIBUTING.md:40-79](), [.github/PULL_REQUEST_TEMPLATE.md:7-10]()

## Code Entity Map: Contribution Logic

This diagram bridges the natural language requirements to the specific files and templates that enforce them in the repository.

```mermaid
graph TD
    subgraph "Validation Logic"
        RULES["CONTRIBUTING.md<br>(Quality & Rejection Rules)"]
        TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md<br>(Submission Form)"]
        CONDUCT["CODE_OF_CONDUCT.md<br>(Community Standards)"]
    end

    subgraph "Target Entities"
        README["README.md<br>(The Curated List)"]
        TOC["Table of Contents<br>(README Header)"]
    end

    subgraph "Data Requirements"
        PYPI["PyPI Canonical Name"]
        GH_URL["GitHub Repository URL"]
        DESC["Period-terminated Description"]
    end

    TEMPLATE -- "Enforces" --> PYPI
    TEMPLATE -- "Enforces" --> GH_URL
    RULES -- "Defines Format" --> DESC
    RULES -- "Categorization" --> TOC
    RULES -- "Updates" --> README
    CONDUCT -- "Governs" --> TEMPLATE

    style RULES stroke-width:2px
    style TEMPLATE stroke-width:2px
    style README stroke-width:2px
```

Sources: [CONTRIBUTING.md:40-58](), [.github/PULL_REQUEST_TEMPLATE.md:1-12](), [CODE_OF_CONDUCT.md:12-29]()

## Automated Rejection Criteria

To maintain the high signal-to-noise ratio of the list, PRs are automatically closed if they violate specific rules:
- **Batching**: Adding multiple projects in a single PR is prohibited [CONTRIBUTING.md:103]().
- **Stale Projects**: Projects with no commits in over 12 months or those that are archived [CONTRIBUTING.md:107]().
- **Low Engagement**: Projects with fewer than 100 GitHub stars that do not provide a "Hidden Gem" justification [CONTRIBUTING.md:109]().
- **Metadata**: Empty PR descriptions or missing documentation [CONTRIBUTING.md:105](), [CONTRIBUTING.md:108]().

For a detailed walkthrough of the submission and review pipeline, see [Pull Request Workflow](#3.2).

Sources: [CONTRIBUTING.md:99-111]()

---

