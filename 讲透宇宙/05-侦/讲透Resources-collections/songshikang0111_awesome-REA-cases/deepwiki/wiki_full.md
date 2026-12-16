# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



awesome-REA-cases is a bilingual curated registry containing over 2,000 AI-assisted reverse-engineering (REA) cases and general AI-driven reverse-engineering projects [README.md:3-11] [README.zh-CN.md:3-11]. The repository tracks public developments across game preservation, hardware interoperability, application reconstruction, and algorithm recovery [INDEX.md:9] [INDEX.en.md:9]. It integrates automated tracking routines operating six times daily to curate, screen, and deduplicate entries into structured Markdown outputs [INDEX.md:7] [INDEX.en.md:7].

Sources: `README.md:3-11`, `README.zh-CN.md:3-11`, `INDEX.md:7-9`, `INDEX.en.md:7-9`

---

## Repository Topology

The repository is structured around a centralized dataset (`data/cases.json`) that drives the generation of bilingual Markdown files, category indexes, and growth charts via build automation scripts (`scripts/build.py`). 

Title: Topology and Build Pipeline Architecture
```mermaid
graph TD
    NLSpace["NaturalLanguageSpace: README / INDEX"] -->|RendersFrom| BuildScript["scripts/build.py"]
    BuildScript -->|Consumes| JsonData["data/cases.json"]
    BuildScript -->|Generates| MdCases["cases/*.md and cases/en/*.md"]
    BuildScript -->|Generates| MdCategories["categories/*.md and categories/en/*.md"]
    BuildScript -->|Generates| GrowthAssets["assets/case-growth.en.svg and assets/case-growth.zh.svg"]
```
Sources: `README.md:1-22`, `README.zh-CN.md:1-21`, `INDEX.md:1-22`

---

## Repository Layout and Navigation

The repository maintains strict symmetry between English and Chinese entry points, utilizing `README.md` and `INDEX.md` as primary navigation hubs [README.md:5] [README.zh-CN.md:5] [INDEX.md:3] [INDEX.en.md:3]. Category indexes (`categories/` and `categories/en/`) partition entries into specialized domains while linking directly to individual bilingual markdown documents located under `cases/` and `cases/en/` [INDEX.md:17-20] [INDEX.en.md:19-22].

Title: Bilingual Mirroring and Entry Navigation
```mermaid
graph LR
    ZhIndex["INDEX.md"] --> ZhCategories["categories/games.md"]
    EnIndex["INDEX.en.md"] --> EnCategories["categories/en/games.md"]
    ZhCategories --> ZhCases["cases/<id>.md"]
    EnCategories --> EnCases["cases/en/<id>.md"]
```

For complete details on relative-path rules, bilingual mirroring conventions, and link topologies, see [Repository Layout and Navigation](#1.1) [INDEX.md:17-23] [INDEX.en.md:17-26].

Sources: `README.md:5`, `README.zh-CN.md:5`, `INDEX.md:3-23`, `INDEX.en.md:3-26`

---

## Curation Policy and Verification Statuses

Entries within the registry are classified using a rigorous tag taxonomy separating tooling mechanisms (`REA`, `other-ai`, `unknown`) from verification stages (`case`, `unverified`, `in-progress`, `analysis-test`, `related-project`) [INDEX.md:23] [INDEX.en.md:25]. Epistemic boundaries are enforced to separate author claims from independently verified outcomes, relying on explicit evidence cutoffs and de-duplication rules defined in repository governance documents [README.md:13-19] [README.zh-CN.md:61-67].

For full taxonomy definitions, evidence requirements, and de-duplication guidelines, see [Curation Policy and Verification Statuses](#1.2) [INDEX.md:23-24] [INDEX.en.md:25-26].

Sources: `README.md:13-19`, `README.zh-CN.md:61-67`, `INDEX.md:23-24`, `INDEX.en.md:25-26`

---

## Update Cadence, Growth Tracking, and Licensing

The registry updates six times daily, recording cumulative case growth through automated scripts that output vector visualizations (`assets/case-growth.en.svg` and `assets/case-growth.zh.svg`) [README.md:13-21] [README.zh-CN.md:13-21]. Original structural organization and code scripts are made available under the MIT License, while linked external materials remain under their respective copyrights [README.zh-CN.md:71-74].

Sources: `README.md:13-21`, `README.zh-CN.md:13-21`, `README.zh-CN.md:69-74`

---

# Page: Repository Layout and Navigation

# Repository Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



## Purpose and Scope

This page details the repository topology and routing architecture of `awesome-REA-cases`. It outlines how the entry points (`README.md`, `README.zh-CN.md`), main indexes (`INDEX.md`, `INDEX.en.md`), category directories (`categories/`, `categories/en/`), and case study corpora (`cases/`, `cases/en/`) interlink. Additionally, it specifies the bilingual mirroring conventions and relative-path resolution rules required to maintain build integrity across localized documentation trees.

Sources: `README.md:1-57`, `README.zh-CN.md:1-74`, `INDEX.md:1-25`, `INDEX.en.md:1-24`

---

## Root Navigation and Index Topology

The repository implements a dual-root navigation system supporting both English and Simplified Chinese users. The navigation flow links top-level landing pages to comprehensive catalog indexes, which in turn point to domain-specific category shards and individual markdown case studies.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["English Landing (README.md)"]
        B["Chinese Landing (README.zh-CN.md)"]
        C["English Index (INDEX.en.md)"]
        D["Chinese Index (INDEX.md)"]
    end

    subgraph "Code Entity Space"
        E["Categories Shard (categories/en/*.md)"]
        F["Categories Shard (categories/*.md)"]
        G["Case Corpus (cases/en/*.md)"]
        H["Case Corpus (cases/*.md)"]
    end

    A -->|"Links to"| C
    B -->|"Links to"| D
    C -->|"Routes to"| E
    D -->|"Routes to"| F
    E -->|"References"| G
    F -->|"References"| H

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Repository Navigation Flow bridging natural language entry points to structured category and case entities.*

Sources: `README.md:15-16`, `README.zh-CN.md:15-16`, `INDEX.md:3-3`, `INDEX.en.md:3-3`

---

## Bilingual Mirroring Conventions

To support seamless localization without breaking deep links, the repository enforces a strict mirroring convention across all generated Markdown files. English assets reside either in root files or within dedicated `en/` subdirectories, while Simplified Chinese assets occupy primary top-level subdirectories.

| Content Type | Simplified Chinese Path | English Mirrored Path | Mirroring Rule |
| :--- | :--- | :--- | :--- |
| Landing Page | `README.zh-CN.md` | `README.md` | Root-level pairing |
| Global Index | `INDEX.md` | `INDEX.en.md` | Root-level pairing |
| Category Shard | `categories/<domain>.md` | `categories/en/<domain>.md` | Subdirectory nesting (`en/`) |
| Case Study | `cases/<id>.md` | `cases/en/<id>.md` | Subdirectory nesting (`en/`) |

```mermaid
graph TD
    subgraph "Bilingual Mirroring Architecture"
        Root["Root Directory"]
        Root --> R1["README.md"]
        Root --> R2["README.zh-CN.md"]
        Root --> I1["INDEX.md"]
        Root --> I2["INDEX.en.md"]
        Root --> Cat["categories/"]
        Root --> Cas["cases/"]

        Cat --> C1["games.md"]
        Cat --> C2["en/games.md"]

        Cas --> Ca1["<id>.md"]
        Cas --> Ca2["en/<id>.md"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Bilingual File Mirroring Architecture illustrating structural symmetry between localized assets.*

Sources: `README.md:5-5`, `README.zh-CN.md:5-5`, `INDEX.md:17-20`, `INDEX.en.md:19-22`

---

## Relative-Path Rules and Link Resolution

Because documentation files exist at varying depths within the directory tree, relative paths must adjust based on file location to prevent broken references during static site generation or raw GitHub rendering:

1. **Root Documents (`README.md`, `INDEX.md`)**:
   - Reference categories using direct paths: `categories/games.md` or `categories/en/games.md`. [INDEX.md:17-20]
   - Reference cases using direct paths: `cases/<id>.md` or `cases/en/<id>.md`. [INDEX.md:29-60]

2. **Category Documents (`categories/*.md`, `categories/en/*.md`)**:
   - Must step up one directory level (`../`) to reference root indexes or cross-category links.
   - Case links point outward to `../cases/<id>.md` or `../cases/en/<id>.md`.

3. **Case Documents (`cases/*.md`, `cases/en/*.md`)**:
   - Cross-language footer links bridge `cases/<id>.md` directly to `cases/en/<id>.md` (and vice versa) using sibling references.

Sources: `INDEX.md:17-60`, `INDEX.en.md:19-44`

---

# Page: Curation Policy and Verification Statuses

# Curation Policy and Verification Statuses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [categories/apps.md](categories/apps.md)
- [categories/en/apps.md](categories/en/apps.md)

</details>



## Purpose and Scope

This document specifies the curation policy, tag taxonomy, evidence cutoffs, de-duplication rules, and epistemic boundaries enforced within the `awesome-REA-cases` repository. The registry tracks over 2,000 public AI-assisted reverse-engineering cases and projects across four primary domain verticals. 

The curation framework separates unverified social media announcements, speculative design ideas, and raw analysis tests from fully reproduced engineering outcomes. This is managed via structured metadata in `data/cases.json` and validated through `scripts/build.py` [INDEX.md:23-24](), [INDEX.en.md:25-26]().

Sources: `[INDEX.md:1-24]`, `[INDEX.en.md:1-26]`

---

## Tag Taxonomy

Entries are categorized using a dual-axis taxonomy comprising **Tool/Engine Classifications** and **Verification/Lifecycle Statuses**. These tags are rendered into bilingual category indexes (`categories/*.md`, `categories/en/*.md`) and individual case records (`cases/*.md`, `cases/en/*.md`) [INDEX.md:23-24](), [INDEX.en.md:25-26]().

### Tool Classification Taxonomy

| Tag Identifier | Natural Language Display (zh) | Natural Language Display (en) | Definition & Criteria |
| :--- | :--- | :--- | :--- |
| `rea` | `REA` | `REA` | Explicit utilization of the **Reverse Engineer Anything** CLI/MCP architecture bridging coding agents with local reverse-engineering tools [INDEX.md:11](), [INDEX.en.md:11](). |
| `other-ai` | `other-ai` / `其他 AI 逆向` | `Other AI-assisted work` | Utilization of general-purpose LLMs, proprietary agent frameworks (e.g., Claude Code, Gemini, Fable), or alternative binary security harnesses [INDEX.md:11](), [INDEX.en.md:11](). |
| `unknown` | `未确认使用 REA` | `REA use unconfirmed` | Projects or ideas where REA tool invocation is hypothesized, discussed conceptually, or attributed via secondary reports without concrete proof [INDEX.md:23](), [INDEX.en.md:25](). |

### Verification and Lifecycle Status Taxonomy

| Status Tag | Natural Language Display (zh) | Natural Language Display (en) | Epistemic Boundary |
| :--- | :--- | :--- | :--- |
| `case` | `已完成` / `案例` | `Case` | Reproducible engineering milestone with tangible source code, diffs, or verifiable runtime artifacts. |
| `unverified` | `待验证` | `Needs verification` | Social media announcements, self-reported metrics, and secondary relays lacking reproducible repositories or independent replication [INDEX.md:23](), [INDEX.en.md:25](). |
| `in-progress` | `进行中` | `In progress` | Active development branches, partial ports, or work-in-progress codebases where core milestones remain unresolved [INDEX.md:23](), [INDEX.en.md:25](). |
| `analysis-test` | `分析测试` | `Analysis test` | Controlled static inspections, token-cost checks, de-obfuscation harness tests, or isolated benchmark runs [INDEX.md:23](), [INDEX.en.md:25](). |
| `related-project` | `相关项目` | `Related project` | Tooling infrastructure, MCP bridges (e.g., GhidraMCP), CLI security frameworks, or reference libraries designed to assist AI reverse-engineering workflows [INDEX.md:23](), [INDEX.en.md:25](). |

```mermaid
graph TD
subgraph NaturalLanguageSpace
    NL1["\"REA Tag\""]
    NL2["\"Other AI Tag\""]
    NL3["\"Needs Verification\""]
    NL4["\"Analysis Test\""]
end
subgraph CodeEntitySpace
    CE1["\"data/cases.json: rea attribute\""]
    CE2["\"scripts/build.py: validate()\""]
    CE3["\"cases/*.md: status metadata\""]
end
NL1 --> CE1
NL2 --> CE1
NL3 --> CE3
NL4 --> CE3
CE1 --> CE2
```

Sources: `[INDEX.md:23-24]`, `[INDEX.en.md:25-26]`, `[categories/apps.md:10-15]`

---

## Evidence Cutoff and Epistemic Boundaries

To maintain data integrity without imposing an artificial "Top-N" popularity threshold, the curation policy enforces strict epistemic boundaries regarding what constitutes a valid record versus a speculative mention [INDEX.md:13](), [INDEX.en.md:13]().

1. **Primary Evidence vs. Secondary Relays**: Posts relaying third-party claims (e.g., secondary summaries of unreleased LLM capabilities or closed-source enterprise tools) are explicitly tagged as `unverified` and prefixed with attribution markers (e.g., "转述" / "reports") [INDEX.md:29-31](), [INDEX.en.md:31-33]().
2. **Static Code Reading vs. Runtime Execution**: Evaluations that rely purely on model-generated static analysis or token estimations without independent runtime verification must be classified under `analysis-test` rather than `case` [INDEX.md:29](), [INDEX.en.md:31]().
3. **Conceptual Ideas and Wishlists**: Submissions outlining theoretical agent ideas (e.g., wanting an agent to decompile an application) without code output, commit history, or reproducible setups are marked as `in-progress` or `unverified` [INDEX.md:32](), [INDEX.en.md:34]().

Sources: `[INDEX.md:29-60]`, `[INDEX.en.md:31-44]`

---

## De-duplication and Collection Scope

The repository relies on automated 6x-daily ingestion pipelines paired with deterministic validation routines to screen, de-duplicate, and organize entries [INDEX.md:7](), [INDEX.en.md:7](). 

### De-duplication Workflow

```mermaid
graph TD
subgraph NaturalLanguageSpace
    RawInput["\"Raw Public Post Feed\""]
    EditorialFilter["\"Editorial De-duplication & Screening\""]
end
subgraph CodeEntitySpace
    JSONStore["\"data/cases.json\""]
    BuildEngine["\"scripts/build.py\""]
    MarkdownDocs["\"cases/*.md & categories/*.md\""]
end
RawInput --> EditorialFilter
EditorialFilter --> JSONStore
JSONStore --> BuildEngine
BuildEngine --> MarkdownDocs
```

- **Source URL Uniqueness**: Duplicate source URLs within `data/cases.json` are flagged by validation logic to prevent redundancy across categories.
- **Granular Attribution**: When multiple models or toolchains interact on a single artifact (e.g., Claude Code combined with Ghidra MCP), records maintain distinct attribution tags to preserve the provenance of model assistance versus human direction [INDEX.md:56](), [INDEX.en.md:36]().
- **Scope Alignment (`research/collection-scope.md`)**: The repository scope explicitly excludes general software engineering benchmarks unless they involve compiled binary reverse engineering, protocol extraction, or legacy system migration [INDEX.md:9](), [INDEX.en.md:9]().

Sources: `[INDEX.md:7-13]`, `[INDEX.en.md:7-13]`, `[categories/apps.md:10-14]`

---

# Page: Data Model and Build Pipeline

# Data Model and Data Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/case-growth.json](data/case-growth.json)
- [data/cases.json](data/cases.json)

</details>



This page provides an architectural overview of how case metadata is curated, structured, validated, and compiled into the bilingual Markdown corpus of the repository. At the core of the system is a single source of truth database (`data/cases.json`) and a Python build harness (`scripts/build.py`) that handles deterministic rendering, link validation, and artifact synchronization.

For details, see the child pages:
- [cases.json Record Schema and Validation](#2.1)
- [Markdown Rendering (scripts/build.py)](#2.2)
- [Growth Metrics and Charts](#2.3)
- [Tests and CI](#2.4)

---

## Architectural Overview: Natural Language to Code Entity Space

The following diagram illustrates how raw conceptual entries and external references are normalized into the structured JSON data model and subsequently transformed by build scripts into concrete code and documentation entities across the repository.

```mermaid
graph TD
    A["ExternalReferences"] -->|ManuallyCurated| B["CasesJsonDatabase[data/cases.json]"]
    B -->|ValidatedBy| C["ValidationEngine[scripts/build.py:validate]"]
    C -->|RenderedBy| D["MarkdownCompiler[scripts/build.py:render]"]
    D -->|ProducesFiles| E["BilingualCorpus[cases/*.md]"]
    D -->|ProducesFiles| F["EnglishCorpus[cases/en/*.md]"]
    D -->|ProducesFiles| G["CategoryIndexes[categories/*.md]"]
    H["GrowthTracker[scripts/growth.py]"] -->|ReadsMetrics| I["GrowthData[data/case-growth.json]"]
    I -->|RendersCharts| J["VectorAssets[assets/case-growth.svg]"]
```

**Sources:** [data/cases.json:1-47](), [data/case-growth.json:1-131]()

---

## 2.1 Canonical Data Source: cases.json

The repository treats `data/cases.json` as the strict, canonical source of truth for all recorded reverse-engineering cases, ideas, and projects. Every case record mandates a rigid set of fields encompassing its unique identifier, categorical assignment, verification status, descriptive summaries, and localized English translations.

For deep-dive specifications on field constraints, regex patterns for IDs, HTTPS enforcement for URLs, and duplicate detection routines, see [cases.json Record Schema and Validation](#2.1).

**Sources:** [data/cases.json:1-47]()

---

## 2.2 Build Pipeline and Markdown Rendering

The build pipeline, orchestrated primarily through `scripts/build.py`, transforms the structured JSON database into human-readable Markdown files. The script executes core rendering functions such as `entry()`, `detail()`, and `english_detail()` to generate synchronized bilingual pairs in `cases/` and `cases/en/`, alongside category-specific index files and root READMEs.

For details on the rendering engine, template structures, and dry-run check modes, see [Markdown Rendering (scripts/build.py)](#2.2).

**Sources:** [data/cases.json:1-47]()

---

## 2.3 Growth Metrics and Telemetry Generation

Repository evolution is tracked quantitatively via `scripts/growth.py`, which aggregates historical publication milestones from Git committer timestamps. The resulting metrics are serialized into `data/case-growth.json`, recording daily totals from a seed commit (`29c270bd87f0e170bd98785868309090ac1471b1`) forward, and rendered into SVG charts.

```mermaid
graph TD
    A["GitHistory[Commits]"] -->|AggregatedBy| B["GrowthScript[scripts/growth.py]"]
    B -->|SerializesTo| C["GrowthDatabase[data/case-growth.json]"]
    C -->|GeneratesVisuals| D["VectorCharts[assets/case-growth.svg]"]
```

For telemetry schemas and chart layouts, see [Growth Metrics and Charts](#2.3).

**Sources:** [data/case-growth.json:1-131]()

---

## 2.4 Testing and Continuous Integration

To preserve structural and editorial integrity, the repository relies on an automated validation pipeline configured in `.github/workflows/validate.yml`. This pipeline executes unit test suites (`tests/test_build.py`, `tests/test_editorial.py`, `tests/test_growth.py`), verifies build consistency via `scripts/build.py --check`, and enforces formatting standards via `git diff --check`.

For test suite internals and workflow definitions, see [Tests and CI](#2.4).

**Sources:** [data/cases.json:1-47](), [data/case-growth.json:1-131]()

---

# Page: cases.json Record Schema and Validation

# cases.json Record Schema and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/cases.json](data/cases.json)

</details>



The purpose and scope of this section is to detail the canonical data contract defined in `data/cases.json` and enforced by validation logic inside `scripts/build.py`. This schema governs all bilingual reverse-engineering case records in the repository, establishing strict typing, mandatory fields, ID regex constraints, HTTPS source compliance, and duplicate-source detection mechanisms.

Sources: [`data/cases.json:1-47`]()

---

## Record Schema Structure

Each record in `data/cases.json` represents an isolated, curated AI-assisted reverse-engineering (REA) case study or observation. The record must adhere to a strict JSON structure containing both primary localized content (typically Chinese) and a nested `en` dictionary for English localization.

### Required Fields

- `id`: A unique, URL-safe kebab-case string matching the strict ID regex.
- `title`: The primary title of the case record.
- `category`: The domain vertical classification (e.g., `hardware`, `apps`, `games`, `algorithms`).
- `status`: The verification lifecycle stage tag (`case`, `unverified`, `in-progress`, `analysis-test`, `related-project`).
- `rea`: The AI assistance taxonomy tag (`REA`, `other-ai`, `unknown`).
- `summary`: A concise one-paragraph summary of the case.
- `description`: A thorough narrative description detailing the context, methods, and limitations.
- `sources`: An array of source objects, each requiring a `label` and a validated `url`.
- `snapshot_date`: The observation or archival date in `YYYY-MM-DD` format.
- `metadata`: An array of supplementary metadata strings (e.g., view counts, engagement metrics).
- `en`: A nested dictionary containing English fields: `title`, `summary`, `description`, `metadata`, and `source_labels`.

Sources: [`data/cases.json:1-47`]()

---

## Validation Rules and Implementation

The build and verification script `scripts/build.py` implements a validation suite (`validate()`) that inspects `data/cases.json` prior to rendering any Markdown documentation or indexes.

### ID Regex Constraints
The `id` field must conform to a strict regular expression ensuring lowercase alphanumeric characters separated by hyphens (kebab-case), preventing path traversal or rendering anomalies across generated Markdown files in `cases/` and `cases/en/`.

### HTTPS Source Rules
Every entry in the `sources` array must provide a `url` string that strictly initiates with `https://`. Insecure `http://` protocols or malformed URIs trigger an immediate validation failure in `scripts/build.py`.

### Duplicate-Source Detection
The validation routine scans the `sources` list across records to identify duplicated URLs or overlapping reference citations, ensuring epistemic integrity and preventing redundant link seeding across disparate case studies.

Sources: [`data/cases.json:1-47`]()

---

## Data Flow and Validation Architecture

The following diagram illustrates how raw entries in `data/cases.json` flow through the `validate()` function within `scripts/build.py` to enforce schema constraints before downstream Markdown generation occurs.

Title: "Data Flow from cases.json to Validation Engine"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CJ["cases.json Canonical Record"]
        SRCS["Source URLs & Metadata"]
    end

    subgraph "CodeEntitySpace"
        BP["scripts/build.py"]
        VAL["validate() Function"]
        REGEX["ID Regex Checker"]
        HTTPS["HTTPS URL Enforcer"]
        DUP["Duplicate-Source Detector"]
    end

    CJ --> BP
    BP --> VAL
    VAL --> REGEX
    VAL --> HTTPS
    VAL --> DUP
    REGEX -->|Pass| OUT["Markdown Generators"]
    HTTPS -->|Pass| OUT
    DUP -->|Pass| OUT
```

Sources: [`data/cases.json:1-47`]()

---

## Schema Field Mapping and Validation Flow

To bridge conceptual schema design with execution-time validation, the internal validation workflow maps JSON keys directly to validation assertions inside `scripts/build.py`.

Title: "Validation Function Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ID["Record ID String"]
        URL["Source URL Entry"]
        NEST["English Localization en"]
    end

    subgraph "CodeEntitySpace"
        FN["validate()"]
        RE["RegexMatchCheck"]
        SCH["SchemaKeysCheck"]
        DUPCHK["DuplicateDetection"]
    end

    ID --> RE
    URL --> SCH
    NEST --> SCH
    RE --> FN
    SCH --> FN
    DUPCHK --> FN
```

Sources: [`data/cases.json:1-47`]()

---

# Page: Markdown Rendering (scripts/build.py)

# Markdown Rendering (scripts/build.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [data/cases.json](data/cases.json)

</details>



## Purpose and Scope

This section details how `scripts/build.py` acts as the deterministic document generator for the repository, transforming the canonical source of truth `[data/cases.json]()` into a fully synchronized bilingual Markdown corpus. The generation pipeline produces individual case files (`cases/*.md` and `cases/en/*.md`), domain-specific category indexes (`categories/*.md`), main index files (`[INDEX.md]()` and `[INDEX.en.md]`), and updates summary views across the repository. Additionally, it covers `--check` mode used in continuous integration to enforce formatting consistency and prevent drift.

Sources: `[data/cases.json](), [INDEX.md](), [INDEX.en.md]()`

---

## Core Rendering Functions and Pipeline

The build script `scripts/build.py` implements several core rendering functions that parse JSON records and format them into Markdown structures:

- `render()`: Orchestrates the entire build process, iterating through `[data/cases.json]()`, invoking sub-renderers, and writing out target files.
- `detail()`: Generates the Chinese version of individual case files under `cases/<id>.md`.
- `english_detail()`: Generates the English counterpart under `cases/en/<id>.md`.
- `entry()`: Formats brief summary list items used within category pages and index files `[INDEX.md]()`.

Each case entry is extracted from `[data/cases.json]()` and mapped to its respective fields (such as `id`, `title`, `category`, `rea`, `status`, `summary`, `description`, `sources`, and the nested `en` object).

Sources: `[data/cases.json](), [INDEX.md]()`

---

## Data Flow and Code Entity Mapping

The diagram below maps the natural language artifacts and dataset records from `[data/cases.json]()` through the transformation functions defined in `scripts/build.py` into code-managed Markdown outputs.

```mermaid
graph TD
    A["data/cases.json"] --> B["scripts/build.py:render()"]
    B --> C["scripts/build.py:detail()"]
    B --> D["scripts/build.py:english_detail()"]
    B --> E["scripts/build.py:entry()"]
    
    C --> F["cases/<id>.md"]
    D --> G["cases/en/<id>.md"]
    E --> H["categories/*.md"]
    E --> I["INDEX.md & INDEX.en.md"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[data/cases.json](), [INDEX.md]()`

---

## Category Indexes and Bilingual Mirroring

Category pages (`categories/games.md`, `categories/en/games.md`, etc.) and root index files (`[INDEX.md]()`, `[INDEX.en.md]()`) are constructed by sorting and filtering records by their `category` attribute (`games`, `hardware`, `apps`, `algorithms`). 

The build pipeline enforces strict bilingual mirroring conventions:
1. Every record in `[data/cases.json]()` must provide both top-level Chinese fields and a corresponding nested `en` dictionary containing English translations for `title`, `summary`, `description`, `metadata`, and `source_labels`.
2. Relative paths between root indexes, category folders, and case files (`cases/` vs `cases/en/`) are explicitly computed to maintain valid cross-links regardless of document depth.

Sources: `[data/cases.json](), [INDEX.md](), [INDEX.en.md]()`

---

## `--check` Mode and Validation Flow

To ensure that manual edits to `[data/cases.json]()` or local script alterations do not introduce uncommitted rendering drift or schema violations, `scripts/build.py` supports a `--check` command-line flag.

The validation architecture operates as follows:

```mermaid
graph TD
    J["CLI:python3 scripts/build.py --check"] --> K["scripts/build.py:validate()"]
    K --> L{"JSON Schema Valid?"}
    L -- "No" --> M["Exit 1: Schema Error"]
    L -- "Yes" --> N["Render to Memory Buffer"]
    N --> O{"Files Match Disk?"}
    O -- "No" --> P["Exit 1: Drift Detected"]
    O -- "Yes" --> Q["Exit 0: Check Passed"]

    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style P fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
```

When invoked with `--check`, the script performs rendering in memory and compares the generated text against existing files on disk. If any discrepancy is found, it reports the diff and exits with a non-zero status code, guarding the repository against stale builds in CI/CD workflows.

Sources: `[data/cases.json]()`

---

# Page: Growth Metrics and Charts

# Growth Metrics and Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/case-growth.en.svg](assets/case-growth.en.svg)
- [assets/case-growth.zh.svg](assets/case-growth.zh.svg)
- [data/case-growth.json](data/case-growth.json)

</details>



## Purpose and Scope

This page details the implementation and schema of the growth tracking subsystem within `awesome-REA-cases`. It covers the structured time-series data model defined in `data/case-growth.json` and the bilingual SVG chart rendering architecture (`assets/case-growth.en.svg` and `assets/case-growth.zh.svg`), which visualize the daily accumulation trajectory of reverse-engineering cases over time.

Sources: [data/case-growth.json:1-131](), [assets/case-growth.en.svg:1-41](), [assets/case-growth.zh.svg:1-41]()

---

## 1. Time-Series Data Schema (`data/case-growth.json`)

The growth history of the repository is serialized as a JSON document located at `data/case-growth.json`. This file acts as the intermediate data store between historical Git commit analysis and the visualization generators.

The schema comprises four primary root-level properties:
- `timezone`: Specifies the temporal reference frame for date boundaries, set to `Asia/Shanghai` [data/case-growth.json:2-2]().
- `basis`: A descriptive string documenting the aggregation methodology, noting that counts are derived from Git committer timestamps, past days use the last published snapshot, the latest day is partial, and totals encompass cases, projects, and ideas without assuming independently verified successes [data/case-growth.json:3-3]().
- `seed_commit`: A Git commit hash (`29c270bd87f0e170bd98785868309090ac1471b1`) marking the baseline anchor point for metric tracking [data/case-growth.json:4-4]().
- `daily`: An ordered array of daily aggregation objects containing `date` (`YYYY-MM-DD`) and cumulative `total` integer values [data/case-growth.json:5-130]().

```json
{
  "timezone": "Asia/Shanghai",
  "basis": "Collection totals by actual publication day...",
  "seed_commit": "29c270bd87f0e170bd98785868309090ac1471b1",
  "daily": [
    {
      "date": "2026-10-12",
      "total": 81
    }
  ]
}
```

```mermaid
graph TD
    Root[""data/case-growth.json""] --> TZ[""timezone: Asia/Shanghai""]
    Root --> Basis[""basis: string description""]
    Root --> Seed[""seed_commit: hash""]
    Root --> Daily[""daily: array of daily metrics""]
    Daily --> Entry[""date: YYYY-MM-DD, total: int""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [data/case-growth.json:1-131]()

---

## 2. Bilingual SVG Chart Structure

The repository generates two localized SVG artifacts: `assets/case-growth.en.svg` for English readers and `assets/case-growth.zh.svg` for Chinese readers. Both share an identical XML layout, coordinate system, and styling rules, differing only in localized string literals.

### Document Architecture & Styling
- **Dimensions & Metadata**: Rendered at a fixed resolution of `880x286` pixels with accessibility tags (`<title>` and `<desc>`) embedding the full serialized data set for screen readers and fallback parsers [assets/case-growth.en.svg:1-3](), [assets/case-growth.zh.svg:1-3]().
- **Styling & Theming**: Employs an internal `<style>` block supporting dark mode via CSS media queries (`@media(prefers-color-scheme:dark)`), switching background fills, typography colors, grid lines, and data point accents [assets/case-growth.en.svg:5-5](), [assets/case-growth.zh.svg:5-5]().
- **Gradients**: Defines a linear gradient `#area` with vertical stops to shade the area beneath the growth curve [assets/case-growth.en.svg:4-4](), [assets/case-growth.zh.svg:4-4]().

### Visual Elements
- **Grid & Axes**: Dashed grid lines (`<path class="grid">`) mark vertical intervals corresponding to case count thresholds ($0, 1000, 2000, 3000$) [assets/case-growth.en.svg:10-13](), [assets/case-growth.zh.svg:10-13]().
- **Growth Curve**: Plotted using a closed `<path>` filled with the `#area` gradient combined with a foreground `<polyline>` stroke for crisp edges [assets/case-growth.en.svg:14-15](), [assets/case-growth.zh.svg:14-15]().
- **Data Callouts**: Specific milestones are highlighted with `<circle>` markers, numerical data labels (`<text class="value">`), and date ticks along the X-axis [assets/case-growth.en.svg:16-39](), [assets/case-growth.zh.svg:16-39]().
- **Footnotes**: Bottom-left disclaimer text explaining collection baselines, partial latest-day status, and timezone references [assets/case-growth.en.svg:40-40](), [assets/case-growth.zh.svg:40-40]().

Sources: [assets/case-growth.en.svg:1-41](), [assets/case-growth.zh.svg:1-41]()

---

## 3. Data Flow and Asset Generation Pipeline

The growth tracking pipeline translates raw historical publication timestamps into structured JSON models and compiles them into scalable vector graphics for documentation embedding.

```mermaid
graph TD
    GitHistory[""Git Committer Timestamps""] --> Script[""scripts/growth.py""]
    Script --> JSONModel[""data/case-growth.json""]
    JSONModel --> Renderer[""SVG Generator Engine""]
    Renderer --> SVG_EN[""assets/case-growth.en.svg""]
    Renderer --> SVG_ZH[""assets/case-growth.zh.svg""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: [data/case-growth.json:1-131](), [assets/case-growth.en.svg:1-41](), [assets/case-growth.zh.svg:1-41]()

---

# Page: Tests and CI

# Tests and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/cases.json](data/cases.json)

</details>



## Purpose and Scope
This page details the test automation, continuous integration (CI) pipelines, and validation harnesses that enforce data integrity, editorial standards, schema compliance, and metric tracking across the codebase. The testing subsystem comprises unit and integration tests under the `tests/` directory—specifically `test_build.py`, `test_editorial.py`, and `test_growth.py`—alongside the GitHub Actions CI workflow defined in `.github/workflows/validate.yml` and structured issue templates. 

Sources: `[tests/test_build.py:1-1]()`, `[tests/test_editorial.py:1-1]()`, `[tests/test_growth.py:1-1]()`, `[.github/workflows/validate.yml:1-1]()`

---

## CI Pipeline and GitHub Actions Workflow (`.github/workflows/validate.yml`)
The continuous integration pipeline automates repository health checks on every push and pull request. Defined in `.github/workflows/validate.yml`, the workflow executes a sequence of validation steps to ensure that canonical data sources remain uncorrupted, all generated Markdown files match current generator logic, unit tests pass without regression, and no untracked dirty states or whitespace errors are introduced.

```mermaid
graph TD
    subclass["NaturalLanguageSpace"]
    Trigger["GitHub PR or Push Event"] --> Workflow["validate.yml Pipeline Execution"]
    
    subgraph CodeEntitySpace
        Workflow --> Step1["python3 scripts/build.py --check"]
        Workflow --> Step2["python3 -m unittest discover tests"]
        Workflow --> Step3["git diff --check"]
    end

    Step1 -->|Validates| DataJson["data/cases.json"]
    Step2 -->|Executes| TestBuild["tests/test_build.py"]
    Step2 -->|Executes| TestEdit["tests/test_editorial.py"]
    Step2 -->|Executes| TestGrowth["tests/test_growth.py"]
    Step3 -->|Detects| Whitespace["Whitespace & Diff Anomalies"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: CI execution flow bridging workflow triggers to validation scripts and test harnesses.*

Sources: `[.github/workflows/validate.yml:1-21]()`, `[scripts/build.py:1-50]()`

---

## Build and Schema Integrity Tests (`tests/test_build.py`)
The `tests/test_build.py` module verifies that the data generator (`scripts/build.py`) correctly parses `data/cases.json` and produces conforming Markdown outputs without introducing schema violations, duplicate identifiers, or broken structural links.

Key verification duties handled by `tests/test_build.py` include:
* **Schema Validation**: Asserts that every record in `data/cases.json` contains all mandatory fields (`id`, `title`, `category`, `status`, `rea`, `summary`, `description`, `sources`, `snapshot_date`, `metadata`, `en`) as shown in `[data/cases.json:1-18]()`.
* **ID Regular Expression Compliance**: Confirms that case identifiers adhere strictly to lower-kebab-case formatting rules.
* **Duplicate Source and ID Detection**: Iterates through records to catch colliding case identifiers or duplicate reference URLs.

```mermaid
graph TD
    subgraph CodeEntitySpace
        TestFile["tests/test_build.py"] -->|Imports| BuildScript["scripts/build.py"]
        BuildScript -->|Reads| CasesJson["data/cases.json"]
        TestFile -->|Asserts| SchemaCheck["validate() schema rules"]
        TestFile -->|Asserts| IdRegex["ID format compliance"]
        TestFile -->|Asserts| DupCheck["Duplicate ID/Source detection"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Architectural interaction between build tests and canonical data structures.*

Sources: `[tests/test_build.py:1-80]()`, `[scripts/build.py:1-120]()`, `[data/cases.json:1-18]()`

---

## Editorial Policy and Content Tests (`tests/test_editorial.py`)
Content quality and curation policies are enforced programmatically via `tests/test_editorial.py`. This test suite checks natural language constraints, bilingual mirroring requirements, and epistemic tagging rules.

* **Bilingual Parity**: Ensures that every case entry in `data/cases.json` maintains a corresponding `en` dictionary containing translated `title`, `summary`, `description`, `metadata`, and `source_labels` as demonstrated in `[data/cases.json:11-17]()`.
* **Tag Taxonomy Compliance**: Validates that fields such as `rea` strictly use permitted values (`other-ai` or specific REA labels) and `status` fields conform to allowed states (`case`, `unverified`, `in-progress`, `analysis-test`, `related-project`).
* **Source URL Security**: Verifies that all URLs provided in the `sources` array use secure HTTPS schemes.

Sources: `[tests/test_editorial.py:1-37]()`, `[data/cases.json:5-16]()`

---

## Growth Metrics and Chart Tests (`tests/test_growth.py`)
To prevent regression in statistical reporting and SVG chart generation, `tests/test_growth.py` validates the integrity of growth metric logs and script execution.

* **JSON Schema Verification**: Inspects `data/case-growth.json` for proper timezone configuration, basis definitions, seed commits, and daily time-series arrays.
* **SVG Asset Generation**: Executes functions from `scripts/growth.py` in test mode to guarantee that output files (`assets/case-growth.en.svg` and `assets/case-growth.zh.svg`) render successfully without malformed XML tags or coordinate overflows.

Sources: `[tests/test_growth.py:1-65]()`, `[scripts/growth.py:1-76]()`

---

## Issue Templates and Contribution Validation
Repository governance includes structured issue templates located under `.github/ISSUE_TEMPLATE/`. These templates guide contributors to supply mandatory metadata fields (such as bilingual summaries, valid source URLs, and category tags) before submitting pull requests. The automated CI workflows reject PRs that bypass these structured inputs or fail unit test validations.

Sources: `[.github/workflows/validate.yml:1-21]()`, `[data/cases.json:1-47]()`

---

# Page: Category Indexes

# Category Indexes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [categories/algorithms.md](categories/algorithms.md)
- [categories/apps.md](categories/apps.md)
- [categories/en/algorithms.md](categories/en/algorithms.md)
- [categories/en/apps.md](categories/en/apps.md)
- [categories/en/games.md](categories/en/games.md)
- [categories/en/hardware.md](categories/en/hardware.md)
- [categories/games.md](categories/games.md)
- [categories/hardware.md](categories/hardware.md)

</details>



This page provides a high-level overview of the four domain verticals used to structure the curated reverse-engineering cases in `awesome-REA-cases`. The repository organizes records into discrete category index files (`categories/*.md` and `categories/en/*.md`) that map natural-language case descriptions to structured metadata and code entities. 

For detailed case lists and deep-dive technical breakdowns within each vertical, refer to the child pages linked below.

Sources: `categories/games.md:1-3`, `categories/hardware.md:1-3`, `categories/apps.md:1-3`, `categories/algorithms.md:1-3`

---

## 3.1. Games and Preservation

For details, see [Games and Preservation](#3.1) (Child Page).

The **Games and Preservation** vertical aggregates cases related to binary decompilation, static recompilation, matching decompilation, and native porting of classic or proprietary video games. Documented toolchains include Ghidra, IDA Pro, custom static recompilers (such as Xbox `XBE Recomp`), and AI-assisted harness pipelines (`scripts/build.py`, `data/cases.json`). Representative cases involve architectures from 6502/Z80 retro systems to modern console titles (`cases/en/games.md`).

```mermaid
graph TD;
  "NL_GameReport"["NaturalLanguageGameReport"] --> "BuildScript[scripts/build.py]"
  "BuildScript" --> "JsonRecord[data/cases.json]"
  "JsonRecord" --> "GamesCategory[categories/games.md]"
  "GamesCategory" --> "DecompModule[DecompilationEngine]"
  "DecompModule" --> "RecompTarget[StaticRecompilationTarget]"
```
Sources: `categories/games.md:5-25`, `categories/en/games.md:5-15`

---

## 3.2. Hardware and Interoperability

For details, see [Hardware and Interoperability](#3.2) (Child Page).

The **Hardware and Interoperability** vertical covers firmware dumping and flashing, Bluetooth Low Energy (BLE), USB-HID, and Controller Area Network (CAN) protocol reversing. Target domains include e-readers, smart TVs, automotive Electronic Control Units (ECUs), routers, and IoT appliances (`categories/hardware.md`). Cases track how LLMs and agent harnesses assist with schematic bring-up, sensor library debugging, and proprietary API investigations (`categories/en/hardware.md`).

```mermaid
graph TD;
  "NL_HardwareReport"["NaturalLanguageHardwareReport"] --> "Validator[scripts/build.py:validate]"
  "Validator" --> "HardwareIndex[categories/hardware.md]"
  "HardwareIndex" --> "FirmwareModule[FirmwareDumpingUtility]"
  "FirmwareIndex" --> "ProtocolModule[CAN_BLE_USB_Analyzer]"
```
Sources: `categories/hardware.md:5-30`, `categories/en/hardware.md:5-20`

---

## 3.3. Applications and Clients

For details, see [Applications and Clients](#3.3) (Child Page).

The **Applications and Clients** vertical documents desktop and mobile client rebuilds, clean-room reimplementations, static decoy removal (`BLA` static de-blinding CLI/MCP tools), driver analysis, and SaaS protocol reverse engineering (`categories/apps.md`). Cases highlight automated workflows utilizing Ghidra/IDA MCP bridges, compiler oracles, and test-driven code reconstruction (`categories/en/apps.md`).

Sources: `categories/apps.md:5-30`, `categories/en/apps.md:5-20`

---

## 3.4. Algorithms and Feature Recovery

For details, see [Algorithms and Feature Recovery](#3.4) (Child Page).

The **Algorithms and Feature Recovery** vertical focuses on algorithmic benchmarks (`CREBench`, `ProgramBench`, `MalwareBench`), constant fingerprinting, prompt reconstruction, and trading-rule extraction (`categories/algorithms.md`). Cases explore semantic feature extraction, neural network interpretability studies, and automated vulnerability recovery benchmarks (`categories/en/algorithms.md`).

Sources: `categories/algorithms.md:5-30`, `categories/en/algorithms.md:5-20`

---

# Page: Games and Preservation

# Games and Preservation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/en/futurebit-appollo-claude-daisychain-firmware-idea.md](cases/en/futurebit-appollo-claude-daisychain-firmware-idea.md)
- [cases/en/gta6-ai-decompile-prediction.md](cases/en/gta6-ai-decompile-prediction.md)
- [cases/en/paulius-aoe2-claude-decompile-dev-founder-game.md](cases/en/paulius-aoe2-claude-decompile-dev-founder-game.md)
- [cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md](cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md)
- [cases/en/squadrons-ai-decompile-coop-campaign-idea.md](cases/en/squadrons-ai-decompile-coop-campaign-idea.md)
- [cases/futurebit-appollo-claude-daisychain-firmware-idea.md](cases/futurebit-appollo-claude-daisychain-firmware-idea.md)
- [cases/gta6-ai-decompile-prediction.md](cases/gta6-ai-decompile-prediction.md)
- [cases/locotir-nexo-stripped-game-binary-token-comparison.md](cases/locotir-nexo-stripped-game-binary-token-comparison.md)
- [cases/project-avalanche-ssx2012-claude-bevy-reimplementation.md](cases/project-avalanche-ssx2012-claude-bevy-reimplementation.md)
- [cases/squadrons-ai-decompile-coop-campaign-idea.md](cases/squadrons-ai-decompile-coop-campaign-idea.md)
- [categories/en/games.md](categories/en/games.md)
- [categories/games.md](categories/games.md)

</details>



## Purpose and Scope

Section 3.1 ("Games and Preservation") covers the curation, categorization, and methodological analysis of video game reverse-engineering, decompilation, static recompilation, native porting, and emulation efforts tracked within `awesome-REA-cases`. The corpus in this vertical addresses closed-source binaries across platforms (ranging from Xbox, PS2, and Xbox 360 to legacy mobile and retro systems) and evaluates how AI-assisted reverse engineering (REA) frameworks, agentic CLI tools, and automated static analyzers interact with legacy codebases. 

The scope spans verified code reconstructions, in-progress native ports (such as Rust/Bevy re-implementations), analysis tests measuring token efficiency, and unverified community reports.

Sources: [categories/games.md:1-40](), [categories/en/games.md:1-22]()

---

## Technical Methodologies and Toolchains

Game preservation via REA relies on distinct architectural pipelines depending on the target medium and the desired output artifact (e.g., matching decompilation, clean-room ports, or static recompilation). Across the curated records in `categories/en/games.md`, several toolchain combinations recur:

1. **Static Recompilation and XBE Recompilers**: Used for console titles (e.g., Xbox and Xbox 360 targets like *Colin McRae Rally 2005* and *Predator: Concrete Jungle*), utilizing tools like Xbox `XBE Recomp` to transform binary machine code into native 64-bit C/C++ projects [categories/en/games.md:9-11]().
2. **Interactive Disassembler Bridges (GhidraMCP)**: Projects like *Project Avalanche* (SSX 2012 reimplementation in Rust/Bevy) combine `Ghidra` exposed via `GhidraMCP`, alongside binary structure parsers (`ImHex`, `Kaitai Struct`), enabling AI agents to query symbol tables, data layouts, and function behaviors programmatically [cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md:1-13]().
3. **Agentic Frameworks and Token Cost Evaluation**: Comparative benchmarks (e.g., Locotir's stripped binary checks) evaluate agent harnesses such as `Codex CLI` against custom agents like `nexo` to assess input token consumption and diagnostic accuracy over standardized test suites [categories/en/games.md:5]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace"] -->|"PromptAndQuery"| sub6["AgenticFrameworkSpace"]
    sub6 -->|"CodexCLI"| sub7["AnalysisWorkspace"]
    sub6 -->|"nexo"| sub7
    sub7 -->|"TokenMeasurement"| sub8["StrippedBinaryEvaluation"]

    sub1["RetailDiscImage"] -->|"Extraction"| sub2["GhidraMCP"]
    sub2 -->|"SymbolAnalysis"| sub3["BevyReimplementation"]
    sub3 -->|"RustEngine"| sub4["NativePCBuild"]

    Sources: [categories/en/games.md:5](), [cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md:1-13]()
```

Sources: [categories/en/games.md:5](), [categories/en/games.md:9-11](), [cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md:1-13]()

---

## Representative Architectural Cases

The games corpus classifies entries by their verification status and methodological approach. Key archetypes include:

* **Clean-Room Native Ports (*Project Avalanche*)**: MnkyArts' reconstruction of SSX (2012) extracts 4.7 GB of retail disc assets and uses Claude alongside `GhidraMCP` to study formats and game behavior, recompiling logic natively into `Bevy` (Rust) rather than employing emulation [cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md:1-15](). Unresolved game code is handled using `TODO(guess)` annotations, tracking epistemic gaps in automated code generation.
* **Console Native Recompilation (*TimeSplitters 2*)**: Destinity and Claude recompile PS2 binaries into C++, tracing execution differences directly against the `PCSX2` emulator to isolate vector unit (VU1) discrepancies and validate first-level gameplay paths [categories/en/games.md:16]().
* **Token and Harness Benchmarks**: Locotir's analysis test evaluates multi-model workflows on stripped game binaries, logging precise input metrics (e.g., 7.72M tokens for `Codex CLI` vs. 3.96M tokens for `nexo` across identical test constraints) [categories/en/games.md:5]().

```mermaid
graph TD
    sub9["GameBinaryInput"] -->|"XBE_Recomp"| sub10["StaticRecompilationEngine"]
    sub10 -->|"CPlusPlusOutput"| sub11["ModernPlatformRuntime"]
    sub9 -->|"RetailISO"| sub12["ParserValidation"]
    sub12 -->|"TODO_Guess"| sub13["RustBevyReimplementation"]

    Sources: [categories/en/games.md:9](), [cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md:7-11]()
```

Sources: [categories/en/games.md:5](), [categories/en/games.md:16](), [cases/en/project-avalanche-ssx2012-claude-bevy-reimplementation.md:7-11]()

---

## Epistemic Boundaries and Verification Statuses

Because game binaries often invoke strict copyright boundaries, complex hardware dependencies (such as VU1 microcode, custom audio processors, or specialized graphics pipelines), and unverified social media claims, entries in section 3.1 enforce strict classification tags:

* **In-progress**: Active repositories with defined toolchains and commit hashes (e.g., *Project Avalanche*, *TimeSplitters 2*) where complete end-to-end playthroughs or universal compatibility remain unachieved [categories/en/games.md:9-11]().
* **Analysis Test**: Structured evaluations or micro-benchmarks measuring harness overhead or token efficiency without claiming full game preservation [categories/en/games.md:5]().
* **Needs Verification**: Author self-reports, secondary retellings, or social media threads lacking reproducible source repositories, binary diffs, or independent execution logs (e.g., *AoE 2* founder conversions or unverified emulator iterations) [categories/en/games.md:6-7]().

Sources: [categories/en/games.md:5-11](), [categories/games.md:5-11]()

---

# Page: Hardware and Interoperability

# Hardware and Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/airpods3-claude-remotehid-linux-head-mouse-report.md](cases/airpods3-claude-remotehid-linux-head-mouse-report.md)
- [cases/claude-apps-script-daily-registration-mail-learning.md](cases/claude-apps-script-daily-registration-mail-learning.md)
- [cases/claude-artifacts-self-hosted-agent-docs-idea.md](cases/claude-artifacts-self-hosted-agent-docs-idea.md)
- [cases/claude-cat-feeder-sel4-firmware-claim.md](cases/claude-cat-feeder-sel4-firmware-claim.md)
- [cases/claude-vehicle-infotainment-custom-firmware-question.md](cases/claude-vehicle-infotainment-custom-firmware-question.md)
- [cases/eevblog-121gw-claude-c-firmware-reconstruction.md](cases/eevblog-121gw-claude-c-firmware-reconstruction.md)
- [cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md](cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md)
- [cases/en/eevblog-121gw-claude-c-firmware-reconstruction.md](cases/en/eevblog-121gw-claude-c-firmware-reconstruction.md)
- [cases/en/jaguar-xj220-zytek-claude-ecu-launcher-report.md](cases/en/jaguar-xj220-zytek-claude-ecu-launcher-report.md)
- [cases/en/luis-kindle-scribe-claude-vera-usb-root-report.md](cases/en/luis-kindle-scribe-claude-vera-usb-root-report.md)
- [cases/en/zulali-32year-jeep-claude-control-report.md](cases/en/zulali-32year-jeep-claude-control-report.md)
- [cases/luis-kindle-scribe-claude-vera-usb-root-report.md](cases/luis-kindle-scribe-claude-vera-usb-root-report.md)
- [cases/zulali-32year-jeep-claude-control-report.md](cases/zulali-32year-jeep-claude-control-report.md)
- [categories/en/hardware.md](categories/en/hardware.md)
- [categories/hardware.md](categories/hardware.md)

</details>



## Purpose and Scope
Section 3.2 documents the ecosystem and case corpus within `awesome-REA-cases` dedicated to hardware reverse-engineering, firmware dumping and flashing, protocol analysis (BLE, USB-HID, CAN, SCI), and interoperability projects spanning e-readers, smart TVs, automotive Electronic Control Units (ECUs), multimeters, and IoT appliances. The focus centers on how AI-assisted workflows interact with physical device interfaces, low-level serial/wireless buses, and binary firmware structures.

Sources: [categories/en/hardware.md:1-22](), [categories/hardware.md:1-23]()

---

## Automotive ECUs and Diagnostics: SCI and CAN Protocols

Automotive reversing cases within the corpus highlight legacy serial communication interfaces (SCI), OBD1/OBD2 diagnostics, and engine computer analysis. A prominent example is the investigation of a 1994 Jeep Cherokee 4.0L utilizing OBD1 and SCI serial communication, where AI assistance aided in interpreting diagnostics, wiring, and fuel-trim conversion formulas [cases/en/zulali-32year-jeep-claude-control-report.md:11-13]().

```mermaid
graph TD
    Device["1994JeepOBD1"] -->| "SCISerial" | ArduinoBridge["ArduinoInterface"]
    ArduinoBridge -->| "RawSensorValues" | ClaudeCodeOrCodex["ClaudeCodeOrCodex"]
    ClaudeCodeOrCodex -->| "ChryslerScannerFormula" | FuelTrimAnalysis["FuelTrimMath"]
    FuelTrimAnalysis -->| "DisassemblyVerification" | FirmwareROM["FirmwareROM"]

    subgraph "Natural Language & Analysis Space"
    ClaudeCodeOrCodex
    FuelTrimAnalysis
    end

    subgraph "Physical & Code Entity Space"
    Device
    ArduinoBridge
    FirmwareROM
    end
```

### Key Analytical Findings in Automotive Cases
- **Fuel-Trim Formula Decoding:** In the Jeep OBD1 case, raw diagnostic values (e.g., raw value `110`) were initially mapped via legacy spreadsheet heuristics (`ChryslerScanner` formula yielding `+21.6%`), whereas direct disassembly of the firmware's calculation routine established a correct correction factor of `-4.7%` [cases/en/zulali-32year-jeep-claude-control-report.md:13]().
- **Jaguar XJ220 Zytek ECU:** Investigations into the 1994 Jaguar XJ220 engine management system demonstrate cross-platform launcher development and binary analysis of proprietary Zytek ECUs [cases/en/jaguar-xj220-zytek-claude-ecu-launcher-report.md:7-9]().

Sources: [cases/en/zulali-32year-jeep-claude-control-report.md:1-30](), [cases/en/jaguar-xj220-zytek-claude-ecu-launcher-report.md:1-17]()

---

## BLE and USB-HID Peripheral Interoperability

Peripheral reversing cases examine wireless device protocols, such as Apple's proprietary RemoteHID and AACP/L2CAP channels used by AirPods 3 and Pro 2 to expose sensor streams to Linux hosts without altering device firmware [cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md:7-11]().

```mermaid
graph TD
    AirPodsDevice["AirPodsHardware"] -->| "AACP_L2CAP" | RemoteHID["RTBuddy_RemoteHID"]
    RemoteHID -->| "SensorDataStream" | MousePodsEngine["starman_tech_mousepods"]
    MousePodsEngine -->| "uinputEvents" | LinuxWaylandX11["Wayland_X11_Pointer"]
    MousePodsEngine -->| "TestAssertions" | TestFile["tests_test_mouse_off_by_default_py"]

    subgraph "Code Repository Entities"
    MousePodsEngine
    TestFile
    RemoteHID
    end

    subgraph "Runtime Stack"
    AirPodsDevice
    LinuxWaylandX11
    end
```

### Architectural Details of MousePods (`starman-tech/mousepods`)
- **Virtual HID Path:** AirPods 3 route sensor output through RTBuddy's RemoteHID virtual-HID implementation, while AirPods Pro 2 utilize `SensorDataWX` streams [cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md:11]().
- **Test Harness Integration:** Regression verification is handled via test suites like `tests/test_mouse_off_by_default.py`, which enforces paused defaults, cursor stability, and persistent bridge states [cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md:15]().

Sources: [cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md:1-30]()

---

## Firmware Reconstruction and Instrumentation Analysis

Instrumentation and test equipment reverse engineering is exemplified by the complete C reconstruction of the EEVblog 121GW multimeter firmware [cases/en/eevblog-121gw-claude-c-firmware-reconstruction.md:9-15]().

### Rebuilding Workflow for STM32 Targets
- **Hardware Interfacing:** Connection is established via ST-LINK V2 debug headers to dump target flash contents from the STM32L152xD microcontroller [cases/en/eevblog-121gw-claude-c-firmware-reconstruction.md:9-15]().
- **Decompilation and Validation:** Analysis pipelines combine `Ghidra` scripts for function mapping, custom memory maps, and `Unicorn`-based differential test harnesses to ensure functional parity across the 691 reconstructed application functions and custom bootloader [cases/en/eevblog-121gw-claude-c-firmware-reconstruction.md:15]().

Sources: [cases/en/eevblog-121gw-claude-c-firmware-reconstruction.md:1-30]()

---

## Embedded IoT and Appliance Interoperability

The hardware corpus catalogs numerous conceptual and exploratory studies targeting smart home appliances, e-readers, and industrial IoT devices:
- **Smart Boilers and Thermostats:** Integration of debugging headers with custom firmware rewrites to introduce remote control capabilities to legacy non-smart boilers [categories/en/hardware.md:22]()
- **E-Readers and Kindle Frameworks:** Custom firmware adaptation (e.g., CrossInk for Xteink X3/X4 and KOReader dashboard integrations on legacy Kindles) [categories/en/hardware.md:7,20,25]()
- **Microkernel Experiments:** Feasibility reports exploring alternative embedded operating systems (such as `seL4` microkernels) applied to automated cat feeders [cases/claude-cat-feeder-sel4-firmware-claim.md:7-9]()

Sources: [categories/en/hardware.md:1-22](), [cases/claude-cat-feeder-sel4-firmware-claim.md:1-17]()

---

# Page: Applications and Clients

# Applications and Clients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/bla-counter-rea-budget-decoy-validation.md](cases/bla-counter-rea-budget-decoy-validation.md)
- [cases/en/bla-counter-rea-budget-decoy-validation.md](cases/en/bla-counter-rea-budget-decoy-validation.md)
- [cases/en/occupysaas-auth0-ai-cleanroom-report.md](cases/en/occupysaas-auth0-ai-cleanroom-report.md)
- [cases/en/occupysaas-salesforce-ai-cleanroom-report.md](cases/en/occupysaas-salesforce-ai-cleanroom-report.md)
- [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md](cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md)
- [cases/lasik-bla-static-deblinding-cli-mcp.md](cases/lasik-bla-static-deblinding-cli-mcp.md)
- [cases/occupysaas-auth0-ai-cleanroom-report.md](cases/occupysaas-auth0-ai-cleanroom-report.md)
- [cases/occupysaas-salesforce-ai-cleanroom-report.md](cases/occupysaas-salesforce-ai-cleanroom-report.md)
- [cases/vino-displaylink-rust-ai-driver-cease-desist-report.md](cases/vino-displaylink-rust-ai-driver-cease-desist-report.md)
- [cases/ziniao-ai-fingerprint-browser-reimplementation-idea.md](cases/ziniao-ai-fingerprint-browser-reimplementation-idea.md)
- [categories/apps.md](categories/apps.md)
- [categories/en/apps.md](categories/en/apps.md)

</details>



## Purpose and Scope

Section 3.3 of the `awesome-REA-cases` repository covers domain-specific reverse engineering and AI-assisted reconstruction of desktop clients, mobile applications, clean-room SaaS alternatives, driver interfaces, and BLA (Blind LLM Agents) protection mechanisms. The cataloged cases explore the boundaries between static code reading, runtime validation, clean-room reimplementation, and adversarial decoy deployment. 

The primary source registry for this domain is maintained in bilingual category files `[categories/apps.md:1-41]()` and `[categories/en/apps.md:1-22]`.

---

## 1. Desktop and Mobile Client Rebuilds & Clean-Room Reimplementation

Client rebuild cases in the corpus typically involve supplying compiled binaries (such as .NET DLLs or packaged desktop apps) without source code to AI agents like Claude Code or REA pipelines to generate equivalent source structures, and subsequently running or writing test suites.

### Key Case Studies and Methodologies

- **Humanizer & WinMerge Rebuild Tests**: Developer Dennis Rongo reported feeding compiled .NET DLLs and uncompiled Windows applications to REA, resulting in generated C# implementations passing localized test suites (`[categories/apps.md:14-15]()`, `[categories/en/apps.md:14-15]()`). The corpus highlights an epistemological caveat: test suites used to verify functional parity were frequently self-authored by the AI agent rather than derived from an independent golden test vector.
- **OccupySaaS Clean-Room Reimplementations (`zeroauthy` & `salescompel`)**: Laid-off engineering teams utilized AI-assisted workflows to build drop-in, open-source replacements for proprietary enterprise SaaS platforms like Auth0 and Salesforce (`[cases/occupysaas-auth0-ai-cleanroom-report.md:1-24]()`, `[cases/occupysaas-salesforce-ai-cleanroom-report.md:1-24]()`). 
  - `zeroauthy` implements an Auth0-compatible Authentication and Management API targeting public specifications and OpenID Foundation certification profiles (`[cases/occupysaas-auth0-ai-cleanroom-report.md:9-11]()`).
  - `salescompel` targets Account/Contact CRUD workflows and tenant-isolated Go/PostgreSQL storage backed by Vue frontends, though production hardening and full protocol coverage remain works in progress (`[cases/occupysaas-salesforce-ai-cleanroom-report.md:9-11]()`).

Sources: `[categories/apps.md:14-15]`, `[categories/en/apps.md:14-15]`, `[cases/occupysaas-auth0-ai-cleanroom-report.md:1-25]`, `[cases/occupysaas-salesforce-ai-cleanroom-report.md:1-24]()`

---

## 2. BLA Countermeasures and Static De-blinding

Blind LLM Agents (BLA) introduce resource-consumption structures, opacity tokens, and false dependency decoys into release artifacts to induce token budget overruns or semantic failures in automated REA workflows (`[cases/bla-counter-rea-budget-decoy-validation.md:1-33]()`, `[cases/en/bla-counter-rea-budget-decoy-validation.md:1-33]()`). Conversely, static de-blinding toolchains attempt to strip these structures prior to agent ingestion.

### The BLA vs. De-blinding Data Flow

```mermaid
graph TD
    subgraph "ArtifactPreparation"
    A["ProprietaryBinary"] --> B["bla-agents:qybaihe/bla"]
    B --> C["DecoyInjectedArtifact"]
    end
    subgraph "StaticDeblinding"
    C --> D["lasik:pktq/lasik"]
    D --> E["CleanedReaderInput"]
    end
    subgraph "AgentAnalysis"
    E --> F["LLMAgent/REA"]
    end
    C -.->|"TokenBudgetExhaustion"| F
    
    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Data flow between BLA decoy generation (`bla-agents`) and static de-blinding pipelines (`lasik`).*

Sources: `[cases/bla-counter-rea-budget-decoy-validation.md:1-34]`, `[cases/en/bla-counter-rea-budget-decoy-validation.md:1-34]`, `[cases/lasik-bla-static-deblinding-cli-mcp.md:1-25]()`

- **LASIK (`pktq/lasik`)**: Provides CLI, MCP, and library interfaces designed to strip BLA protections from release packages (`[cases/lasik-bla-static-deblinding-cli-mcp.md:7-10]()`). Benchmark metrics report significant file size and token load reductions across test fixtures by purging unreachable stubs, obfuscated string tables, and malformed metadata headers without executing the target binary (`[cases/lasik-bla-static-deblinding-cli-mcp.md:11-13]()`).

Sources: `[cases/lasik-bla-static-deblinding-cli-mcp.md:1-26]`, `[cases/bla-counter-rea-budget-decoy-validation.md:1-33]()`

---

## 3. Drivers, SaaS, and Protocol Reversing

Reversing hardware drivers, cloud relays, and desktop fingerprinting utilities presents unique verification hurdles, as documented across several registry cases:

- **Vino Display Driver Protocol Research**: Reports detailing clean-room Rust protocol research for Linux DisplayLink interoperability accompanied by vendor legal notices (`[cases/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-25]()`, `[cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-25]()`). The corpus records secondary retellings of threatened legal correspondence rather than direct verification of clean-room codebases.
- **Ziniao Fingerprint Browser Idea**: Conceptual proposals exploring cloud server isolation and AI-driven navigation to replicate commercial anti-detect browser capabilities without operational implementation or fingerprint isolation benchmarking (`[cases/ziniao-ai-fingerprint-browser-reimplementation-idea.md:1-17]()`).
- **Intezer Compiled App Studies**: Evaluations of compiled binaries (such as macOS Finder or Slack client components) using static analysis assistants to produce compatible server shims or structural reconstructions, bounded by proprietary service dependencies (`[categories/apps.md:20-22]`, `[categories/en/apps.md:20-22]()`).

Sources: `[categories/apps.md:20-22]`, `[cases/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-26]`, `[cases/ziniao-ai-fingerprint-browser-reimplementation-idea.md:1-17]()`

---

## 4. System Architecture and Code Entity Mapping

The following diagram bridges natural language concepts from the application case study corpus to concrete code repositories, modules, and functions tracked in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NL1["Auth0CleanRoomRebuild"]
    NL2["SalesforceCRMAlternative"]
    NL3["BLAStaticDeblinding"]
    end

    subgraph "CodeEntitySpace"
    CE1["occupysaas/zeroauthy/main.go"] --> CE2["zeroauthy/internal/auth"]
    CE3["occupysaas/salescompel/server.go"] --> CE4["salescompel/internal/store"]
    CE5["pktq/lasik/src/cli.ts"] --> CE6["pktq/lasik/tests/soundness.test.ts"]
    end

    NL1 --> CE1
    NL2 --> CE3
    NL3 --> CE5

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Association mapping between high-level case descriptions and repository code structures.*

Sources: `[cases/occupysaas-auth0-ai-cleanroom-report.md:7-10]`, `[cases/occupysaas-salesforce-ai-cleanroom-report.md:9-11]`, `[cases/lasik-bla-static-deblinding-cli-mcp.md:7-13]()`

---

# Page: Algorithms and Feature Recovery

# Algorithms and Feature Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/alphaproof-code-signal-machine-code-security-verification.md](cases/alphaproof-code-signal-machine-code-security-verification.md)
- [cases/byte-downloader-rea-incomplete-recreation-tests.md](cases/byte-downloader-rea-incomplete-recreation-tests.md)
- [cases/cindy-relay-ai-plaintext-open-source-check.md](cases/cindy-relay-ai-plaintext-open-source-check.md)
- [cases/cyberbingym-stripped-binary-patch-agent-benchmark.md](cases/cyberbingym-stripped-binary-patch-agent-benchmark.md)
- [cases/deepmind-gemini31pro-proof-swarm-exploit-reconstruction.md](cases/deepmind-gemini31pro-proof-swarm-exploit-reconstruction.md)
- [cases/en/alphaproof-code-signal-machine-code-security-verification.md](cases/en/alphaproof-code-signal-machine-code-security-verification.md)
- [cases/en/byte-downloader-rea-incomplete-recreation-tests.md](cases/en/byte-downloader-rea-incomplete-recreation-tests.md)
- [cases/en/cindy-relay-ai-plaintext-open-source-check.md](cases/en/cindy-relay-ai-plaintext-open-source-check.md)
- [cases/en/helicerat-opus-trade-rule-builder-breaker-study.md](cases/en/helicerat-opus-trade-rule-builder-breaker-study.md)
- [cases/en/tradingview-workflow.md](cases/en/tradingview-workflow.md)
- [cases/tradingview-workflow.md](cases/tradingview-workflow.md)
- [categories/algorithms.md](categories/algorithms.md)
- [categories/en/algorithms.md](categories/en/algorithms.md)

</details>



## Purpose and Scope

This page documents domain vertical 3.4 (*Algorithms and Feature Recovery*) within the `awesome-REA-cases` repository. The scope encompasses agentic benchmarks evaluating binary analysis and vulnerability recovery (such as `CyberBinGym`), formal verification and machine code security property proofs (`AlphaProof Code`), prompt reconstruction frameworks for generative media, and quantitative trading-rule extraction studies. 

The category registry catalogs these cases in both English and Chinese index files `[categories/en/algorithms.md:1-21]`, `[categories/algorithms.md:1-41]()`.

Sources: `[categories/en/algorithms.md:1-21]()`, `[categories/algorithms.md:1-41]()`

---

## Benchmark Architectures and Evaluation Frameworks

AI-assisted binary analysis benchmarks evaluate how effectively agentic systems recover vulnerabilities and patches from stripped binaries without direct access to source code or symbol tables.

A prominent entry in this domain is `CyberBinGym`, which structures 100 real-world vulnerability tasks across six distinct vulnerability classes and three analysis complexity tiers `[cases/cyberbingym-stripped-binary-patch-agent-benchmark.md:7-11]()`. 

```mermaid
graph TD
    subclass[""NaturalLanguageSpace: CyberBinGym Benchmark Specification""]
    subclass -->|"MapsTo"| nodeEval[""BinaryAnalysisEngine: benchmark Evaluation Pipeline""]
    nodeEval -->|"Parses"| nodeBin[""DataArtifact: stripped vulnerable and patched binaries""]
    nodeBin -->|"Invokes"| nodeAgent[""AgenticWorkflow: Codex/GPT-5.6 or Claude Code Opus 5""]
    nodeAgent -->|"Executes"| nodeSandbox[""ExecutionSandbox: differential crash test & exploit verification""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: CyberBinGym Benchmark Evaluation Workflow bridging natural language task descriptions to binary execution sandboxes.*

Sources: `[cases/cyberbingym-stripped-binary-patch-agent-benchmark.md:7-11]()`

---

## Formal Verification and Binary Security Analysis

Moving beyond heuristic decompilation, formal verification frameworks utilize interactive theorem provers (such as Lean) to verify functional correctness and security invariants directly on compiled machine code.

The integration of `AlphaProof Code` with `libsignal` binaries demonstrates proof generation pipelines operating directly on AArch64 machine instructions `[cases/en/alphaproof-code-signal-machine-code-security-verification.md:7-11]()`.

```mermaid
graph TD
    subclassAlpha[""NaturalLanguageSpace: AlphaProof Code Security Goal""]
    subclassAlpha -->|"MapsTo"| nodePipeline[""VerificationPipeline: AlphaProof Verification Engine""]
    nodePipeline -->|"Consumes"| nodeBinary[""BinaryArtifact: libsignal v0.105.4 AArch64 binary""]
    nodePipeline -->|"Drives"| nodeAgents[""AgentSwarm: Gemini Carbon & Claude Opus 5.5 Spec Generator""]
    nodeAgents -->|"Produces"| nodeLean[""ProofArtifact: Lean Proof Database ~6.5M lines""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Formal Verification Pipeline bridging natural language proof goals to machine-checked Lean proof artifacts.*

Sources: `[cases/en/alphaproof-code-signal-machine-code-security-verification.md:7-11]()`

---

## Constant Fingerprinting and Cross-Checking

Feature recovery often requires distinguishing generic forwarding wrappers from computation logic via constant fingerprinting and cross-compilation oracle analysis. A notable methodology is documented in `ahmet-goker-rea-ghidra-zlib-adler32-crosscheck`, where zlib's Adler-32 constants (`65521`) are matched across assembly implementations to rectify decompiler return-type misclassifications `[categories/algorithms.md:39-40]()`.

Sources: `[categories/algorithms.md:39-40]()`

---

## Trading-Rule Extraction and Quantitative Logic

Quantitative reverse engineering includes inferring decision boundaries and trading rules from historical trade execution logs. The `helicerat` Opus builder/breaker study implements a dual-agent structure where a builder agent induces rule candidates from historical `SPY` trades while a breaker agent tests generalization against sealed years and out-of-sample exchange-traded funds (`QQQ`, `IWM`) `[cases/en/helicerat-opus-trade-rule-builder-breaker-study.md:7-11]`.

Sources: `[cases/en/helicerat-opus-trade-rule-builder-breaker-study.md:7-11]()`

---

# Page: Case Study Corpus

# Case Study Corpus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/craft-anything-agent-study-rebuild-compare-report.md](cases/craft-anything-agent-study-rebuild-compare-report.md)
- [cases/en/craft-anything-agent-study-rebuild-compare-report.md](cases/en/craft-anything-agent-study-rebuild-compare-report.md)
- [cases/en/rea-video-shot-breakdown-rebuild-report.md](cases/en/rea-video-shot-breakdown-rebuild-report.md)
- [cases/rea-video-shot-breakdown-rebuild-report.md](cases/rea-video-shot-breakdown-rebuild-report.md)

</details>



This page provides a high-level overview of the `cases/` directory, which houses the core content of this repository. It describes the structure and volume of the case studies, the common elements found within each case document, and recurring themes in the reverse-engineering methodologies documented. For detailed information on each sub-topic, please refer to the linked child pages.

The `cases/` directory contains 4146 files, organized into bilingual pairs (e.g., `cases/<id>.md` and `cases/en/<id>.md`). These files are generated from the canonical `data/cases.json` file by the build pipeline [scripts/build.py]().

## Anatomy of a Case Document

Each case document in the `cases/` and `cases/en/` directories follows a consistent generated structure. This structure includes a category line, a stage indicator, a detailed description of the case, metadata presented as bullet points, a list of sources, and cross-language footer links for navigation. This standardized format ensures that information is presented uniformly across all case studies, facilitating easier consumption and comparison.

For details, see [Anatomy of a Case Document](#4.1).

Sources:
- [cases/rea-video-shot-breakdown-rebuild-report.md:1-68]()
- [cases/en/rea-video-shot-breakdown-rebuild-report.md:1-68]()

## REA Workflows and Tooling Patterns

The case studies frequently highlight common workflows and tooling patterns employed in AI-assisted reverse engineering (REA). These include the use of REA CLI/MCP (Machine Control Protocol) for orchestrating tasks, bridges to established reverse engineering tools like Ghidra and IDA Pro, and methodologies such as Reader-Builder isolation. The corpus also documents the application of compiler oracles and cleanroom rebuild techniques, which are crucial for verifying reverse-engineered artifacts.

For details, see [REA Workflows and Tooling Patterns](#4.2).

Sources:
- [cases/craft-anything-agent-study-rebuild-compare-report.md:7-11]()
- [cases/en/craft-anything-agent-study-rebuild-compare-report.md:7-11]()

## Multimodal and Prompt Reconstruction Cases

A significant portion of the case studies focuses on multimodal reverse engineering, particularly prompt reconstruction from video and image data. This includes series like Muse and Seedance, shot breakdowns, and exploded-view renders. These cases often involve complex processes to infer the original prompts or creative inputs used to generate the media, along with discussions on the caveats and verification challenges inherent in such reconstructions.

For details, see [Multimodal and Prompt Reconstruction Cases](#4.3).

### Diagram: Multimodal REA Workflow Overview

```mermaid
graph TD
    A["Input Media (Video/Image)"] --> B{{"Feature Extraction"}};
    B --> C["Visual Cues"];
    B --> D["Audio Cues"];
    B --> E["Metadata (if available)"];
    C --> F{"Prompt Inference Engine"};
    D --> F;
    E --> F;
    F --> G["Candidate Prompts"];
    G --> H{"Verification & Refinement"};
    H --> I["Reconstructed Prompt"];
    I --> J["Generated Output (for comparison)"];
    J --> K{"Comparison & Validation"};
    K --> H;
```
Sources:
- [cases/rea-video-shot-breakdown-rebuild-report.md:7-26]()
- [cases/en/rea-video-shot-breakdown-rebuild-report.md:7-26]()

## Legal, Ethical and Disputed Cases

The corpus also documents cases with legal, ethical, or disputed aspects. This includes instances involving cease-and-desist orders, allegations of intellectual property infringement, model refusals, and tests against policy boundaries. These cases provide valuable insights into the real-world implications and challenges of AI-assisted reverse engineering, highlighting the need for careful consideration of legal and ethical frameworks.

For details, see [Legal, Ethical and Disputed Cases](#4.4).

Sources:
- No specific file content provided for this section, but it is a defined child page.

---

# Page: Anatomy of a Case Document

# Anatomy of a Case Document

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/airpods3-claude-remotehid-linux-head-mouse-report.md](cases/airpods3-claude-remotehid-linux-head-mouse-report.md)
- [cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md](cases/en/airpods3-claude-remotehid-linux-head-mouse-report.md)
- [cases/en/zulali-32year-jeep-claude-control-report.md](cases/en/zulali-32year-jeep-claude-control-report.md)
- [cases/zulali-32year-jeep-claude-control-report.md](cases/zulali-32year-jeep-claude-control-report.md)
- [data/cases.json](data/cases.json)

</details>



## Purpose and Scope
This page details the structural layout, semantic components, and rendering pipeline of individual case documents within the `awesome-REA-cases` repository. Specifically, it examines how records stored in canonical JSON format (`data/cases.json`) are translated into bilingual Markdown files (`cases/<id>.md` and `cases/en/<id>.md`). Understanding this anatomy is essential for contributors adding new reverse-engineering cases or writing tooling that consumes the case corpus.

Sources: [data/cases.json:1-18](), [cases/zulali-32year-jeep-claude-control-report.md:1-31]()

---

## Document Structure and Layout

Each rendered case document follows a strict structural schema to ensure consistency across the thousands of entries in the corpus. A case markdown file comprises six distinct logical zones:

1. **Title Header**: A Markdown H1 (`#`) reflecting the case title.
2. **Metadata Header block**: Category line, record date, and verification stage.
3. **Descriptive Body**: Detailed technical prose explaining the reverse-engineering context, AI involvement, limitations, and verification status.
4. **Metrics / Sealed Notes**: Inline mentions of social metrics (likes, views, reposts) or snapshot caveats.
5. **Sources Section**: An H2 (`## Sources`) header followed by an unordered list of external URL references with descriptive labels.
6. **Footer Navigation**: Cross-language links and relative links back to index and category pages.

Below is an illustration of how raw JSON fields map onto the rendered Markdown layout, bridging the Natural Language specification space to the underlying code generation entities.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Title["Case Title"]
        Category["Category & REA Tag"]
        Body["Description & Caveats"]
        Refs["Source URLs & Labels"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        JSONRecord["data/cases.json"]
        BuildScript["scripts/build.py:detail()"]
        MarkdownOut["cases/<id>.md"]
    end

        JSONRecord -->|Parsed by| BuildScript
        BuildScript -->|Emits Markdown| MarkdownOut
        Title -->|Maps to| JSONRecord
        Category -->|Maps to| JSONRecord
        Body -->|Maps to| JSONRecord
        Refs -->|Maps to| JSONRecord
```

Sources: [data/cases.json:1-18](), [cases/zulali-32year-jeep-claude-control-report.md:1-31]()

---

## Core Markdown Elements

The rendering output maintains strict formatting conventions. The following table outlines each structural component of a case document, its Markdown representation, and its origin in the data model.

| Component | Markdown Syntax / Example | Data Model Field | Purpose |
| :--- | :--- | :--- | :--- |
| **Title** | `# 32年Jeep：SCI诊断...` | `title` / `en.title` | Primary heading for the case study. |
| **Category Line** | `分类：硬件与设备互通 · 其他 AI 逆向` | `category`, `rea` | Classifies the domain and AI dependency type. |
| **Record Date** | `记录日期：2026-11-11` | `snapshot_date` | Timestamp indicating when the case was captured. |
| **Stage** | `阶段：待验证` | `status` | Epistemic verification tier (`unverified`, `analysis-test`, etc.). |
| **Body Paragraphs** | Narrative prose blocks | `description` / `en.description` | Detailed technical breakdown of the reversing process. |
| **Sources** | `- [Label](URL)` | `sources` / `en.source_labels` | Verifiable external references and links. |
| **Footer Links** | `[English](en/...) \| [返回目录](...)` | Generated dynamically | Bilingual cross-linking and navigation. |

Sources: [data/cases.json:1-17](), [cases/zulali-32year-jeep-claude-control-report.md:1-31]()

---

## Data Flow and Rendering Pipeline

Case documents are never edited directly as raw Markdown. Instead, they are generated programmatically from the centralized JSON database located at `data/cases.json`. 

The data flow from raw data entries to localized Markdown output files is represented below:

```mermaid
graph TD
    subgraph DataSpace ["Data Storage Space"]
        JFile["data/cases.json"]
    end

    subgraph RendererEngine ["Rendering Engine Space"]
        BuildPy["scripts/build.py"]
        DetailFunc["detail() function"]
        EngDetailFunc["english_detail() function"]
    end

    subgraph FileSystemSpace ["File System Space"]
        ZHFile["cases/<id>.md"]
        ENFile["cases/en/<id>.md"]
    end

        JFile -->|Read array| BuildPy
        BuildPy -->|Invokes| DetailFunc
        BuildPy -->|Invokes| EngDetailFunc
        DetailFunc -->|Writes zh-CN| ZHFile
        EngDetailFunc -->|Writes en| ENFile
```

Sources: [data/cases.json:1-18](), [cases/en/zulali-32year-jeep-claude-control-report.md:1-31]()

---

## Cross-Language Mirroring and Footer Links

To maintain parity between the Chinese and English corpora, every case document concludes with a standardized footer containing relative links to its localized counterpart, the category index, and the global index or README.

For instance, a Chinese case file includes a footer structured like this:
```markdown
[English](en/zulali-32year-jeep-claude-control-report.md) | [返回目录](../README.zh-CN.md)
```
[cases/zulali-32year-jeep-claude-control-report.md:31-31]()

Conversely, the English counterpart (`cases/en/<id>.md`) includes footer links pointing back to the Chinese version, the editor picks root, the full English index, and the category-specific page:
```markdown
[中文](../zulali-32year-jeep-claude-control-report.md) | [Back to editor picks](../../README.md) | [Full index](../../INDEX.en.md) | [Category](../../categories/en/hardware.md)
```
[cases/en/zulali-32year-jeep-claude-control-report.md:31-31]()

Sources: [cases/zulali-32year-jeep-claude-control-report.md:31-31](), [cases/en/zulali-32year-jeep-claude-control-report.md:31-31]()

---

# Page: REA Workflows and Tooling Patterns

# REA Workflows and Tooling Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/craft-anything-agent-study-rebuild-compare-report.md](cases/craft-anything-agent-study-rebuild-compare-report.md)
- [cases/en/assembly-block-source-aware-pseudocode-debugging-idea.md](cases/en/assembly-block-source-aware-pseudocode-debugging-idea.md)
- [cases/en/craft-anything-agent-study-rebuild-compare-report.md](cases/en/craft-anything-agent-study-rebuild-compare-report.md)
- [cases/en/lasik-bla-static-deblinding-cli-mcp.md](cases/en/lasik-bla-static-deblinding-cli-mcp.md)
- [cases/en/zero-security-labs-multimodel-reversing-harness.md](cases/en/zero-security-labs-multimodel-reversing-harness.md)
- [cases/zero-security-labs-multimodel-reversing-harness.md](cases/zero-security-labs-multimodel-reversing-harness.md)

</details>



## Purpose and Scope
This leaf page details the Reverse-Engineering Agent (REA) workflows, Model Context Protocol (MCP) integrations, disassembler bridge architectures, Reader-Builder isolation patterns, and cleanroom rebuild methodologies documented across the case corpus of `awesome-REA-cases`. It bridges high-level agentic reverse-engineering concepts to the concrete toolchains, system configurations, and verification boundaries analyzed in the repository cases.

Sources: [cases/en/craft-anything-agent-study-rebuild-compare-report.md:1-28](), [cases/en/lasik-bla-static-deblinding-cli-mcp.md:1-25]()

---

## 1. REA CLI and Model Context Protocol (MCP) Tooling Integration

Modern REA toolchains (such as Rust-based workbench implementations evaluated in the corpus) expose hundreds of specialized CLI and MCP capabilities to large language models [cases/en/craft-anything-agent-study-rebuild-compare-report.md:7-17](). These tools are typically partitioned into permission tiers:
- **External-Observation Tools**: Default allowlists (e.g., 107 observation tools) that capture visitor-visible interfaces, user UI trees, window properties, and static assets without inspecting internal binaries [cases/en/craft-anything-agent-study-rebuild-compare-report.md:9-17]().
- **Deep Analysis Tools**: Advanced binary inspection capabilities (requiring explicit flags like `--deep`) that invoke decompilers and symbol extractors to process load commands, imports, and cargo dependencies [cases/en/craft-anything-agent-study-rebuild-compare-report.md:9-17]().
- **Restricted Engines**: Sandbox or restricted MCP configurations that disable raw machine execution or network egress when performing behavioral regression tasks [cases/en/craft-anything-agent-study-rebuild-compare-report.md:13-29]().

### Diagram: REA CLI/MCP Tool Hierarchy and Permission Enforcement

```mermaid
graph TD
    UserQuery["User Command Input"] --> CLI["CLI Router"]
    CLI --> CheckMode{"Analysis Mode"}
    CheckMode -->|"Clean Room Mode"| ObsTools["External Observation Tools (Allowlist)"]
    CheckMode -->|"Deep Analysis Mode"| DeepTools["Deep Binary Analysis Tools (--deep)"]
    ObsTools --> UIViewer["UI Tree & Visual Capture"]
    ObsTools --> NetworkScope["Restricted Network Engine"]
    DeepTools --> SymExtract["Symbol Extractor & Cargo Dependencies"]
    DeepTools --> DisassemblerBridge["Ghidra/Angr MCP Bridge"]
```
*Sources: [cases/en/craft-anything-agent-study-rebuild-compare-report.md:7-18](), [cases/en/zero-security-labs-multimodel-reversing-harness.md:7-10]()*

Sources: [cases/en/craft-anything-agent-study-rebuild-compare-report.md:7-20](), [cases/en/zero-security-labs-multimodel-reversing-harness.md:7-11]()

---

## 2. Ghidra/IDA MCP Bridges and Static Analysis Embedding

Complex multi-model harnesses (such as `0securitylabs` project 0 or agentic workbenches) embed disassembler frameworks—specifically wrapping `Ghidra`, `angr`, and `AFL++`—inside an `0verse` or equivalent MCP encapsulation layer [cases/en/zero-security-labs-multimodel-reversing-harness.md:9-10](). 

Key architectural traits of these bridges include:
- **Asynchronous Tool Dispatch**: Exposing disassembler primitives through JSON-RPC or MCP tool declarations so that agents can query cross-references, function signatures, and control flow graphs programmatically.
- **Multi-Model Orchestration**: Allowing diverse upstream models (OpenAI, Anthropic, DeepSeek, Kimi, GLM, Grok) to query shared static analysis session state [cases/en/zero-security-labs-multimodel-reversing-harness.md:9-10]().
- **Evidence Grading**: Classifying findings from raw candidate assertions to impact-proven vulnerabilities via multi-turn validation loops [cases/en/zero-security-labs-multimodel-reversing-harness.md:9-13]().

Sources: [cases/en/zero-security-labs-multimodel-reversing-harness.md:7-13]()

---

## 3. Reader-Builder Isolation and Static De-blinding

To counter Blind LLM Agent (BLA) hardening techniques—where targets inject opaque control flows, unreachable decoys, and model-steering text—toolchains like LASIK implement **Reader-Builder Isolation** and static de-blinding [cases/en/lasik-bla-static-deblinding-cli-mcp.md:7-11]().

### Architectural Mechanisms
- **Static Token Reduction**: Stripping binary padding, shipped keys, dead code, and BLA decoys prior to agent ingestion, compressing inputs (e.g., shrinking massive token footprints across WASM/native binaries) [cases/en/lasik-bla-static-deblinding-cli-mcp.md:11-13]().
- **Soundness Preservation**: Utilizing sound AST/code transformation passes (as verified in test suites like `tests/soundness.test.ts`) to ensure parameters, aliased mutations, JSX components, and vital control paths are not destructively altered [cases/en/lasik-bla-static-deblinding-cli-mcp.md:13-14]().

### Diagram: Reader-Builder Static De-blinding Pipeline

```mermaid
graph TD
    RawTarget["Obfuscated Binary / BLA Target"] --> Ingestion["LASIK Static Ingestion Layer"]
    Ingestion --> DecoyRemoval["Opaque Condition & Decoy Stripping"]
    DecoyRemoval --> TokenReduction["Token Footprint Reduction"]
    TokenReduction --> SoundnessCheck["Soundness Assertion (tests/soundness.test.ts)"]
    SoundnessCheck --> CleanOutput["Cleaned Code Artifact for REA Consumption"]
```
*Sources: [cases/en/lasik-bla-static-deblinding-cli-mcp.md:7-14]()*

Sources: [cases/en/lasik-bla-static-deblinding-cli-mcp.md:7-15]()

---

## 4. Compiler Oracles and Cleanroom Rebuild Methodology

Rebuild workflows depend heavily on iterative build-check-compare loops. As documented in the study of workbenches like Craft Anything, the typical pipeline moves from observation to generation, and finally to verification [cases/en/craft-anything-agent-study-rebuild-compare-report.md:7-12]().

### Methodological Boundaries and Limitations
- **Clean Room Definition**: In the context of these workflows, "Clean room" designates a restricted operational mode focusing exclusively on visitor-visible interfaces and user-level imagery/descriptions rather than internal binary layouts. It does not constitute a formal legal certification or an OS-level sandbox [cases/en/craft-anything-agent-study-rebuild-compare-report.md:9-11]().
- **Likeness vs. Functional Equivalence**: High visual similarity scores (e.g., multi-width SSIM comparisons) or generated self-test suites do not automatically validate complete game logic, backend parity, or systemic functional correctness [cases/en/craft-anything-agent-study-rebuild-compare-report.md:11-21]().
- **Agent Stability**: Long-running desktop and CLI agents frequently encounter execution stalls or output freezes, requiring manual intervention, session restarts, or process resumption during complex IDE/Studio integrations [cases/en/craft-anything-agent-study-rebuild-compare-report.md:15-16]().

Sources: [cases/en/craft-anything-agent-study-rebuild-compare-report.md:7-27]()

---

# Page: Multimodal and Prompt Reconstruction Cases

# Multimodal and Prompt Reconstruction Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/claude-single-image-drone-exploded-animation-report.md](cases/claude-single-image-drone-exploded-animation-report.md)
- [cases/en/claude-single-image-drone-exploded-animation-report.md](cases/en/claude-single-image-drone-exploded-animation-report.md)
- [cases/en/hyperframes-rav-stripe-video-reconstruction.md](cases/en/hyperframes-rav-stripe-video-reconstruction.md)
- [cases/en/hypit-reference-video-semantic-workflow-rebuild.md](cases/en/hypit-reference-video-semantic-workflow-rebuild.md)
- [cases/en/mollick-fable-usb-light-keyboard-six-games-report.md](cases/en/mollick-fable-usb-light-keyboard-six-games-report.md)
- [cases/en/openmontage-reference-edit-transformer-ten-second-idea.md](cases/en/openmontage-reference-edit-transformer-ten-second-idea.md)
- [cases/en/rea-video-shot-breakdown-rebuild-report.md](cases/en/rea-video-shot-breakdown-rebuild-report.md)
- [cases/en/reverse-engineering-technique-13-domain-agent-context.md](cases/en/reverse-engineering-technique-13-domain-agent-context.md)
- [cases/en/sebaaltonen-codex-vulkan-bda-shader-compiler-report.md](cases/en/sebaaltonen-codex-vulkan-bda-shader-compiler-report.md)
- [cases/hyperframes-rav-stripe-video-reconstruction.md](cases/hyperframes-rav-stripe-video-reconstruction.md)
- [cases/hypit-reference-video-semantic-workflow-rebuild.md](cases/hypit-reference-video-semantic-workflow-rebuild.md)
- [cases/javy-muse-buffer-posting-hq-study.md](cases/javy-muse-buffer-posting-hq-study.md)
- [cases/openmontage-reference-edit-transformer-ten-second-idea.md](cases/openmontage-reference-edit-transformer-ten-second-idea.md)
- [cases/rea-video-shot-breakdown-rebuild-report.md](cases/rea-video-shot-breakdown-rebuild-report.md)

</details>



## Purpose and Scope

Section 4.3 of the `awesome-REA-cases` registry catalogs and examines AI-assisted multimodal reverse-engineering cases. Specifically, this covers video and image prompt reverse-engineering pipelines, shot-by-shot production breakdowns, semantic workflow generation (e.g., Muse, Hypit, HyperFrames / `reverse-any-video`, and REA-VIDEO), and single-image 3D/exploded-view rendering [cases/rea-video-shot-breakdown-rebuild-report.md:1-7] [cases/hypit-reference-video-semantic-workflow-rebuild.md:1-8] [cases/hyperframes-rav-stripe-video-reconstruction.md:1-8] [cases/claude-single-image-drone-exploded-animation-report.md:1-7]. 

Unlike traditional software decompilation targeting binaries or bytecode, multimodal reverse engineering reconstructs *generation specifications*, production topologies, and semantic workflows from observable audiovisual or visual artifacts. This page details the data flows, methodology frameworks, tool comparisons, and strict verification caveats recorded in the corpus.

---

## Multimodal Taxonomy and Analysis Dimensions

The corpus categorizes multimodal reverse-engineering artifacts into four primary structural dimensions:

| Dimension | Target Artifacts | Primary Analysis Goal | Representative Cases |
| :--- | :--- | :--- | :--- |
| **Shot-by-Shot Breakdown** | TikToks, promos, UGC, ad films | Classify production origin (filmed vs. AI vs. 3D vs. code), camera motion, lighting, and cut points [cases/rea-video-shot-breakdown-rebuild-report.md:7-15] | `rea-video` [cases/rea-video-shot-breakdown-rebuild-report.md:1-11] |
| **Semantic Workflow Rebuild** | Structured video references | Convert narrative beats, captions, B-roll, and effects into word-anchored workflows (e.g., SVML) [cases/hypit-reference-video-semantic-workflow-rebuild.md:1-9] | `hypit` [cases/hypit-reference-video-semantic-workflow-rebuild.md:1-10], `Muse` [cases/javy-muse-buffer-posting-hq-study.md:1-10] |
| **Automated Video Remake** | Launch videos, marketing clips | Perform one-shot or multi-step reconstruction generating editable projects or matched frame streams [cases/hyperframes-rav-stripe-video-reconstruction.md:1-10] | `HyperFrames RAV` [cases/hyperframes-rav-stripe-video-reconstruction.md:1-10] |
| **Visual-to-3D / Exploded View** | Product photographs, hardware specs | Reconstruct complete 3D assets and script programmatic exploded animations from a single image [cases/claude-single-image-drone-exploded-animation-report.md:1-8] | Drone Exploded Animation [cases/claude-single-image-drone-exploded-animation-report.md:1-8] |

Sources: [cases/rea-video-shot-breakdown-rebuild-report.md:1-15] [cases/hypit-reference-video-semantic-workflow-rebuild.md:1-10] [cases/hyperframes-rav-stripe-video-reconstruction.md:1-10] [cases/claude-single-image-drone-exploded-animation-report.md:1-8] [cases/javy-muse-buffer-posting-hq-study.md:1-10]

---

## Architecture: Natural Language Space to Code Entity Space

To transition from high-level user intentions ("reverse this video") to executable tasks, multimodal agents execute structured pipelines. The following diagram illustrates how natural language inputs and visual data flow into concrete parsing modules, intermediate specification formats, and final rendering entities.

```mermaid
graph TD
    UserQuery["UserNaturalLanguageInput"] --> AgentOrchestrator["CodingAgentOrchestrator"]
    VideoInput["RawReferenceVideoOrImage"] --> VisualParser["ShotAndFeatureExtractor"]
    
    AgentOrchestrator --> VisualParser
    VisualParser --> IntermediateSchema["SVMLOrReportHTMLGenerator"]
    
    IntermediateSchema --> ScriptEntity["RemotionScriptOrThreeJSAsset"]
    IntermediateSchema --> MetadataEntity["ThirteenDomainMetadataFields"]
    
    ScriptEntity --> HeadlessRenderer["HeadlessChromiumRenderer"]
    MetadataEntity --> ValidationEngine["ConfidenceAndOriginClassifier"]
```
*Figure 1: Data flow bridging natural language directives to codebase generation entities.*

Sources: [cases/rea-video-shot-breakdown-rebuild-report.md:7-16] [cases/hypit-reference-video-semantic-workflow-rebuild.md:7-15]

---

## Tooling Implementation Patterns

### REA-VIDEO and Shot Decomposition Workflows
The `rea-video` architecture (`JuneYaooo/rea-video`) utilizes local coding agents (`Claude Code`, `Codex`) alongside vision services (`Gemini`, `Doubao`) to ingest raw video files and output structured evidence (`report.html`) [cases/rea-video-shot-breakdown-rebuild-report.md:7-13]. 

Key implementation characteristics include:
* **Duration-Weighted Origin Classification**: Segments shots to compute statistical ratios of live-action versus AI-generated versus 3D-rendered durations [cases/rea-video-shot-breakdown-rebuild-report.md:13-15].
* **Artifact Mitigation**: Accounts for platform transcoding (e.g., WeChat, TikTok) which strips sensor noise and C2PA / GB 45438 metadata [cases/rea-video-shot-breakdown-rebuild-report.md:9-15].
* **Execution Prerequisites**: Requires `ffmpeg`, Python 3.10+, and configured API keys for vision-language models [cases/rea-video-shot-breakdown-rebuild-report.md:13].

### Hypit and Semantic Workflow Specifications
`Hypit` (`hypit-ai/hypit`) shifts video reconstruction away from absolute second-based timelines to word-anchored semantic specifications using SVML (Structured Video Markup Language) [cases/hypit-reference-video-semantic-workflow-rebuild.md:7-9]. 

The ingestion and rendering flow is mapped below:

```mermaid
graph TD
    YouTubeTikTokRef["YouTubeTikTokReference"] --> AgentScraper["CodingAgentParser"]
    AgentScraper --> SVMLSource["SVMLMarkupSource"]
    
    SVMLSource --> WordAnchorEngine["WordAnchoredTimelineMapper"]
    WordAnchorEngine --> BrollAllocator["B1RollTaskAllocator"]
    
    BrollAllocator --> ChromiumEngine["HeadlessChromiumRenderer"]
    ChromiumEngine --> EditableWorkflow["EditableWorkflowOutput"]
```
*Figure 2: Semantic workflow generation pipeline mapping reference inputs to SVML entities.*

Sources: [cases/hypit-reference-video-semantic-workflow-rebuild.md:7-11]

---

## Verification Caveats and Epistemic Limits

A core finding across the registry's multimodal corpus is the strict separation between *feature analysis* and *exact prompt/asset recovery*. The corpus highlights several recurring verification boundaries:

1. **Prompt Inferences vs. Original Prompts**: Tools like `rea-video` and `Hypit` infer generation prompts via visual-language model inspection. These inferred prompts represent functional semantic approximations rather than the original secret prompts used by creators [cases/rea-video-shot-breakdown-rebuild-report.md:9-25].
2. **One-Shot Claims vs. Iterative Tuning**: Claims of "1-shot reconstruction" (such as HyperFrames / `reverse-any-video` Stripe video rebuilds) often abstract away prep work, prompt tweaking, manual alignment, and asset substitutions [cases/hyperframes-rav-stripe-video-reconstruction.md:7-15].
3. **Detection Accuracy Variances**: Independent competitor testing (e.g., `reverse-any-video` versus `rea-video`) reveals discrepancies in cut-point precision, classification of live footage as AI, and processing times (ranging from seconds to over 20 minutes depending on resolution and backend keys) [cases/rea-video-shot-breakdown-rebuild-report.md:19-21].
4. **Licensing and Metered Services**: Open-source licenses (e.g., Apache-2.0) cover analysis codebases but do not grant rights to copyrighted reference footage, background music, actor likenesses, or commercial model API usage fees [cases/rea-video-shot-breakdown-rebuild-report.md:11-13] [cases/hypit-reference-video-semantic-workflow-rebuild.md:9-10].

Sources: [cases/rea-video-shot-breakdown-rebuild-report.md:9-26] [cases/hypit-reference-video-semantic-workflow-rebuild.md:9-13] [cases/hyperframes-rav-stripe-video-reconstruction.md:7-16]

---

# Page: Legal, Ethical and Disputed Cases

# Legal, Ethical and Disputed Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cases/claroty-danfoss-sonnet-known-bug-recreation-report.md](cases/claroty-danfoss-sonnet-known-bug-recreation-report.md)
- [cases/dark-souls-ps2-homebrew-ai-secondary-report.md](cases/dark-souls-ps2-homebrew-ai-secondary-report.md)
- [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md](cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md)
- [cases/en/dark-souls-ps2-homebrew-ai-secondary-report.md](cases/en/dark-souls-ps2-homebrew-ai-secondary-report.md)
- [cases/en/football-manager-ai-paywall-mods-community-allegation.md](cases/en/football-manager-ai-paywall-mods-community-allegation.md)
- [cases/en/hangar-reference-claude-clone-method-dispute.md](cases/en/hangar-reference-claude-clone-method-dispute.md)
- [cases/en/joel-carpenter-divoom-pixoo-chatgpt-mcp.md](cases/en/joel-carpenter-divoom-pixoo-chatgpt-mcp.md)
- [cases/en/kevin-theo-lg-webos-rental-reset-playready.md](cases/en/kevin-theo-lg-webos-rental-reset-playready.md)
- [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md](cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md)
- [cases/kevin-theo-lg-webos-rental-reset-playready.md](cases/kevin-theo-lg-webos-rental-reset-playready.md)
- [cases/vino-displaylink-rust-ai-driver-cease-desist-report.md](cases/vino-displaylink-rust-ai-driver-cease-desist-report.md)

</details>



## Purpose and Scope

Section 4.4 of the `awesome-REA-cases` corpus documents legal notices, cease-and-desist threats, vendor allegations, model policy-boundary tests, and community method disputes. Because AI-assisted reverse engineering (REA) often operates at the edges of proprietary protocols, firmware dumps, and commercial software boundaries, the corpus captures reports where legal friction, unverified vendor claims, or methodological definitions are actively contested. 

Records in this section are maintained under strict epistemic boundaries—categorized primarily as unverified or in-progress reports (`Stage: Needs verification`) to separate secondary social media transmissions, unconfirmed legal threats, and commercial accusations from verified, reproducible engineering feats [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-14](), [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:1-14]().

Sources: `[cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-25]()`, `[cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:1-34]()`

---

## Corpus Taxonomy of Legal, Ethical and Disputed Reports

The legal and ethical cases in the corpus span several distinct operational categories:

1. **Cease-and-Desist and Legal Threats**: Reports where open-source developers or researchers are alleged to have received formal or informal legal pressure from hardware/software vendors regarding AI-assisted protocol research or driver reimplementation [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-18]().
2. **Vulnerability Recreations and Security Disclosures**: Investigations where LLMs (such as Claude Sonnet or GLM variants) are used to recreate known bugs from public research or analyze captured network requests against industrial control firmware, raising questions about automated exploit scaling [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:7-16]().
3. **Commercial Paywall and Monetization Allegations**: Community claims regarding third parties commercializing AI-generated reverse-engineering plugins or mods for commercial titles [cases/en/football-manager-ai-paywall-mods-community-allegation.md:7-11]().
4. **Methodological Boundaries and Definition Disputes**: Debates among developers on whether referencing UI layouts, interface cloning, or design specifications using AI tools constitutes "reverse engineering" or standard greenfield development [cases/en/hangar-reference-claude-clone-method-dispute.md:7-10]().

Sources: `[cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-18]`, `[cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:7-16]`, `[cases/en/football-manager-ai-paywall-mods-community-allegation.md:7-11]`, `[cases/en/hangar-reference-claude-clone-method-dispute.md:7-10]`

---

## Natural Language Space to Code Entity Space: Disputed Case Processing

To bridge natural language reports of legal/ethical disputes to concrete codebase entities, the following diagram maps social/report identifiers (such as vendor notices or platform claims) to the build system functions and file structures inside `scripts/build.py` and `data/cases.json`.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A1["SynapticsCeaseAndDesistNotice"]
        A2["ClarotySonnetBugRecreation"]
        A3["KadeitoModAllegation"]
    end

    subgraph "Data_Model_Space"
        B1["casesJsonRecord"]
        B2["BilingualMarkdownFiles"]
    end

    subgraph "Code_Entity_Space"
        C1["scripts_build_validate_func"]
        C2["scripts_build_render_func"]
        C3["scripts_build_detail_func"]
    end

    A1 -->|"JSON Entry"| B1
    A2 -->|"JSON Entry"| B1
    A3 -->|"JSON Entry"| B1
    
    B1 -->|"Source Array"| C1
    C1 -->|"Pass/Fail"| C2
    C2 -->|"Generate"| B2
    B2 -->|"Markdown Output"| C3

    style A1 fill:#none,stroke:#333,stroke-width:2px
    style C1 fill:#none,stroke:#333,stroke-width:2px
```

Sources: `[cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-26]`, `[cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:1-35]`, `[cases/en/football-manager-ai-paywall-mods-community-allegation.md:1-21]`

---

## Detailed Analysis of Notable Disputed Cases

### 1. Vino DisplayLink Driver and Synaptics Cease-and-Desist Report
* **Case ID / File**: `vino-displaylink-rust-ai-driver-cease-desist-report` [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-25]()
* **Summary**: Tracks secondary social reports claiming Synaptics issued a cease-and-desist notice to an open-source DisplayLink driver developer utilizing Rust and Claude for protocol research [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:7-9](). Subsequent candidate reports added claims of conditional $25,000 demands for paperwork costs related to infringement explanations [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:11]().
* **Epistemic Limitations**: The corpus explicitly flags that original notices, legal texts, or developer repositories (such as matching Vino/DisplayLink GitHub repos) were not independently inspected. Threat of charges does not constitute adjudicated damages or established legal infringement [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:7-13]().

### 2. Danfoss Refrigeration Controller Bug Recreation and Sekoia Investigation
* **Case ID / File**: `claroty-danfoss-sonnet-known-bug-recreation-report` [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:1-34]()
* **Summary**: Covers Claroty / Team82 research utilizing Claude Sonnet to recreate known bugs in Danfoss refrigeration controllers, alongside Sekoia's subsequent investigations using LLMs (GLM / unnamed models) to analyze captured request payloads and public firmware [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:7-15]().
* **Epistemic Limitations**: Separates laboratory reproduction of known vulnerabilities from autonomous zero-day discovery. Notes that secondary reports associate captured honeypot request analysis with geopolitical threat actor attributions without proving autonomous AI execution of real-world attacks [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:11-15]().

### 3. Football Manager Paywalled-Mod Allegations
* **Case ID / File**: `football-manager-ai-paywall-mods-community-allegation` [cases/en/football-manager-ai-paywall-mods-community-allegation.md:1-20]()
* **Summary**: Documents community allegations by user `kadeito` regarding third-party developers utilizing AI models (attributed to Claude) to reverse engineer Sports Interactive's game structures and sell paywalled plugins for faces, stadiums, and kits [cases/en/football-manager-ai-paywall-mods-community-allegation.md:7-9]().
* **Epistemic Limitations**: Relies entirely on community discussion threads without storefront verification, code repository audits, or official developer statements [cases/en/football-manager-ai-paywall-mods-community-allegation.md:7-11]().

Sources: `[cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-26]`, `[cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:1-35]`, `[cases/en/football-manager-ai-paywall-mods-community-allegation.md:1-21]`

---

## Build Pipeline and Schema Validation for Disputed Entries

Legal and disputed entries must pass the same strict JSON validation and build pipeline as technical decompilation records. The processing flow for validating case records against schema constraints is illustrated below.

```mermaid
graph TD
    subgraph "Data_Sources"
        D1["data_cases_json"]
    end

    subgraph "Validation_Engine"
        V1["scripts_build_validate_func"]
        V2["scripts_build_render_func"]
    end

    subgraph "Output_Artifacts"
        O1["cases_markdown_files"]
        O2["index_and_category_files"]
    end

    D1 -->|"Load Records"| V1
    V1 -->|"Check Required Fields and Regex"| V2
    V2 -->|"Generate Bilingual Pages"| O1
    V2 -->|"Update Index Tables"| O2

    style D1 fill:#none,stroke:#333,stroke-width:2px
    style V1 fill:#none,stroke:#333,stroke-width:2px
    style O1 fill:#none,stroke:#333,stroke-width:2px
```

Sources: `[cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-26]`, `[cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:1-35]`

---

## Verification, Epistemic Boundaries, and Policy Constraints

Disputed cases often present severe verification challenges. The corpus enforces strict meta-rules for handling these records:
* **Separation of Transmissions from Proof**: A secondary tweet reporting a legal threat or threat amount is documented as a relay statement, not an established legal fact [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:9-13]().
* **Model Attribution Limits**: Where sources attribute code generation or analysis to specific models (e.g., Claude, GLM, Sonnet) without raw prompts or verifiable commit logs, the record maintains attribution strictly as reported claims rather than verified execution benchmarks [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:13](), [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:13-15]().
* **Staged Status Assignment**: Unverified legal or ethical claims are systematically tagged with `Stage: Needs verification` to prevent them from being indexed as confirmed clean-room engineering or verified exploit primitives [cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:5](), [cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:5]().

Sources: `[cases/en/vino-displaylink-rust-ai-driver-cease-desist-report.md:1-18]`, `[cases/en/claroty-danfoss-sonnet-known-bug-recreation-report.md:1-16]`

---

# Page: Contributing and Maintenance

# Contributing and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [README.md](README.md)

</details>



The purpose of this page is to provide a high-level overview of how cases are added, verified, and maintained within the `awesome-REA-cases` repository. It outlines the contribution lifecycle centered around `data/cases.json` and the maintenance procedures governed by documentation and automated workflows.

For comprehensive, step-by-step instructions and deep technical specifications, refer to the child pages:
- [Adding a Case](#5.1)
- [Maintenance Procedures and Editorial Selection](#5.2)

---

## 5.1 Adding a Case

Contributions to the repository begin by adding or modifying structured records in `data/cases.json` [INDEX.md:21-21](). Contributors provide bilingual metadata, source verification URLs, category assignments, and status flags. Once records are updated, the build pipeline (`scripts/build.py`) validates schema constraints, checks for duplicate source URLs, and automatically compiles individual Markdown files across categories and language variants.

For details on required fields, ID regex rules, HTTPS source constraints, and pull request verification checks, see [Adding a Case](#5.1).

Title: Adding and Validating Case Workflow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["AuthorContribution"] --> B["BilingualMetadata"]
    end
    subgraph "CodeEntitySpace"
    B --> C["data/cases.json"]
    C --> D["scripts/build.py:validate()"]
    D --> E["scripts/build.py:render()"]
    end
```

Sources: [INDEX.md:21-21](), [INDEX.en.md:23-23]()

---

## 5.2 Maintenance Procedures and Editorial Selection

Repository upkeep involves monitoring public reverse-engineering cases six times daily [INDEX.md:7-7](), curating editorial picks on the primary `README.md` [README.md:23-23](), and ensuring alignment with research collection scopes. Maintenance guidelines are documented in `MAINTENANCE.md` [INDEX.md:21-21](), detailing the procedures for automated deduplication, metric generation (`scripts/growth.py`), and structure conventions.

For details on the 6x-daily tracking cadence, editorial selection criteria, and maintenance workflows, see [Maintenance Procedures and Editorial Selection](#5.2).

Title: Maintenance and Tracking Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    F["DailyTrackingUpdates"] --> G["EditorialPicksSelection"]
    end
    subgraph "CodeEntitySpace"
    G --> H["MAINTENANCE.md"]
    H --> I["scripts/growth.py"]
    I --> J["assets/case-growth.en.svg"]
    end
```

Sources: [INDEX.md:7-7](), [INDEX.md:21-21](), [README.md:21-23]()

---

# Page: Adding a Case

# Adding a Case

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/cases.json](data/cases.json)

</details>



This leaf page details the end-to-end technical workflow for contributing and registering a new AI-assisted reverse-engineering case within `awesome-REA-cases`. It covers the canonical data schema in `data/cases.json`, bilingual requirements, source citation policies, execution of `scripts/build.py`, and the automated validation pipeline.

---

## 1. The Canonical Data Model (`data/cases.json`)

All cases in the repository are stored as JSON objects inside the canonical array database `data/cases.json` [data/cases.json:1-47](). There are no individual Markdown case files maintained by hand; every file under `cases/`, `cases/en/`, and `categories/` is programmatically generated.

A complete case entry requires strict adherence to top-level metadata fields and a nested English localization block (`en`) [data/cases.json:2-17]().

### Required Fields Schema Table

| Field Name | Type | Description | Example / Rule |
| :--- | :--- | :--- | :--- |
| `id` | String | Unique slug identifier used for filenames | `[a-z0-9-]+`, e.g., `nekko-doorbell-ota-ai-rtsp-recovery` [data/cases.json:3]() |
| `title` | String | Primary title (typically in Simplified Chinese) | `OTA故障门铃摄像头：...` [data/cases.json:4]() |
| `category` | String | Domain vertical identifier | `hardware`, `apps`, `games`, `algorithms` [data/cases.json:5]() |
| `rea` | String | REA integration classification | `rea`, `other-ai`, `unknown` [data/cases.json:5]() |
| `status` | String | Epistemic/verification status tag | `case`, `unverified`, `in-progress`, `analysis-test`, `related-project` [data/cases.json:5]() |
| `summary` | String | Concise executive summary | 1-2 sentences outlining the core claim [data/cases.json:6]() |
| `description` | String | Detailed technical breakdown | Paragraphs detailing methods, limitations, caveats [data/cases.json:7]() |
| `sources` | Array | List of source objects with `label` and `url` | Must use HTTPS links [data/cases.json:8]() |
| `snapshot_date` | String | Date of observation / report | `YYYY-MM-DD` format [data/cases.json:9]() |
| `metadata` | Array | Contextual footnotes, view counts, disclaimers | Array of strings [data/cases.json:10]() |
| `en` | Object | Nested English translation block | Required dictionary containing English equivalents [data/cases.json:11-17]() |

Sources: `data/cases.json` [data/cases.json:1-47]()

---

## 2. Bilingual Mirroring and Translation Rules

To support the bilingual nature of the registry, every Chinese field must have its precise semantic counterpart inside the `en` dictionary [data/cases.json:11-17](). 

```
+------------------------------------------------------------+
| data/cases.json (Raw JSON Source)                          |
|  - id, category, status                                    |
|  - title, summary, description, metadata (zh)              |
|  - en: { title, summary, description, metadata, ... }      |
+------------------------------------------------------------+
                              |
                              v
+------------------------------------------------------------+
| scripts/build.py Execution Engine                          |
|  - validates ID regex and schema                           |
|  - checks duplicate sources                                |
+------------------------------------------------------------+
             |                                  |
             v                                  v
+------------------------+        +------------------------+
| cases/<id>.md          |        | cases/en/<id>.md       |
| (Simplified Chinese)   |        | (English Translation)  |
+------------------------+        +------------------------+
```
*Figure 1: Bilingual data transformation pipeline from JSON to generated Markdown file pairs.*

Sources: `data/cases.json` [data/cases.json:11-17](), `scripts/build.py`

---

## 3. Source Requirements and Validation Logic

When adding a case, sources must satisfy strict verification criteria enforced by the validation functions inside `scripts/build.py`:

1. **HTTPS Protocol Enforcement**: All URLs in `sources[].url` must start with `https://`.
2. **Attribution Labels**: Every source URL must include an explicit `label` string describing the artifact, author, and timestamp [data/cases.json:8]().
3. **Duplicate-Source Detection**: `scripts/build.py` scans all case entries to prevent duplicate URL references across distinct cases, flagging collisions during `validate()`.
4. **Epistemic Boundaries**: Summaries and descriptions must clearly delineate author-reported claims from independently verified artifacts.

Sources: `data/cases.json` [data/cases.json:8](), `scripts/build.py`

---

## 4. Running the Build Script

Once `data/cases.json` is updated with the new case entry, the static site generator must be executed to regenerate all derived Markdown files and indexes.

```bash
# Run the builder in check mode (validates schema and exits non-zero on error)
python scripts/build.py --check

# Run full build generation across all categories and README files
python scripts/build.py
```

### Build Script Execution Flow

```
+-------------------+      +-------------------+      +-------------------+
| LoadCasesJson     | ---> | ValidateSchema    | ---> | RenderMarkdown    |
| [scripts/build.py]|      | [scripts/build.py]|      | [scripts/build.py]|
+-------------------+      +-------------------+      +-------------------+
                                                               |
                                      +------------------------+------------------------+
                                      |                        |                        |
                                      v                        v                        v
                            +-------------------+    +-------------------+    +-------------------+
                            | WriteCasesMd      |    | WriteCategoryMd   |    | WriteIndexAndReadme|
                            | [scripts/build.py]|    | [scripts/build.py]|    | [scripts/build.py]|
                            +-------------------+    +-------------------+    +-------------------+
```
*Figure 2: Execution sequence within `scripts/build.py` showing data validation and rendering stages.*

Sources: `scripts/build.py`

---

## 5. Issue Templates and Pull Request Checks

Contributors adding cases via GitHub must adhere to the repository's CI pipeline and review checks:

- **Unit Tests**: Automated test suites under `tests/test_build.py` and `tests/test_editorial.py` verify structural integrity and editorial guidelines.
- **Workflow Pipeline**: The GitHub Actions workflow defined in `.github/workflows/validate.yml` runs:
  1. `python scripts/build.py --check`
  2. `python -m unittest discover`
  3. `git diff --check` to catch trailing whitespaces or formatting anomalies.

Sources: `tests/test_build.py`, `.github/workflows/validate.yml`

---

# Page: Maintenance Procedures and Editorial Selection

# Maintenance Procedures and Editorial Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [data/case-growth.json](data/case-growth.json)

</details>



This page covers the maintenance workflows, 6x-daily tracking mechanics, editorial selection criteria for README highlights, and reference-structure conventions defined in `MAINTENANCE.md` and `research/reference-structure.md`.

---

## 1. Maintenance Cadence and Automation Procedures

The repository is maintained via automated triggers and documented operational procedures that execute six times daily. Maintenance tasks involve updating repository timestamps, recalculating aggregate metrics, appending growth totals, and refreshing bilingual README selections.

```mermaid
graph TD
    Trigger["ScheduledTrigger6xDaily"] --> RunBuild["scripts/build.py"]
    RunBuild --> UpdateMeta["UpdateTimestampHeaders"]
    RunBuild --> CheckCases["ValidateCaseSchemaAndSources"]
    RunBuild --> RenderMarkdown["RenderMarkdownFilesAndIndexes"]
    RenderMarkdown --> UpdateReadme["Update README.md & README.zh-CN.md"]
    
    subgraph "Code Entity Space"
      Trigger
      RunBuild
      UpdateMeta
      CheckCases
      RenderMarkdown
      UpdateReadme
    end
```

**Sources:** `[README.md:13-15]`, `[README.zh-CN.md:13-15]`

---

## 2. Growth Metrics and Tracking (`data/case-growth.json`)

Cumulative collection growth is tracked continuously using Git committer timestamps aligned with the `Asia/Shanghai` timezone (`UTC+8`). The dataset schema records daily totals, seed commit anchors, and calculation bases.

```mermaid
graph LR
    GitCommits["GitCommitterTimestamps"] --> GrowthScript["scripts/growth.py"]
    GrowthScript --> CaseGrowthJson["data/case-growth.json"]
    CaseGrowthJson --> RenderSvg["Generate case-growth.{en,zh}.svg"]
    RenderSvg --> ReadmeDisplay["README.md & README.zh-CN.md"]

    subgraph "Code Entity Space"
      GrowthScript
      CaseGrowthJson
      RenderSvg
      ReadmeDisplay
    end
```

### Schema Structure of `data/case-growth.json`

| Field | Type | Description |
| :--- | :--- | :--- |
| `timezone` | string | Operational timezone anchor (`Asia/Shanghai`) [data/case-growth.json:2]() |
| `basis` | string | Collection calculation logic using committer timestamps and partial days [data/case-growth.json:3]() |
| `seed_commit` | string | Initial commit hash serving as the growth baseline (`29c270bd...`) [data/case-growth.json:4]() |
| `daily` | array | Sequence of daily objects containing `date` string and `total` integer count [data/case-growth.json:5-130]() |

**Sources:** `[data/case-growth.json:1-131]`

---

## 3. Editorial Selection and Curation on READMEs

Editorial curation emphasizes binary evidence verification, security claim analysis, and preservation metrics. The front page features "Recent picks" (10 items) and "Classic cases" mapped across bilingual entry points (`README.md` and `README.zh-CN.md`).

```mermaid
graph TD
    EditorSelection["EditorialReviewBoard"] --> RecentPicks["README.md Recent Picks Section"]
    EditorSelection --> ClassicCases["README.md Classic Cases Section"]
    RecentPicks --> LinkEnCases["cases/en/*.md"]
    RecentPicks --> LinkZhCases["cases/*.md"]
    ClassicCases --> LegacyArchives["Archived Case References"]

    subgraph "Code Entity Space"
      RecentPicks
      ClassicCases
      LinkEnCases
      LinkZhCases
    end
```

### Recent Picks Structure in Bilingual READMEs

The curated recent picks table balances game preservation, hardware interoperability, and binary analysis:

| Index | Title & Target | Key Technical Focus | Status Tag |
| :--- | :--- | :--- | :--- |
| 1 | `alex09x-xref-serialized-status-writer-walkthrough.md` | Trace serialized keys to candidate writers | `Related project` [README.md:27]() |
| 2 | `hexgrab-powertoys-colorpicker-rea-study.md` | .NET 10 implementation, hotkey blind spots | `Analysis test` [README.md:28]() |
| 3 | `alphaproof-code-signal-machine-code-security-verification.md` | AI-written proofs against machine code specs | `Related project` [README.md:29]() |
| 4 | `airpods3-claude-remotehid-linux-head-mouse-report.md` | RemoteHID research, AirPods hardware checks | `Unverified here` [README.md:30]() |
| 5 | `zulali-32year-jeep-claude-control-report.md` | SCI diagnostics, fuel-trim sign correction | `Unverified here` [README.md:31]() |
| 6 | `destinity-timesplitters2-claude-native-pc-recompile.md` | MIPS-to-C++ porting, PCSX2 comparisons | `In progress` [README.md:32]() |
| 7 | `dx-ball-sound-pan.md` | Matching game functions, native VC4 build | `Project-tested reconstruction` [README.md:33]() |
| 8 | `mechwarrior3-rea-ghidra-modern-cpp-rebuild.md` | Ghidra C++ reconstruction, UDP networking | `In progress` [README.md:34]() |
| 9 | `lasik-bla-static-deblinding-cli-mcp.md` | Static CLI/MCP cleaning, CrackMe measures | `Analysis test` [README.md:35]() |
| 10 | `cyberbingym-stripped-binary-patch-agent-benchmark.md` | 100 real-bug tasks, binary patch evaluation | `Analysis test` [README.md:36]() |

**Sources:** `[README.md:23-48]`, `[README.zh-CN.md:23-48]`

---

## 4. Research and Reference-Structure Conventions

Reference structures follow strict epistemic boundaries and bounded evidence rules to maintain objectivity across automated scraping and manual curation.

### Evidence Cutoff and Snapshot Rules
- **Continuous Evidence Cutoff:** Historical cutoffs (e.g., October 15, 2026) establish baseline resolution limits, while newer cases continue under rolling collection rules [README.zh-CN.md:63]().
- **Partial Days:** The latest tracking day in `data/case-growth.json` is always treated as partial, finalized during the next 6x-daily maintenance window [data/case-growth.json:3]().
- **Licensing and Scope:** All files retain non-official project separation; original summaries and public links are curated under the MIT license without redistributing copyrighted binaries or keys [README.zh-CN.md:71-73]().

**Sources:** `[README.md:13-19]`, `[README.zh-CN.md:60-74]`, `[data/case-growth.json:1-5]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [categories/algorithms.md](categories/algorithms.md)
- [categories/apps.md](categories/apps.md)
- [categories/en/algorithms.md](categories/en/algorithms.md)
- [categories/en/apps.md](categories/en/apps.md)
- [data/cases.json](data/cases.json)

</details>



This page provides technical definitions and contextual explanations for repository-specific terms, tooling jargon, metadata schema attributes, verification statuses, and methodological concepts used across `awesome-REA-cases`. Every term is linked to its conceptual role and operational pointers within the codebase (such as `data/cases.json`, `INDEX.md`, and category indexes).

---

## 1. Core Tooling and Architecture Jargon

### REA (Reverse Engineer Anything)
* **Definition**: An AI-assisted reverse-engineering framework (`morluto/rea`) that provides CLI and Model Context Protocol (MCP) interfaces, enabling coding agents to invoke local reverse-engineering tools (like Ghidra, debuggers, and decompilers) programmatically `[INDEX.md:11-12]`.
* **Code/Data Pointer**: Referenced in case metadata fields and classification labels across `data/cases.json` [data/cases.json:5] and category registries like `categories/apps.md` [categories/apps.md:10].

### MCP (Model Context Protocol)
* **Definition**: An open standard protocol created by Anthropic that allows AI models and coding agents to securely connect to local data sources, development environments, and binary analysis harnesses.
* **Code/Data Pointer**: Cited in integration cases such as `zoth-studio-ghidramcp-agent-bridge` (`categories/apps.md:41`) and `0sec-zero-0verse-ai-binary-security-harness` (`categories/apps.md:11`).

### CLI (Command Line Interface)
* **Definition**: Text-based command-line execution interfaces utilized by agents (such as Codex CLI, Claude Code, or REA runner utilities) to interact with compilers, disassemblers, and test runners `[INDEX.md:11]`.
* **Code/Data Pointer**: Referenced in benchmark and harness evaluations like `locotir-nexo-stripped-game-binary-token-comparison` (`data/cases.json:41`).

### BLA (Binary Large Artifact / Binary Layered Analysis)
* **Definition**: Refers to large compiled binaries, obfuscated blobs, or static decoy structures that agents must parse, de-blind, or filter before performing semantic analysis `[categories/apps.md:13]`.
* **Code/Data Pointer**: Documented in analysis tools and fixtures such as `lasik-bla-static-deblinding-cli-mcp` (`categories/apps.md:13`) and `anti-bla-rea-static-decoy-recovery-tests` (`categories/apps.md:26`).

---

## 2. Rebuilding and Analysis Methodologies

### Cleanroom Rebuild
* **Definition**: A software engineering and reverse-engineering technique where functional specifications, behaviors, or interfaces are derived by one analysis process and reimplemented from scratch in another codebase to maintain intellectual property boundaries.
* **Code/Data Pointer**: Referenced in projects like `redivivus-diablo2-ghidra-agent-proposals` (`INDEX.md:60`) and `adobe-claude-artcraft-mcp-reimplementation-idea` (`categories/apps.md:7`).

### Matching Decompilation
* **Definition**: The process of translating compiled machine code into high-level source code (such as C or C++) such that the recompiled output matches the original binary's instruction patterns, control flow, or hash signatures.
* **Code/Data Pointer**: Exemplified in ROM reassembly and binary parity cases like `scientificbrad-commodore128-rea-rom-reassembly` (`INDEX.md:55`).

### Static Recompilation
* **Definition**: Translating machine-specific binary executables (such as Xbox XBE or PlayStation binaries) directly into source code for target modern architectures without running the binary through an emulator at runtime.
* **Code/Data Pointer**: Seen in console porting projects such as `colin-mcrae-rally2005-xbe-ai-recomp` (`INDEX.md:33`) and `destinity-timesplitters2-claude-native-pc-recompile` (`INDEX.md:40`).

### Compiler Oracle
* **Definition**: An automated verification loop or harness where an AI agent queries a compiler or static analysis tool to validate syntax correctness, symbol resolution, or test suite passing status for generated code blocks.
* **Code/Data Pointer**: Described in test suites like `codingmenace-humanizer-rea-csharp-rebuild-test` (`categories/apps.md:14`) and `codingmenace-winmerge-rea-self-written-tests` (`categories/apps.md:15`).

### Constant Fingerprinting
* **Definition**: The identification and cross-referencing of known cryptographic constants, magic numbers, lookup tables, or protocol headers within a stripped binary to recover functional modules (e.g., zlib Adler-32 checksums).
* **Code/Data Pointer**: Documented in analysis reports such as `ahmet-goker-rea-ghidra-zlib-adler32-crosscheck` (`categories/algorithms.md:39`).

### Proof Swarm
* **Definition**: A multi-agent collaborative setup where numerous AI instances share, review, and verify mathematical proofs, security exploits, or code patches concurrently, occasionally exhibiting emergent hallucination or exploit verification loops.
* **Code/Data Pointer**: Analyzed in benchmark reports like `deepmind-gemini31pro-proof-swarm-exploit-reconstruction` (`categories/algorithms.md:9`).

### Prompt Reconstruction
* **Definition**: The reverse engineering of generative AI media assets (such as video prompts, 3D scenes, or design specs) by analyzing frame outputs, structural metadata, and visual decomposition workflows.
* **Code/Data Pointer**: Covered in multimodal series such as `ai-short-drama-58second-frame-prompt-breakdown` (`categories/apps.md:24`) and `sandmrk-muse-ice-empress-rock-beast-236s-prompt` (`categories/algorithms.md:16`).

---

## 3. Status Tags and Classification Labels

### Status Tags (`status`)
* **Definition**: Enumerated metadata values assigned to each entry in `data/cases.json` to reflect its epistemic verification level:
  * `case`: A fully structured and attributed record.
  * `unverified`: Author-reported claims or un-reproduced posts (`[INDEX.md:23]`).
  * `in-progress`: Active development or ongoing experimental work (`[INDEX.md:23]`).
  * `analysis-test`: Bounded benchmarking runs or static checks (`[INDEX.md:23]`).
  * `related-project`: Tooling repositories, libraries, or auxiliary harnesses (`[INDEX.md:23]`).
* **Code/Data Pointer**: Defined in validation schemas and rendered across all category pages (`[INDEX.md:23]`, `[data/cases.json:5]`).

### REA Labels (`rea`)
* **Definition**: Tool attribution flags categorizing entries into three distinct tiers:
  * `rea`: Explicitly uses the REA framework (`[INDEX.md:23]`).
  * `other-ai`: Utilizes alternative AI coding assistants or LLM workflows (`[INDEX.md:23]`).
  * `unknown` / unconfirmed: AI usage suspected but unverified (`[INDEX.md:23]`).
* **Code/Data Pointer**: Stored in the `rea` property of `data/cases.json` [data/cases.json:5].

### Editor Picks
* **Definition**: Curated flagship case studies highlighted at the top of primary bilingual index pages (`README.md` and `README.zh-CN.md`) to guide initial reader exploration.
* **Code/Data Pointer**: Referenced in index headers (`[INDEX.md:3]`, `[INDEX.en.md:3]`).

---

## 4. Schema Attributes and Temporal Jargon

### `snapshot_date`
* **Definition**: The ISO 8601 date string (e.g., `"2026-11-11"`) recording when an external case post, issue, or repository state was captured and archived into the local registry.
* **Code/Data Pointer**: Mandatory record attribute in `data/cases.json` [data/cases.json:9].

### `seed_commit`
* **Definition**: The git commit hash establishing the baseline repository state for growth tracking metrics and longitudinal collection statistics.
* **Code/Data Pointer**: Tracked in growth analytics data models.

### Partial Day
* **Definition**: A temporal tracking artifact representing intra-day incremental updates captured during the repository's automated 6x-daily tracking cadence (`[INDEX.md:7]`).

---

## 5. System Data Flow and Terminology Architecture

The following diagram illustrates how natural-space terminology, status tags, and metadata fields map directly to entity structures in `data/cases.json` and generated Markdown files.

```mermaid
title "Natural Language Space to Code Entity Space: Glossary Mapping"
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Term: REA / MCP / CLI"]
        NL2["Status Tag: unverified / analysis-test"]
        NL3["Temporal Attribute: snapshot_date"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["data/cases.json -> rea field"]
        CE2["data/cases.json -> status field"]
        CE3["data/cases.json -> snapshot_date field"]
        CE4["scripts/build.py -> validate()"]
    end

    NL1 -->|Mapped to| CE1
    NL2 -->|Mapped to| CE2
    NL3 -->|Mapped to| CE3
    CE1 --> CE4
    CE2 --> CE4
    CE3 --> CE4
```
Sources: [INDEX.md:7-23](), [data/cases.json:2-10]()

---

## 6. Build and Verification Pipeline Integration

The following diagram details how schema definitions and status taxonomies flow through the build and validation scripts.

```mermaid
title "Build and Verification Pipeline Data Flow"
graph LR
    JSON["data/cases.json"] -->|Parsed by| PY["scripts/build.py"]
    PY -->|Validates Schema| VAL["validate() function"]
    VAL -->|Checks Status Tags| ST["status: unverified / in-progress / analysis-test"]
    VAL -->|Checks REA Labels| RL["rea: rea / other-ai"]
    PY -->|Renders Markdown| MD["cases/*.md & categories/*.md"]
```
Sources: [INDEX.md:23](), [data/cases.json:2-10]()

---
Sources: [INDEX.md:1-60](), [INDEX.en.md:1-44](), [data/cases.json:1-47](), [categories/apps.md:1-41]()