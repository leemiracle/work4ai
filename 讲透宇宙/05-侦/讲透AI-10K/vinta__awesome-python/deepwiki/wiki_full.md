# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Awesome Python repository, an opinionated, curated index of Python frameworks, libraries, software, and resources. It details the repository's architecture, the transition from a simple Markdown list to a sophisticated data-driven website, and the maintenance systems that sustain its position as a top-tier resource in the Python ecosystem.

## What is Awesome Python?

Awesome Python is a high-quality collection of Python resources organized by category. It serves as a central hub for discovering production-ready tools across domains ranging from AI and Machine Learning to Web Development and DevOps [README.md:1-5]().

The project is currently the **#10 most-starred repository on GitHub** [README.md:9](). It functions as both a human-readable `README.md` and a searchable, filterable static website at [awesome-python.com](https://awesome-python.com/) [README.md:1-5](), [DESIGN.md:9]().

### Core Components and Data Flow

The repository has evolved into a specialized static site generator pipeline. The `README.md` acts as the single source of truth for content [CLAUDE.md:13](), [CLAUDE.md:31]().

```mermaid
graph TD
    subgraph "Content Layer (Natural Language Space)"
        README["README.md<br/>(Markdown Source)"]
        SPONSORS["SPONSORSHIP.md<br/>(Policy & Tiers)"]
    end
    
    subgraph "Processing Layer (Code Entity Space)"
        PARSER["readme_parser.py<br/>(Markdown Parsing)"]
        FETCHER["fetch_github_stars.py<br/>(GitHub API Integration)"]
        BUILDER["build.py<br/>(Jinja2 Rendering)"]
        DATA_JSON["website/data/github_stars.json<br/>(Cached Metadata)"]
    end
    
    subgraph "Output Layer"
        SITE["awesome-python.com<br/>(Static HTML/CSS/JS)"]
        LLMS["llms.txt<br/>(LLM-friendly Index)"]
    end
    
    README --> PARSER
    PARSER --> BUILDER
    FETCHER --> DATA_JSON
    DATA_JSON --> BUILDER
    SPONSORS --> BUILDER
    BUILDER --> SITE
    BUILDER --> LLMS
```

Sources: [CLAUDE.md:13-21](), [DESIGN.md:9]()

## Repository Architecture

The architecture balances the simplicity of a GitHub-native "Awesome List" with the power of a modern web application.

### Key Architectural Entities

| Entity | Role | File Path |
| :--- | :--- | :--- |
| **Content Source** | Markdown file containing categories and resource links. | [README.md]() |
| **Star Fetcher** | Script that populates `github_stars.json` using the GitHub API. | [website/fetch_github_stars.py]() |
| **Site Builder** | Main entry point for generating the static site using Jinja2. | [website/build.py]() |
| **Parser** | Logic to convert Markdown hierarchies into structured Python objects. | [website/readme_parser.py]() |
| **Design System** | Visual specification using OKLCH colors and specific typography. | [DESIGN.md]() |

Sources: [CLAUDE.md:13-23](), [DESIGN.md:7-11]()

### Data Flow: From Markdown to Web Entities

The system bridges the gap between natural language descriptions in the README and structured data used for sorting and filtering on the website.

```mermaid
flowchart LR
    subgraph "Natural Language (README.md)"
        MD_CAT["## AI & ML"]
        MD_SUB["### AI and Agents"]
        MD_ENTRY["- [ag2](https://github.com/...) - AgentOS..."]
    end

    subgraph "Code Entities (website/build.py)"
        TCat["TemplateCategory"]
        TEntry["TemplateEntry"]
    end

    subgraph "Metadata (github_stars.json)"
        STARS["stars: 5400"]
        COMMIT["last_commit: 2024-10-12"]
    end

    MD_CAT --> TCat
    MD_SUB --> TCat
    MD_ENTRY --> TEntry
    STARS --> TEntry
    TEntry --> TCat
    TCat --> HTML["index.html / category.html"]
```

Sources: [README.md:129-141](), [CLAUDE.md:16-19](), [DESIGN.md:9]()

## Content Organization

The repository organizes resources into a deep hierarchy designed for mid-to-senior Python developers who value density and editorial clarity [DESIGN.md:15-17]().

### Major Category Groups
The list covers the entire Python ecosystem [README.md:11-126]():
*   **AI & ML**: Agents, Deep Learning, NLP, Computer Vision [README.md:13-20]().
*   **Web Development**: Frameworks, APIs, CMS, Static Site Generators [README.md:22-33]().
*   **Data & Science**: Analysis, Visualization, ETL, Quantum Computing [README.md:50-58]().
*   **Python Toolchain**: Environment, Package, and Distribution management [README.md:107-114]().
*   **DevOps**: Distributed Computing, Task Queues, Logging [README.md:70-78]().

### Standard Entry Format
Every entry in the `README.md` must follow a strict format to ensure the parser can extract data correctly [CLAUDE.md:27-31]():
*   **Alphabetical Order**: Mandatory within categories [CLAUDE.md:27]().
*   **Structure**: `- [Name](URL) - Description.` [README.md:136-139]().

## The Website: awesome-python.com

Unlike a standard GitHub README mirror, the website is a "searchable, filterable index" [DESIGN.md:9](). It is designed as a technical reference tool with a specific visual language.

### Design Principles
The website follows a "Warm Editorial" design system defined in `DESIGN.md` [DESIGN.md:57-59]():
1.  **The list is the hero**: Density is prioritized over decorative elements [DESIGN.md:51-52]().
2.  **OKLCH Color Palette**: Uses warm neutrals (e.g., `--bg-page: oklch(96.8% 0.018 80)`) instead of pure grays or cool blues [DESIGN.md:59-65]().
3.  **Typography**: A pairing of `Cormorant Garamond` (Display) and `Manrope` (Body) to signal "calm authority" [DESIGN.md:99-102]().
4.  **No Dark Mode**: A single, consistent light theme is used to signal curated editorial consistency [DESIGN.md:55]().

Sources: [DESIGN.md:13-55]()

## Maintenance and Quality Control

The project is strictly curated. It is not an exhaustive list but an "opinionated guide" [README.md:3]().

### Curation Pipeline
1.  **Manual Review**: Every Pull Request is reviewed against acceptance criteria in `CONTRIBUTING.md` [CLAUDE.md:9]().
2.  **Sponsorship Independence**: While the project has sponsors, the `SPONSORSHIP.md` policy dictates that sponsor content never influences which projects are listed in the curated sections [CLAUDE.md:15]().
3.  **Automated Metadata**: Star counts and activity data are refreshed via GitHub Actions to ensure users can confirm a project is "alive" before clicking through [DESIGN.md:23](), [CLAUDE.md:18]().

Sources: [CLAUDE.md:7-15](), [DESIGN.md:19-23]()

---

# Page: Curated List Structure

# Curated List Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document explains the organization and structure of the Awesome Python curated list. It details how the list is organized into thematic groups and categories, the standardized format for resource entries, and how these elements relate to the project's data pipeline.

## Overview

The Awesome Python list is an opinionated collection of Python frameworks, libraries, software, and resources. The primary source of truth is the [README.md]() file, which is structured to be both human-readable on GitHub and machine-parseable for the [awesome-python.com](https://awesome-python.com/) website.

The list follows a hierarchical structure:
1.  **Thematic Groups**: High-level headers (e.g., **AI & ML**, **Web Development**) that group related categories.
2.  **Categories**: Specific domains (e.g., `AI and Agents`, `Web Frameworks`) containing a collection of tools.
3.  **Subcategories**: Bulleted groupings within a category for further refinement (e.g., `Orchestration`, `Data Layer`).
4.  **Entries**: Individual projects with links and descriptions.

```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        ROOT["# Awesome Python"]
        THEME["## Categories (Thematic Groups)"]
        CAT_HEAD["### Category Header (e.g. AI and Agents)"]
        CAT_DESC["_Category Description_"]
        SUB_CAT["- Subcategory (e.g. Orchestration)"]
        ENTRY["- [pypi-name](url) - Description."]
        
        ROOT --> THEME
        THEME --> CAT_HEAD
        CAT_HEAD --> CAT_DESC
        CAT_HEAD --> SUB_CAT
        SUB_CAT --> ENTRY
    end

    subgraph "Code Entity Space (build.py & models)"
        PARSER["readme_parser.py"]
        TCAT["TemplateCategory Class"]
        TENT["TemplateEntry Class"]
        
        CAT_HEAD -.->|parsed by| PARSER
        ENTRY -.->|parsed by| PARSER
        PARSER --> TCAT
        PARSER --> TENT
    end
```

Sources: [README.md:11-125](), [README.md:131-163](), [CONTRIBUTING.md:73-86]()

## Thematic Groups and Categories

The list is organized into broad thematic groups to help users navigate the extensive collection. These groups are listed in the Table of Contents and serve as the primary navigation pillars on the website.

For a detailed breakdown of these groups and the specific libraries they contain, see **[Categories and Notable Resources](#2.1)**.

| Thematic Group | Examples of Categories Included |
| :--- | :--- |
| **AI & ML** | AI and Agents, Deep Learning, Computer Vision |
| **Web Development** | Web Frameworks, Web APIs, Static Site Generators |
| **Data & Science** | Data Analysis, Science, Quantum Computing |
| **Python Toolchain** | Environment Management, Package Management |
| **DevOps** | Distributed Computing, Task Queues, Logging |

Sources: [README.md:13-125]()

## Entry Format

Every resource added to the list must follow a strict Markdown format to ensure compatibility with the build pipeline and a consistent user experience.

### Standard Entry
The standard format uses the PyPI package name as the display name to facilitate `pip install`. GitHub URLs are preferred to allow the build system to fetch star counts and activity metadata.

```markdown
- [pypi-name](https://github.com/owner/repo) - Description ending with period.
```

### Specialized Formats
- **Standard Library**: Marked with `(Python standard library)` in the description.
- **Forks**: Reference the original project in parentheses.
- **Related Lists**: Nested bullet points linking to other "Awesome" lists for that specific project.

For details on naming conventions and metadata requirements, see **[Entry Format and Sorting](#2.2)**.

Sources: [CONTRIBUTING.md:40-78]()

## Subcategory Organization

Within a category, resources are often grouped into subcategories using bullet points. This is particularly common in large categories like `AI and Agents` or `Algorithms and Design Patterns`.

```mermaid
graph TD
    subgraph "Data Hierarchy in build.py"
        CAT["Category (e.g. AI & ML)"]
        DESC["Description: 'Libraries for building...'"]
        SUB1["Subcategory: Orchestration"]
        SUB2["Subcategory: Data Layer"]
        
        CAT --> DESC
        CAT --> SUB1
        CAT --> SUB2
        
        SUB1 --> ITEM1["langchain"]
        SUB1 --> ITEM2["crewai"]
        SUB2 --> ITEM3["llama-index"]
    end
```

Sources: [README.md:131-158](), [CONTRIBUTING.md:73-78]()

## Quality and Sorting Rules

The structure is not just about formatting; it is governed by strict quality requirements. Projects must be "Python-first" (>50% code), active (commits within 12 months), and stable.

The order of entries within a category in the `README.md` is strictly alphabetical. However, the website implementation uses a tiered sorting logic based on GitHub stars (Industry Standard, Rising Star, Hidden Gem).

For information on how the automated pipeline handles these rules, see **[Entry Format and Sorting](#2.2)**.

Sources: [CONTRIBUTING.md:3-38](), [CONTRIBUTING.md:85-86]()

---

# Page: Categories and Notable Resources

# Categories and Notable Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical breakdown of the category organization system and highlights notable resources within the Awesome Python repository. It explains how the repository classifies the vast Python ecosystem into manageable domains such as AI & ML, Web Development, and Data Science. This page serves as a leaf node detailing the specific "Code Entity Space" mapping of the curated list.

## Category Hierarchy and Taxonomy

The repository uses a hierarchical taxonomy organized into major groups and specific sub-categories. The `README.md` acts as the primary data source for this structure, which is then parsed by the build pipeline to generate the static site.

### Major Category Groups
The list is organized into several high-level groups:
*   **AI & ML**: Covers the modern stack from LLM agents to computer vision.
*   **Web Development**: Includes frameworks, servers, and asset management.
*   **Data & Science**: Focuses on analysis, visualization, and scientific computing.
*   **Python Toolchain**: Manages environments, packages, and distribution.
*   **DevOps**: Distributed computing, task queues, and logging.

Sources: [README.md:13-126]()

### Structural Data Flow Diagram
The following diagram bridges the "Natural Language Space" (the Markdown content) to the "Code Entity Space" (how the `readme_parser.py` and `build.py` interpret the data).

```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        MD_H2["## Group Name (e.g., AI & ML)"]
        MD_H3["### Category Name (e.g., AI and Agents)"]
        MD_Desc["_Category Description_"]
        MD_Item["- [Name](URL) - Description"]
    end

    subgraph "Code Entity Space (Models & Parser)"
        Parser["readme_parser.py"]
        TCat["TemplateCategory class"]
        TEntry["TemplateEntry class"]
    end

    MD_H2 --> Parser
    MD_H3 --> TCat
    MD_Desc --> TCat
    MD_Item --> TEntry
    
    TEntry -->|belongs to| TCat
    TCat -->|rendered by| Jinja["index.html / category.html"]
```
Sources: [README.md:129-158](), [website/build.py:1-50]()

## Detailed Category Breakdown

### 1. AI & ML
This section has seen significant growth with the rise of Large Language Models (LLMs) and autonomous agents.

| Sub-category | Notable Libraries | Key Functionality |
| :--- | :--- | :--- |
| **AI and Agents** | `langchain`, `crewai`, `pydantic-ai` | Orchestration and agentic workflows. |
| **Deep Learning** | `pytorch`, `tensorflow`, `jax` | Neural network training and inference. |
| **NLP** | `transformers`, `nltk`, `spaCy` | Text processing and language modeling. |
| **Data Layer** | `llama-index`, `instructor` | Structured data extraction and RAG. |

Sources: [README.md:131-163]()

### 2. Web Development
The web stack is divided into core frameworks and supporting infrastructure.

```mermaid
flowchart LR
    subgraph "Web Stack Entities"
        FW["Web Frameworks"]
        WS["Web Servers"]
        API["Web APIs"]
    end

    FW --> Django["django (Full-stack)"]
    FW --> Flask["flask (Micro)"]
    FW --> FastAPI["fastapi (Modern/Async)"]

    WS --> Gunicorn["gunicorn (WSGI)"]
    WS --> Uvicorn["uvicorn (ASGI)"]

    API --> DRF["django-rest-framework"]
```
Sources: [README.md:24-33]()

### 3. Data & Science
This group represents the "PyData" ecosystem, crucial for research and industry analytics.

*   **Data Analysis**: `pandas` and `polars` for dataframe manipulation.
*   **Data Visualization**: `matplotlib`, `seaborn`, and `plotly`.
*   **Science**: `scipy` and `astropy` for domain-specific computations.
*   **Quantum Computing**: `qiskit` and `cirq`.

Sources: [README.md:52-58]()

### 4. Python Toolchain
The toolchain categories manage the lifecycle of a Python project.

*   **Environment Management**: `pyenv`, `conda`, and `direnv`.
*   **Package Management**: `pip`, `poetry`, `uv`, and `pipenv`.
*   **Distribution**: `pyinstaller`, `shiv`, and `pynsist`.

Sources: [README.md:109-114]()

## Resource Entry Implementation

Every entry in a category is parsed into a `TemplateEntry` object. The implementation relies on the GitHub URL to fetch metadata (stars, activity) which determines the resource's "Tier" (Industry Standard, Rising Star, etc.).

### Notable Resource Mapping
The following diagram maps specific high-impact resources to their functional roles within the system.

```mermaid
graph TD
    subgraph "Notable Resource Entities"
        R_Pydantic["pydantic"]
        R_Requests["requests"]
        R_Pytest["pytest"]
        R_Rich["rich"]
    end

    subgraph "Functional Roles"
        Role_Val["Data Validation"]
        Role_HTTP["HTTP Clients"]
        Role_Test["Testing"]
        Role_CLI["CLI UI"]
    end

    R_Pydantic --- Role_Val
    R_Requests --- Role_HTTP
    R_Pytest --- Role_Test
    R_Rich --- Role_CLI
```
Sources: [README.md:54](), [README.md:37](), [README.md:65](), [README.md:82]()

## Special Content: Resources Section

Beyond software libraries, the repository tracks educational and community resources:

1.  **Newsletters**: `PyCoder's Weekly`, `Python Weekly`.
2.  **Podcasts**: `Talk Python to Me`, `Python Bytes`.
3.  **Job Boards**: `Python.org Jobs`.

These are categorized separately as they do not typically have GitHub star counts or PyPI packages, and are handled as "Static Resources" in the build pipeline.

Sources: [README.md:1174-1192]()

---

# Page: Entry Format and Sorting

# Entry Format and Sorting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [website/build.py](website/build.py)

</details>



This document details the standardized format for resource entries in the Awesome Python repository and the automated logic used to organize them. The repository uses a multi-tier sorting strategy that balances alphabetical order in the source Markdown with a star-count-based ranking on the official website.

## Standardized Entry Format

To maintain consistency and allow for automated parsing by the build pipeline, every entry in `README.md` must follow a specific structure.

### Component Breakdown

A standard entry consists of the PyPI name, a URL (preferably GitHub), and a concise description.

| Field | Requirement | Code/Format Reference |
| :--- | :--- | :--- |
| **Name** | PyPI package name (for `pip install` parity) | [CONTRIBUTING.md:44-47]() |
| **URL** | GitHub repository URL (preferred for star tracking) | [CONTRIBUTING.md:42-43]() |
| **Description** | Concise sentence ending with a period. | [CONTRIBUTING.md:51-52]() |

### Format Variants

The repository supports several entry types, including standard library modules and forks:

*   **Standard Entry**: `- [pypi-name](https://github.com/owner/repo) - Description.` [CONTRIBUTING.md:50-52]()
*   **Standard Library**: `- [module](https://docs.python.org/3/library/module.html) - (Python standard library) Description.` [CONTRIBUTING.md:54-58]()
*   **Subcategory**: A heading-like line followed by indented entries. [CONTRIBUTING.md:73-78]()

Sources: [CONTRIBUTING.md:40-78](), [.github/PULL_REQUEST_TEMPLATE.md:9-10]()

---

## Data Flow: From Markdown to Template

The `website/build.py` script parses these Markdown entries into `TemplateEntry` objects. This transformation bridges the "Natural Language Space" of the README into the "Code Entity Space" used by the Jinja2 templates.

```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        MD_ENTRY["- [requests](https://github.com/psf/requests) - HTTP for Humans."]
    end

    subgraph "Code Entity Space (website/build.py)"
        TE_CLASS["TemplateEntry (TypedDict)"]
        TE_NAME["name: 'requests'"]
        TE_URL["url: 'https://github.com/psf/requests'"]
        TE_STARS["stars: 51000"]
        TE_SOURCE["source_type: None (GitHub)"]
    end

    MD_ENTRY -- "parse_readme()" --> TE_CLASS
    TE_CLASS --> TE_NAME
    TE_CLASS --> TE_URL
    TE_CLASS --> TE_STARS
    TE_CLASS --> TE_SOURCE
```

**Diagram: Entry Data Transformation**

Sources: [website/build.py:46-58](), [website/build.py:70-85]()

---

## Sorting Logic and Tiering

The repository employs two different sorting methodologies: one for the raw `README.md` and one for the `awesome-python.com` website.

### 1. Alphabetical Ordering (README.md)
Contributors are required to keep entries in alphabetical order within their respective categories in the Markdown file. This ensures the source remains readable and maintainable.
Sources: [CONTRIBUTING.md:85-85]()

### 2. Star-Count Tiering (Website Build)
The `website/build.py` script implements a sophisticated sorting algorithm via the `sort_entries` function. This function organizes entries into three distinct tiers based on their GitHub star counts and source type.

```mermaid
flowchart TD
    START["sort_entries(entries)"] --> KEY["sort_key(entry)"]
    
    subgraph "Tier Logic"
        KEY --> T1{"Has GitHub Stars?"}
        T1 -- "Yes" --> TIER1["Tier 0: Starred Entries (Desc)"]
        T1 -- "No" --> T2{"Is Standard Library?"}
        T2 -- "Yes" --> TIER2["Tier 1: Built-ins"]
        T2 -- "No" --> TIER3["Tier 2: Others (External/Non-starred)"]
    end

    TIER1 --> ALPHA["Final Sort: Alphabetical (Name Asc)"]
    TIER2 --> ALPHA
    TIER3 --> ALPHA
    ALPHA --> END["Sorted List"]
```

**Diagram: website/build.py sort_key Logic**

### The `sort_key` Implementation
The `sort_key` function returns a tuple `(tier, -stars, builtin_flag, name)` to determine position:
1.  **Tier 0**: Entries with a `stars` count. These are sorted by stars descending (`-stars`). [website/build.py:107-109]()
2.  **Tier 1**: Python Standard Library modules (`source_type == "Built-in"`). [website/build.py:110-111]()
3.  **Tier 2**: Everything else (e.g., GitLab links, Bitbucket, or GitHub repos with missing star data). [website/build.py:112-112]()

Sources: [website/build.py:98-114]()

---

## Source Type Detection

The pipeline automatically categorizes the "source" of a project based on its URL domain. This metadata influences both the sorting tier and the badges displayed on the website.

| Domain | Source Type |
| :--- | :--- |
| `docs.python.org` | `Built-in` |
| `gitlab.com` | `GitLab` |
| `bitbucket.org` | `Bitbucket` |
| `github.com` | `None` (Implicit GitHub) |
| Other | `External` |

The `detect_source_type` function handles this mapping, returning `None` for GitHub URLs to prioritize them for star fetching.
Sources: [website/build.py:32-36](), [website/build.py:70-80]()

## Star Data Integration

Star counts are not stored in the Markdown file. They are loaded from a JSON cache (generated by `fetch_github_stars.py`) during the build process.

1.  **Extraction**: `extract_github_repo` parses the `owner/repo` string from the URL. [website/build.py:82-85]()
2.  **Loading**: `load_stars` reads the cached data from `website/data/github_stars.json`. [website/build.py:88-95]()
3.  **Assignment**: The `stars` value is injected into the `TemplateEntry` before the `sort_entries` function is called.

Sources: [website/build.py:46-58](), [website/build.py:88-95]()

---

# Page: Contribution Guide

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

# Page: Contribution Standards

# Contribution Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document details the quality standards, technical formatting requirements, and acceptance criteria for contributing to the `awesome-python` repository. These standards are enforced to maintain the project's reputation as a curated, high-quality directory of Python resources. This page covers the tiered classification system (Industry Standard, Rising Star, Hidden Gem), automatic rejection rules, and the technical implementation of entry formatting.

## Quality Requirements

Every submission must satisfy a set of baseline technical and community-oriented requirements before it is considered for inclusion.

| Requirement | Description |
| :--- | :--- |
| **Python-first** | The codebase must be primarily written in Python (>50%). |
| **Active** | Must have commits within the last 12 months. |
| **Stable** | Production-ready status; experimental, alpha, or beta projects are generally excluded. |
| **Documented** | A clear README with examples and specific use cases is mandatory. |
| **Unique** | Must add distinct value rather than being a "yet another X" clone. |
| **Established** | The repository must be at least 1 month old. |

Sources: [CONTRIBUTING.md:5-12]()

## Acceptance Criteria Tiers

To be accepted, a project must fit into one of three specific tiers defined in the `CONTRIBUTING.md` and `PULL_REQUEST_TEMPLATE.md`.

### 1. Industry Standard
These are the "go-to" tools for specific use cases that have achieved near-universal adoption within the ecosystem.
* **Examples**: `requests`, `flask`, `pandas`, `numpy`.
* **Constraint**: Limited to 1-3 tools per category to prevent dilution.

### 2. Rising Star
Projects demonstrating rapid growth and significant community shift.
* **Metric**: 5,000+ GitHub stars in less than 2 years (Note: `CONTRIBUTING.md` specifies 1 year, while the PR template allows 2 years).
* **Examples**: `fastapi`, `ruff`, `uv`.

### 3. Hidden Gem
High-quality projects that solve niche problems elegantly but lack massive star counts.
* **Star Count**: Preferred range of 100-500 stars.
* **Strict Rules**: Projects with < 100 stars require strong justification.
* **Maturity**: Must be at least 3 months old with consistent activity to prove real-world usage.

Sources: [CONTRIBUTING.md:16-38](), [.github/PULL_REQUEST_TEMPLATE.md:14-18]()

## Technical Entry Formats

The repository uses a strict Markdown structure that is parsed by `readme_parser.py` to generate the static site.

### Standard Repository Entry
The display name should be the **PyPI package name** to allow developers to `pip install` directly. If not on PyPI, the GitHub repository name is used.
```markdown
- [pypi-name](https://github.com/owner/repo) - Description ending with period.
```

### Specialized Formats
* **Standard Library**: `- [module](https://docs.python.org/3/library/module.html) - (Python standard library) Description.`
* **Forks**: `- [new-name](url) - Description ([original-name](url) fork).`
* **Subcategories**: A nested list where the parent is the subcategory name.

### Data Flow: From Markdown to Website
The following diagram illustrates how the `CONTRIBUTING.md` standards are translated into code entities during the build process.

```mermaid
graph TD
    subgraph "Natural Language Space (CONTRIBUTING.md)"
        Standard["Standard Entry Format"]
        Alpha["Alphabetical Order Rule"]
        StarTier["Star Tiers (Industry/Rising/Hidden)"]
    end

    subgraph "Code Entity Space (website/)"
        Parser["readme_parser.py"]
        Fetcher["fetch_github_stars.py"]
        Builder["build.py"]
        Data["github_stars.json"]
        Template["TemplateEntry (class)"]
    end

    Standard --> Parser
    Parser --> Template
    StarTier --> Fetcher
    Fetcher --> Data
    Data --> Builder
    Alpha --> Builder
    Template --> Builder
    Builder --> Site["awesome-python.com"]
```

Sources: [CONTRIBUTING.md:40-78](), [AGENTS.md:13-21](), [AGENTS.md:27-27]()

## Automatic Rejection Rules

Maintainers and automated tools will close Pull Requests immediately if they violate any of the following "Hard No" rules:

1.  **Batching**: Adding multiple projects in a single PR.
2.  **Duplicates**: Project is already listed or was recently rejected.
3.  **Low Effort**: Empty or placeholder PR descriptions.
4.  **Categorization**: Placed in an inappropriate or irrelevant category.
5.  **Stale**: Project is archived or has no commits in 12+ months.
6.  **Under-powered**: Less than 100 GitHub stars without a compelling "Hidden Gem" justification.
7.  **Too New**: Repository is less than 1 month old.

Sources: [CONTRIBUTING.md:99-111](), [AGENTS.md:29-30]()

## Contribution Logic Flow

The following diagram maps the contribution requirements to the `PULL_REQUEST_TEMPLATE.md` fields and the subsequent review logic.

```mermaid
flowchart TD
    Start["New PR Created"] --> CheckFormat["Check PR Title: 'Add project-name'"]
    CheckFormat --> OneProject{"Only 1 Project?"}
    OneProject -- "No" --> Reject["Automatic Rejection"]
    OneProject -- "Yes" --> Criteria{"Meets 1 Tier?"}
    
    subgraph "Acceptance Criteria (PULL_REQUEST_TEMPLATE.md)"
        Tier1["Industry Standard"]
        Tier2["Rising Star"]
        Tier3["Hidden Gem"]
    end
    
    Criteria --> Tier1
    Criteria --> Tier2
    Criteria --> Tier3
    
    Tier1 --> Review["Manual Review by Maintainer"]
    Tier2 --> Review
    Tier3 --> Review
    
    Review --> Activity{"Active < 12mo?"}
    Activity -- "No" --> Reject
    Activity -- "Yes" --> Merge["Merge into README.md"]
```

Sources: [CONTRIBUTING.md:87-97](), [.github/PULL_REQUEST_TEMPLATE.md:1-25]()

---

# Page: Pull Request Workflow

# Pull Request Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/review-pending-prs.md](.claude/commands/review-pending-prs.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides a technical step-by-step guide to submitting a pull request (PR) to the Awesome Python repository. It details the submission requirements, the mandatory PR template fields, and the automated and manual review pipeline.

## Overview of the Contribution Pipeline

The workflow transitions a resource from a "Natural Language Space" (the contributor's justification) to the "Code Entity Space" (the formatted entry in `README.md` and subsequent processing by the build system).

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Contributor identifies resource"]
        B["Selects Tier: Industry Standard, Rising Star, or Hidden Gem"]
        C["Drafts Justification"]
    end

    subgraph "Code Entity Space"
        D["Edit README.md"]
        E["Apply Entry Format: - [pypi-name](url) - Description."]
        F["Submit PR using PULL_REQUEST_TEMPLATE.md"]
    end

    subgraph "Validation Pipeline"
        G["Automated Checks (.claude/commands/review-pending-prs.md)"]
        H["Maintainer Manual Review"]
    end

    A --> B --> C --> D
    D --> E --> F
    F --> G --> H
```

Sources: [CONTRIBUTING.md:14-39](), [.github/PULL_REQUEST_TEMPLATE.md:1-25]()

## Step 1: Resource Preparation and Formatting

Before editing the code, contributors must verify the project meets the quality requirements defined in `CONTRIBUTING.md`.

### Quality Gate
- **Python-first**: >50% Python code [CONTRIBUTING.md:7]().
- **Active**: Commits within the last 12 months [CONTRIBUTING.md:8]().
- **Stable**: Production-ready status [CONTRIBUTING.md:9]().
- **Established**: Repository at least 1 month old [CONTRIBUTING.md:12]().

### Entry Syntax
The repository uses a strict markdown format for entries. The `pypi-name` is preferred for the display text to facilitate `pip install` [CONTRIBUTING.md:44-46]().

| Type | Format |
| :--- | :--- |
| **Standard** | `- [pypi-name](https://github.com/owner/repo) - Description ending with period.` |
| **Std Lib** | `- [module](https://docs.python.org/3/library/module.html) - (Python standard library) Description.` |
| **Fork** | `- [new-name](url) - Description ([original-name](url) fork).` |

Sources: [CONTRIBUTING.md:7-12](), [CONTRIBUTING.md:48-64]()

## Step 2: The Pull Request Template

All PRs must be initiated using the `PULL_REQUEST_TEMPLATE.md`. This template acts as a structured data input for both maintainers and automated review scripts.

### Template Fields
1. **Project**: The name and URL of the project [PULL_REQUEST_TEMPLATE.md:1-3]().
2. **Checklist**: Mandatory confirmation of "One project per PR" and title format `Add project-name` [PULL_REQUEST_TEMPLATE.md:5-10]().
3. **Awesome Criterion**: Selection of one tier:
    - **Industry Standard**: The go-to tool [PULL_REQUEST_TEMPLATE.md:16]().
    - **Rising Star**: 5000+ stars in < 2 years [PULL_REQUEST_TEMPLATE.md:17]().
    - **Hidden Gem**: Niche, high-quality tool [PULL_REQUEST_TEMPLATE.md:18]().
4. **Uniqueness**: Explanation of how it differs from existing entries [PULL_REQUEST_TEMPLATE.md:22-25]().

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-25]()

## Step 3: Review and Validation Pipeline

Once a PR is submitted, it enters a review pipeline that combines automated heuristics and manual oversight.

### Automated Review Logic
The system utilizes a review command defined in `.claude/commands/review-pending-prs.md` to perform "Quick Rejection Checks" [review-pending-prs.md:34-46]().

```mermaid
sequenceDiagram
    participant PR as "Pull Request (README.md)"
    participant Script as ".claude/commands/review-pending-prs.md"
    participant GH_API as "GitHub API"
    participant Maintainer

    Script->>GH_API: Fetch PR diff and JSON metadata
    Script->>Script: Run Quick Rejection Checks
    Note right of Script: Check for conflicts, duplicates, multiple projects
    Script->>GH_API: Fetch repo stats (stars, pushed_at, language)
    Script-->>Maintainer: Present Summary Table (PASS/REJECT)
    Maintainer->>GH_API: gh pr close <number> OR gh pr edit --add-label "claude reviewed"
```

### Automatic Rejection Criteria
PRs are automatically closed if they violate the following [CONTRIBUTING.md:99-111]():
- **Multiple Projects**: Adding more than one project per PR.
- **Abandoned**: No commits in 12+ months.
- **Low Stars**: Less than 100 stars without "Hidden Gem" justification.
- **Duplicate**: Already listed or recently rejected.
- **Inappropriate Category**: Placed in the wrong section of the `README.md`.

Sources: [.claude/commands/review-pending-prs.md:14-46](), [CONTRIBUTING.md:99-111]()

## Step 4: Post-Merge Processing

After a maintainer merges the PR, the repository's CI/CD pipeline takes over to update the public-facing website.

1. **GitHub Stars Fetcher**: The `fetch_github_stars.py` script runs to update the metadata for the new entry.
2. **Build Pipeline**: The `build.py` script parses the updated `README.md` and generates the new static HTML for [awesome-python.com](https://awesome-python.com/).
3. **Deployment**: The site is deployed via GitHub Actions.

Sources: [CONTRIBUTING.md:42-42](), [.claude/commands/review-pending-prs.md:21-21]()

---

# Page: Website Infrastructure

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

# Page: Static Site Generator

# Static Site Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/build.py](website/build.py)
- [website/readme_parser.py](website/readme_parser.py)
- [website/tests/test_build.py](website/tests/test_build.py)
- [website/tests/test_readme_parser.py](website/tests/test_readme_parser.py)

</details>



## Purpose and Scope

The Awesome Python website (`awesome-python.com`) is a static site generated from the repository's `README.md`. Unlike the previous MkDocs implementation, the current system uses a custom build pipeline powered by Python, `markdown-it-py`, and Jinja2. This page details the technical implementation of `build.py`, the parsing logic in `readme_parser.py`, the data enrichment process with GitHub star counts, and the multi-tier sorting algorithm used to organize resources.

## Build Pipeline Overview

The build process transforms unstructured Markdown into a structured hierarchy of Python objects, enriches them with external metadata, and renders them into a multi-page static site.

```mermaid
graph TD
    subgraph "Input Space (Natural Language)"
        RM["README.md"]
        SM["SPONSORSHIP.md"]
        GS["github_stars.json"]
    end

    subgraph "Code Entity Space (Processing)"
        RP["readme_parser.py"]
        BP["build.py"]
        SE["sort_entries()"]
        JR["Jinja2 Environment"]
    end

    subgraph "Output Space (Static Assets)"
        HP["index.html (Homepage)"]
        CP["categories/*.html (Category Pages)"]
        ST["sitemap.xml / robots.txt"]
        LL["llms.txt"]
    end

    RM -->|parse_readme| RP
    RP -->|ParsedGroup / ParsedSection| BP
    GS -->|load_stars| BP
    BP -->|TemplateEntry| SE
    SE -->|Sorted List| JR
    SM -->|parse_sponsors| BP
    JR --> HP
    JR --> CP
    JR --> ST
    JR --> LL
```

Sources: [website/build.py:1-31](), [website/readme_parser.py:1-46]()

## Data Models and Parsing

The system uses `readme_parser.py` to convert the `README.md` AST (Abstract Syntax Tree) into typed dictionaries.

### Key Data Structures

| Class/Type | File | Description |
|:---|:---|:---|
| `ParsedEntry` | [website/readme_parser.py:18-23]() | Represents a single tool/library with name, URL, and description. |
| `ParsedSection` | [website/readme_parser.py:26-32]() | A category (e.g., "Web Frameworks") containing multiple entries. |
| `TemplateEntry` | [website/build.py:46-57]() | An enriched version of `ParsedEntry` containing star counts and commit metadata. |
| `TemplateCategory` | [website/build.py:67-67]() | Union type for standard sections and synthetic pages (like "Built-in"). |

### Parsing Logic
The `parse_readme` function in `readme_parser.py` uses `markdown-it-py` to traverse the document. It specifically looks for:
1.  **Groups**: Identified by bold text (e.g., `**Web Development**`) [website/readme_parser.py:328-333]().
2.  **Categories**: Identified by `###` (H3) headers [website/readme_parser.py:341-344]().
3.  **Entries**: Bullet points starting with a link `[Name](URL) - Description` [website/readme_parser.py:208-210]().
4.  **Subcategories**: Nested bullet points or text-only labels within a list [website/readme_parser.py:211-230]().

Sources: [website/readme_parser.py:1-230](), [website/build.py:39-68]()

## Star Enrichment and Ranking

A core feature of the generator is the integration of GitHub star counts to provide social proof and ranking.

### Metadata Enrichment
The `annotate_entries_with_stars` function matches entries against `github_stars.json`. It extracts the GitHub owner/repo string using `extract_github_repo` and assigns `stars` and `last_commit_at` values to the `TemplateEntry` object [website/build.py:82-85](), [website/build.py:1020-1045]().

### The Three-Tier Sort Logic
The `sort_entries` function implements a specific hierarchy to ensure high-quality and official resources appear first:

1.  **Tier 1 (Starred)**: GitHub projects with star counts, sorted by `stars` descending [website/build.py:107-109]().
2.  **Tier 2 (Built-in)**: Python Standard Library modules (detected via `docs.python.org` domain), sorted alphabetically [website/build.py:110-111]().
3.  **Tier 3 (Others)**: Non-GitHub links or GitHub links without cached star data, sorted alphabetically [website/build.py:112-112]().

```python
def sort_key(entry: TemplateEntry) -> tuple[int, int, int, str]:
    stars = entry["stars"]
    name = entry["name"].lower()
    if stars is not None:
        builtin = 1 if entry.get("source_type") == "Built-in" else 0
        return (0, -stars, builtin, name)
    if entry.get("source_type") == "Built-in":
        return (1, 0, 0, name)
    return (2, 0, 0, name)
```
Sources: [website/build.py:98-114](), [website/build.py:70-85]()

## Output Generation

The generator produces a variety of files to support both human users and automated crawlers.

### URL and Slug Generation
Slugs are generated using `slugify`, which converts names to lowercase, removes non-alphanumeric characters, and replaces spaces with dashes [website/readme_parser.py:54-60]().
*   **Category Paths**: `/categories/{slug}/` [website/build.py:199-200]().
*   **Subcategory Paths**: `/categories/{cat_slug}/{sub_slug}/` [website/build.py:215-216]().

### Sitemap and SEO
*   **sitemap.xml**: Generated via `write_sitemap_xml`, including the homepage, sponsorship page, and all category/subcategory pages with their `lastmod` dates derived from file modification times [website/build.py:227-255]().
*   **robots.txt**: Includes a `Content-Signal` for AI crawlers (`ai-input=yes, ai-train=yes`) and points to the sitemap [website/build.py:117-118]().
*   **llms.txt**: A Markdown-formatted file specifically for Large Language Models to consume the curated list efficiently [website/build.py:1150-1165]().

### Rendering Flow
The `build` function orchestrates the entire process:
1.  Loads the Jinja2 environment from `website/templates` [website/build.py:1064-1065]().
2.  Parses `README.md` and `SPONSORSHIP.md` [website/build.py:1069-1075]().
3.  Generates the `index.html` (homepage) containing all entries [website/build.py:1115-1128]().
4.  Iterates through categories to generate individual category and subcategory pages [website/build.py:1130-1148]().
5.  Writes discovery files (`robots.txt`, `sitemap.xml`, `llms.txt`) [website/build.py:1150-1174]().

Sources: [website/build.py:1061-1180](), [website/build.py:199-225]()

---

# Page: Frontend: Templates and Styles

# Frontend: Templates and Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [SPONSORSHIP.md](SPONSORSHIP.md)
- [website/static/main.js](website/static/main.js)
- [website/static/style.css](website/static/style.css)
- [website/templates/base.html](website/templates/base.html)
- [website/templates/category.html](website/templates/category.html)
- [website/templates/index.html](website/templates/index.html)
- [website/templates/llms.txt](website/templates/llms.txt)
- [website/templates/sponsorship.html](website/templates/sponsorship.html)

</details>



This page documents the frontend architecture of awesome-python.com, covering the Jinja2 template hierarchy, the OKLCH-based design system, and the client-side JavaScript logic that powers search, filtering, and state management.

## Template Hierarchy

The website uses a modular Jinja2 template structure to maintain a consistent "shell" while providing specialized layouts for the homepage, category pages, and sponsorship information.

### Core Templates

| File | Purpose | Key Components |
| :--- | :--- | :--- |
| `base.html` | The root layout. | Meta tags, typography links, global footer, and `main.js` inclusion. [website/templates/base.html:1-97]() |
| `index.html` | The primary landing page. | Hero section, sponsor band, and the searchable project table. [website/templates/index.html:1-248]() |
| `category.html` | Dedicated pages for categories/tags. | Breadcrumbs, category-specific hero, and filtered project results. [website/templates/category.html:1-218]() |
| `sponsorship.html`| The sponsorship information page. | Tier details, audience metrics, and "Get Started" guide. [website/templates/sponsorship.html:1-210]() |
| `llms.txt` | Machine-readable catalog. | Markdown-formatted summary for LLM consumption. [website/templates/llms.txt:1-18]() |

### Template Data Flow

The following diagram illustrates how data entities from the build pipeline are mapped to template blocks.

**Entity to Template Mapping**
```mermaid
graph TD
    subgraph "Data Entities"
        C["TemplateCategory"]
        E["TemplateEntry"]
        S["Sponsor"]
    end

    subgraph "Jinja2 Templates"
        BASE["base.html"]
        INDEX["index.html"]
        CAT["category.html"]
    end

    BASE -- "provides block header/content" --> INDEX
    BASE -- "provides block header/content" --> CAT
    
    E -- "rendered in tbody" --> INDEX
    E -- "rendered in tbody" --> CAT
    C -- "populates hero-category-nav" --> INDEX
    S -- "populates sponsor-list" --> INDEX
```
Sources: [website/templates/base.html:61-68](), [website/templates/index.html:185-188](), [website/templates/category.html:134-137]()

## CSS Design System

The design system is defined in `website/static/style.css` and follows the principles outlined in `DESIGN.md`. It emphasizes density, editorial typography, and a warm palette.

### OKLCH Color Palette
The project mandates the use of the `oklch()` color space for perceptually uniform brightness and saturation. [website/static/style.css:15-71]()

*   **Canvas:** `--bg-page` (`oklch(96.8% 0.018 80)`) provides a warm ivory background. [website/static/style.css:15]()
*   **Ink:** `--ink` (`oklch(22% 0.02 55)`) for primary text, with `--ink-muted` for meta-information. [website/static/style.css:20-22]()
*   **Accent:** `--accent` (`oklch(58% 0.16 45)`) is a brown-red reserved strictly for interactive elements like tags and hover states. [website/static/style.css:25-28]()

### Typography
The system uses a serif/sans pairing:
*   **Display:** `Cormorant Garamond` (Weight 600) for headlines. [website/static/style.css:9]()
*   **Body:** `Manrope` (Weights 400, 600, 700, 800) for UI and content. [website/static/style.css:10]()

### Key Components
1.  **Shell Layout:** The `.section-shell` class uses `clamp` and `min` to manage responsive padding and maximum width (`84rem`). [website/static/style.css:12-13](), [website/static/style.css:127-131]()
2.  **Hero Animation:** The `.hero-sheen` element uses a CSS animation `sheen-drift` to create a subtle moving light effect. [website/static/style.css:181-186]()
3.  **Responsive Table:** The `.table` component uses `table-layout: fixed` with specific column widths. On mobile, the "Tags" column is hidden, and tags are moved into a `.mobile-cat` span under the project name. [website/static/style.css:198-201](), [website/templates/index.html:194-202]()

Sources: [website/static/style.css:7-71](), [DESIGN.md:57-115]()

## Client-Side Logic (`main.js`)

The `main.js` controller manages the interactive features of the single-page reference without requiring a full-blown framework.

### Search and Filtering
The `applyFilters()` function is the core logic for the library index. It filters the DOM rows based on the `searchInput` value and the `activeFilter` (tag).

**Search Logic Flow**
```mermaid
flowchart TD
    A["Input Event (Search/Tag Click)"] --> B["applyFilters()"]
    B --> C["collapseAll()"]
    C --> D{"For each row"}
    D --> E{"Matches activeFilter?"}
    E -- "No" --> F["Hide Row"]
    E -- "Yes" --> G{"Matches Search Query?"}
    G -- "No" --> F
    G -- "Yes" --> H["Show Row & Update Row Number"]
    H --> I["updateURL()"]
```
Sources: [website/static/main.js:133-195]()

### Key Functions

| Function | Purpose |
| :--- | :--- |
| `initRevealSections()` | Uses `IntersectionObserver` to trigger entrance animations for elements with `[data-reveal]`. [website/static/main.js:18-48]() |
| `applyFilters()` | Orchestrates visibility of `rows` based on `activeFilter` and `searchInput`. [website/static/main.js:133-195]() |
| `updateURL()` | Synchronizes the browser URL path and query string with the current filter/search state using `history.replaceState`. [website/static/main.js:222-227]() |
| `sortTable(col)` | Performs client-side sorting of the `tbody` based on project name, stars, or commit time. [website/static/main.js:246-285]() |
| `relativeTime(isoStr)` | Converts ISO timestamps into human-readable strings (e.g., "2 days ago"). [website/static/main.js:85-101]() |

### URL State Management
The site maps tags to clean URL paths (e.g., clicking the "Web Crawling" tag changes the URL to `/categories/web-crawling/`). This is handled by a JSON mapping injected into the HTML:
```html
<script type="application/json" id="filter-urls">{{ filter_urls_json | safe }}</script>
```
The `updateURL` function reads this mapping to determine the correct path for `history.replaceState`. [website/static/main.js:197-200](), [website/static/main.js:222-227]()

Sources: [website/static/main.js:1-285](), [website/templates/index.html:112]()

---

# Page: GitHub Stars Fetcher and Data Pipeline

# GitHub Stars Fetcher and Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [website/fetch_github_stars.py](website/fetch_github_stars.py)
- [website/tests/test_fetch_github_stars.py](website/tests/test_fetch_github_stars.py)

</details>



The GitHub Stars Fetcher is a specialized data ingestion component responsible for enriching the curated list with real-time metadata. It scans the project's `README.md`, identifies GitHub repositories, and queries the GitHub GraphQL API to retrieve star counts and commit activity. This data is persisted in a local JSON cache to ensure the build pipeline can generate the website without hitting API rate limits or requiring a network connection during the final rendering phase.

### Data Flow Overview

The pipeline operates in a sequential flow from raw Markdown to a structured JSON cache, which is then consumed by the site generator.

**Data Pipeline Logic Flow**

```mermaid
graph TD
    subgraph "Extraction Phase"
        A["README.md"] --> B["extract_github_repos()"]
        B --> C["Set of owner/repo strings"]
    end

    subgraph "Update Phase"
        C --> D["main() Logic"]
        E["github_stars.json (Old)"] --> D
        D --> F{"Is Stale or Missing?"}
        F -- "Yes" --> G["fetch_batch() via GraphQL"]
        F -- "No" --> H["Keep Cached Data"]
    end

    subgraph "Persistence & Consumption"
        G --> I["save_cache()"]
        H --> I
        I --> J["github_stars.json (Updated)"]
        J --> K["build.py Site Generation"]
    end
```

Sources: [website/fetch_github_stars.py:29-36](), [website/fetch_github_stars.py:96-108](), [website/fetch_github_stars.py:118-133]()

---

### Implementation Details

#### 1. Repository Extraction
The script uses `extract_github_repos` to parse the `README.md`. It utilizes a regular expression to find all GitHub URLs and then applies `extract_github_repo` (imported from `build.py`) to normalize them into `owner/repo` strings [website/fetch_github_stars.py:29-36](). The script also explicitly adds `vinta/awesome-python` to the set to ensure the main repository's stats are always included [website/fetch_github_stars.py:105-105]().

#### 2. GraphQL Query Batching
To minimize network overhead and stay within GitHub API rate limits, the fetcher batches requests.
*   **Batch Size**: 50 repositories per request [website/fetch_github_stars.py:21-21]().
*   **Aliasing**: Since a single GraphQL query cannot have duplicate root fields, `build_graphql_query` assigns an alias (e.g., `repo_0`, `repo_1`) to each repository lookup [website/fetch_github_stars.py:48-58]().
*   **Validation**: Before building the query, the script validates repository owners and names against `GITHUB_OWNER_RE` and `GITHUB_NAME_RE` to prevent GraphQL injection and handle malformed URLs [website/fetch_github_stars.py:53-54]().

#### 3. Metadata Schema
The pipeline retrieves three specific data points for every repository:
*   `stargazerCount`: The total number of stars.
*   `owner.login`: The current owner (handles renames).
*   `committedDate`: The timestamp of the latest commit on the default branch.

**Code Entity Mapping: GraphQL to JSON**

```mermaid
graph LR
    subgraph "GitHub GraphQL Schema"
        G1["stargazerCount"]
        G2["owner { login }"]
        G3["target { committedDate }"]
    end

    subgraph "fetch_github_stars.py Entities"
        F1["parse_graphql_response()"]
        F2["fetch_batch()"]
    end

    subgraph "website/data/github_stars.json"
        J1["stars"]
        J2["owner"]
        J3["last_commit_at"]
        J4["fetched_at"]
    end

    G1 & G2 & G3 --> F1
    F2 --> F1
    F1 --> J1 & J2 & J3
    F1 -- "Current UTC" --> J4
```

Sources: [website/fetch_github_stars.py:55-55](), [website/fetch_github_stars.py:61-78](), [website/fetch_github_stars.py:163-163]()

---

### Caching Strategy

The system employs a "Stale-While-Revalidate" approach to manage the `website/data/github_stars.json` file.

| Policy | Value | Description |
| :--- | :--- | :--- |
| **Max Cache Age** | 12 Hours | Repositories fetched within this window are skipped during updates [website/fetch_github_stars.py:16-16](). |
| **Pruning** | Automatic | Entries in the JSON file that no longer appear in `README.md` are removed [website/fetch_github_stars.py:111-115](). |
| **Persistence** | Per-Batch | The cache is saved to disk after every successful batch of 50 repos to prevent data loss if the process is interrupted [website/fetch_github_stars.py:168-169](). |
| **Timeout** | 30 Seconds | Requests to GitHub are timed out to prevent hanging the CI pipeline [website/fetch_github_stars.py:145-145](). |

Sources: [website/fetch_github_stars.py:16-21](), [website/fetch_github_stars.py:111-128]()

---

### CI/CD Integration

The fetcher is integrated into the `Deploy Website` GitHub Actions workflow, ensuring the website always displays fresh data.

1.  **Cache Restoration**: The workflow attempts to restore `website/data/github_stars.json` using `actions/cache/restore`. It uses a key based on the current date (e.g., `github-stars-2025-05-20`) [/.github/workflows/deploy-website.yml:44-50]().
2.  **Execution**: The command `make fetch_github_stars` is executed. This runs the script with a `GITHUB_TOKEN` secret [/.github/workflows/deploy-website.yml:52-57]().
3.  **Error Handling**: If the fetch fails, the workflow continues using the previously cached data rather than failing the entire build [/.github/workflows/deploy-website.yml:54-54]().
4.  **Verification**: Before building the site, the workflow verifies that `github_stars.json` exists and contains valid JSON [/.github/workflows/deploy-website.yml:66-73]().
5.  **Schedule**: This process runs automatically every day at 00:00 UTC via a cron schedule [/.github/workflows/deploy-website.yml:6-7]().

Sources: [/.github/workflows/deploy-website.yml:6-8](), [/.github/workflows/deploy-website.yml:44-73]()

---

# Page: CI/CD and Developer Tooling

# CI/CD and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy-website.yml](.github/workflows/deploy-website.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the automation pipelines, development environment management, and local tooling used to maintain the Awesome Python repository and its companion website. The project utilizes GitHub Actions for continuous integration and deployment, `uv` for high-performance dependency management, and a `Makefile` to provide a standardized interface for common tasks.

## Dependency Management with uv

The project uses `uv` as its primary package manager, as defined in the `pyproject.toml` file [pyproject.toml:26-32](). Dependencies are organized into logical groups to minimize environment overhead during CI and local development.

### Dependency Groups
The project defines four primary dependency groups in `pyproject.toml` [pyproject.toml:15-24]():

| Group | Purpose | Key Packages |
| :--- | :--- | :--- |
| `build` | Generating the static website | `httpx`, `jinja2`, `markdown-it-py` |
| `lint` | Code quality and type checking | `ruff`, `ty` |
| `test` | Unit and integration testing | `pytest` |
| `dev` | Local development environment | Includes `build`, `lint`, `test`, plus `watchdog` |

The `uv.lock` file ensures reproducible builds by pinning exact versions and hashes for all transitive dependencies [uv.lock:1-24]().

### Developer Tooling to Code Mapping
The following diagram illustrates how developer-facing commands interact with the underlying tools and configuration.

**Developer Interface Mapping**
```mermaid
graph TD
    subgraph "Local Environment"
        M["Makefile"]
        UV["uv Package Manager"]
    end

    subgraph "Tooling Space"
        R["ruff (Linter/Formatter)"]
        T["ty (Type Checker)"]
        P["pytest (Test Runner)"]
        W["watchdog (File Monitor)"]
        B["build.py (SSG)"]
        F["fetch_github_stars.py (API Client)"]
    end

    M -- "make lint" --> R
    M -- "make typecheck" --> T
    M -- "make test" --> P
    M -- "make preview" --> W
    M -- "make build" --> B
    M -- "make fetch_github_stars" --> F

    UV -- "uv sync" --> UV_LOCK["uv.lock"]
    UV -- "uv run" --> ToolingSpace
```
Sources: [Makefile:1-33](), [pyproject.toml:15-24](), [uv.lock:1-24]()

---

## Local Development Workflow

The `Makefile` serves as the entry point for all developer operations, abstracting the complexity of `uv run` commands.

### Common Commands
*   **`make install`**: Synchronizes the local environment with the locked dependencies [Makefile:4-5]().
*   **`make build`**: Executes the static site generator located at `website/build.py` [Makefile:22-23]().
*   **`make test`**: Runs the test suite in `website/tests/` using `pytest` [Makefile:10-11]().
*   **`make lint` / `make format`**: Uses `ruff` to enforce coding standards [Makefile:13-17]().
*   **`make typecheck`**: Uses `ty` to perform static type analysis on the `website` directory [Makefile:19-20]().

### The Preview System
The `make preview` command provides a hot-reloading environment for frontend development [Makefile:25-32](). It performs two concurrent actions:
1.  Starts `watchmedo` (from the `watchdog` package) to monitor changes in `.md`, `.html`, `.css`, and `.py` files. When a change is detected, it triggers `website/build.py`.
2.  Serves the `website/output/` directory via a local Python HTTP server on port 8000.

Sources: [Makefile:1-33](), [pyproject.toml:19-24]()

---

## GitHub Actions Workflows

The project employs two primary workflows to ensure code quality and handle site deployment.

### 1. Continuous Integration (`ci.yml`)
Triggered on every push to `master` and all pull requests [ci.yml:3-7](). Its primary role is to validate that changes do not break the build or fail tests.

**Execution Flow:**
1.  **Environment Setup**: Installs `uv` and synchronizes dependencies from the `build` group [ci.yml:21-27]().
2.  **Validation**: Executes `make test` to run the test suite [ci.yml:29-30]().
3.  **Build Check**: Executes `make build` to ensure the static site generation completes without errors [ci.yml:32-33]().

### 2. Website Deployment (`deploy-website.yml`)
Triggered on pushes to `master` and a nightly cron schedule at 00:00 UTC [deploy-website.yml:3-7]().

**The Data Flow and Star Fetching Logic**
This workflow manages the stateful `github_stars.json` file, which contains cached API data.

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant C as Cache (actions/cache)
    participant API as GitHub API
    participant SSG as build.py
    participant GP as GitHub Pages

    GHA->>C: Restore star data (key: github-stars-YYYY-MM-DD)
    GHA->>GHA: make fetch_github_stars
    GHA->>API: Request Star Counts & Metadata
    API-->>GHA: Return JSON
    GHA->>C: Save updated star data
    GHA->>GHA: make build
    Note over GHA, SSG: Consumes README.md + github_stars.json
    GHA->>GP: Upload artifact & Deploy
```

**Key Features of the Deployment Pipeline:**
*   **Caching**: It attempts to restore `website/data/github_stars.json` from a daily cache key to avoid hitting GitHub API rate limits [deploy-website.yml:44-50]().
*   **Star Fetching**: Runs `make fetch_github_stars` to update project metadata. If the fetch fails, the workflow continues using the cached data [deploy-website.yml:52-57]().
*   **Integrity Check**: Verifies that `github_stars.json` exists and is valid JSON before proceeding to the build step [deploy-website.yml:66-73]().
*   **Deployment**: Builds the site and uploads the `website/output/` directory to GitHub Pages [deploy-website.yml:74-83]().

Sources: [.github/workflows/ci.yml:1-34](), [.github/workflows/deploy-website.yml:1-84](), [Makefile:7-8](), [Makefile:22-23]()

---

# Page: Repository Architecture

# Repository Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [DESIGN.md](DESIGN.md)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This document outlines the architecture of the Awesome Python repository, detailing how its components interact to maintain and publish a curated list of Python resources. The architecture has evolved from a simple Markdown repository into a sophisticated static site pipeline that transforms structured content from `README.md` into a high-performance, searchable web application at [awesome-python.com](https://awesome-python.com/).

This page focuses on the technical structure, file organization, and the build pipeline. For details on the visual identity, see [Design System and Visual Language](#5.1). For details on the funding model, see [Sponsorship Model](#5.2).

## High-Level Architecture Overview

The Awesome Python architecture is structured around a central content file (`README.md`) which serves as the single source of truth. A Python-based build system parses this content, enriches it with external metadata (GitHub stars), and renders it using a custom design system.

### System Data Flow

```mermaid
graph TD
    subgraph "Content Layer"
        README["README.md (Source of Truth)"]
        SPONSORS["SPONSORSHIP.md"]
    end
    
    subgraph "Data Enrichment"
        FETCH["fetch_github_stars.py"]
        API["GitHub API"]
        JSON_DATA["website/data/github_stars.json"]
    end
    
    subgraph "Build Pipeline"
        PARSER["readme_parser.py"]
        BUILD["build.py"]
        JINJA["Jinja2 Templates"]
    end
    
    subgraph "Output"
        HTML["website/output/ (Static Site)"]
        LLMS["llms.txt"]
    end

    README --> PARSER
    API --> FETCH
    FETCH --> JSON_DATA
    JSON_DATA --> BUILD
    PARSER --> BUILD
    SPONSORS --> BUILD
    BUILD --> JINJA
    JINJA --> HTML
    BUILD --> LLMS
```

Sources: [CLAUDE.md:11-21](), [website/build.py:1-25](), [website/fetch_github_stars.py:1-15]()

## Core Components

### 1. Content Management
The repository maintains an "opinionated" list where every entry must follow a strict alphabetical order within its category.

*   **README.md**: The primary data store containing hierarchical categories and resource entries. [README.md:1-31]()
*   **CONTRIBUTING.md**: Defines the quality standards and the "one project per PR" rule. [CLAUDE.md:7-9]()
*   **SPONSORSHIP.md**: Manages sponsor tiers and placement logic, ensuring editorial independence. [CLAUDE.md:15]()

### 2. The Website Pipeline (`website/`)
The transformation from Markdown to HTML is handled by a custom Python suite rather than a generic static site generator.

*   **`readme_parser.py`**: A specialized parser that converts Markdown lists and headers into structured Python objects (`TemplateCategory` and `TemplateEntry`). [CLAUDE.md:19]()
*   **`fetch_github_stars.py`**: An asynchronous script that queries the GitHub API to update star counts and last-commit dates, caching results in `website/data/github_stars.json`. [website/fetch_github_stars.py:1-15](), [CLAUDE.md:18]()
*   **`build.py`**: The orchestration engine. It coordinates the parser, merges GitHub metadata, and uses Jinja2 to render the final HTML. [website/build.py:1-25](), [CLAUDE.md:17]()

### 3. Developer Tooling and CI/CD
The project uses `uv` for dependency management and a `Makefile` to standardize common operations.

*   **Makefile**: Provides a unified interface for the build pipeline. [Makefile:1-33]()
*   **GitHub Actions**: Automates PR linting (`ci.yml`) and nightly site deployments (`deploy-website.yml`). [CLAUDE.md:22]()

#### Makefile Command Map

| Command | Action | Code Reference |
| :--- | :--- | :--- |
| `make install` | Syncs dependencies using `uv` | [Makefile:4-5]() |
| `make fetch_github_stars` | Updates GitHub metadata | [Makefile:7-8]() |
| `make build` | Runs the static site generator | [Makefile:22-23]() |
| `make preview` | Starts a local server with live-reload | [Makefile:25-32]() |
| `make test` | Runs the Pytest suite for the pipeline | [Makefile:10-11]() |

## Repository Structure

```mermaid
directory-structure
.
├── .github/                # CI/CD Workflows
├── website/                # Core Website Logic
│   ├── data/               # Cached GitHub metadata
│   ├── static/             # CSS (OKLCH tokens), JS, and Images
│   ├── templates/          # Jinja2 HTML templates
│   ├── build.py            # SSG Entry point
│   ├── readme_parser.py    # Markdown parser
│   └── fetch_github_stars.py # API Fetcher
├── Makefile                # Task runner
├── pyproject.toml          # uv/Python configuration
├── README.md               # Source of Truth content
├── SPONSORSHIP.md          # Sponsorship definitions
└── DESIGN.md               # Visual language spec
```

Sources: [CLAUDE.md:11-23](), [Makefile:25-32]()

## Component Interaction Flow

The following diagram illustrates how the system transitions from "Natural Language" (Markdown) to "Code Entities" (Python Objects) and finally to the "User Interface".

```mermaid
flowchart TD
    subgraph "Natural Language Space (Markdown)"
        MD_CAT["## Category Name"]
        MD_ENTRY["* [Project](URL) - Description"]
    end

    subgraph "Code Entity Space (Python/Jinja2)"
        OBJ_CAT["TemplateCategory (class)"]
        OBJ_ENTRY["TemplateEntry (class)"]
        GH_DATA["github_stars.json (dict)"]
    end

    subgraph "UI Space (Browser)"
        DOM_TABLE["table.projects-table"]
        DOM_TAGS[".tag (OKLCH styled)"]
    end

    MD_CAT -->|readme_parser.py| OBJ_CAT
    MD_ENTRY -->|readme_parser.py| OBJ_ENTRY
    GH_DATA -->|build.py enrichment| OBJ_ENTRY
    OBJ_CAT -->|Jinja2 Loop| DOM_TABLE
    OBJ_ENTRY -->|Jinja2 Render| DOM_TABLE
    OBJ_ENTRY -->|Star Tiers| DOM_TAGS
```

Sources: [website/readme_parser.py:1-20](), [website/build.py:1-25](), [DESIGN.md:85-90]()

## Sub-Systems

### Design System and Visual Language
The website follows a "warm editorial" aesthetic defined in `DESIGN.md`. It mandates the use of OKLCH color tokens and a specific typography pairing (Cormorant Garamond and Manrope). This system ensures the site feels like a curated technical reference rather than a generic README mirror.

For details, see [Design System and Visual Language](#5.1).

### Sponsorship Model
The project maintains a strict separation between editorial content and sponsorship. Sponsors are listed in the header and a dedicated sponsorship page, but they cannot influence the curation of the `README.md`. The sponsorship data is parsed from `SPONSORSHIP.md` and integrated during the `build.py` execution.

For details, see [Sponsorship Model](#5.2).

---

# Page: Design System and Visual Language

# Design System and Visual Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DESIGN.md](DESIGN.md)
- [website/static/favicon.svg](website/static/favicon.svg)
- [website/static/og-image.png](website/static/og-image.png)
- [website/static/og-image.svg](website/static/og-image.svg)
- [website/static/style.css](website/static/style.css)

</details>



The visual language of awesome-python.com is defined by the **DESIGN.md** specification as "opinionated, confident, and dense" [DESIGN.md:15-15](). It is designed specifically for mid-to-senior Python developers who value information density and editorial authority over marketing aesthetics [DESIGN.md:16-17](). The system avoids common "SaaS" or "dark mode" developer tropes in favor of a warm, magazine-inspired aesthetic [DESIGN.md:43-48]().

## Visual Principles and Voice

The design system is built on four core principles:
1.  **The list is the hero**: Components like the hero section and sponsor bands must not compete with the tabular resource list for attention [DESIGN.md:51-51]().
2.  **Density is a feature**: Information is packed tightly to allow developers to compare multiple libraries at a glance [DESIGN.md:52-52]().
3.  **Editorial typography**: Visual interest is derived from typographic hierarchy and whitespace rather than icons or shadows [DESIGN.md:53-53]().
4.  **Warm, not cool**: The palette explicitly avoids pure grays and cool blues, opting for ivory, cream, and earthy tones [DESIGN.md:54-54]().

### Visual System Mapping

The following diagram bridges the conceptual design principles to the CSS implementation tokens and class structures.

**Design System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        [Editorial_Voice]
        [Dense_Utility]
        [Warm_Palette]
    end

    subgraph "Code Entity Space (CSS/HTML)"
        [Editorial_Voice] --> [Font_Pairing]
        [Dense_Utility] --> [Shell_Layout]
        [Warm_Palette] --> [OKLCH_Tokens]

        subgraph [Font_Pairing]
            [Cormorant_Garamond]
            [Manrope]
        end

        subgraph [Shell_Layout]
            [.section-shell]
            [.hero-shell]
        end

        subgraph [OKLCH_Tokens]
            [--bg-page]
            [--accent]
            [--ink]
        end
    end
    
    [Cormorant_Garamond] --- [website/static/style.css:9-9]
    [Manrope] --- [website/static/style.css:10-10]
    [.section-shell] --- [website/static/style.css:127-131]
    [--bg-page] --- [website/static/style.css:15-15]
```
Sources: [DESIGN.md:15-56](), [website/static/style.css:7-131]()

## Color System (OKLCH)

The project mandates the use of **OKLCH** color tokens to ensure perceptual uniformity [DESIGN.md:11-12](). Hex values are provided in documentation only as approximations [DESIGN.md:61-61]().

### Surface and Ink Tokens
| Token | OKLCH Value | Purpose |
| :--- | :--- | :--- |
| `--bg-page` | `oklch(96.8% 0.018 80)` | The primary "cream/ivory" canvas [DESIGN.md:65-65](). |
| `--bg-paper` | `oklch(98.6% 0.01 80)` | Warm white for content shells [DESIGN.md:66-66](). |
| `--ink` | `oklch(22% 0.02 55)` | Primary body text [DESIGN.md:73-73](). |
| `--ink-soft` | `oklch(38% 0.018 55)` | Secondary/meta copy [DESIGN.md:74-74](). |

### Interactive Accents
The accent tokens (`--accent`, `--accent-deep`, `--accent-soft`) are strictly reserved for interactive elements like links, hover states, and filter tags [DESIGN.md:78-83]().
*   **Primary Accent**: `oklch(58% 0.16 45)` (Brown-red) [website/static/style.css:25-25]().
*   **Tag Active State**: Uses a gradient from `--tag-active-start` to `--tag-active-end` [website/static/style.css:55-56]().

Sources: [DESIGN.md:59-90](), [website/static/style.css:15-71]()

## Typography Pairing

The system uses a strict pairing of a serif display face and a sans-serif body face [DESIGN.md:99-102]().

1.  **Display (Cormorant Garamond)**: Used for high-impact editorial moments, specifically the hero headline and section labels [DESIGN.md:108-112]().
2.  **Body (Manrope)**: Used for all functional interface elements, including the resource table, search input, and descriptions [DESIGN.md:113-116]().

### Type Scale Implementation
*   **Hero Headline**: Uses a fluid `clamp(4.5rem, 11vw, 8.5rem)` [DESIGN.md:108-108]().
*   **Standard Body**: Defined by `--text-base` at `1rem` [website/static/style.css:62-62]().
*   **Meta/Tags**: Defined by `--text-xs` at `0.8rem` [website/static/style.css:60-60]().

Sources: [DESIGN.md:97-120](), [website/static/style.css:9-10](), [website/static/style.css:60-64]()

## Layout and Component Vocabulary

### The Shell Layout
The site uses a "Shell" model to constrain content while maintaining responsiveness.
*   **`.section-shell`**: Sets a maximum width of `84rem` (`--shell-max`) and applies responsive padding using `clamp` [website/static/style.css:12-13](), [website/static/style.css:127-131]().

### Key Components
*   **Hero Section (`.hero`)**: A full-viewport (`100svh`) introduction featuring a dark earthy gradient and an animated "sheen" effect [website/static/style.css:150-160]().
*   **Resource Table**: A dense tabular view. It uses `position: sticky` for the table header (`thead`) to maintain context during long scrolls [website/static/style.css:443-447]().
*   **Filter Tags (`.tag`)**: Interactive pills used for category filtering. They utilize `--accent-soft` for backgrounds and transition on hover [website/static/style.css:54-57](), [website/static/style.css:577-584]().
*   **Sponsor Band**: A distinct horizontal section using `--bg-paper-strong` to differentiate it from the main resource list [DESIGN.md:67-67]().

**Component Relationship Diagram**
```mermaid
graph TD
    subgraph "Global Shell"
        [Main_Layout] --> [Hero_Section]
        [Main_Layout] --> [Content_Area]
        [Main_Layout] --> [Footer]
    end

    subgraph [Hero_Section]
        [.hero] --- [.hero-shell]
        [.hero-shell] --- [.hero-copy]
    end

    subgraph [Content_Area]
        [.section-shell] --- [.search-container]
        [.section-shell] --- [.category-table]
        [.category-table] --- [.row-entry]
    end

    subgraph [Code Entities]
        [.hero] --- [website/static/style.css:150-150]
        [.section-shell] --- [website/static/style.css:127-127]
        [.category-table] --- [website/static/style.css:417-417]
    end
```
Sources: [website/static/style.css:127-212](), [website/static/style.css:417-480]()

## Visual Language Do's and Don'ts

The `DESIGN.md` provides strict constraints for frontend contributors to maintain the "Editorial" voice.

### Do's
*   Use **OKLCH** for all new color definitions [DESIGN.md:87-87]().
*   Maintain high **information density**; avoid large cards or excessive whitespace between rows [DESIGN.md:52-52]().
*   Use **ink tokens** for non-interactive decorative elements (like badges) to avoid confusing them with links [DESIGN.md:89-89]().

### Don'ts
*   **No Green**: Do not use green even for "success" states; it is explicitly excluded from the palette [DESIGN.md:94-94]().
*   **No Dark Mode**: The system is "Light Theme Only" to signal a consistent, curated point of view [DESIGN.md:55-55]().
*   **No Cool Grays**: Avoid pure `#888` or blue-tinted grays; all neutrals must be warm [DESIGN.md:54-54]().
*   **No SaaS Marketing**: Avoid metric counters, "join now" bands, or feature grids [DESIGN.md:47-47]().

Sources: [DESIGN.md:85-96]()

---

# Page: Sponsorship Model

# Sponsorship Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SPONSORSHIP.md](SPONSORSHIP.md)
- [website/templates/sponsorship.html](website/templates/sponsorship.html)

</details>



The Awesome Python sponsorship model is designed to provide visibility for high-quality developer tools while maintaining the project's strict editorial standards. This page details the sponsorship tiers, the technical implementation of the sponsorship page, and the policies that ensure listings remain merit-based and independent of financial contributions.

## Sponsorship Tiers and Placement

Awesome Python offers two primary sponsorship tiers. These are placed at the very top of the `README.md` file to ensure maximum visibility to the repository's audience of professional developers [SPONSORSHIP.md:22-33]().

| Tier | Cost | README Placement | Website Placement |
| :--- | :--- | :--- | :--- |
| **Headline Sponsor** | $500/month | Large logo + one-line description (max 120 chars) at the absolute top [SPONSORSHIP.md:26-26](). | Logo link in the site's sponsor section [SPONSORSHIP.md:27-27](). |
| **Featured Sponsor** | $150/month | Text entry (`[Name](URL) - Description.`) below Headline sponsors [SPONSORSHIP.md:31-31](). | Text link in the site's sponsor section [SPONSORSHIP.md:32-32](). |

### Editorial Independence Policy
A core tenet of the repository is that sponsorship **does not influence** which projects are listed in the curated sections [SPONSORSHIP.md:52-52](). 
- All library listings are curated based on merit through the standard contribution process [SPONSORSHIP.md:52-52]().
- Sponsorship is strictly a logo/link placement in the header and on the dedicated sponsorship page [SPONSORSHIP.md:52-52]().
- The maintainers reserve the right to request changes to sponsor content if it is misleading or incompatible with formatting [SPONSORSHIP.md:54-55]().

**Sources:** [SPONSORSHIP.md:22-55]()

---

## Technical Implementation

The sponsorship system consists of a source document (`SPONSORSHIP.md`) and a rendered web page on `awesome-python.com/sponsorship/`.

### Data Flow: From Markdown to Web
The sponsorship information is maintained in `SPONSORSHIP.md` for GitHub visitors and then mirrored to the website via a Jinja2 template.

Title: Sponsorship Data Rendering Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SPONSORSHIP.md"] -- "Defines Tiers & Content" --> B["Sponsorship Policy"]
    end

    subgraph "Code Entity Space"
        B -- "Manual Update" --> C["website/templates/sponsorship.html"]
        D["build.py"] -- "Injects Stats" --> E["hero_stats"]
        C -- "Uses" --> E
        C -- "Extends" --> F["website/templates/base.html"]
    end
```
**Sources:** [SPONSORSHIP.md:1-55](), [website/templates/sponsorship.html:1-40]()

### The Sponsorship Template
The website's sponsorship page is defined in `website/templates/sponsorship.html`. It uses several specific CSS classes and logic blocks to render the tiers.

- **Hero Stats**: The template receives a `hero_stats` variable (likely injected during the build process) to display live repository metrics like star counts [website/templates/sponsorship.html:34-39]().
- **Tier Rendering**: Tiers are hardcoded in the HTML to match the `SPONSORSHIP.md` definitions, using classes like `.tier-list`, `.tier-price`, and `.tier-cta` [website/templates/sponsorship.html:108-154]().
- **Visual Design**: It utilizes the `sponsorship-hero` and `hero-sheen` components to maintain the "Awesome Python" visual identity while distinguishing the sponsorship section [website/templates/sponsorship.html:7-11]().

Title: Sponsorship Page Components
```mermaid
classDiagram
    class SponsorshipTemplate {
        +block title
        +block description
        +block header
        +block content
    }
    class HeroSection {
        +hero-kicker: "Sponsorship"
        +hero-proof: hero_stats
        +hero-action-primary: mailto link
    }
    class TierList {
        +tier: Headline Sponsor
        +tier: Featured Sponsor
    }
    SponsorshipTemplate *-- HeroSection
    SponsorshipTemplate *-- TierList
```
**Sources:** [website/templates/sponsorship.html:1-157]()

---

## Sponsorship Management Workflow

The process for onboarding a sponsor is handled manually via email to ensure quality control and adherence to formatting rules.

1.  **Inquiry**: Potential sponsors email `sponsorship@awesome-python.com` with their tier choice, content (URL, logo, description), and duration [SPONSORSHIP.md:41-45]().
2.  **Validation**: Maintainers verify the content against the 120-character limit and project compatibility [SPONSORSHIP.md:26-31]().
3.  **Deployment**:
    -   The `README.md` is updated manually to include the sponsor in the header.
    -   The `website/templates/sponsorship.html` is updated if there are changes to "Previously Sponsored By" or active tiers [website/templates/sponsorship.html:165-175]().
4.  **Automation**: The site is rebuilt via the CI/CD pipeline, and the updated star counts are reflected in the `hero_stats` on the sponsorship page [website/templates/sponsorship.html:34-39]().

**Sources:** [SPONSORSHIP.md:39-48](), [website/templates/sponsorship.html:159-177]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DESIGN.md](DESIGN.md)
- [README.md](README.md)
- [website/build.py](website/build.py)
- [website/readme_parser.py](website/readme_parser.py)
- [website/static/style.css](website/static/style.css)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used in the Awesome Python repository. It serves as a technical reference for onboarding engineers to understand the data structures, build logic, and architectural components.

## Domain Concepts

### Thematic Group
A top-level organizational unit that clusters multiple categories together. In `README.md`, these are represented by `H2` headers (e.g., **AI & ML**, **Web Development**).
*   **Implementation**: Parsed into the `ParsedGroup` TypedDict [website/readme_parser.py:35-38]().
*   **Data Flow**: The `parse_readme` function iterates through the AST to group `ParsedSection` objects under their respective `ParsedGroup` [website/readme_parser.py:284-300]().

### Category (Section)
A specific domain of Python tools (e.g., "Web Frameworks"). Each category contains a list of libraries and an optional description.
*   **Implementation**: Represented by the `ParsedSection` TypedDict [website/readme_parser.py:26-32]().
*   **Data Flow**: Extracted from `H3` headers in `README.md` [website/readme_parser.py:255-263]().

### Entry
A single resource listing within a category. It consists of a name, a URL, and a description.
*   **Implementation**: Defined as `ParsedEntry` during parsing [website/readme_parser.py:18-24]() and transformed into `TemplateEntry` for the site generator [website/build.py:46-57]().
*   **Sorting Logic**: Entries are sorted into three tiers: Starred GitHub repos, Built-in modules, and others [website/build.py:98-114]().

### Subcategory
A nested grouping within a Category, often used to further organize large lists (e.g., "Orchestration" within "AI and Agents").
*   **Implementation**: Identified when a list item contains text but no direct link, followed by a nested bulleted list [website/readme_parser.py:211-224]().

### Source Type
A classification of where the project is hosted or its nature (e.g., "Built-in", "GitLab", "External").
*   **Implementation**: Detected via the `detect_source_type` function based on URL domains [website/build.py:70-79]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **AST** | Abstract Syntax Tree generated by `markdown-it-py` to represent `README.md`. | [website/readme_parser.py:1-11]() |
| **OKLCH** | A perceptual color space used for all CSS variables to ensure visual consistency. | [website/static/style.css:15-71]() |
| **Slug** | A URL-friendly string generated from category or project names. | [website/readme_parser.py:54-60]() |
| **Also See** | Nested links within an entry that point to related resources or other awesome lists. | [website/readme_parser.py:13-15]() |
| **Shell** | The responsive container system (`.section-shell`) defining the site's layout width. | [website/static/style.css:127-131]() |

---

## Data Pipeline Architecture

The following diagram illustrates the transformation of raw Markdown data into the structured entities used by the website's Jinja2 templates.

### Data Transformation: Markdown to Template Entities
```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        RM_H2["H2: 'AI & ML'"]
        RM_H3["H3: 'Deep Learning'"]
        RM_DESC["_Libraries for..._"]
        RM_LI["- [PyTorch](url) - Desc."]
    end

    subgraph "Code Entity Space (readme_parser.py)"
        PG["ParsedGroup Class"]
        PS["ParsedSection Class"]
        PE["ParsedEntry Class"]
    end

    subgraph "Code Entity Space (build.py)"
        TC["TemplateCategory"]
        TE["TemplateEntry"]
    end

    RM_H2 -->|parsed as| PG
    RM_H3 -->|parsed as| PS
    RM_DESC -->|parsed as| PS
    RM_LI -->|parsed as| PE

    PG -->|contains| PS
    PS -->|contains| PE

    PS -.->|transformed to| TC
    PE -.->|enriched with stars| TE
```
**Sources**: [website/readme_parser.py:18-40](), [website/build.py:39-68]()

---

## Build System Glossary

### Star Fetcher
A script (`fetch_github_stars.py`) that queries the GitHub API to update the local cache of repository metadata.
*   **Storage**: Data is persisted in `website/data/github_stars.json` [website/build.py:88-95]().

### Synthetic Category
A category created programmatically during the build process that does not exist as a standalone section in `README.md`, such as the "Built-in" category.
*   **Implementation**: Created via the `synthetic_category` helper [website/build.py:223-224]().

### JSON-LD
Structured data (Schema.org) injected into HTML pages to improve SEO and provide machine-readable metadata about the curated lists.
*   **Implementation**: Generated by `build_homepage_json_ld` and `build_category_json_ld` [website/build.py:150-196]().

### The Build Workflow
```mermaid
graph LR
    subgraph "Input Files"
        R["README.md"]
        S["github_stars.json"]
    end

    subgraph "build.py Logic"
        P["parse_readme()"]
        ST["sort_entries()"]
        J["Jinja2 Environment"]
    end

    subgraph "Output (dist/)"
        H["index.html"]
        C["category/*.html"]
        SM["sitemap.xml"]
    end

    R --> P
    P --> ST
    S --> ST
    ST --> J
    J --> H
    J --> C
    ST --> SM
```
**Sources**: [website/build.py:240-310](), [website/readme_parser.py:248-315]()

---

## Quality Tiers (Editorial)

These terms are used in `CONTRIBUTING.md` and `PULL_REQUEST_TEMPLATE.md` to evaluate submissions.

*   **Industry Standard**: The dominant tool for a specific use case (e.g., `requests`) [.github/PULL_REQUEST_TEMPLATE.md:16]().
*   **Rising Star**: Projects with rapid growth, typically 5000+ stars in less than 2 years [CONTRIBUTING.md:24-29]().
*   **Hidden Gem**: High-quality, niche projects with 100-500 stars that solve specific problems elegantly [CONTRIBUTING.md:31-38]().

**Sources**: [CONTRIBUTING.md:18-39](), [.github/PULL_REQUEST_TEMPLATE.md:14-19]()