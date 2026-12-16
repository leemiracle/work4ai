# Page: Repository Overview

# Repository Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the **awesome-claude-code** repository architecture, data model, and automated systems. The repository maintains a curated collection of Claude Code resources (skills, workflows, commands, tools, etc.) using a CSV-first architecture where all resource metadata is stored in a single authoritative CSV file and processed through automated generation and validation pipelines.

The project focuses on high-quality resources that extend [Claude Code](https://code.claude.com/docs/), an agentic coding companion from Anthropic [README.md:7-11](). The repository architecture is designed to handle a large volume of resources while maintaining strict metadata standards, GitHub metric tracking, and multi-view documentation generation.

Sources: [README.md:7-11](), [CONTRIBUTING.md:13-27]()

---

## CSV-First Data Architecture

The repository implements a **single source of truth** pattern where `THE_RESOURCES_TABLE.csv` serves as the canonical data store for all resources. Every resource entry, metadata field, and relationship is encoded in this CSV file, and all documentation outputs are generated programmatically from this data.

### Core Data Flow

**Diagram: CSV-First Data Flow with Code Entities**

```mermaid
graph LR
    subgraph "Data Sources"
        CSV["THE_RESOURCES_TABLE.csv<br/>(20 columns)"]
        OVERRIDES["resource-overrides.yaml<br/>(manual corrections)"]
        CATEGORIES["categories.yaml"]
        TEMPLATES["README.template.md"]
    end
    
    subgraph "Python Processing Modules"
        SORT["scripts/resources/sort_resources.py"]
        GEN["scripts/readme/generate_readme.py"]
        VALIDATE["scripts/validation/validate_links.py"]
        TICKER["scripts/ticker/generate_ticker_svg.py"]
    end
    
    subgraph "Generated Outputs"
        README["README.md"]
        ALT_DIR["README_ALTERNATIVES/"]
        BADGES["assets/badge-*.svg"]
        TICKER_SVG["assets/repo-ticker.svg"]
    end
    
    CSV --> SORT
    OVERRIDES --> SORT
    
    SORT --> CSV
    
    CSV --> GEN
    CATEGORIES --> GEN
    TEMPLATES --> GEN
    OVERRIDES --> GEN
    
    GEN --> README
    GEN --> ALT_DIR
    GEN --> BADGES
    
    CSV --> VALIDATE
    OVERRIDES --> VALIDATE
    
    CSV --> TICKER
    TICKER --> TICKER_SVG
```

The data flow implements three distinct operations:

1. **Sorting** (`scripts/resources/sort_resources.py`): Reorders CSV rows by category, sub-category, and display name while preserving all metadata.
2. **Generation** (`scripts/readme/generate_readme.py`): Transforms CSV data into README variants using template interpolation.
3. **Validation** (`scripts/validation/validate_links.py`): Checks resource URLs, licenses, and metadata; respects overrides from `resource-overrides.yaml`.

Sources: [README.md:29-30](), [CONTRIBUTING.md:40-47]()

---

## Resource Data Model

### CSV Schema Structure

The `THE_RESOURCES_TABLE.csv` file defines the columns that capture all resource metadata. The system tracks GitHub-specific metrics (stars, last commit, created date) and licensing to ensure resource quality.

| Column Name | Data Type | Purpose |
|------------|-----------|---------|
| `ID` | String | Unique identifier (e.g., `skill-50f919d5`) |
| `Display Name` | String | Human-readable resource name |
| `Category` | String | Top-level classification |
| `Sub-Category` | String | Secondary classification |
| `Primary Link` | URL | Main resource URL |
| `Author Name` | String | Resource creator |
| `Active` | Boolean | Resource availability status |
| `License` | String | SPDX license identifier |
| `Description` | String | Resource description (markdown) |

Sources: [README.md:71-85](), [CONTRIBUTING.md:53-58]()

### Resource ID Format

Resource IDs follow a specific pattern to ensure uniqueness and traceability:
- **category-prefix**: Short identifier based on resource type (e.g., `skill`, `wf`, `cmd`, `tool`).
- **hash8**: A truncated hash computed from the Display Name to prevent collisions.

---

## Manual Override System

The system uses a mechanism to manually override automated validation and metadata updates for specific resources, defined in `resource-overrides.yaml`.

**Diagram: Override System Integration**

```mermaid
graph TB
    subgraph "Override Configuration"
        YAML["resource-overrides.yaml"]
    end
    
    subgraph "Override Processing"
        LOADER["Override loader"]
        MERGER["Field merger"]
    end
    
    subgraph "Validation System"
        VALIDATE["validate_links.py"]
        CHECK_SKIP["Check skip_validation flag"]
    end
    
    subgraph "Generation System"
        GEN_README["generate_readme.py"]
    end
    
    YAML --> LOADER
    LOADER --> MERGER
    
    MERGER --> CHECK_SKIP
    CHECK_SKIP --> VALIDATE
    
    MERGER --> GEN_README
```

### Override Behavior

Any field specified in the override configuration is **automatically locked** from validation updates. This allows maintainers to correct metadata that automated scripts might misidentify, such as licenses or broken link statuses. This is particularly useful for closed-source projects or those with non-standard licensing [CONTRIBUTING.md:53-58]().

Sources: [README.md:11](), [CONTRIBUTING.md:53-58]()

---

## Generation Pipeline Architecture

The documentation generation system transforms CSV data into the final `README.md` and alternative views through a multi-stage pipeline using templates.

**Diagram: Generation Pipeline Module Structure**

```mermaid
graph TB
    subgraph "Entry Point"
        MAKE_GEN["make generate"]
    end
    
    subgraph "Python Modules"
        MAIN["scripts/readme/generate_readme.py"]
        CSV_READER["csv_reader.py"]
        TEMPLATE_ENGINE["template_processor.py"]
    end
    
    subgraph "Data Inputs"
        CSV_DATA["THE_RESOURCES_TABLE.csv"]
        ANN_YAML["announcements.yaml"]
        CAT_YAML["categories.yaml"]
    end
    
    subgraph "Output Generation"
        ROOT_README["README.md"]
        ALT_VIEWS["README_ALTERNATIVES/"]
        MATRIX_VIEWS["44 View Matrix"]
    end
    
    MAKE_GEN --> MAIN
    MAIN --> CSV_READER
    MAIN --> TEMPLATE_ENGINE
    CSV_DATA --> CSV_READER
    ANN_YAML --> MAIN
    CAT_YAML --> MAIN
    MAIN --> ROOT_README
    MAIN --> ALT_VIEWS
```

### Generation Output

The pipeline generates the main `README.md` file and various alternative styles stored in `README_ALTERNATIVES/`. The system produces a matrix of views based on category and sort combinations (11 categories × 4 sort types = 44 files).

Sources: [README.md:27-30](), [README.md:43-65]()

---

## Automation Systems

### GitHub Actions Workflows

Automated workflows handle periodic updates to the repository, including the repo ticker and link validation.

**Diagram: GitHub Actions Workflow Integration**

```mermaid
graph TB
    subgraph "Scheduled Triggers"
        CRON_TICKER["Cron: Every 6 hours"]
        CRON_VALIDATE["Cron: Daily"]
    end
    
    subgraph "Workflow: update-repo-ticker.yml"
        TICKER_WORKFLOW["Ticker Workflow"]
        FETCH_DATA["scripts/ticker/fetch_repo_ticker_data.py"]
        GEN_TICKER["scripts/ticker/generate_ticker_svg.py"]
        COMMIT_TICKER["Commit updated SVG"]
    end
    
    subgraph "Workflow: validate-links.yml"
        VALIDATE_WORKFLOW["Validation Workflow"]
        RUN_VALIDATE["scripts/validation/validate_links.py"]
    end
    
    CRON_TICKER --> TICKER_WORKFLOW
    TICKER_WORKFLOW --> FETCH_DATA
    FETCH_DATA --> GEN_TICKER
    GEN_TICKER --> COMMIT_TICKER
    
    CRON_VALIDATE --> VALIDATE_WORKFLOW
    VALIDATE_WORKFLOW --> RUN_VALIDATE
```

### Claude Code Ticker
The **Claude Code Ticker** is a high-visibility component that displays scrolling repository statistics in the main README [README.md:16-24](). It utilizes `repo-ticker.csv` to store historical data and calculate deltas for the SVG animation.

Sources: [README.md:16-24](), [README.md:29-36]()

---

## Output Navigation System

The repository implements a visual navigation system using SVG badge assets to enable users to switch between different README views and categories. These badges are located in the `assets/` directory.

**View Dimensions:**
- **Display Styles**: Different layouts (Awesome, Classic, Extra) for browsing the resource list [README.md:5-7]().
- **Category Filters**: Dedicated views for specific resource types like "Agent Skills", "Infrastructure & DevOps", or "Security" [README.md:43-65]().

Sources: [README.md:5-7](), [README.md:31-47]()

---

# Page: Resource Ecosystem

# Resource Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ALTERNATIVES/README_AWESOME.md](README_ALTERNATIVES/README_AWESOME.md)
- [THE_RESOURCES_TABLE_NEW.csv](THE_RESOURCES_TABLE_NEW.csv)

</details>



This page defines what Claude Code resources are, documents the 11 resource categories and their organizational hierarchy, and explains notable patterns in the ecosystem such as the Ralph Wiggum technique. For information about how resource data is stored and validated, see [Resource Data Management](#3). For details on how resources are contributed to the repository, see [Contributing Resources](#6).

## What Are Claude Code Resources

Claude Code resources are community-created configurations, tools, scripts, and guides that extend or enhance the functionality of [Claude Code](https://code.claude.com/docs/), Anthropic's CLI-based AI coding assistant. Resources range from simple slash-commands (custom prompts) to complex orchestration frameworks that enable autonomous development workflows.

Resources in this ecosystem share common characteristics:
- **GitHub-hosted**: All resources tracked in this repository originate from public GitHub repositories or accessible URLs [THE_RESOURCES_TABLE_NEW.csv:1-10]().
- **Metadata-tracked**: Each resource has standardized metadata including author, license, description, and GitHub statistics [THE_RESOURCES_TABLE_NEW.csv:1]().
- **Community-curated**: Resources are submitted via GitHub Issues and reviewed before inclusion [README.md:11-13]().
- **Category-classified**: Every resource belongs to one of 11 main categories with optional sub-categorization [README.md:43-65]().

For details, see [What are Claude Code Resources](#2.1).

**Sources:** [README.md:1-23](), [THE_RESOURCES_TABLE_NEW.csv:1-10]()

## Category Taxonomy

The resource ecosystem organizes all resources into 11 primary categories, each serving a distinct purpose in the Claude Code workflow. Categories are defined in the system and stored in the `Category` field of `THE_RESOURCES_TABLE_NEW.csv`.

### Category Overview Diagram

```mermaid
graph TD
    Resources["Claude Code Resources<br/>(THE_RESOURCES_TABLE_NEW.csv)"]
    
    Resources --> Skills["Skills 🤖"]
    Resources --> Workflows["Agent Orchestration 🧠"]
    Resources --> Tooling["Tooling 🧰"]
    Resources --> Commands["Slash-Commands 🔪"]
    Resources --> ClaudeMD["CLAUDE.md Files 📂"]
    Resources --> Infrastructure["Providers, Runtime & Integration Infrastructure 🌐"]
    Resources --> Status["Status Lines 📊"]
    Resources --> Observability["Observability & Monitoring 🔍"]
    Resources --> Clients["Alternative Clients 📱"]
    Resources --> Docs["Documentation, Knowledge & Learning 🏛️"]
    Resources --> Research["Research & Scientific Inquiry 🔬"]
    
    Skills --> SkillDesc["Model-controlled configurations<br/>enabling specialized tasks"]
    Workflows --> WorkflowDesc["Tightly coupled resource sets<br/>for specific methodologies"]
    Tooling --> ToolDesc["Applications built on Claude Code<br/>beyond slash-commands"]
    Commands --> CmdDesc["Customized prompts controlling<br/>Claude behavior"]
    Infrastructure --> InfraDesc["Connectors, Runtimes, and<br/>MCP Servers"]
    Status --> StatusDesc["Customizations for Claude Code<br/>status bar functionality"]
    Observability --> ObsDesc["Session monitors and<br/>usage/cost tracking"]
    Clients --> ClientDesc["Alternative interfaces<br/>to Claude Code CLI"]
    Docs --> DocsDesc["Guides, Learning Academies,<br/>and Mirrors"]
    Research --> ResearchDesc["Scientific inquiry skills and<br/>literature analysis tools"]
```

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1](), [README.md:43-65]()

### Category Definitions

| Category | Emoji | Purpose | Example Resources |
|----------|-------|---------|-------------------|
| **Skills** | 🤖 | Model-controlled configurations (files, scripts, resources) enabling Claude Code to perform specialized tasks | AgentSys, Book Factory [README_ALTERNATIVES/README_AWESOME.md:81-83]() |
| **Agent Orchestration** | 🧠 | Tightly coupled sets of Claude Code-native resources for specific methodologies | Claude Code Agents, Harness [README_ALTERNATIVES/README_AWESOME.md:85-114]() |
| **Providers, Runtime & Integration Infrastructure** | 🌐 | MCP servers, local-first routers, and connectors that bridge Claude to external APIs or runtimes | llm-router, OpenWeb, chrome-cdp-ex [THE_RESOURCES_TABLE_NEW.csv:12-14]() |
| **Slash-Commands** | 🔪 | Customized, carefully refined prompts that control Claude's behavior | /add-to-changelog, /analyze-issue [README_ALTERNATIVES/README_AWESOME.md:154-165]() |
| **CLAUDE.md Files** | 📂 | Project-level instruction files that Claude Code automatically reads | andrej-karpathy-skills [README.md:71]() |
| **Observability & Monitoring** | 🔍 | Tools for tracking token usage, session costs, and agent performance | Session Monitors, Usage & Cost [README.md:61-64]() |
| **Status Lines** | 📊 | Configurations for Claude Code's status bar functionality | claude-pace, Claude HUD [README.md:34-35]() |
| **Alternative Clients** | 📱 | Alternative interfaces for interacting with Claude Code beyond the official CLI | (Tracking alternative client implementations) [README.md:50]() |
| **Documentation, Knowledge & Learning** | 🏛️ | Guides, learning academies, and tools for knowledge management | RAG Learning Academy, cxpak, Librarian [THE_RESOURCES_TABLE_NEW.csv:2-7]() |

For details, see [Category Structure and Taxonomy](#2.2).

**Sources:** [README.md:43-65](), [THE_RESOURCES_TABLE_NEW.csv:1-15](), [README_ALTERNATIVES/README_AWESOME.md:41-73]()

## Notable Resource Patterns

Beyond formal categories, certain patterns have emerged in the Claude Code ecosystem that represent significant approaches or methodologies.

### The Ralph Wiggum Technique

The **Ralph Wiggum** sub-category under "Agent Orchestration" represents a specific autonomous development pattern that has gained significant community recognition. It focuses on iterative, self-correcting loops where the agent is prompted to "keep trying" or refine its own output until a specific goal is met.

```mermaid
graph TB
    RalphCategory["Ralph Wiggum Sub-Category"]
    
    RalphCategory --> RalphTech["Technique: Autonomous<br/>iterative development"]
    
    RalphTech --> Resources["Iterative Workflow Patterns"]
    
    Resources --> Pattern["Pattern: Continuous AI agent<br/>execution until task complete"]
    
    Pattern --> Features["- Rate limiting<br/>- Exit detection<br/>- Circuit breakers<br/>- Safety guardrails"]
```

**Sources:** [README.md:58](), [README_ALTERNATIVES/README_AWESOME.md:46]()

### Agentic Workflow and Tooling Patterns

- **Subagent Teams**: Designing domain-specific agent teams and specialized agents (e.g., `Claude Code Agents` [README_ALTERNATIVES/README_AWESOME.md:85]()).
- **Context Management**: Tools that pack token-budgeted, annotated context bundles for specific tasks (e.g., `cxpak` [THE_RESOURCES_TABLE_NEW.csv:2]()).
- **Visual Documentation**: Turning selectors and text into pix-verified visual documentation artifacts (e.g., `showreel` [THE_RESOURCES_TABLE_NEW.csv:5]()).
- **Status Monitoring**: Real-time observability into token usage, rate limits, and git status (e.g., `claude-pace` [README_ALTERNATIVES/README_AWESOME.md:35]()).

For details, see [Notable Resource Patterns](#2.3).

**Sources:** [README.md:103](), [THE_RESOURCES_TABLE_NEW.csv:2-5](), [README_ALTERNATIVES/README_AWESOME.md:35, 85]()

## Resource Metadata Structure

Each resource in `THE_RESOURCES_TABLE_NEW.csv` follows a standardized schema with fields that capture both descriptive and quantitative metadata.

### CSV Schema Mapping

```mermaid
graph LR
    subgraph "Identification"
        ID["ID (e.g., docs-1444912b)"]
        DisplayName["Display Name"]
        PrimaryLink["Link"]
    end
    
    subgraph "Classification"
        Category["Category"]
        SubCategory["Sub-Category"]
        Description["Description"]
    end
    
    subgraph "Attribution"
        AuthorName["Author Name"]
        AuthorLink["Author Link"]
    end
    
    subgraph "Status Tracking"
        Active["Active (TRUE/FALSE)"]
        DateAdded["Date Added"]
        Stale["Stale (TRUE/FALSE)"]
    end
    
    ID --> DisplayName
    Category --> SubCategory
    PrimaryLink --> AuthorName
    Active --> Stale
```

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1-2]()

---

# Page: What are Claude Code Resources

# What are Claude Code Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [THE_RESOURCES_TABLE_NEW.csv](THE_RESOURCES_TABLE_NEW.csv)

</details>



This document defines Claude Code resources, explains what qualifies as a resource in this repository, and describes how resources extend Claude Code's capabilities. For information about the category taxonomy and organizational hierarchy, see **2.2 Category Structure and Taxonomy**. For notable patterns and techniques within the ecosystem, see **2.3 Notable Resource Patterns**.

## Purpose and Scope

This page explains the fundamental concept of "Claude Code resources" as implemented in this repository. It covers:
- The definition of Claude Code and its extensibility model.
- Criteria for resource inclusion in `THE_RESOURCES_TABLE.csv`.
- Resource types and their technical characteristics.
- How resources integrate with Claude Code's architecture.

## Claude Code Foundation

Claude Code is a CLI-based AI coding assistant from Anthropic that operates in terminal and IDE environments. It provides an agentic workflow system with multiple extension points:

```mermaid
graph TB
    ["User Terminal"] -- "Interacts with" --> ["Claude Code CLI"]
    
    ["Claude Code CLI"] -- "Loads" --> ["Agent Skills<br/>(~/.claude/skills/)"]
    ["Claude Code CLI"] -- "Invokes" --> ["Slash Commands<br/>(~/.claude/commands/)"]
    ["Claude Code CLI"] -- "Spawns" --> ["Sub Agents<br/>(~/.claude/subagents/)"]
    ["Claude Code CLI"] -- "Triggers" --> ["Hooks<br/>(~/.claude/hooks.json)"]
    ["Claude Code CLI"] -- "Updates" --> ["Status Line<br/>(~/.claude/statusline)"]
    ["Claude Code CLI"] -- "Reads" --> ["CLAUDE.md<br/>(project root)"]
    
    ["Agent Skills<br/>(~/.claude/skills/)"] --> ["Claude Execution Context"]
    ["Slash Commands<br/>(~/.claude/commands/)"] --> ["Claude Execution Context"]
    ["Sub Agents<br/>(~/.claude/subagents/)"] --> ["Claude Execution Context"]
    ["Hooks<br/>(~/.claude/hooks.json)"] --> ["Claude Execution Context"]
    ["Status Line<br/>(~/.claude/statusline)"] --> ["Terminal Display"]
    ["CLAUDE.md<br/>(project root)"] --> ["Claude Execution Context"]
```

**Claude Code Extension Architecture**

Sources: [README.md:7-7](), [README.md:43-65](), [THE_RESOURCES_TABLE_NEW.csv:8-11]()

## Resource Definition

A **Claude Code resource** is any shareable artifact that enhances, extends, or documents Claude Code's functionality. Resources in this repository meet these criteria:

| Criterion | Description | Example |
|-----------|-------------|---------|
| **Shareability** | Distributable as file(s), repository, or documentation | GitHub repository with `.claude/` directory |
| **Claude Code Integration** | Works with Claude Code's native extension points | MCP server or skill like `ai-research-skills` |
| **Community Value** | Provides reusable functionality or knowledge | Guide for running Claude Code on Android |
| **Maintenance Status** | Active or recently maintained | Resources flagged as `Stale: FALSE` in the registry |

### Resource Qualification Workflow

```mermaid
graph TD
    ["Submission Issue"] -- "Manual Review" --> ["Is it Claude Code specific?"]
    ["Is it Claude Code specific?"] -- "No" --> ["Rejected"]
    ["Is it Claude Code specific?"] -- "Yes" --> ["Does it use extension points?"]
    
    ["Does it use extension points?"] -- "No" --> ["Is it documentation or workflow?"]
    ["Does it use extension points?"] -- "Yes" --> ["Extract Metadata"]
    
    ["Is it documentation or workflow?"] -- "No" --> ["Rejected"]
    ["Is it documentation or workflow?"] -- "Yes" --> ["Extract Metadata"]
    
    ["Extract Metadata"] --> ["Validate Links & Metrics"]
    
    ["Validate Links & Metrics"] --> ["THE_RESOURCES_TABLE_NEW.csv"]
    ["THE_RESOURCES_TABLE_NEW.csv"] -- "make generate" --> ["Updated READMEs"]
```

**Resource Intake and Validation Process**

Sources: [README.md:11-11](), [THE_RESOURCES_TABLE_NEW.csv:1-1]()

## Resource Metadata Schema

Each resource in the system is defined by a row in `THE_RESOURCES_TABLE_NEW.csv` [THE_RESOURCES_TABLE_NEW.csv:1-1](). This structured data maps directly to the generation pipeline.

```mermaid
erDiagram
    "THE_RESOURCES_TABLE_NEW.csv" {
        string ID PK "Unique resource identifier (e.g., docs-1444912b)"
        string DisplayName "Human-readable name (e.g., cxpak)"
        string Category "Top-level category (e.g., Documentation, Knowledge & Learning)"
        string SubCategory "Hierarchical classification (e.g., Obsidian)"
        string Link "Main URL (GitHub/Web)"
        string AuthorName "Creator name"
        string AuthorLink "Creator profile"
        bool Active "Inclusion status (TRUE/FALSE)"
        string Description "Markdown description"
        bool Stale "Maintenance flag (TRUE/FALSE)"
    }
```

**THE_RESOURCES_TABLE_NEW.csv Schema**

The CSV structure contains specific fields that categorize the resource. For example, `cxpak` is categorized under "Documentation, Knowledge & Learning" [THE_RESOURCES_TABLE_NEW.csv:2-2](), while `AI Research Skills` is under "Research & Scientific Inquiry" [THE_RESOURCES_TABLE_NEW.csv:8-8]().

Sources: [THE_RESOURCES_TABLE_NEW.csv:1-15]()

## Resource Categories

Resources are classified into primary categories based on their functional role in the Claude Code ecosystem.

### Category Taxonomy

| Category | Purpose | Example |
|----------|---------|---------|
| Documentation, Knowledge & Learning | Guides, tutorials, and knowledge bases | `Claude Code Guide` [README.md:76-77]() |
| Research & Scientific Inquiry | Specialized skills for academic/research tasks | `AI Research Skills` [THE_RESOURCES_TABLE_NEW.csv:8-8]() |
| Providers, Runtime & Integration | Infrastructure for running/connecting Claude | `llm-router` [THE_RESOURCES_TABLE_NEW.csv:12-12]() |
| Agent Orchestration | Management of subagents and teams | `Ralph Wiggum` [README.md:58-58]() |
| Skills | Model-controlled behavioral guidelines | `andrej-karpathy-skills` [README.md:71-72]() |

```mermaid
graph LR
    subgraph "Native Extensions"
        ["Agent Skills"]
        ["Slash Commands"]
        ["Hooks"]
    end
    
    subgraph "Infrastructure"
        ["Providers & Runtimes"]
        ["MCP Servers"]
    end
    
    subgraph "Knowledge"
        ["Guides"]
        ["Learning Academies"]
    end
    
    ["Claude Code CLI"] -- "Loads" --> "Native Extensions"
    ["Claude Code CLI"] -- "Uses" --> "Infrastructure"
    "Knowledge" -- "Explains" --> ["Claude Code CLI"]
```

**Resource Category Architecture**

Sources: [README.md:39-65](), [THE_RESOURCES_TABLE_NEW.csv:2-15]()

## Resource Types by Implementation

### 1. Model Context Protocol (MCP) Servers
Resources that extend Claude's capabilities by providing standardized tools and resources.
*   **Librarian**: An MCP server that gives Claude a markdown second-brain over Obsidian vaults [THE_RESOURCES_TABLE_NEW.csv:3-3]().
*   **NotebookLM MCP**: An MCP server that drives Google NotebookLM for citation-backed Q&A [THE_RESOURCES_TABLE_NEW.csv:4-4]().

### 2. File-Based Skills and Guides
Resources that modify Claude's behavior via prompts or local configurations.
*   **Andrej Karpathy Skills**: A drop-in `CLAUDE.md` providing behavioral guidelines [README.md:71-72]().
*   **AI Research Skills**: A catalog of 15 skills mapped to research stages [THE_RESOURCES_TABLE_NEW.csv:8-8]().

### 3. Integration Infrastructure
Tools that sit between the CLI and the model to optimize costs or access.
*   **llm-router**: A local-first router that sends prompts to the cheapest capable model [THE_RESOURCES_TABLE_NEW.csv:12-12]().
*   **SPARDA**: Converts Express or FastAPI apps into MCP servers [THE_RESOURCES_TABLE_NEW.csv:15-15]().

## Resource Discovery and Distribution

Resources are discovered through the CSV-driven registry and presented via the main `README.md` and alternative views.

```mermaid
graph TD
    ["THE_RESOURCES_TABLE_NEW.csv"] -- "Process" --> ["Generation Pipeline"]
    
    ["Generation Pipeline"] --> ["README.md (Curated List)"]
    ["Generation Pipeline"] --> ["Repo Ticker (Animated Stats)"]
    ["Generation Pipeline"] --> ["Recently Added (SVG)"]
```

**Resource Processing Pipeline**

The system highlights resources in several ways:
1.  **Table of Contents**: Categorized navigation in the main README [README.md:39-65]().
2.  **The Claude Code Ticker**: An animated SVG displaying metrics for featured projects [README.md:16-24]().
3.  **Recently Added**: A visual section showcasing the latest additions [README.md:27-36]().

Sources: [README.md:1-66](), [THE_RESOURCES_TABLE_NEW.csv:1-15]()

## Summary

Claude Code resources are shareable artifacts—ranging from MCP servers like `Librarian` to behavioral skills like `andrej-karpathy-skills`—that extend the core CLI's capabilities. They are managed via `THE_RESOURCES_TABLE_NEW.csv` and distributed through an automated pipeline that maintains a curated, high-quality ecosystem for developers.

---

# Page: Category Structure and Taxonomy

# Category Structure and Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ALTERNATIVES/README_AWESOME.md](README_ALTERNATIVES/README_AWESOME.md)
- [README_ALTERNATIVES/README_CLASSIC.md](README_ALTERNATIVES/README_CLASSIC.md)
- [config.yaml](config.yaml)

</details>



## Purpose and Scope

This document describes the organizational structure of the resource categories in the `awesome-claude-code` repository, their subcategories, and how the category system is implemented in the codebase. The category system serves as the primary organizational framework for classifying and presenting resources to users. Each resource in the collection belongs to exactly one category and optionally one subcategory within that category.

The taxonomy is defined as a "Single Source of Truth" in `config.yaml` [config.yaml:1-3](), which drives the generation of the main README and over 40 alternative view files [README_ALTERNATIVES/README_AWESOME.md:3-10]().

## Category System Overview

The repository organizes resources into categories defined in the global configuration. These categories represent distinct types of Claude Code enhancements or workflow components.

| Category | Prefix (Internal) | Submittable | Description |
|----------|-------------------|-------------|-------------|
| Start Here | `start` | Yes | Entry points for new users |
| From Anthropic | `anthropic` | **No** | Official resources from the model creators |
| Documentation, Knowledge & Learning | `docs` | Yes | Guides, wikis, and educational material |
| Research & Scientific Inquiry | `research` | Yes | Tools for academic and scientific workflows |
| Providers, Runtime & Integration | `providers` | Yes | Backend and infrastructure support |
| Remote Control, Notifications & Voice | `remote` | Yes | I/O extensions and remote interfaces |
| Alternative Clients | `clients` | Yes | Non-official interfaces to Claude Code |
| Status Lines | `statusline` | Yes | Status bar configurations and customizations |
| Infrastructure & DevOps | `devops` | Yes | IaC, deployment, and CI/CD tools |
| Agent Orchestration | `orchestration` | Yes | Systems for multi-agent coordination |
| Skills | `skill` | Yes | Model-controlled configurations for specialized tasks |

**Sources:** [config.yaml:29-64](), [README_ALTERNATIVES/README_AWESOME.md:41-74]()

### Category Data Model

The following diagram bridges the Natural Language definitions used in documentation to the Code Entities that process them during the generation pipeline.

```mermaid
graph TB
    subgraph "Natural Language Space (Metadata)"
        META["Resource Metadata"]
    end
    
    subgraph "Code Entity Space"
        CONF["config.yaml"]
        CSV["THE_RESOURCES_TABLE.csv"]
        GEN_SCRIPT["generate_readme.py"]
        TPL_AWESOME["README_AWESOME.md"]
    end
    
    subgraph "Category Properties"
        CAT_NAME["Category Name"]
        SUB_CAT["Sub-category Name"]
        PREFIX["Internal Prefix"]
    end
    
    CONF -- "Defines Hierarchy" --> CAT_NAME
    CONF -- "Defines Order" --> GEN_SCRIPT
    CAT_NAME -- "Stored in Column 3" --> CSV
    PREFIX -- "Historical ID Mapping" --> CONF
    
    CSV -- "Parsed by" --> GEN_SCRIPT
    GEN_SCRIPT -- "Populates Sections in" --> TPL_AWESOME
    
    SUB_CAT -- "Creates H3/H4 headers" --> GEN_SCRIPT
```

**Sources:** [config.yaml:1-29](), [README_ALTERNATIVES/README_AWESOME.md:3-40]()

## Category Hierarchy and Resource Distribution

The taxonomy is hierarchical, allowing for sub-categorization to manage high-density areas. The order of appearance in all generated documentation is strictly controlled by the sequence in `config.yaml` [config.yaml:1-14]().

```mermaid
graph TD
    ROOT["Awesome Claude Code Taxonomy"]
    
    ROOT --> SKILLS["Skills"]
    ROOT --> ORCH["Agent Orchestration"]
    ROOT --> OBS["Observability & Monitoring"]
    ROOT --> DOCS["Documentation & Learning"]
    
    ORCH --> ORCH_RALPH["Ralph Wiggum"]
    
    OBS --> OBS_SESS["Session Monitors"]
    OBS --> OBS_COST["Usage & Cost"]
    OBS --> OBS_OBS["Observability"]
    
    DOCS --> DOCS_OBS["Obsidian"]
```

**Key Hierarchy Details:**
*   **Agent Orchestration**: Includes the specialized "Ralph Wiggum" sub-category for autonomous loops [config.yaml:62]().
*   **Observability & Monitoring**: Highly granular, separating "Session Monitors", "Usage & Cost", and general "Observability" [config.yaml:70-72]().
*   **Submittable Flag**: Some categories like "From Anthropic" are marked `submittable: false`, meaning they are omitted from the automated recommendation issue forms [config.yaml:9-10]().

**Sources:** [config.yaml:29-74](), [README_ALTERNATIVES/README_AWESOME.md:43-52]()

## Subcategory Organization Patterns

### Functional Grouping: Observability
The Observability category demonstrates functional organization based on the type of data being monitored [config.yaml:67-72]().

| Subcategory | Purpose |
|-------------|---------|
| Session Monitors | Real-time tracking of active Claude sessions |
| Usage & Cost | Tracking token burn rates and financial metrics |
| Observability | General telemetry and logging |

**Sources:** [config.yaml:69-72](), [README_ALTERNATIVES/README_AWESOME.md:50-51]()

### Tool-Specific Grouping: Documentation
The Documentation category uses sub-categories to group resources for specific third-party ecosystems [config.yaml:35-38]().

| Subcategory | Focus |
|-------------|-------|
| Obsidian | Integration with Obsidian.md knowledge bases |

**Sources:** [config.yaml:37-38]()

## Category Configuration and Data Flow

The taxonomy is enforced through `config.yaml`, which acts as the schema for the generation pipeline.

```mermaid
graph LR
    subgraph "Configuration"
        CONFIG["config.yaml"]
    end
    
    subgraph "Data Input"
        CSV["THE_RESOURCES_TABLE.csv"]
    end
    
    subgraph "Processing"
        SYNC["sync_issue_form.py"]
        GEN["generate_readme.py"]
    end
    
    subgraph "Output"
        FORM["recommend-resource.yml"]
        README["README.md"]
    end
    
    CONFIG --> SYNC
    CONFIG --> GEN
    CSV --> GEN
    SYNC --> FORM
    GEN --> README
```

**Implementation Details:**
*   **Ordering**: The list order in `config.yaml` determines the order sections appear in the README [config.yaml:6]().
*   **Issue Form Sync**: The `scripts/sync_issue_form.py` script reads `config.yaml` to populate the category dropdown in GitHub Issue templates [config.yaml:20-22]().
*   **Internal Prefixes**: While IDs are now opaque 8-char hex strings, the `prefix` key in `config.yaml` is maintained for legacy ID support and uniqueness checks [config.yaml:24-28]().

**Sources:** [config.yaml:1-30](), [README_ALTERNATIVES/README_AWESOME.md:1-40]()

## Category Naming Conventions

### Display Names vs. Internal Mapping
*   **Name Field**: The `name` in `config.yaml` must match the "Category" column in `THE_RESOURCES_TABLE.csv` exactly [config.yaml:7]().
*   **Sub-Category Mapping**: Entries in the CSV whose Sub-Category is not explicitly listed in `config.yaml` are still rendered, grouped at the end of their parent category [config.yaml:18-19]().

**Sources:** [config.yaml:5-22](), [README_ALTERNATIVES/README_AWESOME.md:79]()

---

# Page: Notable Resource Patterns

# Notable Resource Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ALTERNATIVES/README_AWESOME.md](README_ALTERNATIVES/README_AWESOME.md)
- [README_ALTERNATIVES/README_CLASSIC.md](README_ALTERNATIVES/README_CLASSIC.md)
- [THE_RESOURCES_TABLE_NEW.csv](THE_RESOURCES_TABLE_NEW.csv)

</details>



## Purpose and Scope

This document identifies and explains recurring architectural patterns, implementation strategies, and organizational approaches that have emerged across the Claude Code resource ecosystem. These patterns represent community-validated solutions to common challenges in AI-assisted development workflows, such as autonomous task completion, context management, and quality enforcement.

For information about what qualifies as a Claude Code resource, see [What are Claude Code Resources](2.1). For the organizational hierarchy and category structure, see [Category Structure and Taxonomy](2.2).

---

## The Ralph Wiggum Pattern

The Ralph Wiggum technique represents the most significant autonomous workflow pattern in the ecosystem. Named after the persistent character from *The Simpsons*, this pattern enables Claude Code to work iteratively on tasks until completion without human intervention by running in an automated loop.

### Core Mechanism

The pattern typically involves a wrapper script (Bash, Python, or Rust) that monitors a specific task file and repeatedly invokes the `claude` CLI.

Title: Ralph Loop Architecture
```mermaid
graph TB
    subgraph "Ralph_Loop_Architecture"
        START["Start Task"] --> READ["Read prompt.md"]
        READ --> INVOKE["Invoke 'claude' CLI"]
        INVOKE --> EXECUTE["Execute Agent Actions"]
        EXECUTE --> CHECK{"Task Complete?"}
        CHECK -->|"Yes"| EXIT["Exit Loop"]
        CHECK -->|"No"| GUARD{"Safety Guards"}
        GUARD -->|"Max iterations"| ABORT["Abort with Status"]
        GUARD -->|"Rate limit"| BACKOFF["Exponential Backoff"]
        GUARD -->|"Continue"| READ
        BACKOFF --> READ
    end
```

**Core Pattern Elements:**

| Element | Purpose | Implementation |
|---------|---------|----------------|
| `prompt.md` | Task specification file | Markdown file containing objectives and exit criteria. |
| Completion Detection | Identifies task end | Pattern matching on agent output or existence of a "done" file. |
| Safety Guardrails | Prevents infinite loops | Iteration counters, rate limiting, and circuit breakers. |
| State Persistence | Maintains context | Session management and file-based state tracking. |

Sources: [README_ALTERNATIVES/README_AWESOME.md:46-46](), [README_ALTERNATIVES/README_CLASSIC.md:102-102]()

### Notable Implementations

Title: Ralph Implementation Ecosystem
```mermaid
graph LR
    subgraph "Ralph_Ecosystem"
        RALPH_ORCH["'ralph-orchestrator' (mikeyobrien)"]
        RALPH_BDD["'ralph-wiggum-bdd' (marcindulak)"]
        RALPH_AWESOME["'awesome-ralph' (Martin Joly)"]
    end
    
    subgraph "Implementation_Focus"
        RALPH_ORCH --> ROBUST["Robust orchestration<br/>75+ tests<br/>MIT licensed"]
        RALPH_BDD --> BDD["Behavior-Driven Development<br/>Bash script<br/>Interactive/Unattended modes"]
        RALPH_AWESOME --> CURATION["Resource curation<br/>Technique guides<br/>Community links"]
    end
```

Sources: [README_ALTERNATIVES/README_AWESOME.md:46-46](), [README_ALTERNATIVES/README_CLASSIC.md:102-102]()

---

## Agentic Workflow Patterns

The ecosystem demonstrates sophisticated patterns for coordinating AI agents across different architectural styles, moving from single-agent prompts to multi-agent teams.

### Orchestration Patterns

Title: Common Agentic Structures
```mermaid
graph TB
    subgraph "Subagent_Orchestration"
        MASTER["Master Agent"] --> PLAN["Plan Subagent"]
        MASTER --> EXPLORE["Explore Subagent"]
        MASTER --> TASK["Task Subagent"]
    end
    
    subgraph "Progressive_Skills"
        SKILL1["Basic Skill"] --> SKILL2["Intermediate Skill"]
        SKILL2 --> SKILL3["Advanced Skill"]
        SKILL3 --> COMPOSITE["Composite Capability"]
    end
    
    subgraph "Master-Clone_Architecture"
        MASTER_NODE["Master Instance"] --> CLONE1["Clone Worker 1"]
        MASTER_NODE --> CLONE2["Clone Worker 2"]
        MASTER_NODE --> CLONE3["Clone Worker 3"]
        CLONE1 --> MERGE["Result Aggregation"]
        CLONE2 --> MERGE
    end
```

**Pattern Characteristics:**

| Pattern | Use Case | Key Resources |
|---------|----------|---------------|
| Subagent Orchestration | Phase-based workflows | `Claude Code Agents`, `AgentSys` |
| Multi-Agent Learning | Educational mastery | `RAG Learning Academy` |
| Research Stages | literature → gap analysis | `AI Research Skills` |
| Adaptive Tutoring | adapt to learner feedback | `Bloom` |

Sources: [THE_RESOURCES_TABLE_NEW.csv:8-8](), [THE_RESOURCES_TABLE_NEW.csv:7-7](), [THE_RESOURCES_TABLE_NEW.csv:10-10](), [README_ALTERNATIVES/README_AWESOME.md:81-85]()

---

## Hook-Based Quality Control Patterns

Hooks enable automated quality enforcement at key points in the development lifecycle, allowing developers to "gate" code changes based on tests or linting.

### Hook Lifecycle Integration

Title: Hook Execution Flow
```mermaid
graph TB
    subgraph "Pre-Write_Hooks"
        PRE_WRITE["'pre_write_file'"] --> VALIDATE["Validation Logic"]
        VALIDATE --> TDD["'tdd-guard'"]
        VALIDATE --> STYLE["Style Enforcement"]
    end
    
    subgraph "Post-Write_Hooks"
        POST_WRITE["'post_write_file'"] --> FORMAT["Auto-format"]
        POST_WRITE --> BRITFIX["'britfix' (Spelling)"]
    end
    
    TDD --> BLOCK{"Violations?"}
    BLOCK -->|"Yes"| REJECT["Block write"]
    BLOCK -->|"No"| ALLOW["Allow write"]
```

**Hook Implementation Patterns:**

| Pattern | Hook Type | Example Resource |
|---------|-----------|------------------|
| Quality Gate | `pre_write_file` | `tdd-guard` |
| Auto-correction | `post_write_file` | `britfix` |
| Notification | `post_agent_response` | `CCNotify` |

Sources: [README_ALTERNATIVES/README_AWESOME.md:55-56](), [README_ALTERNATIVES/README_CLASSIC.md:125-130]()

---

## Usage Monitoring and Status Line Patterns

Multiple tools implement patterns for tracking Claude Code usage, providing insights into cost, token consumption, and productivity directly in the terminal environment.

### Analytics and Status Architecture

Title: Usage Tracking Data Flow
```mermaid
graph TB
    subgraph "Data_Collection"
        LOGS["~/.claude/logs/<br/>JSONL files"] --> PARSER["'claude-pace' / 'Claude HUD'"]
    end
    
    subgraph "Processing"
        PARSER --> DELTA["Pace Delta Calculation"]
        PARSER --> QUOTA["Quota Percentage (5h/7d)"]
    end
    
    subgraph "Visualization"
        DELTA --> HUD["'Claude HUD' (Status Line)"]
        QUOTA --> PACE["'claude-pace' (Bash + jq)"]
    end
```

**Common Metrics Tracked:**

| Metric | Purpose | Implementation Pattern |
|--------|---------|------------------------|
| Rate limit pace | Burn rate vs. time | `claude-pace` compares consumption rate against window time. |
| Context usage | Window monitoring | `Claude HUD` exposes context usage and active tools. |
| Visual feedback | Session status | `Clawd on Desk` reacts to thinking/typing states. |

Sources: [README_ALTERNATIVES/README_AWESOME.md:34-36](), [README_ALTERNATIVES/README_CLASSIC.md:51-74]()

---

## Navigation and Discovery Patterns

The repository itself utilizes a unique "Flat View" and "Style" navigation pattern to manage its extensive resource list. This is implemented via a matrix of 44+ generated files.

### View Matrix Architecture

Title: Documentation Navigation System
```mermaid
graph TD
    subgraph "Style_Selection"
        S1["Awesome"]
        S2["Extra"]
        S3["Classic"]
        S4["Flat"]
    end
    
    subgraph "Flat_View_Dimensions"
        CAT["Category (11 types)"]
        SORT["Sort Order (4 types)"]
    end
    
    S4 --> MATRIX["44-File Matrix"]
    MATRIX --> FILE["README_FLAT_{CAT}_{SORT}.md"]
    
    CAT --> |"e.g."| C1["Tooling"]
    SORT --> |"e.g."| O1["AZ"]
    
    C1 & O1 --> |"Resolves to"| R1["README_FLAT_TOOLING_AZ.md"]
```

Sources: [README_ALTERNATIVES/README_AWESOME.md:6-9](), [README_ALTERNATIVES/README_CLASSIC.md:8-11]()

---

## Summary

The Claude Code ecosystem demonstrates mature patterns across multiple dimensions:

- **Autonomous execution**: The Ralph Wiggum pattern enables unattended task completion via CLI loops.
- **Workflow orchestration**: Subagent and stage-based patterns (e.g., `AI Research Skills`) facilitate complex SDLC tasks.
- **Quality enforcement**: Hook-based validation ensures code integrity.
- **Metrics and visibility**: Status lines like `Claude HUD` and `claude-pace` provide real-time usage and quota tracking.
- **Knowledge Graphing**: Patterns like `Librarian` and `Bedrock` turn local markdown into structured second brains for the agent.

These patterns reflect community convergence on effective solutions and provide blueprints for new resource development.

Sources: [THE_RESOURCES_TABLE_NEW.csv:3-6](), [README_ALTERNATIVES/README_AWESOME.md:32-74]()

---

# Page: Resource Data Management

# Resource Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THE_RESOURCES_TABLE_NEW.csv](THE_RESOURCES_TABLE_NEW.csv)
- [resources/add_resource.py](resources/add_resource.py)
- [resources/create_resource_pr.py](resources/create_resource_pr.py)
- [resources/ids.py](resources/ids.py)
- [resources/move_resource.py](resources/move_resource.py)
- [resources/resource_utils.py](resources/resource_utils.py)
- [resources/update_resource.py](resources/update_resource.py)

</details>



The Resource Data Management system provides the foundational data infrastructure for the `awesome-claude-code` repository. All resource information is stored, validated, and maintained through `THE_RESOURCES_TABLE_NEW.csv`, which serves as the single source of truth for the entire repository. Supporting systems include automated PR creation, manual override mechanisms, and category-based sorting.

This page provides an overview of the data management architecture. For detailed schema information, see [CSV Schema and Structure](#3.1). For field definitions, see [Resource Metadata Fields](#3.2). For manual corrections and validation control, see [Manual Overrides System](#3.3). For resource organization, see [Resource Sorting](#3.4).

## Data Management Architecture

The repository implements a CSV-first architecture where `THE_RESOURCES_TABLE_NEW.csv` [resources/resource_utils.py:16-16]() serves as the canonical data source. The system uses a 12-column schema [resources/resource_utils.py:1-6]() and employs specialized Python scripts to handle row-level operations without causing global file churn.

### Data Entry and Modification Flow

```mermaid
graph TD
    subgraph "Entry_Points"
        ISSUE["GitHub Issue Submission"]
        CLI_ADD["make add-resource"]
        CLI_MOVE["make move-resource"]
        CLI_UPDATE["make update-resource"]
    end

    subgraph "Core_Logic"
        PARSE["parse_issue_form.py"]
        IDS["generate_resource_id()"]
        UTILS["resource_utils.py<br/>(append_to_csv / serialize_row)"]
    end

    subgraph "Storage"
        CSV["THE_RESOURCES_TABLE_NEW.csv<br/>(12-Column Schema)"]
    end

    subgraph "Downstream"
        GEN["generate_readme.py"]
        README["README.md"]
    end

    ISSUE --> PARSE
    CLI_ADD --> IDS
    CLI_ADD --> UTILS
    CLI_MOVE --> UTILS
    CLI_UPDATE --> UTILS
    PARSE --> IDS
    IDS --> UTILS
    UTILS --> CSV
    CSV --> GEN
    GEN --> README
```

Sources: [resources/resource_utils.py:1-32](), [resources/add_resource.py:119-142](), [resources/ids.py:16-18](), [resources/move_resource.py:124-130]()

## Resource Identity and Schema

Every resource is assigned an opaque, random 8-character hex ID [resources/ids.py:1-9](). This ID is decoupled from the resource's name or link, allowing metadata to change without losing the row's identity.

### The 12-Column Schema
The system enforces a strict 12-column structure [resources/resource_utils.py:19-33]():
1.  **ID**: Unique hex identifier.
2.  **Display Name**: The name shown in documentation.
3.  **Category**: Primary classification (validated against `config.yaml`).
4.  **Sub-Category**: Optional secondary classification.
5.  **Link**: The canonical URL (used for deduplication).
6.  **Author Name**: Credit for the resource creator.
7.  **Author Link**: Link to author's profile.
8.  **Active**: Boolean flag (`TRUE`/`FALSE`).
9.  **Date Added**: ISO timestamp of entry.
10. **Last Checked**: Timestamp of last validation.
11. **Description**: Curated blurb.
12. **Stale**: Flag for broken or outdated resources.

Sources: [resources/resource_utils.py:19-32](), [THE_RESOURCES_TABLE_NEW.csv:1-1]()

## Programmatic Row Management

Unlike standard CSV editors that may re-quote or re-format the entire file, the codebase uses line-oriented row edits [resources/resource_utils.py:37-43](). This ensures that only the specific line being added or modified is changed, preserving the original line endings and quoting style of all other rows.

### Row Manipulation Entities

| Entity | Function | Purpose |
|--------|----------|---------|
| `append_to_csv` | [resources/resource_utils.py:103-131]() | Appends a new row while honoring header order and timestamps. |
| `find_row_indices` | [resources/resource_utils.py:67-83]() | Locates specific rows by ID or Link to prevent duplicates. |
| `move_resource.py` | [resources/move_resource.py:1-16]() | Changes Category/Sub-Category while preserving all other metadata. |
| `update_resource.py` | [resources/update_resource.py:1-15]() | Updates content fields (Display Name, Link, Description). |

Sources: [resources/resource_utils.py:37-83](), [resources/move_resource.py:1-16](), [resources/update_resource.py:1-15]()

## Automated PR Pipeline

When a resource is submitted via a GitHub Issue and approved by a maintainer, the `create_resource_pr.py` script automates the integration [resources/create_resource_pr.py:1-6]().

```mermaid
graph LR
    subgraph "CI_Automation"
        APPROVE["Maintainer /approve"]
        FETCH["git pull origin main"]
        BRANCH["git checkout -b add-resource/..."]
        APPEND["append_to_csv()"]
        REGEN["generate_readme.py"]
        COMMIT["git commit & push"]
        PR["gh pr create"]
    end

    APPROVE --> FETCH
    FETCH --> BRANCH
    BRANCH --> APPEND
    APPEND --> REGEN
    REGEN --> COMMIT
    COMMIT --> PR
```

Sources: [resources/create_resource_pr.py:89-123](), [resources/resource_utils.py:133-150]()

## Validation and Data Integrity

The system maintains high data quality through several programmatic guards:
*   **Duplicate Detection**: `link_exists()` checks the CSV before adding new entries to prevent URL collisions [resources/add_resource.py:56-62]().
*   **Category Validation**: All scripts validate categories against `config.yaml` to ensure the generation pipeline won't fail [resources/add_resource.py:90-98]().
*   **Schema Enforcement**: Row operations fail-closed if they encounter multi-line values that would break the 12-column invariant [resources/resource_utils.py:79-80]().

Sources: [resources/add_resource.py:56-62](), [resources/resource_utils.py:79-80](), [resources/move_resource.py:72-80]()

---

# Page: CSV Schema and Structure

# CSV Schema and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THE_RESOURCES_TABLE_NEW.csv](THE_RESOURCES_TABLE_NEW.csv)

</details>



This document defines the schema, structure, and field specifications for `THE_RESOURCES_TABLE.csv`, the canonical data source for all Claude Code resources in the repository. This CSV file serves as the single source of truth from which all README variants and alternative views are generated.

For information about how resources are sorted within this CSV, see [Resource Sorting](#3.4). For details on how field values can be manually overridden, see [Manual Overrides System](#3.3). For metadata field usage and semantics, see [Resource Metadata Fields](#3.2).

## File Location and Role

The CSV file is located at the repository root:

```
THE_RESOURCES_TABLE.csv
```

This file acts as the database for the repository, storing structured metadata about 150+ Claude Code resources. Every README generation, validation check, and sorting operation reads from this file. It is the authoritative source that all scripts and workflows depend upon.

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1-1]()

## CSV File Format

The file follows standard CSV format:
- **Delimiter:** Comma (`,`)
- **Encoding:** UTF-8
- **Header Row:** Line 1 contains field names [THE_RESOURCES_TABLE_NEW.csv:1-1]()
- **Data Rows:** Lines 2+ contain resource records [THE_RESOURCES_TABLE_NEW.csv:2-15]()
- **Quoting:** Fields containing commas, newlines, or quotes are enclosed in double quotes (e.g., `"Documentation, Knowledge & Learning"`) [THE_RESOURCES_TABLE_NEW.csv:2-2]()
- **No Trailing Delimiters:** Each row ends after the last field.

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1-15]()

## Field Schema

### Complete Field List

The CSV contains 12 fields in the current implementation:

| Column | Field Name | Data Type | Required | Description |
|--------|-----------|-----------|----------|-------------|
| 1 | `ID` | String | Yes | Unique identifier with category prefix (e.g., `docs-1444912b`) |
| 2 | `Display Name` | String | Yes | Human-readable resource name shown in README |
| 3 | `Category` | String | Yes | Primary category name |
| 4 | `Sub-Category` | String | No | Optional subcategory grouping (e.g., `Obsidian`) |
| 5 | `Link` | URL | Yes | Main resource URL (GitHub repository or site) |
| 6 | `Author Name` | String | No | Resource creator or maintainer name |
| 7 | `Author Link` | URL | No | Author profile or website URL |
| 8 | `Active` | Boolean | Yes | `TRUE` or `FALSE` - whether resource is active |
| 9 | `Date Added` | DateTime | No | When resource was added to CSV |
| 10 | `Last Checked` | DateTime | No | Last validation check timestamp |
| 11 | `Description` | Text | Yes | Detailed Markdown-formatted resource description |
| 12 | `Stale` | Boolean | Yes | `TRUE` if repository has no recent updates |

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1-1]()

### Data Type Specifications

#### String Fields
- **Encoding:** UTF-8
- **Max Length:** No enforced limit, but descriptions are often highly detailed technical summaries. [THE_RESOURCES_TABLE_NEW.csv:2-2]()
- **Whitespace:** Leading/trailing whitespace preserved.
- **Empty Values:** Represented as empty string between delimiters.

#### Boolean Fields
- **Valid Values:** `TRUE` or `FALSE` (uppercase). [THE_RESOURCES_TABLE_NEW.csv:2-2]()
- **Fields:** `Active`, `Stale`.

#### DateTime Fields
- **Format:** Typically `YYYY-MM-DD` or empty if not yet populated.
- **Timezone:** All timestamps are in UTC.
- **Empty Values:** Represented as empty string. [THE_RESOURCES_TABLE_NEW.csv:2-2]()

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:2-15]()

## Field Definitions and Constraints

### Identity Fields

#### `ID`
- **Purpose:** Unique identifier for each resource.
- **Format:** `{prefix}-{hash}` (e.g., `docs-1444912b`, `research-d478f22a`). [THE_RESOURCES_TABLE_NEW.csv:2-8]()
- **Immutability:** Never changes after creation to maintain stable links in flat views.

#### `Display Name`
- **Purpose:** Human-readable name shown in all README variants.
- **Constraints:**
  - Must be unique within a category.
  - Typically matches repository name or project title (e.g., `cxpak`, `Librarian`). [THE_RESOURCES_TABLE_NEW.csv:2-3]()

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:2-10]()

### Categorization Fields

#### `Category`
- **Purpose:** Primary organizational grouping.
- **Valid Values:** Must match defined taxonomy (e.g., `"Documentation, Knowledge & Learning"`, `Research & Scientific Inquiry`). [THE_RESOURCES_TABLE_NEW.csv:2-8]()

#### `Sub-Category`
- **Purpose:** Secondary grouping within categories.
- **Examples:**
  - `Documentation, Knowledge & Learning` → `Obsidian` [THE_RESOURCES_TABLE_NEW.csv:3-3]()
- **Sorting:** Resources are grouped by subcategory in generated views.

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:2-8]()

### Link Fields

#### `Link`
- **Purpose:** Main URL to the resource.
- **Validation:** Checked during validation workflows to ensure availability. [THE_RESOURCES_TABLE_NEW.csv:2-2]()

#### `Author Link`
- **Purpose:** Optional link to the author's profile (e.g., `https://github.com/Barnett-Studios`). [THE_RESOURCES_TABLE_NEW.csv:2-2]()

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:2-10]()

## CSV Field Relationships Diagram

This diagram maps the natural language concepts of resource management to the specific columns found in `THE_RESOURCES_TABLE_NEW.csv`.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        identity["Unique Identity"]
        cat["Organization"]
        urls["Access Links"]
        content["Resource Content"]
        health["Resource Health"]
    end

    subgraph "Code Entity: THE_RESOURCES_TABLE_NEW.csv"
        ID["ID (Col 1)"]
        DisplayName["Display Name (Col 2)"]
        Category["Category (Col 3)"]
        SubCategory["Sub-Category (Col 4)"]
        Link["Link (Col 5)"]
        AuthorLink["Author Link (Col 7)"]
        Description["Description (Col 11)"]
        Active["Active (Col 8)"]
        Stale["Stale (Col 12)"]
    end

    identity --- ID
    identity --- DisplayName
    cat --- Category
    cat --- SubCategory
    urls --- Link
    urls --- AuthorLink
    content --- Description
    health --- Active
    health --- Stale

    style ID stroke-width:2px
    style Category stroke-width:2px
    style Link stroke-width:2px
```

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1-1]()

## Data Flow: From CSV to Documentation

The following diagram illustrates how `THE_RESOURCES_TABLE_NEW.csv` interacts with system entities to produce the repository's public-facing assets.

```mermaid
graph LR
    subgraph "Input Source"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
    end

    subgraph "Code Entities (Scripts & Logic)"
        IDS["resources/ids.py"]
        GEN["generate_readme.py"]
        VAL["validation/validate_links.py"]
    end

    subgraph "Final Assets"
        README["README.md"]
        ALT["Alternative Views"]
    end

    CSV --> IDS
    IDS -- "Generates IDs" --> CSV
    CSV --> VAL
    VAL -- "Updates Check Status" --> CSV
    CSV --> GEN
    GEN --> README
    GEN --> ALT

    style CSV stroke-width:4px
```

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1-1]()

## Validation Rules

- **Required Fields:** `ID`, `Display Name`, `Category`, `Link`, `Active`, `Description`, `Stale`. [THE_RESOURCES_TABLE_NEW.csv:1-1]()
- **Boolean Enforcement:** `Active` and `Stale` must be uppercase `TRUE` or `FALSE`. [THE_RESOURCES_TABLE_NEW.csv:2-2]()
- **Description Content:** Descriptions are rendered as Markdown. They should be technical, focusing on security, engineering quality, and specific Claude Code integration features (e.g., "sandboxed WASM plugin SDK", "trigram search"). [THE_RESOURCES_TABLE_NEW.csv:2-3]()

**Sources:** [THE_RESOURCES_TABLE_NEW.csv:1-15]()

---

# Page: Resource Metadata Fields

# Resource Metadata Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THE_RESOURCES_TABLE_NEW.csv](THE_RESOURCES_TABLE_NEW.csv)
- [resources/move_resource.py](resources/move_resource.py)
- [resources/resource_utils.py](resources/resource_utils.py)
- [resources/update_resource.py](resources/update_resource.py)

</details>



## Purpose and Scope

This document details all metadata fields tracked for each resource in the canonical `THE_RESOURCES_TABLE_NEW.csv`. Each field serves a specific purpose in resource management, validation, generation, or display. These fields are initially populated via the recommendation process [resources/resource_utils.py:133-150]() and maintained through automated scripts and manual overrides. The system uses a strict 12-column schema for data integrity [resources/resource_utils.py:18-33]().

---

## Field Categories Overview

Resource metadata fields are organized into functional categories based on their purpose in the resource lifecycle. The system distinguishes between user-provided content, system-generated identifiers, and temporal status markers.

**Diagram: Field Categories and Their Roles**

```mermaid
graph TB
    subgraph "Identity_Fields"
        ID["ID"]
        DisplayName["Display Name"]
    end
    
    subgraph "Classification_Fields"
        Category["Category"]
        SubCategory["Sub-Category"]
    end
    
    subgraph "Link_Fields"
        PrimaryLink["Link"]
    end
    
    subgraph "Attribution_Fields"
        AuthorName["Author Name"]
        AuthorLink["Author Link"]
    end
    
    subgraph "Status_Fields"
        Active["Active"]
        Stale["Stale"]
    end
    
    subgraph "Temporal_Fields"
        DateAdded["Date Added"]
        LastChecked["Last Checked"]
    end
    
    subgraph "Content_Fields"
        Description["Description"]
    end
```

Sources: [resources/resource_utils.py:18-33](), [THE_RESOURCES_TABLE_NEW.csv:1-1]()

---

## Complete Field Reference

The following table documents the 12 core metadata fields defined in `resource_utils.py` [resources/resource_utils.py:19-32]().

| Field Name | Index | Required | Purpose | Example Value |
|------------|-------|----------|---------|---------------|
| `ID` | 0 | Yes | Unique immutable identifier | `docs-1444912b` |
| `Display Name` | 1 | Yes | Human-readable resource name | `cxpak` |
| `Category` | 2 | Yes | Primary classification bucket | `Documentation, Knowledge & Learning` |
| `Sub-Category` | 3 | No | Granular grouping (e.g., Obsidian) | `Obsidian` |
| `Link` | 4 | Yes | Main resource URL | `https://github.com/Barnett-Studios/cxpak` |
| `Author Name` | 5 | Yes | Creator or organization name | `Barnett Studios` |
| `Author Link` | 6 | No | Author's profile or website | `https://github.com/Barnett-Studios` |
| `Active` | 7 | Yes | Visibility flag (`TRUE`/`FALSE`) | `TRUE` |
| `Date Added` | 8 | Yes | Initial registry timestamp | `2025-03-01:12-00-00` |
| `Last Checked` | 9 | Yes | Last validation timestamp | `2025-03-05:08-30-00` |
| `Description` | 10 | Yes | Technical summary of capabilities | `A code-intelligence Claude Code plugin...` |
| `Stale` | 11 | Yes | Health flag for inactive repos | `FALSE` |

Sources: [resources/resource_utils.py:18-33](), [THE_RESOURCES_TABLE_NEW.csv:1-12]()

---

## Identity Fields

### ID Field
The `ID` field is the primary key for each resource. It typically follows a pattern of `{category-prefix}-{hash}`. This field is immutable; even when a resource is moved between categories, it retains its original ID [resources/move_resource.py:6-9]().

**Diagram: ID Field Logic and System Association**

```mermaid
graph LR
    "Prefix" --> "ID_String"
    "Hash" --> "ID_String"
    
    subgraph "Code_Entity_Space"
        "ID_String" -- "Primary Key" --> CSV["THE_RESOURCES_TABLE_NEW.csv"]
        "ID_String" -- "Lookup" --> "find_row_indices()"
        "ID_String" -- "CLI Selector" --> "update_resource.py"
    end
```

Sources: [resources/resource_utils.py:67-83](), [resources/update_resource.py:53-54]()

### Display Name Field
The `Display Name` is the canonical name used in headers. It can be updated via the CLI using the `--display-name` flag in `update_resource.py` [resources/update_resource.py:56-56]().

---

## Classification Fields

### Category and Sub-Category
These fields control the structural placement of the resource.
- **Category**: Must match a name defined in `config.yaml` [resources/move_resource.py:72-80]().
- **Sub-Category**: Optional grouping within a category. If a resource is moved to a new category, the sub-category is cleared by default unless explicitly specified [resources/move_resource.py:7-9]().

---

## Status and Temporal Fields

The system tracks resource health through two primary flags and two timestamps.

**Diagram: Resource Status Transitions**

```mermaid
stateDiagram-v2
    [*] --> Active_TRUE: "append_to_csv()"
    Active_TRUE --> Stale_TRUE: "Validation detects inactivity"
    Active_TRUE --> Active_FALSE: "Manual administrative removal"
    
    note right of Active_TRUE
        Active=TRUE
        Stale=FALSE
    end note
```

- **Active**: A boolean string (`TRUE`/`FALSE`) that determines if the resource is rendered in the documentation.
- **Stale**: A health indicator used to flag resources that may no longer be maintained [resources/resource_utils.py:99-99]().
- **Date Added / Last Checked**: Timestamps formatted as `%Y-%m-%d:%H-%M-%S` [resources/resource_utils.py:116-117]().

---

## System Integration and Data Flow

Metadata is managed through specialized utility functions that ensure CSV integrity by performing line-oriented edits, preventing global re-quoting or EOL (End of Line) churn [resources/resource_utils.py:37-43]().

**Diagram: Metadata Modification Flow**

```mermaid
graph TD
    subgraph "CLI_Tools"
        Move["move_resource.py"]
        Update["update_resource.py"]
    end

    subgraph "Core_Logic"
        find_row_indices["find_row_indices()"]
        serialize_row["serialize_row()"]
    end

    subgraph "Storage"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
    end

    Move -- "Locates ID/Link" --> find_row_indices
    Update -- "Locates ID/Link" --> find_row_indices
    find_row_indices -- "Return Index" --> Move
    find_row_indices -- "Return Index" --> Update
    
    Move -- "Modify Fields" --> serialize_row
    Update -- "Modify Fields" --> serialize_row
    serialize_row -- "Write Line" --> CSV
```

Sources: [resources/resource_utils.py:44-57](), [resources/move_resource.py:124-126](), [resources/update_resource.py:125-126]()

---

# Page: Manual Overrides System

# Manual Overrides System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/add_resource.py](resources/add_resource.py)
- [resources/create_resource_pr.py](resources/create_resource_pr.py)
- [resources/ids.py](resources/ids.py)
- [resources/move_resource.py](resources/move_resource.py)
- [resources/resource_utils.py](resources/resource_utils.py)
- [resources/update_resource.py](resources/update_resource.py)

</details>



## Purpose and Scope

The Manual Overrides System provides a YAML-based configuration mechanism for overriding automated field detection and validation for specific resources. This system serves as a safety valve when automated validation or data synchronization cannot correctly handle edge cases such as Commons Clause licenses, temporarily unavailable repositories, or subdirectory links.

In the current architecture, while the primary data store is `THE_RESOURCES_TABLE_NEW.csv`, the overrides system ensures that manual corrections are preserved and take precedence over any automated updates to resource metadata.

---

## System Architecture

The override system sits between the canonical CSV data and all automated processes, providing manual control over specific resource fields. The resource identity is maintained via a unique, opaque ID generated during resource creation.

### Resource Identity and Flow

Resources are identified by a random 8-character hex token, which is independent of the link, name, or category [resources/ids.py:1-9](). This allows the override system to track a resource even if its URL or category changes.

```mermaid
graph TB
    CSV["THE_RESOURCES_TABLE_NEW.csv"]
    OVERRIDE["resource-overrides.yaml"]
    VALIDATE["Validation System"]
    GENERATE["generate_readme.py"]
    OUTPUT["README.md + variants"]
    
    CSV --> VALIDATE
    OVERRIDE --> VALIDATE
    
    VALIDATE -->|"respects locked fields"| CSV
    
    CSV --> GENERATE
    OVERRIDE --> GENERATE
    
    GENERATE -->|"overrides take precedence"| OUTPUT
    
    subgraph "Identity Management"
        RID["Resource ID (8-char hex)"]
        RID_GEN["generate_resource_id()"]
        RID_GEN --> RID
        RID -->|"Key for Overrides"| OVERRIDE
        RID -->|"COL_ID in CSV"| CSV
    end
```

**Sources:** [resources/ids.py:1-18](), [resources/resource_utils.py:18-32](), [resources/add_resource.py:7-11]()

---

### Field Precedence Hierarchy

The system implements a clear precedence order. When a resource is modified via `update_resource.py` or `move_resource.py`, the scripts target specific columns while leaving others untouched [resources/update_resource.py:2-10](), [resources/move_resource.py:2-11]().

| Level | Source | Behavior |
|-------|--------|----------|
| 1 | `resource-overrides.yaml` | Highest precedence; prevents any automated overwrite. |
| 2 | Manual CLI Updates | `update_resource.py` modifies CSV fields directly [resources/update_resource.py:124-126](). |
| 3 | CSV Field Value | The current state in `THE_RESOURCES_TABLE_NEW.csv`. |
| 4 | Auto-detected | Values fetched from GitHub API or external crawlers. |

**Sources:** [resources/update_resource.py:40-47](), [resources/resource_utils.py:38-43]()

---

## Override File Structure

The system is keyed by the `ID` column (COL_ID) defined in the 12-column schema [resources/resource_utils.py:20-32]().

### Example Structure

```yaml
overrides:
  # Example: Resource with Commons Clause restriction
  d0cfdd2b:
    license: "LicenseRef-MIT-Commons-Clause"

  # Example: Resource temporarily unavailable for validation
  984936a7:
    skip_validation: true
```

### Supported Override Fields

The system supports overriding the standard 12 columns of the schema [resources/resource_utils.py:18-32]():

| Column Index | Field Name | Description |
|--------------|------------|-------------|
| COL_DISPLAY | `display_name` | The name shown in READMEs. |
| COL_LINK | `link` | The canonical URL. |
| COL_ACTIVE | `active` | Boolean string ("TRUE"/"FALSE"). |
| COL_DESCRIPTION| `description`| The descriptive blurb. |
| COL_STALE | `stale` | Flag for unmaintained resources. |

**Sources:** [resources/resource_utils.py:18-32](), [resources/update_resource.py:41-47]()

---

## Data Flow for Resource Modifications

When a maintainer needs to manually override or update a resource, the `update_resource.py` and `move_resource.py` utilities provide a safe interface that preserves CSV integrity.

### Modification Logic

```mermaid
graph TD
    START["CLI: make update-resource"]
    FIND["find_row_indices()"]
    READ["read_lines()"]
    SPLIT["split_eol()"]
    SER["serialize_row()"]
    WRITE["write_lines()"]
    
    START --> READ
    READ --> FIND
    FIND -->|"Locate ID/Link"| SPLIT
    SPLIT -->|"Apply Changes"| SER
    SER --> WRITE
    
    subgraph "Integrity Guards"
        N_COLS["Check N_COLS == 12"]
        DUPE["Check Link Duplicates"]
    end
    
    FIND -.-> N_COLS
    SER -.-> DUPE
```

**Sources:** [resources/resource_utils.py:44-83](), [resources/update_resource.py:76-105](), [resources/move_resource.py:91-118]()

---

## Automatic Field Locking

The override system implements implicit field locking. In the CSV-first workflow, the `update_resource.py` script specifically targets fields like `display_name`, `link`, `author_name`, `author_link`, and `description` [resources/update_resource.py:41-47](). 

If a field is managed via `resource-overrides.yaml`, automated validation tools (such as link checkers) are instructed to skip updating those specific columns in `THE_RESOURCES_TABLE_NEW.csv`.

### Key Functions for Manual Updates
- `find_row_indices`: Locates the specific line in the CSV by ID or Link without parsing the entire file into memory, preventing global re-quoting or EOL churn [resources/resource_utils.py:67-83]().
- `split_eol`: Ensures that the original line ending (\r\n vs \n) is preserved during a manual override write [resources/resource_utils.py:44-49]().
- `serialize_row`: Uses `QUOTE_MINIMAL` to ensure that only fields requiring quotes are quoted, maintaining a clean git diff [resources/resource_utils.py:52-57]().

**Sources:** [resources/resource_utils.py:38-60](), [resources/update_resource.py:108-126]()

---

## Common Use Cases

1. **Category Re-filing**: Using `move_resource.py` to change a resource's category while keeping its unique ID and history intact [resources/move_resource.py:1-11]().
2. **Broken Link Suppression**: Setting `skip_validation: true` in the overrides for resources that use non-standard URL structures (e.g., deep links into monorepos) that trigger false positives in automated link checkers.
3. **Display Name Correction**: Overriding a GitHub-detected repository name with a more descriptive "Display Name" via the `--display-name` flag [resources/update_resource.py:56]().
4. **Stale Flagging**: Manually marking a resource as stale when automated activity detection fails to reflect the true maintenance status of a project [resources/resource_utils.py:31]().

**Sources:** [resources/move_resource.py:1-15](), [resources/update_resource.py:1-15](), [resources/resource_utils.py:1-6]()

---

# Page: Resource Sorting

# Resource Sorting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [resources/move_resource.py](resources/move_resource.py)
- [resources/resource_utils.py](resources/resource_utils.py)
- [resources/update_resource.py](resources/update_resource.py)

</details>



This document describes the automated sorting system that maintains consistent ordering of resources in the repository. The sorting ensures resources are presented in a predictable, hierarchical order based on category structure, sub-category groupings, and display names.

For information about the category taxonomy and classification system, see [Category Structure and Taxonomy](2.2). For details about the CSV schema and field definitions, see [CSV Schema and Structure](3.1).

---

## Purpose and Scope

The resource sorting system enforces a consistent, three-level ordering hierarchy across all resources in the repository. The source of truth, `THE_RESOURCES_TABLE_NEW.csv`, is processed in a deterministic order during the generation of documentation artifacts [Makefile:3-6]().

The sorting hierarchy follows these rules:
1.  **Category order** - Resources are grouped by their category according to the `order` defined in `config.yaml` [resources/move_resource.py:42-47]().
2.  **Sub-category order** - Within each category, resources are grouped by sub-category.
3.  **Display name order** - Within each sub-category, resources are sorted alphabetically by display name.

This ordering is critical for:
*   **README generation** - Ensures sections appear in the correct order when `generate_readme.py` processes the data [Makefile:33-34]().
*   **Visual consistency** - Makes it easy to find resources in the generated documentation.
*   **Diff clarity** - Sorted entries produce cleaner git diffs when resources are modified.
*   **Data integrity** - Provides a canonical ordering that can be verified in tests.

**Sources**: [Makefile:1-6](), [Makefile:33-34](), [resources/move_resource.py:42-47]()

---

## Sorting Implementation

### Sorting Logic Flow
The following diagram illustrates how the system processes resource data to maintain the hierarchy from the CSV source:

```mermaid
flowchart TD
    Start["generate_readme.py"] --> LoadCSV["Read THE_RESOURCES_TABLE_NEW.csv"]
    LoadCSV --> GroupCat["Group resources by COL_CATEGORY"]
    GroupCat --> SortCat["Sort Categories based on<br/>config.yaml order"]
    SortCat --> GroupSub["Group within Category<br/>by COL_SUBCATEGORY"]
    GroupSub --> SortName["Sort resources alphabetically<br/>by COL_DISPLAY"]
    SortName --> GenerateMD["Render to README.md via<br/>templates/"]
    GenerateMD --> End["Final Sorted README"]
```

**Sources**: [Makefile:3-6](), [resources/resource_utils.py:19-32](), [resources/move_resource.py:2-11]()

### Data Mapping to Sort Key
This diagram shows how CSV fields defined in `resource_utils.py` are mapped to code entities for the sorting and management process:

```mermaid
graph LR
    Row["CSV Row (List[str])"] --> ExtractFields["resource_utils.py Constants"]
    ExtractFields --> Cat["COL_CATEGORY (Index 2)"]
    ExtractFields --> Subcat["COL_SUBCATEGORY (Index 3)"]
    ExtractFields --> Name["COL_DISPLAY (Index 1)"]
    
    Cat --> Tuple["Tuple Key: (Category, Sub-Category, Display Name)"]
    Subcat --> Tuple
    Name --> Tuple
    
    Tuple --> GenLoop["README Generation Pipeline"]
```

**Sources**: [resources/resource_utils.py:18-32](), [resources/move_resource.py:108-111]()

---

## Resource Management and Re-filing

Sorting is maintained not just during generation, but also when resources are moved or updated. The system provides specific tools to handle these transitions without corrupting the CSV structure.

### Category and Sub-category Updates
When a resource is moved using `make move-resource`, the script `resources/move_resource.py` validates the target category against `config.yaml` [resources/move_resource.py:72-80](). If a sub-category is not explicitly provided during a move, it is cleared to prevent orphaned sub-categories under new parents [resources/move_resource.py:7-9]().

### Column Mapping Reference
The sorting logic relies on the canonical 12-column schema defined in `resources/resource_utils.py`:

| Constant | Index | CSV Header |
| :--- | :--- | :--- |
| `COL_DISPLAY` | 1 | Display Name |
| `COL_CATEGORY` | 2 | Category |
| `COL_SUBCATEGORY` | 3 | Sub-Category |

**Sources**: [resources/resource_utils.py:18-32](), [resources/move_resource.py:124-125]()

---

## The `make` Command System

Sorting and generation are managed through the `Makefile` to ensure consistency and maintain the "CSV-first" architecture [Makefile:3-6]().

### Makefile Integration

The `make generate` command is the primary entry point that triggers the documentation generation pipeline [Makefile:31-34]().

```makefile
# Makefile snippet
readme: $(DEPS_STAMP) ## Render README.md from the CSV + config (idempotent, fail-closed).
	$(PYTHON) generate_readme.py
```

The system ensures idempotency: re-running the command yields a byte-identical `README.md` because the input CSV is processed with a deterministic sort order [Makefile:5-6]().

### Management Commands
Several commands facilitate resource movement while maintaining data integrity:
*   `make add-resource`: Mints a new ID and appends to the CSV [Makefile:64-67]().
*   `make move-resource`: Changes a resource's Category/Sub-Category in place [Makefile:74-77]().
*   `make update-resource`: Edits content fields (name, link, description) without changing category placement [Makefile:84-87]().

**Sources**: [Makefile:31-87](), [resources/resource_utils.py:103-130]()

---

## Edge Cases and Validation

### Data Integrity during Generation
The `generate` command is designed to "fail closed" [Makefile:6-6](). If a resource entry in the CSV contains a Category that is missing from `config.yaml`, the generation process will halt. This prevents the creation of a malformed `README.md` where resources might be missing or incorrectly sorted.

### Link Collision Prevention
When updating a resource link via `update_resource.py`, the system checks for collisions. A new link must not already exist in another row, preventing duplicate entries from appearing in the sorted list [resources/update_resource.py:94-102]().

**Sources**: [Makefile:6-6](), [resources/update_resource.py:94-102]()

---

# Page: Documentation Generation Pipeline

# Documentation Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/regenerate-readme.yml](.github/workflows/regenerate-readme.yml)
- [generate_readme.py](generate_readme.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [templates/README.template.md](templates/README.template.md)

</details>



## Purpose and Scope

This document describes the automated system that transforms `THE_RESOURCES_TABLE_NEW.csv` and YAML configuration files into `README.md` and 40+ alternative presentation formats. The generation pipeline is the central component that converts structured data into user-facing documentation with multiple navigation styles, category filters, and sort orders.

The pipeline is designed to be idempotent and fail-closed; re-running the generation yields byte-identical files, and the process will fail if active resources reference categories missing from the configuration [generate_readme.py:9-16]().

For information about the CSV data structure and schema, see [Resource Data Management](#3). For details about resource validation and quality assurance, see [Validation and Quality Assurance](#7). For the automated ticker generation system, see [Repo Ticker System](#5).

---

## Pipeline Architecture Overview

The generation pipeline implements a multi-stage transformation process. The system is invoked via `make generate` and consists of data preparation, template processing, and multi-format output generation. It is also automated via GitHub Actions to ensure the repository stays in sync with CSV changes [README.md:1-42]().

**Diagram: Natural Language Space to Code Entity Space (Pipeline Data Flow)**

```mermaid
flowchart TB
    subgraph "Data_Sources [Natural Language Space]"
        CSV["'The Resources Table' (CSV Data)"]
        CFG["'Category Config' (YAML)"]
        TMPL["'README Template' (Markdown)"]
    end
    
    subgraph "Code_Entity_Space"
        CSV_FILE["THE_RESOURCES_TABLE_NEW.csv"]
        CONFIG_FILE["config.yaml"]
        TEMPLATE_FILE["templates/README.template.md"]
        
        PY_GEN["generate_readme.py"]
        FORMATTER["awesome-list-entry-formatter.py"]
        
        CSV_FILE --> PY_GEN
        CONFIG_FILE --> PY_GEN
        TEMPLATE_FILE --> PY_GEN
        PY_GEN --> FORMATTER
    end
    
    subgraph "Generated_Artifacts"
        MAIN_README["README.md"]
        ISSUE_FORM[".github/ISSUE_TEMPLATE/recommend-resource.yml"]
    end
    
    FORMATTER --> MAIN_README
    PY_GEN --> ISSUE_FORM
```

**Sources:** [generate_readme.py:1-16](), [generate_readme.py:29-33](), [.github/workflows/regenerate-readme.yml:32-41]()

---

## Core Generation Components

The generation system relies on a single source of truth in the CSV file and a template-driven approach to markdown creation.

**Table: Generation System Components**

| Component | Path | Responsibility |
|-------------|------------------|----------------|
| **Entry Point** | `generate_readme.py` | Orchestrates reading CSV data and rendering the categorized list [generate_readme.py:1-7](). |
| **Source of Truth** | `THE_RESOURCES_TABLE_NEW.csv` | Contains all curated resource data [generate_readme.py:30](). |
| **Category Config** | `config.yaml` | Defines category/sub-category ordering and blurbs [generate_readme.py:31](). |
| **Base Template** | `templates/README.template.md` | Defines the layout and placeholders for the main README [templates/README.template.md:1-32](). |
| **Formatter** | `resources/awesome-list-entry-formatter.py` | Logic for rendering individual CSV rows into Markdown [generate_readme.py:51-62](). |

**Sources:** [generate_readme.py:29-39](), [generate_readme.py:51-62](), [templates/README.template.md:1-32]()

---

## Automation and CI Integration

The generation pipeline is integrated into the repository's GitHub Actions to ensure consistency. Whenever the CSV or templates are updated on the `main` branch, the `Regenerate README` workflow automatically triggers the generation process.

**Diagram: GitHub Action Workflow (Code Entity Space)**

```mermaid
flowchart LR
    TRIGGER["push to main / workflow_dispatch"]
    MAKE_GEN["'make generate'"]
    CHECK["'git diff --staged'"]
    COMMIT["'git commit' (chore: regenerate)"]

    TRIGGER --> MAKE_GEN
    MAKE_GEN --> CHECK
    CHECK -- "Changes Detected" --> COMMIT
    CHECK -- "No Changes" --> END["Exit"]
```

**Sources:** [.github/workflows/regenerate-readme.yml:10-17](), [.github/workflows/regenerate-readme.yml:32-41]()

---

## Template System Architecture

The template system uses placeholder replacement to generate the final documentation. The `templates/README.template.md` file defines the structure, with dynamic content injected into specific tags.

**Placeholder Reference:**

| Placeholder | Content Type |
|-------------|--------------|
| `{{CLAUDE_CODE_TICKER}}` | Animated SVG ticker displaying GitHub repository metrics [generate_readme.py:37](). |
| `{{RECENTLY_ADDED}}` | Carousel SVGs showing the newest resources [generate_readme.py:38](). |
| `{{TABLE_OF_CONTENTS}}` | Hierarchical navigation generated from categories [generate_readme.py:35](). |
| `{{THE_LIST}}` | The main body of resources categorized and formatted [generate_readme.py:36](). |

**Sources:** [generate_readme.py:35-38](), [templates/README.template.md:18-32]()

---

## Child Pages

For detailed documentation on specific aspects of the generation pipeline, see the following child pages:

- [Generation Pipeline Overview](#4.1) — Detailed architecture and data flow from CSV to READMEs.
- [Template System Architecture](#4.2) — Documenting how templates, `categories.yaml`, and `announcements.yaml` are processed.
- [Main README Generation](#4.3) — Specifics of generating the root README.md, including TOC and GitHub stats.
- [Alternative README Styles](#4.4) — Documenting the Awesome, Extra, and Classic styles.
- [Flat View Navigation System](#4.5) — Explaining the 11×4 matrix of category and sort combinations.
- [Badge Navigation Assets](#4.6) — Documenting the SVG badge assets used for navigation.

---

# Page: Generation Pipeline Overview

# Generation Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/regenerate-readme.yml](.github/workflows/regenerate-readme.yml)
- [generate_readme.py](generate_readme.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [templates/README.template.md](templates/README.template.md)

</details>



This page describes the automated system that transforms the resource data in `THE_RESOURCES_TABLE_NEW.csv` into multiple README files with different styles, layouts, and navigation options. The generation pipeline is the core documentation production system that maintains consistency across the repository.

**Scope**: This page covers the overall architecture, data flow, and orchestration of the generation process. For specific topics, see:
- Template system details: [4.2 Template System Architecture]()
- Main README generation: [4.3 Main README Generation]()
- Alternative styles: [4.4 Alternative README Styles]()

---

## Generation Pipeline Architecture

The generation system implements a **CSV-first architecture** where all documentation is derived from a single source of truth. The pipeline executes as a multi-stage process orchestrated by the `Makefile` and GitHub Actions.

### Pipeline Entry Point: `make generate`

The generation process bridges the gap between structured data (CSV) and the final rendered documentation (Markdown).

```mermaid
graph LR
    USER["User/CI"] -->|"make generate"| GEN_SCRIPT["generate_readme.py"]
    GEN_SCRIPT -->|"Reads Source"| CSV["THE_RESOURCES_TABLE_NEW.csv"]
    GEN_SCRIPT -->|"Reads Config"| CONFIG["config.yaml"]
    GEN_SCRIPT -->|"Reads Template"| TEMPLATE["templates/README.template.md"]
    GEN_SCRIPT -->|"Uses"| FORMATTER["awesome-list-entry-formatter.py"]
    GEN_SCRIPT -->|"Writes"| README["README.md"]
```

**Sources**: [generate_readme.py:15-33](), [generate_readme.py:51-62]()

The `make generate` command invokes `generate_readme.py` to produce the main `README.md`. This command is idempotent, meaning re-running it yields a byte-identical file if the source data hasn't changed [generate_readme.py:9-11]().

---

## Data Flow Through the Pipeline

The generation pipeline transforms structured CSV data through multiple processing stages to produce documentation files.

### End-to-End Data Flow

The following diagram maps the flow from the input files to the final Markdown entities, bridging the "Natural Language Space" of templates and CSVs to the "Code Entity Space" of the generation script.

```mermaid
graph TB
    subgraph "Natural Language Space (Input)"
        CSV["THE_RESOURCES_TABLE_NEW.csv<br/>Source of Truth"]
        CONFIG["config.yaml<br/>Category Taxonomy"]
        TEMPLATE["templates/README.template.md<br/>Markdown Structure"]
    end
    
    subgraph "Code Entity Space (Processing)"
        PYTHON["generate_readme.py<br/>Main Orchestrator"]
        LOADER["load_active_rows()"]
        VALIDATOR["validate_categories()"]
        FORMATTER["awesome-list-entry-formatter.py"]
        TOKENS["Placeholder Substitution<br/>{{TABLE_OF_CONTENTS}}<br/>{{THE_LIST}}<br/>{{RECENTLY_ADDED}}"]
    end
    
    subgraph "Output Layer"
        README_MAIN["README.md<br/>Root Documentation"]
    end
    
    CSV --> LOADER
    CONFIG --> VALIDATOR
    LOADER --> VALIDATOR
    VALIDATOR --> PYTHON
    TEMPLATE --> PYTHON
    PYTHON --> FORMATTER
    PYTHON --> TOKENS
    TOKENS --> README_MAIN
```

**Sources**: [generate_readme.py:29-33](), [generate_readme.py:51-62](), [generate_readme.py:97-121]()

### Processing Stages

| Stage | Logic Provider | Input | Output | Purpose |
|-------|--------------|-------|--------|---------|
| **Load** | `load_active_rows()` | `THE_RESOURCES_TABLE_NEW.csv` | List of dicts | Parse rows where `Active` is `TRUE` [generate_readme.py:97-100]() |
| **Validate** | `validate_categories()` | CSV Rows + `config.yaml` | Exception or None | Fail-closed: Ensure every active entry has a category declared in config [generate_readme.py:103-121]() |
| **Format** | `awesome-list-entry-formatter.py` | Resource dict | Markdown string | Standardize individual entry rendering (links, descriptions) [generate_readme.py:51-62]() |
| **Render** | `build_list()` | Config + Rows | Markdown content | Group entries by category/sub-category and replace `{{THE_LIST}}` [generate_readme.py:150-176]() |
| **Finalize** | `generate_readme.py` | Rendered Template | `README.md` | Write the final idempotent documentation to disk [generate_readme.py:33]() |

---

## Core Pipeline Components

### `generate_readme.py`: The Engine

The generation script is the core of the pipeline. It orchestrates the loading of templates and the transformation of CSV rows into Markdown sections.

Key integration points in the template:
- **Ticker Integration**: The `{{CLAUDE_CODE_TICKER}}` placeholder injects the animated SVG ticker showcasing GitHub projects [generate_readme.py:37-43](), [templates/README.template.md:18]().
- **Recently Added**: The `{{RECENTLY_ADDED}}` token is replaced with theme-adaptive carousel SVGs [generate_readme.py:38-48](), [templates/README.template.md:23]().
- **TOC Generation**: The `{{TABLE_OF_CONTENTS}}` placeholder is replaced with a generated list of internal links based on categories [generate_readme.py:35](), [templates/README.template.md:30]().
- **Resource Listing**: The `{{THE_LIST}}` placeholder serves as the injection point for the curated resources [generate_readme.py:36](), [templates/README.template.md:32]().

### Idempotency and Validation

The pipeline is designed to **fail closed**. If any active CSV entry references a category not declared in `config.yaml`, the process aborts with an error message and writes nothing [generate_readme.py:12-13](), [generate_readme.py:103-121]().

---

## Execution Flow

### Command Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Make as Makefile
    participant Gen as generate_readme.py
    participant Formatter as awesome-list-entry-formatter.py
    
    User->>Make: make generate
    Make->>Gen: Run Python script
    activate Gen
    Gen->>Gen: load_config() from config.yaml
    Gen->>Gen: load_active_rows() from CSV
    Gen->>Gen: validate_categories()
    Gen->>Formatter: format_entry(row)
    Formatter-->>Gen: Markdown string
    Gen->>Gen: build_list() with groupings
    Gen->>Gen: Process TOC and tokens
    Gen-->>Make: Write README.md
    deactivate Gen
    Make-->>User: Generation Complete
```

**Sources**: [generate_readme.py:68-121](), [generate_readme.py:144-150](), [templates/README.template.md:26-32]()

### Automation via GitHub Actions

The pipeline is automatically triggered by the `regenerate-readme.yml` workflow whenever `THE_RESOURCES_TABLE_NEW.csv`, `config.yaml`, or the README template is updated on the `main` branch [.github/workflows/regenerate-readme.yml:1-16](). This ensures that manual edits to the CSV are always reflected in the rendered documentation without requiring local execution [.github/workflows/regenerate-readme.yml:7-9]().

**Sources**: [.github/workflows/regenerate-readme.yml:10-41]()

---

# Page: Template System Architecture

# Template System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [templates/README.template.md](templates/README.template.md)

</details>



This page documents the template system that drives README generation in the `awesome-claude-code` repository. The system uses a central YAML configuration file and Markdown templates to generate multiple README variants from a single CSV data source.

For the broader generation pipeline context, see page 4.1. For details about how categories are managed, see page 8.1. For announcements configuration, see page 10.2.

## Template System Overview

The template architecture separates content (`THE_RESOURCES_TABLE.csv`), structure (`config.yaml`), and presentation (`.template.md` files). The generation pipeline processes these inputs to produce README files. Unlike previous iterations, the current system relies on `config.yaml` to drive the Table of Contents ordering and section layout [config.yaml:1-3]().

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "Configuration_Space"
        CONFIG["config.yaml<br/>Order & Hierarchy"]
        ANNOUNCEMENTS["templates/announcements.yaml<br/>News items"]
    end
    
    subgraph "Template_Space"
        T_MAIN["templates/README.template.md"]
        T_AWESOME["templates/README_AWESOME.template.md"]
        T_EXTRA["templates/README_EXTRA.template.md"]
        T_CLASSIC["templates/README_CLASSIC.template.md"]
    end
    
    subgraph "Data_Space"
        CSV["THE_RESOURCES_TABLE.csv"]
        OVERRIDES["templates/resource-overrides.yaml"]
    end
    
    subgraph "Code_Entity_Space"
        GEN["generate_readme.py"]
        IDS["resources/ids.py"]
    end
    
    subgraph "Output_Space"
        MAIN["README.md<br/>(Main style)"]
        ALT["README_ALTERNATIVES/<br/>Variant files"]
    end
    
    CONFIG --> GEN
    ANNOUNCEMENTS --> GEN
    CSV --> GEN
    OVERRIDES --> GEN
    IDS -.-> GEN
    
    T_MAIN --> GEN
    T_AWESOME --> GEN
    T_EXTRA --> GEN
    T_CLASSIC --> GEN
    
    GEN --> MAIN
    GEN --> ALT
```

**Sources:** [config.yaml:1-14](), [templates/README.template.md:1-32](), [templates/resource-overrides.yaml:1-6]()

## Template Files

The system uses multiple template styles, each generating a different presentation format. All templates reside in the `templates/` directory.

| Template File | Style | Description |
|---------------|-------|-------------|
| `README.template.md` | Main | The default view, featuring the relaunch intent and legacy resource preservation [templates/README.template.md:1-12]() |
| `README_AWESOME.template.md` | Awesome | Hierarchical navigation following the standard "Awesome" list format. |
| `README_EXTRA.template.md` | Extra | Enhanced style with additional metadata. |
| `README_CLASSIC.template.md` | Classic | Traditional flat list format. |

Each template contains markdown content with special placeholders (e.g., `{{TABLE_OF_CONTENTS}}`, `{{THE_LIST}}`) that the generation pipeline replaces with dynamic content [templates/README.template.md:30-32]().

**Sources:** [templates/README.template.md:1-32](), [config.yaml:1-3]()

## Configuration Files

### config.yaml

The `config.yaml` file is the **ONLY** place where category and sub-category order is defined [config.yaml:1-3](). It also drives the generation of the `recommend-resource` issue form [config.yaml:20-22]().

**Category Schema**

```yaml
categories:
  - name: "Documentation, Knowledge & Learning" # Required; matches CSV Category
    description: "blurb"                        # Optional; rendered under ## heading
    submittable: true                           # Optional; false = curated-only
    subcategories:                              # Optional; defines sub-section order
      - name: "Obsidian"                        # Required; matches CSV Sub-Category
        description: "blurb"                    # Optional; rendered under ### heading
```

**Key Behaviors:**
- **Sorting**: Within a category/sub-category, entries are sorted alphabetically by Display Name (case-insensitive) [config.yaml:16-17]().
- **Unlisted Sub-categories**: Entries with sub-categories not explicitly listed in `config.yaml` are still rendered, grouped after the listed ones [config.yaml:18-19]().
- **ID Generation**: While `prefix` is still present for legacy support, resource IDs are now opaque 8-char hex strings generated by `resources/ids.py` [config.yaml:24-28]().

**Sources:** [config.yaml:1-29](), [config.yaml:35-38]()

### resource-overrides.yaml

This file allows manual overrides of specific resource fields. Any field set here is automatically locked from automated validation updates [templates/resource-overrides.yaml:1-6]().

**Supported Fields:**
- `license`: Override detected license.
- `skip_validation`: Skip resource during validation.
- `active`, `description`, `last_checked`, `last_modified`.

**Sources:** [templates/resource-overrides.yaml:1-66]()

## Template Processing Pipeline

The generation pipeline transforms CSV data through multiple stages, applying category structure and placeholders.

**Data Flow: Entity Association**

```mermaid
graph LR
    subgraph "Natural Language Space"
        CAT_NAME["Category Name"]
        SUB_NAME["Sub-Category Name"]
        DESC["Description Blurb"]
    end

    subgraph "Code Entity Space"
        CSV_COL["THE_RESOURCES_TABLE.csv:Category"]
        CONF_NAME["config.yaml:name"]
        CONF_SUB["config.yaml:subcategories:name"]
        GEN_PY["generate_readme.py"]
    end

    CAT_NAME --- CSV_COL
    CSV_COL --- CONF_NAME
    SUB_NAME --- CONF_SUB
    CONF_NAME --- GEN_PY
    CONF_SUB --- GEN_PY
```

**Sources:** [config.yaml:1-13](), [config.yaml:20-22]()

### Placeholder System

Templates use simple string-replacement placeholders substituted during generation using double curly braces: `{{PLACEHOLDER_NAME}}`.

| Placeholder | Content Source | Purpose |
|-------------|----------------|---------|
| `{{CLAUDE_CODE_TICKER}}` | Ticker System | The animated SVG ticker element [templates/README.template.md:18]() |
| `{{RECENTLY_ADDED}}` | CSV Data | Recently added resources (last 7 days) [templates/README.template.md:23]() |
| `{{TABLE_OF_CONTENTS}}` | `config.yaml` | Hierarchical navigation with category links [templates/README.template.md:30]() |
| `{{THE_LIST}}` | CSV + `config.yaml` | Main resource listings grouped by category [templates/README.template.md:32]() |

**Sources:** [templates/README.template.md:16-32](), [config.yaml:1-14]()

### Table of Contents Generation

The Table of Contents is generated dynamically based on the list order in `config.yaml` [config.yaml:6-11](). This ensures that the visual hierarchy in the README matches the maintainer's intended logical flow, regardless of alphabetical order of the categories themselves.

**Sources:** [config.yaml:1-11]()

---

# Page: Main README Generation

# Main README Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate_readme.py](generate_readme.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [templates/README.template.md](templates/README.template.md)

</details>



## Purpose and Scope

This document explains how the main `README.md` file is generated from CSV data and templates. It covers the core generation logic, table of contents (TOC) creation, category section rendering, resource entry formatting, and special features like GitHub statistics integration and the automated ticker system.

The generation system is designed to be "CSV-first," where `THE_RESOURCES_TABLE_NEW.csv` serves as the single source of truth [generate_readme.py:30]().

## Generation Entry Point

The main README generation is orchestrated by `generate_readme.py`. The process is idempotent, meaning the output is a pure function of the template, CSV, and configuration [generate_readme.py:9-11]().

1.  **Data Loading**: The system loads resource data from `THE_RESOURCES_TABLE_NEW.csv` and filters for entries where `Active` is `TRUE` [generate_readme.py:97-100]().
2.  **Configuration**: Category definitions and ordering are loaded from `config.yaml` via `load_config()` [generate_readme.py:68-94]().
3.  **Validation**: The system "fails closed"; if any active CSV entry has a category not declared in `config.yaml`, generation aborts [generate_readme.py:103-120]().
4.  **Template Processing**: The system uses `templates/README.template.md` as the primary blueprint, replacing placeholders like `{{TABLE_OF_CONTENTS}}`, `{{THE_LIST}}`, `{{CLAUDE_CODE_TICKER}}`, and `{{RECENTLY_ADDED}}` [generate_readme.py:35-38](), [templates/README.template.md:18-32]().

### Main Invocation Flow

```mermaid
graph TB
    subgraph "CLI_Layer"
        MAKE["make generate"]
    end

    subgraph "Logic_Layer"
        GEN_SCRIPT["generate_readme.py"]
        FORMATTER["resources/awesome-list-entry-formatter.py"]
    end
    
    subgraph "Data_Layer"
        CSV_DATA["THE_RESOURCES_TABLE_NEW.csv"]
        CONFIG_YAML["config.yaml"]
        README_TMPL["templates/README.template.md"]
    end
    
    subgraph "Output_Layer"
        MAIN_README["README.md"]
    end
    
    MAKE --> GEN_SCRIPT
    
    CSV_DATA --> GEN_SCRIPT
    CONFIG_YAML --> GEN_SCRIPT
    README_TMPL --> GEN_SCRIPT
    
    GEN_SCRIPT --> FORMATTER
    FORMATTER --> MAIN_README
```
Sources: [generate_readme.py:1-16](), [generate_readme.py:29-33](), [templates/README.template.md:18-32]()

## Core Generation Components

The generation logic uses specific tokens to inject content into the template:

| Component | Token | Implementation Detail |
| :--- | :--- | :--- |
| **Ticker** | `{{CLAUDE_CODE_TICKER}}` | Injects an HTML `<picture>` element pointing to `assets/repo-ticker.svg` [generate_readme.py:37, 43](). |
| **Recently Added** | `{{RECENTLY_ADDED}}` | Injects theme-adaptive SVGs (`assets/recently-added.svg`) showing new resources [generate_readme.py:38, 47-48](). |
| **Table of Contents** | `{{TABLE_OF_CONTENTS}}` | Generates a linked list of all categories and subcategories via `build_toc()` [generate_readme.py:35, 199](). |
| **Resource List** | `{{THE_LIST}}` | The full categorized list of resources rendered via `build_list()` [generate_readme.py:36, 150](). |

Sources: [generate_readme.py:35-48](), [templates/README.template.md:18-32]()

## Table of Contents Generation

The `build_toc()` function creates a hierarchical table of contents based on the categories and subcategories defined in `config.yaml` [generate_readme.py:199-231]().

### TOC Logic
*   **Filtering**: Categories with no active entries are skipped to avoid empty sections [generate_readme.py:204-206]().
*   **Anchor Generation**: The `github_slug()` function replicates GitHub's heading-anchor algorithm, converting spaces to hyphens and removing non-word characters [generate_readme.py:126-137]().
*   **Hierarchy**: Main categories are top-level list items, while sub-categories are indented two spaces [generate_readme.py:228-230]().

Sources: [generate_readme.py:126-137](), [generate_readme.py:199-231]()

## Category Section Generation

Each category is rendered as a second-level heading (`##`). If a category has sub-categories, they are rendered as third-level headings (`###`) [generate_readme.py:160, 186]().

### Rendering Logic
1.  **Heading**: The category name and its description (if provided in `config.yaml`) are written first [generate_readme.py:160-162]().
2.  **Sub-category Sorting**: Sub-categories are rendered in the order defined in `config.yaml`, followed by any "leftover" sub-categories found in the CSV sorted alphabetically [generate_readme.py:164-169]().
3.  **Entry Formatting**: Individual resource entries are formatted using the `awesome-list-entry-formatter.py` module, which is dynamically loaded by `generate_readme.py` [generate_readme.py:51-62]().

```mermaid
graph TD
    START["build_list()"]
    GET_CAT["Iterate Categories from config.yaml"]
    CHECK_ACTIVE["Filter rows for Category"]
    PRINT_HEAD["Write ## Category Name"]
    
    subgraph "Subcategory_Logic"
        HAS_SUB{"Has Subcategories?"}
        FMT_SUB["Write ### Subcategory"]
        FMT_FLAT["Render Entries Directly"]
    end
    
    subgraph "Entry_Formatting"
        CALL_FORMATTER["awesome_formatter.format_entry()"]
        ALPHA_SORT["Sort Entries Alphabetically"]
    end
    
    START --> GET_CAT
    GET_CAT --> CHECK_ACTIVE
    CHECK_ACTIVE --> PRINT_HEAD
    PRINT_HEAD --> HAS_SUB
    HAS_SUB -- "Yes" --> FMT_SUB
    HAS_SUB -- "No" --> FMT_FLAT
    FMT_SUB --> ALPHA_SORT
    FMT_FLAT --> ALPHA_SORT
    ALPHA_SORT --> CALL_FORMATTER
```
Sources: [generate_readme.py:140-196](), [generate_readme.py:51-62]()

## Resource Entry Formatting

Individual resources are formatted as markdown list items. The `_render_entries` function ensures entries are sorted alphabetically (case-insensitive) by their `Display Name` [generate_readme.py:140-148]().

### GitHub Stats Integration
The formatter (referenced in `generate_readme.py` as `formatter`) generates a dedicated line of GitHub shields for every resource [README.md:72, 77, 82, 85]().
*   **Shield Styling**: All badges use `style=flat-square` with a specific gray color scheme (`labelColor=2b2b2b&color=6b6b6b`) [README.md:72]().
*   **Data Points**: The standard set includes `created-at`, `last-commit`, `license`, and `stars` [README.md:72]().

Sources: [generate_readme.py:140-148](), [README.md:71-86]()

## Navigation and Ticker Integration

The `README.md` includes dynamic visual components to enhance navigation and provide repository metrics:
*   **Banner and Badges**: The template includes the project banner and the official "Awesome" badge [templates/README.template.md:1-5]().
*   **Repo Ticker**: The `{{CLAUDE_CODE_TICKER}}` token is replaced with a centered `<picture>` element containing `assets/repo-ticker.svg` [generate_readme.py:236-244]().
*   **Recently Added**: The `{{RECENTLY_ADDED}}` token is replaced with a carousel of recently added resources using both light and dark mode SVG variants [generate_readme.py:246-256]().

Sources: [generate_readme.py:233-264](), [templates/README.template.md:16-24]()

---

# Page: Alternative README Styles

# Alternative README Styles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ALTERNATIVES/README_AWESOME.md](README_ALTERNATIVES/README_AWESOME.md)
- [README_ALTERNATIVES/README_CLASSIC.md](README_ALTERNATIVES/README_CLASSIC.md)
- [README_ALTERNATIVES/README_EXTRA.md](README_ALTERNATIVES/README_EXTRA.md)

</details>



This page documents the three primary README presentation styles (Awesome, Extra, Classic) that provide different visual experiences for browsing the same resource collection. For information about the flat list views that organize resources by category and sort order, see [Flat View Navigation System](#4.5). For details on badge navigation assets, see [Badge Navigation Assets](#4.6).

## Purpose and Scope

The repository generates four distinct README formats from a single data source. This page covers the three full-featured styles—Awesome, Extra, and Classic—explaining their visual characteristics, structural differences, and implementation details. Each style maintains identical content while offering different presentation paradigms to suit user preferences. Note that these files are currently archived snapshots of the pre-relaunch state [README_ALTERNATIVES/README_AWESOME.md:1](), [README_ALTERNATIVES/README_EXTRA.md:1](), [README_ALTERNATIVES/README_CLASSIC.md:1]().

## Style Overview

All three styles are generated from the same resource data and share core structural elements but differ significantly in visual presentation.

**Style Comparison Matrix**

| Feature | Awesome | Extra | Classic |
|---------|---------|-------|---------|
| **File** | `README_AWESOME.md` | `README_EXTRA.md` | `README_CLASSIC.md` |
| **Visual Theme** | Minimalist, standard awesome-list | Terminal/cyberpunk aesthetic | Traditional documentation |
| **Graphics Density** | Low (1 social banner) | Very High (20+ SVG assets) | Medium (logo, badges) |
| **Collapsible Sections** | No | No | Yes (`<details>` tags) |
| **GitHub Stats** | Repo ticker only | Repo ticker + badge graphics | Inline stats cards per resource |
| **Theme Adaptation** | Minimal | Extensive (dark/light SVGs) | Moderate (adaptive logo) |
| **Navigation** | Text-based TOC | SVG terminal cards | Nested collapsible TOC |

Sources: [README_ALTERNATIVES/README_AWESOME.md:1-40](), [README_ALTERNATIVES/README_EXTRA.md:1-80](), [README_ALTERNATIVES/README_CLASSIC.md:1-95]()

## Style Navigation System

**Style Switcher Badge Row**

```mermaid
graph LR
    User["User viewing any README"]
    
    BadgeRow["Badge row at top of page"]
    
    Awesome["README_AWESOME.md<br/>(Awesome style)"]
    Extra["README_EXTRA.md"]
    Classic["README_CLASSIC.md"]
    Flat["README_FLAT_ALL_AZ.md"]
    
    User --> BadgeRow
    
    BadgeRow --> Awesome
    BadgeRow --> Extra
    BadgeRow --> Classic
    BadgeRow --> Flat
    
    Awesome -.current border.-> BadgeRow
    Extra -.current border.-> BadgeRow
    Classic -.current border.-> BadgeRow
```

All README files include an identical badge row at the top allowing instant style switching. The current style is visually indicated with a colored border:

- **Awesome**: pink border (`#cc3366`) [README_ALTERNATIVES/README_AWESOME.md:6]()
- **Extra**: purple border (`#6a6a8a`) [README_ALTERNATIVES/README_EXTRA.md:9]()
- **Classic**: gold border (`#c9a227`) [README_ALTERNATIVES/README_CLASSIC.md:10]()

**Example Badge Row Implementation**

[README_ALTERNATIVES/README_AWESOME.md:4-10]() shows the structure:

```markdown
<h3 align="center">Pick Your Style:</h3>
<p align="center">
<a href="README_AWESOME.md"><img src="https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/29755104e1f15404f99db9e5f381e23960efc4a0/assets/badge-style-awesome.svg" alt="Awesome" height="28" style="border: 2px solid #cc3366; border-radius: 4px;"></a>
<a href="README_EXTRA.md"><img src="https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/29755104e1f15404f99db9e5f381e23960efc4a0/assets/badge-style-extra.svg" alt="Extra" height="28"></a>
<a href="README_CLASSIC.md"><img src="https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/29755104e1f15404f99db9e5f381e23960efc4a0/assets/badge-style-classic.svg" alt="Classic" height="28"></a>
<a href="README_FLAT_ALL_AZ.md"><img src="https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/29755104e1f15404f99db9e5f381e23960efc4a0/assets/badge-style-flat.svg" alt="Flat" height="28"></a>
</p>
```

Sources: [README_ALTERNATIVES/README_AWESOME.md:4-10](), [README_ALTERNATIVES/README_EXTRA.md:6-12](), [README_ALTERNATIVES/README_CLASSIC.md:6-12]()

## Awesome Style (Default)

**File Location:** `README_ALTERNATIVES/README_AWESOME.md`

The Awesome style follows standard awesome-list conventions. It is the least opinionated visually, focusing on content discoverability with a standard bulleted list format.

**Awesome Style Architecture**

```mermaid
graph TB
    subgraph "Header Section"
        StyleBadges["Style navigation badges"]
        SocialBanner["ACC-social-banner.png"]
        AwesomeBadge["Awesome badge"]
        Description["Repository description"]
        RepoTicker["repo-ticker-awesome.svg"]
    end
    
    subgraph "Content Section"
        LatestAdditions["Latest Additions<br/>(3 newest resources)"]
        TOC["Text-based table of contents"]
        Categories["Category sections<br/>with subsections"]
    end
    
    subgraph "Resource Listing"
        ResourceEntry["- Resource name by Author<br/>Description<br/>(bullet list)"]
    end
    
    StyleBadges --> SocialBanner
    SocialBanner --> AwesomeBadge
    AwesomeBadge --> Description
    Description --> RepoTicker
    
    RepoTicker --> LatestAdditions
    LatestAdditions --> TOC
    TOC --> Categories
    Categories --> ResourceEntry
```

**Key Characteristics:**

1. **Minimal graphics**: Single social banner image [README_ALTERNATIVES/README_AWESOME.md:14]().
2. **Standard Markdown**: Bullet lists, no collapsible sections [README_ALTERNATIVES/README_AWESOME.md:81-87]().
3. **Flat navigation**: Single-level TOC with anchor links [README_ALTERNATIVES/README_AWESOME.md:41-73]().
4. **Resource format**: Simple bullet list with inline links.

**Example Resource Entry Structure** [README_ALTERNATIVES/README_AWESOME.md:86-86]():

```markdown
- [Claude Codex Settings](https://github.com/fcakyon/claude-codex-settings) by [fatih akyon](https://github.com/fcakyon) - A well-organized, well-written set of plugins...
```

Sources: [README_ALTERNATIVES/README_AWESOME.md:1-87]()

## Extra Style (Terminal Theme)

**File Location:** `README_ALTERNATIVES/README_EXTRA.md`

The Extra style implements an extensive terminal/cyberpunk aesthetic with heavy use of custom SVG assets and theme adaptation.

**Extra Style Asset Flow**

```mermaid
graph TB
    subgraph "Theme Detection"
        PrefersColorScheme["(prefers-color-scheme: dark/light)"]
    end
    
    subgraph "SVG Asset Selection"
        TerminalHeader["terminal-header.svg<br/>terminal-header-light-anim-lineprint.svg"]
        RepoTicker["repo-ticker.svg<br/>repo-ticker-light.svg"]
        InfoTerminal["info-terminal.svg<br/>info-terminal-light-vintage.svg"]
        IntroTerminal["intro-terminal.svg<br/>intro-terminal-light-vintage.svg"]
        NavCards["card-*.svg<br/>card-*-light-anim-lineprint.svg"]
    end
    
    subgraph "Content Presentation"
        DesignBadges["Designed-by-badge.svg"]
        SectionHeaders["header_*.svg"]
    end
    
    PrefersColorScheme --> TerminalHeader
    PrefersColorScheme --> RepoTicker
    PrefersColorScheme --> InfoTerminal
    PrefersColorScheme --> IntroTerminal
    PrefersColorScheme --> NavCards
    
    NavCards --> DesignBadges
```

**Theme Adaptation Pattern** [README_ALTERNATIVES/README_EXTRA.md:21-25]():

```markdown
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/29755104e1f15404f99db9e5f381e23960efc4a0/assets/terminal-header.svg">
  <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/29755104e1f15404f99db9e5f381e23960efc4a0/assets/terminal-header-light-anim-lineprint.svg">
  <img src="https://raw.githubusercontent.com/hesreallyhim/awesome-claude-code/29755104e1f15404f99db9e5f381e23960efc4a0/assets/terminal-header-light-anim-lineprint.svg" alt="Awesome Claude Code Terminal">
</picture>
```

**Unique Elements:**

1. **Terminal navigation cards** [README_ALTERNATIVES/README_EXTRA.md:92-105](): Grid of SVG cards for category navigation.
2. **Animated assets**: Many SVGs include animations (lineprint, scanline effects) [README_ALTERNATIVES/README_EXTRA.md:23-24]().
3. **Design credit badge** [README_ALTERNATIVES/README_EXTRA.md:68-73](): Attribution and disclaimer graphics.
4. **Typing SVG integration** [README_ALTERNATIVES/README_EXTRA.md:85](): Animated status messages ("Lollygagging...", "Skedaddling...").

Sources: [README_ALTERNATIVES/README_EXTRA.md:1-105]()

## Classic Style (Traditional Documentation)

**File Location:** `README_ALTERNATIVES/README_CLASSIC.md`

The Classic style uses traditional documentation patterns with collapsible sections and inline GitHub statistics cards.

**Classic Style Structure**

```mermaid
graph TB
    subgraph "Header"
        StyleBadges["Style badges"]
        Logo["Responsive logo<br/>logo-dark.svg<br/>logo-light.svg"]
        TypingSVG["Typing SVG animation"]
        Badges["Awesome + Freedom Funder badges"]
    end
    
    subgraph "Latest Additions"
        LatestEntry["Resource name + author + license<br/>Description<br/><details> GitHub Stats</details>"]
    end
    
    subgraph "Collapsible TOC"
        CategoryDetails["<details open><summary>Table of Contents</summary><br/>- Subcategory links</details>"]
    end
    
    subgraph "Category Sections"
        CategoryHeader["## Category 🔝"]
        SubDetails["<details open><summary>Subcategory</summary><br/>Resource entries</details>"]
    end
    
    StyleBadges --> Logo
    Logo --> TypingSVG
    TypingSVG --> Badges
    
    Badges --> LatestEntry
    LatestEntry --> CategoryDetails
    CategoryDetails --> CategoryHeader
    
    CategoryHeader --> SubDetails
```

**Collapsible Section Implementation** [README_ALTERNATIVES/README_CLASSIC.md:87-95]():

```markdown
<details open>
<summary>Table of Contents</summary>

- <details open>
  <summary><a href="#agent-skills--">Agent Skills</a></summary>

  - [General](#general-)

  </details>
```

**Key Features:**

1. **Collapsible TOC**: Entire table of contents wrapped in `<details>` tags [README_ALTERNATIVES/README_CLASSIC.md:87]().
2. **Collapsible stats**: Each resource's GitHub stats hidden behind expandable section [README_ALTERNATIVES/README_CLASSIC.md:54-59]().
3. **Back-to-top links**: Every section includes `[🔝](#awesome-claude-code)` anchor [README_ALTERNATIVES/README_CLASSIC.md:48]().
4. **License indicators**: Resources display license with `⚖️` emoji [README_ALTERNATIVES/README_CLASSIC.md:51]().

Sources: [README_ALTERNATIVES/README_CLASSIC.md:1-146]()

## Content Consistency Across Styles

All three styles maintain identical resource listings, category structure, and latest additions. The only differences are presentational.

**Shared Data Flow**

```mermaid
graph LR
    subgraph "Single Source of Truth"
        CSV["THE_RESOURCES_TABLE.csv"]
    end
    
    subgraph "Output Files"
        AwesomeOut["README_AWESOME.md"]
        ExtraOut["README_EXTRA.md"]
        ClassicOut["README_CLASSIC.md"]
    end
    
    CSV --> AwesomeOut
    CSV --> ExtraOut
    CSV --> ClassicOut
```

Sources: [README_ALTERNATIVES/README_AWESOME.md:3](), [README_ALTERNATIVES/README_EXTRA.md:3](), [README_ALTERNATIVES/README_CLASSIC.md:3]()

## Implementation Details

The current style is indicated through border styling on the active badge in the navigation row [README_ALTERNATIVES/README_AWESOME.md:6](). All style files are generated and contain a warning comment at the top [README_ALTERNATIVES/README_AWESOME.md:3]().

**Style Selection Pattern**

- **Awesome**: `style="border: 2px solid #cc3366; border-radius: 4px;"` [README_ALTERNATIVES/README_AWESOME.md:6]()
- **Extra**: `style="border: 2px solid #6a6a8a; border-radius: 4px;"` [README_ALTERNATIVES/README_EXTRA.md:9]()
- **Classic**: `style="border: 2px solid #c9a227; border-radius: 4px;"` [README_ALTERNATIVES/README_CLASSIC.md:10]()

Sources: [README_ALTERNATIVES/README_AWESOME.md:1-10](), [README_ALTERNATIVES/README_EXTRA.md:1-12](), [README_ALTERNATIVES/README_CLASSIC.md:1-12]()

---

# Page: Flat View Navigation System

# Flat View Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_ALTERNATIVES/README_EXTRA.md](README_ALTERNATIVES/README_EXTRA.md)
- [README_ALTERNATIVES/README_FLAT_ALL_AZ.md](README_ALTERNATIVES/README_FLAT_ALL_AZ.md)

</details>



## Purpose and Scope

The Flat View Navigation System generates and manages 44 specialized README files that present resources as flat, filterable lists. Each file represents a unique combination of category filter and sort order, enabling users to browse resources through an 11×4 matrix of views. This system is distinct from the hierarchical category-based organization used in the main README and alternative styles like "Extra" or "Classic".

---

## System Architecture

The Flat View system implements a **matrix multiplication pattern** where resources can be filtered by 11 specific categories (plus an "All" option) and sorted by 4 different orders, producing exactly 44 files in the `README_ALTERNATIVES/` directory.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual navigation categories used by users to the specific file entities and configuration IDs within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI_CAT["Category Selection"]
        UI_SORT["Sort Preference"]
    end

    subgraph "Code Entity Space"
        GEN_SCRIPT["generate_readme.py"]
        
        subgraph "Category IDs (Internal)"
            ID_TOOL["tooling"]
            ID_CMD["commands"]
            ID_WF["workflows"]
            ID_SKILL["skills"]
        end
        
        subgraph "Generated Files (README_ALTERNATIVES/)"
            FILE_AZ["README_FLAT_{CAT}_AZ.md"]
            FILE_UPD["README_FLAT_{CAT}_UPDATED.md"]
            FILE_CRE["README_FLAT_{CAT}_CREATED.md"]
            FILE_REL["README_FLAT_{CAT}_RELEASES.md"]
        end
    end

    UI_CAT -.-> GEN_SCRIPT
    
    ID_TOOL --> GEN_SCRIPT
    UI_SORT -.-> GEN_SCRIPT
    
    GEN_SCRIPT --> FILE_AZ
    GEN_SCRIPT --> FILE_UPD
    GEN_SCRIPT --> FILE_CRE
    GEN_SCRIPT --> FILE_REL
```
**Sources:** [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:1-44](), [README_ALTERNATIVES/README_EXTRA.md:6-12]()

---

## File Naming Convention

All flat view files follow a strict naming pattern stored in `README_ALTERNATIVES/`:

```
README_FLAT_{CATEGORY}_{SORT}.md
```

### Category Identifiers

| Category | File Identifier | Source Citation |
|----------|----------------|-----------------|
| All Resources | `ALL` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:18]() |
| Tooling | `TOOLING` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:33]() |
| Slash-Commands | `COMMANDS` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:34]() |
| CLAUDE.md Files | `CLAUDE-MD` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:35]() |
| Workflows & Guides | `WORKFLOWS` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:36]() |
| Hooks | `HOOKS` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:37]() |
| Agent Skills | `SKILLS` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:38]() |
| Output Styles | `STYLES` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:39]() |
| Status Lines | `STATUSLINE` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:40]() |
| Official Documentation | `DOCS` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:41]() |
| Alternative Clients | `CLIENTS` | [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:42]() |

### Sort Order Identifiers

| Sort Order | File Identifier | Description |
|------------|----------------|-------------|
| Alphabetical | `AZ` | Sorted alphabetically by name [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:18]() |
| Last Updated | `UPDATED` | Sorted by last updated date [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:26]() |
| Date Created | `CREATED` | Sorted by date created [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:27]() |
| Latest Release | `RELEASES` | Sorted by latest release [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:28]() |

---

## Navigation Badge System

Each flat view file contains three badge navigation sections implemented through SVG assets.

### Navigation Logic Diagram

This diagram shows how the UI badges link to specific file paths in the `README_ALTERNATIVES` directory.

```mermaid
graph LR
    subgraph "Sort Navigation (48px)"
        B_AZ["badge-sort-az.svg"] --> L_AZ["README_FLAT_{CAT}_AZ.md"]
        B_UPD["badge-sort-updated.svg"] --> L_UPD["README_FLAT_{CAT}_UPDATED.md"]
        B_CRE["badge-sort-created.svg"] --> L_CRE["README_FLAT_{CAT}_CREATED.md"]
        B_REL["badge-sort-releases.svg"] --> L_REL["README_FLAT_{CAT}_RELEASES.md"]
    end
    
    subgraph "Category Navigation (28px)"
        C_ALL["badge-cat-all.svg"] --> LC_ALL["README_FLAT_ALL_{SORT}.md"]
        C_TOOL["badge-cat-tooling.svg"] --> LC_TOOL["README_FLAT_TOOLING_{SORT}.md"]
        C_CMD["badge-cat-commands.svg"] --> LC_CMD["README_FLAT_COMMANDS_{SORT}.md"]
    end
```
**Sources:** [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:22-43]()

### Active State Indicators

Each file highlights the current view using specific CSS borders on the images:
- **Style Picker:** `border: 2px solid #71717a` for the "Flat" style [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:11]().
- **Sort Order:** `border: 3px solid #6366f1` for the "A - Z" sort [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:25]().
- **Category:** `border: 2px solid #71717a` for the "All" category [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:32]().

---

## Table Content Structure

### Standard Table Format

The flat views use a 4-column layout to maximize information density:

| Column | Content |
|----------|----------|
| **Resource** | Hyperlink to resource + Author link [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:61]() |
| **Category** | Top-level category name [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:62]() |
| **Sub-Category** | Specific sub-category name [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:63]() |
| **Description** | Full text description of the resource [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:64]() |

Below each resource row is a `colspan="4"` row containing GitHub metric badges (stars, forks, issues, PRs, creation date) [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:67]().

---

## Navigation Flow

```mermaid
graph TD
    START["User in README_ALTERNATIVES/"]
    
    START --> STYLE_SWITCH{"Switch Style?"}
    STYLE_SWITCH -->|Awesome| MAIN["../README_AWESOME.md"]
    STYLE_SWITCH -->|Extra| EXTRA["README_EXTRA.md"]
    STYLE_SWITCH -->|Classic| CLASSIC["README_CLASSIC.md"]
    
    START --> SORT_SWITCH{"Change Sort?"}
    SORT_SWITCH -->|AZ| S_AZ["README_FLAT_{CAT}_AZ.md"]
    SORT_SWITCH -->|Updated| S_UPD["README_FLAT_{CAT}_UPDATED.md"]
    
    START --> CAT_SWITCH{"Change Category?"}
    CAT_SWITCH -->|Tooling| C_TOOL["README_FLAT_TOOLING_{SORT}.md"]
    CAT_SWITCH -->|Commands| C_CMD["README_FLAT_COMMANDS_{SORT}.md"]
```
**Sources:** [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:6-43](), [README_ALTERNATIVES/README_EXTRA.md:6-12]()

---

## Summary of Generation

The system generates exactly 44 files in the `README_ALTERNATIVES/` directory. Each file is marked with a `<!-- GENERATED FILE: do not edit directly -->` header [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:3](). The generation process involves applying relevant category filters and sort algorithms to the CSV source of truth to produce the 11x4 matrix of views. These files are distinct from the "Extra" style which uses terminal-themed navigation cards [README_ALTERNATIVES/README_EXTRA.md:90-99]().

**Sources:** [README_ALTERNATIVES/README_FLAT_ALL_AZ.md:1-3](), [README_ALTERNATIVES/README_EXTRA.md:1-12]()

---

# Page: Badge Navigation Assets

# Badge Navigation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notify-on-merge.yml](.github/workflows/notify-on-merge.yml)
- [scripts/badges/__init__.py](scripts/badges/__init__.py)
- [scripts/badges/badge_notification.py](scripts/badges/badge_notification.py)

</details>



This document describes the SVG badge navigation system used throughout the repository's README variants. Badge assets provide visual, clickable navigation between different view configurations (styles, sort orders, and category filters).

For information about how these badges are integrated into the overall generation pipeline, see [Generation Pipeline Overview (4.1)](). For details about the specific README views that use these badges, see [Flat View Navigation System (4.5)]().

## Badge Type Hierarchy

The repository maintains 45+ SVG badge assets organized into three functional categories: Style badges, Sort badges, and Category badges. These work together to enable navigation through the documentation matrix.

### Asset Organization

```mermaid
graph TD
    ASSETS["assets/ directory"]
    
    ASSETS --> STYLE["Style Badges<br/>(4 badges)"]
    ASSETS --> SORT["Sort Badges<br/>(4 badges)"]
    ASSETS --> CATEGORY["Category Badges<br/>(11 badges)"]
    ASSETS --> RESOURCE["Resource Badges<br/>(26+ badges)"]
    
    STYLE --> AWESOME["badge-style-awesome.svg"]
    STYLE --> EXTRA["badge-style-extra.svg"]
    STYLE --> CLASSIC["badge-style-classic.svg"]
    STYLE --> FLAT["badge-style-flat.svg"]
    
    SORT --> AZ["badge-sort-az.svg"]
    SORT --> UPDATED["badge-sort-updated.svg"]
    SORT --> CREATED["badge-sort-created.svg"]
    SORT --> RELEASES["badge-sort-releases.svg"]
    
    CATEGORY --> ALL["badge-cat-all.svg"]
    CATEGORY --> TOOLING["badge-cat-tooling.svg"]
    CATEGORY --> COMMANDS["badge-cat-commands.svg"]
    CATEGORY --> CLAUDEMD["badge-cat-claude-md.svg"]
    CATEGORY --> MORE["+ 7 more categories"]
```

Sources: [assets/badge-superpowers.svg:1-32](), [assets/badge-claude-codepro.svg:1-32]()

## Badge Naming Convention

Badge assets follow a strict naming pattern that encodes their purpose:

| Pattern | Purpose | Examples |
|---------|---------|----------|
| `badge-style-*.svg` | Display style selection | `badge-style-awesome.svg`, `badge-style-flat.svg` |
| `badge-sort-*.svg` | Sort order selection | `badge-sort-az.svg`, `badge-sort-updated.svg` |
| `badge-cat-*.svg` | Category filter selection | `badge-cat-tooling.svg`, `badge-cat-commands.svg` |
| `badge-*.svg` (other) | Individual resource badges | `badge-superpowers.svg`, `badge-claude-codepro.svg` |

The naming convention enables programmatic badge selection during README generation. Badge filenames directly correspond to category IDs, sort types, and style names defined in configuration files.

Sources: [assets/badge-superpowers.svg:1-32](), [assets/badge-claude-codepro.svg:1-32]()

## Badge Design System

All navigation badges share a consistent design system with built-in support for light and dark color schemes. The badge structure is implemented in SVG with CSS media queries.

### SVG Structure Pattern

```mermaid
graph TB
    SVG["SVG container<br/>width × 44px height"]
    
    SVG --> STYLE["CSS @media queries<br/>light/dark themes"]
    SVG --> TOPLINE["Thin top line<br/>opacity: 0.4"]
    SVG --> INITBOX["Initials box<br/>32×26px<br/>stroke-width: 2.25"]
    SVG --> INITTEXT["Initials text<br/>Courier New<br/>font-size: 14"]
    SVG --> NAME["Resource name<br/>system-ui<br/>font-size: 17<br/>font-weight: 600"]
    SVG --> AUTHOR["Author attribution<br/>font-size: 14<br/>opacity: 0.7-0.8"]
    SVG --> BOTLINE["Bottom rule<br/>opacity: 0.5"]
```

Sources: [assets/badge-superpowers.svg:1-32](), [assets/badge-claude-codepro.svg:1-32]()

### Color Scheme Implementation

Badges adapt to user color scheme preferences through CSS media queries. The codebase uses specific hex codes for technical manual aesthetics:

| Element | Light Mode (`prefers-color-scheme: light`) | Dark Mode (`prefers-color-scheme: dark`) |
|---------|------------|-----------|
| Lines (`.line`) | `#5c5247` | `#888` |
| Box stroke (`.box`) | `#5c5247` | `#888` |
| Initials (`.initials`) | `#c96442` | `#ff6b4a` |
| Name text (`.name`) | `#3d3530` | `#e8e8e8` |
| Author text (`.author`) | `#5c5247` (0.7 opacity) | `#aaa` (0.8 opacity) |

Sources: [assets/badge-superpowers.svg:3-16](), [assets/badge-t-ches-claude-code-resources.svg:3-16](), [assets/badge-claude-codepro.svg:3-16]()

## Header and Category Hero Assets

In addition to navigation badges, the repository includes high-impact hero headers for main categories. These are more complex SVGs containing animations and gradients.

### Hero Header Variants

There are two primary styles for category headers:
1.  **Vibrant Animated Hero:** Used for primary categories like Tooling, Hooks, and Slash Commands. These feature glowing text and floating particles.
2.  **Vintage Technical Manual:** (e.g., `header_hooks-light-v3.svg`) Used for a cleaner, authoritative reference aesthetic with section numbers and page markers.

### Vibrant Hero SVG Logic

```mermaid
graph TD
    DEFS["defs Section"] --> GLOW["filter: heroGlow<br/>feGaussianBlur stdDeviation='1'"]
    DEFS --> GRAD["linearGradient: heroGrad<br/>#FF8855 to #FFAA77"]
    DEFS --> ACCENT["linearGradient: accentLine"]
    
    BODY["SVG Body"] --> TEXT["text: Main Title<br/>filter: url(#heroGlow)<br/>fill: url(#heroGrad)"]
    BODY --> ANIM["animate: stop-color<br/>dur='5s' repeatCount='indefinite'"]
    BODY --> PARTICLES["g: Floating Particles<br/>animate: cy, opacity"]
```

Sources: [assets/header_slash_commands.svg:2-38](), [assets/header_tooling.svg:49-52](), [assets/header_hooks.svg:79-93]()

## Resource Badge Assets

The repository maintains individual resource badges for featured projects. These use the same design system but display resource-specific information:

| Badge Component | Purpose | Example |
|-----------------|---------|---------|
| Initials box | Resource identifier | "SU" for Superpowers, "CC" for Claude CodePro |
| Resource name | Full display name | "Superpowers", "TÂCHES Claude Code Resources" |
| Author attribution | Creator credit | "by Jesse Vincent", "by Max Ritter" |

Resource badges vary in width based on text content but maintain consistent 44px height:
- `badge-superpowers.svg`: 306px width [assets/badge-superpowers.svg:1]()
- `badge-claude-codepro.svg`: 315px width [assets/badge-claude-codepro.svg:1]()
- `badge-t-ches-claude-code-resources.svg`: 427px width [assets/badge-t-ches-claude-code-resources.svg:1]()
- `badge-claude-code-system-prompts.svg`: 435px width [assets/badge-claude-code-system-prompts.svg:1]()
- `badge-claude-code-hook-comms-hcom.svg`: 437px width [assets/badge-claude-code-hook-comms-hcom.svg:1]()
- `badge-claude-mountaineering-skills.svg`: 511px width [assets/badge-claude-mountaineering-skills.svg:1]()

Sources: [assets/badge-superpowers.svg:24-28](), [assets/badge-claude-codepro.svg:24-28](), [assets/badge-t-ches-claude-code-resources.svg:24-28](), [assets/badge-claude-mountaineering-skills.svg:24-28]()

## Theme Support Implementation

Badge SVG files implement theme support through CSS `@media (prefers-color-scheme)` queries, ensuring badges adapt to user system preferences:

```svg
<style>
  @media (prefers-color-scheme: light) {
    .line { stroke: #5c5247; }
    .box { stroke: #5c5247; }
    .initials { fill: #c96442; }
    .name { fill: #3d3530; }
    .author { fill: #5c5247; opacity: 0.7; }
  }
  @media (prefers-color-scheme: dark) {
    .line { stroke: #888; }
    .box { stroke: #888; }
    .initials { fill: #ff6b4a; }
    .name { fill: #e8e8e8; }
    .author { fill: #aaa; opacity: 0.8; }
  }
</style>
```

This approach ensures badges render appropriately in both GitHub's light and dark themes without requiring separate asset files.

Sources: [assets/badge-superpowers.svg:2-16](), [assets/badge-claude-code-system-prompts.svg:2-16]()

## Featured Resource Notifications

When a resource is merged into the repository, an automated system can notify the resource maintainer and provide them with a "Mentioned in Awesome Claude Code" badge.

### Notification Workflow

The `notify-on-merge.yml` workflow triggers when a pull request is closed and merged into the `main` branch. It specifically looks for PRs opened by `github-actions[bot]` (which are generated by the resource submission pipeline).

```mermaid
sequenceDiagram
    participant GH as GitHub Actions (notify-on-merge.yml)
    participant SCR as scripts/badges/badge_notification.py
    participant API as GitHub API (External Repo)
    
    GH->>SCR: Run with --from-pr-body
    SCR->>SCR: extract_pr_target() from PR_BODY
    SCR->>SCR: parse_repo() to get owner/name
    SCR->>API: POST /repos/{owner}/{repo}/issues
    Note over API: Title: 🎉 Your project has been featured...
    API-->>SCR: 201 Created
    SCR-->>GH: Log success URL
```

Sources: [.github/workflows/notify-on-merge.yml:15-38](), [scripts/badges/badge_notification.py:82-106]()

### Implementation Details

*   **Logic:** The script `scripts/badges/badge_notification.py` uses the `requests` library to interact with the GitHub API [scripts/badges/badge_notification.py:31]().
*   **Authentication:** It requires a classic Personal Access Token (PAT) with `public_repo` scope, stored in the `AWESOME_CC_PAT_PUBLIC_REPO` secret [.github/workflows/notify-on-merge.yml:49-50]().
*   **Extraction:** The `extract_pr_target` function uses regular expressions to find the `**Link**` and `**Display Name**` fields in the PR body [scripts/badges/badge_notification.py:51-60]().
*   **Badge Promotion:** The issue body generated by `issue_body()` explicitly encourages the maintainer to use the badge: `[![Mentioned in Awesome Claude Code](https://awesome.re/mentioned-badge.svg)](...)` [scripts/badges/badge_notification.py:62-79]().
*   **Filtering:** The script automatically skips repositories owned by `anthropic` [scripts/badges/badge_notification.py:88-89]().

Sources: [scripts/badges/badge_notification.py:1-157](), [.github/workflows/notify-on-merge.yml:1-60]()

---

# Page: Repo Ticker System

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

# Page: Ticker Overview and Purpose

# Ticker Overview and Purpose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-repo-ticker.yml](.github/workflows/update-repo-ticker.yml)
- [assets/recently-added-light.svg](assets/recently-added-light.svg)
- [assets/recently-added.svg](assets/recently-added.svg)
- [assets/repo-ticker.svg](assets/repo-ticker.svg)

</details>



This document describes the repository ticker system—a set of animated SVG graphics that display real-time GitHub statistics for Claude Code ecosystem repositories. The ticker provides a visually engaging way to showcase community activity and growth metrics directly in the repository's README.

For information about the data collection workflow that powers the ticker, see [Data Collection Workflow](#5.2). For details on automation, see [Automation via GitHub Actions](#5.4).

## System Purpose

The repo ticker serves three primary functions:

1.  **Community Visibility**: Showcases active Claude Code projects with scrolling repository names, star counts, and daily growth deltas.
2.  **Growth Tracking**: Displays quantitative metrics that demonstrate ecosystem momentum using data from `data/repo-ticker.csv` [.github/workflows/update-repo-ticker.yml:33-57]().
3.  **Visual Appeal**: Provides an animated, theme-aware component that enhances README presentation.

The ticker is generated automatically every 3 hours and embedded as static SVG assets that contain SMIL animations, requiring no JavaScript.

**Sources**: [assets/repo-ticker.svg:1-126](), [.github/workflows/update-repo-ticker.yml:3-6]()

## Three Themed Variants

The system generates three distinct SVG files, each optimized for different viewing contexts. While the provided assets show a unified minimalist style, the generation pipeline supports the following themes:

| Variant | File Path | Theme | Use Case |
| :--- | :--- | :--- | :--- |
| Dark | `assets/repo-ticker.svg` | White/Gray text on white background (Minimalist) | Default display, clean dark/light mode compatibility |
| Light | `assets/repo-ticker-light.svg` | Same as dark (Minimalist variant) | Light mode READMEs, presentations |
| Awesome | `assets/repo-ticker-awesome.svg` | Clean GitHub-style minimalism | Awesome Lists, professional documentation |

Each variant maintains identical dimensions (900×150px) and animation behavior while adapting color schemes, typography, and visual effects to match its intended context. The current production files use GitHub's system font stack.

**Sources**: [assets/repo-ticker.svg:1-15](), [.github/workflows/update-repo-ticker.yml:46-51]()

## Architecture Diagram

The following diagram bridges the high-level system components to the specific code entities and files involved in the ticker generation.

**Ticker System Data Flow**
```mermaid
graph TB
    subgraph "Data Sources"
        CurrentCSV["data/repo-ticker.csv"]
        PrevCSV["data/repo-ticker-previous.csv"]
    end
    
    subgraph "SVG Generation Process"
        Workflow["update-repo-ticker.yml"]
        FetchScript["ticker/fetch_repo_ticker_data.py"]
        GenScript["ticker/generate_ticker_svg.py"]
    end
    
    subgraph "SVG Output Assets"
        DarkSVG["assets/repo-ticker.svg"]
        AwesomeSVG["assets/repo-ticker-awesome.svg"]
    end
    
    subgraph "SVG Structure Components"
        Defs["defs section<br/>Gradients & ClipPaths"]
        Background["rect fill='#ffffff'<br/>900x150px"]
        LeftLabel["rect fill='#f6f8fa'<br/>120px wide"]
        ScrollArea["g clip-path='url(#tickerClip)'"]
        Animation["animateTransform<br/>dur='54s'"]
    end
    
    PrevCSV --> Workflow
    Workflow --> FetchScript
    FetchScript --> CurrentCSV
    CurrentCSV --> GenScript
    
    GenScript --> DarkSVG
    GenScript --> AwesomeSVG
    
    DarkSVG --> Defs
    DarkSVG --> Background
    DarkSVG --> LeftLabel
    DarkSVG --> ScrollArea
    ScrollArea --> Animation
```

**Sources**: [assets/repo-ticker.svg:1-126](), [.github/workflows/update-repo-ticker.yml:31-51]()

## Display Metrics

Each repository entry in the ticker displays the following information:

| Metric | Display Format | Example | Implementation |
| :--- | :--- | :--- | :--- |
| Repository Name | Large bold text (34px) | `Claude-Code-Game-Studios` | `text font-size="34"` [assets/repo-ticker.svg:61-62]() |
| Owner Name | Medium text (24px) | `Donchitos` | `text font-size="24"` [assets/repo-ticker.svg:64-65]() |
| Star Count | Formatted with K suffix | `| 24.7K ★` | `text font-size="16"` [assets/repo-ticker.svg:66-67]() |

Stars are formatted with abbreviations:
*   `< 1000`: Exact count (e.g., `894 ★`)
*   `≥ 1000`: One decimal place with K (e.g., `24.7K ★`) [assets/repo-ticker.svg:67]()
*   `≥ 10000`: Large integer with K (e.g., `38.9K ★`) [assets/repo-ticker.svg:119]()

**Sources**: [assets/repo-ticker.svg:58-126]()

## SVG Structure and Layout

The SVG is divided into a fixed branding panel and a dynamic scrolling viewport.

**Ticker Layout and Entity Mapping**
```mermaid
graph LR
    subgraph "900x150px Canvas"
        Left["Left Panel<br/>x='0' width='120'"]
        Divider["Divider<br/>x='122' width='1'"]
        Scroll["Scrolling Area<br/>x='130' width='770'"]
    end
    
    subgraph "Left Panel Components"
        Title1["CLAUDE CODE<br/>y='50'"]
        Title2["PROJECTS<br/>y='72'"]
        DailyDelta["Daily Delta<br/>y='100'"]
        Indicator["circle cx='60' cy='122'<br/>fill='#22863a'"]
    end
    
    subgraph "Scrolling Content"
        Repos["g transform='translate(X, 0)'<br/>10 Repos + 4 repeated"]
        Strip["g id='tickerItems'"]
        Timing["animateTransform<br/>from='0 0' to='-3000 0'"]
    end
    
    Left --> Title1
    Left --> Title2
    Left --> DailyDelta
    Left --> Indicator
    
    Scroll --> Repos
    Scroll --> Strip
    Scroll --> Timing
```

**Sources**: [assets/repo-ticker.svg:27-56]()

### Fixed Left Panel

The left panel (`x="0"` to `x="120"`) provides context and branding:

*   **Background**: Solid background rectangle (`fill="#f6f8fa"`) [assets/repo-ticker.svg:27]().
*   **Text Labels**: Three lines identifying the ticker ("CLAUDE CODE", "PROJECTS", "Daily Δ") [assets/repo-ticker.svg:28-33]().
*   **Indicator**: A static green dot (`#22863a`) [assets/repo-ticker.svg:36]().
*   **Divider**: A vertical hairline separator [assets/repo-ticker.svg:39]().

### Scrolling Content Area

The scrolling area (`x="130"` to `x="900"`) uses SVG clipping and animation:

1.  **ClipPath Definition**: Restricts visible content to the designated viewport (`tickerClip`) [assets/repo-ticker.svg:42-44]().
2.  **Content Strip**: A group containing all repository entries (`tickerItems`) [assets/repo-ticker.svg:48]().
3.  **Animation Transform**: Translates the strip horizontally from `0 0` to `-3000 0` [assets/repo-ticker.svg:49-56]().
4.  **Edge Fades**: Linear gradients (`leftFade`, `rightFade`) applied via `defs` to smooth transitions [assets/repo-ticker.svg:2-11]().

**Sources**: [assets/repo-ticker.svg:42-126]()

## Repository Positioning Pattern

Repositories alternate between two vertical positions to maximize space utilization:

*   **Even-indexed repos** (0, 2, 4...): Repo name on top (`y="32"`), Owner/Stars below (`y="64"`) [assets/repo-ticker.svg:59-68]().
*   **Odd-indexed repos** (1, 3, 5...): Owner/Stars on top (`y="102"`), Repo name below (`y="132"`) [assets/repo-ticker.svg:69-79]().
*   **Horizontal offset**: Each repo starts 300px from the previous (`translate(0,0)`, `translate(300,0)`, etc.) [assets/repo-ticker.svg:59, 70, 81]().

**Sources**: [assets/repo-ticker.svg:58-126]()

## Animation Timing and Seamless Looping

The ticker achieves continuous scrolling through precise calculation:

*   **Strip width**: The `tickerItems` group contains unique repositories plus a repetition of the first few to bridge the loop [assets/repo-ticker.svg:48]().
*   **Translation distance**: The animation moves the group to `-3000` pixels [assets/repo-ticker.svg:54]().
*   **Duration**: 54 seconds for a full cycle [assets/repo-ticker.svg:55]().
*   **Loop mechanism**: `repeatCount="indefinite"` ensures the transition from the end of the strip back to the start is seamless [assets/repo-ticker.svg:56]().

**Sources**: [assets/repo-ticker.svg:48-56]()

## Recently Added Ticker

In addition to the repo ticker, the repository maintains `assets/recently-added.svg` and `assets/recently-added-light.svg` which highlight specific new entries.

*   **Animation Style**: Uses `calcMode="spline"` for a "snap-and-pause" effect rather than continuous linear motion [assets/recently-added.svg:5-9]().
*   **Content**: Displays the resource name, author, category, and a brief description [assets/recently-added.svg:13-19]().
*   **Timing**: A 39-second duration with specific `keyTimes` and `keySplines` to control the easing of transitions between slides [assets/recently-added.svg:7-9]().

**Sources**: [assets/recently-added.svg:1-20](), [assets/recently-added-light.svg:1-20]()

## Data Integration Flow

The automation reads `data/repo-ticker.csv` to fetch the latest metrics and renders them into the SVG templates. Because the animation is defined within the SVG file itself using SMIL `<animateTransform>`, the ticker remains active whenever the image is rendered in a browser or Markdown viewer.

**Sources**: [.github/workflows/update-repo-ticker.yml:40-51](), [assets/repo-ticker.svg:49-56]()

---

# Page: Data Collection Workflow

# Data Collection Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-repo-ticker.yml](.github/workflows/update-repo-ticker.yml)
- [assets/repo-ticker.svg](assets/repo-ticker.svg)
- [data/repo-ticker-previous.csv](data/repo-ticker-previous.csv)
- [data/repo-ticker.csv](data/repo-ticker.csv)

</details>



This document describes how the repo ticker system collects, stores, and processes GitHub repository metrics. It covers the CSV data schema, the backup mechanism that enables delta calculations, and the data flow from GitHub's API to the stored metric files.

For information about how this data is used to generate SVG tickers, see **5.3 SVG Generation and Theming**. For details on the automation schedule and GitHub Actions workflow, see **5.4 Automation via GitHub Actions**.

## Overview

The data collection workflow maintains two CSV files that work together to track repository metrics over time:

| File | Purpose | Update Frequency |
|------|---------|------------------|
| `data/repo-ticker.csv` | Current snapshot of all repo metrics | Every 3 hours |
| `data/repo-ticker-previous.csv` | Previous snapshot for delta calculation | Every 3 hours (rotated) |

This dual-file system enables the ticker to display both absolute metrics (e.g., "3.9K ★") and daily deltas (e.g., "+18") without requiring a database or historical time-series storage.

**Sources:** [.github/workflows/update-repo-ticker.yml:5-6](), [data/repo-ticker.csv:1-75](), [data/repo-ticker-previous.csv:1-75]()

## CSV Schema

Both ticker CSV files share the same schema with 8 columns:

```csv
full_name,stars,watchers,forks,stars_delta,watchers_delta,forks_delta,url
```

### Column Definitions

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| `full_name` | string | GitHub repository identifier in `owner/repo` format | `shareAI-lab/learn-claude-code` |
| `stars` | integer | Current star count from GitHub API | `75705` |
| `watchers` | integer | Current watcher count from GitHub API | `75705` |
| `forks` | integer | Current fork count from GitHub API | `12208` |
| `stars_delta` | integer | Change in stars since previous snapshot | `18` |
| `watchers_delta` | integer | Change in watchers since previous snapshot | `18` |
| `forks_delta` | integer | Change in forks since previous snapshot | `3` |
| `url` | string | Full GitHub URL to the repository | `https://github.com/shareAI-lab/learn-claude-code` |

### Data Characteristics

- **Search Query**: The system fetches repositories matching `"claude code" claude-code in:name,readme,description` [ticker/fetch_repo_ticker_data.py:64]().
- **Exclusions**: Repositories named exactly `claude-code` are skipped as they are often too generic [ticker/fetch_repo_ticker_data.py:89]().
- **Filtering**: The `ticker/ticker_filters.py` module provides logic to exclude specific repositories or organizations if they do not meet quality or relevance standards.
- **Delta Values**: Calculated by subtracting `previous` values from `current` values [ticker/fetch_repo_ticker_data.py:135-137]().

**Sources:** [ticker/fetch_repo_ticker_data.py:64-137](), [data/repo-ticker.csv:1-15](), [ticker/ticker_filters.py:1-20]()

## Data Collection Architecture

The following diagram maps the Natural Language concepts to the specific Python functions and shell commands used in the `update-repo-ticker` workflow.

```mermaid
graph TB
    subgraph "GitHub_Actions_Environment [.github/workflows/update-repo-ticker.yml]"
        Workflow["update-repo-ticker.yml"]
        Backup["Backup Step<br/>'cp data/repo-ticker.csv data/repo-ticker-previous.csv'"]
        Fetch["python ticker/fetch_repo_ticker_data.py"]
        Generate["python ticker/generate_ticker_svg.py"]
    end
    
    subgraph "GitHub_API"
        SearchAPI["GET /search/repositories"]
    end
    
    subgraph "Data_Storage"
        CurrentCSV["data/repo-ticker.csv"]
        PreviousCSV["data/repo-ticker-previous.csv"]
    end
    
    Workflow -->|"Step 1: Every 3 hours"| Backup
    CurrentCSV -.->|"Source for backup"| Backup
    Backup -->|"Writes to"| PreviousCSV
    
    Workflow -->|"Step 2: Execution"| Fetch
    Fetch -->|"fetch_repos(token)"| SearchAPI
    
    SearchAPI -->|"Repo Items"| Fetch
    Fetch -->|"save_to_csv(repos, path)"| CurrentCSV
    
    PreviousCSV -->|"load_previous_data(path)"| Fetch
    Fetch -->|"calculate_deltas(repos, previous)"| CurrentCSV
    
    Workflow -->|"Step 3: Render"| Generate
    CurrentCSV -->|"Read metrics"| Generate
```

**Sources:** [.github/workflows/update-repo-ticker.yml:1-50](), [ticker/fetch_repo_ticker_data.py:186-212]()

## Backup Mechanism

The backup step is critical for maintaining historical context. It runs before any data fetching begins to ensure the "previous" file contains the state from the last successful run.

### Backup Process

The backup is performed via a shell command in the workflow:

[ .github/workflows/update-repo-ticker.yml:32-39 ]()

```bash
if [ -f data/repo-ticker.csv ]; then
  cp data/repo-ticker.csv data/repo-ticker-previous.csv
  echo "✓ Backed up previous data"
else
  echo "⚠ No previous data to backup (first run)"
fi
```

### Delta Calculation Window

Since the workflow runs every 3 hours [ .github/workflows/update-repo-ticker.yml:6 ](), the "delta" technically represents changes over a 3-hour window. However, the ticker labels display "Daily Δ" [assets/repo-ticker.svg:33]() for user readability, as the aggregate of these changes reflects the recent momentum.

**Sources:** [.github/workflows/update-repo-ticker.yml:6-39](), [assets/repo-ticker.svg:33]()

## Data Fetching Workflow

The `fetch_repo_ticker_data.py` script orchestrates the retrieval and comparison of repository metrics.

```mermaid
sequenceDiagram
    participant WF as "GitHub Actions Workflow"
    participant Script as "ticker.fetch_repo_ticker_data"
    participant Filter as "ticker.ticker_filters"
    participant API as "GitHub Search API"
    participant PrevCSV as "data/repo-ticker-previous.csv"
    participant CurrCSV as "data/repo-ticker.csv"
    
    WF->>WF: "Backup: cp repo-ticker.csv → repo-ticker-previous.csv"
    
    WF->>Script: "main execution"
    Script->>PrevCSV: "load_previous_data()"
    PrevCSV-->>Script: "Dict[full_name, metrics]"
    
    Script->>API: "fetch_repos(token)"
    Note over API: Query: "claude code" claude-code
    API-->>Script: "List of repo dicts"
    
    Script->>Filter: "should_exclude(repo)"
    Filter-->>Script: "Boolean"
    
    Script->>Script: "calculate_deltas(repos, previous)"
    Note right of Script: stars_delta = current - previous
    
    Script->>CurrCSV: "save_to_csv(repos_with_deltas)"
    CurrCSV-->>WF: "Updated CSV file"
```

**Sources:** [ticker/fetch_repo_ticker_data.py:23-208](), [.github/workflows/update-repo-ticker.yml:41-45](), [ticker/ticker_filters.py:1-20]()

## Delta Calculation Logic

The `calculate_deltas` function determines the change in metrics. It handles three distinct states for a repository:

| State | Logic | Delta Result |
|-------|-------|--------------|
| **Existing Repo** | `repo["stars"] - previous[full_name]["stars"]` | Integer change (e.g., `+18`) |
| **New Repo (First Run)** | `has_previous` is `False` | `0` (Baseline) |
| **New Repo (Subsequent Run)** | `has_previous` is `True` but repo is new | Current metric (e.g., `75705`) |

### Code Implementation

[ticker/fetch_repo_ticker_data.py:126-152]()

```python
def calculate_deltas(repos, previous):
    repos_with_deltas = []
    has_previous = bool(previous)

    for repo in repos:
        full_name = repo["full_name"]
        if full_name in previous:
            prev = previous[full_name]
            repo["stars_delta"] = repo["stars"] - prev["stars"]
            # ... similar for watchers and forks
        else:
            if not has_previous:
                repo["stars_delta"] = 0
            else:
                repo["stars_delta"] = repo["stars"]
        repos_with_deltas.append(repo)
    return repos_with_deltas
```

**Sources:** [ticker/fetch_repo_ticker_data.py:109-152]()

## File Commit Strategy

After data collection and SVG generation complete, the workflow commits the changes to the repository. This is what makes the "Live" ticker updates visible to users viewing the README.

[ .github/workflows/update-repo-ticker.yml:53-57 ]()

```yaml
- name: Commit and push if changed
  run: |
    git config --local user.email "github-actions[bot]@users.noreply.github.com"
    git config --local user.name "github-actions[bot]"
    git add data/repo-ticker.csv data/repo-ticker-previous.csv assets/repo-ticker.svg
    git diff --quiet && git diff --staged --quiet || (git commit -m "chore: update repo ticker data and SVGs [skip ci]" && git push)
```

### Commit Properties

| Property | Value | Rationale |
|----------|-------|-----------|
| **Author** | `github-actions[bot]` | Standard GitHub automated identity |
| **Message** | `chore: update repo ticker data and SVGs [skip ci]` | Avoids triggering recursive CI builds |
| **Atomicity** | CSVs and SVGs together | Ensures metrics in SVGs match the data files |

**Sources:** [.github/workflows/update-repo-ticker.yml:53-57]()

## Data Retention Policy

The system maintains exactly two snapshots at any given time. This design choice optimizes for simplicity and storage efficiency:

1. **`data/repo-ticker.csv`**: The "Current" state.
2. **`data/repo-ticker-previous.csv`**: The state from T-minus 3 hours.

No long-term historical time-series data is stored within the repository files. To reconstruct historical trends, one must examine the Git history of `data/repo-ticker.csv`.

**Sources:** [.github/workflows/update-repo-ticker.yml:32-39](), [data/repo-ticker.csv:1-5]()

---

# Page: SVG Generation and Theming

# SVG Generation and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-repo-ticker.yml](.github/workflows/update-repo-ticker.yml)
- [assets/recently-added-light.svg](assets/recently-added-light.svg)
- [assets/recently-added.svg](assets/recently-added.svg)
- [assets/repo-ticker.svg](assets/repo-ticker.svg)
- [ticker/generate_recently_added_svg.py](ticker/generate_recently_added_svg.py)

</details>



This document details the SVG generation process for the repo ticker system and the "Recently Added" carousel, including the theme variants, animation patterns, visual effects, and how these assets are rendered from CSV data.

## Purpose and Scope

The repository utilizes two distinct animated SVG systems to showcase resources and metrics:
1.  **Repo Ticker**: A scrolling horizontal ticker displaying real-time GitHub repository metrics (stars and daily deltas).
2.  **Recently Added Carousel**: A "stop-slide-stop" carousel displaying the latest resources added to the curated list.

Both systems support theme-adaptive variants (Dark, Light, and Awesome) to ensure visual consistency across different viewing environments.

## Ticker Theme Variants Overview

The ticker system generates three distinct SVG files, each optimized for different visual contexts:

| Theme | File | Primary Use Case | Visual Style |
|-------|------|------------------|--------------|
| **Dark** | `assets/repo-ticker.svg` | Terminal/dark mode viewers | Matrix-style green/cyan on dark background |
| **Light** | `assets/repo-ticker-light.svg` | Light mode documentation | Warm orange/purple/gold on cream background |
| **Awesome** | `assets/repo-ticker-awesome.svg` | GitHub README compatibility | Minimalist GitHub-style gray tones |

All variants share identical dimensions (900×150px) and layout structure but differ in color schemes, typography, and visual effects.

**Sources:** [assets/repo-ticker.svg:1-1](), [assets/repo-ticker.svg:28-33]()

## SVG Component Architecture

The following diagram maps the logical SVG components to their implementation in the code.

### SVG Structure and Entity Mapping
```mermaid
graph TB
    subgraph "SVG Root [900x150]"
        DEFS["defs <br/> (Gradients & Filters)"]
        BG["Background Layer <br/> rect fill='url(#tickerBg)'"]
        LABEL["Static Label Panel <br/> rect x='0' width='120'"]
        CLIP["tickerClip <br/> rect x='130' width='770'"]
        TICKER_G["g id='tickerItems' <br/> (Animated Group)"]
    end

    subgraph "Visual Definitions (defs)"
        GRAD_BG["linearGradient id='tickerBg'"]
        GRAD_BORDER["linearGradient id='borderGrad'"]
        FILTER_TEXT["filter id='textGlow'"]
        FILTER_METRIC["filter id='metricGlow'"]
        GRAD_FADE["linearGradient id='leftFade' / 'rightFade'"]
    end

    subgraph "Animation Entities"
        SCROLL["animateTransform <br/> type='translate' <br/> from='0 0' to='-3000 0'"]
        PULSE["circle <br/> (Status Indicator)"]
    end

    DEFS --> GRAD_BG
    DEFS --> GRAD_BORDER
    DEFS --> FILTER_TEXT
    
    TICKER_G --> SCROLL
    LABEL --> PULSE
    
    TICKER_G --> REPO_ENTRIES["Individual Repo Groups <br/> g transform='translate(x, 0)'"]
```

**Sources:** [assets/repo-ticker.svg:2-56](), [assets/repo-ticker.svg:58-130]()

## Theme-Specific Color Schemes

### Awesome Theme (Default)
The Awesome theme uses GitHub's standard UI colors for a clean, professional appearance.

**Color Definitions:**
- **Background**: `#ffffff` (pure white) [assets/repo-ticker.svg:15-15]()
- **Borders**: `#e1e4e8` (GitHub border gray) [assets/repo-ticker.svg:18-21]()
- **Label background**: `#f6f8fa` (GitHub background gray) [assets/repo-ticker.svg:27-27]()
- **Text primary**: `#24292e` (GitHub text black) [assets/repo-ticker.svg:29-29]()
- **Text secondary**: `#586069` (GitHub gray) [assets/repo-ticker.svg:31-33]()
- **Delta positive**: `#22863a` (GitHub green) [assets/repo-ticker.svg:36-36]()

**Sources:** [assets/repo-ticker.svg:15-39]()

### Recently Added Carousel Themes
The carousel utilizes a `THEMES` dictionary in `ticker/generate_recently_added_svg.py` to manage colors for its dark and light variants.

| Property | Dark Theme | Light Theme |
|----------|------------|-------------|
| `card_bg` | `#0d1117` | `#ffffff` |
| `border` | `#30363d` | `#d0d7de` |
| `name` | `#58a6ff` | `#0969da` |
| `text` | `#c9d1d9` | `#1f2328` |
| `muted` | `#8b949e` | `#656d76` |

**Sources:** [ticker/generate_recently_added_svg.py:56-75]()

## Animation Mechanics

### Ticker Scrolling Animation
The ticker uses a continuous linear scroll. It includes 14 repository entries (10 unique + first 4 repeated) to create a seamless loop. The scroll distance is 3000px over 54 seconds.

**Sources:** [assets/repo-ticker.svg:48-56]()

### Carousel Stop-Slide-Stop Animation
The carousel uses a more complex animation pattern defined in `build_animation` within `ticker/generate_recently_added_svg.py`. It holds each card still for a duration before easing to the next.

- **Hold Ratio**: 90% of the slide time is spent holding still [ticker/generate_recently_added_svg.py:38-38]().
- **Easing**: Uses a cubic-bezier `0.45 0 0.55 1` for the slide segment and a linear `0 0 1 1` for the hold [ticker/generate_recently_added_svg.py:39-40]().
- **Timing**: `keyTimes` and `keySplines` are calculated based on the number of cards to ensure a seamless wrap [ticker/generate_recently_added_svg.py:132-157]().

**Sources:** [ticker/generate_recently_added_svg.py:5-9](), [assets/recently-added.svg:5-9]()

## Data-to-SVG Mapping

### Carousel Data Flow
The carousel pulls data from `THE_RESOURCES_TABLE_NEW.csv`, selecting the most recently added active entries.

```mermaid
graph LR
    subgraph "CSV Source (data/THE_RESOURCES_TABLE_NEW.csv)"
        DN["Display Name"]
        AN["Author Name"]
        CAT["Category"]
        DESC["Description"]
    end

    subgraph "SVG Component (build_card)"
        TITLE["text (y=66) <br/> Display Name"]
        AUTHOR["text (y=106) <br/> Author Name"]
        PILL["rect + text <br/> Category Pill"]
        DESC_SVG["text (y=140+) <br/> Wrapped Description"]
    end

    DN --> TITLE
    AN --> AUTHOR
    CAT --> PILL
    DESC -->|textwrap.wrap| DESC_SVG
```

**Sources:** [ticker/generate_recently_added_svg.py:27-30](), [ticker/generate_recently_added_svg.py:84-89](), [ticker/generate_recently_added_svg.py:105-129]()

## Technical Implementation Details

### Text Wrapping and Truncation
To maintain layout integrity within fixed-width SVG cards, the generator employs several constraints:
- **Display Name**: Truncated at 26 characters [ticker/generate_recently_added_svg.py:42-42]().
- **Description**: Wrapped at 74 characters and limited to 3 lines [ticker/generate_recently_added_svg.py:44-45]().
- **Category Pill**: Width is dynamically calculated based on category length: `min(18 + len(category) * 7, 220)` [ticker/generate_recently_added_svg.py:119-120]().

### Automation via GitHub Actions
The `update-repo-ticker.yml` workflow automates the generation of these assets. It runs every 3 hours, executing `ticker/generate_ticker_svg.py` and committing the resulting `assets/repo-ticker.svg` back to the repository.

**Sources:** [.github/workflows/update-repo-ticker.yml:1-57](), [ticker/generate_recently_added_svg.py:91-103]()

---

# Page: Automation via GitHub Actions

# Automation via GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-repo-ticker.yml](.github/workflows/update-repo-ticker.yml)
- [assets/repo-ticker.svg](assets/repo-ticker.svg)
- [data/repo-ticker-previous.csv](data/repo-ticker-previous.csv)
- [data/repo-ticker.csv](data/repo-ticker.csv)

</details>



## Purpose and Scope

This page documents the GitHub Actions automation workflow that powers the repo ticker system's data collection and SVG generation. Specifically, it covers the `update-repo-ticker.yml` workflow that runs every 3 hours to fetch fresh GitHub repository metrics, calculate deltas, generate themed SVG tickers, and commit the results back to the repository.

For information about the data structures and CSV schema used by the ticker, see **5.2 Data Collection Workflow**. For details on SVG generation logic and theming, see **5.3 SVG Generation and Theming**. For link validation automation, see **7.2 Validation Workflows**.

---

## Workflow Architecture

The ticker automation is implemented as a scheduled GitHub Actions workflow that orchestrates data fetching, backup, generation, and persistence operations in a single atomic pipeline.

### System Flow: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Trigger Space"
        Cron["Cron Schedule<br/>'0 */3 * * *'"]
        Manual["workflow_dispatch"]
    end

    subgraph "Execution Space (.github/workflows/update-repo-ticker.yml)"
        Step1["actions/checkout@v7"]
        Step2["actions/setup-python@v6"]
        Step3["pip install requests"]
        Step4["Backup Logic<br/>cp data/repo-ticker.csv"]
        Step5["ticker/fetch_repo_ticker_data.py"]
        Step6["ticker/generate_ticker_svg.py"]
        Step7["Git Commit & Push"]
    end

    subgraph "Data & Asset Space"
        CSV_P["data/repo-ticker-previous.csv"]
        CSV_C["data/repo-ticker.csv"]
        SVG_D["assets/repo-ticker.svg"]
    end

    Cron --> Step1
    Manual --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7

    Step4 -->|Creates| CSV_P
    Step5 -->|Reads| CSV_P
    Step5 -->|Writes| CSV_C
    Step6 -->|Reads| CSV_C
    Step6 -->|Writes| SVG_D
```
**Sources:** [.github/workflows/update-repo-ticker.yml:1-57]()

---

## Workflow Triggers and Schedule

The workflow runs automatically on a 3-hour interval and supports manual execution for testing or immediate updates.

### Schedule Configuration

| Trigger Type | Cron Expression | Description |
|--------------|----------------|-------------|
| `schedule` | `0 */3 * * *` | Every 3 hours at :00 minutes (00:00, 03:00, 06:00, etc. UTC) |
| `workflow_dispatch` | N/A | Manual trigger from GitHub Actions UI |

The 3-hour cadence rotates the sampled repositories several times a day, balancing freshness of GitHub metrics with rate limit consumption and repository commit noise.

**Sources:** [.github/workflows/update-repo-ticker.yml:3-7]()

### Permissions Model

The workflow requires specific permissions to interact with the repository content:

*   **Global Permissions:** `contents: read` is set at the top level to allow the runner to access the code.
*   **Job-Level Permissions:** `contents: write` is granted to the `update-ticker` job to allow committing the refreshed ticker data and SVGs back to the repository.

**Sources:** [.github/workflows/update-repo-ticker.yml:9-16]()

---

## Execution Pipeline

The workflow executes sequential steps, each dependent on the success of previous operations.

### Data Flow: Code Entity Interaction

```mermaid
sequenceDiagram
    participant GHA as update-repo-ticker.yml
    participant API as GitHub API
    participant FS as fetch_repo_ticker_data.py
    participant GS as generate_ticker_svg.py
    participant Repo as Git Repository

    GHA->>Repo: cp data/repo-ticker.csv data/repo-ticker-previous.csv
    GHA->>FS: python ticker/fetch_repo_ticker_data.py
    FS->>Repo: Read data/repo-ticker-previous.csv
    FS->>API: Fetch Repository Metrics
    API-->>FS: JSON Data
    FS->>Repo: Save data/repo-ticker.csv
    GHA->>GS: python ticker/generate_ticker_svg.py
    GS->>Repo: Read data/repo-ticker.csv
    GS->>Repo: Write assets/repo-ticker.svg
    GHA->>Repo: git commit & push [skip ci]
```
**Sources:** [.github/workflows/update-repo-ticker.yml:17-57]()

---

## Step-by-Step Breakdown

### 1. Repository Checkout and Python Setup
The workflow uses `actions/checkout@v7` and `actions/setup-python@v6` to prepare the environment with Python version `3.12`.

**Sources:** [.github/workflows/update-repo-ticker.yml:18-24]()

### 2. Dependency Installation
The workflow upgrades `pip` and installs the `requests` library, which is required for fetching data from the GitHub API.

**Sources:** [.github/workflows/update-repo-ticker.yml:26-29]()

### 3. Data Backup
Before fetching new data, the current state is backed up to enable delta calculations in the fetching script. If `data/repo-ticker.csv` exists, it is copied to `data/repo-ticker-previous.csv`.

**Sources:** [.github/workflows/update-repo-ticker.yml:31-39](), [data/repo-ticker.csv:1-2](), [data/repo-ticker-previous.csv:1-2]()

### 4. Fetching Metrics (`fetch_repo_ticker_data.py`)
The workflow executes `ticker/fetch_repo_ticker_data.py`. This script uses the `GITHUB_TOKEN` secret to authenticate with GitHub and retrieve current metrics (stars, watchers, forks) for the tracked repositories.

**Sources:** [.github/workflows/update-repo-ticker.yml:40-44]()

### 5. SVG Generation (`generate_ticker_svg.py`)
The workflow triggers `ticker/generate_ticker_svg.py`. This script processes the fresh data in `data/repo-ticker.csv` to generate the animated SVG assets used in the READMEs.

**Sources:** [.github/workflows/update-repo-ticker.yml:46-50](), [assets/repo-ticker.svg:1-68]()

### 6. Commit and Push
Changes are committed using the `github-actions[bot]` identity. The workflow stages `data/repo-ticker.csv`, `data/repo-ticker-previous.csv`, and `assets/repo-ticker.svg`. It only performs a commit and push if changes are detected, and uses the `[skip ci]` tag to prevent recursive workflow triggers.

**Sources:** [.github/workflows/update-repo-ticker.yml:52-57]()

---

## Data Structures

### CSV Schema
The system maintains a structured CSV to track growth metrics.

| Column | Description |
|--------|-------------|
| `full_name` | The `owner/repo` identifier |
| `stars` | Current stargazer count |
| `watchers` | Current watcher count |
| `forks` | Current fork count |
| `stars_delta` | Change in stars since last snapshot |
| `watchers_delta` | Change in watchers since last snapshot |
| `forks_delta` | Change in forks since last snapshot |
| `url` | GitHub repository URL |

**Sources:** [data/repo-ticker.csv:1-2]()

---

## Environment Variables and Secrets

| Variable | Source | Purpose |
|----------|--------|---------|
| `GITHUB_TOKEN` | `${{ secrets.GITHUB_TOKEN }}` | Authenticates API requests for data fetching and authorizes Git push operations. |

**Sources:** [.github/workflows/update-repo-ticker.yml:42,48]()

---

## Maintenance and Failure Modes

*   **Missing Initial Data:** The backup step includes a check to handle the first run where no previous CSV exists.
*   **No Changes:** The final step uses `git diff --quiet` to avoid creating empty commits if the GitHub API data hasn't changed.
*   **Manual Recovery:** The `workflow_dispatch` trigger allows maintainers to force an update if the cron schedule fails or if immediate data refresh is required for testing.

**Sources:** [.github/workflows/update-repo-ticker.yml:7,33-38,57]()

---

# Page: Contributing Resources

# Contributing Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [resources/add_resource.py](resources/add_resource.py)
- [resources/create_resource_pr.py](resources/create_resource_pr.py)
- [resources/ids.py](resources/ids.py)

</details>



This document explains how to contribute new Claude Code resources to the `awesome-claude-code` collection. It covers the contribution methods (GitHub Issues, CLI tools, and Pull Requests), the automated processing workflow, and the eligibility criteria enforced by the system.

For information about the CSV schema and field definitions, see [Resource Metadata Fields](#3.2). For validation requirements that new resources must pass, see [Link Validation System](#7.1). For details on the category system, see [Category Configuration](#8.1).

---

## Contribution Philosophy

The repository implements a **CSV-first workflow** where all contributions ultimately result in entries in `THE_RESOURCES_TABLE_NEW.csv`. This single source of truth approach ensures data consistency across all generated documentation views.

### Core Eligibility Criteria

To maintain high quality, the repository enforces strict eligibility gates for new submissions via `.github/workflows/validate-new-issue.yml` [4:13-135]().

| Criterion | Implementation |
|-----------|---------------|
| **Human-Only Submissions** | Submissions via `gh` CLI or programmatic means are prohibited [CONTRIBUTING.md:49-51]() |
| **Maturity Gate (A)** | At least 14 days of active development since the first commit [CONTRIBUTING.md:15-18]() |
| **Maturity Gate (B)** | OR at least 100 GitHub stars [CONTRIBUTING.md:19-21]() |
| **Single Submission** | You may not recommend more than one resource at a time [CONTRIBUTING.md:23-23]() |
| **Style Guidelines** | Descriptions must be objective, one-line, and avoid sales pitches or emojis [CONTRIBUTING.md:57-58]() |

The `eligibility` job in the validation workflow programmatically checks these conditions by fetching repository metadata and commit history [validate-new-issue.yml:92-135]().

**Sources:** [CONTRIBUTING.md:13-27](), [CONTRIBUTING.md:49-58](), [.github/workflows/validate-new-issue.yml:13-135]()

---

## Contribution Method Architecture

The following diagram maps the contribution pathways to their corresponding code entities and the scripts that handle data transformation.

**Diagram: Contribution Data Flow**

```mermaid
graph TB
    subgraph "Contributor Interface"
        ISSUE["GitHub Issue Form<br/>(recommend-resource.yml)"]
        CLI_INPUT["CLI Interaction<br/>(make add-resource)"]
    end
    
    subgraph "Automation & Logic (Code Entity Space)"
        V_ISSUE["validate-new-issue.yml<br/>(GitHub Action)"]
        PARSE["resources/parse_issue_form.py"]
        ADD_RES["resources/add_resource.py"]
        GEN_ID["resources/ids.py<br/>(generate_resource_id)"]
        CREATE_PR["resources/create_resource_pr.py"]
    end
    
    subgraph "Persistence"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
        README["README.md"]
    end
    
    ISSUE -->|"Triggers"| V_ISSUE
    V_ISSUE -->|"Uses"| PARSE
    V_ISSUE -->|"Maintainer /approve"| CREATE_PR
    
    CLI_INPUT -->|"Invokes"| ADD_RES
    ADD_RES -->|"Mints ID"| GEN_ID
    ADD_RES -->|"Appends"| CSV
    
    CREATE_PR -->|"Appends"| CSV
    CREATE_PR -->|"Calls"| GEN_README["generate_readme.py"]
    GEN_README -->|"Updates"| README
```

**Sources:** [resources/add_resource.py:1-22](), [resources/create_resource_pr.py:1-6](), [resources/ids.py:1-9](), [.github/workflows/validate-new-issue.yml:1-135]()

---

## GitHub Issue Submission (Recommended Method)

The **primary contribution method** is the GitHub Issue template for resource recommendations. This method provides structured input forms and triggers the automated validation pipeline.

### Issue Template Structure
The `recommend-resource.yml` template collects structured data used to populate the CSV.

| Field ID | Input Type | Description |
|----------|------------|-------------|
| `display_name` | Input | The name as it appears in the list [recommend-resource.yml:26-34]() |
| `category` | Dropdown | One of the 17 pre-defined categories [recommend-resource.yml:35-60]() |
| `link` | Input | The main URL (must start with `https://`) [recommend-resource.yml:61-69]() |
| `author_name` | Input | Author's name or GitHub username [recommend-resource.yml:70-78]() |
| `description` | Textarea | 10–500 characters, descriptive and not promotional [recommend-resource.yml:88-96]() |

### Submission Workflow
1. **Validation**: The `validate-resource` job runs `resources/parse_issue_form.py` to ensure the submission is well-formed [.github/workflows/validate-new-issue.yml:137-163]().
2. **Approval**: A maintainer reviews the issue.
3. **Automation**: Upon approval, `resources/create_resource_pr.py` mints a new ID using `generate_resource_id()` [resources/create_resource_pr.py:73-82](), appends the row to the CSV, regenerates the documentation, and opens a Pull Request [resources/create_resource_pr.py:94-117]().

**Sources:** [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-113](), [resources/create_resource_pr.py:73-117](), [.github/workflows/validate-new-issue.yml:137-163]()

---

## Command-Line Submission

For local development or manual maintainer additions, the `resources/add_resource.py` script provides a CLI interface.

### Key CLI Tools
- `make add-resource`: Runs `resources/add_resource.py`, which validates the category against `config.yaml`, checks for duplicate links, and mints a random 8-character hex ID [resources/add_resource.py:4-11]().
- `make generate-resource-id`: A utility to invoke `resources/ids.py` and print a fresh opaque ID [resources/ids.py:16-18]().

The CLI tool ensures that even manual additions honor the canonical 12-column schema and are immediately followed by a documentation regeneration [resources/add_resource.py:126-142]().

**Sources:** [resources/add_resource.py:1-22](), [resources/ids.py:1-18]()

---

## Pull Request Workflow

Direct Pull Requests for adding new resources are generally discouraged in favor of the Issue workflow [CONTRIBUTING.md:46-46](). However, PRs are the standard method for repository maintenance.

The PR process is automated for resources: `resources/create_resource_pr.py` handles the entire flow from checking out a new branch to pushing and creating the PR using the `gh` CLI [resources/create_resource_pr.py:89-117](). It strictly validates that only `README.md` and `THE_RESOURCES_TABLE_NEW.csv` are modified during the resource addition process [resources/create_resource_pr.py:25-47]().

**Sources:** [CONTRIBUTING.md:46-46](), [resources/create_resource_pr.py:25-47](), [resources/create_resource_pr.py:89-117]()

---

## Related Documentation

- For a deep dive into the submission philosophy: [Contribution Overview](#6.1)
- For details on the Issue form and bot validation: [GitHub Issue Submission](#6.2)
- For CLI tool documentation and local setup: [Command-Line Submission](#6.3)
- For PR templates and automated merge process: [Pull Request Workflow](#6.4)

---

# Page: Contribution Overview

# Contribution Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page explains the philosophy and high-level workflow for contributing resources to the `awesome-claude-code` repository. It covers the CSV-first architecture, available contribution methods, the resource lifecycle from submission to publication, and how the automated systems maintain data integrity.

For detailed information about specific contribution methods, see:
- **GitHub Issue Submission** - Recommended method using issue templates [6.2]()
- **Command-Line Submission** - Interactive CLI tools for local workflows [6.3]()
- **Pull Request Workflow** - Direct CSV edits and merge process [6.4]()

Sources: [CONTRIBUTING.md:1-91]()

---

## Contribution Philosophy

The repository follows a **CSV-first, automation-second** approach to resource management:

1.  **Selectivity**: The list is curated and selective. Resources must be at least 14 days old with active development OR have at least 100 stars [CONTRIBUTING.md:15-21]().
2.  **Human-Centric Recommendations**: While resources may be AI-generated, recommendations must be created by human beings [CONTRIBUTING.md:51-52]().
3.  **Single Source of Truth**: `THE_RESOURCES_TABLE.csv` is the canonical data source for all resources.
4.  **Style Guidelines**: Descriptions must be objective (no sales pitches), emoji-free, and formatted to a single line [CONTRIBUTING.md:57-58]().
5.  **Submission Limits**: Contributors may not recommend more than one resource at a time [CONTRIBUTING.md:23]().

The system prioritizes **data integrity** and **reproducibility** by providing pathways that all converge on the same CSV structure.

Sources: [CONTRIBUTING.md:13-58]()

---

## CSV-First Architecture

All contribution methods ultimately result in modifications to `THE_RESOURCES_TABLE.csv`. This design ensures:

| Principle | Implementation | Benefit |
| :--- | :--- | :--- |
| **Single Source of Truth** | CSV contains all resource metadata | No data duplication or sync issues |
| **Human-Readable** | Plain text CSV format | Easy to inspect, diff, and audit |
| **Git-Friendly** | Line-based changes track cleanly | Clear contribution history |
| **Tool-Agnostic** | Standard CSV format | Accessible to scripts, spreadsheets, manual editing |
| **Reproducible** | Automated generation rebuilds all outputs | Generated files can be recreated anytime |

The CSV contains all resource fields including URLs, descriptions, GitHub metrics, licenses, and categorization. Automated workflows ensure that the human-readable READMEs always reflect the current state of the CSV.

Sources: [CONTRIBUTING.md:40-47]()

---

## Contribution Methods Overview

### Method Comparison

The following diagram bridges the "Natural Language Space" (how contributors think) to the "Code Entity Space" (how the system processes data).

Title: Contribution Entry Points and Processing
```mermaid
graph TB
    subgraph "Natural Language Space (Contributor Actions)"
        ISSUE["Submit GitHub Issue<br/>(recommend-resource.yml)"]
        CLI_ACT["Run Local Command<br/>(make add-resource)"]
        PR_ACT["Open Pull Request<br/>(Direct CSV Edit)"]
    end
    
    subgraph "Code Entity Space (System Processing)"
        SCR_ADD["resources/parse_issue_form.py"]
        SCR_SORT["make sort"]
        SCR_VAL["make validate"]
        SCR_GEN["make generate"]
    end
    
    subgraph "Data Storage"
        CSV["THE_RESOURCES_TABLE.csv"]
        OVR["resource-overrides.yaml"]
    end
    
    ISSUE --> SCR_ADD
    CLI_ACT --> CSV
    PR_ACT --> CSV
    
    SCR_ADD --> CSV
    CSV --> SCR_SORT
    SCR_SORT --> CSV
    
    CSV --> SCR_VAL
    OVR --> SCR_VAL
    
    SCR_VAL --> SCR_GEN
    SCR_GEN --> README["README.md & Alternatives"]
    
    style CSV stroke-width:3px
    style OVR stroke-width:3px
```

**Mapping to Code Entities**:
- **Issue Handling**: `recommend-resource.yml` template used for all recommendations [CONTRIBUTING.md:40-44]().
- **Validation**: Link and metadata validation checked by automated bots [CONTRIBUTING.md:46-47]().
- **License Discovery**: Automated discovery of GitHub licenses [CONTRIBUTING.md:55]().

Sources: [CONTRIBUTING.md:38-58]()

---

## Resource Contribution Lifecycle

### State Diagram: Submission to Publication

Title: Resource Lifecycle Data Flow
```mermaid
stateDiagram-v2
    [*] --> Proposed: "Contributor submits<br/>via Issue Form"
    
    Proposed --> Validation_Bot: "Automated Form Validation"
    
    Validation_Bot --> Rejected: "Fails Ground Rules<br/>(Age/Stars/Quantity)"
    Validation_Bot --> CSVEntry: "Maintainer adds to<br/>THE_RESOURCES_TABLE.csv"
    
    CSVEntry --> Sorting: "make sort"
    
    state Validation_Gate {
        direction LR
        [*] --> validate_links
        validate_links --> GitHub_API: "Fetch Stars/License"
        GitHub_API --> [*]
    }
    
    Sorting --> Validation_Gate
    
    Validation_Gate --> NeedsOverride: "Validation Fails<br/>(e.g. 404, License Mismatch)"
    Validation_Gate --> Generation: "Validation Passes"
    
    NeedsOverride --> Generation: "Manual entry in<br/>resource-overrides.yaml"
    
    state Generation {
        direction TB
        make_generate --> Main_README
        make_generate --> README_ALTERNATIVES
        make_generate --> SVG_Badges
    }
    
    Generation --> Published: "Commit to main"
    Published --> [*]
```

**Code Entity Mapping**:
- **Submission**: Users are strictly required to use the Web UI Issue Form Template [CONTRIBUTING.md:40-44]().
- **Ground Rules**: 14-day age requirement or 100+ stars enforced [CONTRIBUTING.md:15-21]().
- **License Discovery**: Handled by GitHub's license-discovery mechanisms [CONTRIBUTING.md:55]().

Sources: [CONTRIBUTING.md:13-58]()

---

## Quality Gates and CI Integration

### Local Quality Checks

Before committing contributions, the repository utilizes standard development tools (visible in `.gitignore` patterns):

| Tool Category | Implementation Details |
| :--- | :--- |
| **Python Quality** | `pytest` for testing, `mypy` for types, `ruff` for formatting |
| **Testing** | `.pytest_cache`, `coverage`, and `.hypothesis` data [ .gitignore:43-54]() |
| **Environment** | Virtual environments (`.venv`, `venv`) [ .gitignore:31-34]() |
| **Cleanliness** | Removal of `__pycache__` and build artifacts [ .gitignore:10-27]() |

### Automated Enforcement

Direct PRs for resource recommendations are discouraged; users are instructed to fill out the issue form instead [CONTRIBUTING.md:40-46](). The bot acts as a mechanical form-validator to ensure the submission meets the technical requirements before a maintainer reviews the quality [CONTRIBUTING.md:46-47]().

Sources: [CONTRIBUTING.md:40-47](), [.gitignore:1-141]()

---

## Contribution Best Practices

### Pre-Submission Checklist

Before submitting a resource recommendation:

1.  **Use the Form**: ALL recommendations MUST be made using the Web UI issue form template [CONTRIBUTING.md:40]().
2.  **No gh CLI**: It is not possible to submit a recommendation via the `gh` CLI [CONTRIBUTING.md:49]().
3.  **Check Ground Rules**: Ensure the project is 14+ days old or has 100+ stars [CONTRIBUTING.md:17-21]().
4.  **Check License**: Ensure the repository has a properly formatted `LICENSE` file [CONTRIBUTING.md:55]().
5.  **Description Style**: Write as a description of what the software does, not a sales pitch [CONTRIBUTING.md:57]().
6.  **Human Submission**: Recommendations must be created by human beings, even if the resource is AI-generated [CONTRIBUTING.md:51-52]().

Sources: [CONTRIBUTING.md:13-58]()

---

# Page: GitHub Issue Submission

# GitHub Issue Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page documents the GitHub Issue-based submission workflow for contributing resources to the `awesome-claude-code` repository. It covers the `recommend-resource.yml` issue template, required fields, and the automated validation process that gates resource entries before they are processed into the CSV.

The repository utilizes a strict submission policy enforced by GitHub Actions to prevent spam and ensure data integrity. For information about the overall contribution philosophy, see [Contribution Overview](6.1).

## Issue Template Architecture

The repository uses GitHub's issue forms feature to provide a structured submission interface. This ensures that all necessary metadata is collected in a machine-readable format for the parsing scripts.

### Issue Template Configuration
The primary entry point for new resources is the "Recommend a Resource" template [[.github/ISSUE_TEMPLATE/recommend-resource.yml:1-3]](). The repository requires all recommendations to be made using this web UI form; submissions via the `gh` CLI are explicitly restricted [[CONTRIBUTING.md:40-49]]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["Contributor"]
        UI["GitHub Issue UI"]
        MD["Markdown Body"]
    end

    subgraph "Code Entity Space"
        Template["recommend-resource.yml"]
        Workflow["validate-new-issue.yml"]
        Eligibility["Check submission eligibility"]
        Parser["resources/parse_issue_form.py"]
    end

    User -->|"Fills Out"| UI
    UI -->|"Uses"| Template
    Template -->|"Triggers"| Workflow
    Workflow -->|"Runs first"| Eligibility
    Eligibility -->|"If Pass"| Parser
    Parser -->|"Validates"| MD
```
**Diagram: Submission to Code Execution Bridge**

Sources: [[.github/ISSUE_TEMPLATE/recommend-resource.yml:1-6]](), [[CONTRIBUTING.md:40-49]](), [[.github/workflows/validate-new-issue.yml:1-20]]()

## Ground Rules and Eligibility

Before technical validation occurs, the `validate-new-issue.yml` workflow enforces "Ground Rules" to ensure project maturity and prevent submission spam [[CONTRIBUTING.md:13-25]]().

### Eligibility Criteria
A resource must meet at least one of the following conditions to be considered:
1. **Age & Activity**: At least 14 days of active development since the first commit on the default branch [[CONTRIBUTING.md:17]]().
2. **Popularity**: At least 100 stars on GitHub [[CONTRIBUTING.md:21]]().

Additionally, a contributor may not recommend more than one resource at a time [[CONTRIBUTING.md:23]]().

### Eligibility Check Logic (`eligibility` job)
The `eligibility` job in `validate-new-issue.yml` uses `actions/github-script` to verify these rules [[.github/workflows/validate-new-issue.yml:13-26]]().
*   **Star Check**: Fetches repository data via `github.rest.repos.get` and compares `stargazers_count` against `MIN_STARS` (100) [[.github/workflows/validate-new-issue.yml:92-101]]().
*   **Age Check**: Identifies the first commit date by paginating to the end of the commit history via `github.rest.repos.listCommits` [[.github/workflows/validate-new-issue.yml:104-121]](). It calculates `ageDays` and compares it against `MIN_AGE_DAYS` (14) [[.github/workflows/validate-new-issue.yml:126-133]]().
*   **Spam Check**: Uses `github.paginate` to check if the `submitter` already has an open issue with the `resource-submission` label [[.github/workflows/validate-new-issue.yml:59-67]]().

If any check fails, the issue is automatically commented on, labeled `auto-closed`, and closed as `not_planned` [[.github/workflows/validate-new-issue.yml:38-56]]().

Sources: [[CONTRIBUTING.md:13-25]](), [[.github/workflows/validate-new-issue.yml:27-135]]()

## Required Fields and Data Mapping

The `recommend-resource.yml` form contains specific `id` attributes that map to the internal resource schema.

| Form Field ID | UI Label | Data Type | Requirement |
|:---|:---|:---|:---|
| `display_name` | Display Name | String | Required [[.github/ISSUE_TEMPLATE/recommend-resource.yml:27-33]]() |
| `category` | Category | Dropdown | Required [[.github/ISSUE_TEMPLATE/recommend-resource.yml:36-59]]() |
| `link` | Link | URL (https) | Required [[.github/ISSUE_TEMPLATE/recommend-resource.yml:62-68]]() |
| `author_name` | Author Name | String | Required [[.github/ISSUE_TEMPLATE/recommend-resource.yml:71-77]]() |
| `author_link` | Author Link | URL (https) | Required [[.github/ISSUE_TEMPLATE/recommend-resource.yml:80-86]]() |
| `description` | Description | Textarea | Required (10-500 chars) [[.github/ISSUE_TEMPLATE/recommend-resource.yml:89-95]]() |

### Validation Checklist
Contributors must acknowledge mandatory requirements via checkboxes [[.github/ISSUE_TEMPLATE/recommend-resource.yml:97-114]](). Notably, there is a "trap" checkbox that must remain unchecked to prove the contributor read the statements [[.github/ISSUE_TEMPLATE/recommend-resource.yml:112-113]]().

Sources: [[.github/ISSUE_TEMPLATE/recommend-resource.yml:26-114]]()

## Automated Validation Pipeline

Once the `eligibility` job passes, the `validate-resource` job triggers [[.github/workflows/validate-new-issue.yml:137-144]]().

### Validation Workflow (`validate-resource` job)
This job executes the core Python validation logic:
1. **Setup**: Configures Python 3.12 and checks out the `resources/` directory and `config.yaml` [[.github/workflows/validate-new-issue.yml:150-161]]().
2. **Parsing**: Executes `resources/parse_issue_form.py` to convert the Markdown issue body into structured data.
3. **Feedback**: Posts results as a comment on the issue. Passing validation means the recommendation has been received, but it does not guarantee inclusion [[CONTRIBUTING.md:33]]().

```mermaid
graph TD
    Start["Issue Created"]
    LabelCheck{"Label: resource-submission?"}
    Gate["Eligibility Job (Stars/Age)"]
    Parse["resources/parse_issue_form.py"]
    Valid{"Is Valid?"}
    
    CommentPass["Post 'Received' Comment"]
    LabelPass["Label: validation-pending"]
    
    CommentFail["Post Error List"]
    LabelFail["Label: validation-failed"]
    Close["Auto-Close Issue"]

    Start --> LabelCheck
    LabelCheck -- Yes --> Gate
    Gate -- Fail --> Close
    Gate -- Pass --> Parse
    Parse --> Valid
    Valid -- Yes --> CommentPass
    Valid -- Yes --> LabelPass
    Valid -- No --> CommentFail
    Valid -- No --> LabelFail
```
**Diagram: Issue Validation Logic**

Sources: [[.github/workflows/validate-new-issue.yml:13-145]](), [[CONTRIBUTING.md:33]]()

## Submission Enforcement and Quality Standards

### Style Guidelines
Resource descriptions must follow specific rules to maintain list quality:
*   **Descriptive, not Promotional**: State what the software does; do not use a "sales pitch" [[CONTRIBUTING.md:57]]().
*   **No Direct Address**: Do not address the reader (e.g., "Don't you hate it when...") [[CONTRIBUTING.md:57]]().
*   **Formatting**: Keep descriptions to one line and do not use emojis [[CONTRIBUTING.md:57-58]]().

### Licensing
GitHub-based resources have their licensing information automatically discovered by the bot [[CONTRIBUTING.md:55]](). If the bot fails to identify a license, contributors are advised to check their repository's `LICENSE` file formatting [[CONTRIBUTING.md:55]]().

Sources: [[CONTRIBUTING.md:51-58]]()

## Processing into CSV

Once an issue passes automated validation and receives manual maintainer approval, the data is transitioned into the primary data store.

### Data Mapping
The fields from the issue form map to the columns in `THE_RESOURCES_TABLE.csv`.

| CSV Column | Source from Issue Template |
|:---|:---|
| `Display Name` | `display_name` [[.github/ISSUE_TEMPLATE/recommend-resource.yml:27]]() |
| `Category` | `category` [[.github/ISSUE_TEMPLATE/recommend-resource.yml:36]]() |
| `Link` | `link` [[.github/ISSUE_TEMPLATE/recommend-resource.yml:62]]() |
| `Author` | `author_name` [[.github/ISSUE_TEMPLATE/recommend-resource.yml:71]]() |
| `Author Link` | `author_link` [[.github/ISSUE_TEMPLATE/recommend-resource.yml:80]]() |
| `Description` | `description` [[.github/ISSUE_TEMPLATE/recommend-resource.yml:89]]() |

Sources: [[.github/ISSUE_TEMPLATE/recommend-resource.yml:27-89]]()

---

# Page: Command-Line Submission

# Command-Line Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [resources/add_resource.py](resources/add_resource.py)
- [resources/create_resource_pr.py](resources/create_resource_pr.py)
- [resources/ids.py](resources/ids.py)
- [resources/submit_resource_issue.py](resources/submit_resource_issue.py)

</details>



This document explains the command-line tools and workflows for contributing resources to the repository through local development. This approach is suitable for contributors who prefer terminal-based workflows, need to batch-process multiple resource additions, or are repository maintainers performing administrative tasks.

**Scope**: This page covers interactive CLI tools (`make add-resource`, `make submit-resource`), ID generation, and the automated PR creation logic. For web-based contributions via GitHub Issues, see [6.2 GitHub Issue Submission](). For direct repository modifications via Pull Requests, see [6.4 Pull Request Workflow]().

---

## CLI Submission Overview

The repository provides several primary CLI tools for local contribution workflows. These tools are accessible via the `Makefile` and interface with Python scripts located in the `resources/` directory.

| Command | Purpose | Script Module | Interactive |
|---------|---------|---------------|-------------|
| `make add-resource` | Directly appends a resource to the local CSV | `resources/add_resource.py` | Yes |
| `make submit-resource` | Opens a GitHub Issue via `gh` CLI for validation | `resources/submit_resource_issue.py` | Yes |
| `make move-resource` | Re-files an existing resource to a new category | `resources/move_resource.py` | Yes |
| `make update-resource` | Edits an existing resource's metadata | `resources/update_resource.py` | Yes |
| `make generate` | Regenerates README.md and supporting assets | `generate_readme.py` | No |

The local workflow centers around maintaining `THE_RESOURCES_TABLE_NEW.csv` as the single source of truth [Makefile:3-4]().

**Sources**: [Makefile:11-87]()

---

## CLI Submission Workflow Architecture

The following diagram illustrates how CLI tools interact with the "Code Entity Space" (scripts and data files) to transition from "Natural Language Space" (user input) to the repository's structured data.

### System Data Flow: Local vs. Remote Submission

```mermaid
graph TB
    subgraph "Natural Language Space (User Input)"
        CLI_Params["CLI Arguments (DISPLAY_NAME, LINK, etc.)"]
    end

    subgraph "Code Entity Space (Scripts & Logic)"
        AddResource["resources/add_resource.py"]
        SubmitIssue["resources/submit_resource_issue.py"]
        IDS["resources/ids.py"]
        GH_CLI["gh issue create"]
    end
    
    subgraph "Data Storage & Integration"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
        GHIssues["GitHub Issues (validation-pending)"]
    end
    
    CLI_Params --> AddResource
    CLI_Params --> SubmitIssue
    
    AddResource --> IDS
    IDS -- "generate_resource_id()" --> AddResource
    AddResource -- "append_to_csv()" --> CSV
    
    SubmitIssue --> GH_CLI
    GH_CLI --> GHIssues
```

**Sources**: [resources/add_resource.py:126-140](), [resources/submit_resource_issue.py:121-148](), [resources/ids.py:16-18]()

---

## Resource Management Scripts

### Interactive Resource Addition
The `make add-resource` command invokes `resources/add_resource.py`. This script is the local counterpart to the automated PR system [resources/add_resource.py:13-14](). It performs the following key steps:
1.  **Category Validation**: Checks the provided `--category` against `config.yaml` using `category_names()` [resources/add_resource.py:90-98]().
2.  **Deduplication**: Guards against duplicate links by scanning the existing CSV [resources/add_resource.py:56-62]().
3.  **ID Minting**: Generates a new 8-character hex ID using `generate_resource_id()` [resources/add_resource.py:119]().
4.  **CSV Append**: Writes the new row using `append_to_csv` to ensure schema consistency [resources/add_resource.py:136-138]().

### Remote Submission via CLI
For maintainers or agents who want to trigger the standard validation pipeline from the terminal, `make submit-resource` uses `resources/submit_resource_issue.py` [resources/submit_resource_issue.py:8-9](). 
*   It composes a Markdown body mimicking the GitHub Issue Form [resources/submit_resource_issue.py:47-72]().
*   It applies the `resource-submission` and `validation-pending` labels automatically [resources/submit_resource_issue.py:38]().
*   It requires the `gh` CLI and triage/write access to the repository to apply labels [resources/submit_resource_issue.py:8-10]().

### Automated PR Creation
When a submission is approved via the GitHub UI, the `resources/create_resource_pr.py` script is triggered [resources/create_resource_pr.py:4-6](). 

```mermaid
sequenceDiagram
    participant Action as "GitHub Action"
    participant PR_Script as "resources/create_resource_pr.py"
    participant CSV as "THE_RESOURCES_TABLE_NEW.csv"
    participant Gen as "generate_readme.py"
    
    Action->>PR_Script: "Run with --issue-number and --resource-data"
    PR_Script->>PR_Script: "generate_resource_id()"
    PR_Script->>CSV: "append_to_csv(resource)"
    PR_Script->>Gen: "main() (Regenerate README)"
    PR_Script->>PR_Script: "validate_changes() (Check README/CSV only)"
    PR_Script->>Action: "Return pr_url and success status"
```

**Sources**: [resources/create_resource_pr.py:64-140](), [resources/create_resource_pr.py:33-46]()

---

## Resource Identification

The module `resources/ids.py` provides the `generate_resource_id()` function, which returns a random 8-character hex token using `secrets.token_hex(4)` [resources/ids.py:16-18](). 

These IDs are:
*   **Opaque**: Coupled to nothing (not the link, name, or category) [resources/ids.py:1-5]().
*   **Persistent**: Once minted and stored in the CSV, they remain unchanged even if the resource is moved or updated [resources/ids.py:3-5]().
*   **Surrogate Handles**: Used to identify rows for `make move-resource` and `make update-resource` [Makefile:72-85]().

**Sources**: [resources/ids.py:1-18](), [Makefile:72-85]()

---

## Development Environment Setup

To use the CLI submission tools, developers must set up a local Python environment.

### Installation Steps

```bash
make venv    # Create the virtual environment [Makefile:13-14]
make deps    # Install pinned dependencies [Makefile:19]
```

The `deps` target uses a stamp file (`venv/.deps-stamp`) to ensure that `pip install` only runs when the `requirements-dev.txt` or `requirements.txt` files change [Makefile:21-26]().

**Sources**: [Makefile:13-26]()

---

## CLI Submission Best Practices

1.  **Idempotency**: Always run `make generate` (or use the chained `make add-resource` which calls it automatically) after modifying the CSV to ensure the `README.md` reflects the changes [Makefile:3-6](), [Makefile:67]().
2.  **Dry Runs**: Use the `--dry-run` flag with `add_resource.py` or `submit_resource_issue.py` to preview changes before they are committed or submitted [resources/add_resource.py:81-83](), [resources/submit_resource_issue.py:97]().
3.  **Validation**: Ensure the category exists in `config.yaml` before adding; the scripts will "fail closed" if a category is unrecognized [resources/add_resource.py:91-98]().
4.  **No Direct README Edits**: Never edit `README.md` directly. Changes will be overwritten the next time `make generate` is run [Makefile:3-4]().

**Sources**: [Makefile:3-6](), [resources/add_resource.py:91-98](), [resources/submit_resource_issue.py:136-141]()

---

# Page: Pull Request Workflow

# Pull Request Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [resources/add_resource.py](resources/add_resource.py)
- [resources/create_resource_pr.py](resources/create_resource_pr.py)
- [resources/ids.py](resources/ids.py)

</details>



This page documents the protocols and automated systems governing pull requests in the `awesome-claude-code` repository. It covers the distinction between manual and automated submissions, the validation pipeline for new resources, and the enforcement mechanisms that maintain the repository's "CSV-first" architecture.

## When to Use Pull Requests

Pull requests are **uncommon** for manual contributors. The project operates on a "CSV-first" architecture where the primary method for adding resources is through the [GitHub Issue Recommendation Form](6.2) [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-5]().

### Preferred Submission Methods

The following diagram illustrates the data flow for contributors. Resource submissions are processed through an issue-to-PR pipeline, while manual PRs are reserved for repository maintenance.

```mermaid
flowchart TD
    CONTRIBUTOR["Contributor"] --> ACTION{"Action Type?"}
    
    ACTION -->|"New Resource"| ISSUE_FORM[".github/ISSUE_TEMPLATE/recommend-resource.yml"]
    ACTION -->|"Metadata/Link Fix"| MANUAL_PR["Manual Pull Request"]
    ACTION -->|"Code/CI Change"| MANUAL_PR
    
    ISSUE_FORM --> VAL_WORKFLOW[".github/workflows/validate-new-issue.yml"]
    VAL_WORKFLOW --> ELIGIBILITY["Check submission eligibility (JS Script)"]
    ELIGIBILITY -->|"Pass"| PARSE["resources.parse_issue_form"]
    
    MANUAL_PR --> CI_CHECK["CI Pipeline<br/>(make ci)"]
    
    PARSE --> COMMENT["Post Validation Comment"]
    COMMENT --> APPROVAL{"Maintainer /approve?"}
    APPROVAL -->|"Yes"| BOT_PR["resources/create_resource_pr.py"]
    
    BOT_PR --> MERGE["Merge to main"]
    CI_CHECK --> MERGE
```

**Sources:** [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-5](), [.github/workflows/validate-new-issue.yml:1-15](), [resources/create_resource_pr.py:1-6]()

### Appropriate PR Use Cases

| Use Case | Allowed | Reasoning |
|----------|---------|-----------|
| **New Resource** | ❌ No | Must use issue template. Manual PRs for resources are discouraged to maintain schema integrity and eligibility gates [.github/workflows/validate-new-issue.yml:13-22](). |
| **Fix Broken Link** | ✅ Yes | Direct CSV edit is appropriate for existing entries to restore functionality. |
| **Update Metadata** | ✅ Yes | Correcting licenses or descriptions via `resource-overrides.yaml` or direct CSV edits. |
| **Tooling/CI Fixes** | ✅ Yes | Improvements to Python scripts in `resources/` or GitHub Actions in `.github/workflows/`. |

**Sources:** [.github/workflows/validate-new-issue.yml:13-15](), [resources/create_resource_pr.py:25-26]()

## Automated Resource Validation

When a resource is submitted via the issue form, the `validate-new-issue.yml` workflow triggers to ensure the data is compatible with the repository's schema and meets quality standards.

### Eligibility Gating
Before technical validation, a `Check submission eligibility` job enforces project maturity standards [.github/workflows/validate-new-issue.yml:13-15]():
*   **Maturity**: The resource must have at least 100 stars or be at least 14 days old (measured from the first commit to the default branch) [.github/workflows/validate-new-issue.yml:27-28]().
*   **Rate Limiting**: A submitter may only have one open resource submission at a time [.github/workflows/validate-new-issue.yml:58-67]().
*   **Automatic Closure**: If these conditions are not met, the bot comments and automatically closes the issue [.github/workflows/validate-new-issue.yml:38-56]().

### Technical Validation Pipeline
If eligible, the `validate-resource` job runs [.github/workflows/validate-new-issue.yml:137-145]():
1.  **Parsing**: The issue body is processed to extract fields like `display_name`, `category`, and `link` [.github/ISSUE_TEMPLATE/recommend-resource.yml:26-96]().
2.  **Schema Check**: Validates the `category` against `config.yaml` using `resources.categories` [resources/add_resource.py:90-98]().
3.  **Deduplication**: Checks `THE_RESOURCES_TABLE_NEW.csv` to ensure the link does not already exist [resources/add_resource.py:111-117]().

**Sources:** [.github/workflows/validate-new-issue.yml:27-135](), [resources/add_resource.py:90-117](), [.github/ISSUE_TEMPLATE/recommend-resource.yml:26-96]()

## PR Creation and Management

Once a submission passes validation and receives maintainer approval, the transition from an Issue to a Pull Request is handled by `resources/create_resource_pr.py`.

### Bot-Generated PRs
The `create_resource_pr.py` script performs the following steps:
1.  **Branching**: Creates a new branch named `add-resource/<resource-name>-<timestamp>` [resources/create_resource_pr.py:84-86]().
2.  **ID Minting**: Generates a fresh opaque 8-character hex ID using `resources.ids.generate_resource_id()` [resources/create_resource_pr.py:74](), [resources/ids.py:16-18]().
3.  **CSV Update**: Appends the resource to `THE_RESOURCES_TABLE_NEW.csv` [resources/create_resource_pr.py:94-95]().
4.  **Regeneration**: Runs `generate_readme.main()` to update `README.md` and ensure all alternative views are consistent [resources/create_resource_pr.py:97-98]().
5.  **Safety Check**: The `validate_changes()` function ensures no files outside of `README.md` and the CSV were modified [resources/create_resource_pr.py:33-47]().
6.  **PR Creation**: Uses the GitHub CLI (`gh pr create`) to open the PR, linking it back to the original issue [resources/create_resource_pr.py:114-117]().

**Sources:** [resources/create_resource_pr.py:33-117](), [resources/ids.py:16-18]()

## Technical Implementation: Issue to PR

This diagram maps the natural language submission process to the specific code entities that handle the transformation.

```mermaid
sequenceDiagram
    participant U as User
    participant G as GitHub Issues
    participant V as validate-new-issue.yml
    participant I as resources/ids.py
    participant A as resources/add_resource.py
    participant C as resources/create_resource_pr.py
    
    U->>G: Submit recommend-resource.yml
    G->>V: Trigger validate-resource job
    V->>A: Check category/link (add_resource.py logic)
    V->>G: Post Comment & Set Labels
    Note over G: Maintainer types /approve
    G->>C: Invoke create_resource_pr.py
    C->>I: generate_resource_id()
    C->>A: append_to_csv()
    C->>G: Open Pull Request via 'gh pr create'
```

**Sources:** [.github/workflows/validate-new-issue.yml:137-145](), [resources/create_resource_pr.py:64-117](), [resources/add_resource.py:87-142](), [resources/ids.py:1-18]()

## Submission Policies

The repository enforces strict rules via `.github/ISSUE_TEMPLATE/recommend-resource.yml`:
*   **Specific to Claude Code**: The resource must be designed for or compatible with Claude Code [.github/ISSUE_TEMPLATE/recommend-resource.yml:106-107]().
*   **Distinctness**: Submitters must confirm the resource is distinct from existing entries [.github/ISSUE_TEMPLATE/recommend-resource.yml:102-103]().
*   **Objective Descriptions**: Descriptions must be 1-3 sentences, descriptive rather than promotional, and between 10-500 characters [.github/ISSUE_TEMPLATE/recommend-resource.yml:89-95]().

**Sources:** [.github/ISSUE_TEMPLATE/recommend-resource.yml:89-113]()

---

# Page: Validation and Quality Assurance

# Validation and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [tests/test_generate.py](tests/test_generate.py)
- [tests/test_resources.py](tests/test_resources.py)

</details>



This document covers the comprehensive validation and quality assurance systems that ensure the integrity and accessibility of resources in the Awesome Claude Code repository. The validation system encompasses automated link checking, GitHub API integration, eligibility gating, and continuous monitoring workflows.

For details on how these systems integrate into the daily operational lifecycle, see the following child pages:
- **[Link Validation System](#7.1)**: Technical details of the validation logic, GitHub API integration, and metadata enrichment.
- **[Validation Workflows](#7.2)**: Automated GitHub Actions that monitor repository health and manage broken link issues.
- **[Validation Override Mechanisms](#7.3)**: How to use `resource-overrides.yaml` to manually control validation behavior and lock metadata.
- **[CI Pipeline](#7.4)**: The continuous integration suite ensuring code quality through formatting, typing, and regression tests.

## System Overview

The validation system operates as a multi-layered quality assurance framework. Beyond checking if links are active, the system enforces repository-specific policies such as project maturity (star counts and development age) and prevents duplicate submissions.

### High-Level Architecture

The diagram below bridges the natural language concepts of validation to the specific code entities and files that implement them, including the submission validation logic.

```mermaid
graph TB
    subgraph "Data_Sources"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
        OVERRIDES["templates/resource-overrides.yaml"]
        GITHUB_API["GitHub API"]
    end
    
    subgraph "Core_Validation_Engine [scripts/validation/validate_links.py]"
        MAIN["main()"]
        VALIDATE_LINKS["validate_links()"]
        LOAD_OVERRIDES["load_overrides()"]
        APPLY_OVERRIDES["apply_overrides()"]
        VALIDATE_URL["validate_url()"]
    end

    subgraph "Submission_Validation [resources/parse_issue_form.py]"
        PARSE["parse_issue_body()"]
        VAL_DATA["validate_parsed_data()"]
        DUP_CHECK["check_for_duplicates()"]
    end
    
    subgraph "Automation_Layer [.github/workflows/]"
        WORKFLOW_VAL["validate-links.yml"]
        WORKFLOW_SUB["validate-new-issue.yml"]
        ELIGIBILITY["eligibility job"]
    end
    
    subgraph "Reporting_System"
        RESULTS_JSON["validation_results.json"]
        GITHUB_ISSUES["GitHub Issues API"]
    end
    
    CSV --> VALIDATE_LINKS
    OVERRIDES --> LOAD_OVERRIDES
    LOAD_OVERRIDES --> APPLY_OVERRIDES
    APPLY_OVERRIDES --> VALIDATE_LINKS
    
    VALIDATE_LINKS --> VALIDATE_URL
    VALIDATE_URL --> GITHUB_API
    
    WORKFLOW_SUB --> ELIGIBILITY
    ELIGIBILITY --> GITHUB_API
    ELIGIBILITY --> PARSE
    PARSE --> VAL_DATA
    VAL_DATA --> DUP_CHECK
    
    VALIDATE_LINKS --> RESULTS_JSON
    WORKFLOW_VAL --> GITHUB_ISSUES
```

Sources: [.github/workflows/validate-new-issue.yml:13-20](), [resources/parse_issue_form.py:59-68](), [resources/parse_issue_form.py:73-75](), [resources/parse_issue_form.py:130]()

## Submission Validation and Eligibility

Before a resource is even added to the CSV, it undergoes strict validation via the `validate-new-issue.yml` workflow. This workflow implements a two-stage gate: Eligibility and Content Validation.

### Eligibility Gate
The `eligibility` job enforces the project maturity requirements stated in the contributing guidelines. A resource must meet one of two criteria:
1. At least 100 stars [[.github/workflows/validate-new-issue.yml:27]]().
2. At least 14 days of active development [[.github/workflows/validate-new-issue.yml:28]]().

The system calculates project age by finding the date of the first commit to the default branch [[.github/workflows/validate-new-issue.yml:104-121]]().

### Content Validation
If eligible, the `validate-resource` job uses `resources/parse_issue_form.py` to ensure:
- The category is valid and exists in the system [[tests/test_resources.py:85-89]]().
- The description is between 10 and 500 characters [[.github/ISSUE_TEMPLATE/recommend-resource.yml:92](), [tests/test_resources.py:99-103]]().
- The link uses HTTPS [[tests/test_resources.py:92-96]]().
- The resource is not a duplicate of an existing entry [[tests/test_resources.py:135-145]]().

```mermaid
flowchart TD
    START["Issue Opened"] --> ELIG["Check Eligibility"]
    ELIG --> STARS{">= 100 Stars?"}
    STARS -- "No" --> AGE{">= 14 Days Old?"}
    STARS -- "Yes" --> PARSE["Parse Issue Form"]
    AGE -- "Yes" --> PARSE
    AGE -- "No" --> FAIL["Auto-close Issue"]
    
    PARSE --> VAL_SCHEMA["Validate Schema"]
    VAL_SCHEMA --> DUP["Check Duplicates"]
    DUP -- "Unique" --> PASS["Label: validation-passed"]
    DUP -- "Duplicate" --> ERR["Label: validation-failed"]
```

Sources: [.github/workflows/validate-new-issue.yml:99-101](), [.github/workflows/validate-new-issue.yml:131-133](), [.github/workflows/validate-new-issue.yml:38-56]()

## Continuous Integration and Testing

The `tests/` directory contains a comprehensive suite of regression tests that verify the entire pipeline from submission to documentation generation.

| Test File | Responsibility |
|-----------|----------------|
| `test_resources.py` | Validates issue form parsing, schema enforcement, and XSS/HTML injection prevention [[tests/test_resources.py:1-2](), [tests/test_resources.py:165-180]](). |
| `test_generate.py` | Ensures `make generate` is idempotent, entries are sorted alphabetically, and TOC anchors are consistent [[tests/test_generate.py:34-40](), [tests/test_generate.py:82-90](), [tests/test_generate.py:170-181]](). |
| `test_fetch_repo_ticker_data.py` | Validates the GitHub API integration for the animated ticker system. |

Sources: [tests/test_resources.py:1-2](), [tests/test_generate.py:3-9]()

## Automation and Monitoring

The repository employs a "Self-Healing" documentation philosophy where automated workflows monitor health and alert maintainers to issues.

| Component | Trigger | Action |
|-----------|---------|--------|
| `validate-links.yml` | Daily (2 AM UTC) | Runs `make validate-github`, updates CSV, and creates/closes GitHub Issues for broken links. |
| `validate-new-issue.yml` | Issue Opened/Edited | Validates resource submission forms and labels issues accordingly. |
| `make test` | Local/PR | Runs the `pytest` suite to ensure logic integrity. |
| `make generate` | Local/PR | Regenerates README.md; fails if category definitions are inconsistent [[tests/test_generate.py:58-70]](). |

***

- [Link Validation System](#7.1)
- [Validation Workflows](#7.2)
- [Validation Override Mechanisms](#7.3)
- [CI Pipeline](#7.4)

---

# Page: Link Validation System

# Link Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [Makefile](Makefile)

</details>



## Purpose and Scope

The Link Validation System ensures the quality and availability of all resources in `THE_RESOURCES_TABLE_NEW.csv` by checking the validity of GitHub repository URLs and enforcing submission criteria. This system validates that resources are accessible, correctly licensed, and meet maturity thresholds (stars or age). It operates through command-line tools and produces structured JSON output for both human-readable reporting and automated issue management.

The system is also integrated into the resource submission process via GitHub Actions to validate new entries before they are reviewed by maintainers.

---

## Validation Command Interface

The system provides validation capabilities through the `Makefile` and specific Python modules. The `Makefile` exposes targets for local validation, while GitHub Actions handle remote validation for new submissions.

| Command / Trigger | Purpose | Output Format | Typical Usage |
|---------|---------|---------------|---------------|
| `make test` | Run the test suite including resource integrity and CSV checks | Terminal output | Local development, CI/CD |
| `resources/parse_issue_form.py` | Validate a new issue submission body | `validation_result.json` | GitHub Actions (submission) |
| `make generate` | Fail-closed generation (validates categories against config) | Terminal / README | Documentation updates |

**Sources:** [Makefile:11-11](), [Makefile:31-34](), [.github/workflows/validate-new-issue.yml:163-170]()

### Submission Validation Flow

```mermaid
graph TB
    subgraph "GitHub Actions [.github/workflows/validate-new-issue.yml]"
        TRIGGER["Issue Opened/Edited"]
        GATE["eligibility (GitHub Script)"]
        PARSE["python resources/parse_issue_form.py"]
        COMMENT["Post Validation Results Comment"]
        LABEL["Update validation-passed/failed Labels"]
    end
    
    subgraph "Logic Entities"
        SCRIPT["resources/parse_issue_form.py"]
        CONFIG["config.yaml"]
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
    end
    
    subgraph "Output Artifacts"
        JSON["validation_result.json"]
        UI["GitHub Issue Comments"]
    end
    
    TRIGGER --> GATE
    GATE -->|Pass| PARSE
    PARSE --> SCRIPT
    SCRIPT --> CONFIG
    SCRIPT --> CSV
    SCRIPT --> JSON
    JSON --> COMMENT
    JSON --> LABEL
    COMMENT --> UI
```

**Diagram: Submission Validation Architecture**

The validation system is triggered whenever a `resource-submission` issue is opened or edited. The `eligibility` job first checks for maturity and duplicates, followed by `resources/parse_issue_form.py` which parses the Markdown issue body and validates fields against `config.yaml`.

**Sources:** [.github/workflows/validate-new-issue.yml:3-5](), [.github/workflows/validate-new-issue.yml:13-15](), [.github/workflows/validate-new-issue.yml:137-144]()

---

## Core Validation Process

### Eligibility Gating

Before deep parsing occurs, the `eligibility` job in `validate-new-issue.yml` enforces the "14 days age OR 100 stars" rule for GitHub repositories.

1.  **Duplicate Submission Check**: Ensures a user doesn't have multiple open submissions `[validate-new-issue.yml:59-67]()`.
2.  **Maturity Check**:
    *   **Stars**: Checks if `stargazers_count >= 100` `[validate-new-issue.yml:99-101]()`.
    *   **Age**: If stars are insufficient, it fetches the first commit date and calculates `ageDays >= 14` `[validate-new-issue.yml:126-133]()`.
3.  **Auto-Closing**: If neither condition is met, the issue is labeled `auto-closed` and shut down `[validate-new-issue.yml:49-55]()`.

### Field Validation Logic

Once eligible, the system performs several checks to ensure data integrity:

1.  **Field Presence**: Ensures all required fields from the `recommend-resource.yml` template are present.
2.  **Category Validation**: Checks that the submitted category exists in the dropdown options `[.github/ISSUE_TEMPLATE/recommend-resource.yml:35-57]()`.
3.  **URL Integrity**: Validates the format of the GitHub URL using regex `[validate-new-issue.yml:78-83]()`.

```mermaid
flowchart TD
    START["Issue Body Received"] --> ELIG{"Eligible?<br/>(14d or 100 stars)"}
    ELIG -->|No| CLOSE["Label auto-closed<br/>& Close Issue"]
    ELIG -->|Yes| PARSE["Parse Markdown Fields"]
    
    PARSE --> VAL_CAT{"Category in<br/>Dropdown?"}
    
    VAL_CAT -->|No| ERR_CAT["Add Category Error"]
    VAL_CAT -->|Yes| VAL_URL{"URL Format<br/>Valid?"}
    
    VAL_URL -->|No| ERR_URL["Add URL Error"]
    VAL_URL -->|Yes| DUP_CHECK{"Resource ID<br/>Duplicate?"}
    
    DUP_CHECK -->|Yes| ERR_DUP["Add Duplicate Error"]
    DUP_CHECK -->|No| GEN_JSON["Generate validation_result.json"]
    
    ERR_CAT --> GEN_JSON
    ERR_URL --> GEN_JSON
    ERR_DUP --> GEN_JSON
    
    GEN_JSON --> FINAL["Return valid: true/false"]
```

**Diagram: Submission Validation Flow**

**Sources:** [.github/workflows/validate-new-issue.yml:37-47](), [Makefile:3-6](), [.github/ISSUE_TEMPLATE/recommend-resource.yml:18-22]()

---

## validation_result.json Format

The validation script `resources/parse_issue_form.py` outputs a JSON object which is used by the workflow to provide feedback.

### Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `valid` | boolean | Final status of validation. If `false`, the submission is blocked. |
| `data` | object | The parsed key-value pairs (name, url, category, etc.) from the issue form. |
| `errors` | array | List of strings describing fatal validation failures. |
| `warnings` | array | List of strings describing non-fatal suggestions. |

---

## Automated Feedback System

The system provides immediate feedback to contributors via the GitHub Issue interface.

### Comment Generation
The system interacts with the issue to keep the thread clean:
-   **Success**: Posts a green checkmark `✅ All validation checks passed!` and a summary of the parsed data.
-   **Failure**: Posts a red X `❌ Validation failed.` followed by a bulleted list of specific errors.

### Label Management
The workflow updates labels to reflect the current state:
-   `validation-passed`: Applied if validation is successful.
-   `validation-failed`: Applied if errors are found.
-   `validation-pending`: Removed once validation completes.

**Sources:** [.github/workflows/validate-new-issue.yml:4-5](), [.github/workflows/validate-new-issue.yml:143-144]()

---

## Integration with Documentation Generation

The `make generate` command acts as a secondary validation layer. It is designed to be **fail-closed**. If `THE_RESOURCES_TABLE_NEW.csv` contains an entry with a `Category` that is missing from the configuration, the generation process will crash to prevent publishing a broken README.

**Sources:** [Makefile:3-6](), [Makefile:31-34]()

---

## Local Development and Testing

Developers can verify resource integrity locally using the test suite.

### Running Tests
The `make test` command executes the test suite, which includes checks for CSV formatting and data consistency.

```bash
# Run all validation tests
make test
```

**Sources:** [Makefile:11-11](), [Makefile:13-14]()

### Dependency Management
Validation scripts require dependencies defined in `requirements-dev.txt`. The `Makefile` handles the setup of the virtual environment and dependency installation.

```bash
# Install validation dependencies
make deps
```

**Sources:** [Makefile:19-26]()

---

# Page: Validation Workflows

# Validation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/regenerate-readme.yml](.github/workflows/regenerate-readme.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)

</details>



## Purpose and Scope

This document explains the automated GitHub Actions workflows that maintain repository quality and data integrity. The system employs two primary validation layers: a **Submission Gatekeeper** that validates new resource recommendations against eligibility criteria and form schema, and a **Daily Link Validator** that monitors the health of the existing resource collection. These workflows ensure that the repository remains a high-quality, curated collection by automating the detection and reporting of broken links and ineligible submissions.

---

## Workflow Architecture Overview

The repository utilizes specialized validation workflows to manage the lifecycle of resource data from submission to long-term maintenance.

1.  **Submission Validation (`validate-new-issue.yml`)**: A two-stage gatekeeper. First, it enforces strict eligibility criteria (stars and project age). Second, it validates the issue form content for schema compliance.
2.  **Link Validation Workflow (`validate-links.yml`)**: A scheduled quality assurance pipeline. It executes comprehensive link checking and manages the lifecycle of "Broken Link" issues, including automated closing when links are restored.
3.  **Regeneration Workflow (`regenerate-readme.yml`)**: Ensures that any manual changes to the source CSV or configuration are reflected in the generated artifacts (READMEs, assets, and issue templates) [[.github/workflows/regenerate-readme.yml:1-9]]().

**System Data Flow: Validation Workflows**

```mermaid
graph TB
    subgraph "External Triggers"
        CRON["Daily Schedule<br/>(0 2 * * *)"]
        ISSUE_EVENT["Issue Opened/Edited<br/>(resource-submission)"]
        PUSH_EVENT["Push to main<br/>(CSV/Config)"]
    end
    
    subgraph "Validation & Generation Engines"
        VAL_LINKS["validate-links.yml"]
        VAL_ISSUE["validate-new-issue.yml"]
        REGEN["regenerate-readme.yml"]
    end

    subgraph "Code Entities"
        MAKE_VAL["make validate-github"]
        MAKE_GEN["make generate"]
        ELIGIBILITY["eligibility (github-script)"]
        CSV_DATA["THE_RESOURCES_TABLE_NEW.csv"]
        TPL["templates/README.template.md"]
    end

    CRON --> VAL_LINKS
    ISSUE_EVENT --> VAL_ISSUE
    PUSH_EVENT --> REGEN

    VAL_LINKS --> MAKE_VAL
    MAKE_VAL --> CSV_DATA
    
    VAL_ISSUE --> ELIGIBILITY
    ELIGIBILITY -- "If Eligible" --> VAL_PROC["validate-resource"]
    
    REGEN --> MAKE_GEN
    MAKE_GEN --> CSV_DATA
    MAKE_GEN --> TPL
```

**Sources:** [.github/workflows/validate-new-issue.yml:1-15](), [.github/workflows/regenerate-readme.yml:1-17]()

---

## Resource Submission Gatekeeping

The `validate-new-issue.yml` workflow acts as an automated filter for the `recommend-resource.yml` issue template. It prevents low-quality or "immature" projects from entering the review queue.

### Eligibility Criteria Enforcement
The `eligibility` job enforces the "14-day age OR 100-star" rule defined in the contributing guidelines [[.github/ISSUE_TEMPLATE/recommend-resource.yml:17-22]]().

- **Star Check**: Fetches repository metadata via `github.rest.repos.get` and checks `stargazers_count >= 100` [[.github/workflows/validate-new-issue.yml:95-101]]().
- **Age Check**: If stars are insufficient, it determines the age by finding the first commit on the default branch [[.github/workflows/validate-new-issue.yml:104-121]](). It calculates `ageDays` from the current time to the first commit date [[.github/workflows/validate-new-issue.yml:126-133]]().
- **Submission Limits**: Ensures a submitter has only one open `resource-submission` at a time [[.github/workflows/validate-new-issue.yml:59-67]]().

If criteria are not met, the workflow posts a comment, adds the `auto-closed` label, and closes the issue as `not_planned` [[.github/workflows/validate-new-issue.yml:38-56]]().

### Content Validation
If the submission passes eligibility, the `validate-resource` job runs. This job uses `resources/parse_issue_form.py` (via the workflow) to verify that all required fields in the issue body are correctly formatted and that links are reachable.

**Sources:** [.github/workflows/validate-new-issue.yml:13-144](), [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-113]()

---

## Daily Link Validation Workflow

The `validate-links.yml` workflow manages the long-term health of the `THE_RESOURCES_TABLE_NEW.csv` file.

### Issue Lifecycle Management
The workflow implements an intelligent "Report and Resolve" pattern using `actions/github-script`.

- **Detection**: Runs `make validate-github` to generate a `validation_results.json`.
- **Reporting**: If broken links are found, it searches for an existing "Broken Links Report" issue. It either updates the existing issue body or creates a new one with the `broken-links` label.
- **Auto-Resolution**: If a run completes with no broken links, the workflow automatically finds all open issues with the `broken-links` label and closes them with a success message.

**Link Health Management Logic**

```mermaid
sequenceDiagram
    participant WF as "validate-links.yml"
    participant CSV as "THE_RESOURCES_TABLE_NEW.csv"
    participant GH as "GitHub Issues API"
    
    WF->>CSV: "Scan for broken links (make validate-github)"
    CSV-->>WF: "validation_results.json"
    
    alt "Newly Broken Links > 0"
        WF->>GH: "Search for open 'broken-links' issues"
        GH-->>WF: "Issue list"
        alt "Issue exists"
            WF->>GH: "Update issue body with new list"
        else "No issue exists"
            WF->>GH: "Create 'Broken Links Report' issue"
        end
    else "Zero Broken Links"
        WF->>GH: "Search for open 'broken-links' issues"
        GH-->>WF: "Issue list"
        loop "Each open issue"
            WF->>GH: "Add 'All links valid' comment"
            WF->>GH: "Close issue"
        end
    end
```

**Sources:** [.github/workflows/validate-links.yml:37-150]()

---

## Automated Regeneration

The `regenerate-readme.yml` workflow ensures that the "Source of Truth" (the CSV) is always in sync with the user-facing documentation.

### Trigger Logic
The workflow triggers on any `push` to `main` that modifies:
- `THE_RESOURCES_TABLE_NEW.csv` [[.github/workflows/regenerate-readme.yml:14-14]]()
- `config.yaml` (category definitions) [[.github/workflows/regenerate-readme.yml:15-15]]()
- `templates/README.template.md` [[.github/workflows/regenerate-readme.yml:16-16]]()

### Artifact Synchronization
It executes `make generate`, which updates the following derived artifacts:
1.  **README.md**: The main repository documentation [[.github/workflows/regenerate-readme.yml:38-38]]().
2.  **Recently Added Carousels**: SVG assets used in the READMEs [[.github/workflows/regenerate-readme.yml:39-39]]().
3.  **Issue Templates**: Specifically updates the category dropdown in `recommend-resource.yml` to match `config.yaml` [[.github/workflows/regenerate-readme.yml:40-40]]().

If changes are detected, the `github-actions[bot]` commits them back to the repository with a `[skip ci]` flag to prevent infinite loops [[.github/workflows/regenerate-readme.yml:34-41]]().

**Sources:** [.github/workflows/regenerate-readme.yml:1-41]()

---

# Page: Validation Override Mechanisms

# Validation Override Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/add_resource.py](resources/add_resource.py)
- [resources/create_resource_pr.py](resources/create_resource_pr.py)
- [resources/ids.py](resources/ids.py)
- [resources/move_resource.py](resources/move_resource.py)
- [resources/resource_utils.py](resources/resource_utils.py)
- [resources/update_resource.py](resources/update_resource.py)

</details>



## Purpose and Scope

This document explains the override mechanisms that allow manual intervention in the validation system when automated validation cannot handle specific edge cases. The override system provides controlled escape hatches for resources with non-standard configurations, temporarily unavailable repositories, or special license structures.

The system is primarily controlled via `templates/resource-overrides.yaml`, which acts as a centralized configuration for bypassing or modifying validation behavior on a per-resource basis. This mechanism ensures that manual fixes in the CSV are not overwritten by automated maintenance scripts.

---

## Override System Architecture

The override system is integrated into the validation pipeline, ensuring that manual corrections take precedence over automated data fetching.

**Diagram: Override Integration in Validation Pipeline**

```mermaid
graph TB
    CSV["THE_RESOURCES_TABLE_NEW.csv"]
    OVERRIDES["templates/resource-overrides.yaml"]
    VALIDATE["scripts/validate_links.py"]
    
    subgraph "Validation_Decision_Flow"
        CHECK_SKIP["Check skip_validation flag"]
        CHECK_LOCKED["Check field_locked flags"]
        RUN_VALIDATION["Run GitHub API validation"]
        APPLY_OVERRIDES["Apply override values"]
        UPDATE_CSV["Update CSV via resource_utils.py"]
    end
    
    CSV --> VALIDATE
    OVERRIDES --> VALIDATE
    
    VALIDATE --> CHECK_SKIP
    CHECK_SKIP -->|"skip_validation: true"| APPLY_OVERRIDES
    CHECK_SKIP -->|"skip_validation: false/absent"| CHECK_LOCKED
    
    CHECK_LOCKED --> RUN_VALIDATION
    RUN_VALIDATION --> UPDATE_CSV
    
    APPLY_OVERRIDES --> UPDATE_CSV
    CHECK_LOCKED -->|"Field locked"| UPDATE_CSV
    CHECK_LOCKED -->|"Field unlocked"| RUN_VALIDATION
    
    UPDATE_CSV -->|"serialize_row()"| CSV
```

**Sources:** [resources/resource_utils.py:16-32](), [resources/resource_utils.py:52-56](), [resources/update_resource.py:27-38]()

---

## resource-overrides.yaml Structure

The override configuration file uses a YAML structure indexed by unique resource IDs (e.g., `8charhex`). These IDs are minted by `resources/ids.py` [resources/ids.py:16-18]() and stored in the `COL_ID` column of the CSV [resources/resource_utils.py:20-20]().

**Basic Structure:**
```yaml
overrides:
  "a3f2b9c4":  # Resource ID (8-char hex)
    license: "LicenseRef-MIT-Commons-Clause"  # Automatically locked
  "xyz12345":
    skip_validation: true  # Skip this resource entirely during validation
```

### Identification Logic
The system identifies rows using the `find_row_indices` function in `resources/resource_utils.py` [resources/resource_utils.py:67-83](). This function allows targeting a resource by its opaque ID or its canonical link.

| Component | Code Entity | Role |
|-----------|-------------|------|
| ID Generator | `generate_resource_id()` | Mints random 8-char hex tokens [resources/ids.py:16-18]() |
| Row Selector | `find_row_indices()` | Locates the specific CSV line for the ID [resources/resource_utils.py:67-83]() |
| Field Constants | `COL_ID`, `COL_LINK` | Mapping for CSV column lookups [resources/resource_utils.py:20-32]() |

**Sources:** [resources/ids.py:1-18](), [resources/resource_utils.py:19-32](), [resources/resource_utils.py:67-83]()

---

## Automatic Field Locking

A core feature of the override system is automatic field locking. Any field defined in the YAML configuration is implicitly protected from being overwritten by the automated validation scripts. This is enforced during the update cycle in `resources/update_resource.py`, which selectively modifies fields based on CLI flags or override inputs [resources/update_resource.py:41-47]().

**Diagram: Automatic Locking Behavior**

```mermaid
graph LR
    OVERRIDE_SET["Override field set in resource-overrides.yaml"]
    AUTO_LOCK["Field automatically locked"]
    VALIDATION_SKIP["Validation skips this field"]
    CSV_UNCHANGED["CSV value preserved"]
    
    OVERRIDE_SET --> AUTO_LOCK
    AUTO_LOCK --> VALIDATION_SKIP
    VALIDATION_SKIP --> CSV_UNCHANGED
    
    subgraph "Example_Update_Constraint"
        UPDATE_CMD["update_resource.py --id ID"]
        FIELD_MAP["FIELD_COLS check"]
        WRITE_LINE["serialize_row()"]
        
        UPDATE_CMD --> FIELD_MAP
        FIELD_MAP --> WRITE_LINE
    end
```

**Implementation Details:**
- The `update_resource.py` script identifies the row by ID [resources/update_resource.py:79-82]().
- It compares existing fields against proposed changes [resources/update_resource.py:109-113]().
- If a field is locked by an override, the validator logic (external to the update script) avoids passing that field to the setter.

**Sources:** [resources/update_resource.py:41-47](), [resources/update_resource.py:108-113](), [resources/resource_utils.py:52-56]()

---

## skip_validation Flag

The `skip_validation` flag provides the highest-precedence override mechanism. When set to `true`, the validation engine completely ignores the resource, preventing any network requests or metadata updates for that entry.

**Precedence Hierarchy:**

```mermaid
graph TD
    START["Validation starts for resource"]
    CHECK_SKIP["Check skip_validation in templates/resource-overrides.yaml"]
    CHECK_FIELD_LOCK["Check individual field locks"]
    RUN_GITHUB_API["Run GitHub API validation"]
    UPDATE_FIELDS["Update via update_resource.py"]
    SKIP_RESOURCE["Skip resource entirely"]
    
    START --> CHECK_SKIP
    CHECK_SKIP -->|"true"| SKIP_RESOURCE
    CHECK_SKIP -->|"false/absent"| CHECK_FIELD_LOCK
    CHECK_FIELD_LOCK --> RUN_GITHUB_API
    RUN_GITHUB_API --> UPDATE_FIELDS
```

**Sources:** [resources/update_resource.py:1-15](), [resources/resource_utils.py:31-31]()

---

## Supported Override Fields

The system supports a specific set of fields that can be manually controlled. In the CSV schema [resources/resource_utils.py:3-6](), these correspond to the following columns:

| Field Name | CSV Column | Purpose |
|------------|-----------|---------|
| `display_name` | `COL_DISPLAY` | Override the resource title [resources/update_resource.py:42]() |
| `link` | `COL_LINK` | Change the canonical URL [resources/update_resource.py:43]() |
| `author_name` | `COL_AUTHOR_NAME` | Override detected author [resources/update_resource.py:44]() |
| `author_link` | `COL_AUTHOR_LINK` | Override author profile link [resources/update_resource.py:45]() |
| `description` | `COL_DESCRIPTION` | Override repository description [resources/update_resource.py:46]() |
| `active` | `COL_ACTIVE` | Force resource visibility [resources/resource_utils.py:27]() |
| `stale` | `COL_STALE` | Manually mark as outdated [resources/resource_utils.py:31]() |

**Sources:** [resources/resource_utils.py:19-32](), [resources/update_resource.py:41-47]()

---

## Manual Resource Management Tools

While `resource-overrides.yaml` handles automated validation bypasses, the repository provides CLI tools to perform the manual updates that the overrides protect.

### 1. Resource Relocation
`resources/move_resource.py` allows changing a resource's category or sub-category [resources/move_resource.py:2-11](). It validates the target category against `config.yaml` to ensure the move doesn't break README generation [resources/move_resource.py:72-80]().

### 2. Field Updates
`resources/update_resource.py` performs in-place updates of content fields [resources/update_resource.py:2-10](). It uses `split_eol` and `serialize_row` to ensure that only the targeted line is changed, preventing massive git diffs or line-ending churn [resources/resource_utils.py:44-56]().

### 3. Safety Guards
- **Deduplication**: `update_resource.py` checks if a `new-link` already exists in another row before applying the change [resources/update_resource.py:94-102]().
- **Multi-line Prevention**: The system fails-closed if a CSV row spans multiple lines, preventing corruption [resources/resource_utils.py:79-80]().

**Sources:** [resources/move_resource.py:1-16](), [resources/update_resource.py:1-15](), [resources/resource_utils.py:44-56](), [resources/resource_utils.py:79-80]()

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [scripts/__init__.py](scripts/__init__.py)
- [tests/test_generate.py](tests/test_generate.py)
- [tests/test_generate_ticker_svg.py](tests/test_generate_ticker_svg.py)
- [tests/test_resources.py](tests/test_resources.py)

</details>



## Purpose and Scope

This document describes the continuous integration (CI) pipeline implemented through the `Makefile` [Makefile:11-46](). The pipeline orchestrates quality checks—including code validation, functional testing, and ticker data integrity—to ensure the reliability of the repository's automated generation systems. The CI process ensures that the CSV-first architecture remains valid and that all generated assets (READMEs and SVGs) are consistent with the source data.

---

## Pipeline Architecture

The CI pipeline consists of several independent verification and generation stages. These stages are managed by the `Makefile`, which defines the dependencies and execution order for the project's automation tasks [Makefile:11-46]().

**Diagram: CI Pipeline Components**

```mermaid
graph TB
    subgraph "Make_Automation_Interface"
        MAKE["Makefile"]
    end
    
    subgraph "Verification_Stages"
        TEST["make test"]
        GEN_CHECK["make generate"]
    end
    
    subgraph "Data_Processing_Stages"
        TICKER_DATA["make ticker-data"]
        TICKER_SVG["make ticker-svg"]
    end
    
    subgraph "Execution_Entities"
        PYTEST["pytest"]
        GEN_SCRIPT["generate_readme.py"]
        FETCH_SCRIPT["fetch_repo_ticker_data.py"]
        SVG_SCRIPT["generate_ticker_svg.py"]
    end
    
    MAKE --> TEST
    MAKE --> GEN_CHECK
    MAKE --> TICKER_DATA
    MAKE --> TICKER_SVG
    
    TEST --> PYTEST
    GEN_CHECK --> GEN_SCRIPT
    TICKER_DATA --> FETCH_SCRIPT
    TICKER_SVG --> SVG_SCRIPT
```

Sources: [Makefile:11-46](), [Makefile:31-32](), [Makefile:33-34](), [Makefile:102-108]()

---

## Python Environment Management

The pipeline relies on a virtual environment (`venv`) to ensure consistent dependency versions across different execution contexts [Makefile:13-14]().

**Dependency Resolution**
The `deps` target uses a stamp file (`venv/.deps-stamp`) to ensure that `pip install` only runs when the `requirements.txt` or `requirements-dev.txt` files are updated [Makefile:19-26](). It installs the full suite of development dependencies [Makefile:25]().

**Diagram: Dependency Lifecycle**

```mermaid
graph LR
    VENV_DIR["venv/"]
    STAMP["venv/.deps-stamp"]
    REQ_FILE["requirements-dev.txt"]
    PIP["pip install -r requirements-dev.txt"]
    
    REQ_FILE -->|triggers| PIP
    PIP -->|creates| STAMP
    STAMP -->|blocks| PIP
    VENV_DIR -->|order-only| STAMP
```

Sources: [Makefile:8-9](), [Makefile:13-14](), [Makefile:21-26]()

---

## Test Infrastructure

The `test` stage executes the project's test suite using `pytest` [Makefile:101-102](). This suite covers the critical logic for data processing, issue parsing, and asset generation.

### Resource Validation and Parsing
The pipeline validates the logic for converting GitHub Issue forms into CSV entries. `tests/test_resources.py` verifies the `parse_issue_body` function [tests/test_resources.py:59-68]() and the `validate_parsed_data` logic [tests/test_resources.py:73-104]().

**Key Validation Tests:**
*   **HTML Escaping**: Ensures that foreign fields like "Display Name" and "Description" render as text and not live HTML/XSS payloads [tests/test_resources.py:165-180]().
*   **GitHub Link Safety**: Validates that GitHub links are parsed correctly and do not contain attribute-injection payloads [tests/test_resources.py:182-201]().
*   **Duplicate Detection**: Checks that the `check_for_duplicates` function correctly identifies existing links in the CSV [tests/test_resources.py:135-145]().

### Ticker SVG Validation
The system validates the logic used to generate the repository ticker SVGs, specifically the truncation of repository names to fit within the animated display [tests/test_generate_ticker_svg.py:1-63]().

**Key Ticker Test Cases:**
*   **Truncation Logic**: Ensures long names are truncated and appended with an ellipsis (`...`), resulting in a total length of 23 characters [tests/test_generate_ticker_svg.py:27-33]().
*   **Custom Limits**: Validates that the `truncate_repo_name` function respects custom `max_length` parameters [tests/test_generate_ticker_svg.py:35-41]().

Sources: [tests/test_resources.py:59-104](), [tests/test_resources.py:165-201](), [tests/test_generate_ticker_svg.py:27-41]()

---

## Generation and Idempotency

A core requirement of the CI pipeline is that README generation must be idempotent [Makefile:5](). The `make generate` command orchestrates several sub-tasks to produce the final `README.md` and related views [Makefile:31-34]().

**Fail-Closed Behavior**
The generation process is designed to "fail closed." If a resource entry in the CSV contains a category that is missing from the configuration, `validate_categories` in `generate_readme.py` raises a `SystemExit` [tests/test_generate.py:58-71]().

**Diagram: Data Flow for Generation**

```mermaid
flowchart TD
    CSV["THE_RESOURCES_TABLE.csv"]
    CONFIG["config.yaml"]
    TEMPLATES["templates/README.template.md"]
    SCRIPT["generate_readme.py"]
    README["README.md"]
    
    CSV --> SCRIPT
    CONFIG --> SCRIPT
    TEMPLATES --> SCRIPT
    SCRIPT --> README
    
    subgraph "Validation_Check"
        CAT_CHECK["validate_categories"]
        FAIL["Abort Generation"]
    end
    
    SCRIPT --> CAT_CHECK
    CAT_CHECK -->|Invalid Category| FAIL
```

Sources: [Makefile:3-6](), [Makefile:31-34](), [tests/test_generate.py:34-52](), [tests/test_generate.py:58-71]()

---

## Ticker System Integration

The CI pipeline includes targets for refreshing the repository ticker data and regenerating the animated assets [Makefile:104-108]().

| Target | Command | Description |
|--------|---------|-------------|
| `ticker-data` | `fetch_repo_ticker_data.py` | Fetches "claude code" repository metrics from GitHub [Makefile:104-105](). |
| `ticker-svg` | `generate_ticker_svg.py` | Renders the SVG assets based on the fetched data [Makefile:107-108](). |
| `ticker` | `ticker-data` + `ticker-svg` | Full refresh cycle for ticker assets [Makefile:110](). |

The `ticker-data` command requires a `GITHUB_TOKEN` to interact with the GitHub API [Makefile:29-30]().

Sources: [Makefile:104-110]()

---

## Pre-commit Hooks

The repository uses `pre-commit` to enforce consistency before code enters the CI pipeline [Makefile:99-100](). Specifically, the `sync-issue-form` hook ensures that the `recommend-resource.yml` category dropdown is always in sync with `config.yaml` [.pre-commit-config.yaml:9-14]().

Sources: [.pre-commit-config.yaml:1-14](), [Makefile:99-100]()

---

## Cleanup and Maintenance

To ensure clean CI runs and prevent cache pollution, the `make clean` command removes temporary Python artifacts and test caches [Makefile:116-120]().

**Artifacts Removed:**
*   `__pycache__` directories [Makefile:117]().
*   Compiled Python files (`.pyc`, `.pyo`) [Makefile:118]().
*   Pytest cache (`.pytest_cache`) [Makefile:119]().
*   Mypy cache (`.mypy_cache`) [Makefile:119]().

Sources: [Makefile:116-120]()

---

# Page: Category Management

# Category Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [resources/categories.py](resources/categories.py)
- [scripts/manage_categories.py](scripts/manage_categories.py)

</details>



## Purpose and Scope

This document describes the category management system in the `awesome-claude-code` repository. Categories provide the organizational structure for all resources in the collection, grouping them into types such as Agent Skills, Workflows, Tooling, and Slash-Commands. The category system is implemented through a centralized configuration file and utilized by the generation pipeline to produce the table of contents and section headers in the README.

For detailed information about category configuration schema and fields, see [Category Configuration](#8.1). For step-by-step instructions on adding new categories, see [Adding Categories](#8.2).

---

## Category System Architecture

The category management system follows a **configuration-as-data** pattern. The single source of truth for all category definitions and their rendering order is `config.yaml` [config.yaml:1-3](). This file is consumed by `resources/categories.py` for validation [resources/categories.py:1-7]() and by the README generation scripts to build the final documentation structure.

**Diagram: Category System Data Flow**

```mermaid
graph TB
    ["config.yaml"] -- "Defines Order & Metadata" --> ["generate_readme.py"]
    ["config.yaml"] -- "Parsed by" --> ["resources/categories.py"]
    
    subgraph "Management Tools"
        ["scripts/manage_categories.py"] -- "Edits" --> ["config.yaml"]
        ["scripts/sync_issue_form.py"] -- "Reads" --> ["config.yaml"]
    end
    
    subgraph "Data Sources"
        ["THE_RESOURCES_TABLE_NEW.csv"] -- "Resource Data" --> ["generate_readme.py"]
    end
    
    subgraph "Outputs"
        ["README.md"]
        ["recommend-resource.yml"]
    end
    
    ["generate_readme.py"] --> ["README.md"]
    ["scripts/sync_issue_form.py"] --> ["recommend-resource.yml"]
```

**Sources:** [config.yaml:1-7](), [resources/categories.py:1-7](), [scripts/manage_categories.py:2-17]()

---

## Category Data Model

Categories are defined in `config.yaml` with a structured set of fields that control their display, sub-category hierarchy, and submission availability. While the full schema is detailed in [Category Configuration](#8.1), the primary fields include:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Display name; must match CSV "Category" column | `"Agent Orchestration"` |
| `prefix` | Vestigial ID prefix (grandfathered) | `"orchestration"` |
| `submittable` | If `false`, category is hidden from issue forms | `false` |
| `subcategories` | List of nested sub-sections | `[{name: "Ralph Wiggum"}]` |
| `description` | Optional blurb rendered under the heading | `"Custom agent skills..."` |

The order of items in the `categories` list determines the order of sections in the generated README [config.yaml:6-14]().

**Sources:** [config.yaml:6-22](), [resources/categories.py:19-25]()

---

## Category Integration Points

Categories integrate with multiple systems throughout the repository, ensuring that new additions are reflected in both documentation and contribution workflows.

**Diagram: Category Integration in Code Entity Space**

```mermaid
graph LR
    subgraph "Configuration Space"
        ["config.yaml"]
    end
    
    subgraph "Data Space"
        ["THE_RESOURCES_TABLE_NEW.csv"]
    end
    
    subgraph "Logic Space"
        ["resources/categories.py"]
        ["scripts/manage_categories.py"]
    end
    
    subgraph "Output Space"
        ["README.md"]
        ["recommend-resource.yml"]
    end
    
    ["config.yaml"] -- "category_names()" --> ["resources/categories.py"]
    ["resources/categories.py"] -- "Validates CSV" --> ["THE_RESOURCES_TABLE_NEW.csv"]
    ["config.yaml"] -- "sync_issue_form.py" --> ["recommend-resource.yml"]
    ["scripts/manage_categories.py"] -- "Text Splicing" --> ["config.yaml"]
    ["config.yaml"] -- "Layout Logic" --> ["README.md"]
```

**Key Integration Points:**

1. **README Generation**: The list order in `config.yaml` is the ONLY place category and sub-category order is defined [config.yaml:1-3]().
2. **Issue Form Sync**: The `recommend-resource.yml` GitHub issue form dropdown is automatically kept in sync with `config.yaml` via `scripts/sync_issue_form.py` [scripts/manage_categories.py:9-13]().
3. **CSV Validation**: `resources/categories.py` provides `category_names()` to validate that the "Category" column in the CSV matches the configuration [resources/categories.py:24-25]().
4. **Management Script**: `scripts/manage_categories.py` allows for programmatic additions and removals using targeted text splicing to preserve YAML comments [scripts/manage_categories.py:2-7]().

**Sources:** [config.yaml:1-3](), [resources/categories.py:24-25](), [scripts/manage_categories.py:2-17]()

---

## Category Lifecycle

1. **Definition**: A category is added to `config.yaml`. This can be done manually or via `scripts/manage_categories.py add` [scripts/manage_categories.py:20-21]().
2. **Syncing**: The `sync_issue_form.py` script (run in pre-commit) updates the GitHub Issue template so contributors can select the new category [scripts/manage_categories.py:20-22]().
3. **Classification**: Resources in `THE_RESOURCES_TABLE_NEW.csv` are assigned the new `Category` name.
4. **Generation**: The generation pipeline reads the updated config and CSV to produce new sections in `README.md` and the 44+ alternative view files.
5. **Removal Protection**: The `manage_categories.py` script includes a guard that prevents removing a category if it still contains active resources in the CSV [scripts/manage_categories.py:98-109]().

**Sources:** [config.yaml:20-22](), [scripts/manage_categories.py:9-17](), [scripts/manage_categories.py:98-109]()

---

# Page: Category Configuration

# Category Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [resources/categories.py](resources/categories.py)

</details>



This page documents the configuration schema of `config.yaml` and its consumption via `resources/categories.py`. This system defines the repository's taxonomy, controlling how resources are organized, validated, and rendered across the documentation suite.

## Configuration Overview

The category configuration serves as the single source of truth for the repository's structure. It is defined in `config.yaml` and provides the ordering and metadata for the generation pipeline. Unlike the previous ID-generation logic, the system now uses this file primarily for UI layout, validation of the CSV `Category` column, and automated sync of GitHub Issue templates.

### Key Components
- **`config.yaml`**: The primary configuration file defining category order, sub-categories, and submittability [config.yaml:1-22]().
- **`resources/categories.py`**: A utility module that reads `config.yaml` to provide list-based lookups for validation during resource addition or movement [resources/categories.py:1-7]().
- **`scripts/sync_issue_form.py`**: Consumes the configuration to update the category dropdown in the "Recommend a Resource" GitHub Issue form [config.yaml:20-22]().

**Sources:** [config.yaml:1-22](), [resources/categories.py:1-7]()

## Category Definition Schema

The `config.yaml` uses a nested list structure where the order of elements directly dictates the order of sections in the generated `README.md` [config.yaml:1-6]().

```mermaid
graph TD
    subgraph "config.yaml Schema"
        ROOT["Root Object"]
        CATS["categories (List)"]
        
        subgraph "Category Object"
            NAME["name: string (Required)"]
            DESC["description: string (Optional)"]
            SUBMIT["submittable: boolean (Default: true)"]
            PREFIX["prefix: string (Legacy/Vestigial)"]
            SUBS["subcategories (List)"]
        end
        
        subgraph "Sub-category Object"
            SNAME["name: string (Required)"]
            SDESC["description: string (Optional)"]
        end
    end

    ROOT --> CATS
    CATS --> NAME
    CATS --> DESC
    CATS --> SUBMIT
    CATS --> PREFIX
    CATS --> SUBS
    SUBS --> SNAME
    SUBS --> SDESC
```
**Diagram: Category Configuration Schema**

### Field Definitions

| Field | Type | Purpose | Example |
| :--- | :--- | :--- | :--- |
| `name` | `string` | The display name. Must match the `Category` column in `THE_RESOURCES_TABLE.csv` [config.yaml:7-7](). | `"Skills"` |
| `description` | `string` | Optional blurb rendered under the category's `##` heading in the README [config.yaml:8-8](). | `"Core behavioral guidelines..."` |
| `submittable` | `boolean` | If `false`, the category is omitted from the resource recommendation issue form [config.yaml:9-10](). | `false` |
| `prefix` | `string` | **Vestigial.** Previously used for ID minting. Now kept only for backward compatibility [config.yaml:24-28](). | `skill` |
| `subcategories` | `list` | Defines the order and descriptions of sub-sections (H3) [config.yaml:11-13](). | See below. |

**Sources:** [config.yaml:5-14](), [config.yaml:24-28]()

## Implementation: `resources/categories.py`

The `resources/categories.py` module acts as the interface between the raw YAML and the rest of the Python tooling. It specifically ignores vestigial fields like `prefix` to ensure modern ID generation (opaque hex) is not conflated with category metadata [resources/categories.py:3-7]().

```mermaid
graph LR
    subgraph "Natural Language / Config Space"
        YAML["config.yaml"]
    end

    subgraph "Code Entity Space"
        CAT_MOD["resources/categories.py"]
        GET_CATS["_categories()"]
        CAT_NAMES["category_names()"]
    end

    subgraph "Consumer Space"
        VAL["CSV Validation Logic"]
        GEN["generate_readme.py"]
    end

    YAML -->|Read| GET_CATS
    GET_CATS -->|Filter/Parse| CAT_MOD
    CAT_MOD --> CAT_NAMES
    CAT_NAMES -->|Allowed List| VAL
    YAML -->|Section Order| GEN
```
**Diagram: Category Data Flow and Code Entities**

### Key Functions
- **`_categories()`**: Reads `config.yaml` and returns a list of category dictionaries, filtering for valid entries that contain at least a `name` [resources/categories.py:19-21]().
- **`category_names()`**: Returns a flat list of strings representing all defined category names, used primarily for validating CSV data [resources/categories.py:24-25]().

**Sources:** [resources/categories.py:19-25]()

## Sub-category Behavior

Sub-categories provide a secondary grouping level. Their behavior in the generation pipeline is governed by two rules:
1.  **Explicit Ordering**: If a sub-category is listed in `config.yaml`, it appears in that specific order under the parent category [config.yaml:11-12]().
2.  **Implicit Grouping**: If a resource in the CSV has a `Sub-Category` value that is *not* defined in `config.yaml`, it is still rendered. These "unlisted" sub-categories are grouped alphabetically at the end of the category section [config.yaml:18-19]().

### Example Hierarchy
```yaml
  - name: "Observability & Monitoring"
    subcategories:
      - name: "Session Monitors"
      - name: "Usage & Cost"
```
In this example, "Session Monitors" will always appear before "Usage & Cost" in the README, regardless of alphabetical order [config.yaml:69-72]().

**Sources:** [config.yaml:11-19](), [config.yaml:67-72]()

## Resource ID Interaction

While `config.yaml` contains `prefix` keys (e.g., `prefix: skill`), these are no longer used for new resources. The repository has transitioned to **opaque 8-character hex IDs** generated by `resources/ids.py` [config.yaml:24-28](). The prefixes remain in the config file to prevent breaking legacy IDs already present in the CSV and to maintain uniqueness constraints during the `make add-category` workflow [config.yaml:26-28]().

**Sources:** [config.yaml:24-28](), [resources/categories.py:3-7]()

---

# Page: Adding Categories

# 8.2 Adding Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [scripts/manage_categories.py](scripts/manage_categories.py)
- [scripts/sync_issue_form.py](scripts/sync_issue_form.py)

</details>



This document describes the workflow for adding, moving, and removing categories within the Awesome Claude Code repository. While the repository uses a CSV-first architecture for resource data, the category taxonomy is managed through `config.yaml`, which drives the documentation generation pipeline and the GitHub issue submission forms.

## Overview

The category system is defined by a centralized configuration that informs the generation of `README.md`, alternative views, and the resource submission interface. The system provides a command-line utility, `scripts/manage_categories.py`, to handle these updates safely while maintaining file formatting and synchronizing downstream artifacts like GitHub Issue templates.

**Sources:** [Makefile:3-6](), [scripts/manage_categories.py:2-13]()

### Key Components

| Component | File Path | Role |
|-----------|-----------|------|
| **Config** | `config.yaml` | The single source of truth for category/sub-category ordering and metadata. |
| **CLI Tool** | `scripts/manage_categories.py` | Targeted text splicing tool to edit `config.yaml` without losing comments. |
| **Submission** | `.github/ISSUE_TEMPLATE/recommend-resource.yml` | Dropdown options for new resource recommendations, synced from config. |
| **Sync Tool** | `scripts/sync_issue_form.py` | Utility to ensure the GitHub Issue form matches the `config.yaml` taxonomy. |

**Sources:** [scripts/manage_categories.py:42-45](), [scripts/sync_issue_form.py:2-7]()

## System Architecture

### Category Integration Workflow

The following diagram illustrates how a category definition flows from `config.yaml` into the user-facing interfaces and the documentation via the `scripts/manage_categories.py` logic.

```mermaid
flowchart TD
    Config["config.yaml"]
    IssueTemplate[".github/ISSUE_TEMPLATE/recommend-resource.yml"]
    CSV["THE_RESOURCES_TABLE_NEW.csv"]
    ManageScript["scripts/manage_categories.py"]
    SyncScript["scripts/sync_issue_form.py"]
    
    subgraph "Documentation Generation"
        GenScript["generate_readme.py"]
        README["README.md"]
    end
    
    ManageScript -->|Edits| Config
    ManageScript -->|Calls| SyncScript
    SyncScript -->|Updates Dropdown| IssueTemplate
    
    Config -->|Provides Taxonomy| GenScript
    CSV -->|Provides Data| GenScript
    GenScript --> README
```

**Sources:** [scripts/manage_categories.py:9-17](), [scripts/sync_issue_form.py:38-56](), [Makefile:31-34]()

## Step-by-Step Guide

### 1. Adding a Category via CLI
The recommended method for adding a category is using the `make add-category` command. This ensures the `config.yaml` is updated, the issue form is synced, and the README is regenerated in one atomic operation.

```bash
# Add a top-level category
make add-category CATEGORY="Testing & QA" PREFIX="testing" ORDER=5

# Add a sub-category to an existing category
make add-category CATEGORY="Skills" SUB_CATEGORY="Debugging"
```

**Implementation Details:**
- `CATEGORY`: The display name of the category.
- `PREFIX`: Used for anchor links (e.g., `#testing`). If omitted, `scripts/manage_categories.py` derives one using `slugify_prefix()` [scripts/manage_categories.py:68-71]().
- `ORDER`: The 1-based position in the list. If omitted, it appends to the end [scripts/manage_categories.py:26-28]().

**Sources:** [Makefile:43-46](), [scripts/manage_categories.py:20-21]()

### 2. Moving or Removing Categories
The system allows for reordering or safe deletion of categories.

- **Move**: `make move-category CATEGORY="Meta-Skills" ORDER=1` updates the position in `config.yaml` [Makefile:48-51]().
- **Remove**: `make remove-category CATEGORY="Legacy"` will fail if the category contains active resources in the CSV, unless `FORCE=1` is passed [Makefile:53-56]().

**Sources:** [scripts/manage_categories.py:98-109](), [Makefile:53-56]()

### 3. Automatic Issue Form Synchronization
Whenever `manage_categories.py` runs, it automatically invokes logic to update the `options` block in `.github/ISSUE_TEMPLATE/recommend-resource.yml`. It only includes categories marked as `submittable: true` in the config [scripts/manage_categories.py:9-13]().

**Sources:** [scripts/sync_issue_form.py:38-41](), [scripts/manage_categories.py:45]()

## Data Flow and Logic

### Logic: Text Splicing vs. YAML Parsing
`scripts/manage_categories.py` does not use standard YAML dumping to save changes. Instead, it uses regex-based line classification to perform "targeted text splicing" [scripts/manage_categories.py:4-7](). This preserves manual formatting and header comments in `config.yaml`.

Key regex patterns used for navigation:
- `CAT_ITEM_RE`: Identifies top-level category items (indented 2 spaces) [scripts/manage_categories.py:53]().
- `SUB_ITEM_RE`: Identifies sub-category items (indented 6 spaces) [scripts/manage_categories.py:56]().

### Mapping Natural Language to Code Entities

The following diagram bridges the user-facing category names to the internal code structures that process them.

```mermaid
flowchart LR
    UserCmd["'make add-category'"]
    ManagePy["scripts/manage_categories.py"]
    ConfigYAML["config.yaml"]
    CSV["THE_RESOURCES_TABLE_NEW.csv"]
    SyncPy["scripts/sync_issue_form.py"]
    
    UserCmd -->|Invokes| ManagePy
    ManagePy -->|func: insert_category| ConfigYAML
    ManagePy -->|func: active_resource_count| CSV
    ManagePy -->|func: render_form| SyncPy
```

**Sources:** [scripts/manage_categories.py:98-109](), [scripts/manage_categories.py:177](), [scripts/sync_issue_form.py:41]()

## Validation and QA

Before committing a new category, the CI pipeline ensures consistency:
1. **Sync Check**: `scripts/sync_issue_form.py --check` verifies the issue template hasn't drifted from `config.yaml` [scripts/sync_issue_form.py:28-32]().
2. **Generation Integrity**: `make readme` ensures that all resources in the CSV map to a valid category in the newly edited config [Makefile:33-34]().

**Sources:** [Makefile:3-6](), [scripts/sync_issue_form.py:9-10]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [generate_readme.py](generate_readme.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [scripts/__init__.py](scripts/__init__.py)

</details>



This page provides an overview of the development environment setup, tooling, and testing infrastructure for the `awesome-claude-code` repository. The environment is designed around Python 3 with a focus on idempotent generation, automated testing, and a robust `Makefile` command system.

The repository follows a structured approach to local development:
- **[Setup and Installation](#9.1)**: Environment configuration, dependency management, and virtual environment setup.
- **[Testing Infrastructure](#9.2)**: Test suite architecture, coverage reporting, and regeneration testing.
- **[Makefile Commands Reference](#9.3)**: Comprehensive reference of all `make` targets for resource management and validation.
- **[Development Artifacts](#9.4)**: Documentation of `.gitignore` patterns and temporary files.

## Development Stack Overview

The repository uses a Python-based development stack with standard tooling for data processing and testing.

### Technology Stack

**Python Environment and Dependencies**

```mermaid
graph TB
    subgraph "Core Dependencies"
        PYYAML["PyYAML"]
        REQUESTS["requests"]
    end
    
    subgraph "Development Tools"
        PYTEST["pytest"]
        PYTEST_COV["pytest-cov"]
        RUFF["ruff"]
        MYPY["mypy"]
        PRECOMMIT["pre-commit"]
    end
    
    subgraph "Python Environment"
        PYTHON3["Python 3"]
        VENV["venv/"]
        STAMP["venv/.deps-stamp"]
    end
    
    subgraph "Automation"
        MAKE["Makefile"]
    end
    
    PYTHON3 --> VENV
    VENV --> PYYAML
    VENV --> REQUESTS
    VENV --> PYTEST
    VENV --> RUFF
    VENV --> MYPY
    VENV --> STAMP
    
    MAKE -- "manages" --> VENV
    MAKE -- "triggers" --> PYTEST
```

**Sources:** [Makefile:8-10](), [Makefile:24-26](), [requirements.txt:3-4](), [requirements-dev.txt:6-12]()

### Key Development Tools

| Tool | Purpose |
|------|---------|
| **Python** | Primary runtime environment [Makefile:8]() |
| **PyYAML** | Parsing `config.yaml` and resource metadata [requirements.txt:3]() |
| **requests** | Fetching GitHub repository metrics for the ticker [requirements.txt:4]() |
| **pytest** | Test framework for validating generation logic [requirements-dev.txt:6]() |
| **ruff** | Fast Python linting and formatting [requirements-dev.txt:8]() |
| **mypy** | Static type checking for the codebase [requirements-dev.txt:9]() |
| **Makefile** | Orchestrates installation, generation, and testing [Makefile:1-100]() |

## Code Quality and Environment

### Virtual Environment Management
The project uses a standard Python `venv` located at `venv/` [Makefile:13-14](). The `Makefile` uses a stamp file `venv/.deps-stamp` to track dependency installation status, ensuring `pip install` only runs when the requirements files change [Makefile:21-26]().

**Sources:** [Makefile:8-10](), [Makefile:13-14](), [Makefile:24-27]()

### Pre-commit Hooks
The project employs `pre-commit` to ensure data consistency. A primary hook is `sync-issue-form`, which ensures the `recommend-resource.yml` GitHub issue template stays in sync with `config.yaml` categories [pre-commit-config.yaml:9-14]().

**Sources:** [.pre-commit-config.yaml:1-14]()

## Testing Infrastructure Overview

### Test Suite Structure

**Regeneration and Data Fetching Tests**

```mermaid
graph TB
    subgraph "Test Entry Point"
        MAKE_TEST["make test"]
    end
    
    subgraph "Test Modules"
        T_RESOURCES["tests/test_resources.py"]
        T_GENERATE["tests/test_generate.py"]
        T_FETCH["tests/test_fetch_repo_ticker_data.py"]
        T_SVG["tests/test_generate_ticker_svg.py"]
    end
    
    subgraph "Execution Engine"
        PYTEST_EXEC["pytest"]
    end
    
    MAKE_TEST --> PYTEST_EXEC
    PYTEST_EXEC --> T_RESOURCES
    PYTEST_EXEC --> T_GENERATE
    PYTEST_EXEC --> T_FETCH
    PYTEST_EXEC --> T_SVG
```

**Sources:** [Makefile:11](), [requirements-dev.txt:6]()

### Core Testing Capabilities
The environment supports unit tests to ensure the stability of the generation pipeline.

- **Unit Testing**: Managed via `make test` which executes the `pytest` suite [Makefile:11]().
- **Generation Determinism**: `generate_readme.py` is designed to be idempotent; re-running it yields a byte-identical `README.md` [generate_readme.py:9-11]().
- **Fail-Closed Logic**: The generation script aborts if an active CSV entry references a category not defined in `config.yaml` [generate_readme.py:12-13](), [generate_readme.py:103-121]().

For details, see [Testing Infrastructure](#9.2).

## Makefile Command System

The `Makefile` serves as the central entry point for all development tasks. It defines the `PYTHON` path to the virtual environment to ensure consistency across different developer machines [Makefile:8]().

### Command Categories

| Category | Key Commands | Purpose |
|----------|--------------|---------|
| **Setup** | `make venv`, `make deps` | Initialize environment and install dependencies [Makefile:13-27]() |
| **Generation** | `make generate`, `make readme` | Render README.md and sync forms [Makefile:31-34]() |
| **Category Management** | `make add-category`, `make move-category` | Modify `config.yaml` structure [Makefile:43-56]() |
| **Resource Management** | `make add-resource`, `make update-resource` | Modify `THE_RESOURCES_TABLE_NEW.csv` [Makefile:64-87]() |
| **Validation** | `make test` | Run the full pytest suite [Makefile:11]() |

For details, see [Makefile Commands Reference](#9.3).

## Development Artifacts and Ignored Files

### Artifact Management

The environment produces several generated files that are either committed as assets or ignored as temporary build artifacts.

**Generated Assets (Tracked)**
- `README.md`: The primary repository entry point [generate_readme.py:33]().
- `assets/repo-ticker.svg`: Animated metrics display [generate_readme.py:43]().
- `assets/recently-added.svg`: New resource carousel [generate_readme.py:47]().

**Excluded Artifacts (Ignored)**
- **Python Caches**: `__pycache__/` and `.pytest_cache/`.
- **Environments**: The `venv/` directory [Makefile:13-14]().
- **Dependency Stamps**: `venv/.deps-stamp` [Makefile:9]().

For details, see [Development Artifacts](#9.4).

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [generate_readme.py](generate_readme.py)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)

</details>



This document covers the prerequisites, virtual environment setup, and dependency installation required to develop and maintain the **awesome-claude-code** repository. For information about available development commands, see [9.3. Makefile Commands Reference](). For testing infrastructure, see [9.2. Testing Infrastructure]().

---

## Purpose and Scope

This page documents the initial setup process for contributors and maintainers who want to run generation scripts, validation tools, or tests locally. It covers:

- Python version requirements and system dependencies.
- Virtual environment creation using `venv`.
- The `make deps` command and dependency management logic.
- Verification steps to ensure a functional local environment.

---

## Prerequisites

The repository requires **Python 3** and standard build tools. The automation logic is driven by a `Makefile` which orchestrates Python scripts located in the root and `resources/` directories.

| Tool | Purpose | Required |
|------|---------|----------|
| **Python 3** | Core runtime for generation and validation scripts | Yes |
| **pip** | Python package installer | Yes |
| **make** | Command orchestration and workflow automation | Yes |
| **git** | Version control and repository management | Yes |

**Sources:** [Makefile:1-15](), [generate_readme.py:23]()

---

## Virtual Environment Architecture

The repository uses a standard Python virtual environment located at `venv/` in the repository root [Makefile:8](). The `Makefile` defines a `PYTHON` variable that points to the interpreter within this environment to ensure all scripts run with the correct dependencies [Makefile:8]().

**Diagram: Python Resolution and Dependency Logic**

```mermaid
flowchart TD
    "User"["User runs 'make deps'"]
    "VenvCheck"["venv target: python3 -m venv venv"]
    "DepsStamp"["DEPS_STAMP: venv/.deps-stamp"]
    "PipInstall"["pip install -r requirements-dev.txt"]
    "PythonExec"["PYTHON variable: venv/bin/python"]
    
    "User" --> "VenvCheck"
    "VenvCheck" --> "DepsStamp"
    "DepsStamp" --> "PipInstall"
    "PipInstall" --> "PythonExec"
    "PythonExec" --> "ScriptRun"["generate_readme.py / scripts/manage_categories.py"]
```

**Sources:** [Makefile:8-15](), [Makefile:24-26]()

This architecture enables:
- **Isolation**: Uses `venv/` to avoid polluting system packages.
- **Idempotency**: The `DEPS_STAMP` mechanism ensures `pip install` runs only when `requirements.txt` or `requirements-dev.txt` are modified [Makefile:24-26]().
- **Safety**: The `venv/` directory is explicitly ignored by version control [.gitignore:31-32]().

---

## Installation Steps

### Step 1: Clone the Repository

```bash
git clone https://github.com/hesreallyhim/awesome-claude-code.git
cd awesome-claude-code
```

### Step 2: Initialize Virtual Environment

The `Makefile` provides a target to initialize the virtual environment [Makefile:13-14]():

```bash
make venv
```

### Step 3: Install Dependencies

Run the `make deps` command to install all required packages [Makefile:19]():

```bash
make deps
```

This installs dependencies from two files:
1. `requirements.txt`: Core runtime dependencies (`PyYAML`, `requests`) [requirements.txt:3-4]().
2. `requirements-dev.txt`: Development and testing tools (`pytest`, `ruff`, `mypy`, `pre-commit`) [requirements-dev.txt:6-12]().

**Sources:** [Makefile:24-26](), [requirements.txt:1-4](), [requirements-dev.txt:1-12]()

---

## Dependency Mapping

The project maps specific Python libraries to core system functionalities.

**Diagram: Natural Language Space to Code Entity Space (Dependencies)**

```mermaid
graph LR
    subgraph "External Packages"
        "PyYAML"["PyYAML (requirements.txt)"]
        "requests"["requests (requirements.txt)"]
        "pytest"["pytest (requirements-dev.txt)"]
    end

    subgraph "Code Entities"
        "gen_readme"["generate_readme.py"]
        "cat_mgmt"["scripts/manage_categories.py"]
        "ticker_fetch"["ticker/fetch_repo_ticker_data.py"]
        "test_suite"["tests/test_resources.py"]
    end

    "PyYAML" -- "Parses config.yaml" --> "gen_readme"
    "PyYAML" -- "Updates config.yaml" --> "cat_mgmt"
    "requests" -- "Fetches GitHub API" --> "ticker_fetch"
    "pytest" -- "Executes" --> "test_suite"
```

**Sources:** [generate_readme.py:27](), [Makefile:25](), [requirements.txt:3-4](), [requirements-dev.txt:6]()

| Dependency | Scope | Primary Use Case |
|------------|-------|------------------|
| `PyYAML` | Runtime | Loading `config.yaml` for category metadata and `README.template.md` tokens [generate_readme.py:27](). |
| `requests` | Runtime | Used in the ticker system to fetch real-time repository metrics from GitHub [requirements.txt:4](). |
| `pytest` | Dev | Base framework for the automated validation and generation tests [requirements-dev.txt:6](). |
| `ruff` | Dev | Linting and code formatting enforcement [requirements-dev.txt:8](). |

---

## Verification and Quality Assurance

After installation, verify the environment using the following commands:

### 1. Generation Check
Run `make generate` to ensure the pipeline can process `THE_RESOURCES_TABLE_NEW.csv` and `config.yaml` [Makefile:31-34]().

### 2. Linting and Formatting
Run `ruff` to verify the codebase adheres to style guidelines:
```bash
venv/bin/python -m ruff check .
```

### 3. Static Type Checking
Run `mypy` to verify type hints across the repository scripts:
```bash
venv/bin/python -m mypy .
```

**Sources:** [Makefile:31-34](), [requirements-dev.txt:8-9]()

---

## Cleanup

To remove Python caches, temporary build artifacts, and local logs, use the `clean` target:

```bash
make clean
```

This removes `__pycache__`, `.pytest_cache`, and various build outputs defined in the `.gitignore` [.gitignore:10-15](), [.gitignore:43-54]().

**Sources:** [Makefile:11](), [.gitignore:10-54]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_badge_notification.py](tests/test_badge_notification.py)
- [tests/test_generate.py](tests/test_generate.py)
- [tests/test_generate_ticker_svg.py](tests/test_generate_ticker_svg.py)
- [tests/test_manage_categories.py](tests/test_manage_categories.py)
- [tests/test_resources.py](tests/test_resources.py)

</details>



## Purpose and Scope

This document describes the automated testing infrastructure for the Awesome Claude Code repository. The test suite focuses on verifying the documentation generation pipeline, ensuring generation determinism, and validating data processing logic for both the resource list and the repository ticker system.

The infrastructure utilizes `pytest` for unit and integration testing. It ensures that transformations from the CSV source of truth to Markdown and SVG assets remain stable and predictable.

**Sources:** [Makefile:31-33](), [tests/test_generate_ticker_svg.py:1-11]()

---

## Test Suite Architecture

### Test Organization

The repository's test infrastructure is organized into functional unit tests that cover the core Python modules responsible for data fetching, resource management, and asset generation.

```mermaid
graph TB
    subgraph "Test Suite Structure"
        TEST_GEN["tests/test_generate.py<br/>README generation logic"]
        TEST_RES["tests/test_resources.py<br/>CSV & Resource validation"]
        TEST_CAT["tests/test_manage_categories.py<br/>Category config management"]
        TEST_TICKER_SVG["tests/test_generate_ticker_svg.py<br/>SVG rendering logic"]
        TEST_BADGE["tests/test_badge_notification.py<br/>PR notification logic"]
    end
    
    subgraph "Core Components Under Test"
        GEN_README["generate_readme.py"]
        RES_UTILS["resources/resource_utils.py"]
        MC_SCRIPT["scripts/manage_categories.py"]
        GEN_SVG["ticker/generate_ticker_svg.py"]
    end
    
    TEST_GEN --> GEN_README
    TEST_RES --> RES_UTILS
    TEST_CAT --> MC_SCRIPT
    TEST_TICKER_SVG --> GEN_SVG
```

**Sources:** [Makefile:31-33](), [tests/test_generate_ticker_svg.py:10-11](), [tests/test_resources.py:15-19](), [tests/test_manage_categories.py:23-23]()

---

## Resource and CSV Validation

`tests/test_resources.py` verifies the pipeline that converts GitHub issue submissions into CSV entries. It ensures that data is parsed, validated, and safely appended to the system's storage.

### Security and XSS Prevention
A critical part of the testing infrastructure is verifying that user-submitted data (like display names or descriptions) is properly escaped before being rendered in the README. The `test_format_entry_escapes_html_in_text_fields` function ensures that `<script>` and `<img>` tags are neutralized [tests/test_resources.py:165-180](). Additionally, `test_parse_github_rejects_crafted_link_no_badge` prevents attribute injection in GitHub badge links [tests/test_resources.py:182-196]().

### Validation Rules
The suite enforces several constraints on new resources:
* **Required Fields:** Missing `author_link` or other mandatory fields trigger a failure [tests/test_resources.py:78-83]().
* **HTTPS Enforcement:** Only `https://` links are accepted [tests/test_resources.py:92-97]().
* **Duplicate Detection:** Checks if a link already exists in the CSV to prevent redundancy [tests/test_resources.py:135-145]().

**Sources:** [tests/test_resources.py:59-103](), [tests/test_resources.py:165-203]()

---

## Category Management Testing

`tests/test_manage_categories.py` validates the logic in `scripts/manage_categories.py` which performs text-based splices on `config.yaml` to maintain the header comments [tests/test_manage_categories.py:1-10]().

* **Ordering:** Tests ensure that categories can be inserted at specific 1-based positions or appended [tests/test_manage_categories.py:63-80]().
* **Subcategories:** Verifies that subcategories are correctly nested and that removing the last subcategory also removes the parent key [tests/test_manage_categories.py:148-180]().
* **Form Sync:** Ensures that only "submittable" categories appear in the GitHub issue form dropdown [tests/test_manage_categories.py:216-220]().

**Sources:** [tests/test_manage_categories.py:25-222]()

---

## Regression Testing: Determinism Cycle

The `make generate` command is designed to be idempotent. Testing ensures that re-running the generation pipeline yields a byte-identical `README.md` if the underlying data has not changed.

### The Regeneration Cycle

1. **Environment Setup:** The `deps` target ensures `pytest`, `pyyaml`, and `requests` are installed in the virtual environment. [Makefile:19-26]()
2. **Execution:** The `make test` command invokes `pytest -q`. [Makefile:31-32]()
3. **Verification:** `test_render_is_idempotent_with_constant_csv` confirms that multiple calls to `render_readme` produce identical output [tests/test_generate.py:34-40](). `test_unknown_active_category_fails_closed` ensures the system exits if an invalid category is detected in the CSV [tests/test_generate.py:58-71]().

**Sources:** [Makefile:1-33](), [tests/test_generate.py:34-71]()

---

## Unit Testing: Ticker System

The ticker system includes specialized tests to ensure that repository metadata is correctly formatted before being rendered into the animated SVG assets.

### Repo Name Truncation logic

A critical component of the ticker's visual consistency is the `truncate_repo_name` function in `ticker/generate_ticker_svg.py`. This is tested extensively in `tests/test_generate_ticker_svg.py` to ensure long repository names do not break the SVG layout.

| Test Function | Behavior Verified |
|---------------|-------------------|
| `test_truncate_repo_name_short` | Names under the limit are returned unchanged. |
| `test_truncate_repo_name_exactly_20` | Names exactly at the 20-character limit are not truncated. |
| `test_truncate_repo_name_long` | Names exceeding the limit are truncated and appended with `...`. |
| `test_truncate_repo_name_custom_length` | Verifies the `max_length` parameter is respected. |

**Sources:** [tests/test_generate_ticker_svg.py:13-63](), [ticker/generate_ticker_svg.py:10-11]()

---

## Makefile Test Interface

The `Makefile` provides a standardized interface for all testing and quality assurance activities:

| Command | Action |
|---------|--------|
| `make deps` | Installs `pytest` and other dependencies into `venv/`. |
| `make test` | Runs the full `pytest` suite across all `tests/test_*.py` files. |
| `make generate` | Runs the generation script; success implies data integrity. |
| `make ci` | Runs `format-check`, `mypy`, `test`, and `docs-tree-check` for full validation. |

**Sources:** [Makefile:19-46](), [Makefile:54-55]()

---

## Data Flow: From Source to Verified Asset

The following diagram illustrates how testing sits at the end of the data pipeline to ensure quality across both the documentation and the ticker assets:

```mermaid
graph TD
    CSV["THE_RESOURCES_TABLE.csv"]
    CONFIG["config.yaml"]
    TICKER_CSV["data/repo-ticker.csv"]
    
    GEN_README["generate_readme.py"]
    GEN_SVG["ticker/generate_ticker_svg.py"]
    MC_SCRIPT["scripts/manage_categories.py"]
    
    CSV --> GEN_README
    CONFIG --> GEN_README
    CONFIG --> MC_SCRIPT
    TICKER_CSV --> GEN_SVG
    
    subgraph "Validation & Testing"
        TEST_RES["test_resources.py"]
        TEST_GEN["test_generate.py"]
        TEST_SVG["test_generate_ticker_svg.py"]
        TEST_CAT["test_manage_categories.py"]
    end
    
    GEN_README -.->|Logic Check| TEST_GEN
    GEN_SVG -.->|Truncation Check| TEST_SVG
    CSV -.->|Schema Check| TEST_RES
    MC_SCRIPT -.->|YAML Integrity| TEST_CAT
    
    TEST_GEN -->|PASS/FAIL| RESULT["Test Result"]
    TEST_SVG -->|PASS/FAIL| RESULT
    TEST_RES -->|PASS/FAIL| RESULT
    TEST_CAT -->|PASS/FAIL| RESULT
```

**Sources:** [Makefile:3-6](), [Makefile:31-33](), [tests/test_generate_ticker_svg.py:10-63](), [tests/test_manage_categories.py:23-23]()

---

# Page: Makefile Commands Reference

# Makefile Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)

</details>



This document provides a comprehensive reference for all commands available in the repository's Makefile. It covers development, testing, validation, generation, and resource management operations.

The Makefile serves as the primary orchestration layer for all repository operations. It manages a Python virtual environment and provides an idempotent documentation generation pipeline that transforms CSV data into the final `README.md` and associated assets.

## Overview

The Makefile implements a dependency-based workflow where the virtual environment (`venv`) and its dependencies (`deps`) are automatically managed via stamp files [Makefile:9-26]().

### Dependency Management Strategy

```mermaid
graph TD
    "Makefile" -->|"defines deps"| STAMP[".deps-stamp"]
    STAMP -->|"depends on"| VENV["venv directory"]
    VENV -->|"created by"| PY_VENV["python3 -m venv"]
    STAMP -->|"triggers"| PIP_INSTALL["pip install -r requirements-dev.txt"]
    
    subgraph "Execution Context"
        PYTHON["PYTHON variable"]
        PYTHON_PATH["venv/bin/python"]
    end
    
    PYTHON_PATH -.->|"used by"| PIP_INSTALL
```

**Purpose**: Ensures a consistent execution environment for all scripts while minimizing redundant `pip install` operations through the use of `$(DEPS_STAMP)` [Makefile:9-26]().

Sources: [Makefile:8-26]()

## Command Categories

The Makefile organizes commands into functional groups, focusing on the core "CSV-to-README" transformation, resource lifecycle management, and data fetching.

### Command Organization Diagram

```mermaid
graph TB
    subgraph "Core Generation"
        GENERATE["make generate"]
        README["make readme"]
        RECENT["make recently-added"]
    end
    
    subgraph "Resource Management"
        ADD_RES["make add-resource"]
        MOVE_RES["make move-resource"]
        UPDATE_RES["make update-resource"]
        SUBMIT_RES["make submit-resource"]
    end
    
    subgraph "Category Management"
        ADD_CAT["make add-category"]
        MOVE_CAT["make move-category"]
        REM_CAT["make remove-category"]
    end

    subgraph "Ticker & Data"
        TICKER["make ticker"]
        TICKER_DATA["make ticker-data"]
        TICKER_SVG["make ticker-svg"]
    end
    
    GENERATE --> README
    GENERATE --> RECENT
    ADD_RES --> GENERATE
    MOVE_RES --> GENERATE
    UPDATE_RES --> GENERATE
```

**Purpose**: Visual overview of available commands and their operational relationships.

Sources: [Makefile:11-123]()

## Core Generation Commands

These commands handle the transformation of `THE_RESOURCES_TABLE.csv` and configuration files into the final documentation.

### make generate
Full local regeneration of every artifact derived from `config.yaml` or the CSV. It is a composite command that runs `sync-form`, `recently-added`, and `readme` [Makefile:31]().

### make readme
Renders `README.md` from the CSV source of truth and templates.
- **Execution**: `$(PYTHON) generate_readme.py` [Makefile:34]().
- **Behavior**: Idempotent and fail-closed if categories are missing [Makefile:3-6]().

### make recently-added
Updates the `recently-added.csv` file which tracks the newest additions to the ecosystem.
- **Execution**: `$(PYTHON) resources/recently_added.py` [Makefile:114]().

Sources: [Makefile:3-6](), [Makefile:31-34](), [Makefile:113-114]()

## Resource Management Commands

These commands provide a CLI interface for modifying the `THE_RESOURCES_TABLE.csv` file with validation.

### make add-resource
Adds a new entry to the CSV.
- **Arguments**: `DISPLAY_NAME`, `CATEGORY`, `LINK` (Required); `AUTHOR`, `AUTHOR_LINK`, `SUBCATEGORY`, `DESCRIPTION` (Optional) [Makefile:64-65]().
- **Implementation**: `resources/add_resource.py` [Makefile:66]().

### make move-resource
Changes a resource's Category or Sub-Category in place.
- **Arguments**: `ID` or `LINK` (Identifier); `CATEGORY` (New Category) [Makefile:74-75]().
- **Implementation**: `resources/move_resource.py` [Makefile:76]().

### make update-resource
Edits a resource's fields (link, name, author, description) without changing its category.
- **Arguments**: `ID` or `LINK`; `NEW_LINK`, `DISPLAY_NAME`, `AUTHOR`, etc. [Makefile:84-85]().
- **Implementation**: `resources/update_resource.py` [Makefile:86]().

### make submit-resource
Opens a resource-submission Issue on GitHub via the `gh` CLI. This triggers the `validate-new-issue.yml` workflow [Makefile:89-92]().
- **Implementation**: `resources/parse_issue_form.py` [Makefile:96]().

Sources: [Makefile:64-96]()

## Category Management Commands

Commands for modifying the `categories.yaml` configuration which defines the repository structure.

| Command | Required Arguments | Implementation |
| :--- | :--- | :--- |
| `make add-category` | `CATEGORY` | `scripts/manage_categories.py add` [Makefile:43-45]() |
| `make move-category` | `CATEGORY`, `ORDER` | `scripts/manage_categories.py move` [Makefile:48-50]() |
| `make remove-category` | `CATEGORY` | `scripts/manage_categories.py remove` [Makefile:53-55]() |

Sources: [Makefile:43-56]()

## Ticker and Metrics Management

Commands for fetching external metrics and generating the animated repository ticker.

### make ticker-data
Fetches GitHub repository data for projects listed in the ticker configuration.
- **Execution**: `$(PYTHON) ticker/fetch_repo_ticker_data.py` [Makefile:117-118]().
- **Requirements**: Requires `GITHUB_TOKEN` environment variable [Makefile:30]().

### make ticker-svg
Renders the three themed animated ticker SVGs (Dark, Light, Awesome).
- **Execution**: `$(PYTHON) ticker/generate_ticker_svg.py` [Makefile:120-121]().

### make ticker
A composite command to refresh data and regenerate SVGs [Makefile:123]().

Sources: [Makefile:117-123]()

## Development and QA

### make test
Runs the project test suite using `pytest`.
- **Execution**: `$(PYTHON) -m pytest` [Makefile:107-108]().

### make ci
The Continuous Integration entry point. It runs formatting checks, type checking (`mypy`), and the full test suite [Makefile:103-105]().

### make clean
Prunes the environment of temporary files, `__pycache__`, and test caches.
- **Behavior**: Carefully avoids deleting the `venv` or `.git` directories [Makefile:123]().

Sources: [Makefile:103-123]()

## Command Reference Summary

| Command | Purpose | Key Code Entity |
| :--- | :--- | :--- |
| `make generate` | Full Documentation Rebuild | `generate_readme.py` [Makefile:31]() |
| `make add-resource` | Append new resource to CSV | `resources/add_resource.py` [Makefile:66]() |
| `make add-category` | Modify `categories.yaml` | `scripts/manage_categories.py` [Makefile:45]() |
| `make ticker` | Refresh GitHub Metrics SVGs | `ticker/generate_ticker_svg.py` [Makefile:123]() |
| `make ci` | Run full validation suite | `pytest`, `mypy` [Makefile:105]() |
| `make submit-resource` | Create GitHub Issue via CLI | `resources/parse_issue_form.py` [Makefile:96]() |

Sources: [Makefile:11-123]()

---

# Page: Development Artifacts

# Development Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/__init__.py](scripts/__init__.py)

</details>



This page documents temporary files, cache directories, and generated artifacts that are produced during development but should not be committed to the repository. It explains the `.gitignore` patterns, cleanup commands, and artifact lifecycle within the `awesome-claude-code` ecosystem.

## Overview

Development artifacts fall into several main categories: **Python caches**, **testing artifacts**, **IDE/editor files**, **build outputs**, and **environment files**. The repository uses a comprehensive `.gitignore` to prevent these from being committed, and provides a `make clean` command for manual cleanup of runtime data.

**Sources:** [.gitignore:1-141](), [Makefile:42-46]()

---

## Artifact Categories

The following table categorizes all ignored development artifacts based on the repository's configuration:

| Category | Patterns | Purpose | Cleanup Command |
|----------|----------|---------|-----------------|
| **Python Caches** | `__pycache__/`, `*.py[cod]`, `*$py.class` | Compiled bytecode and runtime caches | `make clean` |
| **Testing Artifacts** | `.pytest_cache/`, `.coverage`, `coverage.xml`, `htmlcov/` | Test execution state and coverage reports | `make clean` |
| **Build Outputs** | `build/`, `dist/`, `*.egg-info/`, `out/` | Python package distribution and build files | `make clean` |
| **IDE Files** | `.vscode/`, `.idea/`, `*.swp`, `.DS_Store` | Editor configurations and OS metadata | Manual / OS-level |
| **Environment** | `venv/`, `.env`, `.env.local` | Virtual environments and local secrets | `make clean` (partial) |
| **Dependency** | `node_modules/`, `.pnpm-store/` | Frontend/JS dependencies (if used) | Manual |
| **Internal/Temp** | `INTERNAL`, `__INTERNAL__`, `.rqs-tmp/` | Local workspace and transient data | `make clean` |

**Sources:** [.gitignore:1-141](), [Makefile:42-46]()

---

## Artifact Lifecycle Diagram

This diagram bridges the "Natural Language Space" of developer actions to the "Code Entity Space" of the files and directories created or removed.

**Diagram: Development Artifact Flow**

```mermaid
graph TB
    subgraph "Developer Actions"
        ACTION_RUN["python3 execution"]
        ACTION_TEST["make test / pytest"]
        ACTION_DEPS["make deps / pip install"]
        ACTION_TICKER["make ticker-data"]
    end
    
    subgraph "Generated Entities"
        PYCACHE["__pycache__/"]
        PYC["*.pyc"]
        PYTEST_CACHE[".pytest_cache/"]
        COVERAGE[".coverage"]
        VENV["venv/"]
        DEPS_STAMP["venv/.deps-stamp"]
    end
    
    subgraph "Cleanup Mechanism"
        CLEAN["make clean"]
    end
    
    ACTION_RUN --> PYCACHE
    ACTION_RUN --> PYC
    ACTION_TEST --> PYTEST_CACHE
    ACTION_TEST --> COVERAGE
    ACTION_DEPS --> VENV
    ACTION_DEPS --> DEPS_STAMP
    
    CLEAN -- "find -exec rm" --> PYCACHE
    CLEAN -- "find -exec rm" --> PYC
    CLEAN -- "rm -rf" --> PYTEST_CACHE
    CLEAN -- "rm -rf" --> MYPY_CACHE[".mypy_cache"]
```

**Sources:** [Makefile:8-9](), [Makefile:24-26](), [Makefile:42-46](), [.gitignore:10-12](), [.gitignore:45-52]()

---

## Python Cache and Runtime Data

### `__pycache__/` and `.pyc`
Python generates compiled bytecode to speed up module loading. These are found recursively throughout the project structure. The `scripts/__init__.py` file facilitates this by making the `scripts` directory an explicit package, which helps tools like `mypy` and `pytest` resolve modules correctly while generating these caches [scripts/__init__.py:1-2]().

*   **Generation:** Any execution of `generate_readme.py`, `ticker/fetch_repo_ticker_data.py`, or `pytest`.
*   **Cleanup:** The `make clean` command uses `find . -name '__pycache__' -type d -exec rm -rf {} +` to purge these without touching tracked files [Makefile:43]().

### `.pytest_cache/`
Created by the `pytest` framework to store information about the last test run, such as failing tests for the `--lf` (last-failed) flag.

*   **Generation:** Triggered by `make test` [Makefile:31-32]().
*   **Cleanup:** Explicitly removed by `make clean` [Makefile:45]().

**Sources:** [.gitignore:10-12](), [Makefile:42-46](), [scripts/__init__.py:1-2]()

---

## Environment and Dependency Artifacts

### `venv/` (Virtual Environment)
The repository uses a local `venv` directory to isolate Python dependencies. This environment is crucial for running local hooks like `sync-issue-form`, which relies on `venv/bin/python` to execute `scripts/sync_issue_form.py` [.pre-commit-config.yaml:9-14]().

*   **Logic:** The `Makefile` defines `PYTHON := venv/bin/python` [Makefile:8]().
*   **Stamp File:** A specific artifact `venv/.deps-stamp` is used to track when dependencies were last installed. `pip install` only runs if this stamp is missing or older than the `Makefile` [Makefile:24-26]().
*   **Exclusion:** `venv/` is explicitly ignored to ensure the environment is recreated per-machine [.gitignore:31-32]().

### `INTERNAL` and `__INTERNAL__`
These are custom ignore patterns for local maintainer scripts or experimental data that should never be shared.

*   **Cleanup:** `make clean` is specifically configured to **prune** (skip) these directories during recursive deletion to prevent accidental loss of local-only work, while still cleaning standard caches inside them if applicable [Makefile:43-44]().

**Sources:** [Makefile:8-26](), [Makefile:43-44](), [.gitignore:135-136](), [.pre-commit-config.yaml:9-14]()

---

## Artifact Decision Matrix

**Diagram: Should This Be Committed?**

```mermaid
graph TD
    FILE["New File/Directory"] --> TYPE{Category?}
    
    TYPE -- "Source Code (.py, .csv, .md)" --> COMMIT["✅ Commit to Git"]
    TYPE -- "Secrets (.env)" --> IGNORE["❌ Add to .gitignore"]
    TYPE -- "Caches (__pycache__, .cache)" --> IGNORE
    TYPE -- "Local Tools (INTERNAL)" --> IGNORE
    TYPE -- "Build Outputs (dist, build)" --> IGNORE
    
    IGNORE -.-> GITIGNORE_FILE[".gitignore"]
    COMMIT -.-> REPO_HISTORY["Git History"]
```

**Sources:** [.gitignore:1-141]()

---

## Cleanup Commands Reference

The primary tool for managing development artifacts is the `Makefile`.

| Command | Action | Targeted Entities |
|---------|--------|-------------------|
| `make clean` | Removes runtime caches | `__pycache__`, `*.pyc`, `.pytest_cache`, `.mypy_cache` |
| `rm -rf venv` | Manual Environment Reset | Deletes the entire virtual environment and `DEPS_STAMP` |

### Implementation Detail: `make clean`
The implementation of `make clean` is designed to be safe. It uses `-prune` to avoid entering sensitive directories like `.git` or `venv` while searching for caches to delete:

```makefile
clean: ## Remove Python caches (prunes __INTERNAL__ and venv; never touches tracked files).
	find . -path ./venv -prune -o -path ./__INTERNAL__ -prune -o -path ./.git -prune -o -name '__pycache__' -type d -print -exec rm -rf {} +
	find . -path ./venv -prune -o -path ./__INTERNAL__ -prune -o -path ./.git -prune -o -name '*.py[co]' -type f -print -exec rm -f {} +
	rm -rf .pytest_cache .mypy_cache
```

**Sources:** [Makefile:42-46]()

---

# Page: Community Features

# Community Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notify-on-merge.yml](.github/workflows/notify-on-merge.yml)
- [config.yaml](config.yaml)
- [scripts/badges/__init__.py](scripts/badges/__init__.py)
- [scripts/badges/badge_notification.py](scripts/badges/badge_notification.py)

</details>



## Purpose and Scope

This document covers the community sustainability and communication features built into the `awesome-claude-code` repository. These features support repository maintenance through sponsorship programs, provide mechanisms for broadcasting updates, and facilitate community growth through automated contributor engagement.

The primary community features are:

1.  **Freedom Funder Initiative** - A sponsorship program that supports repository maintenance (detailed in [Freedom Funder Initiative](#10.1)).
2.  **Announcements System** - A YAML-based system for displaying repository news in all generated README files (detailed in [Announcements System](#10.2)).
3.  **Contributor Notifications** - An automated system that welcomes new contributors and encourages badge adoption.

For information about community contribution workflows, see [Contributing Resources](#6). For validation and quality assurance mechanisms that serve the community, see [Validation and Quality Assurance](#7).

## Community Features Overview

The repository implements three complementary systems that serve the community:

| Feature | Purpose | Implementation | Visibility |
| :--- | :--- | :--- | :--- |
| **Freedom Funder** | Financial sustainability | Badge assets in `assets/` directory | Displayed in all README variants |
| **Announcements** | Repository-wide news | `templates/announcements.yaml` | Injected into all generated READMEs |
| **Welcome Bot** | Contributor engagement | `scripts/badges/badge_notification.py` | Issues on external resource repos |

**Sources:** [README.md:1-7](), [templates/README.template.md:1-7](), [scripts/badges/badge_notification.py:2-15]()

## Architecture Integration

The following diagram illustrates how community data and automation scripts bridge the gap between the repository's internal data and the external developer ecosystem.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NEWS["Repository Announcements"]
        WELCOME["Welcome Messages"]
        SPONSOR["Sponsorship Info"]
    end

    subgraph "Code_Entity_Space"
        ANNOUNCE_YAML["templates/announcements.yaml"]
        NOTIFY_SCRIPT["scripts/badges/badge_notification.py"]
        NOTIFY_WF[".github/workflows/notify-on-merge.yml"]
        CONFIG_YAML["config.yaml"]
    end

    subgraph "External_Ecosystem"
        CONTRIB_REPO["Contributor GitHub Repos"]
        MAIN_README["Main README.md"]
    end

    NEWS --> ANNOUNCE_YAML
    ANNOUNCE_YAML -- "Injected by generator" --> MAIN_README
    
    WELCOME --> NOTIFY_SCRIPT
    NOTIFY_WF -- "Triggers on merge" --> NOTIFY_SCRIPT
    NOTIFY_SCRIPT -- "Opens Issue via API" --> CONTRIB_REPO
    
    SPONSOR -- "Category order" --> CONFIG_YAML
    CONFIG_YAML -- "Drives TOC" --> MAIN_README
```

**Diagram: Community Features Data Flow**

The community features are designed as **first-class content**. Unlike optional metadata, announcements and sponsorship information are automatically included in every generated README variant.

**Sources:** [templates/README.template.md:1-28](), [.github/workflows/notify-on-merge.yml:1-8](), [config.yaml:1-7]()

## Contributor Engagement System

A key community feature is the automated "featured in" notification system. When a new resource is merged into the list, the repository automatically reaches out to the external project to offer a badge.

```mermaid
graph LR
    subgraph "Automation_Logic"
        MERGE["PR Merged to main"]
        BOT_CHECK["Is github-actions[bot]?"]
        DND_CHECK["Has 'do-not-disturb' label?"]
    end

    subgraph "Script_Execution"
        EXTRACT["extract_pr_target()"]
        NOTIFY["notify()"]
        ISSUE_BODY["issue_body()"]
    end

    subgraph "GitHub_API_Interaction"
        API_POST["POST /repos/{owner}/{repo}/issues"]
    end

    MERGE --> BOT_CHECK
    BOT_CHECK -- "Yes" --> DND_CHECK
    DND_CHECK -- "No" --> EXTRACT
    EXTRACT --> NOTIFY
    NOTIFY --> ISSUE_BODY
    ISSUE_BODY --> API_POST
```

**Diagram: Contributor Notification Workflow**

This system uses a dedicated script `scripts/badges/badge_notification.py` [scripts/badges/badge_notification.py:1-22]() triggered by the `notify-on-merge.yml` workflow [.github/workflows/notify-on-merge.yml:33-38](). It extracts the resource link from the PR body and opens a one-time welcome issue on the contributor's repository [scripts/badges/badge_notification.py:51-60]().

**Sources:** [.github/workflows/notify-on-merge.yml:1-60](), [scripts/badges/badge_notification.py:82-106]()

## Announcements System Structure

The announcements system uses a YAML configuration file that feeds into the generation pipeline. This allows maintainers to post updates without manually editing dozens of Markdown files. Announcements are **automatically propagated** to all README variants during the generation process.

### Sequence of Operations
1.  **Data Loading**: The generator reads the `templates/announcements.yaml` file.
2.  **Template Parsing**: Placeholders in `templates/README.template.md` are identified [templates/README.template.md:18-27]().
3.  **Content Injection**: The announcement list and sponsorship badges are rendered into Markdown.
4.  **Batch Generation**: The processed content is written to `README.md` and all files in `README_ALTERNATIVES/`.

**Sources:** [templates/README.template.md:1-28](), [README.md:27-48]()

## Usage Guidelines

### When to Use Announcements
Appropriate for:
*   Major repository changes or migrations [README.md:11]().
*   Breaking changes to how resources are categorized.
*   Community milestones (e.g., reaching a star count).
*   Important policy updates regarding submissions.

### Contributor Privacy
Maintainers can skip the automated welcome notification by adding the `do-not-disturb` label to a resource PR [.github/workflows/notify-on-merge.yml:38](). The system also automatically skips repositories owned by Anthropic [scripts/badges/badge_notification.py:88-89]().

## Integration with Other Systems

| System | Interaction |
| :--- | :--- |
| **Generation Pipeline** | Community content processed during `make generate`. |
| **Template System** | Announcements injected via template placeholders [templates/README.template.md:25-27](). |
| **Ticker System** | Provides real-time visibility for community projects [README.md:16-24](). |
| **Config System** | `config.yaml` determines the order and visibility of categories in the community-facing README [config.yaml:1-13](). |

Detailed specifications for specific features are provided in their dedicated pages: [Freedom Funder Initiative](#10.1) and [Announcements System](#10.2).

---

# Page: Freedom Funder Initiative

# Freedom Funder Initiative

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notify-on-merge.yml](.github/workflows/notify-on-merge.yml)
- [scripts/badges/__init__.py](scripts/badges/__init__.py)
- [scripts/badges/badge_notification.py](scripts/badges/badge_notification.py)

</details>



## Purpose and Scope

This document describes the Freedom Funder Initiative, a community sustainability program for the `awesome-claude-code` repository. The initiative provides sponsor badges and recognition systems to support ongoing repository maintenance and development. This page covers the badge asset structure, the automated notification system for featured resources, and how these components support the repository's long-term sustainability.

For information about other community features like repository announcements, see [Announcements System](). For details on the badge navigation system used throughout the repository, see [Badge Navigation Assets]().

---

## Overview

The Freedom Funder Initiative is a sponsorship recognition program designed to acknowledge contributors who provide financial support for repository maintenance. It also encompasses the "Mentioned in Awesome Claude Code" outreach, which encourages resource authors to display a reciprocal badge on their own repositories.

### Key Components

| Component | Description | Purpose |
|-----------|-------------|---------|
| **Badge Assets** | SVG badge files for sponsor recognition | Visual display of sponsorship tiers |
| **Notification Pipeline** | `badge_notification.py` script | Automated outreach to newly featured projects |
| **Sponsorship Tiers** | Different levels of financial support | Recognition hierarchy for contributors |
| **Reciprocal Badges** | `mentioned-badge.svg` | Encourages community growth and visibility |

The initiative complements the repository's existing badge navigation system while serving a distinct community sustainability purpose.

---

## Badge Asset Implementation

The primary technical artifact of the initiative is the `assets/freedom-funder-badge.svg` file. This asset follows a sophisticated SVG construction involving gradients, clipping paths, and embedded raster data.

### SVG Technical Structure

The badge is defined as a `140x20` pixel image [assets/freedom-funder-badge.svg:2](). It utilizes several advanced SVG features:

*   **Linear Gradients**: An ID `s` gradient provides a subtle vertical shading effect [assets/freedom-funder-badge.svg:3-6]().
*   **Clipping Paths**: A rectangular clip path with a `3px` corner radius (`rx="3"`) ensures the badge has the standard "rounded pill" look common in GitHub badges [assets/freedom-funder-badge.svg:7-9]().
*   **Layered Backgrounds**:
    *   A base gray rectangle (`#555`) for the label area [assets/freedom-funder-badge.svg:11]().
    *   A blue rectangle (`#007ec6`) for the "funder" value area [assets/freedom-funder-badge.svg:12]().
    *   An overlay using the linear gradient to provide depth [assets/freedom-funder-badge.svg:13]().
*   **Embedded Brand Assets**: The badge includes an base64-encoded PNG image (16x16) representing the initiative's icon [assets/freedom-funder-badge.svg:17]().

### Visual Composition Logic

```mermaid
graph TD
    subgraph "SVG_ViewBox_(140x20)"
        RECT_L["Label Rect (x=0, w=82.5)"]
        RECT_R["Value Rect (x=82.5, w=90)"]
        GRAD["Gradient Overlay (#s)"]
        ICON["Embedded PNG (16x16)"]
        TEXT_L["Text: 'freedom'"]
        TEXT_R["Text: 'funder'"]
    end

    RECT_L --> |"Fill: #555"| BG["Background Layer"]
    RECT_R --> |"Fill: #007ec6"| BG
    GRAD --> |"Opacity: 0.1"| BG
    ICON --> |"Position: 4,2"| FG["Foreground Layer"]
    TEXT_L --> |"Anchor: middle, x=48.5"| FG
    TEXT_R --> |"Anchor: middle, x=110.5"| FG

    subgraph "Styling_Properties"
        FONT["Verdana, Geneva, sans-serif"]
        SIZE["11px"]
    end

    FG --> FONT
    FG --> SIZE
```

**Sources:** [assets/freedom-funder-badge.svg:1-25]()

---

## Automated Notification System

To support community engagement, the repository includes a pipeline to notify authors when their project is added to the list. This system invites them to use the reciprocal "Mentioned in Awesome Claude Code" badge.

### Badge Notification Workflow

The `notify-on-merge.yml` workflow triggers when a resource PR (typically created by `github-actions[bot]`) is merged into the `main` branch [.github/workflows/notify-on-merge.yml:15-18]().

1.  **Trigger**: PR merge or manual `workflow_dispatch` [.github/workflows/notify-on-merge.yml:16-20]().
2.  **Extraction**: The system extracts the repository link and display name from the PR body using `extract_pr_target` [scripts/badges/badge_notification.py:51-60]().
3.  **Issue Creation**: A one-time welcome issue is opened on the target repository using a classic Personal Access Token (PAT) with `public_repo` scope [scripts/badges/badge_notification.py:10-15]().
4.  **Reciprocal Badge**: The issue body provides the Markdown for the `mentioned-badge.svg` [scripts/badges/badge_notification.py:71-74]().

### Notification Logic Flow

```mermaid
sequenceDiagram
    participant GH as GitHub Actions (notify-on-merge.yml)
    participant BN as badge_notification.py
    participant API as GitHub REST API
    participant EXT as External Resource Repo

    GH->>BN: main(argv) with --from-pr-body
    BN->>BN: extract_pr_target(PR_BODY)
    BN->>BN: parse_repo(link)
    BN->>API: POST /repos/{owner}/{repo}/issues
    Note over BN, API: Uses AWESOME_CC_PAT_PUBLIC_REPO
    API-->>EXT: Create Issue: "🎉 Your project has been featured..."
    API->>BN: 201 Created
    BN->>GH: Log success
```

**Sources:** [.github/workflows/notify-on-merge.yml:47-60](), [scripts/badges/badge_notification.py:82-108](), [scripts/badges/badge_notification.py:135-152]()

---

## Sustainability and Maintenance Support

The Freedom Funder Initiative addresses key sustainability challenges for the `awesome-claude-code` ecosystem. By providing a structured way for the community to fund the project, it ensures the following automated and manual systems remain operational.

### Supported Maintenance Workflows

| System | Primary Component | Support Type |
|--------|----------------|--------------|
| **Repo Ticker** | `assets/repo-ticker.svg` | API rate limit management & compute [assets/repo-ticker.svg:48-56]() |
| **Link Validation** | `validate-links.yml` | Daily CI minutes for broken link checks |
| **Submission Gate** | `submission-enforcement.yml` | Maintainer time for policy review |
| **Notification Bot** | `badge_notification.py` | Token maintenance and outreach [scripts/badges/badge_notification.py:1-22]() |

### Financial Support Impact

Financial support enables:
1. **Infrastructure Costs**: GitHub Actions minutes for heavy validation and notification tasks.
2. **Maintainer Time**: Manual reviews of complex resource overrides and PR classification.
3. **Community Outreach**: Sustaining the automated welcome system that bridges the repository with external contributors [scripts/badges/badge_notification.py:62-79]().

---

## Asset Management Workflow

### Badge Design Patterns

The `freedom-funder-badge.svg` and the mentioned badges align with the repository's design system:

- **Standardized Fonts**: Uses `Verdana, Geneva, DejaVu Sans, sans-serif` for cross-platform rendering [assets/freedom-funder-badge.svg:16]().
- **Shadow Effects**: Uses a `linearGradient` to simulate depth [assets/freedom-funder-badge.svg:3-6]().
- **Accessibility**: Includes `role="img"` and `aria-label` for screen readers [assets/freedom-funder-badge.svg:2]().

### Update Procedure

1.  **Asset Modification**: Edit the source SVG in `assets/` [assets/freedom-funder-badge.svg:1]().
2.  **Notification Logic**: Update `scripts/badges/badge_notification.py` if the outreach message or badge URL changes [scripts/badges/badge_notification.py:62-79]().
3.  **Regeneration**: Run `make generate` to propagate visual changes across all generated documentation files.
4.  **Validation**: Verify that notification dry-runs pass using `python scripts/badges/badge_notification.py --repo owner/name --dry-run` [scripts/badges/badge_notification.py:119-120]().

**Sources:** [assets/freedom-funder-badge.svg:1-25](), [scripts/badges/badge_notification.py:1-22](), [README.md:16-22]()

---

# Page: Announcements System

# Announcements System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [templates/README.template.md](templates/README.template.md)

</details>



The Announcements System provides a structured mechanism for displaying repository news and updates in generated README files. It transforms YAML-formatted announcement data into nested collapsible HTML sections that appear at the top of documentation.

This page covers the `announcements.yaml` format, rendering logic, and integration with README generation. For the broader template processing system, see **4.2 Template System Architecture**. For the main README generation workflow, see **4.3 Main README Generation**.

---

## Overview and Purpose

The Announcements System serves three primary functions:

1.  **Structured Communication**: Provides a centralized location for repository updates, feature announcements, and community notices.
2.  **Historical Record**: Maintains chronological organization of announcements with date-based grouping.
3.  **Enhanced UX**: Renders announcements as collapsible sections to reduce visual clutter while maintaining information accessibility.

The system reads from `templates/announcements.yaml` (if present) and generates HTML that is injected into README files during the generation process via the `{{ANNOUNCEMENTS}}` placeholder. Note that the current `README.template.md` utilizes placeholders like `{{RECENTLY_ADDED}}` and `{{THE_LIST}}` to structure content [templates/README.template.md:23-32]().

Sources: [templates/README.template.md:21-32](), [config.yaml:1-14]()

---

## YAML File Structure

### File Location and Format

The announcement data resides at `templates/announcements.yaml` and follows a list-of-dictionaries structure. Each dictionary represents a date-grouped announcement block.

Sources: [templates/README.template.md:23-27]()

### Schema Definition

```yaml
- date: "YYYY-MM-DD"           # Required: ISO-8601 date format
  title: "Section Title"        # Optional: Descriptive title for the date group
  items:                        # Required: List of announcement items
    - "Simple string item"      # Simple format: direct text
    - summary: "Item heading"   # Complex format: collapsible item
      text: "Detailed content"  # Text can be multi-line
```

**Field Specifications**:

| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `date` | String | Yes | Date in `YYYY-MM-DD` format for chronological grouping |
| `title` | String | No | Optional descriptive title for the announcement group |
| `items` | List | Yes | Array of announcement items (strings or dicts) |
| `items[].summary` | String | No | Heading text for collapsible item |
| `items[].text` | String | No | Detailed content for collapsible item |

---

## Data Schema Diagram

**Diagram: YAML Structure and Item Type Hierarchy**

```mermaid
graph TB
    YAML["announcements.yaml<br/>(List of date groups)"]
    
    DateGroup["Date Group Dict"]
    DateGroup_date["date: String<br/>(YYYY-MM-DD)"]
    DateGroup_title["title: String<br/>(optional)"]
    DateGroup_items["items: List"]
    
    ItemType{"Item Type"}
    SimpleItem["String<br/>'Simple announcement'"]
    ComplexItem["Dict"]
    
    Complex_summary["summary: String<br/>(heading)"]
    Complex_text["text: String<br/>(details)"]
    
    YAML --> DateGroup
    DateGroup --> DateGroup_date
    DateGroup --> DateGroup_title
    DateGroup --> DateGroup_items
    
    DateGroup_items --> ItemType
    ItemType --> SimpleItem
    ItemType --> ComplexItem
    
    ComplexItem --> Complex_summary
    ComplexItem --> Complex_text
```

Sources: [templates/README.template.md:21-27]()

---

## Loading and Processing Pipeline

### Core Logic

The generation logic identifies the `{{ANNOUNCEMENTS}}` placeholder within `templates/README.template.md` [templates/README.template.md:23-32](). The system parses the YAML data and converts it into a Markdown-compatible HTML structure that supports nested collapsible elements.

### Processing Flow Diagram

**Diagram: Announcement Loading and Rendering Pipeline**

```mermaid
graph LR
    Template["templates/<br/>announcements.yaml"]
    LoadFunc["load_announcements()<br/>(Logic)"]
    YAMLParse["PyYAML Parser"]
    RenderEngine["HTML Renderer"]
    Output["HTML String"]
    Placeholder["{{ANNOUNCEMENTS}}<br/>in template"]
    FinalREADME["README.md"]
    
    Template --> LoadFunc
    LoadFunc --> YAMLParse
    YAMLParse --> RenderEngine
    RenderEngine --> Output
    Output --> Placeholder
    Placeholder --> FinalREADME
    
    EmptyCheck{"File exists?<br/>Has content?"}
    LoadFunc --> EmptyCheck
    EmptyCheck -->|No| ReturnEmpty["Return empty string"]
    EmptyCheck -->|Yes| YAMLParse
```

Sources: [templates/README.template.md:21-32](), [config.yaml:1-14]()

---

## Rendering System

### HTML Output Structure

The rendering system generates a nested collapsible structure using HTML5 `<details>` and `<summary>` elements. All sections default to `open` state to ensure content is indexed and visible by default.

**Top-Level Structure**:

```html
### Announcements [🔝](#awesome-claude-code)

<details open>
<summary>View Announcements</summary>

  <!-- Date groups here -->

</details>
```

### Date Group Rendering

Each date group creates a nested collapsible section:

```html
- <details open>
  <summary>YYYY-MM-DD - Title</summary>
  
    <!-- Announcement items -->
  
  </details>
```

### Item Rendering Rules

| Item Format | Rendered Output |
| :--- | :--- |
| Simple string | `  - Text content` |
| Dict with summary only | `  - Summary text` |
| Dict with text only | `  - Text content` |
| Dict with both | Nested `<details>` block |

---

## Collapsible Hierarchy Diagram

**Diagram: Nested Collapsible Structure in Rendered HTML**

```mermaid
graph TB
    H3["### Announcements Header<br/>[🔝 back-to-top link]"]
    MainDetails["&lt;details open&gt;<br/>View Announcements"]
    
    DateGroup1["&lt;details open&gt;<br/>2025-09-12 - Title"]
    DateGroup2["&lt;details open&gt;<br/>2025-09-17 - Title"]
    
    SimpleItem1["- Simple string item"]
    ComplexItem1["&lt;details open&gt;<br/>summary: heading"]
    ComplexText["- Detailed text"]
    
    H3 --> MainDetails
    MainDetails --> DateGroup1
    MainDetails --> DateGroup2
    
    DateGroup1 --> SimpleItem1
    DateGroup1 --> ComplexItem1
    ComplexItem1 --> ComplexText
```

Sources: [templates/README.template.md:1-18](), [config.yaml:1-14]()

### Indentation Rules

The rendering system uses precise indentation to maintain valid Markdown structure:

*   Main `<details>`: No indentation.
*   Date group `<details>`: 2 spaces (`- <details>`).
*   Simple items under date: 2 spaces (`  - Text`).
*   Complex item `<details>`: 2 spaces + list marker (`  - <details>`).
*   Content inside complex item: 4 spaces (`    - Text`).
*   Multi-line text continuation: 6 spaces.

---

## Markdown Preservation

The rendering system passes through Markdown syntax without escaping, allowing rich formatting in announcement text. This is critical for maintaining links and emphasis within the repository updates.

```yaml
items:
  - summary: "Feature update"
    text: "This has **bold** text and [a link](https://example.com)."
```

Both `**bold**` and `[a link](url)` are preserved in the final HTML output.

---

## Integration with README Generation

### Placeholder System

The announcement HTML is injected into README templates via the `{{ANNOUNCEMENTS}}` placeholder. The generation script identifies this placeholder alongside others like `{{CLAUDE_CODE_TICKER}}` [templates/README.template.md:18]() and `{{TABLE_OF_CONTENTS}}` [templates/README.template.md:30]().

**Logic Path**:

1.  Generation script identifies `{{ANNOUNCEMENTS}}` in `templates/README.template.md`.
2.  Script reads `templates/announcements.yaml`.
3.  YAML is converted to HTML string.
4.  Placeholder is replaced.
5.  Final `README.md` is written.

Sources: [templates/README.template.md:16-32](), [config.yaml:1-23]()

### Styling and Accessibility

#### Default Open State
All `<details>` elements use the `open` attribute. This provides immediate visibility of announcements while still allowing users to collapse sections for a cleaner view.

#### Back-to-Top Links
The announcement header includes a back-to-top emoji link, consistent with the navigation pattern used for category headings [templates/README.template.md:1-7]().

Sources: [templates/README.template.md:1-32]()

---

# Page: Submission Enforcement and Cooldown System

# Submission Enforcement and Cooldown System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [resources/submit_resource_issue.py](resources/submit_resource_issue.py)

</details>



The Submission Enforcement and Cooldown System is a critical security and quality control layer designed to protect the repository from spam, automated bot submissions, and non-compliant resource recommendations. It ensures that all contributions follow the "CSV-first" architecture by gating interactions behind strict validation rules and an escalating penalty system for policy violations.

### System Overview

The system operates primarily through GitHub Actions that intercept new issues and pull requests. It classifies the intent of the contribution, checks the eligibility of the user and the resource, and manages interaction restrictions to rate-limit or ban problematic accounts [.github/workflows/validate-new-issue.yml:1-5]().

#### Intent-to-Entity Mapping
The following diagram illustrates how natural language submissions (Issues) are mapped to internal system states and code entities.

**Submission Classification Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User opens Issue via Web UI Form"]
    end

    subgraph "Code Entity Space"
        B[".github/workflows/validate-new-issue.yml"]
        C["eligibility job"]
        D["validate-resource job"]
        E["github.rest.issues.createComment"]
        F["github.rest.issues.addLabels"]
    end

    A --> B
    B --> C
    C -- "Ineligible" --> E
    C -- "Ineligible" --> F
    C -- "Eligible" --> D
    D -- "Success" --> F
```
Sources: [.github/workflows/validate-new-issue.yml:13-21](), [.github/workflows/validate-new-issue.yml:38-56](), [.github/workflows/validate-new-issue.yml:137-144]()

---

## Submission Enforcement Workflows

The repository employs workflows to ensure that **all** resource recommendations use the official Issue Form template; any attempt to bypass this via the `gh` CLI or direct Pull Requests is strictly forbidden.

Key components include:
*   **Eligibility Gating**: New submissions are checked for maturity requirements, requiring either 100 stars or 14 days of active development [.github/workflows/validate-new-issue.yml:27-28]().
*   **Submission Throttling**: The system enforces a "one open submission per author" rule to prevent bulk spamming [.github/workflows/validate-new-issue.yml:58-67]().
*   **Form Enforcement**: Resource recommendations must be created by human beings using the Web UI issue form, which contains specific checkboxes and required fields [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-113]().
*   **Automated Validation**: The `validate-resource` job triggers Python-based parsing to verify the data structure and content [.github/workflows/validate-new-issue.yml:137-163]().
*   **Label Management**: The workflow dynamically updates labels to `validation-passed` or `validation-failed`, allowing maintainers to quickly filter for ready-to-merge resources [.github/workflows/validate-new-issue.yml:49-52]().

For details, see [Submission Enforcement Workflows](#11.1).

Sources: [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-113](), [.github/workflows/validate-new-issue.yml:13-135](), [.github/workflows/validate-new-issue.yml:137-163]()

---

## Cooldown Protocol

The Cooldown Protocol is a set of rules and escalating penalties designed to deter low-effort or automated spam. It is enforced to maintain the quality of the "Awesome" list, which is intended to be selective.

### Policy Violations
The system targets several specific behaviors that trigger restrictions:
*   **Maturity Violations**: Submitting "immature" projects that fail the 100-star or 14-day age check results in immediate automated closing of the issue [.github/workflows/validate-new-issue.yml:38-56]().
*   **Bypassing Templates**: Attempting to submit recommendations without using the required issue form. The `resources/submit_resource_issue.py` tool is restricted to maintainers with triage/write access to prevent unprivileged automation [resources/submit_resource_issue.py:8-13]().
*   **Checklist Deception**: The form includes a "trap" checkbox (must remain unchecked) to identify users who are not reading the requirements [.github/ISSUE_TEMPLATE/recommend-resource.yml:112-113]().

### Escalation and Interaction
While the bot acts as a mechanical validator, policy violations can lead to users being restricted from interacting with the repository. The `auto-closed` label is applied to track these events [.github/workflows/validate-new-issue.yml:50]().

For details, see [Cooldown Protocol](#11.2).

Sources: [.github/ISSUE_TEMPLATE/recommend-resource.yml:112-113](), [.github/workflows/validate-new-issue.yml:38-56](), [resources/submit_resource_issue.py:8-13]()

---

## Technical Architecture of Enforcement

The enforcement system bridges the user-facing issue form with the internal resource management scripts.

**Validation Data Flow**
```mermaid
sequenceDiagram
    participant U as Contributor
    participant G as GitHub Actions
    participant E as eligibility check
    participant V as resources.parse_issue_form

    U->>G: Opens Issue (Form)
    G->>E: Verify Stars/Age/Open Count
    alt Ineligible
        E->>U: Close Issue + Comment
    else Eligible
        G->>V: Run Validation Pipeline
        V->>G: Return Exit Code
        G->>U: Update Labels/Comments
    end
```
Sources: [.github/workflows/validate-new-issue.yml:13-21](), [.github/workflows/validate-new-issue.yml:137-163](), [resources/submit_resource_issue.py:39-44]()

---

# Page: Submission Enforcement Workflows

# Submission Enforcement Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/regenerate-readme.yml](.github/workflows/regenerate-readme.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)

</details>



The repository employs automated workflows to gate resource submissions, ensuring all additions follow the "CSV-first" architecture and comply with community standards. These workflows enforce the use of specific issue templates, check for maturity eligibility, and validate data integrity before a maintainer reviews the submission.

## Workflow Orchestration

The submission process is primarily governed by three workflows: `validate-new-issue.yml`, `handle-resource-submission-commands.yml`, and `regenerate-readme.yml`. While the first handles initial validation and eligibility, the others manage the transition from an approved issue to a structured Pull Request and ensure the repository's derived artifacts remain synchronized.

### Submission Lifecycle and Data Flow

The following diagram illustrates how a submission moves from "Natural Language Space" (the GitHub Issue form) into the "Code Entity Space" (the CSV table and automated PRs).

**System Entry and Validation Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        ISSUE["GitHub Issue (recommend-resource.yml)"]
        BODY["ISSUE_BODY (Markdown Form)"]
        LABEL_SUB["label: resource-submission"]
    end

    subgraph "Code Entity Space (validate-new-issue.yml)"
        ELIG["Job: eligibility (actions/github-script)"]
        PARSE["Job: validate-resource (python -m resources.parse_issue_form)"]
        VALID_JSON["validation_result.json"]
    end

    subgraph "Logic & Storage"
        PY_PARSER["resources/parse_issue_form.py"]
        CONFIG["config.yaml (Categories)"]
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
    end

    ISSUE --> LABEL_SUB
    LABEL_SUB --> ELIG
    ELIG -- "if eligible" --> PARSE
    PARSE -- "uses" --> PY_PARSER
    PY_PARSER -- "reads" --> CONFIG
    PY_PARSER -- "checks" --> CSV
    PY_PARSER -- "outputs" --> VALID_JSON
    VALID_JSON -- "Posts Comment" --> ISSUE
```

**Sources:** [.github/workflows/validate-new-issue.yml:4-15](), [.github/workflows/validate-new-issue.yml:137-144](), [resources/parse_issue_form.py:1-20]()

---

## Eligibility Gating

The `eligibility` job in `validate-new-issue.yml` acts as the first line of defense against low-quality or premature submissions. It enforces specific maturity conditions before the more intensive form validation runs [.github/workflows/validate-new-issue.yml:13-21]().

### Maturity Conditions
To encourage submissions of matured projects, a resource must meet at least one of the following:
*   **Age**: At least 14 days of active development since the first commit [.github/workflows/validate-new-issue.yml:28]().
*   **Popularity**: At least 100 GitHub stars [.github/workflows/validate-new-issue.yml:27]().

### Enforcement Logic
1.  **Duplicate Prevention**: The script checks if the submitter already has an open `resource-submission` issue to prevent bulk spamming [.github/workflows/validate-new-issue.yml:59-67]().
2.  **GitHub API Integration**: If the submitted link is a GitHub repository, the workflow uses `github.rest.repos.get` to check stars [.github/workflows/validate-new-issue.yml:95-101]() and `github.rest.repos.listCommits` to calculate repository age from the oldest commit [.github/workflows/validate-new-issue.yml:107-126]().
3.  **Auto-Closure**: If conditions are not met, the workflow posts a rejection comment, adds the `auto-closed` label, and closes the issue as `not_planned` [.github/workflows/validate-new-issue.yml:38-56]().

**Sources:** [.github/workflows/validate-new-issue.yml:26-32](), [.github/workflows/validate-new-issue.yml:59-67](), [.github/workflows/validate-new-issue.yml:92-135]()

---

## Issue Validation Pipeline

If a submission passes the eligibility gate (or if an existing issue is edited by a maintainer), the `validate-resource` job executes [.github/workflows/validate-new-issue.yml:137-144]().

### Key Validation Steps
1.  **Environment Setup**: The job performs a sparse checkout of `resources/`, `config.yaml`, and `THE_RESOURCES_TABLE_NEW.csv` [.github/workflows/validate-new-issue.yml:150-156]().
2.  **Parsing**: It executes `resources.parse_issue_form` with the `--validate` flag. This script ensures the submitted data matches the expected schema and that the category exists in `config.yaml`.
3.  **Feedback Loop**: The workflow parses `validation_result.json` and posts a formatted comment. If valid, it displays the parsed JSON; if invalid, it lists specific errors to help the contributor fix the form.
4.  **Labeling**: The workflow updates issue labels to either `validation-passed` or `validation-failed` based on the script output.

**Sources:** [.github/workflows/validate-new-issue.yml:140-161](), [.github/ISSUE_TEMPLATE/recommend-resource.yml:26-95]()

---

## Synchronization and Regeneration

Once a submission is accepted and merged into the main CSV, the `regenerate-readme.yml` workflow ensures all derived artifacts are updated [.github/workflows/regenerate-readme.yml:1-6]().

### Automatic Updates
This workflow triggers on any push to `main` that modifies the source CSV, category configuration, or the README template [.github/workflows/regenerate-readme.yml:10-16](). It executes `make generate`, which synchronizes:
*   **README.md**: The primary documentation file [.github/workflows/regenerate-readme.yml:38]().
*   **Carousel SVGs**: The `recently-added.svg` and its light-mode variant [.github/workflows/regenerate-readme.yml:39]().
*   **Issue Templates**: The dropdown options in `.github/ISSUE_TEMPLATE/recommend-resource.yml` are updated to match the latest categories in `config.yaml` [.github/workflows/regenerate-readme.yml:40]().

**Artifact Synchronization Flow**

```mermaid
graph LR
    subgraph "Source of Truth"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
        CONF["config.yaml"]
    end

    subgraph "Automation (regenerate-readme.yml)"
        MAKE["make generate"]
    end

    subgraph "Derived Artifacts"
        README["README.md"]
        SVG["recently-added.svg"]
        FORM[".github/ISSUE_TEMPLATE/recommend-resource.yml"]
    end

    CSV --> MAKE
    CONF --> MAKE
    MAKE --> README
    MAKE --> SVG
    MAKE --> FORM
```

**Sources:** [.github/workflows/regenerate-readme.yml:1-9](), [.github/workflows/regenerate-readme.yml:33-41]()

---

## Submission Enforcement Rules

The repository strictly enforces how resources are submitted to maintain data quality.

| Submission Rule | Requirement | Enforcement Mechanism |
| :--- | :--- | :--- |
| **Form Usage** | Must use `recommend-resource.yml` | `validate-new-issue.yml` gates processing [.github/workflows/validate-new-issue.yml:13]() |
| **Maturity** | 14 days old OR 100 stars | `eligibility` job in `validate-new-issue.yml` [.github/workflows/validate-new-issue.yml:27-28]() |
| **Single Submission** | One open submission per user | Check in `eligibility` job [.github/workflows/validate-new-issue.yml:64-67]() |
| **No Direct PRs** | Resources must start as Issues | Automated PR generation via maintainer commands |

**Sources:** [.github/ISSUE_TEMPLATE/recommend-resource.yml:17-24](), [.github/workflows/validate-new-issue.yml:26-32]()

---

# Page: Cooldown Protocol

# Cooldown Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/recommend-resource.yml](.github/ISSUE_TEMPLATE/recommend-resource.yml)
- [.github/workflows/validate-new-issue.yml](.github/workflows/validate-new-issue.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The Cooldown Protocol is an automated enforcement system designed to protect the repository from spam, bot-generated submissions, and policy violations. It implements an escalating penalty system that restricts repository interactions for users who fail to comply with the submission guidelines defined in the documentation.

### Purpose and Scope
The protocol ensures that all resource recommendations are made by human beings using the official Web UI issue forms [.github/ISSUE_TEMPLATE/recommend-resource.yml:1-5](). It gates the submission pipeline by checking the user's history and the metadata of the proposed resource before allowing validation to proceed. Specifically, it enforces "Ground Rules" regarding repository age, star counts, and submission frequency [CONTRIBUTING.md:13-25]().

---

## Violation Types and Escalation

The system identifies specific actions as "violations" of the repository's contributing policy. Each violation triggers a cooldown period or immediate closure to prevent the user from successfully submitting resources.

### Violation Triggers
The following conditions trigger a cooldown violation or automated rejection:

| Violation | Description | Code Entity / Trigger |
|---|---|---|
| **Maturity Gate** | Resource is < 14 days old and has < 100 stars. | `validate-new-issue.yml: eligibility` |
| **Concurrency Limit** | User has more than one open resource submission. | `validate-new-issue.yml:58-67` |
| **Missing Form Label** | Issue opened without using the `recommend-resource.yml` template. | `validate-new-issue.yml:15-15` |
| **Non-Human Submission** | Recommendations created by agents/bots rather than humans. | `CONTRIBUTING.md:51-52` |
| **CLI Submission** | Attempting to submit via `gh` CLI instead of Web UI. | `CONTRIBUTING.md:48-50` |
| **Checklist Deception** | Checking the "Do not check" box in the issue form. | `.github/ISSUE_TEMPLATE/recommend-resource.yml:112-113` |

Sources: [CONTRIBUTING.md:13-25](), [.github/workflows/validate-new-issue.yml:26-56](), [.github/ISSUE_TEMPLATE/recommend-resource.yml:18-24]()

### Escalation Levels
While the technical implementation primarily uses `auto-closed` labels and issue closures to enforce cooldowns, the policy dictates escalating restrictions for repeated failures to follow `CONTRIBUTING.md`.

| Level | Duration | Penalty |
|---|---|---|
| **Standard** | Immediate | Issue closed with `auto-closed` label and `not_planned` reason. |
| **Escalated** | 7+ Days | Temporary interaction restriction (Maintainer manual trigger). |
| **Permanent** | Permanent | Repository ban for botting or persistent spam. |

Sources: [.github/workflows/validate-new-issue.yml:38-56](), [CONTRIBUTING.md:40-42]()

---

## System Architecture and Data Flow

The protocol is implemented via GitHub Actions. The `eligibility` job acts as a gatekeeper before the more resource-intensive `validate-resource` job runs.

### Eligibility Gating Logic
The system uses the `actions/github-script` to evaluate submission criteria before allowing the Python-based validator to execute.

**Validation State Transition Diagram**
Title: Eligibility Gating and Validation Flow
```mermaid
graph TD
    subgraph "GitHub Event Space"
        ISSUE["Issue Opened (resource-submission label)"]
    end

    subgraph "validate-new-issue.yml [eligibility job]"
        CONCURRENCY["Check Open Submissions (github.rest.issues.listForRepo)"]
        METADATA["Fetch GitHub Repo Metadata (github.rest.repos.get)"]
        AGE["Calculate Age from First Commit (github.rest.repos.listCommits)"]
        FAIL["fail() -> Close Issue + 'auto-closed' label"]
    end

    subgraph "validate-new-issue.yml [validate-resource job]"
        PARSER["python -m resources.parse_issue_form --validate"]
        LABELS["Update validation labels"]
    end

    ISSUE --> CONCURRENCY
    CONCURRENCY -->|Multiple Open| FAIL
    CONCURRENCY -->|Single| METADATA
    METADATA -->|Stars >= 100| PARSER
    METADATA -->|Stars < 100| AGE
    AGE -->|Age >= 14d| PARSER
    AGE -->|Age < 14d| FAIL
    
    PARSER --> LABELS
```
Sources: [.github/workflows/validate-new-issue.yml:13-136]()

### Natural Language to Code Entity Mapping
The system parses the Markdown issue body to extract the target repository URL and metadata.

**Natural Language to Code Entity Mapping**
Title: Submission Parser Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language (Issue Body)"
        FORM["github.event.issue.body"]
        LINK_SEC["### Link"]
    end

    subgraph "Regex Extraction (validate-new-issue.yml)"
        URL_MATCH["RegExp: github.com/(OWNER)/(REPO)"]
    end

    subgraph "Logic & State"
        MIN_STARS["MIN_STARS = 100"]
        MIN_AGE["MIN_AGE_DAYS = 14"]
        L_AUTO["Label: auto-closed"]
        S_REASON["State Reason: not_planned"]
    end

    FORM --> LINK_SEC
    LINK_SEC --> URL_MATCH
    URL_MATCH --> MIN_STARS
    URL_MATCH --> MIN_AGE
    MIN_STARS -->|Failed| L_AUTO
    MIN_AGE -->|Failed| S_REASON
```
Sources: [.github/workflows/validate-new-issue.yml:27-28](), [.github/workflows/validate-new-issue.yml:73-87](), [.github/workflows/validate-new-issue.yml:50-55]()

---

## Implementation Details

### Eligibility Logic Functions
The `eligibility` job defines two internal helper functions to handle the flow:
1.  **`pass(why)`**: Logs the reason for eligibility and sets the output `eligible` to `true`. [.github/workflows/validate-new-issue.yml:37-37]()
2.  **`fail(why)`**: Logs the violation, posts a comment pointing to `CONTRIBUTING.md`, adds the `auto-closed` label, and closes the issue as `not_planned`. [.github/workflows/validate-new-issue.yml:38-56]()

### Maturity Calculation
To prevent users from bypassing age requirements by pushing old history to a new repository, the system does not use `repo.created_at`. Instead, it fetches the commit history and identifies the `firstCommitDate` by paginating to the end of the default branch's commit list. [.github/workflows/validate-new-issue.yml:104-124]()

---

## Maintainer Overrides and Controls

Maintainers retain ultimate control over the enforcement system:

1.  **Manual Re-opening**: The `validate-resource` job is configured to run on `edited` events and skips the eligibility gate if the issue is edited, allowing maintainers to manually bypass restrictions for specific cases. [.github/workflows/validate-new-issue.yml:140-144]()
2.  **Label Overrides**: If a resource is incorrectly flagged, maintainers can remove the `auto-closed` label and re-open the issue to trigger the standard validation pipeline.
3.  **Selective Acceptance**: As stated in the guidelines, the list is selective; passing the automated cooldown and validation checks does not guarantee inclusion. [CONTRIBUTING.md:33-35]()

Sources: [.github/workflows/validate-new-issue.yml:140-144](), [CONTRIBUTING.md:33-37]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-repo-ticker.yml](.github/workflows/update-repo-ticker.yml)
- [README.md](README.md)
- [README_ALTERNATIVES/README_AWESOME.md](README_ALTERNATIVES/README_AWESOME.md)
- [README_ALTERNATIVES/README_CLASSIC.md](README_ALTERNATIVES/README_CLASSIC.md)
- [THE_RESOURCES_TABLE_NEW.csv](THE_RESOURCES_TABLE_NEW.csv)
- [assets/repo-ticker.svg](assets/repo-ticker.svg)
- [data/repo-ticker-previous.csv](data/repo-ticker-previous.csv)
- [data/repo-ticker.csv](data/repo-ticker.csv)

</details>



This page provides definitions for codebase-specific terminology, jargon, and domain concepts used within the `awesome-claude-code` repository. It serves as a technical reference for onboarding engineers to understand the Claude Code ecosystem and the internal automation systems that maintain this repository.

## 1. Core Ecosystem Concepts

These terms refer to the primary objects and patterns within the Claude Code environment that this repository curates.

| Term | Definition |
| :--- | :--- |
| **Agent Skill** | Model-controlled configurations (files, scripts, or resources) that enable Claude Code to perform specialized tasks requiring specific domain knowledge [README_ALTERNATIVES/README_AWESOME.md:75-77](). |
| **CLAUDE.md** | A project-specific configuration file used to provide Claude with context about coding style, build commands, and project structure [README.md:71-71](). |
| **Hook** | Scripts or triggers that execute at specific points in the Claude Code lifecycle (e.g., pre-command, post-command) to automate actions [README.md:79-80](). |
| **Ralph Wiggum** | A specific autonomous loop technique where an AI agent is continuously run against a prompt file until a task is marked complete [README_ALTERNATIVES/README_AWESOME.md:46-46](). |
| **Slash-Command** | Custom CLI commands prefixed with `/` that extend Claude Code's interactive capabilities [README.md:84-85](). |
| **MCP** | Model Context Protocol; an open standard that enables developers to build secure, two-way connections between their data sources and AI models [THE_RESOURCES_TABLE_NEW.csv:3-4](). |

**Sources:** [README.md:69-85](), [README_ALTERNATIVES/README_AWESOME.md:41-77](), [THE_RESOURCES_TABLE_NEW.csv:3-4]()

---

## 2. Repository Data Systems

The repository functions as a "CSV-first" data pipeline. Understanding these files is critical for modifying how resources are stored and displayed.

### THE_RESOURCES_TABLE_NEW.csv
The primary "Source of Truth" for the repository's resource data. It tracks resource IDs, display names, categories, sub-categories, and detailed descriptions [THE_RESOURCES_TABLE_NEW.csv:1-15]().

### Repo Ticker System
A high-visibility system that displays scrolling GitHub metrics. It uses a "previous vs current" data comparison to calculate daily deltas (Δ) for stars, forks, and watchers [data/repo-ticker.csv:1-10](). The system is updated every 3 hours via GitHub Actions [.github/workflows/update-repo-ticker.yml:5-6]().

#### Data Flow: Natural Language to Code Entities
The following diagram illustrates how a user's conceptual "Resource" is transformed into the various code entities used for display and tracking.

**Resource Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConcept["User Recommendation"]
        Issue["GitHub Issue (recommend-resource.yml)"]
    end

    subgraph "Code Entity Space"
        CSV["THE_RESOURCES_TABLE_NEW.csv"]
        ID["Resource ID (e.g., docs-1444912b)"]
        TickerCSV["data/repo-ticker.csv"]
        TickerSVG["assets/repo-ticker.svg"]
    end

    UserConcept -->|"Submit"| Issue
    Issue -->|"Manual/Auto Entry"| CSV
    CSV -->|"Primary Key"| ID
    ID -->|"fetch_repo_ticker_data.py"| TickerCSV
    TickerCSV -->|"generate_ticker_svg.py"| TickerSVG
```
**Sources:** [data/repo-ticker.csv:1-10](), [THE_RESOURCES_TABLE_NEW.csv:1-10](), [.github/workflows/update-repo-ticker.yml:40-51](), [assets/repo-ticker.svg:48-56]()

---

## 3. Navigation and View Styles

The repository generates multiple "Alternative Views" to cater to different user preferences.

*   **Awesome Style**: The default view following the standard `awesome-list` format [README.md:5-7]().
*   **Extra Style**: A visually rich "Terminal" themed view with adaptive dark/light mode assets [README_ALTERNATIVES/README_AWESOME.md:7-7]().
*   **Classic Style**: A minimalist, text-heavy version of the list using ASCII-style logos [README_ALTERNATIVES/README_CLASSIC.md:18-21]().
*   **Flat View**: A non-hierarchical table view of resources, often sorted by specific metrics like `AZ` (Alphabetical) [README_ALTERNATIVES/README_AWESOME.md:9-9]().

### View Matrix (Category x Sort)
The system maintains a matrix of navigation files to allow users to pivot through the data using badge-based links [README_ALTERNATIVES/README_AWESOME.md:6-10]().

**Navigation Logic Diagram**
```mermaid
graph LR
    subgraph "Navigation Components"
        StyleBadges["assets/badge-style-*.svg"]
        NavigationAssets["assets/badge-sort-*.svg"]
    end

    subgraph "Generated Targets"
        Main["README.md"]
        Extra["README_ALTERNATIVES/README_EXTRA.md"]
        Classic["README_ALTERNATIVES/README_CLASSIC.md"]
        Flat["README_FLAT_ALL_AZ.md"]
    end

    StyleBadges --> Main
    StyleBadges --> Extra
    StyleBadges --> Classic
    StyleBadges --> Flat
    NavigationAssets --> Flat
```
**Sources:** [README_ALTERNATIVES/README_AWESOME.md:6-10](), [README_ALTERNATIVES/README_CLASSIC.md:6-12]()

---

## 4. Technical Jargon & Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **Δ (Delta)** | Change/Difference | Used in the ticker to show daily growth in GitHub stars/forks [data/repo-ticker.csv:1](). |
| **CI** | Continuous Integration | Automated workflows that validate data and regenerate assets [.github/workflows/update-repo-ticker.yml:57-57](). |
| **TOC** | Table of Contents | Automatically generated for the README files [README.md:39-66](). |
| **Legacy Resource** | Archived Resource | Resources from previous iterations of the list preserved in `README_ALTERNATIVES/` [README.md:11-12](). |
| **Ticker Strip** | SVG Animation Group | The `<g id="tickerItems">` element that performs the scrolling animation [assets/repo-ticker.svg:48-56](). |

**Sources:** [data/repo-ticker.csv:1](), [README.md:11-12](), [README.md:39-66](), [assets/repo-ticker.svg:48-56]()

---

## 5. Automated Validation & Governance

The repository uses automated systems to ensure link health and submission quality.

*   **Metric Rotation**: The `update-repo-ticker.yml` workflow rotates sampled repositories several times a day to ensure variety in the featured section [.github/workflows/update-repo-ticker.yml:5-6]().
*   **Data Backup**: The system automatically backs up `repo-ticker.csv` to `repo-ticker-previous.csv` before fetching new data to enable delta calculations [.github/workflows/update-repo-ticker.yml:31-38]().
*   **Freedom Funder**: A community initiative/badge supporting repository maintenance and social causes [README_ALTERNATIVES/README_CLASSIC.md:32-32]().

**Sources:** [.github/workflows/update-repo-ticker.yml:5-38](), [README_ALTERNATIVES/README_CLASSIC.md:32-32]()