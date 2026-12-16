# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/assets/hero.png](docs/assets/hero.png)
- [docs/assets/how-it-works.png](docs/assets/how-it-works.png)

</details>



## Purpose and Scope
The `mcode-stack` repository provides runnable agent skills, workflows, and operational checklists used by the MiniMax Code team to build and maintain MiniMax Code [README.md:14-22](). Rather than acting as a static collection of prompts or theoretical best practices, the repository contains production-tested configurations, modular skills, and execution pipelines designed to run directly inside agent runtimes like Claude Code, Codex, and MiniMax Code [README.md:16-22](). 

This parent page introduces the core primitives of the repository—**Stacks**, **Skills**, **Notes**, and the **Marketplace**—and outlines how they integrate. For detailed execution steps, see [Installation and Getting Started](#1.1). For a structural breakdown of the directory hierarchy, see [Repository Layout and Documentation Assets](#1.2).

Sources: `README.md:14-22`

---

## Core Primitives and Architecture

The codebase organizes agent capabilities into discrete, versioned packages. Understanding how these entities map from conceptual operations to concrete filesystem paths clarifies the architecture:

| Primitive | Description | Code Entity / Path |
| --- | --- | --- |
| **Stack** | A cohesive bundle of skills, workflows, and manifests representing an engineering domain. | `stacks/ronny/`, `stacks/jiachen/`, `stacks/req-tpm/` [README.md:121-123]() |
| **Skill** | An atomic, capability-defining unit containing behavioral instructions and rules. | `SKILL.md` inside subdirectories like `stacks/ronny/skills/subagent-split-check/` [README.md:20-22](), [README.md:127]() |
| **Workflow** | High-level role definitions and day-to-day execution patterns for engineering teams. | `WORKFLOW.md` within respective stack directories |
| **Notes** | Engineering articles detailing the rationale behind specific harness and context optimizations. | `notes/` |
| **Marketplace** | Configuration registries distributing stacks as installable agent plugins. | `.claude-plugin/marketplace.json`, `.agents/plugins/marketplace.json` |

### Ecosystem Overview
The following diagram maps the high-level user and agent interaction space to concrete code directories and module assets within the repository:

```mermaid
graph TD
    UserSpace["User Intent / Agent Runtime"] --> MarketplaceReg["Marketplace Registry (.claude-plugin/marketplace.json)"]
    MarketplaceReg --> RonnyStack["stacks/ronny/ (R&D Lead Stack)"]
    MarketplaceReg --> JiachenStack["stacks/jiachen/ (Loop-Lifting & Content)"]
    MarketplaceReg --> ReqTpmStack["stacks/req-tpm/ (Requirement Management)"]
    
    RonnyStack --> RonnySkill["SKILL.md (subagent-split-check, long-session-check)"]
    JiachenStack --> JiachenSkill["SKILL.md (lifting-loops, making-content)"]
    ReqTpmStack --> ReqSkill["SKILL.md (req-intake, req-track)"]
    
    RonnySkill --> Runtime["~/.agents/skills/ or Runtime Plugin Engine"]
    JiachenSkill --> Runtime
    ReqSkill --> Runtime
```
*Diagram: Relationship between agent runtimes, marketplace registries, and stack execution paths.*

Sources: `README.md:20-22`, `README.md:121-123`

---

## Skill Installation and Discovery

Skills can be installed via CLI marketplace commands, automated installation scripts, or direct local file copying. The runtime environment scans specific fallback directories for `SKILL.md` bundles [README.md:103-110]().

### Installation Flow
The execution path for setting up skills through the installation utility is modeled below:

```mermaid
graph LR
    UserCLI["User executes scripts/install.sh"] --> PathCheck{"Which CLI is on PATH?"}
    PathCheck -->|claude or codex| PluginRun["Execute runtime plugin install command"]
    PathCheck -->|fallback / none| LocalCopy["Copy stack folder to ~/.agents/skills/"]
    LocalCopy --> Discovery["MiniMax Code / Codex skill scanner detects SKILL.md"]
    PluginRun --> Discovery
```
*Diagram: Mapping installation commands to local agent runtime discovery directories.*

Sources: `README.md:46-50`, `README.md:103-110`

---

## Child Pages Reference

This wiki is organized into the following child sections for deep technical dives:
- **[Installation and Getting Started](#1.1)** — Detailed instructions on installing stacks via marketplace commands, executing `scripts/install.sh`, and managing manual skill search paths [README.md:33-69]().
- **[Repository Layout and Documentation Assets](#1.2)** — Comprehensive tour of top-level directories (`stacks/`, `notes/`, `community/`, `templates/`, `docs/`, `scripts/`, `.github/`) and documentation architecture.

Sources: `README.md:33-69`

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [scripts/install.sh](scripts/install.sh)

</details>



## Purpose and Scope
This document details the installation mechanics, runtime marketplaces, automated setup scripts, and manual discovery paths for `mcode-stack`. It covers how stacks (`ronny`, `jiachen`, and `req-tpm`) are distributed through agent runtimes (Claude Code, Codex, and MiniMax Code), how the automated bash installer `scripts/install.sh` functions under different environment constraints, and where agents expect skills to be placed on disk for automatic discovery.

Sources: `README.md:1-118`, `.claude-plugin/marketplace.json:1-42`, `scripts/install.sh:1-78`

---

## 1. Marketplace and Runtime Installation Architecture
The repository functions as a plugin marketplace containing stacks packaged as isolated plugins. Runtimes such as Claude Code, Codex, and MiniMax Code parse the central marketplace registry configuration located at `.claude-plugin/marketplace.json` to resolve stack sources, authors, and descriptions.

### Diagram: User Intent to Marketplace Registry Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserInstallsRonnyStack"] -->|RunsCLICommand| B["ClaudeCodeOrCodexCLI"]
    end

    subgraph "CodeEntitySpace"
        B -->|QueriesRegistry| C[".claude-plugin/marketplace.json"]
        C -->|ResolvesPluginSource| D["stacks/ronny"]
        D -->|RegistersSkills| E["SKILL.mdFiles"]
    end

    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
Sources: `README.md:31-69`, `.claude-plugin/marketplace.json:1-42`

### Claude Code Installation
Claude Code allows installing a stack directly via arguments or interactive commands. The runtime references the `MiniMax-AI/mcode-stack` repository, resolving plugin entries defined in `.claude-plugin/marketplace.json`:

```bash
claude plugin install ronny --marketplace MiniMax-AI/mcode-stack
```
*(Source: `README.md:33-38`)*

Inside an active session:
```bash
/plugin install ronny --marketplace MiniMax-AI/mcode-stack
```
*(Source: `README.md:40-44`)*

### Codex Installation
Codex integrates via its own plugin subsystem, requiring the marketplace to be explicitly added before pulling individual stack plugins:
```bash
codex plugin marketplace add MiniMax-AI/mcode-stack
codex plugin add ronny@mcode-stack
```
*(Source: `README.md:58-64`)*

### MiniMax Code Desktop Marketplace
MiniMax Code reads the repository as a native marketplace. Users navigate to **Plugins**, select **Add marketplace**, and supply `MiniMax-AI/mcode-stack`. Stacks populate as individual togglable plugins (`ronny`, `jiachen`, and `req-tpm`).

Sources: `README.md:31-118`, `.claude-plugin/marketplace.json:1-42`

---

## 2. Automated Installation Script (`scripts/install.sh`)
When automated scripts or non-runtime environments are used, `scripts/install.sh` handles installation logic. It inspects the local environment for `claude` or `codex` executables on the `PATH`, falling back to file-system copying if neither binary is present.

### Diagram: Execution Flow of scripts/install.sh
```mermaid
graph TD
    subgraph "ExecutionFlow"
        Start["scripts/install.shSTACK"] --> CheckArgs["ValidateStackNameRegex"]
        CheckArgs --> ResolvePath["SetROOTAndSRC"]
        ResolvePath --> HasClaude{"command -v claude"}
        HasClaude -- Yes --> RunClaude["claude plugin install"]
        HasClaude -- No --> HasCodex{"command -v codex"}
        HasCodex -- Yes --> RunCodex["codex plugin add"]
        HasCodex -- No --> CopySkillsFn["copy_skills"]
        CopySkillsFn --> TargetDir["~/.agents/skills/"]
    end

    style Start fill:none,stroke:#000,stroke-width:1px
    style CopySkillsFn fill:none,stroke:#000,stroke-width:1px
    style TargetDir fill:none,stroke:#000,stroke-width:1px
```
Sources: `scripts/install.sh:1-78`

### Script Implementation Logic
The script performs strict validation on stack names, ensuring only lowercase letters, digits, and hyphens are accepted (`^[a-z][a-z0-9-]*$`) [scripts/install.sh:28-31](). 

If CLI tools are absent, `copy_skills()` iterates over directories inside `stacks/${STACK}/skills`, verifying the existence of `SKILL.md` before purging stale versions and copying fresh skill trees into `~/.agents/skills/` [scripts/install.sh:41-60]().

Sources: `scripts/install.sh:1-78`

---

## 3. Manual Skill Discovery Paths
Runtimes scan specific localized and global directory structures to discover individual skills without full marketplace registration. Each skill directory must contain a valid `SKILL.md` file.

| Scope | Path Pattern | Runtime Discovery |
| :--- | :--- | :--- |
| **Project-local** | `.minimax/skills/*/`, `.claude/skills/*/`, `.agents/skills/*/` | Scanned exclusively for the current repository workspace context. |
| **Global (All Projects)** | `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/` | Scanned across all sessions on the host machine. |

Sources: `README.md:100-117`

Manual installation for a single skill (e.g., `long-command-check`) is performed by cloning the repository and copying the target skill directory [README.md:70-80]().

Sources: `README.md:70-117`

---

# Page: Repository Layout and Documentation Assets

# Repository Layout and Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/hero-zh.png](docs/assets/hero-zh.png)
- [docs/assets/how-it-works-zh.png](docs/assets/how-it-works-zh.png)
- [docs/assets/skills-map-zh.png](docs/assets/skills-map-zh.png)
- [docs/assets/skills-map.png](docs/assets/skills-map.png)

</details>



This section documents the top-level directory structure of the `mcode-stack` repository and examines the documentation assets and visual diagrams embedded within the core `README.md` [README.md:1-140](). It details how directory organization aligns with plugin distribution and how visual assets map natural language concepts to concrete code entities.

## Top-Level Directory Architecture

The repository layout segregates runnable agent skills (`stacks/`), deep-dive engineering articles (`notes/`), community-contributed packages (`community/`), scaffolding templates (`templates/`), documentation assets (`docs/`), automation utilities (`scripts/`), and GitHub CI workflows (`.github/`).

```mermaid
graph TD
    Root["mcode-stack root"] --> Stacks["stacks/"]
    Root --> Notes["notes/"]
    Root --> Community["community/"]
    Root --> Templates["templates/"]
    Root --> Docs["docs/"]
    Root --> Scripts["scripts/"]
    Root --> Github[".github/"]

    Stacks --> RonnyStack["ronny/ (R&D lead stack)"]
    Stacks --> ReqTpmStack["req-tpm/ (Requirement management)"]
    Stacks --> JiachenStack["jiachen/ (Loop-lifting & content)"]

    Notes --> NoteFiles["Articles 01-05 (.md)"]
    Community --> CommunityStacks["Community packages"]
    Templates --> StackTemplate["stack-template/"]
    Docs --> Assets["assets/ (hero.png, skills-map.png)"]
    Scripts --> InstallScript["install.sh"]
    Scripts --> CheckScript["check.mjs"]
    Github --> Workflows["workflows/validate.yml"]

    classDef default stroke:#333,fill:#fff;
```

* Top-level directory routing and structure mapped to functional components `[README.md:8-28]()`.

### Directory Roles and File Entities

- `stacks/`: Contains self-contained plugin stacks (`ronny/`, `req-tpm/`, `jiachen/`) featuring individual `SKILL.md` definitions and checklists `[README.md:20-21]()`, `[README.md:127-139]()`.
- `notes/`: Houses technical engineering notes (Notes 01 through 05) analyzing subagent scaling, context taxation, compaction, and cache invalidation.
- `community/`: Reserved namespace for community-authored stacks governed by the public-safe content policy.
- `templates/`: Contains `stack-template/` used for scaffolding new agent stacks with standardized manifest formatting.
- `docs/`: Holds documentation images and visual assets (`docs/assets/`) referenced by markdown entrypoints `[README.md:2-3]()`, `[README.md:121-123]()`.
- `scripts/`: Utility scripts including `install.sh` for local environment deployment and `check.mjs` for validation `[README.md:47-49]()`.
- `.github/`: CI configurations, issue templates, and GitHub Action workflows (`validate.yml`) `[README.md:7-7]()`.

Sources: `[README.md:1-140]()`

---

## Documentation Assets and Visual Mapping

The repository utilizes architectural diagrams stored in `docs/assets/` to bridge high-level operational concepts ("Natural Language Space") with concrete runtime implementations and file structures ("Code Entity Space"). 

```mermaid
graph LR
    NL1["Natural Language: Plan & Split Work"] --> CE1["stacks/ronny/skills/subagent-split-check/SKILL.md"]
    NL2["Natural Language: Context & Tool Auditing"] --> CE2["stacks/ronny/skills/tool-budget-audit/SKILL.md"]
    NL3["Natural Language: Long Session Compaction"] --> CE3["stacks/ronny/skills/long-session-check/SKILL.md"]
    NL4["Natural Language: Independent Code Review"] --> CE4["stacks/ronny/skills/independent-review/SKILL.md"]
    
    subgraph "Natural Language Space"
        NL1
        NL2
        NL3
        NL4
    end

    subgraph "Code Entity Space"
        CE1
        CE2
        CE3
        CE4
    end
```

* Mapping operational engineering workflows from natural language definitions to concrete `SKILL.md` code paths `[README.md:125-139]()`.

### Asset Pipeline and Embedding

The `README.md` file embeds visual assets to communicate runtime architectures instantly:
- `docs/assets/hero.png` and `docs/assets/hero-zh.png`: Header banners establishing the core system identity and targeted runtime (`MiniMax Code`) `[README.md:2-3]()`.
- `docs/assets/skills-map.png` and `docs/assets/skills-map-zh.png`: Comprehensive matrix visualizing skill categorization across daily engineering lifecycles `[README.md:121-123]()`.

```mermaid
graph TD
    Markdown["README.md"] --> HeroImg["docs/assets/hero.png"]
    Markdown --> MapImg["docs/assets/skills-map.png"]
    
    HeroImg --> RenderRuntime["Markdown Rendering Engine"]
    MapImg --> RenderRuntime
    
    RenderRuntime --> UI["GitHub UI / MiniMax Desktop View"]

    classDef default stroke:#333,fill:#fff;
```

* Data flow pipeline showing how documentation assets are bound to markdown source files and rendered across distribution channels `[README.md:1-140]`.

Sources: `[README.md:1-140]()`, `[docs/assets/hero-zh.png:1-32]()`, `[docs/assets/skills-map.png:1-5]()`

---

# Page: Plugin and Marketplace Architecture

# Plugin and Marketplace Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [stacks/README.md](stacks/README.md)

</details>



This section provides a high-level overview of how team stacks are packaged, structured, and distributed as plugins across multiple agent runtimes. Stacks encapsulate runnable agent skills, workflows, and plain-text checklists [stacks/README.md:1-11](). 

For comprehensive details, refer to the following child pages:
- [Marketplace Registries](#2.1) — Covers registry files like `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json`, plugin entries, categories, and source paths.
- [Per-Stack Plugin Manifests](#2.2) — Covers manifest flavors (`plugin.json`, `.claude-plugin`, `.codex-plugin`, `.minimax-plugin`), required fields, skill registration, and versioning.
- [Stack Template and Authoring a New Stack](#2.3) — Covers `templates/stack-template` scaffolding, directory conventions, naming rules, `WORKFLOW.md`, and example `SKILL.md`.

---

## Architecture Overview

The plugin and marketplace architecture bridges natural language instructions with executable runtime structures. Stacks reside under the `stacks/` directory [stacks/README.md:3-11]() and are registered in marketplace JSON files so that agent runtimes can discover, install, and execute them.

### Diagram: Marketplace Discovery to Stack Resolution

```mermaid
graph TD
    User[""User Agent Runtime""] --> MarketplaceJSON["".claude-plugin/marketplace.json""]
    MarketplaceJSON --> RonnyPlugin[""./stacks/ronny""]
    MarketplaceJSON --> JiachenPlugin[""./stacks/jiachen""]
    MarketplaceJSON --> ReqTpmPlugin[""./stacks/req-tpm""]
    RonnyPlugin --> ManifestRonny[""stacks/ronny/.minimax-plugin/plugin.json""]
    JiachenPlugin --> ManifestJiachen[""stacks/jiachen/.minimax-plugin/plugin.json""]
    ReqTpmPlugin --> ManifestReqTpm[""stacks/req-tpm/.minimax-plugin/plugin.json""]
    Validator[""scripts/check.mjs""] --> MarketplaceJSON
    Validator --> ManifestRonny
```
*Sources: [.claude-plugin/marketplace.json:1-41](), [stacks/README.md:1-35]()*

---

## Marketplace Registries Overview

Marketplace registries act as the central index for discoverable plugins. The repository maintains registry files such as `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` [.claude-plugin/marketplace.json:1-41](). Each entry specifies metadata including the plugin `name`, relative `source` path, `description`, `category`, and `author` information [.claude-plugin/marketplace.json:9-40]().

For detailed schema definitions, plugin entry formats, and category mappings, see [Marketplace Registries](#2.1).

*Sources: [.claude-plugin/marketplace.json:1-41]()*

---

## Per-Stack Plugin Manifests Overview

Every stack functions as an independent plugin package equipped with manifest files that define its interface to the agent runtime. The architecture supports four manifest flavors (`plugin.json`, `.claude-plugin`, `.codex-plugin`, `.minimax-plugin`) to ensure cross-runtime compatibility [stacks/README.md:5-20](). These manifests declare required fields, register underlying skills, and track semantic versioning.

For details on manifest attributes, schema differences, and skill registration rules, see [Per-Stack Plugin Manifests](#2.2).

*Sources: [stacks/README.md:1-35]()*

---

## Stack Authoring and Scaffolding Overview

New team stacks are created by copying the canonical scaffolding template located at `templates/stack-template` into the `stacks/` directory [stacks/README.md:17-19](). Stack names must adhere to strict naming conventions (lowercase letters, digits, and hyphens) which double as the directory name and the plugin identifier [stacks/README.md:17-18](). Authors define execution guides via `WORKFLOW.md` and individual skills via `SKILL.md` files [stacks/README.md:19-20]().

### Diagram: Multi-Runtime Plugin Package Structure

```mermaid
graph TD
    StackDir[""stacks/id (Stack Directory)""] --> MinimaxPlugin["".minimax-plugin/plugin.json""]
    StackDir --> ClaudePlugin["".claude-plugin/plugin.json""]
    StackDir --> CodexPlugin["".codex-plugin/plugin.json""]
    StackDir --> WorkflowFile[""WORKFLOW.md""]
    StackDir --> SkillFile[""SKILL.md""]
    ValidationScript[""scripts/check.mjs""] --> StackDir
```
*Sources: [stacks/README.md:15-28]()*

For step-by-step authoring guidelines, directory conventions, and validation workflows using `scripts/check.mjs`, see [Stack Template and Authoring a New Stack](#2.3).

*Sources: [stacks/README.md:15-35]()*, [.claude-plugin/marketplace.json:1-41]()

---

# Page: Marketplace Registries

# Marketplace Registries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)

</details>



This page covers the architectural implementation of the two marketplace registries in `mcode-stack`: `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` [`.claude-plugin/marketplace.json:1-41]`, `[.agents/plugins/marketplace.json:1-44]`. These files serve as the central manifest hubs that bind the individual stacks (`ronny`, `jiachen`, `req-tpm`) to agent runtime environments (Claude Code and general agent plugins interfaces), declaring their metadata, category classifications, installation policies, and local source paths.

---

## 1. Claude Code Marketplace Registry (`.claude-plugin/marketplace.json`)

The Claude Code marketplace registry complies with the schema defined at `https://json.schemastore.org/claude-code-marketplace.json` [`.claude-plugin/marketplace.json:2`]. It exposes the overarching stack repository metadata—including name, description, and owner info—while defining the concrete list of plugin bundles available for installation [`.claude-plugin/marketplace.json:3-9`].

### Registry Structure and Fields

Each plugin entry inside the `plugins` array exposes strict metadata fields utilized by Claude Code to index, describe, and link the installed capabilities:

* `name`: The unique identifier string for the plugin (`ronny`, `jiachen`, `req-tpm`).
* `source`: Relative filesystem path pointing to the root directory of the stack (`./stacks/ronny`, etc.).
* `description`: A comprehensive summary of the workflows and self-check skills provided by the stack.
* `category`: Broad classification mapping (`Code` or `Productivity`).
* `author`: Metadata object indicating ownership/authorship.
* `homepage`: External URL pointing to the stack's source folder or contributor's dotfiles repository.

```json
{
  "$schema": "https://json.schemastore.org/claude-code-marketplace.json",
  "name": "mcode-stack",
  "description": "Workflows and skills the MiniMax Code team uses to build MiniMax Code...",
  "owner": {
    "name": "MiniMax Code team",
    "url": "https://github.com/MiniMax-AI/mcode-stack"
  },
  "plugins": [ ... ]
}
```

Sources: `[.claude-plugin/marketplace.json:1-10]()`

---

## 2. General Agent Plugins Registry (`.agents/plugins/marketplace.json`)

Complementing the Claude Code format, the `.agents/plugins/marketplace.json` file serves the broader agent plugin infrastructure `[.agents/plugins/marketplace.json:1-44]`. It defines an interface display name (`MCode Stack`) and structures source configurations using explicit source objects and execution runtime policies `[.agents/plugins/marketplace.json:3-18]`.

### Policy and Source Object Mapping

Unlike the flat string path in the Claude Code registry, the agent plugins registry wraps local paths into source specifiers and policy blocks:

```json
{
  "name": "ronny",
  "source": {
    "source": "local",
    "path": "./stacks/ronny"
  },
  "policy": {
    "installation": "AVAILABLE",
    "authentication": "ON_INSTALL"
  },
  "category": "Developer Tools"
}
```

Sources: `[.agents/plugins/marketplace.json:7-18]()`

---

## 3. Comparative Plugin Matrix

The following table details how each stack is represented across both marketplace registries, linking natural language definitions to specific file paths and categories.

| Plugin Name | Registry File | Source Path | Category | Author / Homepage |
| :--- | :--- | :--- | :--- | :--- |
| `ronny` | `[.claude-plugin/marketplace.json]()` | `./stacks/ronny` | `Code` | Ronny (MiniMax Code team) |
| `ronny` | `[.agents/plugins/marketplace.json]()` | `./stacks/ronny` | `Developer Tools` | *Implicit local policy* |
| `jiachen` | `[.claude-plugin/marketplace.json]()` | `./stacks/jiachen` | `Productivity` | Jiachen (`yujiachen-y/dotfiles`) |
| `jiachen` | `[.agents/plugins/marketplace.json]()` | `./stacks/jiachen` | `Productivity` | *Implicit local policy* |
| `req-tpm` | `[.claude-plugin/marketplace.json]()` | `./stacks/req-tpm` | `Productivity` | MiniMax Code team |
| `req-tpm` | `[.agents/plugins/marketplace.json]()` | `./stacks/req-tpm` | `Productivity` | *Implicit local policy* |

Sources: `[.claude-plugin/marketplace.json:10-40]`, `[.agents/plugins/marketplace.json:6-43]()`

---

## 4. Registry Architecture & Data Flow

This diagram bridges the natural language concepts of user-facing stack collections to the physical code entities and json structures inside `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Marketplace Request"]
        B["Stack Definitions"]
    end

    subgraph "Code Entity Space"
        C[".claude-plugin/marketplace.json"]
        D[".agents/plugins/marketplace.json"]
        E["stacks/ronny"]
        F["stacks/jiachen"]
        G["stacks/req-tpm"]
    end

    A --> C
    A --> D
    C -->| "plugins[name=ronny].source" | E
    C -->| "plugins[name=jiachen].source" | F
    C -->| "plugins[name=req-tpm].source" | G
    D -->| "plugins[path=./stacks/ronny]" | E
    D -->| "plugins[path=./stacks/jiachen]" | F
    D -->| "plugins[path=./stacks/req-tpm]" | G

    B -.->| "Maps to metadata" | C
```
Sources: `[.claude-plugin/marketplace.json:1-41]`, `[.agents/plugins/marketplace.json:1-44]()`

---

## 5. Runtime Resolution Flow

When an agent or CLI installation command executes, it parses the JSON entries to validate schemas, verify local path accessibility, and apply installation policies.

```mermaid
sequenceDiagram
    participant CLI as "CLI / Agent Runtime"
    participant CCMP as ".claude-plugin/marketplace.json"
    participant AGMP as ".agents/plugins/marketplace.json"
    participant FS as "Local Filesystem (stacks/)"

    CLI->>CCMP: "Read plugin manifests & categories"
    CCMP-->>CLI: "Return plugins array (ronny, jiachen, req-tpm)"
    CLI->>AGMP: "Read installation & auth policies"
    AGMP-->>CLI: "Return policy{installation: AVAILABLE}"
    
    loop For Each Plugin Entry
        CLI->>FS: "Check existence of source path (./stacks/*)"
        FS-->>CLI: "Confirm manifest integrity"
    end
```
Sources: `[.claude-plugin/marketplace.json:9-40]`, `[.agents/plugins/marketplace.json:6-43]()`

---

# Page: Per-Stack Plugin Manifests

# Per-Stack Plugin Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/jiachen/plugin.json](stacks/jiachen/plugin.json)
- [stacks/req-tpm/plugin.json](stacks/req-tpm/plugin.json)
- [stacks/ronny/.claude-plugin/plugin.json](stacks/ronny/.claude-plugin/plugin.json)
- [stacks/ronny/.codex-plugin/plugin.json](stacks/ronny/.codex-plugin/plugin.json)
- [stacks/ronny/.minimax-plugin/plugin.json](stacks/ronny/.minimax-plugin/plugin.json)
- [stacks/ronny/plugin.json](stacks/ronny/plugin.json)

</details>



The purpose and scope of per-stack plugin manifests within `mcode-stack` is to provide unified packaging and distribution of runnable agent skills, workflows, and checklists across multiple agent runtimes. Because different runtimes (such as Claude Code, Codex, and MiniMax Code) parse plugin metadata, capabilities, and skill registries differently, each stack maintains four distinct manifest flavors. These manifests map human-readable stack descriptions and high-level natural language intents directly to executable code entities and skill markdown files within the repository layout.

Sources:
- `stacks/ronny/plugin.json:1-11`
- `stacks/ronny/.claude-plugin/plugin.json:1-11`
- `stacks/ronny/.codex-plugin/plugin.json:1-28`
- `stacks/ronny/.minimax-plugin/plugin.json:1-38`

---

## 1. The Four Manifest Flavors

Each stack directory (e.g., `stacks/ronny/`) houses four configuration variations. They share common versioning and metadata attributes while tailoring execution parameters, skill discovery paths, and runtime hooks to specific agent platforms.

### Root Standard Manifest (`plugin.json`)
The root-level plugin manifest enforces compliance with the generic agent-plugins specification (`https://agent-plugins.org/schemas/1.0.0/plugin.schema.json`). It provides baseline metadata including `name`, `version`, `description`, `author`, `homepage`, and `repository`. This file acts as the canonical cross-platform identifier for stacks like `ronny`, `req-tpm`, and `jiachen`.

Sources:
- `stacks/ronny/plugin.json:1-11`
- `stacks/req-tpm/plugin.json:1-11`
- `stacks/jiachen/plugin.json:1-11`

### Claude Plugin Manifest (`.claude-plugin/plugin.json`)
Optimized for the Claude Code runtime environment. It mirrors the root schema structure while dropping schema validator URIs, focusing strictly on plugin identification, author objects, and repository hyperlinks.

Sources:
- `stacks/ronny/.claude-plugin/plugin.json:1-11`

### Codex Plugin Manifest (`.codex-plugin/plugin.json`)
Targeted at the Codex runtime environment. Beyond standard metadata, it defines a direct path pointer for skills via `"skills": "./skills/"` and an `interface` configuration block. The interface block encapsulates UI metadata such as `displayName`, `shortDescription`, `longDescription`, `developerName`, `category`, execution `capabilities` (e.g., `Read`, `Write`), `websiteURL`, and an array of `defaultPrompt` strings.

Sources:
- `stacks/ronny/.codex-plugin/plugin.json:1-28`

### MiniMax Plugin Manifest (`.minimax-plugin/plugin.json`)
Designed for the MiniMax Code runtime environment. It introduces a numeric `schemaVersion` (set to `1`), UI elements like `icon` and `category`, `exampleQueries`, empty placeholders for `apps` and `mcpServers`, and an explicit, exhaustive manifest array of relative skill paths pointing to individual `SKILL.md` documents.

Sources:
- `stacks/ronny/.minimax-plugin/plugin.json:1-38`

---

## 2. Skill Registration and Path Resolution

Skill registration differs across the manifest flavors, balancing convention-over-configuration against explicit file enumeration. 

```mermaid
title "ManifestRuntimeSkillResolution"
graph TD
    A["StackDirectoryStacksRonny"] --> B["RootPluginJson"]
    A --> C["ClaudePluginDir"]
    A --> D["CodexPluginDir"]
    A --> E["MinimaxPluginDir"]
    
    B --> F["GenericMetadataOnly"]
    C --> G["RuntimeDiscoveryDefault"]
    D --> H["DirectoryPointerSkillsDir"]
    E --> I["ExplicitPathArrayPluginJson"]
    
    H --> J["MarkdownFileDiscoverySkillsCatalog"]
    I --> J
    
    subgraph "Code Entity Space"
    J
    end
    
    subgraph "Natural Language Space"
    F
    G
    H
    I
    end
```

Sources:
- `stacks/ronny/plugin.json:1-11`
- `stacks/ronny/.claude-plugin/plugin.json:1-11`
- `stacks/ronny/.codex-plugin/plugin.json:1-11`
- `stacks/ronny/.minimax-plugin/plugin.json:1-38`

* **Explicit Enumeration (`.minimax-plugin/plugin.json`)**: Lists every skill file explicitly in the `"skills"` array. For instance, `skills/independent-review/SKILL.md`, `skills/subagent-split-check/SKILL.md`, and `skills/harness-experiment/SKILL.md` are registered individually.
* **Directory Pointer (`.codex-plugin/plugin.json`)**: Points the runtime loader to the entire directory subtree via `"skills": "./skills/"`.
* **Standard Metadata (`plugin.json`, `.claude-plugin/plugin.json`)**: Relies on implicit runtime discovery conventions within the stack folder structure.

Sources:
- `stacks/ronny/.minimax-plugin/plugin.json:17-37`
- `stacks/ronny/.codex-plugin/plugin.json:10-10`

---

## 3. Versioning and Metadata Alignment

All manifest flavors within a given stack must maintain synchronized versioning and naming identifiers. For example, the `ronny` stack uniformly declares `"name": "ronny"` and `"version": "0.3.1"` across its root, Claude, Codex, and MiniMax manifests.

```mermaid
title "ManifestFieldMappingArchitecture"
graph TD
    RM["RootPluginJsonStacksRonnyPluginJson"] -->|Synchronizes| CM["ClaudePluginJsonStacksRonnyClaudePluginPluginJson"]
    RM -->|Synchronizes| DX["CodexPluginJsonStacksRonnyCodexPluginPluginJson"]
    RM -->|Synchronizes| MM["MinimaxPluginJsonStacksRonnyMinimaxPluginPluginJson"]

    subgraph "Natural Language Space"
    RM
    CM
    DX
    MM
    end

    subgraph "Code Entity Space"
    RM -->|DefinesNameAndVersion| V["SemanticVersionString031"]
    DX -->|DefinesCapabilities| C["InterfaceCapabilitiesArray"]
    MM -->|DefinesExplicitArray| S["SkillsFilePathList"]
    end
```

Sources:
- `stacks/ronny/plugin.json:3-4`
- `stacks/ronny/.claude-plugin/plugin.json:2-4`
- `stacks/ronny/.codex-plugin/plugin.json:2-3`
- `stacks/ronny/.minimax-plugin/plugin.json:3-4`

### Required Common Fields
* `name`: Unique lowercase string identifier for the stack (e.g., `ronny`, `req-tpm`, `jiachen`).
* `version`: Semantic version string tracking stack updates.
* `description`: Detailed text summary explaining the stack's purpose, workflow coverage, and bundled skill catalog.
* `author`: Metadata object or string denoting the creator and team attribution.
* `homepage` / `repository`: URL endpoints pointing to the source repository and stack documentation tree.

Sources:
- `stacks/ronny/plugin.json:1-11`
- `stacks/req-tpm/plugin.json:1-11`
- `stacks/jiachen/plugin.json:1-11`

---

# Page: Stack Template and Authoring a New Stack

# Stack Template and Authoring a New Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/README.md](stacks/README.md)
- [templates/stack-template/.minimax-plugin/plugin.json](templates/stack-template/.minimax-plugin/plugin.json)
- [templates/stack-template/README.md](templates/stack-template/README.md)
- [templates/stack-template/WORKFLOW.md](templates/stack-template/WORKFLOW.md)
- [templates/stack-template/skills/example/SKILL.md](templates/stack-template/skills/example/SKILL.md)

</details>



## Purpose and Scope
This section covers the technical architecture and authoring process for new agent stacks using the `templates/stack-template` scaffolding [stacks/README.md:19](). It details directory conventions, naming rules, manifest requirements (`plugin.json`), operational workflows (`WORKFLOW.md`), and skill authoring specifications (`SKILL.md`). 

Sources: `stacks/README.md:1-13`, `templates/stack-template/README.md:1-23`

---

## Stack Scaffolding and Directory Conventions
A stack is a packaged collection of agent skills, operational checklists, and a human-agent workflow configuration. To create a new stack, developers copy the scaffold from `templates/stack-template` into either `stacks/<id>` (for team members) or `community/<id>` (for community contributors) [stacks/README.md:19](), [templates/stack-template/README.md:8]().

### Naming Rules
* Stack identifiers (`<id>`) must consist exclusively of lowercase letters, digits, and hyphens [stacks/README.md:17-18]().
* The directory name must exactly match the plugin `name` defined in `.minimax-plugin/plugin.json` [stacks/README.md:17-18](), [templates/stack-template/README.md:13-14]().

### Diagram: Stack Scaffolding & Code Entity Mapping
This diagram maps conceptual stack design elements to their concrete file system entities within the repository.

```mermaid
graph TD
    A["ConceptualTeamStack"] --> B["stacks/ronny"]
    A2["ConceptualCommunityStack"] --> C["community/external-stack"]
    D["StackScaffoldTemplate"] --> E["templates/stack-template"]
    E --> F["templates/stack-template/.minimax-plugin/plugin.json"]
    E --> G["templates/stack-template/WORKFLOW.md"]
    E --> H["templates/stack-template/skills/example/SKILL.md"]
    
    subgraph CodeEntitySpace
        B
        C
        F
        G
        H
    end
    
    subgraph NaturalLanguageSpace
        A
        A2
        D
    end
```
Sources: `stacks/README.md:17-20`, `templates/stack-template/README.md:3-9`, `templates/stack-template/.minimax-plugin/plugin.json:1-15`, `templates/stack-template/WORKFLOW.md:1-13`, `templates/stack-template/skills/example/SKILL.md:1-21`

---

## Plugin Manifest Configuration (`plugin.json`)
Each stack functions as a MiniMax Code plugin package [stacks/README.md:3-5](). At the core of each plugin is its manifest located at `.minimax-plugin/plugin.json` [stacks/README.md:20]().

The manifest declares metadata, dependencies, and registered skill paths:
* `schemaVersion`: Integer version of the manifest schema (e.g., `1`) [templates/stack-template/.minimax-plugin/plugin.json:2]()
* `name`: Unique string identifier matching the stack directory [templates/stack-template/.minimax-plugin/plugin.json:3]()
* `version`: Semantic version string (incremented on updates) [stacks/README.md:26-27](), [templates/stack-template/.minimax-plugin/plugin.json:4]()
* `description`: Single sentence outlining whose stack it is and its primary objective [templates/stack-template/.minimax-plugin/plugin.json:5]()
* `author`: Creator name or handle [templates/stack-template/.minimax-plugin/plugin.json:6]()
* `icon`: Path to the stack's visual icon (`icon.png`, JPEG, or WebP) [templates/stack-template/README.md:15](), [templates/stack-template/.minimax-plugin/plugin.json:7]()
* `category`: Classification tag (e.g., `Code`) [templates/stack-template/.minimax-plugin/plugin.json:8]()
* `exampleQueries`: Optional array of introductory prompt strings [templates/stack-template/.minimax-plugin/plugin.json:9]()
* `skills`: Array of explicit paths to individual skill definition files [templates/stack-template/.minimax-plugin/plugin.json:12-14]()

Sources: `stacks/README.md:17-27`, `templates/stack-template/README.md:13-18`, `templates/stack-template/.minimax-plugin/plugin.json:1-15`

---

## Workflow Authoring (`WORKFLOW.md`)
The `WORKFLOW.md` file documents real operational habits rather than idealized processes. It bridges human oversight with agent execution.

Required structural components of `WORKFLOW.md`:
* **What I hand to the agent**: Inputs and initial prompts delegated to the model [templates/stack-template/WORKFLOW.md:5]()
* **What I keep an eye on myself**: Critical invariants, token usage, or safety checks managed manually [templates/stack-template/WORKFLOW.md:6]()
* **How I review its work**: Verification criteria and review feedback loops [templates/stack-template/WORKFLOW.md:7]()
* **How I keep state between sessions**: Mechanisms for persistence, handoff docs, and session memory [templates/stack-template/WORKFLOW.md:8]()
* **Skills in this stack and when I use them**: A markdown table mapping specific operational moments to registered skills [templates/stack-template/WORKFLOW.md:9-13]()

Sources: `templates/stack-template/WORKFLOW.md:1-13`

---

## Skill Authoring (`SKILL.md`)
Skills are encapsulated operational routines stored under `skills/<skill-id>/SKILL.md`. Agents use the skill description in the frontmatter to decide when to load and invoke a skill.

### Frontmatter and Structure
Each `SKILL.md` file requires a YAML frontmatter block followed by Markdown execution steps:
* `name`: Must match the parent skill directory name (lowercase letters, digits, and hyphens) [templates/stack-template/skills/example/SKILL.md:2](), [templates/stack-template/skills/example/SKILL.md:8-9]()
* `description`: A precise sentence detailing what the skill does and the exact trigger condition [templates/stack-template/skills/example/SKILL.md:3]()

Recommended structural sections within the body:
1. **When to use it**: The precise situational trigger [templates/stack-template/skills/example/SKILL.md:14]()
2. **Inputs**: Required real sources and data to gather first [templates/stack-template/skills/example/SKILL.md:15]()
3. **Steps**: Concrete actions paired with verification checks [templates/stack-template/skills/example/SKILL.md:16]()
4. **Output**: Expected final artifacts or handoff returns [templates/stack-template/skills/example/SKILL.md:17]()

### Diagram: Skill Loading and Execution Flow
This diagram illustrates how agent runtime queries interact with frontmatter definitions and skill files.

```mermaid
graph TD
    A["UserPromptOrTaskEvent"] --> B["AgentRuntimeCore"]
    B --> C["SKILL.md FrontmatterParser"]
    C --> D["SkillDescriptionMatch"]
    D --> E["skills/example/SKILL.md"]
    E --> F["StepExecutionAndVerification"]
    
    subgraph CodeEntitySpace
        C
        E
        F
    end
    
    subgraph NaturalLanguageSpace
        A
        B
        D
    end
```
Sources: `templates/stack-template/skills/example/SKILL.md:1-21`

---

## Validation and Marketplace Registration
Once a new stack is authored, it must be registered and validated before integration:
1. Add an entry to `.claude-plugin/marketplace.json` specifying `"source": "./stacks/<id>"` and a matching description [stacks/README.md:21-23]()
2. Execute the automated validation harness via `node scripts/check.mjs` from the repository root to verify schema integrity and path mappings [stacks/README.md:24](), [templates/stack-template/README.md:22]()

Sources: `stacks/README.md:21-24`, `templates/stack-template/README.md:20-22`

---

# Page: Ronny Stack

# Ronny Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/ronny/NOTICE.md](stacks/ronny/NOTICE.md)
- [stacks/ronny/README.md](stacks/ronny/README.md)
- [stacks/ronny/WORKFLOW.md](stacks/ronny/WORKFLOW.md)
- [stacks/ronny/icon.png](stacks/ronny/icon.png)

</details>



## Purpose and Scope

The **Ronny Stack** is the primary R&D lead stack in `mcode-stack`, embodying the workflows, self-check skills, and engineering practices used by Ronny, the R&D lead of MiniMax Code [stacks/ronny/README.md:1-6](). It packages daily operational routines, agent oversight protocols, harness experiment patterns, and Google-derived engineering practices into runnable plugin skills [stacks/ronny/README.md:3-63](). 

As a parent page, this document provides a high-level overview of the Ronny stack architecture, workflow mappings, and licensing framework. For deep technical details, plain-text checklists, and step-by-step executions, consult the respective child pages.

Sources: `stacks/ronny/README.md:1-6`, `stacks/ronny/README.md:3-63`

---

## Installation and Workflow Mapping

The stack can be installed across multiple agent runtimes using marketplace plugin commands or direct file copying [stacks/ronny/README.md:7-38](). For Claude Code, installation is performed via CLI or in-session plugin commands referencing the MiniMax repository [stacks/ronny/README.md:10-26](). Codex and MiniMax Code runtime integrations follow analogous marketplace additions or local skill directory deployments [stacks/ronny/README.md:28-37]().

The core value of the Ronny stack lies in its structured mapping of daily engineering moments to specific agent skills [stacks/ronny/WORKFLOW.md:1-20](). 

```mermaid
graph TD
    NL_Split["Before splitting work across agents"] --> Code_Split["stacks/ronny/skills/subagent-split-check/SKILL.md"]
    NL_Review["After agent finishes change"] --> Code_Review["stacks/ronny/skills/independent-review/SKILL.md"]
    NL_Harness["Before/after harness change"] --> Code_Harness["stacks/ronny/skills/harness-experiment/SKILL.md"]
    NL_Audit["Auditing agent design & tool costs"] --> Code_Audit["stacks/ronny/skills/tool-budget-audit/SKILL.md"]
    
    subgraph "Natural Language Space"
        NL_Split
        NL_Review
        NL_Harness
        NL_Audit
    end
    
    subgraph "Code Entity Space"
        Code_Split
        Code_Review
        Code_Harness
        Code_Audit
    end
```
*Diagram 1: Bridging natural language workflow moments to operational skill paths.*

Sources: `stacks/ronny/README.md:7-38`, `stacks/ronny/WORKFLOW.md:1-20`

---

## Skill Catalog Overview

The Ronny stack catalogs thirteen primary engineering leadership skills and six everyday engineering practice skills [stacks/ronny/README.md:39-71](). Plain-text checklists accompanying these skills are maintained under the stack's `checklists/` directory [stacks/ronny/README.md:73]().

```mermaid
graph TD
    RonnyRoot["stacks/ronny/README.md"] --> Oversight["Agent Oversight Skills (#3.1)"]
    RonnyRoot --> ContextTools["Context, Tools & Harness Skills (#3.2)"]
    RonnyRoot --> SessionCmd["Session & Command Management (#3.3)"]
    RonnyRoot --> EngPrac["Engineering Practice Skills (#3.4)"]

    Oversight --> S1["independent-review, evidence-first-review, trajectory-review"]
    ContextTools --> S2["context-tax-audit, tool-budget-audit, harness-experiment"]
    SessionCmd --> S3["long-session-check, long-command-check, handoff-doc"]
    EngPrac --> S4["engineering-code-review, engineering-small-prs"]

    subgraph "Natural Language Space"
        RonnyRoot
        Oversight
        ContextTools
        SessionCmd
        EngPrac
    end

    subgraph "Code Entity Space"
        S1
        S2
        S3
        S4
    end
```
*Diagram 2: Architectural mapping of Ronny stack categories to underlying skill sub-components.*

Sources: `stacks/ronny/README.md:39-74`

---

## 3.1 Agent Oversight Skills

Agent oversight skills provide rigorous review loops to verify agent output independently of the generation trajectory. These skills address the risk of confirmation bias, unverified assumptions, and unchecked task delegation. 

For detailed definitions of `independent-review`, `evidence-first-review`, `review-capacity-check`, `trajectory-review`, `agent-brief`, and `taste-to-checks`, see [Agent Oversight Skills](#3.1).

Sources: `stacks/ronny/README.md:43-55`, `stacks/ronny/WORKFLOW.md:5-13`

---

## 3.2 Context, Tools, and Harness Skills

Context, tools, and harness skills manage prompt efficiency, token economy, and prompt cache invalidation risks. They evaluate tool cost overheads, prefix caching behavior, and structured harness experiments.

For implementation checklists and audit guides concerning `context-tax-audit`, `tool-budget-audit`, `harness-experiment`, and prefix cache optimizations, see [Context, Tools, and Harness Skills](#3.2).

Sources: `stacks/ronny/README.md:45-50`, `stacks/ronny/WORKFLOW.md:18-19`

---

## 3.3 Session and Command Management Skills

Session and command management skills prevent context drift, long-running shell command failures, and subagent bloat. They provide frameworks for state handoffs, compaction decisions, and subagent consolidation.

For operational checklists covering `long-session-check`, `long-command-check`, `handoff-doc`, and `subagent-split-check`, see [Session and Command Management Skills](#3.3).

Sources: `stacks/ronny/README.md:44-49`, `stacks/ronny/WORKFLOW.md:7-17`

---

## 3.4 Everyday Engineering Practice Skills

Everyday engineering practice skills adapt Google Engineering Practices (CC-BY 3.0) into structured agent-executable guidelines [stacks/ronny/NOTICE.md:1-15](). These cover rigorous code reviews, severity-labeled review comments, review feedback handling, small PR creation, change descriptions, and emergency change management [stacks/ronny/README.md:66-71](). 

Attribution, licensing notes, and the combined MIT / CC-BY 3.0 terms are detailed in `NOTICE.md` [stacks/ronny/NOTICE.md:1-40](). For full specifications, see [Everyday Engineering Practice Skills](#3.4).

Sources: `stacks/ronny/README.md:64-74`, `stacks/ronny/NOTICE.md:1-41`

---

# Page: Agent Oversight Skills

# Agent Oversight Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/ronny/skills/agent-brief/SKILL.md](stacks/ronny/skills/agent-brief/SKILL.md)
- [stacks/ronny/skills/evidence-first-review/SKILL.md](stacks/ronny/skills/evidence-first-review/SKILL.md)
- [stacks/ronny/skills/independent-review/SKILL.md](stacks/ronny/skills/independent-review/SKILL.md)
- [stacks/ronny/skills/review-capacity-check/SKILL.md](stacks/ronny/skills/review-capacity-check/SKILL.md)
- [stacks/ronny/skills/taste-to-checks/SKILL.md](stacks/ronny/skills/taste-to-checks/SKILL.md)
- [stacks/ronny/skills/trajectory-review/SKILL.md](stacks/ronny/skills/trajectory-review/SKILL.md)

</details>



## Purpose and Scope

The Agent Oversight Skills page documents the core review, validation, and briefing primitives of the Ronny stack (`stacks/ronny/skills/`). These skills establish systematic rigour when working with AI agents (MiniMax Code sessions, subagents, or cloud runtimes), ensuring that work products are verified via evidence rather than accepted on summary claims, and converting human review patterns into automated checks.

---

## 1. Task Initiation and Briefing (`agent-brief`)

Before any non-trivial task is handed to an agent or subagent, the `agent-brief` skill dictates structured preparation to prevent agents from filling gaps with unvetted defaults [stacks/ronny/skills/agent-brief/SKILL.md:1-11]().

### Key Components

- **Stakes Classification**: Differentiates between cheap/disposable tasks (throwaway scripts, local formatting) and high-stakes tasks (production code, permissions, money, data handling) [stacks/ronny/skills/agent-brief/SKILL.md:13-24]().
- **Hypothesis Formulation**: Requires a pre-execution hypothesis to establish a comparative baseline against polished agent output [stacks/ronny/skills/agent-brief/SKILL.md:25-33]().
- **Plain-Language Briefing**: Defines goals, target users, explicit out-of-scope constraints, and technical limitations [stacks/ronny/skills/agent-brief/SKILL.md:34-44]().
- **Pre-Determined Verification**: Establishes what "verified" means before reviewing any output (e.g., a specific test command returning exit code 0, a log line, or a recomputed metric) [stacks/ronny/skills/agent-brief/SKILL.md:45-57]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Define Task Stakes"] --> B["Write Hypothesis"]
        B --> C["Specify Goal & Constraints"]
        C --> D["Define 'Verified' Check"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        D --> E["stacks/ronny/skills/agent-brief/SKILL.md"]
        E --> F["stacks/ronny/skills/evidence-first-review/SKILL.md"]
    end

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `stacks/ronny/skills/agent-brief/SKILL.md:1-81`(), `stacks/ronny/skills/evidence-first-review/SKILL.md:1-74`()

---

## 2. Evidence Validation and Clean-Context Review

Once an agent reports a task complete, oversight shifts to validating the raw evidence and running an independent review.

### Evidence-First Review (`evidence-first-review`)

Summaries such as "all tests pass, ready to merge" are treated as claims requiring direct verification of execution logs and command outputs [stacks/ronny/skills/evidence-first-review/SKILL.md:6-12](). 

- **Evidence Inspection**: Open raw transcripts and tool logs to verify that tests ran against final code and exited with code `0` [stacks/ronny/skills/evidence-first-review/SKILL.md:18-25]().
- **Property Mapping**: For every green check, explicitly state what it proves and what it *does not* prove (e.g., a unit test proves a function returns a specific output for a specific input, but does not prove callers pass valid data) [stacks/ronny/skills/evidence-first-review/SKILL.md:27-36]().
- **Decision Extraction**: Force the agent to list silent defaults, out-of-scope exclusions, and reinterpreted requirements [stacks/ronny/skills/evidence-first-review/SKILL.md:37-43]().

### Independent Review (`independent-review`)

To prevent a reviewer from inheriting the authoring agent's blind spots and reasoning errors, `independent-review` runs a clean-context analysis using exactly three inputs [stacks/ronny/skills/independent-review/SKILL.md:6-14]():

1. **The Diff**: `git diff <base>...HEAD` or staged changes [stacks/ronny/skills/independent-review/SKILL.md:15-19]().
2. **The Requirement**: Issue spec, task description, or acceptance criteria [stacks/ronny/skills/independent-review/SKILL.md:20-22]().
3. **Test Results**: Actual command outputs, failures, and skipped tests [stacks/ronny/skills/independent-review/SKILL.md:23-24]().

Findings are structured strictly into `Problem`, `Location`, `Reason`, and `Severity` (`blocking` / `should-fix` / `nit`) [stacks/ronny/skills/independent-review/SKILL.md:53-65]().

Sources: `stacks/ronny/skills/evidence-first-review/SKILL.md:1-74`(), `stacks/ronny/skills/independent-review/SKILL.md:1-80`()

---

## 3. Trajectory Analysis (`trajectory-review`)

When an agent task succeeds or fails, `trajectory-review` evaluates *how* the result was reached by examining session transcripts, tool-call logs, and execution traces [stacks/ronny/skills/trajectory-review/SKILL.md:1-18]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Execution Trace Analysis"]
        T1["Inspect Session Transcript / Tool Log"] --> T2["Reconstruct Step-by-Step Timeline"]
        T2 --> T3["Detect Unverified Assumptions & Detours"]
    end

    subgraph CodeEntitySpace["Harness & Prompt Remediation"]
        T3 --> T4["stacks/ronny/skills/trajectory-review/SKILL.md"]
        T4 --> T5["stacks/ronny/skills/taste-to-checks/SKILL.md"]
        T4 --> F["Apply Harness Fixes via Harness Experiments"]
    end

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `stacks/ronny/skills/trajectory-review/SKILL.md:1-68`(), `stacks/ronny/skills/taste-to-checks/SKILL.md:1-62`()

### Step-by-Step Evaluation

The reviewer walks the compact timeline marking specific failure modes [stacks/ronny/skills/trajectory-review/SKILL.md:19-36]():
- **Unverified assumptions**: Acting on unconfirmed states ("callers validate inputs") [stacks/ronny/skills/trajectory-review/SKILL.md:26-27]().
- **Detours**: Repeated searches, loops, or retries without approach changes [stacks/ronny/skills/trajectory-review/SKILL.md:28-29]().
- **Context waste**: Pulling large outputs that remain unused [stacks/ronny/skills/trajectory-review/SKILL.md:31-32]().
- **Instruction drift**: Breaking earlier constraints following compaction [stacks/ronny/skills/trajectory-review/SKILL.md:34-35]().

---

## 4. Scale and Systemic Feedback (`review-capacity-check`, `taste-to-checks`)

Running parallel sessions creates review queues. Review oversight requires managing capacity and turning human corrections into durable automation [stacks/ronny/skills/review-capacity-check/SKILL.md:6-12](), [stacks/ronny/skills/taste-to-checks/SKILL.md:6-11]().

### Review Capacity Check (`review-capacity-check`)

- **Queue Counting**: Lists open agent PRs and unverified outputs before starting new sessions [stacks/ronny/skills/review-capacity-check/SKILL.md:14-21]().
- **Queue Reduction**: Prefers letting automated checks do more or running fewer parallel sessions rather than skimming high-stakes work faster [stacks/ronny/skills/review-capacity-check/SKILL.md:22-33]().
- **Chain Integrity**: Verifies that downstream agents in multi-agent pipelines read original source files rather than previous summaries [stacks/ronny/skills/review-capacity-check/SKILL.md:34-41]().

### Taste to Checks (`taste-to-checks`)

When a review correction is repeated across sessions, it is converted into a mechanical check [stacks/ronny/skills/taste-to-checks/SKILL.md:6-11]():
1. **Testable Rule Formulation**: Convert subjective feedback into testable statements (e.g., "no new `any` in `packages/core`") [stacks/ronny/skills/taste-to-checks/SKILL.md:24-30]().
2. **Placement**: Map rules to lint rules, CI scripts, pre-commit hooks, or project instructions (`AGENTS.md`) [stacks/ronny/skills/taste-to-checks/SKILL.md:32-43]().
3. **Validation**: Test the check against past bad diffs to confirm it catches the regression with a clear error message [stacks/ronny/skills/taste-to-checks/SKILL.md:44-48]().

Sources: `stacks/ronny/skills/review-capacity-check/SKILL.md:1-57`(), `stacks/ronny/skills/taste-to-checks/SKILL.md:1-62`()

---

# Page: Context, Tools, and Harness Skills

# Context, Tools, and Harness Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notes/05-prefix-cache.md](notes/05-prefix-cache.md)
- [notes/README.md](notes/README.md)
- [stacks/ronny/checklists/context-tax.md](stacks/ronny/checklists/context-tax.md)
- [stacks/ronny/checklists/tool-budget.md](stacks/ronny/checklists/tool-budget.md)
- [stacks/ronny/skills/context-tax-audit/SKILL.md](stacks/ronny/skills/context-tax-audit/SKILL.md)
- [stacks/ronny/skills/harness-experiment/SKILL.md](stacks/ronny/skills/harness-experiment/SKILL.md)
- [stacks/ronny/skills/tool-budget-audit/SKILL.md](stacks/ronny/skills/tool-budget-audit/SKILL.md)

</details>



## Purpose and Scope
This section covers the core optimization and evaluation skills of the Ronny stack: auditing request context overhead, preventing prefix cache invalidation, budgeting tool definitions and intermediate results, and running controlled harness experiments. These skills operationalize the architectural principles detailed in MCode Engineering Notes 01, 02, and 05.

Sources: `notes/README.md:1-16`, `notes/05-prefix-cache.md:1-22`

---

## 1. Context Tax Audit and Prefix Cache Management

Every agent request carries metadata beyond the user prompt, including system instructions, environment specs, skill lists, tool definitions, and per-turn context blocks [stacks/ronny/skills/context-tax-audit/SKILL.md:8-11]. The `context-tax-audit` skill (`stacks/ronny/skills/context-tax-audit/SKILL.md:1-4`) provides a methodical approach to inventorying requests, evaluating necessity, and managing prompt prefix cache alignment.

According to MCode Engineering Notes 05 (`notes/05-prefix-cache.md:1-10`), models lack native internal clocks, leading agents to inject timestamps into system prompts. However, updating timestamps at high precision invalidates the prefix cache on every turn. The audit framework mitigates this by requiring:
- Stable environment configurations placed at the front of the prompt [stacks/ronny/skills/context-tax-audit/SKILL.md:50-51].
- Per-turn time injected via history-backed blocks like `<agent-context>` rather than global system settings [stacks/ronny/skills/context-tax-audit/SKILL.md:50-51].
- Truncating time precision to the minute rather than the second to minimize byte-level variations [stacks/ronny/skills/context-tax-audit/SKILL.md:53-54].

The associated operational checklist is available at `stacks/ronny/checklists/context-tax.md:1-15`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["StableSystemPrompt"] --> B["EnvironmentBlock"]
      C["VolatileTurnContext"] --> D["PrefixCacheMatch"]
    end
    subgraph "CodeEntitySpace"
      E["stacks/ronny/skills/context-tax-audit/SKILL.md"] --> F["checklists/context-tax.md"]
      G["notes/05-prefix-cache.md"] --> H["PromptAssemblyEngine"]
    end
    B --> H
    C --> H
    H --> D
    style A stroke:#000,fill:none
    style B stroke:#000,fill:none
    style C stroke:#000,fill:none
    style D stroke:#000,fill:none
    style E stroke:#000,fill:none
    style F stroke:#000,fill:none
    style G stroke:#000,fill:none
    style H stroke:#000,fill:none
```
*Figure 1: Prefix cache and context assembly mapping.*

Sources: `stacks/ronny/skills/context-tax-audit/SKILL.md:1-75`, `stacks/ronny/checklists/context-tax.md:1-15`, `notes/05-prefix-cache.md:1-22`

---

## 2. Tool Budget Audit

As described in `stacks/ronny/skills/tool-budget-audit/SKILL.md:8-15`, tools impose context costs through static definitions (names, descriptions, and parameter schemas occupying tokens every turn) and intermediate results (full execution outputs injected back into conversation history). 

The `tool-budget-audit` skill (`stacks/ronny/skills/tool-budget-audit/SKILL.md:1-4`) structures remediation into three tiers:
1. **Subtraction (Step 0)**: Merging APIs by user intent, refining overlapping tool descriptions, and partitioning high-frequency core tools from on-demand ones [stacks/ronny/skills/tool-budget-audit/SKILL.md:38-48].
2. **Deferred Loading & Tool Search (Step 1)**: Keeping core resident tools active while moving low-frequency tools behind search indices [stacks/ronny/skills/tool-budget-audit/SKILL.md:49-63].
3. **Programmatic Tool Calling (Step 2)**: Allowing the agent to write a small script to execute batch or dependent tool operations natively, reducing conversational round-trips [stacks/ronny/skills/tool-budget-audit/SKILL.md:64-82].

The companion checklist is located at `stacks/ronny/checklists/tool-budget.md:1-15`.

Sources: `stacks/ronny/skills/tool-budget-audit/SKILL.md:1-101`, `stacks/ronny/checklists/tool-budget.md:1-15`, `notes/README.md:7-14`

---

## 3. Harness Experiment Framework

Harness evolution requires strict empirical validation. The `harness-experiment` skill (`stacks/ronny/skills/harness-experiment/SKILL.md:1-4`) mandates that engineers avoid relying on aggregate scores alone. Instead, changes to prompts, tools, or subagent layouts must adhere to a controlled workflow:
- State a singular testable hypothesis [stacks/ronny/skills/harness-experiment/SKILL.md:14-15].
- Establish a golden end-to-end evaluation suite independent of the agent under test [stacks/ronny/skills/harness-experiment/SKILL.md:16-19].
- Pin model versions, settings, and repository states [stacks/ronny/skills/harness-experiment/SKILL.md:20-23].
- Isolate variables by making exactly one change per experiment iteration [stacks/ronny/skills/harness-experiment/SKILL.md:27-31].

Metrics evaluated include pass rates, flipped tasks (identifying regressions masked by averages), request counts, token consumption, cache hit rates, and wall-clock time [stacks/ronny/skills/harness-experiment/SKILL.md:34-44].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      I["HypothesisFormulation"] --> J["GoldenEvalSuite"]
      K["FlippedTaskAnalysis"] --> L["IterationDecision"]
    end
    subgraph "CodeEntitySpace"
      M["stacks/ronny/skills/harness-experiment/SKILL.md"] --> N["EndToEndEvalRunner"]
      O["MetricEvaluationEngine"] --> P["ExperimentRecordStore"]
    end
    J --> N
    N --> O
    O --> K
    K --> L
    style I stroke:#000,fill:none
    style J stroke:#000,fill:none
    style K stroke:#000,fill:none
    style L stroke:#000,fill:none
    style M stroke:#000,fill:none
    style N stroke:#000,fill:none
    style O stroke:#000,fill:none
    style P stroke:#000,fill:none
```
*Figure 2: Controlled harness experiment workflow.*

Sources: `stacks/ronny/skills/harness-experiment/SKILL.md:1-68`, `notes/README.md:7-14`

---

# Page: Session and Command Management Skills

# Session and Command Management Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/ronny/checklists/long-command.md](stacks/ronny/checklists/long-command.md)
- [stacks/ronny/checklists/long-session.md](stacks/ronny/checklists/long-session.md)
- [stacks/ronny/checklists/subagent-split.md](stacks/ronny/checklists/subagent-split.md)
- [stacks/ronny/skills/handoff-doc/SKILL.md](stacks/ronny/skills/handoff-doc/SKILL.md)
- [stacks/ronny/skills/long-command-check/SKILL.md](stacks/ronny/skills/long-command-check/SKILL.md)
- [stacks/ronny/skills/long-session-check/SKILL.md](stacks/ronny/skills/long-session-check/SKILL.md)
- [stacks/ronny/skills/subagent-split-check/SKILL.md](stacks/ronny/skills/subagent-split-check/SKILL.md)

</details>



## Purpose and Scope

This page covers section 3.3 of the Ronny stack, detailing the skills and checklists used to govern agent working sessions, manage long-running shell execution, maintain cross-session state via hand-off documents, and make principled decisions regarding subagent architectures versus single-loop execution. These tools mitigate context degradation, prompt cache invalidation, and runaway tool usage.

Sources: 
- `stacks/ronny/skills/long-session-check/SKILL.md:1-4` []()
- `stacks/ronny/skills/long-command-check/SKILL.md:1-15` []()
- `stacks/ronny/skills/handoff-doc/SKILL.md:1-12` []()
- `stacks/ronny/skills/subagent-split-check/SKILL.md:1-13` []()

---

## 1. Long Session Management and Compaction

The context window functions as a workbench rather than a warehouse. As sessions grow, prompt cache invalidation and context rot degrade agent performance. The `long-session-check` skill provides two distinct operational modes: Mode A handles the active session via a three-bin sorting mechanism (Drop, Summarize, and Write to File), while Mode B audits agent codebase implementations of automated compaction and prompt injection budgets.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Drop["Drop Abandoned Attempts and Logs"]
        NL_Sum["Summarize Current Session Story"]
        NL_File["Write Decisions and Constraints to File"]
    end

    subgraph "Code Entity Space"
        CE_Check["stacks/ronny/skills/long-session-check/SKILL.md"]
        CE_Checklist["stacks/ronny/checklists/long-session.md"]
        CE_Compaction["Compaction Engine / Context Truncator"]
        CE_Memory["Project Memory Injection Buffer AGENTS.md"]
    end

    NL_Drop --> CE_Compaction
    NL_Sum --> CE_Compaction
    NL_File --> CE_Memory
    CE_Check --> CE_Checklist
```

### Session Audit Checklists

When reviewing an agent harness or managing a live thread, the underlying mechanisms must comply with specific constraints defined in the plain-text checklist:

- Old tool results are cleared prior to running full-history summaries (`stacks/ronny/checklists/long-session.md:5-5` []()).
- Tool calls and outputs are maintained in valid pairs to avoid model API rejection errors (`stacks/ronny/skills/long-session-check/SKILL.md:47-49` []()).
- Automatic compaction triggers leave sufficient headroom for output generation and summary construction (`stacks/ronny/checklists/long-session.md:8-8` []()).
- Scoped project memory (`AGENTS.md`) is restricted strictly to stable, long-lived rules rather than temporary todos (`stacks/ronny/checklists/long-session.md:11-12` []()).

Sources:
- `stacks/ronny/skills/long-session-check/SKILL.md:1-77` []()
- `stacks/ronny/checklists/long-session.md:1-14` []()

---

## 2. Long Shell Command Execution

Running shell commands inside agent harnesses introduces high costs through prompt cache expiration during blocking foreground waits. The `long-command-check` skill and its associated checklist audit how agents transition commands from foreground to background, manage timeout deadlines, handle asynchronous result delivery, and clean up orphaned processes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_FgWait["Foreground Wait Limit & Cache Margin"]
        NL_BgTrans["Background Process Continuity"]
        NL_Cleanup["Orphaned Task Cleanup"]
    end

    subgraph "Code Entity Space"
        CE_Skill["stacks/ronny/skills/long-command-check/SKILL.md"]
        CE_List["stacks/ronny/checklists/long-command.md"]
        CE_ShellTool["Shell Tool Execution Wrapper"]
        CE_Poll["Background Notification & Polling Loop"]
    end

    NL_FgWait --> CE_ShellTool
    NL_BgTrans --> CE_ShellTool
    NL_Cleanup --> CE_Poll
    CE_Skill --> CE_List
```

### Command Audit Items

The audit framework verifies ten core criteria for shell tools:
1. **Foreground Limit**: Ensures wait limits remain strictly below model service cache lifetimes (`stacks/ronny/skills/long-command-check/SKILL.md:38-38` []()).
2. **No Re-run**: Verifies that moving a process from foreground to background reuses the identical process rather than terminating and restarting it (`stacks/ronny/skills/long-command-check/SKILL.md:39-39` []()).
3. **Timeout Accounting**: Confirms deadlines are not reset arbitrarily upon reading background outputs (`stacks/ronny/skills/long-command-check/SKILL.md:40-40` []()).
4. **Anti-polling**: Checks that blocking wait times are capped and repeated reads without state change emit halting hints (`stacks/ronny/skills/long-command-check/SKILL.md:43-43` []()).
5. **Post-Compaction Tracking**: Tracks unread background completion events outside the conversational history via task tables so state survives compaction (`stacks/ronny/skills/long-command-check/SKILL.md:46-46` []()).

Sources:
- `stacks/ronny/skills/long-command-check/SKILL.md:1-64` []()
- `stacks/ronny/checklists/long-command.md:1-17` []()

---

## 3. Handoff Documentation

State must not reside exclusively within volatile chat contexts. The `handoff-doc` skill prescribes a rigorous process for writing and maintaining concise markdown briefs (`docs/handoff/<task>.md`) so that fresh sessions or collaborating humans can resume work instantly.

### Gathering Real State and Template Structure

Prior to authoring a hand-off document, agents inspect ground-truth sources rather than conversational memory:
- Execution of `git status`, `git log`, and current diff inspection (`stacks/ronny/skills/handoff-doc/SKILL.md:19-19` []()).
- Verification of test/build command outcomes (`stacks/ronny/skills/handoff-doc/SKILL.md:20-20` []()).
- Collection of open issues, PRs, and review comments (`stacks/ronny/skills/handoff-doc/SKILL.md:22-22` []()).

The generated document follows a strict schema containing metadata, goals, decisions made, active constraints, ruled-out approaches, current verifiable state, next steps, known watch-outs, and key file pointers (`stacks/ronny/skills/handoff-doc/SKILL.md:31-62` []()).

Sources:
- `stacks/ronny/skills/handoff-doc/SKILL.md:1-78` []()

---

## 4. Subagent Split Governance

Subagents are context-management utilities rather than organizational boundaries. The `subagent-split-check` skill enforces a default single-loop architecture with skills loaded on demand, requiring strict preconditions before spinning off separate agent instances.

### Split Evaluation Criteria

A subagent split is justified only when meeting concrete criteria:
- **Measured Degradation**: Eval results (rather than qualitative impressions) prove single-loop context bloat reduces efficacy (`stacks/ronny/skills/subagent-split-check/SKILL.md:19-21` []()).
- **Parallel Disposable Work**: Independent threads require clean, discardable execution contexts (`stacks/ronny/skills/subagent-split-check/SKILL.md:22-24` []()).
- **Intermediate Output Constraint**: Work is split only if the parent requires a compact conclusion rather than raw intermediate transcripts (`stacks/ronny/skills/subagent-split-check/SKILL.md:28-29` []()).

Cheaper alternatives—such as tool search compaction, skill-based prompt pruning, or externalizing state via `handoff-doc`—must be exhausted prior to splitting (`stacks/ronny/skills/subagent-split-check/SKILL.md:44-54` []()).

Sources:
- `stacks/ronny/skills/subagent-split-check/SKILL.md:1-78` []()
- `stacks/ronny/checklists/subagent-split.md:1-12` []()

---

# Page: Everyday Engineering Practice Skills

# Everyday Engineering Practice Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/ronny/NOTICE.md](stacks/ronny/NOTICE.md)
- [stacks/ronny/skills/engineering-change-descriptions/SKILL.md](stacks/ronny/skills/engineering-change-descriptions/SKILL.md)
- [stacks/ronny/skills/engineering-code-review/SKILL.md](stacks/ronny/skills/engineering-code-review/SKILL.md)
- [stacks/ronny/skills/engineering-emergency-changes/SKILL.md](stacks/ronny/skills/engineering-emergency-changes/SKILL.md)
- [stacks/ronny/skills/engineering-review-comments/SKILL.md](stacks/ronny/skills/engineering-review-comments/SKILL.md)
- [stacks/ronny/skills/engineering-review-feedback/SKILL.md](stacks/ronny/skills/engineering-review-feedback/SKILL.md)
- [stacks/ronny/skills/engineering-small-prs/SKILL.md](stacks/ronny/skills/engineering-small-prs/SKILL.md)

</details>



## Purpose and Scope

Section 3.4 of the `ronny` stack defines the **Everyday Engineering Practice Skills**, which are agent-driven adaptations of the Google Engineering Practices guidelines (`stacks/ronny/NOTICE.md:7-11`). These skills guide software engineers and autonomous agents through core software engineering lifecycles: conducting rigorous code reviews, writing constructive review feedback, splitting large features into manageable small pull requests (PRs), authoring durable change descriptions, and handling urgent emergency changes safely.

Each skill is packaged as an independent capability inside the `ronny` stack, using YAML frontmatter to define natural-language trigger phrases and markdown bodies to specify workflows, templates, and evaluation checklists.

---

## 1. Skill Catalog and Code Entity Mapping

The everyday engineering practice suite comprises five specialized skills located under `stacks/ronny/skills/`. Each skill maps specific natural language triggers to structured agent behaviors.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["'review this PR', 'LGTM?', 'approve?'"]
        NL2["'write review comments', 'severity labels'"]
        NL3["'split this PR', 'stacked PRs'"]
        NL4["'write PR description', 'summarize diff'"]
        NL5["'emergency change', 'hotfix', 'bypass review'"]
    end

    subgraph "CodeEntitySpace"
        SK1["engineering-code-review<br/>SKILL.md:1-125"]
        SK2["engineering-review-comments<br/>SKILL.md:1-92"]
        SK3["engineering-small-prs<br/>SKILL.md:1-104"]
        SK4["engineering-change-descriptions<br/>SKILL.md:1-120"]
        SK5["engineering-emergency-changes<br/>SKILL.md:1-93"]
    end

    NL1 --> SK1
    NL2 --> SK2
    NL3 --> SK3
    NL4 --> SK4
    NL5 --> SK5
```
*Diagram 1: Mapping Natural Language Triggers to Engineering Practice Skill Files.*

### Skill Inventory Table

| Skill Name | Directory Path | Primary Focus | Trigger Examples |
| :--- | :--- | :--- | :--- |
| `engineering-code-review` | `stacks/ronny/skills/engineering-code-review/` | Code health, review standards, and verdicts | `"review this PR"`, `"code review"`, `"LGTM?"` |
| `engineering-review-comments` | `stacks/ronny/skills/engineering-review-comments/` | Constructive feedback phrasing and severity levels | `"how should I phrase this?"`, `"severity labels"` |
| `engineering-small-prs` | `stacks/ronny/skills/engineering-small-prs/` | Splitting large changes, migration strategies | `"split this PR"`, `"stacked PRs"`, `"migration plan"` |
| `engineering-change-descriptions` | `stacks/ronny/skills/engineering-change-descriptions/` | Permanent engineering history and PR summaries | `"write PR description"`, `"improve commit message"` |
| `engineering-emergency-changes` | `stacks/ronny/skills/engineering-emergency-changes/` | Hotfix qualification gates and post-incident review | `"emergency change"`, `"hotfix"`, `"must ship today"` |

Sources: `stacks/ronny/skills/engineering-code-review/SKILL.md:1-4`, `stacks/ronny/skills/engineering-review-comments/SKILL.md:1-4`, `stacks/ronny/skills/engineering-small-prs/SKILL.md:1-4`, `stacks/ronny/skills/engineering-change-descriptions/SKILL.md:1-4`, `stacks/ronny/skills/engineering-emergency-changes/SKILL.md:1-4`

---

## 2. Code Review and Commenting Architecture

The code review and commenting skills (`engineering-code-review` and `engineering-review-comments`) establish a standardized evaluation framework to protect long-term code health without stalling delivery (`stacks/ronny/skills/engineering-code-review/SKILL.md:6-9`).

### Review Workflow & Verdicts
The review process follows an 8-step workflow defined in `stacks/ronny/skills/engineering-code-review/SKILL.md:21-59`:
1. **Establish Scope**: Identify target branch, changed files, and review depth.
2. **Gather Material**: Inspect PR descriptions, linked design docs, CI status, and commit history.
3. **Take Broad View**: Read context to verify if the change belongs in the codebase now.
4. **Review Main Design**: Examine architecture, data flow, ownership boundaries, and rollback risk before checking formatting.
5. **Review Every Line**: Inspect all human-written code within the assigned scope.
6. **Check Checklist**: Evaluate against design, functionality, edge cases, test quality, security, and privacy criteria (`stacks/ronny/skills/engineering-code-review/SKILL.md:61-78`).
7. **Verify Tests**: Confirm CI or targeted test execution.
8. **Issue Verdict**: Choose one of four standardized verdicts:
   - `APPROVE`: Code health improves and remaining comments are non-blocking (`stacks/ronny/skills/engineering-code-review/SKILL.md:55`).
   - `APPROVE_WITH_COMMENTS`: Minor optional comments left for author discretion (`stacks/ronny/skills/engineering-code-review/SKILL.md:56`).
   - `REQUEST_CHANGES`: Correctness, design, test, or risk issues require remediation (`stacks/ronny/skills/engineering-code-review/SKILL.md:57`).
   - `NEEDS_SPECIALIST`: Escalation required for security, privacy, internationalization, or concurrency domains (`stacks/ronny/skills/engineering-code-review/SKILL.md:58`).

### Comment Severity and Structure
Review comments must be categorized using strict severity levels and formatted with explicit engineering reasoning (`stacks/ronny/skills/engineering-review-comments/SKILL.md:12-34`):

```text
SEVERITY: Observation about the code.

Why this matters: engineering reason, user impact, maintainability impact, or violated project rule.

Requested action: concrete fix, question, or decision the author needs to make.
```

- **`BLOCKER`**: Must change before approval due to correctness, security, test, or operational risk (`stacks/ronny/skills/engineering-review-comments/SKILL.md:28`).
- **`IMPORTANT`**: Should change before approval unless waived with an explicit written rationale (`stacks/ronny/skills/engineering-review-comments/SKILL.md:29`).
- **`QUESTION`**: Reviewer needs clarification before deciding (`stacks/ronny/skills/engineering-review-comments/SKILL.md:30`).
- **`NIT`**: Minor polish; must never block approval (`stacks/ronny/skills/engineering-review-comments/SKILL.md:31`).
- **`OPTIONAL` / `CONSIDER`**: Suggestions that the author may decline (`stacks/ronny/skills/engineering-review-comments/SKILL.md:32`).
- **`FYI`**: Educational context or future considerations requiring no immediate action (`stacks/ronny/skills/engineering-review-comments/SKILL.md:33`).

Sources: `stacks/ronny/skills/engineering-code-review/SKILL.md:1-125`, `stacks/ronny/skills/engineering-review-comments/SKILL.md:1-92`

---

## 3. Author Lifecycle: Small PRs, Change Descriptions, and Review Feedback

Authors interact with engineering practices through small PR planning, change description authoring, and structured feedback handling (`engineering-small-prs`, `engineering-change-descriptions`, `engineering-review-feedback`).

```mermaid
graph TD
    subgraph "AuthorLifecycle"
        P1["Plan Small PRs<br/>engineering-small-prs/SKILL.md:12-22"] --> P2["Implement & Test<br/>Vertical/Horizontal Slices"]
        P2 --> P3["Write Change Description<br/>engineering-change-descriptions/SKILL.md:22-43"]
        P3 --> P4["Submit for Review"]
        P4 --> P5["Handle Reviewer Feedback<br/>engineering-review-feedback/SKILL.md:12-26"]
        P5 -->|Agree| P6["Make Code/Test Changes & Reply"]
        P5 -->|Disagree| P7["Compare Tradeoffs & Discuss"]
    end
```
*Diagram 2: Author Workflow State Machine for Code Delivery.*

### Small PR Strategies and Migration Safety
The `engineering-small-prs` skill defines strategies for breaking down monolithic changes (`stacks/ronny/skills/engineering-small-prs/SKILL.md:35-44`):
- **Preparatory Tests First**: Add failing or characterization tests before refactoring (`stacks/ronny/skills/engineering-small-prs/SKILL.md:37`).
- **Refactor First**: Extract or rename helpers without altering behavior (`stacks/ronny/skills/engineering-small-prs/SKILL.md:38`).
- **Vertical Slices**: Deliver end-to-end user-visible or API-visible behavior (`stacks/ronny/skills/engineering-small-prs/SKILL.md:39`).
- **Expand/Contract Migrations**: For database or API schemas, execute a 5-phase sequence: *Expand* (add new schema), *Dual Path* (read/write both), *Backfill* (migrate data), *Cut Over* (switch callers), and *Contract* (remove old schema) (`stacks/ronny/skills/engineering-small-prs/SKILL.md:48-55`).

### Change Description Structure
Permanent engineering history requires a precise commit or PR description format (`stacks/ronny/skills/engineering-change-descriptions/SKILL.md:8-19`):
- **First Line**: Imperative, short, specific summary standing alone in version control history (`stacks/ronny/skills/engineering-change-descriptions/SKILL.md:24-30`).
- **Body**: Explains the problem, why the approach was chosen, behavior changes, testing steps, and rollback/risk notes (`stacks/ronny/skills/engineering-change-descriptions/SKILL.md:32-43`).

### Review Feedback Handling
When responding to reviewer comments, authors must classify the comment type, prioritize artifact improvements over thread explanations, and reply using structured summaries (`stacks/ronny/skills/engineering-review-feedback/SKILL.md:12-26`):
```markdown
Addressed this round:
- Changed ...
- Added/updated tests for ...
- Clarified ...

Verification:
- `...`

Open:
- ...
```

Sources: `stacks/ronny/skills/engineering-small-prs/SKILL.md:1-104`, `stacks/ronny/skills/engineering-change-descriptions/SKILL.md:1-120`, `stacks/ronny/skills/engineering-review-feedback/SKILL.md:1-97`

---

## 4. Emergency Changes Protocol

The `engineering-emergency-changes` skill governs expedited review processes. Emergency reviews narrow scope and prioritize correctness under strict criteria; they never mean "skip engineering judgment" (`stacks/ronny/skills/engineering-emergency-changes/SKILL.md:8`).

### The Emergency Gate
A change qualifies as an emergency *only* if it is small, targeted, and satisfies at least one objective condition (`stacks/ronny/skills/engineering-emergency-changes/SKILL.md:14-20`):
1. Prevents a major launch failure where rollback is infeasible.
2. Fixes a critical production-user-facing bug.
3. Addresses an urgent legal or compliance violation.
4. Closes a major security vulnerability.
5. Satisfies a hard external deadline with catastrophic failure impact.

*Non-emergencies*: Launch eagerness, delayed features, reviewer time-zone lag, late Friday timing, or soft managerial deadlines do not qualify (`stacks/ronny/skills/engineering-emergency-changes/SKILL.md:22-31`).

### Emergency Output Template
Emergency PRs must output a structured decision record (`stacks/ronny/skills/engineering-emergency-changes/SKILL.md:58-80`):
```markdown
## Emergency Decision
QUALIFIES | DOES_NOT_QUALIFY | NEEDS_MORE_INFO

## Reason
[Concrete reason tied to production user impact, security, legal/compliance, major launch, or hard external deadline.]

## Minimum Safe Change
- ...

## Immediate Verification
- ...

## Release / Rollback Notes
- ...

## Follow-up Required
- Normal-depth review:
- Tests:
- Cleanup:
- Documentation:
- Owner:
```

Sources: `stacks/ronny/skills/engineering-emergency-changes/SKILL.md:1-93`

---

## 5. Licensing, Attribution, and Compliance

All engineering practice skills in the `ronny` stack are governed by third-party attribution and dual-licensing rules specified in the stack notice file (`stacks/ronny/NOTICE.md:1-14`):

- **Origin**: Written by the stack's author and first published in `agentara/skills`, adapted directly from the **Google Engineering Practices** documentation (`stacks/ronny/NOTICE.md:3-8`).
- **Google Content**: Material adapted from Google Engineering Practices is licensed under **CC-BY 3.0** (`stacks/ronny/NOTICE.md:10`).
- **Author Additions**: Additions and structural packaging created by `agentara` are released under the **MIT License** (`stacks/ronny/NOTICE.md:11-13`).
- **Non-Affiliation**: The `mcode-stack` project is independent and not endorsed by Google (`stacks/ronny/NOTICE.md:13-14`).

Sources: `stacks/ronny/NOTICE.md:1-41`

---

# Page: req-tpm Stack

# req-tpm Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/req-tpm/README.md](stacks/req-tpm/README.md)
- [stacks/req-tpm/README_ZH.md](stacks/req-tpm/README_ZH.md)
- [stacks/req-tpm/WORKFLOW.md](stacks/req-tpm/WORKFLOW.md)
- [stacks/req-tpm/WORKFLOW_ZH.md](stacks/req-tpm/WORKFLOW_ZH.md)
- [stacks/req-tpm/icon.png](stacks/req-tpm/icon.png)

</details>



The `req-tpm` stack establishes a requirement-management framework where the requirement requester and their agent operate jointly as a Technical Program Manager (TPM). Every product or technical requirement is backed by a living document, a tracked work item, and continuous agent-assisted oversight from intake to outcome review, ensuring no requirement is dropped quietly [stacks/req-tpm/README.md:1-18](). 

Requirement bodies reside in Feishu documents, while statuses and lifecycle flows are maintained in Meegle (Feishu Project) [stacks/req-tpm/README.md:10-12](). Each skill operates independently or chained together via `WORKFLOW.md` [stacks/req-tpm/README.md:11-12, stacks/req-tpm/WORKFLOW.md:1-13]().

### Requirement Lifecycle Workflow

```mermaid
flowchart LR
  A["req-intake"] --> B["req-prioritize"]
  B --> C["req-design"]
  C --> D["req-track"]
  D --> E["req-ship"]
  E --> F["req-outcome"]
  F -- "not-met" --> C
  A -- "reject" --> X["close"]
  D -. "stale" .-> D
```
Sources: [stacks/req-tpm/README.md:21-31]()

### Natural Language Space to Code Entity Space Mapping

```mermaid
flowchart TD
  NL[""NaturalLanguageRequest:UserRaisesFeature""] --> SKILL[""req-intake:SKILL.md""]
  SKILL --> DOC[""templates/requirement-doc.md""]
  SKILL --> CLI[""lark-cli & meegle-CLI""]
  CLI --> MEEGLE[""MeegleProjectBoard""]
```
Sources: [stacks/req-tpm/README.md:56-64]()

---

## 4.1 Requirement Lifecycle Skills

The requirement lifecycle is partitioned into six discrete skills that chain together sequentially to manage requirements from inception to closure [stacks/req-tpm/README.md:19-41, stacks/req-tpm/WORKFLOW.md:5-12](). Each skill targets specific sections of the requirement document and interfaces with project tracking tools [stacks/req-tpm/README.md:33-41]().

For detailed documentation on skill definitions, mechanics, and chaining rules, see [Requirement Lifecycle Skills](#4.1).

Sources: [stacks/req-tpm/README.md:19-41](), [stacks/req-tpm/WORKFLOW.md:1-13]()

---

## 4.2 Templates and Feishu/Meegle Integration

To maintain consistency across projects, the `req-tpm` stack relies on standardized documentation templates and CLI tool integrations. Feishu documents serve as the rich-text narrative space via `lark-cli`, while Meegle handles structured project tracking via the `meegle` CLI [stacks/req-tpm/README.md:56-64]().

For detailed field mappings, setup assumptions, template schemas, and plugin manifests, see [Templates and Feishu/Meegle Integration](#4.2).

Sources: [stacks/req-tpm/README.md:56-64]()

---

# Page: Requirement Lifecycle Skills

# Requirement Lifecycle Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/req-tpm/skills/req-design/SKILL.md](stacks/req-tpm/skills/req-design/SKILL.md)
- [stacks/req-tpm/skills/req-intake/SKILL.md](stacks/req-tpm/skills/req-intake/SKILL.md)
- [stacks/req-tpm/skills/req-outcome/SKILL.md](stacks/req-tpm/skills/req-outcome/SKILL.md)
- [stacks/req-tpm/skills/req-prioritize/SKILL.md](stacks/req-tpm/skills/req-prioritize/SKILL.md)
- [stacks/req-tpm/skills/req-ship/SKILL.md](stacks/req-tpm/skills/req-ship/SKILL.md)
- [stacks/req-tpm/skills/req-track/SKILL.md](stacks/req-tpm/skills/req-track/SKILL.md)

</details>



## Purpose and Scope

The `req-tpm` stack implements an agent-as-TPM (Technical Product Manager) collaborative model where human requesters and AI agents co-manage the end-to-end lifecycle of product and technical requirements. This page details the six core requirement lifecycle skills (`req-intake`, `req-prioritize`, `req-design`, `req-track`, `req-ship`, `req-outcome`), their execution boundaries, data synchronization mechanisms across Feishu documents and Meegle work items, and their chaining semantics.

Sources: `stacks/req-tpm/skills/req-intake/SKILL.md:1-9`, `stacks/req-tpm/skills/req-prioritize/SKILL.md:1-9`

---

## 1. Requirement Lifecycle Chaining Overview

Requirements flow through a strictly ordered, evidence-driven state machine. Each skill acts as a gatekeeper that consumes structured inputs, interacts with external CLI tools (`lark-cli` and `meegle`), updates shared documentation blocks, and transitions work item states only when verification criteria are met.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["RequestRaised"] --> B["req-intake"]
        B --> C["req-prioritize"]
        C --> D["req-design"]
        D --> E["req-track"]
        E --> F["req-ship"]
        F --> G["req-outcome"]
    end

    subgraph CodeEntitySpace ["Code & CLI Entity Space"]
        B --> H["lark-cli docs +create"]
        B --> I["meegle workitem create"]
        C --> J["meegle workitem query"]
        D --> K["lark-cli docs +update"]
        E --> L["meegle workitem get"]
        F --> M["meegle workflow transition-state"]
        G --> N["meegle comment add"]
    end

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```

Sources: 
`stacks/req-tpm/skills/req-intake/SKILL.md:1-75`,
`stacks/req-tpm/skills/req-prioritize/SKILL.md:1-70`,
`stacks/req-tpm/skills/req-design/SKILL.md:1-62`,
`stacks/req-tpm/skills/req-track/SKILL.md:1-58`,
`stacks/req-tpm/skills/req-ship/SKILL.md:1-50`,
`stacks/req-tpm/skills/req-outcome/SKILL.md:1-44`

---

## 2. Intake and Prioritization (`req-intake`, `req-prioritize`)

### `req-intake`
The intake skill intercepts raw requests (`提需求`, `我想要`, `能不能加`), challenges the underlying justification, and enforces the creation of measurable expected outcomes before scaffolding any project artifacts [stacks/req-tpm/skills/req-intake/SKILL.md:1-9]. 
- **Challenge Protocol**: Evaluates the problem scenario, real-world examples, consequence of inaction, and minimum viable alternatives [stacks/req-tpm/skills/req-intake/SKILL.md:11-18].
- **Artifact Creation**: Generates a Feishu document via `lark-cli docs +create` and a Meegle work item via `meegle workitem create`, cross-linking them bidirectionally [stacks/req-tpm/skills/req-intake/SKILL.md:35-65].

### `req-prioritize`
Once accepted into the backlog, `req-prioritize` assesses resource costs, blast radius, and dependencies against current Work-In-Progress (WIP) items [stacks/req-tpm/skills/req-prioritize/SKILL.md:1-9].
- **WIP Querying**: Executes MQL queries against Meegle to fetch active items [stacks/req-tpm/skills/req-prioritize/SKILL.md:12-16].
- **Dimensional Grading**: Categorizes impact, cost (`S`, `M`, `L`), and risk with mandatory empirical backing [stacks/req-tpm/skills/req-prioritize/SKILL.md:21-28].

```mermaid
graph TD
    subgraph NL ["Natural Language Space"]
        Req["Raw User Request"] --> Intake["req-intake Skill"]
        Intake --> Prio["req-prioritize Skill"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        Intake --> CreateDoc["lark-cli docs +create"]
        Intake --> CreateWI["meegle workitem create"]
        Prio --> QueryWIP["meegle workitem query"]
        Prio --> UpdateWI["meegle workitem update"]
    end

    style NL fill:none,stroke:none
    style CodeSpace fill:none,stroke:none
```

Sources: 
`stacks/req-tpm/skills/req-intake/SKILL.md:1-87`,
`stacks/req-tpm/skills/req-prioritize/SKILL.md:1-85`

---

## 3. Design and Tracking (`req-design`, `req-track`)

### `req-design`
Executed after scheduling and prior to implementation, `req-design` forces architectural rigor by demanding at least two explicit implementation options, formal decision records, blast radius assessments, and acceptance checkpoints [stacks/req-tpm/skills/req-design/SKILL.md:1-44].
- **Block-level Updates**: Fetches and modifies document blocks using block IDs via `lark-cli docs +update` [stacks/req-tpm/skills/req-design/SKILL.md:46-48].
- **Meegle Node Transition**: Interacts with Meegle workflow nodes via `meegle workflow update-node` [stacks/req-tpm/skills/req-design/SKILL.md:51-55].

### `req-track`
Maintains synchronization through regular check-ins using a daily standup format (progress, blockers, next steps) [stacks/req-tpm/skills/req-track/SKILL.md:1-32].
- **Stagnation Detection**: Automatically flags requirements as stagnant if operating records or comments remain static beyond twice the agreed cadence threshold [stacks/req-tpm/skills/req-track/SKILL.md:34-42].
- **Append Operation**: Appends standup logs to Feishu documents using `lark-cli docs +update --command append` [stacks/req-tpm/skills/req-track/SKILL.md:52-55].

Sources: 
`stacks/req-tpm/skills/req-design/SKILL.md:1-74`,
`stacks/req-tpm/skills/req-track/SKILL.md:1-71`

---

## 4. Shipping and Outcome (`req-ship`, `req-outcome`)

### `req-ship`
Enforces readiness criteria prior to deployment, ensuring Definition of Done (DoD), rollback plans, observability metrics, and stakeholder notifications are fully evidenced [stacks/req-tpm/skills/req-ship/SKILL.md:1-20].
- **Workflow State Transitions**: Validates and executes state or node transitions via `meegle workflow list-state-transitions`, `meegle workflow transition-state`, and `meegle workflow transition` [stacks/req-tpm/skills/req-ship/SKILL.md:31-39].

### `req-outcome`
Evaluates shipped requirements against the original expected outcomes defined during `req-intake` [stacks/req-tpm/skills/req-outcome/SKILL.md:1-16].
- **Evidence Verification**: Re-runs baseline measurements using the exact metrics defined in intake [stacks/req-tpm/skills/req-outcome/SKILL.md:18-20].
- **Closure Management**: Closes work items only when metrics are satisfied or formally waived by stakeholders [stacks/req-tpm/skills/req-outcome/SKILL.md:31-40].

```mermaid
graph TD
    subgraph NL ["Natural Language Space"]
        Ship["req-ship Readiness Check"] --> Outcome["req-outcome Verification"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        Ship --> ListTrans["meegle workflow list-state-transitions"]
        Ship --> TransState["meegle workflow transition-state"]
        Outcome --> FetchDoc["lark-cli docs +fetch"]
        Outcome --> AddComment["meegle comment add"]
    end

    style NL fill:none,stroke:none
    style CodeSpace fill:none,stroke:none
```

Sources: 
`stacks/req-tpm/skills/req-ship/SKILL.md:1-62`,
`stacks/req-tpm/skills/req-outcome/SKILL.md:1-56`

---

# Page: Templates and Feishu/Meegle Integration

# Templates and Feishu/Meegle Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/req-tpm/.claude-plugin/plugin.json](stacks/req-tpm/.claude-plugin/plugin.json)
- [stacks/req-tpm/.codex-plugin/plugin.json](stacks/req-tpm/.codex-plugin/plugin.json)
- [stacks/req-tpm/.minimax-plugin/plugin.json](stacks/req-tpm/.minimax-plugin/plugin.json)
- [stacks/req-tpm/templates/meegle-field-mapping.md](stacks/req-tpm/templates/meegle-field-mapping.md)
- [stacks/req-tpm/templates/requirement-doc.md](stacks/req-tpm/templates/requirement-doc.md)

</details>



## Purpose and Scope
This page details the structural templates, external service integrations, CLI dependencies, and multi-runtime plugin manifests that power the `req-tpm` stack. Within `req-tpm`, the requester and agent operate as a Technical Program Manager (TPM) tandem, maintaining requirement documentation bodies in Feishu and tracking workitem states and fields in Meegle. 

Sources:
- `stacks/req-tpm/.claude-plugin/plugin.json:1-11`
- `stacks/req-tpm/.codex-plugin/plugin.json:1-28`
- `stacks/req-tpm/.minimax-plugin/plugin.json:1-25`

---

## Plugin Manifests and Runtime Dependencies

The `req-tpm` stack is configured for cross-runtime deployment through specific plugin manifest configurations for Claude Code, Codex, and MiniMax Code. These manifests define the metadata, capabilities, default prompt entry points, and registered skill paths.

- **MiniMax Plugin Manifest**: Defined in `stacks/req-tpm/.minimax-plugin/plugin.json:1-25`, which registers the schema version, metadata, category (`Productivity`), example queries, and an explicit array of skills (`skills/req-intake/SKILL.md`, `skills/req-prioritize/SKILL.md`, `skills/req-design/SKILL.md`, `skills/req-track/SKILL.md`, `stacks/req-tpm/.minimax-plugin/plugin.json:18-23`).
- **Codex Plugin Manifest**: Located at `stacks/req-tpm/.codex-plugin/plugin.json:1-28`, it exposes interface properties such as `displayName`, `shortDescription`, `capabilities` (`Read`, `Write`), and a `defaultPrompt` array (`stacks/req-tpm/.codex-plugin/plugin.json:11-27`).
- **Claude Plugin Manifest**: Located at `stacks/req-tpm/.claude-plugin/plugin.json:1-11`, providing baseline name, display name, version (`0.1.1`), and repository links.

Execution of these skills relies on external CLI tool integrations—specifically `lark-cli` for Feishu document interactions and the `meegle` CLI for workitem creation, metadata inspection, and state transitions.

Sources:
- `stacks/req-tpm/.claude-plugin/plugin.json:1-11`
- `stacks/req-tpm/.codex-plugin/plugin.json:1-28`
- `stacks/req-tpm/.minimax-plugin/plugin.json:1-25`

---

## Requirement Document Template (`requirement-doc.md`)

The requirement document template functions as the single source of truth for all requirement lifecycles. It is structured into eleven distinct sections designed to capture everything from initial intake to final outcome review:

```markdown
# 【需求】<一句话标题>
```

The layout defined in `stacks/req-tpm/templates/requirement-doc.md:1-61` includes:
1. **Document Metadata**: Project name, requirement type, requester (TPM), owner, executor, workitem link, tracking cadence, and status (`stacks/req-tpm/templates/requirement-doc.md:5-17`).
2. **Background and Problem**: Context, user scenarios, real instances (links, screenshots, data), and failure analysis (`stacks/req-tpm/templates/requirement-doc.md:18-23`).
3. **Expected Outcomes**: Measurable behavioral indicators, baseline sources, targets, measurement methods, observation windows, and non-goals (`stacks/req-tpm/templates/requirement-doc.md:24-31`).
4. **Priority Assessment**: Impact, cost, risk evaluations, and WIP comparisons (`stacks/req-tpm/templates/requirement-doc.md:32-35`).
5. **Solution Design**: Options (A/B), design decision records (DDR), and blast radius (`stacks/req-tpm/templates/requirement-doc.md:36-39`).
6. **Acceptance Checkpoints**: Timing, verification method, and passing standards (`stacks/req-tpm/templates/requirement-doc.md:40-44`).
7. **Progress Log**: Chronological entries maintained by `req-track` (`stacks/req-tpm/templates/requirement-doc.md:45-48`).
8. **Ship Record**: Readiness checklist, rollback plan, observability metrics, and baseline snapshots (`stacks/req-tpm/templates/requirement-doc.md:49-52`).
9. **Outcome Acceptance**: Final measurement vs baseline and conclusions (`stacks/req-tpm/templates/requirement-doc.md:53-57`).
10. **Pending Questions**: Open items (`stacks/req-tpm/templates/requirement-doc.md:58-59`).
11. **References**: Supporting links (`stacks/req-tpm/templates/requirement-doc.md:60-61`).

Sources:
- `stacks/req-tpm/templates/requirement-doc.md:1-61`

---

## Meegle Field Mapping (`meegle-field-mapping.md`)

To bridge the requirement document with Meegle workitems, `stacks/req-tpm/templates/meegle-field-mapping.md:1-33` provides explicit mappings between document attributes and Meegle field keys:

| Document Section / Location | Meegle Field | Key / Identifier | Status |
| --- | --- | --- | --- |
| Title | 名称 | `name` | Verified (skill example) |
| 2. Background & Problem (Summary) | 描述 | `description` | Verified (`workitem get` default) |
| 4. Priority | 优先级 | `priority` | Key verified (`option_id` dynamic) |
| 1. Status | 状态 | `status` | Verified (MQL example key) |
| Current Operator | 当前负责人 | `current_status_operator` | Verified (`workitem get` default) |
| Watchers | 关注人 | `watchers` | Verified |
| Requirement Doc Link | 自定义链接字段 | Unknown | Assumption: Requires custom link field |
| Expected Outcome (Summary) | 自定义多行文本 | Unknown | Assumption |
| Roles (Requester / Owner / Assignee) | 角色 | `role_key` unknown | Assumption: Checked via `meta-roles` |
| Review Opinion | 节点字段 | `node_finished_opinion` | Verified (`sop-transition-node`) |
| Review Conclusion | 节点字段 | `node_finished_conclusion` | Verified (`option_id` dynamic) |

State transitions rely on either state-flow (`workflow transition-state`) or node-flow (`workflow transition`) depending on the workspace configuration (`stacks/req-tpm/templates/meegle-field-mapping.md:32`).

Sources:
- `stacks/req-tpm/templates/meegle-field-mapping.md:1-33`

---

## System Integration and Data Flow Architecture

The following diagrams bridge natural language requests to code execution entities, and illustrate the synchronization pipeline between Feishu, Meegle, and the agent runtime.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Intake Requirement Query"]
        NL2["Prioritization Query"]
        NL3["Outcome Review Query"]
    end

    subgraph "CodeEntitySpace"
        M["stacks/req-tpm/.minimax-plugin/plugin.json"]
        S1["skills/req-intake/SKILL.md"]
        S2["skills/req-prioritize/SKILL.md"]
        S6["skills/req-outcome/SKILL.md"]
        T1["stacks/req-tpm/templates/requirement-doc.md"]
        T2["stacks/req-tpm/templates/meegle-field-mapping.md"]
    end

    NL1 -->|"triggers"| M
    M -->|"registers"| S1
    S1 -->|"instantiates"| T1
    NL2 -->|"triggers"| M
    M -->|"registers"| S2
    S2 -->|"references"| T2
    NL3 -->|"triggers"| M
    M -->|"registers"| S6
    S6 -->|"validates against"| T1

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources:
- `stacks/req-tpm/.minimax-plugin/plugin.json:17-24`
- `stacks/req-tpm/templates/requirement-doc.md:1-61`
- `stacks/req-tpm/templates/meegle-field-mapping.md:1-33`

### Feishu and Meegle Synchronization Data Flow

```mermaid
graph TD
    subgraph "AgentRuntime"
        SK["req-tpm Skills"]
        CLI_L["lark-cli"]
        CLI_M["meegle CLI"]
    end

    subgraph "ExternalPlatforms"
        FD["Feishu Document"]
        MW["Meegle Workitem"]
    end

    SK -->|"creates body & sections"| CLI_L
    CLI_L -->|"syncs content"| FD
    SK -->|"maps fields & status"| CLI_M
    CLI_M -->|"updates states & roles"| MW
    FD -.->|"links back via custom link field"| MW

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources:
- `stacks/req-tpm/.minimax-plugin/plugin.json:1-25`
- `stacks/req-tpm/templates/requirement-doc.md:1-61`
- `stacks/req-tpm/templates/meegle-field-mapping.md:1-33`

---

# Page: Jiachen Stack

# Jiachen Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/jiachen/.claude-plugin/plugin.json](stacks/jiachen/.claude-plugin/plugin.json)
- [stacks/jiachen/.codex-plugin/plugin.json](stacks/jiachen/.codex-plugin/plugin.json)
- [stacks/jiachen/.minimax-plugin/plugin.json](stacks/jiachen/.minimax-plugin/plugin.json)
- [stacks/jiachen/README.md](stacks/jiachen/README.md)
- [stacks/jiachen/WORKFLOW.md](stacks/jiachen/WORKFLOW.md)
- [stacks/jiachen/icon.png](stacks/jiachen/icon.png)
- [stacks/jiachen/skills/lifting-loops/.gitignore](stacks/jiachen/skills/lifting-loops/.gitignore)
- [stacks/jiachen/skills/lifting-loops/SKILL.md](stacks/jiachen/skills/lifting-loops/SKILL.md)
- [stacks/jiachen/skills/lifting-loops/references/ledger.md](stacks/jiachen/skills/lifting-loops/references/ledger.md)

</details>



The `jiachen` stack is an engineering productivity and content-generation stack maintained by Jiachen from the MiniMax Code team [stacks/jiachen/README.md:3-7](). It bridges the gap between repetitive agent-human interactions and automated workflows, featuring tools to systematically eliminate manual intervention loops and a pipeline for generating high-quality technical content and vertical videos [stacks/jiachen/README.md:3-5](). 

For full installation commands across Claude Code, Codex, and MiniMax Code, see the stack README [stacks/jiachen/README.md:7-38]().

Sources: [stacks/jiachen/README.md:1-38]()

---

## Plugin Manifests and Cross-Runtime Architecture

The stack is packaged for distribution across multiple agent runtimes using dedicated plugin manifests. It registers two primary skills: `lifting-loops` and `making-content` [stacks/jiachen/.minimax-plugin/plugin.json:1-21]().

```mermaid
graph TD
    sub5[""JiachenStack""] --> Minimax[""MiniMaxPlugin""]
    sub5 --> Claude[""ClaudePlugin""]
    sub5 --> Codex[""CodexPlugin""]

    Minimax --> MinimaxJson[""stacks/jiachen/.minimax-plugin/plugin.json""]
    Claude --> ClaudeJson[""stacks/jiachen/.claude-plugin/plugin.json""]
    Codex --> CodexJson[""stacks/jiachen/.codex-plugin/plugin.json""]

    MinimaxJson --> SkillsReg[""skills/lifting-loops/SKILL.md & skills/making-content/SKILL.md""]
```
*Figure 1: Cross-runtime plugin manifest architecture mapping natural language interaction entry points to concrete skill code entities.*

Sources: [stacks/jiachen/.minimax-plugin/plugin.json:1-21](), [stacks/jiachen/.claude-plugin/plugin.json:1-11](), [stacks/jiachen/.codex-plugin/plugin.json:1-25]()

---

## Workflow Philosophy and Daily Integration

The operational philosophy of the stack is documented in `WORKFLOW.md`, detailing how engineering tasks are structured—from planning before touching code to automated loop lifting [stacks/jiachen/WORKFLOW.md:1-56]().

```mermaid
graph TD
    TaskStart[""EngineeringTask""] --> PlanPass[""PlanFirstThenDecide""]
    PlanPass --> Repro[""ReproduceBeforeFixing""]
    Repro --> Delivery[""DeliveredMeansReadyToMerge""]
    Delivery --> LoopReview[""LiftingLoopsSession""]
    LoopReview --> ArtifactCreation[""NewSkillOrScript""]
```
*Figure 2: Daily engineering workflow transitioning from task planning to loop detection and automated artifact generation.*

Sources: [stacks/jiachen/WORKFLOW.md:1-56]()

---

## 5.1 lifting-loops Skill

The `lifting-loops` skill detects instances where human operators act as manual steps for agents (e.g., retrying, judging output, approving, carrying context, or starting tasks by hand) and turns them into durable automated fixes [stacks/jiachen/skills/lifting-loops/SKILL.md:1-4](). It operates across session, batch, and apply modes, maintaining a gitignored ledger under a private directory [stacks/jiachen/skills/lifting-loops/references/ledger.md:1-16]().

For detailed coverage of ledger formats, role classifications (Retry, Judge, Approve, Carry, Trigger, Stand in), scheduling configurations, and the `digest.py` scanning script, see [lifting-loops Skill](#5.1).

Sources: [stacks/jiachen/skills/lifting-loops/SKILL.md:1-40](), [stacks/jiachen/skills/lifting-loops/references/ledger.md:1-20]()

---

## 5.2 making-content Pipeline

The `making-content` skill handles text rewriting to remove AI phrasing styles, generates Xiaohongshu (小红书) image posts from scratch, and compiles material into 60–180 second vertical videos complete with real sources, text-to-speech voiceovers, and captions [stacks/jiachen/README.md:42-45]().

For detailed specifications on the underlying Python scripts (`render.py`, `capture.py`, `timeline.py`, `tts.py`, `lint.py`, `fetch_assets.py`, `compositor.html`), text-density lint rules, and evaluation templates, see [making-content Pipeline](#5.2).

Sources: [stacks/jiachen/README.md:39-55](), [stacks/jiachen/skills/making-content/SKILL.md:1-10]()

---

# Page: lifting-loops Skill

# lifting-loops Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/jiachen/WORKFLOW.md](stacks/jiachen/WORKFLOW.md)
- [stacks/jiachen/icon.png](stacks/jiachen/icon.png)
- [stacks/jiachen/skills/lifting-loops/.gitignore](stacks/jiachen/skills/lifting-loops/.gitignore)
- [stacks/jiachen/skills/lifting-loops/SKILL.md](stacks/jiachen/skills/lifting-loops/SKILL.md)
- [stacks/jiachen/skills/lifting-loops/references/ledger.md](stacks/jiachen/skills/lifting-loops/references/ledger.md)
- [stacks/jiachen/skills/lifting-loops/references/scheduling.md](stacks/jiachen/skills/lifting-loops/references/scheduling.md)
- [stacks/jiachen/skills/lifting-loops/scripts/digest.py](stacks/jiachen/skills/lifting-loops/scripts/digest.py)

</details>



## Purpose and Scope

The `lifting-loops` skill—part of the Jiachen stack—detects repetitive patterns where human users act as manual operational steps for AI agents (such as retrying failed tool calls, judging subjective outputs, approving actions, or carrying context between sessions) [stacks/jiachen/skills/lifting-loops/SKILL.md:1-4](). It operates via a private local ledger, processes session transcripts and notes via a dedicated digest utility, and produces structured proposals (`P-NNN.md`) to codify fixes into git-tracked artifacts (skills, configurations, or scripts) [stacks/jiachen/skills/lifting-loops/SKILL.md:6-27]().

Sources: `[stacks/jiachen/skills/lifting-loops/SKILL.md:1-27]()`

---

## Core Concepts and Intervention Taxonomy

The skill tracks user interactions through a precise taxonomy of **loops** and **interventions**. An intervention is a discrete user action within a repeating loop, categorized into six operational roles [stacks/jiachen/skills/lifting-loops/SKILL.md:10-21]():

| Role | Description | Typical Trigger Words / Actions |
| :--- | :--- | :--- |
| **Retry** | Asking the agent to resume or re-attempt after stalling or failing [stacks/jiachen/skills/lifting-loops/SKILL.md:15]() | `"Try again"`, `"continue"`, `继续`, `重试` [stacks/jiachen/skills/lifting-loops/scripts/digest.py:47-50]() |
| **Judge** | Evaluating and correcting subjective output because the agent lacks the context to self-evaluate [stacks/jiachen/skills/lifting-loops/SKILL.md:16]() | `"Too long"`, `"Is this OK?"`, `"Too forced"` [stacks/jiachen/skills/lifting-loops/SKILL.md:16]() |
| **Approve** | Providing gating confirmation that the agent waits for before proceeding [stacks/jiachen/skills/lifting-loops/SKILL.md:17]() | `"Show me the commit plan first"` [stacks/jiachen/skills/lifting-loops/SKILL.md:17]() |
| **Carry** | Hand-delivering context or history that the agent should have retrieved itself [stacks/jiachen/skills/lifting-loops/SKILL.md:18]() | `"See that other session"`, `"We fetched this before"` [stacks/jiachen/skills/lifting-loops/SKILL.md:18]() |
| **Trigger** | Manually initiating identical recurring tasks across separate sessions [stacks/jiachen/skills/lifting-loops/SKILL.md:19]() | Reusing identical opening prompts across sessions [stacks/jiachen/skills/lifting-loops/SKILL.md:19]() |
| **Stand in** | Performing manual execution tasks the agent could have automated (e.g., clicking, logging in, file copying) [stacks/jiachen/skills/lifting-loops/SKILL.md:20]() | Running manual shell commands or auth steps [stacks/jiachen/skills/lifting-loops/SKILL.md:20]() |

- **Ledger**: Stored in `private/ledger.md`, recording historical evidence, loop status, and weekly metric logs [stacks/jiachen/skills/lifting-loops/SKILL.md:22]().
- **Proposal**: Stored in `private/proposals/P-NNN.md`, drafting changes to git-tracked files or user habits [stacks/jiachen/skills/lifting-loops/SKILL.md:23]().
- **Artifact**: The final destination of a lifted loop—such as a rule, script, or `SKILL.md` file [stacks/jiachen/skills/lifting-loops/SKILL.md:24]().

Sources: `[stacks/jiachen/skills/lifting-loops/SKILL.md:10-24]()`, `[stacks/jiachen/skills/lifting-loops/scripts/digest.py:47-50]()`

---

## Operational Modes and Lifecycle State Machine

The skill automatically selects its execution mode based on invocation parameters or session history [stacks/jiachen/skills/lifting-loops/SKILL.md:37-44]():

1. **Apply Mode**: Triggered when settling proposals (e.g., `"accept P-003"`, `"drop P-003"`) [stacks/jiachen/skills/lifting-loops/SKILL.md:39]()
2. **Session Mode**: Triggered when the current session already contained task work prior to invoking the skill [stacks/jiachen/skills/lifting-loops/SKILL.md:40]()
3. **Batch Mode**: Default mode for scanning historical sessions, vaults, and executing weekly schedules [stacks/jiachen/skills/lifting-loops/SKILL.md:41]()

### Loop Lifecycle Transitions

```mermaid
graph TD
    Observed["observed"] -->|"evidence count >= 3 or >= 10 turns in 1 session"| Candidate["candidate"]
    Candidate -->|"proposal written and pending"| Proposed["proposed"]
    Proposed -->|"user accepts and artifact created"| Graduated["graduated"]
    Graduated -->|"intervention count normalizes/surges"| Reopened["reopened"]
    Reopened -->|"re-evaluated as candidate"| Candidate
    Observed -->|"no new evidence for 8 weeks"| Retired["retired"]
    Graduated -->|"0 interventions for 8 weeks"| Retired
```

Sources: `[stacks/jiachen/skills/lifting-loops/SKILL.md:37-44]()`, `[stacks/jiachen/skills/lifting-loops/references/ledger.md:71-85]()`

---

## Private File Formats and Ledger Structure

All ledger files, configuration settings, state cursors, and generated run reports are maintained within the gitignored `private/` directory [stacks/jiachen/skills/lifting-loops/.gitignore:1-3](), `[stacks/jiachen/skills/lifting-loops/references/ledger.md:1-5]()`.

- `private/config.json`: Configures data-source settings, vault paths, exclusion lists, and AI marker regexes [stacks/jiachen/skills/lifting-loops/references/ledger.md:11](), `[stacks/jiachen/skills/lifting-loops/references/ledger.md:17-36]()`.
- `private/state.json`: Maintains scan cursors per host and global source [stacks/jiachen/skills/lifting-loops/references/ledger.md:12](), `[stacks/jiachen/skills/lifting-loops/scripts/digest.py:13-16]()`.
- `private/ledger.md`: Primary loop ledger containing active loops, evidence lists, and weekly metric logs [stacks/jiachen/skills/lifting-loops/references/ledger.md:13](), `[stacks/jiachen/skills/lifting-loops/references/ledger.md:37-62]()`.
- `private/proposals/P-NNN.md`: Individual proposal documents containing unified diffs or configuration changes [stacks/jiachen/skills/lifting-loops/references/ledger.md:14](), `[stacks/jiachen/skills/lifting-loops/references/ledger.md:86-125]()`.
- `private/runs/<date>-<host>/`: Batch run workspace containing source digests (`digest-<source>.md`), `run.json`, and `report.md` [stacks/jiachen/skills/lifting-loops/references/ledger.md:15](), `[stacks/jiachen/skills/lifting-loops/references/ledger.md:130-164]()`.

Sources: `[stacks/jiachen/skills/lifting-loops/.gitignore:1-3]`, `[stacks/jiachen/skills/lifting-loops/references/ledger.md:1-164]()`, `[stacks/jiachen/skills/lifting-loops/scripts/digest.py:13-16]()`

---

## `digest.py` Script Implementation and Data Flow

The `scripts/digest.py` script compresses local agent session logs, memory stores, Obsidian vaults, and Claude.ai exports into standardized markdown digests [stacks/jiachen/skills/lifting-loops/scripts/digest.py:1-16]().

### Natural Language Space to Code Entity Space Flow

```mermaid
graph TD
    NL["NaturalLanguageSessionsAndNotes"] --> PyScript["digest.py scan"]
    PyScript --> SessionParser["Session class parse_ts() clean_turn()"]
    SessionParser --> Filter["Skip non-human turns & tool outputs"]
    Filter --> StateCheck["private/state.json cursors"]
    StateCheck --> DigestOut["private/runs/<date>-<host>/digest-<source>.md"]
    DigestOut --> Subagents["Batch Mode Subagent Analysis"]
    Subagents --> LedgerUpdate["private/ledger.md"]
```

### CLI Commands

- `python3 scripts/digest.py scan [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--sources a,b]`: Scans session logs and writes compressed digest files into `private/runs/<date>-<host>/` [stacks/jiachen/skills/lifting-loops/scripts/digest.py:4-7]().
- `python3 scripts/digest.py mark <run-dir>`: Advances scan cursors in `private/state.json` to the conclusion of the specified run directory [stacks/jiachen/skills/lifting-loops/scripts/digest.py:8-9]().
- `python3 scripts/digest.py status`: Prints current configuration settings, stored cursors, and available local data sources [stacks/jiachen/skills/lifting-loops/scripts/digest.py:10-11]().

Sources: `[stacks/jiachen/skills/lifting-loops/scripts/digest.py:1-202]()`

---

## Scheduling and Automation

Weekly batch runs are automated using the Claude desktop app's `scheduled-tasks` tools [stacks/jiachen/skills/lifting-loops/references/scheduling.md:1-3]() via `[stacks/jiachen/skills/lifting-loops/references/scheduling.md]()`.

- **Task ID**: `lifting-loops-weekly` [stacks/jiachen/skills/lifting-loops/references/scheduling.md:9]()
- **Cron Expression**: `<minute> <hour> * * 0` (every Sunday in local time) [stacks/jiachen/skills/lifting-loops/references/scheduling.md:12]()
- **Execution Prompt**: Instructs the agent to execute the `lifting-loops` skill in unattended batch mode, skipping interactive prompts, processing private paths, and generating `report.md` [stacks/jiachen/skills/lifting-loops/references/scheduling.md:20-28]()

Sources: `[stacks/jiachen/skills/lifting-loops/references/scheduling.md:1-34]()`

---

# Page: making-content Pipeline

# making-content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/jiachen/skills/making-content/SKILL.md](stacks/jiachen/skills/making-content/SKILL.md)
- [stacks/jiachen/skills/making-content/evals/evals.json](stacks/jiachen/skills/making-content/evals/evals.json)
- [stacks/jiachen/skills/making-content/references/layouts.md](stacks/jiachen/skills/making-content/references/layouts.md)
- [stacks/jiachen/skills/making-content/references/video-pipeline.md](stacks/jiachen/skills/making-content/references/video-pipeline.md)
- [stacks/jiachen/skills/making-content/references/voice-and-music.md](stacks/jiachen/skills/making-content/references/voice-and-music.md)
- [stacks/jiachen/skills/making-content/references/xhs-post.md](stacks/jiachen/skills/making-content/references/xhs-post.md)
- [stacks/jiachen/skills/making-content/templates/cover.html](stacks/jiachen/skills/making-content/templates/cover.html)
- [stacks/jiachen/skills/making-content/templates/script.example.json](stacks/jiachen/skills/making-content/templates/script.example.json)
- [stacks/jiachen/skills/making-content/templates/sources.example.json](stacks/jiachen/skills/making-content/templates/sources.example.json)

</details>



## Purpose and Scope

The `making-content` skill is part of the `jiachen` stack and provides a structured, multi-modal content production pipeline for AI-tone rewriting, Xiaohongshu (小红书) image posts, and short vertical videos [stacks/jiachen/skills/making-content/SKILL.md:1-16](). It governs stylistic constraints, topic validation, asset gathering, voice synthesis, and visual layout rendering [stacks/jiachen/skills/making-content/SKILL.md:18-56, stacks/jiachen/skills/making-content/references/video-pipeline.md:35-48](). 

As a parent page, this document outlines the high-level architecture of the skill, its reference guides, evaluation sets, and templates. For deep technical details on the underlying Python and HTML scripts, see [Content Pipeline Scripts](#5.2.1).

Sources: [stacks/jiachen/skills/making-content/SKILL.md:1-56](), [stacks/jiachen/skills/making-content/references/video-pipeline.md:35-48]()

---

## 1. Core Production Modes and SKILL.md

The `making-content` skill operates in three primary modes defined in `SKILL.md`: **Rewrite**, **Xiaohongshu Image Post**, and **Short Video** [stacks/jiachen/skills/making-content/SKILL.md:12-16](). All modes enforce a strict style profile designed to eliminate AI writing tropes (such as crowded lists, overused colons, translationese, and excessive emojis) [stacks/jiachen/skills/making-content/SKILL.md:8-10, stacks/jiachen/skills/making-content/SKILL.md:32-34]().

- **Rewrite Mode**: Revises unstructured or AI-sounding Chinese/mixed drafts into a restrained, human tone with short paragraphs and hedged claims [stacks/jiachen/skills/making-content/SKILL.md:3, stacks/jiachen/skills/making-content/SKILL.md:14]().
- **Xiaohongshu Image Post**: Generates titles, covers, card decks, and body text based on guidelines in `references/xhs-post.md` [stacks/jiachen/skills/making-content/SKILL.md:15]().
- **Short Video**: Converts research notes or documents into 60–180 second vertical videos using a deterministic pipeline governed by `references/video-pipeline.md` [stacks/jiachen/skills/making-content/SKILL.md:16]().

```mermaid
graph TD
    UserPrompt["User Prompt"] --> SkillCheck["SKILL.md / making-content"]
    SkillCheck --> ModeRewrite["Rewrite Mode"]
    SkillCheck --> ModeXHS["Xiaohongshu Image Post Mode"]
    SkillCheck --> ModeVideo["Short Video Mode"]
    ModeXHS --> XhsRef["references/xhs-post.md"]
    ModeVideo --> VideoRef["references/video-pipeline.md"]
```
Sources: [stacks/jiachen/skills/making-content/SKILL.md:1-38]()

---

## 2. Reference Architecture and Documentation Assets

To support the production pipelines, the skill maintains specialized reference documents and schema templates under `stacks/jiachen/skills/making-content/references/` and `templates/`. These files separate layout design, voice configuration, and text density rules from the core logic.

```mermaid
graph TD
    ContentPipeline["making-content SKILL.md"] --> LayoutsRef["references/layouts.md"]
    ContentPipeline --> VideoRef["references/video-pipeline.md"]
    ContentPipeline --> VoiceRef["references/voice-and-music.md"]
    ContentPipeline --> XhsRef["references/xhs-post.md"]
    VideoRef --> ScriptTpl["templates/script.example.json"]
    XhsRef --> CoverTpl["templates/cover.html"]
```

### Reference Modules
- **`references/layouts.md`**: Defines the `script.json` schema and ten core layout types (`spot`, `web`, `pull`, `card`, `code`, `flow`, `stack`, `vs`, `counter`, `bars`) [stacks/jiachen/skills/making-content/references/layouts.md:1-136]().
- **`references/video-pipeline.md`**: Outlines the deterministic vertical video workflow from configuration and asset fetching to timeline mixing and Playwright rendering [stacks/jiachen/skills/making-content/references/video-pipeline.md:1-48]().
- **`references/voice-and-music.md`**: Covers Microsoft Edge draft TTS (`edge-tts`), Volcengine voice cloning setup (`seed-icl-2.0`), error handling codes (`45000030`, `45000292`), and audio mixing levels [stacks/jiachen/skills/making-content/references/voice-and-music.md:1-95]().
- **`references/xhs-post.md`**: Details Xiaohongshu cover design principles, 3:4 portrait card dimensions, title constraints, and audience positioning [stacks/jiachen/skills/making-content/references/xhs-post.md:1-64]().

Sources: [stacks/jiachen/skills/making-content/references/layouts.md:1-136](), [stacks/jiachen/skills/making-content/references/video-pipeline.md:1-48](), [stacks/jiachen/skills/making-content/references/voice-and-music.md:1-95](), [stacks/jiachen/skills/making-content/references/xhs-post.md:1-64]()

---

## 3. Evaluation Suite

The skill includes an automated evaluation harness defined in `evals/evals.json` [stacks/jiachen/skills/making-content/evals/evals.json:1-63](). It validates critical pipeline capabilities against expected agent behaviors:

| Eval ID | Name | Core Validation Target |
|---|---|---|
| 1 | `doc-to-douyin-first-draft` | Interactive parameter prompting, script structuring, and linting loops [stacks/jiachen/skills/making-content/evals/evals.json:5-20]() |
| 2 | `switch-to-cloned-voice` | Volcengine API key handling, voice parameter variants, and error code recovery [stacks/jiachen/skills/making-content/evals/evals.json:21-34]() |
| 3 | `too-dense-revision` | Text-density lint enforcement and layout adjustments [stacks/jiachen/skills/making-content/evals/evals.json:35-48]() |
| 4 | `cut-a-90-second-version` | Section shortening, selective TTS regeneration, and loudness checks [stacks/jiachen/skills/making-content/evals/evals.json:49-62]() |

Sources: [stacks/jiachen/skills/making-content/evals/evals.json:1-63]()

---

## 4. Pipeline Scripts Overview

The actual rendering, capturing, timeline assembly, text-to-speech generation, linting, and asset fetching are handled by executable scripts and HTML compositors [stacks/jiachen/skills/making-content/references/video-pipeline.md:3](). 

For full details on script arguments, lint rules, and environment requirements, see [Content Pipeline Scripts](#5.2.1).

Sources: [stacks/jiachen/skills/making-content/references/video-pipeline.md:3-33]()

---

# Page: Content Pipeline Scripts

# Content Pipeline Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stacks/jiachen/skills/making-content/references/text-density-lint.md](stacks/jiachen/skills/making-content/references/text-density-lint.md)
- [stacks/jiachen/skills/making-content/requirements.txt](stacks/jiachen/skills/making-content/requirements.txt)
- [stacks/jiachen/skills/making-content/scripts/capture.py](stacks/jiachen/skills/making-content/scripts/capture.py)
- [stacks/jiachen/skills/making-content/scripts/compositor.html](stacks/jiachen/skills/making-content/scripts/compositor.html)
- [stacks/jiachen/skills/making-content/scripts/fetch_assets.py](stacks/jiachen/skills/making-content/scripts/fetch_assets.py)
- [stacks/jiachen/skills/making-content/scripts/lint.py](stacks/jiachen/skills/making-content/scripts/lint.py)
- [stacks/jiachen/skills/making-content/scripts/render.py](stacks/jiachen/skills/making-content/scripts/render.py)
- [stacks/jiachen/skills/making-content/scripts/timeline.py](stacks/jiachen/skills/making-content/scripts/timeline.py)
- [stacks/jiachen/skills/making-content/scripts/tts.py](stacks/jiachen/skills/making-content/scripts/tts.py)

</details>



This page documents the scripts and configuration files that make up the content generation pipeline for the `jiachen` stack's `making-content` skill `[stacks/jiachen/skills/making-content/requirements.txt]()`. This pipeline automates the transformation of script definitions into polished 9:16 vertical videos suitable for platforms like TikTok, Douyin, and Xiaohongshu.

---

## 1. Pipeline Overview and Requirements

The content pipeline takes text scripts (`script.json`) and external URL references (`sources.json`) and runs them through text-to-speech synthesis, browser-based source capture, timeline orchestration, deterministic visual rendering, and automated text-density linting.

### External Dependencies and Environment (`requirements.txt`)
The execution environment requires Python 3, `ffmpeg` and `ffprobe` binaries on the system `PATH`, and appropriate CJK font families (`PingFang SC` on macOS or `Noto Sans CJK SC` on Linux) [stacks/jiachen/skills/making-content/requirements.txt:1-2](). Python dependencies are specified in `requirements.txt`:
* `playwright`: Headless browser automation for screenshots and video frame generation via Chromium.
* `edge-tts`: Free draft text-to-speech engine using Microsoft Edge read-aloud web service.
* `aiohttp`: Asynchronous HTTP client/server for Edge TTS network streaming.
* `numpy` & `soundfile`: Audio processing, envelope ducking, and noise generation for timelines.
* `requests`: Synchronous HTTP requests for fetching remote fonts, avatars, and assets.
* `Pillow`: Image processing for contact sheet generation (`sheet.jpg`).

---

## 2. Script Component Breakdown

The pipeline consists of six primary executable python scripts, a web compositor, and a set of strict lint rules.

### Script Catalog

| Script | Purpose | Key Inputs | Key Outputs |
| :--- | :--- | :--- | :--- |
| `tts.py` | Synthesizes voice clips and word-level timestamps per narration line [stacks/jiachen/skills/making-content/scripts/tts.py:2-4]() | `script.json`, `VOLC_TTS_API_KEY` (opt) | `<out>/NN.mp3`, `<out>/NN.json` |
| `capture.py` | Captures source webpages as 9:16 mobile screenshots with localized quote bounding boxes [stacks/jiachen/skills/making-content/scripts/capture.py:2-13]() | `script.json`, `sources.json` | `<out>/index.json`, PNG screenshots |
| `fetch_assets.py` | Downloads fonts (`fonts.css`), owner avatars (`logos/`), and royalty-free music (`music/`) [stacks/jiachen/skills/making-content/scripts/fetch_assets.py:2-8]() | Google Fonts / GitHub API / Incompetech | Local asset directories |
| `timeline.py` | Synchronizes TTS word timestamps, shot cuts, caption cues, and background audio ducking [stacks/jiachen/skills/making-content/scripts/timeline.py:4-10]() | `script.json`, TTS files, music file | `timeline.json`, `mix.wav` |
| `render.py` | Renders `compositor.html` frame-by-frame into an H.264 MP4 or inspection stills [stacks/jiachen/skills/making-content/scripts/render.py:2-7]() | `compositor.html`, `timeline.json`, `mix.wav` | `video.mp4` or `stills/` + `sheet.jpg` |
| `lint.py` | Measures visible text density, font levels, reading load, and safe zone compliance [stacks/jiachen/skills/making-content/scripts/lint.py:2-11]() | `compositor.html`, `timeline.json`, `shots/index.json` | CLI validation report (exit 0/1) |

---

## 3. Architecture and Data Flow

The following diagram illustrates how raw source artifacts and scripts flow into intermediate json/audio files, culminating in the final rendered video and validation metrics.

```mermaid
graph TD
    subgraph "Input Space"
        SJ["script.json"]
        SJSRC["sources.json"]
        MUS["music track"]
    end

    subgraph "Asset & Voice Ingestion"
        FA["fetch_assets.py"] --> FONT["fonts/fonts.css"]
        FA --> LOGO["logos/*.png"]
        FA --> MFILE["music/*.mp3"]
        
        TTS["tts.py"] --> TTSOUT["tts/NN.mp3 & NN.json"]
        SJ --> TTS
    end

    subgraph "Page Capture & Timeline"
        CAP["capture.py"] --> SHOTS["shots/index.json & *.png"]
        SJSRC --> CAP
        SJ --> CAP
        
        TL["timeline.py"] --> TJSON["timeline.json"]
        TL --> MWAV["mix.wav"]
        TTSOUT --> TL
    end

    subgraph "Rendering & Validation"
        REND["render.py"] --> MP4["video.mp4"]
        REND --> STILLS["stills/ & sheet.jpg"]
        TJSON --> REND
        SHOTS --> REND
        MWAV --> REND
        COMP["compositor.html"] --> REND
        COMP --> LINT
        
        LINT["lint.py"] --> LREPORT["Text-Density Report"]
        TJSON --> LINT
        SHOTS --> LINT
    end

    style SJ fill:#f5f3ee,stroke:#111,stroke-width:2px
    style MP4 fill:#ffe14d,stroke:#111,stroke-width:2px
    style LREPORT fill:#ffe14d,stroke:#111,stroke-width:2px
```

Sources: `[stacks/jiachen/skills/making-content/scripts/tts.py](), [stacks/jiachen/skills/making-content/scripts/capture.py](), [stacks/jiachen/skills/making-content/scripts/timeline.py](), [stacks/jiachen/skills/making-content/scripts/render.py](), [stacks/jiachen/skills/making-content/scripts/lint.py]()`

---

## 4. Implementation Details of Core Scripts

### Text-to-Speech (`tts.py`)
`tts.py` invokes either Microsoft Edge's text-to-speech service (`edge-tts`) or Volcengine's Doubao voice clone API (`volc`) [stacks/jiachen/skills/making-content/scripts/tts.py:7-10](). 
* **Speakable Text Normalization**: Underscores or hyphens embedded in identifiers (e.g., `rusty_v8`) are converted to spaces so TTS engines pronounce them correctly rather than reading them literally as "underscore" or punctuation marks [stacks/jiachen/skills/making-content/scripts/tts.py:12-13, 30-31]().
* **Caching**: Existing generated outputs are preserved unless `--force` or `--only` is specified, making incremental generation robust [stacks/jiachen/skills/making-content/scripts/tts.py:95-98]().

### Source Capture (`capture.py`)
`capture.py` launches a mobile Chromium context via Playwright to screenshot target web views at high device scale factor (`DSF=5`, yielding 2160x3840 source frames for crisp compositor zooming) [stacks/jiachen/skills/making-content/scripts/capture.py:18-19, 91-93]().
* **Quote Location**: It searches the DOM tree walkers for matching text phrases or CSS selectors (e.g., `#LC15`), creates a temporary text range, scrolls the target quote to 40% vertical height on screen, and records bounding boxes (`rects`) [stacks/jiachen/skills/making-content/scripts/capture.py:24-39, 54-76]().

### Timeline Orchestration (`timeline.py`)
`timeline.py` reads `script.json` and per-line TTS JSON word timestamps to produce `timeline.json` and `mix.wav` [stacks/jiachen/skills/making-content/scripts/timeline.py:4]().
* **Shot Anchors**: Shot cut boundaries snap to the precise timing of anchor words specified in the script [stacks/jiachen/skills/making-content/scripts/timeline.py:7, 84-88]().
* **Caption Splitting and Merging**: Captions are parsed from line definitions, split to fit length constraints, and checked via `merge_fast()` to ensure short segments do not flash by faster than minimum display durations [stacks/jiachen/skills/making-content/scripts/timeline.py:7-9, 37-63]().

### Compositor & Rendering (`compositor.html` & `render.py`)
`render.py` instantiates a Playwright browser pointing at `compositor.html`, which handles deterministic layout of 1080x1920 frames [stacks/jiachen/skills/making-content/scripts/compositor.html:6-7, stacks/jiachen/skills/making-content/scripts/render.py:23-31]().
* **Frame Pipe**: Frames are captured as JPEGs (`JPEG_Q=92`) and piped directly into `ffmpeg` alongside `mix.wav` with loudness normalization (`-14 LUFS`) to generate the final H.264 MP4 file [stacks/jiachen/skills/making-content/scripts/render.py:16-18, 67-76]().
* **Stills and Sheets**: Passing `--stills` writes out settled end frames and stitches them into a contact sheet (`sheet.jpg`) for visual inspection [stacks/jiachen/skills/making-content/scripts/render.py:4-5, 52-65]().

---

## 5. Text-Density Lint Rules and `lint.py`

`lint.py` enforces strict short-video layout and cognitive-load rules by measuring every visible text node rendered in `compositor.html` [stacks/jiachen/skills/making-content/scripts/lint.py:2-11]().

### Summary of Lint Rules

| Rule | Threshold / Value | Source / Rationale |
| :--- | :--- | :--- |
| **Safe Zone** | x: 60–1020 (above y 850), x: 60–960 (below y 850); y: 180–1600 | TikTok/Douyin overlay areas (top tabs, right-side action rail, bottom description/music blocks) [stacks/jiachen/skills/making-content/references/text-density-lint.md:27]() |
| **Caption Position** | Top at $y \ge 1380$ | Low and out of the center, staying above bottom overlays [stacks/jiachen/skills/making-content/references/text-density-lint.md:28]() |
| **Caption Constraints** | Max 1 line, $\le 16$ characters ($字$) | Netflix Simplified Chinese timed text guidelines [stacks/jiachen/skills/making-content/references/text-density-lint.md:29]() |
| **Caption Speed** | Max 9 chars/s, min 0.6s on screen | Adult reading speed limits; prevents flicker [stacks/jiachen/skills/making-content/references/text-density-lint.md:30]() |
| **Body Font Size** | $\ge 34\text{ px}$ (labels $\ge 26\text{ px}$ if $\le 24$ chars) | Legible on phones held at arm's length [stacks/jiachen/skills/making-content/references/text-density-lint.md:32]() |
| **Text Blocks per Screen** | Max 4 (excluding captions) | Keeps focal points few, reducing eye jumps [stacks/jiachen/skills/making-content/references/text-density-lint.md:33]() |
| **Reading Load per Screen** | Max 36 (excluding captions; 汉字 = 1, Latin = 0.5) | Ensures screen can be read once while voice speaks [stacks/jiachen/skills/making-content/references/text-density-lint.md:14, 34]() |
| **Font-Size Levels** | Max 3 hierarchy levels (sizes within 15% count as one) | Preserves visual hierarchy [stacks/jiachen/skills/making-content/references/text-density-lint.md:35]() |

Sources: `[stacks/jiachen/skills/making-content/references/text-density-lint.md](), [stacks/jiachen/skills/making-content/scripts/lint.py]()`

### Lint Validation Architecture

The diagram below maps the execution flow of the validation script against the compositor environment.

```mermaid
graph TD
    subgraph "Execution Flow"
        CLI["python3 lint.py"] --> PLAY[Playwright headless browser]
        PLAY --> COMPHTML["compositor.html"]
        COMPHTML --> EVAL["JS TreeWalker evaluates DOM nodes"]
        EVAL --> CHECK["check_screen() rule validator"]
        CHECK --> PASS["Exit 0: All shots compliant"]
        CHECK --> FAIL["Exit 1: Violations printed (safe zone, load, size)"]
    end

    style CLI fill:#f5f3ee,stroke:#111,stroke-width:2px
    style PASS fill:#ffe14d,stroke:#111,stroke-width:2px
    style FAIL fill:#e0592a,stroke:#111,stroke-width:2px
```

Sources: `[stacks/jiachen/skills/making-content/scripts/lint.py]()`

---

## 6. Common Troubleshooting and Fixes

When `lint.py` or rendering fails, consult the common diagnostic patterns below:

* **`N text blocks > 4`**: Combine distinct labels and values into unified elements, remove redundant text that the voice narration already speaks, or wrap diagrams inside elements bearing a `data-lint-group` attribute [stacks/jiachen/skills/making-content/references/text-density-lint.md:19, 50]().
* **`reading load N > 36`**: Condense wording (relying on the voice track for details) or split the content across multiple sequential shots [stacks/jiachen/skills/making-content/references/text-density-lint.md:51]().
* **`outside safe zone`**: Relocate elements inward. Bleed layouts may apply to background graphics, but never to textual content [stacks/jiachen/skills/making-content/references/text-density-lint.md:54]().
* **`orphan last line`**: Manually insert newline characters (`\n`) within fields like `zh`, `zh1`, `hook`, or `title` to prevent single orphaned characters on concluding lines [stacks/jiachen/skills/making-content/references/text-density-lint.md:55]().

Sources: `[stacks/jiachen/skills/making-content/references/text-density-lint.md]()`

---

# Page: MCode Engineering Notes

# MCode Engineering Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notes/05-prefix-cache.md](notes/05-prefix-cache.md)
- [notes/README.md](notes/README.md)
- [stacks/ronny/checklists/context-tax.md](stacks/ronny/checklists/context-tax.md)
- [stacks/ronny/skills/context-tax-audit/SKILL.md](stacks/ronny/skills/context-tax-audit/SKILL.md)
- [stacks/ronny/skills/harness-experiment/SKILL.md](stacks/ronny/skills/harness-experiment/SKILL.md)

</details>



The `notes/` column represents technical reflections and engineering notes authored by the MiniMax Code team on the core mechanics of coding agents. Each article in the column addresses a specific architectural constraint or trade-off in agent design, paired directly with runnable skills and plain-text checklists located in `stacks/ronny/` [notes/README.md:1-15]().

As a parent page, this section provides a high-level architectural overview of the engineering notes and their corresponding companion skills. For deep-dive technical explorations, implementation details, and step-by-step guides, refer to the child pages:
- For Notes 01 and 02, see [Notes 01–02: Subagents and Tool Context](#6.1).
- For Notes 03, 04, and 05, see [Notes 03–05: Compaction, Background Bash, Prefix Cache](#6.2).

Sources: [notes/README.md:1-15]()

---

## 6.1 Notes 01–02: Subagents and Tool Context

Notes 01 and 02 explore the outer boundaries of agent resource consumption: how context degrades when scaling subagents indiscriminately, and how expanding a tool catalog bloats per-turn request overhead. 

### Overview of Note 01: Subagents vs. Context Management
Note 01 ("More subagents isn't better: manage context first, then parallelize") establishes that spawning subagents to bypass context limits often backduplicates state, fragments reasoning, and increases overall token costs without raising success rates. Instead, agents must master single-session context hygiene, leveraging skills like `independent-review` and `subagent-split-check` to determine when parallel decomposition is mathematically justified. Changes to agent harness layouts should always be evaluated via controlled experiments (`harness-experiment`) [stacks/ronny/skills/harness-experiment/SKILL.md:1-11]().

### Overview of Note 02: Tool Budgets and PTC
Note 02 ("Too many tools will eat your context: from tool search to PTC") addresses tool definition bloat. Injecting dozens of exhaustive tool schemas into every request drains the context window and degrades instruction-following. This note maps directly to `tool-budget-audit`, which inventories tool definitions and implements dynamic loading strategies.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1[""SubagentContextTradeoff""]
        N2[""ToolDefinitionBloat""]
    end
    subgraph "CodeEntitySpace"
        S1[""notes/README.md""]
        S2[""stacks/ronny/skills/harness-experiment/SKILL.md""]
        S3[""stacks/ronny/skills/context-tax-audit/SKILL.md""]
    end
    N1 -->|"implementedBy"| S2
    N2 -->|"auditedBy"| S3
    S1 -->|"indexes"| S2
```
*Diagram 1: Mapping Subagent and Tool Constraints to Harness Skills*

For detailed breakdowns of token allocation, subagent delegation thresholds, and tool budgeting mechanics, see [Notes 01–02: Subagents and Tool Context](#6.1).

Sources: [notes/README.md:7-10](), [stacks/ronny/skills/harness-experiment/SKILL.md:1-11]()

---

## 6.2 Notes 03–05: Compaction, Background Bash, Prefix Cache

Notes 03, 04, and 05 address long-running session state, asynchronous process control, and prompt caching efficiency.

### Overview of Notes 03–05
- **Note 03 (Compaction vs. Memory):** Examines how long sessions degrade due to lossy history compaction, advocating for structured handoff documents (`handoff-doc`) and periodic session health audits (`long-session-check`) [notes/README.md:11]().
- **Note 04 (Background Bash):** Analyzes foreground blocking versus asynchronous task delegation for long-running shell commands, mapped to `long-command-check` [notes/README.md:12]().
- **Note 05 (Prefix Cache & Time Injection):** Expl tackles the problem of prompt cache invalidation caused by volatile system injections—most notably, stuffing the current timestamp directly into the system prompt [stacks/ronny/skills/context-tax-audit/SKILL.md:8-16](), [notes/05-prefix-cache.md:1-10]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N3[""PrefixCacheInvalidation""]
        N4[""TimeInjectionConstraint""]
    end
    subgraph "CodeEntitySpace"
        C1[""notes/05-prefix-cache.md""]
        C2[""stacks/ronny/skills/context-tax-audit/SKILL.md""]
        C3[""stacks/ronny/checklists/context-tax.md""]
    end
    N3 -->|"analyzedIn"| C1
    N4 -->|"remediatedBy"| C2
    C2 -->|"enforcedBy"| C3
```
*Diagram 2: Mapping Prefix Cache and Time Injection to Context Tax Audit Skills*

For in-depth discussions on memory compaction strategies, background shell supervision, and prompt prefix optimization, see [Notes 03–05: Compaction, Background Bash, Prefix Cache](#6.2).

Sources: [notes/README.md:11-13](), [notes/05-prefix-cache.md:1-14](), [stacks/ronny/skills/context-tax-audit/SKILL.md:8-16](), [stacks/ronny/checklists/context-tax.md:1-4]()

---

# Page: Notes 01–02: Subagents and Tool Context

# Notes 01–02: Subagents and Tool Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notes/01-subagent.md](notes/01-subagent.md)
- [notes/02-tool-context.md](notes/02-tool-context.md)

</details>



## Purpose and Scope

This page covers the technical principles behind **Note 01** (subagents and context isolation) and **Note 02** (tool and context budgeting) from the `mcode-stack` engineering notes [notes/01-subagent.md:1-8](), [notes/02-tool-context.md:1-8](). It outlines why multiplying subagents blindly degrades agent performance, how tool definitions and output sizes impose heavy context taxes, and how these notes map directly to the Ronny stack's verification and audit skills (`independent-review`, `subagent-split-check`, and `tool-budget-audit`) [notes/01-subagent.md:10-18](), [notes/02-tool-context.md:10-11]().

---

## 1. Note 01: Subagents and Context Isolation

Subagents in agentic runtimes are frequently misused as organizational teams or divided by arbitrary question types. As detailed in Note 01, subagents should be treated strictly as a mechanism for **context isolation**, not as general-purpose workers [notes/01-subagent.md:5-8](). 

### Core Mechanics of Subagent Proliferation
* **Context Bleed:** Spawning multiple subagents across arbitrary tasks multiplies the context footprint, leading to token exhaustion and loss of global state coherence.
* **Default Single-Loop Pattern:** The recommended default is a single main loop where specialized skills are loaded on-demand via the skill directory rather than permanently residing in active agent memory [notes/01-subagent.md:5-7]().
* **Targeted Splitting:** Subagents should only be split when context congestion is measured as the primary bottleneck, and specifically isolated for tasks like code review where a clean, restricted context is mandatory [notes/01-subagent.md:5-8]().

### Mapping to Companion Skills
Note 01 maps directly to three core skills within the Ronny stack [notes/01-subagent.md:10-18]():
1. `independent-review`: Restricts the reviewer's context exclusively to the diff, the explicit requirement, and test results, ensuring unbiased evaluations [notes/01-subagent.md:12-13]().
2. `subagent-split-check`: Provides a pre-split assessment checklist and a step-by-step migration path for merging redundant subagents back into the main execution loop [notes/01-subagent.md:14-15]().
3. `harness-experiment`: Enforces a rigorous policy of measuring first, altering one variable at a time, and retaining only changes that survive automated testing [notes/01-subagent.md:16-17]().

```mermaid
graph TD
    MainLoop["stacks/ronny/skills/subagent-split-check"] -->|EvaluatesContext| Decision{IsContextCongested?}
    Decision -->|No| SingleLoop["Maintain Single Main Loop"]
    Decision -->|Yes| SplitSubagent["Isolate Subagent Context"]
    SplitSubagent --> IndependentReview["stacks/ronny/skills/independent-review"]
    IndependentReview --> Harness["stacks/ronny/skills/harness-experiment"]
```

*Sources: [notes/01-subagent.md:1-27]()*

---

## 2. Note 02: Tool and Context Budgeting

Tools impose a heavy hidden cost on agent runtimes. Every tool definition (JSON schema, parameter descriptions) consumes prompt context on every single turn, and tool execution results further bloat the context window [notes/02-tool-context.md:5-8](). Note 02 advocates a three-step reduction strategy: **Subtract first, defer via tool search, and execute programmatically (PTC)** [notes/02-tool-context.md:5-8]().

### The Three-Tier Tool Budget Strategy
1. **Subtraction:** Eliminate low-value tools entirely from the system prompt. If a tool is rarely used, its static context tax outweighs its utility [notes/02-tool-context.md:5-8]().
2. **Tool Search:** Move rarely used tools out of the primary system prompt and into a dynamic search index, loading them only when an explicit intent match occurs [notes/02-tool-context.md:5-8]().
3. **Programmatic Tool Calling (PTC):** Permit the model to write short scripts or programs that invoke underlying APIs or primitives, avoiding rigid multi-turn tool interaction loops [notes/02-tool-context.md:5-8]().

### Companion Skill: `tool-budget-audit`
The `tool-budget-audit` skill measures the precise context cost of loaded tools, allowing engineers to audit tool usage and enforce strict budgeting constraints [notes/02-tool-context.md:10-11]().

```mermaid
graph TD
    AuditStart["stacks/ronny/skills/tool-budget-audit"] --> Measure["Measure Tool Definition Cost"]
    Measure --> Tier1["Tier 1: Subtract Unused Tools"]
    Measure --> Tier2["Tier 2: Defer via Tool Search"]
    Measure --> Tier3["Tier 3: Programmatic Tool Calling PTC"]
    Tier1 --> AuditCheck["stacks/ronny/checklists/tool-budget.md"]
    Tier2 --> AuditCheck
    Tier3 --> AuditCheck
```

*Sources: [notes/02-tool-context.md:1-20]()*

---

## 3. Summary of Companion Artifacts and Installation

The principles outlined in Notes 01 and 02 are packaged as runnable skills and plain-text checklists within the `stacks/ronny/` directory [notes/01-subagent.md:10-19](), [notes/02-tool-context.md:10-13](). 

| Note Reference | Skill Name | Plain-Text Checklist | Core Objective |
| :--- | :--- | :--- | :--- |
| **Note 01** | `independent-review` | `stacks/ronny/checklists/subagent-split.md` [notes/01-subagent.md:19]() | Isolate review context to diffs and test results |
| **Note 01** | `subagent-split-check` | `stacks/ronny/checklists/subagent-split.md` [notes/01-subagent.md:19]() | Validate subagent necessity and merge workflows |
| **Note 01** | `harness-experiment` | `stacks/ronny/checklists/subagent-split.md` [notes/01-subagent.md:19]() | Measure changes incrementally with testing |
| **Note 02** | `tool-budget-audit` | `stacks/ronny/checklists/tool-budget.md` [notes/02-tool-context.md:13]() | Audit tool context footprint and enforce PTC |

### Local Installation Commands
To install the companion skills locally into an agent environment:
```bash
mkdir -p ~/.agents/skills
cp -R ~/mcode-stack/stacks/ronny/skills/independent-review ~/.agents/skills/
cp -R ~/mcode-stack/stacks/ronny/skills/subagent-split-check ~/.agents/skills/
cp -R ~/mcode-stack/stacks/ronny/skills/tool-budget-audit ~/.agents/skills/
```
*(See `[notes/01-subagent.md:21-27]()` and `[notes/02-tool-context.md:15-20]()`)*

*Sources: [notes/01-subagent.md:10-27](), [notes/02-tool-context.md:10-20]*

---

# Page: Notes 03–05: Compaction, Background Bash, Prefix Cache

# Notes 03–05: Compaction, Background Bash, Prefix Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notes/03-compaction-memory.md](notes/03-compaction-memory.md)
- [notes/04-bash-background.md](notes/04-bash-background.md)
- [notes/05-prefix-cache.md](notes/05-prefix-cache.md)
- [notes/README.md](notes/README.md)
- [stacks/ronny/checklists/context-tax.md](stacks/ronny/checklists/context-tax.md)
- [stacks/ronny/skills/context-tax-audit/SKILL.md](stacks/ronny/skills/context-tax-audit/SKILL.md)
- [stacks/ronny/skills/harness-experiment/SKILL.md](stacks/ronny/skills/harness-experiment/SKILL.md)

</details>



This page covers the technical architecture and engineering principles behind MCode Engineering Notes 03, 04, and 05 [notes/README.md:11-13](). These notes address core agent runtime constraints: managing context exhaustion via compaction and memory, avoiding blocking bottlenecks with background shell tasks, and protecting the prompt prefix cache from frequent invalidations. Each note maps directly to runnable companion skills and plain-text checklists located in the `stacks/ronny/` directory [notes/README.md:15]().

---

## 1. Note 03: Keeping Long Sessions Sharp — Compaction vs. Memory

Long-running agent sessions inevitably hit context window limits. Note 03 establishes that the context window must be treated as a working workbench rather than a permanent warehouse [notes/03-compaction-memory.md:1-7](). 

### Compaction and Memory Mechanics
- **Compaction** solves immediate capacity overflows ("it does not fit right now") by summarizing or pruning history [notes/03-compaction-memory.md:5-6]().
- **Memory** solves persistence across sessions ("will we remember next time") by externalizing key state into files [notes/03-compaction-memory.md:5-7]().
- Because both mechanisms are inherently lossy, critical decisions, goals, and ruled-out approaches must be committed to durable files early [notes/03-compaction-memory.md:5-7](). When compaction begins to drift, agents should initiate a fresh session driven by a hand-off document [notes/03-compaction-memory.md:5-7]().

### Companion Skills
- `long-session-check`: Guides the categorization of context into items to drop, summarize, or write to file, and dictates when to compact, rewind, or start fresh [notes/03-compaction-memory.md:9-13]().
- `handoff-doc`: Defines the required structure for session continuity: goal, key decisions, ruled-out approaches, current state, and next steps [notes/03-compaction-memory.md:14-15]().

```mermaid
graph TD
    SessionState["Session State Exceeds Limit"] --> EvaluateContext["long-session-check"]
    EvaluateContext --> DecisionDrop["Drop Transient Context"]
    EvaluateContext --> DecisionSummarize["Compact / Summarize History"]
    EvaluateContext --> DecisionWrite["Write State to Files"]
    DecisionWrite --> HandoffDoc["handoff-doc Generation"]
    HandoffDoc --> FreshSession["Start Fresh Session"]

    sub:Notes03["Notes 03 Architecture"]
    style sub:Notes03 fill:none,stroke:none
```
Sources: [notes/03-compaction-memory.md:1-25](), [notes/README.md:11]()

---

## 2. Note 04: Bash Background Tasks — Beyond Foreground Blocking

Synchronous execution of long-running shell commands in an agent loop wastes user wall-clock time and risks expiring prompt caches while idling [notes/04-bash-background.md:1-8](). Note 04 explores the transition from foreground blocking to asynchronous background tasks [notes/04-bash-background.md:1-8]().

### Architectural Trade-offs
- **Foreground execution** is reserved for fast, deterministic commands (e.g., linting, small unit tests) [notes/04-bash-background.md:5-7]().
- **Background execution** handles long-running processes (e.g., build servers, test suites, watch modes) [notes/04-bash-background.md:5-7]().
- Decoupling execution requires rebuilding asynchronous primitives: result retrieval, end-of-process notification, resource cleanup, and post-compaction state recovery [notes/04-bash-background.md:5-8]().

### Companion Skills and Implementation References
- `long-command-check`: Provides a ten-point audit for agent builders and behavioral tests to evaluate background task safety [notes/04-bash-background.md:9-12]().
- Reference implementation details for background tasks are maintained in [MiniMax-AI/minimax-code](https://github.com/MiniMax-AI/minimax-code), specifically under `packages/local-runtime/src/background-task/` [notes/04-bash-background.md:14-16]().

```mermaid
graph TD
    AgentSkill["Agent Request Execution"] --> CommandType{Command Duration?}
    CommandType -->|Fast (<5s)| Foreground["Foreground Blocking Execution"]
    CommandType -->|Long (>5s)| Background["Background Task Spawner"]
    
    Background --> RuntimeEngine["packages/local-runtime/src/background-task/"]
    RuntimeEngine --> Polling["Async Status & Log Polling"]
    Polling --> AgentContext["Inject Result on Completion"]
    
    Foreground --> AgentContext

    sub:BackgroundBash["Background Bash Architecture"]
    style sub:BackgroundBash fill:none,stroke:none
```
Sources: [notes/04-bash-background.md:1-23](), [notes/README.md:12]()

---

## 3. Note 05: Prefix Cache Invalidation and the Context Tax

LLMs lack an internal hardware clock [notes/05-prefix-cache.md:1-4](). A naive implementation injects dynamic data like the current timestamp via `date` directly into the system prompt on every request [notes/05-prefix-cache.md:1-4](). Because KV prompt caches match strictly on byte-for-byte prefixes, changing a single byte invalidates the entire cached sequence downstream [stacks/ronny/skills/context-tax-audit/SKILL.md:37-39]().

### Prompt-Cache Placement Rules
1. **Stable first, volatile last**: Place session-stable configuration (e.g., `# Environment`) at the very front of the prompt to maximize cache hit rates [stacks/ronny/skills/context-tax-audit/SKILL.md:48-51]().
2. **Per-turn isolation**: Place dynamic values (such as current time) inside per-turn blocks like `<agent-context>` written into user message history rather than system prompts [notes/05-prefix-cache.md:1-9]().
3. **Controlled precision**: Limit timestamp precision to the minute rather than the second to minimize unnecessary string variation across turns [notes/05-prefix-cache.md:1-9]().

### Companion Skill: `context-tax-audit`
The `context-tax-audit` skill inventories non-user request overhead—including system prompts, environment metadata, skill lists, and tool definitions—evaluating each for necessity, update frequency, precision, and prompt-cache impact [stacks/ronny/skills/context-tax-audit/SKILL.md:1-16]().

| Audit Dimension | Evaluation Question | Cache Impact |
| --- | --- | --- |
| **Prefix Awareness** | Can you distinguish stable prefix bytes from per-turn modifications? | Determines cache boundary placement. |
| **Necessity** | What specific failure occurs if this injected element is removed? | Eliminates redundant token overhead. |
| **Position** | Is any volatile data embedded within the system prompt or tool definitions? | Misplacement breaks prefix caching entirely. |
| **Frequency** | Does this field need to update every turn or only on state change? | Controls volatility of request blocks. |
| **Precision** | Does data require high granularity (e.g., seconds vs. minutes)? | Higher precision forces turn-to-turn string changes. |

```mermaid
graph TD
    RequestAssembly["Request Assembly"] --> SystemPrompt["System Prompt (Stable Prefix)"]
    RequestAssembly --> EnvironmentBlock["Environment Block (Session Stable)"]
    RequestAssembly --> AgentContext["Per-Turn <agent-context> (Volatile)"]
    RequestAssembly --> UserMessage["User Message"]
    
    SystemPrompt --> CacheHit["KV Prefix Cache Hit"]
    EnvironmentBlock --> CacheHit
    AgentContext --> CacheMiss["Cache Invalidation Point"]
    UserMessage --> CacheMiss

    sub:PrefixCache["Prefix Cache Data Flow"]
    style sub:PrefixCache fill:none,stroke:none
```
Sources: [notes/05-prefix-cache.md:1-14](), [stacks/ronny/skills/context-tax-audit/SKILL.md:1-69](), [stacks/ronny/checklists/context-tax.md:1-14]()

---

## 4. Cross-Cutting Harness Validation

Optimizations to compaction, background execution, or prefix caching must be validated empirically rather than assumed. The `harness-experiment` skill provides a controlled framework for measuring the impact of these changes [stacks/ronny/skills/harness-experiment/SKILL.md:1-8]().

### Key Measurement Metrics
- **Flipped Tasks**: Inspecting tasks that transitioned from pass-to-fail or fail-to-pass to ensure averages do not mask regressions [stacks/ronny/skills/harness-experiment/SKILL.md:38-40]().
- **Cache Hit Rate**: Verifying that context reduction or repositioning successfully preserves prompt caching [stacks/ronny/skills/harness-experiment/SKILL.md:34-44]().
- **Model Requests & Token Counts**: Tracking input/output consumption alongside wall-clock latency [stacks/ronny/skills/harness-experiment/SKILL.md:34-44]().

Sources: [stacks/ronny/skills/harness-experiment/SKILL.md:1-67](), [notes/README.md:9-13]()

---

# Page: Contributing, Validation, and CI

# Contributing, Validation, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-stack.yml](.github/ISSUE_TEMPLATE/new-stack.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_ZH.md](CONTRIBUTING_ZH.md)
- [community/README.md](community/README.md)

</details>



## Purpose and Scope

This page covers the change-landing process for the `mcode-stack` repository, including contribution rules, the local validation script, GitHub workflows, templates, and community stack policies [CONTRIBUTING.md:1-12, community/README.md:1-10](). 

As a PARENT page, this section provides a high-level overview of validation procedures, automation, and community governance. For granular implementation details, see the child pages:
- [Validation Script (scripts/check.mjs)](#7.1) — What `scripts/check.mjs` validates: manifest consistency, marketplace entries, versions, skill paths; how to run it [CONTRIBUTING.md:36-43]().
- [GitHub Automation and Templates](#7.2) — `validate.yml` CI workflow, issue templates (`new-stack`, `i-use-this`, `config`), PR template, `LICENSE`, and `.gitignore` [.github/ISSUE_TEMPLATE/new-stack.yml:1-26]().
- [Community Stacks and Public-Safe Policy](#7.3) — `community/` directory rules, external contributor flow, and the public-safe content policy for skills [CONTRIBUTING.md:12-35, community/README.md:1-35]().

---

## Contribution Rules and Workflow

Contributions to `mcode-stack` follow strict guidelines to ensure that all added stacks represent real daily engineering practices rather than theoretical prompts or private system bindings [CONTRIBUTING.md:12-20]. 

```mermaid
graph TD
    A[BeginContribution] --> B{IsCollaborator?}
    B -->|No| C[OpenNewStackIssue]
    C --> D[WaitForCollaboratorReview]
    B -->|Yes| E[CopyStackTemplateToCommunityId]
    E --> F[RegisterInMarketplaceJson]
    F --> G[RunLocalChecksCheckMjs]
    G --> H[OpenPullRequestWithUsageRecord]
    H --> I[MaintainerReview]
    I --> J[MergeIntoMain]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
```
*Figure 7.1: Contribution pipeline mapping natural language contributions to repository code structures.*

Sources: `[CONTRIBUTING.md:12-48]`, `[community/README.md:10-34]`

### What is Accepted vs. Rejected
- **Accepted:** One stack consisting of a `WORKFLOW.md` plus at least one runnable skill or checklist reflecting real daily agent usage [CONTRIBUTING.md:14-15].
- **Rejected:** Pure prompt collections, ideal processes that are never executed, and assets tightly bound to private systems that cannot be executed elsewhere [CONTRIBUTING.md:16-17].

### Submission Steps for Collaborators
1. Open a **New stack** issue describing the author, agent usage pattern, and intended contents [CONTRIBUTING.md:26-27].
2. Copy the template to `community/<id>/`, ensuring the `id` matches the `name` in `.minimax-plugin/plugin.json` [CONTRIBUTING.md:28-30].
3. Add a marketplace entry in `.claude-plugin/marketplace.json` with matching `"name"` and `"source": "./community/<id>"` [CONTRIBUTING.md:31-35].
4. Execute validation checks locally via `node scripts/check.mjs` [CONTRIBUTING.md:36-39].
5. Submit a pull request including a genuine usage record demonstrating the agent executing the workflow [CONTRIBUTING.md:45-47].

Sources: `[CONTRIBUTING.md:12-48]`, `[.github/ISSUE_TEMPLATE/new-stack.yml:1-27]`

---

## Validation and CI Overview

Whenever changes are made to a stack, its version field in `.minimax-plugin/plugin.json` must be incremented (e.g., from `0.2.0` to `0.2.1`) [CONTRIBUTING.md:49-54]. The continuous integration pipeline and local validation scripts enforce strict consistency across all plugin manifest flavors (`plugin.json`, `.claude-plugin`, `.codex-plugin`, `.minimax-plugin`) [CONTRIBUTING.md:55-58].

```mermaid
graph TD
    CI[GitHubActionsCIWorkflow] --> V[ValidateYamlCheckJob]
    V --> M[NodeScriptsCheckMjs]
    M --> C1[.minimaxPluginPluginJson]
    M --> C2[.claudePluginMarketplaceJson]
    M --> C3[CommunityDirectoryMapping]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 7.2: Validation architecture linking CI workflows to manifest verification code.*

Sources: `[CONTRIBUTING.md:36-59]`

---

## Community Governance and Public-Safe Policy

The `community/` directory houses stacks contributed by developers outside the core team [community/README.md:1-5]. Authors retain maintenance responsibilities for their respective directories under `community/` [CONTRIBUTING.md:77-80]. 

- **Safety Boundaries:** Contributions must be strictly public-safe—no API keys, tokens, or internal network addresses [CONTRIBUTING.md:69-71].
- **Licensing:** All submitted materials are released under the repository's `MIT License`, and third-party content must include proper license attribution inside the stack's `NOTICE.md` [CONTRIBUTING.md:96-100].

Sources: `[CONTRIBUTING.md:69-100]`, `[community/README.md:1-35]`

---

# Page: Validation Script (scripts/check.mjs)

# Validation Script (scripts/check.mjs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check.mjs](scripts/check.mjs)
- [stacks/README.md](stacks/README.md)

</details>



The validation script `scripts/check.mjs` is the core quality-assurance and conformance engine for the `mcode-stack` repository. Its primary purpose is to programmatically guarantee that every stack, plugin manifest, marketplace entry, and skill directory strictly conforms to repository formatting and plugin architecture standards before changes can be merged or published.

---

## Core Validation Scope and Architecture

The script operates entirely in Node.js without external dependencies [scripts/check.mjs:2-4](). It performs four distinct validation layers:

1. **Repository Linting**: Validates that every stack's `.minimax-plugin/plugin.json` parses successfully [scripts/check.mjs:122-126](), its stack name matches its directory name [scripts/check.mjs:128](), referenced icons and `SKILL.md` files exist [scripts/check.mjs:130-133](), all skill directories are properly declared in the manifest [scripts/check.mjs:134-136](), and companion manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and root portable `plugin.json`) maintain exact field synchronization [scripts/check.mjs:8-10,97-114]().
2. **Marketplace Registry Validation**: Ensures `.claude-plugin/marketplace.json` contains exactly one entry per active stack under `stacks/` and `community/`, matching directory names and descriptions without introducing forbidden component fields [scripts/check.mjs:11-14]().
3. **Version Bump Enforcement**: When `CHECK_BASE` environment variable is defined, the script analyzes git history against the merge base to ensure modified stacks have incremented their `version` fields [scripts/check.mjs:15-19]().
4. **Official Plugin Validator Hook**: Optionally delegates to `minimax-code`'s official validation tooling when `MINIMAX_CODE_DIR` is provided [scripts/check.mjs:20-23]().

Sources: `scripts/check.mjs:1-28`, `stacks/README.md:15-28`

---

## Implementation Details and Key Functions

The script imports standard Node.js modules (`node:fs`, `node:path`, `node:child_process`, `node:url`) and maintains a global `errors` array (`const errors = [];`) to aggregate lint failures before exiting [scripts/check.mjs:29-41]().

### Key Functions

* **`dirs(path)`**: Scans a directory and returns an array of active subdirectory names, ignoring hidden files and dotfiles [scripts/check.mjs:46-51]().
* **`frontmatter(text, where)`**: Parses YAML frontmatter blocks bounded by `---` delimiters from markdown files. It validates that keys are flat, unquoted values do not contain illegal YAML special characters, and keys are unique [scripts/check.mjs:53-77]().
* **`checkSkill(skillDir, name)`**: Validates individual skill modules. It verifies the presence of `SKILL.md`, parses its frontmatter, checks that `name` equals the parent directory name, enforces ID formatting rules (`/^[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*$/u`), and ensures `description` is present and under 1024 characters [scripts/check.mjs:79-89]().
* **`authorName(value)`**: Normalizes author field representations supporting both string-based and object-based formats [scripts/check.mjs:91-95]().
* **`checkCompanionManifest(root, manifest, relPath)`**: Validates portable and runtime-specific companion plugin manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, root `plugin.json`), asserting equality in `name`, `version`, `description`, and normalized `author` [scripts/check.mjs:97-114]().
* **`checkRoot` / `checkStack(root)`**: Orchestrates per-stack validation by loading `.minimax-plugin/plugin.json`, validating directory naming conventions, verifying icon existence, checking `WORKFLOW.md` presence, cross-referencing declared skills against the filesystem, and triggering `checkSkill` and `checkCompanionManifest` [scripts/check.mjs:116-142]().

### Validation Flow Architecture

```mermaid
graph TD
    A["NodeExecution: check.mjs"] --> B["dirs(path)"]
    B --> C["checkStack(root)"]
    C --> D["checkSkill(skillDir, name)"]
    D --> E["frontmatter(text, where)"]
    C --> F["checkCompanionManifest(root, manifest, relPath)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

Sources: `scripts/check.mjs:29-143`

---

## Execution Modes and Environment Hooks

Developers and CI workflows invoke `scripts/check.mjs` via Node.js under different environment configurations depending on the strictness required.

### Execution Pipeline

```mermaid
graph TD
    A["CLI Command: node scripts/check.mjs"] --> B["Repository Lint Phase"]
    B --> C["Marketplace Registry Check"]
    C --> D{"CHECK_BASE defined?"}
    D -->|Yes| E["Version Bump Enforcement: Git Merge Base Diff"]
    D -->|No| F{"MINIMAX_CODE_DIR defined?"}
    E --> F
    F -->|Yes| G["External Validator: validate-plugin.mjs"]
    F -->|No| H["Evaluate errors array length"]
    G --> H
    H -->|Errors > 0| I["Process.exit 1"]
    H -->|Errors === 0| J["Process.exit 0"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```

### Supported Execution Commands

| Mode | Command | Description |
| --- | --- | --- |
| **Local Lint & Marketplace** | `node scripts/check.mjs` | Runs structural linting across all stacks and verifies marketplace registration [scripts/check.mjs:25]() |
| **Version Bump Check** | `CHECK_BASE=origin/main node scripts/check.mjs` | Additionally enforces that modified stacks have bumped their version headers relative to the git base [scripts/check.mjs:26]() |
| **External Plugin Validation** | `MINIMAX_CODE_DIR=../minimax-code node scripts/check.mjs` | Integrates official schema checking from a checkout of the `minimax-code` repository [scripts/check.mjs:27]() |

Sources: `scripts/check.mjs:25-28`, `stacks/README.md:24-27`

---

# Page: GitHub Automation and Templates

# GitHub Automation and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/i-use-this.yml](.github/ISSUE_TEMPLATE/i-use-this.yml)
- [.github/ISSUE_TEMPLATE/new-stack.yml](.github/ISSUE_TEMPLATE/new-stack.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [community/README.md](community/README.md)

</details>



This page documents the GitHub Actions workflows, issue templates, pull request templates, and repository metadata files that automate quality assurance, govern contributions, and structure developer feedback within the `mcode-stack` repository.

---

## 1. CI Validation Workflow (`validate.yml`)

The continuous integration pipeline is defined in `.github/workflows/validate.yml`. It triggers automatically on every push to the `main` branch and on all pull requests [.github/workflows/validate.yml:1-7] with read-only content permissions [.github/workflows/validate.yml:8-9].

The workflow provisions an `ubuntu-latest` runner [.github/workflows/validate.yml:11-13] and executes the following sequence:
1. **Repository Checkout**: Clones the repository with full git history (`fetch-depth: 0`) to enable version bump checks against the merge base [.github/workflows/validate.yml:15-18].
2. **Official Validator Sparse Checkout**: Clones a sparse checkout of `tools/plugins` and `schemas/plugins` from the official `MiniMax-AI/minimax-code` repository into `.minimax-code/` [.github/workflows/validate.yml:20-29].
3. **Node.js Environment Setup**: Configures Node.js version 22 using `actions/setup-node@v4` [.github/workflows/validate.yml:30-33].
4. **Validation Execution**: Runs `node scripts/check.mjs` with `MINIMAX_CODE_DIR` pointing to `.minimax-code` and `CHECK_BASE` set to the pull request base SHA [.github/workflows/validate.yml:34-40].

```mermaid
graph TD
    A["PushOrPullRequest"] --> B["validate.yml Workflow"]
    B --> C["actions/checkout@v4 (fetch-depth: 0)"]
    B --> D["actions/checkout@v4 (MiniMax-AI/minimax-code)"]
    B --> E["actions/setup-node@v4 (Node 22)"]
    C & D & E --> F["node scripts/check.mjs"]
    F --> G["ManifestAndVersionValidation"]
```
Sources: [.github/workflows/validate.yml:1-40]

---

## 2. Issue Templates and Community Governance

The repository provides structured GitHub issue templates under `.github/ISSUE_TEMPLATE/` to guide community contributions and track usage.

### New Stack Proposal (`new-stack.yml`)
The `new-stack.yml` template collects proposals for new stacks from contributors [.github/ISSUE_TEMPLATE/new-stack.yml:1-27]. It mandates:
* **Who you are and how you use agents**: Background on the agent runtimes and daily workflows used [.github/ISSUE_TEMPLATE/new-stack.yml:6-12].
* **What you plan to include**: One-line descriptions of skills/checklists and the scope of `WORKFLOW.md` [.github/ISSUE_TEMPLATE/new-stack.yml:13-19].
* **Stack id**: Lowercase letters, digits, and hyphens which resolve to the `community/<id>/` directory [.github/ISSUE_TEMPLATE/new-stack.yml:20-27].

### "I Use This" Feedback (`i-use-this.yml`)
The `i-use-this.yml` template allows users to report adoption of existing stacks or skills [.github/ISSUE_TEMPLATE/i-use-this.yml:1-23]. It collects the target stack or skill identifier (`what`), the underlying agent runtime (`agent`), and operational notes regarding adaptations or error-catching (`how`) [.github/ISSUE_TEMPLATE/i-use-this.yml:6-23].

### Issue Configuration (`config.yml`)
The `config.yml` file permits blank issues and configures external contact links [.github/ISSUE_TEMPLATE/config.yml:1-6]. Specifically, it routes bug or feature requests for the core MiniMax Code CLI application to the official `MiniMax-AI/minimax-code` repository issue tracker [.github/ISSUE_TEMPLATE/config.yml:3-5].

Sources: [.github/ISSUE_TEMPLATE/new-stack.yml:1-27], [.github/ISSUE_TEMPLATE/i-use-this.yml:1-23], [.github/ISSUE_TEMPLATE/config.yml:1-6]

---

## 3. Pull Request Template (`PULL_REQUEST_TEMPLATE.md`)

All pull requests must conform to `.github/PULL_REQUEST_TEMPLATE.md` [.__github/PULL_REQUEST_TEMPLATE.md:1-23]. The template enforces rigorous quality gates before a PR can merge:

1. **Change Description**: Summary of new stacks, skills, or bug fixes [.__github/PULL_REQUEST_TEMPLATE.md:1-4].
2. **Check Output**: A designated code block to paste the output of `node scripts/check.mjs` [.__github/PULL_REQUEST_TEMPLATE.md:5-10].
3. **Real Usage Record**: Documentation of the concrete task where the agent utilized the skill, showing the agent-human interaction process rather than solely the final artifact [.__github/PULL_REQUEST_TEMPLATE.md:12-14].
4. **Counterfactual Analysis**: An explicit answer to the prompt: *"If this skill were deleted, where would the agent go wrong?"* [.__github/PULL_REQUEST_TEMPLATE.md:16-17].
5. **Compliance Checklist**: Checkboxes verifying absence of secret keys/tokens/internal hostnames, proper third-party attribution, and agreement to release under the repository's MIT License [.__github/PULL_REQUEST_TEMPLATE.md:18-23].

```mermaid
graph TD
    A["UserPrompt: ContributionIdea"] --> B["new-stack.yml IssueTemplate"]
    B --> C["PullRequestCreation"]
    C --> D["PULL_REQUEST_TEMPLATE.md"]
    D --> E["validate.yml GitHubAction"]
    E --> F["scripts/check.mjs Execution"]
    F --> G["MarketplaceManifestAndSchemaValidation"]
```
Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-23], [.github/workflows/validate.yml:1-40]

---

## 4. Repository Metadata and Environment Exclusion (`LICENSE`, `.gitignore`)

### License (`LICENSE`)
The repository is licensed under the MIT License, holding copyright (c) 2026 MiniMax Code [LICENSE:1-22]. It grants permission for free use, modification, and distribution, provided the copyright and permission notices are included in all copies [LICENSE:5-22].

### Git Ignore (`.gitignore`)
The `.gitignore` file excludes ephemeral build artifacts, dependency directories, and runtime caches from version control:
* `.minimax-code/`: Local temporary checkouts of the official validator tools fetched during CI or local testing [.gitignore:1-1]
* `node_modules/`: Local Node.js dependency installations [.gitignore:2-2]
* `.DS_Store`: macOS Finder metadata files [.gitignore:3-3]

Sources: [LICENSE:1-22], [.gitignore:1-4]

---

# Page: Community Stacks and Public-Safe Policy

# Community Stacks and Public-Safe Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/new-stack.yml](.github/ISSUE_TEMPLATE/new-stack.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [community/README.md](community/README.md)
- [stacks/README.md](stacks/README.md)

</details>



## Purpose and Scope

This page details the structural rules, ingestion lifecycle, and security boundaries governing external and community-contributed packages within the `mcode-stack` repository. Specifically, it covers the `community/` directory conventions, the external contributor workflow mediated via GitHub issues and pull requests, local validation steps via `scripts/check.mjs`, and the strict **Public-Safe Content Policy** required for all agent skills, workflows, and checklist components.

Sources: `stacks/README.md:29-35`(), `community/README.md:1-9`()

---

## 1. Community Directory Rules and Layout

The `community/` directory houses plugin stacks developed by engineers and teams outside the core MiniMax Code team. Each community stack must be self-contained and match the schema required by the marketplace registries and plugin loaders.

- **Directory Naming (`<id>`)**: Must consist solely of lowercase ASCII letters, digits, and hyphens (`[a-z0-9-]+`). This identifier serves as both the directory name under `community/<id>/` and the `name` field in the plugin manifest (`.minimax-plugin/plugin.json`) [stacks/README.md:17-18](), `[CONTRIBUTING.md:28-30]`.
- **Scaffolding**: New stacks are initialized by copying the boilerplate template from `templates/stack-template/` to `community/<id>/` [community/README.md:24]().
- **Marketplace Integration**: Every community stack must register itself in `.claude-plugin/marketplace.json` by adding an entry pointing to `"source": "./community/<id>"` with a matching description [stacks/README.md:21-23](), `[community/README.md:25-28]`.

```
community/
└── <id>/
    ├── WORKFLOW.md
    ├── NOTICE.md
    ├── .minimax-plugin/
    │   └── plugin.json
    └── skills/
        └── <skill-name>/
            └── SKILL.md
```

Sources: `stacks/README.md:17-25`(), `community/README.md:17-34`()

---

## 2. External Contributor Workflow

Contribution to `mcode-stack` follows an issue-first protocol. Direct pull requests are restricted to repository collaborators; external contributors must initiate the submission lifecycle through a structured proposal template [CONTRIBUTING.md:5-8](), `[community/README.md:6-8]`.

### Submission Lifecycle Data Flow

RonnyStackNewStackIssueExternalContributorRepoMaintainerScriptCheckMjsRonnyStackNewStackIssueExternalContributorRepoMaintainerScriptCheckMjs1. Open "New stack" issue (.github/ISSUE_TEMPLATE/new-stack.yml)2. Review metadata and scope3. Approve & grant branch access (Collaborator status)4. Copy template to community/<id>/5. Run validation (node scripts/check.mjs)6. Execute checks & validate schemas7. Submit PR with real usage record8. Final code review & merge

Sources: `CONTRIBUTING.md:21-48`(), `.github/ISSUE_TEMPLATE/new-stack.yml:1-27`()

### Contributor Step-by-Step Flow

1. **Issue Proposal**: Open an issue using `.github/ISSUE_TEMPLATE/new-stack.yml`, detailing user background, target agent runtime, planned skill items, and chosen stack `id` [.github/ISSUE_TEMPLATE/new-stack.yml:1-26]().
2. **Collaborator Provisioning**: Once reviewed by maintainers, the contributor is onboarded as a collaborator to push branches directly [CONTRIBUTING.md:5-8]().
3. **Implementation**: Copy `templates/stack-template/` into `community/<id>/`, implementing the required `WORKFLOW.md` and at least one functional `SKILL.md` [stacks/README.md:19-20](), `[community/README.md:24]`.
4. **Local Validation**: Execute `scripts/check.mjs` locally to verify schema compliance, marketplace registry consistency, and version constraints [stacks/README.md:24](), `[CONTRIBUTING.md:36-43]`.
5. **Usage Record**: Include a concrete execution trace in the PR description demonstrating how an agent actually executed the skill during a real task [CONTRIBUTING.md:45-47]().

Sources: `CONTRIBUTING.md:21-48`(), `community/README.md:17-34`(), `.github/ISSUE_TEMPLATE/new-stack.yml:1-27`()

---

## 3. Public-Safe Content Policy

Because stacks are distributed globally as public agent plugins, codebases, prompts, and documentation must adhere to strict data-sanitization and public-safety constraints [stacks/README.md:29-31]().

### Prohibited Artifacts

- **Internal Hostnames and Endpoints**: No corporate URLs, internal VPC identifiers, private DNS entries, or proprietary gateway addresses.
- **Project Codenames**: References to unreleased internal product codenames or confidential initiatives.
- **Credentials and Secrets**: Hardcoded API keys, tokens, SSH keys, or internal service account strings.
- **Internal Metrics and Customer Data**: Proprietary telemetry formats, real customer identifiable records, or non-public database schemas.

### Verification and Compliance Pipeline

StackAuthorLocalValidationCheckMjsMaintainerReviewComplianceCheckStackAuthorLocalValidationCheckMjsMaintainerReviewComplianceCheck1. Write stack under community/<id>/2. Run check.mjs validation3. Scan for secrets/hostnames (node scripts/check.mjs)4. Manual code review (CONTRIBUTING.md)5. Verify external reproducibility6. Approve and merge into main

Sources: `stacks/README.md:29-35`(), `CONTRIBUTING.md:60-71`()

### Third-Party Attribution Policy

When incorporating practices derived from external sources (e.g., engineering guidelines, third-party specifications):
- Credits must be explicitly recorded in the stack's `NOTICE.md` file [CONTRIBUTING.md:99-100]().
- Original licensing terms must be preserved and respected [CONTRIBUTING.md:69-71]().
- Code and workflow implementations must remain functional for external users running standard agent runtimes without proprietary tool dependencies [stacks/README.md:29-31](), `[CONTRIBUTING.md:14-17]`.

Sources: `stacks/README.md:29-35`(), `CONTRIBUTING.md:60-71`(), `CONTRIBUTING.md:96-101`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [notes/05-prefix-cache.md](notes/05-prefix-cache.md)
- [notes/README.md](notes/README.md)
- [stacks/req-tpm/README.md](stacks/req-tpm/README.md)
- [stacks/ronny/README.md](stacks/ronny/README.md)
- [stacks/ronny/checklists/context-tax.md](stacks/ronny/checklists/context-tax.md)
- [stacks/ronny/skills/context-tax-audit/SKILL.md](stacks/ronny/skills/context-tax-audit/SKILL.md)
- [stacks/ronny/skills/harness-experiment/SKILL.md](stacks/ronny/skills/harness-experiment/SKILL.md)

</details>



## Purpose and Scope

This page defines the codebase-specific terminology used across `mcode-stack`. It bridges natural language concepts used by the MiniMax Code team with the corresponding code entities, markdown manifests, registries, and skill implementations found in the repository. 

Sources: `[README.md:14-23]`, `[stacks/ronny/README.md:1-6]`

---

## 8.1 Core Plugin and Distribution Terms

* **Stack**: A cohesive collection of runnable agent skills, workflows, and checklists packaged as a distributable plugin. Defined under directories such as `stacks/ronny/`, `stacks/jiachen/`, and `stacks/req-tpm/`.
* **Skill**: A discrete, self-contained capability module designed to be loaded by an agent runtime. Each skill resides in its own subdirectory containing a `SKILL.md` file.
* **SKILL.md**: The foundational markdown manifest and instruction file for a skill. It features YAML frontmatter defining its `name` and `description`, followed by execution instructions and checklists.
* **Checklist**: A structured, plain-text validation list used by agents and developers to audit operations, such as context hygiene or long-running commands.
* **Workflow**: An orchestration guide defining the operational sequence and conditional branching for a stack of skills.
* **Marketplace**: A distribution registry (`.claude-plugin/marketplace.json`) that aggregates available stacks, mapping plugin names to local source paths and metadata.

```mermaid
graph TD
    Marketplace[".claude-plugin/marketplace.json"] -->|registry entry| Stack["stacks/ronny/"]
    Stack -->|contains subdirectory| Skill["stacks/ronny/skills/context-tax-audit/"]
    Skill -->|manifest file| SkillMd["stacks/ronny/skills/context-tax-audit/SKILL.md"]
    Skill -->|companion list| Checklist["stacks/ronny/checklists/context-tax.md"]
```
Sources: `[.claude-plugin/marketplace.json:1-41]`, `[README.md:31-50]`, `[stacks/ronny/skills/context-tax-audit/SKILL.md:1-16]`

---

## 8.2 Context and Runtime Optimization Terms

* **Context Tax**: The overhead injected into every model request beyond the user's immediate message (system prompt, environment specs, tool definitions, active skills) and its resulting impact on token cost and prefix caching.
* **Prefix Cache**: The underlying LLM caching mechanism that matches prompt prefixes. Volatile data placed near the front of a prompt invalidates this cache on every turn.
* **Compaction**: The process of summarizing, dropping, or archiving long conversation history to prevent context window saturation and token degradation.

```mermaid
graph LR
    Req["Request"] --> Tax["context-tax-audit"]
    Tax -->|evaluates| Cache["Prefix Cache"]
    Cache -->|invalidated by| Volatile["Volatile Environment Data"]
    Req -->|session grows| Compaction["long-session-check"]
    Compaction -->|summarizes / writes| Memory["Handoff Doc / File"]
```
Sources: `[stacks/ronny/skills/context-tax-audit/SKILL.md:1-75]`, `[notes/05-prefix-cache.md:1-14]`, `[stacks/ronny/skills/harness-experiment/SKILL.md:1-68]`

---

## 8.3 Harness and Evaluation Terms

* **Harness Experiment**: A controlled testing methodology for agent scaffolding. It enforces strict baselines, single-variable changes, repeated execution runs, and multi-metric comparisons.
* **Flipped Tasks**: Specific evaluation test cases that transition from passing to failing (regression) or failing to passing (improvement) between a baseline run and a candidate run.
* **Trajectory Review**: An oversight practice that inspects the complete step-by-step execution path and intermediate tool calls of an agent rather than merely evaluating its final output.

```mermaid
graph TD
    Eval["End-to-End Eval"] --> Baseline["Record Baseline"]
    Baseline --> Change["Make Single Change"]
    Change --> Run["Repeated Runs"]
    Run --> Metrics["Measure Metrics"]
    Metrics --> Flipped["Detect Flipped Tasks"]
    Flipped --> Trajectory["trajectory-review"]
```
Sources: `[stacks/ronny/skills/harness-experiment/SKILL.md:1-68]`, `[stacks/ronny/README.md:43-55]`

---

## 8.4 Agent Oversight and Workflow Terms

* **Subagent Split**: The systematic decision-making process to determine whether a task should be delegated to an isolated subagent or retained within the primary execution loop.
* **Agent Brief**: A structured initialization protocol executed prior to delegation, detailing stakes, user hypotheses, scope boundaries, and verification criteria.
* **Evidence-First Review**: A verification standard requiring concrete empirical evidence before accepting an agent's completion claim, actively stress-testing assumptions and silent decisions.
* **Taste-to-Checks**: A methodology for capturing recurring human corrections and codifying them into automated lints, tests, or CI checks.
* **Handoff Doc**: A structured markdown document containing goals, architectural decisions, rejected alternatives, and next steps designed to allow a fresh session to seamlessly resume work.
* **Review Capacity**: An assessment metric evaluating whether completed agent work is accumulating faster than developers can thoroughly review and stand behind it.

```mermaid
graph TD
    Task["Incoming Task"] --> Split["subagent-split-check"]
    Split -->|delegated| Brief["agent-brief"]
    Brief --> Execution["Agent Execution"]
    Execution --> Review["evidence-first-review"]
    Review --> Handoff["handoff-doc"]
    Review --> Capacity["review-capacity-check"]
```
Sources: `[stacks/ronny/README.md:43-55]`, `[stacks/ronny/skills/harness-experiment/SKILL.md:1-68]`

---

## 8.5 Product, Domain, and Integration Terms

* **TPM (Technical Program Manager)**: The operational role assumed jointly by a requirement requester and their agent to drive tracking, documentation, and closure.
* **DDR (Design Decision Record)**: A structured section within requirement templates capturing architectural options, trade-offs, and final decisions.
* **Meegle**: The Feishu Project management tool used for status tracking, work items, and task lifecycle management.
* **Feishu**: The enterprise collaboration suite where detailed requirement documentation is authored and maintained.
* **Xiaohongshu**: A social content platform targeted by the Jiachen stack's automated content generation pipeline for image posts and vertical videos.

```mermaid
graph LR
    Req["Requirement"] --> TPM["req-tpm Stack"]
    TPM --> Feishu["Feishu Doc Template"]
    TPM --> Meegle["Meegle CLI State"]
    Content["Content Pipeline"] --> Xiaohongshu["Xiaohongshu Publishing"]
```
Sources: `[stacks/req-tpm/README.md:1-64]`, `[.claude-plugin/marketplace.json:20-40]`