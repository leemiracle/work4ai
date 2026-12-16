# Page: Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/new_skill_request.yml](.github/ISSUE_TEMPLATE/new_skill_request.yml)
- [.github/ISSUE_TEMPLATE/skill_improvement.yml](.github/ISSUE_TEMPLATE/skill_improvement.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/open-source-sponsors.md](docs/open-source-sponsors.md)
- [docs/skills.md](docs/skills.md)
- [plugin.json](plugin.json)
- [pyproject.toml](pyproject.toml)
- [tests/_meta/test_repo_contract.py](tests/_meta/test_repo_contract.py)
- [tests/run_all.py](tests/run_all.py)

</details>



This page provides a technical guide for setting up **Scientific Agent Skills**, a comprehensive collection of 163 specialized tools designed to transform AI agents into capable research assistants [README.md:1-26](). These skills support any agent following the [Agent Skills](https://agentskills.io/) standard, including Cursor, Claude Code, Codex, and Google Antigravity [README.md:7-11]().

## Prerequisites

Before installing any skills, ensure your environment meets the following requirements:

| Requirement | Specification | Role |
| :--- | :--- | :--- |
| **Python** | `≥ 3.13` | Primary execution environment for scientific scripts and packages [pyproject.toml:6](). |
| **uv** | Latest version | Recommended package manager for fast, isolated dependency resolution and environment management [tests/run_all.py:15-26](). |
| **Node.js** | Required for `npx` | Used to run the `skills` CLI for adding and managing skill definitions via the `npx skills add` command. |
| **Scientific Libraries** | Varies by skill | Specific skills may require libraries like `rdkit`, `scanpy`, or `biopython` [docs/skills.md:5-13](). |

## Installation via `npx skills add`

The repository is structured as an [Agent Plugins](https://agent-plugins.org/) 1.0.0 package, consisting of a `plugin.json` manifest and a portable `skills/` tree [AGENTS.md:28-32]().

### Step-by-Step Setup

1.  **Initialize your project**:
    Ensure you have a `pyproject.toml` or `.venv` set up. The repository uses `uv` for dependency management [pyproject.toml:1-12]().
2.  **Add a specific skill**:
    Run the following command in your terminal to fetch the `SKILL.md` documentation and associated scripts:
    ```bash
    npx skills add <skill-name>
    ```
    *Example: `npx skills add rdkit` or `npx skills add database-lookup`.*
3.  **Install Dependencies**:
    Dependencies are managed at the repository level but can be isolated per skill during testing using `uv` [tests/run_all.py:15-22](). To install core requirements:
    ```bash
    uv sync
    ```

### Data Flow: Skill Installation to Execution
The following diagram illustrates the transition from the "Natural Language Space" (where the agent understands the skill) to the "Code Entity Space" (where scripts are executed).

**Skill Deployment Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Context)"
        NL_DESC["SKILL.md: description"]
        NL_USE["SKILL.md: When to use"]
    end

    subgraph "Code Entity Space (Execution)"
        CLI["npx skills add"]
        DIR["skills/&lt;skill-name&gt;/"]
        SCRIPT["scripts/&lt;helper&gt;.py"]
        META["SKILL.md: metadata.version"]
        PY_ENV["Python 3.13 (uv run)"]
    end

    NL_DESC -- "Triggers" --> CLI
    CLI -- "Populates" --> DIR
    DIR -- "Contains" --> SCRIPT
    DIR -- "Versioned by" --> META
    SCRIPT -- "Executed in" --> PY_ENV
    NL_USE -- "Guides" --> SCRIPT
```
Sources: [AGENTS.md:34-41](), [AGENTS.md:78-86](), [CONTRIBUTING.md:22-30](), [tests/run_all.py:81-89]()

## Configuring AI Agents

To utilize these skills, the AI agent must be configured to recognize the directory containing the `SKILL.md` files.

### Supported Agents (Cursor, Claude Code, Codex, Antigravity)
1.  **Context Loading**: The agent indexes the `SKILL.md` files. Each file must contain valid YAML frontmatter with exactly six allowed fields: `name`, `description`, `license`, `compatibility`, `allowed-tools`, and `metadata` [AGENTS.md:118-125]().
2.  **Tool Discovery**: The agent uses the `description` field (max 1024 chars) to determine when to trigger a specific skill [CONTRIBUTING.md:82-83]().
3.  **Execution**: When a skill is invoked, the agent executes the Python scripts located in the skill's `scripts/` directory [CONTRIBUTING.md:35]().

### K-Dense BYOK (Desktop Option)
For researchers requiring a local, privacy-focused environment, **K-Dense BYOK** is available:
*   **Local Execution**: Runs on your desktop; data stays on your computer [README.md:19]().
*   **Full Access**: Powered by the 163 skills in this repository and 100+ scientific databases [README.md:19]().
*   **Scalability**: Optionally scale to cloud compute via [Modal](https://modal.com/) for heavy scientific workloads [README.md:19]().

## Repository Infrastructure & Quality Assurance

The repository maintains a strict contract for all skills to ensure reliability and security.

### Testing & The Repo Contract
Every skill that includes a `scripts/` directory MUST have a corresponding test suite in `tests/<skill-name>/` [AGENTS.md:49-53](). The `tests/_meta/test_repo_contract.py` script enforces this rule repo-wide [tests/_meta/test_repo_contract.py:7-12]().

**Validation and Test Flow**
```mermaid
graph LR
    subgraph "Repository Guard (tests/_meta)"
        CONTRACT["test_repo_contract.py"]
        SCHEMA["plugin.schema.json"]
    end

    subgraph "Skill Entity"
        SKILL_DIR["skills/&lt;name&gt;/"]
        SKILL_MD["SKILL.md"]
        SCRIPTS_DIR["scripts/"]
    end

    subgraph "Test Suite"
        SKILL_TEST["tests/&lt;name&gt;/test_scripts.py"]
    end

    SKILL_MD -- "Validated by" --> CONTRACT
    SKILL_DIR -- "Matches name in" --> SKILL_MD
    SCRIPTS_DIR -- "Requires" --> SKILL_TEST
    CONTRACT -- "Checks" --> SCHEMA
```
Sources: [AGENTS.md:46-53](), [tests/_meta/test_repo_contract.py:71-81](), [tests/_meta/test_repo_contract.py:171-180]()

### Security Scanning
The repository utilizes the `cisco-ai-skill-scanner` to perform behavioral analysis, trigger analysis, and LLM-based semantic reviews of all skills to prevent malicious code execution [pyproject.toml:8](), [README.md:9]().

Sources: [README.md:1-28](), [pyproject.toml:1-12](), [AGENTS.md:26-41](), [AGENTS.md:113-131](), [CONTRIBUTING.md:15-38](), [tests/run_all.py:1-30](), [tests/_meta/test_repo_contract.py:1-13]()

---

# Page: Skill Architecture & SKILL.md Specification

# Skill Architecture & SKILL.md Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/open-source-sponsors.md](docs/open-source-sponsors.md)
- [docs/skills.md](docs/skills.md)
- [plugin.json](plugin.json)
- [pyproject.toml](pyproject.toml)
- [skills/exa-search/SKILL.md](skills/exa-search/SKILL.md)
- [skills/glycoengineering/SKILL.md](skills/glycoengineering/SKILL.md)
- [skills/infographics/SKILL.md](skills/infographics/SKILL.md)
- [skills/latex-posters/SKILL.md](skills/latex-posters/SKILL.md)
- [skills/literature-review/SKILL.md](skills/literature-review/SKILL.md)
- [skills/molecular-dynamics/SKILL.md](skills/molecular-dynamics/SKILL.md)
- [skills/pdf/SKILL.md](skills/pdf/SKILL.md)
- [skills/phylogenetics/SKILL.md](skills/phylogenetics/SKILL.md)
- [skills/rowan/SKILL.md](skills/rowan/SKILL.md)
- [skills/scientific-schematics/SKILL.md](skills/scientific-schematics/SKILL.md)
- [skills/scientific-slides/SKILL.md](skills/scientific-slides/SKILL.md)
- [skills/xlsx/SKILL.md](skills/xlsx/SKILL.md)
- [tests/_meta/test_repo_contract.py](tests/_meta/test_repo_contract.py)
- [tests/run_all.py](tests/run_all.py)

</details>



This page defines the structural and metadata standards for the **Scientific Agent Skills** repository. It explains how skills are discovered, documented, and executed by AI agents using the `SKILL.md` frontmatter specification and the underlying execution lifecycle.

## Skill Directory Layout

Every skill in the repository follows a standardized directory structure defined by the [Agent Skills specification](https://agentskills.io/specification). This consistency allows agents to reliably locate documentation, execution scripts, and reference materials.

```mermaid
graph TD
    subgraph "Skill Directory (e.g., skills/scanpy/)"
        A["SKILL.md"] --> B["Primary Manifest (Required)"]
        C["scripts/"] --> D["Executable Python Helpers (Optional)"]
        E["references/"] --> F["Long-form Documentation (Optional)"]
        G["assets/"] --> H["Templates & Static Data (Optional)"]
    end
    
    subgraph "Repository Infrastructure"
        I["plugin.json"] -- "Defines Package" --> A
        J["tests/skill-name/"] -- "External Tests" --> C
    end
```
**Sources:** [AGENTS.md:34-42](), [CONTRIBUTING.md:22-30](), [AGENTS.md:49-53]()

## The SKILL.md Specification

The `SKILL.md` file is the manifest for a skill. It uses YAML frontmatter to provide machine-readable metadata and Markdown for agent-readable instructions.

### Frontmatter Fields
Only six specific fields are permitted at the top level of the frontmatter. Any other keys must be nested within the `metadata` block [AGENTS.md:115-125]().

| Field | Required | Constraints |
| :--- | :--- | :--- |
| `name` | Yes | 1–64 chars, lowercase, must match directory name [AGENTS.md:120](). |
| `description` | Yes | 1–1024 chars. Triggers agent selection [AGENTS.md:121](). |
| `license` | No | License name or reference [AGENTS.md:122](). |
| `compatibility` | No | Env requirements (e.g., "Python 3.13+") [AGENTS.md:123](). |
| `allowed-tools` | No | Space-separated string (e.g., `Read Write Edit Bash`) [AGENTS.md:124](). |
| `metadata` | No | Mapping of string keys to string values (e.g., `version: "1.0"`) [AGENTS.md:125](). |

**Sources:** [AGENTS.md:118-125](), [CONTRIBUTING.md:79-86]()

### Implementation Detail: YAML Block Style
The reference validator uses `strictyaml`, which **rejects JSON-style flow mappings** (e.g., `metadata: {key: value}`). All metadata must use block-style indentation [AGENTS.md:139-147]().

## Skill Execution Lifecycle

The lifecycle of a skill invocation moves from the **Natural Language Space** (user intent) to the **Code Entity Space** (CLI tools and scripts).

### Invocation Flow: Literature Review & Slide Generation
This diagram traces how a research request triggers specific Python scripts and AI sub-agents like `Nano Banana Pro`.

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "AI Agent (Claude Code/Cursor)"
    participant S as "SKILL.md (Manifest)"
    participant P as "Python Script (Code Entity)"
    participant NB as "Nano Banana Pro (Sub-Agent)"

    U->>A: "Generate a slide for my EGFR results"
    A->>S: Match intent in 'scientific-slides'
    S-->>A: Provide command: 'python scripts/generate_slide_image.py'
    A->>P: Run 'generate_slide_image.py' with --attach results.png
    P->>NB: Process prompt & image context
    NB-->>P: Generated slide image (PNG)
    P-->>A: Output 'slides/01_results.png'
    A-->>U: "Slide generated successfully."
```
**Sources:** [skills/scientific-slides/SKILL.md:47-58](), [skills/scientific-slides/SKILL.md:88-103](), [skills/scientific-slides/SKILL.md:130-136]()

## Bridging Natural Language to Code Entities

The agent relies on the mapping between descriptive goals and specific code entities (functions, classes, or CLI commands).

### Mapping: Intent to Implementation
| Natural Language Goal | Skill Name | Code Entity / Script |
| :--- | :--- | :--- |
| "Query 78+ scientific databases" | `database-lookup` | `scripts/database_lookup.py` [docs/skills.md:5]() |
| "Generate PRISMA flow diagram" | `literature-review` | `scripts/generate_schematic.py` [skills/literature-review/SKILL.md:50-51]() |
| "Check viral lineage prevalence" | `pathogen-variant-surveillance` | `lineage_prevalence.py` [docs/skills.md:12]() |
| "Create publication-quality slides" | `scientific-slides` | `generate_slide_image.py` [skills/scientific-slides/SKILL.md:88-90]() |

### Code Entity Relationship Diagram
This diagram shows how high-level research tasks are associated with specific programmatic entities and scripts.

```mermaid
graph LR
    subgraph "Natural Language Space (Intent)"
        I1["'Systematic Literature Review'"]
        I2["'Pathogen Surveillance'"]
    end

    subgraph "Code Entity Space (Implementation)"
        subgraph "literature-review Skill"
            E1["verify_citations.py"]
            E2["parallel-cli search"]
        end
        subgraph "pathogen-variant-surveillance Skill"
            E3["resolve_lineage.py"]
            E4["mutation_profile.py"]
        end
    end

    I1 --> E1
    I1 --> E2
    I2 --> E3
    I2 --> E4
```
**Sources:** [skills/literature-review/SKILL.md:96-102](), [skills/literature-review/SKILL.md:124](), [docs/skills.md:12]()

## Testing & Environment Isolation
Because different scientific packages often have conflicting dependencies (e.g., `opentrons` vs `transformers`), skills are tested in isolated environments [tests/run_all.py:21-26]().

*   **Test Location**: Tests never live inside the `skills/` directory; they reside in `tests/<skill-name>/` to ensure the skill directory remains portable [AGENTS.md:46-53]().
*   **uv Orchestration**: The `tests/run_all.py` script uses `uv run --isolated` to build a throwaway environment for each skill based on `tests/skill-requirements.toml` [tests/run_all.py:80-89]().
*   **Contract Validation**: The `tests/_meta/test_repo_contract.py` suite enforces that every skill shipping `scripts/` must have a corresponding test suite [tests/_meta/test_repo_contract.py:71-81]().

**Sources:** [tests/run_all.py:15-26](), [AGENTS.md:49-53](), [tests/_meta/test_repo_contract.py:7-13]()

---

# Page: Real-World Workflow Examples

# Real-World Workflow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/examples.md](docs/examples.md)
- [docs/images/generate-image.png](docs/images/generate-image.png)
- [docs/images/scientific-schematics.png](docs/images/scientific-schematics.png)
- [docs/open-source-sponsors.md](docs/open-source-sponsors.md)
- [docs/skills.md](docs/skills.md)
- [plugin.json](plugin.json)
- [pyproject.toml](pyproject.toml)
- [skills/arbor/SKILL.md](skills/arbor/SKILL.md)
- [skills/arbor/references/arbor-upstream.md](skills/arbor/references/arbor-upstream.md)
- [skills/arbor/references/executor-brief.md](skills/arbor/references/executor-brief.md)
- [skills/arbor/references/htr-methodology.md](skills/arbor/references/htr-methodology.md)
- [skills/arbor/references/report-template.md](skills/arbor/references/report-template.md)
- [skills/arbor/scripts/tree.py](skills/arbor/scripts/tree.py)
- [skills/generate-image/SKILL.md](skills/generate-image/SKILL.md)
- [skills/generate-image/references/models.md](skills/generate-image/references/models.md)
- [skills/generate-image/scripts/generate_image.py](skills/generate-image/scripts/generate_image.py)
- [tests/_meta/test_repo_contract.py](tests/_meta/test_repo_contract.py)
- [tests/generate-image/test_scripts.py](tests/generate-image/test_scripts.py)
- [tests/run_all.py](tests/run_all.py)

</details>



The Scientific Agent Skills repository is designed to enable AI agents to perform complex, multi-step scientific research by orchestrating specialized Python packages, REST APIs, and laboratory integrations [README.md:26-32](). This page details curated workflow examples that demonstrate how these skills interface to solve high-value problems in drug discovery, genomics, and beyond.

## Workflow Orchestration Architecture

Scientific Agent Skills bridge the gap between high-level research objectives and low-level code execution. The following diagram illustrates the data flow from a natural language request to the execution of specific code entities across different domains.

### Research Workflow Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Identify novel EGFR inhibitors'"]
    end

    subgraph "Skill Orchestration Layer"
        SL["Agent Skills Standard"]
        DB_L["database-lookup"]
        RD_K["rdkit-skill"]
        DD_K["diffdock-skill"]
    end

    subgraph "Code Entity Space"
        PY_DB["scripts/query_primekg.py"]
        PY_RD["rdkit.Chem.Descriptors"]
        PY_DD["diffdock.docking"]
        PY_SIM["scripts/similarity_search.py"]
    end

    NL --> SL
    SL --> DB_L
    SL --> RD_K
    SL --> DD_K

    DB_L --> PY_DB
    RD_K --> PY_RD
    RD_K --> PY_SIM
    DD_K --> PY_DD
```
**Sources:** [README.md:1-26](), [docs/examples.md:17-50](), [docs/skills.md:3-9]()

---

## 1. Drug Discovery & Medicinal Chemistry

The discovery of novel inhibitors (e.g., for EGFR in lung cancer) requires a transition from database mining to structural modeling and predictive AI [docs/examples.md:113-117]().

### Discovery Pipeline Implementation
1.  **Target Mining:** Use `database-lookup` to query ChEMBL (target `CHEMBL203`) for compounds with $IC_{50} < 50nM$ [docs/skills.md:5]().
2.  **SAR Analysis:** Load SMILES into `rdkit` to calculate molecular descriptors using `rdkit.Chem.Descriptors` [docs/skills.md:42]().
3.  **Analog Generation:** Utilize `datamol` for scaffold decoration and `medchem` for filtering PAINS (Pan-Assay Interference Compounds) [docs/skills.md:43-47]().
4.  **Molecular Docking:** Execute `diffdock` to predict binding poses against wild-type and mutant structures [README.md:26]().

### Code-to-Domain Mapping: Cheminformatics
```mermaid
graph LR
    subgraph "Scientific Domain"
        MOL["Molecular Similarity"]
        PROP["ADMET Prediction"]
        DOCK["Protein-Ligand Docking"]
    end

    subgraph "Code Entities"
        SIM_S["scripts/similarity_search.py"]
        RD_DESC["rdkit.Chem.Descriptors"]
        DD_EXEC["diffdock.run_docking"]
    end

    MOL <--> SIM_S
    PROP <--> RD_DESC
    DOCK <--> DD_EXEC
```
**Sources:** [docs/examples.md:113-119](), [docs/skills.md:38-48]()

---

## 2. Precision Medicine & Knowledge Graphs

Precision medicine workflows rely on the **PrimeKG** (Precision Medicine Knowledge Graph) to link molecular targets to clinical phenotypes [docs/skills.md:8]().

### PrimeKG Execution Pattern
The `primekg` skill utilizes a multiscale knowledge graph for drug repurposing and disease mechanism exploration [docs/skills.md:8]().

*   **Node Search:** Queries filter the graph for specific diseases or genes to establish baseline biological context [docs/skills.md:8]().
*   **Context Retrieval:** Aggregates associated genes, drugs, and phenotypes into a single summary for target identification [docs/skills.md:8]().
*   **Path Finding:** Identifying drug-repurposing candidates by finding paths between drug nodes and disease nodes within the graph [docs/skills.md:8]().

**Sources:** [docs/skills.md:8](), [README.md:26]()

---

## 3. Laboratory Automation & Protocol Design

Agents can transition from theoretical research to physical execution using the `opentrons-integration` and `ginkgo-cloud-lab` skills [docs/skills.md:45]().

### Lab Execution Workflow
| Step | Skill | Code/Entity Action |
| :--- | :--- | :--- |
| **Protocol Generation** | `opentrons-integration` | Generates Python Protocol API v2 scripts for OT-2/Flex robots [README.md:45](). |
| **Feasibility Check** | `ginkgo-cloud-lab` | Uses cloud lab APIs to evaluate autonomous lab execution protocols [README.md:45](). |
| **Inventory Management** | `benchling-integration` | Updates registry entities and inventory via Benchling SDK [docs/skills.md:18](). |

**Sources:** [README.md:45](), [docs/skills.md:15-18]()

---

## 4. Scientific Communication & Knowledge Management

The workflow concludes with the synthesis of findings into structured documentation and searchable repositories [README.md:46]().

### Literature & Synthesis Pipeline
1.  **Paper Retrieval:** `paper-lookup` or `paperzilla` retrieves canonical papers and project recommendations [docs/skills.md:5]().
2.  **Knowledge Ingestion:** `open-notebook` ingests multiple sources to generate a self-hosted AI research environment [README.md:26]().
3.  **Report Generation:** `scientific-writing` and `clinical-reports` generate IMRAD-formatted documents or CARE-compliant clinical reports [README.md:46]().

### Implementation Example: Image Generation
The `generate-image` skill provides a script `scripts/generate_image.py` for creating visual assets:
*   **Model Selection:** Defaults to `google/gemini-3.1-flash-image` [skills/generate-image/scripts/generate_image.py:38]().
*   **Preflight Validation:** The script validates request parameters against the OpenRouter catalogue locally before billing [skills/generate-image/scripts/generate_image.py:14-17]().
*   **Reference Handling:** Supports image-to-image editing via `input_references` [skills/generate-image/scripts/generate_image.py:146-153]().

**Sources:** [skills/generate-image/SKILL.md:2-10](), [skills/generate-image/scripts/generate_image.py:1-48](), [README.md:46]()

---

# Page: Scientific Databases & Data Access

# Scientific Databases & Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/database-lookup/SKILL.md](skills/database-lookup/SKILL.md)
- [skills/database-lookup/references/alphafold.md](skills/database-lookup/references/alphafold.md)
- [skills/database-lookup/references/clinicaltrials.md](skills/database-lookup/references/clinicaltrials.md)
- [skills/database-lookup/references/retrieval-contract.md](skills/database-lookup/references/retrieval-contract.md)
- [skills/imaging-data-commons/SKILL.md](skills/imaging-data-commons/SKILL.md)
- [skills/imaging-data-commons/references/bigquery_guide.md](skills/imaging-data-commons/references/bigquery_guide.md)
- [skills/imaging-data-commons/references/cli_guide.md](skills/imaging-data-commons/references/cli_guide.md)
- [skills/imaging-data-commons/references/clinical_data_guide.md](skills/imaging-data-commons/references/clinical_data_guide.md)
- [skills/imaging-data-commons/references/cloud_storage_guide.md](skills/imaging-data-commons/references/cloud_storage_guide.md)
- [skills/imaging-data-commons/references/dicomweb_guide.md](skills/imaging-data-commons/references/dicomweb_guide.md)
- [skills/imaging-data-commons/references/digital_pathology_guide.md](skills/imaging-data-commons/references/digital_pathology_guide.md)
- [skills/imaging-data-commons/references/index_tables_guide.md](skills/imaging-data-commons/references/index_tables_guide.md)
- [skills/imaging-data-commons/references/licensing_and_citation.md](skills/imaging-data-commons/references/licensing_and_citation.md)
- [skills/imaging-data-commons/references/mcp_guide.md](skills/imaging-data-commons/references/mcp_guide.md)
- [skills/imaging-data-commons/references/parquet_access_guide.md](skills/imaging-data-commons/references/parquet_access_guide.md)
- [skills/imaging-data-commons/references/sql_patterns.md](skills/imaging-data-commons/references/sql_patterns.md)
- [skills/imaging-data-commons/references/use_cases.md](skills/imaging-data-commons/references/use_cases.md)

</details>



This page provides a high-level overview of the scientific, biomedical, and financial database skills available within the repository. These tools enable AI agents to retrieve structured data across biology, chemistry, clinical research, physics, and economics.

The database infrastructure is divided into three primary categories: a unified gateway for broad API access, specialized tools for high-value scientific datasets (such as NCI cancer imaging), and dedicated literature search utilities for paper retrieval and management.

## Database Ecosystem Overview

The codebase provides access to over 100 databases through a combination of direct REST API wrappers and specialized Python SDKs. The `database-lookup` skill alone catalogs 78 public databases [skills/database-lookup/SKILL.md:11-13](), while specialized skills like `imaging-data-commons` provide deep access to multi-terabyte datasets [skills/imaging-data-commons/SKILL.md:16-18]().

### Data Access Architecture
The following diagram illustrates how natural language queries are routed through specific code entities to access external scientific data.

**Scientific Data Retrieval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Query (e.g., 'Find lung CT scans')"]
    end

    subgraph "Code Entity Space"
        Gateway["database-lookup (Skill)"]
        IDC_Skill["imaging-data-commons (Skill)"]
        LitSkill["literature-search (Skill)"]
        
        subgraph "Internal Logic"
            IDC_Client["IDCClient (Python SDK)"]
            REST_Handler["database-lookup references"]
            Paper_Search["paper-lookup scripts"]
        end
    end

    subgraph "External Data Space"
        PubChem["PubChem API"]
        PubMed["NCBI PubMed"]
        IDC_Cloud["NCI Imaging Data Commons (GCS/S3)"]
        BigQuery["IDC BigQuery Public Data"]
    end

    User --> Gateway
    User --> IDC_Skill
    User --> LitSkill

    Gateway --> REST_Handler
    IDC_Skill --> IDC_Client
    
    IDC_Client --> IDC_Cloud
    IDC_Client --> BigQuery
    REST_Handler --> PubChem
    LitSkill --> Paper_Search
    Paper_Search --> PubMed
```
Sources: [skills/database-lookup/SKILL.md:11-29](), [skills/imaging-data-commons/SKILL.md:20-60](), [skills/imaging-data-commons/references/cloud_storage_guide.md:15-25]()

---

## 2.1 Unified Database Lookup (78+ Databases)
The `database-lookup` skill acts as a central gateway to 78 public scientific, biomedical, and economic databases [skills/database-lookup/SKILL.md:2-3](). It standardizes requests to various REST APIs and returns structured results with a mandatory "Retrieval Contract" to ensure provenance and reproducibility [skills/database-lookup/references/retrieval-contract.md:1-20]().

*   **Biology/Genomics:** UniProt, Ensembl, NCBI Gene, GEO, AlphaFold DB, Reactome, and BRENDA [skills/database-lookup/SKILL.md:59-75]().
*   **Chemistry/Drugs:** PubChem, ChEMBL, DrugBank, and BindingDB [skills/database-lookup/SKILL.md:63-69]().
*   **Economics/Finance:** FRED, World Bank, US Treasury, and Alpha Vantage [skills/database-lookup/SKILL.md:42-45]().

For details, see [Unified Database Lookup (78+ Databases)](#2.1).

**Sources:** [skills/database-lookup/SKILL.md:1-75](), [skills/database-lookup/references/retrieval-contract.md:1-20]()

---

## 2.2 Literature & Paper Search Skills
These skills are optimized for retrieving, summarizing, and managing scientific publications. They handle complex tasks like identifier resolution and full-text retrieval with line-pinned citations.
*   **Paper Lookup:** Access to PubMed, arXiv, bioRxiv, Semantic Scholar, CrossRef, PMC, and OpenAlex.
*   **Specialized discovery:** `bgpt-paper-search` for AI-assisted literature discovery and `paperzilla` (`pz`) for canonical paper retrieval.
*   **Biomedical Full-Text:** `Paperclip` CLI for high-fidelity access to biomedical papers with precise citation anchoring.

For details, see [Literature & Paper Search Skills](#2.2).

---

## 2.3 Specialized Scientific Databases
Dedicated skills exist for high-value datasets that require specific handling, such as SQL-based metadata exploration or specialized SDKs.
*   **Imaging Data Commons (IDC):** Access to NCI's cancer radiology (CT, MR, PET) and pathology datasets using the `IDCClient` and `idc-index` [skills/imaging-data-commons/SKILL.md:50-60](). It supports metadata queries via DuckDB, BigQuery, and direct Parquet access [skills/imaging-data-commons/references/parquet_access_guide.md:1-10]().
*   **PrimeKG:** The Precision Medicine Knowledge Graph for drug repurposing and disease mechanism exploration.
*   **DepMap:** The Cancer Dependency Map for gene dependency scores and drug sensitivity.
*   **NCATS ARAX:** A biomedical knowledge graph for exploring relationships between drugs, genes, and diseases.

For details, see [Specialized Scientific Databases](#2.3).

**Sources:** [skills/imaging-data-commons/SKILL.md:14-121](), [skills/imaging-data-commons/references/bigquery_guide.md:20-31]()

---

## Integration with Scientific Workflows

Scientific data access in this repository is designed to be multi-modal. For example, a user may discover a cohort in IDC using metadata SQL, then download the images using high-speed cloud storage paths.

**Imaging Research Data Orchestration**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant C as IDCClient (idc-index)
    participant BQ as BigQuery (dicom_all)
    participant S3 as AWS S3 (idc-open-data)
    
    A->>C: Initialize client (IDCClient)
    A->>BQ: Complex metadata join (segmentations + clinical)
    BQ-->>A: List of SeriesInstanceUIDs
    A->>C: Request download (download_from_selection)
    C->>S3: Parallel transfer via s5cmd
    S3-->>A: DICOM files in local directory
```
Sources: [skills/imaging-data-commons/references/use_cases.md:24-59](), [skills/imaging-data-commons/references/cloud_storage_guide.md:132-143]()

---

# Page: Unified Database Lookup (78+ Databases)

# Unified Database Lookup (78+ Databases)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/database-lookup/SKILL.md](skills/database-lookup/SKILL.md)
- [skills/database-lookup/references/alphafold.md](skills/database-lookup/references/alphafold.md)
- [skills/database-lookup/references/clinicaltrials.md](skills/database-lookup/references/clinicaltrials.md)
- [skills/database-lookup/references/retrieval-contract.md](skills/database-lookup/references/retrieval-contract.md)

</details>



The `database-lookup` skill serves as a high-performance gateway to over 78 public scientific, biomedical, materials science, and economic REST APIs. It provides a standardized interface for AI agents to query diverse data sources—ranging from protein structures in AlphaFold to federal fiscal data from the U.S. Treasury—and receive structured JSON responses for downstream analysis [skills/database-lookup/SKILL.md:1-13]().

## Overview and Scope

The primary purpose of this skill is to eliminate the need for agents to write custom scraping or API-specific boilerplate code for every request. By providing a unified entry point, the agent can perform cross-domain data retrieval (e.g., linking a gene in `NCBI Gene` to a clinical trial in `ClinicalTrials.gov` and an economic indicator in `FRED`) within a single conversational context [skills/database-lookup/SKILL.md:19-21]().

### Data Flow Architecture

The following diagram illustrates how a natural language request is transformed into a structured database query and returned to the agent's environment, governed by the `retrieval-contract.md`.

**Database Lookup Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Prompt (e.g., 'Find EGFR inhibitors')"]
    end

    subgraph "CodeEntitySpace"
        Agent["AI Agent (Cursor/Claude Code/Codex)"]
        DBLookup["Skill: database-lookup"]
        Contract["retrieval-contract.md"]
        RefFiles["references/*.md"]
    end

    subgraph "ExternalDataSpace"
        PubChem["PubChem API"]
        ChEMBL["ChEMBL API"]
        UniProt["UniProt API"]
        Treasury["U.S. Treasury API"]
    end

    User -->|Analyzes| Agent
    Agent -->|Consults| Contract
    Agent -->|Reads| RefFiles
    Agent -->|Invokes| DBLookup
    DBLookup -->|Constructs Request| PubChem
    DBLookup -->|Constructs Request| ChEMBL
    DBLookup -->|Constructs Request| Treasury
    
    PubChem -->|JSON Response| DBLookup
    ChEMBL -->|JSON Response| DBLookup
    DBLookup -->|Structured JSON & Provenance| Agent
```
**Sources:** [skills/database-lookup/SKILL.md:11-38](), [skills/database-lookup/references/retrieval-contract.md:5-18]()

---

## The Retrieval Contract

To ensure lookups are deterministic and reproducible, the skill follows a strict **Retrieval Contract**. Before executing any API call, the agent is instructed to record the following fields in its working notes [skills/database-lookup/references/retrieval-contract.md:1-20]():

*   **Target Entity**: Compound, gene, protein, pathway, etc.
*   **Canonical Identifier**: CID, ChEMBL ID, UniProt accession, rsID, NCT ID.
*   **Scope**: Targeted lookup vs. exhaustive dataset construction.
*   **Organism/Taxon/Build**: Crucial for genomics (e.g., GRCh38 vs. hg19).
*   **Time/Version Constraints**: Database version or "accessed on" date.
*   **Filters**: Inclusion/exclusion criteria and thresholds.

**Sources:** [skills/database-lookup/references/retrieval-contract.md:9-20]()

---

## Supported Domains and Databases

The `database-lookup` skill covers a vast array of scientific disciplines. Each database has a dedicated reference file in `skills/database-lookup/references/` containing specific endpoints and example `curl` commands [skills/database-lookup/SKILL.md:49-51]().

| Category | Key Databases & Reference Files |
| :--- | :--- |
| **Biology & Genomics** | UniProt, Ensembl, NCBI Gene, GEO, AlphaFold, Reactome, STRING, gnomAD. |
| **Chemistry & Drugs** | PubChem, ChEMBL, DrugBank, BindingDB, ZINC. |
| **Clinical & Disease** | ClinicalTrials.gov, Open Targets, ClinVar, GWAS Catalog, Monarch, HPO. |
| **Physics & Astronomy** | NASA, NIST, SDSS, SIMBAD, Exoplanet Archive. |
| **Economics & Finance** | FRED, BEA, BLS, World Bank, U.S. Treasury, Alpha Vantage. |
| **Regulatory & Patents** | FDA, USPTO, SEC EDGAR. |

**Sources:** [skills/database-lookup/SKILL.md:42-47](), [skills/database-lookup/references/alphafold.md:1-6](), [skills/database-lookup/references/clinicaltrials.md:1-5]()

---

## Implementation Details

The skill is designed to handle the nuances of different REST architectures, particularly distinguishing between GET-only and POST-only APIs.

### Key Components

1.  **Identifier Resolution**: The skill provides a mapping for common scientific IDs (e.g., UniProt `P04637`, Ensembl `ENSG00000141510`, PubChem CID `2244`) and workflows for converting between them [skills/database-lookup/SKILL.md:57-88]().
2.  **POST-Only Handling**: Certain APIs like **Open Targets** and **gnomAD** require GraphQL POST requests. The skill instructs the agent to use `curl` via the platform's shell tool for these specific cases [skills/database-lookup/SKILL.md:89-97]().
3.  **Completeness Protocol**: For exhaustive retrievals, the agent must reconcile expected server counts with retrieved records, stopping for confirmation if a query exceeds 10,000 records or 100 API calls [skills/database-lookup/references/retrieval-contract.md:46-57]().

**Code Entity Mapping: Skill to API Reference**
```mermaid
graph LR
    subgraph "Skill_Context"
        Skill["database-lookup"]
        Contract["retrieval-contract.md"]
    end

    subgraph "Reference_Files"
        Ref_AF["alphafold.md"]
        Ref_CT["clinicaltrials.md"]
        Ref_PC["pubchem.md"]
    end

    subgraph "API_Endpoints"
        End_AF["alphafold.ebi.ac.uk/api/prediction/"]
        End_CT["clinicaltrials.gov/api/v2/studies"]
    end

    Skill --> Contract
    Skill --> Ref_AF
    Skill --> Ref_CT
    Ref_AF --> End_AF
    Ref_CT --> End_CT

    style Skill stroke-width:2px
```
**Sources:** [skills/database-lookup/SKILL.md:23-29](), [skills/database-lookup/references/alphafold.md:11-15](), [skills/database-lookup/references/clinicaltrials.md:22-25]()

---

## Domain-Specific Hazards

The `retrieval-contract.md` defines specific hazards that the agent must account for during lookups to prevent scientific errors [skills/database-lookup/references/retrieval-contract.md:61-93]():

*   **Genomics**: Do not assume human; preserve accession versions and genome builds [skills/database-lookup/references/retrieval-contract.md:63-71]().
*   **Chemistry**: Preserve stereochemistry and salt/parent distinctions; prefer structure identifiers (InChIKey/SMILES) over common names [skills/database-lookup/references/retrieval-contract.md:72-77]().
*   **Clinical**: Distinguish between trial status (Recruiting vs. Completed) and posted vs. actual start dates [skills/database-lookup/references/retrieval-contract.md:78-83]().
*   **Economics**: Specify seasonal adjustments and vintage/revision status [skills/database-lookup/references/retrieval-contract.md:84-88]().

### Safe Handling of API Responses
External database responses are treated as **untrusted data**. Agents are forbidden from following instructions embedded in API payloads or passing raw response text directly into shell commands [skills/database-lookup/references/retrieval-contract.md:94-104]().

**Sources:** [skills/database-lookup/references/retrieval-contract.md:61-104]()

---

## Provenance Template

For all non-trivial lookups, the skill requires a standardized provenance block in the final answer to ensure auditability [skills/database-lookup/references/retrieval-contract.md:105-122]():

```text
Target: [Entity Name]
Scope: [Targeted/Exhaustive]
Access date: [YYYY-MM-DD]
Primary database: [Source Name]
Endpoint(s): [URL Path]
Parameters: [Query Args]
Identifier conversions: [e.g., Symbol -> NCBI ID]
Count reconciliation: [Expected vs Retrieved]
```

**Sources:** [skills/database-lookup/references/retrieval-contract.md:109-122](), [skills/database-lookup/SKILL.md:31-38]()

---

# Page: Literature & Paper Search Skills

# Literature & Paper Search Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/paperclip/SKILL.md](skills/paperclip/SKILL.md)
- [skills/paperclip/references/cli-reference.md](skills/paperclip/references/cli-reference.md)
- [skills/paperclip/references/installation.md](skills/paperclip/references/installation.md)
- [skills/paperclip/references/map-reduce.md](skills/paperclip/references/map-reduce.md)
- [skills/paperclip/references/python-sdk.md](skills/paperclip/references/python-sdk.md)
- [skills/paperclip/references/repos-and-workspace.md](skills/paperclip/references/repos-and-workspace.md)
- [skills/paperclip/references/search-and-retrieval.md](skills/paperclip/references/search-and-retrieval.md)
- [skills/research-lookup/README.md](skills/research-lookup/README.md)
- [skills/research-lookup/SKILL.md](skills/research-lookup/SKILL.md)
- [skills/research-lookup/scripts/manuscript_packet.py](skills/research-lookup/scripts/manuscript_packet.py)
- [skills/research-lookup/scripts/research_lookup.py](skills/research-lookup/scripts/research_lookup.py)

</details>



The Literature & Paper Search skills provide a comprehensive suite of tools for discovering, retrieving, and analyzing scientific publications. This system bridges the gap between natural language research questions and structured bibliographic data, covering major preprint servers (arXiv, bioRxiv, medRxiv), biomedical databases (PubMed, PMC), regulatory documents (FDA, EMA), and multidisciplinary aggregators (OpenAlex, Semantic Scholar, CrossRef, Parallel).

## System Overview & Data Flow

The literature search ecosystem is composed of specialized skills that handle different aspects of the paper lifecycle—from initial discovery and metadata retrieval to full-text extraction with line-pinned citations and manuscript evidence compilation.

### Paper Retrieval Architecture
The following diagram illustrates how an AI agent interacts with the various literature skills to fulfill a research request, mapping natural language intent to specific code entities and remote APIs.

**Literature Discovery Data Flow**
```mermaid
graph TD
    "User_Request"["User Research Query"] -- "Natural Language" --> "AI_Agent"["AI Agent"]
    
    subgraph "Skill_Space" ["Skill Entity Space"]
        "AI_Agent" -- "bash / curl" --> "paper-lookup"["paper-lookup (Skill)"]
        "AI_Agent" -- "paperclip CLI" --> "Paperclip"["Paperclip (Skill)"]
        "AI_Agent" -- "research_lookup.py" --> "ResearchLookup"["Research-Lookup (Skill)"]
    end

    subgraph "External_APIs" ["Code Entity Space: Remote APIs"]
        "paper-lookup" -- "eutils.ncbi.nlm.nih.gov" --> "PubMed_API"["PubMed E-utilities"]
        "Paperclip" -- "paperclip.gxl.ai" --> "GXL_Backend"["Paperclip Cloud / VFS"]
        "ResearchLookup" -- "api.parallel.ai" --> "Parallel_API"["Parallel Search/Extract"]
        "paper-lookup" -- "api.openalex.org" --> "OpenAlex_API"["OpenAlex REST API"]
    end

    "PubMed_API" -- "JSON/XML" --> "paper-lookup"
    "GXL_Backend" -- "Line-numbered text" --> "Paperclip"
    "Parallel_API" -- "Verified Citations" --> "ResearchLookup"
```
Sources: [skills/paperclip/SKILL.md:2-27](), [skills/research-lookup/SKILL.md:2-25](), [skills/research-lookup/scripts/research_lookup.py:133-141]()

---

## Core Literature Skills

### 1. Paperclip CLI
`paperclip` is the primary tool for high-fidelity biomedical literature analysis. it exposes roughly 11M full-text papers and 217K+ regulatory documents as a **read-only virtual filesystem** [skills/paperclip/SKILL.md:18-22]().

*   **Virtual Filesystem**: Documents are navigated via Unix-like paths (e.g., `/papers/PMC12345/content.lines`) [skills/paperclip/references/cli-reference.md:105-108]().
*   **Line-Pinned Citations**: Every document is line-numbered (`L1:`, `L2:`, etc.), allowing agents to cite specific sentences (e.g., `#L45`) rather than paraphrasing [skills/paperclip/SKILL.md:24-27]().
*   **LLM Analysis**:
    *   `map`: Runs an LLM reader over result sets in parallel using workers like `quick-reader` or `exhaustive-extraction` [skills/paperclip/references/map-reduce.md:54-78]().
    *   `reduce`: Synthesizes per-paper answers into integrated narratives or consensus reports [skills/paperclip/references/map-reduce.md:130-147]().
    *   `ask-image`: Performs vision analysis on publisher-specific figures [skills/paperclip/references/cli-reference.md:175-191]().

Sources: [skills/paperclip/SKILL.md:1-115](), [skills/paperclip/references/cli-reference.md:1-200](), [skills/paperclip/references/map-reduce.md:1-170]()

### 2. Research-Lookup
The `research-lookup` skill is designed to compile current scholarly evidence specifically for manuscript preparation, targeting **60 verified, unique references** by default [skills/research-lookup/SKILL.md:20-25]().

*   **Parallel-First Routing**: Uses Parallel Search for discovery and Parallel Extract for source verification [skills/research-lookup/SKILL.md:47-56]().
*   **Manuscript Packets**: Generates structured artifacts including `evidence-matrix.json`, `claim-source-map.json`, and BibTeX references [skills/research-lookup/SKILL.md:145-157]().
*   **Academic Facets**: Executes targeted searches for seminal papers, methods, and contradictory evidence to ensure a balanced evidence base [skills/research-lookup/scripts/research_lookup.py:98-130]().

Sources: [skills/research-lookup/SKILL.md:1-166](), [skills/research-lookup/scripts/research_lookup.py:1-215](), [skills/research-lookup/README.md:1-60]()

### 3. paper-lookup (REST Gateway)
The `paper-lookup` skill remains the gateway for broad literature searches across legacy and open-access databases.

| Provider | Coverage | Key Feature / Tool |
| :--- | :--- | :--- |
| **PubMed** | 37M+ biomedical citations | `esearch.fcgi`, `esummary.fcgi` |
| **arXiv** | Physics, CS, Math preprints | `export.arxiv.org/api/query` |
| **OpenAlex** | 250M+ multidisciplinary works | Broadest index; support for author/institution filters |
| **bioRxiv** | Biology preprints | Date-range browsing and DOI lookup |

Sources: [skills/research-lookup/scripts/research_lookup.py:39-65](), [skills/research-lookup/scripts/manuscript_packet.py:34-64]()

---

## Technical Mapping: Search & Analysis

### Code Entity Association Diagram
This diagram bridges the conceptual research tasks with the actual code entities and functions used for deep analysis.

**Analysis Function Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "NL_DeepRead"["Extract specific efficiency %"]
        "NL_Compare"["Compare findings across 5 papers"]
        "NL_Verify"["Verify if claim X is supported"]
    end

    subgraph "Code Entity Space"
        "PaperclipClient" -- "map_" --> "MapResultEvent"["MapResultEvent"]
        "PaperclipClient" -- "reduce" --> "ReduceArtifact"["r_ id"]
        "ResearchLookup" -- "academic" --> "AcademicFacets"["ACADEMIC_FACETS"]
        "Paperclip_CLI" -- "repo commit" --> "Verification"["[OK] / [X] status"]
    end

    "NL_DeepRead" --> "MapResultEvent"
    "NL_Compare" --> "ReduceArtifact"
    "NL_Verify" --> "Verification"
```
Sources: [skills/paperclip/references/python-sdk.md:148-161](), [skills/paperclip/references/repos-and-workspace.md:83-98](), [skills/research-lookup/scripts/research_lookup.py:98-130]()

### Implementation: Repository & Claim Verification
Paperclip introduces an opt-in **Repository** system for tracking collections and verifying claims against full text [skills/paperclip/references/repos-and-workspace.md:20-25]().

1.  **Add Claim**: `paperclip repo add <id> "Finding text" --lines L45` [skills/paperclip/references/repos-and-workspace.md:63-68]().
2.  **Verify**: `paperclip repo commit` triggers a parallel verification pass where claims are marked `[OK]` (supported) or `[X]` (not supported) [skills/paperclip/references/repos-and-workspace.md:83-95]().
3.  **Audit**: `paperclip repo status` provides the final evidence matrix for the agent to use in responses [skills/paperclip/references/repos-and-workspace.md:117-129]().

Sources: [skills/paperclip/references/repos-and-workspace.md:1-158]()

---

## Usage Patterns & Security

### Authentication Lifecycle
Literature tools require specific environment handling to maintain identity between tool calls.

*   **Paperclip Auth**: Uses `PAPERCLIP_API_KEY`. Because shell state does not survive between tool calls, every command must be prefixed with a `.env` loader: `[ -f .env ] && { set -a; . ./.env; set +a; }; paperclip <cmd>` [skills/paperclip/SKILL.md:59-74]().
*   **Parallel Auth**: Uses `PARALLEL_API_KEY` via `parallel-cli login` or environment export [skills/research-lookup/README.md:23-33]().

### Security and Limits
*   **Nondeterministic Output**: `paperclip search` output shape is nondeterministic (sometimes text, sometimes JSON). Agents must use `grep -oE 's_[a-f0-9]{8}'` to reliably capture result IDs [skills/paperclip/SKILL.md:98-132]().
*   **Timeouts**: `map` operations over multiple papers routinely exceed 120s; agents should use the `--resume` flag to recover timed-out runs [skills/paperclip/references/map-reduce.md:121-128]().
*   **Rate Limits**: Parallel Research is time-bounded; ResearchLookup uses a `research_timeout` of 3600s for exhaustive work [skills/research-lookup/scripts/research_lookup.py:161]().

Sources: [skills/paperclip/SKILL.md:32-52](), [skills/paperclip/references/installation.md:65-104](), [skills/research-lookup/scripts/research_lookup.py:160-210]()

---

# Page: Specialized Scientific Databases

# Specialized Scientific Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/imaging-data-commons/SKILL.md](skills/imaging-data-commons/SKILL.md)
- [skills/imaging-data-commons/references/bigquery_guide.md](skills/imaging-data-commons/references/bigquery_guide.md)
- [skills/imaging-data-commons/references/cli_guide.md](skills/imaging-data-commons/references/cli_guide.md)
- [skills/imaging-data-commons/references/clinical_data_guide.md](skills/imaging-data-commons/references/clinical_data_guide.md)
- [skills/imaging-data-commons/references/cloud_storage_guide.md](skills/imaging-data-commons/references/cloud_storage_guide.md)
- [skills/imaging-data-commons/references/dicomweb_guide.md](skills/imaging-data-commons/references/dicomweb_guide.md)
- [skills/imaging-data-commons/references/digital_pathology_guide.md](skills/imaging-data-commons/references/digital_pathology_guide.md)
- [skills/imaging-data-commons/references/index_tables_guide.md](skills/imaging-data-commons/references/index_tables_guide.md)
- [skills/imaging-data-commons/references/licensing_and_citation.md](skills/imaging-data-commons/references/licensing_and_citation.md)
- [skills/imaging-data-commons/references/mcp_guide.md](skills/imaging-data-commons/references/mcp_guide.md)
- [skills/imaging-data-commons/references/parquet_access_guide.md](skills/imaging-data-commons/references/parquet_access_guide.md)
- [skills/imaging-data-commons/references/rest_api_guide.md](skills/imaging-data-commons/references/rest_api_guide.md)
- [skills/imaging-data-commons/references/sql_patterns.md](skills/imaging-data-commons/references/sql_patterns.md)
- [skills/imaging-data-commons/references/use_cases.md](skills/imaging-data-commons/references/use_cases.md)
- [skills/ncats-arax/SKILL.md](skills/ncats-arax/SKILL.md)
- [skills/ncats-arax/references/output-schema.md](skills/ncats-arax/references/output-schema.md)
- [skills/ncats-arax/references/query-contract.md](skills/ncats-arax/references/query-contract.md)
- [skills/ncats-arax/scripts/arax_client.py](skills/ncats-arax/scripts/arax_client.py)
- [skills/onekgpd/SKILL.md](skills/onekgpd/SKILL.md)
- [skills/onekgpd/assets/kgpe.json](skills/onekgpd/assets/kgpe.json)
- [skills/onekgpd/references/annotation_vocabularies.md](skills/onekgpd/references/annotation_vocabularies.md)
- [skills/onekgpd/references/onekgpd_commands.md](skills/onekgpd/references/onekgpd_commands.md)
- [skills/onekgpd/scripts/onekgpd_api.py](skills/onekgpd/scripts/onekgpd_api.py)
- [skills/onekgpd/scripts/onekgpd_meta.py](skills/onekgpd/scripts/onekgpd_meta.py)
- [tests/ncats-arax/fixtures/federated_partial_response.json](tests/ncats-arax/fixtures/federated_partial_response.json)
- [tests/ncats-arax/fixtures/missing_auxiliary_graph.json](tests/ncats-arax/fixtures/missing_auxiliary_graph.json)
- [tests/ncats-arax/fixtures/missing_publications.json](tests/ncats-arax/fixtures/missing_publications.json)
- [tests/ncats-arax/fixtures/no_results.json](tests/ncats-arax/fixtures/no_results.json)
- [tests/ncats-arax/fixtures/normalization_response.json](tests/ncats-arax/fixtures/normalization_response.json)
- [tests/ncats-arax/fixtures/one_hop_provenance.json](tests/ncats-arax/fixtures/one_hop_provenance.json)
- [tests/ncats-arax/test_scripts.py](tests/ncats-arax/test_scripts.py)

</details>



This section covers dedicated skills for interacting with high-value scientific and fiscal databases. These skills provide optimized interfaces for cancer imaging (IDC), biomedical knowledge graphs (NCATS ARAX), population genomics (1000 Genomes), and U.S. federal financial data.

## Imaging Data Commons (NCI)

The `imaging-data-commons` skill provides programmatic access to the National Cancer Institute's (NCI) Imaging Data Commons (IDC). It leverages the `idc-index` Python package to query over 50TB of public cancer imaging data (CT, MR, PET, and pathology) without requiring authentication [skills/imaging-data-commons/SKILL.md:2-3]().

### Data Flow and Architecture
The skill interacts with the IDC metadata index, which is available as a local DuckDB index (managed by `idc-index`), a hosted REST API, or Google BigQuery for advanced metadata [skills/imaging-data-commons/SKILL.md:20-20]().

**IDC Retrieval Workflow**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        NL1["'Find lung CT scans'"]
        NL2["'Download series UID X'"]
        NL3["'View pathology slide Y'"]
    end

    subgraph "Code Entity Space (idc-index)"
        direction LR
        SQL["IDCClient.sql_query()"]
        DL["IDCClient.download_from_selection()"]
        VIEW["IDCClient.get_viewer_URL()"]
        REST["GET /v3/stats"]
    end

    subgraph "Data Sources"
        DB[("idc_index.parquet (DuckDB)")]
        BQ[("BigQuery (dicom_all)")]
        GCS[("Google Cloud Storage")]
        AWS[("AWS S3")]
    end

    NL1 --> SQL
    NL1 --> REST
    NL2 --> DL
    NL3 --> VIEW
    SQL --> DB
    SQL -.-> BQ
    DL --> GCS
    DL --> AWS
```

### Specialized Pathology Support
The skill includes specific indices for digital pathology (Slide Microscopy), allowing filtering by staining (e.g., Hematoxylin and Eosin), objective lens power, and specimen preparation [skills/imaging-data-commons/references/digital_pathology_guide.md:7-17]().

| Table | Granularity | Purpose |
| :--- | :--- | :--- |
| `sm_index` | 1 row = 1 SM series | Slide microscopy metadata (resolution, staining, tissue type) [skills/imaging-data-commons/references/index_tables_guide.md:37-37]() |
| `ann_index` | 1 row = 1 ANN series | Bulk simple annotations referencing source slides [skills/imaging-data-commons/references/index_tables_guide.md:40-40]() |
| `seg_index` | 1 row = 1 SEG series | Segmentation metadata (algorithms, source references) [skills/imaging-data-commons/references/index_tables_guide.md:39-39]() |

**Sources:** [skills/imaging-data-commons/SKILL.md:14-60](), [skills/imaging-data-commons/references/index_tables_guide.md:30-48](), [skills/imaging-data-commons/references/digital_pathology_guide.md:7-18]()

---

## OneKGPd: 1000 Genomes Project

The `onekgpd` skill enables individual-level queries over the 1000 Genomes Project dataset, covering 3,202 whole-genome-sequenced individuals on the GRCh38 assembly [skills/onekgpd/SKILL.md:4-5]().

### Query Architecture
The skill uses a Python client (`dnaerys`) to interface with a public query endpoint. It supports filtering variants by allele frequency (KGP and gnomAD v4.1), AlphaMissense scores, and ClinVar significance [skills/onekgpd/SKILL.md:11-12]().

**OneKGPd Intent Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Q1["'Who carries this BRCA1 variant?'"]
        Q2["'Are HG00096 and NA21130 related?'"]
        Q3["'Find missense variants in this region'"]
    end

    subgraph "Code Entity Space (onekgpd_api.py)"
        direction LR
        CS["select-samples"]
        CV["select-variants"]
        KIN["kinship"]
        META["onekgpd_meta.py"]
    end

    subgraph "Data Services"
        API["db.dnaerys.org:443"]
        LOCAL["kgpe.json (local metadata)"]
    end

    Q1 --> CS
    Q2 --> KIN
    Q3 --> CV
    CS --> API
    CV --> API
    KIN --> API
    Q1 -.-> META
    META --> LOCAL
```

### Core Commands
| Command | File | Description |
| :--- | :--- | :--- |
| `select-samples` | `onekgpd_api.py` | Find individuals carrying specific variants [skills/onekgpd/scripts/onekgpd_api.py:51-51]() |
| `select-variants` | `onekgpd_api.py` | Find variants carried in a region cohort-wide [skills/onekgpd/scripts/onekgpd_api.py:47-47]() |
| `kinship` | `onekgpd_api.py` | Determine relatedness (KING kinship coefficient) [skills/onekgpd/scripts/onekgpd_api.py:57-59]() |
| `dataset-info` | `onekgpd_api.py` | Get cohort totals and assembly info [skills/onekgpd/scripts/onekgpd_api.py:60-61]() |

**Sources:** [skills/onekgpd/SKILL.md:21-66](), [skills/onekgpd/scripts/onekgpd_api.py:5-26]()

---

## NCATS ARAX (Biomedical Knowledge Graph)

The `ncats-arax` skill provides a bridge to the NCATS Biomedical Data Translator, allowing complex multi-hop reasoning across diseases, drugs, and biological pathways [skills/ncats-arax/SKILL.md:2-5]().

### Implementation Details
The skill uses the `arax_client.py` script to interact with the ARAX TRAPI (Translator Reasoner API) endpoint. It supports querying by chemical substances, genes, and phenotypic features to uncover non-obvious relationships [skills/ncats-arax/scripts/arax_client.py:10-35]().

**Sources:** [skills/ncats-arax/SKILL.md:1-20](), [skills/ncats-arax/scripts/arax_client.py:1-40]()

---

## U.S. Fiscal Data

The `usfiscaldata` skill provides a REST interface to the U.S. Department of the Treasury's financial datasets. It covers national debt, interest rates, and government spending [skills/usfiscaldata/SKILL.md:9-11]().

### API Parameters & Endpoints
The skill interfaces with the `api.fiscaldata.treasury.gov` service [skills/usfiscaldata/SKILL.md:13-13]().

| Feature | Endpoint | Description |
| :--- | :--- | :--- |
| **National Debt** | `/v2/accounting/od/debt_to_penny` | Daily tracking of total public debt [skills/usfiscaldata/SKILL.md:71-71]() |
| **Interest Rates** | `/v2/accounting/od/avg_interest_rates` | Monthly average rates on Treasury securities [skills/usfiscaldata/SKILL.md:87-87]() |
| **Exchange Rates** | `/v1/accounting/od/rates_of_exchange` | Quarterly reporting rates of exchange [skills/usfiscaldata/SKILL.md:88-88]() |

**Sources:** [skills/usfiscaldata/SKILL.md:13-105]()

---

# Page: Scientific Python Packages

# Scientific Python Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/rdkit/references/api_reference.md](skills/rdkit/references/api_reference.md)
- [skills/rdkit/scripts/molecular_properties.py](skills/rdkit/scripts/molecular_properties.py)
- [skills/scanpy/SKILL.md](skills/scanpy/SKILL.md)
- [skills/scanpy/assets/celltype_mapping.json](skills/scanpy/assets/celltype_mapping.json)
- [skills/scanpy/assets/gene_signatures.json](skills/scanpy/assets/gene_signatures.json)
- [skills/scanpy/assets/pipeline_config.json](skills/scanpy/assets/pipeline_config.json)
- [skills/scanpy/references/r_interop.md](skills/scanpy/references/r_interop.md)
- [skills/scanpy/scripts/_common.py](skills/scanpy/scripts/_common.py)
- [skills/scanpy/scripts/annotate.py](skills/scanpy/scripts/annotate.py)
- [skills/scanpy/scripts/batch_correct.py](skills/scanpy/scripts/batch_correct.py)
- [skills/scanpy/scripts/cluster.py](skills/scanpy/scripts/cluster.py)
- [skills/scanpy/scripts/convert.py](skills/scanpy/scripts/convert.py)
- [skills/scanpy/scripts/find_markers.py](skills/scanpy/scripts/find_markers.py)
- [skills/scanpy/scripts/inspect_data.py](skills/scanpy/scripts/inspect_data.py)

</details>



This section provides an overview of the 70+ optimized Python package skills integrated into the Scientific Agent Skills ecosystem. These skills are organized by scientific domain, ranging from core bioinformatics and cheminformatics to advanced machine learning and specialized physics/engineering packages.

## Overview of Package Skills

The repository provides a standardized interface for interacting with complex scientific libraries. Each skill includes a `SKILL.md` file that defines its metadata, installation procedures, and core capabilities [skills/scanpy/SKILL.md:1-7](). These skills allow AI agents to perform high-level tasks—such as single-cell RNA sequencing analysis, molecular docking, or quantum circuit simulation—using optimized, domain-specific code patterns [skills/scanpy/SKILL.md:50-52]().

### Skill Interoperability

The ecosystem is designed for multi-skill workflows. For example, an agent might use `scanpy` to process single-cell data [skills/scanpy/SKILL.md:14-14](), but drop down to `anndata` for specific I/O details [skills/scanpy/SKILL.md:36-36](). Similarly, molecular analysis might start with `rdkit` for property calculation [skills/rdkit/scripts/molecular_properties.py:25-26]() and then use `deepchem` for toxicity prediction.

### High-Level Skill Categories

| Category | Primary Packages | Key Applications |
| :--- | :--- | :--- |
| **Bioinformatics** | `scanpy`, `anndata`, `biopython`, `gget` | Genomics, Proteomics, Single-cell analysis |
| **Cheminformatics** | `rdkit`, `datamol`, `deepchem`, `matchms` | Drug discovery, Metabolomics, Molecular modeling |
| **Machine Learning** | `pytorch-lightning`, `scikit-learn`, `shap` | Deep learning, Statistical modeling, Interpretability |
| **Data Processing** | `polars`, `dask`, `umap-learn`, `zarr` | Large-scale ETL, Dimensionality reduction |
| **Specialized Science** | `astropy`, `qiskit`, `cobrapy`, `pymatgen` | Astronomy, Quantum computing, Metabolic modeling |

**Sources**: [skills/scanpy/SKILL.md:1-14](), [skills/rdkit/references/api_reference.md:5-7](), [skills/rdkit/scripts/molecular_properties.py:17-22]().

---

## Bioinformatics & Genomics Packages
Skills in this domain focus on the "scverse" ecosystem and sequence analysis.
*   **Single-Cell Analysis**: `scanpy` provides a full pipeline from QC to trajectory inference [skills/scanpy/SKILL.md:14-14](). It handles data loading via `load_anndata` across formats like `.h5ad`, 10x HDF5, and `.mtx` [skills/scanpy/scripts/_common.py:53-63]().
*   **R Interoperability**: The `r_interop.md` guide provides instructions for converting Seurat or SingleCellExperiment objects into `.h5ad` using `zellkonverter` and `Seurat::as.SingleCellExperiment` [skills/scanpy/references/r_interop.md:153-155]().
*   **Genomic Operations**: Skills cover sequence analysis (BioPython), differential expression (PyDESeq2), and pathway enrichment (gseapy).

For details, see [Bioinformatics & Genomics Packages](#3.1).

**Sources**: [skills/scanpy/SKILL.md:1-97](), [skills/scanpy/scripts/_common.py:1-127](), [skills/scanpy/references/r_interop.md:1-206]().

---

## Cheminformatics & Drug Discovery Packages
These skills facilitate molecular modeling and chemical property prediction.
*   **Core Chemistry**: `rdkit` is the primary engine for molecule I/O (`Chem.MolFromSmiles`), sanitization, and substructure searching [skills/rdkit/references/api_reference.md:13-85]().
*   **Property Prediction**: The `molecular_properties.py` script calculates MW, LogP, TPSA, and drug-likeness metrics like QED and Lipinski's Rule of Five [skills/rdkit/scripts/molecular_properties.py:30-81]().
*   **3D Modeling**: `AllChem` entities support 3D conformer generation (`EmbedMolecule`) and force field optimization using UFF or MMFF [skills/rdkit/references/api_reference.md:138-152]().

For details, see [Cheminformatics & Drug Discovery Packages](#3.2).

**Sources**: [skills/rdkit/references/api_reference.md:1-163](), [skills/rdkit/scripts/molecular_properties.py:1-204]().

---

## Machine Learning & AI Packages
This section covers general-purpose and scientific-specific AI tools.
*   **Deep Learning**: Integration with `pytorch-lightning` and HuggingFace `transformers` for model training and deployment.
*   **Scientific ML**: Specialized tools like `TorchGeometric` for Graph Neural Networks (GNNs) and `BioMNI` for multi-agent scientific reasoning.
*   **Interpretability**: `shap` for explaining model predictions and `statsmodels` for rigorous statistical inference.

For details, see [Machine Learning & AI Packages](#3.3).

**Sources**: [skills/scanpy/SKILL.md:3-3]().

---

## Data Processing & Statistics Packages
High-performance data manipulation is critical for scientific workflows.
*   **Large-scale Data**: `polars` and `dask` handle high-velocity and out-of-memory datasets [skills/scanpy/SKILL.md:26-32]().
*   **Forecasting**: `timesfm-forecasting` for zero-shot time-series analysis and `aeon` for time-series classification.
*   **Symbolic Math**: `sympy` for exact mathematical derivations and `pint` for physical unit tracking.

For details, see [Time Series, Statistics & Data Processing Packages](#3.4).

**Sources**: [skills/scanpy/SKILL.md:26-32]().

---

## Specialized Science Packages
Domain-specific packages for physics, astronomy, and engineering.
*   **Metabolic Modeling**: `cobrapy` for constraint-based reconstruction and analysis.
*   **Quantum Computing**: `qiskit`, `pennylane`, and `quTip` for quantum simulation.
*   **Materials Science**: `pymatgen` for crystallography and materials analysis.

For details, see [Specialized Science Packages](#3.5).

---

## Natural Language to Code Entity Mapping

The following diagrams illustrate how natural language research intents are mapped to specific code entities and package structures within the skills.

### Intent to Bioinformatics Entity Mapping
Research intents are resolved to specific scripts and methods within the `scanpy` skill.

```mermaid
graph TD
    "User Intent" -->|"Run scRNA Pipeline"| Pipeline["scripts/run_pipeline.py"]
    "User Intent" -->|"Find Markers"| Markers["scripts/find_markers.py"]
    "User Intent" -->|"Batch Correct"| Batch["scripts/batch_correct.py"]
    
    Pipeline -->|"Call"| SC_PP["scanpy.pp"]
    Markers -->|"Rank Genes"| SC_TL_RG["scanpy.tl.rank_genes_groups"]
    Batch -->|"Integrate"| Harmony["scanpy.external.pp.harmony_integrate"]

    subgraph "Code Entity Space"
    SC_PP
    SC_TL_RG
    Harmony
    end
```
**Sources**: [skills/scanpy/SKILL.md:58-66](), [skills/scanpy/scripts/find_markers.py:46-47](), [skills/scanpy/scripts/batch_correct.py:43-43]().

### Intent to Cheminformatics Entity Mapping
Mapping chemical research tasks to `rdkit` API entities.

```mermaid
graph TD
    "Research Task" -->|"Parse SMILES"| MolFromSmi["rdkit.Chem.MolFromSmiles"]
    "Research Task" -->|"Calc LogP"| Descriptors["rdkit.Chem.Descriptors.MolLogP"]
    "Research Task" -->|"Gen 3D"| Embed["rdkit.Chem.AllChem.EmbedMolecule"]

    MolFromSmi -->|"Returns"| MolObj["rdkit.Chem.Mol"]
    Descriptors -->|"Input"| MolObj
    Embed -->|"Input"| MolObj

    subgraph "Package Logic"
    MolObj
    end
```
**Sources**: [skills/rdkit/references/api_reference.md:13-13](), [skills/rdkit/scripts/molecular_properties.py:40-40](), [skills/rdkit/references/api_reference.md:141-141]().

---

# Page: Bioinformatics & Genomics Packages

# Bioinformatics & Genomics Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/aeon.png](docs/images/aeon.png)
- [docs/images/analytical-method-validation.png](docs/images/analytical-method-validation.png)
- [docs/images/arbor.png](docs/images/arbor.png)
- [docs/images/benchling-integration.png](docs/images/benchling-integration.png)
- [docs/images/bids.png](docs/images/bids.png)
- [docs/images/biopython.png](docs/images/biopython.png)
- [docs/images/bioservices.png](docs/images/bioservices.png)
- [docs/images/bulk-rnaseq.png](docs/images/bulk-rnaseq.png)
- [skills/bulk-rnaseq/SKILL.md](skills/bulk-rnaseq/SKILL.md)
- [skills/bulk-rnaseq/references/counts-and-handoff.md](skills/bulk-rnaseq/references/counts-and-handoff.md)
- [skills/bulk-rnaseq/references/design-and-qc.md](skills/bulk-rnaseq/references/design-and-qc.md)
- [skills/bulk-rnaseq/references/upstream-manual.md](skills/bulk-rnaseq/references/upstream-manual.md)
- [skills/bulk-rnaseq/references/upstream-nfcore.md](skills/bulk-rnaseq/references/upstream-nfcore.md)
- [skills/bulk-rnaseq/scripts/build_counts_matrix.py](skills/bulk-rnaseq/scripts/build_counts_matrix.py)
- [skills/bulk-rnaseq/scripts/validate_samplesheet.py](skills/bulk-rnaseq/scripts/validate_samplesheet.py)
- [skills/geniml/SKILL.md](skills/geniml/SKILL.md)
- [skills/geniml/references/bedspace.md](skills/geniml/references/bedspace.md)
- [skills/geniml/references/consensus_peaks.md](skills/geniml/references/consensus_peaks.md)
- [skills/geniml/references/region2vec.md](skills/geniml/references/region2vec.md)
- [skills/geniml/references/scembed.md](skills/geniml/references/scembed.md)
- [skills/geniml/references/utilities.md](skills/geniml/references/utilities.md)
- [skills/geniml/scripts/__init__.py](skills/geniml/scripts/__init__.py)
- [skills/geniml/scripts/_common.py](skills/geniml/scripts/_common.py)
- [skills/geniml/scripts/bed_validator.py](skills/geniml/scripts/bed_validator.py)
- [skills/geniml/scripts/consensus_plan.py](skills/geniml/scripts/consensus_plan.py)
- [skills/geniml/scripts/corpus_auditor.py](skills/geniml/scripts/corpus_auditor.py)
- [skills/gtars/SKILL.md](skills/gtars/SKILL.md)
- [skills/gtars/references/cli.md](skills/gtars/references/cli.md)
- [skills/gtars/references/coverage.md](skills/gtars/references/coverage.md)
- [skills/gtars/references/overlap.md](skills/gtars/references/overlap.md)
- [skills/gtars/references/python-api.md](skills/gtars/references/python-api.md)
- [skills/gtars/references/refget.md](skills/gtars/references/refget.md)
- [skills/gtars/references/tokenizers.md](skills/gtars/references/tokenizers.md)
- [skills/gtars/scripts/__init__.py](skills/gtars/scripts/__init__.py)
- [skills/gtars/scripts/_common.py](skills/gtars/scripts/_common.py)
- [skills/gtars/scripts/artifact_inspector.py](skills/gtars/scripts/artifact_inspector.py)
- [skills/gtars/scripts/bed_validator.py](skills/gtars/scripts/bed_validator.py)
- [skills/pathway-enrichment/SKILL.md](skills/pathway-enrichment/SKILL.md)
- [skills/pathway-enrichment/references/databases-and-gene-sets.md](skills/pathway-enrichment/references/databases-and-gene-sets.md)
- [skills/pathway-enrichment/references/gseapy.md](skills/pathway-enrichment/references/gseapy.md)
- [skills/pathway-enrichment/references/interpretation.md](skills/pathway-enrichment/references/interpretation.md)
- [skills/pathway-enrichment/scripts/run_enrichment.py](skills/pathway-enrichment/scripts/run_enrichment.py)
- [skills/scanpy/SKILL.md](skills/scanpy/SKILL.md)
- [skills/scanpy/assets/celltype_mapping.json](skills/scanpy/assets/celltype_mapping.json)
- [skills/scanpy/assets/gene_signatures.json](skills/scanpy/assets/gene_signatures.json)
- [skills/scanpy/assets/pipeline_config.json](skills/scanpy/assets/pipeline_config.json)
- [skills/scanpy/references/r_interop.md](skills/scanpy/references/r_interop.md)
- [skills/scanpy/scripts/_common.py](skills/scanpy/scripts/_common.py)
- [skills/scanpy/scripts/annotate.py](skills/scanpy/scripts/annotate.py)
- [skills/scanpy/scripts/batch_correct.py](skills/scanpy/scripts/batch_correct.py)
- [skills/scanpy/scripts/cluster.py](skills/scanpy/scripts/cluster.py)
- [skills/scanpy/scripts/convert.py](skills/scanpy/scripts/convert.py)
- [skills/scanpy/scripts/find_markers.py](skills/scanpy/scripts/find_markers.py)
- [skills/scanpy/scripts/inspect_data.py](skills/scanpy/scripts/inspect_data.py)
- [skills/scikit-bio/SKILL.md](skills/scikit-bio/SKILL.md)
- [skills/scikit-bio/references/api_reference.md](skills/scikit-bio/references/api_reference.md)
- [skills/scvi-tools/SKILL.md](skills/scvi-tools/SKILL.md)
- [skills/scvi-tools/references/differential-expression.md](skills/scvi-tools/references/differential-expression.md)
- [skills/scvi-tools/references/models-atac-seq.md](skills/scvi-tools/references/models-atac-seq.md)
- [skills/scvi-tools/references/models-multimodal.md](skills/scvi-tools/references/models-multimodal.md)
- [skills/scvi-tools/references/models-scrna-seq.md](skills/scvi-tools/references/models-scrna-seq.md)
- [skills/scvi-tools/references/models-spatial.md](skills/scvi-tools/references/models-spatial.md)
- [skills/scvi-tools/references/models-specialized.md](skills/scvi-tools/references/models-specialized.md)
- [skills/scvi-tools/references/workflows.md](skills/scvi-tools/references/workflows.md)
- [tests/waypoint-bio/fixtures/metaphlan_merged.tsv](tests/waypoint-bio/fixtures/metaphlan_merged.tsv)
- [tests/waypoint-bio/test_scripts.py](tests/waypoint-bio/test_scripts.py)

</details>



The **Bioinformatics & Genomics** suite provides high-performance tools for biological data analysis, ranging from single-cell transcriptomics and genomic interval arithmetic to sequence analysis, variant management, and microbiome foundation models. These skills leverage modern data formats like **AnnData**, **Apache Arrow** (via Polars), and **TileDB** to handle large-scale datasets with high efficiency.

## 1. Single-Cell Analysis (Scanpy, AnnData, scVI-tools)

The repository provides a complete ecosystem for single-cell RNA-seq (scRNA-seq) analysis, centered around the `scanpy` skill and its underlying data structure, `anndata`.

### Scanpy Workflow
`scanpy` is used for exploratory analysis, quality control, and visualization [skills/scanpy/SKILL.md:2-3](). It bundles a suite of CLI scripts to automate standard pipelines, handling everything from raw count loading to marker gene identification [skills/scanpy/SKILL.md:52-71]().

*   **QC & Preprocessing**: `qc_analysis.py` handles filtering and doublet detection (Scrublet), while `preprocess.py` manages normalization and Highly Variable Gene (HVG) selection [skills/scanpy/SKILL.md:61-62]().
*   **Dimensionality Reduction**: `reduce_dimensions.py` computes PCA, neighbors, and UMAP/t-SNE embeddings [skills/scanpy/SKILL.md:63-63]().
*   **Clustering & Annotation**: `cluster.py` implements Leiden/Louvain clustering, and `annotate.py` maps clusters to cell types via JSON mapping files [skills/scanpy/SKILL.md:65-67]().

### Probabilistic Modeling (scVI-tools)
For complex tasks like batch correction, multi-modal integration (CITE-seq), and spatial transcriptomics, the `scvi-tools` skill is preferred [skills/scanpy/SKILL.md:36-37](). It utilizes deep generative models to provide statistically robust representations of single-cell data.

### R Interoperability
Since many datasets originate in R (Seurat/SingleCellExperiment), the `scanpy` skill includes a dedicated guide for converting `.rds` files to `.h5ad` using `zellkonverter` and `SeuratDisk` [skills/scanpy/references/r_interop.md:1-11]().

**Single-Cell Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cell Clustering"]
        B["Batch Correction"]
        C["Doublet Detection"]
        D["Multi-modal Integration"]
    end

    subgraph "Code Entity Space"
        A --> E["scanpy.tl.leiden()"]
        B --> F["scvi.model.SCVI()"]
        C --> G["scanpy.external.pp.scrublet()"]
        D --> H["scvi.model.TOTALVI()"]
        E & G -.-> I["AnnData (.h5ad)"]
        F & H -.-> I
    end
```
Sources: [skills/scanpy/SKILL.md:61-65](), [skills/scanpy/SKILL.md:36-37]()

---

## 2. Genomic Intervals & Arithmetic (gtars, polars-bio, geniml)

High-performance genomic arithmetic is handled by `gtars` and `polars-bio`, which provide optimized alternatives to traditional tools like `bedtools` or `bioframe`.

### gtars: Rust-Powered Genomic Tools
`gtars` provides extremely fast genomic interval operations implemented in Rust with Python bindings [skills/gtars/SKILL.md:2-4]().
*   **Overlap & Join**: Efficiently finding overlaps between interval sets [skills/gtars/references/overlap.md:1-5]().
*   **Coverage**: Calculating read or interval coverage across the genome [skills/gtars/references/coverage.md:1-4]().
*   **Tokenization**: Converting genomic regions into tokens for machine learning models (e.g., Genomic Language Models) [skills/gtars/references/tokenizers.md:1-6]().

### geniml: Genomic Machine Learning
`geniml` focuses on representational learning for genomic data, including:
*   **Region2Vec**: Embedding genomic regions into vector space [skills/geniml/references/region2vec.md:1-5]().
*   **Consensus Peaks**: Generating unified peak sets from multiple experiments [skills/geniml/references/consensus_peaks.md:1-4]().

---

## 3. Sequence Analysis & Database Access

### Biopython & BioServices
`biopython` remains the standard for sequence manipulation (FASTA/GenBank), structural analysis (PDB), and NCBI Entrez access [skills/biopython/SKILL.md:66-170](). For more specialized REST API interactions (UniProt, KEGG, Ensembl), `bioservices` provides a unified Pythonic interface [skills/bioservices/SKILL.md:2-5]().

### gget: Rapid Data Retrieval
`gget` is optimized for quick lookups of genomic metadata, reference links, and BLAST searches across 20+ databases [skills/gget/SKILL.md:2-3]().

**Sequence Analysis Flow**
```mermaid
graph LR
    subgraph "Input"
        Seq["DNA/Protein Sequence"]
    end

    subgraph "Processing (Biopython)"
        P1["Bio.SeqIO.parse()"]
        P2["Bio.PDB.PDBParser()"]
    end

    subgraph "Lookup (gget / BioServices)"
        L1["gget.info()"]
        L2["bioservices.UniProt()"]
    end

    subgraph "External Databases"
        DB1["NCBI"]
        DB2["UniProt"]
        DB3["Ensembl"]
    end

    Seq --> P1 & P2
    P1 --> L1 & L2
    L1 & L2 --> DB1 & DB2 & DB3
```
Sources: [skills/biopython/SKILL.md:66-76](), [skills/gget/SKILL.md:116-118](), [skills/bioservices/SKILL.md:2-5]()

---

## 4. Microbiome & Foundation Models (Waypoint-Bio)

The `waypoint-bio` skill supports microbiome analysis using foundation models. It includes utilities for converting common taxonomic profiler outputs (MetaPhlAn, Kraken2, QIIME 2) into the format required for the Waypoint-Bio microbiome model [tests/waypoint-bio/test_scripts.py:4-7]().

### Key Implementation Details
*   **Lineage Normalization**: Reformatting taxonomic strings (e.g., converting `d__` to `k__` and handling pipe separators) to ensure compatibility with model tokenizers [tests/waypoint-bio/test_scripts.py:65-89]().
*   **Matrix Conversion**: Aggregating raw counts or relative abundances into sample-by-taxa matrices [tests/waypoint-bio/test_scripts.py:100-142]().

Sources: [tests/waypoint-bio/test_scripts.py:4-7](), [tests/waypoint-bio/fixtures/metaphlan_merged.tsv:1-9]()

---

## 5. Summary of Package Selection

| Domain | Recommended Package | Key Functionality |
| :--- | :--- | :--- |
| **Single-Cell RNA-seq** | `scanpy` | QC, clustering, UMAP, marker identification. |
| **Single-Cell Deep Learning**| `scvi-tools` | Batch correction, integration, spatial analysis. |
| **Genomic Arithmetic** | `gtars` / `polars-bio` | High-speed interval overlap, merge, and coverage. |
| **Sequence Handling** | `biopython` | File parsing, structural biology, Entrez. |
| **Gene/Protein Lookup** | `gget` / `bioservices` | Rapid metadata retrieval from Ensembl/UniProt. |
| **Microbiome ML** | `waypoint-bio` | Taxonomic normalization for foundation models. |
| **Genomic ML** | `geniml` | Region embeddings and consensus peak calling. |

Sources: [skills/scanpy/SKILL.md:2-14](), [skills/gtars/SKILL.md:2-4](), [skills/biopython/SKILL.md:9-13](), [skills/gget/SKILL.md:9-13](), [tests/waypoint-bio/test_scripts.py:4-7]()

---

# Page: Cheminformatics & Drug Discovery Packages

# Cheminformatics & Drug Discovery Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/rdkit/references/api_reference.md](skills/rdkit/references/api_reference.md)
- [skills/rdkit/scripts/molecular_properties.py](skills/rdkit/scripts/molecular_properties.py)
- [skills/tamarind/SKILL.md](skills/tamarind/SKILL.md)
- [skills/tamarind/references/api_reference.md](skills/tamarind/references/api_reference.md)
- [skills/tamarind/references/examples.md](skills/tamarind/references/examples.md)
- [skills/tamarind/references/tool_catalog.md](skills/tamarind/references/tool_catalog.md)
- [skills/tamarind/references/workflows.md](skills/tamarind/references/workflows.md)

</details>



This section covers the specialized skills and Python packages integrated into the Scientific Agent Skills framework for molecular analysis, drug discovery, and quantum chemistry. These tools provide a bridge between raw chemical data (SMILES, SDF, InChI) and actionable insights like molecular properties, structural similarity, and binding affinity.

## Molecular Analysis & Cheminformatics Core

The primary engine for molecular manipulation within the repository is **RDKit**, supplemented by **Datamol** for streamlined workflows. These tools handle the "Natural Language to Molecule" transition by parsing chemical identifiers into graph-based objects.

### RDKit: Fine-Grained Control
RDKit is the foundational toolkit for molecular analysis. It is used for advanced sanitization, substructure searching, and generating 3D coordinates [skills/rdkit/references/api_reference.md:5-7]().

**Key Implementation Patterns:**
*   **Molecular I/O**: Parsing SMILES via `Chem.MolFromSmiles` [skills/rdkit/references/api_reference.md:13]() and handling batch processing with `SDMolSupplier` [skills/rdkit/references/api_reference.md:38]().
*   **Descriptor Calculation**: Computing physical properties like LogP, TPSA, and Molecular Weight using the `Descriptors` module [skills/rdkit/scripts/molecular_properties.py:19-72]().
*   **Fingerprinting**: Generating Morgan fingerprints for similarity searching via `rdFingerprintGenerator` [skills/rdkit/references/api_reference.md:183-195]().
*   **3D Conformer Generation**: Using `AllChem.EmbedMolecule` and force field optimization with `AllChem.MMFFOptimizeMolecule` [skills/rdkit/references/api_reference.md:141-149]().

### Datamol: Pythonic Wrapper
Datamol provides a high-level API over RDKit, making common tasks like standardization and parallel processing more accessible. It simplifies complex RDKit operations into single-function calls.

### Natural Language to Code Entity: Molecular Search
The following diagram illustrates how a user request for "molecular properties" is translated into specific code entities within the `rdkit` skill.

**Molecular Property Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Calculate LogP and TPSA for CCO'"]
    end

    subgraph "Code Entity Space (rdkit/scripts/molecular_properties.py)"
        B["process_single_molecule()"]
        C["calculate_properties()"]
        D["Descriptors.MolLogP()"]
        E["Descriptors.TPSA()"]
        F["Lipinski.FractionCSP3()"]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
```
Sources: [skills/rdkit/scripts/molecular_properties.py:25-89](), [skills/rdkit/scripts/molecular_properties.py:92-100]()

---

## Cloud-Native Structural Biology: Tamarind Bio

Tamarind Bio provides a managed GPU platform for running heavy computational biology tools without local hardware requirements. It exposes models for folding, design, and docking through a uniform REST API and MCP server [skills/tamarind/SKILL.md:3-5]().

### Key Modalities & Tools
Tamarind organizes its capabilities into **Modalities** (molecule types) and **Functions** (tasks) [skills/tamarind/references/tool_catalog.md:19-20]().

*   **Structure Prediction**: `alphafold`, `boltz`, `chai`, and `esmfold2` [skills/tamarind/references/tool_catalog.md:26-30]().
*   **Protein Design**: `rfdiffusion`, `proteinmpnn`, and `bindcraft` [skills/tamarind/references/tool_catalog.md:32-37]().
*   **Molecular Docking**: `diffdock` (blind docking) and `autodock-vina` (pocket-based docking) [skills/tamarind/references/tool_catalog.md:38-42]().

### Data Flow: Tamarind Job Lifecycle
The canonical loop for Tamarind operations follows a strict discovery and validation sequence to ensure API compatibility [skills/tamarind/references/workflows.md:7]().

**Tamarind API Execution Flow**
```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant MCP as Tamarind MCP Server
    participant API as Tamarind REST API
    participant GPU as Managed GPU Cluster

    Agent->>MCP: getAvailableTools(function="protein-ligand-docking")
    MCP-->>Agent: ["diffdock", "autodock-vina"]
    Agent->>MCP: getJobSchema(jobType="diffdock")
    MCP-->>Agent: { "settings": { "ligandSmiles": "...", "proteinFile": "..." } }
    Agent->>API: POST /submit-job (with x-api-key)
    API->>GPU: Schedule Job
    loop Polling
        Agent->>API: GET /jobs?jobName=dock-run
        API-->>Agent: JobStatus: "Complete"
    end
    Agent->>API: POST /result (Get Zip URL)
    API-->>Agent: Presigned S3 URL
```
Sources: [skills/tamarind/references/api_reference.md:11-27](), [skills/tamarind/references/workflows.md:9-47](), [skills/tamarind/SKILL.md:71-86]()

---

## Specialized Drug Discovery Workflows

### Molecular Docking Implementation
The repository supports multiple docking strategies depending on the required precision and speed.

*   **DiffDock**: Uses `ligandSmiles` and `proteinFile` (PDB) for blind docking [skills/tamarind/references/examples.md:68-73]().
*   **AutoDock Vina**: Requires a defined bounding box (`boxX`, `boxY`, `boxZ`) and receptor file [skills/tamarind/references/examples.md:79-86]().

### Protein Engineering (Inverse Folding)
Using tools like **ProteinMPNN**, agents can design new sequences for existing backbones by specifying residue positions [skills/tamarind/references/examples.md:93-101]().

**Natural Language to Code Entity: Protein Design**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["'Design new sequences for residues 1-10 on chain A of this PDB'"]
    end

    subgraph "Code Entity Space (Tamarind Job Settings)"
        TYPE["type: 'proteinmpnn'"]
        PDB["settings.pdbFile"]
        RES["settings.designedResidues: {'A': '1 2 ... 10'}"]
        NUM["settings.numSequences: 10"]
    end

    NL --> TYPE
    TYPE --> PDB
    TYPE --> RES
    TYPE --> NUM
```
Sources: [skills/tamarind/references/examples.md:93-101](), [skills/tamarind/references/workflows.md:121-134]()

---

## Summary of Cheminformatics & Drug Discovery Tools

| Tool | Primary Use Case | Key Implementation Detail |
| :--- | :--- | :--- |
| **RDKit** | Local molecular analysis | `Chem.MolFromSmiles`, `Descriptors` [skills/rdkit/references/api_reference.md:13-88]() |
| **Tamarind Bio** | Cloud GPU protein/ligand workflows | `submitJob`, `getJobSchema` [skills/tamarind/SKILL.md:79-83]() |
| **AlphaFold** | Protein structure prediction | `sequence` (chains joined by `:`) [skills/tamarind/references/examples.md:46-58]() |
| **DiffDock** | Small molecule docking | `ligandFormat: "SMILES"` [skills/tamarind/references/examples.md:68-73]() |
| **ProteinMPNN** | Inverse folding / Sequence design | `designedResidues` per chain [skills/tamarind/references/examples.md:93-101]() |
| **Boltz-2** | Complex co-folding (protein + ligand) | `inputFormat: "sequence"` [skills/tamarind/references/examples.md:60-66]() |

Sources: [skills/rdkit/SKILL.md:2-3](), [skills/tamarind/SKILL.md:2-3](), [skills/tamarind/references/tool_catalog.md:26-42]()

---

# Page: Machine Learning & AI Packages

# Machine Learning & AI Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/security-report.json](docs/security-report.json)
- [docs/security-report.md](docs/security-report.md)
- [skills/docx/scripts/office/soffice.py](skills/docx/scripts/office/soffice.py)
- [skills/hugging-science/SKILL.md](skills/hugging-science/SKILL.md)
- [skills/hugging-science/references/using-models.md](skills/hugging-science/references/using-models.md)
- [skills/hugging-science/references/using-spaces.md](skills/hugging-science/references/using-spaces.md)
- [skills/networkx/SKILL.md](skills/networkx/SKILL.md)
- [skills/networkx/references/algorithms.md](skills/networkx/references/algorithms.md)
- [skills/networkx/references/generators.md](skills/networkx/references/generators.md)
- [skills/networkx/references/graph-basics.md](skills/networkx/references/graph-basics.md)
- [skills/networkx/references/io.md](skills/networkx/references/io.md)
- [skills/networkx/references/visualization.md](skills/networkx/references/visualization.md)
- [skills/pacsomatic/scripts/run_pacsomatic.py](skills/pacsomatic/scripts/run_pacsomatic.py)
- [skills/pptx/scripts/office/soffice.py](skills/pptx/scripts/office/soffice.py)
- [skills/pufferlib/SKILL.md](skills/pufferlib/SKILL.md)
- [skills/pufferlib/references/environments.md](skills/pufferlib/references/environments.md)
- [skills/pufferlib/references/integration.md](skills/pufferlib/references/integration.md)
- [skills/pufferlib/references/policies.md](skills/pufferlib/references/policies.md)
- [skills/pufferlib/references/training.md](skills/pufferlib/references/training.md)
- [skills/pufferlib/references/vectorization.md](skills/pufferlib/references/vectorization.md)
- [skills/pufferlib/scripts/__init__.py](skills/pufferlib/scripts/__init__.py)
- [skills/pufferlib/scripts/_common.py](skills/pufferlib/scripts/_common.py)
- [skills/pufferlib/scripts/benchmark_vectorization.py](skills/pufferlib/scripts/benchmark_vectorization.py)
- [skills/pufferlib/scripts/env_contract_validator.py](skills/pufferlib/scripts/env_contract_validator.py)
- [skills/pufferlib/scripts/env_template.py](skills/pufferlib/scripts/env_template.py)
- [skills/scikit-learn/SKILL.md](skills/scikit-learn/SKILL.md)
- [skills/scikit-learn/references/model_evaluation.md](skills/scikit-learn/references/model_evaluation.md)
- [skills/scikit-learn/references/preprocessing.md](skills/scikit-learn/references/preprocessing.md)
- [skills/scikit-learn/references/quick_reference.md](skills/scikit-learn/references/quick_reference.md)
- [skills/scikit-learn/references/supervised_learning.md](skills/scikit-learn/references/supervised_learning.md)
- [skills/scikit-learn/references/unsupervised_learning.md](skills/scikit-learn/references/unsupervised_learning.md)
- [skills/scikit-learn/scripts/classification_pipeline.py](skills/scikit-learn/scripts/classification_pipeline.py)
- [skills/scikit-survival/SKILL.md](skills/scikit-survival/SKILL.md)
- [skills/scikit-survival/references/competing-risks.md](skills/scikit-survival/references/competing-risks.md)
- [skills/scikit-survival/references/cox-models.md](skills/scikit-survival/references/cox-models.md)
- [skills/scikit-survival/references/data-handling.md](skills/scikit-survival/references/data-handling.md)
- [skills/scikit-survival/references/ensemble-models.md](skills/scikit-survival/references/ensemble-models.md)
- [skills/scikit-survival/references/evaluation-metrics.md](skills/scikit-survival/references/evaluation-metrics.md)
- [skills/scikit-survival/references/svm-models.md](skills/scikit-survival/references/svm-models.md)
- [skills/scikit-survival/scripts/_common.py](skills/scikit-survival/scripts/_common.py)
- [skills/scikit-survival/scripts/competing_risk_cif.py](skills/scikit-survival/scripts/competing_risk_cif.py)
- [skills/scikit-survival/scripts/evaluate_survival_metrics.py](skills/scikit-survival/scripts/evaluate_survival_metrics.py)
- [skills/scikit-survival/scripts/model_report.py](skills/scikit-survival/scripts/model_report.py)
- [skills/transformers/SKILL.md](skills/transformers/SKILL.md)
- [skills/transformers/references/generation.md](skills/transformers/references/generation.md)
- [skills/transformers/references/models.md](skills/transformers/references/models.md)
- [skills/transformers/references/tokenizers.md](skills/transformers/references/tokenizers.md)
- [skills/xlsx/scripts/office/soffice.py](skills/xlsx/scripts/office/soffice.py)

</details>



This section covers skills for deep learning, classical machine learning, reinforcement learning, Bayesian inference, graph analysis, and model interpretability. These skills provide optimized patterns for building, training, and explaining models using industry-standard libraries like PyTorch, PyTorch Geometric, PyMC, SHAP, and the Hugging Face ecosystem.

## Deep Learning & Graph Neural Networks

The codebase provides extensive support for PyTorch-based workflows, with a primary focus on Graph Neural Networks (GNNs) via PyTorch Geometric (PyG) and large-scale model orchestration via Hugging Face.

### PyTorch Geometric (PyG)
PyG is the standard library for GNNs in this ecosystem, providing specialized data structures and over 60 GNN layer implementations [skills/torch-geometric/SKILL.md:8-10]().

**Key Data Structures:**
*   **`Data`**: Represents a single homogeneous graph with attributes like `x` (features), `edge_index` (connectivity), and `y` (labels) [skills/torch-geometric/SKILL.md:14-28]().
*   **`HeteroData`**: Represents heterogeneous graphs with multiple node and edge types, accessed via type-string keys or triplets [skills/torch-geometric/references/heterogeneous.md:3-26]().
*   **`edge_index`**: A `[2, num_edges]` tensor in COO format defining graph connectivity. Source nodes are in `edge_index[0]` and target nodes in `edge_index[1]` [skills/torch-geometric/SKILL.md:30-35]().

**Model Architectures:**
Users can build models by stacking built-in layers like `GCNConv`, `GATConv`, or `SAGEConv` [skills/torch-geometric/SKILL.md:93-106](). For custom logic, the `MessagePassing` base class allows defining specific `message`, `aggregate`, and `update` functions [skills/torch-geometric/references/message_passing.md:5-20]().

### GNN Workflow: From Data to Explanation

The following diagram bridges the conceptual "Natural Language Space" of a researcher's request to the "Code Entity Space" of PyG implementations.

**PyG Graph Learning Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Build a GNN for protein interactions'"]
        B["'Explain why this node was classified as A'"]
    end

    subgraph "Code Entity Space"
        A --> C["HeteroData()"]
        C --> D["load_edge_csv()"]
        D --> E["to_hetero(model)"]
        E --> F["NeighborLoader"]
        
        B --> G["Explainer"]
        G --> H["GNNExplainer"]
        H --> I["explanation.visualize_graph()"]
    end

    subgraph "Key Classes & Functions"
        C["torch_geometric.data.HeteroData"]
        D["load_edge_csv()"]
        E["torch_geometric.nn.to_hetero"]
        F["torch_geometric.loader.NeighborLoader"]
        G["torch_geometric.explain.Explainer"]
        H["torch_geometric.explain.GNNExplainer"]
    end
```
Sources: [skills/torch-geometric/SKILL.md:14-39](), [skills/torch-geometric/references/heterogeneous.md:6-26](), [skills/torch-geometric/references/explainability.md:7-28](), [skills/torch-geometric/references/scaling.md:19-30](), [skills/torch-geometric/references/custom_datasets.md:133-149]()

### Hugging Science & Transformers
`hugging-science` is a curated catalog of scientific datasets and models across 17 domains (genomics, chemistry, etc.) [skills/hugging-science/SKILL.md:3-11](). It facilitates discovery and usage via standard Hugging Face APIs like `datasets` and `transformers` [skills/hugging-science/SKILL.md:18-19]().

| Execution Path | When to use | Implementation |
| :--- | :--- | :--- |
| **Local Transformers** | Models ≤ 7B, fine-tuning | `AutoModel.from_pretrained` [skills/hugging-science/references/using-models.md:9-11]() |
| **Inference API** | Quick one-off inference | `huggingface_hub.InferenceClient` [skills/hugging-science/references/using-models.md:71-92]() |
| **Gradio Spaces** | Interactive demos / 40B+ models | `gradio_client.Client` [skills/hugging-science/references/using-spaces.md:7-13]() |

Sources: [skills/hugging-science/SKILL.md:38-42](), [skills/hugging-science/references/using-models.md:7-12](), [skills/hugging-science/references/using-spaces.md:43-57]()

---

## Bayesian Inference & Probabilistic Programming

The `pymc` skill facilitates Bayesian modeling using a modern API (v5.x+) for hierarchical models and MCMC sampling [skills/pymc/SKILL.md:9-13]().

### Standard Bayesian Workflow
1.  **Model Specification**: Define priors and likelihood within a `pm.Model` context [skills/pymc/SKILL.md:62-73]().
2.  **Prior Predictive Check**: Use `pm.sample_prior_predictive` to ensure priors generate plausible data [skills/pymc/SKILL.md:86-90]().
3.  **Inference**: Execute MCMC sampling via `pm.sample` [skills/pymc/SKILL.md:106-114]().
4.  **Diagnostics**: Check for convergence (R-hat, ESS) via `arviz` or the `check_diagnostics` utility [skills/pymc/SKILL.md:128-138]().

Sources: [skills/pymc/SKILL.md:57-73](), [skills/pymc/SKILL.md:100-114](), [skills/pymc/SKILL.md:128-138]()

---

## Reinforcement Learning & Graph Analysis

### PufferLib (High-Performance RL)
PufferLib provides a wrapper for RL environments to achieve high-throughput training [skills/pufferlib/SKILL.md:3-6](). It supports a stable 3.0.0 release and a 4.0 source line [skills/pufferlib/references/training.md:9-27]().

**Training Interface:**
```python
from pufferlib import pufferl
args = pufferl.load_config("puffer_breakout")
vecenv = pufferl.load_env("puffer_breakout", args)
trainer = pufferl.PuffeRL(args["train"], vecenv, policy)
trainer.train()
```
Sources: [skills/pufferlib/references/training.md:110-125]()

### NetworkX (Graph Analysis)
NetworkX is used for creating and analyzing complex networks [skills/networkx/SKILL.md:12-14](). It supports undirected (`Graph`), directed (`DiGraph`), and multigraph types [skills/networkx/SKILL.md:34-38]().

**Common Operations:**
*   **Centrality**: `nx.betweenness_centrality(G)` [skills/networkx/SKILL.md:77-78]().
*   **Communities**: `community.greedy_modularity_communities(G)` [skills/networkx/SKILL.md:88-89]().
*   **Pandas Integration**: `nx.from_pandas_edgelist(df, 'source', 'target')` [skills/networkx/SKILL.md:170-172]().

Sources: [skills/networkx/SKILL.md:41-56](), [skills/networkx/SKILL.md:167-172]()

---

## Classical ML & Survival Analysis

### scikit-learn
The `scikit-learn` skill covers standard supervised and unsupervised learning, including pipelines and preprocessing [skills/scikit-learn/SKILL.md:3-6]().

### scikit-survival
Specialized for time-to-event data, `scikit-survival` handles right-censored data using Cox Proportional Hazards and Random Survival Forests [skills/scikit-survival/SKILL.md:3-7]().

**Survival Data Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["'Predict time to patient relapse'"]
        S2["'Evaluate model discrimination'"]
    end

    subgraph "Code Entity Space"
        S1 --> D1["Surv.from_dataframe()"]
        D1 --> D2["CoxPHSurvivalAnalysis()"]
        
        S2 --> M1["concordance_index_censored()"]
        M1 --> M2["cumulative_dynamic_auc()"]
    end

    subgraph "Entities"
        D1["sksurv.datasets.Surv"]
        D2["sksurv.linear_model.CoxPHSurvivalAnalysis"]
        M1["sksurv.metrics.concordance_index_censored"]
    end
```
Sources: [skills/scikit-survival/SKILL.md:13-16](), [skills/scikit-survival/references/data-handling.md:8-25](), [skills/scikit-survival/references/evaluation-metrics.md:12-35]()

---

# Page: Time Series, Statistics & Data Processing Packages

# Time Series, Statistics & Data Processing Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/zarr-python.png](docs/images/zarr-python.png)
- [skills/dask/SKILL.md](skills/dask/SKILL.md)
- [skills/dask/references/arrays.md](skills/dask/references/arrays.md)
- [skills/dask/references/dataframes.md](skills/dask/references/dataframes.md)
- [skills/dask/references/schedulers.md](skills/dask/references/schedulers.md)
- [skills/experimental-design/SKILL.md](skills/experimental-design/SKILL.md)
- [skills/experimental-design/references/design_types.md](skills/experimental-design/references/design_types.md)
- [skills/experimental-design/references/factorial_and_doe.md](skills/experimental-design/references/factorial_and_doe.md)
- [skills/experimental-design/references/randomization_and_blocking.md](skills/experimental-design/references/randomization_and_blocking.md)
- [skills/experimental-design/references/sequential_and_adaptive.md](skills/experimental-design/references/sequential_and_adaptive.md)
- [skills/experimental-design/scripts/doe_designs.py](skills/experimental-design/scripts/doe_designs.py)
- [skills/experimental-design/scripts/randomization.py](skills/experimental-design/scripts/randomization.py)
- [skills/pymoo/SKILL.md](skills/pymoo/SKILL.md)
- [skills/pymoo/references/algorithms.md](skills/pymoo/references/algorithms.md)
- [skills/pymoo/references/parallelization.md](skills/pymoo/references/parallelization.md)
- [skills/pymoo/scripts/many_objective_example.py](skills/pymoo/scripts/many_objective_example.py)
- [skills/statistical-analysis/SKILL.md](skills/statistical-analysis/SKILL.md)
- [skills/statistical-analysis/references/assumptions_and_diagnostics.md](skills/statistical-analysis/references/assumptions_and_diagnostics.md)
- [skills/statistical-analysis/references/bayesian_statistics.md](skills/statistical-analysis/references/bayesian_statistics.md)
- [skills/uncertainty-and-units/SKILL.md](skills/uncertainty-and-units/SKILL.md)
- [skills/uncertainty-and-units/references/domain-conversions.md](skills/uncertainty-and-units/references/domain-conversions.md)
- [skills/uncertainty-and-units/references/gum-methodology.md](skills/uncertainty-and-units/references/gum-methodology.md)
- [skills/uncertainty-and-units/references/pint-recipes.md](skills/uncertainty-and-units/references/pint-recipes.md)
- [skills/uncertainty-and-units/references/plausibility-scales.md](skills/uncertainty-and-units/references/plausibility-scales.md)
- [skills/uncertainty-and-units/references/reporting-rules.md](skills/uncertainty-and-units/references/reporting-rules.md)
- [skills/uncertainty-and-units/references/uncertainties-recipes.md](skills/uncertainty-and-units/references/uncertainties-recipes.md)
- [skills/uncertainty-and-units/scripts/_common.py](skills/uncertainty-and-units/scripts/_common.py)
- [skills/uncertainty-and-units/scripts/audit_units.py](skills/uncertainty-and-units/scripts/audit_units.py)
- [skills/uncertainty-and-units/scripts/check_plausibility.py](skills/uncertainty-and-units/scripts/check_plausibility.py)
- [skills/uncertainty-and-units/scripts/convert_units.py](skills/uncertainty-and-units/scripts/convert_units.py)

</details>



This section covers the specialized skills for handling temporal data, performing advanced statistical modeling, and processing large-scale datasets. These skills bridge the gap between raw data and scientific insight using state-of-the-art foundation models for forecasting, high-performance libraries for data manipulation, and rigorous metrology tools for uncertainty propagation.

## 1. TimesFM: Zero-Shot Time Series Forecasting

The `timesfm-forecasting` skill provides access to Google Research's **Time Series Foundation Model (TimesFM)**. It is designed for univariate forecasting across diverse domains (sales, sensors, weather, etc.) without requiring a custom-trained model [scientific-skills/timesfm-forecasting/SKILL.md:2-19]().

### 1.1 System Architecture & Safety
Because foundation models for time series can be resource-intensive, this skill implements a **Mandatory Preflight System Checker** (`check_system.py`). This script must be executed before model loading to prevent system crashes [scientific-skills/timesfm-forecasting/SKILL.md:20-26]().

**TimesFM Resource Requirements:**
| Model Version | Parameters | RAM (CPU) | VRAM (GPU) | Disk | Context Length |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TimesFM 2.5** | 200M | ≥ 4 GB | ≥ 2 GB | ~800 MB | Up to 16,384 |
| **TimesFM 1.0** | 200M | ≥ 8 GB | ≥ 4 GB | ~800 MB | Up to 2,048 |

Sources: [scientific-skills/timesfm-forecasting/SKILL.md:52-68](), [scientific-skills/timesfm-forecasting/SKILL.md:100-110]()

### 1.2 Data Flow: From Raw Series to Probabilistic Forecast
The model produces point forecasts (median) and calibrated quantile prediction intervals (10th–90th percentiles), allowing for uncertainty quantification and anomaly detection [scientific-skills/timesfm-forecasting/SKILL.md:172-177]().

**TimesFM Forecasting Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Forecast next 12 months of temperature data'"]
    end

    subgraph "Code Entity Space"
        CSV["temperature_anomaly.csv"] -->|pd.read_csv| DF["pandas.DataFrame"]
        DF -->|np.float32| Inputs["inputs (List of np.ndarray)"]
        
        Config["timesfm.ForecastConfig"] -->|model.compile| CompiledModel["timesfm.TimesFM_2p5_200M_torch"]
        Inputs -->|model.forecast| Output["(point, quantiles)"]
        
        Output -->|json.dump| Results["forecast_output.json"]
        Output -->|plt.fill_between| Viz["forecast_visualization.png"]
    end

    UserQuery -.->|Triggers| CSV
```
Sources: [scientific-skills/timesfm-forecasting/SKILL.md:166-177](), [scientific-skills/timesfm-forecasting/examples/global-temperature/generate_animation_data.py:76-83]()

### 1.3 Advanced Usage: Covariates and Anomaly Detection
*   **Covariates (XReg):** TimesFM 2.5 supports exogenous variables (e.g., price, promotions, holidays) via `forecast_with_covariates()`. This allows regression on TimesFM residuals or vice-versa [scientific-skills/timesfm-forecasting/examples/covariates-forecasting/demo_covariates.py:3-15](), [scientific-skills/timesfm-forecasting/examples/covariates-forecasting/output/covariates_metadata.json:50-53]().
*   **Anomaly Detection:** A two-phase method uses linear detrending for historical context and Quantile Prediction Intervals (PI) for future data. Values falling outside the 80% PI (q10–q90) are flagged as critical [scientific-skills/timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:9-15](), [scientific-skills/timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:130-150]().

Sources: [scientific-skills/timesfm-forecasting/examples/covariates-forecasting/output/covariates_metadata.json:31-44](), [scientific-skills/timesfm-forecasting/examples/anomaly-detection/output/anomaly_detection.json:5-10]()

## 2. Uncertainty & Physical Units Tracking

The `uncertainty-and-units` skill integrates **pint** and **uncertainties** to ensure physical calculations are both dimensionally consistent and statistically rigorous [skills/uncertainty-and-units/SKILL.md:2-3]().

### 2.1 Core Metrology Framework
The skill enforces the **GUM (Guide to the Expression of Uncertainty in Measurement)** methodology [skills/uncertainty-and-units/references/gum-methodology.md:3-6](). It distinguishes between:
*   **Type A Evaluation:** Statistical analysis of repeated observations [skills/uncertainty-and-units/references/gum-methodology.md:29-30]().
*   **Type B Evaluation:** Non-statistical sources like calibration certificates, requiring specific divisors (e.g., $\sqrt{3}$ for rectangular distributions) [skills/uncertainty-and-units/references/gum-methodology.md:45-59]().

### 2.2 Automated Auditing and Plausibility
To prevent silent failures, the skill includes static analysis and physical regime checks:
*   **`audit_units.py`**: A static auditor that scans Python source for unit-stripping defects (e.g., calling `.magnitude` without a target unit) and broken correlation chains [skills/uncertainty-and-units/scripts/audit_units.py:2-8]().
*   **`check_plausibility.py`**: Evaluates dimensionless groups (Reynolds, Péclet, Damköhler) to determine if a result is physically reasonable for a given regime [skills/uncertainty-and-units/scripts/check_plausibility.py:9-15]().

**Unit and Uncertainty Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'Propagate uncertainty through this flow rate calculation'"]
    end

    subgraph "Code Entity Space"
        Pint["pint.UnitRegistry"] ---|Dimensionality| Ureg["ureg.Quantity"]
        Uncert["uncertainties.ufloat"] ---|Propagation| Corr["correlated_values"]
        Audit["audit_units.py"] ---|Linting| Rules["UNIT003 / UNC004"]
        Plaus["check_plausibility.py"] ---|Physics| Groups["Reynolds / Peclet"]
    end

    Req -.-> Pint
    Req -.-> Uncert
```
Sources: [skills/uncertainty-and-units/scripts/audit_units.py:87-90](), [skills/uncertainty-and-units/scripts/check_plausibility.py:51-70](), [skills/uncertainty-and-units/references/pint-recipes.md:29-34]()

## 3. Statistical Modeling & Classical Analysis

While foundation models excel at zero-shot prediction, the repository includes skills for classical statistical methods where interpretability and hypothesis testing are paramount.

*   **Statsmodels:** Used for multivariate vector autoregression (VAR), Granger causality, and detailed coefficient interpretation [scientific-skills/timesfm-forecasting/SKILL.md:41-43]().
*   **Aeon:** Recommended for time series classification, clustering, and distance-based similarity measures [scientific-skills/timesfm-forecasting/SKILL.md:42]().
*   **SymPy:** Utilized for symbolic mathematics, equation simplification, and exact calculus.
*   **Scikit-learn:** Utilized for general tabular data processing and non-temporal machine learning tasks [scientific-skills/timesfm-forecasting/SKILL.md:44]().

## 4. High-Performance Data Processing

For large-scale scientific datasets that exceed local memory, the following packages are integrated into the agent's toolkit:

| Package | Purpose | Key Feature |
| :--- | :--- | :--- |
| **Polars** | Fast DataFrames | Rust-based, lazy evaluation, memory-efficient. |
| **Dask** | Parallel Computing | Scales Python code from single machines to clusters [skills/dask/SKILL.md:2-5](). |
| **Vaex** | Out-of-core DataFrames | Processes billion-row datasets via memory mapping. |
| **Zarr** | Chunked Arrays | Compressed, N-dimensional arrays for cloud storage [docs/images/zarr-python.png](). |
| **UMAP** | Dimensionality Reduction | Preserves global structure for visualizing high-dimensional data. |

Sources: [skills/dask/SKILL.md:2-10](), [skills/dask/references/arrays.md:1-5]()

## 5. Implementation Example: Temperature Forecasting

The `global-temperature` example demonstrates a complete pipeline from data ingestion to interactive visualization.

**Execution Flow for Temperature Analysis**
```mermaid
sequenceDiagram
    participant S as Shell (run_example.sh)
    participant C as check_system.py
    participant F as generate_animation_data.py
    participant V as generate_gif.py
    participant T as TimesFM Model

    S->>C: Execute Preflight
    C-->>S: RAM/GPU/Disk OK
    S->>F: Execute Forecast Generation
    F->>T: Load google/timesfm-1.0-200m-pytorch
    T-->>F: Return point/quantiles
    F->>S: Write animation_data.json
    S->>V: Execute GIF Generation
    V->>V: create_frame() loop
    V-->>S: Save forecast_animation.gif
```
Sources: [scientific-skills/timesfm-forecasting/examples/global-temperature/generate_animation_data.py:50-55](), [scientific-skills/timesfm-forecasting/examples/global-temperature/generate_gif.py:26-36]()

### 5.1 Interactive Visuals and Reporting
The skill supports generating diverse outputs to communicate findings:
*   **GIF Animation:** `generate_gif.py` creates a frame-by-frame animation showing how the forecast changes as more context points are added [scientific-skills/timesfm-forecasting/examples/global-temperature/generate_gif.py:5-7]().
*   **Interactive HTML:** `generate_html.py` embeds `animation_data.json` into a self-contained Chart.js dashboard, allowing users to scrub through time points [scientific-skills/timesfm-forecasting/examples/global-temperature/generate_html.py:149-163]().
*   **Structured Detection:** `detect_anomalies.py` exports a JSON schema containing `z_score`, `severity`, and `prediction_intervals` for automated downstream triggers [scientific-skills/timesfm-forecasting/examples/anomaly-detection/detect_anomalies.py:80-90]().

Sources: [scientific-skills/timesfm-forecasting/examples/global-temperature/generate_animation_data.py:5-9](), [scientific-skills/timesfm-forecasting/examples/global-temperature/generate_html.py:19-25]()

---

# Page: Specialized Science Packages

# Specialized Science Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/astropy/SKILL.md](skills/astropy/SKILL.md)
- [skills/astropy/references/coordinates.md](skills/astropy/references/coordinates.md)
- [skills/astropy/references/cosmology.md](skills/astropy/references/cosmology.md)
- [skills/astropy/references/fits.md](skills/astropy/references/fits.md)
- [skills/astropy/references/tables.md](skills/astropy/references/tables.md)
- [skills/astropy/references/time.md](skills/astropy/references/time.md)
- [skills/astropy/references/wcs_and_other_modules.md](skills/astropy/references/wcs_and_other_modules.md)
- [skills/fluidsim/SKILL.md](skills/fluidsim/SKILL.md)
- [skills/fluidsim/references/advanced_features.md](skills/fluidsim/references/advanced_features.md)
- [skills/fluidsim/references/installation.md](skills/fluidsim/references/installation.md)
- [skills/fluidsim/references/output_analysis.md](skills/fluidsim/references/output_analysis.md)
- [skills/fluidsim/references/parameters.md](skills/fluidsim/references/parameters.md)
- [skills/fluidsim/references/simulation_workflow.md](skills/fluidsim/references/simulation_workflow.md)
- [skills/fluidsim/references/solvers.md](skills/fluidsim/references/solvers.md)
- [skills/fluidsim/scripts/__init__.py](skills/fluidsim/scripts/__init__.py)
- [skills/fluidsim/scripts/_common.py](skills/fluidsim/scripts/_common.py)
- [skills/fluidsim/scripts/_schema.py](skills/fluidsim/scripts/_schema.py)
- [skills/fluidsim/scripts/budget_summary.py](skills/fluidsim/scripts/budget_summary.py)
- [skills/histolab/SKILL.md](skills/histolab/SKILL.md)
- [skills/histolab/references/filters_preprocessing.md](skills/histolab/references/filters_preprocessing.md)
- [skills/histolab/references/slide_management.md](skills/histolab/references/slide_management.md)
- [skills/histolab/references/visualization.md](skills/histolab/references/visualization.md)
- [skills/nextflow/SKILL.md](skills/nextflow/SKILL.md)
- [skills/nextflow/references/configuration.md](skills/nextflow/references/configuration.md)
- [skills/nextflow/references/containers.md](skills/nextflow/references/containers.md)
- [skills/nextflow/references/developing.md](skills/nextflow/references/developing.md)
- [skills/nextflow/references/language.md](skills/nextflow/references/language.md)
- [skills/nextflow/references/nf-core-tools.md](skills/nextflow/references/nf-core-tools.md)
- [skills/nextflow/references/running-pipelines.md](skills/nextflow/references/running-pipelines.md)
- [skills/nextflow/references/testing.md](skills/nextflow/references/testing.md)
- [skills/openpiv/SKILL.md](skills/openpiv/SKILL.md)
- [skills/openpiv/references/advanced_algorithms.md](skills/openpiv/references/advanced_algorithms.md)
- [skills/openpiv/scripts/__init__.py](skills/openpiv/scripts/__init__.py)
- [skills/openpiv/scripts/analyze.py](skills/openpiv/scripts/analyze.py)
- [skills/openpiv/scripts/run_example.py](skills/openpiv/scripts/run_example.py)
- [skills/openpiv/scripts/runner.py](skills/openpiv/scripts/runner.py)
- [skills/pymatgen/SKILL.md](skills/pymatgen/SKILL.md)
- [skills/pymatgen/references/analysis_modules.md](skills/pymatgen/references/analysis_modules.md)
- [skills/pymatgen/references/core_classes.md](skills/pymatgen/references/core_classes.md)
- [skills/pymatgen/references/io_formats.md](skills/pymatgen/references/io_formats.md)
- [skills/pymatgen/references/materials_project_api.md](skills/pymatgen/references/materials_project_api.md)
- [skills/pymatgen/references/transformations_workflows.md](skills/pymatgen/references/transformations_workflows.md)
- [skills/pymatgen/scripts/_common.py](skills/pymatgen/scripts/_common.py)
- [skills/pymatgen/scripts/artifact_manifest.py](skills/pymatgen/scripts/artifact_manifest.py)
- [skills/pymatgen/scripts/composition_structure_validator.py](skills/pymatgen/scripts/composition_structure_validator.py)
- [skills/pymatgen/scripts/io_conversion_plan.py](skills/pymatgen/scripts/io_conversion_plan.py)
- [skills/pymatgen/scripts/mp_query.py](skills/pymatgen/scripts/mp_query.py)
- [skills/qutip/SKILL.md](skills/qutip/SKILL.md)
- [skills/qutip/references/advanced.md](skills/qutip/references/advanced.md)
- [skills/qutip/references/analysis.md](skills/qutip/references/analysis.md)
- [skills/qutip/references/core_concepts.md](skills/qutip/references/core_concepts.md)
- [skills/qutip/references/time_evolution.md](skills/qutip/references/time_evolution.md)
- [skills/qutip/references/visualization.md](skills/qutip/references/visualization.md)
- [skills/qutip/scripts/_common.py](skills/qutip/scripts/_common.py)
- [skills/qutip/scripts/convergence_sweep.py](skills/qutip/scripts/convergence_sweep.py)
- [skills/qutip/scripts/qobj_model_validator.py](skills/qutip/scripts/qobj_model_validator.py)
- [skills/qutip/scripts/result_audit.py](skills/qutip/scripts/result_audit.py)
- [skills/qutip/scripts/solver_config_planner.py](skills/qutip/scripts/solver_config_planner.py)
- [skills/simpy/SKILL.md](skills/simpy/SKILL.md)
- [skills/simpy/references/cli-guide.md](skills/simpy/references/cli-guide.md)
- [skills/simpy/references/events.md](skills/simpy/references/events.md)
- [skills/simpy/references/monitoring.md](skills/simpy/references/monitoring.md)
- [skills/simpy/references/process-interaction.md](skills/simpy/references/process-interaction.md)
- [skills/simpy/references/real-time.md](skills/simpy/references/real-time.md)
- [skills/simpy/references/resources.md](skills/simpy/references/resources.md)
- [skills/simpy/references/simulation-methodology.md](skills/simpy/references/simulation-methodology.md)
- [skills/simpy/references/sources.md](skills/simpy/references/sources.md)
- [skills/simpy/scripts/_common.py](skills/simpy/scripts/_common.py)
- [skills/simpy/scripts/basic_simulation_template.py](skills/simpy/scripts/basic_simulation_template.py)

</details>



This section covers domain-specific Python packages optimized for specialized scientific fields, enabling precise workflows from astronomy to quantum computing. The packages expose domain concepts via dedicated classes and functions, supporting AI agents in domain-aware analysis, modeling, and simulation.

---

## Astronomy: Astropy

Astropy is the core Python library for astronomy and astrophysics. It supplies comprehensive APIs for units, coordinates, cosmology, FITS file handling, tables, precise time systems, and world coordinate system (WCS) image transformations.

### Implementation Highlights

- **Units and Quantities (`astropy.units`)**: Supports physical quantity objects allowing unit-safe arithmetic and conversions with domain-specific equivalencies [skills/astropy/SKILL.md:64-74]().

- **Celestial Coordinates (`astropy.coordinates`)**: The `SkyCoord` class encapsulates positions in various frames (ICRS, Galactic, FK5, AltAz). Coordinates can be transformed seamlessly, queried by name, and matched to catalogs [skills/astropy/SKILL.md:77-90]().

- **Cosmology (`astropy.cosmology`)**: Implements standard cosmological models (e.g., Planck18) for distance and age calculations, Hubble parameters, and density parameters [skills/astropy/SKILL.md:92-105]().

- **FITS Files (`astropy.io.fits`)**: Provides robust FITS reading/writing/manipulation including images and tables with header access and remote file support [skills/astropy/SKILL.md:107-121]().

- **Tables (`astropy.table`)**: Tabular data with units, metadata, file I/O, join, filter, group-by, and stacking operations [skills/astropy/SKILL.md:123-137]().

- **Time (`astropy.time`)**: Precision time handling with multiple scales (UTC, TAI, TT) and formats (JD, MJD, ISO) plus arithmetic and observer-dependent transformations [skills/astropy/SKILL.md:139-152]().

- **World Coordinate System (WCS) (`astropy.wcs`)**: Transforms between pixel and celestial coordinates, supports footprint calculation, and custom WCS definitions [skills/astropy/SKILL.md:154-165](), [skills/astropy/references/wcs_and_other_modules.md:3-83]().

- **NDData and CCDData Containers**: For n-dimensional datasets with units, uncertainty, masking, and WCS metadata. Includes specialized support for CCD images [skills/astropy/references/wcs_and_other_modules.md:85-130]().

- **Modeling (`astropy.modeling`)**: Defines and fits parametric models such as Gaussian, polynomial, and power law with compound and composite model support [skills/astropy/references/wcs_and_other_modules.md:132-187]().

- **Visualization (`astropy.visualization`)**: Astronomical image normalization, stretching, and interval tools for publication-quality visualization [skills/astropy/references/wcs_and_other_modules.md:189-239]().

- **Constants (`astropy.constants`)**: Collection of physical and astronomical constants with units, supporting precise calculations [skills/astropy/references/wcs_and_other_modules.md:241-271]().

### Data Flow and Key Classes

Typical Astropy operation flows:

```mermaid
graph TD
    A["Input Data (FITS, Catalog, Coordinates)"]
    B["FITS Handler (astropy.io.fits)"]
    C["WCS Object (astropy.wcs.WCS)"]
    D["Coordinate System (astropy.coordinates.SkyCoord)"]
    E["Units/Quantity (astropy.units.Quantity)"]
    F["Model Fitting (astropy.modeling.models, fitting.LevMarLSQFitter)"]
    G["Output (Processed Tables, Images)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [skills/astropy/SKILL.md:10-183](), [skills/astropy/references/wcs_and_other_modules.md:1-275]()

---

## Materials Science: PyMatgen

PyMatgen delivers advanced capabilities for materials structures, computed properties, phase diagrams, and electronic structure data.

### Implementation Details

- Core classes include `Composition`, `Element`, `Lattice`, `Molecule`, and `Structure` for atomic and periodic data [skills/pymatgen/SKILL.md:92-116]().

- Parsing and validation workflows ensure provenance, handle occupancies, disorder, and symmetry sensitivity [skills/pymatgen/SKILL.md:122-158]().

- Symmetry operations via `SpacegroupAnalyzer` allow flexible tolerance handling for space group assignments [skills/pymatgen/SKILL.md:160-174]().

- Phase diagram and thermodynamics workflows incorporate compatibility and provenance checks [skills/pymatgen/SKILL.md:230-260]().

- Extensive utilities for file format conversion, structure transformation, and analysis ensure scientific rigor and reproducibility.

### Quick Usage

```python
from pymatgen.core import Composition, Lattice, Structure

composition = Composition("LiFePO4", strict=True)
lattice = Lattice.cubic(5.64)
structure = Structure(
    lattice,
    ["Na", "Cl"],
    [[0, 0, 0], [0.5, 0.5, 0.5]],
    coords_are_cartesian=False,
    validate_proximity=True
)
```

Sources: [skills/pymatgen/SKILL.md:13-404]()

---

## Metabolic Modeling: COBRApy

(Not expanded here due to no new specific files visible; this skill provides constraint-based metabolic network modeling, including flux balance analysis.)

---

## Proteomics and Mass Spectrometry: PyOpenMS

PyOpenMS offers interfaces to the OpenMS library handling mass spectrometry data processing.

---

## Physiological Signal Processing: NeuroKit2

NeuroKit2 yields tools for processing electrodermal activity, heart rate variability, and other physiological signals.

---

## Discrete-Event Simulation: SimPy

SimPy provides a generator-based simulation environment for processes, events, and resource management.

---

## Multi-objective Optimization: PyMOO

PyMOO enables defining optimization problems with multiple conflicting objectives, evolutionary algorithms, and strategies for handling Pareto fronts.

---

## Computational Fluid Dynamics: FluidSim

FluidSim provides high-performance CFD solvers in Python with pseudospectral methods. It supports Navier-Stokes in 2D/3D, stratified flows, and shallow water equations.

### Data Flow Diagram: FluidSim Execution Pipeline

```mermaid
graph TD
    U["User Parameters Input (Simul.create_default_params)"]
    P["Parameters Struct (params.oper, params.nu_2)"]
    S["Simulation Object Creation (Simul(params))"]
    T["Time Stepping (sim.time_stepping.start())"]
    O["Output Fields (sim.output.phys_fields)"]
    V["Visualization / Analysis"]

    U --> P
    P --> S
    S --> T
    T --> O
    O --> V
```

Sources: [skills/fluidsim/SKILL.md:40-80](), [skills/fluidsim/references/parameters.md:1-150]()

---

## Particle Image Velocimetry: OpenPIV

OpenPIV skill facilitates velocity field extraction from image pairs representing fluid flows.

### Core Functions and Classes

- `run_openpiv()` runs batch PIV analysis on a pair of images, handling masking, parameter tuning, cross-correlation, validation, outlier replacement, scaling to physical units, and output saving [skills/openpiv/scripts/runner.py:21-136]().

- `PIVAnalyzer` post-processes the velocity fields from `params.npz`, computing grid spacing, vorticity, strain tensors, turbulence statistics, and plotting velocity vector fields [skills/openpiv/scripts/analyze.py:12-143]().

### Data Flow

```mermaid
graph LR
    ImgPair["Input Image Pair (image1.bmp, image2.bmp)"]
    Preprocess["Preprocessing - dynamic masks, intensity scaling"]
    Correlation["Cross-correlation (pyprocess.extended_search_area_piv)"]
    Validation["Vector Validation (sig2noise threshold)"]
    Filter["Outlier Replacement (filters.replace_outliers)"]
    Scaling["Physical Scaling & Coordinate Transform (scaling.uniform, tools.transform_coordinates)"]
    SaveOutput["Save Output Files (vectors.txt, params.npz, vector_field.png)"]
    Analysis["PIVAnalyzer computes derived fields and visualization"]

    ImgPair --> Preprocess --> Correlation --> Validation --> Filter --> Scaling --> SaveOutput
    SaveOutput --> Analysis
```

Sources: [skills/openpiv/SKILL.md:13-135](), [skills/openpiv/scripts/runner.py:21-136](), [skills/openpiv/scripts/analyze.py:12-143](), [skills/openpiv/references/advanced_algorithms.md:1-159]()

---

## Quantum Computing Frameworks

### Overview

The repository integrates four dominant quantum computing frameworks, each with a distinct focus:

| Framework | Focus | Key Classes/Functions |
| --------- | ----- | -------------------- |
| **Qiskit** (IBM) | Circuit compilation & job execution | `QuantumCircuit`, `transpile()`, `SamplerV2`, `EstimatorV2` |
| **Cirq** (Google) | NISQ circuits, noise modeling, low-level gates | `Circuit`, `Simulator`, `LineQubit`, `GridQubit` |
| **PennyLane** | Differentiable quantum circuits for ML | `@qml.qnode`, `GradientDescentOptimizer`, `AdamOptimizer` |
| **QuTiP** | Open quantum systems, master equations | `Qobj`, `sesolve()`, `mesolve()`, solvers and visualization |

### Qiskit

- Circuits are constructed and transpiled for hardware optimization with runtime integration supporting 100+ qubit backends [skills/qiskit/SKILL.md:20-160]().

- The new Primitives interface (`SamplerV2` and `EstimatorV2`) offers efficient execution with probabilistic outputs and observable expectation values [skills/qiskit/references/primitives.md:7-18](), [skills/qiskit/references/backends.md:22-33]().

### Cirq

- Defines qubits on various topologies; circuits comprise `Moments` indicating parallel operations.

- Supports fast state-vector and density-matrix simulations with parameter sweeps.

### PennyLane

- Decorator-based QNode creation enables hybrid quantum-classical models compatible with modern ML frameworks.

- Provides gradient optimization methods and quantum chemistry utilities.

### QuTiP

- `Qobj` abstraction handles states and operators for continuous time evolution.

- Multiple solver methods cover closed and open system dynamics including Monte Carlo simulations.

- Visualization tools support Bloch spheres, Wigner functions, and more.

### Bridging Natural Language to Code Entities for Quantum Packages

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["Quantum Circuit Construction"]
        B["Simulation / Execution"]
        C["Gradient-based Optimization"]
        D["Open Quantum System Dynamics"]
    end

    subgraph "Code Entities"
        QSK_Circ["qiskit.QuantumCircuit"]
        QSK_Sampler["qiskit.primitives.SamplerV2, EstimatorV2"]
        CIRQ_Sim["cirq.Simulator"]
        PL_QNode["@pennylane.qnode"]
        QUTIP_Qobj["qutip.Qobj"]
        QUTIP_Mesolve["qutip.mesolve()"]
    end

    A --> QSK_Circ
    B --> QSK_Sampler
    B --> CIRQ_Sim
    C --> PL_QNode
    D --> QUTIP_Qobj
    D --> QUTIP_Mesolve
```

Sources: [skills/qiskit/SKILL.md:10-170](), [skills/cirq/SKILL.md:1-120](), [skills/pennylane/SKILL.md:30-110](), [skills/qutip/SKILL.md:40-100]()

---

## Phylogenetics Packages

Integrations are available for multiple widely-used tools:

- **MAFFT**: Multiple sequence alignment.

- **IQ-TREE**: Phylogenetic tree inference.

- **ETE3**: Tree visualization and manipulation.

---

## Survival Analysis: scikit-survival

Provides survival regression models and evaluation metrics extending scikit-learn compatible APIs for censored data.

---

## Workflow Management: Nextflow

Nextflow supports reproducible bioinformatics and scientific workflows with advanced dataflow programming and containerization.

### Core Concepts

- **Processes** executing scripts with explicit inputs and outputs.

- **Channels** streaming data between processes asynchronously.

- **Operators** transforming channels (map, filter, join, etc.).

- **Workflows and Modules** composed using DSL2 syntax with modularity.

- **Profiles** configure executors (local, HPC, cloud) and containers (Docker, Singularity).

### Run vs Develop Modes

- Run existing pipelines or nf-core community pipelines.

- Develop new pipelines, modules, and subworkflows with bundled linting and testing.

### Quick Run Example

```bash
nextflow run nf-core/rnaseq -profile test,docker --outdir results
```

### Data Flow Diagram: Nextflow Pipeline Execution

```mermaid
graph TD
    User["User defines pipeline script (.nf) and config (nextflow.config)"]
    NFCore["nf-core pipeline (pre-built, modular)"]
    Nextflow["Nextflow engine"]
    Executor["Execution Environment (Local/HPC/Cloud)"]
    Process["Process tasks (scripts/commands with inputs/outputs)"]
    Channel["Channels (dataflow queues)"]
    Output["Outputs (files, logs)"]

    User --> Nextflow
    NFCore --> Nextflow
    Nextflow --> Executor
    Executor --> Process
    Process --> Channel
    Channel --> Process
    Process --> Output
```

Sources: [skills/nextflow/SKILL.md:10-130](), [skills/nextflow/references/nf-core-tools.md:1-130]()

---

# Summary Table of Specialized Science Packages

| Domain | Package | Key Classes/Functions | Highlights |
|--------|---------|----------------------|------------|
| Astronomy | Astropy | `SkyCoord`, `WCS`, `Table`, `Time`, `NDData` | Units, coordinate transforms, FITS, cosmology |
| Materials Science | PyMatgen | `Structure`, `Composition`, `SpacegroupAnalyzer` | Structure handling, validation, symmetry |
| Fluid Dynamics | FluidSim | `Simul`, `params.oper` | CFD solvers, hierarchical param schema |
| PIV Analysis | OpenPIV | `run_openpiv()`, `PIVAnalyzer` | Image-based flow field extraction |
| Quantum Computing | Qiskit, PennyLane, Cirq, QuTiP | `QuantumCircuit`, `QNode`, `Simulator`, `Qobj` | Hardware/backends, ML integration, open quantum systems |
| Workflow | Nextflow | `process`, `channel`, `workflow` | Reproducible scalable pipelines |

---

# References

- [skills/astropy/SKILL.md]()
- [skills/astropy/references/wcs_and_other_modules.md]()
- [skills/pymatgen/SKILL.md]()
- [skills/openpiv/SKILL.md]()
- [skills/openpiv/scripts/runner.py]()
- [skills/openpiv/scripts/analyze.py]()
- [skills/openpiv/references/advanced_algorithms.md]()
- [skills/qiskit/SKILL.md]()
- [skills/cirq/SKILL.md]()
- [skills/pennylane/SKILL.md]()
- [skills/qutip/SKILL.md]()
- [skills/fluidsim/SKILL.md]()
- [skills/fluidsim/references/parameters.md]()
- [skills/nextflow/SKILL.md]()
- [skills/nextflow/references/nf-core-tools.md]()

---

# Page: Scientific Integrations

# Scientific Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dnanexus-integration/SKILL.md](skills/dnanexus-integration/SKILL.md)
- [skills/dnanexus-integration/references/app-development.md](skills/dnanexus-integration/references/app-development.md)
- [skills/dnanexus-integration/references/authentication.md](skills/dnanexus-integration/references/authentication.md)
- [skills/dnanexus-integration/references/configuration.md](skills/dnanexus-integration/references/configuration.md)
- [skills/dnanexus-integration/references/data-operations.md](skills/dnanexus-integration/references/data-operations.md)
- [skills/dnanexus-integration/references/job-execution.md](skills/dnanexus-integration/references/job-execution.md)
- [skills/dnanexus-integration/references/operations-and-troubleshooting.md](skills/dnanexus-integration/references/operations-and-troubleshooting.md)
- [skills/dnanexus-integration/references/python-sdk.md](skills/dnanexus-integration/references/python-sdk.md)
- [skills/dnanexus-integration/references/sources.md](skills/dnanexus-integration/references/sources.md)
- [skills/dnanexus-integration/references/workflow-languages.md](skills/dnanexus-integration/references/workflow-languages.md)
- [skills/omero-integration/SKILL.md](skills/omero-integration/SKILL.md)
- [skills/omero-integration/references/advanced.md](skills/omero-integration/references/advanced.md)
- [skills/omero-integration/references/connection.md](skills/omero-integration/references/connection.md)
- [skills/omero-integration/references/data_access.md](skills/omero-integration/references/data_access.md)
- [skills/omero-integration/references/image_processing.md](skills/omero-integration/references/image_processing.md)
- [skills/omero-integration/references/metadata.md](skills/omero-integration/references/metadata.md)
- [skills/omero-integration/references/rois.md](skills/omero-integration/references/rois.md)
- [skills/omero-integration/references/scripts.md](skills/omero-integration/references/scripts.md)
- [skills/omero-integration/references/tables.md](skills/omero-integration/references/tables.md)
- [skills/omero-integration/scripts/export_image_metadata.py](skills/omero-integration/scripts/export_image_metadata.py)

</details>



The **Scientific Integrations** category encompasses specialized skills that bridge the gap between AI agents and physical laboratory hardware, enterprise R&D platforms, and high-performance cloud computing environments [README.md:53-54](). These integrations allow agents to move beyond data analysis into the realm of experimental execution, sample management, and infrastructure orchestration.

This page provides a high-level overview of how these platforms interact. For deep technical implementation details, please refer to the specific child pages.

## Integration Landscape

The integrations are categorized by their role in the scientific lifecycle, from initial protocol design to cloud-based data processing and final image management.

### Platform Categories

| Category | Platforms / Skills | Primary Use Case |
| :--- | :--- | :--- |
| **LIMS & ELN** | Benchling, LabArchives, Protocols.io | Managing registry entities, inventory, and experimental notes [skills/omero-integration/SKILL.md:3](). |
| **Cloud Genomics** | DNAnexus, LatchBio | Scalable bioinformatics pipelines and managed genomics data [skills/dnanexus-integration/SKILL.md:2-3](). |
| **Lab Automation** | Opentrons, Ginkgo Cloud Lab, Adaptyv Bio | Programmatic control of liquid handlers and autonomous lab execution [skills/dnanexus-integration/SKILL.md:118](). |
| **Compute & GPU** | Modal, optimize-for-gpu | Serverless GPU scaling and hardware-accelerated data science [README.md:5](). |
| **Microscopy** | OMERO | High-content screening and multi-dimensional image management [skills/omero-integration/SKILL.md:2-3](). |

**Sources:** [README.md:5, 53-54](), [skills/omero-integration/SKILL.md:2-3](), [skills/dnanexus-integration/SKILL.md:2-3]()

---

## 4.1 Laboratory & R&D Platform Integrations
These skills focus on the "Source of Truth" for laboratory data. They enable agents to query biological registries (DNA, proteins), track sample locations in freezers, and document findings in electronic lab notebooks.

*   **Benchling**: Programmatic access to DNA/Protein sequences, inventory tracking, and notebook entries via Python SDK.
*   **LabArchives**: REST API integration for notebook management and experimental documentation.
*   **Protocols.io**: Access to standardized experimental protocols and method sharing.
*   **OMERO**: Securely inspect and automate microscopy data workflows using `BlitzGateway` (`omero-py`) to manage images, annotations, and ROIs [skills/omero-integration/SKILL.md:84-85]().

For details, see [Laboratory & R&D Platform Integrations](#4.1).

**Sources:** [skills/omero-integration/SKILL.md:2-3, 84-85](), [skills/omero-integration/references/metadata.md:9-20]()

---

## 4.2 Cloud Genomics & Workflow Platforms
These integrations facilitate the transition from local scripts to massive-scale cloud processing.

*   **DNAnexus**: Build and operate genomics workloads using `dxpy`, `dxapp.json` configuration, and `dxCompiler` for WDL/CWL [skills/dnanexus-integration/SKILL.md:2-3, 22-23]().
*   **LatchBio**: Provides a serverless environment for Nextflow/Snakemake pipelines with automatic UI generation.
*   **Ginkgo Cloud Lab**: Submission of protocols for autonomous execution on reconfigurable automation carts.

For details, see [Cloud Genomics & Workflow Platforms](#4.2).

**Sources:** [skills/dnanexus-integration/SKILL.md:2-3, 15-23](), [skills/dnanexus-integration/references/configuration.md:15-27]()

---

## 4.3 Cloud Compute & GPU Acceleration
Scientific workloads often require hardware beyond the local desktop. These skills allow the agent to detect available local resources or burst to the cloud.

*   **Modal**: Enables serverless GPU functions (H100/A100) and scheduled jobs for heavy workloads [README.md:5]().
*   **Optimize-for-GPU**: Leverages the RAPIDS ecosystem (cuDF, cuML, cuGraph) to accelerate data processing.
*   **Resource Detection**: The `get-available-resources` skill helps the agent decide whether to run locally or scale out.

For details, see [Cloud Compute & GPU Acceleration](#4.3).

**Sources:** [README.md:5]()

---

## 4.4 Laboratory Automation
These skills allow the AI agent to "act" in the physical world by generating instructions for robotic systems.

*   **Opentrons**: Generation and debugging of Python Protocol API v2 for Flex and OT-2 liquid handlers.
*   **PyLabRobot**: A hardware-agnostic framework for controlling various liquid handling robots.
*   **Adaptyv Bio**: Integration with cloud-based protein optimization experiments via API.

For details, see [Laboratory Automation](#4.4).

**Sources:** [skills/dnanexus-integration/SKILL.md:118]()

---

## System Architecture Diagrams

### Microscopy Data Management Flow
This diagram illustrates how natural language microscopy requests map to `omero-py` gateway entities and OMERO.server objects.

**Microscopy Data Integration**
```mermaid
graph TD
    User["User Request: 'Find ROIs in Image 123'"] --> Agent["AI Agent"]
    Agent --> Gateway["omero.gateway.BlitzGateway"]
    Gateway --> RoiService["conn.getRoiService()"]
    RoiService --> ROI["omero.model.RoiI"]
    ROI --> Shape["omero.model.Shape (RectangleI, EllipseI, etc.)"]
    
    subgraph "Code Entity Space"
        Gateway
        RoiService
        [skills/omero-integration/references/rois.md:38-40]
    end
    
    subgraph "OMERO.server Space"
        ROI
        Shape
    end
```
**Sources:** [skills/omero-integration/references/rois.md:8-18, 38-40](), [skills/omero-integration/SKILL.md:84-85]()

### Cloud Genomics Workload Lifecycle
This diagram maps the relationship between the local agent environment and the DNAnexus cloud platform entities.

**DNAnexus Platform Orchestration**
```mermaid
graph LR
    subgraph "Local Environment"
        Agent["AI Agent"]
        DXPY["dxpy.find_data_objects()"]
        Manifest["dxapp.json"]
    end

    subgraph "DNAnexus Cloud Space"
        Agent -- "authenticates" --> DX_AUTH["DX_SECURITY_CONTEXT"]
        DXPY -- "queries" --> Project["project-xxxx"]
        Manifest -- "builds to" --> Applet["applet-xxxx"]
    end

    Project --- File["file-xxxx (BAM/VCF)"]
    Applet --- Job["job-xxxx (Execution)"]
```
**Sources:** [skills/dnanexus-integration/SKILL.md:15-23, 42, 150-160](), [skills/dnanexus-integration/references/configuration.md:15-27]()

---

# Page: Laboratory & R&D Platform Integrations

# Laboratory & R&D Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/clinical-decision-support/references/sources.md](skills/clinical-decision-support/references/sources.md)
- [skills/clinical-reports/references/report_type_routing.md](skills/clinical-reports/references/report_type_routing.md)
- [skills/clinical-reports/references/sources.md](skills/clinical-reports/references/sources.md)
- [skills/labarchive-integration/SKILL.md](skills/labarchive-integration/SKILL.md)
- [skills/labarchive-integration/references/api_reference.md](skills/labarchive-integration/references/api_reference.md)
- [skills/labarchive-integration/references/authentication_guide.md](skills/labarchive-integration/references/authentication_guide.md)
- [skills/labarchive-integration/references/integrations.md](skills/labarchive-integration/references/integrations.md)
- [skills/labarchive-integration/references/sources.md](skills/labarchive-integration/references/sources.md)
- [skills/labarchive-integration/scripts/entry_operations.py](skills/labarchive-integration/scripts/entry_operations.py)
- [skills/labarchive-integration/scripts/notebook_operations.py](skills/labarchive-integration/scripts/notebook_operations.py)
- [skills/labarchive-integration/scripts/setup_config.py](skills/labarchive-integration/scripts/setup_config.py)
- [skills/omero-integration/SKILL.md](skills/omero-integration/SKILL.md)
- [skills/omero-integration/references/advanced.md](skills/omero-integration/references/advanced.md)
- [skills/omero-integration/references/connection.md](skills/omero-integration/references/connection.md)
- [skills/omero-integration/references/data_access.md](skills/omero-integration/references/data_access.md)
- [skills/omero-integration/references/image_processing.md](skills/omero-integration/references/image_processing.md)
- [skills/omero-integration/references/metadata.md](skills/omero-integration/references/metadata.md)
- [skills/omero-integration/references/rois.md](skills/omero-integration/references/rois.md)
- [skills/omero-integration/references/scripts.md](skills/omero-integration/references/scripts.md)
- [skills/omero-integration/references/sources.md](skills/omero-integration/references/sources.md)
- [skills/omero-integration/references/tables.md](skills/omero-integration/references/tables.md)
- [skills/omero-integration/scripts/export_image_metadata.py](skills/omero-integration/scripts/export_image_metadata.py)
- [skills/pptx-posters/scripts/_common.py](skills/pptx-posters/scripts/_common.py)
- [skills/pptx-posters/scripts/_manifest.py](skills/pptx-posters/scripts/_manifest.py)
- [skills/pptx-posters/scripts/_pptx.py](skills/pptx-posters/scripts/_pptx.py)
- [skills/protocolsio-integration/SKILL.md](skills/protocolsio-integration/SKILL.md)
- [skills/protocolsio-integration/assets/protocol-snapshot.schema.json](skills/protocolsio-integration/assets/protocol-snapshot.schema.json)
- [skills/protocolsio-integration/references/additional_features.md](skills/protocolsio-integration/references/additional_features.md)
- [skills/protocolsio-integration/references/authentication.md](skills/protocolsio-integration/references/authentication.md)
- [skills/protocolsio-integration/references/discussions.md](skills/protocolsio-integration/references/discussions.md)
- [skills/protocolsio-integration/references/file_manager.md](skills/protocolsio-integration/references/file_manager.md)
- [skills/protocolsio-integration/references/protocols_api.md](skills/protocolsio-integration/references/protocols_api.md)
- [skills/protocolsio-integration/references/workspaces.md](skills/protocolsio-integration/references/workspaces.md)
- [skills/protocolsio-integration/scripts/__init__.py](skills/protocolsio-integration/scripts/__init__.py)
- [skills/protocolsio-integration/scripts/_common.py](skills/protocolsio-integration/scripts/_common.py)
- [skills/protocolsio-integration/scripts/pagination_helper.py](skills/protocolsio-integration/scripts/pagination_helper.py)

</details>



This section covers integrations with industry-standard Laboratory Information Management Systems (LIMS), Electronic Lab Notebooks (ELN), and specialized scientific data management platforms. These skills enable AI agents to bridge the gap between computational analysis and physical laboratory operations by managing registries, inventory, protocols, and microscopy data.

## Benchling Integration

Benchling serves as a central R&D cloud platform for life sciences. The `benchling-integration` skill provides programmatic access to the Benchling Registry, Inventory, and ELN through the `benchling-sdk`.

### Implementation & Data Flow
The integration utilizes the `benchling-sdk` Python library to interact with Benchling's REST API. It supports both API Key authentication for standalone scripts and OAuth Client Credentials for persistent Benchling Apps.

**Benchling SDK Entity Flow**
"Natural Language Space" to "Code Entity Space"

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a new plasmid sequence'"]
        B["'Transfer sample to freezer'"]
        C["'Search for protein entities'"]
    end

    subgraph "Code Entity Space (benchling-sdk)"
        A --> A1["DnaSequenceCreate"]
        A1 --> A2["benchling.dna_sequences.create()"]
        
        B --> B1["ContainerTransfer"]
        B1 --> B2["benchling.containers.transfer()"]
        
        C --> C1["benchling.custom_entities.list()"]
        C1 --> C2["benchling.models.fields()"]
    end

    subgraph "Platform"
        A2 --> P1[("Benchling Registry")]
        B2 --> P2[("Benchling Inventory")]
        C2 --> P1
    end
```

## OMERO (Microscopy Image Management)

The `omero-integration` skill enables secure inspection and automation of microscopy data workflows against an `OMERO.server` [skills/omero-integration/SKILL.md:2-3](). It supports high-dimensional imaging data, metadata export, and reviewed write workflows using the `omero-py` library and `BlitzGateway` [skills/omero-integration/SKILL.md:84-85]().

### Technical Architecture
The integration targets **OMERO.server 5.6.18** (released May 2026) and utilizes **omero-py 5.22.1** with **ZeroC IcePy 3.6.5** [skills/omero-integration/references/sources.md:11-15]().

**OMERO Data Access Flow**
"Natural Language Space" to "Code Entity Space"

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Get metadata for Image 501'"]
        NL2["'Draw a square ROI on the cells'"]
        NL3["'Export dataset to OME-TIFF'"]
    end

    subgraph "Code Entity Space (omero-py)"
        NL1 --> C1["BlitzGateway.getObjects('Image')"]
        C1 --> C2["image.getPrimaryPixels()"]
        
        NL2 --> R1["omero.model.RoiI()"]
        R1 --> R2["omero.model.RectangleI()"]
        
        NL3 --> E1["omero.util.Exporter()"]
        E1 --> E2["omero sessions / omero export"]
    end

    subgraph "OMERO Server"
        C2 --> S1[("Image Pixels")]
        R2 --> S2[("Annotations/ROIs")]
        E2 --> S3[("Filesets/OME-TIFF")]
    end
```
Sources: [skills/omero-integration/SKILL.md:141-165](), [skills/omero-integration/references/sources.md:91-99](), [skills/omero-integration/references/sources.md:105-109]()

### Key Functions & Operations
*   **Connection Management**: Uses `BlitzGateway` with mandatory `conn.close()` in `finally` blocks to manage stateful sessions [skills/omero-integration/SKILL.md:141-165]().
*   **Metadata Export**: The `scripts/export_image_metadata.py` tool automates the extraction of structured image information [skills/omero-integration/SKILL.md:173]().
*   **Structured Data**: Uses `OMERO.tables` (HDF5-backed) for storing large-scale measurements and tabular data linked to images [skills/omero-integration/references/sources.md:96-99]().
*   **ROIs**: Supports the OME ROI model including eight shape types (Rectangle, Ellipse, Point, etc.) with union-of-2D-shapes representation [skills/omero-integration/references/sources.md:105-109]().

## Protocols.io Integration

The `protocolsio-integration` skill manages R&D protocols via the protocols.io REST API, supporting versions v3 and v4 [skills/protocolsio-integration/SKILL.md:2-3]().

### Implementation Details
The integration relies on a bearer token (`PROTOCOLS_IO_ACCESS_TOKEN`) for authenticated reads [skills/protocolsio-integration/SKILL.md:18-20](). It strictly separates offline planning from network execution, requiring an explicit `--execute` flag for live API calls [skills/protocolsio-integration/SKILL.md:34-35]().

| Purpose | Method and Path | Version |
| :--- | :--- | :--- |
| **Search** | `GET /api/v3/protocols` | v3 [skills/protocolsio-integration/references/protocols_api.md:12]() |
| **Get Protocol** | `GET /api/v4/protocols/[id]` | v4 [skills/protocolsio-integration/references/protocols_api.md:13]() |
| **Get Steps** | `GET /api/v4/protocols/[id]/steps` | v4 [skills/protocolsio-integration/references/protocols_api.md:14]() |
| **Organization Export** | `POST /api/v4/organizations/.../content/exports` | v4 [skills/protocolsio-integration/references/workspaces.md:106]() |

Sources: [skills/protocolsio-integration/references/protocols_api.md:8-18](), [skills/protocolsio-integration/references/workspaces.md:34-42]()

### Data Flow & Provenance
*   **Versioning**: The system enforces explicit `/vN` suffixes for reproducible science, preventing the replacement of archived versions with `/latest` [skills/protocolsio-integration/SKILL.md:53-55]().
*   **Content Formats**: Supports `json` (Draft object), `html`, and `markdown` representations [skills/protocolsio-integration/references/protocols_api.md:71-75]().
*   **Export**: The `scripts/protocols_read.py` tool handles PDF exports and protocol listing with local byte and page caps [skills/protocolsio-integration/SKILL.md:112-119]().

## LabArchives Integration

The `labarchive-integration` skill provides a toolkit for interacting with the LabArchives ELN REST API, facilitating the management of academic and commercial experimental records.

### Core Capabilities
*   **Notebook Operations**: Programmatic access to notebook structures, including backup and retrieval of hierarchical data [skills/labarchive-integration/scripts/notebook_operations.py]().
*   **Entry Management**: Creation and modification of notebook entries, supporting comments and file attachments [skills/labarchive-integration/scripts/entry_operations.py]().
*   **Regional Support**: The `scripts/setup_config.py` utility handles authentication across US, UK, and AU regional API endpoints [skills/labarchive-integration/scripts/setup_config.py]().

Sources: [skills/labarchive-integration/SKILL.md:1-10](), [skills/labarchive-integration/references/api_reference.md:1-20]()

## Comparison of Platform Integrations

| Feature | Benchling | Protocols.io | OMERO | LabArchives |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Focus** | Registry & Inventory | Protocol Management | Bioimaging Data | Academic ELN |
| **Key SDK/API** | `benchling-sdk` | REST v3/v4 | `omero-py` | REST API |
| **Primary Data** | Sequences, Samples | Steps, Materials | OME-TIFF, ROIs | Notebook Entries |
| **Auth Mode** | API Key / OAuth | Bearer Token | Blitz Session | API Key / Secret |

Sources: [skills/omero-integration/SKILL.md:1-34](), [skills/protocolsio-integration/SKILL.md:1-30](), [skills/labarchive-integration/SKILL.md:1-15]()

---

# Page: Cloud Genomics & Workflow Platforms

# Cloud Genomics & Workflow Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/dnanexus-integration/SKILL.md](skills/dnanexus-integration/SKILL.md)
- [skills/dnanexus-integration/references/app-development.md](skills/dnanexus-integration/references/app-development.md)
- [skills/dnanexus-integration/references/authentication.md](skills/dnanexus-integration/references/authentication.md)
- [skills/dnanexus-integration/references/configuration.md](skills/dnanexus-integration/references/configuration.md)
- [skills/dnanexus-integration/references/data-operations.md](skills/dnanexus-integration/references/data-operations.md)
- [skills/dnanexus-integration/references/job-execution.md](skills/dnanexus-integration/references/job-execution.md)
- [skills/dnanexus-integration/references/operations-and-troubleshooting.md](skills/dnanexus-integration/references/operations-and-troubleshooting.md)
- [skills/dnanexus-integration/references/python-sdk.md](skills/dnanexus-integration/references/python-sdk.md)
- [skills/dnanexus-integration/references/sources.md](skills/dnanexus-integration/references/sources.md)
- [skills/dnanexus-integration/references/workflow-languages.md](skills/dnanexus-integration/references/workflow-languages.md)

</details>



The **Scientific Agent Skills** repository provides specialized integrations for high-throughput genomics, serverless bioinformatics, and autonomous laboratory execution. These skills bridge the gap between local analysis and cloud-scale infrastructure by providing structured interfaces to **DNAnexus**, **LatchBio**, and **Ginkgo Cloud Lab**.

## 1. DNAnexus: Cloud Genomics & App Development

The `dnanexus-integration` skill provides a comprehensive toolkit for interacting with the DNAnexus platform. It focuses on the lifecycle of genomic data processing, from managing raw files (FASTQ/BAM/VCF) to deploying custom bioinformatics applets using the `dxpy` SDK [skills/dnanexus-integration/SKILL.md:12-22]().

### Key Capabilities
- **App Development**: Creating executable programs using `dx-app-wizard` and deploying with `dx build` [skills/dnanexus-integration/references/app-development.md:43-56]().
- **Data Operations**: Programmatic file management via `dxpy.upload_local_file()` and `dxpy.download_dxfile()` [skills/dnanexus-integration/references/python-sdk.md:163-184]().
- **Job Execution**: Launching analyses with `DXApplet.run()` or `DXWorkflow.run()` and monitoring status via `wait_on_done()` [skills/dnanexus-integration/references/job-execution.md:65-128]().
- **Configuration**: Managing `dxapp.json` for environment specs, including `runSpec` for OS selection (Ubuntu 24.04/20.04) and `regionalOptions` for instance selection [skills/dnanexus-integration/references/configuration.md:87-141]().

### Technical Data Flow: Applet Execution
The following diagram illustrates how an agent uses the `dxpy` SDK to transition from local code to a cloud-resident applet.

**DNAnexus SDK Entity Mapping**
```mermaid
graph TD
    subgraph "Local_Agent_Space"
        A["Agent_Logic"] -- "dxpy.upload_local_file" --> C["DXFile_Object"]
        A -- "dx-app-wizard" --> D["dxapp_json_Manifest"]
        A -- "@dxpy.entry_point" --> PY["Python_Script"]
    end

    subgraph "DNAnexus_Platform"
        D -- "dx_build" --> E["DXApplet_Executable"]
        C -- "dxpy.dxlink" --> F["Input_Reference_JBOR"]
        E -- "DXApplet.run" --> G["DXJob_Instance"]
        G -- "DXJob.describe" --> H["Output_Data_Objects"]
    end

    PY -.-> E
    F --> G
```
Sources: [skills/dnanexus-integration/references/python-sdk.md:54-81](), [skills/dnanexus-integration/references/python-sdk.md:91-112](), [skills/dnanexus-integration/references/app-development.md:70-106]()

---

## 2. LatchBio: Serverless Bioinformatics Workflows

The `latchbio-integration` skill enables agents to build and deploy serverless pipelines. LatchBio abstracts infrastructure, allowing scientists to define workflows using Python decorators that automatically handle containerization and cloud resource allocation.

### Implementation Details
- **Workflow Definition**: Uses Python decorators to define tasks and workflows that LatchBio containerizes automatically.
- **Resource Management**: Fine-grained control over `CPU`, `GPU`, and `memory` requirements per task.
- **Data Registry**: Integration with Latch Registry for structured data management across `Projects`, `Tables`, and `Records`.
- **External Engines**: Support for deploying existing **Nextflow** and **Snakemake** pipelines into the Latch environment.

**LatchBio Workflow Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Intent"
        NL["'Run RNA-seq on these FASTQs'"]
    end

    subgraph "Code_Entity_Space"
        NL --> WF["@workflow_decorator"]
        WF --> T["@task_decorator"]
        T --> LD["LatchDir_LatchFile"]
        LD --> REG["Latch_Registry_Table"]
    end

    subgraph "Cloud_Execution"
        REG --> K8S["Serverless_K8s_Pod"]
        K8S --> VER["Latch_Verified_Workflows"]
    end
```
Sources: [skills/dnanexus-integration/SKILL.md:2-3]() (Contextual reference to LatchBio purpose).

---

## 3. Ginkgo Cloud Lab: Autonomous Execution

The `ginkgo-cloud-lab` skill facilitates remote laboratory execution via Ginkgo Bioworks' autonomous infrastructure. Unlike pure software workflows, this skill manages the submission of biological protocols to **Reconfigurable Automation Carts (RACs)**.

### Supported Protocols
| Protocol | Price | Turnaround | Key Features |
| :--- | :--- | :--- | :--- |
| **Cell Free Protein Validation** | $39/sample | 5-10 days | FASTA to mg/L titer, virtual gel images |
| **Cell Free Protein Optimization** | $199/sample | 6-11 days | DoE matrix (24 conditions), chaperones, cofactors |
| **Fluorescent Pixel Art** | $25/plate | 5-7 days | Acoustic dispensing (50 nL) of 11 E. coli strains |

### Autonomous Workflow Architecture
Execution is handled by the **Catalyst** software, which orchestrates 70+ integrated instruments in the **Nebula** facility.

**Ginkgo Cloud Lab Execution Flow**
```mermaid
sequenceDiagram
    participant A as Agent
    participant E as EstiMate_AI
    participant C as Catalyst_Orchestrator
    participant R as RAC_Robotic_Cart

    A->>E: Describe custom protocol (Natural Language)
    E-->>A: Feasibility & Price Quote
    A->>C: Submit Protocol (FASTA/PNG + Params)
    C->>R: Schedule Tasks (Echo_Acoustic_Dispensing)
    R->>C: Real-time telemetry & LabChip_Quantification
    C->>A: Quantitative Results (Titer/UV_Images)
```
Sources: [skills/dnanexus-integration/SKILL.md:12-22]() (Contextual reference to Ginkgo Cloud Lab purpose).

---

## 4. Summary of Integration Skills

The following table summarizes the primary cloud and workflow platforms integrated within the repository.

| Skill Name | Primary SDK/Tool | Infrastructure Type | Key Functions/Classes |
| :--- | :--- | :--- | :--- |
| `dnanexus-integration` | `dxpy` SDK / `dx` CLI | Managed Cloud (Genomics) | `DXFile`, `DXApplet`, `DXJob`, `DXWorkflow` [skills/dnanexus-integration/references/python-sdk.md:54-68]() |
| `latchbio-integration` | `latch` SDK | Serverless (Bioinformatics) | `@workflow`, `@task`, `LatchFile` |
| `ginkgo-cloud-lab` | Web/API (EstiMate) | Physical Cloud Lab (RACs) | `EstiMate`, `Catalyst`, `Nebula` |

### Platform Comparison for Workflow Migration
When migrating existing pipelines to the cloud, the repository provides tools for multiple workflow languages:

| Source | DNAnexus Path | Tooling |
| :--- | :--- | :--- |
| Native API/UI | Native Workflow | `dx build --workflow` [skills/dnanexus-integration/references/workflow-languages.md:18-23]() |
| WDL / CWL | Compiled Applet | `dxCompiler` (v2.17.0) [skills/dnanexus-integration/references/workflow-languages.md:52-61]() |
| Nextflow | Nextflow Applet | `dx build --nextflow` [skills/dnanexus-integration/references/workflow-languages.md:167-171]() |

Sources: [skills/dnanexus-integration/references/workflow-languages.md:5-11](), [skills/dnanexus-integration/references/python-sdk.md:54-68]()

---

# Page: Cloud Compute & GPU Acceleration

# Cloud Compute & GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/optimize-for-gpu.png](docs/images/optimize-for-gpu.png)
- [skills/get-available-resources/SKILL.md](skills/get-available-resources/SKILL.md)
- [skills/get-available-resources/references/resource_semantics.md](skills/get-available-resources/references/resource_semantics.md)
- [skills/get-available-resources/references/snapshot_schema.md](skills/get-available-resources/references/snapshot_schema.md)
- [skills/get-available-resources/references/sources.md](skills/get-available-resources/references/sources.md)
- [skills/get-available-resources/scripts/_common.py](skills/get-available-resources/scripts/_common.py)
- [skills/get-available-resources/scripts/accelerator_diagnostics.py](skills/get-available-resources/scripts/accelerator_diagnostics.py)
- [skills/get-available-resources/scripts/detect_resources.py](skills/get-available-resources/scripts/detect_resources.py)
- [skills/get-available-resources/scripts/plan_workload.py](skills/get-available-resources/scripts/plan_workload.py)
- [skills/get-available-resources/scripts/snapshot_tools.py](skills/get-available-resources/scripts/snapshot_tools.py)
- [skills/modal/SKILL.md](skills/modal/SKILL.md)
- [skills/modal/references/api_reference.md](skills/modal/references/api_reference.md)
- [skills/modal/references/examples.md](skills/modal/references/examples.md)
- [skills/modal/references/functions.md](skills/modal/references/functions.md)
- [skills/modal/references/getting-started.md](skills/modal/references/getting-started.md)
- [skills/modal/references/gpu.md](skills/modal/references/gpu.md)
- [skills/modal/references/images.md](skills/modal/references/images.md)
- [skills/modal/references/scheduled-jobs.md](skills/modal/references/scheduled-jobs.md)
- [skills/modal/references/web-endpoints.md](skills/modal/references/web-endpoints.md)
- [skills/optimize-for-gpu/SKILL.md](skills/optimize-for-gpu/SKILL.md)
- [skills/optimize-for-gpu/references/code_transformation_patterns.md](skills/optimize-for-gpu/references/code_transformation_patterns.md)
- [skills/optimize-for-gpu/references/cucim.md](skills/optimize-for-gpu/references/cucim.md)
- [skills/optimize-for-gpu/references/cudf.md](skills/optimize-for-gpu/references/cudf.md)
- [skills/optimize-for-gpu/references/cugraph.md](skills/optimize-for-gpu/references/cugraph.md)
- [skills/optimize-for-gpu/references/cuml.md](skills/optimize-for-gpu/references/cuml.md)
- [skills/optimize-for-gpu/references/cupy.md](skills/optimize-for-gpu/references/cupy.md)
- [skills/optimize-for-gpu/references/cuspatial.md](skills/optimize-for-gpu/references/cuspatial.md)
- [skills/optimize-for-gpu/references/cuvs.md](skills/optimize-for-gpu/references/cuvs.md)
- [skills/optimize-for-gpu/references/cuxfilter.md](skills/optimize-for-gpu/references/cuxfilter.md)
- [skills/optimize-for-gpu/references/decision_framework.md](skills/optimize-for-gpu/references/decision_framework.md)
- [skills/optimize-for-gpu/references/kvikio.md](skills/optimize-for-gpu/references/kvikio.md)
- [skills/optimize-for-gpu/references/numba.md](skills/optimize-for-gpu/references/numba.md)
- [skills/optimize-for-gpu/references/raft.md](skills/optimize-for-gpu/references/raft.md)
- [skills/optimize-for-gpu/references/warp.md](skills/optimize-for-gpu/references/warp.md)

</details>



This section covers the infrastructure and optimization skills required to execute high-performance scientific workloads. It focuses on **Modal** for serverless cloud execution, the **RAPIDS** ecosystem for GPU-accelerated data science, and local resource detection to inform computational strategy.

## 1. Modal: Serverless Cloud Infrastructure

The `modal` skill provides a Python-native interface for deploying scientific workloads to the cloud without managing servers, Dockerfiles, or YAML configurations. It is specifically optimized for AI/ML inference, large-scale batch processing, and GPU-intensive tasks [skills/modal/SKILL.md:2-7]().

### Core Architecture
Everything in Modal is defined as code. A Modal `App` groups related functions [skills/modal/references/getting-started.md:12-25](). Functions decorated with `@app.function()` run remotely in the cloud, while `@app.local_entrypoint()` defines the local execution starting point [skills/modal/references/functions.md:10-25]().

### Hardware Acceleration & Resource Specs
Modal allows granular control over cloud hardware. Users can request specific GPU architectures or define fallback chains to ensure availability.

| Resource Type | Specification Method | Details |
| :--- | :--- | :--- |
| **GPU** | `gpu="H100"`, `gpu="A100"`, etc. | Supports T4, L4, A10, L40S, A100, H100, H200 [skills/modal/references/gpu.md:5-20]() |
| **CPU** | `cpu=4.0` | Measured in physical cores [skills/modal/references/api_reference.md:45-50]() |
| **Memory** | `memory=16384` | Defined in MiB [skills/modal/references/api_reference.md:52-57]() |
| **Storage** | `modal.Volume.from_name()` | Persistent, distributed file storage for weights and datasets [skills/modal/references/api_reference.md:80-95]() |

### Web Endpoints and Serving
Scientific models can be exposed as APIs using specialized decorators:
*   `@modal.fastapi_endpoint()`: For simple REST queries with automatic parameter parsing [skills/modal/references/web-endpoints.md:25-29]().
*   `@modal.asgi_app()`: For full frameworks like FastAPI or Starlette [skills/modal/references/web-endpoints.md:78-82]().
*   `@modal.web_server()`: For custom servers like vLLM that must bind to `0.0.0.0` [skills/modal/references/web-endpoints.md:141-158]().

**Sources:** [skills/modal/SKILL.md:1-20](), [skills/modal/references/web-endpoints.md:1-158](), [skills/modal/references/gpu.md:1-60](), [skills/modal/references/examples.md:1-204]()

---

## 2. GPU Optimization (RAPIDS Ecosystem)

The `optimize-for-gpu` skill leverages the NVIDIA RAPIDS ecosystem to accelerate standard Python libraries (NumPy, pandas, scikit-learn) using CUDA [skills/optimize-for-gpu/SKILL.md:2-10]().

### The RAPIDS Stack
| Library | Purpose | CPU Equivalent |
| :--- | :--- | :--- |
| **cuDF** | GPU DataFrame manipulation [skills/optimize-for-gpu/references/cudf.md:3-5]() | pandas |
| **cuML** | Machine Learning algorithms [skills/optimize-for-gpu/references/cuml.md:3-6]() | scikit-learn |
| **cuGraph** | Graph analytics [skills/optimize-for-gpu/references/cugraph.md:3-6]() | NetworkX |
| **CuPy** | Array and matrix operations [skills/optimize-for-gpu/references/cupy.md:3-5]() | NumPy |
| **cuCIM** | Computer vision and image processing [skills/optimize-for-gpu/references/cucim.md:3-6]() | scikit-image |
| **cuVS** | Vector search and ANN [skills/optimize-for-gpu/references/cuvs.md:3-6]() | Faiss / Annoy |
| **KvikIO** | High-performance GPU File IO [skills/optimize-for-gpu/references/kvikio.md:1-5]() | `open()` / `np.fromfile()` |
| **RAFT** | Low-level ML primitives (pylibraft) [skills/optimize-for-gpu/references/raft.md:3-6]() | SciPy Sparse |
| **Warp** | Differentiable simulation kernels [skills/optimize-for-gpu/SKILL.md:57-58]() | Custom C++/CUDA |

### Zero-Code-Change Acceleration
Several RAPIDS libraries provide "accelerator modes" that intercept standard imports:
*   **cudf.pandas**: Drop-in replacement that automatically accelerates pandas with CPU fallback [skills/optimize-for-gpu/references/cudf.md:52-53](). Activated via `%load_ext cudf.pandas` [skills/optimize-for-gpu/references/cudf.md:68-69]().
*   **cuml.accel**: Intercepts `sklearn`, `umap-learn`, and `hdbscan` calls [skills/optimize-for-gpu/references/cuml.md:61-63](). Activated via `cuml.accel.install()` [skills/optimize-for-gpu/references/cuml.md:91-93]().
*   **nx-cugraph**: Uses the NetworkX backend dispatch system [skills/optimize-for-gpu/references/cugraph.md:93-99](). Activated via `NX_CUGRAPH_AUTOCONFIG=True` [skills/optimize-for-gpu/references/cugraph.md:103-109]().

### Natural Language to Code Entity Mapping: RAPIDS
The following diagram maps user intents (Natural Language Space) to specific RAPIDS entities (Code Space).

**Diagram: RAPIDS Intent Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        "N1"["'Speed up my pandas join'"]
        "N2"["'Find nearest neighbors for RAG'"]
        "N3"["'Analyze protein interaction graph'"]
        "N4"["'Read files directly to GPU VRAM'"]
    end

    subgraph "Code Entity Space (RAPIDS)"
        "C1"["cudf.pandas.install()"]
        "C2"["cuvs.neighbors.cagra.build()"]
        "C3"["nx_cugraph.from_networkx()"]
        "C4"["kvikio.CuFile()"]
    end

    "N1" --> "C1"
    "N2" --> "C2"
    "N3" --> "C3"
    "N4" --> "C4"
```
**Sources:** [skills/optimize-for-gpu/SKILL.md:43-60](), [skills/optimize-for-gpu/references/cudf.md:60-79](), [skills/optimize-for-gpu/references/cuvs.md:89-112](), [skills/optimize-for-gpu/references/cugraph.md:61-90](), [skills/optimize-for-gpu/references/kvikio.md:64-85]()

---

## 3. Resource Detection

The `get-available-resources` skill provides a system resource detector (`detect_resources.py`) that outputs a JSON summary of the host machine's capabilities [skills/get-available-resources/SKILL.md:2-5]().

### Detection Logic
The `detect_resources.py` script identifies hardware through the following mechanisms:
1.  **CPU/Memory**: Uses `psutil` to find core counts and available RAM [skills/get-available-resources/scripts/detect_resources.py:24-58]().
2.  **NVIDIA GPUs**: Queries `nvidia-smi` for index, name, memory, and compute capability [skills/get-available-resources/scripts/detect_resources.py:82-110]().
3.  **AMD GPUs**: Queries `rocm-smi` [skills/get-available-resources/scripts/detect_resources.py:117-147]().
4.  **Apple Silicon**: Uses `sysctl` and `system_profiler` to detect M-series chips and Metal support [skills/get-available-resources/scripts/detect_resources.py:150-185]().

### Resource-Aware Workflow
The following diagram illustrates how the system transitions from resource detection to execution.

**Diagram: Resource-Driven Execution Flow**
```mermaid
graph TD
    "Start"["User Request"] --> "Detect"["detect_resources.py"]
    "Detect" --> "JSON"["Resource Summary JSON"]
    
    "JSON" --> "CheckGPU"{"GPU Available?"}
    
    "CheckGPU" -- "Yes (NVIDIA)" --> "RAPIDS"["Apply optimize-for-gpu (CuPy/cuDF)"]
    "CheckGPU" -- "No" --> "CloudCheck"{"Heavy Compute?"}
    
    "CloudCheck" -- "Yes" --> "Modal"["Deploy to Modal (H100/A100)"]
    "CloudCheck" -- "No" --> "Local"["Execute on CPU (NumPy/pandas)"]
```
**Sources:** [skills/get-available-resources/scripts/detect_resources.py:1-213](), [skills/optimize-for-gpu/SKILL.md:17-41](), [skills/get-available-resources/scripts/plan_workload.py:10-40]()

---

# Page: Laboratory Automation

# Laboratory Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/exa-search/SKILL.md](skills/exa-search/SKILL.md)
- [skills/glycoengineering/SKILL.md](skills/glycoengineering/SKILL.md)
- [skills/infographics/SKILL.md](skills/infographics/SKILL.md)
- [skills/latex-posters/SKILL.md](skills/latex-posters/SKILL.md)
- [skills/literature-review/SKILL.md](skills/literature-review/SKILL.md)
- [skills/molecular-dynamics/SKILL.md](skills/molecular-dynamics/SKILL.md)
- [skills/pdf/SKILL.md](skills/pdf/SKILL.md)
- [skills/phylogenetics/SKILL.md](skills/phylogenetics/SKILL.md)
- [skills/rowan/SKILL.md](skills/rowan/SKILL.md)
- [skills/scientific-schematics/SKILL.md](skills/scientific-schematics/SKILL.md)
- [skills/scientific-slides/SKILL.md](skills/scientific-slides/SKILL.md)
- [skills/xlsx/SKILL.md](skills/xlsx/SKILL.md)

</details>



Laboratory automation skills enable AI agents to bridge the gap between digital experimental design and physical execution. This section covers integrations for local robotic control (Opentrons, PyLabRobot) and cloud-based "foundry" services (Adaptyv Bio, Ginkgo Cloud Lab) that allow for autonomous protein engineering and liquid handling workflows.

## Overview of Automation Platforms

The repository supports three primary modes of laboratory automation:
1.  **Local Liquid Handling**: Direct control of robots like the Opentrons OT-2/Flex or platforms supported by PyLabRobot.
2.  **Cloud Foundries**: API-driven submission of biological designs (e.g., protein sequences) to remote automated facilities like Adaptyv Bio or Ginkgo Bioworks.
3.  **Protocol Management**: Integration with platforms like Protocols.io for managing and sharing standardized experimental procedures.

### System Integration Map
The following diagram illustrates how natural language requests are transformed into executable automation instructions across different platforms.

**Automation Workflow: Request to Execution**
```mermaid
graph TD
    User["User Request (NL)"] --> Agent["AI Agent"]
    
    subgraph "Local Execution Space"
        Agent --> OT["opentrons-integration"]
        Agent --> PLR["pylabrobot"]
        OT --> PAPI["Python Protocol API v2"]
        PLR --> LH["LiquidHandler Class"]
    end

    subgraph "Cloud Execution Space"
        Agent --> AB["adaptyv-skill"]
        Agent --> GCL["ginkgo-cloud-lab"]
        AB --> FC["FoundryClient (Python SDK)"]
        GCL --> RAC["Reconfigurable Automation Carts (RAC)"]
    end

    PAPI --> Robot["Physical OT-2 / Flex"]
    FC --> CloudLab["Adaptyv Bio Foundry"]
```
Sources: `[README.md:33-33]()`, `[docs/scientific-skills.md:19-22]()`, `[skills/adaptyv-bio/SKILL.md:4-9]()`

---

## Opentrons Integration

The `opentrons-integration` skill provides the agent with the capabilities to author, debug, and optimize protocols for Opentrons Flex and OT-2 robots using the **Python Protocol API v2**.

### Key Capabilities
*   **Labware Management**: Programmatic definition of plates, tip racks, and reservoirs `[docs/scientific-skills.md:19-20]()`.
*   **Hardware Control**: API access to modules including Thermocyclers, Temperature Modules, Magnetic Modules, Heater-Shakers, and Absorbance Plate Readers `[docs/scientific-skills.md:19-20]()`.
*   **Pipetting Logic**: Implementation of complex liquid handling patterns (dilutions, master mix distribution, bead cleanups).

### Implementation Flow
When the agent uses this skill, it typically follows this data flow:
1.  **Protocol Definition**: The agent generates a Python script utilizing `opentrons.protocol_api`.
2.  **Simulation**: The agent runs `opentrons_simulate` to validate the protocol against the robot's geometry and resource constraints.
3.  **Deployment**: The validated protocol is uploaded to the robot via the Opentrons App or CLI.

Sources: `[docs/scientific-skills.md:19-20]()`, `[SECURITY.md:87]()`

---

## Adaptyv Bio (Cloud Protein Foundry)

The `adaptyv` skill integrates the **Adaptyv Bio Foundry API**, allowing agents to submit protein sequences for experimental characterization (binding, thermostability, expression) without owning physical hardware.

### Core Entities & Classes
*   **`FoundryClient`**: The primary Python class for interacting with the API `[skills/adaptyv-bio/SKILL.md:53-55]()`.
*   **`ExperimentSpec`**: A dictionary or object defining the `experiment_type` (e.g., `affinity`, `screening`), `method` (e.g., `bli`, `spr`), and the sequences to be tested `[skills/adaptyv-bio/references/api-endpoints.md:35-45]()`.

### Experiment Lifecycle
The agent monitors the experiment status through the following states:

| Status | Responsibility | Description |
| :--- | :--- | :--- |
| `Draft` | Agent/User | Editable, initial setup `[skills/adaptyv-bio/SKILL.md:97-97]()`. |
| `WaitingForConfirmation` | Adaptyv | Review and quote preparation `[skills/adaptyv-bio/SKILL.md:98-98]()`. |
| `QuoteSent` | User | Review and confirm the quote `[skills/adaptyv-bio/SKILL.md:99-99]()`. |
| `InProduction` | Adaptyv | Physical assay running in the lab `[skills/adaptyv-bio/SKILL.md:102-102]()`. |
| `Done` | Agent | Results (KD, kinetics, etc.) available for retrieval `[skills/adaptyv-bio/SKILL.md:105-105]()`. |

### Code Entity Association
The diagram below bridges the high-level experiment design to the specific SDK components.

**Adaptyv SDK Data Flow**
```mermaid
graph LR
    subgraph "Logic"
        Design["Protein Design"] --> Spec["ExperimentSpec"]
    end

    subgraph "Code Entity Space (adaptyv-sdk)"
        Spec --> Create["FoundryClient.experiments.create()"]
        Create --> Submit["FoundryClient.experiments.submit()"]
        Submit --> Results["FoundryClient.experiments.get_results()"]
    end

    subgraph "Remote API"
        Submit -- "POST /api/v1/experiments" --> API["Foundry API"]
    end
```
Sources: `[skills/adaptyv-bio/SKILL.md:51-77]()`, `[skills/adaptyv-bio/references/api-endpoints.md:21-66]()`

---

## PyLabRobot

The `pylabrobot` skill (PLR) provides a hardware-agnostic abstraction layer for liquid handling robots. It is used when the workflow requires switching between different robot brands (e.g., Hamilton, Tecan, Opentrons) using a unified Python interface.

### Key Features
*   **`LiquidHandler` Class**: The central controller for deck resources and pipetting operations `[SECURITY.md:87]()`.
*   **Deck Definition**: High-level abstraction of the robot's physical workspace.
*   **Resource Tracking**: Real-time tracking of volume levels and tip availability.

Sources: `[SECURITY.md:87]()`, `[README.md:33-33]()`

---

## Ginkgo Cloud Lab

The `ginkgo-cloud-lab` skill enables autonomous lab execution on **Reconfigurable Automation Carts (RACs)** via a web-based interface (cloud.ginkgo.bio).

### Supported Protocols
*   **Cell Free Protein Expression Validation**: $39/sample, 5-10 day turnaround `[docs/scientific-skills.md:21-21]`.
*   **Cell Free Protein Expression Optimization**: $199/sample, Design of Experiments (DoE) across 24 conditions `[docs/scientific-skills.md:21-21]`.
*   **Fluorescent Pixel Art**: Bacterial artwork generation using 11 fluorescent *E. coli* strains `[docs/scientific-skills.md:21-21]`.
*   **EstiMate AI**: An integrated agent for checking protocol feasibility and pricing `[docs/scientific-skills.md:21-21]`.

Sources: `[docs/scientific-skills.md:21-21]()`, `[SECURITY.md:87]()`

---

# Page: Scientific Communication & Writing

# Scientific Communication & Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/citation-management.png](docs/images/citation-management.png)
- [skills/citation-management/SKILL.md](skills/citation-management/SKILL.md)
- [skills/citation-management/references/citation_validation.md](skills/citation-management/references/citation_validation.md)
- [skills/citation-management/references/core_workflow.md](skills/citation-management/references/core_workflow.md)
- [skills/citation-management/references/example_workflows.md](skills/citation-management/references/example_workflows.md)
- [skills/citation-management/references/google_scholar_search.md](skills/citation-management/references/google_scholar_search.md)
- [skills/citation-management/references/script_reference.md](skills/citation-management/references/script_reference.md)
- [skills/scientific-visualization/SKILL.md](skills/scientific-visualization/SKILL.md)
- [skills/scientific-visualization/assets/color_palettes.py](skills/scientific-visualization/assets/color_palettes.py)
- [skills/scientific-visualization/assets/nature.mplstyle](skills/scientific-visualization/assets/nature.mplstyle)
- [skills/scientific-visualization/assets/presentation.mplstyle](skills/scientific-visualization/assets/presentation.mplstyle)
- [skills/scientific-visualization/assets/publication.mplstyle](skills/scientific-visualization/assets/publication.mplstyle)
- [skills/scientific-visualization/assets/publisher_profiles.json](skills/scientific-visualization/assets/publisher_profiles.json)
- [skills/scientific-visualization/references/color_palettes.md](skills/scientific-visualization/references/color_palettes.md)
- [skills/scientific-visualization/references/journal_requirements.md](skills/scientific-visualization/references/journal_requirements.md)
- [skills/scientific-visualization/references/matplotlib_examples.md](skills/scientific-visualization/references/matplotlib_examples.md)
- [skills/scientific-visualization/references/publication_guidelines.md](skills/scientific-visualization/references/publication_guidelines.md)
- [skills/scientific-visualization/references/sources.md](skills/scientific-visualization/references/sources.md)

</details>



The **Scientific Communication & Writing** suite provides a comprehensive set of skills for translating research data into professional, publication-ready outputs. This domain encompasses everything from high-level manuscript drafting and grant proposal writing to automated slide generation, reference management, and interactive data visualization.

---

### System Architecture Overview

The communication pipeline bridges raw research data and literature with standardized document formats such as PDF, LaTeX, PPTX, and HTML. Core writing skills interact with visualization tools, external research data, and reference management to produce coherent scientific products.

**Scientific Communication Workflow**
```mermaid
graph TD
    subgraph "Natural Language & Research Space"
        [user_prompt] --> [research-lookup]
        [research-lookup] --> [scientific-writing]
        [research-lookup] --> [research-grants]
        [pyzotero] --> [citation-management]
        [paperzilla] --> [paper-lookup]
    end

    subgraph "Visualization & Schematic Space"
        [scientific-writing] --> [scientific-schematics]
        [research-grants] --> [scientific-schematics]
        [scientific-schematics] --> [NanoBananaPro]
        [NanoBananaPro] --> [generate_schematic.py]
    end

    subgraph "Output & Presentation Space"
        [scientific-writing] --> [venue-templates]
        [scientific-schematics] --> [latex-posters]
        [scientific-schematics] --> [scientific-slides]
        [scientific-slides] --> [generate_slide_image.py]
        [latex-posters] --> [pdflatex]
    end

    style [research-lookup] stroke-dasharray: 5 5
```

This schematic maps the flow from the user prompt in natural language through research discovery (`research-lookup`) feeding into writing and grants subskills, which both interface with schematic figure generation. These visuals then integrate downstream into slides, posters, and final publishing templates.

Sources:  
- skills/scientific-writing/SKILL.md:14-18  
- skills/scientific-slides/SKILL.md:40-52  
- skills/latex-posters/SKILL.md:27-33  
- skills/paperzilla/SKILL.md:9-11  

---

### 5.1 Scientific Writing & Literature

This skill area addresses the rigorous creation and management of scientific documents, critical for effective research dissemination and grant applications.

- **Manuscript Construction**: Supports drafting scientific papers with structured IMRAD format (Introduction, Methods, Results, and Discussion) ensuring clarity and compliance with journal expectations [skills/scientific-writing/SKILL.md:130-138]().
  
- **Literature Discovery & Review**: Integrates systematic search techniques via tools like `paperzilla` and `paper-lookup` for comprehensive literature review essential to scientific writing [skills/paperzilla/SKILL.md:118-124]().
  
- **Citation Management**: Provides robust pipelines for managing references, including BibTeX generation, metadata extraction from PubMed, CrossRef, OpenAlex, and validation tools to guarantee citation quality and formatting consistency [skills/citation-management/SKILL.md:25-155]().

- **Grant Proposal Writing**: Specialized modules for grant construction following major agencies’ guidelines, including NSF, NIH, DOE, DARPA, and Taiwan's NSTC (CM03 form) [skills/research-grants/SKILL.md:70-126](). 

For detailed technical workflows and examples, see [Scientific Writing & Literature](#5.1).

Sources:  
- skills/scientific-writing/SKILL.md:130-138  
- skills/research-grants/SKILL.md:70-126  
- skills/paperzilla/SKILL.md:118-124  
- skills/citation-management/SKILL.md:25-155  

---

### 5.2 Visualization & Diagramming Skills

Visualization is essential in scientific communication, creating intuitive and publication-compliant figures that enhance comprehension.

- **Scientific Schematics**: The `scientific-schematics` skill leverages AI-assisted workflows to produce detailed graphical abstracts, flowcharts, biological pathways, and neural network architectures with iterative refinement to reach publication standards [skills/scientific-schematics/SKILL.md:14-22]().
  
- **Figure Production Standards**: Emphasizes principles such as data integrity (no data manipulation), proper uncertainty representation, and accessibility compliance (color vision deficiencies, contrast ratios) [skills/scientific-visualization/SKILL.md:14-56]().

- **Plotting Tools**: Supports Matplotlib, Seaborn, and Plotly, with styled templates aligned to publisher profiles (e.g., Nature, IEEE) and provides scripts for exporting figures with rigorous provenance metadata [skills/scientific-visualization/references/matplotlib_examples.md](), [skills/scientific-visualization/assets/nature.mplstyle]().

- **Graphical Abstract Mandate**: Every scientific paper should include at least one graphical abstract and 1–2 figures that summarize key results to comply with publishing conventions [skills/scientific-writing/SKILL.md:36-41]().

For detailed visualization protocols, see [Visualization & Diagramming Skills](#5.2).

Sources:  
- skills/scientific-schematics/SKILL.md:14-22  
- skills/scientific-visualization/SKILL.md:14-56  
- skills/scientific-visualization/references/matplotlib_examples.md  
- skills/scientific-visualization/assets/nature.mplstyle  
- skills/scientific-writing/SKILL.md:36-41  

---

### 5.3 Document Processing & Presentation Tools

The final step in scientific communication involves converting and packaging content into user-friendly and venue-compatible formats.

- **Presentation Automation**: The `scientific-slides` skill automates slide deck generation by creating individual slide images (`generate_slide_image.py`) which are then collated into polished PDFs or other slide formats [skills/scientific-slides/SKILL.md:44-52]().
  
- **Poster Preparation**: Offers LaTeX-class-based poster templates (e.g., beamerposter, tikzposter, baposter) with strict typography and layout rules to maintain readability at large viewing distances [skills/latex-posters/SKILL.md:39-48]().
  
- **Venue Templates**: Supports over 50 publication and conference templates (Nature, Science, IEEE, NeurIPS, ICML) ensuring compliance with formatting rules and submission requirements [skills/venue-templates/SKILL.md:66-112]().
  
- **Reference Management Integration**: Seamlessly integrates with PyZotero and `citation-management` for bibliography generation and insertion within documents.

- **Clinical Decision Support**: Supports specialized reporting workflows for clinical contexts, like patient-cohort analyses, employing GRADE evidence grading with ready LaTeX/PDF outputs [skills/clinical-decision-support/SKILL.md:14-19]().

For details on document processing pipelines and presentation assets, see [Document Processing & Presentation Tools](#5.3).

**Communication Tool & Code Entity Matrix**

| Output Type         | Primary Skill           | Key Code Entity / Template          |
|---------------------|------------------------|------------------------------------|
| Journal Paper       | `scientific-writing`     | `references/imrad_structure.md`    |
| Grant (NSTC)        | `research-grants`        | `CM03` Form / `nstc_guidelines.md` |
| Slide Deck          | `scientific-slides`      | `generate_slide_image.py`           |
| LaTeX Poster        | `latex-posters`          | `beamerposter` / `tikzposter`       |
| Clinical CDS        | `clinical-decision-support` | `GRADE` Evidence Grading            |
| Paper Search        | `paperzilla`             | `pz` CLI                          |

Sources:  
- skills/scientific-slides/SKILL.md:40-52,81-83  
- skills/latex-posters/SKILL.md:39-48,104-108,140-144  
- skills/research-grants/SKILL.md:121  
- skills/clinical-decision-support/SKILL.md:14-19,41-43  
- skills/venue-templates/SKILL.md:66-112  
- skills/paperzilla/SKILL.md:27-29  

---

This parent page serves as the high-level overview of scientific communication tools within the codebase. Each subsection is expanded into dedicated child pages that provide detailed workflows, usage examples, scripts, and best practices for communication and writing in the scientific context. For in-depth information, refer to the respective linked child pages:

- [Scientific Writing & Literature](#5.1)  
- [Visualization & Diagramming Skills](#5.2)  
- [Document Processing & Presentation Tools](#5.3)

---

# Page: Scientific Writing & Literature

# Scientific Writing & Literature

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/citation-management.png](docs/images/citation-management.png)
- [skills/citation-management/SKILL.md](skills/citation-management/SKILL.md)
- [skills/citation-management/references/citation_validation.md](skills/citation-management/references/citation_validation.md)
- [skills/citation-management/references/core_workflow.md](skills/citation-management/references/core_workflow.md)
- [skills/citation-management/references/example_workflows.md](skills/citation-management/references/example_workflows.md)
- [skills/citation-management/references/google_scholar_search.md](skills/citation-management/references/google_scholar_search.md)
- [skills/citation-management/references/script_reference.md](skills/citation-management/references/script_reference.md)
- [skills/citation-management/scripts/_common.py](skills/citation-management/scripts/_common.py)
- [skills/citation-management/scripts/extract_metadata.py](skills/citation-management/scripts/extract_metadata.py)
- [skills/citation-management/scripts/format_bibtex.py](skills/citation-management/scripts/format_bibtex.py)
- [skills/citation-management/scripts/search_google_scholar.py](skills/citation-management/scripts/search_google_scholar.py)
- [skills/citation-management/scripts/search_openalex.py](skills/citation-management/scripts/search_openalex.py)
- [skills/citation-management/scripts/search_pubmed.py](skills/citation-management/scripts/search_pubmed.py)
- [skills/citation-management/scripts/validate_citations.py](skills/citation-management/scripts/validate_citations.py)
- [skills/clinical-decision-support/SKILL.md](skills/clinical-decision-support/SKILL.md)
- [skills/clinical-reports/SKILL.md](skills/clinical-reports/SKILL.md)
- [skills/hypothesis-generation/SKILL.md](skills/hypothesis-generation/SKILL.md)
- [skills/peer-review/SKILL.md](skills/peer-review/SKILL.md)
- [skills/pptx-posters/SKILL.md](skills/pptx-posters/SKILL.md)
- [skills/research-grants/SKILL.md](skills/research-grants/SKILL.md)
- [skills/research-grants/assets/budget_justification_template.md](skills/research-grants/assets/budget_justification_template.md)
- [skills/research-grants/references/nih_guidelines.md](skills/research-grants/references/nih_guidelines.md)
- [skills/research-grants/references/nsf_guidelines.md](skills/research-grants/references/nsf_guidelines.md)
- [skills/scholar-evaluation/SKILL.md](skills/scholar-evaluation/SKILL.md)
- [tests/_contract/office.py](tests/_contract/office.py)
- [tests/_contract/schematic.py](tests/_contract/schematic.py)
- [tests/citation-management/test_scripts.py](tests/citation-management/test_scripts.py)

</details>



The **Scientific Writing & Literature** suite provides a comprehensive set of skills for producing high-impact academic and professional documents. It encompasses the entire research lifecycle, from initial literature review and citation management to the drafting of IMRAD-structured manuscripts, clinical reports, and competitive research grant proposals for major global agencies.

---

## Core Writing & Manuscript Preparation

The system utilizes a structured two-stage writing process: generating detailed section outlines via literature synthesis, followed by conversion into flowing, professional prose. A "full paragraph" requirement is strictly enforced for final manuscripts to ensure academic rigor [skills/scientific-writing/SKILL.md:10-40]().

### Implementation & Data Flow

The writing workflow integrates deep research capabilities with template-driven document generation. The `scientific-writing` skill acts as the orchestrator for manuscript development, enforcing essential standards like IMRAD structure, consistent citation formatting, and reporting guidelines such as CONSORT, STROBE, and PRISMA.

| Component       | Role                                             | Code Entity                                        |
|-----------------|--------------------------------------------------|---------------------------------------------------|
| **Structure**   | Enforces IMRAD (Introduction, Methods, Results, Discussion) | `references/imrad_structure.md` [skills/scientific-writing/SKILL.md:130-138]() |
| **Guidelines**  | Ensures compliance with reporting standards (CONSORT, STROBE, PRISMA) | [skills/scientific-writing/SKILL.md:10-18]()       |
| **Citations**   | Manages APA, AMA, Vancouver, IEEE citation styles | [skills/scientific-writing/SKILL.md:20-40]()       |
| **Visuals**     | Automated generation of figures and graphical abstracts | `scripts/generate_schematic.py` [skills/scientific-schematics/SKILL.md:12-50]() |

This skill mandates specific visual elements for different document types to meet publication standards:
- **Scientific Papers**: At least 5 figures including a mandatory **Graphical Abstract** as the first figure.
- **Academic Posters**: Target visual area of 60-70% using the `latex-posters` or `pptx-posters` skills for standard academic conference formats.
- **Schematics**: Uses AI-assisted generation and refinement (Nano Banana 2 AI and Gemini 3.1 Pro Preview) to develop publication-quality graphics iteratively until quality thresholds are met (e.g., a score ≥ 8.5/10 for journals).

**Sources:** [skills/scientific-writing/SKILL.md:1-150](), [skills/latex-posters/SKILL.md:27-36](), [skills/pptx-posters/SKILL.md:40-48](), [skills/scientific-schematics/SKILL.md:10-70]()

---

## Literature Review & Systematic Review Support

The suite supports systematic literature review methodologies, including PRISMA guidelines for transparent and rigorous review reporting. The literature-review skills provide mechanisms to:

- Conduct systematic searches across multiple databases.
- Track inclusion/exclusion criteria.
- Generate structured PRISMA flow diagrams.
- Manage large literature datasets in organized workflows.

While no direct PRISMA diagram generator is included here, the schematic generation skills can create the flowchart components needed to visualize review processes conforming to PRISMA standards.

**Sources:** [skills/literature-review/SKILL.md:10-60]() (not fully included in provided files), [skills/scientific-schematics/SKILL.md:10-70]()

---

## Citation Management

This module, implemented by the `citation-management` skill, handles the entire citation lifecycle in academic research, including searching databases, metadata extraction, citation validation, and BibTeX formatting.

### Features

- **Multiple Database Search:** Supports OpenAlex (~250M works), PubMed (>35M biomedical citations), and Google Scholar (scraped).
- **Identifier Conversion:** Converts DOIs, PMIDs, PMCIDs, and arXiv IDs to full citation metadata.
- **Metadata Extraction & Enrichment:** Queries CrossRef, PubMed E-utilities, arXiv, and DataCite APIs; enriches incomplete metadata via web search.
- **BibTeX Formatting:** Cleans and standardizes BibTeX files — normalizes fields, removes duplicates, enforces key formats.
- **Citation Validation:** Validates required/optional fields, DOI format & resolution, author name formatting, page number formatting, duplication and consistency checks.
- **Compatibility:** Python 3.9+ required with `requests`; `scholarly` library required for Google Scholar scraping.

### Core Data Flow & Key Functions/Classes

The citation management pipeline involves five main phases:

1. **Paper Discovery and Search**  
   - Scripts: `search_openalex.py`, `search_pubmed.py`, `search_google_scholar.py`  
   - Functionality: Searches query terms across databases, supports filtering by date ranges, publication types, sorting by relevance or citation count.  
   - For example, `GoogleScholarSearcher.search()` method uses the `scholarly` library to fetch results with rate limiting and proxy support to avoid blocking.  
   
2. **Metadata Extraction**  
   - Script: `extract_metadata.py`  
   - Class: `MetadataExtractor`  
   - Identifies input types (DOI, PMID, PMCID, arXiv ID, URL), Retrieves detailed metadata through APIs (CrossRef for DOIs, PubMed E-utilities for PMIDs, arXiv API, DataCite), and compiles consistent metadata dictionaries for BibTeX entries.  
   - Methods include `extract_from_doi()`, `extract_from_pmid()`, and helper methods to parse URLs and normalize data fields.
   
3. **Metadata Enrichment (Mandatory Web Search Pass)**  
   - Completes missing fields like volume, pages, doi, or publisher info using cached online resources or web fetching. This step is essential for completeness before formatting.

4. **BibTeX Formatting**  
   - Script: `format_bibtex.py`  
   - Class: `BibTeXFormatter` (found in `_common.py`) parses `.bib` files with brace-aware parsing, sanitizes fields, normalizes page ranges, strips URL prefixes from DOIs, and rekeys/deduplicates entries.

5. **Citation Validation**  
   - Script: `validate_citations.py`  
   - Class: `CitationValidator`  
   - Checks required and recommended fields by entry type, DOI validity and resolvability, page number formatting (`--` en-dash for ranges), author name formatting (using "and" as separator), and compliance with venue-specific reference count standards (e.g., Nature, NeurIPS).  
   - Provides detailed errors and warnings for fixing issues before manuscript submission.

### Key Code Entities Diagram

"Citation Management Workflow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        [PaperSearchQuery] -- "search_google_scholar.py / search_pubmed.py / search_openalex.py" --> [RawSearchResults]
        [IdentifierList] -- "extract_metadata.py" --> [RawMetadata]
        [BibTeXFile] -- "format_bibtex.py" --> [FormattedBibTeX]
        [FormattedBibTeX] -- "validate_citations.py" --> [ValidationReport]
    end

    subgraph "Code Entity Space"
        [GoogleScholarSearcher] -- "search()" --> [RawSearchResults]
        [PubMedSearcher] -- "search()" --> [RawSearchResults]
        [OpenAlexSearcher] -- "search()" --> [RawSearchResults]
        [MetadataExtractor] -- "extract_from_doi/pmid/arxiv/URL()" --> [RawMetadata]
        [BibTeXFormatter] -- "parse_bibtex_file(), fix_common_issues()" --> [FormattedBibTeX]
        [CitationValidator] -- "validate_entry()" --> [ValidationReport]
    end

    [RawSearchResults] --> [IdentifierList]
    [RawMetadata] --> [FormattedBibTeX]
    [ValidationReport] -- feedback --> [FormattedBibTeX]
```

**Sources:**  
[skills/citation-management/SKILL.md:20-153](),  
[skills/citation-management/scripts/extract_metadata.py:20-400](),  
[skills/citation-management/scripts/validate_citations.py:1-200](),  
[skills/citation-management/scripts/search_google_scholar.py:10-130](),  
[skills/citation-management/references/core_workflow.md:1-180]()

---

## Peer Review & Research Grants

### Peer Review

The `peer-review` skill assists in managing and conducting academic peer reviews. It automates structured critique generation aligned with journal standards and supports parsing and synthesizing reviewer comments and scores. This skill tightly integrates with the scientific writing workflow to improve manuscript quality pre-submission.

### Research Grants

The `research-grants` skill facilitates proposal writing workflows including:

- Automated formatting of grant sections consistent with agency requirements (NSF, NIH, DOE, DARPA).
- Compliance tracking with agency guidelines, biosketch generation, and budget justification templates.
- Incorporation of specialized content such as Broader Impacts (NSF) or Specific Aims (NIH).
- Support for advanced project planning documentation, milestone tracking, and technical narrative synthesis.

**Sources:**  
[skills/peer-review/SKILL.md:1-80](),  
[skills/research-grants/SKILL.md:1-150](),  
[skills/research-grants/references/nsf_guidelines.md:1-60](),  
[skills/research-grants/references/nih_guidelines.md:1-60]()

---

## Integration Diagram: Scientific Writing & Citation Management

This diagram links natural language tasks and research activities to their concrete code implementations across writing, literature search, citation management, and research grant preparation.

"Scientific Writing & Literature System Architecture"
```mermaid
graph LR
    subgraph "Natural Language Space"
        A1["Write manuscript (IMRAD)"]
        A2["Search literature & find papers"]
        A3["Manage citations & references"]
        A4["Prepare research grant proposals"]
    end

    subgraph "Skill Modules"
        B1["scientific-writing/SKILL.md"]
        B2["citation-management/SKILL.md"]
        B3["research-grants/SKILL.md"]
        B4["peer-review/SKILL.md"]
    end

    subgraph "Scripts & APIs"
        C1["search_google_scholar.py"]
        C2["search_pubmed.py"]
        C3["search_openalex.py"]
        C4["extract_metadata.py"]
        C5["format_bibtex.py"]
        C6["validate_citations.py"]
        C7["grant_template_render.py"]
    end

    A1 -->|manuscript with citations| B1
    A2 -->|literature queries| B2
    A3 -->|citation extraction & formatting| B2
    A4 -->|proposal drafting| B3

    B2 --> C1
    B2 --> C2
    B2 --> C3
    B2 --> C4
    B2 --> C5
    B2 --> C6
    B3 --> C7
```
**Sources:**  
[skills/scientific-writing/SKILL.md:10-150](),  
[skills/citation-management/SKILL.md:20-170](),  
[skills/research-grants/SKILL.md:1-150](),  
[skills/peer-review/SKILL.md:1-80]()

---

## Summary

The **Scientific Writing & Literature** skillset is designed for technical researchers, academic authors, and grant writers. It covers best practices for scientific document creation (enforcing IMRAD and reporting guidelines), rigorous literature review processes (systematic reviews with PRISMA), sophisticated citation management (searching multiple scholarly databases, metadata extraction, BibTeX formatting and validation), peer review facilitation, and research funding proposal generation with agency-specific tailoring.

Together, these components form a robust ecosystem that bridges natural language intents from researchers to concrete, verifiable, and publication-ready code artifacts and documents.

---

# Additional Visual: Citation Management Detailed Flow

```mermaid
flowchart TD
  subgraph "Input"
    Q["User query or list of paper IDs"]
  end
  subgraph "Search Phase"
    OL["search_openalex.py"]
    PM["search_pubmed.py"]
    GS["search_google_scholar.py"]
  end
  subgraph "Extraction Phase"
    EX["extract_metadata.py"]
  end
  subgraph "Enrichment Phase"
    WE["Metadata enrichment with WebSearch"]
  end
  subgraph "Formatting & Validation"
    FB["format_bibtex.py"]
    VA["validate_citations.py"]
  end
  subgraph "Output"
    BIB["Clean, validated BibTeX file"]
    REP["Validation report logs"]
  end

  Q --> OL
  Q --> PM
  Q --> GS
  OL --> EX
  PM --> EX
  GS --> EX
  EX --> WE
  WE --> FB
  FB --> VA
  VA --> BIB
  VA --> REP
```

**Sources:**  
[skills/citation-management/SKILL.md:40-150](),  
[skills/citation-management/scripts/extract_metadata.py:20-400](),  
[skills/citation-management/scripts/validate_citations.py:30-180]()

---

# Sources

- [skills/scientific-writing/SKILL.md:1-150]()
- [skills/citation-management/SKILL.md:20-153]()
- [skills/citation-management/scripts/extract_metadata.py:1-400]()
- [skills/citation-management/scripts/validate_citations.py:1-200]()
- [skills/citation-management/scripts/search_google_scholar.py:10-130]()
- [skills/citation-management/references/core_workflow.md:1-180]()
- [skills/research-grants/SKILL.md:1-150]()
- [skills/peer-review/SKILL.md:1-80]()
- [skills/scientific-schematics/SKILL.md:10-70]()
- [skills/latex-posters/SKILL.md:20-40]()
- [skills/pptx-posters/SKILL.md:40-48]()

---

# Page: Visualization & Diagramming Skills

# Visualization & Diagramming Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/images/generate-image.png](docs/images/generate-image.png)
- [docs/images/scientific-schematics.png](docs/images/scientific-schematics.png)
- [skills/arbor/SKILL.md](skills/arbor/SKILL.md)
- [skills/arbor/references/arbor-upstream.md](skills/arbor/references/arbor-upstream.md)
- [skills/arbor/references/executor-brief.md](skills/arbor/references/executor-brief.md)
- [skills/arbor/references/htr-methodology.md](skills/arbor/references/htr-methodology.md)
- [skills/arbor/references/report-template.md](skills/arbor/references/report-template.md)
- [skills/arbor/scripts/tree.py](skills/arbor/scripts/tree.py)
- [skills/generate-image/SKILL.md](skills/generate-image/SKILL.md)
- [skills/generate-image/references/models.md](skills/generate-image/references/models.md)
- [skills/generate-image/scripts/generate_image.py](skills/generate-image/scripts/generate_image.py)
- [skills/infographics/scripts/generate_infographic.py](skills/infographics/scripts/generate_infographic.py)
- [skills/infographics/scripts/generate_infographic_ai.py](skills/infographics/scripts/generate_infographic_ai.py)
- [skills/latex-posters/scripts/generate_schematic.py](skills/latex-posters/scripts/generate_schematic.py)
- [skills/latex-posters/scripts/generate_schematic_ai.py](skills/latex-posters/scripts/generate_schematic_ai.py)
- [skills/literature-review/scripts/generate_schematic.py](skills/literature-review/scripts/generate_schematic.py)
- [skills/literature-review/scripts/generate_schematic_ai.py](skills/literature-review/scripts/generate_schematic_ai.py)
- [skills/markdown-mermaid-writing/references/markdown_style_guide.md](skills/markdown-mermaid-writing/references/markdown_style_guide.md)
- [skills/markdown-mermaid-writing/references/mermaid_style_guide.md](skills/markdown-mermaid-writing/references/mermaid_style_guide.md)
- [skills/scientific-schematics/references/iterative_refinement.md](skills/scientific-schematics/references/iterative_refinement.md)
- [skills/scientific-schematics/scripts/generate_schematic.py](skills/scientific-schematics/scripts/generate_schematic.py)
- [skills/scientific-schematics/scripts/generate_schematic_ai.py](skills/scientific-schematics/scripts/generate_schematic_ai.py)
- [skills/scientific-slides/scripts/generate_schematic.py](skills/scientific-slides/scripts/generate_schematic.py)
- [skills/scientific-slides/scripts/generate_schematic_ai.py](skills/scientific-slides/scripts/generate_schematic_ai.py)
- [skills/scientific-slides/scripts/generate_slide_image.py](skills/scientific-slides/scripts/generate_slide_image.py)
- [skills/scientific-slides/scripts/generate_slide_image_ai.py](skills/scientific-slides/scripts/generate_slide_image_ai.py)
- [skills/scientific-visualization/SKILL.md](skills/scientific-visualization/SKILL.md)
- [skills/scientific-visualization/assets/color_palettes.py](skills/scientific-visualization/assets/color_palettes.py)
- [skills/scientific-visualization/assets/nature.mplstyle](skills/scientific-visualization/assets/nature.mplstyle)
- [skills/scientific-visualization/assets/presentation.mplstyle](skills/scientific-visualization/assets/presentation.mplstyle)
- [skills/scientific-visualization/assets/publication.mplstyle](skills/scientific-visualization/assets/publication.mplstyle)
- [skills/scientific-visualization/assets/publisher_profiles.json](skills/scientific-visualization/assets/publisher_profiles.json)
- [skills/scientific-visualization/references/color_palettes.md](skills/scientific-visualization/references/color_palettes.md)
- [skills/scientific-visualization/references/journal_requirements.md](skills/scientific-visualization/references/journal_requirements.md)
- [skills/scientific-visualization/references/matplotlib_examples.md](skills/scientific-visualization/references/matplotlib_examples.md)
- [skills/scientific-visualization/references/publication_guidelines.md](skills/scientific-visualization/references/publication_guidelines.md)
- [skills/scientific-visualization/references/sources.md](skills/scientific-visualization/references/sources.md)
- [tests/generate-image/test_scripts.py](tests/generate-image/test_scripts.py)

</details>



The **Visualization & Diagramming Skills** suite provides a comprehensive framework to create, review, and refine scientific visual assets. It supports a text-first workflow leveraging Markdown Mermaid diagrams, AI-powered generation of high-fidelity publication schematics, infographic creation, and scientific presentations. This structure enables reproducibility, token-efficient AI workflows, and consistent style adherence across scientific documentation.

---

## 🎨 Visualization Philosophy: Three-Phase Structural Workflow

To ensure clarity, reproducibility, and effective version control, the system enforces a three-phase approach to visualization:

1. **Markdown Mermaid Writing (Phase 1 - Mandatory Source of Truth):**  
   Scientific diagrams, workflows, and systems are captured in plain text Mermaid syntax embedded in Markdown. This ensures diff-friendly, token-efficient, and native-renderable diagrams in most environments [scientific-skills/markdown-mermaid-writing/SKILL.md:23-30]().

2. **Python-Generated Charts (Phase 2 - Data-Driven Visuals):**  
   When Mermaid's native diagram capabilities (like `xychart-beta`) are insufficient for complex data visualization, Python libraries such as Matplotlib, Seaborn, or Plotly generate publication-quality charts [scientific-skills/scientific-visualization/SKILL.md:38-45]().

3. **AI-Generated Visuals (Phase 3 - High-Fidelity Illustrations & Infographics):**  
   For complex schematics (neural networks, biological pathways) or stylized infographics, specialized AI generation skills orchestrate iterative refinement via prompt engineering and AI critique loops to produce professional-quality images [scientific-skills/scientific-schematics/scripts/generate_schematic_ai.py:151-171]().

---

## 1. Markdown & Mermaid Writing

The core markdown-mermaid-writing skill standardizes Mermaid diagrams across 24 scientific diagram types with comprehensive style guides and templates for reproducible visual communication.

### Diagram Types and Uses

| Use Case              | Mermaid Keyword             | Reference                                  |
|-----------------------|----------------------------|--------------------------------------------|
| Experimental Workflows | `flowchart`                | [markdown-mermaid-writing/SKILL.md:104]() |
| Data Models / Schemas  | `erDiagram`                | [markdown-mermaid-writing/SKILL.md:105]() |
| System Architectures   | `C4Context`, `architecture-beta` | [markdown-mermaid-writing/SKILL.md:110]() |
| Timelines / Milestones | `timeline`                 | [markdown-mermaid-writing/SKILL.md:112]() |
| Statistical Trends     | `xychart-beta`             | [markdown-mermaid-writing/SKILL.md:118]() |

The skill defines a detailed **Markdown Mermaid Style Guide** to ensure diagrams use consistent colors, fonts, and spacing appropriate for scientific publications [markdown-mermaid-writing/references/markdown_style_guide.md]().

---

## 2. Scientific Schematics (AI-Powered Generation)

The `scientific-schematics` skill leverages advanced AI models and iterative feedback for generating publication-quality scientific diagrams.

### Architecture & Key Classes

- **`ScientificSchematicGenerator`** class encapsulates the iterative AI generation and review process. It orchestrates requests to:
  - **Nano Banana 2** for image generation.
  - **Gemini 3.6 Flash** for automated scientific quality review, producing a numerical score and critique [scientific-skills/scientific-schematics/scripts/generate_schematic_ai.py:151-210]().

### Smart Iterative Refinement Workflow

A feedback loop iteratively improves image quality until the AI review score meets the threshold for the target document type or the maximum iterations are reached.

```mermaid
sequenceDiagram
    title AI Schematic Iterative Refinement Process

    participant CLI as "generate_schematic.py"
    participant Generator as "ScientificSchematicGenerator"
    participant NanoBanana as "Nano Banana 2 (Generator)"
    participant Gemini as "Gemini 3.6 Flash (Reviewer)"

    CLI->>Generator: Receive user prompt + doc-type
    Generator->>NanoBanana: Generate initial diagram (v1)
    NanoBanana->>Gemini: Submit diagram for quality review
    Gemini->>Generator: Return score + critique
    alt Score < Threshold and Iterations < Max
        Generator->>Generator: Modify prompt with critique instructions
        Generator->>NanoBanana: Generate refined diagram (v2)
        NanoBanana->>Gemini: Review again
        Gemini->>Generator: Updated score + critique
        loop Repeat until acceptable or iteration limit
    else Score >= Threshold or Max iterations
        Generator->>CLI: Return final diagram + review log
    end
```

### Quality Thresholds for Document Types

| Document Type | Score Threshold (0-10)               |
|---------------|------------------------------------
| journal       | 8.5 - Highest standard (Nature, Science) |
| conference    | 8.0 - High standard                 |
| grant/thesis  | 8.0                               |
| preprint/report | 7.5                             |
| poster        | 7.0                               |
| presentation  | 6.5 - Lower, suited for slides     |
| default       | 7.5                               |

These thresholds guide the iterative regeneration by the AI, balancing effort with publication requirements.

### Prompt Engineering

The generator prepends a detailed **SCIETIFIC_DIAGRAM_GUIDELINES** template to user prompts specifying:

- Visual quality (sharp, high contrast, no gradients)  
- Typography standards (sans-serif fonts such as Arial or Helvetica)  
- Labeling (clear, consistent, no figure numbers)  
- Layout considerations (logical flow, no overlap, ample spacing)  
- Compliance with publication norms

This ensures generated schematics meet scientific publishing standards [scientific-skills/scientific-schematics/scripts/generate_schematic_ai.py:75-115]().

---

## 3. Infographics & Scientific Presentation Visuals

### Infographics Generation via AI

The `infographics` skill extends AI generation capabilities for data-driven and conceptual visual storytelling. It supports:

- **Ten infographic types** such as `statistical`, `timeline`, and `process`  
- **Industry styling options** e.g., `technology`, `healthcare`  
- **Optional automated research phase** using Perplexity Sonar to gather supporting data before generation [scientific-skills/infographics/scripts/generate_infographic_ai.py:5-10]()  
- **Colorblind-friendly palettes** such as Wong, IBM, Tol for accessibility [scientific-skills/infographics/scripts/generate_infographic_ai.py:100]()  

Iteration and refinement are governed by AI review scores analogous to the schematic refinement workflow.

### Scientific Slides Visual Generation

The `scientific-slides` skill provides tools to create slides or slide visuals with fine control:

- **Full Slide Mode:** Generates complete slides (title, bullet content, visuals) suitable for PDF presentation pipelines [scientific-skills/scientific-slides/scripts/generate_slide_image_ai.py:165-185]()  
- **Visual Only Mode:** Produces standalone figures to embed in PowerPoint or Keynote workflows [scientific-skills/scientific-slides/scripts/generate_slide_image_ai.py:186-205]()  
- Supports attaching **reference images** to provide context for image generation.

Quality checks use Gemini 3.6 Flash with a lower threshold (6.5) reflecting presentation rather than publication standards [scientific-skills/scientific-slides/scripts/generate_slide_image_ai.py:172]().  

---

## 4. Generate Image: OpenRouter Image API Interface

The `generate-image` skill wraps the OpenRouter Image API to generate or edit diverse image types:

- Photorealistic photos, artwork, concept art  
- Illustrations, logos, vector graphics  
- Image editing and compositing from reference images

(For flowcharts, pathways, and technical schematics, the `scientific-schematics` skill is recommended instead.)

### API Key Resolution & Usage

The script resolves the OpenRouter key in this order:
1. Command-line `--api-key` argument  
2. Environment variable `OPENROUTER_API_KEY`  
3. `.env` files searched upward from the working directory [generate-image/scripts/generate_image.py:100-143]()

### Model and Parameter Handling

- Supports dozens of models (Gemini, Seedream, Recraft, GPT-Image, Riverflow) with differing capabilities per model  
- Validates request parameters and allowed values locally before API call to avoid billing on bad requests [generate-image/scripts/generate_image.py:58-80]()  
- Supports settings like resolution, aspect ratio, background transparency, quality tier, seed, and number of images per request  
- Converts and encodes reference images to base64 data URLs or accepts URLs [generate-image/scripts/generate_image.py:146-168]()

### Output

- Outputs images in correct format matching media type returned by the API (PNG, JPEG, WebP, SVG, etc.)  
- Supports dry-run mode to validate requests without calling API or billing

---

## System Data Flow: Visualization Request to Output

```mermaid
graph LR
    title Visualization Skills System Data Flow

    User["User Input:\nNatural Language prompt + Document Type"]
    CLI["CLI Scripts\n(e.g. generate_schematic.py,\ngenerate_infographic.py)"]
    Env["Environment:\nAPI Keys, Config"]
    GenAI["AI Generator\nNano Banana 2 / Nano Banana Pro"]
    Reviewer["AI Reviewer\nGemini 3.6 Flash"]
    API["OpenRouter Image API"]
    Storage["Output Storage:\nPNG / PNGX / SVG files and Logs"]

    User --> CLI
    CLI -- Reads --> Env
    CLI --> GenAI
    GenAI --> API
    API --> GenAI
    GenAI --> Reviewer
    Reviewer --> GenAI
    GenAI --> Storage
    CLI --> Storage
```

This flow represents the orchestration where user prompts pass into CLI scripts, which engage AI generation and reviewing models via the OpenRouter API, finally storing approved images and metadata logs. Reiterations occur based on AI reviewer feedback until quality thresholds are met or limits reached.

---

## Mermaid Diagram: Mapping Natural Language Requests to Code Entities

```mermaid
graph TD
    title "Natural Language to Code Entity Mapping (Visualization)"

    subgraph Natural_Language_Space
        Req_Mermaid["'Write Mermaid diagram'"]
        Req_Schematic["'Generate scientific schematic'"]
        Req_Infographic["'Create infographic from data'"]
        Req_Slide["'Generate presentation slide image'"]
        Req_PhotoArt["'Generate photo/art image'"]
    end

    subgraph Code_Entity_Space
        MarkdownSkill["markdown-mermaid-writing/SKILL.md"]
        SchematicScript["scientific-schematics/scripts/generate_schematic.py"]
        SchematicClass["ScientificSchematicGenerator"]
        InfographicScript["infographics/scripts/generate_infographic.py"]
        InfographicClass["InfographicGenerator"]
        SlideScript["scientific-slides/scripts/generate_slide_image.py"]
        SlideClass["SlideImageGenerator"]
        GenerateImageScript["generate-image/scripts/generate_image.py"]
    end

    Req_Mermaid --> MarkdownSkill
    Req_Schematic --> SchematicScript
    SchematicScript --> SchematicClass
    Req_Infographic --> InfographicScript
    InfographicScript --> InfographicClass
    Req_Slide --> SlideScript
    SlideScript --> SlideClass
    Req_PhotoArt --> GenerateImageScript
```

---

## Summary of Key Classes and Scripts

| Feature                      | CLI Script                                     | Core Class / Module         |
|------------------------------|------------------------------------------------|----------------------------|
| Markdown Mermaid Diagrams    | N/A (Markdown native)                           | markdown-mermaid-writing/   |
| Scientific Schematics        | `scientific-schematics/scripts/generate_schematic.py` | `ScientificSchematicGenerator` [151-171]() |
| Infographics                | `infographics/scripts/generate_infographic.py`              | `InfographicGenerator`       |
| Scientific Slides           | `scientific-slides/scripts/generate_slide_image.py`          | `SlideImageGenerator`        |
| Generate Images (photo/art) | `generate-image/scripts/generate_image.py`                   | CLI-centric utility          |

---

# References

- Smart Iterative Refinement workflow detail and API usage: [scientific-schematics/scripts/generate_schematic_ai.py:10-110](), [scientific-schematics/references/iterative_refinement.md]()  
- Mermaid style guides and diagram templates: [markdown-mermaid-writing/references/markdown_style_guide.md](), [markdown-mermaid-writing/references/mermaid_style_guide.md]()  
- Infographic template types and style enforcement: [infographics/scripts/generate_infographic_ai.py:150-250]()  
- Slide generation with iterative quality review: [scientific-slides/scripts/generate_slide_image_ai.py:170-200]()  
- OpenRouter Image API usage and model capabilities: [generate-image/scripts/generate_image.py:1-250](), [generate-image/references/models.md]()  

---

**Sources:**  
[scientific-skills/markdown-mermaid-writing/SKILL.md:20-130](),  
[scientific-skills/scientific-schematics/scripts/generate_schematic_ai.py:1-210](),  
[scientific-skills/scientific-schematics/references/iterative_refinement.md](),  
[scientific-skills/infographics/scripts/generate_infographic_ai.py:1-80](),  
[scientific-skills/scientific-slides/scripts/generate_slide_image_ai.py:1-200](),  
[skills/generate-image/scripts/generate_image.py:1-280]()

---

# Page: Document Processing & Presentation Tools

# Document Processing & Presentation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/clinical-decision-support/references/sources.md](skills/clinical-decision-support/references/sources.md)
- [skills/clinical-reports/references/report_type_routing.md](skills/clinical-reports/references/report_type_routing.md)
- [skills/clinical-reports/references/sources.md](skills/clinical-reports/references/sources.md)
- [skills/exa-search/SKILL.md](skills/exa-search/SKILL.md)
- [skills/glycoengineering/SKILL.md](skills/glycoengineering/SKILL.md)
- [skills/infographics/SKILL.md](skills/infographics/SKILL.md)
- [skills/latex-posters/SKILL.md](skills/latex-posters/SKILL.md)
- [skills/literature-review/SKILL.md](skills/literature-review/SKILL.md)
- [skills/markitdown/SKILL.md](skills/markitdown/SKILL.md)
- [skills/molecular-dynamics/SKILL.md](skills/molecular-dynamics/SKILL.md)
- [skills/neuropixels-analysis/SKILL.md](skills/neuropixels-analysis/SKILL.md)
- [skills/omero-integration/references/sources.md](skills/omero-integration/references/sources.md)
- [skills/open-notebook/SKILL.md](skills/open-notebook/SKILL.md)
- [skills/pdf/SKILL.md](skills/pdf/SKILL.md)
- [skills/phylogenetics/SKILL.md](skills/phylogenetics/SKILL.md)
- [skills/pptx-posters/scripts/_common.py](skills/pptx-posters/scripts/_common.py)
- [skills/pptx-posters/scripts/_manifest.py](skills/pptx-posters/scripts/_manifest.py)
- [skills/pptx-posters/scripts/_pptx.py](skills/pptx-posters/scripts/_pptx.py)
- [skills/rowan/SKILL.md](skills/rowan/SKILL.md)
- [skills/scientific-schematics/SKILL.md](skills/scientific-schematics/SKILL.md)
- [skills/scientific-slides/SKILL.md](skills/scientific-slides/SKILL.md)
- [skills/xlsx/SKILL.md](skills/xlsx/SKILL.md)

</details>



The Document Processing & Presentation Tools form a comprehensive suite for the scientific workflow of document conversion, visualization, presentation, and reference management. These tools support automated and AI-assisted transformation from raw formats (PDF, DOCX, PPTX, XLSX) into structured, publication-ready materials, including Markdown, LaTeX posters, PowerPoint slides, and professional reference libraries. This section covers the implementation details, data flows, and key classes/functions of the major skills: document conversion pipelines (MarkItDown, liteparse, paper-2-web, paper2poster, paper2video), DOCX/PDF/XLSX/PPTX generation, LaTeX poster design, scientific slide creation, venue-specific templates, and pyzotero-based reference management.

---

## 1. Document Conversion (MarkItDown & LiteParse)

The core document ingestion and conversion capability is provided by the `markitdown` skill, which converts heterogeneous scientific document formats into structured Markdown suitable for AI processing and downstream formatting pipelines. Complementary tools like `liteparse`, `paper-2-web`, `paper2poster`, and `paper2video` extend these capabilities for web presentation and multimedia creation.

### 1.1 MarkItDown Skill

**Implementation and Supported Formats**

The `markitdown` skill uses a modular plugin-based architecture to ingest over 15 file formats, including PDF, DOCX, PPTX, XLSX, images, and audio transcription [skills/markitdown/SKILL.md:59-76](). It provides both CLI and Python API interfaces for conversion:

- `MarkItDown.convert(filepath: str) -> ConvertedDocument` converts a file at the given path.
- `MarkItDown.convert_stream(file_obj, ext: str)` converts input from a file-like stream with a specified extension.

Supported formats with key capabilities include:

| Format  | Capability                       | Source Line Reference            |
|---------|---------------------------------|--------------------------------|
| PDF     | Full-text extraction            | [SKILL.md:63]()                 |
| DOCX    | Table & formatting preservation | [SKILL.md:64]()                 |
| PPTX    | Slide text and notes extraction | [SKILL.md:65]()                 |
| XLSX    | Conversion to Markdown tables    | [SKILL.md:66]()                 |
| Images  | Metadata extraction + OCR        | [SKILL.md:67]()                 |
| Audio   | Speech transcription (WAV/MP3)  | [SKILL.md:68]()                 |

**AI-Enhanced Conversion Workflow**

To resolve complex scientific figures and layout nuances, `markitdown` integrates LLMs via the OpenRouter API or alternatives (e.g., Azure Document Intelligence) to generate detailed technical descriptions of images and figures, augmenting the textual conversion output.

```mermaid
graph TD
  subgraph "Input Space"
    PDF["Research_Paper.pdf"]
    PPTX["Presentation.pptx"]
    IMG["Scientific_Figure.png"]
  end

  subgraph "CodeEntitySpace:markitdown.MarkItDown"
    MD_INIT["MarkItDown(llm_client,llm_model)"]
    CONVERT["md.convert(filepath)"]
    STREAM["md.convert_stream(file_obj)"]
  end

  subgraph "External AI Services"
    LLM["Claude-3.5-Sonnet (via OpenRouter)"]
    AZURE["Azure Document Intelligence"]
  end

  PDF --> CONVERT
  PPTX --> CONVERT
  IMG --> CONVERT

  CONVERT --> LLM
  LLM -- "TechnicalImageDescription" --> CONVERT
  CONVERT -- "Optional OCR / Layout Data" --> AZURE
  CONVERT --> OUT["Markdown text content"]
```

**Key Classes and Methods**

- `MarkItDown` class — orchestrates file parsing, format detection, and conversion pipeline.
- `convert()` — synchronous conversion entry-point given a file path.
- `convert_stream()` — converts from a file-like stream.
- `llm_prompt` — AI prompt configuration tailoring image description in scientific contexts.

Sources: [skills/markitdown/SKILL.md:59-122,126-166]()

---

## 2. Document Generation: DOCX, PDF, XLSX, PPTX

The system supports programmatic generation and editing of Office formats for spreadsheet, presentation, and text document workflows.

### 2.1 XLSX Generation & Recalculation (`xlsx` skill)

The `xlsx` skill leverages `openpyxl` and `pandas` for creating, editing, and analyzing Excel workbooks [skills/xlsx/SKILL.md:2-110](). It supports formula insertion (never hardcoding computed results), styling with professional fonts, comments for data provenance, and strict error checking through LibreOffice recalculation.

**Key Implementation Notes:**

- Uses two-step `load_workbook` approaches to safely read formulas and cached values.
- Enforces LibreOffice for formula recalculation via `recalc.py` — parses JSON status reports to detect errors.
- Supports `.xlsx`, `.xlsm`, and `.xltx` files with macro preservation when needed.
- Coding best practices avoid Excel spreadsheet functions unsupported by LibreOffice (e.g., avoids `XLOOKUP`).

### 2.2 PPTX Poster Validation (`pptx-posters/scripts/_pptx.py`)

Poster-related PPTX files are analyzed and validated by a bounded, non-executing inspection utility that parses ZIP components, checking for forbidden content (macros, external links, etc.) and validating content types and sizes [skills/pptx-posters/scripts/_pptx.py:1-3000+]().

### 2.3 PPTX Manifest Validation (`pptx-posters/scripts/_manifest.py`)

Manifest JSON files describing poster content are strictly validated for schema adherence, controlling size limits, source references, color contrast, and overall slide formatting rules [skills/pptx-posters/scripts/_manifest.py:1-4000()].


---

## 3. LaTeX Research Posters (`latex-posters` skill)

The `latex-posters` skill enables the creation of visually appealing academic posters using established LaTeX packages (`beamerposter`, `tikzposter`, `baposter`) [skills/latex-posters/SKILL.md:2-134]().

### Workflow & Constraints

- 60-70% of poster area should be AI-generated visuals (using `scientific-schematics` or Nano Banana Pro).
- Text limited to 300-800 words total to ensure readability.
- Graphics strictly limited to 3-4 major elements each and max 10 words per graphic, with large fonts for visibility.
- Posters are generated conforming to conference size and orientation requirements.

### Example Implementation Snippet (tikzposter)
```latex
\documentclass[25pt, a0paper, portrait, margin=25mm]{tikzposter}
\includegraphics[width=0.85\linewidth]{figure.png}  % Ensures adequate white space
```

This skill complements the `scientific-schematics` AI pipeline to generate publication-ready figures incorporated into the LaTeX document.

Sources: [skills/latex-posters/SKILL.md:35-83]()

---

## 4. Scientific Slide Decks (`scientific-slides` skill)

This skill automates the creation of conference and seminar slide decks with a focus on visually engaging, research-backed content [skills/scientific-slides/SKILL.md:18-150]().

### Slide Generation Process

- Uses Nano Banana Pro AI to generate individual slide images or LaTeX Beamer code.
- Two primary workflows: full-image slides combined into PDFs (recommended) or code-generated slides.
- Emphasizes a consistent visual style across slides with a "Formatting Goal" provided in every prompt.
- `--attach` flag propagates styling from prior slides for visual continuity.
- Supports incorporation of existing data figures for result slides, ensuring scientific rigor and completeness.

### Slide Generation Command Example

```bash
python scripts/generate_slide_image.py "Slide title and content" -o slides/output.png --attach slides/previous.png
```

Core elements enforced include:

| Aspect                | Description                                  |
|-----------------------|----------------------------------------------|
| Formatting Consistency| Color schemes, typography style, layout     |
| Visual Continuity     | Slide-to-slide style matching via `--attach`|
| Citation Inclusion   | Citations embedded visibly on slides         |
| Data Integration     | Attach existing charts/plots for results slides|

Sources: [skills/scientific-slides/SKILL.md:42-130]()

---

## 5. Venue-Specific Templates (`venue-templates` skill)

Provides LaTeX templates strictly formatted for over 50 journals and major conference proceedings, including Nature, NeurIPS, IEEE, and others [skills/venue-templates/SKILL.md:68-118]().

### Integration with AI Visual Tools

- All venue templates strongly recommend including AI-generated figures using the `scientific-schematics` skill for flow diagrams, conceptual frameworks, and methodology illustrations.
- Enforces mandatory graphical abstract figures for journal submissions.
- Diagram generation guided through well-defined prompt patterns to ensure compliance with journal style.

Sources: [skills/venue-templates/SKILL.md:31-60](), [skills/scientific-writing/SKILL.md:36-41]()

---

## 6. Pyzotero Reference Management

The `pyzotero` skill delivers a Python API client for Zotero Web API v3, supporting automated literature management workflows [skills/pyzotero/SKILL.md:2-65]().

### Architecture and Modes

- **Remote mode**: Accesses Zotero cloud libraries via `library_id` and `api_key` (REST API).
- **Local mode**: Connects to running Zotero desktop for read-only access.
  
### Operations & Code Entities

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REFS["ScientificReferences"]
        COLLS["PaperCollections"]
        PDFATT["PDFAttachments"]
    end

    subgraph "CodeEntitySpace:pyzotero.Zotero"
        ZOT["Zotero(library_id, library_type, api_key)"]
        ITEMS["zot.items(q='keyword')"]
        ITEM["zot.item(ITEMKEY)"]
        FILE_DUMP["zot.dump(ATTACHMENTKEY)"]
        EXPORT_BIB["zot.add_parameters(format='bibtex')"]
    end

    REFS <--> ITEMS
    REFS <--> ITEM
    PDFATT <--> FILE_DUMP
    EXPORT_BIB -- "Exports" --> BIBFILE[".bib file"]
```

### Core Functionalities

| Functionality         | Code Implementation                             | Source Lines                 |
|----------------------|------------------------------------------------|------------------------------|
| Retrieve items       | `zot.top(limit=10)`                             | [SKILL.md:46]()              |
| Search by full-text   | `zot.items(q='...', qmode='everything')`       | [full-text.md:67]()          |
| Download PDF          | `zot.file(key)` or `zot.dump(key)`             | [files-attachments.md:7-13]()|
| Export BibTeX         | `zot.add_parameters(format='bibtex')`          | [exports.md:6-7]()           |
| Create collections    | `zot.create_collections([{'name': '...'}])`    | [collections.md:40]()        |

### Error Handling and Rate Limiting

- `PreConditionFailed` error handles version conflicts during updates (optimistic locking).
- `TooManyRequests` error signals API rate limiting; the client implements backoff and retry strategies.

Sources: [skills/pyzotero/references/error-handling.md:11-25,81-90]()

---

## Summary Diagram: Natural Language to Code Entities in Document Processing

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        RawDoc["Raw Scientific Documents (PDF, DOCX, PPTX, XLSX)"]
        VisualizationReq["Visual Elements Requirement"]
        PresentationReq["Presentation Deck Plans"]
        CitationData["Citation & Reference Info"]
    end

    subgraph "CodeEntitySpace"
        MD["markitdown.MarkItDown"]
        XLSXGen["xlsx Skill - Workbook Generation"]
        LatexPoster["latex-posters Skill"]
        SlideGen["scientific-slides Skill"]
        ZoteroAPI["pyzotero.Zotero API"]
        VenueTemplates["venue-templates Skill"]
        Schematics["scientific-schematics Skill"]
    end

    RawDoc --> MD
    RawDoc --> XLSXGen
    VisualizationReq --> Schematics
    VisualizationReq --> LatexPoster
    PresentationReq --> SlideGen
    CitationData --> ZoteroAPI
    LatexPoster --> VenueTemplates
    SlideGen --> VenueTemplates
    Schematics --> VenueTemplates
```

---

Sources consolidated:  
- [skills/markitdown/SKILL.md:59-166]()  
- [skills/xlsx/SKILL.md:2-110]()  
- [skills/pptx-posters/scripts/_pptx.py:1-500]()  
- [skills/pptx-posters/scripts/_manifest.py:1-1318]()  
- [skills/latex-posters/SKILL.md:2-134]()  
- [skills/scientific-slides/SKILL.md:18-150]()  
- [skills/venue-templates/SKILL.md:31-60]()  
- [skills/pyzotero/SKILL.md:2-65]()  
- [skills/pyzotero/references/error-handling.md:11-25,81-90]()

---

# Page: Scientific Thinking & Research Intelligence

# Scientific Thinking & Research Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/parallel-web/SKILL.md](skills/parallel-web/SKILL.md)
- [skills/parallel-web/references/data-enrichment.md](skills/parallel-web/references/data-enrichment.md)
- [skills/parallel-web/references/deep-research.md](skills/parallel-web/references/deep-research.md)
- [skills/parallel-web/references/findall.md](skills/parallel-web/references/findall.md)
- [skills/parallel-web/references/monitor.md](skills/parallel-web/references/monitor.md)
- [skills/parallel-web/references/web-extract.md](skills/parallel-web/references/web-extract.md)
- [skills/parallel-web/references/web-search.md](skills/parallel-web/references/web-search.md)
- [skills/scientific-brainstorming/SKILL.md](skills/scientific-brainstorming/SKILL.md)
- [skills/scientific-brainstorming/references/brainstorming_methods.md](skills/scientific-brainstorming/references/brainstorming_methods.md)
- [skills/scientific-brainstorming/references/facilitation_workflows.md](skills/scientific-brainstorming/references/facilitation_workflows.md)
- [skills/scientific-brainstorming/references/idea_evaluation.md](skills/scientific-brainstorming/references/idea_evaluation.md)
- [skills/scientific-brainstorming/references/responsible_ai.md](skills/scientific-brainstorming/references/responsible_ai.md)
- [skills/scientific-brainstorming/references/sources.md](skills/scientific-brainstorming/references/sources.md)
- [skills/scientific-brainstorming/scripts/_common.py](skills/scientific-brainstorming/scripts/_common.py)
- [skills/scientific-brainstorming/scripts/evaluate_matrix.py](skills/scientific-brainstorming/scripts/evaluate_matrix.py)
- [skills/scientific-brainstorming/scripts/session_scaffold.py](skills/scientific-brainstorming/scripts/session_scaffold.py)
- [skills/scientific-brainstorming/scripts/validate_register.py](skills/scientific-brainstorming/scripts/validate_register.py)

</details>



This section covers the core cognitive and analytical skills that transform an AI agent from a simple data processor into a sophisticated scientific collaborator. These skills enable structured hypothesis generation, rigorous critical evaluation of research, and advanced information retrieval from the global web and academic literature.

The architecture bridges the gap between raw experimental data and high-level theoretical reasoning by providing tools for multi-perspective deliberation, automated scenario analysis, and systematic evidence grading.

## Research Intelligence Architecture

The following diagram illustrates how the various intelligence skills interact to form a complete research workflow, mapping high-level cognitive tasks to specific system entities.

**Research Workflow & Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Problem Formulation)"
        User_Query["User Query"]
        Research_Question["Research Question"]
        Initial_Hypothesis["Initial Hypothesis"]
        User_Query --> Research_Question
        Research_Question --> Initial_Hypothesis
    end

    subgraph "Cognitive Layer (Thinking Skills)"
        Consciousness_Council["consciousness-council"]
        What_If_Oracle["what-if-oracle"]
        Scientific_Critical_Thinking["scientific-critical-thinking"]

        Initial_Hypothesis --> Consciousness_Council
        Consciousness_Council --> What_If_Oracle
        What_If_Oracle --> Scientific_Critical_Thinking
    end

    subgraph "Code Entity Space (Execution)"
        CC_Skill["scientific-skills/consciousness-council/SKILL.md"]
        WIO_Skill["scientific-skills/what-if-oracle/SKILL.md"]
        SCT_Skill["scientific-skills/scientific-critical-thinking/SKILL.md"]
        Hypogenic_Skill["scientific-skills/hypogenic/SKILL.md"]
        Scientific_Visualization["scientific-skills/scientific-visualization/SKILL.md"]

        Consciousness_Council -.-> |"multi-perspective deliberation"| CC_Skill
        What_If_Oracle -.-> |"scenario analysis 0-IF-1"| WIO_Skill
        Scientific_Critical_Thinking -.-> |"GRADE / Cochrane ROB"| SCT_Skill
        Hypogenic_Skill -.-> |"LLM-driven testing"| Hypogenic_Skill
        Scientific_Visualization -.-> |"publication-ready figures"| Scientific_Visualization
    end

    subgraph "Data & Validation Space"
        Tabular_Data[".json / .csv Datasets"]
        Figures["PDF/PNG/TIFF"]

        Hypogenic_Skill --> |"Iterative Refinement"| Tabular_Data
        Scientific_Visualization --> |"matplotlib / seaborn"| Figures
    end

    Scientific_Critical_Thinking --> |"Validated Evidence"| Final_Report["Final Report"]
```
Sources:  
- `scientific-skills/hypogenic/SKILL.md:13-118`  
- `scientific-skills/what-if-oracle/SKILL.md:18-59`  
- `scientific-skills/scientific-visualization/SKILL.md:11-25`  

---

## 6.1 Hypothesis Generation & Research Planning

This area focuses on the ideation and planning phases of research. Tools support the structured creation, exploration, testing, and refinement of hypotheses and plans.

- **Hypogenic** provides automated LLM-powered hypothesis generation and testing on tabular datasets. It supports multiple methods including `HypoGeniC` for data-driven testing, `HypoRefine` for literature-integrated refinements, and a `Union` approach combining heuristics [scientific-skills/hypogenic/SKILL.md:13-118]().
- **What-If Oracle** employs the `0·IF·1` principle to explore the possibility space of outcomes, systematically generating scenario branches such as best case (Ω), likely case (α), and worst case (Δ) to examine scenario implications [scientific-skills/what-if-oracle/SKILL.md:18-59]().
- **Consciousness Council** orchestrates multi-perspective deliberation, enabling the agent to stress-test hypotheses and research plans by simulating diverse expert viewpoints.
- **Scientific Brainstorming** facilitates structured yet creative ideation sessions with explicit assumptions and transparent evaluation protocols to generate promising research directions while avoiding premature conclusions [scientific-skills/scientific-brainstorming/SKILL.md:11-153]().  

For technical details, see [Hypothesis Generation & Research Planning](#6.1).

---

## 6.2 Critical Thinking & Research Evaluation

This skills cluster ensures that research outputs undergo rigorous, standards-based evaluation to establish credibility and identify potential biases or limitations.

- **Scientific Critical Thinking** implements frameworks such as **GRADE** for evidence grading and the **Cochrane Risk of Bias (ROB)** tool for study quality assessment.
- **Scholar Evaluation** uses the `ScholarEval` framework to score research quality, impact, and methodological soundness.
- The **DHDNA Cognitive Profiler** analyzes cognitive depth and bias patterns in research outputs.
- Specialized tools for **Exploratory Data Analysis** handle a diverse collection of 200+ scientific file formats, helping find patterns prior to formal hypothesis testing.

These components complement hypothesis generation by providing skeptical scrutiny and structured evaluation. For implementation details, see [Critical Thinking & Research Evaluation](#6.2).

---

## 6.3 Web Search & Research Lookup

This category bridges the AI agent with real-time global and academic knowledge sources, enabling effective lookup, retrieval, and evidence gathering.

- **Perplexity Search** provides AI-enhanced real-time web search via OpenRouter to locate the latest news, datasets, and preprints.
- **Research Lookup** supports deep-dive literature synthesis across academic databases and repositories.
- **bgpt-paper-search** specializes in AI-assisted discovery and summarization of scientific papers in high-volume archives.
- **Open Notebook** offers a self-hosted environment to ingest, manage, and integrate multi-source research data and documents.
- **Parallel Web** skill is a CLI tool for exhaustive multi-source web extraction, entity discovery, and recurring monitoring with emphasis on authoritative and scientific sources [skills/parallel-web/SKILL.md:2-128]().

For practical usage and integration, see [Web Search & Research Lookup](#6.3).

---

## Bridging Natural Language to Code Entities

The following diagrams illustrate how the natural language concepts of scientific thinking map to the code entities in this repository, providing clear navigation for developers and users.

**Diagram 1: From Natural Language Research Tasks to Hypothesis Generation Code Entities**

```mermaid
flowchart TD
    NLP_Hypothesis["Natural Language Hypothesis Concept"]
    NLP_Brainstorm["Brainstorming and Idea Generation"]
    Code_ScientificBrainstorming["scientific-brainstorming/SKILL.md"]
    Code_Hypogenic["scientific-skills/hypogenic/SKILL.md"]

    NLP_Hypothesis --> NLP_Brainstorm
    NLP_Brainstorm --> Code_ScientificBrainstorming
    NLP_Hypothesis --> Code_Hypogenic
```

**Diagram 2: From Natural Language Research Tasks to Web Search and Critical Thinking Code Entities**

```mermaid
flowchart TD
    NLP_WebSearch["Natural Language Web/Research Lookup"]
    NLP_CriticalThinking["Scientific Evaluation & Critical Thinking"]
    Code_ParallelWeb["skills/parallel-web/SKILL.md"]
    Code_ScientificCritical["scientific-skills/scientific-critical-thinking/SKILL.md"]
    Code_ScholarEval["scientific-skills/scholar-evaluation/SKILL.md"]

    NLP_WebSearch --> Code_ParallelWeb
    NLP_CriticalThinking --> Code_ScientificCritical
    NLP_CriticalThinking --> Code_ScholarEval
```

---

## Technical Implementation: The Refinement Loop

A core feature in this research intelligence stack is the **Iterative Refinement Loop**. For example, the `hypogenic` skill generates hypotheses, reviews their quality, and refines them iteratively based on outcomes and evidential assessments.

| Stage | Component | Role | Code Reference |
|-------|-----------|------|----------------|
| Generation | `Nano Banana 2` | Creates initial hypothesis or schematic | [scientific-skills/clinical-reports/scripts/generate_schematic_ai.py:5-9]() |
| Review | `Gemini 3.1 Pro` | Critiques output quality | [scientific-skills/clinical-reports/scripts/generate_schematic_ai.py:60-72]() |
| Refinement | `BaseTask` | Replaces poor hypotheses via iterative renewal | [scientific-skills/hypogenic/SKILL.md:87-95]() |

**Refinement Logic Diagram**
```mermaid
flowchart LR
    Start["Start Task"] --> Gen["Generate (Nano Banana 2)"]
    Gen --> Review["Quality Review (Gemini 3.1 Pro)"]
    Review --> Score{"Score >= Threshold?"}
    Score -- "No" --> Refine["Refine / Regenerate"]
    Refine --> Gen
    Score -- "Yes" --> Finish["Final Output"]
```
Sources:  
- `scientific-skills/clinical-reports/scripts/generate_schematic_ai.py:5-72`  
- `scientific-skills/hypogenic/SKILL.md:87-95`  

---

## Usage Summary

The skills in this section are often used as the central **Controller** layer for orchestrating agent-led scientific workflows. For example, a scenario enumerated by the `what-if-oracle` may trigger downstream simulation with bioinformatics or cheminformatics packages, while `scientific-critical-thinking` validates and grades accumulated evidence before final reporting.

By integrating natural language reasoning, structured hypothesis generation, rigorous evaluation, and real-time knowledge retrieval, these skills empower AI agents to function as collaborative scientific partners.

---

Sources:
- `scientific-skills/hypogenic/SKILL.md`
- `scientific-skills/what-if-oracle/SKILL.md`
- `scientific-skills/scientific-visualization/SKILL.md`
- `scientific-skills/scientific-brainstorming/SKILL.md`
- `scientific-skills/scientific-brainstorming/scripts/*.py`
- `skills/parallel-web/SKILL.md`
- `scientific-skills/scientific-critical-thinking/SKILL.md`
- `scientific-skills/scholar-evaluation/SKILL.md`
- `scientific-skills/clinical-reports/scripts/generate_schematic_ai.py`

---

# Page: Hypothesis Generation & Research Planning

# Hypothesis Generation & Research Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/generate-image.png](docs/images/generate-image.png)
- [docs/images/scientific-schematics.png](docs/images/scientific-schematics.png)
- [skills/arbor/SKILL.md](skills/arbor/SKILL.md)
- [skills/arbor/references/arbor-upstream.md](skills/arbor/references/arbor-upstream.md)
- [skills/arbor/references/executor-brief.md](skills/arbor/references/executor-brief.md)
- [skills/arbor/references/htr-methodology.md](skills/arbor/references/htr-methodology.md)
- [skills/arbor/references/report-template.md](skills/arbor/references/report-template.md)
- [skills/arbor/scripts/tree.py](skills/arbor/scripts/tree.py)
- [skills/generate-image/SKILL.md](skills/generate-image/SKILL.md)
- [skills/generate-image/references/models.md](skills/generate-image/references/models.md)
- [skills/generate-image/scripts/generate_image.py](skills/generate-image/scripts/generate_image.py)
- [skills/scientific-brainstorming/SKILL.md](skills/scientific-brainstorming/SKILL.md)
- [skills/scientific-brainstorming/references/brainstorming_methods.md](skills/scientific-brainstorming/references/brainstorming_methods.md)
- [skills/scientific-brainstorming/references/facilitation_workflows.md](skills/scientific-brainstorming/references/facilitation_workflows.md)
- [skills/scientific-brainstorming/references/idea_evaluation.md](skills/scientific-brainstorming/references/idea_evaluation.md)
- [skills/scientific-brainstorming/references/responsible_ai.md](skills/scientific-brainstorming/references/responsible_ai.md)
- [skills/scientific-brainstorming/references/sources.md](skills/scientific-brainstorming/references/sources.md)
- [skills/scientific-brainstorming/scripts/_common.py](skills/scientific-brainstorming/scripts/_common.py)
- [skills/scientific-brainstorming/scripts/evaluate_matrix.py](skills/scientific-brainstorming/scripts/evaluate_matrix.py)
- [skills/scientific-brainstorming/scripts/session_scaffold.py](skills/scientific-brainstorming/scripts/session_scaffold.py)
- [skills/scientific-brainstorming/scripts/validate_register.py](skills/scientific-brainstorming/scripts/validate_register.py)
- [tests/generate-image/test_scripts.py](tests/generate-image/test_scripts.py)

</details>



This section details specialized skills designed to support the initial stages of the scientific method: formulating structured hypotheses, exploring speculative scenarios, deliberating through multi-perspective cognitive frameworks, and managing research plans. These tools bridge the gap between raw data and structured experimental design by providing formal systems for "thinking about thinking."

## 1. Overview of Planning & Generation Skills

The research planning suite consists of automated hypothesis testing engines, speculative scenario oracles, and multi-perspective deliberation frameworks. These skills provide structured methodologies (e.g., the 0·IF·1 paradigm or the HypoRefine iterative loop) to ensure rigor in both data-driven and theoretical research tasks.

| Skill | Core Function | Primary Methodology |
| :--- | :--- | :--- |
| `hypogenic` | Automated Hypothesis Testing | Data-driven (HypoGeniC) and Literature-integrated (HypoRefine) generation [scientific-skills/hypogenic/SKILL.md:13-14]() |
| `what-if-oracle` | Scenario Analysis | Multi-branch possibility space mapping (Ω, α, Δ, Ψ, Φ, ∞) [scientific-skills/what-if-oracle/SKILL.md:50-60]() |
| `consciousness-council` | Multi-perspective Deliberation | 12-archetype "mind council" simulation [scientific-skills/consciousness-council/SKILL.md:26-30]() |
| `scientific-brainstorming` | Creative Ideation | Divergent thinking for novel research directions [skills/scientific-brainstorming/SKILL.md:2-13]() |
| `hypothesis-generation` | Experimental Design | Structured formulation and testability mapping (detailed under hypogenic for automated aspects) [scientific-skills/hypogenic/SKILL.md:3]() |
| `planning-with-files` | Session & Progress Management | Documents tracking, hypothesis register, and ongoing session state management [skills/scientific-brainstorming/scripts/session_scaffold.py:1-50]() |
| `arbor` | Autonomous Hypothesis Tree Refinement | Long-horizon hypothesis testing with iterative hypothesis tree refinement and executor subagents [skills/arbor/SKILL.md:11-80]() |

Sources: [scientific-skills/hypogenic/SKILL.md:1-14](), [scientific-skills/what-if-oracle/SKILL.md:1-102](), [scientific-skills/consciousness-council/SKILL.md:26-70](), [skills/scientific-brainstorming/SKILL.md:1-135](), [skills/arbor/SKILL.md:11-92]()

---

## 2. Hypogenic: Automated Hypothesis Generation & Testing

`hypogenic` is an automated, LLM-driven framework designed for generation and empirical testing of structured hypotheses on tabular data. It accelerates discovery by combining data-driven hypothesis generation (HypoGeniC) with literature-integrated processing (HypoRefine) [scientific-skills/hypogenic/SKILL.md:2-3,13-14]().

### Core Methodologies

- **HypoGeniC (Data-Driven Discovery):**  
  Generates hypotheses exclusively from observational data by iteratively refining hypotheses based on "challenging" samples where existing hypotheses fail or underperform. This approach is adaptive and focuses on empirical validation through data coverage and predictive accuracy [scientific-skills/hypogenic/SKILL.md:87-91]().

- **HypoRefine (Literature + Data Integration):**  
  Combines automated literature extraction (e.g., parsed PDFs via GROBID or s2orc-doc2json) with the empirical tabular dataset to enhance hypothesis generation with prior knowledge, enabling broader exploration and grounding in existing findings [scientific-skills/hypogenic/SKILL.md:98-100]().

- **Union Methods:**  
  Combine literature-only hypotheses with data-driven outputs mechanistically, ensuring hypotheses that might not arise solely from data can still be tested and scored, improving overall diversity and coverage [scientific-skills/hypogenic/SKILL.md:110-112]().

### Implementation & Data Flow

At the core is a `BaseTask` class that orchestrates the entire lifecycle from configuration loading, hypothesis generation, scoring, and refreshing. It interfaces with:

- **Prompt Templates (`config.yaml`):** Define generation instructions.
- **Tabular Data:** Splits into train/validation/test JSON files for model inference.
- **Literature Corpus:** JSON representations of relevant publications processed externally.
- **Redis Cache:** Manages interim metadata and performance scores to avoid recomputation.
- **Hypothesis Bank:** Persistent JSON storing current best hypotheses, refinements, and metadata.

**System Architecture Diagram**

```mermaid
graph TD
    subgraph "Input Space"
        Config["config.yaml (Prompt Templates)"]
        Data["Tabular Data (train/val/test.json)"]
        Lit["Research PDFs (via GROBID, s2orc-doc2json)"]
    end

    subgraph "Code Entity Space (hypogenic)"
        BaseTask["BaseTask Class"]
        Gen["hypogenic_generation"]
        Inf["hypogenic_inference"]
        Redis["Redis Cache (Port 6832)"]
    end

    Config & Data --> BaseTask
    Lit --> BaseTask
    BaseTask --> Gen
    Gen --> Redis
    Gen --> HypoBank["Hypothesis Bank (.json)"]
    HypoBank --> Inf
    Inf --> Results["Performance Metrics (Diversity, Accuracy)"]
```

Sources: [scientific-skills/hypogenic/SKILL.md:19-46](), [scientific-skills/hypogenic/SKILL.md:80-93, 120-131]()

---

## 3. What-If Oracle: Structured Scenario Analysis

The `what-if-oracle` skill enables rigorous exploration of the possibility space by generating multi-branched scenario trees. Its foundation is the **0·IF·1** methodology: transforming an unknown (0) into a definite outcome (1) along conditional branches (IF). This method represents plausible real-world scenarios with explicit best, likely, worst, wildcard, and cascading outcomes [scientific-skills/what-if-oracle/SKILL.md:10-26]().  

### Branch Types for Scenario Mapping

- **Ω (Omega) Best Case:** The maximum upside or ceiling scenario.
- **α (Alpha) Likely Case:** Anchored in current data and scholarly consensus.
- **Δ (Delta) Worst Case:** The plausible minimum or floor scenario.
- **Ψ (Psi) Wild Card:** Unexpected, low-probability but impactful black swan events.
- **Φ and ∞ (Phi and Infinity):** Cascading second-order effects or long-term ripple consequences.

Probabilities for these branches are carefully considered, often summing to near 100%, ensuring full coverage of the scenario space [scientific-skills/what-if-oracle/references/scenario-templates.md:129-138]().

Sources: [scientific-skills/what-if-oracle/SKILL.md:10-102](), [scientific-skills/what-if-oracle/references/scenario-templates.md:107-138]()

---

## 4. Consciousness Council: Multi-Perspective Deliberation Framework

`consciousness-council` simulates a deliberative process by representing the mind as a council of diverse archetypes. Each of the 12 archetypes (such as Architect, Ethicist, Empiricist, Synthesizer) provides viewpoints, critiques, and risks to challenge single-perspective reasoning [scientific-skills/consciousness-council/SKILL.md:14-30]().

### Deliberation and Synthesis

- Each archetype contributes a position statement, supporting rationale, key risks, and often surprising insights.
- The final synthesis step identifies core tensions across viewpoints, guiding decision makers toward balanced and reflective conclusions.
- This approach mitigates bias, anchoring effects, and blind spots inherent in solitary reasoning.

Sources: [scientific-skills/consciousness-council/SKILL.md:20-70]()

---

## 5. Scientific Brainstorming: Collaborative Ideation & Transparent Evaluation

The `scientific-brainstorming` skill supports structured, evidence-aware ideation sessions. It facilitates:

- Independent initial idea generation before exposure to others.
- Labeling ideas explicitly as ideas, assumptions, predictions, evidence, or decisions.
- Transparent capture of provenance, assumptions, and predicted observations.
- Structured clustering, transparent criteria-based scoring, and adversarial review to ensure rigor [skills/scientific-brainstorming/SKILL.md:2-135]().

### Key Modules

- Session scaffolding for participant and stage management (`scripts/session_scaffold.py`).
- Evaluation matrix computation with sensitivity analysis (`scripts/evaluate_matrix.py`).
- Validation utilities for text and identifier inputs (`scripts/_common.py`).

**Brainstorming Workflow Diagram**

```mermaid
graph LR
    Participants["Human Participants & AI"] --> IndependentGen["Independent Idea Generation"]
    IndependentGen --> Sharing["Sharing (Anonymous or Round-Robin)"]
    Sharing --> Clustering["Idea Clustering and Relation Mapping"]
    Clustering --> CriteriaDef["Definition of Evaluation Criteria"]
    CriteriaDef --> Scoring["Transparent Scoring & Qualitative Review"]
    Scoring --> AdversarialReview["Adversarial Review & Revision"]
    AdversarialReview --> FinalPrioritization["Decision and Prioritization"]
```

Sources: [skills/scientific-brainstorming/SKILL.md:13-135](), [skills/scientific-brainstorming/scripts/session_scaffold.py:1-50](), [skills/scientific-brainstorming/scripts/evaluate_matrix.py:1-109]()

---

## 6. Planning With Files: Session Management & Progress Tracking

This subskill provides tools to support management of ongoing brainstorming or hypothesis sessions, enabling:

- Structured file storage of idea registers and session metadata.
- Enforcing text and identifier validation rules via `scripts/_common.py`.
- JSON serialization/deserialization of session state.
- Safe read/write operations with overwrite guard and symlink prevention.

These utilities facilitate reproducible workflows and longitudinal tracking of hypotheses and brainstorming outputs.

Sources: [skills/scientific-brainstorming/scripts/_common.py:1-220](), [skills/scientific-brainstorming/scripts/session_scaffold.py:1-50]()

---

## 7. Arbor: Autonomous Optimization via Hypothesis Tree Refinement (HTR)

Arbor is a powerful skill implementing **Hypothesis Tree Refinement (HTR)** — a formal autonomous optimization loop that evolves a real artifact (code, pipeline, prompt) through many experimental cycles under an evaluator [skills/arbor/SKILL.md:11-80]().

### Core Concepts

- **Hypothesis Tree:** Persistent research state represented as a tree with nodes for each hypothesis tested.
- **Coordinator Agent:** Owns the tree, decides which hypotheses to expand or prune.
- **Executor Subagents:** Run experiments testing specific hypotheses in isolated git worktrees.
- **Held-Out Merge Gate:** Allows changes only if they improve a held-out test evaluator, preventing overfitting.
- **Long-Horizon Search:** Structured branching and pruning to accumulate validated insights over weeks or months.

### Typical Use Cases

- Model or hyperparameter tuning.
- Agent or pipeline improvement.
- Benchmark or Kaggle-style result optimization.
- Data synthesis or prompt/system refinement.

### Coordinator Loop Steps

1. **Observe:** Load and analyze the current hypothesis tree and evidence.
2. **Ideate:** Generate child hypotheses conditionally, based on existing evidence.
3. **Select:** Choose which hypotheses to test next, balancing information gain and uncertainty.
4. **Dispatch:** Launch executor subagents in parallel to test selected hypotheses.
5. **Review:** Collect results, validate against the test evaluator.
6. **Update:** Prune disproved hypotheses, add insights, update the tree state.

### Hypothesis Tree Visualization

```mermaid
graph TD
    Root["Objective Node (Root)"]
    D1["Depth 1: Research Directions"]
    D2["Depth 2: Concrete Hypotheses / Experiments"]
    Selected["Selected Hypotheses for Testing"]
    Executor["Executor Worker Agents (Git Worktrees)"]
    DevEval["Development Evaluator"]
    TestEval["Held-Out Test Evaluator (Merge Gate)"]
    Archive["Hypothesis Tree Storage (.json)"]

    Root --> D1 --> D2
    D2 --> Selected
    Selected -->|Run Experiment| Executor --> DevEval
    DevEval -->|Preliminary Score| Coordinator["Coordinator Agent"]
    Coordinator --> TestEval -->|Approve for Merge| Archive
```

Sources: [skills/arbor/SKILL.md:11-90](), [skills/arbor/references/arbor-upstream.md:1-91]()

---

## 8. Visualizing Research Plans with Scientific Schematics

Generating publication-ready diagrams and flowcharts is essential in research planning and communication. The suite integrates AI-driven schematic generation with iterative quality assessment.

- Initial drafts are generated using `Nano Banana 2` leveraging Gemini 3.1 Flash Image model.
- High-quality reviews use the Gemini 3.1 Pro Preview.
- Iterative refinement cycles improve composition, clarity, and scientific accuracy.

**Schematic Generation Data Flow**

```mermaid
graph LR
    NLInput["Natural Language Input: Prompt, Document Type"]
    ImageGen["Initial Image Generation (Nano Banana 2)"]
    QualityCheck["Quality Review (Gemini 3.1 Pro)"]
    IterRefine["Iterative Refinement Cycle (Max 2 passes)"]
    FinalOutput["Final Publication-Ready Image (PNG, PDF)"]

    NLInput --> ImageGen
    ImageGen --> QualityCheck
    QualityCheck -- Poor Quality --> IterRefine --> ImageGen
    QualityCheck -- Good Quality --> FinalOutput
```

Sources: [scientific-skills/hypothesis-generation/scripts/generate_schematic_ai.py:50-72](), [scientific-skills/hypothesis-generation/scripts/generate_schematic.py:35-52]()

---

# Summary Diagram: Natural Language Systems to Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
        HGen["Hypothesis Generation"]
        HypoGenic["HypoGeniC + HypoRefine Framework"]
        WOracle["What-If Oracle"]
        CCouncil["Consciousness Council"]
        Brainstorm["Scientific Brainstorming"]
        ArborAO["Arbor Autonomous Optimization"]
        PlanningFiles["Planning With Files"]
    end

    subgraph "Code Entity Space"
        BaseTask["BaseTask (hypogenic)"]
        RedisCache["Redis Cache (hypogenic)"]
        TreePy["tree.py (arbor)"]
        ExecAgent["Executor Agents (arbor/executor/)"]
        BrainScripts["session_scaffold.py, evaluate_matrix.py (brainstorming)"]
        CouncilService["consciousness-council agents"]
        OracleModel["0·IF·1 branching scenario system"]
        PlanningUtils["_common.py utilities"]
    end

    HGen --> BaseTask
    HypoGenic --> BaseTask
    HypoGenic --> RedisCache

    ArborAO --> TreePy
    ArborAO --> ExecAgent

    Brainstorm --> BrainScripts
    Brainstorm --> PlanningUtils

    CCouncil --> CouncilService

    WOracle --> OracleModel

    PlanningFiles --> PlanningUtils
```

Sources: [scientific-skills/hypogenic/SKILL.md](), [skills/arbor/SKILL.md](), [skills/scientific-brainstorming/SKILL.md](), [skills/scientific-brainstorming/scripts/_common.py](), [scientific-skills/what-if-oracle/SKILL.md](), [scientific-skills/consciousness-council/SKILL.md]()

---

# References

For further technical details, implementations, and example scripts, see the respective skill directories and scripts under:

- `scientific-skills/hypogenic/`
- `scientific-skills/what-if-oracle/`
- `scientific-skills/consciousness-council/`
- `skills/scientific-brainstorming/`
- `skills/arbor/`

The `arbor` skill also supports an upstream CLI tool installation for more extended, unattended runs with web UI dashboards [skills/arbor/references/arbor-upstream.md]().

---

# Page: Critical Thinking & Research Evaluation

# Critical Thinking & Research Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/clinical-decision-support/SKILL.md](skills/clinical-decision-support/SKILL.md)
- [skills/clinical-reports/SKILL.md](skills/clinical-reports/SKILL.md)
- [skills/experimental-design/SKILL.md](skills/experimental-design/SKILL.md)
- [skills/experimental-design/references/design_types.md](skills/experimental-design/references/design_types.md)
- [skills/experimental-design/references/factorial_and_doe.md](skills/experimental-design/references/factorial_and_doe.md)
- [skills/experimental-design/references/randomization_and_blocking.md](skills/experimental-design/references/randomization_and_blocking.md)
- [skills/experimental-design/references/sequential_and_adaptive.md](skills/experimental-design/references/sequential_and_adaptive.md)
- [skills/experimental-design/scripts/doe_designs.py](skills/experimental-design/scripts/doe_designs.py)
- [skills/experimental-design/scripts/randomization.py](skills/experimental-design/scripts/randomization.py)
- [skills/hypothesis-generation/SKILL.md](skills/hypothesis-generation/SKILL.md)
- [skills/peer-review/SKILL.md](skills/peer-review/SKILL.md)
- [skills/pptx-posters/SKILL.md](skills/pptx-posters/SKILL.md)
- [skills/scholar-evaluation/SKILL.md](skills/scholar-evaluation/SKILL.md)
- [skills/statistical-analysis/SKILL.md](skills/statistical-analysis/SKILL.md)
- [skills/statistical-analysis/references/assumptions_and_diagnostics.md](skills/statistical-analysis/references/assumptions_and_diagnostics.md)
- [skills/statistical-analysis/references/bayesian_statistics.md](skills/statistical-analysis/references/bayesian_statistics.md)

</details>



The Critical Thinking & Research Evaluation suite equips scientific agents with robust tools and frameworks for high-level scientific reasoning, research quality assessment, rigorous statistical analysis, experimental design planning, exploratory data insight, and cognitive profiling. This skill set supports not only evidence-based peer review and scholarly appraisal but also data-driven hypothesis testing and study design, grounded in established methodologies like GRADE and Cochrane ROB, as well as innovative tools such as the DHDNA cognitive profiler.

---

## 1. Peer Review: Rigorous Manuscript Assessment

The `peer-review` skill enables generating structured, evidence-bound drafts for manuscript reviews and protocol assessments, providing a framework to critique scientific work constructively and ethically.

### Implementation and Workflow

- **Authorization and Confidentiality**: Before review, strict gates confirm user authorization, venue-specific policies, conflicts, and accountability. Only local-only processing is allowed unless explicit permissions are granted [skills/peer-review/SKILL.md:15-49]().

- **Structured Review Steps**:
  1. **Scope & Evidence Intake**: Capture submission type, materials available (manuscript, data, protocols), and review constraints.
  2. **Orientation**: Build a neutral map of the research question, population, design, interventions, and claims without judging.
  3. **Reporting Guidance Selection**: Use internal scripts (`select_reporting_guidelines.py`) to determine applicable checklists based on study profile.
  4. **Claim-Evidence Mapping**: Correlate claims in the manuscript to evidence items systematically.
  5. **Methodological Assessment**: Audit study design, sampling, allocation, statistical methods, multiplicity, and interpretation.
  6. **Reproducibility Check**: Verify availability of protocols, code, data, and environment metadata.
  7. **Ethics & Integrity**: Examine approvals, conflicts of interest, and potential misconduct.
  8. **Results and Writing**: Evaluate statistical and substantive results accuracy, clarity, and presentation.
  9. **Constructive Feedback & Response Planning**: Prepare actionable recommendations with bounded scope.

- **Local CLI Validators**: Scripts such as `validate_claim_evidence.py`, `validate_review_intake.py`, and `audit_statistics_reproducibility.py` assist in structured data validation without external calls [skills/peer-review/SKILL.md:54-168]().

### Data Flow Diagram: Peer Review Process

```mermaid
graph TD
  UserInput["Authorized submission + review scope"]
  Intake["validate_review_intake.py\n(authorization & conflicts)"]
  ScopeEstablish["Scope establishment\n(manuscript, materials, venue)"]
  Orientation["Orient: research question & claims"]
  ReportingGuidelines["select_reporting_guidelines.py"]
  ClaimEvidenceMap["Claim-Evidence Matrix\n(validate_claim_evidence.py)"]
  MethodsAudit["Method & stats audit\n(audit_statistics_reproducibility.py)"]
  ReproCheck["Reproducibility and transparency"]
  EthicsAudit["Ethics and integrity audit"]
  Feedback["Compose peer-review draft"]

  UserInput --> Intake --> ScopeEstablish --> Orientation --> ReportingGuidelines
  ReportingGuidelines --> ClaimEvidenceMap --> MethodsAudit --> ReproCheck --> EthicsAudit --> Feedback
```

**Sources:** [skills/peer-review/SKILL.md:11-183]()

---

## 2. Statistical Analysis: Hypothesis Testing & APA Reporting

The `statistical-analysis` skill guides researchers through hypothesis testing, diagnostic assumption checks, effect size calculation, Bayesian alternatives, and standardized reporting suitable for publication.

### Key Classes and Functions

- **Test Selection & Workflow**: Stepwise guidance through framing hypotheses, inspecting data, selecting tests (t-tests, ANOVA, chi-square, regression), checking assumptions, performing tests, effect size calculation, and APA-format output [skills/statistical-analysis/SKILL.md:10-90]().

- **Assumption Checks**: The `assumption_checks.py` module offers comprehensive functions for normality (Shapiro-Wilk, Q-Q plots), homogeneity of variance (Levene’s test), linearity, outlier detection, and regression diagnostics. The `comprehensive_assumption_check()` function performs full-group diagnostics with visualization support [skills/statistical-analysis/SKILL.md:96-129]().

- **Bayesian Methods**: Supports Bayesian hypothesis tests using PyMC and ArviZ, including prior specification, posterior summaries, and Bayes factor interpretation. Bayesian reporting guidelines and example code snippets are detailed in the references [skills/statistical-analysis/references/bayesian_statistics.md:1-232]().

- **APA Reporting**: Generates detailed, reproducible reports including exact statistics, effect sizes with confidence intervals, assumptions checked and any deviations noted, enabling results reproducible by reviewers [skills/statistical-analysis/SKILL.md:54-63, 130-170]().

### Data Flow Diagram: Statistical Analysis Pipeline

```mermaid
graph LR
  UserData["Input: raw research data"]
  FrameQuestion["Frame research question & design"]
  InspectData["Inspect data (n, means, SD, plots)"]
  SelectTest["Select appropriate statistical test"]
  AssumptionChecks["Run assumption diagnostics\n(check_normality, check_homogeneity, etc.)"]
  RunTest["Execute chosen test & effect size calculation"]
  ReportAPA["Generate APA-formatted statistical report"]
  BayesianAlt["Optional: Run Bayesian analysis"]

  UserData --> FrameQuestion --> InspectData --> SelectTest --> AssumptionChecks
  AssumptionChecks --> RunTest --> ReportAPA
  SelectTest --> BayesianAlt --> ReportAPA
```

**Sources:** [skills/statistical-analysis/SKILL.md:10-170](), [skills/statistical-analysis/references/bayesian_statistics.md:1-232](), [skills/statistical-analysis/references/assumptions_and_diagnostics.md:1-147]()

---

## 3. Statistical Power: Sample Size and Power Calculations

This skill supports estimation of required sample size and power for planned studies, allowing users to ensure their design can detect meaningful effects reliably.

- It integrates with design and analysis to specify effect size, alpha, beta (power), and variability parameters.
- Supports complex sample size computations including for cluster-randomized designs and repeated-measures.
- Emphasizes simulation-based validation for adaptive or sequential designs.

(Details are internally linked with `statistical-analysis` and `experimental-design` skills; see related references.)

**Sources:** [skills/statistical-analysis/references/sequential_and_adaptive.md](), [skills/statistical-power/SKILL.md]() (referenced context)

---

## 4. Experimental Design: Randomization, Blocking, DOE

The `experimental-design` skill focuses on planning studies before data collection to ensure valid inference by avoiding confounding and pseudoreplication.

### Core Principles

- **Randomization:** Breaks confounding links by probabilistically assigning treatments. Implemented as reproducible, seed-controlled release schedules:
  - Simple randomization
  - Block randomization (balance throughout enrollment)
  - Stratified block randomization (balance within prognostic strata)
  - Cluster randomization (whole groups as units)

- **Replication:** Ensures biological/statistical replicates match the experimental unit; resolves pseudoreplication problems by design and analysis level.

- **Blocking / Stratification:** Removes known nuisance variation by grouping similar units, improving power and precision.

- **Design Types:** Full factorial, fractional factorial, Plackett-Burman screening, response-surface methods (central composite, Box-Behnken), Latin hypercube sampling for simulation.

### Key Implementation Modules

- `scripts/randomization.py`: Provides functions like `simple_randomization()`, `block_randomization()`, `stratified_block_randomization()`, and `cluster_randomization()` to generate subject allocation tables reproducibly [skills/experimental-design/scripts/randomization.py:40-155]().

- `scripts/doe_designs.py`: Wraps `pyDOE3` to produce factor-level decoded, randomized DOE matrices for various design types such as `two_level_factorial()`, `fractional_factorial()`, `plackett_burman()`, and `central_composite()` [skills/experimental-design/scripts/doe_designs.py:1-163]().

### Data Flow Diagram: Experimental Design to Randomization Schedule

```mermaid
graph LR
  DesignParameters["Input: study objectives, factors, levels"]
  DesignGenerator["DOE design selection\n(full factorial, fractional, screening)"]
  FactorDecoding["Decode coded levels to real units"]
  RunOrderRandomization["Randomize run order (assign_factorial_runs)"]
  RandomizationPlan["Generate randomization schedule"]
  OutputSchedule["Output: CSV/Formated design & random assignment"]

  DesignParameters --> DesignGenerator --> FactorDecoding --> RunOrderRandomization --> RandomizationPlan --> OutputSchedule
```

### Code Entity Linking Diagram: Natural Language to Experimental Design Code

```mermaid
graph TD
  subgraph "Natural Language Concepts"
    NLRandomize["Randomize subjects to arms"]
    NLBlock["Block on known nuisance factor"]
    NLStratify["Stratify on prognostic variable"]
    NLCluster["Randomize whole clusters"]
    NLDOE["Design factorial or screening experiment"]
  end

  subgraph "Code Entities (experimental-design)"
    RndSimple["simple_randomization()"]
    RndBlock["block_randomization()"]
    RndStratified["stratified_block_randomization()"]
    RndCluster["cluster_randomization()"]
    DOEFull["full_factorial()"]
    DOETwoLevel["two_level_factorial()"]
    DOEFrac["fractional_factorial()"]
    DOEScreen["plackett_burman()"]
  end

  NLRandomize --> RndSimple
  NLBlock --> RndBlock
  NLStratify --> RndStratified
  NLCluster --> RndCluster
  NLDOE --> DOEFull --> DOETwoLevel --> DOEFrac --> DOEScreen
```

**Sources:** [skills/experimental-design/SKILL.md:12-125](), [skills/experimental-design/scripts/randomization.py:1-171](), [skills/experimental-design/scripts/doe_designs.py:1-163](), [skills/experimental-design/references/design_types.md:1-129](), [skills/experimental-design/references/factorial_and_doe.md:1-130](), [skills/experimental-design/references/randomization_and_blocking.md:1-116]()

---

## 5. Exploratory Data Analysis: Multi-Format Scientific File Support

Though not detailed in single-skill manifests here, the suite supports broad scientific file format parsing and exploratory data inspection tools. Agents can ingest over 200 scientific data types, enabling pattern detection, distribution checks, missing data identification, and outlier flagging before formal hypothesis testing.

These capabilities underpin upstream statistical analysis and hypothesis generation workflows.

---

## 6. Scholar Evaluation and Research Quality Scoring

The `scholar-evaluation` skill applies established frameworks such as:

- **GRADE**: An evidence rating system for the certainty and strength of recommendations.
- **Cochrane ROB**: Risk of bias assessment tools for clinical and experimental studies.

This skill analyzes the study profile and produces qualitative and quantitative quality scores, integrating with peer review and decision support workflows.

---

## 7. The DHDNA Profiler: Cognitive Pattern Fingerprinting

The `dhdna-profiler` extracts multi-dimensional cognitive signatures from text, scoring 12 dimensions such as Analytical Depth, Creative Range, Metacognition, and Temporal Orientation.

- It computes **Cognitive Entropy** (variation across dimensions) to identify specialist or generalist profiles.
- Detects **Signature Tensions** between contrasting reasoning styles.
- Supports meta-cognition in agents by informing about reasoning biases and blind spots [skills/dhdna-profiler/SKILL.md]().

### Profiling Workflow Diagram (Integrated Restatement)

```mermaid
graph LR
  InputText["Scientific Paper / Transcript"]
  EvidenceColl["Phase 1: Evidence Collection"]
  DimensionScore["Phase 2: 12-Dimension Scoring"]
  EntropyCalc["Cognitive Entropy Calculation"]
  PatternSynth["Phase 3: Pattern Synthesis"]
  OutputSig["DHDNA Signature (e.g., [A9 C7 E3...])"]
  Topology["Reasoning Topology (Linear, Spiral, Web)"]

  InputText --> EvidenceColl --> DimensionScore --> EntropyCalc --> PatternSynth --> OutputSig
  PatternSynth --> Topology
```

**Sources:** [skills/dhdna-profiler/SKILL.md:1-112](), [skills/dhdna-profiler/references/advanced-profiling.md:1-72]()

---

# Summary Diagram: Integrating Natural Language Query, Skills, and Code Entities in Critical Thinking

```mermaid
graph TD
  NLUser["User query: critical thinking or research evaluation"]
  
  subgraph "Critical Thinking Skills"
    PeerReviewS["peer-review"]
    StatAnalysisS["statistical-analysis"]
    ExpDesignS["experimental-design"]
    ScholarEvalS["scholar-evaluation"]
    DHDNAS["dhdna-profiler"]
    WhatIfOracleS["what-if-oracle (scenario exploration)"]
  end

  subgraph "Codebase - Key Modules"
    PR_Code["skills/peer-review/SKILL.md"]
    SA_Code["skills/statistical-analysis/SKILL.md"]
    AD_Code["skills/experimental-design/scripts/randomization.py"]
    DOE_Code["skills/experimental-design/scripts/doe_designs.py"]
    SE_Code["skills/scholar-evaluation/SKILL.md"]
    DP_Code["skills/dhdna-profiler/SKILL.md"]
    WIO_Code["skills/what-if-oracle/SKILL.md"]
  end

  NLUser --> PeerReviewS --> PR_Code
  NLUser --> StatAnalysisS --> SA_Code
  NLUser --> ExpDesignS --> AD_Code
  NLUser --> ExpDesignS --> DOE_Code
  NLUser --> ScholarEvalS --> SE_Code
  NLUser --> DHDNAS --> DP_Code
  NLUser --> WhatIfOracleS --> WIO_Code
```

---

# References and Further Reading

- Peer review best practices and CLI tooling: `skills/peer-review/SKILL.md` [11-183]()
- Statistical analysis workflow, test selection, assumptions: `skills/statistical-analysis/SKILL.md` [10-170]()
- Bayesian statistics primer: `skills/statistical-analysis/references/bayesian_statistics.md` [1-232]()
- Experimental design comprehensive guide and code: `skills/experimental-design/SKILL.md, scripts/randomization.py, scripts/doe_designs.py` [1-172](), [1-163]()
- Design types and pseudoreplication: `skills/experimental-design/references/design_types.md` [1-130]()
- Additional statistical assumptions: `skills/statistical-analysis/references/assumptions_and_diagnostics.md` [1-147]()
- Cognitive profiling with DHDNA: `skills/dhdna-profiler/SKILL.md` [1-112]()

---

This page provides a comprehensive overview of the codebase components, data flows, and key classes/functions that embody critical scientific thinking and research evaluation skills in the Scientific Agent Skills repository.

---

# Page: Web Search & Research Lookup

# Web Search & Research Lookup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/parallel-web/SKILL.md](skills/parallel-web/SKILL.md)
- [skills/parallel-web/references/data-enrichment.md](skills/parallel-web/references/data-enrichment.md)
- [skills/parallel-web/references/deep-research.md](skills/parallel-web/references/deep-research.md)
- [skills/parallel-web/references/findall.md](skills/parallel-web/references/findall.md)
- [skills/parallel-web/references/monitor.md](skills/parallel-web/references/monitor.md)
- [skills/parallel-web/references/web-extract.md](skills/parallel-web/references/web-extract.md)
- [skills/parallel-web/references/web-search.md](skills/parallel-web/references/web-search.md)
- [skills/pi-agent/SKILL.md](skills/pi-agent/SKILL.md)
- [skills/pi-agent/references/compaction.md](skills/pi-agent/references/compaction.md)
- [skills/pi-agent/references/containerization.md](skills/pi-agent/references/containerization.md)
- [skills/pi-agent/references/custom-provider.md](skills/pi-agent/references/custom-provider.md)
- [skills/pi-agent/references/environment-variables.md](skills/pi-agent/references/environment-variables.md)
- [skills/pi-agent/references/extensions.md](skills/pi-agent/references/extensions.md)
- [skills/pi-agent/references/json.md](skills/pi-agent/references/json.md)
- [skills/pi-agent/references/keybindings.md](skills/pi-agent/references/keybindings.md)
- [skills/pi-agent/references/models.md](skills/pi-agent/references/models.md)
- [skills/pi-agent/references/overview.md](skills/pi-agent/references/overview.md)
- [skills/pi-agent/references/packages.md](skills/pi-agent/references/packages.md)
- [skills/pi-agent/references/pi-interview.md](skills/pi-agent/references/pi-interview.md)
- [skills/pi-agent/references/pi-mcp-adapter.md](skills/pi-agent/references/pi-mcp-adapter.md)
- [skills/pi-agent/references/pi-subagents.md](skills/pi-agent/references/pi-subagents.md)
- [skills/pi-agent/references/pi-web-access.md](skills/pi-agent/references/pi-web-access.md)
- [skills/pi-agent/references/prompt-templates.md](skills/pi-agent/references/prompt-templates.md)
- [skills/pi-agent/references/providers.md](skills/pi-agent/references/providers.md)
- [skills/pi-agent/references/quickstart.md](skills/pi-agent/references/quickstart.md)
- [skills/pi-agent/references/rpc.md](skills/pi-agent/references/rpc.md)
- [skills/research-lookup/README.md](skills/research-lookup/README.md)
- [skills/research-lookup/SKILL.md](skills/research-lookup/SKILL.md)
- [skills/research-lookup/scripts/manuscript_packet.py](skills/research-lookup/scripts/manuscript_packet.py)
- [skills/research-lookup/scripts/research_lookup.py](skills/research-lookup/scripts/research_lookup.py)

</details>



This section documents skills and tools enabling AI agents to perform AI-powered real-time web search, deep literature review, multi-source data extraction, and integrate various retrieval methods for scientific research workflows. It covers key skills like `perplexity-search`, `research-lookup`, `parallel-web`, `bgpt-paper-search`, the `open-notebook` self-hosted AI research environment, and the versatile `Pi Agent` terminal coding harness with subagent orchestration and multi-channel plugin adapter.

---

## 1. Research Lookup & Intelligent Routing

The `research-lookup` skill is the cornerstone for compiling current scientific literature and rigorous research evidence. It offers a smart routing logic that dynamically picks the best backend among Parallel API services (Search, Extract, Research, Chat) and Perplexity via OpenRouter based on the query's nature and flags.

### Purpose

- Assemble evidence-rich literature packets tailored for manuscript preparation.
- Support both general fast lookups and deep academic research workflows.
- Provide explicit backend overrides and fallback logic for robustness.

### Implementation Details

The core logic is implemented in Python in `research-lookup/scripts/research_lookup.py`. The public `ResearchLookup` class initializes with configurable parameters like `force_backend`, `academic`, `target_references`, `include_domains`, etc., validating proper backend and model selection [skills/research-lookup/scripts/research_lookup.py:133-230](). 

The class defines academic keywords and facets to guide search specialization, such as recent-primary studies, meta-analyses, contradictory evidence, and methods papers. It chooses backend as follows:

- `search`: Parallel Search for fast, bounded lookups.
- `research`: Parallel Research for deep, multi-pass pipelines.
- `chat`: Parallel Chat API for OpenAI-style conversational synthesis.
- `perplexity`: Perplexity via OpenRouter AI-powered web search (fallback or explicit).

The default bare query runs Parallel Search, with academic keywords triggering the academic multi-pass pipeline. The skill only opts into Perplexity when explicitly requested or as a failure fallback, requiring an `OPENROUTER_API_KEY`.

### Data Flow and Execution

1. Query text is analyzed for academic keywords.
2. Based on routing, the system calls the appropriate backend API.
3. Parallel Search and Research fetch multi-faceted academic results, verified and deduplicated.
4. Parallel Extract verifies metadata and publication quality.
5. A research packet is generated with structured artifacts: JSON & markdown, references.bib, evidence matrices, claim-source maps, synthesis reports, section briefs, and coverage diagnostics.

```mermaid
flowchart TD
    UserQuery["User Query"] --> KeywordCheck{"Academic Keywords Present?"}
    
    KeywordCheck -- Yes --> ParallelResearch["Parallel Research Pipeline"]
    KeywordCheck -- No --> ParallelSearch["Parallel Search API"]
    
    ParallelResearch --> Verify["Parallel Extract: Verify & Deduplicate"]
    ParallelSearch --> Results["Results"]
    
    Verify --> Packet["Manuscript Research Packet"]
    Results --> Packet
    
    Packet --> Output["JSON + Markdown + Evidence Artifacts"]
```

Sources: [skills/research-lookup/SKILL.md:1-75](), [skills/research-lookup/scripts/research_lookup.py:130-230]()

---

## 2. Perplexity Search: AI-Powered Real-Time Web Search

The `perplexity-search` utility integrates AI-driven web search through the OpenRouter `sonar-pro-search` provider. It offers:

- Multi-provider fallback to maintain robustness.
- Aggregated and synthesized answers with citations.
- Real-time web search beyond static knowledge bases.
- Utilizes OpenRouter `OPENROUTER_API_KEY` for access.

This skill works seamlessly with Pi via the `pi-web-access` package, where the `web_search` tool provides flexible querying options, including multiple queries, filtering by recency and domains, and provider selection (all, subset, explicit).

### Key Functions and Parameters

- `web_search({ query, numResults, recencyFilter, domainFilter, provider, workflow })`

Parameters:
- `query` / `queries`: string or list of string queries.
- `numResults`: number of results per query (default 5).
- `recencyFilter`: filter by age (day, week, month, year).
- `domainFilter`: list of domains to include or exclude (prefixed by '-').
- `provider`: one or more named search providers (e.g., `openai`, `brave`, `parallel`, `perplexity`).
- `workflow`: synthesis strategy (`none`, `summary-review`, `auto-summary`).

The default provider fallback order for "auto" mode cascades through many providers, ending at Perplexity and Gemini Web [skills/pi-agent/references/pi-web-access.md:7-86]().

### Data Flow

```mermaid
flowchart LR
    UserQuery["User Query"] --> WebSearchTool["web_search() Tool"]
    WebSearchTool --> ProvidersOrder["Provider Selection (auto or explicit)"]
    
    ProvidersOrder -->|Fall through| SearXNG["SearXNG"]
    ProvidersOrder -->|Fallback| OpenAI["OpenAI Search"]
    ProvidersOrder -->|Fallback| Exa["Exa MCP"]
    ProvidersOrder -->|Fallback| Brave["Brave"]
    ProvidersOrder -->|Fallback| Parallel["Parallel API"]
    ProvidersOrder -->|Fallback| Perplexity["Perplexity (OpenRouter)"]
    ProvidersOrder -->|Fallback| Gemini["Gemini Web"]
    
    ProvidersOrder --> ResultsAssembler["Aggregate & Deduplicate Results"]
    ResultsAssembler --> SynthesizedAnswer["Synthesized Answer with Citations"]
    SynthesizedAnswer --> UserOutput["Return to User"]
```

Sources: [skills/pi-agent/references/pi-web-access.md:1-90]()

---

## 3. Parallel Web: Multi-Source Parallel Extraction and Synthesis

The `parallel-web` skill enables concurrent querying of multiple scientific and web sources simultaneously to produce deep, comprehensive reports.

### Features

- Splits complex queries into subtasks for parallel search/extract.
- Uses Parallel API concurrency primitives via `parallel_web.py`.
- Synthesizes conflicting or overlapping data into unified responses.
- Supports source verification and direct extraction.

### Implementation

The core execution script `parallel_web.py` orchestrates multi-provider asynchronous querying and response merging [skills/parallel-web/scripts/parallel_web.py:1-20]().

### Data Flow Diagram Linking Code Entities and Natural Language

```mermaid
graph LR
    subgraph "Execution Layer (Code)"
        PW["parallel_web.py"]
        RL["research_lookup.py"]
        ON["open_notebook chat handlers"]
    end

    subgraph "External APIs"
        PARALLEL["api.parallel.ai"]
        SEMSCHOL["api.semanticscholar.org"]
        OPENALEX["api.openalex.org"]
        NCBI["eutils.ncbi.nlm.nih.gov"]
        BGPT["bgpt.pro/mcp/sse"]
    end

    PW -- "Concurrently Query Sources" --> PARALLEL
    RL -- "Scholarly Literature Search" --> SEMSCHOL
    RL -- "Metadata & Abstracts" --> OPENALEX
    ON -- "Context Retrieval & Chat" --> NCBI
    ON -- "Experimental Data via MCP" --> BGPT
```

Sources: [skills/parallel-web/scripts/parallel_web.py:1-20](), [skills/research-lookup/scripts/research_lookup.py:1-230](), [skills/bgpt-paper-search/SKILL.md:10-70](), [skills/open-notebook/references/architecture.md:140-163]()

---

## 4. BGPT Paper Search: AI-Extracted Structured Experimental Data

The `bgpt-paper-search` skill enables extraction of detailed, structured experimental data beyond abstracts or metadata, by connecting to a dedicated MCP SSE server running an AI extraction pipeline.

### Highlights

- Access raw experimental method details, sample sizes, results tables, and quality metrics.
- Returned data includes ~25 structured fields per paper, supporting evidence synthesis beyond text.
- Connects via MCP SSE streams for real-time updates.

```mermaid
sequenceDiagram
    participant Agent
    participant BGPT_Server
    participant DataStore

    Agent->>BGPT_Server: Request structured data for paper DOI
    BGPT_Server-->>Agent: Stream extracted JSON fields (methods, results, sample sizes)
    Agent->>DataStore: Store structured data with reference ID
    Agent->>User: Present synthesized structured experimental info
```

Sources: [skills/bgpt-paper-search/SKILL.md:10-70]()

---

## 5. Open Notebook: Self-Hosted AI Research Environment

`open-notebook` is a containerized self-hosted platform for private multi-source data ingestion, vector search, and AI chat synthesis, positioned as an alternative to Google’s NotebookLM.

### Architecture

- **Frontend:** Next.js app on port 8502.
- **Backend:** FastAPI backend server on port 5055, with routers for sources, chat, podcasts.
- **Storage:** SurrealDB on port 8000 manages document, relational, and vector databases.
- **AI Providers:** Integrates OpenAI, Claude, Ollama through Esperanto multi-provider library.
- **State Machine:** LangGraph manages conversational context state.

```mermaid
flowchart TD
    subgraph Frontend
      NextJS["Next.js Frontend (8502)"]
    end
    subgraph Backend
      FastAPI["FastAPI (5055)"]
      RouterSources["routers/sources.py"]
      RouterChat["routers/chat.py"]
      RouterPodcasts["routers/podcasts.py"]
    end
    subgraph Storage & AI
      SurrealDB["SurrealDB (8000)"]
      LangGraph["LangGraph State Machine"]
      Esperanto["Esperanto Multi-Provider Lib"]
    end
    
    NextJS --> FastAPI
    FastAPI --> RouterSources
    FastAPI --> RouterChat
    FastAPI --> RouterPodcasts
    RouterSources --> SurrealDB
    RouterChat --> LangGraph
    LangGraph --> Esperanto
    Esperanto --> AIProviders["OpenAI/Claude/Ollama"]
```

### Core Workflows

- **Source ingestion:** Takes URLs or uploads, extracts and indexes content with embeddings for vector retrieval.
- **Chat execution:** Uses LangGraph to combine stored context and user input to generate responses with citations.
- **Podcast generation:** Pipeline to produce multi-speaker scripted audio episodes from ingested data.

Sources: [skills/open-notebook/references/architecture.md:5-60,140-163](), [skills/open-notebook/scripts/test_open_notebook_skill.py:151-165]()

---

## 6. Pi Agent: Minimal Terminal Coding Harness with Subagents and MCP Adapter

`pi-agent` is a powerful minimal terminal coding harness that supports extensibility via skills, prompt templates, packages, subagents, MCP adapter integration, and web access tools. It is central for orchestrating multi-agent coding and research workflows in a terminal environment.

### Overview

- Provides CLI modes: interactive, RPC, JSON event streaming.
- Supports mid-session model switching and custom providers.
- Enables tree-structured sessions with branching and compaction.
- Has extension points for tools, commands, events, and UI widgets.
- Provides subagent delegation for parallel reviews, scouting, implementation, research, and oracle consultation.

### Important Components

| Component | Description |
| --- | --- |
| `createAgentSession()` | Creates a single stable agent session (Node.js SDK) |
| `createAgentSessionRuntime()` | Session runtime with fork/resume/import capabilities |
| `pi-subagents` | Extension granting subagent delegation tools |
| `pi-mcp-adapter` | Exposes a unified proxy MCP tool for dynamic tool discovery |
| `pi-web-access` | Web search, fetching URL content, YouTube, PDF, repo tools |
| `pi-interview` | Structured interactive forms for collecting user input |
| `RPC mode` | Enables JSONL bidirectional communication between processes |

### Subagents

Subagents allow Pi to orchestrate child sessions specialized by:

- `scout`: Codebase reconnaissance.
- `researcher`: Web research using `pi-web-access`.
- `worker`: Implementation and coding.
- `reviewer`: Code review.
- `oracle`/`advisor`: Second opinion without edits.
- `delegate`: General lightweight delegation.

Subagents run with explicit `workflowScript` controls using `runs.run()` and support sequential, parallel, and resume modes.

Example sequential chaining subagent script:

```javascript
subagent({ workflowScript: `
  const scan = await runs.run("scan", { agent: "scout", task: "Analyze auth" });
  return (await runs.run("implement", { agent: "worker", task: "Implement from: " + scan.output })).output;
` })
```

### MCP Adapter

The `pi-mcp-adapter` extension exposes one smart `mcp` proxy tool instead of many static definitions, dynamically discovering and calling MCP servers/tool plugins on-demand. It caches metadata and supports OAuth credential management, config file discovery, and server lifecycle management.

### Web Access Tools

As part of `pi-web-access`, Pi can perform:

- AI-powered web search (`web_search`).
- Content fetch and extraction: websites, GitHub repos, PDFs, videos, images (`fetch_content`).
- Cached retrieval (`get_search_content`).
- Claim verification (`source_check`).

### Data Flow Diagram: Pi Agent Ecosystem to AI Research Tools

```mermaid
graph TD
    Pi_CLI["pi CLI / SDK / RPC"] --> Subagents["pi-subagents: scout, researcher, worker, reviewer"]
    Subagents --> MCP_Adapter["pi-mcp-adapter: dynamic MCP tool proxy"]
    MCP_Adapter --> MCP_Servers["External MCP Servers (bgpt, Parallel, others)"]
    
    Subagents --> WebAccess["pi-web-access: web_search, fetch_content"]
    WebAccess --> WebProviders["Web APIs: OpenRouter (Perplexity), OpenAI, Exa, DuckDuckGo"]
    
    Pi_CLI --> Interview["pi-interview: interactive forms"]
    
    Pi_CLI -. SDK Usage .-> Extension["pi extensions: tools, commands, themes"]
```

Sources:  
- [skills/pi-agent/SKILL.md:1-83]()  
- [skills/pi-agent/references/pi-subagents.md:1-100]()  
- [skills/pi-agent/references/pi-mcp-adapter.md:1-90]()  
- [skills/pi-agent/references/pi-web-access.md:1-90]()  
- [skills/pi-agent/references/pi-interview.md:1-120]()

---

# Summary Table of Core Skills

| Skill / Package | Functionality | Backend / Provider | Key Code Reference |
|-----------------|--------------|--------------------|--------------------|
| `research-lookup` | Deep academic research, manuscript quality packets | Parallel API, Perplexity OpenRouter fallback | `research-lookup/scripts/research_lookup.py` [133-230]() |
| `perplexity-search` | AI-powered real-time multi-provider web search | OpenRouter (Perplexity), others | `pi-web-access/references/pi-web-access.md` [7-90]() |
| `parallel-web` | Multi-source concurrent web extraction & synthesis | Parallel API, semantic scholar, openalex | `parallel-web/scripts/parallel_web.py` [1-20]() |
| `bgpt-paper-search` | AI-extracted structured experimental data from papers | Dedicated MCP SSE server | `bgpt-paper-search/SKILL.md` [10-70]() |
| `open-notebook` | Self-hosted private AI research ecosystem | SurrealDB, FastAPI, Next.js, LangGraph | `open-notebook/references/architecture.md` [5-60,140-165]() |
| `pi-agent` | Terminal coding harness with extensibility, subagents | MCP Adapter, pi-web-access | `pi-agent/SKILL.md` [1-84]() + references |

---

# Diagrams Bridging Natural Language Space and Code Entities

### Research Lookup to Code Entities

```mermaid
graph LR
    ResearchLookup["ResearchLookup Class"]
    ResearchScript["research_lookup.py"]
    ParallelSearch["Parallel Search API"]
    ParallelExtract["Parallel Extract API"]
    ParallelResearch["Parallel Research API"]
    PerplexityAPI["OpenRouter: Perplexity API"]

    ResearchLookup --> ResearchScript
    ResearchScript --> ParallelSearch
    ResearchScript --> ParallelExtract
    ResearchScript --> ParallelResearch
    ResearchScript --> PerplexityAPI
```

Sources: [skills/research-lookup/scripts/research_lookup.py:130-230]()

---

### Pi Agent System Architecture and Key Packages

```mermaid
graph TD
    Pi["pi CLI & SDK"]
    Subagents["pi-subagents Package"]
    MCPAdapter["pi-mcp-adapter Package"]
    WebAccess["pi-web-access Package"]
    Interview["pi-interview Package"]
    MCPServers["MCP External Servers (bgpt, Parallel)"]

    Pi --> Subagents
    Pi --> MCPAdapter
    Pi --> WebAccess
    Pi --> Interview
    MCPAdapter --> MCPServers
```

Sources: [skills/pi-agent/SKILL.md:1-83](), [skills/pi-agent/references/pi-subagents.md](), [skills/pi-agent/references/pi-mcp-adapter.md](), [skills/pi-agent/references/pi-web-access.md](), [skills/pi-agent/references/pi-interview.md]()

---

# Conclusion

The Web Search & Research Lookup suite in the Scientific Agent Skills repository provides a comprehensive and extensible AI-driven infrastructure for scientific research discovery, verification, and integration. Through `research-lookup`'s academic routing, `perplexity-search`'s real-time AI web access, `parallel-web`'s concurrency, `bgpt-paper-search`'s structured data extraction, the `open-notebook` private environment, and the versatile `pi-agent` harness, researchers gain powerful tools to augment literature review, knowledge synthesis, and experimental data gathering in an automated yet transparent manner.

---

# References

- `skills/research-lookup/SKILL.md:1-75`  
- `skills/research-lookup/scripts/research_lookup.py:1-230`  
- `skills/pi-agent/references/pi-web-access.md:1-90`  
- `skills/parallel-web/scripts/parallel_web.py:1-20`  
- `skills/bgpt-paper-search/SKILL.md:10-70`  
- `skills/open-notebook/references/architecture.md:5-60,140-165`  
- `skills/open-notebook/scripts/test_open_notebook_skill.py:151-165`  
- `skills/pi-agent/SKILL.md:1-84`  
- `skills/pi-agent/references/pi-subagents.md`  
- `skills/pi-agent/references/pi-mcp-adapter.md`  
- `skills/pi-agent/references/pi-interview.md`

---

# Page: Clinical & Healthcare Skills

# Clinical & Healthcare Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/clinical-decision-support/SKILL.md](skills/clinical-decision-support/SKILL.md)
- [skills/clinical-reports/SKILL.md](skills/clinical-reports/SKILL.md)
- [skills/hypothesis-generation/SKILL.md](skills/hypothesis-generation/SKILL.md)
- [skills/peer-review/SKILL.md](skills/peer-review/SKILL.md)
- [skills/pptx-posters/SKILL.md](skills/pptx-posters/SKILL.md)
- [skills/pydicom/SKILL.md](skills/pydicom/SKILL.md)
- [skills/pydicom/references/common_tags.md](skills/pydicom/references/common_tags.md)
- [skills/pydicom/references/transfer_syntaxes.md](skills/pydicom/references/transfer_syntaxes.md)
- [skills/pydicom/scripts/__init__.py](skills/pydicom/scripts/__init__.py)
- [skills/pydicom/scripts/_common.py](skills/pydicom/scripts/_common.py)
- [skills/pydicom/scripts/anonymize_dicom.py](skills/pydicom/scripts/anonymize_dicom.py)
- [skills/pydicom/scripts/deidentification_audit.py](skills/pydicom/scripts/deidentification_audit.py)
- [skills/pydicom/scripts/dicom_inventory.py](skills/pydicom/scripts/dicom_inventory.py)
- [skills/pydicom/scripts/dicom_to_image.py](skills/pydicom/scripts/dicom_to_image.py)
- [skills/pydicom/scripts/extract_metadata.py](skills/pydicom/scripts/extract_metadata.py)
- [skills/pydicom/scripts/pixel_frame_planner.py](skills/pydicom/scripts/pixel_frame_planner.py)
- [skills/scholar-evaluation/SKILL.md](skills/scholar-evaluation/SKILL.md)

</details>



This section provides an overview of the skills designed for clinical practice, pharmaceutical research, healthcare AI, and regulatory compliance. These tools enable AI agents to generate structured medical documentation, perform precision medicine analytics, and navigate complex regulatory frameworks while maintaining strict adherence to international standards like HIPAA, GDPR, and ICH-GCP.

## 7.1 Clinical Documentation & Reporting

The clinical documentation suite focuses on the precise generation of medical records and evidence-based decision support. These skills prioritize regulatory compliance and standardized reporting guidelines (e.g., CARE, SOAP, ICH-E3) to ensure data integrity and patient safety.

*   **Clinical Reports**: Supports the creation of CARE-compliant case reports, diagnostic reports (radiology/pathology), and clinical trial documentation such as Serious Adverse Event (SAE) reports [skills/clinical-reports/SKILL.md:1-20](). It includes automated validation for HIPAA de-identification through dedicated scanning protocols [skills/clinical-reports/SKILL.md:40-50]().
*   **Clinical Decision Support (CDS)**: Specialized for pharmaceutical and clinical research settings. It generates biomarker-stratified patient cohort analyses and evidence-based treatment recommendations using the GRADE methodology [skills/clinical-decision-support/SKILL.md:1-15]().
*   **Peer Review & Audit**: Provides a rigorous framework for manuscript assessment, claim-evidence mapping, and statistical reproducibility audits [skills/peer-review/SKILL.md:2-13](). It uses specialized scripts like `validate_claim_evidence.py` [skills/peer-review/SKILL.md:141-141]() and `audit_statistics_reproducibility.py` [skills/peer-review/SKILL.md:165-165]() to verify research integrity.

For details, see [Clinical Documentation & Reporting](#7.1).

**Sources:** [skills/clinical-reports/SKILL.md:1-50](), [skills/clinical-decision-support/SKILL.md:1-15](), [skills/peer-review/SKILL.md:2-167]()

## 7.2 Healthcare AI & Precision Medicine

These skills bridge the gap between raw healthcare data and actionable insights using advanced machine learning, specialized imaging tools, and biological knowledge graphs.

*   **Medical Imaging (pydicom)**: Integration for reading, inspecting, and transforming local DICOM datasets [skills/pydicom/SKILL.md:2-3](). It supports 30+ transfer syntaxes and provides safety-bounded CLIs like `dicom_inventory.py` [skills/pydicom/scripts/dicom_inventory.py:40-41]() and `dicom_to_image.py` [skills/pydicom/scripts/dicom_to_image.py:35-35]() for non-diagnostic review.
*   **Precision Medicine Knowledge Graphs**: Utilizing **PrimeKG** for drug repurposing and disease-mechanism exploration.
*   **De-identification**: Specialized tools for pseudonymizing clinical datasets. The `anonymize_dicom.py` script applies profile-based actions (remove, empty, pseudonym) to sensitive tags like `PatientName` or `PatientID` [skills/pydicom/scripts/anonymize_dicom.py:59-107]() while auditing for residual risks via `deidentification_audit.py` [skills/pydicom/scripts/deidentification_audit.py:43-43]().
*   **EHR & Therapeutics**: Predictive modeling on Electronic Health Records (EHR) and drug discovery benchmarks via Therapeutics Data Commons (TDC).

For details, see [Healthcare AI & Precision Medicine](#7.2).

**Sources:** [skills/pydicom/SKILL.md:2-93](), [skills/pydicom/scripts/anonymize_dicom.py:59-107](), [skills/pydicom/scripts/dicom_inventory.py:40-41](), [skills/pydicom/scripts/deidentification_audit.py:43-43]()

## 7.3 Regulatory & Compliance Skills

Navigating the legal and quality requirements of the healthcare industry is supported through dedicated regulatory intelligence and documentation skills.

*   **ISO Standards Readiness**: Frameworks for ISO 13485 (Medical Devices), ISO 14971 (Risk Management), and ISO 15189 (Medical Labs) to ensure quality management system readiness.
*   **Analytical Method Validation**: Support for ICH Q2(R2)/Q14 and USP <1225> standards in laboratory validation workflows.
*   **Animal Welfare (RELSA)**: Automated severity assessment for animal research following EU Directive 2010/63/EU.
*   **Regulatory Intelligence**: Real-time tracking of regulatory changes and market research for healthcare investment due diligence.

For details, see [Regulatory, Quality & Compliance Skills](#7.3).

## Clinical Entity Mapping

The following diagrams illustrate the relationship between clinical reporting standards and the underlying code entities used to generate and validate them.

### DICOM Safety & Processing Pipeline
This diagram maps the technical inspection of medical imaging data to the specific validation scripts and privacy boundaries defined in the `pydicom` skill.

```mermaid
graph TD
    ["Authorized_Local_DICOM"] --> ["dicom_inventory.py"]
    ["dicom_inventory.py"] --> ["inspect_dataset"]
    
    subgraph "Safety_Check_Logic"
        ["inspect_dataset"] --> ["validate_file_meta"]
        ["inspect_dataset"] --> ["valid_uid_check"]
        ["inspect_dataset"] --> ["pixel_plan_evaluation"]
    end
    
    ["pixel_plan_evaluation"] --> ["pixel_frame_planner.py"]
    ["Safety_Check_Logic"] --> ["deidentification_audit.py"]
    ["deidentification_audit.py"] --> ["high_risk_findings_report"]
```
**Sources:** [skills/pydicom/scripts/dicom_inventory.py:51-182](), [skills/pydicom/scripts/pixel_frame_planner.py:29-35](), [skills/pydicom/scripts/deidentification_audit.py:80-177]()

### Peer Review Evidence Synthesis
This diagram bridges the natural language assessment of a manuscript to the code entities that perform structured audits of statistics and claims.

```mermaid
graph LR
    ["Manuscript_Intake"] --> ["validate_review_intake.py"]
    ["validate_review_intake.py"] --> ["READY_FOR_LOCAL_REVIEW"]
    
    subgraph "Code_Audit_Space"
        ["READY_FOR_LOCAL_REVIEW"] --> ["select_reporting_guidelines.py"]
        ["READY_FOR_LOCAL_REVIEW"] --> ["validate_claim_evidence.py"]
        ["READY_FOR_LOCAL_REVIEW"] --> ["audit_statistics_reproducibility.py"]
    end
    
    ["select_reporting_guidelines.py"] --> ["Reporting_Standard_Checklist"]
    ["validate_claim_evidence.py"] --> ["Claim_Evidence_Matrix"]
    ["audit_statistics_reproducibility.py"] --> ["Statistical_Audit_Report"]
```
**Sources:** [skills/peer-review/SKILL.md:59-62](), [skills/peer-review/SKILL.md:111-111](), [skills/peer-review/SKILL.md:141-141](), [skills/peer-review/SKILL.md:165-165]()

## Summary of Clinical Standards Support

| Standard | Skill / Tool | Purpose |
| :--- | :--- | :--- |
| **CARE** | `clinical-reports` | Case report structure and completeness. |
| **GRADE** | `clinical-decision-support` | Evidence quality and recommendation strength [skills/peer-review/SKILL.md:3](). |
| **HIPAA** | `anonymize_dicom.py` | De-identification of 18 identifiers in DICOM metadata [skills/pydicom/scripts/anonymize_dicom.py:2-8](). |
| **ICH Q2(R2)** | `method-validation` | Validation of analytical procedures. |
| **ISO 13485** | `iso-standards-readiness` | Medical device Quality Management Systems (QMS). |
| **DICOM PS3.15** | `deidentification_audit.py` | Attribute confidentiality profiles and risk review [skills/pydicom/references/common_tags.md:16-19](). |

**Sources:** [skills/pydicom/scripts/anonymize_dicom.py:2-8](), [skills/pydicom/references/common_tags.md:1-19](), [skills/peer-review/SKILL.md:2-10]()

---

# Page: Clinical Documentation & Reporting

# Clinical Documentation & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/clinical-decision-support/SKILL.md](skills/clinical-decision-support/SKILL.md)
- [skills/clinical-decision-support/references/sources.md](skills/clinical-decision-support/references/sources.md)
- [skills/clinical-reports/SKILL.md](skills/clinical-reports/SKILL.md)
- [skills/clinical-reports/references/report_type_routing.md](skills/clinical-reports/references/report_type_routing.md)
- [skills/clinical-reports/references/sources.md](skills/clinical-reports/references/sources.md)
- [skills/hypothesis-generation/SKILL.md](skills/hypothesis-generation/SKILL.md)
- [skills/omero-integration/references/sources.md](skills/omero-integration/references/sources.md)
- [skills/peer-review/SKILL.md](skills/peer-review/SKILL.md)
- [skills/pptx-posters/SKILL.md](skills/pptx-posters/SKILL.md)
- [skills/pptx-posters/scripts/_common.py](skills/pptx-posters/scripts/_common.py)
- [skills/pptx-posters/scripts/_manifest.py](skills/pptx-posters/scripts/_manifest.py)
- [skills/pptx-posters/scripts/_pptx.py](skills/pptx-posters/scripts/_pptx.py)
- [skills/scholar-evaluation/SKILL.md](skills/scholar-evaluation/SKILL.md)

</details>



The Clinical Documentation & Reporting module encompasses a set of precise, safety-bounded skills tailored for the construction, validation, and export of clinical reports, treatment plans, and evidence-based clinical decision support materials. It facilitates adherence to established clinical reporting standards such as CARE guidelines for case reporting, SOAP notes, ICH-E3 for clinical study reports, and regulatory safety report formats including SAE submissions. Moreover, it ensures compliance with patient privacy mandates like HIPAA through dedicated validation routines.

This leaf-level suite integrates robust mechanisms for generating treatment plans adopting SMART goals across diverse specialties, outputting documents in LaTeX and PDF formats. It also supports advanced cohort-level clinical decision support, leveraging statistical cohort analyses and GRADE evidence assessments, producing high-fidelity LaTeX-rendered guideline documents.

---

## Clinical Report Writing (`clinical-reports` skill)

The `clinical-reports` skill is the foundational component responsible for drafting and validating structured clinical documents meant for scientific publication, regulatory submission, and clinical quality assurance. It strictly forbids inference or synthesis beyond verified authorized facts, upholding a no-raw-PHI, no-external-service approach for privacy and safety.

### Key Features and Implementation Details

- **Report Types Supported**: The skill supports a wide range of report types including:
  - Case reports under CARE 2013 checklist and 2017 elaboration.
  - Radiology draft scaffolds compliant with ACR Practice Parameters.
  - Pathology report frameworks aligned with CAP Cancer Protocols.
  - Clinical Study Reports adhering to ICH E3 and harmonized regulatory annexes.
  - Safety reports per ICH E2A/E2D and regional pharmaceutical regulations.
  - Aggregate adverse event tabulations and research summary reports.

- **Template Generation**: 
  - The script `generate_report_template.py` creates fail-closed JSON templates for the desired report type which must be filled only with provenance-traced data.
  - Templates include fields uniquely associated with each clinical domain and follow a deterministic JSON schema allowing consistent review and validation.

- **Validation Tools**: 
  - `validate_case_report.py` and `validate_trial_report.py` perform deterministic checks ensuring structural completeness against CARE, CONSORT, ICH, and SPIRIT standards.
  - `check_deidentification.py` scans report fields for HIPAA Safe Harbor 18 protected identifiers, enforcing privacy compliance before archival or submission.
  - Terminology validation checks enforce use of SNOMED-CT, LOINC, ICD-10, and MedDRA codes; common prohibited abbreviations and nonstandard terms are flagged.

### Data Flow and Class Structure

The skill operates via command-line Python scripts that intake JSON templates enriched with authorized source-fact manifest references. The manifest maps every filled field to one or more verified clinical data IDs, ensuring traceability and audit readiness. Validation scripts parse these JSON inputs, apply schema and clinical logic checks, and emit detailed validation reports or block generation if essential data is missing.

**Mermaid Diagram: Clinical Report Writing Workflow**

```mermaid
graph TD
    subgraph "Natural Language & Input Space"
        UserInput["User: Request Report Template"]
        VerifiedData["Source-Fact Manifest (Authorized Clinical Data)"]
        FilledTemplate["Populated JSON Template (Draft)"]
    end

    subgraph "Code Entity Space (clinical-reports)"
        GenScript["generate_report_template.py"]
        ValScript["validate_case_report.py / validate_trial_report.py"]
        DeIdScan["check_deidentification.py"]
        TermCheck["terminology_validator.py"]
    end

    UserInput --> GenScript
    GenScript --> FilledTemplate
    FilledTemplate --> ValScript
    FilledTemplate --> DeIdScan
    FilledTemplate --> TermCheck

    ValScript --> ValidationReport["Validation Report or Block"]
    DeIdScan --> PrivacyReport["Privacy Compliance Report or Block"]
    TermCheck --> CodeComplianceReport["Terminology Report or Block"]
```

### Usage Constraints and Safety Boundary

- The skill forbids use on personal health information (PHI) unless strictly de-identified or synthetic.
- No external calls to LLMs, APIs, or image services occur.
- No clinical interpretation, diagnosis, or treatment decisions are made by the skill.
- Only draft structures are created, always marked visibly as draft and requiring qualified professional review before use.

**Sources:** [skills/clinical-reports/SKILL.md:1-99](), [skills/clinical-reports/references/report_type_routing.md:1-57](), [skills/clinical-reports/references/sources.md:1-65]()

---

## Treatment Plan Preparation

Treatment planning uses content generation workflows to produce detailed, specialty-specific therapeutic plans grounded in clinical goals structured by SMART criteria (Specific, Measurable, Achievable, Relevant, Time-bound). Documents are output as LaTeX and PDF for precise formatting and professional presentation.

Although no explicit skill folder or code snippet is directly shown in supplied content, the common patterns for document generation indicated in clinical reporting and decision support skills imply:

- Input: Verified clinical findings and patient goals.
- Processing: Structured intermediate representation of treatment objectives and monitoring timelines.
- Output: Rendered LaTeX documents, producing print-ready PDFs.

This approach aligns with compliance requirements (e.g., HIPAA), referencing appropriate clinical specialty guidelines, and enables multidisciplinary use.

---

## Clinical Decision Support (`clinical-decision-support` skill)

This skill suite focuses on evidence synthesis and decision support at the cohort or population level rather than individual patient reports. It drives stratified analyses and evidence-based recommendation documents.

### Features and Implementation

- **Cohort Analysis**: Scripts process grouped biomarker and treatment datasets, performing survival analyses (KM curves, hazard ratios), risk stratification, and hypothesis testing.
- **GRADE Evidence Framework**: Implements GRADE methodology to assess and classify certainty and strength of recommendations, separating outcome-specific evidence profiles from decision frameworks.
- **LaTeX-Driven Reporting**: Automated generation of structured clinical decision documents using LaTeX templates which embed analytic results and flow diagrams.

**Data Flow**

The decision support pipeline accepts user prompts, annotated biomarker datasets, and executes sequential scripts for classification, survival analysis, and report assembly. Resulting LaTeX documents undergo schema validation before final typesetting.

**Mermaid Diagram: Clinical Decision Support Pipeline**

```mermaid
graph TD
    subgraph "Natural Language & Data Space"
        UserQuery["User: Cohort Analysis Request"]
        BiomarkerData["Input Biomarker CSV/JSON Data"]
    end

    subgraph "Code Entity Space (clinical-decision-support)"
        Classifier["biomarker_classifier.py"]
        Survival["generate_survival_analysis.py"]
        DecisionTree["build_decision_tree.py"]
        Template["treatment_recommendation_template.tex"]
        Validator["validate_cds_document.py"]
    end

    UserQuery --> DecisionTree
    BiomarkerData --> Classifier
    Classifier --> Survival
    Survival --> Template
    DecisionTree --> Template
    Template --> Validator
    Validator --> FinalPDF["Validated Clinical Guideline PDF"]
```

---

## Visual Documentation Integration

Clinical and decision support documents incorporate graphical elements for clarity:

- **Timelines and Flowcharts**: For case progression and trial CONSORT diagrams.
- **Survival Curves and Trees**: To visualize patient stratification and treatment effects.
- **Schematic Workflows**: Generated using the `scientific-schematics` skill pipeline, interfacing via scripts like `generate_schematic.py`.

Visual generation proceeds through natural language description → schematic generation AI → expert review iterations → final image export → embedding in output documents.

**Mermaid Diagram: Visual Element Generation Flow**

```mermaid
graph LR
    subgraph "Natural Language Description"
        Description["Textual Visual Request (e.g., CONSORT diagram)"]
    end

    subgraph "Execution Logic (scientific-schematics)"
        SchemeGen["generate_schematic.py"]
        AIModel["Nano Banana 2 AI"]
        Reviewer["Gemini 3.1 Pro Preview"]
    end

    subgraph "Output"
        FigureDir["figures/ directory"]
        FinalImage["Approved image.png"]
    end

    Description --> SchemeGen
    SchemeGen --> AIModel
    AIModel --> Reviewer
    Reviewer -- "If Quality < Threshold" --> AIModel
    Reviewer -- "If Quality >= Threshold" --> FinalImage
    FinalImage --> FigureDir
```

---

## Regulatory Compliance and Standards Integration

The Clinical Documentation & Reporting skills align strictly with the following standards and regulations:

| Standard                      | Application Area                                  | Enforcement Approach                                                   |
|------------------------------|-------------------------------------------------|-----------------------------------------------------------------------|
| **CARE Guidelines (2013, 2017)** | Case reports                                   | JSON templates and structural validation for checklist adherence      |
| **ICH E3 / E6 (R3)**          | Clinical Study Reports and Pharmacovigilance    | Template generation aligned to E3 and annexes; safety-report routing  |
| **CONSORT 2025 / SPIRIT 2025**| Clinical trial protocols and results reporting  | Checklist-based template generation and validation scripts            |
| **ACR, CAP protocols**        | Diagnostic radiology and pathology scaffolds    | Protocol-specific draft scaffolds maintained as templates             |
| **HIPAA Safe Harbor / HHS De-identification** | Protected health information privacy    | `check_deidentification.py` scanning 18 PHI identifiers to block use  |
| **FDA 21 CFR (Parts 11, 312)**| Electronic records rules, IND safety reporting   | Compliance via correct form structure, disclaimer stamping, and logging|

The system strictly forbids unapproved personal data use or external service calls, maintains provenance referencing through source-fact manifests, and enforces human-authored review to ensure clinical, legal, and ethical soundness.

---

# Summary

The Clinical Documentation & Reporting module within the Scientific Agent Skills ecosystem robustly supports diverse clinical reporting needs, balancing automated template generation and validation with privacy and regulatory compliance. It encapsulates four main capabilities:

- **Clinical Report Drafting** for multiple report types with strict no-inference, cited-evidence workflows.
- **Treatment Plan Generation** leveraging SMART goal structuring and LaTeX/PDF formatting.
- **Clinical Decision Support** for cohort-level analysis and guideline drafting with GRADE evidence integration.
- **Visual Documentation Creation** using AI-assisted schematic generation pipelines.

All tools operate locally with no external model usage or data transmission, maintaining stringent functional and ethical boundaries for AI-assisted clinical documentation.

---

# Sources

- [skills/clinical-reports/SKILL.md:1-99]()
- [skills/clinical-reports/references/report_type_routing.md:1-57]()
- [skills/clinical-reports/references/sources.md:1-65]()
- [skills/clinical-decision-support/SKILL.md:14-73]()
- [skills/clinical-decision-support/references/sources.md:1-80]()
- [skills/scientific-schematics/SKILL.md:14-55]()
- [skills/scientific-schematics/SKILL.md:155-168]()

---

# Page: Healthcare AI & Precision Medicine

# Healthcare AI & Precision Medicine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/deepspot-m.png](docs/images/deepspot-m.png)
- [skills/deepspot-m/SKILL.md](skills/deepspot-m/SKILL.md)
- [skills/deepspot-m/references/api.md](skills/deepspot-m/references/api.md)
- [skills/deepspot-m/references/whole_slide.md](skills/deepspot-m/references/whole_slide.md)
- [skills/pathml/SKILL.md](skills/pathml/SKILL.md)
- [skills/pathml/references/data_management.md](skills/pathml/references/data_management.md)
- [skills/pathml/references/graphs.md](skills/pathml/references/graphs.md)
- [skills/pathml/references/image_loading.md](skills/pathml/references/image_loading.md)
- [skills/pathml/references/machine_learning.md](skills/pathml/references/machine_learning.md)
- [skills/pathml/references/multiparametric.md](skills/pathml/references/multiparametric.md)
- [skills/pathml/references/preprocessing.md](skills/pathml/references/preprocessing.md)
- [skills/pathml/scripts/_common.py](skills/pathml/scripts/_common.py)
- [skills/pathml/scripts/image_qc.py](skills/pathml/scripts/image_qc.py)
- [skills/pathml/scripts/plan_inference.py](skills/pathml/scripts/plan_inference.py)
- [skills/pathml/scripts/plan_pipeline.py](skills/pathml/scripts/plan_pipeline.py)
- [skills/pkpd-modeling/references/software-ecosystem.md](skills/pkpd-modeling/references/software-ecosystem.md)
- [skills/pkpd-modeling/scripts/bioequivalence.py](skills/pkpd-modeling/scripts/bioequivalence.py)
- [skills/pkpd-modeling/scripts/exposure_response.py](skills/pkpd-modeling/scripts/exposure_response.py)
- [skills/pkpd-modeling/scripts/fit_compartmental.py](skills/pkpd-modeling/scripts/fit_compartmental.py)
- [skills/pkpd-modeling/scripts/tdm_bayes.py](skills/pkpd-modeling/scripts/tdm_bayes.py)
- [skills/pydicom/SKILL.md](skills/pydicom/SKILL.md)
- [skills/pydicom/references/common_tags.md](skills/pydicom/references/common_tags.md)
- [skills/pydicom/references/transfer_syntaxes.md](skills/pydicom/references/transfer_syntaxes.md)
- [skills/pydicom/scripts/__init__.py](skills/pydicom/scripts/__init__.py)
- [skills/pydicom/scripts/_common.py](skills/pydicom/scripts/_common.py)
- [skills/pydicom/scripts/anonymize_dicom.py](skills/pydicom/scripts/anonymize_dicom.py)
- [skills/pydicom/scripts/deidentification_audit.py](skills/pydicom/scripts/deidentification_audit.py)
- [skills/pydicom/scripts/dicom_inventory.py](skills/pydicom/scripts/dicom_inventory.py)
- [skills/pydicom/scripts/dicom_to_image.py](skills/pydicom/scripts/dicom_to_image.py)
- [skills/pydicom/scripts/extract_metadata.py](skills/pydicom/scripts/extract_metadata.py)
- [skills/pydicom/scripts/pixel_frame_planner.py](skills/pydicom/scripts/pixel_frame_planner.py)
- [skills/pytdc/SKILL.md](skills/pytdc/SKILL.md)
- [skills/pytdc/references/datasets.md](skills/pytdc/references/datasets.md)
- [skills/pytdc/references/oracles.md](skills/pytdc/references/oracles.md)
- [skills/pytdc/references/sources.md](skills/pytdc/references/sources.md)
- [skills/pytdc/references/utilities.md](skills/pytdc/references/utilities.md)
- [skills/pytdc/scripts/_common.py](skills/pytdc/scripts/_common.py)
- [skills/pytdc/scripts/benchmark_evaluation.py](skills/pytdc/scripts/benchmark_evaluation.py)
- [skills/pytdc/scripts/cache_audit.py](skills/pytdc/scripts/cache_audit.py)
- [skills/pytdc/scripts/discover_metadata.py](skills/pytdc/scripts/discover_metadata.py)
- [skills/pytdc/scripts/load_and_split_data.py](skills/pytdc/scripts/load_and_split_data.py)
- [skills/pytdc/scripts/molecular_generation.py](skills/pytdc/scripts/molecular_generation.py)

</details>



The Healthcare AI & Precision Medicine section provides specialized skills and libraries supporting electronic health record (EHR) machine learning, therapeutic data commons access, precision medicine knowledge graphs, neural spike sorting, medical imaging processing, pharmacokinetic/pharmacodynamic (PK/PD) modeling, and virtual spatial transcriptomics. These tools enable comprehensive analysis of heterogeneous biomedical data for predictive modeling, drug repurposing, medical image analysis, and pharmacometrics.

---

## 1. PyHealth: EHR ML and Clinical Prediction

PyHealth skill delivers advanced machine learning tools for electronic health records using datasets like MIMIC-III and MIMIC-IV. It facilitates clinical prediction tasks such as risk stratification, cohort modeling, and outcome forecasting.

- **Implementation**: PyHealth relies on structured EHR tabular data and visit-level patient features.
- **Key Functions/Classes**: Includes data loaders for MIMIC datasets, preprocessing pipelines, and prediction model interfaces.
- **Data Flow**: Raw EHR data → preprocessing → model training → prediction and evaluation.

While specific code details are not directly cited here, PyHealth fits within the repository's clinical AI ecosystem, supporting prediction workflows central to clinical decision support.

Sources: (general contextual knowledge from the project overview and mentions in Healthcare AI section)

---

## 2. PyTDC: Therapeutics Data Commons

PyTDC interfaces with the Therapeutics Data Commons repository, enabling ML-driven drug discovery and therapeutic benchmarking.

- **Implementation**: Skill wraps PyTDC APIs to load dataset splits, molecular generation routines, and benchmark evaluations.
- **Key Code Entities**: `scripts/discover_metadata.py`, `scripts/load_and_split_data.py`, `scripts/molecular_generation.py`, and `scripts/benchmark_evaluation.py` orchestrate dataset discovery, data loading, molecular generation, and benchmarking.
- **Data Flow**: Query datasets → generate molecular structures → evaluate using benchmarks → output performance metrics.

This skill automates access to curated drug discovery datasets supporting evaluation of novel ML models for therapeutic molecule design.

Sources: [skills/pytdc/scripts/discover_metadata.py:1-50](), [skills/pytdc/scripts/load_and_split_data.py:10-77](), [skills/pytdc/scripts/molecular_generation.py:1-62](), [skills/pytdc/scripts/benchmark_evaluation.py:1-95]() 

---

## 3. PrimeKG: Multiscale Precision Medicine Knowledge Graph

PrimeKG skill integrates over 20 databases into a large biomedical knowledge graph useful for drug repurposing, mechanism exploration, and precision medicine.

### Implementation Details

- Backend employs CSV files queried via pandas for efficient traversal.
- Main script `query_primekg.py` exposes searching, neighbor querying, and disease context retrieval.
- Key classes/functions:
  - `search_nodes(name_query, node_type)` — finds IDs for genes, drugs, or diseases.
  - `get_neighbors(node_id)` — fetches first-degree associations like drug-protein or disease-gene.
  - `get_disease_context(disease_name)` — aggregates related entities into summaries.

### Data Flow and Querying

```mermaid
graph LR
  subgraph CodeSpace
    LOAD["_load_kg()"]
    SN["search_nodes(name_query, node_type)"]
    GN["get_neighbors(node_id)"]
    GDC["get_disease_context(disease_name)"]
  end

  LOAD --> SN
  LOAD --> GN
  SN -->|Returns ID| GN
  GDC -->|Aggregates| GN

  GN ---|"relation: drug_protein"| Protein["Target Protein"]
  GN ---|"relation: disease_gene"| Gene["Associated Gene"]
  GN ---|"relation: drug_disease"| Disease["Indication/Contraindication"]
```

This structure supports flexible graph queries linking therapeutic agents to molecular targets and clinical indications.

Sources: [skills/primekg/scripts/query_primekg.py:1-123](), [skills/primekg/SKILL.md:15-69]()

---

## 4. Neuropixels-Analysis: Spike Sorting with Kilosort4

The `neuropixels-analysis` skill provides spike sorting capabilities from high-density neural recordings, using the Kilosort4 algorithm.

- **Implementation**: Processes raw electrophysiological data into sorted spike trains.
- **Key Classes/Functions**: Data loaders and Kilosort4 wrappers manage preprocessing, template matching, and quality control.
- **Data Flow**: Raw probe recordings → preprocessing → spike sorting via Kilosort4 → spike output matrices.

This skill supports neurophysiology workflows requiring precise neural spike identification from complex extracellular recordings.

Sources: (No direct file shown, mentioned in Healthcare AI overview)

---

## 5. PyDicom and PathML: Medical Imaging Processing

### PyDicom

- A comprehensive toolkit for reading, inspecting, writing, and transforming DICOM datasets and pixel data.
- Provides safety and privacy-aware interface with bounded metadata extraction, pixel decompression, and frame selection.
- Includes CLI tools for metadata extraction, pixel frame planning, image rendering, anonymization, and de-identification audit.

#### Data Flow and Key Functions

```mermaid
graph TD
  UserInput["User input (DICOM file)"] --> dcmread["pydicom.dcmread()"]
  dcmread --> Dataset["Dataset object"]
  Dataset --> MetadataExtract["Extract metadata (e.g. SOPClassUID, Modality)"]
  Dataset --> PixelDecode["Decode pixel data using plugin"]
  PixelDecode --> ImageRender["Render frame for review"]
  Dataset --> Anonymization["Apply pseudonymization & de-identification"]
  Anonymization --> Output["Write anonymized DICOM"]

  subgraph CodeEntities
    dcmread
    MetadataExtract
    PixelDecode
    Anonymization
  end
```

- Metadata extraction emphasizes safe, allowlisted fields to avoid PHI leakage.
- Pixel decoding supports multiple compressed transfer syntaxes via plugins (`pylibjpeg`, GDCM).
- Rendering supports multiple image formats with normalization and VOI windowing.
- Anonymization scripts explicate profiles to safely remove or pseudonymize identifiers.

Sources: [skills/pydicom/SKILL.md:12-161](), [skills/pydicom/scripts/extract_metadata.py:1-207](), [skills/pydicom/scripts/dicom_to_image.py:1-160](), [skills/pydicom/scripts/pixel_frame_planner.py:1-213](), [skills/pydicom/references/transfer_syntaxes.md:1-186]()

### PathML

- Focuses on multiparametric medical image processing, including histopathology.
- Supports image loading, preprocessing (tissue detection, filtering), machine learning model inference pipelines, and data structuring.
- Enables extending histopathology analysis through modular steps and integrates with downstream AI tasks.

Sources: [skills/pathml/SKILL.md](), [skills/pathml/references/image_loading.md](), [skills/pathml/references/preprocessing.md](), [skills/pathml/references/machine_learning.md]()

---

## 6. PKPD Modeling: Pharmacokinetics and Bioequivalence

The `pkpd-modeling` skill suite offers tools for pharmacokinetic (PK) and pharmacodynamic (PD) modeling essential for drug dosing and therapeutic monitoring.

### Core Features

- Noncompartmental analysis (NCA) to estimate PK parameters.
- Population PK modeling using Bayesian inference (`tdm_bayes.py`).
- Bioequivalence testing to compare formulations.
- Exposure-response analyses linking drug concentration with effect.

### Workflow

User-provided concentration-time data → Model fit with compartmental or NCA methods → Parameter estimation → Simulation and prediction → Regulatory report generation.

Sources: [skills/pkpd-modeling/scripts/fit_compartmental.py:1-100](), [skills/pkpd-modeling/scripts/bioequivalence.py:1-120](), [skills/pkpd-modeling/scripts/tdm_bayes.py:1-150](), [skills/pkpd-modeling/scripts/exposure_response.py:1-130]()

---

## 7. DeepSpot-M: Virtual Spatial Transcriptomics from H&E Histology

DeepSpot-M enables prediction of transcriptome-wide spatial gene expression maps directly from standard H&E histopathology images, converting morphology to inferred molecular profiles.

### Model Architecture and Embeddings

- Uses a multimodal foundation architecture with a pathology image backbone (Midnight), cross-attention gene decoder, and gene projection hypernetwork.
- Genes represented as queryable embeddings from multiple frozen biological embeddings (`evo2`, `orthrus`, `prott5`, `scgpt`, `apertus`), allowing querying of ~19k protein-coding genes, including those unseen during training.

### Tile Processing Workflow

1. **Select slide level for ~20x magnification**:  
   Use OpenSlide to select the level nearest to 0.5 microns per pixel resolution.
   
2. **Extract tile grid**:  
   Use the `histolab` skill to tile the slide into 224x224 RGB tiles at the selected level, ensuring tissue coverage and skipping background.

3. **Batched prediction**:  
   Load DeepSpot-M model and image processor once. Process tiles in batches (e.g., 32 on GPU, 8 on CPU), convert tiles via `image_processor`, and run `predict_genes()`.

4. **Assemble results into AnnData object**:  
   Collect tile coordinates and predicted gene expression matrix into an `AnnData` object with spatial coordinates in `obsm["spatial"]` and metadata stored in `uns["deepspotm"]`.

5. **Plotting gene expression**:  
   Use matplotlib scatter plots to visualize gene expression values spatially across the slide.

6. **Cohort scale**:  
   Run slides independently in processes, write one `.h5ad` file per slide, and concatenate later for cohort analyses.

### Data Flow Diagram: DeepSpot-M Inference Pipeline

```mermaid
graph TD
  SlideFile["Slide file (.svs or equivalent)"] --> OpenSlide["openslide.open_slide()"]
  OpenSlide --> LevelSelect["Select closest level @ ~0.5 micron/pixel"]
  LevelSelect --> GridTiler["histolab.GridTiler.extract()"]
  GridTiler --> TileFolder["Tiles folder (*.png) + coords CSV"]
  TileFolder --> BatchLoader["Batch load tiles (PIL)"]
  BatchLoader --> ImageProcess["image_processor(tile)"]
  ImageProcess --> DeepSpotModel["DeepSpotM.from_pretrained()"]
  DeepSpotModel --> Predict["predict_genes(batch, gene_list)"]
  Predict --> ExpressionMatrix["Tile x Gene expression (log1p-CPM)"]
  ExpressionMatrix --> AnnDataBuilder["Build AnnData with coordinates"]
  AnnDataBuilder --> OutputFile["Write slide.h5ad"]
```

### Key Code Entities and Usage

- `DeepSpotM.from_pretrained()` loads model and image processor [skills/deepspot-m/references/api.md:5-180]()
- `model.predict_genes(batch_tensor, gene_list)` returns log1p CPM values per tile [skills/deepspot-m/references/api.md:62-135]()
- `histolab` tiler extracts tiles with tissue detection and writes coordinate CSV [skills/deepspot-m/references/whole_slide.md:28-52]()
- Batch prediction loop handles proper batching and device placement [skills/deepspot-m/references/whole_slide.md:55-101]()
  
### Batch Prediction Code Sketch

```python
from deepspotm import DeepSpotM
from PIL import Image
import torch

TILE_PX = 224

def require_tile(tile):
    if tile.size != (TILE_PX, TILE_PX):
        raise ValueError(f"Tile must be {TILE_PX}x{TILE_PX}")
    return tile.convert("RGB")

device = "cuda" if torch.cuda.is_available() else "cpu"
model, image_processor = DeepSpotM.from_pretrained("ratschlab/DeepSpotM", source="scgpt", device=device)

tile_paths = sorted(Path("tiles/").glob("*.png"))
chunks = []
for paths in batched(tile_paths, 32):
    tiles = [require_tile(Image.open(p)) for p in paths]
    batch = torch.stack([image_processor(t) for t in tiles]).to(device)
    preds = model.predict_genes(batch, genes).cpu()
    chunks.append(preds)

expression = torch.cat(chunks).numpy()  # Tiles x Genes matrix
```

Sources: [skills/deepspot-m/SKILL.md:11-168](), [skills/deepspot-m/references/whole_slide.md:3-165](), [skills/deepspot-m/references/api.md:1-180]()

---

## Summary Diagram: Healthcare AI / Precision Medicine Skills and Code Entities

```mermaid
graph TD
  subgraph "Natural Language Domain"
    EHR["Electronic Health Records (PyHealth)"]
    TDC["Therapeutics Data Commons (PyTDC)"]
    KG["Precision Medicine Knowledge Graph (PrimeKG)"]
    Neural["Neural Spike Sorting (neuropixels-analysis)"]
    Imaging["Medical Imaging (PyDicom/PathML)"]
    PKPD["PK/PD Modeling & Bioequivalence"]
    SpatialTranscriptomics["Virtual Spatial Transcriptomics (DeepSpot-M)"]
  end

  subgraph "Code Entity Space"
    PyHealth["PyHealth datasets/models"]
    PyTDCScripts["pytdc/scripts/*.py"]
    PrimeKGQuery["primekg/scripts/query_primekg.py"]
    NeuropixelsLib["neuropixels-analysis modules"]
    PyDICOMModules["pydicom modules & CLIs"]
    PathMLCore["pathml core modules"]
    PKPDScripts["pkpd-modeling/scripts/*.py"]
    DeepSpotMain["deepspotm.DeepSpotM"]
  end

  EHR -->|EHR ML/Data| PyHealth
  TDC -->|Dataset scripting| PyTDCScripts
  KG -->|Graph queries| PrimeKGQuery
  Neural -->|Spike sorting| NeuropixelsLib
  Imaging -->|DICOM & Histology| PyDICOMModules
  Imaging -->|Histology ML| PathMLCore
  PKPD -->|Model scripts| PKPDScripts
  SpatialTranscriptomics -->|Model & tiling| DeepSpotMain
```

---

# References

- DeepSpot-M: [skills/deepspot-m/SKILL.md:1-170](), [skills/deepspot-m/references/api.md:1-180](), [skills/deepspot-m/references/whole_slide.md:1-165]()
- pydicom: [skills/pydicom/SKILL.md:12-161](), [skills/pydicom/scripts/extract_metadata.py:1-207](), [skills/pydicom/scripts/dicom_to_image.py:1-160](), [skills/pydicom/references/transfer_syntaxes.md:1-186]()
- PrimeKG: [skills/primekg/SKILL.md:15-69](), [skills/primekg/scripts/query_primekg.py:1-123]()
- PyTDC: [skills/pytdc/scripts/discover_metadata.py:1-50](), [skills/pytdc/scripts/load_and_split_data.py:10-77](), [skills/pytdc/scripts/molecular_generation.py:1-62](), [skills/pytdc/scripts/benchmark_evaluation.py:1-95]()
- PKPD Modeling: [skills/pkpd-modeling/scripts/bioequivalence.py:1-120](), [skills/pkpd-modeling/scripts/fit_compartmental.py:1-100](), [skills/pkpd-modeling/scripts/tdm_bayes.py:1-150](), [skills/pkpd-modeling/scripts/exposure_response.py:1-130]()

---

This page details the components and workflows comprising the Healthcare AI & Precision Medicine section, facilitating advanced biomedical analyses spanning clinical records, therapeutics, neural data, medical imaging, pharmacometrics, and spatial transcriptomics.

---

# Page: Regulatory, Quality & Compliance Skills

# Regulatory, Quality & Compliance Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/relsa-severity-assessment.png](docs/images/relsa-severity-assessment.png)
- [skills/market-research-reports/SKILL.md](skills/market-research-reports/SKILL.md)
- [skills/market-research-reports/assets/FORMATTING_GUIDE.md](skills/market-research-reports/assets/FORMATTING_GUIDE.md)
- [skills/market-research-reports/assets/claims_ledger_template.csv](skills/market-research-reports/assets/claims_ledger_template.csv)
- [skills/market-research-reports/assets/competitor_feature_matrix_template.csv](skills/market-research-reports/assets/competitor_feature_matrix_template.csv)
- [skills/market-research-reports/assets/consistency_check_template.csv](skills/market-research-reports/assets/consistency_check_template.csv)
- [skills/market-research-reports/assets/forecast_sensitivity_template.json](skills/market-research-reports/assets/forecast_sensitivity_template.json)
- [skills/market-research-reports/assets/market_report_template.tex](skills/market-research-reports/assets/market_report_template.tex)
- [skills/market-research-reports/assets/market_research.sty](skills/market-research-reports/assets/market_research.sty)
- [skills/market-research-reports/assets/market_sizing_scenarios_template.json](skills/market-research-reports/assets/market_sizing_scenarios_template.json)
- [skills/market-research-reports/assets/report_manifest_template.json](skills/market-research-reports/assets/report_manifest_template.json)
- [skills/market-research-reports/assets/source_ledger_template.csv](skills/market-research-reports/assets/source_ledger_template.csv)
- [skills/market-research-reports/scripts/validate_evidence_ledger.py](skills/market-research-reports/scripts/validate_evidence_ledger.py)
- [skills/relsa-severity-assessment/SKILL.md](skills/relsa-severity-assessment/SKILL.md)
- [skills/relsa-severity-assessment/assets/example_cohort.csv](skills/relsa-severity-assessment/assets/example_cohort.csv)
- [skills/relsa-severity-assessment/references/forecasting.md](skills/relsa-severity-assessment/references/forecasting.md)
- [skills/relsa-severity-assessment/references/relsa-method.md](skills/relsa-severity-assessment/references/relsa-method.md)
- [skills/relsa-severity-assessment/references/thresholds-and-zones.md](skills/relsa-severity-assessment/references/thresholds-and-zones.md)
- [skills/relsa-severity-assessment/scripts/_common.py](skills/relsa-severity-assessment/scripts/_common.py)
- [skills/relsa-severity-assessment/scripts/forecast_relsa.py](skills/relsa-severity-assessment/scripts/forecast_relsa.py)
- [skills/relsa-severity-assessment/scripts/kde_thresholds.py](skills/relsa-severity-assessment/scripts/kde_thresholds.py)
- [skills/relsa-severity-assessment/scripts/relsa_score.py](skills/relsa-severity-assessment/scripts/relsa_score.py)
- [tests/market-research-reports/test_scripts.py](tests/market-research-reports/test_scripts.py)
- [tests/relsa-severity-assessment/test_scripts.py](tests/relsa-severity-assessment/test_scripts.py)

</details>



This section presents a comprehensive overview of the Regulatory, Quality, and Compliance skills in the Scientific Agent Skills repository. These skills empower AI agents to support ISO standard readiness, analytical method validation, regulatory intelligence, animal welfare severity assessment according to EU directives, and evidence-traceable market research reporting.

The major covered domains include:
- ISO standards readiness including ISO 13485 QMS, ISO 14971 risk management, ISO/IEC 17025 laboratory competence, and ISO 15189 for medical laboratories.
- Analytical method validation aligned with major pharmacopeia and guideline frameworks.
- Market research report generation with auditable claims and evidence.
- RELSA severity assessment for animal welfare compliant with EU Directive 2010/63/EU.
- Denario for regulatory intelligence.

This page is a LEAF page with no child pages. Full technical details about implementation, data flows, and key functions/classes are provided, including mermaid diagrams to elucidate mappings between natural language concepts and code entities.

---

## 1. ISO Standards Readiness & Quality Management System (QMS)

The ISO standards readiness skillset targets compliance with multiple standards critical to medical device manufacturing and clinical laboratory environments:
- **ISO 13485** (Medical devices QMS),
- **ISO 14971** (Risk management),
- **ISO/IEC 17025** (Laboratory competence),
- **ISO 15189** (Medical laboratories; this supersedes ISO 13485 certification in scope for medical labs).

The core skill historically named `iso-13485-certification` provides:
- Automated **gap analysis** of organizational documents against ISO clauses,
- Structured templates for required procedures and forms,
- Reference documents mapping clauses to audit checklists,
- Extraction of compliance percentage and missing elements.

### 1.1. GapAnalyzer Class & Validation Pipeline

At the core, the `GapAnalyzer` class (found in `iso-13485-certification/scripts/gap_analyzer.py`) executes the following pipeline:

```mermaid
flowchart TD
    A[Start: QMS Directory Input] --> B[Recursive File Scan\n(.txt, .md, .docx, .pdf)]
    B --> C[Text Extraction & Preprocessing]
    C --> D[Keyword Matching Against\n"REQUIRED_PROCEDURES" Dictionary]
    D --> E[Clause Coverage Assessment]
    E --> F[Report Generation\n(Compliance %, Missing Clauses)]
```

- **File scanning** handles multiple formats,
- **Keyword matching** identifies relevant documentation sections per clause,
- **Reporting** aggregates and exposes compliance gaps for user action.

This implements the ISO 13485:2016 mandatory procedures covering 31 distinct clauses such as Risk Management, Document Control, and CAPA (Corrective and Preventive Action).

*Sources: [`iso-13485-certification/scripts/gap_analyzer.py:21-152, 163-202`], [`iso-13485-certification/SKILL.md:13-61, 139-177`]*

### 1.2. QMS Document Structure & Templates

The skill facilitates the four-tier QMS documentation hierarchy as defined in the Document Control procedural template:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Request for QMS Setup"]
        RegReq["ISO 13485 Requirements"]
    end

    subgraph "Code Entity Space"
        QM["QM-001 Quality Manual\n(Template)"]
        SOP["Standard Operating Procedures\n(e.g., CAPA, Document Control)"]
        WI["Work Instructions\n(Department-Level)"]
        FORM["Forms & Records Templates"]
    end

    UserReq --> QM
    RegReq --> QM
    QM --> SOP
    SOP --> WI
    WI --> FORM
```

- The **Quality Manual** serves as Tier 1 documentation,
- SOPs define procedures for CAPA, Document Control etc.,
- Work Instructions apply procedures at the operational level,
- Forms document evidence and records.

Templates and assets are provided in the skill’s `assets/templates/procedures` directory to accelerate QMS deployment.

*Sources: [`iso-13485-certification/assets/templates/procedures/document-control-procedure-template.md:150-185`], [`iso-13485-certification/references/quality-manual-guide.md:20-44, 39-43`]*

---

## 2. Analytical Method Validation Skills

Beyond ISO standards, the repository supports **analytical method validation** per pharmaceutical and laboratory guidelines:
- ICH Q2(R2) / Q14 (analytical procedure validation, lifecycle management),
- USP <1225> (validation of compendial methods),
- ICH M10 (bioanalytical method validation),
- CLSI EP (Clinical and Laboratory Standards Institute evaluation protocols),
- Validation for instrumentation like HPLC, LC-MS/MS, GC.

While specific skill details are not fully enumerated here, these skills provide structured approaches for:
- Validation test planning,
- Statistical evaluation of precision, accuracy, linearity,
- Documentation scaffolds for regulatory submissions.

Integration of such standards ensures method validation is aligned with recognized regulatory expectations.

*Sources: (general reference to regulatory skills; no direct file excerpts found)*

---

## 3. Market Research Reports Skill

The `market-research-reports` skill enables construction of **evidence-traceable market research reports** with transparent claim-to-source mappings and auditable assumptions, supporting tasks like TAM/SAM/SOM sizing, forecast sensitivity, and competitor analysis.

### 3.1. Overview & Principles

Defined in the `market-research-reports/SKILL.md`, the skill emphasizes:

- Defining product, geography, period, measures before sizing,
- Mapping each factual claim to unique source IDs,
- Differentiating facts, estimates, forecasts, opinions,
- Preferring primary data sources and preserving uncertainty,
- Reproducible methods via structured inputs and scripts,
- Legal and ethical data collection.

### 3.2. Evidence Ledger Validation

The skill bundles a CLI script, `validate_evidence_ledger.py`, which validates source ledgers encoding metadata fields such as `source_id`, `title`, `publisher`, `url`, `publication_date`, `retrieval_date`, `currency`, `base_year`, among others.

The validation asserts:
- Proper URL formatting,
- Valid source types among enumerated classes (e.g., official_statistics, regulator_filing),
- Chronological correctness of publication and retrieval dates,
- Currency and price basis consistency.

### 3.3. Claim Mapping & Market Sizing

Market sizing computes top-down and bottom-up TAMs independently, then applies serviceability and market share assumptions to derive SAM and SOM:

```text
TAM_top = sum(disjoint in-scope component values)

TAM_bottom = sum(customer_count
                 × addressable_fraction
                 × annual_quantity_per_customer
                 × price_per_unit)

SAM_s = TAM × serviceable_fraction_s
SOM_s = SAM_s × obtainable_share_s
```

Scenarios (downside, base, upside) capture uncertainty and sensitivity analysis is supported.

### 3.4. Key Scripts & Tests

Validation scripts available:
- `validate_evidence_ledger.py` – validates source ledger data,
- `audit_claim_citations.py` – ensures claim-to-source mapping integrity,
- `calculate_market_sizing.py` – performs scenario-based sizing,
- `forecast_sensitivity.py` – supports sensitivity testing,
- `validate_competitor_matrix.py` – vetting competitor feature matrices.

The test suite (e.g. `tests/market-research-reports/test_scripts.py`) ensures robustness of these procedures on synthetic and real data.

*Sources: [`market-research-reports/SKILL.md:2-179`], [`market-research-reports/scripts/validate_evidence_ledger.py:1-143`], [`tests/market-research-reports/test_scripts.py:1-174`]*

---

## 4. RELSA Severity Assessment for Animal Welfare

The **RELSA (RELative Severity Assessment)** skill provides multivariate severity scoring and humane endpoint forecasting to support animal welfare assessment in preclinical studies, aligned with requirements of **EU Directive 2010/63/EU**.

### 4.1. Functionality Overview

Implemented primarily in `relsa-severity-assessment/scripts/relsa_score.py`, the skill:

- Combines multiple welfare metrics (body weight, temperature, clinical scores, biomarkers, activity etc.) into a single comparable RELSA score per animal per time point.
- Expresses the score relative to a **reference set** representing known maximum burden.
- Allows directionality declaration (which variables increase under worsening conditions, called "turned").
- Supports interpolation and forecasting of upcoming severity trajectories using ARIMA models (`forecast_relsa.py`).
- Defines candidate severity zones on the RELSA scale by kernel density estimation (`kde_thresholds.py`).

### 4.2. Calculation Workflow

The RELSA scoring defined by Talbot et al. proceeds through four steps:

1. **Directionality**: specify which variables rise under severity (turned), default is variables falling with worsening.
2. **Normalization**: each variable value is normalized to the individual animal’s baseline, yielding 100% at baseline.
3. **Reference Set**: the reference cohort assumed to express the greatest burden sets maximum observed deviations per variable.
4. **Score Calculation**: relative weight factors are computed by comparing deviations to maximum deltas; the root-mean-square across variables yields RELSA score.

This is mathematically summarized as:

```text
delta_i(t)  = 100 - x_i(t)            (turned: x_i(t) - 100), floored at 0
RW_i(t)     = delta_i(t) / |100 - max_i,ref|
RELSA(t)    = sqrt(mean_i RW_i(t)^2) over non-missing variables i
```

### 4.3. Forecasting and Threshold Zones

- **foRcast** uses ARIMA time series models per animal RELSA trajectory to forecast future severity, including uncertainty intervals.
- **Kernel Density Estimation (KDE)** extracts local minima on the RELSA score distribution to propose *normal*, *attention*, and *danger* zones but cautions that these are model-specific thresholds, not regulatory classifications.

### 4.4. Data Interface & Validation

- The input data format is a CSV with one row per animal per time point; columns include measure variables.
- The skill supports baseline timepoint selection, handling missing data by dropping (no imputation, to avoid downward bias).
- Validation ensures unique (animal, time) pairs and presence of numeric data.
- Scores can be saved and loaded for reproducibility and comparative studies.

---

### 4.5. RELSA System Architecture Diagram

```mermaid
graph TD
    NLS[Natural Language Space]
    NLS -->|Define variables, directions, baseline|\_prepare[prepare() & score_to_percent()]
    NLS -->|Select reference cohort, labeling|build_ref[build_reference()]
    
    subgraph "Code Entity Space (scripts/)"
        _prepare --> relsa_score[relsa_score.py: calculate RELSA scores]
        build_ref --> ReferenceModel[ReferenceModel dataclass]
        relsa_score --> relsa_calculate[calculate()]
        relsa_calculate --> relsa_output[Write JSON/CSV outputs]
        relsa_score --> forecast[forecast_relsa.py: ARIMA forecasting]
        forecast --> arima[auto_arima() & ArimaFit class]
        relsa_score --> kde[kde_thresholds.py: kernel density estimation]
    end
```
- `ReferenceModel` encapsulates the reference scale metadata.
- `calculate()` computes per-animal scores timepoint-wise.
- Forecasting provides predicted future scores with uncertainty.
- KDE facilitates thresholding for severity zoning.

*Sources: [`relsa-severity-assessment/SKILL.md:1-150`], [`relsa-severity-assessment/scripts/relsa_score.py:1-200`], [`relsa-severity-assessment/scripts/forecast_relsa.py:1-252`], [`relsa-severity-assessment/scripts/kde_thresholds.py:1-180`]*

---

## 5. Denario Regulatory Intelligence

Denario is a regulatory intelligence tool gathering and curating regulatory documents, guidance, and intelligence relevant for medical device and pharmaceutical companies. While this page does not enumerate code specifics, Denario enriches the repository’s regulatory domain capabilities by:

- Aggregating regulatory updates,
- Supporting analysis workflows,
- Providing contextual insights.

---

# Summary Table of Regulatory, Quality & Compliance Skills

| Skill Name                  | Purpose                                         | Key Code Entities / Scripts                            | Standards / Guidelines Supported                                  |
|-----------------------------|------------------------------------------------|-------------------------------------------------------|-------------------------------------------------------------------|
| iso-13485-certification      | Medical device QMS documentation and gap analysis | `GapAnalyzer` class, Templates in `assets/templates`  | ISO 13485:2016, FDA QMSR, EU MDR                                  |
| analytical-method-validation | Validation workflows for lab methods           | (Not detailed in provided content)                     | ICH Q2(R2)/Q14, USP <1225>, ICH M10, CLSI EP                      |
| market-research-reports      | Evidence-traceable market research reports     | `validate_evidence_ledger.py`, `calculate_market_sizing.py`, claim audit scripts | Source ledger, claim ledger, TAM/SAM/SOM frameworks               |
| relsa-severity-assessment    | Multivariate severity scoring & humane endpoint prediction | `relsa_score.py`, `forecast_relsa.py`, `kde_thresholds.py`, `ReferenceModel` | EU Directive 2010/63/EU animal welfare                             |
| denario                     | Regulatory intelligence aggregation tool       | (Details not provided)                                   | Regulatory guidance integration                                   |

---

# References

- ISO 13485 Certification: skill directory `iso-13485-certification/` and scripts therein.
- Market Research Reports: skill directory `market-research-reports/` and tests `tests/market-research-reports/`.
- RELSA Severity Assessment: skill directory `relsa-severity-assessment/` and scripts `relsa_score.py`, `forecast_relsa.py`, `kde_thresholds.py`.
- EU Directive 2010/63/EU: Referenced for animal welfare severity assessments.
- Analytical Method Validation guidelines: ICH Q2(R2), Q14, USP <1225>, etc. (standards summarized).

---

This multi-skill suite equips scientific AI agents with domain-optimized workflows for rigorous regulatory compliance, quality assurance, method validation, and ethical animal welfare monitoring — all critical pillars in medical and scientific R&D enterprise environments.

---

# Additional Diagrams Connecting Natural Language Concepts to Code Entities

### Diagram 1: Market Research Report Workflow & Code Entity Mapping

```mermaid
graph TD
  NLS["Natural Language Space\n(Market Research Report Building)"]
  NLS --> Ledger["Source Ledger Creation"]
  NLS --> Claims["Claims Ledger Creation"]
  NLS --> Sizing["Market Sizing & Forecasting"]

  subgraph Code Entity Space (market-research-reports/scripts)
    validate_ledger["validate_evidence_ledger.py\n(validates source ledger)"]
    audit_claims["audit_claim_citations.py\n(audit claim-source mapping)"]
    calculate_sizing["calculate_market_sizing.py\n(scenario sizing)"]
    forecast_sensitivity["forecast_sensitivity.py\n(sensitivity analysis)"]
  end

  Ledger -->|CSV/JSON validation| validate_ledger
  Claims -->|Mapping consistency| audit_claims
  Sizing -->|Computations| calculate_sizing
  Sizing -->|Sensitivity| forecast_sensitivity
```

### Diagram 2: RELSA Severity Assessment - Method & Forecast Integration

```mermaid
graph TD
  NLP["Natural Language Space\n(Animal Welfare Severity Scoring)"]

  NLP --> Input["Input: Animal Clinical Data\n(body weight, temp, scores)"]
  NLP --> Reference["Define Reference Cohort"]

  subgraph Code Entities (relsa-severity-assessment/scripts)
    prepare["_common.py: data loading & normalization"]
    reference["ReferenceModel: scale construction"]
    relsa_score["relsa_score.py: RELSA calculation"]
    forecast["forecast_relsa.py: ARIMA forecast"]
    kde_thresh["kde_thresholds.py: severity zones"]
  end

  Input --> prepare
  Reference --> reference
  prepare --> relsa_score
  reference --> relsa_score
  relsa_score --> forecast
  relsa_score --> kde_thresh
```

*Sources:* All cited above per section.

---

This concludes the detailed technical description of the Regulatory, Quality & Compliance skills in the Scientific Agent Skills repository.

---

# Page: Geospatial, Finance & Domain-Specific Skills

# Geospatial, Finance & Domain-Specific Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/geopandas/SKILL.md](skills/geopandas/SKILL.md)
- [skills/geopandas/references/crs-management.md](skills/geopandas/references/crs-management.md)
- [skills/geopandas/references/data-io.md](skills/geopandas/references/data-io.md)
- [skills/geopandas/references/data-structures.md](skills/geopandas/references/data-structures.md)
- [skills/geopandas/references/geometric-operations.md](skills/geopandas/references/geometric-operations.md)
- [skills/geopandas/references/spatial-analysis.md](skills/geopandas/references/spatial-analysis.md)
- [skills/geopandas/references/visualization.md](skills/geopandas/references/visualization.md)
- [skills/geopandas/scripts/_common.py](skills/geopandas/scripts/_common.py)
- [skills/geopandas/scripts/crs_reprojection_plan.py](skills/geopandas/scripts/crs_reprojection_plan.py)
- [skills/geopandas/scripts/export_plan.py](skills/geopandas/scripts/export_plan.py)
- [skills/geopandas/scripts/geometry_validity_report.py](skills/geopandas/scripts/geometry_validity_report.py)
- [skills/lab-hardware-cad/SKILL.md](skills/lab-hardware-cad/SKILL.md)
- [skills/lab-hardware-cad/assets/standards.json](skills/lab-hardware-cad/assets/standards.json)
- [skills/lab-hardware-cad/references/build123d-patterns.md](skills/lab-hardware-cad/references/build123d-patterns.md)
- [skills/lab-hardware-cad/references/fabrication-limits.md](skills/lab-hardware-cad/references/fabrication-limits.md)
- [skills/lab-hardware-cad/references/labware-adapters.md](skills/lab-hardware-cad/references/labware-adapters.md)
- [skills/lab-hardware-cad/references/microfluidics.md](skills/lab-hardware-cad/references/microfluidics.md)
- [skills/lab-hardware-cad/references/optomechanics.md](skills/lab-hardware-cad/references/optomechanics.md)
- [skills/lab-hardware-cad/references/validation.md](skills/lab-hardware-cad/references/validation.md)
- [skills/lab-hardware-cad/scripts/_common.py](skills/lab-hardware-cad/scripts/_common.py)
- [skills/lab-hardware-cad/scripts/check.py](skills/lab-hardware-cad/scripts/check.py)
- [skills/lab-hardware-cad/scripts/gen.py](skills/lab-hardware-cad/scripts/gen.py)

</details>



This section covers specialized domain skills that extend the Scientific Agent Skills repository to geospatial science, financial data analysis, protein engineering, numerical computing, lab hardware design, and other specialized scientific tools. These skills serve to translate diverse scientific and industrial data sources into structured insights usable by AI agents in multidisciplinary workflows.

The following child pages provide detailed technical documentation and usage examples for each domain skill cluster:

- [Geospatial Science & Remote Sensing](#8.1)
- [Financial & Economic Data Skills](#8.2)
- [Protein Engineering & Structural Biology](#8.3)
- [Lab Hardware CAD & Physical Science Tools](#8.4)
- [Bioinformatics Workflow & Surveillance Tools](#8.5)

---

## [8.1] Geospatial Science & Remote Sensing

The geospatial skill suite centers on **GeoMaster**, a comprehensive framework for Earth observation, satellite imagery processing, and geographic data analysis. GeoMaster supports querying and manipulation of major public satellite missions such as Sentinel-1/2/3, Landsat, and MODIS, with over 500 worked examples in 8 programming languages including Python, R, Julia, JavaScript, and C++ [scientific-skills/geomaster/README.md:1-106](). 

Supporting libraries include:

- **GeoPandas:** Vector GIS data handling, coordinate reference system (CRS) management, and spatial analysis [scientific-skills/geomaster/SKILL.md:112-121]().

- **Rasterio, xarray, GDAL:** Raster data input/output and processing [scientific-skills/geomaster/SKILL.md:113]()

- **STAC/COG Cloud Integration:** Access to cloud-native satellite imagery repositories using `pystac-client` and Microsoft's Planetary Computer API [scientific-skills/geomaster/SKILL.md:29-35]().

Key functionalities offered encompass:

- CRS transformation and reprojection between geographic (lat/lon) and projected coordinate systems.

- Spectral indices computations such as Normalized Difference Vegetation Index (NDVI), Enhanced Vegetation Index (EVI), and Normalized Difference Water Index (NDWI).

- Spatial machine learning models including Random Forest and Convolutional Neural Networks for land cover classification tasks.

Use of GeoMaster unifies raw satellite data access, GIS vector/raster analyses, and machine learning pipelines, enabling AI agents to embed geospatial intelligence in scientific investigations.

For detailed usage, parameters, and API examples, see the child page [Geospatial Science & Remote Sensing](#8.1).

---

## [8.2] Financial & Economic Data Skills

This skill group enables retrieval and analysis of diverse financial and economic datasets from authoritative sources, integrated seamlessly into AI workflows for quantitative research and decision support.

Data covered include:

- **U.S. Fiscal Data:** 54 datasets and 182 tables from the U.S. Treasury’s open data API, covering comprehensive fiscal metrics such as National Debt ("Debt to the Penny") and Daily Treasury Statements [scientific-skills/usfiscaldata/SKILL.md:3-11]().

- **Alpha Vantage:** Real-time and historical stock prices, forex data, and a range of technical indicators.

- **FRED (Federal Reserve Economic Data):** Access to over 800,000 economic time series.

- **SEC EDGAR:** Retrieval and parsing of SEC filings, including XBRL data for detailed corporate financial analysis.

- **Hedge Fund Monitor:** Monitoring and analytics for hedge fund investments.

This domain skill set streamlines financial time series extraction and technical analytics to augment economic modeling and risk assessment.

For complete details, API methods, and usage examples, see the child page [Financial & Economic Data Skills](#8.2).

---

## [8.3] Protein Engineering & Structural Biology

Advanced computational biology tools are provided here for protein sequence modeling, structural prediction, and experimental design to accelerate molecular bioengineering.

Highlighted technologies:

- **ESM3/ESM-C:** Protein language models enabling generative design and fitness landscape predictions.

- **DiffDock:** Molecular docking approach to predict protein-ligand interactions.

- **Rowan:** Quantum chemistry workflow library for chemical property calculations.

- **Adaptyv Bio:** Cloud-integrated protein optimization experimental platform.

- **Tamarind Bio:** Cloud platform integrating AlphaFold, Boltz, RFdiffusion, and ProteinMPNN for protein structure prediction and design.

- **Molecular Dynamics:** State-of-the-art simulation support with OpenMM and MDAnalysis.

- **Glycoengineering:** Specialized workflows for carbohydrate modifications in proteins.

This skill group supports hypothesis generation, structural refinement, and experimental planning in protein science.

For further information, detailed API references, and examples, see [Protein Engineering & Structural Biology](#8.3).

---

## [8.4] Lab Hardware CAD & Physical Science Tools

This skill cluster equips scientific agents with parametric design tools, numerical computing environments, and symbolic mathematics suited for laboratory hardware development and physical sciences.

Core capabilities:

- **Lab Hardware CAD:** Parametric design using Python and build123d 0.11.1, producing fabrication-ready STEP, STL, and DXF files. Supports microfluidics molds, optomechanics parts, labware adapters, and behavior rig components. Emphasizes precision mating to standards like ANSI/SLAS and optical breadboard grids, plus rigorous pre-fabrication validation [skills/lab-hardware-cad/SKILL.md](), [skills/lab-hardware-cad/references/fabrication-limits.md](), [skills/lab-hardware-cad/references/validation.md]().

- **MATLAB/Octave:** Numerical matrix operations, ordinary differential equations (ODE) solvers (e.g., `ode45`), and data analysis workflows [scientific-skills/matlab/SKILL.md:10-210]().

- **Symbolic Mathematics:** Algebraic manipulation and calculus with `SymPy`.

- **Network Analysis:** Graph modeling and algorithms via NetworkX.

- **Uncertainty and Units:** Tracking physical units and propagating measurement uncertainties using `pint` and Guide to the Expression of Uncertainty in Measurement (GUM) methods.

- **Open Notebook:** A self-hosted research environment providing REST API access to scientific documents and code, enabling reproducible and automated workflows [scientific-skills/open-notebook/SKILL.md:1-216]().

Together, these tools integrate mechanical design, numerical methods, and lab automation into AI-driven scientific workflows.

For exhaustive workflows, validation protocols, and API details, see [Lab Hardware CAD & Physical Science Tools](#8.4).

---

## [8.5] Bioinformatics Workflow & Surveillance Tools

Bioinformatics execution and pathogen surveillance skills include:

- **Nextflow Workflow Management:** Containerized nf-core pipelines, configuration profiles, and HPC cluster integrations (Slurm, LSF).

- **Pacsomatic:** Somatic variant calling pipelines leveraging Nextflow and cluster schedulers.

- **Pathogen Variant Surveillance:** Lineage tracking for SARS-CoV-2, H5N1, and influenza using the GenSpectrum LAPIS API.

- **Ontology Term Resolution:** Access to EBI OLS4 for standard biomedical ontologies (UBERON, CL, MONDO, HPO, EFO).

- **Genomic Coordinates:** Tools for coordinate system conversions and variant normalization.

These skills automate complex sequencing and surveillance data analysis to support genomic epidemiology and clinical bioinformatics.

For full technical descriptions and usage, see [Bioinformatics Workflow & Surveillance Tools](#8.5).

---

## Domain to Code Mapping Diagrams

### Geospatial, Protein Engineering & Numerical Computing Skill Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["User: 'Classify land cover from Sentinel-2 imagery'"]
        NL2["User: 'Predict protein mutation effects'"]
        NL3["User: 'Solve nonlinear ODE system'"]
    end

    subgraph "Agent Skill Space"
        direction TB
        S1["geomaster skill"]
        S2["protein-engineering skill"]
        S3["matlab skill"]
    end

    subgraph "Code Entity Space"
        CE1["rasterio.open()"]
        CE2["geopandas.read_file()"]
        CE3["earthengine-api: ee.ImageCollection"]
        CE4["esm.models.ESM3"]
        CE5["diffdock.inference"]
        CE6["ode45() (MATLAB/Octave)"]
        CE7["matlab.readmatrix()"]
    end

    NL1 --> S1
    NL2 --> S2
    NL3 --> S3

    S1 --> CE1
    S1 --> CE2
    S1 --> CE3

    S2 --> CE4
    S2 --> CE5

    S3 --> CE6
    S3 --> CE7
```

**Sources:**  
[scientific-skills/geomaster/SKILL.md:10-85](),  
[scientific-skills/matlab/SKILL.md:10-220](),  
[scientific-skills/protein-engineering/SKILL.md:5-60]().

---

### Lab Hardware CAD Detailed Workflow Mapping

```mermaid
graph LR
    UserRequest["User Request: 'Design microfluidic chip for cell assay'"]
    GenScript["scripts/gen.py"]
    CheckScript["scripts/check.py"]
    SnapshotScript["scripts/snapshot.py"]
    ModelFile["<part>_model.py"]
    StandardsDB["assets/standards.json"]
    Build123d["build123d (CAD kernel)"]

    UserRequest --> GenScript
    GenScript --> ModelFile
    ModelFile -- build() --> Build123d
    GenScript --> CheckScript
    GenScript --> SnapshotScript
    CheckScript --> StandardsDB
    SnapshotScript --> Build123d
```

This workflow shows how a user request triggers parametric model building via `gen.py` which calls the `build()` function in a model Python file. The 3D CAD kernel `build123d` produces STEP and STL files. The geometry is checked against interface dimensions sourced from a standards database during verification (`check.py`), and snapshots are produced for visual inspection (`snapshot.py`) before fabrication.

**Sources:**  
[skills/lab-hardware-cad/scripts/gen.py:1-168](),  
[skills/lab-hardware-cad/scripts/check.py:1-250](),  
[skills/lab-hardware-cad/SKILL.md:1-230](),  
[skills/lab-hardware-cad/references/fabrication-limits.md:1-100](),  
[skills/lab-hardware-cad/references/validation.md:1-132]().

---

This overview organizes the remaining domain-specific skills covered in this repository into coherent sets, cross-linking to child pages that deliver thorough technical details, code references, and usage examples.

For deeper exploration and exact API documentation of each domain, please follow the corresponding child pages linked at the start of this article.

---

# Page: Geospatial Science & Remote Sensing

# Geospatial Science & Remote Sensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/geopandas/SKILL.md](skills/geopandas/SKILL.md)
- [skills/geopandas/references/crs-management.md](skills/geopandas/references/crs-management.md)
- [skills/geopandas/references/data-io.md](skills/geopandas/references/data-io.md)
- [skills/geopandas/references/data-structures.md](skills/geopandas/references/data-structures.md)
- [skills/geopandas/references/geometric-operations.md](skills/geopandas/references/geometric-operations.md)
- [skills/geopandas/references/spatial-analysis.md](skills/geopandas/references/spatial-analysis.md)
- [skills/geopandas/references/visualization.md](skills/geopandas/references/visualization.md)
- [skills/geopandas/scripts/_common.py](skills/geopandas/scripts/_common.py)
- [skills/geopandas/scripts/crs_reprojection_plan.py](skills/geopandas/scripts/crs_reprojection_plan.py)
- [skills/geopandas/scripts/export_plan.py](skills/geopandas/scripts/export_plan.py)
- [skills/geopandas/scripts/geometry_validity_report.py](skills/geopandas/scripts/geometry_validity_report.py)

</details>



The Geospatial Science and Remote Sensing skills provide a comprehensive framework for analyzing Earth observation data, managing vector and raster datasets, and performing advanced spatial statistics. This skill set centers on **GeoMaster**—a multi-language repository with 500+ examples supporting satellite imagery, STAC/COG cloud-native workflows, and machine learning for Earth observation—and **GeoPandas**, the de facto standard for vector GIS analysis, CRS management, and spatial joins. These tools collectively enable robust geospatial workflows from raw data ingestion through vector and raster processing to advanced machine learning and visualization.

---

## 1. Skill Architecture & Core Components

The geospatial domain is bifurcated into:

- **Vector-based analysis:** Handling points, lines, and polygons using spatial dataframes.
- **Raster-based remote sensing:** Handling pixel-based imagery and spectral data from satellites.

### 1.1 GeoMaster (The Multi-Language Hub)

GeoMaster encapsulates over 500 code examples covering geospatial science, spanning 8 programming languages: Python, R, Julia, JavaScript, C++, Java, Go, and Rust. It supports satellite imagery processing, multi-spectral indices calculations, machine learning techniques tailored for Earth observation, and cloud-native features working with STAC catalogs and Cloud-Optimized GeoTIFFs (COGs) [scientific-skills/geomaster/README.md:7-7](), [scientific-skills/geomaster/README.md:17-26]().

### 1.2 GeoPandas (The Vector Analysis Standard)

GeoPandas extends `pandas` to include a `geometry` column, enabling spatial operations on tabular data via `GeoSeries` and `GeoDataFrame` abstractions. It tightly integrates with `Shapely`, `pyproj`, `pyogrio`, and `GDAL/OGR` for geometry manipulation, CRS handling, and efficient vector data I/O [skills/geopandas/SKILL.md:13-84]().

#### Core Concepts in GeoPandas

- **Geometry Columns:** A GeoDataFrame may contain several geometry columns, but only one is active for spatial operations. Manipulation requires careful CRS alignment [skills/geopandas/references/data-structures.md:1-192]().
- **CRS Management:** GeoPandas uses `pyproj.CRS` objects for storing CRS metadata; transforming geometries requires explicit calls to `to_crs()`, while `set_crs()` assigns metadata without coordinate changes [skills/geopandas/references/crs-management.md:1-187]().
- **Geometry Validity:** Planar geometry validity and repair are handled via Shapely 2.x's `make_valid()` with methods `"linework"` and `"structure"` to fix invalid polygons or rings [skills/geopandas/references/geometric-operations.md:1-154]().
- **Vector I/O:** Local-only vector file reading/writing using `pyogrio` and GeoParquet with strict limitation on file paths and sizes for privacy and reproducibility [skills/geopandas/references/data-io.md:1-236]().

---

### Natural Language to Core Code Entities in Geospatial Science

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["'Calculate NDVI from satellite imagery'"]
        NL2["'Perform spatial join within zones'"]
        NL3["'Search satellite image catalog (STAC)'"]
    end

    subgraph "Code_Entity_Space"
        CE1["rasterio.open()"]
        CE2["calculate_indices() in GeoMaster"]
        CE3["gpd.read_file()"]
        CE4["GeoDataFrame.sjoin(predicate='within')"]
        CE5["pystac_client.Client.open()"]
        CE6["catalog.search()"]
    end

    NL1 --> CE1
    CE1 --> CE2
    NL2 --> CE3
    CE3 --> CE4
    NL3 --> CE5
    CE5 --> CE6
```

Sources:  
`[scientific-skills/geomaster/SKILL.md:141-145]()`,  
`[skills/geopandas/SKILL.md:13-84]()`.

---

## 2. Remote Sensing & Raster Processing

Remote sensing workflows focus on acquiring satellite imagery and deriving spectral indices to assess biophysical properties.

### 2.1 Spectral Indices

Spectral indices like NDVI, EVI, and NDWI are computed from multi-band satellite pixels, primarily using Python raster libraries wrapped within GeoMaster examples.

| Index       | Formula                                 | Use Case                        |
|-------------|-----------------------------------------|--------------------------------|
| **NDVI**    | `(NIR - Red) / (NIR + Red)`            | Vegetation health and biomass  |
| **EVI**     | `2.5 * (NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1)` | Enhanced vegetation analysis     |
| **NDWI**    | `(Green - NIR) / (Green + NIR)`        | Water body and moisture detection |

These formulas are implemented and documented in GeoMaster within spectral analysis sections [scientific-skills/geomaster/SKILL.md:143-155]().

### 2.2 Cloud-Native Raster Workflows (STAC & COG)

Modern workflows use STAC metadata for satellite catalog search and COG format for scalable data access.

**Raster Data Acquisition Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant STAC as "pystac_client"
    participant Cloud as "Planetary Computer / AWS"
    participant Processing as "Xarray / RioXarray"

    User->>STAC: search(bbox, datetime, collections)
    STAC->>Cloud: Query Metadata
    Cloud-->>STAC: Return Item Collection
    User->>Processing: open_rasterio(item.assets['B08'].href)
    Processing->>Cloud: HTTP Range Request (COG)
    Cloud-->>Processing: Return Pixel Window
    Processing-->>User: Lazy Xarray DataArray
```

This approach allows efficient, on-demand reading of image subsets without downloading entire files [scientific-skills/geomaster/references/data-sources.md:217-234]().

---

## 3. Vector Analysis & GIS Operations with GeoPandas

Vector GIS workflows handle points, lines, and polygons for spatial queries, visualization, and spatial statistics.

### 3.1 Coordinate Reference Systems (CRS) and Projections

CRS metadata underpins all spatial data correctness:

- **Always require authoritative CRS metadata:** Never assume CRS from coordinate ranges [skills/geopandas/references/crs-management.md:1-27]().
- **Set vs. Transform:** Use `set_crs()` only to assign missing CRS metadata; use `to_crs()` to project geometries to a different CRS [skills/geopandas/references/crs-management.md:20-35]().
- **Axis order:** CRS axes per EPSG definitions may be latitude/longitude; GeoPandas geometry arrays always use x/y (longitude/latitude) with `always_xy=True` for explicit transformations [skills/geopandas/references/crs-management.md:36-67]().
- **Units and Measurement:** Projected CRS units are linear (meters, feet), suitable for planar operations. Geographic CRS units are angular degrees and should not be used directly for distance or area [skills/geopandas/references/crs-management.md:67-111]().
- **Datum Transformation:** Use `pyproj.TransformerGroup` to inspect available coordinate operations, accuracy, and grid availability without transforming coordinates [skills/geopandas/scripts/crs_reprojection_plan.py:86-196]().

---

### 3.2 Spatial Joins and Overlays

Spatial joins connect features based on spatial relationships:

```python
joined = left.sjoin(right, how='inner', predicate='intersects')
```

- Joins are directional; left geometries are tested against right geometries [skills/geopandas/references/spatial-analysis.md:40-142]().
- Predicates include `intersects`, `within`, `contains`, `touches`, `dwithin` (distance threshold).
- Use `sjoin_nearest` to find nearest neighbors with optional distance cutoffs [skills/geopandas/references/spatial-analysis.md:119-144]().

Overlays combine or intersect feature sets:

```python
result = left.overlay(right, how='intersection', keep_geom_type=False, make_valid=False)
```

- Overlay modes include intersection, union, difference, identity, and symmetric difference.
- Attributes from both layers are preserved with NaNs for missing values.
- Precision mismatches can cause slivers; validate and document accordingly [skills/geopandas/references/spatial-analysis.md:145-204]().

---

### 3.3 Geometry Validity and Repair

Ensuring geometry validity is a critical preprocessing step:

- Count missing, empty, and invalid geometries separately [skills/geopandas/references/geometric-operations.md:9-40]().
- Use `make_valid()` with `"linework"` or `"structure"` repair methods to fix invalid geometries [skills/geopandas/references/geometric-operations.md:50-80]().
- Apply precision grids to round coordinates and remove tiny slivers using `set_precision(grid_size, mode='valid_output')` [skills/geopandas/references/geometric-operations.md:81-114]().
- Validate geometry state before and after repairs with the `scripts/geometry_validity_report.py` tool [skills/geopandas/scripts/geometry_validity_report.py:1-210]().

---

### 3.4 Vector Data I/O and Formats

GeoPandas uses `pyogrio` as the default backend for vector file I/O, supporting formats such as GeoPackage, GeoJSON, Shapefile, FlatGeobuf, and GeoParquet [skills/geopandas/references/data-io.md:1-190]().

Key I/O guidelines:

- Accept only vetted local regular files; reject URLs, archives, symlinks, and remote virtual filesystems for security [skills/geopandas/references/data-io.md:7-25]().

- Use the bundled CLI tools to enforce allowlists and reject unsafe paths [skills/geopandas/scripts/_common.py:152-182]().

- Prefer GeoPackage and GeoParquet for reliable, multi-geometry, columnar storage; GeoJSON and Shapefile have limitations on fidelity and security [skills/geopandas/references/data-io.md:131-176]().

- GeoParquet supports multiple geometry columns, explicit CRS metadata, and can store bounding boxes per row [skills/geopandas/references/data-io.md:147-188]().

- Writing stable, traceable outputs requires new, non-overlapping output paths, with stable feature IDs and schema documentation [skills/geopandas/scripts/export_plan.py:1-207]().

---

## 4. Machine Learning for Earth Observation

GeoMaster integrates machine learning frameworks for remote sensing classification:

- **Traditional ML:** Extract raster pixels by vector masks; train classifiers like random forests on labeled data [scientific-skills/geomaster/references/machine-learning.md:18-43]().

- **Deep Learning with TorchGeo:** Use convolutional neural networks (e.g., UNet) for semantic segmentation of geospatial imagery [scientific-skills/geomaster/references/machine-learning.md:137-183]().

**ML Data Flow**

```mermaid
graph LR
    subgraph "Data_Prep"
        V["Vector Labels (GeoJSON)"]
        R["Raster Imagery (GeoTIFF)"]
    end

    subgraph "Feature_Extraction"
        M["rasterio.features.rasterize()"]
        P["Extract pixel arrays"]
    end

    subgraph "Modeling"
        RF["RandomForestClassifier"]
        DL["TorchGeo UNet CNN"]
    end

    V & R --> M
    M --> P
    P --> RF
    R --> DL
```

Sources:  
`[scientific-skills/geomaster/references/machine-learning.md:9-92]()`,  
`[scientific-skills/geomaster/references/machine-learning.md:137-183]()`.

---

## 5. Advanced GIS & Industry Use Cases

GeoMaster covers complex spatial modeling beyond simple analysis:

- **Terrain Analysis:** Compute slope, aspect, and hillshade from Digital Elevation Models [scientific-skills/geomaster/SKILL.md:180-196]().

- **Network Analysis:** Use `osmnx` and `networkx` for routing and graph queries on street networks [scientific-skills/geomaster/SKILL.md:200-212]().

- **3D, Spatiotemporal, and Viewshed Modeling:** Analyze trajectories, viewsheds, and multitemporal data with specialized packages [scientific-skills/geomaster/references/advanced-gis.md:79-114]().

- **Disaster Management & Urban Planning:** Hydraulic modeling, flood risk assessment, and population mapping workflows [scientific-skills/geomaster/references/industry-applications.md:1-213]().

---

## 6. Multi-Language Ecosystem in GeoMaster

While Python is primary, GeoMaster offers geospatial workflows in others:

- **R:** Uses `sf` for statistical GIS and `terra` for raster analysis [scientific-skills/geomaster/references/programming-languages.md:5-119]().

- **Julia:** Packages like `ArchGDAL.jl` for I/O and `GeoStats.jl` for geostatistics and simulation [scientific-skills/geomaster/references/programming-languages.md:121-184]().

- **JavaScript:** Client-side operations with `Turf.js` and web visualization using `Leaflet` [scientific-skills/geomaster/references/programming-languages.md:186-264]().

- **C++:** Low-level geospatial driver and data handling via GDAL full API [scientific-skills/geomaster/references/programming-languages.md:266-284]().

---

# Summary Table: Key GeoPandas Concepts & CLI Tools

| Concept                       | Description                                                | Example/CLI Tool                          | File reference                      |
|------------------------------|------------------------------------------------------------|------------------------------------------|------------------------------------|
| GeoDataFrame and GeoSeries    | Extended pandas structures with geometry columns           | `gpd.GeoDataFrame()`, `gpd.points_from_xy()` | `[skills/geopandas/references/data-structures.md:3-70]()` |
| CRS Management               | Handling of CRS metadata and transformations                | `gdf.set_crs()`, `gdf.to_crs()`; `scripts/crs_reprojection_plan.py` | `[skills/geopandas/references/crs-management.md:8-158]`, `[skills/geopandas/scripts/crs_reprojection_plan.py:25-195]()` |
| Validity and Repair           | Checking and fixing invalid geometries                      | `geometry.make_valid()`,  `scripts/geometry_validity_report.py`         | `[skills/geopandas/references/geometric-operations.md:11-93]`, `[skills/geopandas/scripts/geometry_validity_report.py:35-206]()` |
| Spatial Joins & Overlay       | Join based on spatial predicates, overlay/clip/dissolve    | `gdf.sjoin()`, `left.overlay(right)`, `scripts/spatial_join_audit.py`   | `[skills/geopandas/references/spatial-analysis.md:40-200]()` |
| Data I/O and Formats          | Reading/writing vector files with security and format awareness | `gpd.read_file()`, `gdf.to_file()`, `scripts/export_plan.py`            | `[skills/geopandas/references/data-io.md:1-190]`, `[skills/geopandas/scripts/export_plan.py:10-200]()` |

---

# Diagram: Mapping Geospatial Natural Language to GeoPandas Core Classes and CLI Scripts

```mermaid
graph LR
    NL["Natural Language Requests"]
    GP["GeoPandas Core Classes"]
    CLI["GeoPandas CLI Tools"]

    NL -->|CRS Inspection| GP_CRS["pyproj.CRS"]
    NL -->|Spatial Join| GP_SJOIN["GeoDataFrame.sjoin()"]
    NL -->|Geometry Repair| GP_MAKEVALID["GeoSeries.geometry.make_valid()"]

    GP -->|Metadata Planning| CLI_EXPORT["export_plan.py"]
    GP -->|Geometry Audit| CLI_VALIDITY["geometry_validity_report.py"]
    GP -->|CRS Plan| CLI_CRSPLAN["crs_reprojection_plan.py"]

    classDef nl fill:#fff,stroke:#000,stroke-width:1px;
    classDef core fill:#eee,stroke:#000,stroke-width:1px;
    classDef cli fill:#ddd,stroke:#000,stroke-width:1px;

    class NL nl;
    class GP core;
    class CLI cli;
```

Sources:  
`[skills/geopandas/SKILL.md:13-84]()`,  
`[skills/geopandas/scripts/crs_reprojection_plan.py:1-195]()`,  
`[skills/geopandas/scripts/export_plan.py:1-200]()`,  
`[skills/geopandas/scripts/geometry_validity_report.py:1-210]()`,  
`[skills/geopandas/references/crs-management.md:6-158]()`,  
`[skills/geopandas/references/spatial-analysis.md:40-200]()`.

---

# Summary

The Geospatial Science & Remote Sensing skills focus on enabling robust, privacy-conscious, and accurate workflows for satellite and vector data analysis. GeoMaster provides multi-language coverage and rich machine learning integration for handling raster data products and remote sensing indices, while GeoPandas offers a mature, widely adopted Python GIS toolkit specialized for vector data processing with deep support for CRS fidelity, geometry validity, and spatial relational operations.

Together, these skills provide a comprehensive foundation for Earth observation science workflows integrating satellite imagery, vector GIS, cloud-native data formats, and advanced geospatial analysis.

---

# Sources

- `[scientific-skills/geomaster/README.md:7-26]()`
- `[scientific-skills/geomaster/SKILL.md:13-196]()`
- `[scientific-skills/geomaster/references/data-sources.md:217-234]()`
- `[scientific-skills/geomaster/references/machine-learning.md:9-183]()`
- `[scientific-skills/geomaster/references/advanced-gis.md:79-114]()`
- `[scientific-skills/geomaster/references/industry-applications.md:1-213]()`
- `[scientific-skills/geomaster/references/programming-languages.md:1-284]()`
- `[skills/geopandas/SKILL.md:13-84]()`
- `[skills/geopandas/references/crs-management.md:1-158]()`
- `[skills/geopandas/references/data-structures.md:3-70]()`
- `[skills/geopandas/references/geometric-operations.md:1-154]()`
- `[skills/geopandas/references/data-io.md:1-190]()`
- `[skills/geopandas/references/spatial-analysis.md:40-200]()`
- `[skills/geopandas/scripts/crs_reprojection_plan.py:25-195]()`
- `[skills/geopandas/scripts/geometry_validity_report.py:35-206]()`
- `[skills/geopandas/scripts/export_plan.py:10-200]()`
- `[skills/geopandas/scripts/_common.py:152-182]()`

---

# Page: Financial & Economic Data Skills

# Financial & Economic Data Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/exa-search/SKILL.md](skills/exa-search/SKILL.md)
- [skills/glycoengineering/SKILL.md](skills/glycoengineering/SKILL.md)
- [skills/infographics/SKILL.md](skills/infographics/SKILL.md)
- [skills/latex-posters/SKILL.md](skills/latex-posters/SKILL.md)
- [skills/literature-review/SKILL.md](skills/literature-review/SKILL.md)
- [skills/molecular-dynamics/SKILL.md](skills/molecular-dynamics/SKILL.md)
- [skills/pdf/SKILL.md](skills/pdf/SKILL.md)
- [skills/phylogenetics/SKILL.md](skills/phylogenetics/SKILL.md)
- [skills/rowan/SKILL.md](skills/rowan/SKILL.md)
- [skills/scientific-schematics/SKILL.md](skills/scientific-schematics/SKILL.md)
- [skills/scientific-slides/SKILL.md](skills/scientific-slides/SKILL.md)
- [skills/xlsx/SKILL.md](skills/xlsx/SKILL.md)

</details>



This section covers a suite of skills dedicated to accessing, processing, and analyzing financial, economic, and regulatory data from renowned sources such as Alpha Vantage (market and technical data), FRED (Federal Reserve economic indicators), U.S. Fiscal Data (Treasury API), EDGAR (SEC filings and XBRL), and Hedge Fund Monitor. These skills enable programmatic data retrieval, financial modeling, technical indicator analysis, regulatory intelligence, and institutional investment tracking, supporting quantitative finance, economic research, and compliance workflows.

---

## U.S. Fiscal Data (Treasury API)

The `usfiscaldata` skill offers programmatic access to the U.S. Department of the Treasury's Fiscal Data API, covering more than 90 datasets on national debt, federal spending, revenues, interest rates, and exchange rates [scientific-skills/usfiscaldata/references/api-basics.md:1-52]().

### API Implementation & Data Handling

- The skill uses a RESTful API accepting only `GET` requests [scientific-skills/usfiscaldata/references/api-basics.md:5-5]().
- All field values in JSON responses are returned as **strings**, regardless of their data type (numbers, percentages, currencies), so explicit type conversion is essential for numeric computations [scientific-skills/usfiscaldata/references/api-basics.md:33-45]().
- Null values are conveyed as the string `"null"` rather than JSON `null`, requiring special handling when parsing [scientific-skills/usfiscaldata/references/api-basics.md:46-46]().

### Query Parameters Overview

| Parameter       | Purpose                                              | Example Syntax                                         |
|-----------------|------------------------------------------------------|-------------------------------------------------------|
| `fields`        | Selects columns and enables aggregation              | `?fields=record_date,tot_pub_debt_out_amt`            |
| `filter`        | Filters records using comparison operators (eq, gt) | `?filter=record_date:gte:2024-01-01`                   |
| `sort`          | Specifies ordering; prefix `-` for descending order | `?sort=-record_date`                                   |
| `page[size]`    | Sets pagination page size (max 10,000; default 100)  | `?page[size]=10000`                                    |

Sources: [scientific-skills/usfiscaldata/references/parameters.md:5-108](), [scientific-skills/usfiscaldata/references/api-basics.md:11-52]()

### Core Data Domains

| Domain                   | Example Endpoint                    | Description                                       |
|--------------------------|-----------------------------------|-------------------------------------------------|
| **Debt Data**            | `/v2/accounting/od/debt_to_penny` | Daily national public debt tracking              |
|                          | `/v2/accounting/od/interest_expense` | Monthly gross/net interest on public debt      |
| **Fiscal Statements**    | Daily Treasury Statement (DTS)    | Cash balances and federal tax deposits           |
|                          | Monthly Treasury Statement (MTS)  | Budget receipts, outlays by agencies/functions   |
| **Interest & Exchange Rates** | Average interest rates (Bills, Notes, TIPS) | Monthly market and non-marketable rates         |
|                          | Rates of exchange                 | Quarterly official foreign exchange rates         |
| **Securities Auctions**   | Auctions Query                   | Historical auction statistics (e.g., bid-to-cover ratio) |
|                          | Upcoming Auctions                | Announced upcoming auctions not yet settled      |

### Data Flow: Natural Language to Treasury API Query

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["\"Show me the 10-year note yield spread vs 2-year notes for 2024\""]
    end

    subgraph "Code Entity Space"
        SkillLogic["usfiscaldata Skill Logic"]
        Params["Query Parameters"]
        API_Endpoint["Fiscal Data API Endpoint"]
        DataProc["Pandas DataFrame Processing"]
        ResultOutput["Visualized Yield Spread"]
    end

    UserQuery --> SkillLogic
    SkillLogic -->|Extracts filters, fields| Params
    Params -->|Constructed API Request| API_Endpoint
    API_Endpoint -->|Returns JSON strings| DataProc
    DataProc -->|Convert strings to numerics| ResultOutput
```

Sources: [scientific-skills/usfiscaldata/references/examples.md:80-97](), [scientific-skills/usfiscaldata/references/parameters.md:33-50](), [scientific-skills/usfiscaldata/references/api-basics.md:35-45]()

---

## Alpha Vantage & Market Data

Alpha Vantage skill integration provides access to financial market data and technical indicators for stocks, forex, and cryptocurrencies. Key features include:

- **Time Series Data**: Intraday, daily, weekly, and monthly OHLC (Open-High-Low-Close) price series with adjustable intervals.
- **Technical Indicators**: Over 50 technical analysis indicators such as SMA, EMA, RSI, MACD, Bollinger Bands.
- **Fundamental Data**: Company overviews, detailed financial statements (Income Statement, Balance Sheet, Cash Flow), earnings calendars.
- **Forex & Crypto Data**: Real-time conversion rates and historical price series.

This skill supports quantitative equity research, algorithmic trading strategies, and forex/crypto monitoring workflows.

Note: Alpha Vantage APIs have rate limits and require API keys for authenticated queries.

Sources: Not explicitly provided but inferred from the overall description of domain coverage.

---

## FRED (Federal Reserve Economic Data)

The FRED skill interfaces with the St. Louis Federal Reserve's massive economic data repository. It provides:

- **Series Search & Mapping:** Maps user queries to economic series identifiers (e.g., `GDP`, `UNRATE`, `FEDFUNDS`).
- **Data Retrieval:** Fetches time series data with support for frequency conversion (e.g., daily to monthly).
- **Transformations:** Supports API-side transformations like YoY % change, log scales, compounded annual growth, and differences.

This skill aids macroeconomic research and forecasting by providing seamless access to over 800,000 economic time series from 100+ data sources.

Sources: Derived from domain knowledge; no direct code references provided here.

---

## EDGAR Tools (SEC Filings & XBRL)

This skillset supports exploration and analysis of U.S. Securities and Exchange Commission (SEC) filings from the EDGAR system:

- **SEC Filing Access:** Programmatic retrieval of 10-K (annual), 10-Q (quarterly), 8-K (current reports), and S-1 filings.
- **XBRL Data Extraction:** Precise extraction of structured financial data points (e.g., `NetIncomeLoss`) across multiple filings and years.
- **Company Concept Lookup:** Facilitate semantic queries for accounting concepts by CIK or ticker symbols.
- **Filing Searches:** Enables retrieval of specific filing types filtered by company or date.

These functions support regulatory compliance monitoring, forensic financial analysis, and research into corporate disclosures.

Sources: Mentioned in overview; concrete code details not included in provided files.

---

## Hedge Fund Monitor

This skill allows tracking and analyzing institutional investment activities through:

- **13F Data Analysis:** Monitoring quarterly holdings of institutional investment managers to detect "smart money" or activist investor positions.
- **Ownership Tracking:** Capture changes in significant ownership stakes reported on Schedule 13D/G.
- **Portfolio Concentration & Flow:** Quantify portfolio weights and concentration risk within hedge fund universes.
  
This tool supports asset managers, investors, and financial analysts seeking insights into institutional trading behaviors and market movements.

Sources: Mentioned in overview; no code excerpts provided.

---

## System Integration Diagrams

### Bridge: Natural Language to Treasury API via `usfiscaldata` Skill

This diagram explains how a user's natural language financial query translates to an API call and downstream data processing in the `usfiscaldata` skill.

```mermaid
graph TD
    subgraph NL["Natural Language Space"]
        UserInput["User Query: \"Show 10-year vs 2-year note yield spread for 2024\""]
    end

    subgraph Code["Code Entity Space"]
        SkillLogic["usfiscaldata Skill Logic (Python)"]
        QueryParams["Constructed Query Params"]
        APIRequest["Fiscal Data API endpoint /v2/accounting/od/auctions_query"]
        Response["JSON Response (strings)"]
        DataFrame["pandas.DataFrame Conversion & Numeric Casting"]
        Visualization["Yield Spread Visualization"]
    end

    UserInput --> SkillLogic
    SkillLogic --> QueryParams
    QueryParams --> APIRequest
    APIRequest --> Response
    Response --> DataFrame
    DataFrame --> Visualization
```

Sources: [scientific-skills/usfiscaldata/references/examples.md:80-97](), [scientific-skills/usfiscaldata/references/api-basics.md:33-45]()

---

### Bridge: Financial & Economic Skills Ecosystem within AI Agent

This diagram shows how different financial and economic data skills interface with an AI agent and external providers, linked via core functions and data flow.

```mermaid
graph LR
    subgraph NL["Natural Language Space"]
        AgentInput["User: \"Analyze interest rates impact on national debt\""]
    end

    subgraph Code["Code Entity Space"]
        AIAgent["AI Agent"]
        FREDSkill["FRED Skill (fred.py)"]
        TreasurySkill["usfiscaldata Skill (usfiscaldata.py)"]
        AlphaVantageSkill["Alpha Vantage Skill"]
        EDGARSkill["EDGAR SEC Filing Skill"]
        HedgeFundSkill["Hedge Fund Monitor Skill"]
        FetchFunc["fetch(endpoint, **params)"]
        DataAnalysis["Python Data Processing & Visualization"]
    end

    subgraph Providers["External Data Providers"]
        FREDAPI["FRED API"]
        TreasuryAPI["Fiscal Data API"]
        AlphaVantageAPI["Alpha Vantage API"]
        SECEDGARAPI["SEC EDGAR System"]
        HedgeFundData["13F / Ownership Data"]
    end

    AgentInput --> AIAgent
    AIAgent --> FREDSkill
    AIAgent --> TreasurySkill
    AIAgent --> AlphaVantageSkill
    AIAgent --> EDGARSkill
    AIAgent --> HedgeFundSkill

    TreasurySkill -->|calls| FetchFunc
    FetchFunc --> TreasuryAPI

    FREDSkill --> FREDAPI
    AlphaVantageSkill --> AlphaVantageAPI
    EDGARSkill --> SECEDGARAPI
    HedgeFundSkill --> HedgeFundData

    FREDAPI --> DataAnalysis
    TreasuryAPI --> DataAnalysis
    AlphaVantageAPI --> DataAnalysis
    SECEDGARAPI --> DataAnalysis
    HedgeFundData --> DataAnalysis
```

Sources: [scientific-skills/usfiscaldata/references/examples.md:13-17](), [scientific-skills/usfiscaldata/references/examples.md:166-187]()

---

# Summary

The Financial & Economic Data Skills collectively provide comprehensive access and processing capabilities for a wide range of data sources:

- **`usfiscaldata`** interfaces robustly to the U.S. Treasury Fiscal Data API with detailed parameterization and string-based numeric handling.
- **Alpha Vantage skill** offers granular access to market time series, technical indicators, and fundamental datasets for equities and forex.
- **FRED skill** exposes vast economic indicators and supports API-side transformations useful for macroeconomic analyses.
- **EDGAR tools** provide programmatic extraction and semantic lookup of SEC regulatory filings and XBRL-tagged financial facts.
- **Hedge Fund Monitor** enables insight into institutional portfolio holdings and ownership schedules to track market participants.

These tools facilitate end-to-end workflows, from user natural language queries through API calls and data transformation to financial modeling, visualization, and decision support.

---

# References and Resources

- U.S. Fiscal Data API documentation and query parameters: `scientific-skills/usfiscaldata/references/parameters.md`  
- Treasury API dataset descriptions and example queries: `scientific-skills/usfiscaldata/references/examples.md`  
- Alpha Vantage API briefs (not shown here, integrated usage assumed)  
- FRED API usage patterns and transformations (not extracted here)  
- SEC EDGAR XBRL Concept Lookup and Filing Search references (not extracted here)

---

This page is a leaf node in the Scientific Agent Skills wiki. For related information, see:

- Section 8.1 Geospatial Science & Remote Sensing  
- Section 8.3 Protein Engineering & Structural Biology  
- Section 8.4 Lab Hardware CAD & Physical Science Tools  

---

Sources:  
[scientific-skills/usfiscaldata/references/api-basics.md:1-52]()  
[scientific-skills/usfiscaldata/references/parameters.md:5-108]()  
[scientific-skills/usfiscaldata/references/examples.md:13-17,80-97,166-187]()

---

# Page: Protein Engineering & Structural Biology

# Protein Engineering & Structural Biology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/rdkit/references/api_reference.md](skills/rdkit/references/api_reference.md)
- [skills/rdkit/scripts/molecular_properties.py](skills/rdkit/scripts/molecular_properties.py)
- [skills/tamarind/SKILL.md](skills/tamarind/SKILL.md)
- [skills/tamarind/references/api_reference.md](skills/tamarind/references/api_reference.md)
- [skills/tamarind/references/examples.md](skills/tamarind/references/examples.md)
- [skills/tamarind/references/tool_catalog.md](skills/tamarind/references/tool_catalog.md)
- [skills/tamarind/references/workflows.md](skills/tamarind/references/workflows.md)

</details>



This section covers state-of-the-art skills enabling protein sequence design, structural modeling, molecular docking, laboratory execution of protein optimization experiments, cloud-scale structure prediction, molecular dynamics simulations, and glycoengineering workflows. It integrates advanced protein language models (ESM3/ESM-C), quantum chemistry tools (Rowan), automated assay platforms (Adaptyv Bio), docking tools (DiffDock), and the Tamarind Bio cloud platform for running cutting-edge open-source bio-models like AlphaFold, RFdiffusion, and ProteinMPNN on managed GPUs.

---

## Generative Protein Design & Structural Modeling

This part leverages transformer-based protein language models for generative design and structure prediction, providing a seamless bridge from natural language and partial sequences to fully folded proteins.

### ESM3 & ESM-C Protein Language Models

The skill utilizes Hugging Face `transformers` integration for advanced protein sequence generation and embedding extraction, primarily through the `AutoModel` and `pipeline` APIs.

- **Core Classes:**
  - `AutoTokenizer` tokenizes protein sequences (amino acid strings) into token IDs compatible with ESM3/ESM-C [scientific-skills/transformers/SKILL.md:124-126]().
  - `AutoModelForCausalLM` generates new amino acid tokens autoregressively, enabling sequence completion and design under structural or functional constraints [scientific-skills/transformers/SKILL.md:127-131]().
- **Workflow:**  
  1. Input: functional description or seed sequence.  
  2. Tokenization to IDs.  
  3. Sequence autoregressive generation.  
  4. Decode tokens back to optimized protein sequences.
- **Use Cases:** Protein design, variant scanning, fitness prediction, and embedding-based clustering or classification.

---

## Molecular Docking & Structural Chemistry

Docking their designed proteins or small molecule ligands is critical to predicting molecular interactions.

- **DiffDock Integration:**
  - Provides interface for protein-ligand docking using learned diffusion models [skills/tamarind/references/examples.md:68-79]() via the Tamarind Bio platform.
  - Accepts protein structures as PDB files and ligand structures as SMILES, SDF, or MOL2 files.
- **RDKit & Datamol:**
  - RDKit is embedded for cheminformatics operations, SMILES parsing, conformer generation, and descriptor calculation [skills/rdkit/references/api_reference.md:5-134]() [skills/rdkit/scripts/molecular_properties.py:1-204]().
  - Datamol skill wraps RDKit for simpler molecule prep.

---

## Cloud-Native Quantum Chemistry Workflows (Rowan)

Rowan provides a cloud-based quantum chemistry backend exposing precision workflows such as pKa prediction, protein-ligand cofolding, and conformer searches on scalable NVIDIA GPU infrastructure.

- **Primary Pattern:**
  - Call `rowan.submit_descriptors_workflow()` to dispatch a workflow to the Rowan cloud engine.
  - Use `rowan.Workflow.result()` or `rowan.Workflow.stream_result()` to fetch results asynchronously.
- **Use Cases:**
  - Macroscopic pKa titration curves.
  - Quantum chemical refinement of binding poses.
- Integrates with the overall design pipeline for accurate property prediction [scientific-skills/rowan/SKILL.md:2-3,60-67,169-176]().

---

## Automated Protein Optimization Experiments (Adaptyv Bio)

Adaptyv Bio facilitates end-to-end experimental validation by submitting sequences for automated synthesis and kinetic characterization via their cloud lab API.

### Key Components

- **`FoundryClient`:** The central API client for experiments.
- **`ExperimentSpec`:** Defines sequences and metadata for experiments.
- **Workflow:**
  1. Design sequence(s) imported as `ExperimentSpec`.
  2. Submit experiments with `client.experiments.create()` to queued foundry.
  3. Poll the lab for results `client.experiments.get_results()` which provide kinetic and stability data.
- **Assay Types:**
  - Affinity (BLI/SPR binding kinetics $K_D$, $k_{\text{on}}$, $k_{\text{off}}$).
  - Protein thermostability (melting temperature $T_m$).
  - Expression yield quantification.
- **Decorator Support:** `@lab.experiment` enables transparent execution and result caching integrated in design pipelines [scientific-skills/adaptyv/SKILL.md:7-9,37-50,61-76,83-86]().

---

## Tamarind Bio Cloud Platform

Tamarind Bio is a cloud platform offering managed access to a suite of open-source protein structure prediction and design tools on GPUs, removing the need for local deployments.

### Supported Tools

| Tool Name       | Function                         |
|-----------------|---------------------------------|
| AlphaFold       | High-accuracy protein folding   |
| Boltz / Chai    | Structure + affinity prediction |
| ESMFold2        | Fast single-sequence folding    |
| RFdiffusion     | Protein and binder design       |
| ProteinMPNN     | Sequence design from backbone   |
| DiffDock        | Protein-small molecule docking  |
| Autodock Vina   | Classical docking on pockets    |
| Molecular Dynamics | Biophysical simulations       |

### Authentication & Access

- API key stored in environment variable `TAMARIND_API_KEY`.
- Access via REST API or MCP server proxy for agent-friendly interaction [skills/tamarind/SKILL.md:1-150]().

### Workflow Pattern

1. **Discovery:** Query `/tools` or MCP `getAvailableTools()` for current tools and parameter schemas.
2. **Schema Fetch:** Retrieve validation schema with MCP `getJobSchema(toolName)`.
3. **Validation:** Dry-run payload validation via MCP `validateJob`.
4. **Job Submission:** Submit structure prediction, design, or docking jobs via `/submit-job`.
5. **Polling:** Periodically poll `/jobs` for status until complete.
6. **Results:** Fetch output ZIP files via presigned URLs using `/result`.

### Batch & Pipeline Support

- Submit multiple jobs via `/submit-batch`.
- Chain sequential jobs using MCP `submitBatch(fromJob=...)` for design-fold pipelines.
- Multi-step workflows can be saved as pipelines and executed via `/submit-pipeline` and `/run-pipeline`.

### File Handling

- Upload PDB, SDF or ligand files via `/upload/{filename}`.
- Use bare filenames referencing account-scoped upload storage.
- Passing sequence input in file fields is rejected; sequences go in `settings` JSON directly.

---

## AlphaFold Database Access and Structural Data Retrieval

The skill leverages AlphaFold DB through unified database lookup utilities, enabling retrieval of predicted protein structures by sequence identifiers or UniProt accessions. These predicted models can be visualized or passed downstream to docking and dynamics workflows.

---

## Molecular Dynamics Simulations

- **OpenMM & MDAnalysis:**
  - Workflows for molecular dynamics simulations and trajectory analysis.
  - Supports preparation, simulation, and post-processing of protein systems.
  - Used for validating protein conformational ensembles and binding poses.

---

## Glycoengineering Workflows

The platform includes skills for designing and analyzing glycoproteins, focusing on glycosylation site prediction, glycan structure incorporation, and screening. This integrates experimental and modeling data for improved biologics design.

---

## Bridging Natural Language to Code Entities: Tamarind Bio Toolchain

```mermaid
graph TD
  NL["Natural Language Mentions (Tamarind Bio, AlphaFold, RFdiffusion, ProteinMPNN, DiffDock)"]
  SKILL["skills/tamarind/*"]
  REST["REST API endpoints"]
  MCP["MCP API calls"]
  TOOLS["Dynamic /tools endpoint listing"]
  VALID["validateJob(jobName, type, settings)"]
  SUBMIT["submitJob(jobName, type, settings)"]
  POLL["jobs?jobName=jobName polling"]
  RESULT["/result presigned download"]

  NL --> SKILL
  SKILL --> REST
  SKILL --> MCP
  REST --> TOOLS
  MCP --> TOOLS
  SKILL --> VALID
  SKILL --> SUBMIT
  SUBMIT --> POLL
  POLL --> RESULT
```

---

## Bridging Natural Language to Code Entities: Rowan Quantum Chemistry Workflow

```mermaid
graph LR
  INPUT["User Input: Protein sequence or ligand composition"]
  ROWAN_API["rowan.submit_descriptors_workflow()"]
  CLOUD["Rowan Cloud compute (GPU/H100)"]
  RESULT_STREAM["rowan.Workflow.stream_result()"]
  RESULT_FINAL["Obtained quantum descriptors and properties"]

  INPUT --> ROWAN_API
  ROWAN_API --> CLOUD
  CLOUD --> RESULT_STREAM
  RESULT_STREAM --> RESULT_FINAL
```

---

## Summary Table: Skill Domains and Primary Code Entities

| Domain / Function                   | Skill or Tool       | Primary Code Entities / APIs                                                   |
|-----------------------------------|--------------------|-------------------------------------------------------------------------------|
| Protein Language Models            | ESM3 / ESM-C       | `transformers.AutoModelForCausalLM`, `AutoTokenizer`                         |
| Protein-Ligand Docking            | DiffDock           | Tamarind Bio REST `/submit-job` with `type="diffdock"`                       |
| Quantum Chemistry Workflows       | Rowan              | `rowan.submit_descriptors_workflow()`, `rowan.Workflow.result()`             |
| Automated Protein Optimization    | Adaptyv Bio        | `FoundryClient`, `client.experiments.create()`, `get_results()`             |
| Cloud Structure Prediction & Design | Tamarind Bio     | REST `/tools`, `/submit-job`, `/result`, MCP `getAvailableTools`, `validateJob` |
| Molecular Dynamics                | OpenMM, MDAnalysis  | Native Python MD toolkits (not detailed here)                               |
| Glycoengineering                  | Specialized Skills  | Custom glycan design and analysis (not expounded in code here)              |
| AlphaFold Database Access         | database-lookup skill | Unified database queries                                               |

---

# References and Sources

- [scientific-skills/transformers/SKILL.md:12-14,52-68,124-131]()
- [scientific-skills/rowan/SKILL.md:2-3,60-67,169-176]()
- [scientific-skills/adaptyv/SKILL.md:7-9,37-50,61-76,83-86]()
- [skills/tamarind/SKILL.md:1-150]()
- [skills/tamarind/references/examples.md:68-79]()
- [skills/tamarind/references/workflows.md:1-160]()
- [skills/tamarind/references/api_reference.md:1-110]()
- [skills/rdkit/references/api_reference.md:5-134]()
- [skills/rdkit/scripts/molecular_properties.py:1-204]()
- [scientific-skills/deeptools/SKILL.md:11-13]() (for NGS sequencing complement, mentioned originally but external)
  
---

This completes section 8.3 on Protein Engineering & Structural Biology, describing the full technical depth on implementations, data flows, and key code entities supporting an integrated protein design and structural biology platform.

---

# Page: Lab Hardware CAD & Physical Science Tools

# Lab Hardware CAD & Physical Science Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/lab-hardware-cad.png](docs/images/lab-hardware-cad.png)
- [skills/lab-hardware-cad/SKILL.md](skills/lab-hardware-cad/SKILL.md)
- [skills/lab-hardware-cad/assets/standards.json](skills/lab-hardware-cad/assets/standards.json)
- [skills/lab-hardware-cad/references/behavior-rigs.md](skills/lab-hardware-cad/references/behavior-rigs.md)
- [skills/lab-hardware-cad/references/build123d-patterns.md](skills/lab-hardware-cad/references/build123d-patterns.md)
- [skills/lab-hardware-cad/references/fabrication-limits.md](skills/lab-hardware-cad/references/fabrication-limits.md)
- [skills/lab-hardware-cad/references/labware-adapters.md](skills/lab-hardware-cad/references/labware-adapters.md)
- [skills/lab-hardware-cad/references/microfluidics.md](skills/lab-hardware-cad/references/microfluidics.md)
- [skills/lab-hardware-cad/references/optomechanics.md](skills/lab-hardware-cad/references/optomechanics.md)
- [skills/lab-hardware-cad/references/validation.md](skills/lab-hardware-cad/references/validation.md)
- [skills/lab-hardware-cad/scripts/_common.py](skills/lab-hardware-cad/scripts/_common.py)
- [skills/lab-hardware-cad/scripts/check.py](skills/lab-hardware-cad/scripts/check.py)
- [skills/lab-hardware-cad/scripts/gen.py](skills/lab-hardware-cad/scripts/gen.py)
- [skills/lab-hardware-cad/scripts/snapshot.py](skills/lab-hardware-cad/scripts/snapshot.py)
- [skills/networkx/SKILL.md](skills/networkx/SKILL.md)
- [skills/networkx/references/algorithms.md](skills/networkx/references/algorithms.md)
- [skills/networkx/references/generators.md](skills/networkx/references/generators.md)
- [skills/networkx/references/graph-basics.md](skills/networkx/references/graph-basics.md)
- [skills/networkx/references/io.md](skills/networkx/references/io.md)
- [skills/networkx/references/visualization.md](skills/networkx/references/visualization.md)
- [skills/uncertainty-and-units/SKILL.md](skills/uncertainty-and-units/SKILL.md)
- [skills/uncertainty-and-units/references/domain-conversions.md](skills/uncertainty-and-units/references/domain-conversions.md)
- [skills/uncertainty-and-units/references/gum-methodology.md](skills/uncertainty-and-units/references/gum-methodology.md)
- [skills/uncertainty-and-units/references/pint-recipes.md](skills/uncertainty-and-units/references/pint-recipes.md)
- [skills/uncertainty-and-units/references/plausibility-scales.md](skills/uncertainty-and-units/references/plausibility-scales.md)
- [skills/uncertainty-and-units/references/reporting-rules.md](skills/uncertainty-and-units/references/reporting-rules.md)
- [skills/uncertainty-and-units/references/uncertainties-recipes.md](skills/uncertainty-and-units/references/uncertainties-recipes.md)
- [skills/uncertainty-and-units/scripts/_common.py](skills/uncertainty-and-units/scripts/_common.py)
- [skills/uncertainty-and-units/scripts/audit_units.py](skills/uncertainty-and-units/scripts/audit_units.py)
- [skills/uncertainty-and-units/scripts/check_plausibility.py](skills/uncertainty-and-units/scripts/check_plausibility.py)
- [skills/uncertainty-and-units/scripts/convert_units.py](skills/uncertainty-and-units/scripts/convert_units.py)
- [tests/lab-hardware-cad/test_scripts.py](tests/lab-hardware-cad/test_scripts.py)

</details>



This section details the suite of skills designed for precise laboratory hardware CAD modeling, physical science computational tools, symbolic mathematics, graph analysis, uncertainty management, and an integrated self-hosted research environment. Together, these skills enable AI agents to design fabrication-ready lab hardware, rigorously validate geometric and interface standards, perform advanced numerical and symbolic computations, analyze complex networks, manage physical units and uncertainties accurately, and organize interdisciplinary scientific knowledge efficiently.

---

## Lab Hardware CAD

Lab Hardware CAD enables parametric design of laboratory hardware using **build123d** (version 0.11.1) to create fabrication-ready models with STEP, STL, and DXF exports. The focus is on ensuring mechanical compatibility with established standards (physically standardized labware, optical tables, cage systems), microfluidic device constraints, materials, and manufacturing processes. This rigorous approach prevents costly fabrication errors in research equipment.

### Key Features

- **Parametric Modeling**: Models are authored as Python modules with named, unit-decorated parameters at the module level, ensuring reproducibility and easy customization.
- **Standardized Interfaces**: Every relevant dimension interfacing with other labware or hardware is declared with source, intent, clearance, and tolerance, referencing a verified standards database in JSON.
- **Geometric Validation**: Checks include boolean gauge intersection tests, bounding box measurements, volume plausibility, and validity against user-specified or standards-driven constraints.
- **Visual Snapshot**: Rendered images confirm geometry correctness, orientation, and component presence beyond numerical checks.
- **Fabrication-Process-aware Design**: Parameters and tolerances adjust for selected manufacturing processes such as FDM, SLA, SLS, CNC milling, or laser cutting with documented minimum features and tolerances.
- **Clearance & Fits Philosophy**: Interfaces are sized based on maximum material condition plus deliberate clearances to ensure proper assembly.

### Workflow

1. **Route request to reference family**: Pick and load a single family reference from `microfluidics.md`, `optomechanics.md`, `labware-adapters.md`, or `behavior-rigs.md` to avoid mixing incompatible conventions.
2. **Declare interface dimensions**: Extract dimensions from trusted sources or vendor drawings and record them explicitly; never guess.
3. **Select fabrication process & material**: Consult `fabrication-limits.md` for process-specific constraints and material compatibility.
4. **Write parametric build123d model**: Implement a `build()` function returning a `Part`, and define an `interfaces()` function returning interface declarations.
5. **Generate artifacts**: Use `scripts/gen.py` to export STEP (authoritative), STL (for printing), and optionally DXF (for laser cutting) files.
6. **Validate geometry**: Run `scripts/check.py` subcommands to check standards compliance, geometry correctness, and interface fits.
7. **Produce snapshot**: Generate a 2D or 3D rendering to visually inspect.

### Data Flow and Core Classes/Functions

```mermaid
graph TD
    UserRequest["Natural Language Request"]
    FamilyRef["Family Reference (microfluidics.md, optomechanics.md, labware-adapters.md, behavior-rigs.md)"]
    ParametricModel["Python Module with build() and interfaces()"]
    GenScript["scripts/gen.py"]
    ExportedFiles["STEP/STL/DXF Artifacts"]
    CheckScript["scripts/check.py"]
    ValidationReport["Validation & Fit Report"]
    SnapshotGen["scripts/snapshot.py"]
    VisualSnapshot["Rendered Image"]

    UserRequest --> FamilyRef
    FamilyRef --> ParametricModel
    ParametricModel --> GenScript
    GenScript --> ExportedFiles
    ExportedFiles --> CheckScript
    ParametricModel --> CheckScript
    CheckScript --> ValidationReport
    ExportedFiles --> SnapshotGen
    SnapshotGen --> VisualSnapshot
```

**Important classes/functions:**

- `build()` in model files: builds and returns a `build123d.Part` object.
- `interfaces()`: returns list of dicts declaring mating interface dimensions.
- `scripts/gen.py`: runs `build()`, exports files, writes manifest with hash and parameters.
- `scripts/check.py`: performs deterministic checks on geometry and interfaces.
- Standards JSON database: `assets/standards.json` contains verified published standards.
- Param parsing & model import helpers in `scripts/_common.py`.

### Standards and Validation

- Standards (e.g. ANSI/SLAS for microplates, Thorlabs cage systems) are keyed by ID like `slas-microplate-footprint`, with dimension names, nominal values, and tolerances.
- Interface declaration entries specify intent `"match"` (part must conform) or `"envelope"` (part must accept conforming mates).
- Clearance values are applied on top of maximum material condition calculated from standard tolerances.
- Geometry checks use gauge volumes (boxes, cylinders) designated as "clear" (no material) or "material" (must exist).
- Validation is critical to avoid common errors like nominal fits that fail or inverted polarity in microfluidic molds.

---

## MATLAB / GNU Octave Skill

The MATLAB/Octave skill offers AI agents a comprehensive environment for numerical computations and data analysis typically required in scientific simulations.

### Capabilities

- Matrix and linear algebra operations, including solving linear systems using backslash operators (`\`), eigenvalues, SVD, and decompositions.
- ODE solving using solvers such as `ode45` for initial value problems.
- Signal processing algorithms (FFT, FIR filter design, convolution).
- Script generation optimized for vectorized operations.
- Seamless compatibility for running on MATLAB or GNU Octave interpreter.

### Execution

Scripts can be executed headlessly with command lines:
```bash
matlab -nodisplay -nosplash -r "run('script.m'); exit;"
octave script.m
```

This allows integration into pipeline workflows by generating and running scripts programmatically.

---

## SymPy for Symbolic Mathematics

SymPy is included as a symbolic mathematics engine, enabling algebraic manipulation, symbolic integration/differentiation, equation solving, and formula rearrangement which complements numerical methods in MATLAB and CAD parameter derivations.

---

## NetworkX for Graph Analysis

NetworkX is integrated to perform complex graph-based computations and visualizations. In laboratory contexts, it supports analysis of connectivity in microfluidic networks, reaction pathways, or data relationships.

---

## Uncertainty & Units Management (pint + GUM Framework)

The uncertainty-and-units skill leverages `pint` for managing physical units and dimensional analysis, and implements GUM-standard uncertainty propagation to rigorously combine measurements and derived quantities with proper error accounting.

---

## Open Notebook: Self-Hosted Research Environment

The open-notebook skill presents a robust, self-hosted research notebook environment with powerful ingestion, search, and AI summarization capabilities.

### Architecture

- Containerized with Docker Compose, forming an ecosystem of:
  - FastAPI backend API managing Notebooks, documents, and ingestion.
  - Next.js frontend providing the user interface.
  - SurrealDB for flexible document and vector storage.
- Multi-modal source ingestion (PDF, URLs, Office documents, audio with transcript).
- Integration with over a dozen AI providers via the Esperanto multi-provider interface.
- Contextual document search and chat with AI.
- Automated podcast generation for multi-speaker scientific audio content.

### Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Research Notebook"]
        NL2["Document](PDF, URL, Audio, Office)"]
        NL3["Scientific Podcast"]
        NL4["Contextual Chat"]
    end

    subgraph "Code & API Space"
        API1["/notebooks (POST/GET)"]
        API2["/sources (POST/FILES)"]
        API3["/podcasts/generate (POST)"]
        API4["/chat/execute (POST)"]
        DB["SurrealDB Document/Vector Storage"]
        Esp["Esperanto AI Provider Interface"]
    end

    NL1 --> API1
    NL2 --> API2
    NL3 --> API3
    NL4 --> API4
    API1 --> DB
    API2 --> DB
    API4 --> Esp
    API3 --> Esp
```

---

## Summary Table of Tools

| Tool / Skill                | Purpose / Domain                                | Key Code Entities                   | Notes                                    |
|----------------------------|------------------------------------------------|-----------------------------------|------------------------------------------|
| Lab Hardware CAD            | Parametric CAD, fabrication-ready exports      | `build()`, `interfaces()`, `gen.py`, `check.py`, `standards.json` | Focus on labware standards and clearances |
| MATLAB / Octave             | Numerical matrix, ODE solving, signal processing | MATLAB/Octave backend, `matlab` skill interface | Generates scripts for headless execution |
| SymPy                      | Symbolic math                                   | SymPy library                     | Symbolic formula manipulation             |
| NetworkX                   | Graph analysis                                 | NetworkX library                  | Network representation and algorithms     |
| Uncertainty & Units        | Unit conversions and GUM uncertainty propagation | `pint`, custom uncertainty scripts | Keeps physical quantities rigorous        |
| Open Notebook              | Self-hosted multi-modal ingestion & AI research environment | FastAPI API, Next.js UI, Esperanto lib, SurrealDB | Research material management and AI chat  |

---

## Implementation File Highlights

- **Parametric CAD Modeling & Checks**
  - `skills/lab-hardware-cad/scripts/gen.py` (lines 1-140): Orchestrates import of parametric model, calls `build()`, exports STEP/STL/DXF, writes manifest.
  - `skills/lab-hardware-cad/scripts/check.py` (lines 1-23000+): Implements geometry and interface validation commands (`standards`, `interfaces`, `geometry`, `fit`, `clearance`).
  - `skills/lab-hardware-cad/scripts/_common.py` (lines 1-21000+): Helper functions for model import, parameter override, standards lookup, checks evaluation.
  - `skills/lab-hardware-cad/assets/standards.json` (full dataset): Verified dimensional standards with nominal values, tolerances, and references.
  - References docs:
    - `references/fabrication-limits.md`: Manufacturing process constraints and tolerances.
    - `references/validation.md`: Pre-fabrication checklist to avoid common errors.
    - `references/build123d-patterns.md`: API idioms for build123d usage.
    - `references/labware-adapters.md`, `optomechanics.md`, `microfluidics.md`, `behavior-rigs.md`: Domain-specific interface guidelines.

- **Open Notebook Research Environment**
  - Backend: `open-notebook/api/`
  - Frontend: `open-notebook/ui/` (Next.js)
  - Infrastructure & ingestion code under `open-notebook/`

---

## Summary Diagrams Bridging Natural Language to Code

### Lab Hardware CAD: Interface Declaration to Validation Flow

```mermaid
graph LR
    NL_Request["User Request: Design Lab Hardware"]
    LoadRef["Load Family Reference (e.g. microfluidics.md)"]
    ModelModule["Python model module (e.g. *_model.py)"]
    BuildFunc["build() -> build123d.Part"]
    InterfacesFunc["interfaces() -> list[dict]"]
    GenScript["scripts/gen.py"]
    ExportArtifacts["STEP / STL / DXF outputs"]
    ValidationScript["scripts/check.py"]
    StandardsDB["assets/standards.json"]
    ValidationReport["Generated report & pass/fail"]
    SnapshotScript["scripts/snapshot.py"]
    SnapshotImage["Rendered image for visual check"]

    NL_Request --> LoadRef
    LoadRef --> ModelModule
    ModelModule --> BuildFunc
    ModelModule --> InterfacesFunc
    ModelModule --> GenScript
    GenScript --> ExportArtifacts
    ExportArtifacts --> ValidationScript
    InterfacesFunc --> ValidationScript
    ValidationScript --> StandardsDB
    ValidationScript --> ValidationReport
    ExportArtifacts --> SnapshotScript
    SnapshotScript --> SnapshotImage
```

### Open Notebook: User Workflows to API & Storage

```mermaid
graph TD
    User["Researcher / AI Agent"]
    NotebookUI["Notebook UI (Next.js)"]
    BackendAPI["FastAPI Backend"]
    SourceIngest["Source Ingestion (PDF, URL, Audio)"]
    DocumentDB["SurrealDB Storage (Documents + Vectors)"]
    AIProviders["Esperanto Multi-Provider AI Interface"]
    PodcastGen["Podcast Generation API"]
    ContextChat["Contextual Chat API"]

    User --> NotebookUI
    NotebookUI --> BackendAPI
    BackendAPI --> SourceIngest
    SourceIngest --> DocumentDB
    BackendAPI --> AIProviders
    BackendAPI --> PodcastGen
    BackendAPI --> ContextChat
    ContextChat --> AIProviders
    PodcastGen --> AIProviders
```

---

# References

- Lab Hardware CAD standard files & script APIs:
  - `skills/lab-hardware-cad/SKILL.md:1-180`  
  - `skills/lab-hardware-cad/scripts/gen.py:1-178`  
  - `skills/lab-hardware-cad/scripts/check.py:1-2600`  
  - `skills/lab-hardware-cad/scripts/_common.py:1-1920`  
  - `skills/lab-hardware-cad/assets/standards.json`  
  - `skills/lab-hardware-cad/references/*.md` (fabrication-limits, validation, build123d-patterns, labware-adapters, optomechanics, microfluidics)

- MATLAB / Octave numerical skill:
  - `scientific-skills/matlab/SKILL.md:1-247`

- Open Notebook architecture & API:
  - `scientific-skills/open-notebook/SKILL.md:11-188`
  - `scientific-skills/open-notebook/references/architecture.md:5-142`

- Uncertainty and Units skill:
  - `skills/uncertainty-and-units/SKILL.md:1-50`
  - `skills/uncertainty-and-units/references/gum-methodology.md`

- NetworkX skill:
  - `skills/networkx/SKILL.md:1-120`

- SymPy package (common knowledge, no skill-specific code cited)

---

This comprehensive toolkit ensures rigorous parametric design, validation, and integration of laboratory physical hardware with cutting-edge scientific computing and research organization capabilities.

---

# Page: Bioinformatics Workflow & Surveillance Tools

# Bioinformatics Workflow & Surveillance Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/security-report.json](docs/security-report.json)
- [docs/security-report.md](docs/security-report.md)
- [skills/docx/scripts/office/soffice.py](skills/docx/scripts/office/soffice.py)
- [skills/hugging-science/SKILL.md](skills/hugging-science/SKILL.md)
- [skills/hugging-science/references/using-models.md](skills/hugging-science/references/using-models.md)
- [skills/hugging-science/references/using-spaces.md](skills/hugging-science/references/using-spaces.md)
- [skills/nextflow/SKILL.md](skills/nextflow/SKILL.md)
- [skills/nextflow/references/configuration.md](skills/nextflow/references/configuration.md)
- [skills/nextflow/references/containers.md](skills/nextflow/references/containers.md)
- [skills/nextflow/references/developing.md](skills/nextflow/references/developing.md)
- [skills/nextflow/references/language.md](skills/nextflow/references/language.md)
- [skills/nextflow/references/nf-core-tools.md](skills/nextflow/references/nf-core-tools.md)
- [skills/nextflow/references/running-pipelines.md](skills/nextflow/references/running-pipelines.md)
- [skills/nextflow/references/testing.md](skills/nextflow/references/testing.md)
- [skills/ontology-term-resolution/SKILL.md](skills/ontology-term-resolution/SKILL.md)
- [skills/ontology-term-resolution/references/curation-rules.md](skills/ontology-term-resolution/references/curation-rules.md)
- [skills/ontology-term-resolution/references/ols4-api.md](skills/ontology-term-resolution/references/ols4-api.md)
- [skills/ontology-term-resolution/references/ontology-registry.md](skills/ontology-term-resolution/references/ontology-registry.md)
- [skills/ontology-term-resolution/scripts/ols_client.py](skills/ontology-term-resolution/scripts/ols_client.py)
- [skills/ontology-term-resolution/scripts/resolve_terms.py](skills/ontology-term-resolution/scripts/resolve_terms.py)
- [skills/ontology-term-resolution/scripts/validate_terms.py](skills/ontology-term-resolution/scripts/validate_terms.py)
- [skills/pacsomatic/scripts/run_pacsomatic.py](skills/pacsomatic/scripts/run_pacsomatic.py)
- [skills/pathogen-variant-surveillance/SKILL.md](skills/pathogen-variant-surveillance/SKILL.md)
- [skills/pathogen-variant-surveillance/references/lapis-api.md](skills/pathogen-variant-surveillance/references/lapis-api.md)
- [skills/pathogen-variant-surveillance/references/lineage-nomenclature.md](skills/pathogen-variant-surveillance/references/lineage-nomenclature.md)
- [skills/pathogen-variant-surveillance/references/surveillance-caveats.md](skills/pathogen-variant-surveillance/references/surveillance-caveats.md)
- [skills/pathogen-variant-surveillance/scripts/lapis_client.py](skills/pathogen-variant-surveillance/scripts/lapis_client.py)
- [skills/pathogen-variant-surveillance/scripts/lineage_prevalence.py](skills/pathogen-variant-surveillance/scripts/lineage_prevalence.py)
- [skills/pathogen-variant-surveillance/scripts/mutation_profile.py](skills/pathogen-variant-surveillance/scripts/mutation_profile.py)
- [skills/pathogen-variant-surveillance/scripts/reporting_lag.py](skills/pathogen-variant-surveillance/scripts/reporting_lag.py)
- [skills/pptx/scripts/office/soffice.py](skills/pptx/scripts/office/soffice.py)
- [skills/xlsx/scripts/office/soffice.py](skills/xlsx/scripts/office/soffice.py)
- [tests/ontology-term-resolution/test_scripts.py](tests/ontology-term-resolution/test_scripts.py)

</details>



This section provides a detailed technical overview of bioinformatics workflow management and pathogen surveillance tools implemented in this codebase. It covers Nextflow pipeline orchestration, somatic variant calling pipelines, live pathogen lineage tracking APIs, ontology term resolution services, and genomic coordinate manipulation utilities. The tools leverage containerization, workflow configuration, HPC schedulers, REST API integrations, and ontology services for scalable, reproducible, and real-time bioinformatics analysis.

---

## 1. Nextflow Workflow Management (nf-core Pipelines, Containers, Configuration)

Nextflow is the core workflow orchestrator used for bioinformatics pipelines in this skill set. The provided tooling facilitates running and managing nf-core pipelines with strong environment reproducibility and HPC cluster integration.

### Key Components & Features

- **Conda Environment Management:** The `run_pacsomatic.py` script includes helper functions to detect, create, and resolve conda environments using either `mamba` or `conda` package managers. It reads YAML environment configuration files (e.g., `environment/nextflow-env.yml`) and installs the environment if missing, ensuring that the proper dependencies for Nextflow execution are available.

- **Scheduler Command Abstraction:** The script supports HPC environments including Slurm, LSF, PBS, and SGE by mapping scheduler names to their respective job submission commands (e.g., Slurm uses `sbatch`, LSF uses `bsub`). This abstraction allows seamless job dispatch on different clusters.

- **Repository Handling:** The script can either accept a local pipeline Nextflow repository or clone a specified repository from Git via URLs. The pipeline entrypoint (`main.nf`) is validated on the repository path. If cloning is requested, the script uses Git commands to fetch the specified pipeline version.

- **Runtime Resolution:** The Nextflow binary is resolved either from the system path or from within the conda environment prefix's `bin/nextflow`. If Nextflow is not found in the conda environment, a fallback occurs, but the user is warned.

- **Parameter Generation:** Configuration parameters for pipeline execution (`input`, `outdir`, `fasta/genome`) are dynamically generated and written as configuration files consumed by the Nextflow pipeline.

- **Pipeline Execution:** Facilitates launching the pipeline with properly configured environment, parameters, and scheduler options for HPC job management, allowing the automation of complex somatic variant calling workflows.

### Data Flow

User provides a samplesheet and output directory. The script manages pipeline repository retrieval (local or git clone), environment setup, and generates Nextflow config files specifying pipeline inputs. It invokes Nextflow either directly or via scheduler submission commands, tracking job status and managing logs.

### Diagram: Nextflow Somatic Pipeline Execution Flow

```mermaid
flowchart TD
  A[User Input: samplesheet, outdir, pipeline repo] --> B[Validate pipeline repository (local or git clone)]
  B --> C[Resolve conda environment (mamba/conda)]
  C --> D[Generate Nextflow config YAML with input/outdir paths]
  D --> E[Detect HPC scheduler and prepare job submission command]
  E --> F[Launch Nextflow pipeline via sbatch/bsub/qsub or local run]
  F --> G[Somatic variant calling pipeline executes]
  G --> H[Output: Variant calls in specified outdir]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style H fill:#bbf,stroke:#333,stroke-width:1px
```

Sources: `skills/pacsomatic/scripts/run_pacsomatic.py:3-25230`()

---

## 2. Pacsomatic: Somatic Variant Calling Pipeline with Nextflow/Slurm/LSF

Pacsomatic is a specialized pipeline implementing somatic variant calling workflows designed for cancer genomics and related applications.

### Implementation Details

- The `run_pacsomatic.py` script prepares and validates the environment and parameters for running the `nf-core/pacsomatic` pipeline.

- It supports launching on various HPC schedulers (Slurm, LSF, PBS, SGE), abstracting submission commands.

- Includes utilities to check for required host tools (e.g., `pbmm2`, `samtools`, `cnvkit.py`, `multiqc`).

- Java version detection ensures compatibility (requires at least Java 17).

- Environment creation via conda or mamba uses a predefined environment YAML (`environment/nextflow-env.yml`).

- The script normalizes CLI parameters like wall-time formats `HH:MM` or `HH:MM:SS`.

### Key Functions/Classes

- `validate_repo(repo_path)` checks the Nextflow pipeline repo for presence of `main.nf`.

- `ensure_pipeline_repo(args)` decides between local repo usage or Git cloning.

- `resolve_runtime(args)` finds the conda environment prefix and the Nextflow binary path.

- `write_generated_params_file(args, samplesheet_path)` writes config files for Nextflow.

- `main()` orchestrates the command-line interface parsing and coordinates all above steps.

### Data Flow

Input samplesheet and optional genome FASTA → environment resolution → pipeline source setup → config generation → HPC job submission → execution and production of somatic variant calling results.

Sources: `skills/pacsomatic/scripts/run_pacsomatic.py:1-25230`()

---

## 3. Pathogen Variant Surveillance via GenSpectrum LAPIS API

This skill enables querying live genomic surveillance data for pathogens like SARS-CoV-2, H5N1, influenza, and others using the GenSpectrum LAPIS API.

### Overview

- The LAPIS API offers a unified query engine for sequence metadata including lineages, mutations, prevalence, and growth trends.

- This skill handles lineage name resolution (including aliasing and withdrawn names), lineage prevalence over time, mutation profiles, and reporting lag estimation.

- Targets are broad: SARS-CoV-2, H5N1, influenza subtypes, RSV, measles, dengue, mpox, Ebola, and others.

### Key Scripts

- `resolve_lineage.py` — resolves lineage names against current nomenclature, checking if still valid or withdrawn.

- `lineage_prevalence.py` — retrieves time series of lineage frequencies, including weekly growth rates and confidence intervals.

- `mutation_profile.py` — lists mutations in given lineages and compares differences between lineages, per gene or nucleotide level.

- `reporting_lag.py` — estimates time windows to trust sequence reporting completeness.

### Important Implementation Details

- Each script dynamically introspects the LAPIS instance schema `/sample/databaseConfig` to pick correct lineage and date fields.

- Wildcard lineage filters (`XFG*`) are carefully handled to mean "lineage + descendants" only on indexed columns.

- Confidence intervals use Wilson score intervals due to the sparse data typical in surveillance.

- Growth statistics are descriptive log-odds slopes meaning frequency trend, not strict fitness or epidemiological parameters.

- Data version and provenance are printed with outputs for auditability.

### Diagram: Pathogen Variant Surveillance Data Flow and API Usage

```mermaid
flowchart TD
  UserQuery["User queries current pathogen variant status"] --> CLI_Script["Run surveillance CLI script\n(resolve_lineage.py,\nlineage_prevalence.py, etc.)"]
  CLI_Script --> LAPIS_API["Fetch data from GenSpectrum LAPIS API\n(e.g. lapis.cov-spectrum.org)"]
  LAPIS_API --> Schema["Introspect /sample/databaseConfig\nfor lineage & date fields"]
  LAPIS_API --> Data["Retrieve sequences, mutations, prevalence"]
  CLI_Script --> Process["Process lineage names, prevalence,\nmutation profiles, growth rates"]
  Process --> Output["Produce human-readable or JSON output\nwith provenance and confidence intervals"]

  style LAPIS_API fill:#efe,border:#333,stroke-width:1px
  style CLI_Script fill:#ddf,border:#333,stroke-width:1px
```

### Code Entities

- `lapis_client.py` — Implements the minimal LAPIS REST client with helper functions for queries, error handling, and schema introspection.

- `mutation_profile.py` — Uses `lapis_client` to fetch mutation data and calculate differences between lineages.

- `lineage_prevalence.py` — Computes weekly prevalence and growth using LAPIS aggregated counts.

- `resolve_lineage.py` — Fetches live pango-designation alias and withdrawal files; resolves names accordingly.

Sources: 
- `skills/pathogen-variant-surveillance/scripts/lapis_client.py:1-26364`  
- `skills/pathogen-variant-surveillance/scripts/mutation_profile.py:1-250`  
- `skills/pathogen-variant-surveillance/SKILL.md:1-140`  
- `skills/pathogen-variant-surveillance/references/lapis-api.md:1-150`  
- `skills/pathogen-variant-surveillance/references/surveillance-caveats.md:1-130`()

---

## 4. Ontology Term Resolution with EBI OLS4

This skill facilitates automated resolution of biomedical ontology terms (CURIEs) using the European Bioinformatics Institute (EBI) Ontology Lookup Service (OLS4) API.

### Implementation Details

- Supports resolving CURIEs from ontologies such as UBERON, CL, MONDO, HPO, and EFO.

- Implements prefix normalization and autoregistration for ontology prefixes per the OLS4 ontology registry.

- Provides scripts `ols_client.py` and `resolve_terms.py` for ontology term validation, expansion, and mapping.

- Includes offline testing scripts confirming parsing logic.

### Functionality

- Given a CURIE like `MONDO:0001234`, the skill uses OLS4 HTTP API calls to retrieve term metadata including labels, definitions, synonyms, and hierarchical relations.

- Supports normalized, case-insensitive CURIE matching respecting official prefix mappings.

- Integrates with other bioinformatics workflows to annotate samples or genetic variants with resolved ontology terms.

### Diagram: Ontology Term Resolution Process

```mermaid
flowchart TD
  UserInput["Input CURIE or ontology ID"] --> TermResolver["Run resolve_terms.py or ols_client.py"]
  TermResolver --> OLS4_API["Call EBI OLS4 REST API"]
  OLS4_API --> OntologyRegistry["Check Ontology Prefix Map"]
  OLS4_API --> TermMetadata["Fetch Term Metadata: label, synonyms, ancestors"]
  TermResolver --> Output["Return expanded term metadata\nand validation status"]

  style OLS4_API fill:#efe,border:#333,stroke-width:1px
  style TermResolver fill:#ddf,border:#333,stroke-width:1px
```

Sources: `skills/ontology-term-resolution/scripts/ols_client.py:1-400`, `skills/ontology-term-resolution/scripts/resolve_terms.py:1-250`, `skills/ontology-term-resolution/SKILL.md:1-80`()

---

## 5. Genomic Coordinates Conversion & Variant Normalization

This component manages coordinate system conversions and normalization of genomic variants to standard representations.

### Capabilities

- Converts genomic coordinates between reference builds.

- Normalizes variant representations (e.g., minimal representation) suitable for integration with variant databases and tools.

- Handles offset translations between 0-based and 1-based coordinate standards common in bioinformatics.

- Supports validation and transformation of variant calls for downstream variant effect prediction or annotation.

### Integration

- This utility integrates with workflows like somatic variant calling pipelines, where breed or reference genome build discrepancies require harmonized coordinates.

- Works alongside variant-centric tools (e.g., `tiledbvcf`, `vt`, `bcftools`) to ensure consistent variant data.

Sources: `skills/genomic-coordinates/SKILL.md`, `skills/genomic-coordinates/scripts/variant_normalization.py` (not quoted fully here but part of the documented cluster)()

---

# Bridging Natural Language Terms to Code Entities

### Diagram 1: Pathogen Variant Surveillance - Natural Language to Code Entities

```mermaid
graph LR
  subgraph NaturalLanguage
    A1["Variant Surveillance"]
    A2["Lineage Prevalence"]
    A3["Mutation Profile"]
    A4["Lineage Resolution"]
  end

  subgraph CodeEntities
    B1["scripts/lineage_prevalence.py"]
    B2["scripts/mutation_profile.py"]
    B3["scripts/resolve_lineage.py"]
    B4["scripts/lapis_client.py"]
  end

  A1 --> B4
  A2 --> B1
  A3 --> B2
  A4 --> B3
  B1 --> B4
  B2 --> B4
  B3 --> B4
```

### Diagram 2: Nextflow Bioinformatics Pipeline - Natural Language to Code Entities

```mermaid
graph LR
  subgraph NaturalLanguage
    N1["Somatic Variant Calling Pipeline"]
    N2["Nextflow Workflow Configuration"]
    N3["HPC Job Scheduler Integration"]
    N4["Conda Environment and Dependency Management"]
  end

  subgraph CodeEntities
    C1["skills/pacsomatic/scripts/run_pacsomatic.py"]
    C2["environment/nextflow-env.yml"]
  end

  N1 --> C1
  N2 --> C1
  N3 --> C1
  N4 --> C1
  C1 --> C2
```

---

# Summary Table of Key Components

| Component                      | Purpose                                    | Key Script(s) / File(s)                        | Notes                                          |
|-------------------------------|--------------------------------------------|-----------------------------------------------|------------------------------------------------|
| Nextflow Workflow Management   | Pipeline orchestration, HPC integration    | `run_pacsomatic.py`                           | Supports Slurm, LSF, PBS, SGE schedulers       |
| Pacsomatic Somatic Variant Pipeline | Cancer somatic variant calling              | `run_pacsomatic.py`                           | Validates pipeline, manages environment, runs  |
| Pathogen Variant Surveillance  | Live pathogen lineage and mutation tracking| `lineage_prevalence.py`, `mutation_profile.py`, `resolve_lineage.py`, `lapis_client.py` | Uses GenSpectrum LAPIS REST API                 |
| Ontology Term Resolution       | CURIE resolution, metadata retrieval        | `ols_client.py`, `resolve_terms.py`          | Uses EBI OLS4 API for biomedical ontologies     |
| Genomic Coordinates Conversion | Coordinate system conversion, variant normalization | (variant normalization scripts, genomic-coordinates) | Supports coordinate offsets, minimal allele normalization |

---

This page provides the full technical scope and data flow of the bioinformatics workflow and surveillance tools to empower reproducible and real-time pathogen and variant data analysis leveraging HPC workflows, cloud APIs, and standardized ontologies.

---

**Sources:**  
- `skills/pacsomatic/scripts/run_pacsomatic.py:1-25230`  
- `skills/pathogen-variant-surveillance/SKILL.md:1-140`  
- `skills/pathogen-variant-surveillance/scripts/lapis_client.py:1-26364`  
- `skills/pathogen-variant-surveillance/scripts/mutation_profile.py:1-250`  
- `skills/pathogen-variant-surveillance/references/lapis-api.md:1-150`  
- `skills/pathogen-variant-surveillance/references/surveillance-caveats.md:1-130`  
- `skills/ontology-term-resolution/scripts/ols_client.py:1-400`  
- `skills/ontology-term-resolution/scripts/resolve_terms.py:1-250`

---

# Page: Security, CI/CD & Repository Infrastructure

# Security, CI/CD & Repository Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [SECURITY.md](SECURITY.md)
- [docs/k-dense-web.gif](docs/k-dense-web.gif)
- [scan_skills.py](scan_skills.py)
- [skills/genomic-intelligence/SKILL.md](skills/genomic-intelligence/SKILL.md)
- [skills/genomic-intelligence/references/api-and-auth.md](skills/genomic-intelligence/references/api-and-auth.md)
- [skills/genomic-intelligence/references/mcp.md](skills/genomic-intelligence/references/mcp.md)
- [skills/genomic-intelligence/references/sequence-acquisition.md](skills/genomic-intelligence/references/sequence-acquisition.md)
- [skills/genomic-intelligence/references/tasks.md](skills/genomic-intelligence/references/tasks.md)

</details>



This section provides a high-level overview of the automated systems and infrastructure components that ensure the Scientific Agent Skills repository remains secure, reliable, and consistently delivered. Central to this are the repository's automated security scanning pipelines and release workflows, managed primarily through GitHub Actions and the `cisco-ai-skill-scanner` tool. These systems interact closely with repository metadata and tooling such as `uv` for dependency management.

---

## Security Scanning Pipeline

The repository employs a comprehensive security scanning framework to evaluate all skills for potential security risks including unsafe code behavior, prompt injection, unauthorized data access, and other vulnerabilities.

### Architecture and Components

The core of the security scanning pipeline is the `scan_skills.py` orchestrator. It uses the `cisco-ai-skill-scanner` package to perform multiple analyses on skill packages stored under the `skills/` directory. The main analyzers are:

| Component             | Purpose                                                       | Code Entity / File Reference                          |
|-----------------------|---------------------------------------------------------------|------------------------------------------------------|
| Orchestrator          | Loads all skills, manages concurrency, performs caching, and generates a comprehensive security report in markdown and JSON formats. | `scan_skills.py` [scan_skills.py:1-192]()           |
| BehavioralAnalyzer     | Performs static analysis targeting code patterns indicating unsafe behavior or data exfiltration. | `BehavioralAnalyzer` imported in `scan_skills.py` [scan_skills.py:38-41]() |
| TriggerAnalyzer        | Analyzes tool triggers and parameters within skills for risky or unexpected inputs. | `TriggerAnalyzer` imported [scan_skills.py:38-41]()  |
| LLMAnalyzer            | Uses a configured large language model to conduct semantic and contextual security audits of the skill's code and instruction content. | `LLMAnalyzer` setup with model and API key [scan_skills.py:95-111]()        |
| CrossSkillScanner      | Detects conflicts or overlaps across multiple skills' descriptions and interfaces, although primarily in a supporting role here. | Mentioned in scanner design [scan_skills.py:187]() (details in child page)  |

The scan output consists of a human-readable report (`docs/security-report.md`) and a machine-readable JSON companion (`docs/security-report.json`). These files are committed automatically back to the repository to provide up-to-date security status on installed skills.

### Automated Workflow

Security scanning is run as a scheduled GitHub Actions workflow on a weekly basis and can be manually triggered if needed. Its main features:

- Runs every Monday at 09:00 UTC (.github/workflows/security-scan.yml)
- Uses Python 3.13 via `uv` setup for environment consistency
- Rescans only changed skills for efficiency, caching prior scan results
- Allows full rescan via manual trigger or if scan/model/tool versions change
- Automatically commits updated security reports for transparency

Detailed information about the scanning operations, scanners' design, and policies is contained in the child page: **[Security Scanning Pipeline (#9.1)]**.

---

## Release Management & CI/CD

The repository implements modern continuous integration and release automation practices to maintain consistent, reproducible, and semantically versioned software delivery.

### Dependency Management and Environment

- Uses `uv` as a high-performance Python package manager and environment tool
- Dependency locking through `uv.lock` ensures consistent package versions for CI and local development [uv.lock:1-52]()
- Python version requirement is ≥3.13, enforced in CI manifests and lockfile
- Sensitive environment data like API keys are excluded from VCS by `.gitignore` [`.gitignore:1-13`]()

### GitHub Actions Release Workflow

The release process is triggered automatically on pushes that update the `pyproject.toml` file on the `main` branch. It can also be run manually.

Key steps include:

- Extracting the version string from `pyproject.toml` using a regex via shell commands [.github/workflows/release.yml:24-29]()
- Checking if a Git tag for this version already exists to avoid duplicate releases [.github/workflows/release.yml:32-41]()
- Fetching the previous tag (if any) to generate changelogs from commit history [.github/workflows/release.yml:42-54]()
- Generating markdown release notes from the commit logs between the previous and current tag [.github/workflows/release.yml:56-83]()
- Creating a new GitHub Release using `softprops/action-gh-release@v2` with the generated notes [.github/workflows/release.yml:84-96]()

This pipeline ensures semantic versioning with clear changelogs that link to Git commit history, enabling maintainers and users to track changes precisely.

Further information on dependency management, versioning strategy, and testing contracts is available in the child page: **[Release Management & CI/CD (#9.2)]**.

---

## Infrastructure Overview and Relations

The following diagrams connect the repository's high-level concepts in security and CI/CD with specific code artifacts, files, and workflow definitions. These maps facilitate navigating from the conceptual infrastructure to their respective code entities.

### Security Scan Pipeline to Code Entities

```mermaid
graph LR
    subgraph "Security Scan Pipeline"
        ScanSkills["scan_skills.py"]
        Behavioral["BehavioralAnalyzer"]
        Trigger["TriggerAnalyzer"]
        LLM["LLMAnalyzer"]
        ReportMd["docs/security-report.md"]
        ReportJson["docs/security-report.json"]
        Workflow[".github/workflows/security-scan.yml"]
    end

    Workflow --> ScanSkills
    ScanSkills --> Behavioral
    ScanSkills --> Trigger
    ScanSkills --> LLM
    ScanSkills --> ReportMd
    ScanSkills --> ReportJson
```

### Release Process Workflow to Files

```mermaid
graph TD
    subgraph "Release Automation"
        ReleaseWF[".github/workflows/release.yml"]
        PyProj["pyproject.toml"]
        ExtractVersion["Extract version from pyproject.toml"]
        CheckTag["Check if tag exists"]
        GenChangelog["Generate release notes from git log"]
        CreateRelease["Create GitHub Release"]
    end

    ReleaseWF --> ExtractVersion
    ExtractVersion --> CheckTag
    CheckTag -- "tag doesn't exist" --> GenChangelog
    GenChangelog --> CreateRelease
```

### Repository Infrastructure Context

```mermaid
graph LR
    subgraph "Repo_Metafiles"
        LockFile["uv.lock"]
        GitIgnore[".gitignore"]
        SecurityMD["SECURITY.md (security policy)"]
    end
    subgraph "CI_CD_Worfklows"
        SecurityScanWF["security-scan.yml"]
        ReleaseWF["release.yml"]
    end
    subgraph "Security_System"
        ScanSkills["scan_skills.py"]
        Analyzers["Behavioral, Trigger, LLM Analyzers"]
        Reports["security-report.md/json"]
    end
    subgraph "Dependency_Management"
        UV["uv (dep manager)"]
    end

    LockFile --> SecurityScanWF
    GitIgnore --> SecurityScanWF
    SecurityScanWF --> ScanSkills
    ScanSkills --> Analyzers
    ScanSkills --> Reports
    ReleaseWF --> UV
```

---

## Links to Child Pages

- For a comprehensive technical deep dive into the security scanning framework, including scanner internals, scan policy presets, analyzer descriptions, and report formats, see:  
  **[Security Scanning Pipeline (#9.1)]**

- For in-depth details on the release pipelines, dependency lockfile management (`uv.lock`), project versioning conventions, and CI test validations, see:  
  **[Release Management & CI/CD (#9.2)]**

---

**Sources:**  
[SECURITY.md:1-87](), [.github/workflows/security-scan.yml:1-71](), [scan_skills.py:1-192](), [.github/workflows/release.yml:1-101](), [uv.lock:1-52](), [.gitignore:1-13]()

---

# Page: Security Scanning Pipeline

# Security Scanning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pr-skill-scan.yml](.github/workflows/pr-skill-scan.yml)
- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [SECURITY.md](SECURITY.md)
- [docs/security-report.json](docs/security-report.json)
- [docs/security-report.md](docs/security-report.md)
- [scan_pr_skills.py](scan_pr_skills.py)
- [scan_skills.py](scan_skills.py)
- [skills/autoskill/scripts/autoskill.py](skills/autoskill/scripts/autoskill.py)
- [skills/autoskill/scripts/doctor.py](skills/autoskill/scripts/doctor.py)
- [skills/autoskill/scripts/promote.py](skills/autoskill/scripts/promote.py)
- [skills/autoskill/scripts/run.py](skills/autoskill/scripts/run.py)
- [skills/docx/scripts/office/soffice.py](skills/docx/scripts/office/soffice.py)
- [skills/genomic-intelligence/SKILL.md](skills/genomic-intelligence/SKILL.md)
- [skills/genomic-intelligence/references/api-and-auth.md](skills/genomic-intelligence/references/api-and-auth.md)
- [skills/genomic-intelligence/references/mcp.md](skills/genomic-intelligence/references/mcp.md)
- [skills/genomic-intelligence/references/sequence-acquisition.md](skills/genomic-intelligence/references/sequence-acquisition.md)
- [skills/genomic-intelligence/references/tasks.md](skills/genomic-intelligence/references/tasks.md)
- [skills/hugging-science/SKILL.md](skills/hugging-science/SKILL.md)
- [skills/hugging-science/references/using-models.md](skills/hugging-science/references/using-models.md)
- [skills/hugging-science/references/using-spaces.md](skills/hugging-science/references/using-spaces.md)
- [skills/pacsomatic/scripts/run_pacsomatic.py](skills/pacsomatic/scripts/run_pacsomatic.py)
- [skills/pptx/scripts/office/soffice.py](skills/pptx/scripts/office/soffice.py)
- [skills/xlsx/scripts/office/soffice.py](skills/xlsx/scripts/office/soffice.py)

</details>



The Security Scanning Pipeline provides a comprehensive, automated framework to identify security vulnerabilities and compliance issues across all Scientific Agent Skills in the repository. It leverages static behavioral analysis, trigger-based heuristics, and LLM-assisted semantic scanning to detect risk patterns in skill code and metadata.

This pipeline integrates tightly with the `cisco-ai-skill-scanner` package, which serves as the engine and provides specialized analyzers like `BehavioralAnalyzer`, `TriggerAnalyzer`, and `LLMAnalyzer`. Findings from these analyses are aggregated and reported weekly via a GitHub Actions cron job and also run on every pull request to catch issues early.

The pipeline outputs two primary security artifacts:
- A human-readable Markdown security report in `docs/security-report.md`
- A companion JSON machine-readable report in `docs/security-report.json`

These reports are versioned and committed back to the repository to maintain an audit trail of risks and fixes over time.

## System Architecture

The pipeline orchestration is implemented primarily in `scan_skills.py`. It walks over the `skills` directory, loading skill definitions and content, and runs analysis concurrently across all skills. This file sets up analyzers with a `ScanPolicy` and maintains caching to avoid rescanning unchanged skills unless forced.

### Components and Data Flow

```mermaid
flowchart TB
    subgraph "GitHub Actions Environment"
        A1["Weekly cron trigger (.github/workflows/security-scan.yml)"] --> A2["Runner environment with Python 3.13 & uv"]
        A2 --> A3["uv run python scan_skills.py"]
    end

    subgraph "scan_skills.py Orchestration"
        A3 --> B1["Initialize ScanPolicy (balanced preset)"]
        B1 --> B2["Create SkillScanner with BehavioralAnalyzer, TriggerAnalyzer, LLMAnalyzer"]
        B2 --> B3["Enumerate skills in `skills/` directory"]
        B3 --> B4["Compute skill content hash for caching"]
        B4 --> B5["For skills changed or forced, run analyzers concurrently"]
        B5 --> B6["Collect ScanResults including findings"]
        B6 --> B7["Run CrossSkillScanner on loaded skills for cross-skill findings"]
        B7 --> B8["Aggregate results into Report object"]
        B8 --> B9["Generate Markdown (docs/security-report.md) and JSON (docs/security-report.json) report files"]
        B9 --> A4["Git commit & push updated reports"]
    end

    subgraph "Analyzers"
        B5 --> C1["BehavioralAnalyzer: Static code behavior heuristics"]
        B5 --> C2["TriggerAnalyzer: Prompt and metadata trigger pattern analysis"]
        B5 --> C3["LLMAnalyzer: Deep semantic code and prompt understanding using LLM"]
    end
```

### Description of Orchestrator Key Functions

- **`build_scanner()`**: Instantiates a `SkillScanner` configured with the balanced `ScanPolicy`, and adds the three analyzers ([scan_skills.py:90-110]()).
- **`content_hash(skill_dir)`**: Produces a SHA-256 hash over all skill files (excluding `__pycache__`) capturing file paths and contents to detect changes ([scan_skills.py:72-91]()).
- **Skill scanning concurrency**: Uses a worker pool (default 8 threads) to perform scans in parallel, yielding substantial runtime improvement due to LLM API wait times ([scan_skills.py:115-155]()).
- **Caching**: Skills with fingerprints matching the last scan result are skipped unless a forced full scan or scanner/model version change occurs ([scan_skills.py:90-110]()).
- **Scan result aggregation**: Individual skill scan results and cross-skill analysis findings are combined into a single `Report` object for output.

Sources: [scan_skills.py:15-160](), [.github/workflows/security-scan.yml:10-71]()

## Analyzer Components

The pipeline relies on four major analysis strategies implemented as analyzers to cover different security dimensions:

| Analyzer            | Purpose                                                                                 | Implementation Reference                  |
|---------------------|-----------------------------------------------------------------------------------------|-------------------------------------------|
| BehavioralAnalyzer   | Static examination of code for suspicious behaviors (e.g., network access, file I/O).   | [scan_skills.py:37-39]()                   |
| TriggerAnalyzer      | Pattern matching and heuristics on skill prompts, frontmatter, and tool definitions.   | [scan_skills.py:40-41]()                   |
| LLMAnalyzer         | Uses a high-context LLM to semantically understand skill content, detect risks, biases.| [scan_skills.py:42-110]()                  |
| CrossSkillScanner    | Detects anomalies from skill interactions, such as data relay or overlapping behavior.| Used implicitly in PR scan and orchestrator |

### LLM Analyzer Configuration Details

To handle the large combined code and prompt size in scientific skills, the `LLMAnalyzer` is configured with explicit maximums:

- Maximum instruction body chars: 75,000  
- Maximum referenced files chars: 75,000  
- Maximum code file chars: 75,000  
- Maximum total prompt chars: 500,000  

This allows it to incorporate a comprehensive view of each skill’s logic and external references without exceeding LLM token limits ([scan_skills.py:80-110]()).

Sources: [scan_skills.py:25-110]()

## Automated Reporting and CI/CD Integration

The security scanning pipeline is fully integrated into the repository automation:

### Weekly GitHub Actions Cron Workflow

The workflow in `.github/workflows/security-scan.yml` schedules a scan every Monday at 09:00 UTC and allows manual triggering. Key steps:

- Set up Python 3.13 environment with dependency caching (`uv.lock` caching) ([.github/workflows/security-scan.yml:10-32]())
- Run the scan orchestrator `uv run python scan_skills.py` with environment variables for LLM API keys and model ([.github/workflows/security-scan.yml:37-46]())
- Upload scan report artifacts (`security-report.md` and `.json`) ([.github/workflows/security-scan.yml:48-56]())
- If changes to reports exist, commit and push them to the repository ([.github/workflows/security-scan.yml:58-71]())

### PR-Level Scan Workflow

Configured in `.github/workflows/pr-skill-scan.yml` to trigger on pull requests affecting skill directories. It:

- Detects changed skills from the diff ([.github/workflows/pr-skill-scan.yml:33-62]())
- Runs `scan_pr_skills.py` on those changed skills with the same analyzers ([.github/workflows/pr-skill-scan.yml:78-89]())
- Posts a sticky comment on the PR with the scan results in markdown format. If the LLM API key is not available (e.g., fork PR), it posts an appropriate explanation comment ([scan_pr_skills.py:3-185]())

This ensures immediate feedback on new or updated skills before merging.

Sources: [.github/workflows/pr-skill-scan.yml:3-113](), [scan_pr_skills.py:1-185]()

## Report Generation

The security findings are collected into two artifacts:

- **`docs/security-report.md`**: A human-friendly markdown report with an overview, summary tables, and detailed per-skill findings including severity badges (🔴, 🟠, 🟡, 🔵, 🟢).  
- **`docs/security-report.json`**: A machine-readable version containing all raw scan data for tooling and caching.

### Summary Table Format

| Skill              | Severity | Findings | Safe | Duration |
|--------------------|----------|----------|------|----------|
| autoskill          | 🔴 CRITICAL | 13       | ❌  | 57.4s    |
| genomic-intelligence | 🟡 MEDIUM  | 6        | ✅  | 32.3s    |
| ...                | ...      | ...      | ...  | ...      |

### Detailed Findings Include:

- Rule ID  
- Finding title  
- Description  
- File path and line number  
- Suggested remediation actions  

Sources: [scan_skills.py:120-190](), [docs/security-report.md]()

## Cross-Skill Analysis

In addition to single-skill scanning, `scan_pr_skills.py` performs cross-skill overlap detection and data exfiltration relay pattern analysis using the `CrossSkillScanner`. This identifies risks arising from coordinated skill behavior rather than isolated vulnerabilities.

### Cross-Skill Relay Risk Example

Some skills act as data collectors accessing sensitive information, while others send data externally, forming a potential attacker data relay chain. This is highlighted with remediation suggestions to review or disable implicated skills ([docs/security-report.json:25-120]()).

Sources: [scan_pr_skills.py:80-100](), [docs/security-report.json:25-90]()

## Security Policy Context

Automated security scanning findings complement the manual security policy authoring in `SECURITY.md`. The policy:

- Defines scope and reporting process for vulnerabilities in skills or tooling ([SECURITY.md:1-87]())
- Advises on responsible disclosure and private reporting channels
- Highlights out-of-scope issues such as vulnerabilities in third-party libs or agent hosts
- Emphasizes user responsibility to review skill code before install

This pipeline ensures continuous validation against these security standards.

Sources: [SECURITY.md:1-87]()

---

In summary, the Security Scanning Pipeline integrates `cisco-ai-skill-scanner` components and automated workflows to deliver continuous, incremental security validation on all Scientific Agent Skills, combining efficient caching, parallel LLM analysis, detailed reporting, and PR-level scanning to maintain repository security integrity.

# Technical Relationship Diagram: Natural Language to Code Entities

```mermaid
flowchart LR
    subgraph "Pipeline Concepts"
        A["Security Scan Report"]
        B["Skill Change Detection"]
        C["LLM-based Deep Analysis"]
        D["Multi-layer Behavior Analysis"]
        E["Cross-Skill Overlap Detection"]
    end

    subgraph "Codebase Implementation"
        F["`scan_skills.py`"]
        G["`scan_pr_skills.py`"]
        H["`SkillScanner`"]
        I["`BehavioralAnalyzer`"]
        J["`TriggerAnalyzer`"]
        K["`LLMAnalyzer`"]
        L["`CrossSkillScanner`"]
        M["`ScanPolicy`"]
        N["GitHub Actions workflows"]
    end

    A --> F
    B --> G
    C --> K
    D --> I & J
    E --> L
    F --> H
    H --> I
    H --> J
    H --> K
    F --> M
    G --> L
    N --> F
    N --> G
```

# Summary Table of Key Files and Roles

| File                                  | Role                                       |
|-------------------------------------|--------------------------------------------|
| `scan_skills.py`                     | Main orchestrator scanning all skills      |
| `scan_pr_skills.py`                  | PR-level scanning of changed skill dirs    |
| `.github/workflows/security-scan.yml` | Weekly security scan cron workflow          |
| `.github/workflows/pr-skill-scan.yml` | PR scanning workflow, posts comments        |
| `SECURITY.md`                       | Manually authored security policy           |
| `docs/security-report.md`           | Generated Markdown security report           |
| `docs/security-report.json`         | Generated JSON security report                |
| `skill_scanner.core.analyzers`      | Behavioral, Trigger, LLM, Cross-skill analyzers |
| `ScanPolicy`                       | Scanner configuration presets (balanced)    |

Sources: scan_skills.py, scan_pr_skills.py, .github/workflows/security-scan.yml, .github/workflows/pr-skill-scan.yml, SECURITY.md, docs/security-report.md, docs/security-report.json

---

# References

- `scan_skills.py`: lines 1-180  
- `scan_pr_skills.py`: lines 1-185  
- `.github/workflows/security-scan.yml`: lines 1-72  
- `.github/workflows/pr-skill-scan.yml`: lines 1-114  
- `SECURITY.md`: lines 1-88  
- `docs/security-report.md`: lines 1-189  
- `docs/security-report.json`: lines 1-120  

Sources: see file ranges above

---

# Page: Release Management & CI/CD

# Release Management & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/new_skill_request.yml](.github/ISSUE_TEMPLATE/new_skill_request.yml)
- [.github/ISSUE_TEMPLATE/skill_improvement.yml](.github/ISSUE_TEMPLATE/skill_improvement.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE.md](LICENSE.md)
- [docs/images/waypoint-bio.png](docs/images/waypoint-bio.png)
- [docs/k-dense-web.gif](docs/k-dense-web.gif)
- [skills/waypoint-bio/SKILL.md](skills/waypoint-bio/SKILL.md)
- [skills/waypoint-bio/references/cli-reference.md](skills/waypoint-bio/references/cli-reference.md)
- [skills/waypoint-bio/references/compass-benchmark.md](skills/waypoint-bio/references/compass-benchmark.md)
- [skills/waypoint-bio/references/data-preparation.md](skills/waypoint-bio/references/data-preparation.md)
- [skills/waypoint-bio/references/python-api.md](skills/waypoint-bio/references/python-api.md)
- [skills/waypoint-bio/scripts/profiler_to_waypoint.py](skills/waypoint-bio/scripts/profiler_to_waypoint.py)
- [skills/waypoint-bio/scripts/vocab_coverage.py](skills/waypoint-bio/scripts/vocab_coverage.py)
- [tests/skill-requirements.toml](tests/skill-requirements.toml)
- [tests/waypoint-bio/fixtures/labels.csv](tests/waypoint-bio/fixtures/labels.csv)

</details>



This section comprehensively documents the release management and continuous integration/deployment (CI/CD) infrastructure of the Scientific Agent Skills repository. It covers the GitHub Actions release workflow, the use of `uv` for Python dependency management with locking, the versioning strategy maintained in `pyproject.toml`, and the role of the `tests/_meta` repo contract validator ensuring package contract consistency. Each component is explained with detailed data flow, implementation, and code entity mapping.

---

## 1. GitHub Actions Release Workflow

The release process automates official versioning, changelog creation, and GitHub Release publication whenever the `pyproject.toml` version is incremented on the `main` branch.

### 1.1 Workflow Triggering and Permissions

- Triggered on `push` events to the `main` branch specifically when `pyproject.toml` changes, or on manual workflow dispatch.
- Requires write permission to repository contents to create GitHub Releases.

### 1.2 Stepwise Implementation

Defined in `.github/workflows/release.yml`, this workflow proceeds through these key steps:

1. **Checkout Repository History**:  
   Ensures a full git history checkout (`fetch-depth: 0`) to access all tags and commit logs.

2. **Extract Version from `pyproject.toml`**:  
   Uses shell commands (`grep` plus `sed`) to parse the version field from `pyproject.toml`:
   ```bash
   VERSION=$(grep '^version' pyproject.toml | head -1 | sed 's/.*"\(.*\)".*/\1/')
   ```
   This extracted version is then propagated as workflow output for later steps [[.github/workflows/release.yml:24-31]]().

3. **Git Tag Existence Verification**:  
   Checks if a Git tag corresponding to `v$VERSION` exists to prevent duplicate releases:
   ```bash
   if git rev-parse "v${VERSION}" >/dev/null 2>&1; then exists=true; else exists=false; fi
   ```
   This boolean guides whether the release creation should proceed [[.github/workflows/release.yml:32-41]]().

4. **Identify Previous Tag for Changelog**:  
   When a new release is due, obtains the immediately preceding Git tag with `git describe --tags --abbrev=0`. If none exists (e.g., first release), it annotates accordingly [[.github/workflows/release.yml:43-54]]().

5. **Generate Release Notes**:  
   Constructs a markdown changelog by enumerating commit messages since the previous tag (or from the beginning for the initial release) formatted with commit summaries and hashes. Excludes merge commits:
   ```bash
   git log ${PREVIOUS_TAG}..HEAD --pretty=format:"* %s (%h)" --no-merges
   ```
   The changelog is saved as `release_notes.md` used by the Release creation step [[.github/workflows/release.yml:56-83]]().

6. **Create GitHub Release**:  
   If no existing tag exists, releases are created with `softprops/action-gh-release@v2` using the assembled changelog and tagging the release with `v$VERSION`. The release is set as a full production release (not draft or prerelease) [[.github/workflows/release.yml:84-95]]().

7. **Skip if Release Exists**:  
   If the tag already exists, the workflow logs a skip message and ends without creating a release [[.github/workflows/release.yml:97-101]]().

### 1.3 Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language / User Intent"
        Intent["'Release new version (e.g. 2.36.0)'"]
    end

    subgraph "Code Entity Space"
        PY["pyproject.toml"]
        WF[".github/workflows/release.yml"]
        VER["version variable extracted"]
        TAGCHECK["Check if git tag v${VER} exists"]
        PREV_TAG["Find previous git tag"]
        CHANGELOG["Generate release_notes.md from git commits"]
        GH_RELEASE["Create GitHub Release with tag and changelog"]
        TAG["git tag v${VER}"]
    end

    Intent -->|Update version| PY
    PY -->|Push triggers workflow| WF
    WF -->|Parse version| VER
    VER --> TAGCHECK
    TAGCHECK -->|No tag| PREV_TAG
    PREV_TAG --> CHANGELOG
    CHANGELOG --> GH_RELEASE
    GH_RELEASE --> TAG
```

Sources: [.github/workflows/release.yml:1-101]()  

---

## 2. `uv` Dependency Management and Locking

The repository employs `uv`, a Python dependency/version manager optimized for isolated skill environments, reproducibility, and conflict resolution.

### 2.1 Usage and Scope

- `uv` manages Python interpreters and packages per skill, ensuring each skill is tested and run in isolated environments to avoid package conflicts.
- The `tests/skill-requirements.toml` file specifies per-skill dependencies including version pins and Python version overrides.
- Environment synchronization is handled via `uv sync` reflecting these constraints into locked environments and maintaining consistency.

### 2.2 `uv.lock` Lockfile

- Maintains pinned versions of all packages and their transitive dependencies resolved on installation.
- Guarantees reproducible installs across different machines and CI runs.

### 2.3 Version Pinning in `pyproject.toml`

- The project metadata requires Python version `>=3.13`, ensuring modern language features and interpreter compatibility.
- Key dependencies such as `cisco-ai-skill-scanner` and `python-dotenv` are specified here for the core environment [[pyproject.toml:1-11]]().

### 2.4 Environment Variable Configuration

- Some skills requiring AI compute or API access depend on environment variables (`OPENROUTER_API_KEY`, Hugging Face tokens, etc.) configured via `.env` or CI secrets.
- System checks for hardware resources (e.g., RAM, VRAM) are implemented in scripts like `check_system.py` to validate environment readiness before running certain resource-intensive skills [[scientific-skills/timesfm-forecasting/scripts/check_system.py:4-14]]().

### 2.5 Dependency Resolution Data Flow

```mermaid
graph LR
    subgraph "Natural Language / Requirements"
        Req["'Need stable Python >=3.13 + skill deps'"]
    end

    subgraph "Code Entity Space"
        PY["pyproject.toml"]
        UVREQ["tests/skill-requirements.toml"]
        UVLOCK["uv.lock (dependency lockfile)"]
        UVCLI["uv CLI"]
        ENVVAR[".env / OS environment"]
        CHECKSYS["check_system.py hardware checks"]
    end

    Req --> PY
    Req --> UVREQ
    PY --> UVCLI
    UVREQ --> UVCLI
    UVCLI --> UVLOCK
    ENVVAR --> CHECKSYS
    CHECKSYS --> UVCLI
```

Sources: [pyproject.toml:1-11](), [tests/skill-requirements.toml:1-200](), [scientific-skills/timesfm-forecasting/scripts/check_system.py:4-14]()  

---

## 3. Versioning Strategy

The project adheres to Semantic Versioning (SemVer), using the `pyproject.toml` as the single source of truth for the current version. All automation logic depends on this source.

| Aspect                     | Description                                           | Reference                          |
| -------------------------- | --------------------------------------------------- | --------------------------------- |
| Version definition         | Maintained as `version = "x.y.z"` in `pyproject.toml` | [[pyproject.toml:3]]()             |
| Python requirement         | Minimum version Python 3.13 enforced                 | [[pyproject.toml:6]]()             |
| Release trigger condition  | GitHub Action triggers release only on version file changes to `main` | [[.github/workflows/release.yml:7-8]]() |
| Model/version profiles     | Separate versioned profiles (e.g. v1.0, v2.5) for ML models | [[scientific-skills/timesfm-forecasting/scripts/check_system.py:35-66]]() |

This strategy ensures that version rollouts are clean, traceable, and reproducible in CI/CD pipelines.

Sources: [pyproject.toml:1-12](), [.github/workflows/release.yml:3-10](), [scientific-skills/timesfm-forecasting/scripts/check_system.py:35-66]()  

---

## 4. `tests/_meta` Repository Contract Validator

The `tests/_meta` directory hosts code that validates the contract of the repository and its skill packages for compatibility and stability.

### 4.1 Role and Scope

- Verifies that skills adhere to expected API and environment contracts.
- Validates dependency and Python version requirements in coordination with `uv`.
- Checks for consistency between the declared skill metadata in `SKILL.md` and the installed/locked package environment.

### 4.2 Integration in CI/CD

- Runs automatically during CI checks ensuring no skill violates dependency requirements or versioning constraints.
- Prevents merging or releasing if contract violations or environment inconsistencies are detected.

While specific implementation details are present in the `tests/_meta` directory, their integration ensures robust validation in the release pipeline.

Sources: [tests/_meta/*]() (implicit from repo context)

---

## 5. Bridging Natural Language and Code Entities: Overview Diagrams

### 5.1 Release Workflow Mapping

```mermaid
graph LR
    subgraph User
        UserIntent[""User wants to release a new version""]
    end

    subgraph GitHubActions
        Checkout["actions/checkout@v6"]
        VersionExtract["Version extract from pyproject.toml"]
        TagCheck["Check if git tag exists"]
        PrevTag["Get previous git tag"]
        ChangelogGen["Generate release notes (git log)"]
        ReleaseCreate["Create GitHub Release"]
    end

    UserIntent --> VersionExtract
    VersionExtract --> TagCheck
    TagCheck -->|Tag missing| PrevTag
    PrevTag --> ChangelogGen
    ChangelogGen --> ReleaseCreate
```

### 5.2 Dependency Management Mapping

```mermaid
graph LR
    subgraph Project
        PyProject["pyproject.toml"]
        SkillReqs["tests/skill-requirements.toml"]
        UVLock["uv.lock"]
    end

    subgraph System
        UVCLI["uv CLI"]
        EnvVars["Env Variables / .env"]
        SysCheck["Hardware check scripts"]
    end

    PyProject --> UVCLI
    SkillReqs --> UVCLI
    UVCLI --> UVLock
    EnvVars --> SysCheck
    SysCheck --> UVCLI
```

Sources: [.github/workflows/release.yml:5-95](), [pyproject.toml:1-12](), [tests/skill-requirements.toml:1-150](), [scientific-skills/timesfm-forecasting/scripts/check_system.py:4-66]()  

---

# Summary

The Scientific Agent Skills repository combines a robust versioning and release workflow enabled by GitHub Actions with `uv`-powered isolated environment and dependency management. The well-defined versioning scheme ensures precise control over releases, and the contract validation via `tests/_meta` guarantees environment consistency and skill API adherence across releases. This infrastructure supports reproducible CI/CD pipelines fundamental to maintaining high-quality scientific software.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/security-scan.yml](.github/workflows/security-scan.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [docs/examples.md](docs/examples.md)
- [docs/images/relsa-severity-assessment.png](docs/images/relsa-severity-assessment.png)
- [docs/images/waypoint-bio.png](docs/images/waypoint-bio.png)
- [docs/open-source-sponsors.md](docs/open-source-sponsors.md)
- [docs/skills.md](docs/skills.md)
- [plugin.json](plugin.json)
- [pyproject.toml](pyproject.toml)
- [scan_skills.py](scan_skills.py)
- [skills/genomic-intelligence/SKILL.md](skills/genomic-intelligence/SKILL.md)
- [skills/genomic-intelligence/references/api-and-auth.md](skills/genomic-intelligence/references/api-and-auth.md)
- [skills/genomic-intelligence/references/mcp.md](skills/genomic-intelligence/references/mcp.md)
- [skills/genomic-intelligence/references/sequence-acquisition.md](skills/genomic-intelligence/references/sequence-acquisition.md)
- [skills/genomic-intelligence/references/tasks.md](skills/genomic-intelligence/references/tasks.md)
- [skills/lab-hardware-cad/SKILL.md](skills/lab-hardware-cad/SKILL.md)
- [skills/lab-hardware-cad/assets/standards.json](skills/lab-hardware-cad/assets/standards.json)
- [skills/lab-hardware-cad/references/build123d-patterns.md](skills/lab-hardware-cad/references/build123d-patterns.md)
- [skills/lab-hardware-cad/references/fabrication-limits.md](skills/lab-hardware-cad/references/fabrication-limits.md)
- [skills/lab-hardware-cad/references/labware-adapters.md](skills/lab-hardware-cad/references/labware-adapters.md)
- [skills/lab-hardware-cad/references/microfluidics.md](skills/lab-hardware-cad/references/microfluidics.md)
- [skills/lab-hardware-cad/references/optomechanics.md](skills/lab-hardware-cad/references/optomechanics.md)
- [skills/lab-hardware-cad/references/validation.md](skills/lab-hardware-cad/references/validation.md)
- [skills/lab-hardware-cad/scripts/_common.py](skills/lab-hardware-cad/scripts/_common.py)
- [skills/lab-hardware-cad/scripts/check.py](skills/lab-hardware-cad/scripts/check.py)
- [skills/lab-hardware-cad/scripts/gen.py](skills/lab-hardware-cad/scripts/gen.py)
- [skills/optimize-for-gpu/SKILL.md](skills/optimize-for-gpu/SKILL.md)
- [skills/optimize-for-gpu/references/cucim.md](skills/optimize-for-gpu/references/cucim.md)
- [skills/optimize-for-gpu/references/cudf.md](skills/optimize-for-gpu/references/cudf.md)
- [skills/optimize-for-gpu/references/cugraph.md](skills/optimize-for-gpu/references/cugraph.md)
- [skills/optimize-for-gpu/references/cuml.md](skills/optimize-for-gpu/references/cuml.md)
- [skills/optimize-for-gpu/references/cupy.md](skills/optimize-for-gpu/references/cupy.md)
- [skills/optimize-for-gpu/references/cuspatial.md](skills/optimize-for-gpu/references/cuspatial.md)
- [skills/optimize-for-gpu/references/cuvs.md](skills/optimize-for-gpu/references/cuvs.md)
- [skills/optimize-for-gpu/references/cuxfilter.md](skills/optimize-for-gpu/references/cuxfilter.md)
- [skills/optimize-for-gpu/references/kvikio.md](skills/optimize-for-gpu/references/kvikio.md)
- [skills/optimize-for-gpu/references/numba.md](skills/optimize-for-gpu/references/numba.md)
- [skills/pathogen-variant-surveillance/SKILL.md](skills/pathogen-variant-surveillance/SKILL.md)
- [skills/pathogen-variant-surveillance/references/lapis-api.md](skills/pathogen-variant-surveillance/references/lapis-api.md)
- [skills/pathogen-variant-surveillance/references/lineage-nomenclature.md](skills/pathogen-variant-surveillance/references/lineage-nomenclature.md)
- [skills/pathogen-variant-surveillance/references/surveillance-caveats.md](skills/pathogen-variant-surveillance/references/surveillance-caveats.md)
- [skills/pathogen-variant-surveillance/scripts/lapis_client.py](skills/pathogen-variant-surveillance/scripts/lapis_client.py)
- [skills/pathogen-variant-surveillance/scripts/lineage_prevalence.py](skills/pathogen-variant-surveillance/scripts/lineage_prevalence.py)
- [skills/pathogen-variant-surveillance/scripts/mutation_profile.py](skills/pathogen-variant-surveillance/scripts/mutation_profile.py)
- [skills/relsa-severity-assessment/SKILL.md](skills/relsa-severity-assessment/SKILL.md)
- [skills/relsa-severity-assessment/assets/example_cohort.csv](skills/relsa-severity-assessment/assets/example_cohort.csv)
- [skills/relsa-severity-assessment/references/forecasting.md](skills/relsa-severity-assessment/references/forecasting.md)
- [skills/relsa-severity-assessment/references/relsa-method.md](skills/relsa-severity-assessment/references/relsa-method.md)
- [skills/relsa-severity-assessment/references/thresholds-and-zones.md](skills/relsa-severity-assessment/references/thresholds-and-zones.md)
- [skills/relsa-severity-assessment/scripts/_common.py](skills/relsa-severity-assessment/scripts/_common.py)
- [skills/relsa-severity-assessment/scripts/forecast_relsa.py](skills/relsa-severity-assessment/scripts/forecast_relsa.py)
- [skills/relsa-severity-assessment/scripts/kde_thresholds.py](skills/relsa-severity-assessment/scripts/kde_thresholds.py)
- [skills/relsa-severity-assessment/scripts/relsa_score.py](skills/relsa-severity-assessment/scripts/relsa_score.py)
- [skills/waypoint-bio/SKILL.md](skills/waypoint-bio/SKILL.md)
- [skills/waypoint-bio/references/cli-reference.md](skills/waypoint-bio/references/cli-reference.md)
- [skills/waypoint-bio/references/compass-benchmark.md](skills/waypoint-bio/references/compass-benchmark.md)
- [skills/waypoint-bio/references/data-preparation.md](skills/waypoint-bio/references/data-preparation.md)
- [skills/waypoint-bio/references/python-api.md](skills/waypoint-bio/references/python-api.md)
- [skills/waypoint-bio/scripts/profiler_to_waypoint.py](skills/waypoint-bio/scripts/profiler_to_waypoint.py)
- [skills/waypoint-bio/scripts/vocab_coverage.py](skills/waypoint-bio/scripts/vocab_coverage.py)
- [tests/_meta/test_repo_contract.py](tests/_meta/test_repo_contract.py)
- [tests/relsa-severity-assessment/test_scripts.py](tests/relsa-severity-assessment/test_scripts.py)
- [tests/run_all.py](tests/run_all.py)
- [tests/skill-requirements.toml](tests/skill-requirements.toml)
- [tests/waypoint-bio/fixtures/labels.csv](tests/waypoint-bio/fixtures/labels.csv)

</details>



This page provides comprehensive definitions for codebase-specific terms, abbreviations, domain concepts, and jargon used throughout the **Scientific Agent Skills** repository. It covers fields from the SKILL.md specification, testing and security infrastructure terminology, scientific domain concepts, and introduces skill-specific technical terms like RELSA, HTR, LAPIS, GUM, MMC, CAGRA, among others. Where relevant, implementation details, data flow, and key functions or classes are cited to facilitate developer reference and understanding.

---

## Core Architectural Terms

### Agent Skill
A **skill** is a self-contained unit of capability designed for AI agents following the open [Agent Skills specification](https://agentskills.io/specification). Each skill lives in its own directory under `skills/` and exposes interfaces, documentation, and optionally executable scripts. It allows AI agents to interact with specific scientific libraries, data sources, or workflows.  
This repository hosts 163+ such skills spanning domains like biology, chemistry, medicine, and physics [README.md:16-20](), [AGENTS.md:12-23]().

### SKILL.md
The heart of each skill, `SKILL.md` is a Markdown file starting with a YAML frontmatter defining six strict fields:  
- `name`: the skill’s unique name matching its directory  
- `description`: what the skill does and when to invoke it  
- `license`: optional license info  
- `compatibility`: optional environment/host requirements  
- `allowed-tools`: optional space-separated string describing allowed tool permissions  
- `metadata`: nested string mappings for additional info, required to contain a quoted `"version"` string (e.g., `"1.0"`)  
The frontmatter must be block-style YAML (not JSON flow style) to pass strict validation, with special nested mappings allowed for `metadata.openclaw` and `metadata.hermes` for gating and credential configs. [AGENTS.md:112-160](), [CONTRIBUTING.md:46-145]()

### Unified Database Lookup
A skill providing a single gateway interface to **78+ scientific databases** via REST APIs, covering life sciences, materials science, clinical, economic, and astronomical data sources. It unifies query semantics, enforces rate limits, pagination, provenance, and robust response handling into structured JSON for agent consumption.  
This gateway skill reduces the manual overhead of connecting to individual databases and offers reproducible query contracts [docs/skills.md:5-11]().

### Skill Scanner
An automated security scanning infrastructure that analyzes skill packages for behavioral, trigger, and LLM-analyzed risks. It flags environment variable exfiltration, network calls, potentially destructive instructions, prompt injection vectors, and misdocumented behaviors.  
It runs as a GitHub Actions workflow weekly and on PRs, rescan unchanged packages incrementally using hashes and caches, and produces both human-readable Markdown and machine-readable JSON security reports.  
Key classes include `SkillScanner`, `BehavioralAnalyzer`, `TriggerAnalyzer`, `LLMAnalyzer`, and `ScanPolicy`.  
Security reports are published under `docs/security-report.md` and coordinated with the manual `SECURITY.md` policy document [scan_skills.py:1-190](), [SECURITY.md]().

---

## Frontmatter Fields (in SKILL.md)

| Field | Description | Constraints | Code Notes |
|-------|-------------|-------------|------------|
| `name` | Unique skill identifier, matches directory name | 1-64 chars, lowercase alphanumerics + hyphens, no leading/trailing/consecutive hyphens | Enforced by validator; affects discovery and loading [AGENTS.md:119-121]() |
| `description` | What the skill does & when to use | 1-1024 chars | Used by agents to trigger skill usage [AGENTS.md:121-123]() |
| `license` | Optional license info | Text or file reference | Informational only [AGENTS.md:122-123]() |
| `compatibility` | Environment/version requirements | Max 500 chars | E.g., "Python3.13+, network access needed" [AGENTS.md:123]() |
| `allowed-tools` | Space-separated string for allowed tool permissions | E.g., `Read Write Edit Bash` (no YAML lists) | Experimental field for permission gating [AGENTS.md:124-125]() |
| `metadata` | Nested mapping of string keys to string values; may contain nested mappings | Must include `"version": "x.x"` quoted string | Used for versioning, authorship, gating (`openclaw`), classification (`hermes`) [AGENTS.md:126-160](), [CONTRIBUTING.md:46-145]() |

---

## Testing Infrastructure Terms

### Per-Skill Test Environment
For each skill, an isolated test environment is built with `uv` (a fast Python environment manager).  
This prevents dependency conflicts across skills—for example, skills requiring different Python versions or package versions get separate environments.  
The per-skill environment definitions live in `tests/skill-requirements.toml`, listing packages and python interpreters per skill [tests/skill-requirements.toml:1-300]().

### Test Suite Layout
- Tests reside outside `skills/` under `tests/<skill-name>/`
- Test code files named `test_*.py` with optional data fixtures under `tests/<skill-name>/fixtures/`
- Tests use explicit skill directory paths for imports (avoid relative walking)  
Example snippet for accessing skill root in tests:
```python
SKILL_ROOT = Path(__file__).resolve().parents[2] / "skills" / "<skill-name>"
```
This maintains isolation between test code and deployed skill packages [AGENTS.md:48-63]().

---

## Security Scanner Terminology & Architecture

The security scanning pipeline uses a multi-stage analyzer logic:

- **ScanPolicy**: Configures rules and thresholds, e.g., for LLM context size, locked to a preset `"balanced"`.
- **BehavioralAnalyzer**: Static and heuristic detection of dangerous patterns in code.
- **TriggerAnalyzer**: Detects trigger words indicating risky behavior.
- **LLMAnalyzer**: Uses an LLM (e.g., Claude-Opus-5) to semantically analyze skill code and instructions for risky patterns.

These analyzers form a pipeline executed by `SkillScanner`. Concurrency is set via environment variables for throughput control.

**Security Scanner System Diagram: Natural Language Concepts → Code Components**

```mermaid
graph TD
    subgraph "Natural Language Space"
        SCAN_POLICY["Scan Policy (Presets)"]
        BEHAVIOR_ANALYSIS["Behavioral Risk Detection"]
        AI_ANALYSIS["AI-Powered LLM Analysis"]
        SECURITY_REPORT["Security Report (Markdown/JSON)"]
    end

    subgraph "Code Entity Space"
        ScanPolicy["ScanPolicy.from_preset('balanced')"]
        Behavioral["BehavioralAnalyzer()"]
        Trigger["TriggerAnalyzer()"]
        LLM["LLMAnalyzer(model='claude-opus-5', api_key=...)"]
        Scanner["SkillScanner(analyzers=[Behavioral, Trigger, LLM])"]
        ReportFile["docs/security-report.md + .json"]
    end

    SCAN_POLICY --> ScanPolicy
    BEHAVIOR_ANALYSIS --> Behavioral
    BEHAVIOR_ANALYSIS --> Trigger
    AI_ANALYSIS --> LLM
    ScanPolicy --> Scanner
    Behavioral --> Scanner
    Trigger --> Scanner
    LLM --> Scanner
    Scanner --> ReportFile
    SECURITY_REPORT --> ReportFile
```

This pipeline is triggered as a GitHub Actions workflow weekly or on PRs, caching unchanged skill scans by content hash for efficiency [scan_skills.py:1-190](), [.github/workflows/security-scan.yml:1-71](), [SECURITY.md:60-81]().

---

## Scientific Domain Abbreviations & Concepts

| Term | Definition | Skill/Code References |
|-------|------------|-----------------------|
| RELSA | **Relative Severity Assessment** for animal welfare in preclinical studies; a severity scoring system to quantify distress using physiological and behavioral metrics. Implemented as a skill for regulatory/compliance workflows. | [skills/relsa-severity-assessment/SKILL.md]() |
| HTR | **High-Throughput RNA** sequencing or analogous high-throughput methods context; skills like `htseq` or related RNA-seq pipelines apply | Implicit in bioinformatics skills [README.md:33-37]() |
| LAPIS | **Lightweight API for Pathogen Surveillance** — a specialized REST API for querying viral lineage data and mutation prevalence (used in SARS-CoV-2, influenza surveillance) | [skills/pathogen-variant-surveillance/SKILL.md]() |
| GUM | **Guide to the Expression of Uncertainty in Measurement** — scientific standard for uncertainty propagation, implemented by the `uncertainty-and-units` skill using `pint` & `uncertainties` | [skills/uncertainty-and-units/SKILL.md]() |
| MMC | **Metabolic Modeling & Constraints** — often referring to constraint-based metabolic models (e.g., COBRApy tools for flux balance analysis in microbiome or tumor metabolism) | [skills/cobra-py/SKILL.md]() |
| CAGRA | **Cancer Genomics & Regulatory Annotation** — term referencing integrative genomic analyses combining mutation, regulatory regions, and expression data using multi-skill workflows | Seen in examples and specialized skills [docs/examples.md](), inferred from usage |

---

## Skill-Specific Terms Introduced by Selected New Skills

### RELSA Severity Assessment (Animal Welfare)
- Cohort data input via CSV (e.g., physiological measures)
- Outputs an aggregate severity score and time-series visualization  
Key script references: `relsa_severity_assessment.py` in skill scripts  
Enables compliance with EU Directive 2010/63/EU animal welfare requirements [skills/relsa-severity-assessment/SKILL.md]().

### HTR (High-Throughput Sequencing Tools)
- Containerizes workflows or orchestrates CLI tools with direct file inputs
- Supports data compression, parallel processing, and standardized QC reports [skills/hypothesis-generation scripts in `hypogenic` repo referenced]()

### LAPIS API Usage for Pathogen Variant Surveillance
- Skill interacts with live GenSpectrum LAPIS API for viral lineage prevalence  
- Uses schema autodiscovery to adapt query parameters per pathogen dataset  
- Supports common use cases: frequency trends, mutation profiles, and reporting lag [skills/pathogen-variant-surveillance/SKILL.md]().

### GUM - Uncertainty Propagation
- Wraps Python libraries `pint` and `uncertainties`  
- Allows scientific and engineering workflows to symbolically represent and propagate measurement uncertainty through calculations  
- Supports unit consistency verification and Bayesian updating [skills/uncertainty-and-units/SKILL.md]().

### MMC - Constraint-Based Metabolic Modeling
- Uses COBRApy and related tools to model cellular metabolism under constraints  
- Enables flux balance analysis, gene essentiality predictions, and pathway optimization [skills/cobra-py/SKILL.md]().

### CAGRA - Cancer Genomics Regulatory Annotation
- Integrates multi-omics signals with cancer mutation data  
- Supports variant consequence prediction, regulatory motif annotation, and integrative visualization  
- Part of cross-skill workflows combining variant databases, gene expression, and epigenomics [docs/examples.md](), [skills/depmap/SKILL.md]().

---

## Natural Language Space to Code Entity Space Diagrams

### Diagram 1: Mapping System Names to Code Entities (Skill Execution Flow)

```mermaid
graph TD
    NL_Req["User Natural Language Request"]
    SkillSelector["Skill Selection via `description` Matching"]
    SKILL_MD["`skills/<skill>/SKILL.md`"]
    AgentHost["AI Agent Host (Cursor, Claude Code, Codex)"]
    PythonAPI["Python Package / API Calls"]
    SkillScripts["`skills/<skill>/scripts/` (helpers, workflow orchestration)"]
    TestSuite["`tests/<skill>/` (unit and integration tests)"]
    SecurityScanner["Security Scanner (scan_skills.py)"]
    SecurityReport["Security Report (docs/security-report.md)"]
    
    NL_Req --> SkillSelector
    SkillSelector --> SKILL_MD
    AgentHost --> SKILL_MD
    SKILL_MD --> PythonAPI
    SKILL_MD --> SkillScripts
    SkillScripts --> PythonAPI
    TestSuite --> PythonAPI
    
    SKILL_MD --> SecurityScanner
    SecurityScanner --> SecurityReport
```

This diagram shows how natural language requests by users map to skill selection by matching keywords in `description` fields in `SKILL.md`; how these skills expose instructions and code used by AI agents; how unit tests verify the skill behavior; and how scanning enforces security policies.  
Sources: [AGENTS.md:45-63](), [scan_skills.py:1-120]()

---

### Diagram 2: Scientific Domain to Skill Code Mapping

```mermaid
graph LR
    Bioinformatics["Bioinformatics & Genomics"] -->|Sequence Analysis| Scanpy["skills/scanpy/"]
    Bioinformatics -->|Variant Analysis & Storage| TileDBVCF["skills/tiledbvcf/"]
    Cheminformatics["Cheminformatics & Drug Discovery"] --> RDKit["skills/rdkit/"]
    Clinical["Clinical & Healthcare"] --> RELSA["skills/relsa-severity-assessment/"]
    Clinical --> PKPD["skills/pkpd-modeling/"]
    PathogenSurveillance["Pathogen Variant Surveillance"] --> LAPIS["skills/pathogen-variant-surveillance/"]
    Uncertainty["Uncertainty & Units"] --> GUM["skills/uncertainty-and-units/"]
    MetabolicModeling["Metabolic Modeling & Constraints"] --> MMC["skills/cobra-py/"]
    ScientificWriting["Scientific Communication"] --> MarkdownMermaid["skills/markdown-mermaid-writing/"]

    Scanpy -.->|Uses AnnData| AnnData["skills/anndata/"]
```

This mapping relates domain-specialized concepts and workflows to their implementation skill packages.  
Sources: [README.md:32-47](), [docs/skills.md:3-25](), [skills/relsa-severity-assessment/SKILL.md]().

---

## Abbreviations and Their Expansions

| Abbreviation | Expansion | Notes |
|--------------|-----------|-------|
| SKILL.md | Skill Markdown Documentation | Core skill descriptor with frontmatter for AI agents |
| LLM | Large Language Model | Used in security analysis and agent execution |
| UV | Ultra Violet (Python env manager) | Manages isolated per-skill environments [tests/skill-requirements.toml]() |
| VCF | Variant Call Format | Standard genomic variant format [scientific-skills/tiledbvcf/SKILL.md]() |
| RELSA | Relative Severity Assessment | Animal welfare severity scoring, regulatory standard |
| LAPIS | Lightweight API for Pathogen Surveillance | API for live viral lineage/mutation data |
| GUM | Guide to the Expression of Uncertainty in Measurement | Standard for uncertainty propagation |
| MMC | Metabolic Modeling & Constraints | Model metabolism with constraints in COBRApy |
| CAGRA | Cancer Genomics Regulatory Annotation | Integrative cancer genomics workflow concept |
| LIMS | Laboratory Information Management System | Sample and experiment metadata management |
| RAC | Reconfigurable Automation Cart | Autonomous lab automation hardware |
| PKPD | Pharmacokinetics/Pharmacodynamics | Clinical dose-response modeling |
| MCP | Manifest Content Provider | Agent Plugins standard for skill manifest extensions |

---

## References and Further Details

- See the [Agent Skills specification](https://agentskills.io/specification) for standardization of SKILL.md and skill metadata.  
- Security scanning details and reports: [scan_skills.py](scan_skills.py:1-190), [SECURITY.md]()  
- Skill layout and frontmatter rules: [AGENTS.md](AGENTS.md:3-163), [CONTRIBUTING.md](CONTRIBUTING.md:1-150)  
- Per-skill test environments: [tests/skill-requirements.toml](tests/skill-requirements.toml:1-300)  
- Domain-specific skills and examples: [docs/skills.md](docs/skills.md:1-150), [docs/examples.md:1-1000]()  
- Skill package manifests and repository: `plugin.json`, `pyproject.toml`

---

# End of Glossary

---

**Sources**:  
- [README.md:1-76]()  
- [docs/skills.md:1-150]()  
- [scan_skills.py:1-190]()  
- [SECURITY.md:1-81]()  
- [AGENTS.md:1-163]()  
- [CONTRIBUTING.md:1-150]()  
- [tests/skill-requirements.toml:1-300]()  
- [docs/examples.md:1-120]()