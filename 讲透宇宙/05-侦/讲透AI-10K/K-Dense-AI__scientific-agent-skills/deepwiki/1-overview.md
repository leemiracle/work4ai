<!-- source: DeepWiki mcp.deepwiki.com · repo K-Dense-AI/scientific-agent-skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/open-source-sponsors.md](docs/open-source-sponsors.md)
- [docs/skills.md](docs/skills.md)
- [plugin.json](plugin.json)
- [pyproject.toml](pyproject.toml)
- [skills/infographics/scripts/generate_infographic.py](skills/infographics/scripts/generate_infographic.py)
- [skills/latex-posters/scripts/generate_schematic.py](skills/latex-posters/scripts/generate_schematic.py)
- [skills/literature-review/scripts/generate_schematic.py](skills/literature-review/scripts/generate_schematic.py)
- [skills/scientific-schematics/scripts/generate_schematic.py](skills/scientific-schematics/scripts/generate_schematic.py)
- [skills/scientific-slides/scripts/generate_schematic.py](skills/scientific-slides/scripts/generate_schematic.py)
- [skills/scientific-slides/scripts/generate_slide_image.py](skills/scientific-slides/scripts/generate_slide_image.py)
- [tests/_meta/test_repo_contract.py](tests/_meta/test_repo_contract.py)
- [tests/run_all.py](tests/run_all.py)

</details>



Scientific Agent Skills is a comprehensive collection of **163 ready-to-use scientific and research skills** designed to transform AI coding agents into specialized research assistants [README.md:1-5](), [README.md:26](). These skills support complex, multi-step workflows across biology, chemistry, medicine, and engineering by providing curated documentation, code examples, and optimized execution paths [README.md:32]().

Originally developed for Claude, the repository now adheres to the open **[Agent Skills](https://agentskills.io/)** standard, making it compatible with any agent that supports the protocol, including **Cursor, Claude Code, Codex, and Google Antigravity** [README.md:11](), [README.md:17](). For users seeking a local-first experience, the **K-Dense BYOK** desktop application provides a full research workspace powered by these skills [README.md:19]().

## How It Works

The system bridges the gap between natural language research intent and executable scientific code. Each skill is a self-contained directory containing a `SKILL.md` specification that defines its capabilities, environment requirements, and YAML metadata (name, description, license, etc.) [AGENTS.md:34-41](), [AGENTS.md:77-86]().

### From Natural Language to Code Space

The following diagram illustrates how a researcher's high-level request is translated into specific code entities and external API calls within the Scientific Agent Skills framework.

**Research Workflow Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Find EGFR inhibitors'"] 
        B["'Analyze scRNA-seq data'"]
        C["'Search Treasury debt'"]
        D["'Track H5N1 mutations'"]
    end

    subgraph "Skill Orchestration (SKILL.md & YAML)"
        E["database-lookup"]
        F["scanpy"]
        G["usfiscaldata"]
        H["pathogen-variant-surveillance"]
    end

    subgraph "Code Entity Space (Implementation)"
        I["REST API Query (ChEMBL)"]
        J["import scanpy as sc"]
        K["api.fiscaldata.treasury.gov"]
        L["scripts/mutation_profile.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    F --> J
    G --> K
    H --> L
```
Sources: [README.md:26-46](), [docs/skills.md:3-13](), [AGENTS.md:12-14](), [docs/examples.md:115-119]()

## Core Components

The repository is organized into several primary functional areas:

| Category | Description | Count |
| :--- | :--- | :--- |
| **Databases** | Unified access to 78+ public REST APIs and specialized datasets like DepMap, PrimeKG, and Imaging Data Commons [docs/skills.md:3-9](). | 100+ |
| **Python Packages** | Curated documentation for 70+ libraries including RDKit, Scanpy, PyTorch Geometric, and Astropy [README.md:32-44](). | 70+ |
| **Integrations** | Programmatic interfaces for LIMS (Benchling), Lab Automation (Opentrons), and Cloud Genomics (LatchBio, DNAnexus) [docs/skills.md:15-18](), [README.md:45](). | 9 |
| **Analysis Tools** | Specialized tools for hypothesis generation, literature review, and scientific writing [README.md:46](). | 30+ |
| **Research/Clinical** | Tools for PK/PD modeling, regulatory compliance (ISO standards), and grant writing [README.md:36-38](). | 10+ |

Sources: [README.md:4-6](), [README.md:26](), [docs/skills.md:3-18]()

## System Architecture

The architecture relies on the `SKILL.md` frontmatter to inform the AI agent of available tools and constraints. The repository root functions as an **Agent Plugins** 1.0.0 package, containing a `plugin.json` manifest and the portable `skills/` tree [AGENTS.md:28-33]().

**Agent Execution Environment**
```mermaid
graph LR
    subgraph "Agent Runtime"
        Agent["AI Agent (Cursor/Claude Code)"]
        Tools["Tool Execution (uv/Python 3.13+)"]
    end

    subgraph "Repository Structure"
        direction TB
        Config["pyproject.toml / uv.lock"]
        SkillDir["skills/"]
        Tests["tests/run_all.py"]
    end

    Agent -- "Reads SKILL.md Metadata" --> SkillDir
    Agent -- "Invokes Python/Bash" --> Tools
    Tools -- "Loads Dependencies" --> Config
    Tests -- "Isolated uv Environments" --> SkillDir
    Tests -- "Contract Validation" --> Meta["tests/_meta/"]
```
Sources: [pyproject.toml:1-6](), [AGENTS.md:34-41](), [tests/run_all.py:1-30](), [tests/_meta/test_repo_contract.py:1-13]()

## Navigation Guide

This wiki is organized into major sections covering the installation, architecture, and domain-specific applications of the skills.

*   **[Getting Started & Installation](#1.1)**: Step-by-step guide to installing skills via `npx skills add` and configuring your environment (uv, Python ≥3.13) [README.md:11](), [pyproject.toml:6]().
*   **[Skill Architecture & SKILL.md Specification](#1.2)**: Technical deep dive into the YAML metadata, frontmatter requirements, and the directory layout for scripts and assets [AGENTS.md:34-45](), [AGENTS.md:113-132]().
*   **[Real-World Workflow Examples](#1.3)**: Practical demonstrations of multi-skill workflows, such as EGFR inhibitor discovery and pathogen surveillance [docs/examples.md:1-17](), [docs/examples.md:115-119]().
*   **[Scientific Databases & Data Access](#2)**: Details on the unified `database-lookup` gateway and specialized skills like `depmap`, `primekg`, and `ncats-arax` [docs/skills.md:5-9]().
*   **[Scientific Python Packages](#3)**: Documentation for optimized package skills across bioinformatics, cheminformatics, ML, and physics [README.md:32-44]().
*   **[Scientific Integrations](#4)**: Guides for Benchling, Opentrons, DNAnexus, and GPU acceleration via RAPIDS [docs/skills.md:15-18]().
*   **[Scientific Communication & Writing](#5)**: Tools for publication-quality figures, citation management, and systematic literature reviews [README.md:46]().
*   **[Scientific Thinking & Research Intelligence](#6)**: Skills for hypothesis generation, critical thinking (GRADE/Cochrane), and AI-powered web search [README.md:54-55]().
*   **[Clinical & Healthcare Skills](#7)**: Focus on healthcare AI (PyHealth), medical imaging (DICOM), and regulatory compliance (ISO 13485, ICH Q2) [README.md:36-38]().
*   **[Security, CI/CD & Repository Infrastructure](#9)**: Overview of the automated security scanning pipeline and the `tests/_meta` repository contract validator [tests/_meta/test_repo_contract.py:1-13]().

Sources: [README.md:1-56](), [docs/skills.md:1-18](), [AGENTS.md:1-65](), [docs/examples.md:1-110]()

---

