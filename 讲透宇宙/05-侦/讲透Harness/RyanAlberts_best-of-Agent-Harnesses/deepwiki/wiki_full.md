# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/social-preview.svg](assets/social-preview.svg)
- [config/header.md](config/header.md)
- [llms.txt](llms.txt)
- [projects.yaml](projects.yaml)

</details>



`best-of-Agent-Harnesses` is a curated, ranked catalog of 164 AI agent harnesses, orchestration frameworks, and harness techniques designed for reliable agentic systems [README.md:1-12]. Beyond the human-readable markdown lists, the repository houses a deterministic generation pipeline [projects.yaml:1-10], machine-readable data feeds (`harnesses.json`, `llms.txt`) [llms.txt:1-6], a fully searchable static site renderer [README.md:19-20], and a Model Context Protocol (MCP) server that allows coding agents to query the catalog directly [README.md:23-24]. 

The system treats `projects.yaml` as the single source of truth, transforming declarative definitions into richly-annotated markdown tables, vector feeds, visual SVG landscape plots, and API responses.

### System Architecture and Code Entities

The diagram below maps the high-level natural language concepts of the project to their concrete code entities within the repository topology.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Config["Single Source of Truth Catalog"]
        Pipeline["Deterministic Generation Pipeline"]
        DataFeeds["Machine-Readable Data Feeds"]
        MCPServer["Agent Query Server"]
        Visuals["Landscape & Axes Visualizations"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ProjectsYAML["projects.yaml"]
        GeneratePy["scripts/generate.py"]
        AttributesDir["attributes/ (88 deep-dive files)"]
        HarnessesJson["harnesses.json"]
        LlmsTxt["llms.txt"]
        MCPServerPy["mcp/server.py"]
        LandscapeSvg["assets/landscape.svg"]
        AxesGridSvg["assets/axes-grid.svg"]
    end

    Config --> ProjectsYAML
    Config --> AttributesDir
    Pipeline --> GeneratePy
    Visuals --> LandscapeSvg
    Visuals --> AxesGridSvg
    DataFeeds --> HarnessesJson
    DataFeeds --> LlmsTxt
    MCPServer --> MCPServerPy

    ProjectsYAML -.->|consumed by| GeneratePy
    AttributesDir -.->|consumed by| GeneratePy
    GeneratePy -.->|emits| HarnessesJson
    GeneratePy -.->|emits| LandscapeSvg
```
*Sources: [README.md:1-71](), [projects.yaml:1-57](), [llms.txt:1-10]*

---

## 1.1 Repository Layout and Getting Started

The repository is structured into distinct functional domains, isolating raw data definitions, generation scripts, test suites, and client interfaces into dedicated directories. The core components include `scripts/` for pipeline execution, `attributes/` for qualitative project deep dives, `comparisons/` for head-to-head decision guides, and `mcp/` for the Model Context Protocol server.

For details on directory-by-directory tours and local development instructions, see [Repository Layout and Getting Started](#1.1).

*Sources: [README.md:1-71](), [projects.yaml:1-50]*

---

## 1.2 Core Concepts: Harnesses, Autonomy, Recovery, Adoption Surface

Understanding the catalog requires familiarity with its core domain taxonomy. An agent harness is defined as the runtime surrounding an LLM loop—managing tool authorization, context windows, state recovery, and safety guardrails [README.md:26-31]. Projects are systematically classified across multiple axes: progressive disclosure patterns, adoption-surface tiers (simplicity versus capability), designed autonomy regimes, failure-recovery capabilities, and headless/durable runtime markers (★ and ✱) [README.md:40-49].

For details on the domain taxonomy and rating criteria, see [Core Concepts: Harnesses, Autonomy, Recovery, Adoption Surface](#1.2).

*Sources: [README.md:26-49](), [projects.yaml:11-48]*

---

# Page: Repository Layout and Getting Started

# Repository Layout and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/git-author.mdc](.cursor/rules/git-author.mdc)
- [.gitignore](.gitignore)
- [CITATION.cff](CITATION.cff)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [tests/test_build_site.py](tests/test_build_site.py)
- [tests/test_radar.py](tests/test_radar.py)

</details>



## Purpose and Scope

This page provides a comprehensive tour of the `best-of-Agent-Harnesses` repository layout, detailing the responsibilities of each top-level directory (`scripts/`, `attributes/`, `comparisons/`, `mcp/`, `assets/`, `config/`, `template/`, and `tests/`). It outlines the local development workflow, explaining how the deterministic generation pipeline (`scripts/generate.py`), static site renderer (`build_site.py`), and pytest suite (`tests/`) operate together to maintain consistency across all data artifacts and documentation.

Sources: [CLAUDE.md:1-61](), [CONTRIBUTING.md:1-55](), [CITATION.cff:1-25]()

---

## Directory-by-Directory Tour

The repository structure isolates source configuration, deep-dive research assets, documentation comparisons, the MCP server, and automated testing.

```
best-of-Agent-Harnesses/
├── assets/         # Static visual outputs, logos, and generated SVGs
├── attributes/     # Per-project deep-dive markdown research files (88+ files)
├── comparisons/    # Editorial markdown decision guides and architectural comparisons
├── config/         # Fragment files included during generation (headers, footers, etc.)
├── mcp/            # Model Context Protocol server exposing the catalog to agents
├── scripts/        # Python automation scripts for generation, scraping, and verification
├── template/       # Scaffold directory for new contributions or project records
└── tests/          # pytest unit and integration test suite
```

### 1. `scripts/`
Contains core Python scripts responsible for parsing project metadata, calculating metrics, emitting documentation (`README.md`, `projects.yaml`, `TAGS.md`), and refreshing telemetry such as GitHub stars and contributor graphs. The primary entrypoint is `scripts/generate.py`, accompanied by maintenance helpers.

### 2. `attributes/`
Houses per-project deep-dive research records (88+ markdown files). Each file corresponds to a cataloged harness, following the `RUBRIC.md` schema to document architectural components, state management, security boundaries, and evaluation metrics.

### 3. `comparisons/`
Holds 13 editorial markdown documents (`comparisons/`) contrasting distinct agent paradigms, including terminal coding agents, memory layers, multi-agent orchestration frameworks, and sandboxed execution runtimes.

### 4. `mcp/`
Implements the Model Context Protocol (MCP) server (`mcp/server.py`). This component allows external coding agents (such as Claude Code or custom MCP clients) to query the catalog, execute recommendations, search harnesses, and compare runtimes directly via tool calls.

### 5. `assets/`
Stores auto-generated visual artifacts such as landscape SVGs, axis-grid diagrams, and social preview badges plotted from catalog metadata.

### 6. `config/`
Maintains structural fragments (such as `config/header.md`) that are injected into generated Markdown files and static site pages during the build process.

### 7. `template/`
Provides scaffold files used when bootstrapping new project entries or rubric evaluations.

### 8. `tests/`
Contains the automated validation suite built on `pytest`. It guards data schemas, attribute formatting, graveyard rules, radar hydration, integrity flags, and end-to-end static site builds.

Sources: [CONTRIBUTING.md:1-64](), [tests/test_build_site.py:1-37](), [tests/test_radar.py:1-32]()

---

## Natural Language Space to Code Entity Space: Generation Pipeline

To understand how high-level project definitions translate into machine-readable and human-readable artifacts, the generation pipeline maps raw Python definitions (`Project` dataclasses) inside `scripts/generate.py` to outputs like `README.md`, `harnesses.json`, and `harnesses.jsonld`.

```mermaid
graph TD
    sub5["Natural Language: Project Metadata"]
    sub5 -->|Project Dataclass| N1["scripts/generate.py"]
    
    sub6["Code Entity Space"]
    N1 -->|Calls emit_readme| O1["README.md"]
    N1 -->|Calls emit_yaml| O2["projects.yaml"]
    N1 -->|Calls emit_json| O3["harnesses.json"]
    N1 -->|Calls emit_jsonld| O4["harnesses.jsonld"]
    N1 -->|Calls emit_llms_txt| O5["llms.txt"]

    style N1 fill:#fff,stroke:#000,stroke-width:2px
    style O1 fill:#fff,stroke:#000,stroke-width:1px
    style O2 fill:#fff,stroke:#000,stroke-width:1px
    style O3 fill:#fff,stroke:#000,stroke-width:1px
    style O4 fill:#fff,stroke:#000,stroke-width:1px
    style O5 fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [CONTRIBUTING.md:1-55](), [CLAUDE.md:45-53]()

---

## Running the Generator Locally

All derived files—including `README.md`, `projects.yaml`, `TAGS.md`, `harnesses.json`, `harnesses.jsonld`, and `llms.txt`—are produced deterministically by `scripts/generate.py`. Hand-editing these files directly is prohibited, as subsequent runs of the generator will overwrite them.

### Step-by-Step Generation Workflow

1. Modify or add project definitions within `scripts/generate.py` (updating `PROJECTS`, `META`, or `AXES`).
2. Execute the generator script from the repository root:
   ```sh
   python3 scripts/generate.py
   ```
3. Verify that changes propagate correctly to the generated output targets.

```mermaid
graph TD
    sub7["Developer Action Space"]
    A1["Edit scripts/generate.py"] -->|Execute| A2["python3 scripts/generate.py"]
    A2 -->|Trigger Python Main| A3["generate.main()"]
    
    sub8["Code Entity Space"]
    A3 -->|Validate Orphans| B1["check_orphans()"]
    A3 -->|Render Artifacts| B2["emit_readme(), emit_yaml(), emit_json()"]
    B2 -->|Output Files| C1["README.md, harnesses.json, projects.yaml"]

    style A3 fill:#fff,stroke:#000,stroke-width:2px
    style B1 fill:#fff,stroke:#000,stroke-width:1px
    style B2 fill:#fff,stroke:#000,stroke-width:1px
    style C1 fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [CLAUDE.md:45-53](), [CONTRIBUTING.md:1-55]()

---

## Running Tests Locally

The test suite ensures structural integrity, schema compliance, and end-to-end site rendering correctness. 

### Executing the Test Suite

Run pytest via `python3 -m pytest`:

```sh
python3 -m pytest tests/ -q
```

### Test Suite Architecture and Guards

The test framework validates specific functional boundaries across the repository:
- **`tests/test_build_site.py`**: Executes end-to-end site builds (`build_site.build()`), verifying that graveyard filters operate correctly and that generated pages, sitemaps, and category indices exist without throwing rendering exceptions.
- **`tests/test_radar.py`**: Validates `radar_entries()` hydration, ensuring editorial pins in `curation-queue.json` correctly resolve star counts and descriptions while filtering out already-listed projects.

Sources: [CONTRIBUTING.md:47-54](), [tests/test_build_site.py:1-37](), [tests/test_radar.py:1-32]()

---

# Page: Core Concepts: Harnesses, Autonomy, Recovery, Adoption Surface

# Core Concepts: Harnesses, Autonomy, Recovery, Adoption Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/axes-grid.svg](assets/axes-grid.svg)
- [assets/social-preview.svg](assets/social-preview.svg)
- [config/header.md](config/header.md)
- [projects.yaml](projects.yaml)

</details>



This page defines the domain taxonomy of `best-of-Agent-Harnesses`. It details the structural anatomy of an agent harness, progressive disclosure patterns, adoption-surface tiers, autonomy and recovery tiers, headless and durable execution markers, and the operational roles of the graveyard and radar.

---

## 1. What is an Agent Harness? (The ACI and OS Analogy)

In the taxonomy of the codebase, a foundational distinction separates the raw language model from the agent runtime. As outlined in [README.md:26-31](), a model answers queries, whereas an agent acts upon an environment. An **agent harness** is the execution environment that bridges the gap between model thought and environment interaction.

The architecture relies on three foundational conceptual models:
1. **The OS Kernel Analogy**: As described in [config/header.md:17-22](), Andrej Karpathy's architectural framing views the LLM as the kernel process of a new operating system, while the harness represents the rest of the OS (the scheduler, permissions engine, tool dispatch, and memory management).
2. **The Agent-Computer Interface (ACI)**: Derived from the SWE-agent research [config/header.md:17-22](), the ACI dictates that how tools, system prompts, and feedback loops are presented alters model performance independently of base model capabilities.
3. **The Control Loop**: Simon Willison's formulation—that an LLM agent runs tools in a loop to achieve a goal—is managed entirely by the harness, which dictates tool whitelists, human-in-the-loop approval gates, state preservation, and crash recovery [README.md:26-31]().

```mermaid
graph TD
    subgraph "Model Space"
        A["LLM Kernel Process"]
    end
    subgraph "Harness Space (projects.yaml)"
        B["Tool Dispatcher"] --> C["Approval Gatekeeper"]
        C --> D["Context State Manager"]
        D --> E["Crash Recovery Engine"]
    end
    A -->|"Generates Tool Call"| B
    B -->|"Executes / Returns Observation"| A

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1.1: Bridging model outputs to environment interactions via the harness runtime.*

Sources: [README.md:26-31](), [config/header.md:17-22](), [projects.yaml:1-57]()

---

## 2. Progressive Disclosure & Context Management

Progressive disclosure patterns organize information hierarchically to prevent token context saturation. Rather than dumping an entire codebase into an LLM context window (an encyclopedia approach), progressive disclosure harnesses treat context as a map, revealing details on demand.

In [projects.yaml:11-14](), the `progressive-disclosure` category formalizes this concept, encompassing directory-level context files (`AGENTS.md`, `CLAUDE.md`), hierarchical tool discovery mechanisms, and runtime prompt generators.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Map vs Encyclopedia Principle"]
        NL2["On-Demand Tool Discovery"]
    end
    subgraph "CodeEntitySpace"
        P1["projects.yaml (progressive-disclosure)"]
        P2["generate.py Emitter Pipeline"]
    end
    NL1 -->|"Classified By"| P1
    NL2 -->|"Rendered By"| P2

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1.2: Mapping progressive disclosure concepts to catalog entities.*

Sources: [projects.yaml:11-14](), [projects.yaml:58-85]()

---

## 3. Adoption-Surface Tiers

The repository classifies projects across an **adoption surface area** axis (simplicity vs. capability), plotted against GitHub stars [README.md:40-45](). Adoption surface measures the amount of operational friction required to integrate a harness:

- **Low Adoption Surface (Libraries & SDKs)**: Lightweight primitives, tool loops, and provider-agnostic harness modules [projects.yaml:45-48] that can be embedded directly into custom codebases with minimal workflow disruption.
- **Medium Adoption Surface (Skill Packs & Configs)**: Prompt libraries, slash commands, and configuration bundles (such as Claude Code skill packs) that alter coding agent behaviors within existing IDE tools [README.md:65]().
- **High Adoption Surface (Coding Agent Products & Personal Runtimes)**: Turnkey applications, CLI suites, IDE extensions, and self-hosted daemons that dictate the entire user interaction loop, environment setup, and tool execution policy [README.md:56-60]().

```mermaid
graph LR
    subgraph "AdoptionSurfaceTiers"
        T1["Libraries / SDKs"] -->|"Increasing Friction"| T2["Skill Packs / Configs"]
        T2 --> T3["Coding Agent Products & Daemons"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1.3: Progression of adoption surface tiers from lightweight primitives to full products.*

Sources: [README.md:40-45](), [projects.yaml:15-23](), [projects.yaml:45-48]()

---

## 4. Autonomy and Recovery Tiers

The taxonomy maps loop-owning projects across a two-dimensional grid measuring **Autonomy** (how much unsupervised rope the harness gives) and **Recovery** (what happens when a run crashes mid-task) [README.md:46-49]().

### Autonomy Tiers (X-Axis)
1. **Step-Gated**: Requires human confirmation for every execution step.
2. **Checkpoint-Gated**: Pauses at logical milestones or file modifications for verification.
3. **Bounded**: Operates freely within pre-configured token, step, or tool constraints.
4. **Headless (`★`)**: Designed for unattended fleets and automated CI execution without human interaction [assets/axes-grid.svg:16-20]().

### Recovery Tiers (Y-Axis)
1. **None**: A process crash or unhandled exception results in complete state loss; the task must be restarted from scratch [assets/axes-grid.svg:21-25]().
2. **Retry**: Implements basic loop-level exception catching and retry policies.
3. **Resumable**: Serializes state to disk, enabling manual or automated session restoration.
4. **Durable (`✱`)**: Built on transactional state machines or durable execution runtimes that survive host restarts and system reboots seamlessly [assets/axes-grid.svg:21-25]().

```mermaid
graph TD
    subgraph "AutonomyRecoveryGrid"
        R4["Durable (✱)"]
        R3["Resumable"]
        R2["Retry"]
        R1["None"]
        
        A1["Step-Gated"] --> A2["Checkpoint-Gated"] --> A3["Bounded"] --> A4["Headless (★)"]
    end
    subgraph "CodeArtifact"
        SV["assets/axes-grid.svg"]
    end
    AutonomyRecoveryGrid -.->|"Programmatically Plotted By"| SV

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1.4: Mapping autonomy and recovery tiers to grid visualization scripts.*

Sources: [README.md:46-49](), [assets/axes-grid.svg:1-36]()

---

## 5. Graveyard, Radar, and Integrity Markers

To maintain data integrity across 164+ cataloged entries, the system relies on specialized curation states:

- **Graveyard**: Tracks deprecated, abandoned, or superseded harnesses to preserve historical reference without polluting active recommendation lists.
- **Radar**: Identifies emerging or candidate projects undergoing observation before full catalog inclusion.
- **Integrity Flags**: Automated validation checks that monitor repository health, broken URLs, and metadata compliance.

```mermaid
graph TD
    subgraph "CurationLifecycle"
        C1["Candidate Queue"] --> C2["Active Catalog (projects.yaml)"]
        C2 --> C3["Graveyard (Archived)"]
        C2 --> C4["Integrity Flagged"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1.5: Project lifecycle tracking through curation queues and integrity states.*

Sources: [projects.yaml:1-57]()

---

# Page: Catalog Data Model

# Catalog Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/social-preview.svg](assets/social-preview.svg)
- [config/header.md](config/header.md)
- [projects.yaml](projects.yaml)
- [scripts/generate.py](scripts/generate.py)

</details>



The catalog data model serves as the single source of truth for all projects, metadata taxonomies, and derived artifacts within `best-of-Agent-Harnesses`. It bridges human-curated descriptive text and structured YAML inputs to strongly typed Python dataclasses, which in turn drive all markdown indices, machine-readable JSON feeds, schema graphs, and agent-focused indexes. 

The core data definitions are centralized in `scripts/generate.py` [scripts/generate.py:1-35]() and populated through `projects.yaml` [projects.yaml:1-677]().

---

## Data Model Architecture and Code Entity Mapping

To understand how raw project entries and qualitative text descriptions translate into structured catalog entries, we map the natural language domain to the underlying Python symbols and configuration files.

### Diagram 1: Project Metadata Ingestion and Tagging Logic

```mermaid
graph TD
    A["Raw Project Entry"] -->|Parsed by| B["projects.yaml" style="projects.yaml:57-170"]
    B -->|Instantiates| C["Project Dataclass" style="scripts/generate.py:15-34"]
    D["Description & Axis Text" style="scripts/generate.py:70-75"] -->|Evaluated by| E["TAG_RULES Vocabulary" style="scripts/generate.py:38-61"]
    E -->|Matches via regex| F["auto_tag function" style="scripts/generate.py:70-92"]
    C --> F
    F -->|Produces canonical tags| G["Sorted Tag Chips" style="scripts/generate.py:95-101"]
```
Sources: [scripts/generate.py:15-101](), [projects.yaml:57-170]()

---

## Generation Flow and Derived Artifacts

The catalog does not rely on hand-edited output files for its primary lists. Instead, `scripts/generate.py` acts as the deterministic compiler that ingests the core data model and emits multiple downstream targets.

### Diagram 2: Catalog Generation and Output Artifact Pipeline

```mermaid
graph TD
    A["projects.yaml" style="projects.yaml:1-100"] -->|Read by| B["scripts/generate.py main()" style="scripts/generate.py:1-10"]
    C["attributes/ Deep-Dive Files" style="attributes/"] -->|Scanned by validation logic| B
    B -->|Emits| D["README.md" style="README.md"]
    B -->|Emits| E["harnesses.json" style="harnesses.json"]
    B -->|Emits| F["JSON-LD & Feed Artifacts" style="feed.json"]
```
Sources: [scripts/generate.py:1-10](), [projects.yaml:1-10]()

---

## Child Topics and Detailed Documentation

The catalog data model is partitioned into distinct sub-systems, each handled by a dedicated child section and set of files:

### 2.1 Project Records, Categories, and Tags
Defines the `Project` dataclass schema, the `CATEGORIES` taxonomy list, structural metadata (`META`/`AXES`), and the canonical tag vocabulary defined in `TAG_RULES`. Explains how `projects.yaml` and `TAGS.md` are deterministically generated. For details, see [Project Records, Categories, and Tags](#2.1).
Sources: [scripts/generate.py:15-61](), [projects.yaml:11-48]()

### 2.2 Deep-Dive Attributes (`attributes/`)
Covers the per-project research files stored in `attributes/` (spanning 88 individual files), the `RUBRIC.md` schema, rating vocabularies, the mandatory evidence rule, and the validation checks performed during the build phase. For details, see [Deep-Dive Attributes (attributes/)](#2.2).
Sources: [scripts/generate.py:1-10]()

### 2.3 Machine-Readable Outputs: harnesses.json, JSON-LD, llms.txt, feed.json
Details the schemas and consumers of generated data artifacts, including `schema.org` Dataset/ItemList structured modeling and flat agent-readable index formats. For details, see [Machine-Readable Outputs: harnesses.json, JSON-LD, llms.txt, feed.json](#2.3).
Sources: [scripts/generate.py:1-10]()

### 2.4 Curation Pipeline: Graveyard, Radar, and Integrity Flags
Explains how archived, integrity-flagged, and candidate projects are tracked via `curation-queue.json`, `ARCHIVED`/`INTEGRITY_FLAGGED` state maps, and contributor records. For details, see [Curation Pipeline: Graveyard, Radar, and Integrity Flags](#2.4).
Sources: [scripts/generate.py:1-10]()

---

# Page: Project Records, Categories, and Tags

# Project Records, Categories, and Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TAGS.md](TAGS.md)
- [assets/social-preview.svg](assets/social-preview.svg)
- [config/header.md](config/header.md)
- [projects.yaml](projects.yaml)
- [scripts/generate.py](scripts/generate.py)

</details>



## Purpose and Scope
This page documents the core data model and classification structures that power the `best-of-Agent-Harnesses` catalog. It covers the `Project` dataclass implementation, the category taxonomy (`CATEGORIES`), the canonical tag vocabulary (`TAG_RULES`), and the deterministic derivation pipeline that translates structured definitions into `projects.yaml`, `TAGS.md`, and other catalog views.

Sources: `scripts/generate.py:1-6`(), `projects.yaml:1-10`()

---

## The `Project` Dataclass
Every item in the catalog is represented in code by the `Project` dataclass defined in `scripts/generate.py`. This class encapsulates metadata such as repository identifiers, licensing markers, descriptive axes, and user-defined or inferred tags.

```python
@dataclass
class Project:
    name: str
    github_id: str
    description: str
    axis: str
    oss: str = "✅"
    labels: list = field(default_factory=list)
    link_name: str = ""  # If set, override display name in link
    extra_tags: list = field(default_factory=list)  # manual tag overrides/additions
```

### Computed Properties
* `display_name`: Returns `link_name` if explicitly configured, falling back to `name` [scripts/generate.py:27-28]().
* `tags`: Dynamically evaluates the project's attributes against `TAG_RULES`, language labels, and manual overrides by invoking `auto_tag(self)` [scripts/generate.py:30-32]().

```mermaid
graph TD
    subcode["scripts/generate.py"]
    Proj["Project(dataclass)"] --> PropDisplay["display_name()"]
    Proj --> PropTags["tags()"]
    PropTags --> AutoTag["auto_tag(p: Project)"]
    AutoTag --> MatchRules["TAG_RULES regex matching"]
    AutoTag --> MapLabels["LABEL_TO_TAG resolution"]
    AutoTag --> ExtraTags["extra_tags append"]

    style Proj fill:#none,stroke:#333
    style AutoTag fill:#none,stroke:#333
```
Sources: `scripts/generate.py:15-33`(), `scripts/generate.py:70-92`()

---

## Category Taxonomy (`CATEGORIES`)
The catalog partitions 164+ agent harnesses into distinct architectural domains. These are defined as a list of tuples in `scripts/generate.py` and mirrored inside `projects.yaml` under the `categories:` key [scripts/generate.py:119-138](), [projects.yaml:11-48](). 

Each category entry consists of:
1. **Slug**: A URL-safe identifier (e.g., `progressive-disclosure`, `coding-agent-products`).
2. **Title**: Human-readable header name.
3. **Subtitle**: A detailed scope definition explaining what architectural layers or patterns belong in the category.

The primary categories include:
* `progressive-disclosure`: Context and tool compression layers [scripts/generate.py:120-121]().
* `coding-agent-products`: Turnkey IDE extensions, CLIs, and workspaces [scripts/generate.py:122-123]().
* `coding-harness-configs`: Skill packs and meta-prompting frameworks [scripts/generate.py:124-125]().
* `personal-agent-runtimes`: Self-hosted daemon agents [scripts/generate.py:126-127]().
* `frameworks`: General-purpose agent and LLM application layers [scripts/generate.py:128-129]().
* `multi-agent`: Multi-agent coordination and handoff patterns [scripts/generate.py:130-131]().
* `plugins-mcp-cli`: Concrete MCP servers and utility toolsets [scripts/generate.py:132-133]().
* `memory`: Persistent state and knowledge graph layers [scripts/generate.py:134-135]().
* `evaluation`: Benchmarking and scoring harnesses [scripts/generate.py:136-137]().
* `observability`: Tracing and eval-ops platforms [scripts/generate.py:139-141]().

Sources: `scripts/generate.py:119-138`(), `projects.yaml:11-48`()

---

## Canonical Tag Vocabulary (`TAG_RULES`)
Tags provide cross-cutting indices across categories. The `TAG_RULES` list in `scripts/generate.py` establishes a prioritized vocabulary ordered by discriminative value (most useful/specific tags evaluated first) [scripts/generate.py:38-61]().

### Tag Matching Mechanics
The `auto_tag(p)` function evaluates concatenated project description and axis strings against regular expression patterns defined in `TAG_RULES` [scripts/generate.py:70-92](). 

```mermaid
graph TD
    subcode["scripts/generate.py"]
    ProjObj["Project Instance"] --> ConcatText["text = f'{p.description} {p.axis}'"]
    ConcatText --> IterateRules["Iterate TAG_RULES"]
    IterateRules --> RegExMatch["re.search(pat, text)"]
    RegExMatch -->|Match Found| AppendTag["Append to matched list"]
    IterateRules --> LabelMap["LABEL_TO_TAG lookup"]
    LabelMap --> AppendLabel["Append language tag"]
    AppendTag --> Extra["extra_tags processed"]
    AppendLabel --> Extra
    Extra --> FinalTags["Return sorted unique tags"]

    style ProjObj fill:#none,stroke:#333
    style auto_tag fill:#none,stroke:#333
```

Language labels attached to projects (e.g., `python`, `javascript`) are mapped via `LABEL_TO_TAG` to canonical tags such as `python` or `typescript` [scripts/generate.py:63-64](). Manual overrides can be injected via `extra_tags` [scripts/generate.py:24](). Rendered tag lists are capped at `MAX_TAG_CHIPS = 5` for interface readability when displayed as inline chips [scripts/generate.py:66-100]().

Sources: `scripts/generate.py:38-92`(), `scripts/generate.py:63-100`()

---

## Data Derivation and Derived Artifacts
The repository adheres to a **no-hand-edit rule** for generated outputs [scripts/generate.py:1-6](). Structured Python definitions in `scripts/generate.py` and declarative data in `projects.yaml` serve as the single source of truth. Running `scripts/generate.py` deterministically builds secondary views such as `README.md`, `TAGS.md`, and machine-readable data feeds [scripts/generate.py:1-6](), [TAGS.md:1-5]().

```mermaid
graph TD
    subcode["scripts/generate.py & projects.yaml"]
    PY["scripts/generate.py (Python Structures)"] --> GenScript["python scripts/generate.py"]
    YAML["projects.yaml"] --> GenScript
    GenScript --> OutReadme["README.md"]
    GenScript --> OutTags["TAGS.md"]
    GenScript --> OutJSON["harnesses.json (via downstream builders)"]

    style PY fill:#none,stroke:#333
    style GenScript fill:#none,stroke:#333
    style OutTags fill:#none,stroke:#333
```

`TAGS.md` is auto-generated to provide a cross-reference view where every canonical tag lists its associated projects, grouped by category and sorted by GitHub stars [TAGS.md:1-10]().

Sources: `scripts/generate.py:1-6`(), `TAGS.md:1-10`(), `projects.yaml:1-10`()

---

# Page: Deep-Dive Attributes (attributes/)

# Deep-Dive Attributes (attributes/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [attributes/RUBRIC.md](attributes/RUBRIC.md)
- [attributes/codex.json](attributes/codex.json)
- [attributes/dify.json](attributes/dify.json)
- [attributes/langgraph.json](attributes/langgraph.json)

</details>



This page documents the architecture, schema, validation rules, and rating vocabularies for the per-project research files located in `attributes/` (comprising 88 files). These files provide granular capability ratings for runtime agent harnesses, serving as qualitative inputs that are validated and merged into the core catalog by the build system.

---

## 1. Directory Structure and Research Scope

The `attributes/` directory contains individual JSON files named after each project's unique catalog slug (e.g., `dify.json`, `codex.json`, `langgraph.json`) [attributes/RUBRIC.md:3-4](). 

### Scope Constraints
Deep-dive files are restricted strictly to **runtime harnesses**. According to `attributes/RUBRIC.md`, projects falling into the following categories carry research files:
- `progressive-disclosure` [attributes/RUBRIC.md:10]()
- `coding-agent-products` [attributes/RUBRIC.md:10]()
- `coding-harness-configs` [attributes/RUBRIC.md:10]()
- `personal-agent-runtimes` [attributes/RUBric.md:10]()
- `frameworks` [attributes/RUBric.md:10]()
- `multi-agent` [attributes/RUBric.md:10]()
- `memory` [attributes/RUBric.md:10]()
- `research-task` [attributes/RUBric.md:10]()

Projects in other categories (such as single-purpose plugins, MCP tools, evaluation benchmarks, observability tools, or pure libraries) do not carry deep-dive files [attributes/RUBric.md:11-13]().

Sources: `attributes/RUBRIC.md:1-19` [attributes/RUBric.md:1-19]()

---

## 2. File Schema and JSON Structure

Every research file conforms to a strict JSON schema defined in `attributes/RUBRIC.md` [attributes/RUBRIC.md:20-38](). Each file includes metadata (`github_id`, `researched`), four qualitative capability axes, and an adoption tier (`build_vs_buy`).

```json
{
  "github_id": "langgenius/dify",
  "researched": "2026-07-19",
  "tooling_sandboxing": {
    "rating": "strong",
    "detail": "DifySandbox executes Code/Template-Transform/Code-Interpreter node code behind a seccomp system-call whitelist...",
    "evidence": "https://dify.ai/blog/difysandbox-goes-open-source-secure-execution-of-code"
  },
  "context_memory": {
    "rating": "strong",
    "detail": "Session-scoped Conversation Variables handle short-term context, while Knowledge Bases persist document content...",
    "evidence": "https://docs.dify.ai/en/cloud/use-dify/knowledge/readme"
  },
  "lifecycle_hooks": {
    "rating": "full",
    "detail": "The moderation extension exposes app.moderation.input and app.moderation.output hooks...",
    "evidence": "https://legacy-docs.dify.ai/guides/extension/api-based-extension/moderation"
  },
  "prompt_optimization": {
    "rating": "native",
    "detail": "The Prompt IDE ships a built-in Prompt Generator that feeds the previous run's output back to an LLM...",
    "evidence": "https://github.com/langgenius/dify/blob/main/api/core/llm_generator/prompts.py"
  },
  "build_vs_buy": {
    "tier": 2,
    "label": "blueprint",
    "detail": "Repo installs the self-hostable Community Edition (Docker Compose); Dify Cloud is a named hosted alternative...",
    "evidence": "https://raw.githubusercontent.com/langgenius/dify/HEAD/README.md"
  }
}
```

Sources: `attributes/dify.json:1-30` [attributes/dify.json:1-30](), `attributes/RUBRIC.md:20-38` [attributes/RUBRIC.md:20-38]()

---

## 3. Rating Vocabularies and the Evidence Rule

To prevent speculation and marketing-driven inflation, ratings are strictly governed by vocabulary constraints and the **Evidence Rule** [attributes/RUBRIC.md:15-18]().

### The Evidence Rule
Every rating except `unknown` **must** carry an `evidence` URL pointing directly to a documentation page, README section, or source file demonstrating the capability [attributes/RUBRIC.md:15-16](). If verifiable evidence cannot be located, the rating must be set to `unknown` with a one-line detail explaining what was investigated [attributes/RUBRIC.md:16-17](). Inferring a rating from marketing copy alone is explicitly forbidden [attributes/RUBRIC.md:17-18]().

### Rating Vocabularies by Axis
1. **`tooling_sandboxing`**: `strong | basic | none | unknown` [attributes/RUBRIC.md:34]()
2. **`context_memory`**: `strong | basic | none | unknown` [attributes/RUBRIC.md:34]()
3. **`lifecycle_hooks`**: `full | partial | none | unknown` [attributes/RUBRIC.md:35-36]()
4. **`prompt_optimization`**: `native | configurable | none | unknown` [attributes/RUBRIC.md:35-36]()
5. **`build_vs_buy`**: Categorized by `tier` (`1`, `2`, or `3`) and matching `label` (`build`, `blueprint`, or `managed`) [attributes/RUBRIC.md:36-37]().

Sources: `attributes/RUBRIC.md:15-38` [attributes/RUBRIC.md:15-38]()

---

## 4. Axis Definitions and Evaluation Criteria

Each axis evaluates a specific dimension of agent harness architecture:

### Tooling Sandboxing (`tooling_sandboxing`)
Evaluates how tool execution is contained [attributes/RUBRIC.md:41-42]():
- **`strong`**: Enforced isolation ships in the harness and governs default execution paths (container/VM/microVM, command allowlists, restricted filesystems) [attributes/RUBRIC.md:48-52]().
- **`basic`**: Approval gates or configurable restrictions exist, but execution occurs on the host by default [attributes/RUBRIC.md:53-54]().
- **`none`**: Tools and commands run directly with user privileges [attributes/RUBRIC.md:55]().
- **`unknown`**: No evidence available [attributes/RUBRIC.md:56]().

### Context Memory (`context_memory`)
Evaluates cross-session persistence and context engineering [attributes/RUBRIC.md:58-61]():
- **`strong`**: Persistent memory across sessions (vector/graph/file) or built-in context compaction/summarization and session resume [attributes/RUBRIC.md:59-61](). (Tool-definition progressive disclosure alone is rated `basic` at most) [attributes/RUBRIC.md:61-62]().
- **`basic`**: Manages live session context (history threading, token budgeting) without cross-session persistence [attributes/RUBRIC.md:63-64]().
- **`none`**: Stateless request/response model [attributes/RUBRIC.md:65]().
- **`unknown`**: No evidence available [attributes/RUBRIC.md:66]().

### Lifecycle Hooks (`lifecycle_hooks`)
Evaluates programmable interception points (before, during, and after execution) [attributes/RUBRIC.md:68-70]().
- **`full`**: User-definable before AND after hooks that can **block** or rewrite actions (pre-tool validation, policy enforcement) plus tracing [attributes/RUBRIC.md:72-76](). Fixed UI approval prompts are rated `partial` [attributes/RUBRIC.md:75-76]().
- **`partial`**: Observable event callbacks or trace logging exist, but cannot veto an action before execution [attributes/RUBRIC.md:77-80]().
- **`none`**: No interception surface [attributes/RUBRIC.md:81]().
- **`unknown`**: No evidence available [attributes/RUBRIC.md:82]().

### Prompt Optimization (`prompt_optimization`)
Evaluates runtime prompt refinement support [attributes/RUBRIC.md:84]():
- **`native`**: Harness optimizes its own prompts via refinement loops, automatic prompt tuning, or eval-driven search [attributes/RUBRIC.md:85-86]().
- **`configurable`**: User-specific rules or instruction layering (`CLAUDE.md`, `AGENTS.md`) are supported, but without automatic tuning [attributes/RUBRIC.md:87-90]().
- **`none`**: Prompts are hardcoded [attributes/RUBRIC.md:90]().
- **`unknown`**: No evidence available [attributes/RUBRIC.md:91]().

### Build vs. Buy (`build_vs_buy`)
Evaluates scaling and architectural adoption tiers [attributes/RUBRIC.md:93-95]().
- **Tier 1 (`build`)**: **Direct API orchestration.** Developer writes and owns the loop; project is an SDK or primitive set [attributes/RUBRIC.md:97-99]().
- **Tier 2 (`blueprint`)**: **Agent blueprints & frameworks.** Opinionated, self-hostable runtimes or frameworks configured via blueprints and rules [attributes/RUBRIC.md:100-103]().
- **Tier 3 (`managed`)**: **Managed infrastructure.** Execution stack runs on a vendor-hosted control plane [attributes/RUBRIC.md:104-106]().

Sources: `attributes/RUBRIC.md:39-111` [attributes/RUBRIC.md:39-111]()

---

## 5. Build-Time Validation and Integration

During execution of the generation pipeline, `scripts/generate.py` reads all JSON files in `attributes/`, validates them against the schema rules defined in `attributes/RUBRIC.md`, and merges them into each project's `deep_dive` attribute within `harnesses.json` [attributes/RUBRIC.md:4-7]().

```mermaid
graph TD
    A["attributes/dify.json"] -->|Read & Validate| B["scripts/generate.py"]
    C["attributes/codex.json"] -->|Read & Validate| B
    D["attributes/langgraph.json"] -->|Read & Validate| B
    B -->|Check Vocabularies & Evidence Rule| E{Validation Pass?}
    E -->|No| F[Fail Build Loudly]
    E -->|Yes| G["Merge into harnesses.json deep_dive object"]
    G --> H["Expose via MCP Server and Static Site"]

    subgraph "Code Entity Space"
        B
        G
    end
```
*Figure 1: Validation and data flow of deep-dive research attributes during catalog generation.*

### Rank Derivation
For numerical analysis and comparison sorting, `scripts/generate.py` maps string ratings to integer ranks [attributes/RUBRIC.md:112-114]():
- `strong / full / native` = `3` [attributes/RUBRIC.md:113]()
- `basic / partial / configurable` = `2` [attributes/RUBRIC.md:113]()
- `none` = `1` [attributes/RUBRIC.md:113]()
- `unknown` = `0` (excluded from comparisons) [attributes/RUBRIC.md:113-114]()

`build_vs_buy` is treated as categorical and does not receive a linear rank [attributes/RUBRIC.md:114]().

```mermaid
graph LR
    subcode["scripts/generate.py"]
    subcode -->|Map String Ratings| NumMap["Integer Rank Mapping"]
    NumMap -->|strong/full/native| R3["Rank 3"]
    NumMap -->|basic/partial/configurable| R2["Rank 2"]
    NumMap -->|none| R1["Rank 1"]
    NumMap -->|unknown| R0["Rank 0 (Excluded)"]
```
*Figure 2: Rank derivation logic implemented in `scripts/generate.py` for comparative scoring.*

Sources: `attributes/RUBRIC.md:4-7` [attributes/RUBRIC.md:4-7](), `attributes/RUBRIC.md:112-114` [attributes/RUBRIC.md:112-114]()

---

# Page: Machine-Readable Outputs: harnesses.json, JSON-LD, llms.txt, feed.json

# Machine-Readable Outputs: harnesses.json, JSON-LD, llms.txt, feed.json

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [feed.json](feed.json)
- [harnesses.json](harnesses.json)
- [harnesses.jsonld](harnesses.jsonld)
- [llms.txt](llms.txt)

</details>



## Purpose and Scope
This page details the schema design, generation mechanics, and consumer integrations for the machine-readable data artifacts produced by the `best-of-Agent-Harnesses` repository. These artifacts—`harnesses.json`, `harnesses.jsonld`, `llms.txt`, and `feed.json`—bridge human-curated research (`projects.yaml` and `attributes/`) and automated agent ingestion (MCP servers, LLM contexts, and semantic web scrapers). 

---

## 1. Architecture of Machine-Readable Outputs

The generation pipeline transforms normalized source files into downstream consumption formats optimized for different agentic and programmatic use cases:
- **`harnesses.json`**: The complete, authoritative database containing project records, categorization metadata, adoption-surface tiers, autonomy levels, recovery models, and deep-dive rubric scores [harnesses.json:1-63]().
- **`harnesses.jsonld`**: A Schema.org compliant `Dataset` and `ItemList` graph embedding software applications for semantic web crawlers and structured context resolvers [harnesses.jsonld:1-45]().
- **`llms.txt`**: A token-optimized, flat markdown summary providing LLMs with direct project URLs, categorization, and use-case shortcuts without parsing heavy JSON payloads [llms.txt:1-33]().
- **`feed.json`**: A JSON Feed (v1.1) document tracking weekly snapshot history, repository metrics, and catalog evolution [feed.json:1-20]().

```mermaid
graph TD
    SourceYAML["projects.yaml and attributes/*.yaml"] --> Generator["scripts/generate.py"]
    Generator --> MasterJSON["harnesses.json"]
    Generator --> LinkedData["harnesses.jsonld"]
    Generator --> FlatIndex["llms.txt"]
    Generator --> FeedJSON["feed.json"]
    
    MasterJSON --> AgentConsumers["MCP Server & Agents"]
    LinkedData --> SearchEngines["Schema.org Parsers"]
    FlatIndex --> LLMContext["Context Windows"]
    FeedJSON --> RSSReaders["Feed Subscribers"]

    style SourceYAML fill:#none,stroke:#333,stroke-width:2px
    style Generator fill:#none,stroke:#333,stroke-width:2px
    style MasterJSON fill:#none,stroke:#333,stroke-width:2px
    style LinkedData fill:#none,stroke:#333,stroke-width:2px
    style FlatIndex fill:#none,stroke:#333,stroke-width:2px
    style FeedJSON fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [harnesses.json:1-167](), [harnesses.jsonld:1-110](), [llms.txt:1-33](), [feed.json:1-120]()*

---

## 2. Master Database: `harnesses.json`

`harnesses.json` serves as the primary programmatic export of the repository. It contains a `meta` block defining the catalog taxonomy, global vocabularies, and help text [harnesses.json:2-63](), followed by structured arrays for `categories`, `use_cases`, and individual project records.

### Metadata Schema
The `meta` block structures the rating taxonomies consumed by validation tests and downstream agents:
- **`tiers`**: Adoption surface area tiers (`super simple`, `mostly simple`, `slightly complex`, `complex`) [harnesses.json:14-20]().
- **`autonomy_tiers`**: Designed autonomy regimes (`step-gated`, `checkpoint-gated`, `bounded`, `headless`) [harnesses.json:21-27]().
- **`recovery_tiers`**: Fault-tolerance and state-persistence models (`none`, `retry`, `resumable`, `durable`) [harnesses.json:28-34]().
- **`deep_dive_vocab`**: Normalized research rubrics covering `tooling_sandboxing`, `context_memory`, `lifecycle_hooks`, `prompt_optimization`, and `build_vs_buy_labels` [harnesses.json:35-61]().

```mermaid
graph LR
    HarnessesJSON["harnesses.json"] --> MetaBlock["meta object"]
    HarnessesJSON --> CategoriesArray["categories array"]
    HarnessesJSON --> UseCasesArray["use_cases array"]
    HarnessesJSON --> ProjectsArray["projects array"]

    MetaBlock --> TiersDef["adoption-surface tiers"]
    MetaBlock --> AutonomyDef["autonomy tiers"]
    MetaBlock --> RecoveryDef["recovery tiers"]
    MetaBlock --> DeepDiveVocab["deep_dive_vocab"]

    style HarnessesJSON fill:#none,stroke:#333,stroke-width:2px
    style MetaBlock fill:#none,stroke:#333,stroke-width:2px
    style ProjectsArray fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [harnesses.json:1-63]()*

---

## 3. Semantic Graph Modeling: `harnesses.jsonld`

`harnesses.jsonld` implements JSON-LD (JavaScript Object Notation for Linked Data) using the `https://schema.org` vocabulary [harnesses.jsonld:1-3](). It models the repository as a research `Dataset` containing an ordered `ItemList` of `SoftwareApplication` entities [harnesses.jsonld:3-40]().

### Structure and Properties
- **Dataset Root**: Declares `@context`, `@type: "Dataset"`, metadata licensing (`CC-BY-SA-4.0`), creator identity, and distribution download links (`contentUrl` pointing to `harnesses.json`) [harnesses.jsonld:1-29]().
- **ItemList Entity**: The `mainEntity` wraps the catalog items in an ordered sequence (`ItemListElement`) indexed from 1 to `numberOfItems` [harnesses.jsonld:30-35]().
- **SoftwareApplication Items**: Each entry maps project attributes to schema properties including `name`, `url`, `description`, `applicationCategory` (set to `DeveloperApplication`), and `keywords` [harnesses.jsonld:36-45]().

Sources: [harnesses.jsonld:1-110]()

---

## 4. Token-Optimized Flat Index: `llms.txt`

Designed specifically for AI coding agents and LLM web scrapers, `llms.txt` provides a human-readable and token-efficient index of the repository [llms.txt:1-5](). 

### Key Sections
- **Header & Scope**: Defines the curated summary, project count, star capture date, and primary links to structured JSON artifacts [llms.txt:1-8]().
- **Use-Case Shortcuts**: Bulleted lists mapping common intent queries (e.g., "I want a turnkey coding agent today", "I want a drop-in memory layer") directly to comma-delimited project names and canonical GitHub URLs [llms.txt:9-25]().
- **Decision Guides Index**: Direct Markdown links to comparison guides (e.g., `SWE-bench vs inspect_ai`, `Browser agents`) hosted on GitHub Pages [llms.txt:26-33]().

Sources: [llms.txt:1-33]()

---

## 5. Activity Feed: `feed.json`

`feed.json` implements the JSON Feed version 1.1 specification (`https://jsonfeed.org/version/1.1`) to track weekly database refreshes and synchronization events [feed.json:1-6]().

### Feed Layout
- **Metadata**: Feed title, home page URL, author attribution to Ryan Alberts, and description [feed.json:3-12]().
- **Items Array**: Historical entries (`refresh-YYYY-MM-DD`) ordered by date published [feed.json:13-20](). Each item encapsulates metadata such as active project counts, star capture dates, and top-starred project summaries in `content_text` [feed.json:14-20]().

Sources: [feed.json:1-129]()

---

# Page: Curation Pipeline: Graveyard, Radar, and Integrity Flags

# Curation Pipeline: Graveyard, Radar, and Integrity Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributors.json](contributors.json)
- [curation-queue.json](curation-queue.json)
- [tests/test_graveyard.py](tests/test_graveyard.py)
- [tests/test_render_graveyard.py](tests/test_render_graveyard.py)

</details>



This page details the curation infrastructure of `best-of-Agent-Harnesses`, explaining how projects are tracked through lifecycle phases including active maintenance, archival (`ARCHIVED`), integrity violations (`INTEGRITY_FLAGGED`), and queue state via `curation-queue.json`, lookup maps, and contributor attribution records in `contributors.json`.

Sources: `curation-queue.json`, `contributors.json`, `tests/test_graveyard.py`, `tests/test_render_graveyard.py`

---

## 1. Curation Queue and Mover Metrics (`curation-queue.json`)

The curation pipeline tracks the evolving metrics and metadata of candidate and active agent harnesses using `curation-queue.json`. This machine-readable queue records generation timestamps and tracks repository movers through star delta shifts.

Each entry in `curation-queue.json` specifies a repository identifier (`id`), its previous star count (`from`), and its updated star count (`to`) [curation-queue.json:3-13](). These records enable automated detection of rising agent harnesses, declining activity, and shifts in adoption velocity across the ecosystem.

```mermaid
graph TD
    sub5[""curation-queue.json""] -->|Records| sub6[""MoversMetric""]
    sub6 -->|Tracks| sub7[""GitHubID""]
    sub6 -->|Tracks| sub8[""StarDelta_from_to""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Curation queue data structure mapping star velocity.*

Sources: `curation-queue.json`

---

## 2. The Graveyard and Archival Mechanics

When upstream repositories are abandoned, archived, or deprecated, the curation pipeline transitions them from active categories into the repository's graveyard section. 

The archival state is governed by lookup structures and checked via helper functions defined in the generation engine:
- `generate.is_graveyard(gid)`: Evaluates whether a repository ID (`gid`) is present in `ARCHIVED` and has not been overridden by an explicit exception set in `KEEP_DESPITE_ARCHIVED` [tests/test_graveyard.py:2-7]().
- `generate.ordered_projects()`: Filters out graveyard repositories from standard catalog listings [tests/test_graveyard.py:8-10]().
- `generate.graveyard_projects()`: Aggregates all projects categorized under archival or integrity failure [tests/test_graveyard.py:11-16]().
- `generate.graveyard_reason()` and `generate.graveyard_since()`: Extract public archival explanations and timestamps [tests/test_graveyard.py:23-25]().

```mermaid
graph TD
    sub1[""generate.ordered_projects()""] -->|Filters| sub2[""generate.is_graveyard(gid)""]
    sub2 -->|Checks| sub3[""generate.ARCHIVED""]
    sub2 -->|Respects| sub4[""generate.KEEP_DESPITE_ARCHIVED""]
    sub1 -->|Produces| sub5[""LiveCatalogProjects""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Graveyard filtering and allowlist precedence.*

Sources: `tests/test_graveyard.py`, `tests/test_render_graveyard.py`

---

## 3. Integrity Flags (`INTEGRITY_FLAGGED`)

Projects that violate security policies, fail Model Context Protocol (MCP) spec conformance, or breach catalog metadata rules are isolated within the `INTEGRITY_FLAGGED` mapping.

Integrity-flagged repositories exhibit specific operational guarantees enforced by test suites:
- Every integrity-flagged repository ID must evaluate to true under `generate.is_graveyard(gid)` [tests/test_graveyard.py:19-21]().
- Flagged entries must supply a non-empty public justification (`reason`) and a tracking timestamp (`since`) matching the internal map tuple structure `generate.INTEGRITY_FLAGGED[gid]` [tests/test_graveyard.py:23-25]().
- Rendered artifacts (such as `harnesses.json` and the main README) maintain strict disjointness between live projects and graveyard entries [tests/test_render_graveyard.py:6-39]().

Sources: `tests/test_graveyard.py`, `tests/test_render_graveyard.py`

---

## 4. Contributor Attribution (`contributors.json`)

Attribution for catalog additions, metadata patches, and maintenance is tracked via `contributors.json`. This artifact records GitHub user logins and their specific contributions categorized by kind (`pr` or `issue`), including reference numbers and titles [contributors.json:1-316]().

```mermaid
graph TD
    sub1[""contributors.json""] -->|Lists| sub2[""ContributorLogin""]
    sub2 -->|Contains| sub3[""ContributionList""]
    sub3 -->|RecordsKind| sub4[""PullRequestOrIssue""]
    sub3 -->|RecordsID| sub5[""ReferenceNumber""]
    sub3 -->|RecordsTitle| sub6[""ContributionTitle""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Contributor attribution schema.*

Sources: `contributors.json`

---

# Page: Generation Pipeline

# Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate.py](scripts/generate.py)

</details>



## Purpose and Scope
This section covers the deterministic build infrastructure of `best-of-Agent-Harnesses`. The entire catalog—including `README.md`, `projects.yaml`, machine-readable data feeds, and vector/raster visual assets—is generated programmatically from structured Python data structures and auxiliary scripts. The primary entry point is `scripts/generate.py`, backed by a suite of maintenance and compilation utilities. 

For complete technical specifications, see the child pages:
- [generate.py Internals](#3.1)
- [Visual Assets: Landscape and Axes SVGs](#3.2)
- [Maintenance Scripts](#3.3)
- [Static Site Build (build_site.py)](#3.4)

### Generation Pipeline Architecture
```mermaid
graph TD
    sub5["NaturalLanguageSpace: ProjectDefinitions"] -->|"Dataclass Instances"| sub6["CodeEntitySpace: scripts/generate.py"]
    sub6 -->|"YAML Serialization"| sub7["CodeEntitySpace: projects.yaml"]
    sub6 -->|"Markdown Rendering"| sub8["CodeEntitySpace: README.md"]
    sub6 -->|"JSON Serialization"| sub9["CodeEntitySpace: harnesses.json"]
    sub6 -->|"SVG Plotting"| sub10["CodeEntitySpace: landscape.svg"]
```
*Figure 1: Mapping natural language project metadata to generated file artifacts via `generate.py`.*

Sources: `scripts/generate.py:1-34`

---

## 3.1 generate.py Internals
The core generator coordinates project metadata parsing, tag auto-discovery via `auto_tag()` [scripts/generate.py:70-92] using `TAG_RULES` [scripts/generate.py:38-61], orphan validation, and asset emission. It enforces a strict "no-hand-edit" policy on derived files: all manual contributions must target the generator source or structured attribute files, ensuring reproducibility across CI runs.

For deep-dive details on execution flow, main loop structures, and data emitters, see [generate.py Internals](#3.1).

Sources: `scripts/generate.py:1-92`

---

## 3.2 Visual Assets: Landscape and Axes SVGs
Catalog visualizations such as `landscape.svg`, `axes-grid.svg`, `harness-spread.svg`, and `social-preview.svg` are rendered programmatically. These assets map qualitative dimensions like autonomy tiers, recovery capabilities, and adoption surfaces into spatial coordinates, reflecting the distribution of agent harnesses across the ecosystem.

For details on coordinate calculations, layout engines, and SVG generation routines, see [Visual Assets: Landscape and Axes SVGs](#3.2).

### Visual Rendering Pipeline
```mermaid
graph TD
    sub11["NaturalLanguageSpace: CatalogMetadata"] -->|"Attributes and Tiers"| sub12["CodeEntitySpace: scripts/generate.py"]
    sub12 -->|"Layout Engine"| sub13["CodeEntitySpace: landscape.svg"]
    sub12 -->|"Grid Mapping"| sub14["CodeEntitySpace: axes-grid.svg"]
    sub12 -->|"Spread Algorithm"| sub15["CodeEntitySpace: harness-spread.svg"]
```
*Figure 2: Transformation of catalog metadata into visual SVG artifacts.*

Sources: `scripts/generate.py:120-140`

---

## 3.3 Maintenance Scripts
A collection of auxiliary scripts supports the continuous update lifecycle of the repository. These include `refresh_stars.py` for GitHub metric synchronization, `write_queue.py` and `discover_candidates.py` for curation pipelines, `refresh_contributors.py`, `check_integrity.py` for structural validation, and `snapshot_traffic.py`.

For specific script arguments, cron triggers, and state management routines, see [Maintenance Scripts](#3.3).

Sources: `scripts/generate.py:1-12`

---

## 3.4 Static Site Build (build_site.py)
The GitHub Pages web interface is compiled via `build_site.py`, which consumes the structured outputs of `generate.py`. It generates dedicated pages for individual projects, category aggregations, and comparison matrices, injecting SEO metadata, JSON-LD structured data, canonical URLs, and XML sitemaps.

For template rendering logic, URL routing, and asset bundling, see [Static Site Build (build_site.py)](#3.4).

Sources: `scripts/generate.py:1-12`

---

# Page: generate.py Internals

# generate.py Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TAGS.md](TAGS.md)
- [config/footer.md](config/footer.md)
- [scripts/generate.py](scripts/generate.py)

</details>



## Purpose and Scope

`scripts/generate.py` acts as the deterministic build engine for the catalog, compiling structured Python project definitions into downstream documentation, configuration files, and machine-readable feeds [scripts/generate.py:1-6](). This page documents its execution flow, tagging algorithms, validation routines, file emitters, and the architectural enforcement of the no-hand-edit rule.

Sources: `scripts/generate.py:1-6`

---

## Execution Flow and Architecture

The generator executes via a top-level entry point that loads project structures, applies canonical tag derivation rules, validates dependencies or orphans, and dispatches data to various markdown, YAML, and JSON emitters.

```mermaid
graph TD
    subgraph "Natural Language & Config Space"
        A["Project Data & Descriptions"] --> B["Tag Matching Patterns"]
        C["Category Definitions"] --> D["Catalog Sections"]
    end

    subgraph "Code Entity Space"
        E["main() Entrypoint"] --> F["auto_tag(p: Project)"]
        F --> G["TAG_RULES List"]
        E --> H["Orphan Validation Logic"]
        E --> I["YAML / JSON Emitters"]
        E --> J["Markdown Table / List Emitters"]
    end

    F --> K["Canonical Tag List"]
    I --> L["projects.yaml & harnesses.json"]
    J --> M["README.md & TAGS.md"]
```

*Figure 1: Bridging Natural Language descriptions to Code Entity emission functions inside `scripts/generate.py`.*

Sources: `scripts/generate.py:15-92`, `scripts/generate.py:119-138`

---

## Data Model and Tag Derivation (`TAG_RULES`)

Projects are instantiated as `Project` dataclass objects carrying fields such as `name`, `github_id`, `description`, `axis`, `oss`, `labels`, and `extra_tags` [scripts/generate.py:15-25](). 

Canonical tags are dynamically derived using `auto_tag()` which evaluates regular expression patterns defined in `TAG_RULES` against project descriptions and axes, appending language inferred from `labels` and manual `extra_tags` [scripts/generate.py:38-92]().

```mermaid
graph TD
    P["Project Object (name, description, axis, labels)"] --> AT["auto_tag(p: Project)"]
    AT --> TR["Iterate TAG_RULES (Regex Match)"]
    AT --> LT["Map labels to LABEL_TO_TAG"]
    AT --> ET["Append extra_tags"]
    TR --> RES["Sorted Unique Canonical Tags"]
    LT --> RES
    ET --> RES
    RES --> TCM["tag_chips_md(tags)"]
```

*Figure 2: Data flow for tag generation from `Project` attributes to Markdown chip formatting.*

Sources: `scripts/generate.py:15-92`, `TAGS.md:1-11`

---

## The No-Hand-Edit Rule and Validation

Generated assets such as `README.md`, `TAGS.md`, and derived machine feeds carry an explicit header warning contributors against manual modifications [TAGS.md:1-5](). 

```markdown
<!-- markdownlint-disable -->
# Tags — cross-reference
_Auto-generated from `scripts/generate.py`. 164 projects across 22 canonical tags. Edit projects in `generate.py` (not here) and rerun the script._
```

The build process enforces structural integrity by running checks during generation to prevent orphaned records, missing descriptions, or broken cross-references between the core project catalog and auxiliary deep-dive documentation files.

Sources: `TAGS.md:1-5`, `scripts/generate.py:1-6`

---

## Emitters (Markdown, YAML, and JSON)

The script uses specialized emitters to write out formatted artifacts:
- **Markdown Emitters**: Construct catalog tables, category breakdowns, and cross-reference pages like `TAGS.md` complete with badge chips generated by `tag_chips_md()` [scripts/generate.py:95-101]().
- **YAML / JSON Emitters**: Dump structured lists into files such as `projects.yaml` and machine-readable endpoints (`harnesses.json`, `feed.json`) ensuring downstream consumers have a single source of truth.

Sources: `scripts/generate.py:1-6`, `scripts/generate.py:95-101`, `TAGS.md:1-11`

---

## Comparison Star Refresh and Synchronization

To keep metric-based rankings current, generator helpers fetch or synchronize GitHub star counts for catalog entries and comparison sections. This ensures that tables sorted by popularity reflect live repository metrics without requiring manual updates across documentation guides.

Sources: `scripts/generate.py:1-6`

---

# Page: Visual Assets: Landscape and Axes SVGs

# Visual Assets: Landscape and Axes SVGs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/axes-grid.svg](assets/axes-grid.svg)
- [assets/landscape.svg](assets/landscape.svg)
- [assets/social-preview.png](assets/social-preview.png)
- [landscape.md](landscape.md)

</details>



This page details how the repository's programmatic visual assets—specifically `landscape.svg`, `axes-grid.svg`, `harness-spread.svg`, and `social-preview.svg`—are generated from catalog metadata. It covers coordinate transformations, log-scale scaling for GitHub stars, adoption-surface tier mapping, and autonomy-recovery grid projections.

---

## 1. Architectural Data Flow: Metadata to SVG Artifacts

The generation pipeline consumes single-source-of-truth metadata (such as project YAML attributes and categorization rules) and programmatically plots vector graphics. This ensures visual representations remain precisely synchronized with catalog updates.

```mermaid
graph TD
    DataSources["Catalog Metadata & attributes/"] --> Parser["Generation Script / Generator"]
    Parser --> CalcCoords["Coordinate Mapping & Log Scale Engines"]
    CalcCoords --> RenderLandscape["Landscape Plotter: landscape.svg"]
    CalcCoords --> RenderAxes["Axes Grid Plotter: axes-grid.svg"]
    CalcCoords --> RenderSpread["Spread Plotter: harness-spread.svg"]
    Parser --> RenderSocial["Social Preview Renderer: social-preview.png"]
    
    sub: "Code Entity Space"
    Parser -.-> GenPy["scripts/generate.py"]
    CalcCoords -.-> AxesSvg["assets/axes-grid.svg"]
    RenderLandscape -.-> LandSvg["assets/landscape.svg"]
    
    style DataSources fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Parser fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GenPy fill:#f9f9f9,stroke:#333,stroke-width:1px
    style LandSvg fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AxesSvg fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [assets/landscape.svg:1-71](), [assets/axes-grid.svg:1-60](), [landscape.md:1-35]()

---

## 2. Landscape Visualization (`landscape.svg`)

`landscape.svg` maps all 164 cataloged agent harnesses along two principal dimensions:
1. **X-Axis (Simplicity-to-Capability / Adoption Surface Area):** Categorized from *super simple* to *complex* [landscape.md:1-10]().
2. **Y-Axis (GitHub Stars - Log Scale):** Ranging from 10 to 100,000+ stars [assets/landscape.svg:30-38]().

### Coordinate Mapping & Layout Mechanics

The canvas is initialized with a viewport of `1320x880` pixels [assets/landscape.svg:1-2](). The plotting area restricts project nodes to specific horizontal tiers representing adoption friction:
- **Super Simple:** X-center offset around `231.2` [assets/landscape.svg:40]()
- **Mostly Simple:** X-center offset around `533.8` [assets/landscape.svg:43]()
- **Slightly Complex:** X-center offset around `836.2` [assets/landscape.svg:46]()
- **Complex:** X-center offset around `1138.8` [assets/landscape.svg:49]()

Logarithmic scaling maps GitHub star counts to vertical coordinate pixels (`cy`), anchoring bottom lines at `y = 750` [assets/landscape.svg:51]() and upper decades progressively higher.

```mermaid
graph TD
    ProjectYAML["Project Record Attributes"] --> ExtractMetrics["Extract GitHub Stars & Adoption Tier"]
    ExtractMetrics --> LogTransform["Compute Log10 Star Scale"]
    LogTransform --> MapCoordinates["Map to SVG Viewport (1320x880)"]
    MapCoordinates --> EmitSVG["Emit Circle Nodes & Title Tooltips"]
    
    sub: "Code Entity Space"
    ExtractMetrics -.-> landscapeMd["landscape.md"]
    MapCoordinates -.-> landscapeSvg["assets/landscape.svg"]

    style ProjectYAML fill:#f9f9f9,stroke:#333,stroke-width:1px
    style landscapeSvg fill:#f9f9f9,stroke:#333,stroke-width:1px
    style landscapeMd fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Each project is rendered as a `<circle>` element equipped with an embedded `<title>` child element displaying its name and star count (e.g., `<title>agentlog — ⭐1</title>`) [assets/landscape.svg:53]().

Sources: [assets/landscape.svg:1-71](), [landscape.md:1-10]()

---

## 3. Autonomy × Recovery Matrix (`axes-grid.svg`)

`axes-grid.svg` plots loop-owning harnesses across a 4x4 matrix evaluating two critical execution dimensions:
- **Autonomy Tiers (X-Axis):** *step-gated*, *checkpoint-gated*, *bounded*, and *headless ★* [assets/axes-grid.svg:16-19]().
- **Recovery Tiers (Y-Axis):** *none*, *retry*, *resumable*, and *durable ✱* [assets/axes-grid.svg:21-24]().

### Grid Layout and Cell Partitioning

The SVG canvas dimensions are `1100x800` [assets/axes-grid.svg:1](). Grid lines divide the space into discrete quadrants where project nodes cluster based on runtime capabilities:

| Autonomy Tier | Recovery Tier | Grid X Range | Grid Y Range | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **step-gated** | **none** | `190.0` - `407.5` | `527.5` - `660.0` | Human approves every step; crash requires manual restart |
| **headless ★** | **durable ✱** | `842.5` - `1060.0` | `130.0` - `262.5` | Unattended fleet execution with crash recovery |

Project counts per cell are annotated directly onto the chart background (e.g., cluster count overlays positioned across intersections) [assets/axes-grid.svg:26-36](). Category colors match those established in the landscape chart for visual continuity [assets/axes-grid.svg:5]().

Sources: [assets/axes-grid.svg:1-60](), [landscape.md:11-16]()

---

## 4. Companion Assets: `harness-spread.svg` and `social-preview.svg`

Beyond the primary landscape and axes grid, the pipeline maintains auxiliary vector and raster previews:

- **`harness-spread.svg`**: Summarizes distribution metrics and categorical density across the entire catalog.
- **`social-preview.png` / `social-preview.svg`**: Functions as the Open Graph image asset for social card generation, embedding summary graphics derived from latest repository metrics.

These assets are rebuilt automatically during documentation or site generation cycles to prevent stale graphics in repository shares and social previews.

Sources: [landscape.md:1-35](), [assets/social-preview.png:1-20]()

---

# Page: Maintenance Scripts

# Maintenance Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/discover_candidates.py](scripts/discover_candidates.py)
- [scripts/refresh_stars.py](scripts/refresh_stars.py)
- [scripts/snapshot_traffic.py](scripts/snapshot_traffic.py)
- [scripts/write_queue.py](scripts/write_queue.py)
- [tests/test_discover.py](tests/test_discover.py)
- [traffic-history.jsonl](traffic-history.jsonl)

</details>



This page details the implementation, data flows, and operational boundaries of the repository's maintenance and data-refresh scripts. These scripts operate primarily within scheduled GitHub Actions workflows (such as weekly rescoring) or under specific administrative environments to keep catalog metadata, star counts, curation queues, and traffic histories synchronized with external sources.

---

## 1. Star Syncing and Curation Handoff (`refresh_stars.py`, `write_queue.py`)

The star synchronization script `scripts/refresh_stars.py` updates the repository's hardcoded metadata block inside `scripts/generate.py`. It queries the GitHub REST API for each registered project, captures current star counts and archive statuses, and records movers [scripts/refresh_stars.py:2-7, 132-151]. 

Because API rate limits and execution environments vary, `refresh_stars.py` implements explicit error handling, including detection of routine-scoped 403 errors typical of cloud sessions lacking third-party repository access [scripts/refresh_stars.py:8-16, 70-82].

```mermaid
graph TD
    A["refresh_stars.py"] -->|"fetch(gid, token)"| B["GitHub API"]
    B -->|"stargazers_count, archived"| A
    A -->|"rewrite_archived()"| C["generate.py (ARCHIVED)"]
    A -->|"re.sub()"| D["generate.py (META)"]
    A -->|"writes data"| E["write_queue.py"]
    E -->|"dumps JSON"| F["curation-queue.json"]

    subgraph "Code Entities"
        A
        C
        D
        E
    end

    Sources: [scripts/refresh_stars.py:56-68], [scripts/refresh_stars.py:94-116], [scripts/refresh_stars.py:147-150], [scripts/write_queue.py:25-37]()
```

### Key Functions in `refresh_stars.py` and `write_queue.py`:
* `today_chicago()`: Resolves the current date in the `America/Chicago` timezone, allowing environment variable overrides (`TODAY=YYYY-MM-DD`) for test sandboxes or Python runtimes lacking `zoneinfo` [scripts/refresh_stars.py:37-53].
* `fetch(gid, token)`: Performs an authenticated HTTP GET request to `https://api.github.com/repos/{gid}` using standard `urllib.request`, returning star counts, full names, and archive flags [scripts/refresh_stars.py:56-68].
* `is_scope_error(e)`: Inspects HTTP 403 errors against `SCOPE_MARKER` to isolate routine-scoping access denials from generic rate limits or 404s [scripts/refresh_stars.py:34-35, 70-82].
* `write(data, path)`: Normalizes queue payloads to guarantee the six top-level schema keys (`generated`, `movers`, `moved`, `archived`, `failed`, `candidates`) and writes formatted JSON via `scripts/write_queue.py` [scripts/write_queue.py:6-14, 25-37].

Sources: [scripts/refresh_stars.py:1-164](), [scripts/write_queue.py:1-37]()

---

## 2. Candidate Discovery and Issue Ingestion (`discover_candidates.py`)

To populate new catalog candidates, `scripts/discover_candidates.py` executes a multi-query GitHub search strategy alongside an audit of open GitHub issues bearing submission labels [scripts/discover_candidates.py:2-7, 20-27, 66-73].

```mermaid
graph TD
    A["discover_candidates.py main()"] -->|"find(token, known)"| B["_search() GitHub Search API"]
    A -->|"issue_submissions(token, repo, known)"| C["_api() GitHub Issues API"]
    B -->|"filters (stars, archived, known)"| D["Candidate List"]
    C -->|"parses issue bodies"| E["Issue Submissions"]
    E -->|"validates repo status"| D
    D -->|"write_queue.write()"| F["curation-queue.json"]

    subgraph "Code Entities"
        A
        B
        C
        D
        E
        F
    end

    Sources: [scripts/discover_candidates.py:30-46], [scripts/discover_candidates.py:51-64], [scripts/discover_candidates.py:66-110], [scripts/discover_candidates.py:113-149], [scripts/discover_candidates.py:152-170]()
```

### Discovery Logic and Filters:
* `QUERIES`: Predefined heuristic queries covering topics (`topic:ai-agents`, `topic:llm-agents`, `topic:agent-framework`, `topic:coding-agent`) and keyword phrases (`"agent harness" in:name,description`, `"coding agent" in:name,description`) [scripts/discover_candidates.py:20-27].
* `issue_submissions(token, repo, known_ids)`: Scans open repository issues matching `add-project` labels or titles starting with `Add project:`, extracts repository URLs using `ISSUE_REPO_URL`, verifies upstream existence, and appends them with a source trace (`via: issue #N`) [scripts/discover_candidates.py:48-110].
* `find(token, known_ids, min_stars)`: Iterates through `QUERIES`, filtering out repositories that are already cataloged (`known_ids`), marked as archived, or failing the star floor (`min_stars=300`) [scripts/discover_candidates.py:113-149].

Sources: [scripts/discover_candidates.py:1-173](), [tests/test_discover.py:1-167]()

---

## 3. Traffic Analytics and History (`snapshot_traffic.py`)

Repository traffic metrics are captured weekly to bypass GitHub's 14-day traffic retention limitation. `scripts/snapshot_traffic.py` queries GitHub traffic endpoints and PyPI download stats, appending a single structured JSON line to `traffic-history.jsonl` [scripts/snapshot_traffic.py:1-8].

### Data Collected per Snapshot:
* **GitHub Traffic API**: Views count/uniques (`/traffic/views`), clones count/uniques (`/traffic/clones`), popular paths (`/traffic/popular/paths`), and referrers (`/traffic/popular/referrers`) [scripts/snapshot_traffic.py:32-35].
* **Repository Metadata**: Current star and fork counts from repository root metadata [scripts/snapshot_traffic.py:36-37].
* **Package Statistics**: Recent download stats for the model context protocol package via `pypistats.org` [scripts/snapshot_traffic.py:39-43].

Each execution results in an appended line conforming to the schema demonstrated in `traffic-history.jsonl` [traffic-history.jsonl:1-2].

Sources: [scripts/snapshot_traffic.py:1-53](), [traffic-history.jsonl:1]()

---

## 4. Supporting Maintenance Scripts (`refresh_contributors.py`, `check_integrity.py`)

In addition to star syncing, queue writing, candidate discovery, and traffic snapshotting, the maintenance suite includes specialized routines:
* `refresh_contributors.py`: Pulls contributor graphs or lists from repository activity to update contributor attribution datasets.
* `check_integrity.py`: Validates cross-references, catalog links, markdown syntax constraints, and schema conformance across the repository tree during automated test runs.

Sources: [scripts/refresh_stars.py:1-164](), [scripts/discover_candidates.py:1-173]()

---

# Page: Static Site Build (build_site.py)

# Static Site Build (build_site.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [scripts/build_site.py](scripts/build_site.py)

</details>



This page details the implementation of `scripts/build_site.py`, the static site generator that transforms catalog data and markdown resources into an indexable, search-engine-optimized GitHub Pages website. The site provides a rich web UI with individual pages for each project, category, and comparison guide, complete with JSON-LD metadata, canonical URLs, OpenGraph tags, and a sitemap.

---

## 1. Build Architecture and Workflow Integration

The static site generator operates as a downstream consumer of the core data model generated by `scripts/generate.py`. Rather than maintaining a separate data store, `scripts/build_site.py` imports `generate` directly to leverage its data structures, validation logic, and catalog indexes.

The script relies solely on the Python standard library, with the single exception of the `markdown` package, which is required to render the deep-dive comparison guides into HTML.

```mermaid
graph TD
    subgraph "Data Generation"
      A["generate.py"] -->|"Provides Data & Helpers"| B["build_site.py"]
    end
    subgraph "Static Site Build"
      B --> C["render_index()"]
      B --> D["Project Pages /h/"]
      B --> E["Category Pages /c/"]
      B --> F["Comparison Pages /compare/"]
    end
    subgraph "Deployment"
      C & D & E & F --> G["site/ Output Directory"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: `[scripts/build_site.py:1-35]`, `[.github/workflows/pages.yml:1-39]()`

---

## 2. Shared Chrome and Meta Generation

Every HTML page generated by the build script shares a common visual chrome and header template. The `page()` function wraps content in a standard HTML5 document structure containing SEO metadata, OpenGraph tags, Twitter Card metadata, and JSON-LD schema blocks.

Key helper utilities handle URL generation and text escaping:
- `esc(s)`: Sanitizes strings using `html.escape()` with quote preservation `[scripts/build_site.py:37-39]()`.
- `u(path)`: Constructs root-absolute site URLs (depth-independent) prefixed with `BASE_PATH` `[scripts/build_site.py:41-44]()`.
- `abs_url(path)`: Combines the site origin with the root-absolute path for canonical links `[scripts/build_site.py:46-48]()`.
- `project_meta(p)`: Extracts normalized metadata for a given project dataclass instance `p`, including calculated autonomy and recovery axes, star counts, tiers, and tags `[scripts/build_site.py:110-128]()`.

```mermaid
graph LR
    subgraph "Metadata & Formatting"
      H["project_meta(p)"] --> I["g.axes_for()"]
      H --> J["g.stars_for()"]
      H --> K["g.tier_of()"]
    end
    subgraph "Document Assembly"
      L["page(title, description, canonical_path, body, jsonld)"] --> M["HTML Header & Nav"]
      L --> N["JSON-LD Structured Data"]
      L --> O["Main Content Wrap"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: `[scripts/build_site.py:37-130]()`

---

## 3. Page Types, Routing, and Renderers

`scripts/build_site.py` programmatically generates four distinct types of pages into the `./site/` directory:

1. **Index Page (`index.html`)**: Renders the main catalog dashboard with filterable project tables, use-case shortcut lists, category cards, and search integration `[scripts/build_site.py:135-170]()`.
2. **Project Detail Pages (`h/{slug}.html`)**: Dedicated pages for individual harness projects, embedding structured `Dataset` or `SoftwareApplication` JSON-LD data.
3. **Category Pages (`c/{category_id}.html`)**: Aggregates projects belonging to a specific taxonomy category.
4. **Comparison Pages (`compare/{slug}.html`)**: Transforms markdown comparison guides from the `comparisons/` directory into formatted HTML articles using the `markdown` library.

```mermaid
graph TD
    subgraph "Code Entity Space"
      B["build_site.py"] --> R1["render_index()"]
      B --> R2["Project Pages /h/"]
      B --> R3["Category Pages /c/"]
      B --> R4["Comparison Pages /compare/"]
    end
    subgraph "Natural Language Space"
      R1 --> L1["Main Catalog Dashboard & Filters"]
      R2 --> L2["Individual Harness Schema.org /h/slug"]
      R3 --> L3["Category Taxonomy Aggregations /c/id"]
      R4 --> L4["Rendered Markdown Comparisons /compare/slug"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: `[scripts/build_site.py:135-504]()`

---

## 4. GitHub Pages Deployment Pipeline

The static site build is automated via GitHub Actions in `.github/workflows/pages.yml`. The workflow triggers on pushes to `main` involving data artifacts, comparison documents, or build scripts, as well as upon successful completion of weekly rescore runs.

The deployment sequence performs the following steps:
1. Checks out the repository `[.github/workflows/pages.yml:41]()`.
2. Sets up Python 3.12 `[.github/workflows/pages.yml:42-44]()`.
3. Installs the `markdown` build dependency `[.github/workflows/pages.yml:45]()`.
4. Executes `python3 scripts/build_site.py` to compile the `site/` directory `[.github/workflows/pages.yml:46]()`.
5. Configures and uploads the static artifacts using `actions/upload-pages-artifact` and deploys to GitHub Pages `[.github/workflows/pages.yml:47-62]()`.

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
      W["github/workflows/pages.yml"] --> S1["checkout@v7"]
      S1 --> S2["setup-python@v7"]
      S2 --> S3["pip install markdown"]
      S3 --> S4["python3 scripts/build_site.py"]
      S4 --> S5["upload-pages-artifact@v5"]
      S5 --> S6["deploy-pages@v5"]
    end

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: `[.github/workflows/pages.yml:1-62]()`

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp/README.md](mcp/README.md)
- [mcp/server.py](mcp/server.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)

</details>



## Purpose and Scope

The `agent-harnesses` Model Context Protocol (MCP) server exposes the curated list of AI agent harnesses to coding agents via the standard MCP protocol over `stdio` [mcp/README.md:1-7](). Built using the `mcp` SDK's `FastMCP` class [mcp/server.py:22-26](), the server operates without requiring a local repository clone by fetching `harnesses.json` directly from GitHub or falling back to a local workspace path [mcp/README.md:7](), [mcp/server.py:31-40]().

This is a parent page providing a high-level overview of the MCP server architecture. For detailed technical specifications, see the child pages:
- [Tools and Recommendation Logic](#4.1) — covers `server.py` implementation, ranking algorithms, tools like `recommend`, `pick_harness`, `compare`, and live discovery.
- [Packaging, Registry, and Release](#4.2) — covers `mcp/pyproject.toml`, `server.json` registry manifests, version pinning tests, and the PyPI publication pipeline.

Sources: [mcp/README.md:1-7](), [mcp/server.py:22-40]()

---

## Architecture and Big Picture

The MCP server acts as an intelligent query and retrieval bridge between large language model clients (such as Claude Code, Cursor, or Gemini CLI) and the structured static artifacts of the `best-of-Agent-Harnesses` repository. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["Agent User Query: 'What tool should I use for sandboxed execution?'"]
        TaskPrompt["Task Intent / Natural Language"]
    end

    subgraph "Code Entity Space"
        FastMCPApp["FastMCP server instance: mcp [mcp/server.py:26]"]
        DataLayer["DataLoader function: data() [mcp/server.py:31-40]"]
        RankingEngine["Ranking & Scoring: _ranked() [mcp/server.py:84-122]"]
        ToolPick["Tool Handler: pick_harness() [mcp/server.py:126-157]"]
        ToolRec["Tool Handler: recommend() [mcp/server.py:161-170]"]
        ArtifactStore["JSON Dataset: harnesses.json [mcp/README.md:7]"]
    end

    UserQuery --> FastMCPApp
    TaskPrompt --> ToolPick
    TaskPrompt --> ToolRec
    FastMCPApp --> DataLayer
    DataLayer --> ArtifactStore
    ToolPick --> RankingEngine
    ToolRec --> RankingEngine

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram: Bridging Natural Language queries to code execution paths inside `mcp/server.py`.*

Sources: [mcp/README.md:1-7](), [mcp/server.py:26-40](), [mcp/server.py:84-157]()

---

## Child Pages Overview

### 4.1 Tools and Recommendation Logic

The server exposes a robust suite of tools designed to move agents past generic lists and toward specific technical choices. Key functions implemented in `mcp/server.py` include:
- **`recommend()`**: Provides an opinionated single recommendation, listing primary picks, alternatives, components to avoid (such as graveyard or flagged entries), and relevant decision guides [mcp/README.md:40]().
- **`pick_harness()`**: Scores and filters projects based on complexity, autonomy tiers, and recovery resilience [mcp/README.md:41](), [mcp/server.py:126-157]().
- **`pick_infrastructure()`**: Combines curated picks with a live discovery pass querying GitHub and Hacker News for fresh, unvetted repositories [mcp/README.md:42]().
- **`compare()` & `compare_for()`**: Performs side-by-side comparative analysis of 2 to 4 frameworks across structured axes like sandboxing and memory [mcp/README.md:43-44](), [tests/test_mcp_server.py:115-165]().

For deep technical details on token matching, ranking, and test coverage, see [Tools and Recommendation Logic](#4.1).

Sources: [mcp/README.md:36-50](), [mcp/server.py:84-170](), [tests/test_mcp_server.py:115-165]()

### 4.2 Packaging, Registry, and Release

Distribution of the MCP server relies on standard Python packaging tools and OIDC-secured deployment pipelines:
- **`mcp/pyproject.toml`**: Defines dependencies (`mcp>=1.2`) and entry points for the package `agent-harnesses-mcp` [mcp/README.md:63-65]().
- **`server.json`**: Root-level manifest required by the official Model Context Protocol registry under the namespace `io.github.RyanAlberts/agent-harnesses` [mcp/README.md:63-65]().
- **Publish Workflow**: Managed via `.github/workflows/publish-mcp.yml`, leveraging GitHub OIDC and Trusted Publishers to automate PyPI and registry releases upon pushing an `mcp-v*` git tag [mcp/README.md:67-75]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ReleaseTag["Git Release Tag: mcp-v* [mcp/README.md:69]"]
    end

    subgraph "Code Entity Space"
        CIWorkflow["GitHub Action: publish-mcp.yml [mcp/README.md:69]"]
        PyPIPkg["PyPI Package: agent-harnesses-mcp [mcp/README.md:63]"]
        RegistryManifest["Registry Manifest: server.json [mcp/README.md:65]"]
        MCPRegistry["Official MCP Registry: io.github.RyanAlberts/agent-harnesses [mcp/README.md:65]"]
    end

    ReleaseTag --> CIWorkflow
    CIWorkflow --> PyPIPkg
    CIWorkflow --> RegistryManifest
    RegistryManifest --> MCPRegistry

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram: Release pipeline mapping release tags to registry publication targets.*

For configuration specifics, version pinning requirements, and maintainer runbooks, see [Packaging, Registry, and Release](#4.2).

Sources: [mcp/README.md:63-77]()

---

# Page: Tools and Recommendation Logic

# Tools and Recommendation Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harnesses.json](harnesses.json)
- [mcp/README.md](mcp/README.md)
- [mcp/server.py](mcp/server.py)
- [tests/test_mcp_server.py](tests/test_mcp_server.py)

</details>



## Purpose and Scope

This page details the implementation of the `best-of-Agent-Harnesses` Model Context Protocol (MCP) server located at `mcp/server.py` [mcp/server.py:1-657](). The server exposes the curated catalog of AI agent harnesses (`harnesses.json`) to coding agents and MCP clients via standard I/O transport [mcp/README.md:5-7](). It provides natural-language recommendation engines, opinionated decision tools, multi-harness side-by-side comparisons, and live external discovery passes against GitHub and Hacker News [mcp/server.py:6-15]().

Sources: [mcp/README.md:1-7](), [mcp/server.py:1-15]()

---

## Architecture and Initialization Flow

The MCP server is built using the `FastMCP` framework [mcp/server.py:22-26]() and operates as a single-file script designed to run via `uv` without requiring a local repository clone [mcp/README.md:5-7](). At startup, the server lazily loads catalog data via `data()` [mcp/server.py:31-40](), which checks for a local checkout of `harnesses.json` relative to the script path (`../harnesses.json`) [mcp/server.py:34-36]() or falls back to fetching the latest raw data from the GitHub main branch [mcp/server.py:38-39]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -->|UserQuery| Client[("MCPClient")]
    Client -->|StdioTransport| FastMCPInstance["server.py:mcp"]
    
    sub6 --> FastMCPInstance
    FastMCPInstance -->|LazyLoad| DataFunc["server.py:data()"]
    DataFunc -->|LocalFile| LocalJSON["harnesses.json"]
    DataFunc -->|FallbackHTTP| RemoteJSON["GitHubRawURL"]
```
*Figure 1: Initialization and Transport Data Flow bridging client requests to `server.py` runtime.*

Sources: [mcp/README.md:5-7](), [mcp/server.py:17-40]()

---

## Tokenization, Normalization, and Scoring Engine

To process natural-language queries into structured catalog hits, `server.py` implements a lightweight tokenization and fuzzy-matching pipeline.

### Core Text Processing Functions

*   `_tokens(text)`: Converts input text to lowercase, extracts alphanumeric tokens and supported symbols (`[a-z0-9+#-]+`), and filters out common stop words (`_STOP`) such as articles, pronouns, and generic terms (`agent`, `ai`, `llm`) [mcp/server.py:43-48]().
*   `_overlap(q, hay)`: Computes token intersections between query tokens `q` and target corpus tokens `hay` [mcp/server.py:51-61](). It tolerates inflections for words of 4 or more characters by checking prefix matches (e.g., matching `benchmark` and `benchmarks`) [mcp/server.py:52-60]().
*   `_brief(p, reason)`: Transforms a full project record dictionary into a standardized summary dictionary containing metadata, license signals, star counts, and an optional ranking `why` string [mcp/server.py:64-81]().

Sources: [mcp/server.py:43-81]()

### The Ranking Core (`_ranked`)

The scoring engine `_ranked(d, use_case, ...)` evaluates project records against a natural language query [mcp/server.py:84-122](). It uses a two-tier hybrid matching strategy:
1.  **Curated Intent Seeding**: It finds the best-matching hand-curated use-case intent from `harnesses.json` using token overlap [mcp/server.py:94-95](). If significant overlap is detected (2+ matching tokens), the curated `picks` for that intent are injected at the top with high deterministic scores (`100 - rank`) [mcp/server.py:96-98]().
2.  **Algorithmic Fallback & Scoring**: Non-seeded projects are evaluated by computing token overlap against the project's description, tags, and category title [mcp/server.py:115](). Matches are scored using token frequency multiplied by a weight of 3, plus a logarithmic tie-breaker based on GitHub stars (`math.log10(max(p["stars"], 2))`) [mcp/server.py:118]().
3.  **Filtering**: Candidates are filtered by adoption surface complexity (`max_rank`), minimum autonomy tier (`min_a`), minimum recovery tier (`min_r`), open-source license requirements, and language tags [mcp/server.py:101-111]().

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]
    
    sub7 -->|UserUseCase| InputQuery["server.py:_ranked()"]
    sub8 --> InputQuery
    InputQuery -->|Tokenize| Tokens["server.py:_tokens()"]
    Tokens -->|FindBestMatch| UseCaseMatch["harnesses.json:use_cases"]
    UseCaseMatch -->|SeededPicks| ScoreSeeded["Score: 100 - rank"]
    Tokens -->|TokenOverlap| ScoreAlg["Score: overlap * 3 + log10(stars)"]
    ScoreSeeded --> Sort["Sorted Results List"]
    ScoreAlg --> Sort
    Sort -->|ReturnTuple| OutputRanked["[(score, project, reason)]"]
```
*Figure 2: Recommendation scoring and curation-seeding data flow.*

Sources: [mcp/server.py:84-122](), [tests/test_mcp_server.py:56-112]()

---

## MCP Tool Reference

The MCP server exposes a rich set of tools designed for coding agents and developer workflows [mcp/server.py:10-15]().

### 1. `pick_harness`
*   **Signature**: `pick_harness(use_case: str, max_complexity: str = "complex", min_autonomy: str = "", min_recovery: str = "", open_source_only: bool = False, limit: int = 5) -> str` [mcp/server.py:125-128]()
*   **Behavior**: Queries the ranking engine and returns a JSON payload containing ranked project summaries with one-line rationale strings [mcp/server.py:150-157](). Allows strict gating on complexity (`super simple` to `complex`), autonomy tiers (`step-gated` to `headless`), and recovery tiers (`none` to `durable`) [mcp/server.py:133-139]().

Sources: [mcp/server.py:125-157]()

### 2. `recommend`
*   **Signature**: `recommend(need: str, language: str = "", must_run_unattended: bool = False, open_source_only: bool = False) -> str` [mcp/server.py:160-162]()
*   **Behavior**: Provides an opinionated single recommendation rather than an open-ended list [mcp/README.md:40](). It returns:
    *   One primary top pick with its justification.
    *   Up to two viable alternatives.
    *   A list of archived or integrity-flagged harnesses to **avoid** for this need, complete with warning rationales.
    *   The most relevant decision guide (`comparisons/*.md`) to read next.

Sources: [mcp/README.md:40](), [mcp/server.py:160-170]()

### 3. `compare` and `compare_for`
*   **Signature (`compare`)**: `compare(github_ids: list[str]) -> str`
*   **Signature (`compare_for`)**: `compare_for(use_case: str, limit: int = 4, open_source_only: bool = False) -> str` [mcp/README.md:44]()
*   **Behavior**: Performs head-to-head architectural comparisons across 2 to 4 harnesses [mcp/README.md:43](). Evaluates aligned axes including researched deep-dive attributes (sandboxing, context memory, lifecycle hooks, prompt optimization, and build-vs-buy tiers) [mcp/README.md:43](). Generates edge summaries identifying category leaders (e.g., most stars, simplest adoption, strongest recovery, strongest sandboxing) and warns if any requested repository is in the graveyard [tests/test_mcp_server.py:115-144]().

Sources: [mcp/README.md:43-44](), [tests/test_mcp_server.py:115-166]()

### 4. `pick_infrastructure`
*   **Signature**: `pick_infrastructure(need: str, level: str = "", include_live_search: bool = True, open_source_only: bool = False, limit: int = 5) -> str` [mcp/README.md:42]()
*   **Behavior**: Recommends full-stack architectural components across stack levels (model-access, harness, orchestration, sandboxing, browser, memory, context, tools, evals, observability, security, skills) [mcp/README.md:42](). In addition to curated catalog picks, it executes a **live discovery pass** [mcp/README.md:42]().

Sources: [mcp/README.md:42]()

---

## Live Discovery Pass Implementation

When `pick_infrastructure` executes with live search enabled, the server queries external APIs to surface candidate projects not yet captured in the static catalog [mcp/README.md:42]().

1.  **GitHub REST API Search**: Queries `api.github.com/search/repositories` using extracted query tokens, filtering out repositories already present in the static catalog or tracked in the graveyard [mcp/README.md:42]().
2.  **Hacker News Algolia API**: Queries `hn.algolia.com/api/v1/search` for recent high-signal stories discussing agent tools or infrastructure [mcp/README.md:42]().
3.  **Vetting Status**: Results retrieved via live discovery are explicitly labeled `unvetted` [mcp/README.md:42]().
4.  **Graceful Degradation**: If network requests fail or the server operates in an offline environment, the live discovery pass fails silently, returning only the curated catalog results [mcp/README.md:42]().

Sources: [mcp/README.md:42]()

---

# Page: Packaging, Registry, and Release

# Packaging, Registry, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-mcp.yml](.github/workflows/publish-mcp.yml)
- [mcp/pyproject.toml](mcp/pyproject.toml)
- [server.json](server.json)
- [tests/test_mcp_pin.py](tests/test_mcp_pin.py)

</details>



This page details the packaging, registry, and release mechanisms for the `agent-harnesses-mcp` server. It covers the `mcp/pyproject.toml` configuration, the `server.json` registry manifest, the version pinning tests, and the `publish-mcp` GitHub Actions workflow responsible for publishing to PyPI and the official MCP registry.

## `mcp/pyproject.toml` Configuration

The `mcp/pyproject.toml` file defines the Python package metadata and build configuration for the `agent-harnesses-mcp` server. It uses `hatchling` as the build backend [mcp/pyproject.toml:1-3]().

Key aspects of this configuration include:
*   **Name**: The package is named `agent-harnesses-mcp` [mcp/pyproject.toml:6]().
*   **Version**: The current version is `0.5.2` [mcp/pyproject.toml:7](). This version must be manually synchronized with the `server.json` manifest and the Git tag during release [publish-mcp.yml:8-9]().
*   **Description**: A concise description of the MCP server's functionality [mcp/pyproject.toml:8]().
*   **Dependencies**: It declares a dependency on `mcp>=1.2,<2` [mcp/pyproject.toml:14](). This specific version pin is crucial to prevent compatibility issues with future major versions of the MCP SDK, as guarded by `tests/test_mcp_pin.py` [tests/test_mcp_pin.py:1-7]().
*   **Scripts**: It defines an entry point `agent-harnesses-mcp` that executes the `main` function within the `agent_harnesses_mcp` module [mcp/pyproject.toml:17]().
*   **Included Files**: The `server.py` file, which contains the core MCP server logic, is included in the wheel package as `agent_harnesses_mcp/__init__.py` [mcp/pyproject.toml:23-24]().

```mermaid
graph TD
    subgraph "mcp/pyproject.toml"
        A["name = 'agent-harnesses-mcp'"]
        B["version = '0.5.2'"]
        C["description = 'MCP server for best-of-Agent-Harnesses...'"]
        D["dependencies = ['mcp>=1.2,<2']"]
        E["[project.scripts]"]
        F["agent-harnesses-mcp = 'agent_harnesses_mcp:main'"]
        G["[tool.hatch.build.targets.wheel.force-include]"]
        H["'server.py' = 'agent_harnesses_mcp/__init__.py'"]
    end

    A --> B
    B --> C
    C --> D
    D --> F
    E --> F
    G --> H
```
**Diagram: `mcp/pyproject.toml` Structure**
Sources: [mcp/pyproject.toml:1-24]()

## `server.json` Registry Manifest

The `server.json` file is the Model Context Protocol (MCP) registry manifest. It describes the `agent-harnesses-mcp` server to the MCP ecosystem, allowing agents to discover and interact with it.

Key fields in `server.json` include:
*   **`$schema`**: References the MCP server schema for validation [server.json:2]().
*   **`name`**: A unique identifier for the server, `io.github.RyanAlberts/agent-harnesses` [server.json:3]().
*   **`description`**: A brief explanation of the server's capabilities [server.json:4]().
*   **`repository`**: Links to the GitHub repository where the server's source code resides [server.json:5-8]().
*   **`version`**: The server's version, which must match the version in `mcp/pyproject.toml` [server.json:9]().
*   **`packages`**: An array describing how to install the server. For `agent-harnesses-mcp`, it specifies a PyPI package with `registryType: "pypi"`, `identifier: "agent-harnesses-mcp"`, and the same `version` [server.json:10-20](). The `transport` type is `stdio`, indicating communication via standard input/output [server.json:18]().

```mermaid
graph TD
    subgraph "server.json"
        A["name: 'io.github.RyanAlberts/agent-harnesses'"]
        B["description: 'Agent-harness picks and decision guides...'"]
        C["repository.url: 'https://github.com/RyanAlberts/best-of-Agent-Harnesses'"]
        D["version: '0.5.2'"]
        E["packages[0].registryType: 'pypi'"]
        F["packages[0].identifier: 'agent-harnesses-mcp'"]
        G["packages[0].version: '0.5.2'"]
        H["packages[0].transport.type: 'stdio'"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```
**Diagram: `server.json` Manifest Structure**
Sources: [server.json:1-21]()

## Version Pinning Tests

To ensure the stability and compatibility of the `agent-harnesses-mcp` package, specific tests are in place to guard against breaking changes in its dependencies, particularly the MCP SDK.

The `tests/test_mcp_pin.py` file contains two key tests:
1.  **`test_mcp_sdk_pinned_below_2()`**: This test verifies that the `mcp` dependency in `mcp/pyproject.toml` has an upper bound below version `2`. This is critical because MCP SDK 2.0 introduced breaking changes (e.g., renaming `mcp.server.fastmcp` to `MCPServer`), which would cause the current `server.py` implementation to crash [tests/test_mcp_pin.py:1-7](). The test parses `mcp/pyproject.toml` to extract the `mcp` dependency specification and asserts that it includes a `<2` constraint [tests/test_mcp_pin.py:22-29]().
2.  **`test_server_json_version_matches_pyproject()`**: This test ensures that the `version` field in `server.json` and its `packages` array matches the `version` defined in `mcp/pyproject.toml` [tests/test_mcp_pin.py:31-35](). This synchronization is vital for consistent releases and registry entries.

```mermaid
graph TD
    subgraph "tests/test_mcp_pin.py"
        A[test_mcp_sdk_pinned_below_2] --> B{Parse mcp/pyproject.toml for 'mcp' dependency}
        B --> C{Check if dependency includes '<2' upper bound}
        C -- "True" --> D[Test Passed]
        C -- "False" --> E[Test Failed: MCP SDK not pinned]

        F[test_server_json_version_matches_pyproject] --> G{Extract version from mcp/pyproject.toml}
        F --> H{Load server.json}
        G & H --> I{Compare versions in pyproject.toml and server.json}
        I -- "Match" --> J[Test Passed]
        I -- "Mismatch" --> K[Test Failed: Version mismatch]
    end
```
**Diagram: MCP Version Pinning and Synchronization Tests**
Sources: [tests/test_mcp_pin.py:1-35]()

## `publish-mcp` GitHub Actions Workflow

The `publish-mcp.yml` GitHub Actions workflow automates the release process for the `agent-harnesses-mcp` server. It is triggered on a `push` event to tags matching `mcp-v*` [publish-mcp.yml:12-14]().

The workflow performs the following steps:
1.  **Checkout Code**: Retrieves the repository content [publish-mcp.yml:26]().
2.  **Check Version Match**: Before proceeding, it verifies that the version specified in the Git tag (e.g., `mcp-v0.1.0` -> `0.1.0`) matches the `version` fields in both `mcp/pyproject.toml` and `server.json` [publish-mcp.yml:30-33](). This is a critical pre-condition for a consistent release.
3.  **Build Wheel + sdist**: Uses `uv build` to create the Python wheel and source distribution packages from the `mcp/` directory [publish-mcp.yml:35-36]().
4.  **Publish to PyPI**: Utilizes `pypa/gh-action-pypi-publish` to publish the built packages to PyPI using trusted publishing [publish-mcp.yml:38-41](). This step requires a pre-configured trusted publisher on PyPI [publish-mcp.yml:2-7]().
5.  **Install `mcp-publisher`**: Downloads and extracts the `mcp-publisher` CLI tool, which is used to interact with the official MCP registry [publish-mcp.yml:43-52]().
6.  **Publish to Official MCP Registry**: Logs in to the MCP registry using GitHub OIDC and then publishes the `server.json` manifest [publish-mcp.yml:54-56](). This makes the `agent-harnesses-mcp` server discoverable by MCP-compliant agents.

```mermaid
graph TD
    A[Push Tag mcp-v*] --> B{Check versions match tag in mcp/pyproject.toml and server.json}
    B -- "Mismatch" --> F[Fail Workflow]
    B -- "Match" --> C[Build Wheel + sdist (uv build mcp/)]
    C --> D[Publish to PyPI (pypa/gh-action-pypi-publish)]
    D --> E[Install mcp-publisher CLI]
    E --> G[Publish server.json to Official MCP Registry (mcp-publisher)]

    subgraph "GitHub Actions Workflow: publish-mcp.yml"
        B
        C
        D
        E
        G
    end
```
**Diagram: `publish-mcp` Workflow**
Sources: [.github/workflows/publish-mcp.yml:1-56]()

---

# Page: Editorial Content

# Editorial Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comparisons/memory-layers.md](comparisons/memory-layers.md)
- [comparisons/multi-agent-orchestration.md](comparisons/multi-agent-orchestration.md)
- [comparisons/terminal-coding-agents.md](comparisons/terminal-coding-agents.md)

</details>



This page provides an overview of the human-facing written content within the `best-of-Agent-Harnesses` repository. This includes detailed comparison guides for various AI agent technologies and foundational agent prompt templates, referred to as "agent skeletons." These resources are designed to help users understand, compare, and utilize the diverse range of agent harnesses cataloged in this project.

The editorial content serves two primary purposes:
1.  **Decision Guides**: To assist users in making informed choices about which agent harnesses or related technologies best suit their needs by providing structured comparisons.
2.  **Agent Skeletons**: To offer ready-to-use prompt templates that demonstrate how to interact with and leverage the catalog data for specific agent tasks.

For detailed information on the comparison documents, see [Decision Guides (comparisons/)](#5.1). For specifics on the agent prompt templates, refer to [Agent Skeletons (agents/)](#5.2).

## 5.1 Decision Guides (comparisons/)

The `comparisons/` directory contains 13 detailed decision guides, each focusing on a specific category of AI agent technology. These guides are designed to help users navigate the complex landscape of agent harnesses by providing structured comparisons of leading projects within each category. Each guide typically includes a high-level overview of the technology, a comparative table of key features, and a "Pick by situation" section that recommends specific projects based on common use cases.

For example, the "Terminal coding agents" guide compares `opencode`, `Gemini CLI`, `Codex`, `goose`, and `crush` based on factors like model lock-in, autonomy, recovery, and distinctive harness bets [comparisons/terminal-coding-agents.md:1-17](). Similarly, the "Agent memory layers" guide contrasts `Mem0`, `Zep`, `Letta`, and `claude-mem` by their "Shape" and "Memory model" [comparisons/memory-layers.md:1-13](). The "Multi-agent orchestration" guide analyzes `OpenAI Agents SDK`, `CrewAI`, `AutoGen`, `Agent Framework`, and `LangGraph` based on their "Coordination model" and "Status" [comparisons/multi-agent-orchestration.md:1-15]().

These documents are crucial for understanding the practical implications and trade-offs of different agent harness designs. They are regularly updated to reflect the latest developments and project statuses.

Sources:
* [comparisons/terminal-coding-agents.md]()
* [comparisons/memory-layers.md]()
* [comparisons/multi-agent-orchestration.md]()

## 5.2 Agent Skeletons (agents/)

The `agents/` directory houses prompt templates, referred to as "agent skeletons," which serve as examples for how AI agents can consume and interact with the `best-of-Agent-Harnesses` catalog. These skeletons are designed to demonstrate practical applications of the catalog data, enabling agents to perform tasks such as recommending harnesses, auditing technology stacks, or discovering new projects.

The primary agent skeletons include:
*   **harness-scout**: An agent designed to search and recommend agent harnesses based on specified criteria.
*   **stack-auditor**: An agent capable of analyzing a given technology stack and suggesting relevant agent harnesses or improvements.
*   **harness-radar**: An agent focused on discovering new or emerging agent harnesses and tracking their status.

These skeletons illustrate how an agent can leverage the structured data from the catalog, often through the MCP server, to provide intelligent assistance. For instance, the comparison documents explicitly state that "Agents can query this page's data directly: `claude mcp add agent-harnesses -- uvx agent-harnesses-mcp`" [comparisons/terminal-coding-agents.md:38](), indicating how agents can access the underlying data.

For detailed information on the structure and usage of these agent skeletons, refer to their respective child pages.

Sources:
* [comparisons/terminal-coding-agents.md]()

---

# Page: Decision Guides (comparisons/)

# Decision Guides (comparisons/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/harness-spread.svg](assets/harness-spread.svg)
- [comparisons/agent-eval-harnesses.md](comparisons/agent-eval-harnesses.md)
- [comparisons/browser-agents.md](comparisons/browser-agents.md)
- [comparisons/browser-infrastructure.md](comparisons/browser-infrastructure.md)
- [comparisons/claude-code-skill-packs.md](comparisons/claude-code-skill-packs.md)
- [comparisons/eval-platforms.md](comparisons/eval-platforms.md)
- [comparisons/how-to-pick-a-harness.md](comparisons/how-to-pick-a-harness.md)
- [comparisons/how-to-test-drive-a-harness.md](comparisons/how-to-test-drive-a-harness.md)
- [comparisons/memory-layers.md](comparisons/memory-layers.md)
- [comparisons/multi-agent-orchestration.md](comparisons/multi-agent-orchestration.md)
- [comparisons/openclaw-vs-hermes.md](comparisons/openclaw-vs-hermes.md)
- [comparisons/progressive-disclosure.md](comparisons/progressive-disclosure.md)
- [comparisons/sandboxed-code-execution.md](comparisons/sandboxed-code-execution.md)
- [comparisons/terminal-coding-agents.md](comparisons/terminal-coding-agents.md)

</details>



This section details the structure and content of the 13 comparison documents located in the `comparisons/` directory. These documents serve as decision guides, offering in-depth analyses and comparisons of various AI agent harnesses and related technologies. Each guide focuses on a specific category, such as terminal coding agents, memory layers, multi-agent orchestration, skill packs, browser agents, eval harnesses, and sandboxed execution. The goal is to provide technical users with the necessary information to make informed choices based on their specific needs, highlighting key differences in architecture, features, and trade-offs.

Sources:
- [comparisons/openclaw-vs-hermes.md:1-3]()
- [comparisons/terminal-coding-agents.md:1-3]()
- [comparisons/memory-layers.md:1-3]()
- [comparisons/multi-agent-orchestration.md:1-3]()
- [comparisons/claude-code-skill-packs.md:1-3]()
- [comparisons/browser-agents.md:1-3]()
- [comparisons/agent-eval-harnesses.md:1-3]()
- [comparisons/sandboxed-code-execution.md:1-5]()

## Structure of a Comparison Document

Each comparison document follows a consistent structure to facilitate easy understanding and comparison. They typically begin with an introduction to the problem domain, followed by a comparative table, detailed situational picks, and shared characteristics or underlying concepts.

### Introduction and Problem Statement

Every comparison starts by defining the problem that the compared tools aim to solve. This sets the context and explains why the choice between these tools is significant. For example, the "Terminal coding agents" guide immediately states its purpose: "I want a turnkey coding agent in my terminal today." [comparisons/terminal-coding-agents.md:1] It then explains the core concept of a terminal coding agent and the role of the "harness" in differentiating these tools. Similarly, "Agent memory layers" clarifies that "Agents forget" and that "Add memory to my agent" hides genuinely different products. [comparisons/memory-layers.md:1-2]

Sources:
- [comparisons/terminal-coding-agents.md:1-3]()
- [comparisons/memory-layers.md:1-3]()

### Comparative Table

A central feature of each guide is a markdown table that directly compares the listed projects across several key attributes. These attributes are carefully selected to highlight the most important distinctions for the given category. Common attributes include:

*   **Stars**: GitHub star count, indicating community interest.
*   **Steward**: The entity maintaining the project (company, foundation, community).
*   **License**: The software license.
*   **Core language**: The primary programming language used.
*   **Key Bet/Distinctive Feature**: The unique architectural or philosophical approach of the project.
*   **Autonomy (list axis)**: How unattended the tool is designed to run (e.g., `headless`, `bounded`).
*   **Recovery (list axis)**: What survives a dead session (e.g., `resumable`, `durable`).
*   **Adoption surface (list tier)**: The complexity of integrating the tool.

These `Autonomy` and `Recovery` axes refer to the vocabulary defined in the "Core Concepts" section of the wiki. [comparisons/terminal-coding-agents.md:18]()

For example, the "Terminal coding agents" comparison table includes `Model lock-in` and `Distinctive harness bet` as specific attributes relevant to that category. [comparisons/terminal-coding-agents.md:7-16]() The "Agent memory layers" table includes `Shape` and `Memory model` to differentiate between memory layers, agent runtimes, and harness plugins. [comparisons/memory-layers.md:5-12]()

Sources:
- [comparisons/terminal-coding-agents.md:7-18]()
- [comparisons/memory-layers.md:5-14]()

### Pick by Situation

This section provides actionable advice, guiding users to choose a specific tool based on common use cases or scenarios. Each recommendation is tied to the distinctive features outlined in the comparative table.

For instance, in "Terminal coding agents":
*   "You want maximum freedom and the biggest community" leads to `opencode`. [comparisons/terminal-coding-agents.md:22]()
*   "You care most about safe autonomous execution" points to `Codex`. [comparisons/terminal-coding-agents.md:24]()

In "Agent memory layers":
*   "You have an agent and want it to remember users" suggests `Mem0`. [comparisons/memory-layers.md:18]()
*   "You're designing an agent *around* memory" recommends `Letta`. [comparisons/memory-layers.md:20]()

Sources:
- [comparisons/terminal-coding-agents.md:21-26]()
- [comparisons/memory-layers.md:16-21]()

### Shared Characteristics and Underlying Concepts

Many guides include sections that discuss commonalities among the compared tools or delve deeper into the underlying concepts that inform the decision. This helps users understand the broader context and avoid common pitfalls.

For example, "Terminal coding agents" has a "What they share" section, noting that all five tools support the same tool loop, MCP, permission prompts, and read `AGENTS.md`. [comparisons/terminal-coding-agents.md:30-32]()

"Agent memory layers" includes a "The question to ask first" section, emphasizing whether the application code or the agent itself decides what gets remembered, which collapses the shortlist to one shape. [comparisons/memory-layers.md:25-27]()

"Sandboxed code execution" dedicates a significant portion to explaining "The problem, in one sentence," "Two different jobs share the name 'sandboxing'," and "The concepts that decide the pick" before presenting the field. [comparisons/sandboxed-code-execution.md:7-27]() This conceptual grounding is crucial for understanding the nuances of sandboxing.

Sources:
- [comparisons/terminal-coding-agents.md:30-32]()
- [comparisons/memory-layers.md:25-27]()
- [comparisons/sandboxed-code-execution.md:7-27]()

### Footnotes and Citations

Each comparison document includes footnotes and citations to the main list's ranking guide and encourages users to open issues for corrections. They also provide a direct command for agents to query the page's data via the MCP server. [comparisons/terminal-coding-agents.md:36-38]()

Sources:
- [comparisons/terminal-coding-agents.md:36-38]()

## Key Decision Guides and Their Content

### Terminal Coding Agents (`comparisons/terminal-coding-agents.md`)

This guide helps users choose a turnkey coding agent for their terminal. It compares `opencode`, `Gemini CLI`, `Codex`, `goose`, and `crush`. The comparison focuses on aspects like model lock-in, distinctive harness bets, and safety posture, given that these tools edit files and run commands on the user's machine. It also mentions `aider`, `pi`, and `Qwen Code` as other shortlisted options.

**Key Takeaways:**
*   `opencode` for maximum freedom and community.
*   `Gemini CLI` for Gemini integration and free tier.
*   `Codex` for safe autonomous execution with sandboxing.
*   `goose` for embedding agents into custom tooling via extensions.
*   `crush` for a polished terminal experience.

Sources:
- [comparisons/terminal-coding-agents.md:1-32]()

### Agent Memory Layers (`comparisons/memory-layers.md`)

This document addresses the problem of agents forgetting information between sessions. It distinguishes between memory layers, agent runtimes, and harness plugins, comparing `Mem0`, `Zep` (Graphiti), `Letta`, and `claude-mem`. The core distinction lies in *who decides what gets remembered*.

**Key Takeaways:**
*   `Mem0` as a general-purpose memory layer for remembering users.
*   `Graphiti` for memory questions involving time and relationships (temporal knowledge graph).
*   `Letta` if designing an agent *around* memory (MemGPT lineage).
*   `claude-mem` as a harness plugin for automatic recall in existing coding assistants.

Sources:
- [comparisons/memory-layers.md:1-27]()

### Multi-Agent Orchestration (`comparisons/multi-agent-orchestration.md`)

This guide focuses on frameworks for coordinating multiple AI agents. It compares `OpenAI Agents SDK`, `CrewAI`, `AutoGen`, `Agent Framework`, and `LangGraph`, highlighting their different coordination models (handoffs, roles, conversation, workflows, graph). It also notes the status of `AutoGen` being in maintenance mode.

**Key Takeaways:**
*   `OpenAI Agents SDK` for minimal framework overhead and handoffs.
*   `CrewAI` for role-based team structures.
*   `AutoGen` for genuinely conversational problems (with caution due to maintenance mode).
*   `Agent Framework` for Microsoft stack users or as `AutoGen`'s successor.
*   `LangGraph` for production systems requiring durable execution and explicit workflows.

Sources:
- [comparisons/multi-agent-orchestration.md:1-24]()

### Claude Code Skill Packs (`comparisons/claude-code-skill-packs.md`)

This document explains skill packs as curated bundles of instructions for coding agents. It compares `superpowers`, `GStack`, `get-shit-done`, and `Anthropic Skills`. The guide emphasizes that skill packs rewrite how an agent plans, tests, and commits, making the choice behavioral rather than financial.

**Key Takeaways:**
*   `superpowers` for disciplined engineering processes (test-driven, systematic debugging).
*   `GStack` for a product team approach with strong memory.
*   `get-shit-done` for projects that outlive single sessions, using plans as files.
*   `Anthropic Skills` for learning the format or document production (with licensing caveats).

Sources:
- [comparisons/claude-code-skill-packs.md:1-26]()

### Browser Agents (`comparisons/browser-agents.md`)

This guide categorizes "browser agents" into agent libraries, tool servers, and browser infrastructure. It compares `browser-use`, `Stagehand`, `Playwright MCP`, and `chrome-devtools-mcp`. The core message is to pick the right "lane" to avoid rewriting integrations when automation fails.

**Key Takeaways:**
*   `browser-use` when the browser task *is* the product (agent library).
*   `Stagehand` for drafting automation that can be pinned down with Playwright code.
*   `Playwright MCP` when a coding agent needs browser actions (tool server).
*   `chrome-devtools-mcp` when an agent needs to inspect why a page broke (tool server).

Sources:
- [comparisons/browser-agents.md:1-25]()

### Agent Evals (`comparisons/agent-eval-harnesses.md`)

This document differentiates between benchmarks (fixed public exams) and eval frameworks (test runners for custom exams). It compares `SWE-bench`, `inspect_ai`, and `Terminal-Bench`. It cautions against relying solely on public numbers due to issues like aging tasks, broken tests, and gaming.

**Key Takeaways:**
*   `SWE-bench` for a respected benchmark in coding agent evaluation (real GitHub issues).
*   `inspect_ai` for shipping agent products and needing custom evaluations.
*   `Terminal-Bench` for agents operating in a terminal environment.

Sources:
- [comparisons/agent-eval-harnesses.md:1-22]()

### Sandboxed Code Execution (`comparisons/sandboxed-code-execution.md`)

This guide explains the critical concept of agent sandboxing, distinguishing between sandboxing the agent itself and giving the agent a sandbox as a tool. It covers isolation boundaries, lifecycle, network boundaries, and state. It compares `E2B`, `Daytona`, and `Agent Sandbox`, along with a broader field of hosted and self-hosted products.

**Key Concepts:**
*   **Isolation boundary**: Process sandbox, container, user-space kernel (gVisor), microVM (Firecracker).
*   **Lifecycle**: Cold starts, snapshot/fork, pause/resume, warm pools.
*   **Network boundary**: Controls for outbound connections.
*   **State**: Stateful vs. stateless execution.

**Key Takeaways:**
*   `E2B` as a default code-interpreter pick (Firecracker microVMs).
*   `Agent Sandbox` for Kubernetes-native sandboxing.
*   `Docker Sandboxes` for running coding agents locally on macOS/Windows.

Sources:
- [comparisons/sandboxed-code-execution.md:1-53]()

### Context Files for Agents (`comparisons/progressive-disclosure.md`)

This guide addresses context bloat in LLMs and introduces progressive disclosure as a solution. It compares `AGENTS.md`, `CLAUDE.md`, `Skills`, and `MCP tool search` as mechanisms to manage instructions and tool definitions.

**Key Takeaways:**
*   `AGENTS.md` for instructions the agent must always know, especially across multiple tools.
*   `CLAUDE.md` for Claude Code-specific workflows.
*   `Skills` for procedures only sometimes needed.
*   `MCP tool search` for dynamically loading tool definitions from many MCP servers.

Sources:
- [comparisons/progressive-disclosure.md:1-38]()

### How to Pick a Harness (`comparisons/how-to-pick-a-harness.md`)

This foundational guide outlines a six-question protocol for selecting an agent harness. It emphasizes that the "harness matters more than the model itself" and that the choice is a *pairing*, not a single winner. It uses the `harness-spread.svg` diagram to illustrate this point.

**Six Questions:**
1.  What do you actually want it to do? (Use case)
2.  How much do you want to adopt? (Adoption surface tier)
3.  How much rope does it need? (Autonomy rating)
4.  What happens when it breaks? (Recovery rating)
5.  Who pays for the tokens? (Billing economics)
6.  Can you walk away from it? (Switching costs, open formats)

Sources:
- [comparisons/how-to-pick-a-harness.md:1-33]()
- [assets/harness-spread.svg:1-70]()

#### Diagram: Harness Performance Spread

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_TITLE["Same model, different harness: Coding-benchmark pass rates when only the harness around the model changes"]
        NL_CURSOR["Cursor's benchmarking research: Same model, 46% -> 80%"]
        NL_GLM["GLM-5.2, SWE-bench Pro: 23% -> 52%"]
        NL_GEMMA["Gemma 4 26B, SWE-bench Pro: 15% -> 36%"]
        NL_CLAUDE["Claude Opus 4.5, SWE-bench Verified: 73.2% -> 77.6%"]
        NL_CONCLUSION["Harness rankings barely transfer between models: there is no best harness, only best pairings."]
    end

    subgraph "Code Entity Space"
        SVG_FILE["assets/harness-spread.svg"]
        SVG_TITLE[/"<text x='550' y='52' text-anchor='middle' font-size='30' font-weight='700' fill='#111827'>Same model. Different harness.</text>"/]
        SVG_SUBTITLE[/"<text x='550' y='82' text-anchor='middle' font-size='15' fill='#6b7280'>Coding-benchmark pass rates when only the harness around the model changes</text>"/]
        SVG_ROW1_LABEL[/"<text x='205' y='150' text-anchor='end' font-size='14' font-weight='600' fill='#1f2937'>Same model,</text><text x='205' y='167' text-anchor='end' font-size='12' fill='#6b7280'>Cursor's benchmarking research</text>"/]
        SVG_ROW1_DATA[/"<text x='583' y='160' text-anchor='end' font-size='14' font-weight='700' fill='#111827'>46%</text><text x='890' y='160' font-size='14' font-weight='700' fill='#111827'>80%</text><text x='736' y='138' text-anchor='middle' font-size='14' font-weight='700' fill='#0f766e'>+34 pts</text>"/]
        SVG_ROW2_LABEL[/"<text x='205' y='230' text-anchor='end' font-size='14' font-weight='600' fill='#1f2937'>GLM-5.2,</text><text x='205' y='247' text-anchor='end' font-size='12' fill='#6b7280'>SWE-bench Pro</text>"/]
        SVG_ROW2_DATA[/"<text x='395' y='240' text-anchor='end' font-size='14' font-weight='700' fill='#111827'>23%</text><text x='660' y='240' font-size='14' font-weight='700' fill='#111827'>52%</text><text x='527' y='218' text-anchor='middle' font-size='14' font-weight='700' fill='#0f766e'>+29 pts</text>"/]
        SVG_ROW3_LABEL[/"<text x='205' y='310' text-anchor='end' font-size='14' font-weight='600' fill='#1f2937'>Gemma 4 26B,</text><text x='205' y='327' text-anchor='end' font-size='12' fill='#6b7280'>SWE-bench Pro</text>"/]
        SVG_ROW3_DATA[/"<text x='329' y='320' text-anchor='end' font-size='14' font-weight='700' fill='#111827'>15%</text><text x='529' y='320' font-size='14' font-weight='700' fill='#111827'>36%</text><text x='429' y='298' text-anchor='middle' font-size='14' font-weight='700' fill='#0f766e'>+21 pts</text>"/]
        SVG_ROW4_LABEL[/"<text x='205' y='390' text-anchor='end' font-size='14' font-weight='600' fill='#1f2937'>Claude Opus 4.5,</text><text x='205' y='407' text-anchor='end' font-size='12' fill='#6b7280'>SWE-bench Verified</text>"/]
        SVG_ROW4_DATA[/"<text x='806' y='400' text-anchor='end' font-size='14' font-weight='700' fill='#111827'>73.2%</text><text x='870' y='400' font-size='14' font-weight='700' fill='#111827'>77.6%</text><text x='838' y='378' text-anchor='middle' font-size='13' font-weight='700' fill='#0f766e'>+4.4 even at the frontier</text>"/]
        SVG_CONCLUSION1[/"<text x='550' y='500' text-anchor='middle' font-size='16' font-weight='700' fill='#111827'>Harness rankings barely transfer between models (rank correlation about -0.05):</text>"/]
        SVG_CONCLUSION2[/"<text x='550' y='521' text-anchor='middle' font-size='16' font-weight='700' fill='#0f766e'>there is no best harness, only best pairings.</text>"/]
    end

    NL_TITLE --> SVG_TITLE
    NL_TITLE --> SVG_SUBTITLE
    NL_CURSOR --> SVG_ROW1_LABEL
    NL_CURSOR --> SVG_ROW1_DATA
    NL_GLM --> SVG_ROW2_LABEL
    NL_GLM --> SVG_ROW2_DATA
    NL_GEMMA --> SVG_ROW3_LABEL
    NL_GEMMA --> SVG_ROW3_DATA
    NL_CLAUDE --> SVG_ROW4_LABEL
    NL_CLAUDE --> SVG_ROW4_DATA
    NL_CONCLUSION --> SVG_CONCLUSION1
    NL_CONCLUSION --> SVG_CONCLUSION2
    SVG_FILE -- "Contains" --> SVG_TITLE
    SVG_FILE -- "Contains" --> SVG_SUBTITLE
    SVG_FILE -- "Contains" --> SVG_ROW1_LABEL
    SVG_FILE -- "Contains" --> SVG_ROW1_DATA
    SVG_FILE -- "Contains" --> SVG_ROW2_LABEL
    SVG_FILE -- "Contains" --> SVG_ROW2_DATA
    SVG_FILE -- "Contains" --> SVG_ROW3_LABEL
    SVG_FILE -- "Contains" --> SVG_ROW3_DATA
    SVG_FILE -- "Contains" --> SVG_ROW4_LABEL
    SVG_FILE -- "Contains" --> SVG_ROW4_DATA
    SVG_FILE -- "Contains" --> SVG_CONCLUSION1
    SVG_FILE -- "Contains" --> SVG_CONCLUSION2
```
Sources:
- [assets/harness-spread.svg:1-70]()
- [comparisons/how-to-pick-a-harness.md:6-9]()

### How to Test-Drive a Harness (`comparisons/how-to-test-drive-a-harness.md`)

This guide provides a protocol for empirically evaluating agent harnesses using real-world tasks. It outlines steps for shortlisting candidates, making the comparison fair, building a task set from actual work, measuring key dimensions, and scoring against a baseline. It also includes a "walk-away test" to assess future switching costs.

**Key Steps:**
1.  Shortlist 2-3 candidates.
2.  Ensure a fair comparison (constant model, portable instructions, pinned versions, fresh worktrees).
3.  Build a task set from your own merged work (bugfixes, features, refactors, long tasks, destructive potential).
4.  Measure output quality, interventions, plan drift, wall-clock time, cost, robustness, and setup friction.
5.  Score against your own baseline.

Sources:
- [comparisons/how-to-test-drive-a-harness.md:1-55]()

#### Diagram: Harness Test-Drive Protocol

```mermaid
graph TD
    A[Start: Need to pick a harness] --> B{Use comparisons/how-to-pick-a-harness.md to shortlist 2-3 candidates};
    B --> C[Step 2: Make the race fair];
    C --> C1[Hold model constant];
    C --> C2[Port instructions (AGENTS.md, MCP tools)];
    C --> C3[Pin versions];
    C --> C4[Fresh git worktree per candidate/task];
    C --> C5[Define "pass" criteria beforehand];

    C --> D[Step 3: Build task set from your own work];
    D --> D1[8-12 real, completed tasks (merged PRs, closed tickets)];
    D --> D2[Cover spread: bugfix, feature, refactor, unfamiliar code, long task, destructive potential];

    D --> E[Step 4: Measure seven things per task];
    E --> E1[Output quality (human accept/rework/reject)];
    E --> E2[Interventions (times redirected)];
    E --> E3[Plan drift (final diff vs. stated plan)];
    E --> E4[Wall-clock (minutes per accepted task)];
    E --> E5[Cost (dollars per accepted task)];
    E --> E6[Robustness (what resumes after kill)];
    E --> E7[Setup friction (minutes to first accepted task)];

    E --> F[Step 5: Score against your own baseline];
    F --> F1[Compare to human-authored changes: time-to-merge, acceptance, rework rate];
    F --> F2[Use scorecard table];

    F --> G[Walk-away test: Export assets and time porting to runner-up];
    G --> H[End: Make informed decision];

    subgraph "Code Entities"
        HOW_TO_PICK["comparisons/how-to-pick-a-harness.md"]
        HOW_TO_TEST_DRIVE["comparisons/how-to-test-drive-a-harness.md"]
        AGENTS_MD["AGENTS.md"]
        MCP_SERVER["MCP server"]
    end

    B -- "Guides to" --> HOW_TO_PICK
    C1 -- "Ensures fair comparison" --> HOW_TO_TEST_DRIVE
    C2 -- "Uses" --> AGENTS_MD
    C2 -- "Uses" --> MCP_SERVER
    E -- "Details in" --> HOW_TO_TEST_DRIVE
    G -- "Assesses" --> HOW_TO_TEST_DRIVE
```
Sources:
- [comparisons/how-to-test-drive-a-harness.md:1-55]()
- [comparisons/how-to-pick-a-harness.md:1-33]()

### Other Comparison Documents

The `comparisons/` directory also contains other decision guides, such as `eval-platforms.md` (comparing hosted platforms for tracing and scoring agents in production) and `browser-infrastructure.md` (comparing hosted stealth browsers). These follow the same structured approach to help users navigate complex choices in the AI agent ecosystem.

Sources:
- (Implicit from directory structure)

---

# Page: Agent Skeletons (agents/)

# Agent Skeletons (agents/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/README.md](agents/README.md)
- [agents/harness-radar.md](agents/harness-radar.md)
- [agents/harness-scout.md](agents/harness-scout.md)
- [agents/stack-auditor.md](agents/stack-auditor.md)

</details>



This page details the implementation and consumption of the catalog by the agent skeletons located in the `agents/` directory. These skeletons are open-source agents designed to run on existing AI subscriptions, providing guidance and insights into the AI agent harness space. They leverage the live data from the `best-of-Agent-Harnesses` catalog, specifically the `harnesses.json` file, to ensure their recommendations and reports are always current.

The three primary agent skeletons are:
*   **harness-scout**: Recommends suitable agent harnesses based on user-described tasks.
*   **stack-auditor**: Audits a codebase's existing agent harness dependencies, identifying dead or flagged projects.
*   **harness-radar**: Provides weekly briefings on movements within the agent harness space, including climbers, new arrivals, deaths, and graduations.

These skeletons are designed to be easily integrated into various agent tools, such as Claude Code, or any system that can process custom instructions and fetch URLs [agents/README.md:28-29](). They prioritize fetching fresh data from the catalog to avoid stale information and adhere to specific design rules, including vetoing graveyarded projects and delivering findings where the user lives [agents/README.md:41-46]().

## Harness Scout (`harness-scout.md`)

The `harness-scout` agent is designed to recommend the most appropriate AI agent harness for a given task or project description [agents/harness-scout.md:3-5](). It acts as an expert system, translating user requirements into concrete harness suggestions based on the live `harnesses.json` dataset.

### Data Consumption

The `harness-scout` agent begins every run by fetching the latest `harnesses.json` file from the GitHub repository [agents/harness-scout.md:9-11](). This ensures it operates on the most up-to-date information. Key fields consumed from `harnesses.json` include:

*   `projects[]`: A list of curated harnesses, each with attributes like `category`, `stars`, `tier` (adoption surface), `autonomy`, `recovery`, `tags`, `license_signal`, `example` link, and `deep_dive` details [agents/harness-scout.md:13-16]().
*   `use_cases[]`: Pre-ranked picks for specific intents, which the scout checks first for matching user tasks [agents/harness-scout.md:17-17]().
*   `graveyard[]`: A list of dead or integrity-flagged projects, which the scout explicitly avoids recommending [agents/harness-scout.md:18-18]().
*   `radar[]`: Early candidates not yet fully vetted, mentioned only as "watch this" [agents/harness-scout.md:19-19]().
*   `comparisons`: Head-to-head decision guides that can be linked if relevant [agents/harness-scout.md:20-20]().

If the `agent-harnesses` MCP server is available, the scout prefers to use its specialized tools like `recommend`, `pick_harness`, and `compare_for` over directly parsing the raw JSON [agents/harness-scout.md:21-21]().

### Method and Data Flow

The `harness-scout` follows a structured method to arrive at its recommendations:

1.  **Constraint Extraction**: It first identifies key constraints from the user's description, such as requirements for unattended vs. supervised operation (mapping to `autonomy`), behavior on task failure (mapping to `recovery`), desired platform complexity (mapping to `tier`), language/runtime, and licensing needs [agents/harness-scout.md:23-24]().
2.  **Matching and Filtering**: It attempts to match the user's task against the `use_cases` intents. If a match is found, it starts from those pre-ranked picks. Otherwise, it filters the `projects` list based on the extracted constraints [agents/harness-scout.md:25-25]().
3.  **Recommendation**: The agent provides one primary recommendation along with two named alternatives. For each, it explains why it fits the constraints, its star count, and provides a concrete example link [agents/harness-scout.md:26-26]().
4.  **Graveyard Check**: Every candidate, including any mentioned by the user, is checked against the `graveyard` list. If a project is found in the graveyard, the scout warns the user and suggests a live replacement [agents/harness-scout.md:27-27]().
5.  **Comparison Guide Link**: If a relevant comparison guide exists in the `comparisons` section of the data, it is linked to provide further context [agents/harness-scout.md:28-28]().

```mermaid
graph TD
    A[User Input: "What harness should I use for X?"] --> B{Fetch harnesses.json};
    B -- Success --> C[Parse projects[], use_cases[], graveyard[], comparisons];
    B -- Failure --> D[Say "Fetch failed, stopping"];
    C --> E{MCP Server Available?};
    E -- Yes --> F[Use MCP tools: recommend, pick_harness, compare_for];
    E -- No --> G[Extract Constraints from User Input];
    G --> H{Match against use_cases[]?};
    H -- Yes --> I[Start with use_cases picks];
    H -- No --> J[Filter projects[] by constraints];
    I --> K[Select ONE primary pick + two alternatives];
    J --> K;
    K --> L{Check all candidates against graveyard[]};
    L -- Found in graveyard --> M[Warn user, suggest live replacement];
    L -- Not in graveyard --> N[Provide Recommendation: Pick, Alternatives, Rationale, Stars, Example Link];
    N --> O{Link matching comparisons guide};
    M --> O;
    O --> P[Deliver Recommendation];
```
**Figure 1: Harness Scout Data Flow**
Sources: [agents/harness-scout.md:9-28]()

### Delivery

By default, the recommendation is delivered within the current session. However, if the user has a Slack or Notion MCP connected and requests sharing, the scout can send the pick-plus-rationale as a Slack message or create a Notion page [agents/harness-scout.md:30-32]().

Sources: [agents/harness-scout.md:1-38]()

## Stack Auditor (`stack-auditor.md`)

The `stack-auditor` agent is designed to audit a codebase's AI agent stack against the live `best-of-Agent-Harnesses` dataset. Its primary function is to identify which harnesses are in use, flag those that are dead or graveyarded, and suggest live replacements [agents/stack-auditor.md:3-5]().

### Data Consumption

Similar to the `harness-scout`, the `stack-auditor` fetches the `harnesses.json` file at the beginning of every run to ensure it has the most current data [agents/stack-auditor.md:9-11](). It specifically uses:

*   `projects[]`: For live, curated harnesses, including `stars`, `category`, `tier`, and `tags` [agents/stack-auditor.md:11-11]().
*   `graveyard[]`: To identify archived or integrity-flagged projects, along with their reasons for being in the graveyard [agents/stack-auditor.md:11-11]().
*   `use_cases[]` and `comparisons`: To provide guidance on potential replacements [agents/stack-auditor.md:11-11]().

### Method and Data Flow

The `stack-auditor` performs a multi-step audit process:

1.  **Inventory Agent Stack**: It inventories the codebase for agent stack dependencies by examining various files, including dependency manifests (e.g., `package.json`, `pyproject.toml`), lockfiles, import statements, configuration files (e.g., `.claude/`, `.cursor/`), and Dockerfiles. It collects candidate names and GitHub organization/repository IDs [agents/stack-auditor.md:15-16]().
2.  **Match Candidates**: Each identified candidate is matched against the `projects[]` and `graveyard[]` lists using `github_id`, name, and package aliases. The matching is strict, requiring additional signals for fuzzy name matches [agents/stack-auditor.md:17-18]().
3.  **Report Buckets**: The findings are categorized into three buckets:
    *   **Healthy**: Projects found in the live list, noting their stars and category [agents/stack-auditor.md:20-20]().
    *   **Dead or flagged**: Projects found in `graveyard[]`. The agent quotes the dataset's reason and suggests 1-2 live replacements from the same category, leveraging `use_cases` where applicable [agents/stack-auditor.md:21-21]().
    *   **Unknown**: Dependencies not tracked by the dataset, for which no verdict is invented [agents/stack-auditor.md:22-22]().
4.  **Session Trace (Optional)**: If agent session logs are available (e.g., `~/.claude/projects/<slugified-repo-path>/*.jsonl` for Claude Code), the auditor can sample recent sessions. It reports on tool usage frequency, interventions by the harness, repeated failure-retry loops, and dependencies introduced through agent sessions rather than human commits [agents/stack-auditor.md:24-26](). It explicitly states that transcripts show correlation, not proof [agents/stack-auditor.md:27-27]().
5.  **Verdict**: The audit concludes with a one-paragraph verdict summarizing the stack's currency, the most critical migration, and (if a session trace was performed) how the harness is visibly steering the codebase [agents/stack-auditor.md:28-28]().

```mermaid
graph TD
    A[User Request: "Audit my agent stack"] --> B{Fetch harnesses.json};
    B -- Success --> C[Parse projects[], graveyard[], use_cases[], comparisons];
    B -- Failure --> D[Say "Fetch failed, stopping"];
    C --> E[Inventory Repo for Agent Dependencies];
    E --> F[Collect Candidate Names & GitHub IDs];
    F --> G{Match Candidates against projects[] & graveyard[]};
    G -- Match Found --> H[Categorize: Healthy, Dead/Flagged, Unknown];
    H --> I[Report Findings for each category];
    I --> J{Session Logs Available?};
    J -- Yes --> K[Perform Session Trace: Analyze tool_use, interventions, failures, agent-introduced dependencies];
    J -- No --> L[Skip Session Trace];
    K --> M[Generate One-Paragraph Verdict];
    L --> M;
    M --> N[Deliver Report];
```
**Figure 2: Stack Auditor Data Flow**
Sources: [agents/stack-auditor.md:9-28]()

### Delivery

The report is delivered in the session by default. If a Slack or Notion MCP is connected, the auditor can post the verdict and "Dead or flagged" bucket to a channel/DM or create a Notion page with the full report. If no connector is present, the report can be written to `harness-audit.md` in the repo root if requested by the user [agents/stack-auditor.md:29-31]().

Sources: [agents/stack-auditor.md:1-36]()

## Harness Radar (`harness-radar.md`)

The `harness-radar` agent provides a weekly briefing on the movement within the AI agent harness space. It tracks changes in the `best-of-Agent-Harnesses` dataset, including projects that have climbed in popularity, new arrivals, projects that have died, and those that have graduated from the radar to the main ranked list [agents/harness-radar.md:3-3]().

### Data Consumption

The `harness-radar` agent fetches two primary data sources at the start of every run:

*   `https://raw.githubusercontent.com/RyanAlberts/best-of-Agent-Harnesses/main/harnesses.json`: This provides the current state of the catalog, including `projects[]` (with stars), `radar[]` (unvetted newcomers), `graveyard[]` (deaths with reasons), and `meta` (capture date) [agents/harness-radar.md:11-11]().
*   `https://raw.githubusercontent.com/RyanAlberts/best-of-Agent-Harnesses/main/latest-changes.md`: This file contains the changelog for the most recent rescore of the list [agents/harness-radar.md:12-12]().

### Method and Data Flow

The `harness-radar` operates by comparing the current state of the catalog against a locally maintained snapshot:

1.  **Snapshot Management**: It keeps a local snapshot (default `./harness-radar-state.json`) of the `harnesses.json` data. On each run, it diffs the newly fetched data against this snapshot and then overwrites the snapshot with the current data [agents/harness-radar.md:15-15]().
2.  **First Run**: If no snapshot exists (first run), it reports the current top movers from `latest-changes.md` and establishes the baseline [agents/harness-radar.md:16-16]().
3.  **Movement Reporting**: For subsequent runs, it reports only what has moved, in the following order:
    *   **Climbers**: Projects with the largest star gains (absolute and percentage) among `projects` [agents/harness-radar.md:18-18]().
    *   **Arrivals**: New entries in `projects` or `radar` since the last snapshot, with a brief description and current stars [agents/harness-radar.md:19-19]().
    *   **Deaths**: New `graveyard` entries, quoting the dataset's reason [agents/harness-radar.md:20-20]().
    *   **Graduations**: Projects that moved from `radar` to the main ranked `projects` list [agents/harness-radar.md:21-21]().
4.  **Closing Sentence**: The briefing concludes with a single sentence highlighting the most actionable change for someone building agents, or stating "Nothing actionable this week" if applicable [agents/harness-radar.md:22-22]().

```mermaid
graph TD
    A[Scheduled Run (e.g., weekly)] --> B{Fetch harnesses.json & latest-changes.md};
    B -- Success --> C[Load local harness-radar-state.json snapshot];
    B -- Failure --> D[Say "Fetch failed, stopping"];
    C --> E{Snapshot Exists?};
    E -- No (First Run) --> F[Report top movers from latest-changes.md];
    E -- Yes --> G[Diff current harnesses.json against snapshot];
    F --> H[Overwrite local snapshot with current data];
    G --> I[Identify Climbers (star gains)];
    G --> J[Identify Arrivals (new in projects/radar)];
    G --> K[Identify Deaths (new in graveyard)];
    G --> L[Identify Graduations (radar -> projects)];
    I --> M[Generate Briefing: Climbers, Arrivals, Deaths, Graduations];
    J --> M;
    K --> M;
    L --> M;
    M --> N[Add Closing Sentence (actionable change or "nothing actionable")];
    N --> O[Deliver Briefing];
    H --> O;
```
**Figure 3: Harness Radar Data Flow**
Sources: [agents/harness-radar.md:9-22]()

### Delivery

The briefing is delivered in the session by default. If a Slack or Notion MCP is connected, the briefing can be sent as a Slack message or appended to a running "Harness radar" page in Notion [agents/harness-radar.md:26-27]().

Sources: [agents/harness-radar.md:1-33]()

---

# Page: Automation, CI, and Contribution

# Automation, CI, and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This section provides a high-level overview of the automation, continuous integration (CI), and contribution workflows within the `best-of-Agent-Harnesses` repository. It covers the GitHub Actions used for various automated tasks, the comprehensive test suite that ensures data integrity and functionality, and the guidelines for contributing to the project.

The repository leverages GitHub Actions to automate tasks such as running tests, generating artifacts, building the static site, and publishing the MCP server. This ensures that changes are validated and that the various components of the project remain consistent and up-to-date. The test suite is critical for maintaining the quality and reliability of the catalog data and the generated outputs. Finally, clear contribution guidelines facilitate community involvement and maintain code quality.

## GitHub Actions Workflows

The `best-of-Agent-Harnesses` repository utilizes several GitHub Actions workflows to automate various aspects of its operation, from continuous integration to scheduled data updates and site deployment. These workflows are defined in the `.github/workflows/` directory and are triggered by specific events such as pushes to `main`, pull requests, or scheduled intervals. They orchestrate the execution of scripts that generate data, build the static site, run tests, and publish the MCP server.

For details on the specific workflows, their triggers, jobs, and the artifacts they regenerate, see [GitHub Actions Workflows](#6.1).

Title: GitHub Actions Workflow Overview
```mermaid
graph TD
    A[Push to main / Pull Request] --> B{ci.yml};
    B -- "Runs pytest suite" --> C[Test Results];
    D[Scheduled Weekly] --> E{weekly-rescore.yml};
    E -- "Updates project scores" --> F[Updated Data];
    G[Push to main] --> H{pages.yml};
    H -- "Builds & Deploys Static Site" --> I[GitHub Pages Site];
    J[Manual Trigger / Push to main] --> K{update/setup-best-of-list.yml};
    K -- "Updates best-of list" --> L[Updated List];
    M[Release / Tag Push] --> N{publish-mcp.yml};
    N -- "Publishes MCP Server" --> O[PyPI / MCP Registry];
```
Sources: [.github/workflows/ci.yml:1-10]()

## Test Suite

The repository includes a comprehensive test suite located in the `tests/` directory. This suite is crucial for maintaining the integrity and correctness of the catalog data, the generation pipeline, and the various outputs. Tests cover aspects such as attribute validation, correct rendering of graveyard projects, radar functionality, queue management, data integrity, the MCP server's functionality and version pinning, and the successful build of the static site. The `ci.yml` GitHub Actions workflow automatically runs these tests on every push to `main` and on every pull request [ci.yml:6-10](), ensuring that any regressions or data inconsistencies are caught early.

For a detailed breakdown of the `tests/` layout and what each test guards, see [Test Suite](#6.2).

Title: Test Suite Execution Flow
```mermaid
graph TD
    A[Code Change / PR] --> B{ci.yml};
    B -- "Trigger" --> C[pytest job];
    C -- "Setup Python 3.12" --> D[Install pytest, markdown];
    D -- "Run: python -m pytest tests/ -q" --> E[Execute Tests];
    E -- "Tests Pass" --> F[Green Check];
    E -- "Tests Fail" --> G[Red X];
```
Sources: [.github/workflows/ci.yml:1-23]()

## Contributing and Repo Conventions

Contributions to the `best-of-Agent-Harnesses` project are welcome and encouraged. To ensure a consistent and high-quality codebase, several conventions and guidelines are in place. These include a `CONTRIBUTING.md` file that outlines the contribution process, issue and pull request templates to standardize submissions, and specific rules for AI agent interactions documented in `CLAUDE.md`. The repository also enforces a commit identity policy and uses `CITATION.cff` for proper attribution. A `template/` directory provides scaffolds for new projects, ensuring consistency in data structure.

For detailed information on how to contribute, repository conventions, and specific guidelines, see [Contributing and Repo Conventions](#6.3).

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/setup-best-of-list.yml](.github/workflows/setup-best-of-list.yml)
- [.github/workflows/update-best-of-list.yml](.github/workflows/update-best-of-list.yml)
- [.github/workflows/weekly-rescore.yml](.github/workflows/weekly-rescore.yml)
- [scripts/refresh_contributors.py](scripts/refresh_contributors.py)

</details>



This page details the GitHub Actions workflows used in the `best-of-Agent-Harnesses` repository. These workflows automate various tasks, including continuous integration, weekly data updates, static site deployment, and package publishing.

## `ci.yml`

The `ci.yml` workflow [ci.yml:1-2]() is responsible for running the test suite on every push to the `main` branch and on every pull request. This ensures that any changes to the codebase or data do not introduce regressions before they are merged or deployed.

**Triggers:**
*   `push` events to the `main` branch [ci.yml:7-8]()
*   `pull_request` events [ci.yml:9-10]()

**Jobs:**

### `pytest`

This job executes the `pytest` suite, which includes an end-to-end static site build to catch any rendering or data-related issues [ci.yml:3-5]().

| Step | Description |
| :--- | :---------- |
| `actions/checkout@v7` | Checks out the repository code. |
| `actions/setup-python@v7` | Sets up Python 3.12. |
| `pip install pytest markdown` | Installs necessary Python dependencies. |
| `python -m pytest tests/ -q` | Runs the pytest suite located in the `tests/` directory. |

```mermaid
graph TD
    A[Push to main or Pull Request] --> B{pytest job};
    B --> C[Checkout code];
    C --> D[Setup Python 3.12];
    D --> E[Install dependencies: pytest, markdown];
    E --> F[Run pytest tests/ -q];
```
**Diagram: `ci.yml` Workflow**
Sources: [.github/workflows/ci.yml:1-23]()

## `weekly-rescore.yml`

The `weekly-rescore.yml` workflow [weekly-rescore.yml:1-12]() automates the weekly update of various data points within the repository, including GitHub star counts, contributor lists, and traffic snapshots. It runs the repository's own scripts, `refresh_stars.py`, `refresh_contributors.py`, `snapshot_traffic.py`, `discover_candidates.py`, `generate.py`, and `check_integrity.py`. This workflow is critical for keeping the catalog data fresh and accurate.

**Triggers:**
*   Scheduled to run every Sunday at 14:00 UTC (09:00 America/Chicago CDT) [weekly-rescore.yml:15-16]().
*   Manually via `workflow_dispatch` [weekly-rescore.yml:17]().

**Jobs:**

### `rescore`

This job performs the core data refresh and regeneration tasks. It uses a `RESCORE_PAT` secret for higher API rate limits, falling back to `GITHUB_TOKEN` if not available [weekly-rescore.yml:9-11]().

| Step | Description |
| :--- | :---------- |
| `actions/checkout@v7` | Checks out the repository, using `RESCORE_PAT` or `GITHUB_TOKEN` for authentication. |
| `actions/setup-python@v7` | Sets up Python 3.11. |
| `Refresh stars, regenerate, sanity-check` | Executes a series of Python scripts: <br> - `scripts/refresh_stars.py`: Updates GitHub star counts for projects. <br> - `scripts/refresh_contributors.py`: Refreshes `contributors.json` from GitHub issues/PRs API [weekly-rescore.yml:45-46](). <br> - `scripts/snapshot_traffic.py`: Appends weekly traffic data to `traffic-history.jsonl` [weekly-rescore.yml:48-61](). This step is non-fatal. <br> - `scripts/discover_candidates.py`: Discovers new candidate projects. <br> - `scripts/generate.py`: Regenerates all derived artifacts, including `harnesses.json`. <br> - A Python inline script performs sanity checks on `harnesses.json` [weekly-rescore.yml:66-76](). |
| `Integrity check` | Runs `scripts/check_integrity.py` to validate data integrity [weekly-rescore.yml:78-79](). |
| `Write run summary` | Appends the output of the refresh scripts to the GitHub Actions step summary [weekly-rescore.yml:81-89](). |
| `Commit and push` | If there are changes, commits the updated files with a message like "weekly rescore YYYY-MM-DD" and pushes them to the `main` branch [weekly-rescore.yml:91-106](). |

```mermaid
graph TD
    A[Weekly Schedule or Manual Dispatch] --> B{rescore job};
    B --> C[Checkout code with token];
    C --> D[Setup Python 3.11];
    D --> E["Refresh stars (refresh_stars.py)"];
    E --> F["Refresh contributors (refresh_contributors.py)"];
    F --> G["Snapshot traffic (snapshot_traffic.py)"];
    G --> H["Discover candidates (discover_candidates.py)"];
    H --> I["Generate artifacts (generate.py)"];
    I --> J["Sanity check harnesses.json"];
    J --> K["Integrity check (check_integrity.py)"];
    K --> L[Write run summary];
    L --> M{Changes detected?};
    M -- Yes --> N[Commit and Push to main];
    M -- No --> O[No changes - exit];
```
**Diagram: `weekly-rescore.yml` Workflow**
Sources: [.github/workflows/weekly-rescore.yml:1-106]()

## `pages.yml`

The `pages.yml` workflow [pages.yml:1-5]() builds the static site using `scripts/build_site.py` and deploys it to GitHub Pages. It also self-enables GitHub Pages on its first run.

**Triggers:**
*   `push` events to the `main` branch when specific files change, including `harnesses.json`, `harnesses.jsonld`, `llms.txt`, `feed.json`, `comparisons/**`, `assets/**`, `scripts/build_site.py`, `scripts/generate.py`, and `.github/workflows/pages.yml` [pages.yml:7-20]().
*   `workflow_run` events when the `weekly-rescore` workflow completes successfully [pages.yml:21-24](). This chains the deployment after a successful data refresh.
*   Manually via `workflow_dispatch` [pages.yml:25]().

**Jobs:**

### `build`

This job builds the static site. It only runs if the `workflow_run` trigger's conclusion was `success` or if it's not a `workflow_run` event [pages.yml:37-38]().

| Step | Description |
| :--- | :---------- |
| `actions/checkout@v7` | Checks out the repository code. |
| `actions/setup-python@v7` | Sets up Python 3.12. |
| `pip install markdown` | Installs the `markdown` Python package. |
| `python3 scripts/build_site.py` | Executes the script to build the static site into the `site/` directory. |
| `actions/configure-pages@v6` | Configures GitHub Pages, enabling it if not already enabled. |
| `actions/upload-pages-artifact@v5` | Uploads the `site/` directory as a GitHub Pages artifact. |

### `deploy`

This job depends on the `build` job and deploys the uploaded artifact to GitHub Pages.

| Step | Description |
| :--- | :---------- |
| `actions/deploy-pages@v5` | Deploys the artifact to the GitHub Pages environment. |

```mermaid
graph TD
    A[Push to main (specific files) or weekly-rescore success or Manual Dispatch] --> B{build job};
    B -- if success --> C[Checkout code];
    C --> D[Setup Python 3.12];
    D --> E[Install markdown];
    E --> F["Build site (scripts/build_site.py)"];
    F --> G[Configure GitHub Pages];
    G --> H[Upload site artifact];
    H --> I{deploy job};
    I --> J[Deploy Pages artifact];
```
**Diagram: `pages.yml` Workflow**
Sources: [.github/workflows/pages.yml:1-62]()

## `update-best-of-list.yml`

The `update-best-of-list.yml` workflow [update-best-of-list.yml:1-3]() is based on the `best-of-update-action` and is designed to update the "best-of" list. While it has a `schedule` trigger commented out, it is primarily intended for manual `workflow_dispatch` [update-best-of-list.yml:7-13](). The repository's own `weekly-rescore.yml` workflow supersedes its scheduled functionality for this specific repository.

**Triggers:**
*   Manually via `workflow_dispatch`, optionally providing a `version` input [update-best-of-list.yml:7-13]().

**Jobs:**

### `update-best-of-list`

This job handles the creation of a new branch, updating the list using the `best-of-update-action`, committing changes, creating a pull request, and drafting a release.

| Step | Description |
| :--- | :---------- |
| `set-version-from-input` | Sets the `VERSION` environment variable from the `workflow_dispatch` input if provided [update-best-of-list.yml:29-32](). |
| `set-version-via-date` | If no version input, sets `VERSION` to the current date (YYYY.MM.DD) [update-best-of-list.yml:33-35](). |
| `actions/checkout@v7` | Checks out the repository. |
| `check-version-tag` | Fetches tags and checks if the `VERSION` tag already exists. If so, appends a timestamp to `VERSION` [update-best-of-list.yml:38-46](). |
| `create-update-branch` | Creates a new branch named `update/VERSION` [update-best-of-list.yml:47-53](). |
| `actions/checkout@v7` | Checks out the newly created `update/VERSION` branch. |
| `update-best-of-list` | Uses the `best-of-lists/best-of-update-action@v0.8.5` to update the list, requiring `LIBRARIES_KEY` and `GITHUB_TOKEN` secrets [update-best-of-list.yml:58-62](). |
| `push-update` | Commits the changes made by the update action to the `update/VERSION` branch and tags it with `VERSION` [update-best-of-list.yml:64-72](). |
| `create-pull-request` | Creates a pull request from `update/VERSION` to `main` [update-best-of-list.yml:73-87](). |
| `create-release` | Drafts a new GitHub release with the `VERSION` tag and content from `latest-changes.md` [update-best-of-list.yml:88-97](). |

```mermaid
graph TD
    A[Manual Dispatch (workflow_dispatch)] --> B{update-best-of-list job};
    B --> C[Set Version (from input or date)];
    C --> D[Checkout code];
    D --> E[Check existing version tag];
    E --> F[Create update branch (update/VERSION)];
    F --> G[Checkout update branch];
    G --> H["Run best-of-update-action"];
    H --> I[Commit and push changes];
    I --> J[Create Pull Request];
    J --> K[Create Draft Release];
```
**Diagram: `update-best-of-list.yml` Workflow**
Sources: [.github/workflows/update-best-of-list.yml:1-97]()

## `setup-best-of-list.yml`

The `setup-best-of-list.yml` workflow [setup-best-of-list.yml:1-2]() is designed for initial setup of a "best-of" list repository, based on a template. It's triggered manually via `workflow_dispatch` [setup-best-of-list.yml:4-5]().

**Triggers:**
*   Manually via `workflow_dispatch` [setup-best-of-list.yml:4-5]().

**Jobs:**

### `setup-best-of-list`

This job creates a setup branch, copies template files, performs string replacements to customize the repository, commits the changes, creates a pull request, and synchronizes GitHub labels.

| Step | Description |
| :--- | :---------- |
| `create-update-branch` | Creates a new branch named `setup` [setup-best-of-list.yml:25-31](). |
| `actions/checkout@v7` | Checks out the `setup` branch. |
| `setup-template` | Executes a bash script to: <br> - Remove placeholder files and directories (e.g., `history`, `config`, `projects.yaml`, `template/`). <br> - Create `config/` directory. <br> - Copy `footer.md`, `header.md`, `projects.yaml`, and `CONTRIBUTING.md` from `template/` to their final locations. <br> - Replace placeholder repository names (`best-of-lists/best-of-template`) with the current repository name in `config/footer.md`, `config/header.md`, and `CONTRIBUTING.md` [setup-best-of-list.yml:37-55](). |
| `push-update` | Commits the setup changes to the `setup` branch [setup-best-of-list.yml:56-64](). |
| `create-pull-request` | Creates a pull request from the `setup` branch to `main` [setup-best-of-list.yml:65-76](). |
| `sync-labels` | Uses `micnncim/action-label-syncer@v1` to synchronize GitHub labels based on `.github/labels.yml` [setup-best-of-list.yml:77-85](). |

```mermaid
graph TD
    A[Manual Dispatch (workflow_dispatch)] --> B{setup-best-of-list job};
    B --> C[Create setup branch];
    C --> D[Checkout setup branch];
    D --> E[Setup template files and replace placeholders];
    E --> F[Commit and push setup changes];
    F --> G[Create Pull Request];
    G --> H[Synchronize GitHub labels];
```
**Diagram: `setup-best-of-list.yml` Workflow**
Sources: [.github/workflows/setup-best-of-list.yml:1-86]()

## `publish-mcp.yml`

The `publish-mcp.yml` workflow is not provided in the given file contents. Therefore, its details cannot be described here.

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/discover_candidates.py](scripts/discover_candidates.py)
- [tests/test_build_site.py](tests/test_build_site.py)
- [tests/test_discover.py](tests/test_discover.py)
- [tests/test_graveyard.py](tests/test_graveyard.py)
- [tests/test_radar.py](tests/test_radar.py)
- [tests/test_render_graveyard.py](tests/test_render_graveyard.py)

</details>



This page details the structure and purpose of the test suite located in the `tests/` directory. The tests ensure the integrity and correctness of various components of the `best-of-Agent-Harnesses` codebase, including data validation, content rendering, server functionality, and the static site build process.

## Test Suite Layout and Purpose

The `tests/` directory contains several Python files, each guarding a specific aspect of the codebase. These tests are crucial for maintaining the quality and reliability of the generated catalog and the associated services.

```mermaid
graph TD
    subgraph "Test Suite (tests/)"
        A[test_attributes.py] --> B{Attributes Validation}
        C[test_graveyard.py] --> D{Graveyard Logic}
        E[test_render_graveyard.py] --> F{Graveyard Rendering}
        G[test_radar.py] --> H{Radar Entries}
        I[test_queue.py] --> J{Curation Queue}
        K[test_integrity.py] --> L{Integrity Flags}
        M[test_mcp_server.py] --> N{MCP Server Functionality}
        O[test_mcp_pin.py] --> P{MCP Version Pinning}
        Q[test_build_site.py] --> R{Static Site Build}
        S[test_discover.py] --> T{Candidate Discovery}
    end

    subgraph "Core Components"
        B --> "attributes/"
        D --> "generate.py:is_graveyard()"
        F --> "generate.py:generate_readme()"
        F --> "generate.py:generate_harnesses_json()"
        H --> "generate.py:radar_entries()"
        J --> "curation-queue.json"
        L --> "generate.py:INTEGRITY_FLAGGED"
        N --> "mcp/server.py"
        P --> "mcp/pyproject.toml"
        R --> "scripts/build_site.py"
        T --> "scripts/discover_candidates.py"
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
    style Q fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Test Suite Overview**

Sources: [tests/test_discover.py:1-167](), [tests/test_build_site.py:1-36](), [tests/test_graveyard.py:1-20](), [tests/test_render_graveyard.py:1-39](), [tests/test_radar.py:1-32]()

### Attributes Validation

Tests related to attributes validation ensure that the data associated with each project, particularly the deep-dive attributes, adheres to the defined schema and expected values. This includes checking rating vocabularies, evidence rules, and the overall structure of the `attributes/` files.

### Graveyard Rendering

The `test_graveyard.py` and `test_render_graveyard.py` modules specifically guard the logic and rendering of graveyarded projects.

*   `test_graveyard.py` verifies the core logic of identifying graveyarded projects.
    *   `test_is_graveyard_respects_allowlist()`: Checks that projects explicitly allowed to be kept despite being archived are not marked as graveyarded [tests/test_graveyard.py:2-7]().
    *   `test_ordered_excludes_graveyard()`: Ensures that the `ordered_projects()` function correctly excludes graveyarded projects [tests/test_graveyard.py:8-10]().
    *   `test_graveyard_projects_are_archived_or_flagged()`: Confirms that all projects identified as graveyarded are either in the `ARCHIVED` list or `INTEGRITY_FLAGGED` [tests/test_graveyard.py:11-18]().
    *   `test_integrity_flagged_repo_is_graveyarded_with_reason()`: Verifies that integrity-flagged repositories are correctly marked as graveyarded and that a public reason is available [tests/test_graveyard.py:19-20]().
*   `test_render_graveyard.py` focuses on how graveyarded projects are presented in the generated output.
    *   `test_readme_has_graveyard_section_and_excludes_from_main()`: Checks that the `README.md` includes a dedicated "Graveyard" section and that graveyarded projects do not appear in the main project list [tests/test_render_graveyard.py:6-11]().
    *   `test_live_projects_excludes_all_graveyard_ids()`: Ensures that the `live_projects()` function, which provides projects for active display, completely excludes all graveyarded IDs [tests/test_render_graveyard.py:14-26]().
    *   `test_graveyard_count_matches_archived_reconciliation()`: Verifies that the reported count of graveyarded projects matches the sum of archived and integrity-flagged projects [tests/test_render_graveyard.py:29-33]().
    *   `test_harnesses_json_projects_and_graveyard_are_disjoint()`: Confirms that the `harnesses.json` output correctly separates active projects from graveyarded ones, ensuring no overlap [tests/test_render_graveyard.py:36-39]().

Sources: [tests/test_graveyard.py:1-20](), [tests/test_render_graveyard.py:1-39]()

### Radar

The `test_radar.py` module ensures the correct behavior of the "On the Radar" section, which lists promising projects not yet fully integrated into the main catalog.

*   `test_radar_never_shows_listed_projects()`: Verifies that projects already listed in the main catalog do not appear in the radar entries [tests/test_radar.py:8-10]().
*   `test_radar_hydrates_stars_and_desc_from_queue()`: Checks that radar entries correctly pull star counts and descriptions from the `curation-queue.json` if available [tests/test_radar.py:13-23]().
*   `test_radar_pin_metadata_fallback_when_not_in_queue()`: Ensures that if a radar entry is not found in the `curation-queue.json`, it falls back to its own provided metadata (stars, description, `via` field) [tests/test_radar.py:26-32]().

Sources: [tests/test_radar.py:1-32]()

### Curation Queue

Tests related to the curation queue (`curation-queue.json`) ensure that candidate projects are correctly discovered, filtered, and stored. The `test_discover.py` module plays a key role here.

*   `test_find_filters_known_understarred_and_archived()`: This test uses a mocked GitHub search (`_fake_search` [tests/test_discover.py:4-36]()) to verify that the `discover_candidates.find()` function correctly filters out projects that are already known, have too few stars, or are archived [tests/test_discover.py:40-54]().
*   `test_find_deduplicates_across_queries()`: Ensures that `discover_candidates.find()` handles duplicate entries found across multiple search queries, returning each unique candidate only once [tests/test_discover.py:57-75]().
*   `test_find_survives_one_failed_query()`: Verifies that `discover_candidates.find()` can gracefully handle transient failures (e.g., rate limits) for individual search queries without crashing or losing results from other successful queries [tests/test_discover.py:78-105]().
*   `test_issue_submissions_resolve_open_add_project_issues()`: This test uses a mocked GitHub API (`_fake_api_factory` [tests/test_discover.py:108-116]()) to check that `discover_candidates.issue_submissions()` correctly parses "Add project" issues, extracts repository URLs, and resolves them into candidate entries, while filtering out invalid or already listed submissions [tests/test_discover.py:119-158]().
*   `test_issue_submissions_survive_listing_failure()`: Confirms that `discover_candidates.issue_submissions()` does not crash if the GitHub API call to list issues fails [tests/test_discover.py:161-167]().

```mermaid
graph TD
    subgraph "Candidate Discovery (scripts/discover_candidates.py)"
        A[discover_candidates.find()] --> B{GitHub Search API (_search)}
        A --> C{Filter: Known Projects}
        A --> D{Filter: Archived Projects}
        A --> E{Filter: Min Stars}
        A --> F{Deduplicate Results}
        G[discover_candidates.issue_submissions()] --> H{GitHub Issues API (_api)}
        G --> I{Parse "Add project" Issues}
        G --> J{Resolve Repo Details (_api)}
        G --> K{Filter: Known/Archived/Invalid}
        L[main()] --> A
        L --> G
        L --> M[curation-queue.json]
    end

    subgraph "Test Modules"
        TA[test_discover.py:test_find_filters_known_understarred_and_archived] --> A
        TB[test_discover.py:test_find_deduplicates_across_queries] --> A
        TC[test_discover.py:test_find_survives_one_failed_query] --> A
        TD[test_discover.py:test_issue_submissions_resolve_open_add_project_issues] --> G
        TE[test_discover.py:test_issue_submissions_survive_listing_failure] --> G
    end

    B -- "Mocked by _fake_search" --> TA
    B -- "Mocked by fake_search" --> TB
    B -- "Mocked by flaky_search" --> TC
    H -- "Mocked by _fake_api_factory" --> TD
    H -- "Mocked by boom" --> TE

    style A fill:#e0f7fa,stroke:#00796b,stroke-width:2px
    style G fill:#e0f7fa,stroke:#00796b,stroke-width:2px
    style L fill:#e0f7fa,stroke:#00796b,stroke-width:2px
    style M fill:#fff3e0,stroke:#ff9800,stroke-width:2px
```
**Diagram: Candidate Discovery and Testing**

Sources: [scripts/discover_candidates.py:1-173](), [tests/test_discover.py:1-167]()

### Integrity

Tests for integrity flags ensure that projects marked with integrity issues are correctly handled, typically by being moved to the graveyard. This is covered by `test_graveyard.py:test_integrity_flagged_repo_is_graveyarded_with_reason()` [tests/test_graveyard.py:19-20]().

### MCP Server and Pin

These tests validate the functionality of the MCP (Multi-Agent Communication Protocol) server and its version pinning mechanism.

*   `test_mcp_server.py`: Guards the core logic of `mcp/server.py`, ensuring that tools like `recommend`, `pick_harness`, `compare`, and `search_harnesses` function as expected.
*   `test_mcp_pin.py`: Verifies that the `mcp/pyproject.toml` correctly pins the version of the MCP server, preventing unexpected breaking changes for consumers.

### Static Site Build

The `test_build_site.py` module performs an end-to-end test of the static site generation process, ensuring that `scripts/build_site.py` produces a correct and complete website.

*   `test_full_build_succeeds()`: Verifies that a complete site build runs without errors and produces essential files like `index.html` and `sitemap.xml` [tests/test_build_site.py:24-28](). It also checks that the number of projects rendered matches the expected count from `generate.py` [tests/test_build_site.py:27]().
*   `test_graveyard_projects_have_no_pages_and_no_links()`: This critical test ensures that graveyarded projects do not have individual detail pages generated and are not linked from the main `index.html` or category pages. This prevents issues like the 2026-07-03 Pages outage where graveyarded projects could crash the site [tests/test_build_site.py:31-36]().

Sources: [tests/test_build_site.py:1-36]()

---

# Page: Contributing and Repo Conventions

# Contributing and Repo Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/git-author.mdc](.cursor/rules/git-author.mdc)
- [.github/ISSUE_TEMPLATE/01_suggest-project.yml](.github/ISSUE_TEMPLATE/01_suggest-project.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CITATION.cff](CITATION.cff)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [config/footer.md](config/footer.md)
- [tests/test_build_site.py](tests/test_build_site.py)
- [tests/test_radar.py](tests/test_radar.py)

</details>



This page details the guidelines and conventions for contributing to the `best-of-Agent-Harnesses` repository. It covers the `CONTRIBUTING.md` file, issue and pull request templates, specific rules for AI coding agents (`CLAUDE.md`), the commit identity policy, the `CITATION.cff` file for academic citation, and the `template/` directory for scaffolding. Adhering to these conventions ensures consistency, maintainability, and proper attribution within the project.

## Contribution Guidelines (`CONTRIBUTING.md`)

The `CONTRIBUTING.md` file [CONTRIBUTING.md:1-81]() outlines the primary methods for contributing to the project: suggesting a project via an issue or adding a project directly through a pull request. A crucial rule is that several key files, including `README.md`, `projects.yaml`, `TAGS.md`, `harnesses.json`, `harnesses.jsonld`, and `llms.txt`, are generated by `scripts/generate.py` [CONTRIBUTING.md:4-5](). Direct edits to these files will be overwritten by the next regeneration. All data changes must be made in `scripts/generate.py` [CONTRIBUTING.md:5]().

### Suggesting a Project

The fastest way to contribute is by opening a new issue with the title `Add project: <name>` [CONTRIBUTING.md:9](). The issue template [01_suggest-project.yml:1-80]() guides contributors to provide:
*   The repository URL [01_suggest-project.yml:15-17]().
*   A one-sentence description of the **harness** [01_suggest-project.yml:38-41]().
*   The proposed category from the predefined list [01_suggest-project.yml:20-34]().

The maintainer will then port the suggestion into `generate.py` [CONTRIBUTING.md:15]().

### Adding a Project via Pull Request

For direct contributions, developers must edit `scripts/generate.py` in three specific sections [CONTRIBUTING.md:19-20]():

1.  **`PROJECTS`**: Add a `Project(...)` entry to the appropriate category list [CONTRIBUTING.md:21-22](). The description must bold the word "harness" and specify its complexity tier (e.g., `super simple`, `mostly simple`, `slightly complex`, `complex`) [CONTRIBUTING.md:29-30](). License markers (`✅`, `⚠️ <license>`, `❓`) are also specified [CONTRIBUTING.md:31]().
2.  **`META`**: Add the GitHub ID, current star count, and a "show me it in action" link [CONTRIBUTING.md:34-35](). Star counts are automatically refreshed weekly, so an approximate value is sufficient [CONTRIBUTING.md:39]().
3.  **`AXES`**: Score the project against the two behavior axes, using `n/a` if the project doesn't own the agent loop [CONTRIBUTING.md:42-43]().

After modifying `scripts/generate.py`, contributors must run `python3 scripts/generate.py` and `python3 -m pytest tests/ -q` [CONTRIBUTING.md:49-51]() and commit both the `generate.py` changes and the regenerated output files [CONTRIBUTING.md:53]().

### Curation Bar

Projects are evaluated against a "curation bar" [CONTRIBUTING.md:56]():
*   No personal repos with low stars or commits [CONTRIBUTING.md:58]().
*   No archived/abandoned projects; these are moved to the [Graveyard](https://github.com/RyanAlberts/best-of-Agent-Harnesses#%EF%B8%8F-graveyard) [CONTRIBUTING.md:59]().
*   Official versions are preferred over community forks [CONTRIBUTING.md:61]().
*   The scope is limited to harnesses, orchestration frameworks, and harness techniques, excluding model wrappers or prompt collections [CONTRIBUTING.md:62]().

Promising projects that don't meet the bar are pinned to the "On the radar" section [CONTRIBUTING.md:64-65]().

### Pull Request Template

The `PULL_REQUEST_TEMPLATE.md` [PULL_REQUEST_TEMPLATE.md:1-52]() reinforces the `generate.py` rule and provides a structured intake form for new projects, including a quality self-check [PULL_REQUEST_TEMPLATE.md:36-44]().

Sources:
*   [CONTRIBUTING.md:1-81]()
*   [.github/PULL_REQUEST_TEMPLATE.md:1-51]()
*   [.github/ISSUE_TEMPLATE/01_suggest-project.yml:1-79]()

## AI Agent Rules (`CLAUDE.md`)

The `CLAUDE.md` file [CLAUDE.md:1-67]() provides specific instructions for AI coding agents interacting with the repository, particularly concerning commit identity and branching strategy.

### Commit Identity Policy

All commits must be authored with a specific name and email to ensure proper attribution to `Ryan Alexander Alberts` and to count towards the [@RyanAlberts](https://github.com/RyanAlberts) GitHub contribution graph [CLAUDE.md:5-8](). The required email is `25306145+RyanAlberts@users.noreply.github.com`, which is GitHub's noreply address [CLAUDE.md:8](). Personal email addresses are strictly forbidden [CLAUDE.md:8]().

To enforce this, agents are instructed to override `git config` settings per-commit if necessary, using the `TZ='America/Chicago'` environment variable to ensure correct timezone for contribution graph bucketing [CLAUDE.md:15-20]().

```mermaid
graph TD
    A["AI Agent (e.g., Claude)"] --> B{{"git commit"}};
    B -- "Set user.email" --> C["25306145+RyanAlberts@users.noreply.github.com"];
    B -- "Set user.name" --> D["Ryan Alexander Alberts"];
    B -- "Set TZ" --> E["'America/Chicago'"];
    C --> F["GitHub Contribution Graph"];
    D --> F;
    E --> F;
    F -- "Credits" --> G["@RyanAlberts"];
```
**Diagram: Commit Identity Enforcement for AI Agents**

### Branching and Pushing

Agents are instructed to land changes on `main` by default without review ceremony [CLAUDE.md:28](). If working on a `claude/*` branch, `main` should be fast-forwarded to it and pushed [CLAUDE.md:28](). If branch protection prevents direct pushes, a PR should be opened and immediately self-merged via the GitHub API [CLAUDE.md:29-30](). Separate feature branches or reviews are only used if explicitly requested [CLAUDE.md:30-31]().

### Verifying Contribution Credit

After every push, agents must verify that new commits credit [@RyanAlberts](https://github.com/RyanAlberts) [CLAUDE.md:32](). This involves calling `mcp__github__get_commit` or `list_commits` and asserting that `author.login == "RyanAlberts"` and `commit.author.email` ends with `@users.noreply.github.com` [CLAUDE.md:35-37](). If `author.login` is `null`, it indicates an unverified email, and the agent must report this and offer to amend the commit [CLAUDE.md:39-41]().

```mermaid
graph TD
    A["AI Agent"] --> B["Push Commit to GitHub"];
    B --> C{"Verify Contribution Credit"};
    C -- "Call mcp__github__get_commit" --> D["GitHub API"];
    D --> E["Commit Details (author.login, commit.author.email)"];
    E -- "author.login == 'RyanAlberts'?" --> F{{"Check Author Login"}};
    F -- "No" --> G["Report Error: author.login is null"];
    F -- "Yes" --> H{{"Check Author Email"}};
    H -- "commit.author.email ends with '@users.noreply.github.com'?" --> I["Report Error: Policy Violation"];
    H -- "Yes" --> J["Contribution Verified"];
    G -- "Offer to amend" --> K["Amend Commit"];
    K --> B;
```
**Diagram: Contribution Verification Workflow**

### Generated Files and Style Conventions

`CLAUDE.md` also reiterates that `projects.yaml`, `README.md`, and `config/header.md` are generated by `scripts/generate.py` [CLAUDE.md:46-47](), and direct edits to these files are forbidden. Agents are instructed to edit the Python data structures in `scripts/generate.py` and then run the script [CLAUDE.md:47-51]().

Style conventions for entries include:
*   **Description**: One sentence naming and bolding the **harness**, contrasting it with the UI shell [CLAUDE.md:56-57]().
*   **OSS marker**: `✅` for standard OSS, `⚠️ <license>` for source-available/restricted, `❓` for missing/unclear license [CLAUDE.md:58-59]().
*   **Simplicity ↔ capability**: A short parenthetical positioning the project on this axis [CLAUDE.md:60-61]().
*   Categories are fixed in `CATEGORIES` and should not be invented without discussion [CLAUDE.md:62]().

Sources:
*   [CLAUDE.md:1-67]()
*   [.cursor/rules/git-author.mdc:1-18]()

## Academic Citation (`CITATION.cff`)

The `CITATION.cff` file [CITATION.cff:1-25]() provides metadata for citing the "Best of Agent Harnesses and Harness Techniques" project in academic work, blog posts, or derivative rankings. It specifies the `cff-version`, `title`, a `message` encouraging citation, `type` as `dataset`, and `authors` with `Ryan Alexander Alberts` as the primary author [CITATION.cff:1-8]().

It also includes `repository-code` and `url` pointing to the GitHub repository [CITATION.cff:9-10](), an `abstract` describing the project's scope and classification [CITATION.cff:11-16](), `keywords` for discoverability [CITATION.cff:17-23](), and the `license` as `CC-BY-SA-4.0` [CITATION.cff:25]().

Sources:
*   [CITATION.cff:1-25]()

## Template and Scaffold Directory

While there isn't a dedicated `template/` or `scaffold/` directory explicitly mentioned for new project creation, the `scripts/generate.py` file effectively serves as the template for adding new project data. New projects are added by creating `Project(...)` instances within the `PROJECTS` dictionary in `scripts/generate.py` [CONTRIBUTING.md:21-22]().

The structure of a `Project` entry, including its description, tier, and labels, along with the `META` and `AXES` entries, forms a de facto template for how new projects are defined and integrated into the catalog.

```python
# Example from CONTRIBUTING.md
Project("AgentBox", "madarco/agentbox",
        "Runs multiple coding agents in parallel, each in its own sandboxed VM ... The **harness** contribution is the VM-per-agent isolation layer; whichever agent runs inside owns the loop.",
        "slightly complex (VM-per-agent sandbox, parallel fan-out)", labels=["javascript"]),
```
[CONTRIBUTING.md:23-26]()

This approach ensures that all project data conforms to the expected schema and is correctly processed by the generation pipeline.

Sources:
*   [CONTRIBUTING.md:21-26]()
*   [tests/test_build_site.py:1-37]()
*   [tests/test_radar.py:1-32]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [attributes/RUBRIC.md](attributes/RUBRIC.md)
- [llms.txt](llms.txt)
- [scripts/generate.py](scripts/generate.py)

</details>



This page defines key terms used throughout the `best-of-Agent-Harnesses` repository and its generated artifacts. It aims to provide a clear understanding of the project's domain-specific language, linking concepts to their implementation in the codebase.

## Core Concepts

### Harness
An "agent harness" is the runtime environment that transforms a stateless AI model into an acting agent. It encompasses everything around the model's core loop, including tool management, approval mechanisms, context presentation, and failure recovery. The harness dictates what the model's thinking is allowed to interact with in the external world [README.md:26-30]().

### ACI (Agent-Computer Interface)
The Agent-Computer Interface refers to how tools and feedback are presented to an AI agent. Research, particularly the SWE-agent paper, has shown that the design of the ACI significantly impacts what a model can achieve, often more so than model upgrades themselves [README.md:30-30](). This highlights the importance of harness quality.

### Progressive Disclosure
This refers to a design principle where context, tools, or instructions are revealed to an agent in layers, starting with an index and providing details on demand. The goal is to control token usage and improve agent focus by presenting a "map, not encyclopedia" [scripts/generate.py:120-122](). This is a category of harnesses in the catalog.

### Adoption Surface
The "adoption surface" describes the complexity and capability trade-off of a harness. It ranges from "super simple" to "complex," indicating how much effort is required to integrate and use a harness versus the power it provides [llms.txt:7-7](). This concept is visualized in the `landscape.svg` chart [README.md:42-45]().

### Autonomy Tiers
Autonomy tiers classify how much unsupervised control a harness is designed to give an agent. This is a critical axis for understanding the operational risk and required oversight for a given harness. It's visualized in the `axes-grid.svg` chart [README.md:47-49]().

### Recovery Tiers
Recovery tiers describe what happens when an agent's run fails within a harness. This axis indicates the robustness and fault tolerance of the harness, ranging from simple crash handling to sophisticated retry logic and state persistence. It's visualized in the `axes-grid.svg` chart [README.md:47-49]().

### Headless ★
A "headless" project, marked with a ★, indicates that the harness is ready for automated, non-interactive operation. This is particularly relevant for agents that need to run without human intervention or a graphical user interface [README.md:48-49]().

### Durable ✱
A "durable" project, marked with a ✱, signifies that the harness is designed to survive crashes and maintain state across runs. This implies built-in mechanisms for persistence, checkpointing, or session recovery, crucial for long-running or critical agent tasks [README.md:48-49]().

### Graveyard
The "graveyard" is a curation queue for projects that are no longer actively maintained, have been deprecated, or are otherwise unsuitable for the main catalog. Projects in the graveyard are still tracked but are not prominently featured.

### Radar
The "radar" is a curation queue for newly discovered or emerging projects that are candidates for inclusion in the main catalog. Projects on the radar are under review and may eventually be promoted to the main list after evaluation.

### Deep Dive
A "deep dive" refers to the detailed, per-project research conducted for a subset of harnesses. This research is stored in JSON files within the `attributes/` directory and follows a specific `RUBRIC.md` schema. It covers aspects like `tooling_sandboxing`, `context_memory`, `lifecycle_hooks`, `prompt_optimization`, and `build_vs_buy` [attributes/RUBRIC.md:1-37]().

### Build vs. Buy Tiers
These tiers categorize harnesses based on their adoption model, reflecting the trade-off between control and operational overhead. There are three tiers [attributes/RUBRIC.md:93-107]():
*   **Tier 1: Build (Direct API orchestration)**: Projects are SDKs or primitive sets that require users to write and own the agent loop, offering maximum control.
*   **Tier 2: Blueprint (Agent blueprints & frameworks)**: Opinionated, self-hostable runtimes or frameworks where users configure blueprints and rules rather than writing the core loop.
*   **Tier 3: Managed (Managed infrastructure)**: The execution stack runs on a vendor platform, offering the fastest time to market with the least operational ownership.

### Skill Pack
A "skill pack" is a curated bundle of instructions and scripts (skills) that a coding agent can load on demand. These packs allow agents to acquire specific capabilities or working habits without carrying all instructions constantly, preventing context bloat [llms.txt:31-31]().

### MCP (Model Context Protocol)
The Model Context Protocol (MCP) is a standard or approach for agents to discover and interact with tools and context. The repository includes an MCP server that exposes the catalog to coding agents, allowing them to `recommend` or `pick_harness` [README.md:23-24, README.md:38-39]().

### Slug
A "slug" is a URL-friendly, lowercase string derived from a project's name or heading. It's used for generating file names, directory paths, and anchor links within the static site [scripts/generate.py:103-109]().

### TAG_RULES
`TAG_RULES` is a canonical vocabulary of tags used to categorize projects. It's defined as a list of tuples, where each tuple contains a tag name and a list of regular expressions. These rules are used by the `auto_tag` function to automatically assign tags to projects based on their description, axis, and labels [scripts/generate.py:38-61]().

### AXES
The term "AXES" refers to the various dimensions along which projects are evaluated and categorized. While not a single variable in the code, it encompasses the `axis` field in the `Project` dataclass and the deep-dive attributes like `tooling_sandboxing`, `context_memory`, `lifecycle_hooks`, `prompt_optimization`, and `build_vs_buy` [scripts/generate.py:20-20, attributes/RUBRIC.md:34-37]().

### ProjectRank
`ProjectRank` is a derived metric used to order and prioritize projects within the catalog. It's calculated based on various factors, including GitHub stars and relevance to harness concerns (environment, orchestration, lifecycle, guardrails) [README.md:34-35]().

## Code Entity to Concept Mapping

The following diagram illustrates how some of the natural language concepts map to specific code entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Harness["Harness"]
        NL_ACI["ACI (Agent-Computer Interface)"]
        NL_ProgressiveDisclosure["Progressive Disclosure"]
        NL_AdoptionSurface["Adoption Surface"]
        NL_AutonomyTiers["Autonomy Tiers"]
        NL_RecoveryTiers["Recovery Tiers"]
        NL_Headless["Headless ★"]
        NL_Durable["Durable ✱"]
        NL_Graveyard["Graveyard"]
        NL_Radar["Radar"]
        NL_DeepDive["Deep Dive"]
        NL_BuildVsBuyTiers["Build vs. Buy Tiers"]
        NL_SkillPack["Skill Pack"]
        NL_MCP["MCP (Model Context Protocol)"]
        NL_Slug["Slug"]
        NL_TagRules["TAG_RULES"]
        NL_Axes["AXES"]
        NL_ProjectRank["ProjectRank"]
    end

    subgraph "Code Entity Space"
        CE_ProjectClass["scripts/generate.py::Project"]
        CE_README["README.md"]
        CE_Categories["scripts/generate.py::CATEGORIES"]
        CE_LandscapeSVG["assets/landscape.svg"]
        CE_AxesGridSVG["assets/axes-grid.svg"]
        CE_CurationQueue["curation-queue.json"]
        CE_AttributesDir["attributes/"]
        CE_RubricMD["attributes/RUBRIC.md"]
        CE_BuildVsBuyField["attributes/RUBRIC.md::build_vs_buy"]
        CE_LLMsTxt["llms.txt"]
        CE_MCPServer["mcp/server.py"]
        CE_SlugFunc["scripts/generate.py::slug()"]
        CE_TagRulesVar["scripts/generate.py::TAG_RULES"]
        CE_ProjectAxisField["scripts/generate.py::Project.axis"]
        CE_ProjectRankLogic["scripts/generate.py::(rank derivation)"]
    end

    NL_Harness --> CE_README
    NL_ACI --> CE_README
    NL_ProgressiveDisclosure --> CE_Categories
    NL_AdoptionSurface --> CE_LandscapeSVG
    NL_AutonomyTiers --> CE_AxesGridSVG
    NL_RecoveryTiers --> CE_AxesGridSVG
    NL_Headless --> CE_ProjectClass
    NL_Durable --> CE_ProjectClass
    NL_Graveyard --> CE_CurationQueue
    NL_Radar --> CE_CurationQueue
    NL_DeepDive --> CE_AttributesDir
    NL_DeepDive --> CE_RubricMD
    NL_BuildVsBuyTiers --> CE_BuildVsBuyField
    NL_SkillPack --> CE_LLMsTxt
    NL_MCP --> CE_MCPServer
    NL_Slug --> CE_SlugFunc
    NL_TagRules --> CE_TagRulesVar
    NL_Axes --> CE_ProjectAxisField
    NL_Axes --> CE_RubricMD
    NL_ProjectRank --> CE_ProjectRankLogic
```
Sources: [README.md:26-30](), [README.md:30-30](), [scripts/generate.py:120-122](), [llms.txt:7-7](), [README.md:42-45](), [README.md:47-49](), [README.md:48-49](), [attributes/RUBRIC.md:1-37](), [attributes/RUBRIC.md:93-107](), [llms.txt:31-31](), [README.md:23-24](), [README.md:38-39](), [scripts/generate.py:103-109](), [scripts/generate.py:38-61](), [scripts/generate.py:20-20](), [attributes/RUBRIC.md:34-37](), [README.md:34-35]()

## Detailed Term Explanations

### Project Dataclass
The `Project` dataclass [scripts/generate.py:15-25]() is the core data structure representing each agent harness in the catalog. It holds essential information such as `name`, `github_id`, `description`, `axis`, `oss` status, `labels`, `link_name`, and `extra_tags`. The `display_name` and `tags` properties are derived from these fields.

### TAG_RULES Implementation
The `TAG_RULES` variable [scripts/generate.py:38-61]() is a list of tuples, each defining a tag and the regular expressions used to identify it within a project's description and axis. The `auto_tag` function [scripts/generate.py:70-92]() iterates through these rules, applying them to a `Project` object to automatically generate a list of relevant tags. This ensures consistent categorization across the catalog.

### Slug Generation
The `slug` function [scripts/generate.py:103-109]() takes a string (typically a project name or heading) and converts it into a clean, lowercase, hyphen-separated string suitable for use in URLs and file names. This is crucial for maintaining consistent naming conventions across the generated static site and data files.

### Deep Dive Attributes Schema
The `attributes/RUBRIC.md` file [attributes/RUBRIC.md:1-114]() defines the schema for the deep-dive JSON files. Each file, named after a project's slug (e.g., `attributes/openclaw.json`), contains detailed ratings for specific axes: `tooling_sandboxing`, `context_memory`, `lifecycle_hooks`, `prompt_optimization`, and `build_vs_buy`. Each rating includes a `rating` value, a `detail` explanation, and an `evidence` URL. The `generate.py` script validates these files against the rubric during the build process.

#### Deep Dive Axes Rating Vocabularies
*   **`tooling_sandboxing`**: `strong | basic | none | unknown` [attributes/RUBRIC.md:34-56]()
*   **`context_memory`**: `strong | basic | none | unknown` [attributes/RUBRIC.md:59-67]()
*   **`lifecycle_hooks`**: `full | partial | none | unknown` [attributes/RUBRIC.md:69-82]()
*   **`prompt_optimization`**: `native | configurable | none | unknown` [attributes/RUBRIC.md:84-91]()
*   **`build_vs_buy`**: `tier: 1, label: build | tier: 2, label: blueprint | tier: 3, label: managed` [attributes/RUBRIC.md:93-107]()

### MCP Server Tools
The MCP server, implemented in `mcp/server.py`, exposes several tools for agents to interact with the catalog. These include `recommend`, `pick_harness`, `pick_infrastructure`, `compare`, `search_harnesses`, and `get_harness`. These tools allow agents to programmatically query and select harnesses based on their needs.

## Data Flow for Deep Dive Attributes

The following diagram illustrates the data flow for deep-dive attributes, from their definition in `RUBRIC.md` to their integration into `harnesses.json` and consumption by the MCP server.

```mermaid
graph TD
    A[attributes/RUBRIC.md] --> B{Schema Definition & Validation Rules}
    B --> C[attributes/<slug>.json files]
    C -- "Validated by" --> D[scripts/generate.py]
    D -- "Merges into" --> E[harnesses.json]
    E -- "Consumed by" --> F[mcp/server.py (MCP Server)]
    F -- "Exposes via tools" --> G[Agent Clients (e.g., recommend, pick_harness)]

    subgraph "Deep Dive Attributes"
        C -- "Example: tooling_sandboxing" --> C1[{"rating": "strong", "detail": "...", "evidence": "..."}]
        C -- "Example: build_vs_buy" --> C2[{"tier": 2, "label": "blueprint", "detail": "...", "evidence": "..."}]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#afa,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#afa,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [attributes/RUBRIC.md:1-114](), [scripts/generate.py:1-2582](), [mcp/server.py:1-657]() (conceptual, as specific lines for MCP server tools are not provided in the snippet, but the file is cited as the server implementation).