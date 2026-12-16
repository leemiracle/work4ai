<!-- source: DeepWiki mcp.deepwiki.com · repo RunaCapital/awesome-oss-alternatives · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



## Purpose and Scope

This document provides a technical overview of the **awesome-oss-alternatives** repository, a curated catalog of open-source alternatives to commercial SaaS products. The repository maintains a dual-source data architecture where both human-readable (Markdown) and machine-readable (YAML) formats coexist and synchronize automatically through GitHub Actions workflows.

This page covers the repository's fundamental architecture, data model, and automation systems. For detailed information about specific subsystems, see:
- Data formats and schemas: [Data Model & Structure](#2)
- Synchronization mechanisms: [Automation & Synchronization System](#3)
- Contribution procedures: [Contributing to the List](#4)
- Website deployment: [Website & Deployment](#5)

## Repository Structure

The repository follows a file-based data architecture with no external databases or backend services. All data exists as static files in Git, processed and synchronized through Python scripts and GitHub Actions.

```mermaid
graph TB
    subgraph "Data Layer"
        README["README.md<br/>(Primary display format)"]
        YAML["submissions/*.yaml<br/>(Structured data files)"]
    end
    
    subgraph "Processing Layer"
        BUILD["build_readme.py"]
        SORT["sort.py"]
        CREATE["create_yamls.py"]
        ADD["add_company.py"]
    end
    
    subgraph "Automation Layer"
        WF1[".github/workflows/push_to_yaml.yaml"]
        WF2[".github/workflows/direct_merge_to_readme.yaml"]
        WF3[".github/workflows/push_to_readme.yaml"]
        WF4[".github/workflows/deploy.yml"]
    end
    
    subgraph "Presentation Layer"
        DOCUSAURUS["website/docusaurus.config.js"]
        GHPAGES["GitHub Pages Site"]
    end
    
    YAML -->|"triggers"| WF1
    WF1 -->|"executes"| BUILD
    BUILD -->|"regenerates"| README
    
    README -->|"triggers"| WF2
    README -->|"triggers"| WF3
    WF2 -->|"executes"| SORT
    WF3 -->|"executes"| SORT
    SORT -->|"pipes to"| CREATE
    CREATE -->|"generates"| YAML
    
    ADD -->|"modifies"| README
    
    README -->|"triggers"| WF4
    WF4 -->|"builds"| DOCUSAURUS
    DOCUSAURUS -->|"deploys to"| GHPAGES
```

**Sources:** [README.md:1-27](), [submissions/DocuSeal.yaml:1-10](), [submissions/CASE.yaml:1-10]()

## Data Model Architecture

The repository stores startup information in two synchronized formats:

### Primary Data Sources

| Format | Location | Purpose | Authoritative For |
|--------|----------|---------|-------------------|
| Markdown Table | `README.md` | Human browsing and GitHub display | Visual presentation |
| YAML Files | `submissions/*.yaml` | Structured data storage | Machine processing |

Each startup entry contains identical information in both formats. The YAML schema defines seven required fields:

```yaml
company_name: string
description: string
category: string
link: string (official website)
gh_link: string (GitHub repository URL)
alts_names: array of strings
alts_links: array of strings (URLs to competitors)
```

The README table presents this data in six columns: Category, Company, Description, GitHub Stars (dynamic badge), and Alternative to (combined from `alts_names` and `alts_links`).

**Sources:** [README.md:30-31](), [submissions/DocuSeal.yaml:1-10](), [submissions/Formbricks.yaml:1-14]()

## Bidirectional Synchronization System

The core architectural challenge is maintaining consistency between two data representations. The system solves this through GitHub Actions workflows that detect changes and trigger appropriate Python scripts.

```mermaid
stateDiagram-v2
    [*] --> YAMLFile: "Edit submissions/*.yaml"
    [*] --> READMEFile: "Edit README.md"
    
    YAMLFile --> push_to_yaml_workflow: "Git push detected"
    push_to_yaml_workflow --> build_readme_py: "Workflow executes script"
    build_readme_py --> README_updated: "Regenerate markdown table"
    README_updated --> [*]
    
    READMEFile --> push_to_readme_workflow: "Git push detected"
    push_to_readme_workflow --> sort_py: "Workflow executes script"
    sort_py --> create_yamls_py: "Pipe sorted data"
    create_yamls_py --> YAML_updated: "Generate YAML files"
    YAML_updated --> [*]
    
    note right of build_readme_py
        Reads all YAML files
        Sorts by category + name
        Generates markdown table
    end note
    
    note right of sort_py
        Parses README table
        Extracts entry data
        Alphabetically sorts
    end note
    
    note right of create_yamls_py
        Creates individual
        .yaml files in 
        submissions/ directory
    end note
```

**Sources:** [.github/workflows/push_to_yaml.yaml](), [.github/workflows/push_to_readme.yaml](), [.github/workflows/direct_merge_to_readme.yaml]()

### Workflow Trigger Mapping

| Trigger Event | Workflow File | Scripts Executed | Output |
|---------------|---------------|------------------|--------|
| Push to `submissions/*.yaml` | `push_to_yaml.yaml` | `build_readme.py` | `README.md` |
| PR merge with YAML changes | Similar to above | `build_readme.py` | `README.md` |
| Push to `README.md` | `push_to_readme.yaml` | `sort.py` → `create_yamls.py` | `submissions/*.yaml` |
| PR merge with README changes | `direct_merge_to_readme.yaml` | `sort.py` → `create_yamls.py` | `submissions/*.yaml` |

The workflows ensure that regardless of which format a contributor edits, both representations remain synchronized. This allows contributors to choose their preferred contribution method without creating data inconsistencies.

**Sources:** High-level architecture diagrams (Diagram 2: Bi-Directional Data Synchronization Flow)

## Processing Scripts

Three Python scripts form the synchronization engine:

### build_readme.py

This script implements the YAML-to-Markdown transformation:
- Reads all files matching `submissions/*.yaml`
- Parses YAML content using `pyyaml` library
- Groups entries by `category` field
- Sorts entries alphabetically within each category
- Generates markdown table rows with GitHub star badges
- Writes output to `README.md` between `<!-- BEGIN STARTUP LIST -->` and `<!-- END STARTUP LIST -->` markers

**Sources:** [README.md:28-29]()

### sort.py

This script extracts and normalizes data from the README table:
- Parses the markdown table in `README.md`
- Extracts company_name, category, description, links, and alternatives
- Alphabetically sorts all entries
- Outputs structured data for `create_yamls.py`

**Sources:** High-level architecture diagrams (Diagram 2)

### create_yamls.py

This script implements the Markdown-to-YAML transformation:
- Receives sorted data from `sort.py`
- Generates individual `.yaml` files in `submissions/` directory
- Ensures consistent YAML formatting with proper field ordering
- Handles multi-value fields (`alts_names`, `alts_links`) as arrays

**Sources:** High-level architecture diagrams (Diagram 2)

### add_company.py

A CLI helper script for local development:
- Prompts user for company information interactively
- Validates input data
- Formats entry according to table specification
- Inserts entry into `README.md` at correct alphabetical position

**Sources:** [CONTRIBUTING.md reference in README.md:17]()

## Inclusion Criteria and Data Validation

The repository enforces quality standards through review processes rather than automated validation. Entries must satisfy all criteria defined in [README.md:9-13]():

| Criterion | Requirement |
|-----------|-------------|
| Open-source foundation | Product strongly based on an open-source repository |
| Competitive positioning | Has well-known closed-source competitor solving similar problem |
| Company structure | Private for-profit company founded within last 10 years |
| Repository maturity | GitHub repository has 100+ stars |

These criteria are documented in `CONTRIBUTING.md` and enforced during manual pull request review.

**Sources:** [README.md:8-14]()

## Output Channels

The synchronized data powers two distinct presentation formats:

### GitHub README Display

The `README.md` file serves as the primary interface for users browsing the repository on GitHub. It includes:
- Awesome badge for discoverability
- Runa Capital branding and ROSS index link
- Sortable markdown table with dynamic GitHub star badges via shields.io
- Contribution guidelines link

**Sources:** [README.md:1-27]()

### Docusaurus Static Site

The `deploy.yml` workflow builds and publishes a Docusaurus v2 website to GitHub Pages:
- Triggered on pushes to `README.md` or website configuration changes
- Executes Node.js 18 build process
- Deploys static HTML/CSS/JS to GitHub Pages branch
- Site configuration in `website/docusaurus.config.js`

The Docusaurus site provides enhanced navigation, search functionality, and theming compared to the raw README view.

**Sources:** [README.md:4](), High-level architecture diagrams (Diagram 1)

## Technology Stack Summary

```mermaid
graph LR
    subgraph "Runtime Environments"
        PYTHON["Python 3.9+"]
        NODE["Node.js 18"]
    end
    
    subgraph "Core Dependencies"
        PYYAML["pyyaml<br/>(YAML parsing)"]
        DOCUSAURUS_PKG["@docusaurus/core"]
    end
    
    subgraph "External Services"
        SHIELDS["shields.io<br/>(Star badges)"]
        GHAPI["GitHub API<br/>(Star counts)"]
        GHPAGES_SVC["GitHub Pages<br/>(Hosting)"]
    end
    
    subgraph "Automation Platform"
        GHACTIONS["GitHub Actions"]
    end
    
    build_readme_py["build_readme.py"] --> PYTHON
    build_readme_py --> PYYAML
    
    create_yamls_py["create_yamls.py"] --> PYTHON
    create_yamls_py --> PYYAML
    
    deploy_yml[".github/workflows/deploy.yml"] --> GHACTIONS
    deploy_yml --> NODE
    deploy_yml --> DOCUSAURUS_PKG
    deploy_yml --> GHPAGES_SVC
    
    README_md["README.md"] --> SHIELDS
    SHIELDS --> GHAPI
```

**Sources:** High-level architecture diagrams (Diagram 4: Technology Stack and Component Dependencies)

The architecture prioritizes simplicity and zero operational overhead:
- **No databases** - All data in Git
- **No backend servers** - Static site generation only
- **No API keys required** - Public GitHub API and shields.io
- **No build dependencies for contributors** - Can edit via GitHub web UI

## Contribution Workflow Summary

Contributors can modify the catalog through three entry points:

1. **YAML Submission** - Create new `.yaml` file in `submissions/` directory (recommended method)
2. **Direct README Edit** - Modify table in `README.md` via GitHub web interface
3. **CLI Script** - Run `add_company.py` locally to generate formatted entry

All methods funnel through pull request review where maintainers verify inclusion criteria before merging. Post-merge, automation ensures both data formats update accordingly.

For detailed contribution procedures, see [Contributing to the List](#4).

**Sources:** [README.md:17](), High-level architecture diagrams (Diagram 3: Content Lifecycle and Stakeholder Interactions)

## Category Taxonomy

The repository organizes startups into 43+ functional categories including Auth & SSO, Backend as a Service, CMS, Cybersecurity, and others. Each category groups companies offering similar functionality, competing against the same commercial incumbents.

Categories are defined by the `category` field in YAML files and used as the first-level sort key in the README table. For complete category listing and examples, see [Category Taxonomy](#2.3).

**Sources:** [README.md:30-32](), [submissions/DocuSeal.yaml:5](), [submissions/CASE.yaml:5](), [submissions/Decap_CMS.yaml:5]()

---

