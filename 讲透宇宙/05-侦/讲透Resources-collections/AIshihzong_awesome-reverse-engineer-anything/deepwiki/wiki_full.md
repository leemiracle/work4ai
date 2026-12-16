# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/traffic-snapshot.yml](.github/workflows/traffic-snapshot.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [_config.yml](_config.yml)
- [docs/what-is-rea.zh-CN.md](docs/what-is-rea.zh-CN.md)

</details>



## Purpose and Scope

`awesome-reverse-engineer-anything` is a curated, fact-checked catalog of AI and REA (Reverse Engineer Anything) reverse-engineering projects, tools, tutorials, and ecosystem artifacts. The repository documents the broader wave of AI agents taking apart and rebuilding closed software, binaries, Electron apps, .NET assemblies, APKs, and firmware. 

This page serves as the parent overview of the wiki. Below is a high-level summary of the repository layout, bilingual structure, and references to detailed child pages.

Sources: [_config.yml:6-11](), [README.md:1-28]()

---

## Repository Layout and Bilingual Structure

The repository maintains an English-first approach with full `zh-CN` localization, utilizing bilingual markdown file pairs (`README.md` and `README.zh-CN.md`, alongside corresponding documents in `docs/`). Jekyll publishing via `_config.yml` automatically maps these paths, applies front-matter defaults, titles, descriptions, and configures relative links for GitHub Pages deployment.

```mermaid
graph TD
    Root["Root Repository"] --> Config["_config.yml"]
    Root --> EN["README.md (English)"]
    Root --> ZH["README.zh-CN.md (简体中文)"]
    Root --> Docs["docs/ Directory"]
    
    Docs --> WhatIsREA["what-is-rea.md / .zh-CN.md"]
    Docs --> VsCraft["rea-vs-craft-anything.md / .zh-CN.md"]
    Docs --> ByApp["by-app.md / .zh-CN.md"]
    Docs --> IsItREA["is-it-rea.md / .zh-CN.md"]

    Config -->|Applies Defaults| EN
    Config -->|Applies Lang/Title| ZH
    Config -->|Applies SEO/Metadata| Docs
```
*Figure 1: Repository layout and Jekyll configuration binding.*

Sources: [_config.yml:1-114](), [README.md:1-3()`, [README.zh-CN.md:1-4]()

---

## Child Pages Overview

For deeper technical analysis, methodology, and catalog metrics, refer to the following child pages:

- **[What is REA](#1.1)**: Explains `morluto/rea`, the `rea-agents` npm package, MCP server integration, the core decompilation tools it orchestrates (`Ghidra`, `IDA`, `Hopper`, `JADX`), and legal/limitation disclaimers.
- **[REA vs Craft Anything](#1.2)**: Compares the analysis-driven REA workflow against clean-room 'Craft Anything' iterative rebuilding approaches.
- **[Bilingual Site and Jekyll Publishing](#1.3)**: Details how `_config.yml`, front-matter inheritance, EN/zh-CN file pairs, and GitHub Pages operate.

Sources: [_config.yml:42-114](), [docs/what-is-rea.zh-CN.md:9-32]()

---

# Page: What is REA

# What is REA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_config.yml](_config.yml)
- [docs/what-is-rea.md](docs/what-is-rea.md)
- [docs/what-is-rea.zh-CN.md](docs/what-is-rea.zh-CN.md)

</details>



## Purpose and Scope

This section provides a technical breakdown of **REA** (Reverse Engineer Anything, `morluto/rea`), its distribution model via the `rea-agents` npm package, its Model Context Protocol (MCP) server architecture, the external reverse-engineering tools it orchestrates, and its operational limitations and legal boundaries as documented across the repository [_config.yml:1-114]() and [docs/what-is-rea.md:1-55]().

---

## REA Architecture and Component Model

REA functions as an open-source Model Context Protocol (MCP) server and command-line interface designed to bridge LLM coding agents with binary analysis tools. Rather than implementing native decompilers or binary parsers from scratch, REA exposes standardized tool interfaces that agents can invoke during code analysis and software reconstruction tasks [_config.yml:106-114](), [docs/what-is-rea.md:9-12]().

The following diagram maps the logical execution space of the REA architecture to its corresponding package and configuration entities:

```mermaid
graph TD
    UserAgent["AgentCLIClient"] -->|Executes| NPXCommand["npx_rea_agents_setup"]
    NPXCommand -->|Spawns| MCPServer["morluto_rea_mcp_server"]
    MCPServer -->|Drives| DecompilerEngine["GhidraOrIDAOrJADXOrHopper"]
    ConfigBinding["_config.yml"] -->|DefinesScope| DocTarget["docs_what_is_rea_md"]
```
*Sources: [_config.yml:106-114](), [docs/what-is-rea.md:9-20]()*

---

## Tool Orchestration Layer

REA does not perform static analysis or decompilation directly. Instead, it acts as an orchestration layer that interfaces with established commercial and open-source reverse-engineering suites. When an agent requests binary inspection, REA translates the prompt into commands executable by underlying tools:

* **Ghidra**: Open-source NSA reverse engineering suite used for cross-platform binary analysis.
* **IDA Pro / IDA Free**: Professional disassembler and debugger suite.
* **Hopper**: macOS and Linux disassembler for Mach-O and ELF binaries.
* **JADX**: Dex to Java decompiler for Android APK inspection.

Data flows from the target binary through the orchestrated decompiler, gets serialized into text-based evidence, and is passed back through the MCP server to the coding agent.

The mapping between system orchestration concepts and configuration boundaries is illustrated below:

```mermaid
graph TD
    ConfigRoot["_config.yml"] -->|AppliesDefaults| ConfigScopeEN["path_docs_what_is_rea_md"]
    ConfigRoot -->|AppliesDefaults| ConfigScopeZH["path_docs_what_is_rea_zh_cn_md"]
    ConfigScopeEN -->|MetadataMapping| SiteDescription["Awesome_REA_FAQ_Description"]
    ConfigScopeZH -->|MetadataMapping| SiteDescriptionZH["Awesome_REA_FAQ_Description_ZH"]
```
*Sources: [_config.yml:106-114](), [docs/what-is-rea.md:1-55]()*

---

## Installation and Distribution (`rea-agents`)

REA is distributed primarily via the Node Package Manager (npm) registry under the package identifier `rea-agents` [_config.yml:106-114](), [docs/what-is-rea.md:17-20](). 

Key distribution endpoints include:
* **npm Registry**: `https://www.npmjs.com/package/rea-agents` [docs/what-is-rea.md:17-20]()
* **Setup Command**: `npx rea-agents setup` which configures the MCP server bindings for local agent runners [docs/what-is-rea.md:17-20]()
* **Upstream Repository**: `https://github.com/morluto/rea` [docs/what-is-rea.md:9-12]()

> [!WARNING]
> Official releases are strictly confined to the `morluto/rea` GitHub organization, `rea.tools`, and the `rea-agents` npm package. Third-party mirrors distributing pre-compiled executable zip archives are unauthorized [docs/what-is-rea.md:21-24]().

*Sources: [_config.yml:106-114](), [docs/what-is-rea.md:17-24]()*

---

## Security, Limitations, and Legal Disclaimer

Because REA executes automated binaries and interacts with local analysis tools, several operational constraints apply:

1. **Sandbox Boundaries**: REA's internal documentation (`SECURITY.md`) specifies that it does not operate inside a secure sandbox. Binary analysis runs directly on the host system [docs/what-is-rea.md:25-28]().
2. **Model Provider Data Exposure**: Decompilation output and binary strings pass through the local agent runner to external LLM model providers [docs/what-is-rea.md:25-28]().
3. **Commercial Tool Licensing**: Orchestrated tools such as IDA Pro, Hopper, and JEB require independent, valid user licenses. REA does not bundle or provide commercial licenses [docs/what-is-rea.md:25-28]().
4. **Legal Compliance**: Governed by `DISCLAIMER.md`, permitted uses are restricted to educational research, software interoperability, digital preservation, vulnerability disclosure, and CTF competitions. Unauthorized replication of proprietary software code or assets is prohibited [docs/what-is-rea.md:29-32]().

*Sources: [_config.yml:106-114](), [docs/what-is-rea.md:25-32]()*

---

# Page: REA vs Craft Anything

# REA vs Craft Anything

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rea-vs-craft-anything.md](docs/rea-vs-craft-anything.md)
- [docs/rea-vs-craft-anything.zh-CN.md](docs/rea-vs-craft-anything.zh-CN.md)

</details>



**English** · [简体中文](rea-vs-craft-anything.zh-CN.md)

> ⭐ [Star the list on GitHub](https://github.com/AIshihzong/awesome-reverse-engineer-anything) to find it again, or **Watch → Custom → Releases** for the [weekly digest](https://github.com/AIshihzong/awesome-reverse-engineer-anything/releases).

This page compares the reverse-engineering-led REA workflow (`morluto/rea`) against clean-room "Craft Anything" rebuilds (`storytold/craft-anything`), examining their architectural differences, runtime characteristics, and taxonomy implications within the `awesome-reverse-engineer-anything` catalog.

Sources: [`docs/rea-vs-craft-anything.md:1-10`](), [`docs/rea-vs-craft-anything.zh-CN.md:1-10`)

---

## Architectural Comparison Matrix

Both systems expose coding agents to reverse-engineering tools via Model Context Protocol (MCP) and command-line interfaces, but they target distinct operational loops.

| Feature / Metric | REA (`morluto/rea`) | Craft Anything (`storytold/craft-anything`) |
| :--- | :--- | :--- |
| **Primary Output** | Findings with empirical evidence and analytical limitations; decisions left to the agent [docs/rea-vs-craft-anything.md:15]() | A functional project directory under `app/`, complete with verification reports against original targets [docs/rea-vs-craft-anything.md:15]() |
| **Operational Workflow** | Agent queries → REA inspects and traces → Agent explains, implements, and tests [docs/rea-vs-craft-anything.md:16]() | Study → Build → Check → Ready loop, repeated iteratively until convergence [docs/rea-vs-craft-anything.md:16]() |
| **Interface Form Factor** | MCP server and CLI (`npx rea-agents setup`) [docs/rea-vs-craft-anything.md:17]() | Desktop app (Simple/Advanced), CLI, and MCP server; native installers for Windows, macOS, Linux, FreeBSD [docs/rea-vs-craft-anything.md:17]() |
| **Implementation Stack** | Node.js [docs/rea-vs-craft-anything.md:18]() | Rust [docs/rea-vs-craft-anything.md:18]() |
| **Analysis Engines** | Delegates to local toolchains (Hopper, Ghidra, IDA, Kuna) for native binaries; native JS analysis requires no external engines [docs/rea-vs-craft-anything.md:19]() | Embedded decoders, disassembler, and decompiler; invokes Ghidra in `Deep` mode when present [docs/rea-vs-craft-anything.md:19]() |
| **Target Surfaces** | Native binaries, JavaScript/Electron, .NET, websites, etc. [docs/rea-vs-craft-anything.md:20]() | Native programs, .NET, Java, Android, Apple, Electron, websites, firmware, packet captures, databases, game files [docs/rea-vs-craft-anything.md:20]() |
| **Tool Count** | Dynamic generated catalog (uncommitted) [docs/rea-vs-craft-anything.md:21]() | ~320 tools (302 engine tools organized across 17 toolsets) [docs/rea-vs-craft-anything.md:21]() |
| **Supported Agents** | Claude Code, Codex, Cursor, Gemini CLI, Grok Build, etc. [docs/rea-vs-craft-anything.md:22]() | Claude Code (primary); Copilot, Grok Build, and other ACP agents (partially verified) [docs/rea-vs-craft-anything.md:22]() |
| **Analysis Stance** | Evidence-first inspection of designated files [docs/rea-vs-craft-anything.md:23]() | Clean-room default (observational surface only); `Deep` mode inspects internal code and files [docs/rea-vs-craft-anything.md:23]() |
| **Maturity & Origin** | Rapid release cycle (v5 viral in Oct 2026); authored by `morluto` [docs/rea-vs-craft-anything.md:24](), [docs/rea-vs-craft-anything.md:26]() | Early alpha (created 2026-10-31); authored by The ArtCraft team [docs/rea-vs-craft-anything.md:24](), [docs/rea-vs-craft-anything.md:26]() |
| **License** | MIT [docs/rea-vs-craft-anything.md:25]() | MIT or Apache-2.0 [docs/rea-vs-craft-anything.md:25]() |

Sources: [`docs/rea-vs-craft-anything.md:11-27`](), [`docs/rea-vs-craft-anything.zh-CN.md:11-27`)

---

## Workflow and Data Flow Architecture

The fundamental distinction between REA and Craft Anything lies in where automation boundaries are drawn relative to the coding agent. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt / Intent"] --> Agent["Coding Agent<br/>(Claude Code / Cursor / Codex)"]
    end

    subgraph "Code Entity Space - REA Workflow"
        Agent -->|MCP Query| REAServer["rea-agents MCP Server<br/>(Node.js)"]
        REAServer -->|Inspect & Trace| NativeTools["External Toolchain<br/>(Ghidra / IDA / Hopper)"]
        NativeTools -->|Evidence / Findings| REAServer
        REAServer -->|Raw Evidence| Agent
        Agent -->|Manual Implementation| CodeOutput["Custom Code / Patches"]
    end

    subgraph "Code Entity Space - Craft Anything Workflow"
        Agent -->|Orchestration| CraftEngine["Craft Anything Engine<br/>(Rust / app/)"]
        CraftEngine -->|Default: Clean Room| SurfaceObs["Visitor-Visible Surface"]
        CraftEngine -->|Deep Mode| GhidraEmbed["Embedded Decoders & Ghidra"]
        SurfaceObs & GhidraEmbed -->|Build Loop| AppGen["Generated Project<br/>(app/)"]
        AppGen -->|Automated Comparison| Verification["Original vs Rebuild Check"]
    end

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```

Sources: [`docs/rea-vs-craft-anything.md:7-23`](), [`docs/rea-vs-craft-anything.zh-CN.md:7-23`)

---

## Conceptual & Technical Divergence

```mermaid
graph LR
    subgraph "Decision Framework"
        Target["Target Software or Protocol"] --> Choice{"Primary Goal?"}
        Choice -->|Targeted Analysis| REAPath["REA Workflow<br/>- Understand specific feature/format<br/>- Evidence-first tracing<br/>- Leverage external disassemblers"]
        Choice -->|Full Reconstruction| CraftPath["Craft Anything Workflow<br/>- Rebuild app/site/game<br/>- Build-and-compare loop<br/>- Autonomous stack selection"]
    end

    classDef default fill:#none,stroke:#000,stroke-width:1px;
```

### 1. Analysis Stance and Legal Boundaries
* **REA**: Adopts an open evidence-first stance. It exposes underlying disassembly and execution traces to the agent without built-in restrictions on what can be examined [docs/rea-vs-craft-anything.md:23()]. Compliance and legal exposure remain entirely the user's responsibility [docs/rea-vs-craft-anything.md:32()].
* **Craft Anything**: Features a default clean-room mode that restricts tools from inspecting internal binary structures unless explicitly shifted to `Deep` mode [docs/rea-vs-craft-anything.md:23()]. Note that this is a functional constraint of the engine rather than a legal sandbox [docs/rea-vs-craft-anything.md:32()].

### 2. Execution Loop Integration
* **REA** stops at analysis and evidence gathering. As shown in `rea-lab` studies, it shines when applied to bounded, targeted questions where an agent needs verifiable code snippets or protocol layouts [docs/rea-vs-craft-anything.md:30()].
* **Craft Anything** internalizes the build-and-compare iteration loop, generating scaffolding under `app/` and validating outputs directly against the original target [docs/rea-vs-craft-anything.md:15](), [docs/rea-vs-craft-anything.md:31()].

Sources: [`docs/rea-vs-craft-anything.md:28-34`](), [`docs/rea-vs-craft-anything.zh-CN.md:28-34`)

---

## Taxonomy Implications in the Catalog

To maintain rigorous catalog integrity within `awesome-reverse-engineer-anything`, entries are classified based on their underlying tooling lineage:

* **`REA` Tag**: Reserved exclusively for cases whose documentation explicitly confirms the use of `morluto/rea` [docs/rea-vs-craft-anything.md:37()].
* **`AI-RE` Tag**: Applied to projects generated using automated clean-room rebuild frameworks like `Craft Anything` until enough distinct projects warrant a dedicated categorization [docs/rea-vs-craft-anything.md:37()].

Contributions utilizing either workflow can be submitted via the case issue template (`case.yml`) [docs/rea-vs-craft-anything.md:37()].

Sources: [`docs/rea-vs-craft-anything.md:35-38`](), [`docs/rea-vs-craft-anything.zh-CN.md:35-38`)

---

# Page: Bilingual Site and Jekyll Publishing

# Bilingual Site and Jekyll Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_config.yml](_config.yml)
- [assets/readme/hero.svg](assets/readme/hero.svg)
- [assets/readme/hero.zh-CN.svg](assets/readme/hero.zh-CN.svg)
- [docs/what-is-rea.zh-CN.md](docs/what-is-rea.zh-CN.md)

</details>



## Purpose and Scope
This document details the configuration, scoping mechanisms, bilingual file pair handling, and publishing pipeline for the GitHub Pages site associated with `awesome-reverse-engineer-anything`. It explains how `_config.yml` applies dynamic front-matter defaults to static Markdown files, how plugins process relative links and SEO metadata, and how English and Simplified Chinese (`zh-CN`) variants are structured and published.

Sources: `[_config.yml:1-114]()`

---

## 1. Jekyll Configuration and Plugin Architecture

The site configuration is centralized in `_config.yml`, which defines site-wide metadata, themes, and plugin pipelines without requiring front-matter blocks inside the raw Markdown source files. 

### Core Site Parameters
* **Site Identity**: Defines the repository title, multi-sentence description emphasizing fact-checked AI reverse engineering cases, production URL (`https://aishihzong.github.io`), and base path (`/awesome-reverse-engineer-anything`).
* **Theme & Language**: Utilizes `jekyll-theme-primer` with a default language scope set to English (`lang: en`).
* **GitHub Integration**: Links to the upstream repository via the `github.repository_url` parameter.

### Plugin Ecosystem
The build pipeline incorporates seven specialized Jekyll plugins to handle SEO, sitemaps, relative linking, and README indexing:
* `jekyll-seo-tag`: Generates metadata tags, Open Graph data, and Twitter cards.
* `jekyll-sitemap`: Automatically builds `sitemap.xml` for search engine indexing.
* `jekyll-relative-links`: Resolves Markdown relative links into valid site URLs.
* `jekyll-optional-front-matter`: Allows rendering of Markdown files that lack explicit front-matter headers.
* `jekyll-readme-index`: Treats root README files as index pages.
* `jekyll-titles-from-headings`: Infers page titles from primary Markdown headers if unset.
* `jekyll-default-layout`: Applies default layouts to pages lacking layout declarations.

```mermaid
title "JekyllPluginPipelineAndConfig"
graph TD
  Config["_config.yml"] --> Engine["Jekyll Build Engine"]
  Engine --> SeoPlugin["jekyll-seo-tag"]
  Engine --> SitemapPlugin["jekyll-sitemap"]
  Engine --> LinkPlugin["jekyll-relative-links"]
  Engine --> OptionalFM["jekyll-optional-front-matter"]
  
  LinkPlugin --> MarkdownFiles["Markdown Files (README.md, docs/*.md)"]
  OptionalFM --> MarkdownFiles
  MarkdownFiles --> GeneratedSite["Published Static HTML Site"]

  sub-sections
  style Config fill:none,stroke:#000,stroke-width:1px
  style Engine fill:none,stroke:#000,stroke-width:1px
```
Sources: `[_config.yml:1-29]()`

---

## 2. Front-Matter Defaults and Bilingual Scoping

To support a bilingual repository structure (English and Simplified Chinese) across multiple sub-documents (`README.md`, `docs/by-app.md`, `docs/is-it-rea.md`, etc.) without cluttering the raw source files with YAML headers, `_config.yml` uses path-based `defaults` scopes.

### Scoping Rules Implementation
Each entry in the `defaults` array targets a specific file path and injects localized metadata (`title`, `description`, and optional `lang: zh-CN` overrides).

| Target File Path | Injected Language (`lang`) | Scoped Title Summary |
| :--- | :--- | :--- |
| `README.md` | `en` (default) | Awesome REA: AI reverse engineering cases... |
| `README.zh-CN.md` | `zh-CN` | Awesome REA：AI 逆向一切案例合集... |
| `docs/by-app.md` | `en` (default) | Open-source alternatives built with AI... |
| `docs/by-app.zh-CN.md` | `zh-CN` | 按软件找 AI 逆向重建的开源替代品 |
| `docs/is-it-rea.md` | `en` (default) | Did it really use REA? Fact-checking... |
| `docs/is-it-rea.zh-CN.md` | `zh-CN` | 真的用了 REA 吗？热门 AI 逆向案例核查 |
| `docs/what-is-rea.md` | `en` (default) | What is REA (Reverse Engineer Anything)... |
| `docs/what-is-rea.zh-CN.md` | `zh-CN` | REA（Reverse Engineer Anything）是什么？... |

```mermaid
title "BilingualScopeResolutionEngine"
graph TD
  SourceMD["Raw Markdown File (README.md or docs/*.md)"] --> ConfigEngine["Jekyll Defaults Resolver"]
  ConfigConfig["_config.yml defaults array"] --> ConfigEngine
  
  ConfigEngine -->|Path Match: README.md| EnScope["Apply English Metadata & lang: en"]
  ConfigEngine -->|Path Match: README.zh-CN.md| ZhScope["Apply Chinese Metadata & lang: zh-CN"]
  ConfigEngine -->|Path Match: docs/by-app.*| AppScope["Apply By-App Index Metadata"]
  ConfigEngine -->|Path Match: docs/is-it-rea.*| AuditScope["Apply Audit Ledger Metadata"]

  EnScope --> RenderedPage["Rendered HTML Page"]
  ZhScope --> RenderedPage
  AppScope --> RenderedPage
  AuditScope --> RenderedPage
  
  style SourceMD fill:none,stroke:#000,stroke-width:1px
  style ConfigEngine fill:none,stroke:#000,stroke-width:1px
```
Sources: `[_config.yml:42-114]()`

---

## 3. Build Exclusions and Maintenance Hygiene

To optimize build performance and prevent internal source documents, scripts, and CI configurations from being exposed on the public GitHub Pages site, `_config.yml` specifies an `exclude` array.

### Excluded Entities
* `AGENTS.md`: Internal agent guidelines and instructions.
* `scripts/`: Local validation, alignment, and utility scripts (`validate_list.py`, `align_tables.py`).
* `lychee.toml`: Link-checker configuration file.
* `.github/`: GitHub Actions workflow YAML files and templates.
* `"**/__pycache__/"`: Python bytecode caches.

Sources: `[_config.yml:35-41]()`

---

## 4. Webmaster Verification and Publishing Data Flow

The site includes webmaster verification tokens for search console integration (e.g., Google Search Console HTML tag validation) defined in `webmaster_verifications`. 

### Publishing Flow
1. **Repository Commit**: Changes to Markdown files are pushed to the `main` branch.
2. **GitHub Pages Trigger**: GitHub Pages builds the site directly from the branch root (`/ (root)`).
3. **Jekyll Processing**: The engine reads `_config.yml`, applies path-scoped front-matter defaults to Markdown files, resolves relative links via `jekyll-relative-links`, and generates SEO tags and sitemaps.
4. **Artifact Generation**: Static HTML files are deployed to `https://aishihzong.github.io/awesome-reverse-engineer-anything`.

Sources: `[_config.yml:1-12]`, `[_config.yml:30-34]()`

---

# Page: The Catalog

# The Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/traffic-snapshot.yml](.github/workflows/traffic-snapshot.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page provides an overview of the curation structure, tagging taxonomy, and navigation indexes that organize the reverse-engineering projects tracked in [README.md](README.md) and [README.zh-CN.md](README.zh-CN.md). The catalog classifies AI-driven reverse engineering and rebuilding efforts into standardized lists and views to help users navigate tools, showcases, and alternative software mappings.

Sources: [README.md:1-63](), [README.zh-CN.md:1-99]()

### Catalog View Architecture

```mermaid
graph TD
    "NaturalLanguageQuery" -->|"Finds Alternatives"| "ByAppIndex[docs/by-app.md]"
    "NaturalLanguageQuery" -->|"Browse Main Categories"| "MainCatalog[README.md]"
    "NaturalLanguageQuery" -->|"Check Weekly Updates"| "WeeklyDigest[docs/new-this-week.md]"
    
    subgraph "Code Entity Space"
        "MainCatalog[README.md]" --> "README.md:46-56"
        "ByAppIndex[docs/by-app.md]" --> "docs/by-app.md"
        "WeeklyDigest[docs/new-this-week.md]" --> "docs/new-this-week.md"
    end
```
Sources: [README.md:44-56](), [.github/workflows/traffic-snapshot.yml:1-40]()

## 2.1. Main List (README) Structure

The main catalogs maintained in [README.md](README.md) and its bilingual counterpart [README.zh-CN.md](README.zh-CN.md) partition entries into distinct thematic categories. These sections cover official resources, showcases, games, desktop applications, hardware tools, security utilities, plugins, and tutorials.

For full details on section organization, anchor links, and structural rules, see [Main List (README) Structure](#2.1).

Sources: [README.md:1-63](), [README.zh-CN.md:1-99]()

## 2.2. Tagging Taxonomy

Entries in the catalog are explicitly classified using verification tags such as `REA`, `AI-RE`, `Rebuild`, `Claim?`, and `Manual RE`. These tags distinguish projects that explicitly leverage `morluto/rea` from those using general coding agents with decompilers, clean-room rewrites, or unverified claims.

For details on tag definitions, qualifiers, license fields, and automated enforcement, see [Tagging Taxonomy](#2.2).

Sources: [README.md:29-36](), [README.zh-CN.md:29-36]()

### Tagging Verification Pipeline

```mermaid
graph TD
    "NewSubmission" -->|"ParsedByCI"| "validate_list.py"
    "validate_list.py" -->|"CheckTag"| "TagDefinitions"
    
    subgraph "Code Entity Space"
        "TagDefinitions" --> "README.md:29-36"
        "validate_list.py" --> "README.zh-CN.md:29-36"
    end
```
Sources: [README.md:29-36](), [README.zh-CN.md:29-36]()

## 2.3. By-App Index

To help users find open-source alternatives to commercial software, the catalog provides a structured mapping in `docs/by-app.md` and its localized variant. This index pairs proprietary software targets with corresponding community-rebuilt projects, listing their associated tags, status, and licenses.

For details on schema design, table columns, and mapping rules, see [By-App Index](#2.3).

Sources: [README.md:44-56](), [README.zh-CN.md:40-54]()

## 2.4. New This Week Digest

The repository captures weekly changes and newly discovered projects via changelog documents and GitHub releases. This ensures followers tracking the weekly digest stay up to date with the rapid pace of AI agent reverse engineering advancements, backed by automated workflow snapshots.

For details on entry schemas, chronological ordering, and release-based subscriptions, see [New This Week Digest](#2.4).

Sources: [README.md:21-23](), [.github/workflows/traffic-snapshot.yml:1-40]()

---

# Page: Main List (README) Structure

# Main List (README) Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/traffic-snapshot.yml](.github/workflows/traffic-snapshot.yml)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



This page documents the technical layout, sectional organization, data schema, and bilingual synchronization of the primary catalog files (`README.md` and `README.zh-CN.md`) in the `awesome-reverse-engineer-anything` repository. It covers how official resources, showcases, games, desktop apps, hardware, security, plugins, and tutorials are structured, tagged, and maintained for technical consumers.

---

## 1. Bilingual Architecture and Header Layout

The main entry point relies on a mirrored dual-file architecture: `README.md` for English (`README.md:3`) and `README.zh-CN.md` for Simplified Chinese (`README.zh-CN.md:3`). Both files maintain identical structural tiers, table schemas, and cross-reference links to ensure parity across localized views.

The header region embeds badges for GitHub releases (weekly digests), star counts, and the CC0-1.0 license badge (`README.md:10-13`, `README.zh-CN.md:10-13`). It immediately establishes the repository's precise scope: cataloging what AI coding agents reverse-engineered and rebuilt, while fact-checking whether tools like `morluto/rea` were actually utilized (`README.md:15-17`, `README.zh-CN.md:15-17`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RootEN["README.md"]
        RootZH["README.zh-CN.md"]
    end
    subgraph "CodeEntitySpace"
        Config[_config.yml]
        Validation[scripts/validate_list.py]
    end
    RootEN -->|"Bilingual Link"| RootZH
    Config -->|"Jekyll Defaults"| RootEN
    Config -->|"Jekyll Defaults"| RootZH
    Validation -->|"Parity Check"| RootEN
    Validation -->|"Parity Check"| RootZH

    classDef default stroke:#000,fill:none;
```
*Sources: `README.md:1-13`, `README.zh-CN.md:1-13`*

---

## 2. Quick Navigation and Summary Tables

Directly beneath the header, the README presents immediate utility sections designed for rapid triage:
1. **Use It Today / Today We Can Run**: Quick-reference table mapping proprietary applications to open-source replacements, complete with tags (`REA`, `Manual RE`, `AI-RE`) and brief notes (`README.md:42-56`, `README.zh-CN.md:40-54`).
2. **Most Shared / First Look**: High-reach social cases, tracking metrics such as likes, views, and specific tool verification notes (`README.md:57-63`, `README.zh-CN.md:55-66`).
3. **Controlled Experiment Callouts**: Independent lab benchmarks (e.g., `rea-lab` and `leanrea`) summarizing comparative performance data of REA-driven agents versus raw CLI skills (`README.zh-CN.md:68-75`).

```mermaid
graph TD
    subgraph "NavigationFlow"
        Header[README Header] --> QuickUse["Use It Today Table"]
        Header --> MostShared["Most Shared Table"]
        Header --> Experiments["Controlled Experiments"]
        QuickUse --> ByAppIndex["docs/by-app.md"]
        MostShared --> IsItRea["docs/is-it-rea.md"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `README.md:42-63`, `README.zh-CN.md:40-75`*

---

## 3. Core Catalog Sections and Taxonomy

The main body of the README is categorized into strict domain-specific sections, mirroring the Table of Contents (`README.zh-CN.md:83-94`). Each section aggregates community and official entries under standardized Markdown table schemas or bulleted lists.

### Section Breakdown
- **Official Resources**: Links to core repositories, MCP server specifications, and official CLI wrappers (`npm rea-agents`) (`README.md:25`).
- **Official Showcases**: Verified end-to-end restorations where upstream maintainers explicitly document REA usage (e.g., `DX-Ball` reconstruction) (`README.zh-CN.md:64`).
- **Community Showcases & REA Projects**: User-submitted applications utilizing the `REA` MCP toolkit or structured agent workflows.
- **AI-RE / Desktop Apps / Games / Hardware / Security**: Projects categorized by domain, separating clean-room rebuilds, hardware protocol reversing (e.g., Bluetooth, HID++), and binary inspection tools.
- **Plugins, Tutorials & Deep Dives**: Guides, benchmarks (`rea-lab`, `leanrea`), and IDE/agent extensions (`README.zh-CN.md:70-73`).

```mermaid
graph TD
    subgraph "CatalogHierarchy"
        TOC["README Table of Contents"] --> Official["Official Resources & Showcases"]
        TOC --> Apps["Desktop Apps & Games"]
        TOC --> Hardware["Hardware & Security Reversing"]
        TOC --> Plugins["Plugins & Tutorials"]
        Official --> REATag["Tag: REA"]
        Apps --> AIRETag["Tag: AI-RE"]
        Hardware --> ManualTag["Tag: Manual RE"]
        Plugins --> ClaimTag["Tag: Claim?"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `README.md:25-35`, `README.zh-CN.md:83-94`*

---

## 4. Verification Flow and Data Integrity

Entries within the README lists do not accept unverified claims blindly. Every row in the main list links directly to auxiliary audit documents (`docs/is-it-rea.md`) to verify whether an entry genuinely used REA or standard LLM code generation (`README.md:19`). 

When contributors submit cases via `.github/ISSUE_TEMPLATE/case.yml`, maintainers cross-reference README rows against repository evidence files (`AGENTS.md`, `CLAUDE.md`, or commit histories) before merging table rows.

```mermaid
sequenceDiagram
    participant User as Contributor
    participant Issue as .github/ISSUE_TEMPLATE/case.yml
    participant README as README.md / README.zh-CN.md
    participant Audit as docs/is-it-rea.md

    User->>Issue: Submit case data & repository link
    Issue->>README: Propose table row insertion
    README->>Audit: Link claims to verification ledger
    Note over README,Audit: Parity script validates table cells and tags
```
*Sources: `README.md:19`, `README.zh-CN.md:96`*

---

# Page: Tagging Taxonomy

# Tagging Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/by-app.md](docs/by-app.md)
- [scripts/align_tables.py](scripts/align_tables.py)
- [scripts/validate_list.py](scripts/validate_list.py)

</details>



## Purpose and Scope

This page defines the formal tagging taxonomy, metadata schema, and programmatic enforcement mechanisms utilized across the `awesome-reverse-engineer-anything` catalog. The scope encompasses the classification vocabulary (`REA`, `AI-RE`, `Rebuild`, `Claim?`, `Manual RE`), qualification syntax, license/status fields, and the validation logic implemented in `scripts/validate_list.py` that maintains data integrity between markdown catalogs (`README.md`, `README.zh-CN.md`) and index tables (`docs/by-app.md`, `docs/is-it-rea.md`).

Sources: `scripts/validate_list.py:1-30` [scripts/validate_list.py:1-30]()

---

## Tag Vocabulary and Classifications

Entries under case sections must carry an explicit tag from the standardized taxonomy. These tags distinguish between ecosystem-specific tooling, general AI-driven reverse engineering, clean-room rebuilds, unverified claims, and traditional manual methods.

The accepted tag set recognized by the validation suite includes:
- **`REA`**: Projects utilizing the `morluto/rea` framework, `rea-agents` npm package, or associated MCP servers (`scripts/validate_list.py:79-80`).
- **`AI-RE`** (Chinese: **`AI 逆向`**): Projects employing AI agents or LLMs for reverse engineering without explicit dependence on the REA toolchain (`scripts/validate_list.py:81-84`).
- **`Rebuild`** (Chinese: **`重写`**): Alternative implementations, clean-room rebuilds, or black-box clones inspired by target applications (`scripts/validate_list.py:83-86`).
- **`Claim?`** (Chinese: **`待核实`**): Projects making unverified or preliminary claims regarding reverse engineering or AI involvement (`scripts/validate_list.py:85-88`).
- **`Manual RE`** (Chinese: **`手工逆向`**): Traditional human-led reverse engineering projects utilizing tools like Ghidra, IDA Pro, Hopper, or JADX without primary AI orchestration (`scripts/validate_list.py:87-90`).

Tags may also include structured qualifiers enclosed in parentheses to provide additional context, such as `REA (showcase)`, `REA (partial)`, or `REA (author's post)` (`scripts/validate_list.py:90-91`).

Sources: `scripts/validate_list.py:78-91` [scripts/validate_list.py:78-91]()

---

## License and Status Metadata

In addition to tags, case entries and catalog indexes (such as `docs/by-app.md`) require explicit licensing declarations and self-reported project statuses. 

The validation engine matches license strings against a set of predefined regex patterns to ensure every case states its license or explicitly indicates its absence (`scripts/validate_list.py:18`, `scripts/validate_list.py:93-105`). Recognized license identifiers include:
- Open-source licenses: `MIT`, `Apache-2.0`, `GPL-2.0`, `GPL-3.0`, `CC0-1.0` (`scripts/validate_list.py:94-97`).
- Permissive or source-available declarations: `source-available` (`scripts/validate_list.py:99`).
- Unlicensed or missing declarations: `Unlicensed`, `no license file`, `none`, and Chinese equivalents such as `仓库未附许可证` or `无许可证` (`scripts/validate_list.py:98-104`).

Catalog entries in `docs/by-app.md` pair these licenses with self-reported build statuses (e.g., `Alpha`, `Ready (build from source)`, `Early development`, `Write-up`) to give consumers immediate visibility into project maturity [docs/by-app.md:9-29]().

Sources: `scripts/validate_list.py:18` [scripts/validate_list.py:18](), `scripts/validate_list.py:93-105` [scripts/validate_list.py:93-105](), `docs/by-app.md:9-29` [docs/by-app.md:9-29]()

---

## Programmatic Enforcement via Validation Pipeline

Tag enforcement and schema compliance are executed programmatically via `scripts/validate_list.py`. The script classifies lines into cases, tools, and records, and enforces strict validation rules [scripts/validate_list.py:2-23]().

The core data structures involved in parsing and validation are:
- `Entry`: Represents an individual project catalog row or list item, tracking its file origin, line number, name, URL, text, section affiliation, tags, and license state (`scripts/validate_list.py:171-196`).
- `parse_file(path)`: Scans markdown documents to extract `Entry` instances and associated GitHub repositories (`scripts/validate_list.py:198-202`).

```mermaid
graph TD
    A["README.md"] -->|TextParsing| B["scripts/validate_list.py:parse_file"]
    B -->|Instantiates| C["scripts/validate_list.py:Entry"]
    C -->|ValidatesTags| D["scripts/validate_list.py:TAGS"]
    C -->|ValidatesLicenses| E["scripts/validate_list.py:LICENSE_PATTERNS"]
```
*Figure 1: Tag Enforcement Pipeline Mapping Natural Language Tags to Code Objects*

Sources: `scripts/validate_list.py:2-23` [scripts/validate_list.py:2-23](), `scripts/validate_list.py:171-202` [scripts/validate_list.py:171-202]()

---

## Data Flow Across Catalogs and Indexes

The taxonomy rules tie together the primary catalogs (`README.md`), evidence ledgers (`docs/is-it-rea.md`), and application index tables (`docs/by-app.md`). Every project categorized under a case section must carry a valid tag and license, and projects tagged with `REA` must maintain a corresponding evidentiary row in the audit ledger (`scripts/validate_list.py:17-19`).

```mermaid
graph TD
    F["docs/by-app.md"] -->|ReferencesApp| G["Entry Data"]
    H["README.md"] -->|CaseSections| G
    G -->|CheckedBy| I["scripts/validate_list.py"]
    I -->|EnforcesParity| J["docs/is-it-rea.md"]
```
*Figure 2: Data Flow between Markdown Catalogs and Validation Logic*

Sources: `scripts/validate_list.py:11-23` [scripts/validate_list.py:11-23](), `docs/by-app.md:5-29` [docs/by-app.md:5-29]()

---

# Page: By-App Index

# By-App Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/by-app.md](docs/by-app.md)
- [docs/by-app.zh-CN.md](docs/by-app.zh-CN.md)

</details>



## Purpose and Scope

The By-App Index provides a reverse-lookup catalog that maps proprietary software, games, game engines, and hardware utilities to their respective open-source replacements, clean-room rebuilds, or reverse-engineered compatible projects `[docs/by-app.md:1-6]`. Maintained in both English (`docs/by-app.md`) and Simplified Chinese (`docs/by-app.zh-CN.md`), this index allows developers and security researchers to locate open-source counterparts based on the target application they aim to replace or analyze `[docs/by-app.md:3]`, `[docs/by-app.zh-CN.md:3]`.

Sources: `[docs/by-app.md:1-6]`, `[docs/by-app.zh-CN.md:1-5]()`

---

## Schema and Column Specification

The By-App Index is structured as a five-column Markdown table. Star counts are intentionally omitted from the table to prevent staleness; users are directed to follow repository links directly for live metrics `[docs/by-app.md:5]`.

| Column Header (EN) | Column Header (ZH) | Data Type & Format | Description |
| :--- | :--- | :--- | :--- |
| `Replaces or works with` | `替代或兼容` | String (Plain text / app name) | The proprietary, commercial, or legacy software/hardware targeted by the open-source project `[docs/by-app.md:9-10]` |
| `Project` | `项目` | Markdown Link (`[Name](URL)`) | The primary repository hosting the replacement or compatible project `[docs/by-app.md:9-10]` |
| `Tag` | `标签` | Enum String (`Rebuild`, `REA`, etc.) | Classification of the engineering approach used (e.g., clean-room rebuild vs. active REA) `[docs/by-app.md:5]`, `[docs/by-app.md:9-10]` |
| `License` | `许可` | SPDX Identifier / Text | Software license reported by the repository (`MIT`, `Apache-2.0`, `GPL-3.0`, etc.) `[docs/by-app.md:9-10]` |
| `Status (self-reported)` | `状态（项目自述）` | String | Current development milestone as stated by the repository authors (`Alpha`, `Ready`, `Experimental`, `Write-up`) `[docs/by-app.md:9-10]` |

Sources: `[docs/by-app.md:5-10]`, `[docs/by-app.zh-CN.md:5-10]()`

---

## Bilingual Maintenance and Publishing Architecture

The index is maintained as a parallel file pair: `docs/by-app.md` for English speakers and `docs/by-app.zh-CN.md` for Simplified Chinese speakers. Both pages reference each other at the header and feed into the weekly release automation pipeline.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EN["docs/by-app.md"]
        ZH["docs/by-app.zh-CN.md"]
    end

    subgraph "AutomationPipeline"
        VAL["validate_list.py"]
        GH["GitHub Actions Releases"]
    end

    EN --> VAL
    ZH --> VAL
    VAL --> GH
    GH --> W[WeeklyReleaseDigest]
```
Sources: `[docs/by-app.md:3-7]`, `[docs/by-app.zh-CN.md:3-7]()`

---

## Mapping Natural Language Target Applications to Code Entities

To bridge human-readable software categories ("Natural Language Space") to concrete source repositories and project identifiers ("Code Entity Space"), entries in the By-App Index correlate target platforms with specific codebase designations.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P1["Photoshop"]
        P2["OBSStudio"]
        P3["RobloxEngine"]
    end

    subgraph "CodeEntitySpace"
        C1["storytold/photocraft"]
        C2["michaelshimeles/rec-rs"]
        C3["AsyncFinn/rook"]
    end

    P1 -->|Rebuild| C1
    P2 -->|REA| C2
    P3 -->|Rebuild| C3
```
Sources: `[docs/by-app.md:11-24]`, `[docs/by-app.zh-CN.md:11-24]()`

---

# Page: New This Week Digest

# New This Week Digest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/new-this-week.md](docs/new-this-week.md)
- [docs/new-this-week.zh-CN.md](docs/new-this-week.zh-CN.md)

</details>



## Purpose and Scope
The "New This Week Digest" page provides a curated, rolling chronological changelog of recently discovered reverse-engineering and AI-assisted reverse-engineering (AI-RE) projects. Maintained as a bilingual document pair (`docs/new-this-week.md` [docs/new-this-week.md:1-18]() and `docs/new-this-week.zh-CN.md` [docs/new-this-week.zh-CN.md:1-18]()), this digest acts as a staging ground and rapid-update feed for items before they are permanently indexed into the primary catalog (`README.md` and `README.zh-CN.md`) [docs/new-this-week.md:18-18](), [docs/new-this-week.zh-CN.md:18-18]().

Sources: [docs/new-this-week.md:1-18](), [docs/new-this-week.zh-CN.md:1-18]()

---

## Entry Schema and Markdown Table Structure
Both English and Chinese variants maintain a strict Markdown table schema. Each row represents a single discovered project tracked within the past seven days.

### Table Column Definition
1. **Created / 创建日期**: The ISO 8601 date (`YYYY-MM-DD`) when the repository was originally created on GitHub [docs/new-this-week.md:5-9](), [docs/new-this-week.zh-CN.md:5-9]().
2. **Project / 项目**: Markdown link containing the repository name and its public URL on GitHub (e.g., `[xid8300-linux](https://github.com/Shirozo/xid8300-linux)`) [docs/new-this-week.md:9-9](), [docs/new-this-week.zh-CN.md:9-9]().
3. **Tag / 标签**: Short categorical tag describing the project type (`REA`, `AI-RE`, `Plugin`) [docs/new-this-week.md:9-16](), [docs/new-this-week.zh-CN.md:9-16]().
4. **What it is / 简介**: A concise technical description explaining the utility, target application, or reverse-engineering mechanism [docs/new-this-week.md:9-16](), [docs/new-this-week.zh-CN.md:9-16]().

### Sample Schema Representation
```markdown
| Created    | Project                                                                                         | Tag    | What it is                                                                        |
| ---------- | ----------------------------------------------------------------------------------------------- | ------ | --------------------------------------------------------------------------------- |
| 2026-11-08 | [xid8300-linux](https://github.com/Shirozo/xid8300-linux)                                       | REA    | Linux driver for Matica card printers, protocol recovered with REA                |
```

Sources: [docs/new-this-week.md:1-17](), [docs/new-this-week.zh-CN.md:1-17]()

---

## Chronological Rules and Data Flow
Entries inside `docs/new-this-week.md` are sorted strictly in descending order based on the GitHub repository creation date [docs/new-this-week.md:5-5](), [docs/new-this-week.zh-CN.md:5-5](). 

### Date Stability Notice
Because sorting relies on GitHub metadata (`created_at`), dates can experience shifts if upstream repository authors rename, transfer, or delete and re-create their repositories [docs/new-this-week.md:5-5](), [docs/new-this-week.zh-CN.md:5-5]().

```mermaid
graph TD
    "DiscoveryEngine" -->|FetchMetadata| "GitHubAPI"
    "GitHubAPI" -->|ExtractCreatedAt| "docs/new-this-week.md"
    "GitHubAPI" -->|ExtractCreatedAt| "docs/new-this-week.zh-CN.md"
    "docs/new-this-week.md" -->|SortDescending| "TableRender"
    "docs/new-this-week.zh-CN.md" -->|SortDescending| "TableRenderZh"
```
*Diagram 1: Ingestion and chronological sorting data flow for weekly digest documents.*

Sources: [docs/new-this-week.md:5-5](), [docs/new-this-week.zh-CN.md:5-5]()

---

## Bilingual Publishing Pair and Mirroring
To maintain parity across global audiences, the repository enforces a paired file structure for the digest:
* English primary source: `docs/new-this-week.md` [docs/new-this-week.md:1-3]()
* Simplified Chinese translation: `docs/new-this-week.zh-CN.md` [docs/new-this-week.zh-CN.md:1-3]()

```mermaid
graph LR
    "UserSubmission" -->|ValidateSchema| "docs/new-this-week.md"
    "UserSubmission" -->|TranslateContent| "docs/new-this-week.zh-CN.md"
    "docs/new-this-week.md" -->|CrossLink| "README.md"
    "docs/new-this-week.zh-CN.md" -->|CrossLink| "README.zh-CN.md"
```
*Diagram 2: Bilingual synchronization model linking weekly digest files to root README files.*

Each document references its counterpart at the top header of the page [docs/new-this-week.md:3-3](), [docs/new-this-week.zh-CN.md:3-3]() and routes older entries back to the primary catalog (`../README.md` or `../README.zh-CN.md`) [docs/new-this-week.md:18-18](), [docs/new-this-week.zh-CN.md:18-18]().

Sources: [docs/new-this-week.md:1-18](), [docs/new-this-week.zh-CN.md:1-18]()

---

# Page: Verification and Evidence

# Verification and Evidence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/is-it-rea.md](docs/is-it-rea.md)
- [docs/is-it-rea.zh-CN.md](docs/is-it-rea.zh-CN.md)

</details>



## Purpose and Scope

The Verification and Evidence section establishes the fact-checking framework used across `awesome-reverse-engineer-anything` to validate claims that projects were built using Reverse-Engineer-Anything (REA) workflows. Because many repositories are marketed as "built with REA," the repository maintains a rigorous audit ledger and external media tracking system to separate verified REA implementations from manual reverse engineering, alternative AI tools (such as Claude Code paired with Ghidra or IDA), or unverified claims [docs/is-it-rea.md:7-15]().

For a detailed breakdown of individual projects, see [is-it-rea Audit Ledger](#3.1). For external media references, see [Press, Posts and X Sources](#3.2).

Sources: `docs/is-it-rea.md:7-15`

---

## 3.1 is-it-rea Audit Ledger

The audit ledger, maintained in `docs/is-it-rea.md` and its bilingual counterpart `docs/is-it-rea.zh-CN.md`, systematically evaluates submitted repositories against primary evidence sources [docs/is-it-rea.md:7-15](). Each entry categorizes the verification status into one of four standard result categories: **Confirmed**, **Partial**, **Not verified**, or **Not REA** [docs/is-it-rea.md:11-14](). 

Evidence collection relies heavily on inspecting repository artifacts such as the main `README.md`, agent instruction configurations (`AGENTS.md`, `CLAUDE.md`), and official project showcases [docs/is-it-rea.md:11](). Re-verification epochs (such as the sweep conducted on 2026-11-10) ensure that claims remain consistent as repositories evolve [docs/is-it-rea.md:7]().

Title: Audit Ledger Verification Pipeline
```mermaid
graph TD
    UserClaim["NaturalLanguageClaim"] --> AuditLedger["docs/is-it-rea.md"]
    AuditLedger --> ReadmeCheck["README.md"]
    AuditLedger --> AgentCheck["AGENTS.md"]
    AuditLedger --> ClaudeCheck["CLAUDE.md"]
```

For details, see [is-it-rea Audit Ledger](#3.1).

Sources: `docs/is-it-rea.md:7-15`, `docs/is-it-rea.zh-CN.md:7-15`

---

## 3.2 Press, Posts and X Sources

External attributions, social media posts, and announcements form a secondary layer of evidence for projects cataloged in the repository. When direct repository evidence is absent or ambiguous, maintainers cross-reference claims against external tracking documents such as `docs/press-and-posts.*` and `docs/x-posts.*`. 

Handling unverifiable social claims—particularly when platform API restrictions or environment constraints prevent direct access to X (formerly Twitter) links—requires relying on third-party case records and documented author replies [docs/is-it-rea.md:7]() to prevent unverified marketing claims from being miscategorized as fully verified REA implementations.

Title: External Attribution Mapping
```mermaid
graph TD
    SocialPost["XPostOrPressRelease"] --> AuditTable["docs/is-it-rea.md"]
    AuditTable --> PressDoc["docs/press-and-posts.md"]
    AuditTable --> XDoc["docs/x-posts.md"]
```

For details, see [Press, Posts and X Sources](#3.2).

Sources: `docs/is-it-rea.md:7-15`

---

# Page: is-it-rea Audit Ledger

# is-it-rea Audit Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/is-it-rea.md](docs/is-it-rea.md)
- [docs/is-it-rea.zh-CN.md](docs/is-it-rea.zh-CN.md)

</details>



## Purpose and Scope

The `is-it-rea` audit ledger (`docs/is-it-rea.md`) serves as the fact-checking and verification mechanism for projects within the ecosystem that claim to be built using REA (Reverse Engineer Anything). Because many repositories casually reference REA or conflate it with general LLM-assisted reverse engineering (such as Claude Code or Codex paired with Ghidra/IDA), this ledger systematically reviews each entry against primary documentation, agent instruction files, official showcases, and author disclosures [docs/is-it-rea.md:1-8].

Sources: `docs/is-it-rea.md:1-8`, `docs/is-it-rea.zh-CN.md:1-8`

---

## Ledger Columns and Schema

The audit ledger is structured as a markdown table tracking 39 evaluated repositories. Each entry evaluates whether the explicit claim of REA usage holds under inspection [docs/is-it-rea.md:7-19]:

*   `Case`: The target repository name, formatted as a markdown link (e.g., `[DX-Ball](https://github.com/N0zoM1z0/dx-ball)`) [docs/is-it-rea.md:18-20].
*   `README says REA?`: A binary or descriptive indicator (`Yes`, `No`, or specific file qualifications like `No (in CLAUDE.md and tools/rea.sh)`) determining if the project's primary documentation claims REA usage [docs/is-it-rea.md:18-35].
*   `Other source`: External validation artifacts, including official showcases, author X posts, commit hashes (e.g., `b8585e0`), GitHub Discussions (e.g., `#2198`), or agent configuration files [docs/is-it-rea.md:18-35].
*   `Result`: The standardized audit conclusion classifying the validity of the REA claim alongside contextual technical notes [docs/is-it-rea.md:18-35].

Sources: `docs/is-it-rea.md:18-35`, `docs/is-it-rea.zh-CN.md:18-36`

---

## Result Categories and Summary Statistics

As of the November 10, 2026 re-verification epoch, the ledger tracks 39 total rows, distributed across four discrete verification categories [docs/is-it-rea.md:9-15]:

1.  **Confirmed (26 rows):** The project's `README.md`, agent instructions (`AGENTS.md`, `CLAUDE.md`), or official showcases explicitly state that REA was utilized [docs/is-it-rea.md:11].
2.  **Partial (3 rows):** REA was employed for only a subset of the repository's workflow or codebase rather than the entire lifecycle [docs/is-it-rea.md:12].
3.  **Not Verified (4 rows):** Claims rely solely on external author statements without documentation in the repo, or no source names the tool [docs/is-it-rea.md:13].
4.  **Not REA (6 rows):** The project utilizes alternative AI tooling (such as Claude Code or Codex integrated directly with Ghidra or IDA) or relies strictly on manual reverse engineering [docs/is-it-rea.md:14].

Sources: `docs/is-it-rea.md:9-15`, `docs/is-it-rea.zh-CN.md:9-15`

---

## Evidence Sources and Verification Epochs

The ledger relies on a hierarchy of evidence sources and strict temporal verification epochs to ensure stability and accuracy [docs/is-it-rea.md:7]:

*   **Primary Documentation:** Project `README.md` files checked for explicit REA mentions [docs/is-it-rea.md:7].
*   **Agent Configuration Files:** Internal project metadata such as `AGENTS.md`, `CLAUDE.md`, and helper scripts like `tools/rea.sh` which expose hidden or undocumented toolchains [docs/is-it-rea.md:7, 35].
*   **External Author Artifacts:** Author posts on X, GitHub issues/discussions (e.g., Discussion `#2198`), and specific commit identifiers (e.g., commit `b8585e0`) [docs/is-it-rea.md:7, 27, 30]. Due to environment restrictions preventing direct retrieval of X posts, the ledger relies on pre-recorded third-party case archives for social media assertions [docs/is-it-rea.md:7].
*   **Verification Timeline:** Initial baseline audits occurred on **2026-10-14**, with a full re-verification epoch executed on **2026-11-10** against current repository states [docs/is-it-rea.md:7].

Sources: `docs/is-it-rea.md:7`, `docs/is-it-rea.zh-CN.md:7`

---

## Audit Classification Workflow

The following diagram illustrates how natural language claims and repository metadata flow through the `docs/is-it-rea.md` pipeline to yield standardized audit categories.

```mermaid
graph TD
    "NaturalLanguageClaim" -->|"InspectRepo"| "docs/is-it-rea.md"
    "docs/is-it-rea.md" -->|"Check README.md"| "ReadmeCheck"
    "ReadmeCheck" -->|"Explicit Mention"| "Confirmed"
    "ReadmeCheck" -->|"Missing/Implicit"| "CheckAgentFiles"
    "CheckAgentFiles" -->|"AGENTS.md / CLAUDE.md / tools/rea.sh"| "PartialOrREA"
    "PartialOrREA" -->|"Subset Used"| "Partial"
    "PartialOrREA" -->|"Tool Found"| "Confirmed"
    "CheckAgentFiles" -->|"Other Tools / Manual"| "NotREA"
    "ReadmeCheck" -->|"Social Claim Only"| "NotVerified"

    sub5["Code Entity Space"]
    sub5 -.->|"Parses"| "AGENTS.md"
    sub5 -.->|"Parses"| "CLAUDE.md"
    sub5 -.->|"Parses"| "tools/rea.sh"
```
Sources: `docs/is-it-rea.md:7-15`, `docs/is-it-rea.zh-CN.md:7-15`

---

## Evidence Resolution Architecture

The system resolves disparate evidence artifacts—ranging from official showcases to internal configuration scripts—into distinct classification outcomes.

```mermaid
graph LR
    "OfficialShowcase" -->|"Validates"| "ResultCategory"
    "AGENTS.md" -->|"Validates"| "ResultCategory"
    "CLAUDE.md" -->|"Validates"| "ResultCategory"
    "GitHubDiscussion" -->|"Validates"| "ResultCategory"
    "XPost" -->|"External Reference"| "ResultCategory"
    
    "ResultCategory" -->|"26 rows"| "Confirmed"
    "ResultCategory" -->|"3 rows"| "Partial"
    "ResultCategory" -->|"4 rows"| "NotVerified"
    "ResultCategory" -->|"6 rows"| "NotREA"

    subCode["Code Entity Space"]
    subCode -.->|"Tracks"| "docs/is-it-rea.md"
    subCode -.->|"References"| "docs/is-it-rea.zh-CN.md"
```
Sources: `docs/is-it-rea.md:9-35`, `docs/is-it-rea.zh-CN.md:9-36`

---

# Page: Press, Posts and X Sources

# Press, Posts and X Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/press-and-posts.md](docs/press-and-posts.md)
- [docs/press-and-posts.zh-CN.md](docs/press-and-posts.zh-CN.md)
- [docs/x-posts.md](docs/x-posts.md)
- [docs/x-posts.zh-CN.md](docs/x-posts.zh-CN.md)

</details>



This page documents the technical implementation and content organization of external attribution tracking within the codebase, specifically focusing on `docs/press-and-posts.md`, `docs/press-and-posts.zh-CN.md`, `docs/x-posts.md`, and `docs/x-posts.zh-CN.md` [docs/press-and-posts.md:1-28](), [docs/press-and-posts.zh-CN.md:1-28](), [docs/x-posts.md:1-46](), [docs/x-posts.zh-CN.md:1-84](). These documents serve as secondary external attribution sources, capturing media coverage, Hacker News discussions, and a comprehensive index of X (Twitter) posts detailing AI-driven reverse-engineering (REA) workflows. Crucially, this section details how the repository handles high-entropy, unverifiable social media claims.

---

## Document Structure and Dual-Language Layout

The external attribution documents are maintained in parallel English and Simplified Chinese (`zh-CN`) versions to support the repository's bilingual audience. 

`docs/press-and-posts.md` and `docs/press-and-posts.zh-CN.md` aggregate high-level commentary, dividing external references into three distinct categories:
1. **Posts on X:** Pointers to the granular index maintained in `docs/x-posts.md` [docs/press-and-posts.md:13-16]().
2. **Hacker News:** Direct links to foundational discussion threads such as `Show HN: A MCP for Agents to reverse engineer binary code` [docs/press-and-posts.md:17-21]().
3. **Press:** Media articles and technical write-ups from outlets like *Startup Fortune*, *Cybersecurity News*, and *CyberPress* [docs/press-and-posts.md:22-28]().

```
+-------------------------------------------------------------------+
|                        Natural Language Space                     |
|  (External Media, Hacker News Threads, X/Twitter Author Posts)    |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                    Code Entity Mapping Space                      |
|  - docs/press-and-posts.md                                        |
|  - docs/press-and-posts.zh-CN.md                                  |
|  - docs/x-posts.md                                                |
|  - docs/x-posts.zh-CN.md                                          |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                      Catalog Integration                          |
|  - README.md / README.zh-CN.md                                    |
|  - cases.json (Snapshot verification metrics)                     |
+-------------------------------------------------------------------+
```

Sources: `docs/press-and-posts.md:1-29` [], `docs/press-and-posts.zh-CN.md:1-29` []

---

## Indexing X (Twitter) Attribution Sources

The granular X/Twitter index (`docs/x-posts.md` and `docs/x-posts.zh-CN.md`) categorizes user-generated case studies, initial viral introductions, and critique threads. 

### Content Taxonomy in X Sources
The index segments posts into logical operational domains:
* **Tested Runs and Cases:** Well-documented workflows with reproducible artifacts (e.g., Bao Yu's reverse-engineering of the Claude Slides editor, mapping to `JimLiu/baocut` under `apps/slides-editor`) [docs/x-posts.md:7-15]().
* **Applications and Feature Rebuilds:** User reports on reconstructing Electron apps, video editors (CapCut, Screen Studio), and utilities [docs/x-posts.md:16-35]().
* **Hardware and Devices:** IoT and embedded firmware analysis, such as smart toilet Bluetooth protocol sniffing and TV firmware patching [docs/x-posts.md:36-43]().
* **Games:** Retro and binary game analysis (e.g., *Air Management 2*) [docs/x-posts.md:44-46]().

```
+-------------------------------------------------------------------+
|                  X Source Ingestion Pipeline                      |
+-------------------------------------------------------------------+
                                  |
            +---------------------+---------------------+
            |                                           |
            v                                           v
+-----------------------+                   +-----------------------+
| docs/x-posts.md       |                   | docs/x-posts.zh-CN.md |
+-----------------------+                   +-----------------------+
            |                                           |
            +---------------------+---------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                      Metadata Extraction                          |
|  - Author Handle / Tweet ID                                       |
|  - Snapshot View Count (e.g., 2026-10-14 baseline)                 |
|  - Verification Status Tag (Confirmed / Claim?)                   |
+-------------------------------------------------------------------+
```

Sources: `docs/x-posts.md:1-46` [], `docs/x-posts.zh-CN.md:1-84` []

---

## Handling Unverifiable Social Claims

Because social media posts often lack reproducible code repositories or independent audits, the repository applies strict disclaimer and tagging standards to maintain catalog integrity.

### Metadata Caveats and Frozen Metrics
1. **View Counts and Engagement Metrics:** View counts and like counts recorded in `docs/x-posts.md` are point-in-time snapshots (typically frozen around `2026-10-14`) and serve solely as rough indicators of community reach rather than strict data [docs/x-posts.md:1-6]().
2. **Anonymous and Broken Links:** Posts utilizing anonymous `x.com/i/status` slugs or statuses deleted after data collection are explicitly flagged as unverified because independent auditing is impossible [docs/x-posts.md:27-31]().
3. **Conflicting Accounts and the `Claim?` Tag:** When multiple sources disagree on whether an REA tool was utilized (for instance, Ilter Canberk's air conditioner project where relayed accounts attribute the work to REA while the primary post omits it), the entry is designated with the `Claim?` tag [docs/x-posts.md:12-14]().

```
+-------------------------------------------------------------------+
|                    Claim Verification Pipeline                    |
+-------------------------------------------------------------------+
                                  |
                                  v
              [Incoming Social Claim / X Post Link]
                                  |
                                  v
                 {Is Public Code Available?}
                      /              \
                   (Yes)             (No)
                    /                  \
                   v                    v
        {Independent Audit?}     {Anonymous / Deleted?}
            /        \                /            \
         (Yes)       (No)          (Yes)           (No)
          /            \             /               \
         v              v           v                 v
    [Confirmed]     [Claim?]   [Unverifiable]     [Claim?]
```

Sources: `docs/x-posts.md:1-46` [], `docs/x-posts.zh-CN.md:1-84` []

---

# Page: Automation and Quality Control

# Automation and Quality Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-list.yml](.github/workflows/validate-list.yml)
- [scripts/align_tables.py](scripts/align_tables.py)
- [scripts/validate_list.py](scripts/validate_list.py)

</details>



To maintain the accuracy, structural integrity, and bilingual parity of the `awesome-reverse-engineer-anything` catalog, the repository relies on a robust set of automated scripts and continuous integration (CI) pipelines. These tools enforce the strict contribution rules defined in `CONTRIBUTING.md`, preventing broken anchors, unverified entries, table formatting inconsistencies, and mirror repositories.

The following high-level overview introduces the validation engine, the table formatting utility, and the CI workflow architecture. For comprehensive implementation details, consult the child pages linked below:
- For validation logic, see [validate_list.py Rules](#4.1).
- For markdown table formatting standards, see [Table Alignment Tool](#4.2).
- For workflow orchestration and automated ingestion, see [GitHub Actions Workflows](#4.3).

```mermaid
graph TD
    subgraph "Automation Pipeline Space"
        A["scripts/validate_list.py"] -->|Enforces| B["CONTRIBUTING.md Rules"]
        C["scripts/align_tables.py"] -->|Formats| D["Markdown Tables"]
        E[".github/workflows/validate-list.yml"] -->|Executes| A
    end
    subgraph "Target Documentation Space"
        B --> F["README.md & README.zh-CN.md"]
        B --> G["docs/is-it-rea.md"]
        D --> F
    end
    classDef default stroke:#000,fill:#fff;
```
Sources: [scripts/validate_list.py:1-30](), [.github/workflows/validate-list.yml:1-32](), [scripts/align_tables.py:1-14]()

---

## Validation Pipeline (`scripts/validate_list.py`)

The validation pipeline implemented in `scripts/validate_list.py` parses markdown documentation to ensure that cases, tools, and evidence records conform to catalog standards [scripts/validate_list.py:1-29](). It differentiates between **cases** (entries making claims about external projects that require tags, licenses, and evidence rows) and **tools** (catalogs that do not require tags) [scripts/validate_list.py:4-13]().

Key checks performed by the script include verifying tag vocabularies, confirming license declarations, enforcing EN-ZH file parity, validating in-page anchors, and rejecting mirror or pure fork repositories [scripts/validate_list.py:15-23](). 

For deep technical details on the checks, regex patterns, and data structures (`Entry` class and `parse_file`), see [validate_list.py Rules](#4.1).

Sources: [scripts/validate_list.py:1-202]()

---

## Table Alignment Tool (`scripts/align_tables.py`)

Markdown tables across the repository are automatically formatted using `scripts/align_tables.py` to satisfy `remark-lint` style rules [scripts/align_tables.py:1-14](). The script ensures that every pipe in a column sits at the same offset by padding cells to the column's content width, while maintaining a single space padding between cell edges and content [scripts/align_tables.py:4-11]().

The utility scans target markdown files, detects table blocks, splits and normalizes row contents, and calculates maximum column widths to rewrite properly aligned markdown tables [scripts/align_tables.py:60-91]().

For detailed usage instructions, splitting logic (`split_row`), and rendering rules (`align_block`), see [Table Alignment Tool](#4.2).

Sources: [scripts/align_tables.py:1-105]()

---

## GitHub Actions Workflows

Automated quality control is executed continuously through GitHub Actions workflows defined in `.github` workflows. For instance, `validate-list.yml` triggers on pushes and pull requests affecting markdown files or validation scripts, setting up a Python environment and executing the verification suite automatically [sources: [.github/workflows/validate-list.yml:1-32]()].

Additional workflows handle link validation (`links.yml` combined with `lychee.toml`), candidate ingestion (`discover-candidates.yml`), and traffic analytics telemetry (`traffic-snapshot.yml`).

For full configuration specifications and step-by-step pipeline behaviors, see [GitHub Actions Workflows](#4.3).

```mermaid
graph TD
    subgraph "CI Workflow Space"
        W1[".github/workflows/validate-list.yml"] -->|Runs Python 3.11| S1["scripts/validate_list.py"]
        W2[".github/workflows/links.yml"] -->|Uses| L1["lychee.toml"]
        W3[".github/workflows/discover-candidates.yml"] -->|Ingests| C1["New Candidates"]
    end
    classDef default stroke:#000,fill:#fff;
```
Sources: [.github/workflows/validate-list.yml:1-32]()

---

# Page: validate_list.py Rules

# validate_list.py Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-list.yml](.github/workflows/validate-list.yml)
- [scripts/align_tables.py](scripts/align_tables.py)
- [scripts/validate_list.py](scripts/validate_list.py)

</details>



## Purpose and Scope

The validation pipeline enforces repository governance rules defined in `CONTRIBUTING.md` across all documentation and catalog files. The core script `scripts/validate_list.py` executes strict checks on list entries, categorizing items into distinct line types: cases (which make external claims and require tags, licenses, and audit ledger tracking), tools (catalogs that do not require tags), and records (evidence tables and index entries checked for parity and broken anchors) [scripts/validate_list.py:1-29]. Execution is automated via GitHub Actions workflows on push and pull request events [.github/workflows/validate-list.yml:1-33].

Sources: `scripts/validate_list.py:1-29`, `.github/workflows/validate-list.yml:1-33`

---

## Core Validation Checks and Rule Taxonomy

The script performs six principal validation checks to maintain data integrity and policy compliance:

1. **Tags**: Every entry within designated case sections must carry a recognized tag from the documented vocabulary [scripts/validate_list.py:17], matched via `TAGS` and `TAG_RE` [scripts/validate_list.py:78-91]. Qualified tags such as `REA (showcase)` or `REA (partial)` are supported [scripts/validate_list.py:90].
2. **Licenses**: Every case entry must explicitly declare its license or state its absence using patterns defined in `LICENSE_PATTERNS` [scripts/validate_list.py:18,93-105].
3. **Coverage**: Every case entry tagged with `REA` must possess a corresponding row in `docs/is-it-rea.md` [scripts/validate_list.py:19].
4. **Parity**: English and Chinese edition files (such as README files and document pairs in `DOC_PAIRS`) must list matching projects and normalize links via `normalise_link()` [scripts/validate_list.py:20,47-52,150-165].
5. **Anchors**: In-page markdown links are checked to ensure every anchor resolves to a valid heading within the target document [scripts/validate_list.py:21].
6. **Mirrors**: Pure forks, re-uploads, or mirrors of the upstream repository (`morluto/rea`) are prohibited using `MIRROR_NAME`, `MIRROR_NAME_EXACT`, and `MIRROR_DESC` [scripts/validate_list.py:22,107-123].

```mermaid
graph TD
    RuleTags["Tag Rule"] --> CodeTags["TAGS and TAG_RE in scripts/validate_list.py"]
    RuleLic["License Rule"] --> CodeLic["LICENSE_PATTERNS in scripts/validate_list.py"]
    RuleMir["Mirror Rejection Rule"] --> CodeMir["MIRROR_NAME, MIRROR_NAME_EXACT, MIRROR_DESC in scripts/validate_list.py"]
    RulePar["Parity Rule"] --> CodePar["DOC_PAIRS and normalise_link in scripts/validate_list.py"]
```

Sources: `scripts/validate_list.py:17-123`, `scripts/validate_list.py:150-165`

---

## Implementation Architecture and Key Classes

The script models markdown entries and parsing logic using structured Python classes and utility functions.

### The `Entry` Class
The `Entry` class encapsulates individual repository or tool references extracted from markdown bullets [scripts/validate_list.py:171-196]. It tracks metadata fields including source file, line number, name, target URL, text content, section header, associated tags, and license status [scripts/validate_list.py:172-181]. Properties like `repo` and `is_case` compute repository slugs using `repo_of()` and determine if the entry resides within a case section (`CASE_SECTIONS`) [scripts/validate_list.py:55-62,183-193].

```mermaid
graph TD
    CLI["CLI Execution"] --> Main["main execution block"]
    Main --> Parse["parse_file in scripts/validate_list.py"]
    Parse --> Inst["Entry class instantiation"]
    Inst --> Prop["repo and is_case evaluation"]
    Inst --> Validation["Tag, License, and Mirror assertions"]
```

Sources: `scripts/validate_list.py:55-62`, `scripts/validate_list.py:171-196`

---

## CI Pipeline Integration

Automated execution is orchestrated by GitHub Actions. The workflow file `.github/workflows/validate-list.yml` triggers on pushes and pull requests affecting markdown files, workflow configurations, and the validation script itself [.github/workflows/validate-list.yml:1-15]. It provisions a Python environment and runs the validation script to block non-compliant changes [.github/workflows/validate-list.yml:21-32].

Sources: `.github/workflows/validate-list.yml:1-33`

---

## Table Alignment and Formatting

Complementing `validate_list.py`, the script `scripts/align_tables.py` standardizes markdown table formatting [scripts/align_tables.py:1-14]. It ensures strict adherence to remark-lint rules by enforcing pipe alignment (`table-pipe-alignment`) and uniform cell padding (`table-cell-padding`) across tables [scripts/align_tables.py:2-11]. The function `process()` parses markdown files, identifies table blocks via `is_table_row()`, calculates maximum column widths, and re-renders aligned tables [scripts/align_tables.py:25-91].

Sources: `scripts/align_tables.py:1-106`

---

# Page: Table Alignment Tool

# Table Alignment Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/align_tables.py](scripts/align_tables.py)
- [scripts/validate_list.py](scripts/validate_list.py)

</details>



The Table Alignment Tool (`scripts/align_tables.py`) is an automation script responsible for enforcing consistent markdown table formatting across the repository's documentation files. It standardizes table layouts to comply with `remark-lint` formatting expectations, ensuring uniform pipe alignments and cell padding.

Sources: [scripts/align_tables.py:1-14]()

---

## Formatting Rules and Standards

The tool enforces two core formatting rules for markdown tables:
1. **`table-pipe-alignment`**: Every pipe character (`|`) in a given column sits at the exact same horizontal offset across all rows. Cells are padded to match the maximum content width of their respective columns [scripts/align_tables.py:6-7]().
2. **`table-cell-padding`**: Exactly one space separates each cell edge from its inner content [scripts/align_tables.py:8]().

The delimiter row uses hyphens (`-`) filled to match the calculated column widths, ensuring alignment with the header and data rows [scripts/align_tables.py:10-11]().

Sources: [scripts/align_tables.py:1-14]()

---

## Implementation and Data Flow

The script processes target markdown files by scanning line-by-line, detecting contiguous table blocks, parsing individual cells, computing maximum column widths, rendering aligned blocks, and conditionally writing changes back with preserved newline endings (`CRLF` or `LF`).

```mermaid
graph TD
    A["MainEntrypoint"] --> B["main"]
    B --> C["process"]
    C --> D["is_table_row"]
    D -->|True| E["BlockCollector"]
    E --> F["split_row"]
    F --> G["align_block"]
    G --> H["render"]
    H --> I["PathWriteBytes"]

    sub-1 [Code Entity Space]
    click A "scripts/align_tables.py"
    click B "scripts/align_tables.py"
    click C "scripts/align_tables.py"
    click D "scripts/align_tables.py"
    click F "scripts/align_tables.py"
    click G "scripts/align_tables.py"
    click H "scripts/align_tables.py"
```
Sources: [scripts/align_tables.py:60-101]()

---

## Key Functions and Data Structures

The script contains a set of modular functions for detecting, splitting, rendering, and writing table structures:

* **`is_table_row(line: str) -> bool`**: Determines if a given string represents a valid markdown table row by checking for leading/trailing pipes (`|`) and a length greater than one [scripts/align_tables.py:25-28]().
* **`split_row(line: str) -> list[str]`**: Strips outer pipes and splits internal cells by `|`, trimming whitespace from each cell [scripts/align_tables.py:30-33]().
* **`render(rows: list[list[str]], widths: list[int]) -> list[str]`**: Pads each cell content according to target column `widths` and wraps them in pipes [scripts/align_tables.py:35-42]().
* **`align_block(rows: list[list[str]]) -> list[str]`**: Takes a block of table rows (header, delimiter, data), calculates column max widths, and generates an aligned markdown structure including the separator row [scripts/align_tables.py:45-57]().
* **`process(path: Path) -> bool`**: Handles file reading, line normalization, newline style detection (`CRLF` vs `LF`), block extraction, and writing back modified text if formatting changes occurred [scripts/align_tables.py:60-91]().
* **`main() -> int`**: Resolves target files from command-line arguments or defaults to recursively searching the repository for all `*.md` files, ignoring `.git` directories [scripts/align_tables.py:94-101]().

```mermaid
graph LR
    InputText["RawMarkdownText"] --> SplitLines["LineSplitting"]
    SplitLines --> RowCheck["is_table_row"]
    RowCheck -->|ValidBlock| SplitCells["split_row"]
    SplitCells --> CalcWidths["align_block"]
    CalcWidths --> Rendered["render"]
    Rendered --> WriteCheck["path_write_bytes"]

    sub-2 [Data Transformation Space]
    click RowCheck "scripts/align_tables.py"
    click SplitCells "scripts/align_tables.py"
    click CalcWidths "scripts/align_tables.py"
    click Rendered "scripts/align_tables.py"
    click WriteCheck "scripts/align_tables.py"
```
Sources: [scripts/align_tables.py:25-101]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/discover-candidates.yml](.github/workflows/discover-candidates.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/traffic-snapshot.yml](.github/workflows/traffic-snapshot.yml)
- [README.zh-CN.md](README.zh-CN.md)
- [lychee.toml](lychee.toml)

</details>



## Purpose and Scope

This page details the automation infrastructure powering `awesome-reverse-engineer-anything` through GitHub Actions. The CI/CD pipelines and scheduled workflows automate routine maintenance tasks, ensuring link health across documentation [.github/workflows/links.yml:1-35](), filtering and ingesting external project candidates [.github/workflows/discover-candidates.yml:1-110](), capturing telemetry snapshots [.github/workflows/traffic-snapshot.yml:1-40](), and maintaining list integrity.

Sources: [.github/workflows/links.yml:1-35](), [.github/workflows/discover-candidates.yml:1-110](), [.github/workflows/traffic-snapshot.yml:1-40]()

---

## 1. Link Checking Architecture (`links.yml` & `lychee.toml`)

Link integrity is enforced automatically via `.github/workflows/links.yml` [.github/workflows/links.yml:1-35]() utilizing the `lycheeverse/lychee-action` engine [.github/workflows/links.yml:31-35](). 

### Triggers and Execution Environment
The link-checker workflow runs under three conditions [.github/workflows/links.yml:3-17]():
- **Push & Pull Request**: Triggered on changes to any Markdown file (`**/*.md`), `lychee.toml`, or the workflow file itself [.github/workflows/links.yml:4-14]().
- **Scheduled Cron**: Executes weekly on Mondays at 06:23 UTC (`23 6 * * 1`) [.github/workflows/links.yml:15-16]().
- **Manual Dispatch**: Supports `workflow_dispatch` [.github/workflows/links.yml:17]().

The workflow checks `README.md`, `README.zh-CN.md`, `CONTRIBUTING.md`, and all files under `docs/*.md` with failure enforcement enabled (`fail: true`) [.github/workflows/links.yml:33-35]().

### Configuration via `lychee.toml`
The behavior of the link checker is fine-tuned using `lychee.toml` [lychee.toml:1-14]():
- **Concurrency & Resilience**: `max_concurrency = 4`, `max_retries = 3`, `retry_wait_time = 5` seconds, and a `timeout = 30` seconds [lychee.toml:1-4]().
- **Exclusions**: Domains that frequently trigger automated bot blocks or login walls (such as `x.com`, `twitter.com`, `npmjs.com`, and `discord.gg`) are excluded from automated link validation and instead verified manually [lychee.toml:6-14]().

```mermaid
graph TD
    A["TriggerEvent"] --> B["links.yml"]
    B --> C["CheckoutRepo"]
    C --> D["LycheeAction"]
    D --> E["lychee.toml"]
    E --> F["MarkdownFiles"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.3.1: Link checking pipeline mapping natural language documentation targets to execution code entities.*

Sources: [.github/workflows/links.yml:1-35](), [lychee.toml:1-14]()

---

## 2. Candidate Ingestion Pipeline (`discover-candidates.yml`)

To discover new reverse-engineering and REA-related repositories across GitHub without polluting the primary catalog, `.github/workflows/discover-candidates.yml` runs a daily automated search [.github/workflows/discover-candidates.yml:1-110]().

### Workflow Execution Flow
1. **Schedule**: Executes daily at 01:00 UTC via cron or manual dispatch [.github/workflows/discover-candidates.yml:6-10]().
2. **Search Queries**: Queries GitHub Search API for projects updated in the last 14 days using specific terms [.github/workflows/discover-candidates.yml:26-36]():
   - `rea-agents`, `morluto/rea`, `"reverse engineer anything"`, `REA reverse engineering`
   - `reverse engineered claude code`, `clean-room reimplementation rust`, `craft-anything`, `"craft anything"`
3. **Deduplication (`known.txt`)**: Extracts all existing GitHub repository references from `README*.md` and `docs/*.md` to build `known.txt` [.github/workflows/discover-candidates.yml:38-42]().
4. **Filtering and Sanitization**:
   - Rejects forks (`isFork`) [.github/workflows/discover-candidates.yml:48]().
   - Drops mirrors, re-uploads, backups, and setup utilities using regular expression checks in `awk` [.github/workflows/discover-candidates.yml:57-70]().
   - Validates that descriptions or repository names explicitly match reverse engineering, decompilation, binary analysis, or REA-specific keywords [.github/workflows/discover-candidates.yml:71-82]().
5. **Issue Queue Update**: Compiles top candidates into a Markdown table (`candidates.tsv`) and creates or updates a single persistent GitHub issue titled `"Maintainer queue: auto-found candidates (not yet reviewed)"` [.github/workflows/discover-candidates.yml:83-110]().

```mermaid
graph TD
    A["DiscoverCandidatesCron"] --> B[".github/workflows/discover-candidates.yml"]
    B --> C["GitHubSearchAPI"]
    C --> D["known.txt"]
    D --> E["DeduplicationAndFiltering"]
    E --> F["candidates.tsv"]
    F --> G["GitHubIssueQueue"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4.3.2: Candidate discovery data flow from GitHub API search queries to maintainer issue review queues.*

Sources: [.github/workflows/discover-candidates.yml:1-110]()

---

## 3. Telemetry & Analytics Capture (`traffic-snapshot.yml`)

Because GitHub retains raw traffic metrics (views, clones, referrers) for only 14 days [.github/workflows/traffic-snapshot.yml:4](), `.github/workflows/traffic-snapshot.yml` automates daily telemetry archiving [.github/workflows/traffic-snapshot.yml:1-40]().

### Implementation Details
- **Trigger**: Runs daily at 03:17 UTC or via manual dispatch [.github/workflows/traffic-snapshot.yml:8-11]().
- **Authentication**: Requires a fine-grained token with repository administration read-only permissions stored as `TRAFFIC_TOKEN`. If unset, the job exits gracefully [.github/workflows/traffic-snapshot.yml:4-6, 25-28]().
- **API Endpoints**: Fetches JSON payloads from GitHub API endpoints [.github/workflows/traffic-snapshot.yml:31-34]():
  - `repos/$REPO/traffic/views` -> `traffic/$DATE/views.json`
  - `repos/$REPO/traffic/clones` -> `traffic/$DATE/clones.json`
  - `repos/$REPO/traffic/popular/referrers` -> `traffic/$DATE/popular_referrers.json`
  - `repos/$REPO/traffic/popular/paths` -> `traffic/$DATE/popular_paths.json`
  - `repos/$REPO` -> `traffic/$DATE/repo.json` (capturing `.stargazers_count`, `.forks_count`, `.subscribers_count`)
- **Artifact Storage**: Uploads the `traffic/` directory as a GitHub Actions artifact with a 90-day retention period [.github/workflows/traffic-snapshot.yml:35-40]().

Sources: [.github/workflows/traffic-snapshot.yml:1-40]()

---

## 4. List Validation (`validate-list.yml`)

While individual validation rules are covered in detail in Section 4.1, the list validation workflow runs continuously as a quality gate. It verifies:
- Tag and license consistency across catalog entries.
- EN-ZH file parity.
- Table cell parity and anchor link correctness.
- Rejection of unverified mirrors and forks.

Sources: [.github/workflows/links.yml:1-35](), [.github/workflows/discover-candidates.yml:1-110]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/case.yml](.github/ISSUE_TEMPLATE/case.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page provides a high-level overview of how contributors propose new entries, what maintainers expect from submissions, and how repo hygiene is maintained. For detailed procedures, see [Submission Workflow](#5.1) and [Agent Instructions and Repo Hygiene](#5.2).

The contribution pipeline enforces strict open-source criteria, evidence verification for reverse-engineering claims (`REA`), license declarations, and automated quality control checks (`CONTRIBUTING.md:5-48`).

Sources:
- `CONTRIBUTING.md:1-48`

---

## Submission Overview

Contributions are accepted via pull requests or structured issues using the case template (`.github/ISSUE_TEMPLATE/case.yml:1-55`). Maintainers look for open-source projects with verified evidence supporting tags such as `REA`, `AI-RE`, `Rebuild`, `Claim?`, or `Manual RE` (`CONTRIBUTING.md:7-20`).

```mermaid
graph TD
    User["Community User"] -->|Opens Issue| CaseTmpl[".github/ISSUE_TEMPLATE/case.yml"]
    User -->|Submits PR| ContribGuide["CONTRIBUTING.md"]
    CaseTmpl -->|Validates Fields| ValScript["scripts/validate_list.py"]
    ContribGuide -->|Enforces Rules| ValScript
    ValScript -->|Checks Alignment| AlignScript["scripts/align_tables.py"]
```
*Figure 1: Contribution ingestion pipeline mapping user submissions through templates and validation scripts.*

Sources:
- `CONTRIBUTING.md:1-48`
- `.github/ISSUE_TEMPLATE/case.yml:1-55`

---

## Child Pages

For specific rules, templates, and automated checks, refer to the child pages:
- **[Submission Workflow](#5.1)**: Detailed breakdown of `CONTRIBUTING.md` rules, `.github/ISSUE_TEMPLATE/case.yml` parameters, pull request workflows, and acceptance criteria.
- **[Agent Instructions and Repo Hygiene](#5.2)**: Guidance from `AGENTS.md` for AI maintainers, `.gitignore` exclusions, `LICENSE` conventions, and asset handling.

```mermaid
graph TD
    Parent["Contributing (Parent)"] --> SubWork["5.1 Submission Workflow"]
    Parent --> AgentHygiene["5.2 Agent Instructions and Repo Hygiene"]
    SubWork --> ValCode["scripts/validate_list.py"]
    SubWork --> AlignCode["scripts/align_tables.py"]
    AgentCode["AGENTS.md"] --> AgentHygiene
```
*Figure 2: Architectural hierarchy bridging contribution documentation to validation scripts and agent maintenance guides.*

Sources:
- `CONTRIBUTING.md:33-48`
- `.github/ISSUE_TEMPLATE/case.yml:1-55`

---

# Page: Submission Workflow

# Submission Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/case.yml](.github/ISSUE_TEMPLATE/case.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page documents the submission workflow, governance rules, and acceptance criteria for proposing new projects or modifying existing entries in `awesome-reverse-engineer-anything`. The workflow relies on strict rule adherence defined in `CONTRIBUTING.md`, structured input collection via GitHub issue and pull request templates, and automated validation scripts executed locally and within GitHub Actions CI pipelines.

---

## 1. Contribution Rules and Tag Taxonomy

Contributions must comply with the foundational criteria outlined in `CONTRIBUTING.md`. The repository prioritizes open-source projects providing public source code access.

### Core Eligibility Criteria
1. **Open-Source Priority**: Entries must link to an open-source repository containing the project's source code (`CONTRIBUTING.md:7`).
2. **Evidence-Backed Cases**: Community cases claiming REA usage must provide explicit evidence via the project's `README`, the author's public post, or an official showcase (`CONTRIBUTING.md:8`).
3. **Wider Wave Classification**: Projects that only claim AI usage without verified reverse-engineering evidence are assigned appropriate tags and placed in separate sections (`CONTRIBUTING.md:9`).
4. **Exclusions**: Mirrors, pure forks, and projects dedicated to bypassing licensing, copying paid features, or distributing copyrighted assets are prohibited (`CONTRIBUTING.md:10`).
5. **X/Social Posts**: Social media posts lacking public code must be routed to `docs/x-posts.md` (`CONTRIBUTING.md:11`).

### Tag Vocabulary
Entries must carry one of the strict tag identifiers defined in the taxonomy (`CONTRIBUTING.md:13-20`):
* `REA`: Supported by evidence (README, post, or showcase) confirming REA was used.
* `AI-RE`: Other or unstated AI-assisted reverse-engineering tools.
* `Rebuild`: Clean-room rewrites lacking reverse-engineering evidence.
* `Claim?`: Unverified entries pending validation.
* `Manual RE`: Reverse-engineered completely by hand without stated AI usage.

Sources: `CONTRIBUTING.md:1-20`

---

## 2. Issue Template Governance (Case Template)

To propose a new project, correct an existing entry, or request a takedown, users must use the GitHub Issue form defined in `.github/ISSUE_TEMPLATE/case.yml`. 

### Schema of the Case Issue Form
The issue template enforces structured metadata collection before an issue can be opened:

```yaml
name: Case
description: Suggest a project, or correct an entry
title: "[Case] "
labels: ["case"]
```
*(See `.github/ISSUE_TEMPLATE/case.yml:1-5`)*

The form collects fields for the project name, project link (preferring source code), tag dropdown selection, evidence link, license, notes/corrections, and mandatory checkbox validations (`.github/ISSUE_TEMPLATE/case.yml:6-55`). Takedown requests from original authors also utilize this "Case" form to initiate evidence archival and removal (`CONTRIBUTING.md:29-32`).

Sources: `CONTRIBUTING.md:29-32`, `.github/ISSUE_TEMPLATE/case.yml:1-55`

---

## Diagram: Submission Routing and Validation Flow

The following diagram maps the transition from natural language inputs (issues and PRs) into the code entity validation pipeline (`scripts/validate_list.py`) and target markdown files.

```mermaid
graph TD
    UserSubmission["User Submission"] --> IssueTemplate["GitHub Issue Case Template .github/ISSUE_TEMPLATE/case.yml"]
    UserSubmission --> PRTemplate["Pull Request Template .github/pull_request_template.md"]
    
    IssueTemplate --> MaintainerReview["Maintainer Review"]
    PRTemplate --> CIValidation["CI GitHub Actions Workflow"]

    CIValidation --> ValidateScript["scripts/validate_list.py"]
    CIValidation --> AlignScript["scripts/align_tables.py"]

    ValidateScript --> CheckTags["Verify Tag Vocabulary CONTRIBUTING.md"]
    ValidateScript --> CheckParity["Verify Bilingual Parity README.md & README.zh-CN.md"]
    ValidateScript --> CheckLedger["Verify Ledger docs/is-it-rea.md"]

    CheckTags --> TargetFiles["Target Repositories README.md"]
    CheckParity --> TargetFilesZh["Target Repositories README.zh-CN.md"]
    CheckLedger --> TargetLedger["Audit Ledger docs/is-it-rea.md"]

    subgraph "Natural Language Space"
        UserSubmission
        IssueTemplate
        PRTemplate
        MaintainerReview
    end

    subgraph "Code Entity Space"
        CIValidation
        ValidateScript
        AlignScript
        CheckTags
        CheckParity
        CheckLedger
        TargetFiles
        TargetFilesZh
        TargetLedger
    end
```

Sources: `CONTRIBUTING.md:13-48`, `.github/ISSUE_TEMPLATE/case.yml:1-55`, `.github/pull_request_template.md:1-48`

---

## 3. Pull Request Template and Submission Requirements

Pull requests must conform to `.github/pull_request_template.md`. Because every entry represents a claim about external work, evidence quality is strictly enforced.

### Pull Request Checklist
Maintainers and contributors must satisfy the following checklist items before merging (`.github/pull_request_template.md:41-48`):

1. **Test Execution**: `python3 scripts/validate_list.py` must report zero errors (`.github/pull_request_template.md:43`).
2. **Link Verification**: Every added link must be functional (`.github/pull_request_template.md:44`).
3. **Licensing and Tagging**: Every case must carry an explicit tag and state its license (`.github/pull_request_template.md:45`).
4. **Ledger Synchronization**: Every case tagged `REA` must include a corresponding verification row in both `docs/is-it-rea.md` and `docs/is-it-rea.zh-CN.md` (`.github/pull_request_template.md:46`).
5. **Bilingual Parity**: `README.md` and `README.zh-CN.md` must be updated simultaneously to reflect identical project catalogs (`.github/pull_request_template.md:32-39`).

Sources: `.github/pull_request_template.md:1-48`

---

## 4. Acceptance Criteria and Validation Pipeline

Automated checks enforce repository integrity. Before opening a PR, contributors must execute validation and formatting tools locally.

### Local Validation Commands
* **List Validation Script**: Executes schema checking, tag vocabulary enforcement, license verification, evidence row matching for `REA` tags, English/Chinese list parity, anchor validity, TOC ordering, and fork/mirror rejections (`CONTRIBUTING.md:43-47`):
  ```bash
  python3 scripts/validate_list.py
  ```
* **Table Alignment Tool**: Automatically formats and aligns markdown table cells (`CONTRIBUTING.md:41`):
  ```bash
  python3 scripts/align_tables.py
  ```
* **Awesome Lint Verification**: Due to intentional deviations from default `awesome-lint` rules (such as permitted duplicate links in shared tables and non-title-cased badge headers), `awesome-lint` must be executed against a pushed branch URL rather than the local working tree (`CONTRIBUTING.md:51-70`):
  ```bash
  npx awesome-lint <repo-url>/tree/<branch>
  ```

Sources: `CONTRIBUTING.md:33-70`

---

## Diagram: Validation Script Execution Logic

The diagram below illustrates the programmatic checks performed by `scripts/validate_list.py` against repository data structures.

```mermaid
graph TD
    InvokeScript["python3 scripts/validate_list.py"] --> LoadFiles["Load README.md & README.zh-CN.md"]
    LoadFiles --> CheckVocabulary["Validate Tag Vocabulary CONTRIBUTING.md"]
    LoadFiles --> CheckLicense["Verify License Field Presence"]
    LoadFiles --> CheckEvidence["Verify REA Evidence Rows in docs/is-it-rea.md"]
    LoadFiles --> CheckParity["Compare EN-ZH List Parity"]
    LoadFiles --> CheckAnchors["Validate In-Page Anchors & TOC Order"]
    LoadFiles --> CheckForks["Reject Mirrors and Pure Forks"]

    CheckVocabulary --> OutputResult{Errors Found?}
    CheckLicense --> OutputResult
    CheckEvidence --> OutputResult
    CheckParity --> OutputResult
    CheckAnchors --> OutputResult
    CheckForks --> OutputResult

    OutputResult -- Yes --> FailCI["Exit 1: Report Validation Errors"]
    OutputResult -- No --> PassCI["Exit 0: Success"]

    subgraph "Validation Script Pipeline"
        InvokeScript
        LoadFiles
        CheckVocabulary
        CheckLicense
        CheckEvidence
        CheckParity
        CheckAnchors
        CheckForks
        OutputResult
    end
```

Sources: `CONTRIBUTING.md:33-48`

---

# Page: Agent Instructions and Repo Hygiene

# Agent Instructions and Repo Hygiene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [docs/press-and-posts.md](docs/press-and-posts.md)
- [docs/press-and-posts.zh-CN.md](docs/press-and-posts.zh-CN.md)

</details>



## Purpose and Scope

This page documents the repository maintenance standards, contributor guidelines for AI coding agents, validation workflows, repository hygiene files (`.gitignore`), and licensing frameworks established in `AGENTS.md`, `.gitignore`, and `LICENSE`. Because `awesome-reverse-engineer-anything` functions as a curated information registry rather than an executable software service, maintenance focuses strictly on claim verification, bilingual document parity, and metadata enforcement via automated Python scripts.

Sources: [AGENTS.md:1-12]()

---

## 1. Core Philosophy and The "One Rule"

The primary mandate for any AI agent or human contributor modifying the catalog is maintaining strict evidentiary standards. Entries represent claims about external projects rather than proprietary code within this repository. 

The fundamental principle governing the `REA` tag is explicit attribution:
* **Do not tag a case `REA`** unless the target project's own README, an official showcase (`rea.tools/showcase/`), or an author-authored post explicitly states that `morluto/rea` was used [AGENTS.md:15-20]().
* Do not infer tool usage based on project adjacency, ecosystem overlap, or similarity in output [AGENTS.md:18-19]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["External Project README"]
        B["Author Post on X / Blog"]
        C["Official Showcase Page"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["README.md"]
        E["README.zh-CN.md"]
        F["docs/is-it-rea.md"]
        G["scripts/validate_list.py"]
    end

    A -->|"Explicit Statement"| G
    B -->|"Author Attestation"| G
    C -->|"Showcase Reference"| G
    G -->|"Enforces Tag Rule"| D
    G -->|"Enforces Tag Rule"| E
    G -->|"Validates Evidence Row"| F
```
*Figure 1: Bridging natural language claims to structural validation records.*

Sources: [AGENTS.md:15-24]()

---

## 2. Taxonomy and Tag Enforcement Rules

Every project entry must carry an explicitly defined tag indicating the reverse-engineering methodology or AI tooling utilized. These tags are validated automatically by `scripts/validate_list.py`.

### Tag Definitions and Evidence Mapping

| Tag | Meaning | Evidence Required |
| :--- | :--- | :--- |
| `REA` | `morluto/rea` was used [AGENTS.md:29]() | README, author's post, or official showcase [AGENTS.md:29]() |
| `AI-RE` | Other or unstated AI tools [AGENTS.md:30]() | README or post naming alternative tools [AGENTS.md:30]() |
| `Rebuild` | Clean-room rewrite, no RE evidence [AGENTS.md:31]() | README stating clean-room approach [AGENTS.md:31]() |
| `Claim?` | Not yet verified [AGENTS.md:32]() | Nothing conclusive found [AGENTS.md:32]() |
| `Manual RE` | Reverse-engineered by hand, no AI stated [AGENTS.md:33]() | README with no AI mention [AGENTS.md:33]() |

Tags may be qualified with context, such as `REA (showcase)`, `REA (partial)`, or `REA (author's post)` [AGENTS.md:35](). Chinese catalog variants use corresponding equivalents (`REA`, `AI 逆向`, `重写`, `待核实`, `手工逆向`) [AGENTS.md:37]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H["Project Documentation"]
        I["Author Claims"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        J["scripts/validate_list.py"]
        K["README.md Tags"]
        L["AGENTS.md Rules"]
    end

    H -->|"Inspects Text"| J
    I -->|"Evaluates Attestation"| J
    L -->|"Provides Schema"| J
    J -->|"Enforces Formatting"| K
```
*Figure 2: Tag resolution pipeline mapped to validation scripts.*

Sources: [AGENTS.md:25-38]()

---

## 3. Structural Parity and Localization Conventions

To ensure uniform synchronization between English and Chinese editions, the repository enforces rigid structural pairing rules.

1. **Bilingual Parity**: English (`README.md`) and Chinese (`README.zh-CN.md`) catalogs must contain identical project entries [AGENTS.md:68-70](). The validation script fails if either file contains an entry missing from its sibling [AGENTS.md:69-70]().
2. **Translation Document Pairs**: Companion documentation files (e.g., `docs/x-posts.md` and `docs/x-posts.zh-CN.md`, as well as `docs/press-and-posts.md` and `docs/press-and-posts.zh-CN.md`) must mirror each other's updates [AGENTS.md:71-74]().
3. **Cross-Referencing**: English documents must not direct readers to Chinese-only files, with the sole exception of the top-level language switcher linking a document to its localized sibling [AGENTS.md:75-78]().
4. **Evidence Tracking**: Every `REA`-tagged case must possess a corresponding tracking row within `docs/is-it-rea.md` and its Chinese equivalent [AGENTS.md:79-80]().

Sources: [AGENTS.md:68-84](), [docs/press-and-posts.md:1-28](), [docs/press-and-posts.zh-CN.md:1-28]()

---

## 4. Automated Hygiene and Local Verification Pipeline

Before opening a pull request, contributors and AI agents must execute local validation scripts to verify constraints, markdown syntax, and table alignments [AGENTS.md:93-109]().

### Local Verification Commands

```bash
# Execute structural, parity, and tag validation
python3 scripts/validate_list.py

# Format and align Markdown tables
python3 scripts/align_tables.py
```

The validation pipeline enforces:
* Presence of mandatory tags for every case [AGENTS.md:64]()
* Explicit license status declarations (`MIT`, `Apache-2.0`, `GPL-3.0`, `CC0-1.0`, `No license file`, `none`, or `source-available, not open source`) [AGENTS.md:65-67]()
* Strict EN-ZH document parity [AGENTS.md:68-70]()
* Absence of mirrors, pure forks, or copyright-bypassing utilities [AGENTS.md:81-83]()

### Repository Hygiene and Git Configuration

The repository root maintains minimal auxiliary clutter, controlled via `.gitignore`:
```text
__pycache__/
*.pyc
```
This ensures Python-based validation tooling artifacts are excluded from version control [-.gitignore:1-3]().

### Licensing Framework

The repository is licensed under the **Creative Commons CC0 1.0 Universal (CC0 1.0) Public Domain Dedication** [LICENSE:1-3](). Under this waiver, authors dedicate their contributions to the public domain to the maximum extent permitted by law, ensuring frictionless aggregation of public research data [LICENSE:20-38]().

Sources: [AGENTS.md:62-118](), [.gitignore:1-2](), [LICENSE:1-121]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/is-it-rea.md](docs/is-it-rea.md)
- [docs/what-is-rea.md](docs/what-is-rea.md)
- [scripts/align_tables.py](scripts/align_tables.py)
- [scripts/validate_list.py](scripts/validate_list.py)

</details>



## Purpose and Scope

This page defines the core terminology, technical components, auditing taxonomies, and automation structures used across the `awesome-reverse-engineer-anything` repository. It bridges natural language descriptions, external reverse-engineering tools, and the internal codebase symbols (such as Python classes, validation rules, and document pairs) implemented to maintain catalog integrity.

Sources: [README.md:1-63](), [scripts/validate_list.py:1-49](), [docs/is-it-rea.md:1-36]()

---

## Core Definitions and Concepts

* **`REA`**: Short for **Reverse Engineer Anything**, specifically pointing to [morluto/rea](https://github.com/morluto/rea), an open-source Model Context Protocol (MCP) server and command-line interface (`rea-agents`) [README.md:25, docs/what-is-rea.md:11]. It allows AI coding agents to interact with native binaries, Electron applications, .NET assemblies, Android APKs, and firmware without source code [README.md:25]. In catalog taxonomies, it also designates the broader wave of agent-driven reverse engineering [README.md:27].
* **`rea-agents`**: The official npm package distribution for the REA CLI and MCP integration tools, installed and registered via commands like `npx rea-agents setup` [docs/what-is-rea.md:19].
* **`MCP` (Model Context Protocol)**: The underlying protocol standard utilized by REA and advanced coding assistants to communicate securely with external analysis tools and environment context [README.md:25].
* **`AI-RE`**: A classification tag applied when a project uses AI-assisted reverse engineering tools other than REA (such as raw Claude Code or Codex sessions paired directly with Ghidra or IDA MCP servers), or when no explicit tool is documented [README.md:32].
* **`Rebuild`**: A catalog tag denoting clean-room software rewrites or reimplementations performed without reverse-engineering evidence or underlying binary analysis [README.md:33].
* **`Claim?`**: A tag assigned to entries whose utilization of REA or AI-assisted reverse engineering remains unverified by source repositories or primary documentation [README.md:34].
* **`Manual RE`**: A classification tag for traditional, human-driven reverse engineering efforts carried out without AI agent automation or generative tooling [README.md:49].

Sources: [README.md:25-34](), [docs/what-is-rea.md:11-19]()

---

## Verification and Testbed Metrics

* **`Confirmed` / `Partial` / `Not Verified` / `Not REA`**: Result categories maintained in the audit ledger (`docs/is-it-rea.md`) [docs/is-it-rea.md:9-15]. A `Confirmed` status means the target repository's README, agent configuration files (`AGENTS.md`, `CLAUDE.md`), or official showcases explicitly state that REA was utilized [docs/is-it-rea.md:11]. `Partial` indicates REA was employed for isolated sub-tasks [docs/is-it-rea.md:12].
* **`rea-lab`**: An empirical controlled-test repository (`pablodiazjorge/rea-lab`) featuring 482 preregistered Claude Code runs used to evaluate whether REA improves agent solve rates [docs/is-it-rea.md:16].
* **`leanrea`**: A comparative evaluation testbed (`aicodeking/leanrea`) containing 36 runs designed to measure the cost and effectiveness of plain CLI skills versus full REA workflows [docs/is-it-rea.md:16].

Sources: [docs/is-it-rea.md:9-16]()

---

## Catalog and Architectural Mapping

* **`by-app`**: A specialized cross-reference index (`docs/by-app.md` and `docs/by-app.zh-CN.md`) mapping proprietary or closed-source applications to their corresponding open-source replacement projects, recording licensing data and project status [README.md:44, scripts/validate_list.py:42].
* **`doc pairs`**: Designated tuples of bilingual markdown files (e.g., English and Chinese documentation pages like `docs/x-posts.md` and `docs/x-posts.zh-CN.md`) enforced for structural parity and parallel link distribution via `DOC_PAIRS` in `scripts/validate_list.py` [scripts/validate_list.py:47-52].
* **`Ghidra` / `IDA` / `JADX` / `Hopper`**: Commercial or open-source binary decompilers and static analysis suites that REA orchestrates in the background; REA itself does not decompile binaries natively, but aggregates outputs from these engines as agent evidence [README.md:25, docs/what-is-rea.md:15].

Sources: [README.md:25](), [docs/what-is-rea.md:15](), [scripts/validate_list.py:42-52]()

---

## Tooling and Automation Terminology

* **`validate_list.py`**: The core Python validation script (`scripts/validate_list.py`) that checks the repository against rules specified in `CONTRIBUTING.md`, validating tag vocabularies, license declarations, documentation parity, anchor links, and mirror/fork exclusions [scripts/validate_list.py:1-23].
* **`align_tables.py`**: A formatting utility script (`scripts/align_tables.py`) that standardizes Markdown table delimiters and cell padding to satisfy strict linting rules [scripts/align_tables.py:4-14].
* **`Entry`**: A Python data parsing class defined in `scripts/validate_list.py` (`Entry`) that captures individual markdown list items with attributes including `file`, `line_no`, `name`, `url`, `text`, `section`, `tags`, and `has_license` [scripts/validate_list.py:171-180].
* **`lychee`**: An external link-checking engine integrated through GitHub Actions workflows and configuration files (`lychee.toml`) to scan and verify URL integrity across documentation [Wiki Table of Contents: 4.3].

Sources: [scripts/validate_list.py:1-23](), [scripts/align_tables.py:4-14](), [scripts/validate_list.py:171-180]()

---

## Natural Language Space to Code Entity Space Mappings

### Diagram 1: Parsing Natural Language Tags into the `Entry` Data Model

```mermaid
graph TD
    NaturalLanguageTag["NaturalLanguageTag('REA', 'AI-RE', 'Rebuild')"] --> MarkdownTableLine["MarkdownTableLine('| Project | Tag | Note |')"]
    MarkdownTableLine --> parse_file["scripts/validate_list.py:parse_file"]
    parse_file --> EntryClass["scripts/validate_list.py:Entry"]
    EntryClass --> SectionCheck["scripts/validate_list.py:CASE_SECTIONS"]
    SectionCheck --> ValidationPipeline["scripts/validate_list.py:validate_list"]
```

Sources: [scripts/validate_list.py:55-62](), [scripts/validate_list.py:79-92](), [scripts/validate_list.py:171-195]()

### Diagram 2: Bilingual Documentation Parity and `DOC_PAIRS` Integration

```mermaid
graph TD
    EnglishDoc["EnglishDocument('docs/x-posts.md')"] --> normalise_link["scripts/validate_list.py:normalise_link"]
    ChineseDoc["ChineseDocument('docs/x-posts.zh-CN.md')"] --> normalise_link
    normalise_link --> DOC_PAIRS["scripts/validate_list.py:DOC_PAIRS"]
    DOC_PAIRS --> ParityCheck["ParityValidationLogic"]
    ParityCheck --> LinkResolution["scripts/validate_list.py:all_links"]
```

Sources: [scripts/validate_list.py:47-52](), [scripts/validate_list.py:150-168]()