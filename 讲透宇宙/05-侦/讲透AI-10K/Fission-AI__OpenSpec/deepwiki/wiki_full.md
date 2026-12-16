# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs-lab/reference/supported-tools.md](docs-lab/reference/supported-tools.md)
- [docs/README.md](docs/README.md)
- [docs/examples.md](docs/examples.md)
- [docs/explore.md](docs/explore.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/migration-guide.md](docs/migration-guide.md)
- [docs/opsx.md](docs/opsx.md)
- [docs/overview.md](docs/overview.md)
- [docs/workflows.md](docs/workflows.md)
- [flake.nix](flake.nix)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [src/core/command-generation/adapters/index.ts](src/core/command-generation/adapters/index.ts)
- [src/core/command-generation/registry.ts](src/core/command-generation/registry.ts)
- [src/core/config.ts](src/core/config.ts)
- [test/core/available-tools.test.ts](test/core/available-tools.test.ts)
- [test/core/command-generation/adapters.test.ts](test/core/command-generation/adapters.test.ts)
- [test/core/command-generation/registry.test.ts](test/core/command-generation/registry.test.ts)
- [test/core/init.test.ts](test/core/init.test.ts)
- [test/core/shared/tool-detection.test.ts](test/core/shared/tool-detection.test.ts)
- [test/core/update.test.ts](test/core/update.test.ts)
- [test/explore-docs-claims.test.ts](test/explore-docs-claims.test.ts)

</details>



## Purpose and Scope

OpenSpec is an AI-native system for specification-driven software development designed to facilitate collaboration between AI coding assistants and developers [README.md:1-150](). It structures software development using formal specifications, change proposals, and implementable artifacts managed via a Command Line Interface (CLI) implemented in `bin/openspec.js` and `src/core/init.ts` [package.json:30-32](), alongside unified AI skill integrations [CHANGELOG.md:3-14]().

The architecture introduces a fluid, action-based workflow model known as **OPSX** (OpenSpec eXperience) [README.md:143-151](), diverging from rigid, phase-locked development models. OPSX enables dynamic, dependency-driven artifact creation managed within isolated change directories. Specifications use semantic delta operations to express additions, modifications, and removals, while adapters and unified skill delivery integrate seamlessly with AI coding assistants [CHANGELOG.md:3-14]().

Sources: [README.md:1-150](), [package.json:30-32](), [CHANGELOG.md:3-14]()

---

## Core Philosophy

OpenSpec treats specifications as dynamic, living artifacts that AI agents query and update continuously rather than as static reference documents [README.md:26-34]().

| Principle | Implementation Details |
|---|---|
| **Actions, not phases** | Workflows are structured as individual action commands (`openspec-propose`, `openspec-apply-change`) that can be invoked flexibly without locking workflow states [README.md:28-34](). |
| **Dynamic instructions** | AI tools query state and instructions at runtime via execution helpers (`openspec status`, `openspec instructions`), avoiding static prompts [README.md:143-151](). |
| **Semantic merging** | Delta specifications use explicit section headers (`## ADDED Requirements`, `## MODIFIED Requirements`) for requirement-level synchronization and merging [README.md:79-89](). |
| **Separated Reality** | The system separates current source-of-truth specs (`openspec/specs/`) from in-flight changes (`openspec/changes/`), merging changes only upon archival [README.md:54-72](). |
| **Unified Skill Delivery** | Skills are written once to `.agents/skills/` and shared or linked across supported AI coding tools via `CommandAdapterRegistry` and `SKILL_LINKED_TOOL_IDS` [src/core/config.ts:50-65](), [CHANGELOG.md:7-14](). |

Sources: [README.md:26-34](), [README.md:79-89](), [README.md:143-151](), [src/core/config.ts:50-65](), [CHANGELOG.md:7-14]()

---

## System Architecture

### Multi-Layer Architecture

OpenSpec is distributed as an npm package (`@fission-ai/openspec`) targeting Node.js `>=22.12.0` [package.json:2-61]() and standalone binary distributions. The system relies on a multi-layer architecture spanning user interfaces, AI tool adapters, the core execution engine, configuration tiers, and file system storage.

Title: "OpenSpec Multi-Layer System Architecture"
```mermaid
graph TB
    subgraph "UserInterfaceLayer"
        CLI["CLIParser<br>bin/openspec.js<br>Commander.js Routing"]
        AISkills["AISkills<br>.agents/skills/<br>Universal YAML+Markdown"]
    end
    
    subgraph "AIToolIntegrationLayer"
        LinkedTools["LinkedTools<br>SKILL_LINKED_TOOL_IDS<br>src/core/config.ts"]
        Adapters["CommandAdapterRegistry<br>src/core/command-generation/registry.ts<br>Tool-specific formatting"]
        AvailableTools["AvailableTools<br>getAvailableTools()<br>src/core/available-tools.ts"]
    end
    
    subgraph "CoreEngineLayer"
        InitCmd["InitCommand<br>src/core/init.ts<br>Initialization Engine"]
        UpdateCmd["UpdateCommand<br>src/core/update.js<br>Workflow/Skill Sync"]
        Validator["ValidatorEngine<br>src/cli/index.ts<br>Zod Schema Validation"]
        ProfileSystem["ProfileSystem<br>src/core/profiles.ts<br>Core vs Expanded Workflows"]
    end
    
    subgraph "ConfigurationLayer"
        GlobalConfig["GlobalConfig<br>getGlobalConfig()<br>User Preferences"]
        ProjectConfig["ProjectConfig<br>readProjectConfig()<br>Project Conventions"]
        Schemas["SchemasDirectory<br>openspec/schemas/<br>Custom Workflows"]
    end
    
    subgraph "DataLayer"
        Specs["SpecsDirectory<br>openspec/specs/<br>Main Reality Specs"]
        Changes["ChangesDirectory<br>openspec/changes/<br>Active Change Folders"]
        Archive["ArchiveDirectory<br>openspec/changes/archive/<br>Completed Changes"]
        Store["StoreSystem<br>.openspec-store/<br>Standalone Spec Repo"]
    end
    
    CLI --> InitCmd
    CLI --> UpdateCmd
    CLI --> ProfileSystem
    InitCmd --> AvailableTools
    UpdateCmd --> LinkedTools
    LinkedTools --> Adapters
    
    InitCmd --> Changes
    InitCmd --> Specs
    UpdateCmd --> GlobalConfig
    
    ProfileSystem --> ProjectConfig
    Validator --> Changes
    Validator --> Specs
    Archive --> Specs
```

Sources: [package.json:2-61](), [src/core/config.ts:50-65](), [test/core/init.test.ts:63-75](), [test/core/update.test.ts:1-10](), [test/core/available-tools.test.ts:7-32]()

### CLI Command Organization

Commands are parsed and dispatched through Commander.js bindings, connecting administrative setup routines, workflow handlers, and repository inspection tools.

Title: "CLI Command Routing and Organization"
```mermaid
graph TD
    subgraph "SetupExecution"
        Init["InitCommand<br>src/core/init.ts<br>openspec init"]
        Update["UpdateCommand<br>src/core/update.js<br>openspec update"]
    end
    
    subgraph "WorkflowHandlers"
        StatusCmd["statusCommand<br>src/cli/index.ts<br>Agent Context Brief"]
        InstructionsCmd["instructionsCommand<br>src/cli/index.ts<br>Template Assembly"]
        ValidationCmd["ValidateCommand<br>src/cli/index.ts<br>Strict Schema Checks"]
    end
    
    subgraph "StorageAndInspection"
        ListCmd["ListCommand<br>src/core/list.ts<br>Active Changes List"]
        ViewCmd["ViewCommand<br>src/core/view.ts<br>Interactive Dashboard"]
        ArchiveCmd["ArchiveCommand<br>src/cli/index.ts<br>Semantic Merge & Archive"]
    end
    
    Init --> Update
    Update --> StatusCmd
    StatusCmd --> InstructionsCmd
    ValidationCmd --> ArchiveCmd
```

Sources: [test/core/init.test.ts:63-75](), [test/core/update.test.ts:140-145](), [src/core/config.ts:1-16]()

---

## Data Layer

OpenSpec manages specifications, active changes, configuration, and shared skills within standard filesystem conventions anchored around the `openspec/` and `.agents/` directories [docs-lab/reference/supported-tools.md:9-25]().

| Path | Purpose | Managed By |
|---|---|---|
| `openspec/specs/` | Holds source-of-truth markdown specifications (current reality) | `ArchiveCommand` via semantic delta application [CHANGELOG.md:37-42]() |
| `openspec/changes/` | Active working directories for in-flight features | `InitCommand`, `openspec-new-change` [test/core/init.test.ts:64-74]() |
| `openspec/changes/archive/` | Archived completed changes with date-prefixed folder names | `ArchiveCommand` [README.md:69-72]() |
| `openspec/config.yaml` | Project configuration including schemas, rules, and context limits | `InitCommand` [test/core/init.test.ts:151-155]() |
| `.agents/skills/` | Unified storage for all project AI coding agent skills | `InitCommand`, `UpdateCommand` [CHANGELOG.md:7-14](), [docs-lab/reference/supported-tools.md:9-25]() |
| `.openspec-target` | Registry tracking configured AI tools and link statuses | `UpdateCommand` [docs-lab/reference/supported-tools.md:26-33]() |

Sources: [test/core/init.test.ts:64-155](), [CHANGELOG.md:7-42](), [docs-lab/reference/supported-tools.md:9-33]()

---

## OPSX Workflow System

The OPSX workflow engine organizes development tasks around action-oriented skills rather than strict state machines [README.md:143-151](). Workflows are governed by configurable profiles defined in `src/core/profiles.ts` [test/core/init.test.ts:10]():

- **Core Profile**: Lightweight entry path featuring essential actions like `openspec-explore`, `openspec-propose`, `openspec-apply-change`, and `openspec-archive-change` [README.md:143-151]().
- **Custom / Expanded Profile**: Comprehensive workflow set incorporating granular steps such as `openspec-new-change`, `openspec-continue-change`, `openspec-ff-change`, `openspec-verify-change`, `openspec-sync-specs`, and `openspec-bulk-archive-change` [src/core/config.ts:3-16]().

Sources: [README.md:143-151](), [src/core/config.ts:3-16](), [test/core/init.test.ts:10]()

---

## AI Tool Integration

OpenSpec integrates with 30+ AI coding assistants (such as Claude Code, Cursor, Codex, Continue, and Kiro) via a unified skill delivery architecture [CHANGELOG.md:7-14](), [docs-lab/reference/supported-tools.md:45-92]().

### Skills and Adapters

- **Universal Skills**: All workflows are written as markdown skill files under `.agents/skills/` [docs-lab/reference/supported-tools.md:9-25]().
- **Tool Linking**: Tools defined in `SKILL_LINKED_TOOL_IDS` receive symbolic links or copies inside their native `skills/` directory pointing back to `.agents/skills/` [src/core/config.ts:50-65](), [docs-lab/reference/supported-tools.md:9-25]().
- **Command Adapters**: The `CommandAdapterRegistry` manages tool-specific output formats and frontmatter rules for adapters located in `src/core/command-generation/adapters/` [test/core/command-generation/adapters.test.ts:3-45]().

Sources: [src/core/config.ts:50-65](), [docs-lab/reference/supported-tools.md:9-92](), [test/core/command-generation/adapters.test.ts:3-45]()

---

## Natural Language Space to Code Entities

### Diagram 1: Mapping AI Slash Commands and Skills to CLI Handlers

Title: "Mapping Workflow Invocations to Core Execution Code"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SkillPropose["/openspec-propose<br>User Skill Invocation"]
        SkillApply["/openspec-apply-change<br>Task Execution Skill"]
        SkillArchive["/openspec-archive-change<br>Archival Skill"]
    end

    subgraph "CodeEntitySpace"
        InitCmd["InitCommand<br>src/core/init.ts"]
        UpdateCmd["UpdateCommand<br>src/core/update.js"]
        Validator["ValidatorEngine<br>src/cli/index.ts"]
        ArchiveLogic["ArchiveExecution<br>src/cli/index.ts"]
    end

    SkillPropose --> InitCmd
    SkillApply --> UpdateCmd
    SkillArchive --> Validator
    Validator --> ArchiveLogic
```

Sources: [test/core/init.test.ts:63-75](), [test/core/update.test.ts:1-10](), [src/core/config.ts:3-16]()

### Diagram 2: Mapping AI Tools to Command Adapter Registry and Files

Title: "Mapping Tool Registrations to Command Adapters and Storage"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ToolsInput["AI Tools Array<br>claude, cursor, codex, kiro"]
    end

    subgraph "CodeEntitySpace"
        AIToolsRegistry["AI_TOOLS Registry<br>src/core/config.ts"]
        AdapterRegistry["CommandAdapterRegistry<br>src/core/command-generation/registry.ts"]
        SkillGen["Skill Generation Engine<br>src/core/shared/skill-generation.ts"]
        AgentSkillsDir[".agents/skills/<br>Shared Skill Storage"]
    end

    ToolsInput --> AIToolsRegistry
    AIToolsRegistry --> AdapterRegistry
    AdapterRegistry --> SkillGen
    SkillGen --> AgentSkillsDir
```

Sources: [src/core/config.ts:102-130](), [src/core/command-generation/registry.ts:1-20](), [test/core/command-generation/adapters.test.ts:41-45]()

---

This document summarizes the high-level architecture, core philosophy, data layout, workflow engine, and integration subsystems of OpenSpec.

Sources: [README.md:1-150](), [package.json:2-61](), [src/core/config.ts:1-130](), [CHANGELOG.md:3-14]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/draft-openspec-docs/SKILL.md](.agents/skills/draft-openspec-docs/SKILL.md)
- [.agents/skills/verify-openspec-docs/SKILL.md](.agents/skills/verify-openspec-docs/SKILL.md)
- [.agents/skills/write-openspec-docs/SKILL.md](.agents/skills/write-openspec-docs/SKILL.md)
- [.agents/skills/write-openspec-docs/full-process.md](.agents/skills/write-openspec-docs/full-process.md)
- [.agents/skills/write-openspec-docs/writing.md](.agents/skills/write-openspec-docs/writing.md)
- [docs-lab/Notes.md](docs-lab/Notes.md)
- [docs-lab/README.md](docs-lab/README.md)
- [docs-lab/customize/overview.md](docs-lab/customize/overview.md)
- [docs-lab/start/quickstart.md](docs-lab/start/quickstart.md)

</details>



This guide covers installing the OpenSpec CLI, initializing a project for the first time, understanding the generated directory structure, and executing your first workflow commands with an AI coding assistant.

For detailed installation options, Node requirements, tool detection, and profile selection, see [Installation and Setup](#2.1). For an end-to-end walkthrough of proposing, applying, and archiving a change, see [First Change Walkthrough](#2.2). For packaging and distributing the standalone binary, see [Standalone Binary Distribution](#2.3).

Sources: [docs/installation.md:1-20](), [docs-lab/start/quickstart.md:1-30]()

---

## Purpose and Scope

OpenSpec bridges natural language intent with concrete repository structures via a two-tier system: a terminal CLI (`openspec`) that manages project state and validation, and AI assistant skills/commands (`/opsx:*`) that drive workflow execution. This page provides a high-level overview of getting started, establishing core directory conventions and command flows before diving into specialized installation and quickstart guides.

Out of scope for this page: deep configuration reference, custom workflow schemas, and advanced multi-repo store management.

Sources: [docs/how-commands-work.md:1-44](), [docs/cli.md:1-21]()

---

## Initialization and Tool Integration Architecture

When you initialize OpenSpec in a project, the CLI detects your environment, configures project metadata, and generates tool-specific skill and command files so your AI coding assistant can recognize `/opsx:` workflows.

Diagram: Initialization and Tool Discovery Flow
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Init["openspec init"]
        NL_Tool["AI Tool Selection"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        InitCmd["InitCommand.execute() <br/> src/core/init.ts:1-6"]
        GetTools["getAvailableTools() <br/> src/core/init.ts:150-152"]
        Registry["CommandAdapterRegistry <br/> src/core/command-generation/index.ts:1-33"]
        WriteConfig["serializeConfig() <br/> src/core/config-prompts.ts:9-61"]
    end

    NL_Init --> InitCmd
    InitCmd --> GetTools
    GetTools --> NL_Tool
    NL_Tool --> Registry
    Registry --> WriteConfig
```
Sources: [src/core/init.ts:1-6](), [src/core/config-prompts.ts:9-61](), [src/core/command-generation/index.ts:1-33]()

---

## Core Directory Structure & Execution Loop

Once initialized, OpenSpec maintains a predictable directory layout under `openspec/` containing specs, changes, and configuration. Changes move through a structured loop from exploration and proposal to application and archiving.

Diagram: Change Execution and Lifecycle Flow
```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        SlashCmd["/opsx:propose command in AI chat"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CLI["Commander.js CLI parsing <br/> src/cli.ts:1-25"]
        Status["generateInstructions() <br/> src/core/instructions.ts:10-45"]
        FS["FileSystem operations <br/> src/core/files.ts:12-50"]
    end

    SlashCmd --> CLI
    CLI --> Status
    Status --> FS
```
Sources: [docs-lab/start/quickstart.md:17-29](), [src/cli.ts:1-25](), [src/core/instructions.ts:10-45]()

---

## Child Pages

- **[Installation and Setup](#2.1)** — Install via npm, Homebrew, or Nix; review Node.js version requirements; run `openspec init`; and handle tool detection and profile selection.
- **[First Change Walkthrough](#2.2)** — End-to-end quickstart covering proposal creation, artifact review, task implementation via `/opsx:apply`, and archiving with delta merging into main specs.
- **[Standalone Binary Distribution](#2.3)** — Document the standalone binary build and install pipeline, including `scripts/binary` modules, GitHub workflow actions, and the `openspec install-standalone` command.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/binaries.yml](.github/workflows/binaries.yml)
- [docs-lab/start/installation.md](docs-lab/start/installation.md)
- [docs/installation.md](docs/installation.md)
- [install.md](install.md)
- [scripts/binary/install.ps1](scripts/binary/install.ps1)
- [scripts/binary/install.sh](scripts/binary/install.sh)
- [src/core/init.ts](src/core/init.ts)
- [src/core/migration.ts](src/core/migration.ts)
- [src/core/profile-sync-drift.ts](src/core/profile-sync-drift.ts)
- [src/core/shared/index.ts](src/core/shared/index.ts)
- [src/core/shared/skill-content-equivalence.ts](src/core/shared/skill-content-equivalence.ts)
- [src/core/shared/tool-detection.ts](src/core/shared/tool-detection.ts)
- [src/core/update.ts](src/core/update.ts)
- [test/ci-docs-only.test.ts](test/ci-docs-only.test.ts)
- [test/core/migration.test.ts](test/core/migration.test.ts)
- [test/core/profile-sync-drift.test.ts](test/core/profile-sync-drift.test.ts)
- [test/core/update-dry-run.test.ts](test/core/update-dry-run.test.ts)

</details>



### Purpose and Scope
This document details the installation procedures, runtime environment requirements, and initialization mechanics for OpenSpec. It covers multiple installation pathways including standalone self-installing binaries, package managers (npm, Homebrew, Nix), Node.js version constraints, project initialization via `InitCommand` [src/core/init.ts:159-176](), automated AI coding assistant tool detection, and profile-based workflow selection.

---

## Installation Methods and Environment Requirements

OpenSpec can be installed via standalone native binaries that require no Node.js runtime, or through standard package managers for Node.js environments.

### Standalone Binary Installation
For users without Node.js or those preferring a zero-dependency executable, OpenSpec provides automated install scripts that fetch the platform-native binary from GitHub releases, verify its SHA256 checksum against `SHA256SUMS`, and install it to a user-local directory (`~/.local/bin` on Unix or `%LOCALAPPDATA%\Programs\openspec` on Windows) [docs/installation.md:19-20]().
* **macOS / Linux**: Executed via `scripts/binary/install.sh` [scripts/binary/install.sh:1-11]() using `curl` or `wget` [scripts/binary/install.sh:92-100]().
* **Windows (PowerShell)**: Executed via `scripts/binary/install.ps1` [scripts/binary/install.ps1:1-10]() using `Invoke-WebRequest` and `Get-FileHash` [scripts/binary/install.ps1:110-116]().
* **Alpine Linux**: Requires `apk add libstdc++ libgcc` prior to executing the binary due to musl linkage [docs/installation.md:27](), [scripts/binary/install.sh:170-172]().

### Package Managers and Node.js Version Requirements
When installing via package managers (npm, pnpm, bun, yarn, or Deno), OpenSpec requires Node.js 22.12.0 or higher [docs-lab/start/installation.md:50-90](). 
* **npm / pnpm / bun**: Global installation such as `npm install -g @fission-ai/openspec@latest` [docs-lab/start/installation.md:58-60]().
* **Homebrew**: Distributed via `homebrew-core` via `brew install openspec` [docs-lab/start/installation.md:66-70]().
* **Nix Flakes**: The repository includes `flake.nix` which builds the package derivation and bundles shell completions (`bash`, `fish`, `zsh`) [docs-lab/start/installation.md:97-118]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        N1["User Installs via Standalone Script"] --> N2["Download Platform Binary & SHA256SUMS"]
        N1 --> N3["User Installs via Package Manager"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        C1["scripts/binary/install.sh"] --> C3["Verify Checksum"]
        C2["scripts/binary/install.ps1"] --> C3
        C4["npm install -g @fission-ai/openspec"] --> C5["Node.js Runtime >=22.12.0"]
        C3 --> C6["Binary Placed on PATH"]
        C5 --> C6
    end

    N1 ==> C1
    N1 ==> C2
    N3 ==> C4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [docs/installation.md:7-30](), [scripts/binary/install.sh:45-162](), [scripts/binary/install.ps1:55-116](), [docs-lab/start/installation.md:50-90]()*

---

## Running `openspec init`

Project initialization is governed by the `InitCommand` class defined in `src/core/init.ts` [src/core/init.ts:159-176](). Running `openspec init` inside a target repository establishes the required directory layout, project configuration, and AI assistant skill integrations.

### Initialization Sequence and Data Flow
When executed, `InitCommand.execute(targetPath)` canonicalizes the path using `FileSystemUtils.canonicalizeExistingPath()` [src/core/init.ts:178-181](), validates workspace anchors, cleans up legacy artifacts if present [src/core/init.ts:37-46](), and writes the project configuration and directory hierarchy.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL1["Execute openspec init"] --> NL2["Detect Project Root & Workspace Tools"]
        NL2 --> NL3["Generate openspec/ Structure"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CE1["InitCommand.execute(targetPath)"] --> CE2["FileSystemUtils.canonicalizeExistingPath()"]
        CE2 --> CE3["ensureDirectoryAnchor()"]
        CE3 --> CE4["FileSystemUtils.writeFile() (config.yaml)"]
        CE4 --> CE5["installSharedSkills() / reconcileCommandFiles()"]
    end

    NL1 ==> CE1
    NL3 ==> CE4

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/core/init.ts:172-185](), [src/core/openspec-root.js:21-23]() (implied)*

### Generated Directory Structure
The initialization routine creates the standard workspace layout:
1. `openspec/` — Root workspace container for specifications and change proposals.
2. `openspec/specs/` — Canonical capability specifications (anchored with `.gitkeep`) [test/core/init.test.ts:67-80]().
3. `openspec/changes/` — Active work directory for proposed modifications.
4. `openspec/changes/archive/` — Historical archive for completed change records [test/core/init.test.ts:71-84]().
5. `openspec/config.yaml` — Project configuration file storing schema bindings, rules, and context definitions [test/core/init.test.ts:149-157]().

*Sources: [test/core/init.test.ts:61-157]()*

---

## Tool Detection and Profile Selection

OpenSpec inspects the workspace for supported AI coding assistants, configuring editor-specific skills and slash commands according to the active profile.

### Tool Detection Architecture
The tool detection subsystem (`src/core/shared/tool-detection.ts`) evaluates assistant presence using `getToolSkillStatus()` [src/core/shared/tool-detection.ts:152-177]() and `toolHasAnyConfiguredCommand()` [src/core/shared/tool-detection.ts:182-200](). Tools are registered with specific capabilities, skill directories, and shared skill integration modes via `usesSharedSkills()` [src/core/init.ts:73]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        TD1["Detect AI Tools in Environment"] --> TD2["Determine Profile & Workflows"]
        TD2 --> TD3["Install Shared Skills & Commands"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CE1["getToolSkillStatus()"] --> CE2["toolHasAnyConfiguredCommand()"]
        CE2 --> CE3["getProfileWorkflows()"]
        CE3 --> CE4["CommandAdapterRegistry"]
        CE4 --> CE5["installSharedSkills()"]
    end

    TD1 ==> CE1
    TD2 ==> CE3
    TD3 ==> CE5

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/core/shared/tool-detection.ts:152-200](), [src/core/init.ts:69-74](), [src/core/profile-sync-drift.ts:27-40]()*

### Profile Selection and Workflow Mapping
Profiles define the subset of workflows installed into AI assistant skill directories:
* **Core Profile (`core`)**: Installs foundational workflows (e.g., `explore`, `new`, `apply`, `update`, `archive`, `sync`, `propose`) [src/core/profiles.js:50-60]() (implied by `CORE_WORKFLOWS`).
* **Custom Profile (`custom`)**: Evaluates a tailored array of workflow IDs (mapped via `WORKFLOW_TO_SKILL_DIR`) [src/core/profile-sync-drift.ts:27-40]().

*Sources: [src/core/init.ts:69-70](), [src/core/profile-sync-drift.ts:27-40]()*

---

# Page: First Change Walkthrough

# First Change Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/draft-openspec-docs/SKILL.md](.agents/skills/draft-openspec-docs/SKILL.md)
- [.agents/skills/verify-openspec-docs/SKILL.md](.agents/skills/verify-openspec-docs/SKILL.md)
- [.agents/skills/write-openspec-docs/SKILL.md](.agents/skills/write-openspec-docs/SKILL.md)
- [.agents/skills/write-openspec-docs/full-process.md](.agents/skills/write-openspec-docs/full-process.md)
- [.agents/skills/write-openspec-docs/writing.md](.agents/skills/write-openspec-docs/writing.md)
- [docs-lab/Notes.md](docs-lab/Notes.md)
- [docs-lab/README.md](docs-lab/README.md)
- [docs-lab/customize/overview.md](docs-lab/customize/overview.md)
- [docs-lab/start/quickstart.md](docs-lab/start/quickstart.md)
- [docs/README.md](docs/README.md)
- [docs/examples.md](docs/examples.md)
- [docs/explore.md](docs/explore.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/migration-guide.md](docs/migration-guide.md)
- [docs/opsx.md](docs/opsx.md)
- [docs/overview.md](docs/overview.md)
- [docs/workflows.md](docs/workflows.md)
- [test/explore-docs-claims.test.ts](test/explore-docs-claims.test.ts)

</details>



## Purpose and Scope

This page provides a technical end-to-end walkthrough of executing your first change in OpenSpec using the OPSX action-based workflow system. It covers the complete lifecycle of a change—proposing, inspecting file states, implementing tasks via application, and archiving with semantic spec merging. It details the underlying artifacts, directory layouts, and state transitions that occur during each step.

Sources: [`docs/opsx.md:1-180`](), [`docs-lab/start/quickstart.md:1-165`](), [`docs/workflows.md:1-100`]()

---

## The Change Lifecycle Overview

OpenSpec models changes as discrete folders containing self-contained planning artifacts (`proposal.md`, delta specs, `design.md`, and `tasks.md`) rather than rigid sequential execution phases.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Idea["UserIdea"] --> ProposeCmd["/opsx:propose"]
        ProposeCmd --> ApplyCmd["/opsx:apply"]
        ApplyCmd --> ArchiveCmd["/opsx:archive"]
    end

    subgraph "CodeEntitySpace"
        ProposeCmd --> Scaffold["ScaffoldChangeDir<br/>openspec/changes/<change-name>/"]
        Scaffold --> GenArtifacts["GenerateArtifacts<br/>proposal.md, specs/, design.md, tasks.md"]
        ApplyCmd --> ParseTasks["ParseTaskCheckboxes<br/>tasks.md"]
        ParseTasks --> ExecTasks["ExecuteTaskImplementation"]
        ArchiveCmd --> ValidateDelta["ValidateDeltaSpecs"]
        ValidateDelta --> SemanticMerge["MergeDeltaIntoMainSpecs<br/>openspec/specs/"]
        SemanticMerge --> MoveArchive["MoveToArchive<br/>openspec/changes/archive/"]
    end
```
*Figure 1: Mapping natural language slash commands to OpenSpec code entity structures and file operations.*

Sources: [`docs/workflows.md:37-98`](), [`docs-lab/start/quickstart.md:21-28`]()

---

## Step 1: Proposing a Change

When an idea is ready for implementation, initiating a proposal invokes the scaffold engine to generate a change directory structure.

### Invocation and Scaffolding
Using the default core profile, invoking the propose workflow via your AI assistant or the CLI creates a dedicated directory under `openspec/changes/`:

```text
/opsx:propose add-rate-limiting
```

This operation constructs the following file hierarchy:
```text
openspec/changes/add-rate-limiting/
├── proposal.md
├── design.md
├── tasks.md
└── specs/
    └── rate-limiting/
        └── spec.md
```

### Artifact Roles
*   `proposal.md`: Captures the intent, scope, and technical approach of the change [docs-lab/start/quickstart.md:62-65]().
*   `specs/`: Contains delta specifications representing `ADDED`, `MODIFIED`, or `REMOVED` requirements relative to the main specs [docs/getting-started.md:85-87]().
*   `design.md`: Holds architecture and design decisions when structural changes are required [docs-lab/start/quickstart.md:64]().
*   `tasks.md`: Provides the granular implementation checklist containing markdown checkboxes [docs-lab/start/quickstart.md:65]().

Sources: [`docs-lab/start/quickstart.md:52-68`](), [`docs/getting-started.md:148-183`]()

---

## Step 2: Inspecting State and Artifacts

Before implementation begins, state can be inspected directly via the file system or configuration rules defined in `openspec/config.yaml`. 

### Configuration and Rule Binding
Project-level configurations can inject context and enforcement rules into planning artifacts:

```yaml
# openspec/config.yaml
schema: spec-driven
context: |
  Tech stack: TypeScript, Node.js
rules:
  tasks:
    - Break tasks into chunks of max 2 hours
```

When instructions are requested, OpenSpec combines project context, artifact rules, and built-in templates into a unified XML payload passed to the AI assistant [docs/opsx.md:76-125]().

Sources: [`docs/opsx.md:76-115`](), [`docs-lab/start/quickstart.md:5-15`]()

---

## Step 3: Implementing via Apply

The implementation phase translates planning documents into working code by executing tasks sequentially.

```text
/opsx:apply
```

### Task Execution Mechanics
1. The assistant parses `tasks.md` to locate the first unchecked task checkbox (`- [ ]`) [docs-lab/start/quickstart.md:91-95]().
2. Code modifications are written against the source tree.
3. Upon completion, the task checkbox is updated to checked (`- [x]`) in `tasks.md`.
4. If an interruption occurs, re-running `/opsx:apply` reads the current file state, skips completed checkboxes, and resumes execution at the next pending item [docs-lab/start/quickstart.md:92-93]().

Sources: [`docs-lab/start/quickstart.md:83-96`](), [`docs/workflows.md:75-80`]()

---

## Step 4: Archiving and Spec Synchronization

Once all tasks in `tasks.md` are checked, the change is finalized via the archive action.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        ArchiveCommand["/opsx:archive"]
    end

    subgraph "CodeEntitySpace"
        ArchiveCommand --> CheckTasks["VerifyAllTasksChecked<br/>tasks.md"]
        CheckTasks --> ParseDelta["ParseDeltaSpecs<br/>openspec/changes/change/specs/"]
        ParseDelta --> ApplyDelta["SemanticMerge<br/>ADDED / MODIFIED / REMOVED"]
        ApplyDelta --> UpdateMain["WriteToMainSpecs<br/>openspec/specs/"]
        UpdateMain --> MoveFolder["MoveToArchiveDir<br/>openspec/changes/archive/YYYY-MM-DD-change/"]
    end
```
*Figure 2: Bridging natural language archive commands to the file-system semantic merge engine and archive directory mover.*

### Delta Application Rules
During archiving, delta requirements are merged into the main specifications (`openspec/specs/`) according to their operation headers:
*   `ADDED`: Appended as new requirements to the corresponding capability spec [docs-lab/start/quickstart.md:123]().
*   `MODIFIED`: Replaces the existing version of the requirement [docs-lab/start/quickstart.md:123]().
*   `REMOVED`: Purged from the main specification.

Finally, the entire change directory is moved to `openspec/changes/archive/` with a date prefix (e.g., `openspec/changes/archive/2026-08-08-add-rate-limiting/`), preserving audit history while keeping the active changes directory clean [docs-lab/start/quickstart.md:134-147]().

Sources: [`docs-lab/start/quickstart.md:98-157`](), [`docs/getting-started.md:138-147`]()

---

# Page: Standalone Binary Distribution

# Standalone Binary Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-openspec/SKILL.md](.agents/skills/release-openspec/SKILL.md)
- [.github/workflows/binaries.yml](.github/workflows/binaries.yml)
- [docs-lab/start/installation.md](docs-lab/start/installation.md)
- [docs/installation.md](docs/installation.md)
- [install.md](install.md)
- [scripts/README.md](scripts/README.md)
- [scripts/binary/install.ps1](scripts/binary/install.ps1)
- [scripts/binary/install.sh](scripts/binary/install.sh)
- [test/binary-installer.test.ts](test/binary-installer.test.ts)
- [test/ci-docs-only.test.ts](test/ci-docs-only.test.ts)

</details>



## Purpose and Scope

This page documents OpenSpec's standalone binary build, packaging, verification, and installation pipeline. Standalone binaries allow users to execute OpenSpec without a local Node.js installation (except for Alpine Linux where `libstdc++` and `libgcc` are required) [docs/installation.md:5](). The architecture spans compilation scripts in `scripts/binary/`, the automated multi-platform cross-compilation GitHub workflow in `.github/workflows/binaries.yml]`, robust shell and PowerShell installers (`install.sh`, `install.ps1`), and comprehensive smoke/end-to-end test suites.

Sources: [.github/workflows/binaries.yml:1](), [docs/installation.md:1](), [scripts/README.md:74]()

---

## 1. Build Pipeline (`scripts/binary/`)

The standalone binary generation pipeline compiles the OpenSpec Node.js codebase into self-contained native executables for major platforms and architectures. 

The build infrastructure consists of several key components located in `scripts/binary/`:
- `build.mjs`: Compiles assets into `dist-bin/` using Bun [scripts/README.md:84]().
- `entry.mjs`: Serves as the binary entry point, embedding schemas, CLI routing, and upgrade/runtime advice [scripts/README.md:85]().
- `smoke.sh`: Performs a quick execution check against a compiled binary artifact [scripts/README.md:87]().
- `e2e.sh`: Runs the full CLI test suite against a standalone binary instead of the Node runtime [scripts/README.md:88]().

```mermaid
graph TD
    A["pnpm build"] --> B["bun scripts/binary/build.mjs"]
    B --> C["dist-bin/openspec-<asset>"]
    C --> D["scripts/binary/smoke.sh"]
    C --> E["scripts/binary/e2e.sh"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Standalone binary build and local verification pipeline flow.*

Sources: [.github/workflows/binaries.yml:78](), [scripts/README.md:74]()

---

## 2. CI/CD Pipeline (`binaries.yml`)

The GitHub Actions workflow defined in `.github/workflows/binaries.yml` handles cross-compilation, packaging, checksumming, and multi-platform matrix verification.

### Workflow Architecture
1. **Changes Detection**: A path filter (`changes` job) skips binary builds on pull requests that modify documentation only [.github/workflows/binaries.yml:33]().
2. **Build Job**: Runs on `ubuntu-latest` with Node.js 22.12.0 and Bun 1.4.3 [.github/workflows/binaries.yml:54](). It executes `pnpm run build` and `bun scripts/binary/build.mjs --all` [.github/workflows/binaries.yml:76](). It validates that `package.json` version matches the release tag [.github/workflows/binaries.yml:81](), archives binaries into `.tar.gz` (or `.zip` on Windows) alongside `LICENSE`, generates `SHA256SUMS`, and copies installers (`install.sh`, `install.ps1`) [.github/workflows/binaries.yml:95]().
3. **Verify Matrix**: A matrix job tests each built asset (`linux-x64`, `linux-arm64`, `linux-x64-musl`, `linux-arm64-musl`, `darwin-x64`, `darwin-arm64`, `windows-x64`, `windows-arm64`) on native runners or Docker containers (for Alpine musl builds) [.github/workflows/binaries.yml:120]().

```mermaid
graph TD
    A["pull_request / release / dispatch"] --> B["changes job: paths-filter"]
    B -->|Code Changes| C["build job: ubuntu-latest"]
    C -->|bun scripts/binary/build.mjs --all| D["dist-bin/ Archives & SHA256SUMS"]
    D --> E["verify job: matrix OS runners"]
    E --> F["scripts/binary/smoke.sh"]
    E --> G["PowerShell / cmd execution tests"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: GitHub Actions cross-compilation and verification workflow execution paths.*

Sources: [.github/workflows/binaries.yml:1]()

---

## 3. Installers (`install.sh` and `install.ps1`)

Users install standalone binaries via one-liner pipes into `sh` or `PowerShell`:
- macOS / Linux: `curl -fsSL https://openspec.dev/cli/install.sh | sh` [docs/installation.md:7]()
- Windows: `irm https://openspec.dev/cli/install.ps1 | iex` [docs/installation.md:13]()

### Key Implementation Mechanics
- **Source Validation**: Both installers parse and validate `OPENSPEC_RELEASES_URL` and `OPENSPEC_DOWNLOAD_URL` to ensure they use `https://` or loopback HTTP (`localhost` / `127.0.0.1` / `[::1]`) without userinfo injection vulnerabilities [scripts/binary/install.sh:19](), [scripts/binary/install.ps1:39]().
- **Release Feed Discovery**: When `OPENSPEC_VERSION=latest` (default), the script fetches the GitHub Atom feed (`releases.atom`) to discover stable semantic version tags, explicitly avoiding pre-releases or unverified tags [scripts/binary/install.sh:117](), [scripts/binary/install.ps1:70]().
- **Completeness Check**: It iterates through discovered tags to locate a complete release containing a valid `SHA256SUMS` file (preventing mid-upload races where GitHub marks a release latest before assets are fully attached) [scripts/binary/install.sh:117](), [scripts/binary/install.ps1:70]().
- **Cryptographic Verification**: Downloads the platform-specific archive or binary, computes its SHA-256 hash using `sha256sum`, `shasum`, or `Get-FileHash`, and compares it against `SHA256SUMS` [scripts/binary/install.sh:156](), [scripts/binary/install.ps1:115]().
- **Atomic Staging and Installation**: Stages files in a temporary directory inside the destination install folder (`~/.local/bin` by default on Unix, `%LOCALAPPDATA%\Programs\openspec` on Windows) before an atomic move/rename operation [scripts/binary/install.sh:84](), [scripts/binary/install.ps1:55]().

Sources: [docs/installation.md:1](), [scripts/binary/install.ps1:1](), [scripts/binary/install.sh:1]()

---

## 4. Verification and Testing Suite

Standalone binaries undergo rigorous testing to ensure runtime parity with the standard Node.js package distribution:
- **`smoke.sh`**: Validates basic execution and version reporting of compiled binaries across target operating systems [.github/workflows/binaries.yml:155]().
- **`e2e.sh`**: Executes the complete OpenSpec CLI test suite against the standalone binary executable rather than the Node wrapper [scripts/README.md:88]().
- **`test/binary-installer.test.ts`**: A Vitest integration test suite that mocks GitHub release feeds, incomplete uploads, tampered checksums, and bare vs. archived binary layouts to verify `install.sh` resilience [test/binary-installer.test.ts:10]().

Sources: [scripts/README.md:74](), [test/binary-installer.test.ts:10]()

---

## 5. Migration and Self-Installation

Users running global package manager installations (such as npm, pnpm, or bun) can transition to standalone binary management. The installation documentation and assistant prompts guide users through verifying existing paths, inspecting version updates via `openspec version --check`, and migrating between installation channels without conflicting global binaries on `PATH` [docs/installation.md:32]().

Sources: [docs/installation.md:32]()

---

# Page: OPSX Workflow System

# OPSX Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-contract.md](docs/agent-contract.md)
- [docs/cli.md](docs/cli.md)
- [docs/commands.md](docs/commands.md)
- [docs/how-commands-work.md](docs/how-commands-work.md)
- [docs/supported-tools.md](docs/supported-tools.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [openspec/specs/instruction-loader/spec.md](openspec/specs/instruction-loader/spec.md)
- [src/commands/workflow/status.ts](src/commands/workflow/status.ts)
- [src/core/artifact-graph/instruction-loader.ts](src/core/artifact-graph/instruction-loader.ts)
- [src/core/change-status-policy.ts](src/core/change-status-policy.ts)
- [src/core/templates/skill-templates.ts](src/core/templates/skill-templates.ts)
- [test/commands/status-all.test.ts](test/commands/status-all.test.ts)
- [test/commands/store-action-context.test.ts](test/commands/store-action-context.test.ts)
- [test/core/artifact-graph/instruction-loader.test.ts](test/core/artifact-graph/instruction-loader.test.ts)

</details>



## Purpose and Scope

The OPSX (OpenSpec eXperience) Workflow System is the core engine of OpenSpec, providing an action-based paradigm for spec-driven development. Unlike traditional phase-locked workflows, OPSX embraces a fluid model where AI agents interact with a dynamic artifact dependency graph, enabling incremental and flexible progress through creation, implementation, revision, and completion.

This page introduces the high-level architecture, philosophy, and workflow profiles of the OPSX system. Because this is a parent page, deep technical details are covered in the respective child pages. For detailed guidance, see:

- **[Workflow Overview](#3.1)** — High-level view of OPSX workflows, core vs expanded profiles, and how workflows map to AI slash commands and skills. For details, see [Workflow Overview](#3.1).
- **[/opsx:explore - Thinking Phase](#3.2)** — Document the explore workflow for pre-commitment investigation and when to use it. For details, see [/opsx:explore - Thinking Phase](#3.2).
- **[/opsx:new - Creating Changes](#3.3)** — Explain the new change workflow, change directory structure, `.openspec.yaml` metadata, and schema binding. For details, see [/opsx:new - Creating Changes](#3.3).
- **[/opsx:continue - Step-by-Step Mode](#3.4)** — Document the continue workflow for incremental artifact creation and dependency-driven progression. For details, see [/opsx:continue - Step-by-Step Mode](#3.4).
- **[/opsx:ff - Fast-Forward Mode](#3.5)** — Explain the fast-forward workflow that generates all planning artifacts at once. For details, see [/opsx:ff - Fast-Forward Mode](#3.5).
- **[/opsx:apply - Implementation](#3.6)** — Document the apply workflow for implementing tasks, fluid iteration, and task checking mechanics. For details, see [/opsx:apply - Implementation](#3.6).
- **[/opsx:verify - Validation Gate](#3.7)** — Explain the optional verify workflow as a validation checkpoint before archiving. For details, see [/opsx:verify - Validation Gate](#3.7).
- **[/opsx:sync - Spec Synchronization](#3.8)** — Document the sync workflow for applying delta specs to main specs without archiving. For details, see [/opsx:sync - Spec Synchronization](#3.8).
- **[/opsx:archive - Completing Changes](#3.9)** — Explain the archive workflow, validation gates, delta application order, semantic merging, and moving to `archive/`. For details, see [/opsx:archive - Completing Changes](#3.9).
- **[/opsx:bulk-archive - Batch Operations](#3.10)** — Document bulk-archive for archiving multiple completed changes at once. For details, see [/opsx:bulk-archive - Batch Operations](#3.10).
- **[/opsx:onboard - Learning Workflow](#3.11)** — Explain the onboard workflow as a guided walkthrough, interactive tutorials, and preflight checks. For details, see [/opsx:onboard - Learning Workflow](#3.11).
- **[/opsx:propose - One-Step Proposal](#3.12)** — Document the propose workflow as the quick path (core profile), creating change plus all planning artifacts in one action. For details, see [/opsx:propose - One-Step Proposal](#3.12).
- **[/opsx:update - Revising Artifacts](#3.13)** — Document the update-change workflow for applying requested edits to existing change artifacts, how it differs from continue/ff, and its skill template. For details, see [/opsx:update - Revising Artifacts](#3.13).
- **[Dynamic Instruction Generation](#3.14)** — Explain how instructions are assembled from templates + project context + artifact rules, the three-layer architecture, and real-time CLI state queries. For details, see [Dynamic Instruction Generation](#3.14).

Sources: [docs/commands.md:1-40](), [docs/supported-tools.md:1-30]()

---

## System Architecture

At the heart of OPSX lies the **Artifact Graph**, a dependency graph structure implemented in `src/core/artifact-graph/graph.ts` that models a change as a set of interrelated artifacts (proposal, specs, design, tasks) [src/core/artifact-graph/instruction-loader.ts:1-75](). AI coding assistants interact with OPSX through CLI commands like `openspec status` [src/commands/workflow/status.ts:1-50]() and `openspec instructions` managed via skill templates `src/core/templates/skill-templates.ts` [src/core/templates/skill-templates.ts:1-21]().

### Diagram: Natural Language Space to Code Entity Space (Execution)

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserChat["UserChatInterface"]
        SlashCommand["SlashCommandSlashOpsxPropose"]
    end

    subgraph "Code Entity Space"
        SkillReg["SkillTemplateRegistry src/core/templates/skill-templates.ts"]
        CmdExec["CommanderCli src/bin/openspec.js"]
        GraphEngine["ArtifactGraph src/core/artifact-graph/graph.ts"]
        InstructionLoader["InstructionLoader src/core/artifact-graph/instruction-loader.ts"]
        ConfigParser["ProjectConfig src/core/project-config.ts"]
    end

    UserChat --> SlashCommand
    SlashCommand --> SkillReg
    SkillReg --> CmdExec
    CmdExec --> GraphEngine
    GraphEngine --> InstructionLoader
    InstructionLoader --> ConfigParser
```

Sources: [src/core/templates/skill-templates.ts:1-21](), [src/core/artifact-graph/instruction-loader.ts:1-75]()

---

## Philosophy: Actions, Not Phases

OpenSpec's legacy workflow enforced rigid linear phases. OPSX replaces this with independent **actions** that can be invoked at any time. Dependencies act as enablers rather than strict barriers, allowing developers and AI agents to query readiness via `loadChangeContext()` and `formatChangeStatus()` [src/core/artifact-graph/instruction-loader.ts:1-188]().

### Diagram: Natural Language Space to Code Entity Space (Artifact States)

```mermaid
graph LR
    subgraph "Natural Language Space"
        BlockedState["BlockedStateInChat"]
        ReadyState["ReadyForNextArtifact"]
        DoneState["ArtifactCompletedOnDisk"]
    end

    subgraph "Code Entity Space"
        ArtifactSchema["ChangeSchema src/core/artifact-graph/graph.ts"]
        StateEvaluator["EvaluateArtifactState src/core/artifact-graph/state.ts"]
        FileSystemWriter["InstructionLoader src/core/artifact-graph/instruction-loader.ts"]
    end

    BlockedState --> ArtifactSchema
    ReadyState --> StateEvaluator
    DoneState --> FileSystemWriter
```

Sources: [src/core/artifact-graph/instruction-loader.ts:1-75](), [src/core/artifact-graph/state.ts:1-10]()

---

## Workflow Profiles and Slash Commands

OPSX organizes commands into profiles via configuration and project standards [docs/commands.md:1-40](). The **core profile** provides essential actions (`propose`, `explore`, `apply`, `update`, `sync`, `archive`), while the **expanded profile** includes incremental and batch commands (`new`, `continue`, `ff`, `verify`, `bulk-archive`, `onboard`) [docs/commands.md:15-38]().

For comprehensive details on each workflow, explore the child pages linked in the [Purpose and Scope](#purpose-and-scope) section above.

Sources: [docs/commands.md:1-40](), [docs/supported-tools.md:1-30]()

---

# Page: Workflow Overview

# Workflow Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/examples.md](docs/examples.md)
- [docs/explore.md](docs/explore.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/migration-guide.md](docs/migration-guide.md)
- [docs/opsx.md](docs/opsx.md)
- [docs/overview.md](docs/overview.md)
- [docs/workflows.md](docs/workflows.md)
- [src/core/templates/index.ts](src/core/templates/index.ts)
- [test/explore-docs-claims.test.ts](test/explore-docs-claims.test.ts)

</details>



This page provides a high-level technical view of the OPSX action-based workflow system, the core versus expanded profile management that controls active workflows, and the mechanisms mapping workflows to AI slash commands and agent skills. OpenSpec replaces legacy phase-locked workflows with a fluid, action-based architecture where dependencies act as enablers rather than strict gates [docs/opsx.md:5-10](), [docs/workflows.md:5-28]().

---

## Profile System

OpenSpec utilizes a **profile system** to determine which workflows and associated agent skills are initialized and active within a project [docs/faq.md:67-70](). This balances a streamlined developer experience for rapid iteration with granular control for advanced use cases.

| Profile | Workflows Included | Count | Use Case |
|---------|--------------------|-------|----------|
| `core`  | `propose`, `explore`, `apply`, `update`, `sync`, `archive` | 6 | **Default.** Streamlined "Quick Path" for rapid change delivery [docs/workflows.md:102-110](). |
| `custom`| User-defined subset of workflows | 1–12 | Full control for selecting specific artifact lifecycle workflows [docs/migration-guide.md:88-89](). |

The active profile is stored globally (`[src/core/global-config.ts:1-20]()`) and dictates which workflows are enabled. During initialization (`openspec init`) and project updates (`openspec update`), this profile generates the appropriate skills and slash commands for AI tool integration [docs/migration-guide.md:84-149]().

### Profile System Architecture Diagram

```mermaid
graph TB
  subgraph "GlobalConfigurationSpace"
    GlobalConfig["GlobalConfigObject"]
    Profile["profile: 'core' | 'custom'"]
    Workflows["workflows: string[]"]
    Delivery["delivery: 'both' | 'skills' | 'commands'"]
  end

  subgraph "ProfileResolutionSpace"
    CoreWorkflows["CORE_WORKFLOWS:<br/>propose, explore,<br/>apply, update, sync, archive"]
    AllWorkflows["ALL_WORKFLOWS:<br/>(12 workflows total)"]
  end

  subgraph "DriftDetectionSpace"
    DriftCheck["hasToolProfileOrDeliveryDrift()"]
    ConfigTools["getConfiguredToolsForProfileSync()"]
  end

  subgraph "ArtifactGenerationSpace"
    SkillGen["generateSkillContent()<br/>(creates SKILL.md)"]
    CommandGen["getCommandContents()<br/>(tool-specific formats)"]
  end

  GlobalConfig --> Profile
  GlobalConfig --> Workflows
  GlobalConfig --> Delivery

  Profile -->|== 'core'| CoreWorkflows
  Profile -->|== 'custom'| Workflows

  CoreWorkflows --> DriftCheck
  Workflows --> DriftCheck

  DriftCheck --> SkillGen
  DriftCheck --> CommandGen
```

Sources: `[src/core/global-config.ts:1-20]()`, `[src/core/profiles.ts:5-15]()`, `[src/core/profile-sync-drift.ts:47-50]`, `[src/core/shared/skill-generation.ts:33-38]()`

---

## Complete Workflow Catalog

OpenSpec provides 12 distinct workflows categorized by their function within the specification lifecycle. 

| Workflow | Slash Command | Category | Core | Purpose |
|---|---|---|---|---|
| `propose` | `/opsx:propose` | Creation | ✓ | One-step creation of a change proposal and planning artifacts `[src/core/templates/workflows/propose.ts:33-35]()`. |
| `explore` | `/opsx:explore` | Creation | ✓ | Pre-commitment investigation and thinking partner `[src/core/templates/workflows/explore.ts:76-79]()`. |
| `new` | `/opsx:new` | Creation | ✗ | Scaffold an empty change directory with metadata `[src/core/templates/workflows/new-change.ts:20-21]()`. |
| `continue` | `/opsx:continue` | Creation | ✗ | Step-by-step creation of a single planning artifact `[src/core/templates/workflows/continue-change.ts:37-40]()`. |
| `ff` | `/opsx:ff` | Creation | ✗ | Fast-forward generation of all missing planning artifacts `[src/core/templates/workflows/ff-change.ts:32-35]()`. |
| `apply` | `/opsx:apply` | Implementation | ✓ | Implement tasks listed in `tasks.md` with incremental updates. |
| `verify` | `/opsx:verify` | Validation | ✗ | Validation checkpoint comparing code to specs `[src/core/templates/workflows/verify-change.ts:20-21]()`. |
| `sync` | `/opsx:sync` | Lifecycle | ✓ | Apply delta specs to main specs without archiving `[src/core/templates/workflows/sync-specs.ts:20-21]()`. |
| `archive` | `/opsx:archive` | Lifecycle | ✓ | Finalize changes, merge deltas, and archive `[src/core/templates/workflows/archive-change.ts:20-21]()`. |
| `bulk-archive` | `/opsx:bulk-archive` | Lifecycle | ✗ | Batch archive multiple completed changes. |
| `onboard` | `/opsx:onboard` | Learning | ✗ | Interactive guided tutorials and walkthroughs. |
| `update` | `/opsx:update` | Revision | ✓ | Revise existing change artifacts to maintain coherence `[src/core/templates/workflows/update-change.ts:20-21]()`. |

Sources: `[src/core/init.ts:78-91]()`, `[src/core/profiles.ts:5-15]()`, `[src/core/templates/skill-templates.ts:9-21]()`, `[src/core/templates/workflows/new-change.ts:20-21]()`, `[src/core/templates/workflows/verify-change.ts:20-21]()`, `[src/core/templates/workflows/archive-change.ts:20-21]()`, `[src/core/templates/workflows/update-change.ts:20-21]()`

---

## Workflow-to-Command Mapping & Delivery Mechanisms

Workflows are exposed to AI coding assistants via two primary mechanisms managed through adapters and template engines:

1. **Agent Skills (`SKILL.md`):** Universal markdown skill files placed in tool-agnostic or editor-specific directories (`.agents/skills/openspec-*/SKILL.md`) [docs/migration-guide.md:50]().
2. **Slash Commands:** Tool-specific command prompt files (`.cursor/commands/opsx-*.md`, `.github/prompts/openspec-*.prompt.md`, etc.) [docs/migration-guide.md:45-49]().

### Data Flow: Natural Language to Code Entity Space

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserIntent["User Natural Language Input:<br/>'I want to add a feature'"]
    SlashCmd["AI Slash Command Invocation:<br/>'/opsx:propose'"]
  end

  subgraph "CodeEntitySpace"
    SkillTemplates["src/core/templates/skill-templates.ts:<br/>getOpsxProposeSkillTemplate()"]
    CommandTemplates["src/core/templates/skill-templates.ts:<br/>getOpsxProposeCommandTemplate()"]
    GenerateSkillContent["generateSkillContent()<br/>[src/core/shared/skill-generation.ts]"]
    GetCommandContents["getCommandContents()<br/>[src/core/shared/skill-generation.ts]"]
    ToolAdapter["ToolCommandAdapter.formatFile()<br/>[src/core/adapters/...]"]
  end

  subgraph "FileSystemSpace"
    SkillFile[".agents/skills/openspec-propose/SKILL.md"]
    CmdFile[".cursor/commands/opsx-propose.md"]
    PromptFile[".continue/prompts/opsx-propose.prompt"]
  end

  UserIntent --> SlashCmd
  SlashCmd --> SkillTemplates
  SlashCmd --> CommandTemplates
  SkillTemplates --> GenerateSkillContent
  CommandTemplates --> GetCommandContents
  GetCommandContents --> ToolAdapter
  GenerateSkillContent --> SkillFile
  ToolAdapter --> CmdFile
  ToolAdapter --> PromptFile
```

Sources: `[src/core/templates/skill-templates.ts:18-21]()`, `[src/core/shared/skill-generation.ts:33-39]()`

---

## Profile Configuration and Drift Detection

When profiles or delivery mechanisms are modified, OpenSpec detects configuration drift and synchronizes the generated files via `openspec update` [docs/migration-guide.md:142-149]().

### Profile Update Sequence

```mermaid
sequenceDiagram
  participant User
  participant CLI as "openspec config profile"
  participant Config as "GlobalConfig [src/core/global-config.ts]"
  participant Update as "openspec update [src/core/update.ts]"
  participant Drift as "profile-sync-drift.ts"

  User->>CLI: Select 'core' or 'custom' profile
  CLI->>Config: saveGlobalConfig()
  CLI->>User: "Config updated. Run 'openspec update' to sync."

  User->>Update: Run 'openspec update'
  Update->>Drift: getToolsNeedingProfileSync()
  Drift-->>Update: List tools with missing/extra files
  Update->>Update: Generate or remove files to match profile
  Update->>User: "Sync complete."
```

Sources: `[src/core/profile-sync-drift.ts:47-50]`, `[src/core/update.ts:143-162]`, `[src/core/global-config.ts:21-29]()`

---

## Summary Diagram: Natural Language to Core Workflow Components

This diagram maps user-driven workflow requests directly to the internal execution routines handling instructions and state queries.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    UserRequest["User Assistant Chat:<br/>'/opsx:apply' or 'Check my change status'"]
  end

  subgraph "CoreEngineSpace"
    LoadContext["loadChangeContext(projectRoot, changeName, schema)<br/>[src/core/artifact-graph/instruction-loader.ts]"]
    InstructionsGen["generateInstructions(context, artifactId, root, config)<br/>[src/core/artifact-graph/instruction-loader.ts]"]
    StatusFormat["formatChangeStatus(context, options)<br/>[src/core/artifact-graph/instruction-loader.ts]"]
  end

  subgraph "CLICommandHandlerSpace"
    StatusCmd["statusCommand(options)<br/>[src/commands/workflow/status.ts]"]
    InstructionsCmd["instructionsCommand(artifactId, options)<br/>[src/commands/workflow/instructions.ts]"]
  end

  UserRequest --> InstructionsCmd
  UserRequest --> StatusCmd

  InstructionsCmd --> LoadContext
  InstructionsCmd --> InstructionsGen

  StatusCmd --> LoadContext
  StatusCmd --> StatusFormat
```

Sources: `[src/commands/workflow/instructions.ts:113-182]()`, `[src/commands/workflow/status.ts:50-180]()`, `[src/core/artifact-graph/instruction-loader.ts:50-126]()`

---

## References

- Profile definitions: `[src/core/profiles.ts:5-15]()`
- Skill and command templates: `[src/core/templates/skill-templates.ts:1-21]()`
- Workflow command handlers: `[src/commands/workflow/instructions.ts:1-182]()`, `[src/commands/workflow/status.ts:1-180]()`
- Artifact graph context loading: `[src/core/artifact-graph/instruction-loader.ts:1-188]()`
- Profile sync and drift: `[src/core/profile-sync-drift.ts:1-50]()`

---

# Page: /opsx:explore - Thinking Phase

# /opsx:explore - Thinking Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/openspec-explore/SKILL.md](skills/openspec-explore/SKILL.md)
- [src/core/templates/workflows/explore.ts](src/core/templates/workflows/explore.ts)
- [test/core/templates/explore.test.ts](test/core/templates/explore.test.ts)
- [test/core/templates/skill-templates-parity.test.ts](test/core/templates/skill-templates-parity.test.ts)

</details>



## Purpose and Scope

This page documents the `/opsx:explore` workflow, an AI-assisted "thinking partner" mode dedicated to exploratory investigation, problem understanding, and early-stage clarifications within an OpenSpec project. It is explicitly for pre-commitment thinking—allowing the user and AI to analyze code, discuss design options, visualize architecture, and ask focused questions—while strictly prohibiting implementation or code writing.

Use this workflow to investigate ideas *before* any formal change proposal or implementation. For creating and managing changes after exploration, refer to [3.3. /opsx:new - Creating Changes]().

Sources:
[src/core/templates/workflows/explore.ts:1-40]()
[skills/openspec-explore/SKILL.md:1-15]()

---

## Overview

The `/opsx:explore` workflow operates as an **exploratory thinking stance** rather than a rigid linear sequence. It provides:

- **Curious and open-ended inquiry:** questions emerge naturally without a scripted interview [src/core/templates/workflows/explore.ts:12-16]().
- **Visual thinking:** extensive use of ASCII diagrams and sketches to visualize concepts [src/core/templates/workflows/explore.ts:37-37]().
- **Grounded investigation:** direct interaction with actual project files, commands, and configuration via the CLI [src/core/templates/workflows/explore.ts:16-17]().
- **Non-implementation guardrail:** no code or feature writes are performed; plans may be drafted in artifacts only after explicit user consent [src/core/templates/workflows/explore.ts:12-15]().

### Key Properties of `/opsx:explore`

| Property | Description |
| :--- | :--- |
| Exploration Type | Investigation, architecture analysis, clarifying requirements [src/core/templates/workflows/explore.ts:12-16]() |
| Artifact Creation | Allowed only with explicit scope confirmation; otherwise read-only [src/core/templates/workflows/explore.ts:14-15]() |
| Implementation Prohibited | Never writes application code or commits features [src/core/templates/workflows/explore.ts:14-14]() |
| Workflow Structure | Non-linear, no mandatory outputs, adaptive and conversational [src/core/templates/workflows/explore.ts:16-16]() |
| Store and Project Awareness | Automatically selects or respects OpenSpec project roots and standalone stores using CLI flags [src/core/templates/workflows/explore.ts:18-19]() |

Sources:
[src/core/templates/workflows/explore.ts:12-40]()
[skills/openspec-explore/SKILL.md:1-35]()

---

## Command Invocation and Context Initialization

When the user invokes `/opsx:explore`, the AI first queries project state via the CLI to ground itself:

```bash
openspec list --json
```

- This determines whether there is a valid OpenSpec root or selected store [skills/openspec-explore/SKILL.md:18-21]().
- If no root exists and the workflow was explicitly requested, the AI stops and offers setup options (e.g., `openspec init`, store setup) [skills/openspec-explore/SKILL.md:27-28]().
- If auto-selected without an explicit OpenSpec mention, it silently aborts and answers without OpenSpec context [skills/openspec-explore/SKILL.md:26-26]().

Commands such as `openspec status`, `openspec instructions`, and `openspec list` are appended with `--store <id>` when a store is selected [skills/openspec-explore/SKILL.md:18-19]().

Sources:
[skills/openspec-explore/SKILL.md:18-31]()
[src/core/templates/workflows/explore.ts:80-95]()

---

## Core Principles of the Thinking Phase

### The Thinking Stance

`/opsx:explore` is guided by core behavioral principles:

| Principle | Description |
| :--- | :--- |
| **Curious** | Ask questions that arise naturally from user input and codebase state [src/core/templates/workflows/explore.ts:35-35]() |
| **Open Threads** | Present multiple perspectives and options rather than funneling down a single path [src/core/templates/workflows/explore.ts:36-36]() |
| **Visual** | Use ASCII diagrams and structured visual aids to clarify complex ideas [src/core/templates/workflows/explore.ts:37-37]() |
| **Adaptive** | Follow and pivot based on new information, hidden complexity, or user feedback [src/core/templates/workflows/explore.ts:38-38]() |
| **Patient** | Avoid rushing; allow thinking and problem shaping to emerge organically [src/core/templates/workflows/explore.ts:39-39]() |
| **Grounded** | Investigate real code, tests, docs, and config rather than theorizing abstractly [src/core/templates/workflows/explore.ts:40-40]() |

Sources:
[src/core/templates/workflows/explore.ts:34-41]()

---

### Safeguard: No Code Implementation

A fundamental guardrail is that `/opsx:explore` **must never write code or implement features** [src/core/templates/workflows/explore.ts:14-14](). It can:

- Read and analyze files, configuration, tests, and source code [src/core/templates/workflows/explore.ts:14-14]().
- Generate architectural diagrams and visualizations [src/core/templates/workflows/explore.ts:37-37]().
- Propose drafts in OpenSpec change artifacts **only after explicit user consent** [src/core/templates/workflows/explore.ts:14-15]().
- Point the user to `/opsx:propose` to initiate implementation changes [src/core/templates/workflows/explore.ts:40-44]().

If a user requests direct code changes, the AI redirects them to a formal change workflow [src/core/templates/workflows/explore.ts:14-14]().

Sources:
[src/core/templates/workflows/explore.ts:12-18]()
[skills/openspec-explore/SKILL.md:14-15]()

---

## Technical Implementation and Architecture

The explore workflow is generated from core template definitions in the OpenSpec codebase. The central generator function `getExploreSkillTemplate()` produces the instruction set and metadata for the `openspec-explore` skill and command adapters [src/core/templates/workflows/explore.ts:76-76]().

### Natural Language to Code Entity Mapping

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_CMD["/opsx:explore (Slash Command)"]
    NL_SKILL["openspec-explore (Agent Skill)"]
  end

  subgraph "Code Entity Space"
    EXPLORE_TS["src/core/templates/workflows/explore.ts"]
    FUNC_EXPLORE["getExploreSkillTemplate()"]
    TEST_EXPLORE["test/core/templates/explore.test.ts"]
    PARITY_TEST["test/core/templates/skill-templates-parity.test.ts"]
  end

  NL_CMD -->|Compiled From| FUNC_EXPLORE
  NL_SKILL -->|Backed By| FUNC_EXPLORE
  FUNC_EXPLORE -->|Defined In| EXPLORE_TS
  EXPLORE_TS -->|Validated By| TEST_EXPLORE
  EXPLORE_TS -->|Hashed & Tested| PARITY_TEST
```

Sources:
[src/core/templates/workflows/explore.ts:76-120]()
[test/core/templates/explore.test.ts:1-35]()
[test/core/templates/skill-templates-parity.test.ts:12-35]()

---

### Project Context Loading (#696)

Explore mode explicitly loads declared OpenSpec project context including configuration files (`openspec/config.yaml` or `config.yml`), scoped artifact rules, and store references [test/core/templates/explore.test.ts:134-158]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    CLI_CONTEXT["openspec context --json"]
    CONFIG_PARSER["resolveConfigFilePath()"]
    CONFIG_YAML["openspec/config.yaml"]
    CONFIG_YML["openspec/config.yml"]
  end

  subgraph "Execution Flow"
    A["Invoke /opsx:explore"] --> B["Query CLI Context"]
    B -->|Resolves root.path| C["Locate Config File"]
    C -->|Try .yaml| CONFIG_YAML
    C -->|Fallback .yml| CONFIG_YML
    CONFIG_YAML -->|Load context & rules| D["Inject into Agent Workspace"]
    CONFIG_YML -->|Load context & rules| D
  end
```

Sources:
[src/core/templates/workflows/explore.ts:80-110]()
[test/core/templates/explore.test.ts:134-158]()

---

### Sequence of Interaction Data Flow

```mermaid
sequenceDiagram
  participant User
  participant AI as "openspec-explore Skill"
  participant CLI as "openspec CLI"

  User->>AI: "/opsx:explore 'Investigate caching layer'"
  AI->>CLI: "openspec list --json"
  CLI-->>AI: "{ root: { path: '/path/to/project' } }"
  AI->>CLI: "openspec context --json"
  CLI-->>AI: "Context & project stack details"
  AI->>User: "Analyzed codebase. Redis is used. Would you like a diagram?"
  User->>AI: "Yes, please."
  AI->>User: "[ASCII sequence/architecture diagram]"
  User->>AI: "Let's capture this into a change proposal."
  AI->>CLI: "openspec new change 'cache-optimization'"
  AI->>CLI: "openspec status --change 'cache-optimization' --json"
  AI-->>User: "Change scaffolded and proposal.md drafted."
```

Sources:
[src/core/templates/workflows/explore.ts:80-120]()
[skills/openspec-explore/SKILL.md:18-60]()

---

## When to Use `/opsx:explore`

| Use Case | Description |
| :--- | :--- |
| **Prior to complex changes** | Investigate existing architecture and problem spaces before committing to design [skills/openspec-explore/SKILL.md:3-4]() |
| **Clarifying requirements** | Ask focused questions based on real project configuration and context [skills/openspec-explore/SKILL.md:46-49]() |
| **Evaluating alternatives** | Brainstorm and compare options visually and textually with a thinking partner [skills/openspec-explore/SKILL.md:35-41]() |
| **Risk assessment** | Find gaps, test coverage issues, or architectural surprises early [skills/openspec-explore/SKILL.md:40-41]() |

Avoid using `/opsx:explore` for direct code generation, executing implementation tasks, or producing mandatory change artifacts without user consent [skills/openspec-explore/SKILL.md:14-14]().

Sources:
[skills/openspec-explore/SKILL.md:3-15]()

---

## Guardrails and User Interaction Patterns

### Confirmation Before Artifact Writes

Before performing any write-capable operation (such as creating or updating OpenSpec change artifacts), the AI must:
- Explicitly name all artifacts and files it plans to modify [skills/openspec-explore/SKILL.md:14-15]().
- Describe intended changes in detail [skills/openspec-explore/SKILL.md:14-15]().
- Ask a **direct yes/no confirmation** in a separate conversation turn [skills/openspec-explore/SKILL.md:14-15]().
- Never proceed without explicit user approval [skills/openspec-explore/SKILL.md:14-15]().

Sources:
[skills/openspec-explore/SKILL.md:14-15]()
[src/core/templates/workflows/explore.ts:14-16]()

---

# Summary

`/opsx:explore` is an essential OpenSpec workflow for pre-commitment thinking, investigation, and requirement clarification. By decoupling exploration from code implementation and enforcing strict read-only boundaries until explicit capture consent is granted, it empowers developers and AI assistants to investigate safely and cleanly transition insights into formal change proposals.

Sources:
[src/core/templates/workflows/explore.ts:1-120]()
[skills/openspec-explore/SKILL.md:1-74]()
[test/core/templates/explore.test.ts:1-159]()

---

# Page: /opsx:new - Creating Changes

# /opsx:new - Creating Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/configuration/change-metadata.md](docs-lab/reference/configuration/change-metadata.md)
- [docs/concepts.md](docs/concepts.md)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/commands/workflow/new-change.ts](src/commands/workflow/new-change.ts)
- [src/commands/workflow/templates.ts](src/commands/workflow/templates.ts)
- [src/core/artifact-graph/index.ts](src/core/artifact-graph/index.ts)
- [src/core/artifact-graph/resolver.ts](src/core/artifact-graph/resolver.ts)
- [src/core/artifact-graph/types.ts](src/core/artifact-graph/types.ts)
- [src/core/completions/completion-provider.ts](src/core/completions/completion-provider.ts)
- [src/utils/change-metadata.ts](src/utils/change-metadata.ts)
- [src/utils/change-utils.ts](src/utils/change-utils.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [test/cli-e2e/startup-modules.test.ts](test/cli-e2e/startup-modules.test.ts)
- [test/commands/schema-fork-fidelity.test.ts](test/commands/schema-fork-fidelity.test.ts)
- [test/commands/schema.test.ts](test/commands/schema.test.ts)
- [test/core/artifact-graph/resolver.test.ts](test/core/artifact-graph/resolver.test.ts)
- [test/core/cli-is-json-run.test.ts](test/core/cli-is-json-run.test.ts)
- [test/core/completions/generators/zsh-generator.test.ts](test/core/completions/generators/zsh-generator.test.ts)
- [test/core/validation.unknown-metadata-keys.test.ts](test/core/validation.unknown-metadata-keys.test.ts)
- [test/utils/change-metadata.test.ts](test/utils/change-metadata.test.ts)
- [test/utils/change-utils.test.ts](test/utils/change-utils.test.ts)

</details>



## Purpose and Scope

This document details the `/opsx:new` command, which initializes a new OpenSpec change by creating a dedicated change directory under `openspec/changes/`, writing a `.openspec.yaml` metadata file that records schema binding and local creation date, and loading the initial artifact status. This command serves as the primary entry point for starting new feature work or modifications using the OPSX workflow.

This page explains the internal implementation, data flows, the change directory structure, the `.openspec.yaml` metadata format, extension keys, and schema binding resolution.

---

## Command Overview and Execution Flow

The `/opsx:new` command executes a stepwise initialization procedure across the core utilities:

1. **Validate the change name** using `validateChangeName()` to enforce kebab-case naming rules [src/utils/change-utils.ts:67-107]().
2. **Resolve the workflow schema** via `createChange()` by checking explicit options, project configuration, or falling back to defaults [src/utils/change-utils.ts:131-161]().
3. **Create the change directory** at `openspec/changes/<change-name>/` and scaffold required root elements via `FileSystemUtils` [src/utils/change-utils.ts:163-191]().
4. **Write the `.openspec.yaml` metadata file**, recording the schema and local creation timestamp (`YYYY-MM-DD` via `formatLocalDate()`) using `writeChangeMetadata()` [src/utils/change-metadata.ts:145-176](), [src/utils/date.ts:7-13]().
5. **Load the artifact graph state** using `loadChangeContext()` to build the artifact dependency graph and detect completion status [src/core/artifact-graph/instruction-loader.ts:215-250]().

```mermaid
graph TB
    Start["User invokes /opsx:new <name>"]
    ValidateName["validateChangeName(name)\n[src/utils/change-utils.ts:67-107]"]
    CheckExists["Check if directory exists:\nopenspec/changes/<name>/"]
    ResolveSchema["Resolve schema:\noptions.schema → project config → default"]
    ValidateSchema["validateSchemaName(schemaName, projectRoot)\n[src/utils/change-metadata.ts:119-130]"]
    CreateDir["createChange(projectRoot, name, options)\n[src/utils/change-utils.ts:131-191]"]
    WriteMetadata["writeChangeMetadata(changeDir, metadata)\n[src/utils/change-metadata.ts:145-176]"]
    LoadContext["loadChangeContext(projectRoot, name)\n[src/core/artifact-graph/instruction-loader.ts:215-250]"]
    Complete["Display status & first instructions"]

    Error1["Throw Error: Invalid change name"]
    Error2["Throw Error: Change already exists"]
    Error3["Throw Error: Unknown schema"]

    Start --> ValidateName
    ValidateName -->|Invalid| Error1
    ValidateName -->|Valid| CheckExists
    CheckExists -->|Exists| Error2
    CheckExists -->|Not exists| ResolveSchema
    ResolveSchema --> ValidateSchema
    ValidateSchema -->|Unknown| Error3
    ValidateSchema -->|Valid| CreateDir
    CreateDir --> WriteMetadata
    WriteMetadata --> LoadContext
    LoadContext --> Complete
```

Sources: [src/utils/change-utils.ts:67-191](), [src/utils/change-metadata.ts:119-176](), [src/utils/date.ts:7-13](), [src/core/artifact-graph/instruction-loader.ts:215-250]()

---

## Change Name Validation

Valid change names must adhere to strict **kebab-case** conventions enforced by `validateChangeName()` [src/utils/change-utils.ts:67-107]():

| Rule | Description | Valid Example | Invalid Example |
| :--- | :--- | :--- | :--- |
| **Lowercase only** | Only `[a-z0-9-]` characters allowed | `add-auth` | `Add-Auth` |
| **No spaces** | Hyphens must replace spaces | `fix-bug` | `fix bug` |
| **No underscores** | Underscores are prohibited | `refactor-db` | `refactor_db` |
| **No leading/trailing hyphens** | Cannot start or end with `-` | `update-api` | `-update-api-` |
| **No consecutive hyphens** | Single hyphens only | `add-new-feature` | `add--feature` |
| **Leading digits allowed** | Numeric prefixes allowed for priority | `100-add-feature` | N/A |
| **Length boundary** | Bounded at 200 characters max | `short-name` | 201+ characters |

### Validation Flow

```mermaid
graph LR
    Input["validateChangeName(name)"]
    Empty["!name"]
    Length["name.length > 200"]
    IsKebab["isKebabId(name)\n[src/core/id.ts]"]
    Valid["Return {valid: true}"]
    Error["Return {valid: false, error}"]

    Input --> Empty
    Empty -->|Yes| Error
    Empty -->|No| Length
    Length -->|Yes| Error
    Length -->|No| IsKebab
    IsKebab -->|False| Error
    IsKebab -->|True| Valid
```

Sources: [src/utils/change-utils.ts:67-107](), [test/utils/change-utils.test.ts:7-137]()

---

## Schema Binding and Resolution

Every change binds to a workflow schema that dictates its artifact structure. Schema resolution follows a strict fallback hierarchy managed within `createChange()` [src/utils/change-utils.ts:131-161]():

1. **CLI Flag / Options:** Explicitly passed options (`options.schema`).
2. **Project Configuration:** The `schema` setting defined in `openspec/config.yaml` [src/core/project-config.js]().
3. **Default Schema:** The hardcoded fallback `'spec-driven'` [src/utils/change-utils.ts:11]().

```mermaid
graph TD
    Start["Determine Schema"]
    Opt{"options.schema provided?"}
    Config{"readProjectConfig()\nhas schema?"}
    Default["Use DEFAULT_SCHEMA\n'spec-driven'"]
    Validate["validateSchemaName(schemaName)\n[src/utils/change-metadata.ts:119-130]"]
    Success["Resolved Schema Name"]

    Start --> Opt
    Opt -->|Yes| Validate
    Opt -->|No| Config
    Config -->|Yes| Validate
    Config -->|No| Default
    Default --> Validate
    Validate --> Success
```

Sources: [src/utils/change-utils.ts:11-161](), [src/utils/change-metadata.ts:119-130]()

---

## Change Directory Structure and Scaffolding

When `createChange()` executes, it constructs the target directory and ensures repository health by initializing missing root structures (`openspec/specs/`, `openspec/changes/archive/`) [src/utils/change-utils.ts:131-191]().

```text
project-root/
└── openspec/
    ├── config.yaml            # Project configuration
    ├── specs/                 # Global specifications directory
    └── changes/
        ├── archive/           # Archived completed changes
        └── <change-name>/     # New change directory
            └── .openspec.yaml # Change metadata file
```

The change directory initially contains only `.openspec.yaml`. Planning artifacts (`proposal.md`, `design.md`, `tasks.md`, and spec deltas) are generated subsequently through iterative commands.

Sources: [src/utils/change-utils.ts:131-191]()

---

## `.openspec.yaml` Metadata Format

Each change maintains metadata in `openspec/changes/<change-name>/.openspec.yaml` [docs-lab/reference/configuration/change-metadata.md:5-8]().

### Supported Fields

| Key | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `schema` | string | **Yes** | Workflow schema assigned to this change |
| `created` | string (`YYYY-MM-DD`) | No | Local calendar date of creation via `formatLocalDate()` [src/utils/date.ts:7-13]() |
| `goal` | string | No | Intent summary for the change |
| `affected_areas` | string[] | No | Target domains or modules |
| `initiative` | `{store, id}` | No | Portable initiative link |
| `skip_specs` | boolean | No | Declares that the change introduces zero spec deltas |
| `retire_capabilities` | boolean | No | Authorizes capability retirement during archiving |

### Extension Keys (`x-*`)
Top-level keys starting with a lowercase `x-` and followed by non-whitespace characters (e.g., `x-tracker`, `x-jiraKey`) are reserved as team or tool extensions [src/utils/change-metadata.ts:18-30](). OpenSpec ignores these keys during validation without issuing unknown-key warnings [src/utils/change-metadata.ts:38-46]().

### Example Metadata

```yaml
schema: spec-driven
created: 2026-08-14
goal: Add magic-link login to the API
affected_areas:
  - auth
  - api
x-tracker: SB-5497
```

Sources: [src/utils/change-metadata.ts:18-176](), [docs-lab/reference/configuration/change-metadata.md:1-62](), [src/utils/date.ts:7-13]()

---

## Integration with Artifact Graph System

Following metadata creation, `loadChangeContext()` initializes the artifact dependency graph to evaluate existing and pending artifacts [src/core/artifact-graph/instruction-loader.ts:215-250]().

```mermaid
graph TB
    Init["createChange() & writeChangeMetadata()"]
    LoadContext["loadChangeContext(projectRoot, changeName)\n[src/core/artifact-graph/instruction-loader.ts:215-250]"]
    ResolveMeta["resolveSchemaForChange()\nReads .openspec.yaml"]
    LoadSchema["resolveSchema(schemaName)\nLoads schema artifacts"]
    BuildGraph["ArtifactGraph.fromSchema(schema)"]
    Detect["detectCompletedArtifacts(changeDir)"]
    ReturnCtx["Returns ChangeContext object"]

    Init --> LoadContext
    LoadContext --> ResolveMeta
    ResolveMeta --> LoadSchema
    LoadSchema --> BuildGraph
    BuildGraph --> Detect
    Detect --> ReturnCtx
```

Sources: [src/core/artifact-graph/instruction-loader.ts:41-64](), [src/core/artifact-graph/instruction-loader.ts:215-250]()

---

## Summary

The `/opsx:new` workflow establishes a clean, validated change environment by combining strict kebab-case name checking (`validateChangeName`), hierarchical schema resolution (`createChange`), local date tracking (`formatLocalDate`), robust metadata storage (`.openspec.yaml`), and graph-based artifact tracking (`loadChangeContext`).

Sources: [src/utils/change-utils.ts:67-191](), [src/utils/change-metadata.ts:119-176](), [src/utils/date.ts:7-13](), [src/core/artifact-graph/instruction-loader.ts:215-250]()

---

# Page: /opsx:continue - Step-by-Step Mode

# /opsx:continue - Step-by-Step Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/openspec-continue-change/SKILL.md](skills/openspec-continue-change/SKILL.md)
- [skills/openspec-ff-change/SKILL.md](skills/openspec-ff-change/SKILL.md)
- [skills/openspec-propose/SKILL.md](skills/openspec-propose/SKILL.md)
- [src/core/templates/workflows/continue-change.ts](src/core/templates/workflows/continue-change.ts)
- [src/core/templates/workflows/ff-change.ts](src/core/templates/workflows/ff-change.ts)
- [src/core/templates/workflows/propose.ts](src/core/templates/workflows/propose.ts)
- [test/core/templates/propose.test.ts](test/core/templates/propose.test.ts)

</details>



This page documents the `/opsx:continue` command workflow, designed for incremental artifact creation within the OPSX planning phase. It enables creating exactly one artifact per invocation, allowing detailed human review and contextual adaptation before proceeding further. This workflow contrasts with `/opsx:ff` (Fast-Forward mode), which creates all planning artifacts at once, and `/opsx:new` that only scaffolds the change directory without producing any artifacts.

For foundational concepts on artifact dependencies and graph computation, see the Artifact Graph System documentation (page 4.8). For detailed instruction assembly mechanisms, consult Dynamic Instruction Generation (page 3.13).

---

## Overview

`/opsx:continue` belongs to the **expanded set of OPSX workflow commands**. It is not included in the default `core` profile. To enable this workflow, you must explicitly configure your environment by running:

```bash
openspec config profile
```

selecting the `continue` profile, and then refreshing with:

```bash
openspec update
```

| Property       | Value                                                 |
|----------------|-------------------------------------------------------|
| Command        | `/opsx:continue [change-name]`                        |
| Profile        | Expanded / custom workflow selection only             |
| Skill Name     | `openspec-continue-change`                            |
| Precedes       | `/opsx:apply`                                         |
| Typically follows | `/opsx:new`                                         |
| Skill Template | `src/core/templates/workflows/continue-change.ts`    |

Sources: [skills/openspec-continue-change/SKILL.md:2-3](), [src/core/templates/workflows/continue-change.ts:37-41]()

---

## What It Does

When invoked, the `/opsx:continue` workflow performs the following sequence:

1. **Change Resolution**: Determines which change to operate on, either from the provided argument or inferred from the conversation context. If ambiguous, prompts the user with a selection list generated from `openspec list --json` [skills/openspec-continue-change/SKILL.md:27-36]().
2. **Status Fetching**: Runs `openspec status --change <name> --json` to obtain the current artifact completion states (`done`, `skipped`, `ready`, `blocked`) for the target change [skills/openspec-continue-change/SKILL.md:47-55]().
3. **Partial Artifact Validation**: Before selecting new artifacts, checks for interrupted or partially written glob-based outputs (e.g., `specs/**/*.md`) to ensure all expected capability spec files are fully written [src/core/templates/workflows/continue-change.ts:32-35]().
4. **Determining Next Artifact**: Selects the first artifact marked `ready` in the dependency order to be created next [skills/openspec-continue-change/SKILL.md:76-77]().
5. **Instruction Request**: Runs `openspec instructions <artifact-id> --change <name> --json` to retrieve rich instructions, templates, context, and rules needed to create the artifact [skills/openspec-continue-change/SKILL.md:78-87]().
6. **Artifact Creation**: Generates the artifact file on disk at the resolved output path and updates the change status accordingly [skills/openspec-continue-change/SKILL.md:107-112]().

Only one artifact is created per command run. The user then reviews, edits if needed, and invokes `/opsx:continue` again to advance the workflow step-by-step.

Sources: [skills/openspec-continue-change/SKILL.md:27-112](), [src/core/templates/workflows/continue-change.ts:32-36]()

---

## Artifact Status Model

Artifacts have their status tracked in the dependency graph as follows:

| Status    | Meaning                                                            |
|-----------|--------------------------------------------------------------------|
| `done`    | Artifact’s output files exist on disk and considered complete.     |
| `skipped` | Declared skipped (e.g., via `skip_specs: true` in `.openspec.yaml`); no files required or created.   |
| `ready`   | All dependencies are satisfied (`done` or `skipped`); artifact is eligible for creation. |
| `blocked` | One or more dependencies are incomplete; artifact cannot be created yet. |

These statuses are computed by the CLI via `formatChangeStatus()` and exposed through `openspec status --json`. The completion detection checks the filesystem for matching artifact outputs (including directory globs) [skills/openspec-continue-change/SKILL.md:51-55]().

Sources: [skills/openspec-continue-change/SKILL.md:51-55]()

---

## Dependency Graph (spec-driven Schema)

The default `spec-driven` schema prescribes the following artifact dependency order, which `/opsx:continue` respects to determine which artifact is ready at each stage.

Diagram: Artifact Dependency Graph Mapping bridging Natural Language Space to Code Entity Space
```mermaid
graph TD
  proposal["[proposal]\n(proposal.md)"]
  specs["[specs]\n(specs/**/*.md)"]
  design["[design]\n(design.md)"]
  tasks["[tasks]\n(tasks.md)"]

  proposal --> specs
  proposal --> design
  specs --> tasks
  design --> tasks
```
Sources: [skills/openspec-continue-change/SKILL.md:76-80]()

---

## Step-by-Step Example

Consider a freshly scaffolded new change `add-dark-mode` created by `/opsx:new`:

**Step 1: No artifacts exist yet**

```text
You: /opsx:continue

AI:  Change: add-dark-mode
     Schema: spec-driven
     Progress: 0/4 artifacts complete

     [ ] proposal   (ready)
     [-] specs      (blocked - needs: proposal)
     [-] design     (blocked - needs: proposal)
     [-] tasks      (blocked - needs: specs, design)

     Creating proposal...
     ✓ Created openspec/changes/add-dark-mode/proposal.md
```

**Step 2: Proposal exists, specs and design are both ready**

```text
You: /opsx:continue

AI:  Change: add-dark-mode
     Progress: 1/4 artifacts complete

     [x] proposal
     [ ] specs      (ready)
     [ ] design     (ready)
     [-] tasks      (blocked - needs: specs, design)

     Creating specs...
     ✓ Created openspec/changes/add-dark-mode/specs/ui-spec.md
```

Sources: [skills/openspec-continue-change/SKILL.md:67-112]()

---

## Internal Execution Flow

Below sequence diagram bridges the Natural Language Space (AI Agent execution via `openspec-continue-change`) to the Code Entity Space (`instruction-loader.ts` and workflow handlers).

Diagram: Continue Workflow Execution Sequence
```mermaid
sequenceDiagram
  participant agent as "openspec-continue-change (Skill)"
  participant status_cmd as "status Command Handler"
  participant loader as "instruction-loader.ts"
  participant instr_cmd as "instructions Command Handler"

  agent ->> status_cmd: "openspec status --change <name> --json"
  status_cmd ->> loader: "loadChangeContext()"
  loader -->> status_cmd: "ChangeContext"
  status_cmd ->> loader: "formatChangeStatus()"
  loader -->> status_cmd: "ChangeStatus (JSON)"
  status_cmd -->> agent: "JSON Status"

  Note over agent: "Identify first 'ready' artifact"

  agent ->> instr_cmd: "openspec instructions <id> --change <name> --json"
  instr_cmd ->> loader: "generateInstructions()"
  loader -->> instr_cmd: "ArtifactInstructions"
  instr_cmd -->> agent: "JSON Instructions"

  Note over agent: "Read dependencies + Apply context/rules + Write file"
```

Sources: [skills/openspec-continue-change/SKILL.md:48-106]()

---

## Instruction Assembly

The `instructions` command produces detailed guidance for creating an artifact, combining multiple inputs:

| Field               | Source                     | Purpose                                       |
|---------------------|----------------------------|-----------------------------------------------|
| `context`           | ProjectConfig              | Provides global project background and constraints for AI generation [skills/openspec-continue-change/SKILL.md:100-100]() |
| `rules`             | ProjectConfig              | Per-artifact validation and style rules [skills/openspec-continue-change/SKILL.md:101-101]()          |
| `template`          | Template Loader            | Markdown structure template for artifact file [skills/openspec-continue-change/SKILL.md:102-102]()  |
| `dependencies`      | ArtifactGraph              | Information about existing dependent artifacts and their completion states [skills/openspec-continue-change/SKILL.md:105-105]() |
| `resolvedOutputPath`| Output resolution logic    | Exact file path or glob pattern where the artifact should be created [skills/openspec-continue-change/SKILL.md:104-104]() |
| `skipped` / `warning` | ChangeMetadata            | Explicit indication if the artifact is skipped [skills/openspec-continue-change/SKILL.md:106-106]() |

Sources: [skills/openspec-continue-change/SKILL.md:99-106]()

---

## Code Entity Map for `/opsx:continue`

Diagram: Continue Workflow Code Entity Association
```mermaid
graph TB
  subgraph CLI["CLI Command Handlers"]
    status_h["src/commands/workflow/status.ts"]
    instr_h["src/core/artifact-graph/instruction-loader.ts"]
  end

  subgraph GraphEngine["src/core/artifact-graph/"]
    loadCtx["instruction-loader.ts:loadChangeContext()"]
    genInstr["instruction-loader.ts:generateInstructions()"]
    fmtStatus["instruction-loader.ts:formatChangeStatus()"]
  end

  subgraph WorkflowLogic["skills/"]
    continueSkill["skills/openspec-continue-change/SKILL.md"]
    continueTemplate["src/core/templates/workflows/continue-change.ts"]
  end

  status_h --> loadCtx
  status_h --> fmtStatus
  instr_h --> loadCtx
  instr_h --> genInstr
  continueSkill -- "orchestrates" --> status_h
  continueSkill -- "orchestrates" --> instr_h
  continueTemplate -- "generates" --> continueSkill
```

Sources: [skills/openspec-continue-change/SKILL.md:1-12]() , [src/core/templates/workflows/continue-change.ts:37-45]()

---

## Relationship to Other OPSX Commands

| Command           | Creates artifacts? | How many per invocation | Requires review between steps?                |
|-------------------|-------------------|------------------------|-----------------------------------------------|
| `/opsx:new`       | No (scaffold only) | 0                      | —                                             |
| `/opsx:continue`  | Yes               | One                    | Yes (step-by-step review)                      |
| `/opsx:ff`        | Yes               | All planning artifacts  | No (one-shot for entire plan)                   |
| `/opsx:propose`   | Yes               | All planning artifacts  | No (quick proposal with all at once)            |

Choose `/opsx:continue` when:
- You want incremental control and the ability to review/edit each artifact before the next is generated, catching design issues early.
- Working on complex changes where earlier artifacts shape subsequent ones.
- Prefer a cautious, stepwise planning approach over fast-forwarding all outputs.

Sources: [skills/openspec-continue-change/SKILL.md:1-12]()

---

# End of /opsx:continue Documentation

---

# Page: /opsx:ff - Fast-Forward Mode

# /opsx:ff - Fast-Forward Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/openspec-continue-change/SKILL.md](skills/openspec-continue-change/SKILL.md)
- [skills/openspec-ff-change/SKILL.md](skills/openspec-ff-change/SKILL.md)
- [skills/openspec-propose/SKILL.md](skills/openspec-propose/SKILL.md)
- [src/core/templates/workflows/continue-change.ts](src/core/templates/workflows/continue-change.ts)
- [src/core/templates/workflows/ff-change.ts](src/core/templates/workflows/ff-change.ts)
- [src/core/templates/workflows/propose.ts](src/core/templates/workflows/propose.ts)
- [test/core/templates/propose.test.ts](test/core/templates/propose.test.ts)

</details>



## Purpose and Scope

The `/opsx:ff` command (Fast-Forward Mode) automates the creation of all planning artifacts for an OpenSpec change in one continuous execution loop [src/core/templates/workflows/ff-change.ts:36-36](), [skills/openspec-ff-change/SKILL.md:12-12](). Unlike the incremental, stepwise artifact creation workflows in `/opsx:continue`, the fast-forward workflow traverses the artifact dependency graph and generates every required planning document until the change reaches a state of readiness for implementation [src/core/templates/workflows/ff-change.ts:100-104](), [skills/openspec-ff-change/SKILL.md:100-104]().

This mode is designed for users and AI agents who need to rapidly produce a complete suite of planning artifacts (such as proposals, capability deltas, designs, and task lists) without manual conversational prompts for each individual artifact [src/core/templates/workflows/ff-change.ts:36-36](), [skills/openspec-ff-change/SKILL.md:12-12]().

**Core Capabilities:**
- **Batch Artifact Generation**: Automatically scaffolds and writes the entire chain of planning artifacts in topological dependency order [src/core/templates/workflows/ff-change.ts:74-76](), [skills/openspec-ff-change/SKILL.md:59-74]().
- **Dependency Graph Awareness**: Inspects `applyRequires` and transitive `requires` edges returned by the CLI status engine to determine the exact set of required files [src/core/templates/workflows/ff-change.ts:66-67](), [skills/openspec-ff-change/SKILL.md:50-52]().
- **Dynamic Status Polling**: Repeatedly queries `openspec status --change "<name>" --json` to verify artifact completion states (`done`, `ready`, `blocked`) between iterations [src/core/templates/workflows/ff-change.ts:62-64](), [skills/openspec-ff-change/SKILL.md:47-49]().

Sources: [src/core/templates/workflows/ff-change.ts:32-104](), [skills/openspec-ff-change/SKILL.md:12-79](), [src/core/templates/workflows/continue-change.ts:68-112]()

---

## Technical Architecture

The fast-forward workflow is defined by `getFfChangeSkillTemplate()` located in `src/core/templates/workflows/ff-change.ts`, which produces the prompt instructions and command definitions for AI tool integrations [src/core/templates/workflows/ff-change.ts:32-35](). 

### Data Flow Overview

```mermaid
---
title: "Data Flow Overview for Fast-Forward Mode"
---
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserIntent["UserIntent:/opsx:ff"]
        ProjectContext["ProjectContext:config.yaml"]
        ArtifactRules["ArtifactRules:config.yaml"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        FfSkill["getFfChangeSkillTemplate()"]
        StatusCommand["openspecStatusCLI"]
        InstructionsCommand["openspecInstructionsCLI"]
        ChangeMetadata["openspecYamlMeta"]
        FileSystem["FileSystemChanges"]
    end

    UserIntent --> FfSkill
    FfSkill --> StatusCommand
    StatusCommand --> ChangeMetadata
    StatusCommand --> FfSkill
    FfSkill --> InstructionsCommand
    InstructionsCommand --> ProjectContext
    InstructionsCommand --> ArtifactRules
    InstructionsCommand --> FileSystem
    InstructionsCommand --> AIAgent["AIAgentExecutionContext"]
    AIAgent --> FileSystem
    FileSystem --> StatusCommand
```

The AI agent orchestrates the fast-forward data flow through these precise steps:
1. Receives the user invocation (`/opsx:ff <change-name>`) and derives or validates the kebab-case change name [skills/openspec-ff-change/SKILL.md:27-37]().
2. Executes `openspec new change "<name>"` if the directory does not yet exist [skills/openspec-ff-change/SKILL.md:41-43]().
3. Runs `openspec status --change "<name>" --json` via `openspecStatusCLI` to inspect artifact states and graph edges (`applyRequires`, `requires`) [skills/openspec-ff-change/SKILL.md:46-54]().
4. For each artifact in `ready` state, executes `openspec instructions <artifact-id> --change "<name>" --json` (`openspecInstructionsCLI`) to retrieve constraints, templates, and resolved output paths [skills/openspec-ff-change/SKILL.md:62-73]().
5. Reads completed dependencies from `FileSystemChanges`, evaluates project context and rules read-only, and writes the artifact output file [skills/openspec-ff-change/SKILL.md:74-96]().
6. Repeats status checks until all artifacts within the required set reach `done` status [skills/openspec-ff-change/SKILL.md:100-104]().

Sources: [src/core/templates/workflows/ff-change.ts:32-104](), [skills/openspec-ff-change/SKILL.md:46-104]()

---

### Instruction Assembly and Context Application

The instruction payload returned by `openspec instructions` provides structured guidelines for each artifact:

| Field | Description |
| :--- | :--- |
| `context` | Project background information and constraints (read-only for prompt execution) [skills/openspec-ff-change/SKILL.md:67]() |
| `rules` | Artifact-specific validation and structural rules from schema/config [skills/openspec-ff-change/SKILL.md:68]() |
| `template` | The Markdown template shell used to construct the output file [skills/openspec-ff-change/SKILL.md:69]() |
| `resolvedOutputPath` | Absolute or pattern path where the artifact must be written [skills/openspec-ff-change/SKILL.md:72]() |

The AI agent uses `context` and `rules` strictly as internal constraints and guidance during generation, ensuring they are **never copied verbatim** into the final artifact files [skills/openspec-ff-change/SKILL.md:97]().

Sources: [skills/openspec-ff-change/SKILL.md:66-73](), [src/core/templates/workflows/ff-change.ts:81-88]()

---

## Execution Workflow

### Artifact State Machine and Dependency Resolution

The fast-forward loop relies on artifact states returned by the CLI status engine [src/core/templates/workflows/ff-change.ts:61-68](), [skills/openspec-ff-change/SKILL.md:46-54]():

| Artifact State | Meaning | Fast-Forward Action |
| :--- | :--- | :--- |
| `done` | Artifact output files already exist on disk | Skip generation; read content if needed as a dependency [skills/openspec-ff-change/SKILL.md:74]() |
| `ready` | All dependencies are complete but the artifact is missing | Fetch instructions, inspect codebase, and write output file [skills/openspec-ff-change/SKILL.md:61-96]() |
| `blocked` | Prerequisites have not been fulfilled yet | Wait until dependent artifacts finish; defer generation [skills/openspec-ff-change/SKILL.md:59-74]() |
| `skipped` | Intentionally excluded (e.g., via `skip_specs` in `.openspec.yaml`) | Treat as satisfied; do not attempt creation [skills/openspec-ff-change/SKILL.md:86(),104]() |

The required set of artifacts is calculated transitively from `applyRequires` and all incoming `requires` edges, ensuring that all dependent upstream documents (such as proposal, specs, design, and tasks) are fully generated [src/core/templates/workflows/ff-change.ts:66-103](), [skills/openspec-ff-change/SKILL.md:100-104]().

Sources: [src/core/templates/workflows/ff-change.ts:66-103](), [skills/openspec-ff-change/SKILL.md:100-104]()

---

### Fast-Forward Control Loop Sequence

```mermaid
---
title: "Fast-Forward Control Loop Sequence"
---
sequenceDiagram
    participant User as "User"
    participant AI as "AIAgentExecutionContext"
    participant CLI as "openspecCLI"
    participant FS as "FileSystem"

    User->>AI: "Issue /opsx:ff <change-name>"
    AI->>CLI: "openspec status --change <change-name> --json"
    CLI-->>AI: "artifact states and graph"

    loop "While required artifacts missing"
        AI->>CLI: "openspec instructions <artifact-id> --json"
        CLI-->>AI: "instructions JSON (context, rules, template)"
        AI->>FS: "Read dependency files"
        AI->>AI: "Inspect project context & rules"
        AI->>FS: "Write artifact file to resolvedOutputPath"
        AI->>CLI: "openspec status --change <change-name> --json"
        CLI-->>AI: "updated states"
    end

    AI->>User: "Planning complete; handoff for implementation"
```

Each iteration of the loop generates one artifact in topological order. The loop terminates automatically when all artifacts in the required set report `done` or `skipped`.

Sources: [src/core/templates/workflows/ff-change.ts:32-104](), [skills/openspec-ff-change/SKILL.md:46-104]()

---

## Relationship to Other OPSX Workflows

| Workflow | Description | Interaction / Differences |
| :--- | :--- | :--- |
| `/opsx:new` | Scaffolds a new change directory | Creates the structure but does not generate planning artifacts automatically [skills/openspec-ff-change/SKILL.md:40-43]() |
| `/opsx:continue` | Stepwise artifact generation with user prompts | Interactive, one artifact per invocation [skills/openspec-ff-change/SKILL.md:12-79](), [src/core/templates/workflows/continue-change.ts:41-112]() |
| `/opsx:ff` | Batch generates all required planning artifacts | Automated, non-interactive bulk generation loop [src/core/templates/workflows/ff-change.ts:32-104]() |
| `/opsx:propose` | One-step proposal creation (Core profile) | Combines change creation and full fast-forward generation into a single action [src/core/templates/workflows/propose.ts:33-111]() |

Sources: 
[src/core/templates/workflows/ff-change.ts:32-58](),
[src/core/templates/workflows/continue-change.ts:41-76](),
[src/core/templates/workflows/propose.ts:33-111](),
[skills/openspec-ff-change/SKILL.md:12-45]()

---

## Practical Usage Examples

### Completing an In-Progress Change

If a change was initialized via `openspec new change` or `/opsx:new` with only partial documents present, `/opsx:ff` fills in the remainder:

```bash
# Check current artifact status
openspec status --change "add-auth" --json

# Fast-forward through all missing planning artifacts
/opsx:ff add-auth
```

The AI agent queries the status graph, identifies missing artifacts in topological order, reads completed dependencies, and writes the remaining files [skills/openspec-ff-change/SKILL.md:46-104]().

Sources: [src/core/templates/workflows/ff-change.ts:32-104](), [skills/openspec-ff-change/SKILL.md:46-104]()

---

## Configuration and Customization

### Schema-Driven Artifact Dependency

Artifact ordering and dependencies are fully determined by the active workflow schema (such as `spec-driven`), avoiding hardcoded assumptions in the CLI engine [src/core/templates/workflows/ff-change.ts:61-70]().

### Instruction and Context Guardrails

The fast-forward workflow enforces strict separation between metadata guidance (`context`, `rules`) and file output content, ensuring generated artifacts adhere strictly to schema specifications without pollution from system instructions [src/core/templates/workflows/ff-change.ts:81-97](), [skills/openspec-ff-change/SKILL.md:66-73]().

Sources: [src/core/templates/workflows/ff-change.ts:81-97](), [skills/openspec-ff-change/SKILL.md:66-73]()

---

# References

- [src/core/templates/workflows/ff-change.ts:1-104]()
- [skills/openspec-ff-change/SKILL.md:1-128]()
- [src/core/templates/workflows/continue-change.ts:1-112]()
- [src/core/templates/workflows/propose.ts:1-111]()

---

# Page: /opsx:apply - Implementation

# /opsx:apply - Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/openspec-apply-change/SKILL.md](skills/openspec-apply-change/SKILL.md)
- [skills/openspec-onboard/SKILL.md](skills/openspec-onboard/SKILL.md)
- [src/commands/workflow/instructions.ts](src/commands/workflow/instructions.ts)
- [src/commands/workflow/shared.ts](src/commands/workflow/shared.ts)
- [src/core/templates/workflows/apply-change.ts](src/core/templates/workflows/apply-change.ts)
- [src/core/templates/workflows/onboard.ts](src/core/templates/workflows/onboard.ts)
- [test/commands/artifact-workflow.test.ts](test/commands/artifact-workflow.test.ts)

</details>



## Purpose and Scope

This page documents the implementation details of the `/opsx:apply` workflow in OpenSpec. The apply workflow manages the transition from planning artifacts to active implementation. It handles task execution, fluid iteration—allowing updates to planning artifacts during coding—and task progress tracking. The workflow is tightly integrated with the CLI's `instructions` and `status` commands, and the core artifact subsystem to deliver precise, real-time guidance.

Sources: [src/core/templates/workflows/apply-change.ts:39-145](), [skills/openspec-apply-change/SKILL.md:1-104](), [src/commands/workflow/instructions.ts:114-190]()

---

## Overview

The `/opsx:apply` workflow is responsible for guiding the user or AI agent through the actual implementation of tasks specified in an OpenSpec change. Unlike legacy phase-locked workflows, Apply operates under a fluid iteration model, enabling artifact updates (like specs or design) during the implementation process without breaking workflow continuity.

### High-Level Flow

Title: "Apply Workflow High-Level Flow"
```mermaid
graph LR
    Start["AgentInvokesApply"] --> InferChange["InferChangeName"]
    InferChange --> LoadCtx["loadChangeContext()"]
    LoadCtx --> GetApply["openspec_instructions_apply"]
    GetApply --> ShowStatus["ShowTaskProgress"]
    ShowStatus --> ImplementLoop["ImplementationLoop"]
    ImplementLoop --> CheckOff["MarkTaskCompletedInTasksMd"]
    CheckOff --> UpdateArtifacts["UpdateArtifactsIfNeeded"]
    UpdateArtifacts --> ImplementLoop
    ImplementLoop --> AllDone{"AreAllTasksComplete"}
    AllDone -->|No| ImplementLoop
    AllDone -->|Yes| SuggestNext["SuggestVerifyOrArchive"]
```

This diagram outlines the iterative cycle where the agent processes each task, applies code changes, marks the tasks finished, optionally revisits and updates design or specification files, and repeats until all tasks are completed.

Sources: [src/core/templates/workflows/apply-change.ts:39-145](), [skills/openspec-apply-change/SKILL.md:1-104](), [src/commands/workflow/instructions.ts:114-190]()

---

## Task Format and Tracking

OpenSpec tracks implementation progress through task lists expressed as Markdown checklists in one or more artifacts designated by the project's schema, typically `tasks.md`.

### Task Syntax Recognized

| Format | Status | Counted in Progress? |
|--------|--------|---------------------|
| `- [ ] Task description` | Pending | Yes |
| `- [x] Task description` | Completed | Yes |
| Regular text without checkbox | N/A | No |

Other list markers supported include `*`, `+`, and ordered list forms, enabling flexible task formatting.

### Task Parsing Mechanics

The task parsing logic supports checklist syntax with a pattern that recognizes multiple task markers and is tolerant of whitespace and line endings including CRLF. It ignores non-checkbox list bullets and unrecognizable checkbox states conservatively as incomplete.

Key parsing characteristics include:
- Recognizes `[x]` or `[X]` as checked (complete).
- Ignores other checkbox markers (e.g., `[~]` or empty `[]`) as not done.
- Supports nested tasks and various bullet styles.

The structured output underpins progress counting used by the CLI and apply workflow reporting via `ApplyInstructions` [src/commands/workflow/shared.ts:39-72]().

Sources: [src/commands/workflow/shared.ts:39-72](), [src/core/templates/workflows/apply-change.ts:115-133]()

---

## Fluid Iteration Model

OpenSpec's apply workflow does not treat implementation as a locked final phase but as an ongoing process that can revisit and revise planning artifacts. This fluid iteration enables:
- Continuous refinement of specs, design, or proposal artifacts if new technical constraints or design insights arise during task implementation.
- Frequent rechecking and accurate task progress updates during implementation loops.
- Prevention of premature blocking by providing advisory instructions for workload transitions.

### Apply State Machine

Title: "Apply State Machine and Fluid Iteration"
```mermaid
stateDiagram-v2
    [*] --> ReadingTasks: "StartedOpsxApply"
    ReadingTasks --> WorkingOnTask: "IdentifyNextUnresolvedTask"
    WorkingOnTask --> CodeChanges: "ApplyCodeOrDocChanges"
    CodeChanges --> Decision: "IsTaskCompleteAndCorrect"
    Decision --> CheckOffTask: "YesMarkTaskDone"
    Decision --> UpdateDesign: "NoDiscoverIssues"
    UpdateDesign --> UpdateSpecs: "UpdateRelevantArtifacts"
    UpdateSpecs --> UpdateTasks: "UpdateTasksMd"
    UpdateTasks --> WorkingOnTask: "ResumeImplementationLoop"
    CheckOffTask --> MoreTasks: "AreMoreTasksPending"
    MoreTasks --> WorkingOnTask: "Yes"
    MoreTasks --> [*]: "NoAllTasksComplete"
```

This state machine illustrates the interactive nature of apply: tasks guide implementation, but the workflow permits going back to edit specs and design and then continuing implementation smoothly.

Sources: [src/core/templates/workflows/apply-change.ts:123-145](), [skills/openspec-apply-change/SKILL.md:100-146]()

---

## Task Progress Tracking and Status

The `/opsx:apply` workflow relies on the `openspec status` and `openspec instructions apply` commands to ascertain readiness and progress status for a change's implementation.

### Change Status Handling

The apply workflow inspects the change state (`state` property in `ApplyInstructions` [src/commands/workflow/shared.ts:39-72]()) to decide whether to proceed, pause, or conclude:
- `blocked`: Required planning artifacts are missing. The system suggests using `/opsx:continue` or completing the missing artifacts manually.
- `ready`: Tasks are pending implementation; proceed to the apply instructions and task execution.
- `all_done`: All tasks are marked completed; suggest archival via `/opsx:archive` [src/core/templates/workflows/apply-change.ts:24-28]().

Sources: [src/commands/workflow/shared.ts:39-72](), [src/core/templates/workflows/apply-change.ts:24-28](), [src/core/templates/workflows/apply-change.ts:83-88]()

---

## Implementation Details: Instruction Generation

The `instructions apply` CLI command generates the data structure (`ApplyInstructions` [src/commands/workflow/shared.ts:39-72]()) that drives `/opsx:apply` behavior via `instructionsCommand` [src/commands/workflow/instructions.ts:114-190]().

1. **Select Change**  
   The change name is inferred from user input or known conversation context. If ambiguous, prompt for explicit selection using `openspec list --json`.

2. **Check Change Status**  
   Runs `openspec status --change <name> --json` to parse schema data, changes root, planning home, and artifact information.

3. **Load Apply Instructions**  
   Calls `generateInstructions()` and associated resolvers to obtain:
   - `contextFiles`: Maps artifact IDs to concrete file paths for reading proposal, specs, design, and tasks.
   - Task progress: total, completed, and remaining counts.
   - Task list with per-task status and source line information for checkbox verification.
   - Dynamic instructional text and optional project-level context constraints (`context`) and advisory guidance (`operationGuidance`) [src/commands/workflow/shared.ts:67-71]().

4. **Read Context Files**  
   The agent reads all files referenced in `contextFiles` to ground implementation in current specs and design.

5. **Implementation Loop**  
   The agent loops through pending tasks:
   - Checks the current task's checkbox location in file and line (`sourcePath`, `line`).
   - Implements the required code or configuration changes.
   - Marks the task done by toggling the checkbox from `- [ ]` to `- [x]`.
   - Re-runs `instructions apply` to get updated progress and new instructions.

Sources: [src/commands/workflow/instructions.ts:114-190](), [src/core/templates/workflows/apply-change.ts:68-133](), [src/commands/workflow/shared.ts:39-72]()

---

## Key Code Entities

| Entity | File Path | Description |
| :----- | :-------- | :---------- |
| `instructionsCommand` | [src/commands/workflow/instructions.ts:114-190]() | CLI entrypoint handling `openspec instructions apply` and artifact instructions. |
| `getApplyInstructions` | [src/core/templates/workflows/apply-change.ts:39-145]() | Generates the canonical text instructions used by both skills and CLI commands for the apply workflow. |
| `openspec-apply-change` Skill | [skills/openspec-apply-change/SKILL.md:1-104]() | Defines conversational AI skill instructions and logic for implementing tasks interactively. |
| `ApplyInstructions` | [src/commands/workflow/shared.ts:39-72]() | TypeScript interface defining the data payload returned by apply instructions. |
| `loadChangeContext` | [src/core/artifact-graph/index.js]() | Core engine loading change context and parsing artifact graphs. |

---

## Natural Language and Code Entity Bridge

Title: "Natural Language to Code Entities in Apply Workflow"
```mermaid
graph TD
    NL["NaturalLanguageRequest"] -->|Invoke| OPSX_APPLY["opsxApplyWorkflow"]

    OPSX_APPLY --> CLI_LIST["openspecListCommand"]
    OPSX_APPLY --> CLI_STATUS["openspecStatusHandler"]
    OPSX_APPLY --> CLI_INSTR_APPLY["instructionsCommand"]
    CLI_INSTR_APPLY --> GEN_INSTR["generateInstructions"]
    GEN_INSTR --> TASK_FILES["ReadTaskFilesTasksMd"]

    TASK_FILES --> PARSER["parseLocatedTaskLines"]
    PARSER --> PROGRESS["ApplyInstructionsProgress"]

    OPSX_APPLY --> IMPLEMENT["TaskImplementationLoop"]
    IMPLEMENT --> TASK_UPDATE["EditTaskCheckboxes"]
    IMPLEMENT --> ARTIFACT_UPDATE["UpdateSpecOrDesignArtifacts"]

    CLI_STATUS --> ARTIFACT_GRAPH["loadChangeContext"]

    subgraph Code Entities
      CLI_LIST
      CLI_STATUS
      CLI_INSTR_APPLY
      GEN_INSTR
      TASK_FILES
      PARSER
      PROGRESS
      ARTIFACT_GRAPH
    end

    subgraph System Components
      OPSX_APPLY
      IMPLEMENT
    end
```

This diagram maps human-usable workflows and commands (`/opsx:apply`, natural language requests) to CLI entrypoints (`instructionsCommand` [src/commands/workflow/instructions.ts:114-190](), `loadChangeContext`) and data structures (`ApplyInstructions` [src/commands/workflow/shared.ts:39-72]()) that enforce task checking and progress logic during implementation.

Sources: [src/core/templates/workflows/apply-change.ts:39-145](), [src/commands/workflow/instructions.ts:114-190](), [src/commands/workflow/shared.ts:39-72]()

---

## Summary

The `/opsx:apply` workflow is a core component of OpenSpec’s fluid, action-driven development process. It empowers code implementers by providing continuous, actionable task guidance, natural handling of evolving plans, and robust validation of implementation progress. The workflow leverages tight integration with CLI commands returning JSON artifacts (`ApplyInstructions` [src/commands/workflow/shared.ts:39-72]()), the artifact graph dependency model, and task checklist parsing mechanisms to ensure consistency between planned specifications and code changes.

Sources: [skills/openspec-apply-change/SKILL.md:1-104](), [src/core/templates/workflows/apply-change.ts:39-145](), [src/commands/workflow/shared.ts:39-72]()

---

# Page: /opsx:verify - Validation Gate

# /opsx:verify - Validation Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/specs/opsx-verify-skill/spec.md](openspec/specs/opsx-verify-skill/spec.md)
- [skills/openspec-update-change/SKILL.md](skills/openspec-update-change/SKILL.md)
- [skills/openspec-verify-change/SKILL.md](skills/openspec-verify-change/SKILL.md)
- [src/core/templates/workflows/update-change.ts](src/core/templates/workflows/update-change.ts)
- [src/core/templates/workflows/verify-change.ts](src/core/templates/workflows/verify-change.ts)
- [test/core/templates/update-change.test.ts](test/core/templates/update-change.test.ts)
- [test/core/templates/verify-change-delta-operations.test.ts](test/core/templates/verify-change-delta-operations.test.ts)
- [test/core/templates/verify-change.test.ts](test/core/templates/verify-change.test.ts)

</details>



The `/opsx:verify` workflow serves as a critical validation checkpoint in the OpenSpec Experience (OPSX) system. It ensures that a change implementation aligns with its planning artifacts—specifications, tasks, and design—and that all delta specifications are structurally sound and complete before they are synchronized or archived.

## Purpose and Scope

The verify workflow acts as an optional but recommended quality gate before archiving or synchronizing specs. It runs detailed validation checks across multiple dimensions without blocking user progress, enabling iterative verification to catch issues early.

Targets of verification include:

- **Completeness**: Confirms all tracked implementation tasks are complete and all added or modified requirements in delta specs have matching implementation evidence.
- **Correctness**: Validates that implementations conform to the intent of requirements and that scenarios are accounted for by tests or code.
- **Coherence**: Checks adherence to design decisions recorded in `design.md` and continuous consistency with project patterns.
- **Structural Integrity**: Ensures delta specs follow required semantic markers and section structure for proper application and traceability.

Sources: [src/core/templates/workflows/verify-change.ts:1-96](), [skills/openspec-verify-change/SKILL.md:1-83](), [openspec/specs/opsx-verify-skill/spec.md:1-127]()

---

## Position in the OPSX Workflow

OPSX embraces a fluid, action-based lifecycle rather than rigid, phase-locked states. The verify workflow is typically executed after implementation via `/opsx:apply` and before syncing or archiving (`/opsx:sync`, `/opsx:archive`). It can be used iteratively to validate progress or as a final gate:

```mermaid
graph LR
    subgraph "PlanningPhase"
        New["/opsx:new"]
        Continue["/opsx:continue"]
        FF["/opsx:ff"]
        New --> Continue --> FF
    end

    subgraph "ImplementationPhase"
        FF --> Apply["/opsx:apply"]
        Apply --> Verify["/opsx:verify"]
    end

    subgraph "CompletionPhase"
        Verify --> Sync["/opsx:sync"]
        Sync --> Archive["/opsx:archive"]
    end
```
Sources: [src/core/templates/workflows/verify-change.ts:14-36](), [skills/openspec-verify-change/SKILL.md:29-45]()

---

## Technical Implementation

Verification is implemented as a skill-based workflow module that leverages CLI commands and AI-driven heuristics to analyze the change artifacts and the codebase.

### Core Workflow Steps

1. **Change Selection:**  
   The user can specify a change by name, or the system infers it from context. If ambiguous, it lists active changes (`openspec list --json`) for user selection, including those with no tracked tasks. This ensures explicit focus on the intended change.

2. **Status Retrieval:**  
   Invokes `openspec status --change <name> --json` to get structural information: schema name, paths to artifacts, and identification of which artifact files exist for the change. This forms the ground truth for what needs verification.

3. **Planning Context and Artifact Loading:**  
   Runs `openspec instructions apply --change <name> --json` which provides the full context: file paths for artifacts like tasks and specs, as well as aggregated task progress and completion data. This command respects schema `apply.tracks` to consolidate artifacts.

4. **Verification Report Initialization:**  
   Prepares a structured report with three primary dimensions — Completeness, Correctness, Coherence — each supporting severity levels: **CRITICAL**, **WARNING**, and **SUGGESTION**.

   The framework respects optional omissions (e.g., `skip_specs: true`), marking such checks as *Not applicable* rather than failing them.

5. **Completeness Verification:**  
   - Checks task completion based on aggregated tasks and progress.
   - Ensures all ADDED and MODIFIED requirements from delta specs are present and accounted for.
   - Rejects incomplete or missing tasks as **CRITICAL** issues.

6. **Correctness Verification:**  
   - Maps requirements to actual implementation evidence found by keyword/code search.
   - Validates that scenarios are handled or tested.
   - Reports divergences from specs or missing implementations with recommendations.

7. **Coherence Verification:**  
   - Compares implementation with design decisions extracted from `design.md`.
   - Checks for pattern consistency in code and adherence to architectural rationales.

Sources: [src/core/templates/workflows/verify-change.ts:11-96](), [skills/openspec-verify-change/SKILL.md:31-80]()

---

### Validation Execution Data Flow

The process integrates interactions between the AI agent, CLI tool, filesystem artifacts, and reporting mechanisms as follows:

```mermaid
sequenceDiagram
    participant AI as "openspec-verify-change"
    participant CLI as "openspec CLI"
    participant FS as "Filesystem"

    AI->>CLI: "openspec list --json"
    CLI-->>AI: "ChangeList JSON"

    AI->>CLI: "openspec status --change <name> --json"
    CLI-->>AI: "ChangeStatus"

    AI->>CLI: "openspec instructions apply --change <name> --json"
    CLI-->>AI: "InstructionSet"

    AI->>FS: "Read tasks.md and delta specs"
    AI->>FS: "Search codebase implementation"

    AI->>AI: "Generate verification report"
```
Sources: [src/core/templates/workflows/verify-change.ts:30-55](), [skills/openspec-verify-change/SKILL.md:46-59]()

---

### Entity Mapping: Filesystem and Code to Runtime Interfaces

This diagram illustrates how filesystem artifacts and CLI commands collaborate to provide context and evidence for the verifier, mapping natural language concepts directly to code entities:

```mermaid
graph TD
    subgraph "FilesystemSpace"
        TasksMD["tasks.md"]
        DeltaSpecs["specs/delta.md"]
        DesignMD["design.md"]
        OpenspecYaml[".openspec.yaml"]
    end

    subgraph "CodeEntitySpace"
        StatusCmd["openspec status --json"]
        InstrCmd["openspec instructions apply --json"]
        ChangeStatus["ChangeStatus Interface"]
        InstructionSet["InstructionSet Interface"]
    end

    TasksMD -->|Track status| StatusCmd
    DeltaSpecs -->|Provide delta requirements| InstrCmd
    DesignMD -->|Provide design specs| InstrCmd
    OpenspecYaml -->|Config bounds| StatusCmd

    StatusCmd -->|Returns| ChangeStatus
    InstrCmd -->|Returns| InstructionSet

    ChangeStatus -->|Feeds metadata| AgentLogic["Verification Agent"]
    InstructionSet -->|Feeds execution context| AgentLogic
```
Sources: [src/core/templates/workflows/verify-change.ts:40-55](), [skills/openspec-verify-change/SKILL.md:54-66]()

---

## Verification Report Structure and Severity Levels

The verification output is a structured advisory report classified into three dimensions with severity levels:

| Severity  | Description                          | Example Issues                                  | Source                              |
|-----------|------------------------------------|------------------------------------------------|-----------------------------------|
| **CRITICAL** | Must fix before archiving          | Incomplete tasks, missing implemented requirements | [src/core/templates/workflows/verify-change.ts:138-144]()  |
| **WARNING**  | Should fix                        | Divergent implementation from design, missing test coverage | [src/core/templates/workflows/verify-change.ts:146-150]()  |
| **SUGGESTION** | Nice to have improvements        | Code pattern inconsistencies, readability       | [src/core/templates/workflows/verify-change.ts:152-156]()  |

### Advisory Behavior

- Verification respects intentional omissions such as schemas with no task tracking and optional design documents. These are marked *Not Applicable* rather than failed or skipped.
- Certain checks (e.g., correctness on REMOVED or RENAMED requirements) have specialized handling to avoid false negatives.
- Partial evidence or unavailable files downgrade checks to *Not Verified* rather than passing, signaling a need for manual inspection.
- Task evidence alone is insufficient for full verification; the system will mark additional checks as not verified if the only evidence is task completion.

Sources: [src/core/templates/workflows/verify-change.ts:70-90](), [openspec/specs/opsx-verify-skill/spec.md:31-127]()

---

## Summary of Key Verify Workflow Capabilities

| Capability                  | Description                                                                                  |
|-----------------------------|----------------------------------------------------------------------------------------------|
| **Completion Check**          | Counts completed vs total tasks aggregated across tracked artifacts; reports missing tasks.   |
| **Requirement Extraction**    | Parses delta specs to identify ADDED, MODIFIED, REMOVED, RENAMED requirements and validates accordingly. |
| **Implementation Evidence**   | AI-assisted codebase keyword and pattern search maps requirements and scenarios to implementation. |
| **Scenario Coverage**         | Verifies scenarios defined in specs are handled by code and/or tests.                        |
| **Design Adherence**          | Cross-checks design.md decisions with actual implementation consistency.                      |
| **Structural Verification**   | Confirms delta specs contain required semantic headers and orderly sections before apply.    |

Sources: [src/core/templates/workflows/verify-change.ts:61-130](), [skills/openspec-verify-change/SKILL.md:70-150]()

---

### Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
    UserCommand["/opsx:verify"] --> Skill["getVerifyChangeSkillTemplate()"]
    Skill --> StatusCall["openspec status --change"]
    Skill --> InstrCall["openspec instructions apply --change"]
    InstrCall --> InstructionSetEngine["InstructionSet Resolver"]
    StatusCall --> ChangeStatusEngine["ChangeStatus Engine"]
    InstructionSetEngine --> VerificationEngine["Verification Heuristics"]
    ChangeStatusEngine --> VerificationEngine
```
Sources: [src/core/templates/workflows/verify-change.ts:11-96](), [skills/openspec-verify-change/SKILL.md:31-80]()

---

### Bridging Workflow and Skill Template Space

```mermaid
graph TD
    subgraph "TemplateSystem"
        VerifyTemplate["getVerifyChangeSkillTemplate()"]
        StoreSelection["STORE_SELECTION_GUIDANCE"]
        ProjectRoot["PROJECT_ROOT_GUARD"]
    end

    subgraph "SkillFiles"
        SkillFile["openspec-verify-change/SKILL.md"]
    end

    VerifyTemplate --> StoreSelection
    VerifyTemplate --> ProjectRoot
    SkillFile --> VerifyTemplate
```
Sources: [src/core/templates/workflows/verify-change.ts:7-96](), [skills/openspec-verify-change/SKILL.md:1-83]()

---

# Summary

The `/opsx:verify` workflow is a key optional validation gate in the OpenSpec OPSX lifecycle designed to:

- Provide early warnings about incomplete or incorrect implementation related to a change.
- Allow detailed, heuristic verification of implementation tasks, requirements, scenarios, and designs.
- Facilitate robust, repeatable quality checks that respect schema definitions, intentional omissions, and partial evidence.
- Integrate seamlessly with other OPSX workflows and commands through well-defined CLI interactions and skill templates.

It thus improves the confidence and coherence of change artifacts before final archival and merging into main specs.

Sources:  
[src/core/templates/workflows/verify-change.ts](),  
[skills/openspec-verify-change/SKILL.md](),  
[openspec/specs/opsx-verify-skill/spec.md](),  
[test/core/templates/verify-change-delta-operations.test.ts]()

---

# Page: /opsx:sync - Spec Synchronization

# /opsx:sync - Spec Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/writing-specs.md](docs/writing-specs.md)
- [openspec/specs/opsx-archive-skill/spec.md](openspec/specs/opsx-archive-skill/spec.md)
- [openspec/specs/specs-sync-skill/spec.md](openspec/specs/specs-sync-skill/spec.md)
- [skills/openspec-archive-change/SKILL.md](skills/openspec-archive-change/SKILL.md)
- [skills/openspec-bulk-archive-change/SKILL.md](skills/openspec-bulk-archive-change/SKILL.md)
- [skills/openspec-sync-specs/SKILL.md](skills/openspec-sync-specs/SKILL.md)
- [src/core/templates/workflows/archive-change.ts](src/core/templates/workflows/archive-change.ts)
- [src/core/templates/workflows/bulk-archive-change.ts](src/core/templates/workflows/bulk-archive-change.ts)
- [src/core/templates/workflows/sync-specs.ts](src/core/templates/workflows/sync-specs.ts)
- [test/core/templates/archive-task-progress.test.ts](test/core/templates/archive-task-progress.test.ts)

</details>



## Purpose and Scope

The `/opsx:sync` workflow handles the **synchronization of delta specs from an active change to the main specs** without archiving the change [src/core/templates/workflows/sync-specs.ts:11-15](), [skills/openspec-sync-specs/SKILL.md:1-14](). This enables developers and AI agents to incrementally update the canonical specification files in `openspec/specs/` while continuing work on the ongoing change located under `openspec/changes/`. This workflow is primarily agent-driven, empowering intelligent merging of the specification content rather than simple file replacement or archival operations [src/core/templates/workflows/sync-specs.ts:17-18](), [skills/openspec-sync-specs/SKILL.md:12-15]().

The workflow serves long-running changes and collaboration scenarios where intermediate spec updates need reflection in the main specs without closing or archiving the change itself. It complements the archival workflow by decoupling the synchronization step from finalization.

**Key characteristics:**
- Agent-driven intelligent merging of spec requirements and scenarios [src/core/templates/workflows/sync-specs.ts:17-18](), [skills/openspec-sync-specs/SKILL.md:12-15]().
- Does not archive or close the change [src/core/templates/workflows/sync-specs.ts:14](), [skills/openspec-sync-specs/SKILL.md:3]().
- Can be called independently or inline by the archive and bulk-archive workflows [src/core/templates/workflows/archive-change.ts:13-17](), [src/core/templates/workflows/bulk-archive-change.ts:12-18]().
- Supports standalone OpenSpec repositories (stores) through store-aware CLI flag usage [src/core/templates/workflows/sync-specs.ts:47](), [skills/openspec-sync-specs/SKILL.md:16]().

Sources: [src/core/templates/workflows/sync-specs.ts:10-18](), [skills/openspec-sync-specs/SKILL.md:1-15](), [src/core/templates/workflows/archive-change.ts:13-17](), [src/core/templates/workflows/bulk-archive-change.ts:12-18]()

---

## Workflow Position

`/opsx:sync` situates itself as the **checkpoint synchronization step** within the change lifecycle. It sits between the phases of creating delta specs (editing changes) and the final archiving of changes [src/core/templates/workflows/sync-specs.ts:11-15](), [skills/openspec-sync-specs/SKILL.md:12-15]().

It enables gradual incorporation of the latest delta spec adjustments into the authoritative `openspec/specs/` directory:
- Allows incremental updates to the main specs without locking the change [src/core/templates/workflows/sync-specs.ts:14](), [skills/openspec-sync-specs/SKILL.md:3]().
- Provides a mechanism for other users and AI agents to access the latest spec state.
- Supports usage both as a standalone workflow and as an inline sub-step invoked by archive workflows [src/core/templates/workflows/archive-change.ts:13-17](), [src/core/templates/workflows/bulk-archive-change.ts:12-18]().

### Mapping Natural Language Intent to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space (Intent)"]
        Intent[""Update main specs with my progress""]
        Trigger["AI Agent executes /opsx:sync"]
    end

    subgraph CodeEntitySpace["Code Entity Space (Implementation)"]
        SyncTemplate["getSyncSpecsSkillTemplate()"]
        SyncCommand["getOpsxSyncCommandTemplate()"]
        StatusCmd["openspec status --json"]
        InstrCmd["openspec instructions specs --json"]
        SkillFile["skills/openspec-sync-specs/SKILL.md"]
        ApplyLogic["src/core/specs-apply.ts"]
    end

    Intent --> SyncTemplate
    Trigger --> SyncCommand
    SyncTemplate --> StatusCmd
    SyncTemplate --> InstrCmd
    SyncCommand --> SkillFile
    SyncTemplate --> ApplyLogic
```
Sources: [src/core/templates/workflows/sync-specs.ts:11-98](), [skills/openspec-sync-specs/SKILL.md:1-132]()

---

## Core Behavior and Functional Details

### Agent-Driven Intelligent Syncing

The `/opsx:sync` workflow is designed as an **agent-driven** skill [src/core/templates/workflows/sync-specs.ts:17-18](), [skills/openspec-sync-specs/SKILL.md:12-15]():
- The AI agent reads delta specs in the change directory (`openspec/changes/<name>/specs/`).
- It reads corresponding main specs (`openspec/specs/<capability-path>/spec.md`) from the main specs root [src/core/templates/workflows/sync-specs.ts:47](), [skills/openspec-sync-specs/SKILL.md:53]().
- Applies the delta operations intelligently to avoid redundant copying and preserve context.

This enables partial updates such as inserting a new scenario inside a requirement without rewriting the entire requirement block. The agent also respects semantic merge rules and formatting constraints supplied as artifact rules [src/core/templates/workflows/sync-specs.ts:81-95](), [skills/openspec-sync-specs/SKILL.md:87-97]().

### Main Sync Steps

1. **Change Selection**
   - If a change name is specified, use it.
   - Otherwise, try to infer from conversation context or auto-select if only one active change exists [src/core/templates/workflows/sync-specs.ts:31-35](), [skills/openspec-sync-specs/SKILL.md:37-41]().
   - If ambiguous, list active changes with delta specs for user selection [src/core/templates/workflows/sync-specs.ts:36-38](), [skills/openspec-sync-specs/SKILL.md:42-45]().

2. **Resolve Change Context**
   - Run `openspec status --change "<name>" --json` to get planners' root and delta spec locations [src/core/templates/workflows/sync-specs.ts:42-47](), [skills/openspec-sync-specs/SKILL.md:48-54]().
   - Use `artifactPaths.specs.existingOutputPaths` to identify delta spec files [src/core/templates/workflows/sync-specs.ts:51-55](), [skills/openspec-sync-specs/SKILL.md:57-61]().

3. **Fetch Artifact Rules**
   - Obtain rules and templates by running `openspec instructions specs --change "<name>" --json` [src/core/templates/workflows/sync-specs.ts:83-85](), [skills/openspec-sync-specs/SKILL.md:89-91]().
   - These rules constrain the form and content of the resulting main specs [src/core/templates/workflows/sync-specs.ts:92-95](), [skills/openspec-sync-specs/SKILL.md:98-101]().

4. **Process Each Delta Spec**
   - Read the delta spec content and main spec (if exists) [src/core/templates/workflows/sync-specs.ts:99-102](), [skills/openspec-sync-specs/SKILL.md:105-108]().
   - For new capabilities without main spec, only ADDED requirements are applied as new main specs [src/core/templates/workflows/sync-specs.ts:103-108](), [skills/openspec-sync-specs/SKILL.md:109-114]().

5. **Apply Operations with Intelligent Merging**
   - **ADDED Requirements**: Add if not exist, else update in place [src/core/templates/workflows/sync-specs.ts:112-115](), [skills/openspec-sync-specs/SKILL.md:118-121]().
   - **MODIFIED Requirements**: Update descriptions and add scenarios, preserving unmentioned content [src/core/templates/workflows/sync-specs.ts:116-123](), [skills/openspec-sync-specs/SKILL.md:122-129]().
   - **REMOVED Requirements**: Remove entire requirement blocks [src/core/templates/workflows/sync-specs.ts:124-125](), [skills/openspec-sync-specs/SKILL.md:130-131]().
   - **RENAMED Requirements**: Rename headers from FROM to TO name [src/core/templates/workflows/sync-specs.ts:75](), [skills/openspec-sync-specs/SKILL.md:81]().

6. **Produce Updated Main Spec**
   - Write the merged content back to main specs in a normalized format without delta headers [openspec/specs/specs-sync-skill/spec.md:95-98]().

7. **Feedback**
   - Summarize and report changes applied per capability, including counts of requirements added, modified, removed, or renamed [openspec/specs/specs-sync-skill/spec.md:103-110]().

Sources: [src/core/templates/workflows/sync-specs.ts:29-134](), [skills/openspec-sync-specs/SKILL.md:12-132](), [openspec/specs/specs-sync-skill/spec.md:95-110]()

---

## Sync vs Archive: A Comparative Overview

| Feature | `/opsx:sync` | `/opsx:archive` |
|---|---|---|
| **Execution Model** | Agent-driven intelligent merging | Programmatic merging with inline optional agent sync |
| **Target Directory** | `openspec/specs/` only | Syncs specs **and** moves change to `archive/` |
| **Change Lifecycle State** | Change remains active, not finalized | Change moved to archive, marking completion |
| **Checks Task Completion** | No | Yes, blocks archive if tasks incomplete |
| **Checks Artifact Completion** | No | Yes, blocks archive if artifacts incomplete |
| **Store Awareness** | Yes (supports `--store` flag) | Yes (supports `--store` flag) |
| **Core Implementation** | Agent logic with spec-apply helpers | `src/core/archive.ts` with inline usage of spec-apply helpers |

Sources: [src/core/templates/workflows/sync-specs.ts:13-16](), [skills/openspec-sync-specs/SKILL.md:1-132]()

---

## Data Flow and Technical Implementation

The synchronization process orchestrates between AI agents, CLI commands, and the file system:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (/opsx:sync)"
    participant CLI as "CLI (openspec CLI)"
    participant DeltaFS as "File System (Delta Specs)"
    participant MainFS as "File System (Main Specs)"

    Agent->>CLI: Run "openspec status --change <name> --json"
    CLI-->>Agent: Returns delta spec paths (existingOutputPaths), planningHome.root
    Agent->>CLI: Run "openspec instructions specs --change <name> --json"
    CLI-->>Agent: Returns artifact rules for spec merging
    Agent->>DeltaFS: Read each delta spec markdown
    Agent->>MainFS: Read corresponding main spec (if exists)
    Agent->>Agent: Perform intelligent merge (ADDED, MODIFIED, REMOVED, RENAMED)
    Agent->>MainFS: Write updated main spec files
    Agent->>Agent: Summarize changed, added, removed requirements
```
Sources: [src/core/templates/workflows/sync-specs.ts:35-134](), [skills/openspec-sync-specs/SKILL.md:33-132]()

### Execution Flow Mapping to Code Space

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Operation Execution Flow"]
        StepStatus["Check Change Status"]
        StepRules["Fetch Artifact Rules"]
        StepApply["Apply Delta Operations"]
    end

    subgraph CodeEntitySpace["Code Engine & Handlers"]
        StatusCall["openspec status --json"]
        InstrCall["openspec instructions specs --json"]
        TemplateModule["getSyncSpecsSkillTemplate()"]
        SkillMarkdown["skills/openspec-sync-specs/SKILL.md"]
    end

    StepStatus --> StatusCall
    StepRules --> InstrCall
    StepApply --> TemplateModule
    TemplateModule --> SkillMarkdown
```
Sources: [src/core/templates/workflows/sync-specs.ts:35-95](), [skills/openspec-sync-specs/SKILL.md:46-101]()

---

## Delta Application Logic and Order of Operations

The agent applies delta specifications following a strict semantic operation order to avoid conflicts and ensure consistency:

1. **RENAMED** requirements first [src/core/templates/workflows/sync-specs.ts:75](), [skills/openspec-sync-specs/SKILL.md:81]()
   - Process all renames from `FROM:` to `TO:` to correctly identify target requirements for subsequent operations.
2. **REMOVED** requirements second [src/core/templates/workflows/sync-specs.ts:74](), [skills/openspec-sync-specs/SKILL.md:80]()
   - Remove entire requirements specified for deletion. Removal is a blocking operation if content remains in the spec [src/core/templates/workflows/sync-specs.ts:124-133]().
3. **MODIFIED** requirements third [src/core/templates/workflows/sync-specs.ts:73](), [skills/openspec-sync-specs/SKILL.md:79]()
   - Update descriptions and add scenarios preserving any existing content not affected by the delta [src/core/templates/workflows/sync-specs.ts:116-123]().
4. **ADDED** requirements last [src/core/templates/workflows/sync-specs.ts:72](), [skills/openspec-sync-specs/SKILL.md:78]()
   - Add new requirements or update existing ones (treated as implicit modifications) [src/core/templates/workflows/sync-specs.ts:112-115]().

This order allows the agent to correctly handle complex changes that involve renaming and modifying the same requirement in one sync.

Sources: [src/core/templates/workflows/sync-specs.ts:72-133](), [skills/openspec-sync-specs/SKILL.md:78-81]()

---

## Technical Artifacts and Primary Components

### 1. `openspec status --json`
- Used to discover the change’s delta spec paths (`artifactPaths.specs.existingOutputPaths`) and the file system root of the main specs (`planningHome.root`) [src/core/templates/workflows/sync-specs.ts:47-51](), [skills/openspec-sync-specs/SKILL.md:53-57]().
- Enables store-aware root resolution and path mapping.

### 2. `openspec instructions specs --json`
- Provides JSON-formatted artifact rules and templates [src/core/templates/workflows/sync-specs.ts:83-91](), [skills/openspec-sync-specs/SKILL.md:89-96]().
- These rules constrain the content and layout of merged specs to maintain project conventions.

### 3. `getSyncSpecsSkillTemplate()`
- Defines the skill template describing `/opsx:sync` and the corresponding instructions for the AI agent [src/core/templates/workflows/sync-specs.ts:11-14](), [skills/openspec-sync-specs/SKILL.md:2-3]().
- Specifies input handling, prompts, and merge logic guidelines.

### 4. `skills/openspec-sync-specs/SKILL.md`
- The authoritative skill file capturing the step-by-step agent instructions and workflow definition for `/opsx:sync` [skills/openspec-sync-specs/SKILL.md:1-132]().

### 5. `STORE_SELECTION_GUIDANCE` and `PROJECT_ROOT_GUARD`
- Common template components injected into workflows to support store-based root detection and safe operations [src/core/templates/workflows/sync-specs.ts:8-10](), [skills/openspec-sync-specs/SKILL.md:16-18]().

Sources: [src/core/templates/workflows/sync-specs.ts:7-98](), [skills/openspec-sync-specs/SKILL.md:1-132]()

---

## Summary

The `/opsx:sync` workflow is a core facility in OpenSpec that enables **agent-driven, incremental synchronization of delta specs to main specs without archiving** [src/core/templates/workflows/sync-specs.ts:11-18](), [skills/openspec-sync-specs/SKILL.md:12-15](). It carefully manages state discovery, enforces semantic merge order, and leverages artifact rules to ensure consistency and adherence to project standards [src/core/templates/workflows/sync-specs.ts:47-95](), [skills/openspec-sync-specs/SKILL.md:53-101]().

This approach empowers AI-native spec-driven development with flexible, partial merges and checkpointing while keeping the change open for continued work, fostering collaboration and continuous integration of design intent.

Sources: [src/core/templates/workflows/sync-specs.ts:11-95](), [skills/openspec-sync-specs/SKILL.md:12-101]()

---

# Page: /opsx:archive - Completing Changes

# /opsx:archive - Completing Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/writing-specs.md](docs/writing-specs.md)
- [openspec/specs/opsx-archive-skill/spec.md](openspec/specs/opsx-archive-skill/spec.md)
- [openspec/specs/specs-sync-skill/spec.md](openspec/specs/specs-sync-skill/spec.md)
- [skills/openspec-archive-change/SKILL.md](skills/openspec-archive-change/SKILL.md)
- [skills/openspec-bulk-archive-change/SKILL.md](skills/openspec-bulk-archive-change/SKILL.md)
- [skills/openspec-sync-specs/SKILL.md](skills/openspec-sync-specs/SKILL.md)
- [src/core/archive.ts](src/core/archive.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/templates/workflows/archive-change.ts](src/core/templates/workflows/archive-change.ts)
- [src/core/templates/workflows/bulk-archive-change.ts](src/core/templates/workflows/bulk-archive-change.ts)
- [src/core/templates/workflows/sync-specs.ts](src/core/templates/workflows/sync-specs.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)
- [test/core/templates/archive-task-progress.test.ts](test/core/templates/archive-task-progress.test.ts)

</details>



## Purpose and Scope

The `/opsx:archive` workflow is the formal finalization step in the OpenSpec change lifecycle [src/core/templates/workflows/archive-change.ts:31-35](). It validates the change proposal and its delta specifications, applies those deltas semantically to the main specifications directory, and relocates the change directory into a date-prefixed archive folder [src/core/archive.ts:108-130](). This ensures all implementation updates are properly merged, validated, and recorded before a change is marked as complete [test/core/archive.test.ts:108-130]().

Related workflows for adjacent phases include:
- Creating changes: [/opsx:new - Creating Changes]()
- Implementing changes: [/opsx:apply - Implementation]()
- Syncing changes without archiving: [/opsx:sync - Spec Synchronization]()

Sources: [src/core/templates/workflows/archive-change.ts:31-35](), [src/core/archive.ts:108-130](), [test/core/archive.test.ts:108-130]()

---

## Archive Process Overview

The archiving process executes a multi-phase pipeline consisting of validation, semantic merge, and finalization:

1. **Validation Phase:**
   - Validates change proposal metadata and structure using `Validator.validateChange()` [src/core/validation/validator.ts:110-154]().
   - Validates delta-formatted spec files via `Validator.validateChangeDeltaSpecs()` [src/core/validation/validator.ts:175-177]().
   - Checks task completion status through task parsing utilities [src/core/archive.ts:5-5]().

2. **Merge Phase (Semantic Merge):**
   - Discovers affected main specs using `findSpecUpdates()` [src/core/specs-apply.ts:121-162]().
   - Rebuilds and updates specs using `buildUpdatedSpec()` following a strict delta operation order [src/core/specs-apply.ts:168-186]().
   - Evaluates whether capabilities should be written, skipped, or retired via `isRetirableSpec()` [src/core/archive.ts:72-80]().

3. **Finalization Phase:**
   - Writes updated specs or completes retirement [src/core/specs-apply.ts:22-26]().
   - Moves the change directory into `archive/` with a local date prefix using `FileSystemUtils` [src/core/archive.ts:36-36]().

Diagram: Archive Workflow Pipeline
```mermaid
graph TD
    subgraph "Validation Phase"
        V1["Validator.validateChange()"]
        V2["Validator.validateChangeDeltaSpecs()"]
        V3["getTaskProgressForChange()"]
    end

    subgraph "Merge Phase (Semantic Merge)"
        M1["findSpecUpdates()"]
        M2["buildUpdatedSpec()"]
        M3["decideSpecOutcome()"]
        M4["Validator.validateSpecContent()"]
    end

    subgraph "Finalization Phase"
        F1["writeUpdatedSpec() / retireSpec()"]
        F2["FileSystemUtils.moveDirectory()"]
    end

    V1 --> V2
    V2 --> V3
    V3 --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> F1
    F1 --> F2
```
Sources: [src/core/archive.ts:5-80](), [src/core/specs-apply.ts:22-186](), [src/core/validation/validator.ts:110-177]()

---

## Archive Command Implementation & Data Flow

The `ArchiveCommand` class manages the end-to-end execution of the archive workflow. It bridges natural language user intent and markdown artifacts with core engine validators, spec appliers, and file system helpers.

Diagram: Natural Language to Code Entity Space for Archive
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Request /opsx:archive"]
        MarkdownArtifacts["Markdown Artifacts proposal.md, specs/, tasks.md"]
    end

    subgraph "Code Entity Space"
        ArchiveCmd["ArchiveCommand src/core/archive.ts"]
        Val["Validator src/core/validation/validator.ts"]
        Apply["SpecApply src/core/specs-apply.ts"]
        FS["FileSystemUtils src/utils/file-system.js"]
    end

    UserIntent --> ArchiveCmd
    ArchiveCmd -->|reads| MarkdownArtifacts
    ArchiveCmd -->|invokes| Val
    ArchiveCmd -->|invokes| Apply
    ArchiveCmd -->|relocates| FS
```
Sources: [src/core/archive.ts:2-73](), [src/core/specs-apply.ts:8-35](), [src/core/validation/validator.ts:47-53]()

- **`ArchiveCommand`**: Coordinates change loading, pre-flight checks, delta application, and directory archival [src/core/archive.ts:2-73]().
- **`Validator`**: Ensures structural integrity of change proposals, delta specs, and rebuilt main specs [src/core/validation/validator.ts:52-108]().
- **`SpecApply`**: Implements delta discovery and the semantic merge engine (`findSpecUpdates`, `buildUpdatedSpec`) [src/core/specs-apply.ts:121-186]().
- **`FileSystemUtils`**: Handles directory relocation with robust fallback mechanisms [src/core/archive.ts:36-36]().

Sources: [src/core/archive.ts:2-73](), [src/core/specs-apply.ts:121-186](), [src/core/validation/validator.ts:52-177]()

---

## Validation Gates

The archive workflow enforces strict validation gates before committing changes to main specifications.

### 1. Proposal Validation
- Validates `proposal.md` structure and metadata using `Validator.validateChange()` [src/core/validation/validator.ts:110-154]().
- Reports non-blocking warnings while halting on malformed schemas or missing mandatory fields.

### 2. Delta Spec Validation
- Validates delta specs under `changes/<name>/specs/` using `Validator.validateChangeDeltaSpecs()` [src/core/validation/validator.ts:175-177]().
- This gate is **blocking**: validation errors abort the archive process.
- Detects duplicate requirement names, conflicting delta operations, and broken rename pairs [src/core/validation/validator.ts:157-177]().

### 3. Task Progress Check
- Parses `tasks.md` via `getTaskProgressForChange()` to verify completion [src/core/archive.ts:5-5]().
- If uncompleted tasks remain, the user must confirm continuation [src/core/templates/workflows/archive-change.ts:117-121]().
- In non-interactive or JSON modes, incomplete tasks result in an aborted archive workflow.

Sources: [src/core/archive.ts:5-7](), [src/core/validation/validator.ts:110-177](), [src/core/templates/workflows/archive-change.ts:117-121]()

---

## Delta Spec Application Algorithm & Semantic Merge

OpenSpec uses a deterministic semantic merge algorithm to fold change deltas into main specs without blunt overwrites.

### Semantic Merge Operation Order
Delta operations are processed in a strict sequence to maintain document coherence:
1. **`RENAMED`**: Updates requirement headers first so subsequent operations reference correct names.
2. **`REMOVED`**: Deletes specified requirements from the target spec.
3. **`MODIFIED`**: Updates existing requirement descriptions, text, and scenarios.
4. **`ADDED`**: Appends new requirements to the spec [src/core/specs-apply.ts:121-186]().

### Capability Retirement
When a delta removes the final requirement from a spec, the workflow evaluates capability retirement:
- Validated via `isRetirableSpec()` to confirm that no active requirement blocks remain and the structure remains valid [src/core/archive.ts:72-80]().
- Requires explicit declaration via change metadata (`retire_capabilities: true`) [src/core/archive.ts:134-144]().
- Removes the empty spec directory upon successful retirement [src/core/specs-apply.ts:22-26]().

Sources: [src/core/archive.ts:72-144](), [src/core/specs-apply.ts:22-186]()

---

## The Archive Move & File System Operations

After updating and validating main specifications, the workflow finalizes the change by moving its directory.

### Date-Prefixed Archiving
- Targets the archive folder pattern: `YYYY-MM-DD-<changeName>` [src/core/archive.ts:53-57]().
- If a change name already begins with a date prefix, stacking is prevented [src/core/archive.ts:53-57]().
- Uses `formatLocalDate()` to ensure localized timezone date consistency [src/core/archive.ts:4-8]().

### Robust File Movement
- Utilizes `FileSystemUtils.moveDirectory()` to perform atomic directory renames [src/core/archive.ts:36-36]().
- Falls back to copy-and-delete operations on cross-filesystem (`EXDEV`) errors [src/core/archive.ts:36-36]().

Sources: [src/core/archive.ts:4-36](), [test/core/archive.test.ts:124-130]()

---

## CLI Reference

| Flag | Description |
| :--- | :--- |
| `changeName` | (Optional) Name of the change to archive. Prompts interactively if omitted [src/core/templates/workflows/archive-change.ts:43-53](). |
| `-y, --yes` | Skips all confirmation prompts, including task completion warnings [test/core/archive.test.ts:118-119](). |
| `--skip-specs` | Skips applying delta specs to main specs, moving only the change folder [src/core/archive.ts:147-147](). |
| `--no-validate` | Bypasses validation gates such as delta spec and task checks [test/core/archive.test.ts:142-142](). |
| `--json` | Outputs machine-readable JSON and disables interactive prompts [test/core/archive.test.ts:142-142](). |
| `--store <id>` | Targets a standalone OpenSpec store root for multi-repo environments [skills/openspec-archive-change/SKILL.md:16-16](). |

Sources: [src/core/archive.ts:145-153](), [skills/openspec-archive-change/SKILL.md:16-16](), [test/core/archive.test.ts:118-142]()

---

# Page: /opsx:bulk-archive - Batch Operations

# /opsx:bulk-archive - Batch Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/writing-specs.md](docs/writing-specs.md)
- [openspec/specs/opsx-archive-skill/spec.md](openspec/specs/opsx-archive-skill/spec.md)
- [openspec/specs/specs-sync-skill/spec.md](openspec/specs/specs-sync-skill/spec.md)
- [skills/openspec-archive-change/SKILL.md](skills/openspec-archive-change/SKILL.md)
- [skills/openspec-bulk-archive-change/SKILL.md](skills/openspec-bulk-archive-change/SKILL.md)
- [skills/openspec-sync-specs/SKILL.md](skills/openspec-sync-specs/SKILL.md)
- [src/core/templates/workflows/archive-change.ts](src/core/templates/workflows/archive-change.ts)
- [src/core/templates/workflows/bulk-archive-change.ts](src/core/templates/workflows/bulk-archive-change.ts)
- [src/core/templates/workflows/sync-specs.ts](src/core/templates/workflows/sync-specs.ts)
- [test/core/templates/archive-task-progress.test.ts](test/core/templates/archive-task-progress.test.ts)

</details>



This page documents the `/opsx:bulk-archive` slash command, designed to archive multiple completed changes in a single operation within OpenSpec. It covers the command's batch validation behavior, task completion checks, and the agent-driven conflict resolution strategies used when parallel changes affect the same specifications.

For archiving a single change, see page [3.9](). For the overall workflow lifecycle, see [4.4]().

---

## Purpose

The `/opsx:bulk-archive` workflow provides an efficient method to finalize and archive several OpenSpec changes simultaneously. Instead of invoking `/opsx:archive` serially for each change, this command:

- **Discovers** all active (non-archived) changes using the CLI.
- **Validates** each selected change's artifact and task completion status.
- **Guides** the user to select one or more changes to archive.
- **Runs batch validation and conflict detection** to manage overlapping spec modifications intelligently.
- **Executes** the archival process in batch, applying delta specs to main specs via intelligent merges and moving change directories to archive history.

This workflow is typically part of the **expanded workflow** set, enabled under the `custom` profile.

Sources: [src/core/templates/workflows/bulk-archive-change.ts:13-30](), [skills/openspec-bulk-archive-change/SKILL.md:12-16]()

---

## Profile and Installation

The `/opsx:bulk-archive` command is gated behind the custom workflows configuration and not included in the default `core` profile. To activate it:

1. Add `bulk-archive-change` to the workflows array in the global or project configuration.
2. Execute `openspec update` to regenerate relevant skills and commands.

| Profile       | `bulk-archive` Installed? |
|---------------|---------------------------|
| `core` (default)   | No                        |
| `custom` with `bulk-archive` enabled | Yes                       |

Sources: [src/core/templates/workflows/bulk-archive-change.ts:31-35](), [skills/openspec-bulk-archive-change/SKILL.md:2-10]()

---

## Technical Implementation

The bulk archive workflow bridges natural language agent behavior with core CLI functions defined in `src/core/templates/workflows/bulk-archive-change.ts` and `skills/openspec-bulk-archive-change/SKILL.md`.

### Change Discovery and Context Loading

The agent orchestrating `/opsx:bulk-archive` invokes specific discovery routines and CLI instructions:

- Runs `openspec list --json` to retrieve all active changes [skills/openspec-bulk-archive-change/SKILL.md:35-37]().
- Filters out archived changes located under `openspec/changes/archive/`.
- Prompts the user for multi-selection of changes to archive; includes an "All changes" option [skills/openspec-bulk-archive-change/SKILL.md:41-47]().
- Performs an advisory lookup using `openspec instructions archive --change <selected-change> --json` for one change in the batch to gather project-level context and operation guidance [skills/openspec-bulk-archive-change/SKILL.md:50-59](). This lookup is advisory; failure or invalid output does not block the batch.

#### Diagram: Natural Language to Code Entity Space - Discovery & Context

```mermaid
graph TD
    UserOps["User /opsx:bulk-archive"] --> AgentSkill["openspec-bulk-archive-change SKILL.md"]
    AgentSkill --> CLIList["openspec list --json"]
    CLIList --> ActiveChanges["Active Changes Parsed"]
    ActiveChanges --> UserPrompt["Prompt Multi-Select Changes"]
    UserPrompt --> AdvisoryLookup["openspec instructions archive --change <selected-change> --json"]
    AdvisoryLookup --> StatusLoop["openspec status --change <name> --json"]
```

Sources: [src/core/templates/workflows/bulk-archive-change.ts:47-88](), [skills/openspec-bulk-archive-change/SKILL.md:33-74]()

### Task Progress Integration

To validate readiness for archive, the workflow inspects task completion for each change:

- Uses `openspec list --json` output to read task metrics (`totalTasks` and `completedTasks`) for each change [skills/openspec-bulk-archive-change/SKILL.md:77-81]().
- Leverages schema-driven task resolution: task files and globs defined in the schema designate which files count towards task progression [src/core/templates/workflows/bulk-archive-change.ts:105-108]().
- Specifically, counts only proper checkbox marks `[x]` or `[X]` as completed tasks [skills/openspec-bulk-archive-change/SKILL.md:93]().
- Does not infer completeness from artifact state or the presence of a file named `tasks.md` alone [skills/openspec-bulk-archive-change/SKILL.md:92]().
- Warns the user if incomplete tasks remain, requiring explicit confirmation.

#### Table: Task Progress Role

| Component              | Role                                                     |
|-----------------------|----------------------------------------------------------|
| `openspec list`       | Primary source for change list and task completion data. |
| `openspec status`     | Provides detailed artifact statuses and paths.           |
| Custom Task Files     | Contains implementation task checkboxes to track progress according to schema definitions [src/core/templates/workflows/bulk-archive-change.ts:105](). |

Sources: [src/core/templates/workflows/bulk-archive-change.ts:89-110](), [skills/openspec-bulk-archive-change/SKILL.md:75-97](), [test/core/templates/archive-task-progress.test.ts:72-135]()

---

## Batch Archiving Workflow

The runtime processing of `/opsx:bulk-archive` bridges the agent's natural language control with CLI commands and filesystem operations for batch processing.

#### Diagram: Natural Language Space to Code Entity Space - Batch Execution

```mermaid
sequenceDiagram
    participant User as "User"
    participant Agent as "AI Agent (openspec-bulk-archive-change)"
    participant CLI as "openspec CLI (runCLI)"
    participant FS as "Filesystem (node:fs)"

    User->>Agent: "/opsx:bulk-archive"
    Agent->>CLI: "openspec list --json"
    CLI-->>Agent: "Active changes JSON report"
    Agent->>User: "Prompt: Select changes to archive"
    User->>Agent: "Selected change array"
    
    loop For each selected change
        Agent->>CLI: "openspec status --change <name> --json"
        Agent->>FS: "Read delta specs from specs/ directory"
        Agent->>Agent: "Evaluate artifactPaths.specs.existingOutputPaths"
        Agent->>Agent: "Execute semantic merge via sync logic"
        Agent->>CLI: "openspec archive <name>"
        CLI->>FS: "moveDirectory / move change folder to archive/"
    end

    Agent-->>User: "Display bulk archive completion summary"
```

Sources: [src/core/templates/workflows/bulk-archive-change.ts:31-125](), [skills/openspec-bulk-archive-change/SKILL.md:33-120]()

---

## Agentic Conflict Resolution

When multiple changes modify the same specification capability paths concurrently, `/opsx:bulk-archive` resolves conflicts agentically using the following approach:

1. **Conflict Detection**: Identify capabilities touched by two or more selected changes [skills/openspec-bulk-archive-change/SKILL.md:96-120]().
2. **Codebase Investigation**: Search the codebase for evidence of actual implementation (e.g., source files, test coverage) to determine if one, both, or neither change has real effect [skills/openspec-bulk-archive-change/SKILL.md:14-37]().
3. **Resolution Strategy**:
   - If only one change is implemented, sync only that change's specs.
   - If multiple changes are implemented, apply them in chronological order (oldest change first), letting newer changes overwrite.
   - If neither is implemented, skip syncing specs for that capability and display warnings.

#### Diagram: Agentic Conflict Resolution Flow

```mermaid
graph TD
    DetectConflict["Detect Conflict"] --> MultiChange["Multiple changes modify same capability"]
    MultiChange --> SearchCode["Search codebase for implementation evidence"]
    SearchCode --> EvalStatus{"Implementation status?"}
    EvalStatus -- "One change implemented" --> SyncOne["Sync only the implemented change"]
    EvalStatus -- "Multiple implemented" --> SyncChrono["Apply changes chronologically (oldest first)"]
    EvalStatus -- "None implemented" --> SkipSync["Skip spec sync, warn user"]
```

Sources: [src/core/templates/workflows/bulk-archive-change.ts:50-120](), [skills/openspec-bulk-archive-change/SKILL.md:50-120]()

---

## Filesystem and CLI Operations

Once conflict resolution is complete and batch validation passes, the workflow triggers:

- For each change, invokes `openspec archive` to run the single change archive workflow.
- The archive operation:
  - Applies delta specs to main specs by merging (usually via an inline call to `/opsx:sync` logic) [src/core/templates/workflows/bulk-archive-change.ts:19-29]().
  - Moves the change directory to `openspec/changes/archive/YYYY-MM-DD-<change-name>/` [skills/openspec-bulk-archive-change/SKILL.md:119-122]().
- All commands honor the `--store <id>` flag when working with registered OpenSpec stores (standalone repos) [skills/openspec-bulk-archive-change/SKILL.md:16]().
- The agent ensures CLI commands incorporate selected-root flags and store flags consistently through the batch [skills/openspec-bulk-archive-change/SKILL.md:16]().

| Operation                  | Description                                                                                  |
|----------------------------|----------------------------------------------------------------------------------------------|
| Spec Sync                  | Intelligent merging of delta specs into main specs (`/opsx:sync` inline or command invocation) [src/core/templates/workflows/bulk-archive-change.ts:19-23]() |
| Directory Relocation       | Move change folder to archive directory with date-prefixed name [skills/openspec-bulk-archive-change/SKILL.md:119-122]() |
| Store-aware CLI Arguments  | Append `--store` flag for commands on standalone stores [skills/openspec-bulk-archive-change/SKILL.md:16]() |

Sources: [src/core/templates/workflows/bulk-archive-change.ts:19-29](), [skills/openspec-bulk-archive-change/SKILL.md:16-20]()

---

## Comparison: Single Archive vs Bulk Archive

| Feature                 | `/opsx:archive` (Single)                        | `/opsx:bulk-archive` (Batch)                           |
|-------------------------|------------------------------------------------|-------------------------------------------------------|
| Target                  | One specific change                             | Multiple changes selected interactively [skills/openspec-bulk-archive-change/SKILL.md:41-47]() |
| Selection Prompt        | Auto-select if unambiguous, else prompt user [skills/openspec-archive-change/SKILL.md:33-40]() | Always multi-select prompt; includes "All changes" [skills/openspec-bulk-archive-change/SKILL.md:41-47]() |
| Conflict Handling       | Individual sync; no parallel conflict logic    | Agent-driven conflict detection and resolution workflow [skills/openspec-bulk-archive-change/SKILL.md:14-15]() |
| Execution Flow          | Single `openspec archive` command               | Run batch validation & then sequential `openspec archive` commands |
| Task Completion Check   | CLI task lookup for one change [skills/openspec-archive-change/SKILL.md:86-94]() | Consolidated task checks on all selected changes [skills/openspec-bulk-archive-change/SKILL.md:75-109]() |

Sources: [src/core/templates/workflows/bulk-archive-change.ts:31-125](), [skills/openspec-bulk-archive-change/SKILL.md:41-109]()

---

## Usage Example

### 1. Change Selection Prompt

The agent retrieves the active changes and asks the user:

```text
I found the following active changes. Which ones would you like to archive?
[ ] auth-provider-fix (spec-driven)
[ ] api-v2-endpoints (spec-driven)
[ ] [All changes]
```

Sources: [skills/openspec-bulk-archive-change/SKILL.md:35-48]()

### 2. Batch Status Screening

Prior to execution, the agent compiles a summary table indicating artifact completion, task progress, spec delta count, conflicts, and overall readiness.

Example summary markdown table:

```markdown
| Change             | Artifacts | Tasks | Specs   | Conflicts | Status |
|--------------------|-----------|-------|---------|-----------|--------|
| auth-provider-fix  | Done      | 5/5   | 1 delta | auth (!)  | Ready* |
| api-v2-endpoints   | Done      | 3/3   | 2 delta | None      | Ready  |
```

Sources: [skills/openspec-bulk-archive-change/SKILL.md:75-125]()

### 3. Archival Execution

For each approved change in the batch, the agent runs:

```bash
openspec archive "auth-provider-fix"
```

This triggers the delta spec sync and eventual move to the archive folder.

Sources: [src/core/templates/workflows/bulk-archive-change.ts:13-30]()

---

# Summary

The `/opsx:bulk-archive` workflow enhances OpenSpec's ability to manage multiple completed changes efficiently by batch processing archivals with thorough validation and AI-driven conflict resolution. It seamlessly integrates CLI queries, filesystem moves, and intelligent spec merging to finalize changes safely in parallel development environments.

Sources: [src/core/templates/workflows/bulk-archive-change.ts:13-30](), [skills/openspec-bulk-archive-change/SKILL.md:12-16]()

---

# Appendices

### Key Functions and Templates

- **Skill Template Export**: `getBulkArchiveChangeSkillTemplate()` provides the skill instructions and metadata defining the `/opsx:bulk-archive` workflow behavior.  
  Defined in: [src/core/templates/workflows/bulk-archive-change.ts:31-35]()

- **Skill Definition File**: The `openspec-bulk-archive-change/SKILL.md` file documents full workflow instructions for the AI agent and CLI interaction.  
  Located at: [skills/openspec-bulk-archive-change/SKILL.md:1-10]()

Sources:  
- [src/core/templates/workflows/bulk-archive-change.ts:31-35]()  
- [skills/openspec-bulk-archive-change/SKILL.md:1-10]()  
- [test/core/templates/archive-task-progress.test.ts:31-33]()

---

# Page: /opsx:onboard - Learning Workflow

# /opsx:onboard - Learning Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/openspec-apply-change/SKILL.md](skills/openspec-apply-change/SKILL.md)
- [skills/openspec-onboard/SKILL.md](skills/openspec-onboard/SKILL.md)
- [src/commands/workflow/instructions.ts](src/commands/workflow/instructions.ts)
- [src/commands/workflow/shared.ts](src/commands/workflow/shared.ts)
- [src/core/onboarding-commands.ts](src/core/onboarding-commands.ts)
- [src/core/templates/workflows/apply-change.ts](src/core/templates/workflows/apply-change.ts)
- [src/core/templates/workflows/onboard.ts](src/core/templates/workflows/onboard.ts)
- [test/commands/artifact-workflow.test.ts](test/commands/artifact-workflow.test.ts)
- [test/core/onboarding-commands.test.ts](test/core/onboarding-commands.test.ts)

</details>



## Purpose and Scope

The `/opsx:onboard` workflow provides a guided, interactive tutorial designed to teach new users how to perform a complete OpenSpec change cycle. It combines a narrated walkthrough with hands-on real work in the user's codebase. This learning workflow integrates preflight checks via shell execution, interactive tutorials for task selection and exploration, and step-wise artifact creation and implementation guidance.

Unlike production workflows (e.g., `src/core/templates/workflows/new-change.ts` or `src/core/templates/workflows/continue-change.ts`), the onboard workflow is explicitly pedagogical, enabling users to internalize the OPSX methodology through real demonstration rather than static documentation.

Sources: [src/core/templates/workflows/onboard.ts:1-82](), [skills/openspec-onboard/SKILL.md:1-144]()

---

## Overview

The onboard workflow's key characteristics compared to production workflows:

| Aspect               | Production Workflows                      | Onboard Workflow                                  |
|----------------------|------------------------------------------|--------------------------------------------------|
| **Purpose**          | Create and manage real development changes | Teach OpenSpec through a guided cycle            |
| **Duration**         | Variable (hours to days)                  | Approximately 15-20 minutes                       |
| **Structure**        | Artifact-driven progression               | Phase-driven, sequential learning phases         |
| **AI Interaction**   | Command-driven via CLI commands           | Narrative step-by-step assistant interaction     |
| **Output**           | Actual specification and change artifacts | Learning artifacts placed in the user's repo     |
| **Preflight Checks** | Business rules and schema compliance      | Validates CLI installation, project readiness    |

The onboard process enables users to explore their codebase for small tasks, choose a manageable work item, and proceed through creating a change, constructing all artifacts (`proposal.md`, `specs/`, `design.md`, `tasks.md`), implementing tasks, and finally archiving the change.

Sources: [src/core/templates/workflows/onboard.ts:18-133](), [skills/openspec-onboard/SKILL.md:29-143]()

---

## Skill and Command Template Architecture

The onboarding workflow is exposed to AI tools via universal skills (`SKILL.md`) and tool-specific command templates generated from `src/core/templates/workflows/onboard.ts` [src/core/templates/workflows/onboard.ts:1-82]().

### Diagram: Template Generation Space Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["UserOnboardingRequest"]
        CommandSlash["SlashCommandInput"]
    end

    subgraph "CodeEntitySpace"
        Module["src/core/templates/workflows/onboard.ts"]
        Func["getOnboardSkillTemplate()"]
        SkillFile["skills/openspec-onboard/SKILL.md"]
        CmdAdapter["CommandAdapterRegistry"]
    end

    UserReq -->|"triggers"| SkillFile
    CommandSlash -->|"invokes"| CmdAdapter
    Module -->|"defines"| Func
    Func -->|"exports"| SkillFile
    CmdAdapter -->|"formats"| SkillFile

    classDef default stroke:#000,fill:#fff;
```
Sources: [src/core/templates/workflows/onboard.ts:8-82]()

---

## Preflight Checks

The onboard workflow begins with essential environment validations implemented via shell evaluation to ensure that the user can successfully complete the tutorial.

### Key Preflight Validations

1. **OpenSpec CLI Availability**  
   Uses shell commands to check if the `openspec` CLI is installed and accessible via `src/core/templates/workflows/onboard.ts` instructions [src/core/templates/workflows/onboard.ts:93-108]().  
   ```bash
   openspec --version 2>&1 || echo "CLI_NOT_INSTALLED"
   ```
2. **Stop and Notify If Not Installed**  
   If the CLI is missing, the onboarding session halts and prompts the user to install the CLI before continuing.

Sources: [src/core/templates/workflows/onboard.ts:29-42](), [skills/openspec-onboard/SKILL.md:29-45]()

---

## Tutorial Phases

The onboard workflow is structured as a multi-phase, interactive tutorial:

- **Phase 1: Welcome**: Introduces the full change cycle (~15-20 minutes) [skills/openspec-onboard/SKILL.md:47-68]().
- **Phase 2: Task Selection**: Scans codebase annotations (`TODO`, `FIXME`, missing error handling, type issues) via `src/core/templates/workflows/onboard.ts` logic [skills/openspec-onboard/SKILL.md:71-143]().
- **Phase 3: Explore Demo**: Introduces explore mode (`/opsx:explore`) [skills/openspec-onboard/SKILL.md:146-150]().
- **Phase 4: Create the Change**: Executes `openspec new change "<change-name>"` via the CLI interface.
- **Phases 5-8: Artifact Generation**: Builds `proposal.md`, `specs/`, `design.md`, and `tasks.md`.
- **Phase 9: Implementation and Archive**: Introduces `/opsx:apply` and completes the cycle via `/opsx:archive`.

Sources: [src/core/templates/workflows/onboard.ts:46-246](), [skills/openspec-onboard/SKILL.md:47-240]()

---

## Onboarding Command Discovery and Profile Awareness

OpenSpec supports multiple workflow profiles managed by `src/core/onboarding-commands.ts` [src/core/onboarding-commands.ts:1-83](). The onboarding workflow tailors its command hints to the user's installed profiles using functions like `getOnboardingCommands()` [src/core/onboarding-commands.ts:48-53]() and `formatOptionalWorkflowsNote()` [src/core/onboarding-commands.ts:64-83]().

Sources: [src/core/onboarding-commands.ts:34-50](), [test/core/onboarding-commands.test.ts:9-30]()

---

## Implementation Architecture

### Diagram: Execution Flow and Subsystems
```mermaid
graph LR
    subgraph "NaturalLanguageLayer"
        NLPrompt["UserNarrationHandler"]
    end

    subgraph "CodeEntitySpace"
        OnboardMod["src/core/templates/workflows/onboard.ts"]
        CmdRegistry["src/core/onboarding-commands.ts"]
        CLIExec["openspecCLI"]
        FSStore["FileSystemStore"]
    end

    NLPrompt -->|"executes"| OnboardMod
    OnboardMod -->|"queries"| CmdRegistry
    CmdRegistry -->|"dispatches"| CLIExec
    CLIExec -->|"mutates"| FSStore

    classDef default stroke:#000,fill:#fff;
```
Sources: [src/core/onboarding-commands.ts:45-50](), [src/core/templates/workflows/onboard.ts:70-170](), [skills/openspec-onboard/SKILL.md:72-143]()

---

## Usage Pattern Summary

1. User triggers `/opsx:onboard`.
2. Preflight validates CLI status.
3. Codebase analysis identifies actionable targets.
4. Step-by-step artifact creation (`proposal.md`, `specs/`, `design.md`, `tasks.md`).
5. Execution of `/opsx:apply` and `/opsx:archive`.

Sources: [src/core/templates/workflows/onboard.ts:73-170]()

---

# Page: /opsx:propose - One-Step Proposal

# /opsx:propose - One-Step Proposal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/openspec-continue-change/SKILL.md](skills/openspec-continue-change/SKILL.md)
- [skills/openspec-ff-change/SKILL.md](skills/openspec-ff-change/SKILL.md)
- [skills/openspec-propose/SKILL.md](skills/openspec-propose/SKILL.md)
- [src/core/templates/workflows/continue-change.ts](src/core/templates/workflows/continue-change.ts)
- [src/core/templates/workflows/ff-change.ts](src/core/templates/workflows/ff-change.ts)
- [src/core/templates/workflows/propose.ts](src/core/templates/workflows/propose.ts)
- [test/core/templates/propose.test.ts](test/core/templates/propose.test.ts)

</details>



This page documents the `/opsx:propose` slash command: what it does, how it works, what it produces, and how it is implemented in the codebase. `/opsx:propose` is the default entry point to the OpenSpec change workflow, bundling change creation and full artifact generation into a single operation.

For the step-by-step equivalent using separate commands, see the `/opsx:new` (page 3.3), `/opsx:continue` (page 3.4), and `/opsx:ff` (page 3.5) commands. For the overall workflow lifecycle, see the Workflow Overview (page 3.1).

---

## Purpose and Scope

`/opsx:propose` is a core profile action designed to streamline change creation and planning into a single step. It performs the following operations:

1. **Creates a new change directory** under the project or store path via `openspec new change "<name>"` [skills/openspec-propose/SKILL.md:97-105](), [src/core/templates/workflows/propose.ts:92-105]().
2. **Loads project context and metadata** from `.openspec.yaml` and project config [skills/openspec-propose/SKILL.md:56-65](), [src/core/templates/workflows/propose.ts:72-81]().
3. **Generates all planning artifacts** in dependency order by dynamically querying the CLI via `status` and `instructions` commands [skills/openspec-propose/SKILL.md:107-115](), [src/core/templates/workflows/propose.ts:107-115]().
4. **Enforces the planning boundary**, explicitly prohibiting code modification or implementation until the user explicitly initiates the `/opsx:apply` workflow [skills/openspec-propose/SKILL.md:14-24](), [src/core/templates/workflows/propose.ts:39-49]().

Sources: `[skills/openspec-propose/SKILL.md:1-24]()`, `[src/core/templates/workflows/propose.ts:33-50]()`

---

## Syntax

```text
/opsx:propose [change-name-or-description]
```

| Argument | Required | Description |
|---|---|---|
| `change-name-or-description` | No | Kebab-case folder name or plain-language description. If plain language is provided, the AI derives a kebab-case name. |

**Examples:**

```text
/opsx:propose add-dark-mode
/opsx:propose "add JWT authentication to the mobile API"
```

The AI agent derives a kebab-case name (e.g., "add user authentication" → `add-user-auth`) before invoking the underlying CLI commands [skills/openspec-propose/SKILL.md:41-51](), [src/core/templates/workflows/propose.ts:57-68]().

Sources: `[skills/openspec-propose/SKILL.md:41-51]()`, `[src/core/templates/workflows/propose.ts:57-68]()`

---

## What It Produces

After a successful run, the following directory structure and files are generated (using the default `spec-driven` schema):

```text
openspec/changes/<change-name>/
├── .openspec.yaml        # Schema reference and change metadata
├── proposal.md           # Intent, scope, and approach (what & why)
├── specs/
│   └── <capability-path>/
│       └── spec.md       # Delta spec defining requirements
├── design.md             # Technical architecture and approach (how)
└── tasks.md              # Implementation checklist with [ ] checkboxes
```

Sources: `[skills/openspec-propose/SKILL.md:16-22]()`, `[src/core/templates/workflows/propose.ts:41-47]()`

---

## Comparison to Expanded Workflow Commands

| Operation | Default (`core` profile) | Expanded Workflow (`custom` profile) |
|---|---|---|
| Create change + all artifacts | `/opsx:propose` | `/opsx:new` then `/opsx:ff` |
| Create change only (scaffold) | — | `/opsx:new` |
| Create one artifact at a time | — | `/opsx:continue` |
| All artifacts at once (existing change) | — | `/opsx:ff` |

Sources: `[skills/openspec-propose/SKILL.md:12-22]()`, `[skills/openspec-ff-change/SKILL.md:1-12]()`, `[src/core/templates/workflows/propose.ts:33-50]()`

---

## Execution Flow

The propose workflow executes a deterministic loop driven by CLI queries (`openspec status` and `openspec instructions`) to ensure artifacts are created strictly in dependency order.

Diagram: Propose Workflow Execution Flow
```mermaid
graph TD
    NL[""NaturalLanguageInput""] --> AI[""openspec-propose""]
    AI --> SKILL[""SKILL.md""]
    SKILL --> CLI_NEW[""openspec new change""]
    CLI_NEW --> CLI_STATUS[""openspec status --json""]
    CLI_STATUS --> PARSE[""ParseRequiresGraph""]
    PARSE --> CLI_INSTR[""openspec instructions --json""]
    CLI_INSTR --> WRITE[""WriteArtifactToDisk""]
    WRITE --> LOOP[""RepeatUntilComplete""]
    LOOP --> CLI_STATUS
    LOOP --> APPLY[""StopAtPlanningBoundary""]
```

Sources: `[skills/openspec-propose/SKILL.md:43-115]()`, `[src/core/templates/workflows/propose.ts:59-115]()`

---

## Artifact Dependency Graph Logic

The `propose` workflow relies on the dependency graph engine to sequence generation:

1. **Dependency Order:** Artifacts are created only when their prerequisite dependencies show `status: "ready"` [skills/openspec-propose/SKILL.md:83-87](), [src/core/templates/workflows/propose.ts:72-85]().
2. **Transitive Closure:** The engine traverses all reachable nodes starting from `applyRequires` through `requires` edges [skills/openspec-propose/SKILL.md:106-108](), [src/core/templates/workflows/propose.ts:100-112]().
3. **Existence Verification:** File existence is validated directly on disk rather than relying solely on cached status flags [skills/openspec-propose/SKILL.md:109-112](), [src/core/templates/workflows/propose.ts:113-118]().

### Spec-Driven Schema Artifact Dependency Chain

Diagram: Spec-Driven Artifact Dependency Chain
```mermaid
graph LR
    PROP[""proposal.md""] --> SPECS[""specs/<capability>/spec.md""]
    PROP --> DES[""design.md""]
    SPECS --> TASKS[""tasks.md""]
    DES --> TASKS[""tasks.md""]
```

Sources: `[skills/openspec-propose/SKILL.md:72-117]()`, `[src/core/templates/workflows/propose.ts:72-117]()`

---

## Instructions and Context Injection

Before drafting an artifact, the AI queries the CLI for runtime constraints:

```bash
openspec instructions <artifact-id> --change "<name>" --json
```

| Field | Purpose |
|---|---|
| `context` | Project background and tech stack constraints from `openspec/config.yaml` |
| `rules` | Artifact-specific rules keyed by artifact ID |
| `template` | Markdown scaffold for the output file |
| `instruction` | Authoritative guidance for content drafting |
| `dependencies`| Completed dependent artifacts required for context |

The AI must not copy `context` or `rules` verbatim into generated files; they act as read-only constraints [skills/openspec-propose/SKILL.md:90-105](), [src/core/templates/workflows/propose.ts:72-91]().

Sources: `[skills/openspec-propose/SKILL.md:90-105]`, `[src/core/templates/workflows/propose.ts:72-91]()`

---

## Implementation Details

The `/opsx:propose` workflow is defined in code via template generation functions and markdown skill definitions:

- **Skill Template Function:** `getOpsxProposeSkillTemplate()` defined in `src/core/templates/workflows/propose.ts` [src/core/templates/workflows/propose.ts:33-123]().
- **Command Template Function:** `getOpsxProposeCommandTemplate()` defined in `src/core/templates/workflows/propose.ts` [src/core/templates/workflows/propose.ts:126-140]().
- **Authoritative Skill File:** `skills/openspec-propose/SKILL.md` [skills/openspec-propose/SKILL.md:1-174]().
- **Parity Testing:** Verified via `test/core/templates/propose.test.ts` and `test/core/templates/skill-templates-parity.test.ts` [test/core/templates/propose.test.ts:1-153]().

Sources: `[src/core/templates/workflows/propose.ts:1-140]()`, `[test/core/templates/propose.test.ts:1-153]()`

---

## Summary Diagram: Natural Language Space to Code Entity Flow for `/opsx:propose`

Diagram: Natural Language to Code Entity Space for Propose
```mermaid
graph TD
    NL[""UserInputPropose""] --> AI[""AgentProcess""]
    AI --> SKILL_FILE[""skills/openspec-propose/SKILL.md""]
    AI --> WORKFLOW_TS[""src/core/templates/workflows/propose.ts""]
    WORKFLOW_TS --> CLI_NEW[""openspec new change <name>""]
    CLI_NEW --> CLI_STATUS[""openspec status --json""]
    CLI_STATUS --> CLI_INSTR[""openspec instructions --json""]
    CLI_INSTR --> FS[""openspec/changes/<name>/""]
    FS --> ARTIFACTS[""proposal.md, specs/, design.md, tasks.md""]
    ARTIFACTS --> NEXT[""apply workflow""]
```

Sources: `[skills/openspec-propose/SKILL.md:1-174]()`, `[src/core/templates/workflows/propose.ts:1-140]()`

---

# Page: /opsx:update - Revising Artifacts

# /opsx:update - Revising Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/specs/opsx-verify-skill/spec.md](openspec/specs/opsx-verify-skill/spec.md)
- [skills/openspec-update-change/SKILL.md](skills/openspec-update-change/SKILL.md)
- [skills/openspec-verify-change/SKILL.md](skills/openspec-verify-change/SKILL.md)
- [src/core/templates/workflows/update-change.ts](src/core/templates/workflows/update-change.ts)
- [src/core/templates/workflows/verify-change.ts](src/core/templates/workflows/verify-change.ts)
- [test/core/templates/update-change.test.ts](test/core/templates/update-change.test.ts)
- [test/core/templates/verify-change-delta-operations.test.ts](test/core/templates/verify-change-delta-operations.test.ts)
- [test/core/templates/verify-change.test.ts](test/core/templates/verify-change.test.ts)

</details>



## Purpose and Scope

This page documents the `/opsx:update` workflow in OpenSpec (`openspec-update-change`), which is designed for revising existing planning artifacts of an OpenSpec change. Unlike the `/opsx:continue` and `/opsx:ff` workflows that focus on creating new artifacts or generating planning artifacts in bulk, `/opsx:update` carefully updates and reconciles a change’s already established artifacts without creating new missing ones or editing implementation code.

Sources: `[skills/openspec-update-change/SKILL.md:1-12](), [src/core/templates/workflows/update-change.ts:76-80]()`

---

## Overview and Schema-Driven Resolution

OpenSpec models each change as a directed acyclic graph (DAG) of planning artifacts (e.g., proposal, design, specs, tasks) defined by the active schema's `artifactIds` and their dependencies. The OpenSpec CLI command:

```bash
openspec status --change "<name>" --json
```

reports each artifact's status (`done`, `ready`, `blocked`, `skipped`), and provides critical path information:

- `artifactPaths.<artifactId>.existingOutputPaths`: the concrete files on disk representing that artifact (for glob artifacts, this is an array of fully resolved files).
- `artifactPaths.<artifactId>.resolvedOutputPath`: the declared output path (usually a glob pattern for multi-file artifacts).
- Additional contextual info such as `schemaName`, `isPlanningComplete`, paths like `changeRoot` and `planningHome`.

Updating a change therefore requires working with the actual files reported in `existingOutputPaths`. For glob patterns, writing to the glob itself (`resolvedOutputPath`) is prohibited, as it is not a concrete file.

### Key Characteristics

- **Revise existing planning artifacts only:** Does not create new artifacts or files that do not yet exist.
- **Never update implementation code:** Suggest `/opsx:apply` for code-level changes implied by plan revisions.
- **Bidirectional coherence review:** An edit to any artifact triggers checking all others for consistency, upstream and downstream.
- **Schema-driven operation:** Uses the active schema's artifact IDs and CLI-reported paths.
- **Explicit user confirmations:** All edits are proposed and confirmed one artifact at a time.

Sources: `[skills/openspec-update-change/SKILL.md:29-61](), [src/core/templates/workflows/update-change.ts:108-121]()`

---

## Distinction from /opsx:continue and /opsx:ff

| Aspect | /opsx:update | /opsx:continue | /opsx:ff (Fast-Forward) |
|---|---|---|---|
| Purpose | Revise existing artifacts; keep coherent | Create the next new artifact(s) | Generate planning artifacts all at once |
| Artifact creation | NO; edits only existing outputs | YES; creates artifacts as ready | YES; generates many artifacts in bulk |
| Handling missing artifacts | Point to `openspec instructions` to create | Creates missing, ready artifacts | Creates all artifacts possible from start |
| Handles code changes | NO; points to `/opsx:apply` | NO; points to `/opsx:apply` after planning | NO; implementation manually after planning |
| Branching on artifact IDs | NO; reads from CLI status output | NO; reads from CLI status output | NO; reads from CLI status output |
| Editing implementation code | NEVER | NEVER | NEVER |
| Interaction style | Revises coherently on user request with confirmations | Moves work forward incrementally | Fast completes planning artifacts |

Sources: `[skills/openspec-update-change/SKILL.md:29-48](), [src/core/templates/workflows/update-change.ts:18-68]()`

---

## Workflow Steps in Detail

1. **Select the change:**
   - If an explicit change name is supplied, use it.
   - Otherwise, infer from conversation context or auto-select if only one active change exists.
   - If ambiguous, run `openspec list --json` and present the top few most recently modified active changes for user selection.
   - Announce which change is selected and how to override.

2. **Get the change's artifacts:**
   - Run `openspec status --change "<name>" --json`.
   - Parse `schemaName`, `artifacts`, `isPlanningComplete`, and `artifactPaths` (`existingOutputPaths` vs `resolvedOutputPath`).

3. **Understand the request:**
   - Specific revision ("the design now uses X") serves as the starting edit.
   - General "update" or "make this coherent" prompts invoke a full coherence review across existing artifacts.

4. **Read and reconcile:**
   - Read targeted and related artifacts, drafting edits in conversation without writing directly to disk.
   - Check every existing artifact against the drafted edit bidirectionally (upstream or downstream).
   - Note inconsistencies or missing pieces; point to instructions for missing files rather than fabricating them.

5. **Confirm and apply, one artifact at a time:**
   - Perform all artifact writes in this step only.
   - Show proposed revisions and rationale; write only after explicit user confirmation.
   - Use `openspec instructions "<artifact-id>" --change "<name>" --json` when substantial rewrites require rule references.

6. **Point to the next step:**
   - Suggest `/opsx:continue` for missing artifacts, `/opsx:apply` for carrying plan deltas into code, or `/opsx:archive` when fully completed.

Sources: `[skills/openspec-update-change/SKILL.md:33-108](), [src/core/templates/workflows/update-change.ts:92-140]()`

---

## Architecture and Data Flow

The `/opsx:update` workflow is powered by the skill template defined in `src/core/templates/workflows/update-change.ts` and rendered by `getUpdateChangeSkillTemplate()`. It relies exclusively on CLI queries (`openspec list --json`, `openspec status --change <id> --json`, and `openspec instructions <artifact> --change <id> --json`) to retrieve dynamic execution metadata rather than hardcoding paths or artifact names.

### Diagram: Natural Language Workflow to Code Entities (Bridge 1)

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace
    NL1["/opsx:update invocation"]
    NL2["Select active change"]
    NL3["Reconcile artifacts bidirectionally"]
    NL4["Confirm one-by-one"]
  end

  subgraph CodeEntitySpace
    CE1["getUpdateChangeSkillTemplate()"]
    CE2["openspec list --json"]
    CE3["openspec status --change <id> --json"]
    CE4["artifactPaths.existingOutputPaths"]
    CE5["openspec instructions <id> --change <id> --json"]
  end

  NL1 --> CE1
  NL2 --> CE2
  NL2 --> CE3
  CE3 --> CE4
  NL3 --> CE4
  NL4 --> CE5

  classDef default stroke:#000,fill:none;
```
Sources: `[src/core/templates/workflows/update-change.ts:76-120](), [skills/openspec-update-change/SKILL.md:14-61]()`

### Diagram: Execution Data Flow and Write Control (Bridge 2)

```mermaid
flowchart TB
  subgraph InputLayer
    I1["User update prompt"]
    I2["Stored change name"]
  end

  subgraph CLIQueryEngine
    Q1["openspec list --json"]
    Q2["openspec status --change <name> --json"]
  end

  subgraph DecisionAndReconciliation
    R1["Bidirectional check against existingOutputPaths"]
    R2["User confirmation gate"]
  end

  subgraph FileSystemStorage
    FS1["Write to existingOutputPaths concrete files"]
  end

  I1 --> Q1
  I2 --> Q2
  Q1 --> Q2
  Q2 --> R1
  R1 --> R2
  R2 --> FS1

  classDef default stroke:#000,fill:none;
```
Sources: `[skills/openspec-update-change/SKILL.md:33-108](), [src/core/templates/workflows/update-change.ts:108-140]()`

---

## Regression Guardrails and Testing

To prevent regressions such as Issue `#1836` (where an agent prematurely wrote modifications during step 4 rather than waiting for step 5 confirmations), automated test suites in `test/core/templates/update-change.test.ts` strictly validate template instructions.

- **Write Isolation:** Only step 5 is authorized to execute writes or apply changes.
- **Regex Enforcement:** Tests check against write verbs (`write`, `apply`, `commit`, `save`, `persist`), consent bypass phrases, and imperatively phrased edits outside step 5.
- **No Name-Based Branching:** The workflow dynamically reads artifact structures via `openspec status` rather than hardcoding names like `proposal`, `specs`, or `design`.

Sources: `[test/core/templates/update-change.test.ts:30-140]()`

---

# Page: Dynamic Instruction Generation

# Dynamic Instruction Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-contract.md](docs/agent-contract.md)
- [openspec/specs/instruction-loader/spec.md](openspec/specs/instruction-loader/spec.md)
- [skills/openspec-apply-change/SKILL.md](skills/openspec-apply-change/SKILL.md)
- [skills/openspec-onboard/SKILL.md](skills/openspec-onboard/SKILL.md)
- [src/commands/workflow/instructions.ts](src/commands/workflow/instructions.ts)
- [src/commands/workflow/shared.ts](src/commands/workflow/shared.ts)
- [src/commands/workflow/status.ts](src/commands/workflow/status.ts)
- [src/core/artifact-graph/instruction-loader.ts](src/core/artifact-graph/instruction-loader.ts)
- [src/core/change-status-policy.ts](src/core/change-status-policy.ts)
- [src/core/templates/skill-templates.ts](src/core/templates/skill-templates.ts)
- [src/core/templates/workflows/apply-change.ts](src/core/templates/workflows/apply-change.ts)
- [src/core/templates/workflows/onboard.ts](src/core/templates/workflows/onboard.ts)
- [test/commands/artifact-workflow.test.ts](test/commands/artifact-workflow.test.ts)
- [test/commands/status-all.test.ts](test/commands/status-all.test.ts)
- [test/commands/store-action-context.test.ts](test/commands/store-action-context.test.ts)
- [test/core/artifact-graph/instruction-loader.test.ts](test/core/artifact-graph/instruction-loader.test.ts)

</details>



## Purpose and Scope

This page explains how OpenSpec assembles enriched instructions dynamically for AI agents needing to create or update specific artifacts as part of change workflows. It details how instructions are composed from schema templates, project context, and artifact-specific rules via a three-layer architecture, and how real-time CLI state queries integrate dependency tracking and artifact completion status.

Sources: [src/commands/workflow/instructions.ts:1-190](), [src/core/artifact-graph/instruction-loader.ts:1-188]()

---

## Overview

When an AI assistant or user invokes the `openspec instructions` CLI command (`instructionsCommand`) with an artifact identifier and a change name (e.g., `openspec instructions proposal --change add-feature`), the system executes a sequence of resolution and graph-loading steps:

- Resolves the schema governing the change (either explicitly via options or from metadata/config files).
- Loads the `ArtifactGraph` for the change's schema using `loadChangeContext` [src/core/artifact-graph/instruction-loader.ts:50-75]().
- Scans the change directory to detect completed artifacts via `detectCompleted` [src/core/artifact-graph/instruction-loader.ts:5-10]().
- Reads the project configuration (`readProjectConfig`) to incorporate project background `context` and per-artifact `rules` for AI constraints [src/core/artifact-graph/instruction-loader.ts:108-111]().
- Loads the artifact template content using `loadTemplate` [src/core/artifact-graph/instruction-loader.ts:37-45]().
- Collects dependency status and unlock mappings (`DependencyInfo`) to indicate blocking items [src/core/artifact-graph/instruction-loader.ts:140-151]().
- Assembles upstream store references via `assembleReferenceIndex` when declared [src/core/artifact-graph/instructions.ts:100-104]().
- Applies dynamic skip logic such as `skip_specs` affecting spec-related artifacts [src/core/artifact-graph/instruction-loader.ts:120-136]().

Sources: [src/commands/workflow/instructions.ts:114-186](), [src/core/artifact-graph/instruction-loader.ts:50-126]()

---

## Three-Layer Instruction Assembly Architecture

Instruction generation combines data from three distinct architectural layers into the final `ArtifactInstructions` structure [src/core/artifact-graph/instruction-loader.ts:87-126]().

### Diagram: Three-Layer Instruction Assembly

```mermaid
flowchart LR
  subgraph SchemaLayer["Schema Layer"]
    S1["schema.yaml"]
    S2["templates_dir"]
    S3["Artifact[]"]
  end

  subgraph ConfigLayer["Project Configuration Layer"]
    C1["ProjectConfig.context"]
    C2["ProjectConfig.rules"]
    C3["ReferenceIndexEntry[]"]
  end

  subgraph GraphLayer["Change Graph & Filesystem State"]
    G1["ArtifactGraph"]
    G2["CompletedSet"]
    G3["DependencyInfo[]"]
  end

  S1 --> O1["instruction"]
  S2 --> O2["template"]
  S3 --> O3["outputPath"]
  C1 --> O4["context"]
  C2 --> O5["rules"]
  C3 --> O6["references"]
  G1 --> O7["dependencies"]
  G2 --> O7
  G3 --> O8["unlocks"]

  subgraph OutputPacket["ArtifactInstructions"]
    O1
    O2
    O3
    O4
    O5
    O6
    O7
    O8
  end
```

Sources: [src/core/artifact-graph/instruction-loader.ts:87-126](), [src/commands/workflow/instructions.ts:141-171]()

---

## Component Breakdown

### 1. Schema Layer

- **`schema.yaml`** defines artifacts containing:
  - `id`: unique identifier (e.g., `"proposal"`, `"design"`).
  - `generates`: output file paths or glob patterns (e.g., `proposal.md`, `specs/**/*.md`).
  - `description`: artifact summary.
  - `instruction`: writing guidance.
  - `template`: template markdown file name.
  - `requires`: prerequisite artifact IDs.

- Templates reside under schemas and are loaded via `loadTemplate(schemaName, templateName, projectRoot)`, throwing a `TemplateLoadError` on failure [src/core/artifact-graph/instruction-loader.ts:37-45](), [test/core/artifact-graph/instruction-loader.test.ts:37-47]().

Sources: [src/core/artifact-graph/instruction-loader.ts:37-45](), [test/core/artifact-graph/instruction-loader.test.ts:37-62]()

---

### 2. Project Configuration Layer

- Project configuration (`openspec/config.yaml`) provides:
  - `context`: background information and global constraints for the AI agent [src/core/artifact-graph/instruction-loader.ts:108-111]().
  - `rules`: artifact-specific constraints (`ProjectConfig`) [src/core/artifact-graph/instruction-loader.ts:110-111]().
  - `references`: store declarations parsed into `ReferenceIndexEntry[]` [src/core/artifact-graph/instruction-loader.ts:112-113]().

Sources: [src/core/artifact-graph/instruction-loader.ts:108-113](), [src/commands/workflow/instructions.ts:88-112]()

---

### 3. Change Graph and Filesystem State Layer

- `loadChangeContext` constructs the `ArtifactGraph` and determines completion state (`CompletedSet`) by inspecting filesystem outputs against `generates` patterns [src/core/artifact-graph/instruction-loader.ts:5-75]().
- `generateInstructions` computes dependency completion status (`DependencyInfo`) and unlock lists [src/core/artifact-graph/instruction-loader.ts:140-151]().
- When `skip_specs` is declared in `.openspec.yaml`, spec-related artifacts are marked skipped and handled with appropriate warnings [src/core/artifact-graph/instruction-loader.ts:120-136]().

Sources: [src/core/artifact-graph/instruction-loader.ts:50-75](), [src/core/artifact-graph/instruction-loader.ts:120-151]()

---

## Instruction Workflow Execution Flow

```mermaid
flowchart TD
  CLI_Input["User CLI Input"] --> resolveRoot["resolveRootForCommand"]
  resolveRoot --> validateChange["validateChangeExists"]
  validateChange --> loadConfig["loadRootConfigContext"]
  loadConfig --> loadContext["loadChangeContext"]
  loadContext --> genInstructions["generateInstructions"]
  genInstructions --> Output["console.log (JSON or Text)"]
```

Sources: [src/commands/workflow/instructions.ts:114-186]()

---

## Instruction Data Model

The `ArtifactInstructions` interface defines the instruction packet shape:

```typescript
interface ArtifactInstructions {
  changeName: string;
  artifactId: string;
  schemaName: string;
  changeDir: string;
  planningHome?: PlanningHomeSummary;
  outputPath: string;
  resolvedOutputPath: string;
  existingOutputPaths: string[];
  description: string;
  instruction?: string;
  context?: string;
  rules?: string[];
  references?: ReferenceIndexEntry[];
  template: string;
  dependencies: DependencyInfo[];
  unlocks: string[];
  skipped?: boolean;
  warning?: string;
  warnings?: string[];
}
```

`DependencyInfo` tracks:
- `id`: Dependency artifact ID.
- `done`: Boolean completion flag.
- `path`: Output path pattern.
- `description`: Artifact description.
- `skipped?`: Optional boolean indicating satisfaction via `skip_specs`.

Sources: [src/core/artifact-graph/instruction-loader.ts:87-151]()

---

## Real-Time CLI State Queries (`statusCommand`)

`statusCommand` shares the underlying context loader (`loadChangeContext`) and `formatChangeStatus` functions to evaluate real-time progress [src/commands/workflow/status.ts:67-113](). It reports:
- Artifact states (`done`, `skipped`, `ready`, `blocked`) [src/core/artifact-graph/instruction-loader.ts:156-162]().
- Missing dependencies for blocked artifacts (`missingDeps`) [src/core/artifact-graph/instruction-loader.ts:168-169]().
- Deterministic execution ordering based on dependency graphs [src/core/artifact-graph/instruction-loader.ts:446-474]().

Sources: [src/commands/workflow/status.ts:67-113](), [src/core/artifact-graph/instruction-loader.ts:156-170]()

---

## Appendices

### Diagram: Instruction Assembly Data Flow

```mermaid
flowchart LR
  A["loadChangeContext"]
  B["ArtifactGraph"]
  C["detectCompleted"]
  D["getArtifact"]
  E["loadTemplate"]
  F["readProjectConfig"]
  G["assembleReferenceIndex"]

  A --> B
  A --> C
  B --> D
  D --> E
  F --> G

  subgraph Assembly["Assembly Outputs"]
    I["instruction"]
    T["template"]
    O["outputPath"]
    CTX["context"]
    RL["rules"]
    REF["references"]
    DEP["dependencies"]
    U["unlocks"]
  end

  D --> I
  E --> T
  D --> O
  F --> CTX
  F --> RL
  G --> REF
  B --> DEP
  B --> U
  C --> DEP
```

Sources: [src/core/artifact-graph/instruction-loader.ts:1-125](), [src/commands/workflow/instructions.ts:114-186]()

---

### Diagram: Natural Language Space to Code Entity Space

```mermaid
flowchart TD
  NaturalLanguage["User Request: openspec instructions"] --> CLIInterface["instructionsCommand"]

  subgraph CLILayer["CLI Layer"]
    CLIInterface --> validateChangeExists["validateChangeExists"]
    validateChangeExists --> resolveRootForCommand["resolveRootForCommand"]
  end

  subgraph CoreLayer["Core Layer"]
    resolveRootForCommand --> loadChangeContext["loadChangeContext"]
    loadChangeContext --> resolveSchema["resolveSchema"]
    loadChangeContext --> detectCompleted["detectCompleted"]
    loadChangeContext --> loadTemplate["loadTemplate"]
    loadChangeContext --> generateInstructions["generateInstructions"]
  end

  subgraph DataLayer["Data Layer"]
    generateInstructions --> readProjectConfig["readProjectConfig"]
    generateInstructions --> assembleReferenceIndex["assembleReferenceIndex"]
  end

  generateInstructions --> CLIInterface
```

Sources: [src/commands/workflow/instructions.ts:114-186](), [src/core/artifact-graph/instruction-loader.ts:37-126](), [src/core/project-config.ts:30-62]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/configuration/change-metadata.md](docs-lab/reference/configuration/change-metadata.md)
- [docs/concepts.md](docs/concepts.md)
- [src/utils/change-metadata.ts](src/utils/change-metadata.ts)
- [src/utils/change-utils.ts](src/utils/change-utils.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [test/core/validation.unknown-metadata-keys.test.ts](test/core/validation.unknown-metadata-keys.test.ts)
- [test/utils/change-metadata.test.ts](test/utils/change-metadata.test.ts)
- [test/utils/change-utils.test.ts](test/utils/change-utils.test.ts)

</details>



This document covers the fundamental data structures, file formats, and processes that form the foundation of OpenSpec. It explains directory conventions, document formats, lifecycle states, and architectural patterns.

For practical usage patterns, see [OPSX Workflow System](#3). For AI tool integration details, see [AI Tool Integration](#5). For validation rules and schemas, see [Architecture](#8).

---

## 4.1 Directory Structure

OpenSpec organizes all project artifacts under a single `openspec/` directory at the repository root [docs/concepts.md:31-44](). It cleanly separates system specifications (`specs/`) from proposed changes (`changes/`), enabling non-conflicting parallel workflows [docs/concepts.md:28-51](). Custom workflows are optionally supported via `schemas/`, and project settings are governed by `config.yaml` [schemas/spec-driven/schema.yaml:1-4]().

For details, see [Directory Structure](#4.1).

Sources: [docs/concepts.md:31-44](), [schemas/spec-driven/schema.yaml:1-4]()

---

## 4.2 Specification Format

Specifications define system behavior using structured requirements and scenarios rather than implementation plans [docs/concepts.md:52-78](). Each `spec.md` file contains a `## Purpose` section and a `## Requirements` section featuring normative statements (using `SHALL` or `MUST`) accompanied by executable scenarios (`#### Scenario:`) [docs/concepts.md:80-121]().

For details, see [Specification Format](#4.2).

Sources: [docs/concepts.md:52-121](), [test/core/validation.test.ts:198-207]()

---

## 4.3 Change Proposal Format

Changes are developed inside isolated directories under `openspec/changes/<change-name>/` [docs-lab/reference/schemas/spec-driven/index.md:33-46](). They encapsulate change metadata (`.openspec.yaml`), motivational intent (`proposal.md`), delta specifications (`specs/`), technical design (`design.md`), and an implementation checklist (`tasks.md`) [docs-lab/reference/schemas/spec-driven/index.md:7-17](). Metadata fields are strictly parsed via `ChangeMetadataSchema` [src/utils/change-metadata.ts:4-8]() and validated via `writeChangeMetadata` [src/utils/change-metadata.ts:145-176]().

For details, see [Change Proposal Format](#4.3).

Sources: [docs-lab/reference/schemas/spec-driven/index.md:7-46](), [src/utils/change-metadata.ts:4-8](), [src/utils/change-metadata.ts:145-176]()

---

## 4.4 Change Lifecycle

The change lifecycle tracks a proposal from initial scaffolding (`/opsx:new`) through incremental planning (`/opsx:continue`, `/opsx:ff`), task implementation (`/opsx:apply`), validation, and final archival into `changes/archive/` [docs-lab/reference/schemas/spec-driven/index.md:20-27]().

Title: Change Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> Created: "/opsx:new"
    Created --> Planning: "/opsx:continue or /opsx:ff"
    Planning --> Implementing: "/opsx:apply"
    Implementing --> ReadyForArchive: "Validation passes"
    ReadyForArchive --> Archived: "/opsx:archive"
    Archived --> [*]
```
*Sources: [docs-lab/reference/schemas/spec-driven/index.md:20-27](), [docs/concepts.md:173-176]()*

For details, see [Change Lifecycle](#4.4).

Sources: [docs-lab/reference/schemas/spec-driven/index.md:20-27](), [docs/concepts.md:173-176]()

---

## 4.5 Delta Operations

Delta specifications capture modifications to existing behaviors using specific delta sections (`ADDED`, `MODIFIED`, `REMOVED`, `RENAMED`) [docs-lab/reference/schemas/spec-driven/index.md:138-144](). During archival, these deltas are applied in a strict deterministic order (`RENAMED` $\rightarrow$ `REMOVED` $\rightarrow$ `MODIFIED` $\rightarrow$ `ADDED`) to ensure consistency [src/core/parsers/markdown-parser.ts:204-211]().

For details, see [Delta Operations](#4.5).

Sources: [docs-lab/reference/schemas/spec-driven/index.md:138-144](), [src/core/parsers/markdown-parser.ts:204-211]()

---

## 4.6 Schema-Driven Workflows

Workflows are governed by declarative schema definitions (`schema.yaml`) that specify required artifacts, generation patterns, and agent instructions [schemas/spec-driven/schema.yaml:1-11](). Schemas establish a flexible framework where custom artifacts and validation rules can be plugged in seamlessly, verified via `validateSchemaName` [src/utils/change-metadata.ts:119-130]().

For details, see [Schema-Driven Workflows](#4.6).

Sources: [schemas/spec-driven/schema.yaml:1-11](), [src/utils/change-metadata.ts:119-130]()

---

## 4.7 Task Progress Tracking

Implementation tracking relies on `tasks.md`, which contains markdown checkboxes parsed by the engine to compute completion ratios (`- [ ]` vs `- [x]`) [schemas/spec-driven/index.md:15-16](). Archiving checks require all task items to be marked complete [schemas/spec-driven/index.md:15-16]().

For details, see [Task Progress Tracking](#4.7).

Sources: [schemas/spec-driven/index.md:15-16]()

---

## 4.8 Artifact Graph System

OpenSpec coordinates artifact readiness and dependencies via an artifact graph engine [docs/customization.md:163-178](). It manages state machines, topological sorting, and dependency resolution to determine which planning or implementation artifacts are ready for generation [docs/customization.md:163-178]().

For details, see [Artifact Graph System](#4.8).

Sources: [docs/customization.md:163-178]()

---

## Linking Natural Language to Code Entities

### 1. Mapping Change Proposals to Files and Artifacts

Title: Natural Language to Code Entity Space - Change Proposals
```mermaid
graph LR
    subgraph "Natural Language Space"
        ChangeName["\"Change: 'add-user-auth'\""]
        ProposalText["\"proposal.md: Why and What Changes\""]
        SpecDeltaContent["\"Delta specs: ADDED Authentication Requirements\""]
        TaskList["\"tasks.md: Implementation checklist\""]
    end

    subgraph "Code Entity Space"
        ChangeDir["\"openspec/changes/add-user-auth/\""]
        ProposalFile["\"proposal.md\""]
        SpecsDir["\"specs/\""]
        DeltaSpecFile["\"specs/user-auth/spec.md\""]
        TasksFile["\"tasks.md\""]
    end

    ChangeName --> ChangeDir
    ChangeDir --> ProposalFile
    ChangeDir --> SpecsDir
    SpecsDir --> DeltaSpecFile
    ChangeDir --> TasksFile
    ProposalText --> ProposalFile
    SpecDeltaContent --> DeltaSpecFile
    TaskList --> TasksFile
```
*Sources: [docs-lab/reference/schemas/spec-driven/index.md:33-46](), [src/core/parsers/change-parser.ts:49-51]()*

### 2. Mapping Main Specs to Domain Behaviors

Title: Natural Language to Code Entity Space - Main Specs
```mermaid
graph LR
    subgraph "Natural Language Space"
        SystemBehavior["\"System behavior domains\""]
        AuthBehavior["\"Authentication Domain\""]
        PaymentsBehavior["\"Payments Domain\""]
    end

    subgraph "Code Entity Space"
        SpecsRoot["\"openspec/specs/\""]
        AuthSpecDir["\"auth/\""]
        AuthSpecFile["\"spec.md\""]
        PaymentsSpecDir["\"payments/\""]
        PaymentsSpecFile["\"spec.md\""]
    end

    SystemBehavior --> AuthBehavior --> AuthSpecDir --> AuthSpecFile
    SystemBehavior --> PaymentsBehavior --> PaymentsSpecDir --> PaymentsSpecFile
    SpecsRoot --> AuthSpecDir
    SpecsRoot --> PaymentsSpecDir
```
*Sources: [docs/concepts.md:58-68](), [schemas/spec-driven/schema.yaml:16-18]()*

---

# Child Documentation Links

For deep dives, follow these child pages:

- [Directory Structure](#4.1) — Standard `openspec/` layout: `specs/`, `changes/`, `changes/archive/`, `schemas/`, `config.yaml`
- [Specification Format](#4.2) — Spec file format: overview, requirements, scenarios, validation
- [Change Proposal Format](#4.3) — Change folder structure and artifact composition
- [Change Lifecycle](#4.4) — Stepwise states from creation to archival
- [Delta Operations](#4.5) — ADDED/MODIFIED/REMOVED/RENAMED sections and merging
- [Schema-Driven Workflows](#4.6) — How `schema.yaml` defines workflows and artifacts
- [Task Progress Tracking](#4.7) — Parsing `tasks.md` checkboxes and completion tracking
- [Artifact Graph System](#4.8) — Dependency graph engine, state machine, and readiness logic

---

## Sources

- [docs/concepts.md:28-121]()
- [schemas/spec-driven/schema.yaml:1-11]()
- [docs-lab/reference/schemas/spec-driven/index.md:7-46]()
- [src/core/parsers/markdown-parser.ts:204-211]()
- [src/core/parsers/change-parser.ts:49-51]()
- [src/utils/change-metadata.ts:4-8]()
- [src/utils/change-metadata.ts:119-176]()
- [test/core/validation.test.ts:198-207]()
- [docs/customization.md:163-178]()

---

# Page: Directory Structure

# Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/specs/ai-tool-paths/spec.md](openspec/specs/ai-tool-paths/spec.md)
- [openspec/specs/cli-archive/spec.md](openspec/specs/cli-archive/spec.md)
- [openspec/specs/cli-artifact-workflow/spec.md](openspec/specs/cli-artifact-workflow/spec.md)
- [openspec/specs/cli-config/spec.md](openspec/specs/cli-config/spec.md)
- [openspec/specs/cli-init/spec.md](openspec/specs/cli-init/spec.md)
- [openspec/specs/cli-list/spec.md](openspec/specs/cli-list/spec.md)
- [openspec/specs/cli-update/spec.md](openspec/specs/cli-update/spec.md)
- [openspec/specs/openspec-conventions/spec.md](openspec/specs/openspec-conventions/spec.md)
- [src/core/openspec-root.ts](src/core/openspec-root.ts)
- [test/core/openspec-root.test.ts](test/core/openspec-root.test.ts)

</details>



## Overview and Scope

OpenSpec standardizes the project layout by placing all specification-related data inside a dedicated `openspec/` directory at the project root [src/core/openspec-root.ts:10-225](). This architectural choice cleanly separates the **current source of truth** in `specs/` from **in-progress work** in `changes/`, completed audits in `changes/archive/`, custom workflow schemas in `schemas/`, and configuration in `config.yaml` [src/core/openspec-root.ts:11-189](), [openspec/specs/openspec-conventions/spec.md:39-63](). 

This structured filesystem layout enables both AI tooling and developers to reliably discover, parse, and mutate specifications and change artifacts.

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    NLRoot["ProjectRoot"]
    NLSources["CurrentSourceOfTruth"]
    NLActive["InFlightChangeWorkspaces"]
    NLArchive["ArchivedHistoricalRecords"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    CodeRoot["OPENSPEC_ROOT_DIR"]
    CodeConfig["OPENSPEC_CONFIG_YAML"]
    CodeSpecs["OPENSPEC_SPECS_DIR"]
    CodeChanges["OPENSPEC_CHANGES_DIR"]
    CodeArchive["OPENSPEC_ARCHIVE_DIR"]
    CodeMeta[".openspec.yaml"]
    CodeProposal["proposal.md"]
    CodeTasks["tasks.md"]
    CodeDesign["design.md"]
    CodeDelta["specs/{domain}/spec.md"]
    end

    NLRoot --> CodeRoot
    NLSources --> CodeSpecs
    NLActive --> CodeChanges
    NLArchive --> CodeArchive

    CodeRoot --> CodeConfig
    CodeRoot --> CodeSpecs
    CodeRoot --> CodeChanges
    CodeChanges --> CodeMeta
    CodeChanges --> CodeProposal
    CodeChanges --> CodeTasks
    CodeChanges --> CodeDesign
    CodeChanges --> CodeDelta
    CodeChanges --> CodeArchive
```

Sources: [src/core/openspec-root.ts:10-225](), [openspec/specs/openspec-conventions/spec.md:39-63]()

---

## Configuration File (`config.yaml`)

The project configuration file anchors the project configuration and contains critical settings that shape workflows, schema resolution, and AI context injection [src/core/openspec-root.ts:12-13]().

**File Location**
```
openspec/config.yaml
```

**Key Fields and Implementation Roles:**
- `schema`: Defines the default workflow schema (e.g., `spec-driven`) that governs artifact sequences and templates [src/core/openspec-root.ts:17]().
- `context`: Project-wide context injected into every AI artifact generation request.
- `rules`: Artifact-specific instructions and constraints applying within the project scope.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    NLConfig["ProjectSettingsAndDefaults"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    ConfigFile["OPENSPEC_CONFIG_YAML"]
    ConfigYml["OPENSPEC_CONFIG_YML"]
    DefaultSchema["DEFAULT_OPENSPEC_SCHEMA"]
    end

    NLConfig --> ConfigFile
    ConfigFile --> DefaultSchema
    ConfigYml --> DefaultSchema
```

Sources: [src/core/openspec-root.ts:11-189]()

---

## Specs Directory (`specs/`)

This directory represents the authoritative source of truth for the system's current behavior [openspec/specs/openspec-conventions/spec.md:49-52](). Specs are organized by logical domains or capability areas, containing `spec.md` files defining precise requirements and testable scenarios [openspec/specs/openspec-conventions/spec.md:50-52]().

**Path**
```
openspec/specs/
```

**Organization and Structure**
The specs folder is subdivided by domain or capability using kebab-case folder names [openspec/specs/openspec-conventions/spec.md:49-52]():
```
openspec/specs/
├── auth/
│   └── spec.md
└── payments/
    └── spec.md
```

Each `spec.md` consists of requirements written using RFC 2119 language (`MUST`, `SHALL`), along with concrete scenarios to verify behavior [openspec/specs/openspec-conventions/spec.md:9-15]().

Sources: [openspec/specs/openspec-conventions/spec.md:39-63](), [src/core/openspec-root.ts:191-198]()

---

## Changes Directory (`changes/`)

Active work and proposed modifications reside under `changes/` [openspec/specs/openspec-conventions/spec.md:53-60](). Each change is a distinct subdirectory named by the feature or bugfix (e.g., `add-dark-mode/`) [openspec/specs/openspec-conventions/spec.md:54]().

**Path**
```
openspec/changes/
```

### Per-Change Folder Contents and Metadata

Each change directory contains metadata and delta files representing the state of work [openspec/specs/openspec-conventions/spec.md:54-60]():

| File Name | Purpose |
|---|---|
| `.openspec.yaml` | Metadata about the change (`schema`, `created`, `skip_specs`, etc.) |
| `proposal.md` | Describes *why* and *what* for the change (intent, scope) [openspec/specs/openspec-conventions/spec.md:55]() |
| `specs/` | Delta specs describing *how* existing specs should change (`ADDED`, `MODIFIED`, `REMOVED` sections) [openspec/specs/openspec-conventions/spec.md:57-60]() |
| `design.md` | Explains *how* the change is implemented (architecture, technical decisions) [openspec/specs/openspec-conventions/spec.md:57]() |
| `tasks.md` | Implementation checklist with tasks and checkboxes for progress tracking [openspec/specs/openspec-conventions/spec.md:56]() |

Sources: [openspec/specs/openspec-conventions/spec.md:39-63](), [src/core/openspec-root.ts:199-206]()

---

## Archive Directory (`changes/archive/`)

Completed changes are moved into an archival subdirectory for audit and historical reference [openspec/specs/cli-archive/spec.md:4-5](). This preserves a timestamped snapshot of the original change folder while the specs have been updated to reflect the delta [openspec/specs/cli-archive/spec.md:64-70]().

**Path**
```
openspec/changes/archive/
```

**Archiving Mechanics**
- Upon running `openspec archive`, the change folder is moved atomically to `changes/archive/YYYY-MM-DD-change-name/` [openspec/specs/cli-archive/spec.md:64-69]().
- Spec delta updates are validated and merged into the canonical specs before archiving [openspec/specs/cli-archive/spec.md:67-68]().
- If mutation or final move fails before a complete archive is secured, the spec transaction is restored and the change remains at its active path [openspec/specs/cli-archive/spec.md:70-71]().

Sources: [openspec/specs/cli-archive/spec.md:4-71](), [src/core/openspec-root.ts:207-218]()

---

# Page: Specification Format

# Specification Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/schemas/spec-driven/index.md](docs-lab/reference/schemas/spec-driven/index.md)
- [schemas/spec-driven/schema.yaml](schemas/spec-driven/schema.yaml)
- [src/core/archive.ts](src/core/archive.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/requirement-text.ts](src/core/parsers/requirement-text.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)
- [test/core/templates/requirement-length-guidance.test.ts](test/core/templates/requirement-length-guidance.test.ts)
- [test/core/validation.scenario-body-parity.test.ts](test/core/validation.scenario-body-parity.test.ts)
- [test/core/validation.scenario-steps.test.ts](test/core/validation.scenario-steps.test.ts)
- [test/core/validation.test.ts](test/core/validation.test.ts)

</details>



## Purpose

This page defines the structure and format of `spec.md` files in the `openspec/specs/` directory. These files represent the current state of deployed system capabilities using a structured markdown format with specific headers, normative keywords, scenarios, and validation rules.

Each `spec.md` provides an authoritative source describing system capabilities, using well-defined sections to enable parsing, validation, and incremental change management.

For related concepts, see also:
- [4.1 Directory Structure]()
- [4.3 Change Proposal Format]()
- [4.6 Schema-Driven Workflows]()

Sources: [src/core/parsers/markdown-parser.ts:28-53](), [src/core/parsers/requirement-blocks.ts:42-55]()

---

## File Structure

A specification file consists of two mandatory top-level sections:

- **Purpose:** Provides a free-text overview of the system capability.
- **Requirements:** Contains structured requirement blocks, each with normative stipulations and scenarios.

### Spec.md Anatomy Diagram

```mermaid
graph TD
    SpecFile["spec.md file"]
    H1["# Title<br/>(any text)"]
    Purpose["## Purpose<br/>(overview text)"]
    Requirements["## Requirements"]
    
    Req1["### Requirement: Name<br/>(text with SHALL/MUST)"]
    Req2["### Requirement: Another<br/>(text with SHALL/MUST)"]
    
    Scenario1["#### Scenario: Description<br/>(GIVEN/WHEN/THEN)"]
    Scenario2["#### Scenario: Edge Case<br/>(GIVEN/WHEN/THEN)"]
    Scenario3["#### Scenario: Test<br/>(GIVEN/WHEN/THEN)"]
    
    SpecFile --> H1
    SpecFile --> Purpose
    SpecFile --> Requirements
    
    Requirements --> Req1
    Requirements --> Req2
    
    Req1 --> Scenario1
    Req1 --> Scenario2
    Req2 --> Scenario3
```

This hierarchical layout supports the core concept of breaking down complex system behavior into actionable, testable requirements and scenarios.

Sources: [src/core/parsers/markdown-parser.ts:28-53](), [test/core/parsers/markdown-parser.test.ts:7-45](), [src/core/parsers/requirement-blocks.ts:42-55]()

---

## Purpose Section

The Purpose section is a level-2 header (`## Purpose`) that provides an overview description of what the specification defines.

### Characteristics

- Must be present. Missing this section causes a parser error.
- The text content is free-form and should be at least 50 characters long to ensure sufficient context.
- Parsed into the internal `overview` field.
  
### Enforcement and Validation

- Detected and extracted by `MarkdownParser.parseSpec` [src/core/parsers/markdown-parser.ts:34-36]().
- Validation issues are raised if the Purpose is missing or too short, guided by the constant `MIN_PURPOSE_LENGTH` (50 chars) [src/core/validation/constants.ts:7]().

Sources: [src/core/parsers/markdown-parser.ts:28-53](), [src/core/validation/constants.ts:7-40]()

---

## Requirements Section

The Requirements section is another level-2 header (`## Requirements`) that contains one or more requirement blocks describing normative system behavior.

### Requirement Block Structure

- Each requirement is a level-3 header of the form:
  ```
  ### Requirement: [Name]
  ```
- The parser identifies these headers using the canonical regex `REQUIREMENT_HEADER_REGEX` [src/core/parsers/requirement-blocks.ts:48]().
- Each block contains descriptive text that should include normative keywords (`SHALL` or `MUST`).
- Requirements MAY contain nested level-4 scenario blocks.

### Parsing Process

- The `MarkdownParser` parses the Requirements section body and extracts an array of `Requirement` objects [src/core/parsers/markdown-parser.ts:154-174]().
- Requirement names are normalized by trimming trailing hashes and whitespace using `normalizeRequirementName` to ensure match parity [src/core/parsers/requirement-blocks.ts:30-33]().
- Requirement body text is extracted without including fenced code blocks and stops at the first markdown header [src/core/parsers/markdown-parser.ts:124-139]().

Sources: [src/core/parsers/markdown-parser.ts:153-173](), [src/core/parsers/requirement-blocks.ts:17-39]()

---

### Requirement Text Rules

| Rule                                      | Enforced By                      | Error/Warning Message                         |
|-------------------------------------------|---------------------------------|-----------------------------------------------|
| MUST or SHALL keyword present             | `Validator.applySpecRules()`    | "Requirement must contain SHALL or MUST keyword" |
| Maximum text length of 500 characters     | `Validator` (warning only)      | Warning if exceeding `MAX_REQUIREMENT_TEXT_LENGTH` [src/core/validation/constants.ts:11]() |
| Requirement text cannot be empty          | Parsing schema (`RequirementSchema`) [src/core/schemas/index.js]() | "Requirement text cannot be empty"           |
| Must have at least one scenario            | Parsing schema (`RequirementSchema`) [src/core/schemas/index.js]() | "Requirement must have at least one scenario" |

These rules ensure requirements are meaningful and actionable.

Sources: [src/core/validation/constants.ts:11-23](), [test/core/validation.test.ts:52-85](), [src/core/schemas/index.js]()

---

## Scenario Format

Scenarios are defined as level-4 headers directly under requirements and describe specific cases or behaviors with structured keywords.

### Scenario Header Format

```markdown
#### Scenario: [Descriptive Name]
```

- All `#### ` headers within requirements are treated as scenarios to keep consistency between main specs and change deltas.
- Scenario names are descriptive of specific behavior or test cases.

### Scenario Content

- Content typically consists of bullet points employing the keywords:
  - **GIVEN**: prerequisites or system state
  - **WHEN**: action or event triggering behavior
  - **THEN**: expected system response
- Scenario bodies must not be empty; empty scenarios are rejected via `ScenarioSchema` [src/core/schemas/index.js]().

### Scenario Validation Rules

| Rule                     | Enforcement mechanism          | Violation Level       |
|--------------------------|-------------------------------|-----------------------|
| Scenario text must be present (non-empty)   | `ScenarioSchema` [src/core/schemas/index.js]()        | ERROR                 |
| Scenario header level must be 4             | `MarkdownParser` [src/core/parsers/markdown-parser.ts:176-191]()        | ERROR if requirement has no scenarios |

Sources: [src/core/parsers/markdown-parser.ts:175-190](), [test/core/validation.test.ts:18-39](), [src/core/schemas/index.js]()

---

## Parsing and Validation Flow

The transformation from unstructured Markdown into validated internal data follows a multi-stage workflow:

### Pipeline Diagram: Markdown to Validated Spec Entity

```mermaid
graph LR
    File["spec.md (Markdown)"]
    MP["MarkdownParser.parseSpec()"]
    SpecObj["Spec Object"]
    Zod["SpecSchema (Zod)"]
    Rules["Validator.applySpecRules"]
    Report["ValidationReport"]

    File --> MP
    MP --> SpecObj
    SpecObj --> Zod
    SpecObj --> Rules
    Zod --> Report
    Rules --> Report
```

### Description

- The `MarkdownParser` reads the spec into a hierarchical structure capturing sections, requirement blocks, and scenarios [src/core/parsers/markdown-parser.ts:29-54]().
- This raw structure is validated via Zod schemas that assert presence and types [src/core/schemas/index.js]() and enforce minimum semantic requirements.
- Additional business logic validations are performed by the `Validator`, which applies rules like normative keyword presence and scenario loss detection [src/core/validation/validator.ts:52-87]().
- The `ValidationReport` captures errors, warnings, and guidance, associating messages with file paths and specific JSON pointer locations for tooling support [src/core/validation/types.ts]().

Sources: [src/core/parsers/markdown-parser.ts:29-54](), [src/core/schemas/index.js](), [src/core/validation/validator.ts:52-87]()

---

## Schema Definition

OpenSpec uses Zod schemas to formally define the internal data model for specifications.

### Schema Relationships Diagram

```mermaid
graph TD
    S["SpecSchema"]
    R["RequirementSchema"]
    Sc["ScenarioSchema"]

    S --> R
    R --> Sc
```

### Key Points

- **SpecSchema** requires:
  - A unique name
  - An overview text (from Purpose section)
  - At least one requirement block
- **RequirementSchema** requires:
  - Name
  - Text containing mandatory norms (`SHALL`/`MUST`) [src/core/schemas/index.js]()
  - One or more scenarios [src/core/schemas/index.js]()
- **ScenarioSchema** requires:
  - Non-empty `rawText` [src/core/schemas/index.js]()

This formal structure supports validation, tooling, and traceability.

Sources: [test/core/validation.test.ts:88-122](), [src/core/schemas/index.js]()

---

## Validation Rules & Constants

### Constants

| Constant              | Value | Description                                                |
|-----------------------|--------|------------------------------------------------------------|
| `MIN_PURPOSE_LENGTH`  | 50     | Minimum chars for Purpose section to be valid [src/core/validation/constants.ts:7]() |
| `MAX_REQUIREMENT_TEXT_LENGTH` | 500 | Max length for the textual body of a single requirement [src/core/validation/constants.ts:11]() |

These constants operationalize quality standards for specs [src/core/validation/constants.ts:1-13]().

### Structural Integrity Checks

- Requirements must be inside the `## Requirements` section [src/core/parsers/spec-structure.ts:62-77]().
- Main specs MUST NOT contain delta headers such as `## ADDED Requirements` [src/core/parsers/spec-structure.ts:44-55]().
- Duplicate requirements (by normalized name) are rejected [src/core/parsers/spec-structure.ts:79-94]().
- These checks prevent hidden or malformed requirements and keep specs consistent.

Implemented in `findMainSpecStructureIssues` [src/core/parsers/spec-structure.ts:18-97]().

### Scenario Loss Prevention

- Validation compares MODIFIED requirement blocks in a change against the current main specs [src/core/validation/validator.ts:168-174]().
- It reports errors if any existing scenario is omitted in a MODIFIED block.
- This check matches the archive process's operations and prevents accidental scenario loss.
- Validation is silent if the main spec or requirement is currently missing (to handle in-flight changes).

Sources: [src/core/validation/constants.ts:1-13](), [src/core/parsers/spec-structure.ts:16-96](), [src/core/validation/validator.ts:168-174]()

---

## Example: Complete Specification Sample

```markdown
# cli-validate Specification

## Purpose
Define `openspec validate` behavior for validating changes and specs with actionable remediation guidance and structured output.

## Requirements

### Requirement: Validation SHALL provide actionable remediation steps
Validation output SHALL include specific guidance to fix each error, including expected structure, example headers, and suggested commands to verify fixes.

#### Scenario: No deltas found in change
- **WHEN** validating a change with zero parsed deltas
- **THEN** show error "No deltas found" with guidance:
  - Explain the need for `## ADDED Requirements`, `## MODIFIED Requirements`, `## REMOVED Requirements`, or `## RENAMED Requirements`
  - Remind authors of file locations inside `openspec/changes/{id}/specs/<capability-path>/spec.md`
  - Suggest running `openspec change show {id} --json --deltas-only` for debugging
```

This sample captures the intended format: a Purpose section followed by Requirements with normative language and supporting scenarios.

Sources: [test/core/parsers/markdown-parser.test.ts:7-45]()

---

## Bridging Natural Language to Code Entities

### Diagram 1: Spec.md Parsing Pipeline with Key Classes and Files

```mermaid
graph LR
    SpecMD["spec.md (Markdown)"]
    MarkdownParser["MarkdownParser (src/core/parsers/markdown-parser.ts)"]
    RequirementBlocks["RequirementBlocks Parser (src/core/parsers/requirement-blocks.ts)"]
    SpecObject["Spec Object (Memory Model)"]
    SpecSchema["SpecSchema (src/core/schemas/index.js)"]
    Validator["Validator (src/core/validation/validator.ts)"]
    ValidationReport["ValidationReport"]

    SpecMD --> MarkdownParser
    MarkdownParser -->|extractRequirementsSection| RequirementBlocks
    MarkdownParser --> SpecObject
    SpecObject --> SpecSchema
    SpecObject --> Validator
    SpecSchema --> ValidationReport
    Validator --> ValidationReport
```

This diagram maps key parser and validator core classes reading `spec.md` files into validated data objects.

Sources: [src/core/parsers/markdown-parser.ts:29-54](), [src/core/parsers/requirement-blocks.ts:53-131](), [src/core/schemas/index.js]()

---

### Diagram 2: Spec Structure Analysis & Code Entities

```mermaid
graph LR
    MainSpecContent["spec.md Content"]
    findMainSpecStructureIssues["findMainSpecStructureIssues() (src/core/parsers/spec-structure.ts)"]
    MainSpecStructureIssue["MainSpecStructureIssue[]"]
    normalizeRequirementName["normalizeRequirementName() (src/core/parsers/requirement-blocks.ts)"]
    RequirementSchema["RequirementSchema (src/core/schemas/index.js)"]
    Validator["Validator.applySpecRules()"]

    MainSpecContent --> findMainSpecStructureIssues
    findMainSpecStructureIssues --> MainSpecStructureIssue
    findMainSpecStructureIssues --> normalizeRequirementName
    MainSpecContent --> RequirementSchema
    RequirementSchema --> Validator
```

This flow shows how structural validation functions (`findMainSpecStructureIssues`) and schema validation (`RequirementSchema`) collaborate to inspect and validate specifications.

Sources: [src/core/parsers/spec-structure.ts:18-97](), [src/core/parsers/requirement-blocks.ts:30-33](), [src/core/schemas/index.js]()

---

# Summary

`spec.md` files are the cornerstone of the OpenSpec framework’s spec-driven approach. Their format enforces a balance of human-readable natural language and machine-parsable structure:

- Two mandatory top-level sections: Purpose and Requirements.
- Requirements defined with canonical headers using `### Requirement: Name`.
- Normative expectations expressed via `SHALL` or `MUST`.
- Nested scenarios using `#### Scenario: Description` with GIVEN/WHEN/THEN for clarity.
- Rigorous parsing and validation to maintain spec integrity and enable AI-assisted workflows.
- Validation includes structural checks, keyword enforcement, and prevention of regressions like lost scenarios.

The design architecture is modular, combining Markdown parsing, schema validation, and business rules into a robust and extensible framework.

Sources:  
[src/core/parsers/markdown-parser.ts:29-54](),  
[src/core/parsers/requirement-blocks.ts:17-39](),  
[src/core/parsers/spec-structure.ts:18-97](),  
[src/core/schemas/index.js](),  
[src/core/validation/constants.ts:1-13]()

---

# Page: Change Proposal Format

# Change Proposal Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/configuration/change-metadata.md](docs-lab/reference/configuration/change-metadata.md)
- [docs/concepts.md](docs/concepts.md)
- [schemas/spec-driven/templates/proposal.md](schemas/spec-driven/templates/proposal.md)
- [src/utils/change-metadata.ts](src/utils/change-metadata.ts)
- [src/utils/change-utils.ts](src/utils/change-utils.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [test/core/validation.unknown-metadata-keys.test.ts](test/core/validation.unknown-metadata-keys.test.ts)
- [test/utils/change-metadata.test.ts](test/utils/change-metadata.test.ts)
- [test/utils/change-utils.test.ts](test/utils/change-utils.test.ts)

</details>



## Purpose and Scope

This document defines the file structure, markdown syntax, metadata bindings, and parsing algorithms for change proposals in OpenSpec. A change proposal resides in a dedicated directory under `openspec/changes/<change-id>/` and encapsulates all artifacts required to propose, specify, design, and implement a feature or modification `[docs-lab/reference/schemas/spec-driven/index.md:33-47]()`.

Sources: `[docs-lab/reference/schemas/spec-driven/index.md:33-47]()`

---

## Directory Structure and Scaffolding

Each change proposal is isolated in its own directory, initialized via the change creation utilities `[src/utils/change-utils.ts:131-182]()`:

```
openspec/changes/<change-id>/
├── .openspec.yaml
├── proposal.md
├── specs/
│   └── <capability-path>/
│       └── spec.md
├── design.md
└── tasks.md
```

The `<change-id>` string must pass strict validation via `validateChangeName()` to ensure lowercase letters, numbers, and valid hyphen separators `[src/utils/change-utils.ts:67-107]()`.

### Change Directory Structure Diagram

```mermaid
graph TB
    Root["openspec/changes/[change-id]/"]
    Metadata[".openspec.yaml"]
    Proposal["proposal.md"]
    Tasks["tasks.md"]
    Design["design.md"]
    SpecsDir["specs/"]
    CapabilityDir["[capability-path]/"]
    DeltaSpec["spec.md"]
    
    Root --> Metadata
    Root --> Proposal
    Root --> Tasks
    Root --> Design
    Root --> SpecsDir
    SpecsDir --> CapabilityDir
    CapabilityDir --> DeltaSpec
    
    Metadata -.-> Note1["Metadata: schema, created, initiative"]
    Proposal -.-> Note2["Required: Why, What Changes, Capabilities"]
    SpecsDir -.-> Note3["Required*: Delta specs per capability"]
    Design -.-> Note4["Optional: Technical design decisions"]
    Tasks -.-> Note5["Required: Implementation task checklist"]
```

Sources: `[src/utils/change-utils.ts:67-107]()`, `[src/utils/change-utils.ts:131-182]()`, `[docs-lab/reference/schemas/spec-driven/index.md:33-47]()`

---

## Metadata Format (`.openspec.yaml`)

The `.openspec.yaml` file located at the root of the change directory binds the change to a workflow schema and controls evaluation flags `[src/utils/change-metadata.ts:8-16]()`, `[docs-lab/reference/configuration/change-metadata.md:1-20]()`.

### Key Fields and Schema Validation

Metadata is validated against `ChangeMetadataSchema` `[src/utils/change-metadata.ts:155-162]()`:

| Field | Type | Description |
| --- | --- | --- |
| `schema` | string (required) | Workflow schema name (e.g., `spec-driven`) `[docs-lab/reference/configuration/change-metadata.md:13]()` |
| `created` | string (YYYY-MM-DD) | ISO creation date `[docs-lab/reference/configuration/change-metadata.md:14]()` |
| `goal` | string | Summary of change objectives `[docs-lab/reference/configuration/change-metadata.md:15]()` |
| `affected_areas` | list of strings | Domain areas expected to be modified `[docs-lab/reference/configuration/change-metadata.md:16]()` |
| `initiative` | map (`store`, `id`) | Cross-store initiative linkage `[docs-lab/reference/configuration/change-metadata.md:17]()` |
| `skip_specs` | boolean | Bypasses delta spec requirements for pure refactors/docs `[docs-lab/reference/configuration/change-metadata.md:18]()` |
| `retire_capabilities` | boolean | Authorizes archive to delete emptied capabilities `[docs-lab/reference/configuration/change-metadata.md:19]()` |
| `x-*` | any | Tool-specific extension keys ignored by validation `[src/utils/change-metadata.ts:28-46]()` |

Unknown keys are stripped during validation, with non-blocking warnings emitted via `listUnknownChangeMetadataKeys()` `[src/utils/change-metadata.ts:38-46]()`.

Sources: `[src/utils/change-metadata.ts:8-46]()`, `[src/utils/change-metadata.ts:155-162]()`, `[docs-lab/reference/configuration/change-metadata.md:1-83]()`

---

## Proposal Document (`proposal.md`)

The `proposal.md` document establishes the motivation and scope of the change `[schemas/spec-driven/templates/proposal.md:1-34]()`.

### Required Sections

- `## Why`: Explains the problem statement and motivation. Enforced by parsing rules requiring a minimum description length `[schemas/spec-driven/templates/proposal.md:3-6]()`.
- `## What Changes`: High-level bulleted list of modifications `[schemas/spec-driven/templates/proposal.md:7-10]()`.
- `## Capabilities`: Identifies `New Capabilities` (introducing `specs/<capability-path>/spec.md`) and `Modified Capabilities` (delta specs on existing paths) `[schemas/spec-driven/templates/proposal.md:11-31]()`.
- `## Impact`: Outlines affected code paths, dependencies, and APIs `[schemas/spec-driven/templates/proposal.md:32-34]()`.

Sources: `[schemas/spec-driven/templates/proposal.md:1-34]()`

---

## Delta Specifications (`specs/` Directory)

The `specs/` directory holds delta specifications corresponding to the capabilities declared in `proposal.md` `[docs-lab/reference/schemas/spec-driven/index.md:138-144]()`.

### Parsing Delta Specs

The `ChangeParser` class handles parsing of change delta files and requirement structures `[src/utils/index.ts:5-16]()`.

### Delta Operations

Delta files utilize specific markdown header markers:

| Delta Operation | Header Syntax | Description |
| --- | --- | --- |
| `ADDED` | `## ADDED Requirements` | Introduces new requirement blocks and scenarios |
| `MODIFIED` | `## MODIFIED Requirements` | Replaces existing requirements with full updated content |
| `REMOVED` | `## REMOVED Requirements` | Deprecates features, requiring reasons and migration steps |
| `RENAMED` | `## RENAMED Requirements` | Documents requirement renames using `FROM:`/`TO:` syntax |

Sources: `[src/utils/index.ts:5-16]`, `[docs-lab/reference/schemas/spec-driven/index.md:138-145]()`

---

## Technical Design and Tasks (`design.md` & `tasks.md`)

- `design.md`: Optional artifact capturing technical design decisions, sequence diagrams, and architecture notes `[docs-lab/reference/schemas/spec-driven/index.md:15]()`.
- `tasks.md`: Required implementation checklist containing markdown checkboxes (`- [ ]` / `- [x]`) used for progress tracking and validation gates prior to archiving `[docs-lab/reference/schemas/spec-driven/index.md:16]()`, `[test/core/templates/propose.test.ts:120-145]()`.

Sources: `[docs-lab/reference/schemas/spec-driven/index.md:15-17]()`, `[test/core/templates/propose.test.ts:120-145]()`

---

## Change Creation Architecture (Natural Language to Code Entity Space)

The following diagram bridges user intent during change creation with the underlying code functions and schema classes in the codebase.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    CLIInput["User runs 'openspec new change add-auth'"]
    SchemaChoice["Workflow schema selection ('spec-driven')"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CreateFunc["createChange() in src/utils/change-utils.ts"]
    ValidateFunc["validateChangeName() in src/utils/change-utils.ts"]
    MetadataWriter["writeChangeMetadata() in src/utils/change-metadata.ts"]
    ZodSchema["ChangeMetadataSchema in src/core/change-metadata/index.ts"]
    FileSystem["FileSystemUtils / fs.writeFileSync()"]
    end

    CLIInput --> CreateFunc
    SchemaChoice --> MetadataWriter
    CreateFunc --> ValidateFunc
    CreateFunc --> MetadataWriter
    MetadataWriter --> ZodSchema
    MetadataWriter --> FileSystem
```

Sources: `[src/utils/change-utils.ts:67-107]()`, `[src/utils/change-utils.ts:131-182]()`, `[src/utils/change-metadata.ts:145-176]()`, `[src/core/change-metadata/index.ts:1]()`

---

## Change Parsing Pipeline (Natural Language to Code Entity Space)

The following diagram illustrates how markdown change artifacts on disk are parsed into structured data objects by core parser classes.

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    ProposalFile["proposal.md (Why, What Changes, Capabilities)"]
    DeltaSpecFile["specs/<capability>/spec.md (ADDED/MODIFIED/REMOVED)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    BaseParser["MarkdownParser.parseChange() in src/core/parsers/markdown-parser.ts"]
    ChangeParserClass["ChangeParser.parseChangeWithDeltas() in src/core/parsers/change-parser.ts"]
    DeltaReader["parseDeltaSpecs() in src/core/parsers/change-parser.ts"]
    DataObject["Structured Change Object (Change & Delta[])"]
    end

    ProposalFile --> BaseParser
    DeltaSpecFile --> DeltaReader
    BaseParser --> ChangeParserClass
    ChangeParserClass --> DeltaReader
    DeltaReader --> DataObject
```

Sources: `[src/core/parsers/markdown-parser.ts:56-81]()`, `[src/core/parsers/change-parser.ts:29-86]()`

---

# Page: Change Lifecycle

# Change Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-contract.md](docs/agent-contract.md)
- [openspec/specs/instruction-loader/spec.md](openspec/specs/instruction-loader/spec.md)
- [src/commands/workflow/status.ts](src/commands/workflow/status.ts)
- [src/core/archive.ts](src/core/archive.ts)
- [src/core/artifact-graph/instruction-loader.ts](src/core/artifact-graph/instruction-loader.ts)
- [src/core/change-status-policy.ts](src/core/change-status-policy.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/templates/skill-templates.ts](src/core/templates/skill-templates.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/commands/status-all.test.ts](test/commands/status-all.test.ts)
- [test/commands/store-action-context.test.ts](test/commands/store-action-context.test.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/artifact-graph/instruction-loader.test.ts](test/core/artifact-graph/instruction-loader.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)

</details>



This page traces a change from creation through planning artifacts, implementation, validation, archiving, and the integration of delta specs into main specifications. It explains how a change transitions through lifecycle states, how artifacts are created and tracked, and how the archive command safely merges changes back into the main specs. For detailed workflow usage, see [OPSX Workflow System](); for archive command implementation details, see [CLI Reference - archive Command](); and for delta merge rules, see [Delta Operations]().

## Lifecycle Overview

A change progresses through a series of states as artifacts are scaffolded, planned, implemented, validated, and finally archived. The lifecycle is driven by file system state (presence of files and task completion) and controlled by validations and merging mechanics under the selected workflow schema.

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> Scaffold : "/opsx:new or /opsx:propose"

    Scaffold --> Planning : "Artifacts created"

    state Planning {
        [*] --> ProposalReady
        ProposalReady --> ProposalDone : "proposal.md created"
        ProposalDone --> SpecsReady : "specs dependency satisfied"
        SpecsReady --> SpecsDone : "specs/**/*.md created"
        SpecsDone --> TasksReady : "design+specs satisfied"
        TasksReady --> TasksDone : "tasks.md created"
    }

    Planning --> Implementation : "/opsx:apply invoked"

    state Implementation {
        [*] --> TasksInProgress
        TasksInProgress --> TasksInProgress : "Marking [x] in tasks.md"
        TasksInProgress --> AllTasksChecked : "All checkboxes [x]"
    }

    Implementation --> Validation : "/opsx:verify (optional)"
    Validation --> ReadyToArchive : "Validation passed"
    Implementation --> ReadyToArchive : "Tasks complete"

    state ReadyToArchive {
        [*] --> PreArchiveValidation
        PreArchiveValidation --> SpecMerge : "Validation successful"

        state SpecMerge {
            [*] --> ApplyRenamed
            ApplyRenamed --> ApplyRemoved
            ApplyRemoved --> ApplyModified
            ApplyModified --> ApplyAdded
            ApplyAdded --> ValidateRebuilt
            ValidateRebuilt --> RetireCheck
        }

        SpecMerge --> MoveToArchive : "All specs merged"
    }

    ReadyToArchive --> [*] : "Archived to archive/YYYY-MM-DD-name/"

    note right of Planning
        "File system state determines"
        "artifact readiness via"
        "ArtifactGraph"
    end note

    note right of SpecMerge
        "Strict operation order"
        "ensures semantic consistency"
    end note
```

Sources: [src/core/archive.ts:213-300](), [test/core/archive.test.ts:106-128](), [src/core/specs-apply.ts:180-200]()

---

## State 1: Scaffold Creation

The change lifecycle begins when a new change directory is created, usually by invoking `/opsx:new` or `/opsx:propose`. This scaffolds the minimal directory structure and metadata required to associate the change with a workflow schema.

### File System State

```
openspec/changes/<change-name>/
└── .openspec.yaml        # Metadata binding the change to a schema
```

The `.openspec.yaml` file includes the workflow schema and creation timestamp among other metadata. This metadata guides how the change artifacts will be created and validated.

### Code Flow

- The creation command validates the change name against kebab-case rules to prevent injection or invalid directory names [src/core/id.ts:1-41]().

- It resolves the appropriate schema for the change either from an explicit argument, project config, or default (`spec-driven`) [src/core/validation/validator.ts:39-40]().

- The directory is created under `openspec/changes/<name>/` with the `.openspec.yaml` metadata file written [test/core/archive.test.ts:110-112]().

- The `ArtifactGraph` initializes from the schema to track the dependencies and readiness state of required artifacts [src/core/validation/validator.ts:45-46]().

Sources: [src/core/id.ts:1-41](), [src/core/validation/validator.ts:39-46](), [test/core/archive.test.ts:110-112]()

---

## State 2: Planning Artifacts

Planning involves producing structured documents like `proposal.md`, delta specs (`specs/**/*.md`), design docs, and `tasks.md`.

### Artifact Dependency and Readiness

- The `ArtifactGraph` manages the artifact states: `BLOCKED`, `READY`, or `DONE` based on their interdependencies [src/core/artifact-graph/instruction-loader.ts:156-170]().

- Some schemas or changes might declare `skip_specs: true` metadata to advance past specs artifacts automatically by marking them `skipped` [src/core/artifact-graph/instruction-loader.ts:120-125]().

- Artifacts become ready according to the dependency graph and predefined ordering in schemas. The next ready artifact triggers instruction generation.

### Instruction Generation

- The instructions assemble AI prompt instructions by integrating project context (from `config.yaml`), artifact-specific rules, and templates [src/core/artifact-graph/instruction-loader.ts:105-115]().

- These instructions guide the user or AI tool to author the content for the artifact in a structured manner.

Sources: [src/core/artifact-graph/instruction-loader.ts:105-170](), [src/core/validation/validator.ts:37-38]()

---

## State 3: Implementation

Implementation is driven primarily by working through `tasks.md`.

### Task Progress Tracking

- The system reads and parses `tasks.md` to detect completed (`- [x]`) and incomplete (`- [ ]`) tasks [test/core/archive.test.ts:113-114](), [src/core/archive.ts:5-5]().

- `getTaskProgressForChange` calculates the numbers of completed vs total tasks to track implementation progress [src/core/archive.ts:5-15]().

### User Interaction

- When archiving is initiated, incomplete tasks prompt a confirmation dialog unless overridden with `--yes` [src/core/archive.ts:35-36](), [test/core/archive.test.ts:118-119]().

```typescript
const progress = await getTaskProgressForChange(changeDir);
const incompleteTasks = Math.max(progress.total - progress.completed, 0);
if (incompleteTasks > 0 && !options.yes) {
  // Prompt user to confirm archiving despite incomplete tasks
}
```

Sources: [src/core/archive.ts:5-36](), [test/core/archive.test.ts:113-119]()

---

## State 4: Validation Gates

Before merging or archiving, the system validates the change and its delta specs thoroughly.

### Validation Process

```mermaid
sequenceDiagram
    participant ArchiveCommand as "ArchiveCommand"
    participant Validator as "Validator"
    participant FileSystem as "fs"

    ArchiveCommand->>Validator: "validateChangeDeltaSpecs(changeDir)"
    Validator->>FileSystem: "Read delta spec files (specs/**/*.md)"
    FileSystem-->>Validator: "Return spec contents"
    Validator->>Validator: "Check for conflicts, completeness, scenario loss"
    Validator-->>ArchiveCommand: "ValidationReport (errors block)"

    alt Validation Failed
        ArchiveCommand->>ArchiveCommand: "Display errors and abort"
    end
```

- `Validator` parses delta spec files and enforces rules at multiple levels: required scenarios, keyword enforcement (SHALL/MUST), duplicate checks, and cross-file conflicts [src/core/validation/validator.ts:158-177]().

- Validation errors abort archive or merging, except when explicitly skipped (`noValidate`) [test/core/archive.test.ts:142-145]().

Sources: [src/core/archive.ts:130-170](), [src/core/validation/validator.ts:158-177](), [test/core/archive.test.ts:142-145]()

---

## State 5: Delta Spec Application

When validation passes, the change's delta specs are semantically merged into the main capability specs.

### Merge Ordering

- The merging sequence strictly enforces this order for consistency and avoidance of conflicts [src/core/specs-apply.ts:118-160]():
  1. `RENAMED` operations apply first, changing requirement headers.
  2. `REMOVED` operations delete requirements.
  3. `MODIFIED` operations update existing requirements content.
  4. `ADDED` operations append new requirements.

### Spec Retirement

- If the resulting spec is empty of requirements, the system considers retiring (deleting) the capability spec [src/core/archive.ts:72-80]().

- `isRetirableSpec` uses the `Validator` to verify that the only validation error is `SPEC_NO_REQUIREMENTS` [src/core/archive.ts:72-80](). Otherwise, retirement is refused to prevent discarding authored custom content or structural anomalies.

- Spec retirement is a safe fallback to avoid leaving blank or unusable specs after complete removals.

Sources: [src/core/archive.ts:72-80](), [src/core/specs-apply.ts:118-160]()

---

## State 6: Archive Move

After merging, the change directory is moved atomically into the archive subfolder, prefixed with the local calendar date.

### Archive Naming and Locking

- Archive directories are named as `YYYY-MM-DD-[change-name]` using the local calendar date [src/core/archive.ts:57-65]().

- Names that already begin with a date prefix retain their existing prefix without stacking [src/core/archive.ts:57-65]().

- A lock file `.openspec-archive.lock` ensures exclusive write access to the archive directory during the operation [test/core/archive.test.ts:36-44]().

### Move Implementation

- `FileSystemUtils.moveDirectory` attempts a native `fs.rename()` and falls back to copy-then-delete on cross-device rename errors [src/core/archive.ts:36](), [test/core/archive.test.ts:110-130]().

- If the move or spec update fails mid-operation, the system rolls back any spec changes and restores the change in its active location to prevent loss.

### Final State Example

```
openspec/
├─ changes/
│  └─ archive/
│     └─ 2026-07-15-fix-cli-local-date-semantics/
│        ├─ proposal.md
│        ├─ specs/
│        ├─ tasks.md
│        └─ .openspec.yaml
```

Sources: [src/core/archive.ts:36-65](), [test/core/archive.test.ts:36-130]()

---

## Code-to-System Mapping: Change Lifecycle Components

This class diagram bridges the natural language lifecycle stages to key classes and functions implementing the operations:

```mermaid
classDiagram
    class ArchiveCommand {
        +execute(changeName, options)
        -decideSpecOutcome(update, built, skipValidation, retirementDeclared)
    }
    class SpecApply {
        +findSpecUpdates(changeDir, mainSpecsDir)
        +buildUpdatedSpec(update, changeName)
        +retireSpec(specPath)
    }
    class Validator {
        +validateSpec(filePath)
        +validateSpecContent(specName, content)
        +validateChange(filePath)
        +validateChangeDeltaSpecs(changeDir, options)
    }
    class FileSystemUtils {
        +moveDirectory(src, dest)
        +directoryExists(path)
    }
    
    ArchiveCommand --> SpecApply : "Uses for merging specs"
    ArchiveCommand --> Validator : "Runs validation gates"
    ArchiveCommand --> FileSystemUtils : "Moves change directory atomically"
```

Sources: [src/core/archive.ts:1-80](), [src/core/specs-apply.ts:118-160](), [src/core/validation/validator.ts:52-177]()

---

## Summary Table: Change Lifecycle Stages and Core Artifacts

| Stage               | Key Files / Artifacts                  | Purpose                                   | Tracking Mechanism                |
|---------------------|--------------------------------------|-------------------------------------------|---------------------------------|
| Scaffold            | `.openspec.yaml`                      | Binds change to schema, initializes state | File presence, metadata contents |
| Planning            | `proposal.md`, `specs/**/*.md`, `design.md`, `tasks.md` | Define what and how to change             | Artifact state machine     |
| Implementation      | `tasks.md`                           | Execute tasks represented by checkboxes   | Checkbox completion counts       |
| Validation          | All deltas and specs                 | Validate semantics and completeness       | Validator validation reports     |
| Archive Preparation | N/A                                | Confirm readiness, lock archival target   | Lock file `.openspec-archive.lock` |
| Spec Merger         | `specs/**/*.md` and main specs      | Merge deltas into main specs and retire if needed | SpecApply merge functions        |
| Archive Move        | All change files                   | Move change directory to `archive` folder | Atomic rename or fallback copy   |

Sources: [src/core/archive.ts:1-100](), [src/core/specs-apply.ts:118-160]()

---

# References

- [src/core/archive.ts:1-150]()
- [src/core/specs-apply.ts:118-160]()
- [test/core/archive.test.ts:36-147]()
- [src/core/validation/validator.ts:52-177]()
- [src/core/id.ts:1-41]()

# End of 4.4 Change Lifecycle Page

---

# Page: Delta Operations

# Delta Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/archive.ts](src/core/archive.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/cli-e2e/unrecognized-delta-section.test.ts](test/cli-e2e/unrecognized-delta-section.test.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/parsers/orphaned-requirements.test.ts](test/core/parsers/orphaned-requirements.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)

</details>



## Purpose and Scope

This document defines the four delta operations (**ADDED**, **MODIFIED**, **REMOVED**, **RENAMED**) used in OpenSpec to express changes to canonical specifications via change proposals. These operations specify how existing specs are updated during a change lifecycle and applied atomically by the archive process or standalone application commands [src/core/specs-apply.ts:1-6](), [src/core/archive.ts:1-26]().

The scope includes detailed syntax, semantic interpretation, validation rules implemented in `Validator` [src/core/validation/validator.ts:47-52](), and the precise application order during merge operations [src/core/specs-apply.ts:163-185]().

For broader context about change lifecycle and archival, see [Change Lifecycle](4.4) and [archive Command](6.6).

Sources: [src/core/specs-apply.ts:1-6](), [src/core/archive.ts:1-26](), [src/core/validation/validator.ts:47-52]()

---

## Overview of OpenSpec Delta Operations

OpenSpec uses four core delta operations to specify modifications in change artifacts:

| Operation | Purpose | Header Syntax | Entry Format Details |
|-----------|---------|---------------|----------------------|
| **ADDED** | Add new requirements | `## ADDED Requirements` | Full requirement block with text and scenarios [src/core/parsers/change-parser.ts:105-131]() |
| **MODIFIED** | Modify existing requirements | `## MODIFIED Requirements` | Full requirement block with updated text and scenarios [src/core/parsers/change-parser.ts:133-142]() |
| **REMOVED** | Remove requirements | `## REMOVED Requirements` | Name-only headers or bullet form with no body [src/core/parsers/change-parser.ts:146-150]() |
| **RENAMED** | Rename requirements | `## RENAMED Requirements` | Paired lines `FROM:` and `TO:` indicating rename [src/core/parsers/change-parser.ts:162-169]() |

Deltas are expressed only in change spec files (`spec.md` under change specs directories) and never reside in main specs (`openspec/specs/`), which remain canonical and authoritative [src/core/specs-apply.ts:120-139]().

Sources: [src/core/parsers/requirement-blocks.ts:37-41](), [src/core/parsers/change-parser.ts:101-172](), [src/core/specs-apply.ts:120-139]()

---

## Delta Spec File Structure

Delta specs live under:

```
openspec/changes/<change-name>/specs/<capability-path>/spec.md
```

They differ from canonical spec files in that their contents primarily declare delta sections with headers that start with the upper-case delta operations plus the “Requirements” suffix.

### Delta Spec Sections
Each delta spec is structurally composed of:

- `## ADDED Requirements` — holds newly added requirements
- `## MODIFIED Requirements` — holds updates to existing requirements
- `## REMOVED Requirements` — names requirements to remove
- `## RENAMED Requirements` — pairs of renames using bullet lines:  
  `- FROM: ### Requirement: OldName`  
  `- TO: ### Requirement: NewName`

Only these four delta sections are valid inside delta specs; other headers or content are ignored or reported [src/core/parsers/requirement-blocks.ts:163-191]().

### Structural Diagram: Delta Parsing & Validation Pipeline

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        File["spec.md (delta)"]
        Header["# <Capability> - Changes"]
        Added["## ADDED Requirements"]
        Modified["## MODIFIED Requirements"]
        Removed["## REMOVED Requirements"]
        Renamed["## RENAMED Requirements"]
    end

    subgraph "Code_Entity_Space"
        Parser["ChangeParser.parseChangeWithDeltas()<br/>src/core/parsers/change-parser.ts"]
        DeltaReader["parseDeltaSpec()<br/>src/core/parsers/requirement-blocks.ts"]
        ValEngine["Validator.validateChangeDeltaSpecs()<br/>src/core/validation/validator.ts"]
    end

    File --> Header
    Header --> Added
    Header --> Modified
    Header --> Removed
    Header --> Renamed
    Added --> Parser
    Modified --> Parser
    Removed --> Parser
    Renamed --> Parser
    Parser --> DeltaReader
    DeltaReader --> ValEngine
```

Sources: [src/core/parsers/requirement-blocks.ts:163-191](), [src/core/parsers/change-parser.ts:20-172](), [src/core/validation/validator.ts:175-180]()

---

## ADDED Operation

The **ADDED** operation introduces new requirements that do not currently exist in main specs.

### Syntax Example
```markdown
## ADDED Requirements

### Requirement: User Authentication
The system SHALL provide secure authentication.

#### Scenario: Successful login
- **WHEN** user provides valid credentials
- **THEN** access is granted
```

### Implementation Notes

- `ChangeParser` identifies ADDED sections and extracts fully detailed requirements with text and scenarios [src/core/parsers/change-parser.ts:105-131]().
- Each requirement includes `SHALL` or `MUST` normative keywords validated by `Validator` [src/core/validation/validator.ts:47-103]().
- Duplicate addition of the same requirement in one change is rejected by validation rules.
- ADDED section entries are serialized with full bodies and appended during archival or spec application [src/core/specs-apply.ts:163-185]().

Sources: [src/core/parsers/change-parser.ts:105-131](), [src/core/validation/validator.ts:47-103](), [src/core/specs-apply.ts:163-185]()

---

## MODIFIED Operation

The **MODIFIED** operation updates one or more existing requirements by replacing their block with new text and scenarios.

### Syntax Example
```markdown
## MODIFIED Requirements

### Requirement: User Authentication
The system SHALL provide secure authentication using OAuth2.
```

### Matching and Validation

- The requirement header name is normalized via `normalizeRequirementName()` which trims trailing `#` runs and whitespace for consistent matching [src/core/parsers/requirement-blocks.ts:17-23]().
- The MODIFIED block replaces the whole requirement at archive/apply time [src/core/specs-apply.ts:163-185]().
- Critical validation ensures no scenario loss: all scenarios from the main spec's existing requirement must appear in the modification, enforced via `Validator.validateChangeDeltaSpecs()` [src/core/validation/validator.ts:168-176](). Dropping scenarios is a validation error to prevent accidental specification weakening.
- Scenario comparison utilizes helper utilities like `countScenarios` and `diffScenarioNames` [src/core/parsers/requirement-blocks.ts:14-22]().

Sources: [src/core/parsers/requirement-blocks.ts:14-23](), [src/core/validation/validator.ts:168-176](), [src/core/specs-apply.ts:163-185]()

---

## REMOVED Operation

The **REMOVED** operation deletes requirements from main specs.

### Syntax Example
```markdown
## REMOVED Requirements

### Requirement: Legacy Authentication
### Requirement: Guest Mode
```

- Removal entries can appear as either full header blocks or in bullet form with quoted headers (e.g., `- ### Requirement: Late Fees`).
- The bullet form carries only the name and no scenario or body content [src/core/parsers/change-parser.ts:146-150]().
- When a change removes the **last** requirement from a spec file, the capability may be retired by deleting the entire file. This is handled by `isRetirableSpec()` and `retireSpec()` in archive and spec application workflows [test/core/archive.test.ts:2-3](), [src/core/archive.ts:72-80]().

Sources: [test/core/archive.test.ts:2-3](), [src/core/archive.ts:72-80](), [src/core/parsers/change-parser.ts:146-150]()

---

## RENAMED Operation

The **RENAMED** operation changes the identifier of a requirement while preserving its underlying body and scenarios.

### Syntax Example
```markdown
## RENAMED Requirements
- FROM: ### Requirement: Old Name
- TO: ### Requirement: New Name
```

### Implementation Details

- RENAMED pairs are collected by parsing paired `FROM:` and `TO:` bullet lines within the delta file [src/core/parsers/change-parser.ts:162-169]().
- RENAMED operations update requirement names in-place prior to handling subsequent modifications or removals.
- Validation ensures well-formed pairing and prevents dangling or partial renames.

Sources: [src/core/parsers/change-parser.ts:162-169]()

---

## Validation and Safety Rules

Multiple validation gates exist in `Validator` to enforce delta correctness before archival or application [src/core/validation/validator.ts:105-176]():

- **No Duplicate Entries:** Each delta section rejects repeated requirement names.
- **No Cross-Section Conflicts:** A requirement cannot be simultaneously marked ADDED and REMOVED or MODIFIED and REMOVED in the same change.
- **Scenario Loss Detection:** MODIFIED operations must not drop existing scenarios unless validated or accompanied by appropriate updates [src/core/validation/validator.ts:168-176]().
- **Requirement Uniqueness:** Main specs must not have duplicate requirement headers after merge.
- **Task Completion Check:** Before archiving, `tasks.md` progress is verified via `getTaskProgressForChange()` [src/core/archive.ts:5]().

Sources: [src/core/archive.ts:5](), [src/core/validation/validator.ts:105-176]()

---

## Delta Application Order in Archive

During archive or spec application, deltas are applied strictly in this sequence to maintain semantic correctness [src/core/specs-apply.ts:120-161]():

### Diagram: Delta Application Execution Flow

```mermaid
graph LR
    A["ArchiveCommand.execute()"]
    REN["1. RENAMED: Rename requirement identifiers"]
    REM["2. REMOVED: Delete requirements"]
    MOD["3. MODIFIED: Replace requirement content"]
    ADD["4. ADDED: Append new requirements"]
    WRITE["Write updated spec file"]

    A --> REN
    REN --> REM
    REM --> MOD
    MOD --> ADD
    ADD --> WRITE
```

- RENAMED changes execute first to avoid name collisions.
- REMOVED deletions execute next to clear obsolete requirements.
- MODIFIED overwrites existing blocks safely.
- ADDED appends fresh requirements last.

Strict ordering prevents conflicts such as modifying a removed requirement or applying modifications before a rename.

Sources: [src/core/archive.ts:1-26](), [src/core/specs-apply.ts:120-161]()

---

## Semantic Merging Implementation

The merging and rewriting of specs is implemented in `src/core/specs-apply.ts` and managed through helper functions [src/core/specs-apply.ts:117-185]().

Key points of the merge flow:

1. **Discover Changes:**
   - `findSpecUpdates()` recursively discovers nested delta spec files inside a change folder using `discoverSpecFiles()` [src/core/specs-apply.ts:120-128](), [src/utils/spec-discovery.ts:29-67]().
   - Maps file origins and targets with trust checks via `resolveTrustedSpecPath()` [src/core/specs-apply.ts:62-104]().
2. **Parse Requirements:**
   - Load the main spec and extract the `## Requirements` section with `extractRequirementsSection()` [src/core/parsers/requirement-blocks.ts:13-23]().
3. **Apply Deltas:**
   - Execute operations in order (RENAMED, REMOVED, MODIFIED, ADDED).
4. **Serialize:**
   - Preserve blank lines, line endings (matched via `matchLineEnding()`), and non-Requirements sections intact [src/core/specs-apply.ts:34]().
   - Return rebuilt markdown string ready to write to the canonical spec path.

### Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DeltaFiles["Change Spec File<br/>openspec/changes/<change>/specs/<id>/spec.md"]
        DeltaSections["Delta Operations<br/>ADDED / MODIFIED / REMOVED / RENAMED"]
        MainFile["Canonical Spec File<br/>openspec/specs/<id>/spec.md"]
    end

    subgraph "Code_Entity_Space"
        Discovery["discoverSpecFiles()<br/>src/utils/spec-discovery.ts"]
        SpecUpdates["findSpecUpdates()<br/>src/core/specs-apply.ts"]
        Parser["MarkdownParser & parseDeltaSpec()<br/>src/core/parsers/requirement-blocks.ts"]
        Builder["buildUpdatedSpec()<br/>src/core/specs-apply.ts"]
        ValidatorEngine["Validator.validateChangeDeltaSpecs()<br/>src/core/validation/validator.ts"]
    end

    DeltaFiles --> Discovery
    Discovery --> SpecUpdates
    DeltaFiles --> Parser
    MainFile --> Parser
    Parser --> ValidatorEngine
    SpecUpdates --> Builder
    Builder --> MainFile
```

Sources: [src/core/specs-apply.ts:117-185](), [src/core/parsers/requirement-blocks.ts:13-23](), [src/utils/spec-discovery.ts:29-67](), [src/core/validation/validator.ts:168-176]()

---

## CLI Reporting Example

When `openspec archive` or validation applies delta specs, it reports operation counts per capability:

```
Task status: [██████████] 100% (2/2)
Applying changes to test-capability:
  + 1 added
  ~ 0 modified
  - 0 removed
  → 0 renamed
```

This output is generated via accumulators tracking counts of each delta applied per spec during execution [src/core/archive.ts:1-26](), [src/core/specs-apply.ts:167-185]().

Sources: [src/core/archive.ts:1-26](), [src/core/specs-apply.ts:167-185]()

---

# Summary

OpenSpec uses four fundamental delta operations for specification evolution within changes: **ADDED**, **MODIFIED**, **REMOVED**, and **RENAMED**. Each operation has strict rules for syntax, validation, and application order enforced by `ChangeParser`, `Validator`, and `specs-apply.ts`.

The modular design separates delta parsing, requirement extraction, and application, ensuring traceable and deterministic merges of evolving specifications for AI-native workflows.

Sources: [src/core/parsers/change-parser.ts:20-172](), [src/core/parsers/requirement-blocks.ts:1-167](), [src/core/validation/validator.ts:80-176](), [src/core/specs-apply.ts:110-185](), [src/core/archive.ts:1-26]()

---

# Page: Schema-Driven Workflows

# Schema-Driven Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/customize/schemas.md](docs-lab/customize/schemas.md)
- [docs-lab/reference/schemas/spec-driven/index.md](docs-lab/reference/schemas/spec-driven/index.md)
- [schemas/spec-driven/schema.yaml](schemas/spec-driven/schema.yaml)
- [schemas/spec-driven/templates/design.md](schemas/spec-driven/templates/design.md)
- [schemas/spec-driven/templates/tasks.md](schemas/spec-driven/templates/tasks.md)
- [src/core/parsers/requirement-text.ts](src/core/parsers/requirement-text.ts)
- [test/core/templates/requirement-length-guidance.test.ts](test/core/templates/requirement-length-guidance.test.ts)
- [test/core/validation.scenario-body-parity.test.ts](test/core/validation.scenario-body-parity.test.ts)
- [test/core/validation.scenario-steps.test.ts](test/core/validation.scenario-steps.test.ts)
- [test/core/validation.test.ts](test/core/validation.test.ts)

</details>



This page explains how OpenSpec uses schema definitions via `schema.yaml` to define custom workflows, govern the artifact lifecycle, specify templates and instructions, control the `apply` phase, and determine resolution precedence across project and user roots.

Sources: [schemas/spec-driven/schema.yaml:1-176](), [src/core/artifact-graph/types.ts:1-56]()

---

## 1. Schema Architecture and Definition

A **schema** is a declarative specification defined in `schema.yaml` that models the lifecycle of changes as a dependency graph of artifacts [schemas/spec-driven/schema.yaml:1-176](). It decouples the workflow structure from the underlying CLI tooling and AI assistants, enabling teams to define custom workflows without modifying core code.

Each schema specifies:
- The ordered set of documents (artifacts) required to complete a change.
- The path patterns generated by each artifact.
- The markdown template used to scaffold new documents.
- Detailed instructions injected into AI tool contexts when drafting artifacts.
- The prerequisite dependencies (`requires`) required before an artifact becomes ready.
- The implementation gateway (`apply` block) governing when coding tasks can begin.

Sources: [schemas/spec-driven/schema.yaml:1-176](), [src/core/artifact-graph/types.ts:24-31]()

---

## 2. Schema File Format and Validation

Schemas live in a self-contained directory containing `schema.yaml` and a `templates/` subdirectory [docs-lab/customize/schemas.md:33-45]().

### Top-Level and Artifact Schema Fields

The internal data structures are parsed and validated using Zod schemas (`SchemaYaml`, `ArtifactDef`, `ApplyConfig`) [src/core/artifact-graph/schema.ts:31-38]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | string | Unique identifier for the schema in kebab-case [src/commands/schema.ts:241-243]() |
| `version` | integer | Schema version identifier |
| `description` | string | Human-readable explanation of the workflow |
| `artifacts` | array | Ordered collection of artifact definitions (`ArtifactDef`) [src/core/artifact-graph/types.ts:4-11]() |
| `apply` | object | Optional configuration controlling the implementation phase [src/core/artifact-graph/types.ts:14-21]() |

### Validation and Integrity Checks

The system enforces strict integrity constraints during schema loading and validation (`validateSchema`):
- **Zod Schema Compliance**: Validates YAML fields against `SchemaYaml` structure definitions [src/core/artifact-graph/schema.ts:31-38]().
- **Dependency Validation**: Detects circular dependencies and dangling references where an artifact requires an undefined ID [src/core/artifact-graph/schema.ts:54-84]().
- **Template Verification**: Confirms that every declared `template` file exists within the schema's `templates/` directory and remains safely contained within bounds [src/commands/schema.ts:205-227]().

Sources: [src/core/artifact-graph/schema.ts:31-84](), [src/commands/schema.ts:141-236](), [src/core/artifact-graph/types.ts:1-56]()

---

## 3. The Built-In `spec-driven` Schema

OpenSpec ships with a default built-in schema named `spec-driven` [schemas/spec-driven/schema.yaml:1](). It models a rigorous specification-first workflow where changes proceed from a proposal through delta specifications and design documents to executable tasks.

Title: spec-driven artifact dependency graph
```mermaid
graph TD
  proposal["proposal (proposal.md)"]
  specs["specs (specs/**/*.md)"]
  design["design (design.md)"]
  tasks["tasks (tasks.md)"]
  apply["apply phase (requires: tasks)"]

  proposal -->|"requires"| specs
  proposal -->|"requires"| design
  specs -->|"requires"| tasks
  design -->|"requires"| tasks
  tasks -->|"apply.requires"| apply
```
Sources: [schemas/spec-driven/schema.yaml:1-176](), [src/core/artifact-graph/types.ts:14-21]()

### Built-In Artifact Inventory

| Artifact ID | `generates` Pattern | `requires` | Purpose Description |
| :--- | :--- | :--- | :--- |
| `proposal` | `proposal.md` | `[]` | Establishes motivation (`why`), affected capabilities, and impact [schemas/spec-driven/schema.yaml:5-48]() |
| `specs` | `specs/**/*.md` | `[proposal]` | Defines behavior contracts via requirements and scenarios [schemas/spec-driven/schema.yaml:50-130]() |
| `design` | `design.md` | `[proposal]` | Outlines architecture, goals, key decisions, and trade-offs [schemas/spec-driven/schema.yaml:131-144]() |
| `tasks` | `tasks.md` | `[specs, design]` | Provides trackable checkbox implementation steps [schemas/spec-driven/schema.yaml:146-168]() |

Sources: [schemas/spec-driven/schema.yaml:1-176]()

---

## 4. Schema Resolution Precedence and Search Paths

When the CLI or core engine needs to load a schema, it resolves the schema name and locates its directory using a strict precedence hierarchy.

Title: Schema resolution hierarchy Code Entity Space
```mermaid
graph TD
  CLI["CLI Flag (--schema)"] --> resolve["resolveSchema() / getSchemaDir()"]
  Meta[".openspec.yaml (schema field)"] --> resolve
  Config["openspec/config.yaml (schema field)"] --> resolve
  Default["Default ('spec-driven')"] --> resolve

  resolve --> projectDir["Project Local: openspec/schemas/"]
  resolve --> userDir["User Override: ~/.local/share/openspec/schemas/"]
  resolve --> packageDir["Package Built-in: schemas/"]

  projectDir -->|"Shadows"| userDir
  userDir -->|"Shadows"| packageDir
```
Sources: [src/core/artifact-graph/resolver.ts:127-169](), [src/commands/schema.ts:59-117]()

### Resolution Hierarchy

1. **CLI Flag**: Explicitly passed via `--schema <name>`.
2. **Change Metadata**: The `schema` field declared inside a change's `.openspec.yaml`.
3. **Project Configuration**: The `schema` field defined in project-level `openspec/config.yaml` [openspec/config.yaml:1-1]().
4. **System Default**: Fallback to the built-in `spec-driven` schema [src/core/artifact-graph/resolver.ts:135-139]().

### Search Path Precedence

Once the name is resolved, `getSchemaDir` scans locations in decreasing order of specificity:
- **Project-Local**: `<projectRoot>/openspec/schemas/<name>/` [src/core/artifact-graph/resolver.ts:144-149]()
- **User-Level Override**: `${XDG_DATA_HOME}/openspec/schemas/<name>/` (or platform equivalent) [src/core/artifact-graph/resolver.ts:152-161]()
- **Package Built-In**: Bundled with the distribution package [src/core/artifact-graph/resolver.ts:165-169]()

Sources: [src/core/artifact-graph/resolver.ts:127-172](), [src/commands/schema.ts:59-117]()

---

## 5. Runtime Flow: From Schema to Instructions

The core engine transforms static schema definitions and templates into dynamic AI agent instructions and runtime context states.

Title: Instruction generation pipeline Code Entity Space
```mermaid
sequenceDiagram
  participant CLI as "CLI Command Handler"
  participant Loader as "loadChangeContext()"
  participant Resolver as "resolveSchema()"
  participant Graph as "ArtifactGraph"
  participant State as "detectCompleted()"

  CLI->>Loader: loadChangeContext(projectRoot, changeName)
  Loader->>Resolver: resolveSchema(name, projectRoot)
  Resolver-->>Loader: SchemaYaml
  Loader->>Graph: new ArtifactGraph(schema)
  Loader->>State: detectCompleted(graph, changeDir)
  State-->>Loader: CompletedSet
  Loader-->>CLI: ChangeContext

  CLI->>Loader: generateInstructions(context, artifactId)
  Loader->>Loader: loadTemplate(schemaName, templatePath)
  Loader-->>CLI: ArtifactInstructions
```
Sources: [src/core/artifact-graph/resolver.ts:182-211](), [src/core/artifact-graph/types.ts:4-31]()

When `generateInstructions` executes, it synthesizes an `ArtifactInstructions` structure combining:
- **Template Content**: Loaded from the schema's `templates/` directory [src/commands/schema.ts:206-208]().
- **Instruction Guidance**: The specific `instruction` block defined in `schema.yaml` for that artifact [src/core/artifact-graph/types.ts:9]().
- **Project Context**: Global guidelines and language settings from `openspec/config.yaml` [openspec/config.yaml:3-20]().
- **Artifact Rules**: Per-artifact rules defined in configuration [openspec/config.yaml:21-36]().

Sources: [src/core/artifact-graph/resolver.ts:182-211](), [src/core/artifact-graph/types.ts:4-31](), [openspec/config.yaml:3-36]()

---

## 6. Artifact Status and the Apply Phase

The `ArtifactGraph` engine computes the operational status of every artifact within a change directory based on file existence and dependency completion [src/core/artifact-graph/types.ts:4-21]().

### Artifact States

| State | Definition |
| :--- | :--- |
| `done` | The artifact's target file(s) exist on disk (verified via exact or glob pattern matching) [src/core/artifact-graph/types.ts:6]() |
| `ready` | All prerequisite dependencies (`requires`) are marked `done`; the agent can produce this artifact now |
| `blocked` | One or more prerequisite dependencies are incomplete (`done: false`) |

### The Apply Phase Gate

The schema's `apply` block governs when implementation can begin. For example, in the `spec-driven` schema:
```yaml
apply:
  requires:
    - tasks
  tracks: tasks.md
```
This specifies that implementation (`openspec apply`) remains blocked until `tasks.md` exists, and coding progress is tracked via checkbox parsing inside `tasks.md`. If no `apply` block is declared, the system defaults to requiring all defined workflow artifacts to be complete before implementation starts.

Sources: [schemas/spec-driven/schema.yaml:170-176](), [src/core/artifact-graph/types.ts:14-21]()

---

## 7. Custom Schema Creation and Sharing

Teams can customize workflows by forking existing schemas or creating new ones from scratch [docs-lab/customize/schemas.md:67-73]().

### Forking and Scaffolding Commands

- **`openspec schema fork <source> <name>`**: Copies an existing schema (such as `spec-driven`) into project-local `openspec/schemas/<name>` for customization [docs-lab/customize/schemas.md:74-88]().
- **`openspec schema init <name>`**: Scaffolds a new empty schema structure with customizable artifact IDs [docs-lab/customize/schemas.md:110-120]().
- **`openspec schema validate <name>`**: Verifies schema integrity, missing templates, and dependency graphs before execution [docs-lab/customize/schemas.md:92-99]().

Once validated, pointing `openspec/config.yaml` to the custom schema name instantly applies the new workflow rules to all subsequent change proposals [docs-lab/customize/schemas.md:100-107]().

Sources: [docs-lab/customize/schemas.md:67-151]()

---

# Page: Task Progress Tracking

# Task Progress Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/schemas/schema-yaml.md](docs-lab/reference/schemas/schema-yaml.md)
- [openspec/specs/artifact-graph/spec.md](openspec/specs/artifact-graph/spec.md)
- [src/core/artifact-graph/outputs.ts](src/core/artifact-graph/outputs.ts)
- [src/utils/task-progress.ts](src/utils/task-progress.ts)
- [test/cli-e2e/apply-wrapped-tasks.test.ts](test/cli-e2e/apply-wrapped-tasks.test.ts)
- [test/commands/apply-instructions-tasks.test.ts](test/commands/apply-instructions-tasks.test.ts)
- [test/core/artifact-graph/outputs.test.ts](test/core/artifact-graph/outputs.test.ts)
- [test/core/artifact-graph/state.test.ts](test/core/artifact-graph/state.test.ts)
- [test/core/task-checkboxes.test.ts](test/core/task-checkboxes.test.ts)
- [test/utils/task-progress.list-markers.test.ts](test/utils/task-progress.list-markers.test.ts)
- [test/utils/task-progress.test.ts](test/utils/task-progress.test.ts)

</details>



This page documents how OpenSpec tracks implementation progress within a change, focusing on the parsing of `tasks.md` files for checkbox completion, counting mechanics, artifact resolution, validation rules, and integration with commands such as listing, validation, and archiving.

Sources: [src/utils/task-progress.ts:1-140]()

---

## Overview and Purpose

Within each change directory, `tasks.md` (or files matched by schema globs) declare implementation tasks using Markdown checkboxes. OpenSpec reads these files to calculate completion metrics, gate archiving workflows, display inline progress summaries in listings, and validate reference integrity. 

All completion state derives directly from checkbox marks within the task content without separate state files.

Sources: [src/utils/task-progress.ts:7-54]()

---

## Checkbox Syntax and List Marker Support

OpenSpec parses tasks under any standard CommonMark list marker followed by a checkbox. The regex pattern `TASK_LINE_PATTERN` defined in `src/utils/task-progress.ts` handles this normalization:

```typescript
const TASK_LINE_PATTERN = /^\s*(?:[-*+]|\d{1,9}[.)])\s*\[(?:\s*([^\]\s]?)\s*\](?![([])|\s+\])\s*(.*)/;
```

- **List Markers:** Unordered (`-`, `*`, `+`) and ordered numeric up to nine digits followed by `.` or `)`.
- **Checkbox States:** `[x]`/`[X]` evaluates as completed (`done: true`). Empty `[]`, padded `[ x ]`, or any unrecognised marker (such as `[~]`) evaluates as incomplete (`done: false`), preventing silent dropping of work.
- **Link Escapes:** Excludes brackets followed immediately by `(` or `[` to prevent Markdown links from registering as phantom tasks.

Sources: [src/utils/task-progress.ts:55-56](), [test/utils/task-progress.list-markers.test.ts:15-101]()

---

## Parsing and Counting Implementation

The core parser function `parseTaskLines(content: string)` defined in `src/utils/task-progress.ts` splits document content by lines and matches against `TASK_LINE_PATTERN`, returning a list of `ParsedTask` objects. Additionally, `parseLocatedTaskLines` tracks line numbers and handles wrapped multiline task descriptions.

```typescript
export function parseTaskLines(content: string): ParsedTask[] { ... }
```

The counting logic aggregates totals and completions from the parsed task stream.

Sources: [src/utils/task-progress.ts:74-76](), [src/utils/task-progress.ts:126-140]()

---

## Tracked-Tasks Artifact Resolution and Glob Aggregation

OpenSpec resolves task progress through the schema's tracked-tasks artifact rather than a hardcoded path.

- `findTrackedTasksArtifact(schema: SchemaYaml)` inspects `schema.apply.tracks` or falls back to the artifact ID `tasks`.
- `resolveTrackedTasksGlob(changeDir, projectRoot, schemaGlobCache)` resolves the output glob and memoizes the lookup via `SchemaGlobCache` for performance during bulk operations.
- `getTaskProgressForChange()` reads all matched files within the specified change directory, aggregating total and completed counts while ignoring archives and sibling changes.

Sources: [src/utils/task-progress.ts:1-140](), [test/utils/task-progress.test.ts:18-146]()

---

## Task Numbering and Checkbox Presence Validation

In addition to progress counters, validation routines inspect task files:

- **Task Numbering Validation:** `findTaskNumberingIssues()` checks that task IDs correspond to prefixed group headings and that IDs remain unique across all tracked files.
- **Checkbox Presence Validation:** `findMissingTaskCheckboxIssues()` scans files for list items lacking any checkbox structure, reporting warnings when plain bullet lists are detected where tasks are expected.

Sources: [src/core/validation/task-checkboxes.ts:1-130](), [src/core/validation/task-numbering.ts:1-80](), [test/core/task-checkboxes.test.ts:1-150]()

---

## Integration with Commands and Workflows

Task progress metrics feed directly into several CLI commands:

- **`openspec list`:** Displays `completedTasks` and `totalTasks` per change in text or JSON formats.
- **`openspec validate --archived`:** Ensures past archived changes contain zero incomplete tasks and no unreadable task files.
- **`openspec archive`:** Acts as a hard validation gate; refuses to archive changes unless all tracked tasks are completed (`completed === total`).

Sources: [test/utils/task-progress.list-markers.test.ts:104-168]()

---

## Data Structures

The task progress types are defined in `src/utils/task-progress.ts`:

```typescript
export interface ParsedTask {
  done: boolean;
  description: string;
}

export interface TaskProgress {
  total: number;
  completed: number;
}

export interface TaskProgressDetail extends TaskProgress {
  unreadable: string[];
}
```

Sources: [src/utils/task-progress.ts:57-91]()

---

## Architecture and Data Flow

### Natural Language Space to Code Entity Space: Task Resolution

```mermaid
flowchart TD
    NL1[""tasks.md Markdown file with checkboxes""] --> C1[""parseTaskLines(content) function in src/utils/task-progress.ts""]
    C1 --> C2[""countTasksFromContent(content) aggregation""]
    
    NL2[""Schema apply.tracks definition in schema.yaml""] --> C3[""findTrackedTasksArtifact(schema) function""]
    C3 --> C4[""resolveTrackedTasksGlob() with SchemaGlobCache""]
    
    C2 --> C5[""getTaskProgressForChange() coordinator""]
    C4 --> C5
    
    C5 --> C6[""ChangeCommand.list() & ArchiveCommand validation gates""]

    subgraph CodeEntitySpace ["Code Entity Space"]
        C1
        C2
        C3
        C4
        C5
        C6
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1
        NL2
    end
```

Sources: [src/utils/task-progress.ts:55-147]()

### Task Progress Data Flow Diagram

```mermaid
flowchart TD
    TM[""tasks.md files matching glob""] --> RS[""resolveTrackedTasksGlob()""]
    RS --> FR[""fs.readFile for each match""]
    FR --> PT[""parseTaskLines(content)""]
    PT --> CT[""countTasksFromContent()""]
    CT --> GP[""getTaskProgressForChange()""]

    GP --> CMDList[""openspec list""]
    GP --> CMDArchive[""openspec archive gating""]
    GP --> CMDValidate[""openspec validate --archived""]

    TM --> NV[""findTaskNumberingIssues()""]
    TM --> CB[""findMissingTaskCheckboxIssues()""]
    NV --> CMDValidate
    CB --> CMDValidate
```

Sources: [src/utils/task-progress.ts:74-147](), [test/utils/task-progress.test.ts:74-118]()

---

## References

- Task parsing and counting: `src/utils/task-progress.ts` [1-140]()
- Task numbering validation: `src/core/validation/task-numbering.ts` [1-80]()
- Checkbox presence validation: `src/core/validation/task-checkboxes.ts` [1-130]()
- CLI integration and tests: `test/utils/task-progress.list-markers.test.ts` [1-168](), `test/utils/task-progress.test.ts` [1-146]()

Sources: [src/utils/task-progress.ts](), [src/core/validation/task-numbering.ts](), [src/core/validation/task-checkboxes.ts](), [test/utils/task-progress.list-markers.test.ts](), [test/utils/task-progress.test.ts]()

---

# Page: Artifact Graph System

# Artifact Graph System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/schemas/schema-yaml.md](docs-lab/reference/schemas/schema-yaml.md)
- [openspec/specs/artifact-graph/spec.md](openspec/specs/artifact-graph/spec.md)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/commands/workflow/new-change.ts](src/commands/workflow/new-change.ts)
- [src/commands/workflow/templates.ts](src/commands/workflow/templates.ts)
- [src/core/artifact-graph/index.ts](src/core/artifact-graph/index.ts)
- [src/core/artifact-graph/outputs.ts](src/core/artifact-graph/outputs.ts)
- [src/core/artifact-graph/resolver.ts](src/core/artifact-graph/resolver.ts)
- [src/core/artifact-graph/types.ts](src/core/artifact-graph/types.ts)
- [src/core/completions/completion-provider.ts](src/core/completions/completion-provider.ts)
- [src/utils/task-progress.ts](src/utils/task-progress.ts)
- [test/cli-e2e/apply-wrapped-tasks.test.ts](test/cli-e2e/apply-wrapped-tasks.test.ts)
- [test/cli-e2e/startup-modules.test.ts](test/cli-e2e/startup-modules.test.ts)
- [test/commands/apply-instructions-tasks.test.ts](test/commands/apply-instructions-tasks.test.ts)
- [test/commands/schema-fork-fidelity.test.ts](test/commands/schema-fork-fidelity.test.ts)
- [test/commands/schema.test.ts](test/commands/schema.test.ts)
- [test/core/artifact-graph/outputs.test.ts](test/core/artifact-graph/outputs.test.ts)
- [test/core/artifact-graph/resolver.test.ts](test/core/artifact-graph/resolver.test.ts)
- [test/core/artifact-graph/state.test.ts](test/core/artifact-graph/state.test.ts)
- [test/core/cli-is-json-run.test.ts](test/core/cli-is-json-run.test.ts)
- [test/core/completions/generators/zsh-generator.test.ts](test/core/completions/generators/zsh-generator.test.ts)
- [test/utils/task-progress.list-markers.test.ts](test/utils/task-progress.list-markers.test.ts)
- [test/utils/task-progress.test.ts](test/utils/task-progress.test.ts)

</details>



## Purpose and Scope

The Artifact Graph System in OpenSpec is the execution engine managing artifact dependencies, completion state tracking, topological sorting, and readiness computation within change workflows (`[src/core/artifact-graph/graph.ts:8-194]()`, `[src/core/artifact-graph/state.ts:5-30]()`). It enables non-linear, flexible workflows where a change consists of multiple artifacts linked by explicit dependency declarations (`[openspec/specs/artifact-graph/spec.md:3-20]()`). The subsystem resides under `src/core/artifact-graph/` and exposes components for schema parsing, DAG construction, state detection, filesystem output resolution, and AI instruction generation (`[src/core/artifact-graph/index.ts:1-56]()`).

Sources: `[openspec/specs/artifact-graph/spec.md:3-20]()`, `[src/core/artifact-graph/index.ts:1-56]()`, `[src/core/artifact-graph/graph.ts:8-194]()`, `[src/core/artifact-graph/state.ts:5-30]()`

---

## Core Concepts

### Artifacts and Their Dependency Graph

An **artifact** represents a discrete document or output related to a change. Each artifact is defined via schema attributes (`[docs-lab/reference/schemas/schema-yaml.md:46-56]()`):

- `id`: Unique string identifier (`[docs-lab/reference/schemas/schema-yaml.md:50]()`).
- `template`: Relative path to the format template (`[docs-lab/reference/schemas/schema-yaml.md:53]()`).
- `generates`: Output path or glob pattern (`[docs-lab/reference/schemas/schema-yaml.md:51]()`).
- `requires`: Prerequisite artifact IDs (`[docs-lab/reference/schemas/schema-yaml.md:55]()`).
- `description`: Human-readable summary (`[docs-lab/reference/schemas/schema-yaml.md:52]()`).

Artifacts form a directed acyclic graph (DAG) evaluated by `ArtifactGraph` (`[src/core/artifact-graph/graph.ts:8-61]()`).

Diagrammatic Bridge: Mapping Schema Entities to `ArtifactGraph` and Code Execution:

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Concepts"]
        SchemaDef[""Schema Definition (schema.yaml)""]
        ArtifactNode[""Artifact Node (proposal, specs, design, tasks)""]
        DepEdge[""Requires Dependency (requires: [proposal])""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ParseSchema["""parseSchema(yamlContent: string) -> Schema"""]
        ArtifactGraphClass["""ArtifactGraph class (src/core/artifact-graph/graph.ts)"""]
        GraphMap["""ArtifactGraph.artifacts: Map<string, Artifact>"""]
        TopSort["""ArtifactGraph.getBuildOrder() -> string[]"""]
    end

    SchemaDef --> ParseSchema
    ArtifactNode --> GraphMap
    DepEdge --> ArtifactGraphClass
    ParseSchema --> ArtifactGraphClass
    GraphMap --> TopSort
```

Sources: `[docs-lab/reference/schemas/schema-yaml.md:46-56]()`, `[src/core/artifact-graph/graph.ts:8-61]`, `[src/core/artifact-graph/schema.ts:15-80]`

### Artifact State Machine

At runtime, artifact states are computed relative to filesystem outputs via `detectCompleted()` (`[src/core/artifact-graph/state.ts:5-30]()`) and instruction context (`[src/core/artifact-graph/instruction-loader.ts:143-157]()`). Each artifact is in one of four states: `BLOCKED`, `READY`, `DONE`, or `SKIPPED`.

```mermaid
stateDiagram-v2
    [*] --> BLOCKED: "loadChangeContext() detects missing deps"
    BLOCKED --> READY: "detectCompleted() marks all requires done"
    READY --> DONE: "resolveArtifactOutputs() finds files on disk"
    READY --> SKIPPED: "Change metadata sets skip_specs: true"
    DONE --> [*]: "Artifact finished"
    SKIPPED --> [*]: "Bypassed without file creation"

    note right of BLOCKED
        "Missing dependencies listed in ArtifactStatus.missingDeps"
    end note

    note right of READY
        "status: 'ready' - generateInstructions() ready to execute"
    end note

    note right of DONE
        "Unlocks downstream graph nodes"
    end note
```

Sources: `[src/core/artifact-graph/instruction-loader.ts:143-157]`, `[src/core/artifact-graph/state.ts:5-30]`, `[src/core/artifact-graph/outputs.ts:167-169]`

---

## Schema Validation and Loading

Schemas are validated via `parseSchema()` and `validateSchema()` functions (`[src/core/artifact-graph/schema.ts:15-182]()`). The validation engine enforces:
- Unique artifact IDs across the schema (`[openspec/specs/artifact-graph/spec.md:25-27]()`).
- Valid `requires` references pointing to existing artifact IDs (`[openspec/specs/artifact-graph/spec.md:21-24]()`).
- Absence of cyclic dependencies detected via depth-first search (`[openspec/specs/artifact-graph/spec.md:17-20]()`).
- Consistency for optional `apply` settings (`[docs-lab/reference/schemas/schema-yaml.md:123-159]()`).

Sources: `[src/core/artifact-graph/schema.ts:15-182]`, `[openspec/specs/artifact-graph/spec.md:17-28]`, `[docs-lab/reference/schemas/schema-yaml.md:123-159]`

---

## ArtifactGraph Class: Core Graph Engine

The `ArtifactGraph` class (`[src/core/artifact-graph/graph.ts:8-194]()`) encapsulates graph traversal and topological sorting.

- `fromSchema()` / `fromYaml()`: Instantiates the graph from validated structures (`[src/core/artifact-graph/graph.ts:12-61]()`).
- `getBuildOrder()`: Computes topological execution order using Kahn's algorithm, respecting schema declaration order for tie-breaking (`[src/core/artifact-graph/graph.ts:90-139]()`).
- `getReadyArtifacts()`: Identifies artifacts whose prerequisites are fully met (`[src/core/artifact-graph/graph.ts:140-161]()`).
- `getBlockedArtifacts()`: Computes unmet dependencies for unready nodes (`[src/core/artifact-graph/graph.ts:176-193]()`).

Sources: `[src/core/artifact-graph/graph.ts:8-194]`, `[openspec/specs/artifact-graph/spec.md:33-52]`

---

## Filesystem Output Resolution and Completion Detection

Output matching is handled by `resolveArtifactOutputs()` (`[src/core/artifact-graph/outputs.ts:1-383]()`), which supports literal paths, glob patterns (`*`, `?`, `[]`), brace expansions (`{a,b}`), and extglobs (`@(a|b)`).

Diagrammatic Bridge: Mapping Natural Output Globs to Filesystem Inspection Code:

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Generates Configuration"]
        GlobPattern[""Generates Pattern (generates: specs/**/*.md)""]
        LiteralPath[""Literal Path (generates: proposal.md)""]
    end

    subgraph CodeEntitySpace ["Resolution & State Engine"]
        IsGlob["""isGlobPattern(pattern: string) -> boolean"""]
        ResolveOutputs["""resolveArtifactOutputs(changeDir: string, pattern: string) -> string[]"""]
        GlobEngine["""tinyglobby.globSync() / picomatch"""]
        FsCheck["""fs.statSync() / FileSystemUtils.canonicalizeExistingPath()"""]
        DetectCompleted["""detectCompleted(graph: ArtifactGraph, changeDir: string) -> CompletedSet"""]
    end

    GlobPattern --> IsGlob
    LiteralPath --> IsGlob
    IsGlob -->|true| ResolveOutputs
    IsGlob -->|false| ResolveOutputs
    ResolveOutputs --> GlobEngine
    ResolveOutputs --> FsCheck
    GlobEngine --> DetectCompleted
    FsCheck --> DetectCompleted
```

Sources: `[src/core/artifact-graph/outputs.ts:1-169]`, `[src/core/artifact-graph/state.ts:5-37]`, `[test/core/artifact-graph/outputs.test.ts:1-178]`

---

## Readiness and Completion Computation

The `detectCompleted()` function (`[src/core/artifact-graph/state.ts:5-37]()`) scans the change directory against artifact `generates` patterns to yield a `CompletedSet` (`Set<string>`). This set drives `ArtifactGraph` queries for ready and blocked states (`[src/core/artifact-graph/graph.ts:140-193]()`).

Sources: `[src/core/artifact-graph/state.ts:5-37]`, `[src/core/artifact-graph/graph.ts:140-193]`

---

## Instruction Generation and Dependency Resolution

The instruction loader subsystem (`[src/core/artifact-graph/instruction-loader.ts:1-569]()`) assembles prompts and command metadata for agents.

- `loadChangeContext()`: Initializer that reads metadata, builds `ArtifactGraph`, and evaluates completion sets (`[src/core/artifact-graph/instruction-loader.ts:50-75]()`).
- `generateInstructions()`: Builds the AI instruction object including template content, dependency statuses, and project rules (`[src/core/artifact-graph/instruction-loader.ts:87-126]()`).
- `formatChangeStatus()`: Serializes comprehensive status reports for CLI text and JSON output surfaces (`[src/core/artifact-graph/instruction-loader.ts:175-188]()`).

Sources: `[src/core/artifact-graph/instruction-loader.ts:1-570]`, `[src/commands/workflow/status.ts:67-186]`

---

## Summary Table: Key Components and Responsibilities

| Component or Function | Location | Description |
|---|---|---|
| `ArtifactGraph` class | `[src/core/artifact-graph/graph.ts:8-194]()` | Encapsulates artifact DAG, topological sorting, and readiness |
| `parseSchema()` | `[src/core/artifact-graph/schema.ts:15-182]()` | YAML parsing and validation of artifact schemas |
| `detectCompleted()` | `[src/core/artifact-graph/state.ts:5-37]()` | Filesystem scanner detecting completed artifact outputs |
| `resolveArtifactOutputs()` | `[src/core/artifact-graph/outputs.ts:1-383]()` | Resolves output globs/literals to concrete paths safely |
| `loadChangeContext()` | `[src/core/artifact-graph/instruction-loader.ts:50-75]()` | Loads graph context and completion state for changes |
| `generateInstructions()` | `[src/core/artifact-graph/instruction-loader.ts:87-126]()` | Assembles prompt packages with templates and dependencies |
| `formatChangeStatus()` | `[src/core/artifact-graph/instruction-loader.ts:175-188]()` | Formats change status payloads for CLI consumption |

Sources: `[src/core/artifact-graph/graph.ts:8-194]`, `[src/core/artifact-graph/schema.ts:15-182]`, `[src/core/artifact-graph/state.ts:5-37]`, `[src/core/artifact-graph/outputs.ts:1-384]`, `[src/core/artifact-graph/instruction-loader.ts:50-188]`

---

# Page: AI Tool Integration

# AI Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs-lab/reference/supported-tools.md](docs-lab/reference/supported-tools.md)
- [src/core/command-generation/adapters/index.ts](src/core/command-generation/adapters/index.ts)
- [src/core/command-generation/registry.ts](src/core/command-generation/registry.ts)
- [src/core/config.ts](src/core/config.ts)
- [test/core/available-tools.test.ts](test/core/available-tools.test.ts)
- [test/core/command-generation/adapters.test.ts](test/core/command-generation/adapters.test.ts)
- [test/core/command-generation/registry.test.ts](test/core/command-generation/registry.test.ts)
- [test/core/init.test.ts](test/core/init.test.ts)
- [test/core/shared/tool-detection.test.ts](test/core/shared/tool-detection.test.ts)
- [test/core/update.test.ts](test/core/update.test.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how OpenSpec integrates with over 20 AI coding assistants using a lightweight, file-based approach. OpenSpec relies on auto-discovered Agent Skills and tool-specific command files without requiring plugins, servers, or API keys. 

As a parent page, this document introduces the core concepts and architecture of the integration system. For in-depth instructions, file formats, and extension guides, please refer to the child pages:
- [Supported Tools](#5.1) — List of supported AI tools, their tool IDs, directory paths, aliases, and detection logic.
- [Agent Skills System](#5.2) — The `SKILL.md` structure with YAML frontmatter, shared `.agents/skills` delivery, cross-editor compatibility, and skill generation.
- [Slash Commands and Workflows](#5.3) — Generation of `/opsx:` slash commands from workflow definitions and invocation patterns across tools.
- [Configuration Files](#5.4) — AI tool config file formats, managed content markers, and update preservation.
- [Command Adapter System](#5.5) — The `ToolCommandAdapter` interface, `CommandAdapterRegistry`, and the `getFilePath`/`formatFile` contract.
- [Extending Tool Support](#5.6) — Guidelines for adding new AI tool support including adapter creation, registry registration, and testing.
- [Command Reference Transformations](#5.7) — Tool-specific reference formatting rules like OpenCode hyphenated references and Pi prompt formats.

Sources: [src/core/config.ts:40-85](), [test/core/command-generation/registry.test.ts:72-96]()

---

## Architectural Overview

OpenSpec coordinates tool integration through configuration definitions (`AI_TOOLS`), command adapters (`CommandAdapterRegistry`), and project initialization or update commands (`InitCommand`, `UpdateCommand`).

```mermaid
flowchart TB
  subgraph "NaturalLanguageSpace"
    NLTool[""User-Facing AI Assistant (e.g. Claude Code, Cursor)""]
  end

  subgraph "CodeEntitySpace"
    Config[""AI_TOOLS definition in src/core/config.ts""]
    Registry[""CommandAdapterRegistry in src/core/command-generation/registry.ts""]
    Adapter[""ToolCommandAdapter implementation (e.g. claudeAdapter)""]
    Init[""InitCommand / UpdateCommand in src/core/init.ts""]
  end

  NLTool --> Init
  Init --> Config
  Config --> Registry
  Registry --> Adapter
```
*Figure 1: Bridging natural language AI tool references to internal code entities.*

Sources: [src/core/config.ts:40-85](), [src/core/init.ts:63-106](), [src/core/command-generation/registry.ts:47-121]()

---

## Integration Sub-Topics

### Supported Tools
OpenSpec supports a wide variety of assistants by mapping tool identifiers to specific directory conventions (e.g., `.claude`, `.cursor`, `.amazonq`). Detection utilities automatically inspect the project workspace to discover available tools and apply appropriate configurations. For details, see [Supported Tools](#5.1).

Sources: [src/core/config.ts:102-130](), [test/core/available-tools.test.ts:28-76]()

### Agent Skills System
Workflows are delivered via Agent Skills (`SKILL.md` files with YAML frontmatter) shared across editors through a centralized `.agents/skills` directory, with symbolic links or direct files created for editors requiring tool-specific paths. For details, see [Agent Skills System](#5.2).

Sources: [src/core/config.ts:3-16](), [docs-lab/reference/supported-tools.md:9-38]()

### Slash Commands and Workflows
Workflows define high-level actions (`explore`, `propose`, `apply`, etc.) which are compiled into tool-native slash commands or prompts using specific invocation patterns. For details, see [Slash Commands and Workflows](#5.3).

Sources: [src/core/config.ts:3-16](), [test/core/command-generation/adapters.test.ts:47-90]()

### Configuration Files
Tool configurations manage how prompts and settings are read by the target assistant, employing managed content markers to allow safe updates without destroying user customizations. For details, see [Configuration Files](#5.4).

Sources: [src/core/config.ts:18-21]()

### Command Adapter System
To accommodate differing requirements across AI tools, OpenSpec implements a modular command adapter pattern. Each tool provides an adapter implementing the `ToolCommandAdapter` interface, registered centrally in `CommandAdapterRegistry`. For details, see [Command Adapter System](#5.5).

Sources: [src/core/command-generation/registry.ts:47-121](), [test/core/command-generation/registry.test.ts:5-70]()

### Extending Support
Adding support for a new AI coding assistant involves creating a new command adapter, registering it in the central registry, defining its skill directories, and writing verification tests. For details, see [Extending Tool Support](#5.6).

Sources: [src/core/command-generation/registry.ts:92-103](), [test/core/command-generation/adapters.test.ts:47-124]()

### Command Reference Transformations
Different editors interpret command syntax and references differently. OpenSpec handles these variations through dedicated reference transformations, such as hyphenated references for OpenCode or specialized prompt formatting for Pi. For details, see [Command Reference Transformations](#5.7).

Sources: [test/core/command-generation/adapters.test.ts:125-154]()

---

## Command Generation Pipeline

```mermaid
flowchart TD
  subgraph "CodeEntitySpace"
    GetCmd[""getCommandContents() in src/core/shared/skill-generation.ts""]
    Reg[""CommandAdapterRegistry.get(toolId)""]
    Path[""adapter.getFilePath(commandId)""]
    Format[""adapter.formatFile(content)""]
  end

  subgraph "OutputSpace"
    Disk[""Generated Tool Configuration Files on Disk""]
  end

  GetCmd --> Reg
  Reg --> Path
  Path --> Format
  Format --> Disk
```
*Figure 2: The command generation execution pipeline translating workflow definitions into files.*

Sources: [src/core/command-generation/registry.ts:96-121](), [test/core/command-generation/adapters.test.ts:47-90]()

---

# Page: Supported Tools

# Supported Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs-lab/reference/supported-tools.md](docs-lab/reference/supported-tools.md)
- [src/core/available-tools.ts](src/core/available-tools.ts)
- [src/core/command-generation/adapters/index.ts](src/core/command-generation/adapters/index.ts)
- [src/core/command-generation/registry.ts](src/core/command-generation/registry.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/shared-skill-target.ts](src/core/shared-skill-target.ts)
- [test/core/available-tools.test.ts](test/core/available-tools.test.ts)
- [test/core/command-generation/adapters.test.ts](test/core/command-generation/adapters.test.ts)
- [test/core/command-generation/registry.test.ts](test/core/command-generation/registry.test.ts)
- [test/core/init.test.ts](test/core/init.test.ts)
- [test/core/shared-skill-target.test.ts](test/core/shared-skill-target.test.ts)
- [test/core/shared/tool-detection.test.ts](test/core/shared/tool-detection.test.ts)
- [test/core/update.test.ts](test/core/update.test.ts)

</details>



This page provides a technical reference for all AI coding assistants supported by OpenSpec, their tool identifiers, directory conventions, skill-linking behaviors, and the adapter-based integration architecture. OpenSpec supports over 30 AI tools through a dual integration strategy: universal **skills** (following the Skills RFC under `.agents/skills/`) and tool-specific **commands** (via specialized adapters).

## Purpose and Scope

The OpenSpec tool integration subsystem maps natural-language tool identities to concrete filesystem paths, configuration metadata, and command generation adapters. This enables the CLI (`InitCommand`, `UpdateCommand`) to auto-detect installed coding assistants, configure appropriate execution surfaces, and maintain synchronization across diverse editor ecosystems.

Sources: [src/core/config.ts:23-40](), [src/core/available-tools.ts:1-27]()

---

## Tool Support Architecture

OpenSpec integrates with AI tools using a two-layer approach managed by the configuration registry and command adapters. Tools are defined in the `AI_TOOLS` array, which specifies tool identifiers, skill paths, detection heuristics, and adapter mappings.

### Natural Language Space to Code Entity Space: Tool Integration Data Flow

The following diagram bridges user-facing AI tool names (Natural Language Space) to the internal TypeScript classes, arrays, and functions (Code Entity Space) that orchestrate their integration and command formatting.

```mermaid
graph TB
  subgraph "NaturalLanguageSpace"
    claudeNL["Claude Code"]
    cursorNL["Cursor"]
    devinNL["Devin Desktop"]
    codexNL["Codex"]
  end

  subgraph "CodeEntitySpace"
    AI_TOOLS["AI_TOOLS Array\nsrc/core/config.ts:102"]
    CommandAdapterRegistry["CommandAdapterRegistry\nsrc/core/command-generation/registry.ts:47"]
    ToolCommandAdapter["ToolCommandAdapter\nsrc/core/command-generation/types.ts"]
    getAvailableTools["getAvailableTools()\nsrc/core/available-tools.ts:28"]
  end

  claudeNL -.->|"Configured via"| AI_TOOLS
  cursorNL -.->|"Configured via"| AI_TOOLS
  devinNL -.->|"Configured via"| AI_TOOLS
  codexNL -.->|"Configured via"| AI_TOOLS

  AI_TOOLS --> getAvailableTools
  AI_TOOLS --> CommandAdapterRegistry
  CommandAdapterRegistry -->|"resolves"| ToolCommandAdapter
  ToolCommandAdapter -->|"formatFile()"| claudeNL
  ToolCommandAdapter -->|"formatFile()"| cursorNL
```

Sources: [src/core/config.ts:102-130](), [src/core/command-generation/registry.ts:47-121](), [src/core/available-tools.ts:28-62]()

---

## Skills-Linked Strategy and Delivery Modes

Every tool's project-local skills are written once to `.agents/skills/`. Tools that do not natively read that directory receive symbolic links or copies in their respective tool-specific `skills/` folder, managed by `SKILL_LINKED_TOOL_IDS` and `.openspec-target` markers.

### Natural Language Space to Code Entity Space: Skill Linking Execution

This diagram illustrates how target tool identifiers map to the shared skill delivery pipeline and link generation functions.

```mermaid
graph LR
  subgraph "CodeEntitySpace"
    SKILL_LINKED_TOOL_IDS["SKILL_LINKED_TOOL_IDS\nsrc/core/config.ts:50"]
    SHARED_SKILLS_ROOT["SHARED_SKILLS_ROOT\n'.agents/skills/'"]
    readSkillToolList["readSkillToolList()\nsrc/core/shared-skill-target.ts"]
  end

  subgraph "FilesystemOperations"
    targetFile[".openspec-target"]
    toolSkillDir["tool/skills/"]
  end

  SKILL_LINKED_TOOL_IDS -->|"determines link creation"| toolSkillDir
  SHARED_SKILLS_ROOT -->|"stores master SKILL.md"| readSkillToolList
  readSkillToolList --> targetFile
```

Sources: [src/core/config.ts:50-65](), [docs-lab/reference/supported-tools.md:9-37]()

---

## Complete Tool Support Matrix

The comprehensive list of supported AI tools including their tool IDs, directory paths, and invocation styles is defined in the `AI_TOOLS` metadata array.

| Tool Name | Tool ID | Skills Directory | Command Adapter / Notes |
|---|---|---|---|
| Amp | `amp` | `.agents/skills/` | `.amp` detection path |
| Antigravity | `antigravity` | `.agents` | Legacy `.agent` migrated |
| Claude Code | `claude` | `.agents/skills/` | Links in `.claude/skills/` |
| Codex | `codex` | `.agents/skills/` | `$openspec-<skill>` invocation |
| Cursor | `cursor` | `.agents/skills/` | Requires IDE restart |
| Devin Desktop | `devin` | `.devin` | Legacy `.windsurf` fallback |
| GitHub Copilot | `github-copilot` | `.github` | Copilot instructions and prompts |
| MiniMax Code | `minimax-code` | `~/.minimax/skills` | Global user home delivery |

Sources: [src/core/config.ts:102-130](), [docs-lab/reference/supported-tools.md:40-93]()

---

## Command Adapter Registry & Interface Contract

OpenSpec maintains a centralized static registry under `CommandAdapterRegistry` that maps tool IDs to their corresponding `ToolCommandAdapter` instances.

```ts
interface ToolCommandAdapter {
  toolId: string;
  getFilePath(commandId: string): string;
  formatFile(content: CommandContent): string;
}
```

- `toolId`: Unique string identifier matching the tool (`'claude'`, `'cursor'`, etc.).
- `getFilePath(commandId)`: Computes the relative file path where command instructions are written.
- `formatFile(content)`: Generates the tool-specific formatting (YAML frontmatter, TOML, or raw markdown).

Sources: [src/core/command-generation/registry.ts:47-121](), [test/core/command-generation/registry.test.ts:1-120]()

---

## Auto-Detection Logic

The `getAvailableTools()` function scans the project directory and user home paths to determine which tools are present. It evaluates `detectionPaths`, checks `skillsDir` existence, and verifies managed skill files for global targets.

```typescript
export function getAvailableTools(projectPath: string, view: FileView = DISK_VIEW): AIToolOption[]
```

- For tools with `detectionPaths`, it validates whether those paths exist on disk.
- For global tools (like MiniMax Code), it inspects `~/.minimax/skills`.
- For tools using shared skills, it validates `.openspec-target` entries via `readSkillToolList()`.

Sources: [src/core/available-tools.ts:28-62](), [test/core/available-tools.test.ts:28-176]()

---

# Page: Agent Skills System

# Agent Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/skills.md](docs-lab/reference/skills.md)
- [src/core/shared/skill-generation.ts](src/core/shared/skill-generation.ts)
- [test/core/shared/skill-generation.test.ts](test/core/shared/skill-generation.test.ts)
- [test/core/templates/list-json-contract.test.ts](test/core/templates/list-json-contract.test.ts)
- [test/skills-docs-claims.test.ts](test/skills-docs-claims.test.ts)

</details>



## Purpose and Scope

The Agent Skills System implements the Skills RFC pattern to provide universal, cross-editor compatible AI integration for OpenSpec. Skills are `SKILL.md` files with YAML frontmatter that AI assistants can discover and invoke automatically, eliminating the need for tool-specific configuration formats. This system allows OpenSpec to bridge the "Natural Language Space" of user intent with the "Code Entity Space" of CLI commands and artifact state.

This page explains the Skills RFC pattern, the `SKILL.md` file structure, cross-editor compatibility, skill generation mechanics, and how skills invoke OpenSpec CLI commands for dynamic state queries.

Sources: [src/core/shared/skill-generation.ts:1-60](), [skills/openspec-explore/SKILL.md:1-15]()

---

## Skills RFC Pattern

OpenSpec adopts the Skills RFC to enable universal AI integration across supported tools, avoiding dozens of proprietary configuration formats. By using a standardized Markdown skill format, tools such as Claude Code, Cursor, and Windsurf can interpret and execute complex workflows consistently and uniformly.

### Core Principles

| Principle           | Description                                                                                      |
|---------------------|--------------------------------------------------------------------------------------------------|
| **Universal Format** | Skills are authored as `SKILL.md` files with YAML frontmatter compatible with all supported tools. |
| **Discoverable**     | Each AI tool scans designated directories for available skill files automatically.               |
| **Self-Documenting** | YAML frontmatter holds metadata; the Markdown body provides detailed, human-readable instructions for the LLM. |
| **Version-Aware**    | A `generatedBy` field in frontmatter allows for smart update detection and smooth migrations.   |

### System Architecture: Natural Language Space to Code Entity Space

OpenSpec skills act as an intelligent interface between user natural language intent and underlying codebase entities. They invoke specific CLI commands and process real-time project state via functions defined in the core modules.

Title: "Skills System Architecture Bridge"
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        U1["User request: 'Propose a new change'"]
        U2["User request: 'Continue working on change'"]
    end

    subgraph "Agent-Skills-System"
        SkillPropose["SKILL.md: openspec-propose"]
        SkillContinue["SKILL.md: openspec-continue-change"]
    end

    subgraph "Code-Entity-Space"
        FuncPropose["getOpsxProposeSkillTemplate()"]
        FuncContinue["getContinueChangeSkillTemplate()"]
        GenSkill["generateSkillContent()"]
        CmdStatus["CLI: openspec status --json"]
        CmdInst["CLI: openspec instructions --json"]
    end

    U1 --> SkillPropose
    U2 --> SkillContinue

    SkillPropose --> FuncPropose
    SkillContinue --> FuncContinue

    FuncPropose --> GenSkill
    FuncContinue --> GenSkill

    SkillPropose --> CmdStatus
    SkillContinue --> CmdStatus
    SkillContinue --> CmdInst

    style FuncPropose stroke-dasharray: 5 5
    style FuncContinue stroke-dasharray: 5 5
    style GenSkill stroke-dasharray: 5 5
```

*Legend:*
- **Natural Language Space** represents user intents formulated in conversational language.
- **Agent Skills System** represents generated skill files that interpret user requests.
- **Code Entity Space** represents core template functions (`getOpsxProposeSkillTemplate`, `getContinueChangeSkillTemplate`), generation utilities (`generateSkillContent`), and CLI commands (`openspec status --json`, `openspec instructions --json`).

Sources: [src/core/shared/skill-generation.ts:82-108](), [src/core/templates/workflows/propose.ts:33-40](), [src/core/templates/workflows/continue-change.ts:37-41]()

---

## SKILL.md File Structure

Each skill lives in its own directory, containing a single `SKILL.md` file. This file combines metadata and detailed instructions for the AI.

### Directory Layout

During `openspec init` or `update`, skill directories are generated under tool-specific hidden folders, for example:

```text
.agents/
  openspec-propose/
    SKILL.md
  openspec-continue-change/
    SKILL.md
```

The mapping between internal workflow IDs and skill directory names is maintained in `getSkillTemplates()` within `src/core/shared/skill-generation.ts`, facilitating filtering and selection per installed workflows.

### YAML Frontmatter and Content

`SKILL.md` files start with a YAML frontmatter block providing key metadata:

```yaml
---
name: openspec-propose
description: Propose a new OpenSpec change with all artifacts generated in one step.
allowed-tools: Bash(openspec:*)
license: MIT
metadata:
  author: openspec
  version: "1.0"
---
# Instructions follow...
```

| Field             | Purpose                                      | Notes                                                              |
|-------------------|----------------------------------------------|--------------------------------------------------------------------|
| `name`            | Skill identifier (e.g., `openspec-propose`)  | Used by AI tools to index and invoke skills.                      |
| `description`     | A brief summary presented to users.           | Describes the skill's purpose in concise terms.                   |
| `allowed-tools`   | Permission grants for tool execution.          | Pre-approves the OpenSpec CLI (`Bash(openspec:*)`) for execution without prompting. |
| `license`         | Licensing terms                               | Standard licensing metadata.                                       |
| `metadata.version`| Version of the skill content.                  | Helps manage skill updates and migration.                         |

Sources: [src/core/shared/skill-generation.ts:82-108](), [skills/openspec-propose/SKILL.md:1-10]()

---

## Skill Generation and Lifecycle

Skill files are dynamically generated and managed by `src/core/shared/skill-generation.ts`, which aggregates workflow-specific templates and injects consistent frontmatter and instructions.

### Generation Flow and Natural Language Mapping

Skill generation translates workflow configurations and templates into executable agent instructions via explicit code entity functions.

Title: "Skill Generation and Execution Flow"
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ReqInput["User command or tool invocation request"]
    end

    subgraph "Agent-Skills-System"
        SkillFile["SKILL.md file execution"]
    end

    subgraph "Code-Entity-Space"
        FnGet["getSkillTemplates()"]
        FnResolve["resolveOptionalWorkflows()"]
        FnGen["generateSkillContent()"]
        FnCLI["CLI Execution Engine"]
    end

    ReqInput --> SkillFile
    SkillFile --> FnGet
    FnGet --> FnResolve
    FnResolve --> FnGen
    FnGen --> FnCLI

    style FnGet stroke-dasharray: 3 3
    style FnResolve stroke-dasharray: 3 3
    style FnGen stroke-dasharray: 3 3
    style FnCLI stroke-dasharray: 3 3
```

*Legend:*
- `getSkillTemplates` [src/core/shared/skill-generation.ts:82-94]() retrieves template definitions.
- `resolveOptionalWorkflows` [src/core/shared/skill-generation.ts:91-91]() filters optional workflow conditionals.
- `generateSkillContent` [src/core/shared/skill-generation.ts:121-127]() assembles frontmatter and instructions.

Sources: [src/core/shared/skill-generation.ts:82-185](), [test/core/templates/skill-templates-parity.test.ts:35-57]()

---

## Cross-Editor Compatibility and Allowed Tools

To minimize friction when running OpenSpec commands from skills, the system uses the `allowed-tools` frontmatter field, an Agent Skills standard that pre-approves specified tool permissions.

### Key Points About `allowed-tools`

- The constant `OPENSPEC_CLI_ALLOWED_TOOLS = 'Bash(openspec:*)'` is injected into every generated skill file's frontmatter, indicating authorized CLI command runs without user confirmation.
- This pre-approval covers only the `openspec` CLI executable, so other required permissions remain subject to normal editor prompts.
- Non-supporting AI tools safely ignore this field without errors.

Sources: [src/core/shared/allowed-tools.ts:1-11](), [skills/openspec-propose/SKILL.md:4-4]()

---

## Skills-to-CLI Data Flow and State Queries

Skills direct AI agents to always rely on the OpenSpec CLI for querying project state and artifact readiness, rather than assuming static or stale context.

### Key CLI Interaction Pattern

- **List Stores:** Use `openspec store list --json` to resolve store identities.
- **Check Status:** Use `openspec status --change "<name>" --json` to obtain task state, schema, and dependencies [skills/openspec-continue-change/SKILL.md:48-56]().
- **Fetch Instructions:** Use `openspec instructions <artifact-id> --change "<name>" --json` to retrieve template and rules [skills/openspec-continue-change/SKILL.md:78-87]().

Title: "Skills to CLI Interaction Flow"
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Skill as "openspec-continue-change"
    participant CLI as "openspec CLI Engine"

    Agent->>Skill: Invoke skill workflow
    Skill->>CLI: openspec status --change "<name>" --json
    CLI-->>Agent: Return schemaName, artifacts, changeRoot
    Agent->>CLI: openspec instructions <artifact-id> --change "<name>" --json
    CLI-->>Agent: Return template, context, rules, resolvedOutputPath
```

*Legend:*
- `openspec status` and `openspec instructions` are CLI commands invoked by the agent to query state via JSON outputs.

Sources: [skills/openspec-continue-change/SKILL.md:47-90](), [skills/openspec-propose/SKILL.md:56-65]()

---

## Guardrails and Heuristics

Skills embed strict guardrails to define allowed actions and prevent unintended behavior.

| Skill                | Guardrail / Heuristic Summary                                                                                   |
|----------------------|-----------------------------------------------------------------------------------------------------------------|
| **openspec-propose** | Forbids editing project code; authorizes planning artifacts only. Prompts users before starting.                 |
| **openspec-continue-change** | Enforces incremental artifact creation and partial artifact checks.                                       |
| **openspec-ff-change** | Enforces dependency respect based on `requires` edges to order artifact creation precisely.                      |
| **openspec-explore** | Strictly a thinking phase; prohibits all code writing and implementation. Focuses on conversation and summarization. |

Sources: [skills/openspec-propose/SKILL.md:14-25](), [skills/openspec-continue-change/SKILL.md:32-65](), [skills/openspec-ff-change/SKILL.md:70-78](), [skills/openspec-explore/SKILL.md:12-15]()

---

# Page: Slash Commands and Workflows

# Slash Commands and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.md](docs/cli.md)
- [docs/commands.md](docs/commands.md)
- [docs/how-commands-work.md](docs/how-commands-work.md)
- [docs/supported-tools.md](docs/supported-tools.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [src/core/command-surface.ts](src/core/command-surface.ts)

</details>



This page documents how `/opsx:` slash commands are generated from workflow definitions, the mapping between workflow IDs and command invocation patterns across tools, and the underlying implementation that adapts commands to over 20 AI assistants. It covers the data flow from canonical workflow definitions to final tool-specific commands and skills, detailing key functions and classes involved.

---

## Overview

OpenSpec’s slash command and skills system bridges declarative workflow specifications and AI tool integrations. The core idea is to author commands in a **canonical form** and automatically generate appropriate command files and skill instructions for each supported AI tool.

Key points:
- Each **workflow** (e.g., `apply`, `archive`, `propose`) corresponds to one command and skill.
- Commands are authored internally with the slash command reference style `/opsx:<command>`.
- Commands are rewritten per tool to formats like `/opsx-<command>`, `/opsx:<command>`, `@opsx-<command>`, or natural language references.
- Command files have tool-specific paths and formats managed by a **command adapter registry**.
- Skills are generated alongside commands as standalone artifacts for cross-tool compatibility.

This design supports:
- Flexible invocation syntax matching tool constraints.
- Multiple delivery modes: skills, commands, or both.
- Rich dynamic assembly of commands combining workflow templates with project context.

Sources: `[src/utils/command-references.ts:20-47]()`, `[src/core/command-surface.ts:1-39]()`, `[src/core/command-generation/registry.ts:40-80]()`, `[test/core/command-generation/invocation.test.ts:15-130]()`

---

## Workflow ID to Command Mapping

OpenSpec defines a set of standard workflows mapped to unique command IDs and skill directories. These are the **command identifiers** used internally and referenced in authored text.

| Workflow ID    | Skill Directory           | Canonical Slash Command | Profile |
|---------------|--------------------------|------------------------|---------|
| propose       | openspec-propose          | `/opsx:propose`         | core    |
| explore       | openspec-explore          | `/opsx:explore`         | core    |
| apply         | openspec-apply-change     | `/opsx:apply`           | core    |
| update        | openspec-update-change    | `/opsx:update`          | core    |
| ff            | openspec-ff-change        | `/opsx:ff`              | custom  |
| sync          | openspec-sync-specs       | `/opsx:sync`            | core    |
| archive       | openspec-archive-change   | `/opsx:archive`         | core    |
| bulk-archive  | openspec-bulk-archive-change | `/opsx:bulk-archive` | custom  |
| verify        | openspec-verify-change    | `/opsx:verify`          | custom  |
| new           | openspec-new-change       | `/opsx:new`             | custom  |
| continue      | openspec-continue-change  | `/opsx:continue`        | custom  |
| onboard       | openspec-onboard          | `/opsx:onboard`         | custom  |

The **canonical form**, used in workflow templates and core logic, is the namespaced slash command `/opsx:<command>`. However, different tools require different invocation styles:

- **Namespaced format (`/opsx:<id>`)**: Used by tools whose command files live inside an `opsx/` directory (e.g., `claude`, `gemini`, `easycode`) `[test/core/command-generation/invocation.test.ts:17-39]()`.
- **Flat format (`/opsx-<id>`)**: Used where the filename defines command registration, common with Cursor, Windsurf/Devin, GitHub Copilot, etc. `[test/core/command-generation/invocation.test.ts:50-140]()`.
- **Special prefixes**: Some tools require non-slash prefixes — Amazon Q uses `@opsx-<id>` `[test/utils/command-references.test.ts:116-124]()`, Codex uses `$<skill-name>` `[src/utils/command-references.ts:110-120]()`.
- **Natural language references**: Tools like `rovodev`, `gsd` do not support slash commands and instead use prose references ("the openspec-propose skill") `[src/utils/command-references.ts:88-104]()`.

Sources: `[src/utils/command-references.ts:54-67]()`, `[test/core/command-generation/invocation.test.ts:25-39]()`, `[test/utils/command-references.test.ts:17-100]()`

---

## Command Generation Architecture

The system that generates commands and skills from workflows is layered and modular. The primary components are:

- **CommandAdapterRegistry**: Maintains a registry of tool adapters responsible for command file path and format rules `[src/core/command-generation/registry.ts:40-80]()`.
- **ToolCommandAdapter** interface: Each adapter implements functions for generating filename and file content specific to the tool `[src/core/command-generation/types.ts:15-45]()`.
- **Workflow Templates**: Author canonical formatted command bodies using `/opsx:<command>` references.
- **Transformers**: `transformCommandInvocations()` rewrites canonical command references to the tool-specific invocation form.
- **Command Generator**: Combines workflow templates and adapter rules to produce final command files `[src/core/command-generation/generator.ts:26-44]()`.
- **Skill Files**: Generated alongside commands to provide a uniform skill interface across tools.

### Diagram: Slash Command Generation Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TB
  subgraph "Natural_Language_Space"
    UserIntent["UserIntentText<br/>'/opsx:apply'"]
  end

  subgraph "Command_Generation_Core"
    WorkflowTemplates["WorkflowTemplates<br/>src/core/templates/workflows"]
    CommandMapping["COMMAND_TO_SKILL_NAME<br/>src/utils/command-references.ts"]
    InvocationRewrite["transformCommandInvocations<br/>src/utils/command-references.ts"]
    SkillRewrite["transformToSkillReferences<br/>src/utils/command-references.ts"]
  end

  subgraph "Adapters_And_Registry"
    Registry["CommandAdapterRegistry<br/>src/core/command-generation/registry.ts"]
    Adapter["ToolCommandAdapter<br/>src/core/command-generation/types.ts"]
    Generator["generateCommand<br/>src/core/command-generation/generator.ts"]
  end

  subgraph "File_System_Artifacts"
    CmdFile["ToolCommandFile<br/>.cursor/commands/opsx-apply.md"]
    SkillFile["SkillFile<br/>openspec/skills/openspec-apply/SKILL.md"]
  end

  UserIntent --> WorkflowTemplates
  WorkflowTemplates -->|Uses| CommandMapping
  CommandMapping --> InvocationRewrite
  CommandMapping --> SkillRewrite

  InvocationRewrite --> Adapter
  Adapter --> Generator
  Registry --> Adapter
  Generator --> CmdFile
  Generator --> SkillFile
```

This diagram links user-land slash command references in natural language workflow templates to concrete tool command artifacts and skill files on disk.

Sources: `[src/utils/command-references.ts:20-47]()`, `[src/core/command-generation/registry.ts:40-80]()`, `[test/core/command-generation/invocation.test.ts:119-130]()`, `[src/core/command-generation/generator.ts:26-44]()`

---

## Tool-Specific Command Format Implementations

Different AI tools require commands formatted in different file structures and naming conventions. OpenSpec handles this via a **CommandAdapterRegistry** that maps tool IDs to their adapters. Each adapter implements:

- `getFilePath(commandId: string): string` — returns the exact relative file path where the command should be written `[src/core/command-generation/types.ts:15-45]()`.
- `formatFile(content: CommandContent): string` — returns the command file content serialized per tool conventions `[src/core/command-generation/types.ts:15-45]()`.

For example:

| Tool ID     | File Path Pattern                        | Invocation Style | Format Description                                  | Main Adapter File                   |
|-------------|----------------------------------------|------------------|---------------------------------------------------|-----------------------------------|
| claude      | `.claude/commands/opsx/<id>.md`        | Namespaced       | Markdown with YAML frontmatter                     | `src/core/command-generation/adapters/claude.ts` |
| cursor      | `.cursor/commands/opsx-<id>.md`         | Flat             | Markdown + YAML                                    | `src/core/command-generation/adapters/cursor.ts` |
| continue    | `.continue/prompts/opsx-<id>.prompt`   | Flat             | Prompt format with `name`, `description`, `invokable` | `src/core/command-generation/adapters/continue.ts:16-37` |
| trae        | `.trae/commands/opsx-<id>.md`          | Flat             | Markdown with `name`, `description` frontmatter    | `src/core/command-generation/adapters/trae.ts:16-32` |
| amazon-q    | `.amazonq/prompts/opsx-<id>.md`         | Flat + `@` prefix | Markdown, invoked with @opsx- prefixed commands   | `src/core/command-generation/adapters/amazon-q.ts:20-37` |
| qwen        | `.qwen/commands/opsx-<id>.md`          | Flat             | Markdown with description frontmatter              | `src/core/command-generation/adapters/qwen.ts:20-35` |

This adapter pattern enables OpenSpec to support 20+ tools by defining only the path logic and content format per tool.

Sources: `[src/core/command-generation/registry.ts:40-80]()`, `[src/core/command-generation/adapters/continue.ts:16-37]()`, `[src/core/command-generation/adapters/trae.ts:16-32]()`, `[src/core/command-generation/adapters/amazon-q.ts:20-37]()`, `[src/core/command-generation/adapters/qwen.ts:20-35]()`

---

## Invocation Transformation Logic

The authored workflow templates use a **canonical invocation style**:

```text
/opsx:<command>
```

To make commands usable on differing tools, OpenSpec rewrites these command references using key functions:

### transformCommandInvocations(text, invocation)

- Scans text for `/opsx:<command>` references.
- If `<command>` is a known workflow ID, rewrites references to match the tool’s invocation style `[src/core/command-generation/generator.ts:26-44]()`.
- Examples:
  - `flat` style with `/` prefix: `/opsx-apply`
  - `namespaced` style with `/` prefix: `/opsx:apply`
  - `flat` style with `@` prefix (Amazon Q): `@opsx-apply` `[src/core/command-generation/adapters/amazon-q.ts:27]`
- Leaves unknown commands untouched to avoid silent errors.

### transformToSkillReferences(text)

- Converts `/opsx:<command>` patterns to `/openspec-<skill>` forms referencing skill names, e.g. `/openspec-apply-change`.
- Used when generating natural skill references or for channels without specific command adapters.

### getSkillReferenceTransformer(toolId)

- Returns the appropriate transformer function for the tool:
  - Tools with no slash command surface get natural language references ("the openspec-propose skill").
  - Others get their proper prefix (`/`, `@`, `$`, `/skill:` etc.).

These transformations allow commands authored once to be seamlessly adapted to each AI tool environment.

Sources: `[src/utils/command-references.ts:38-47]()`, `[src/utils/command-references.ts:70-170]()`, `[src/core/command-generation/generator.ts:26-44]()`, `[src/core/command-generation/adapters/amazon-q.ts:27]()`, `[test/utils/command-references.test.ts:1-135]()`, `[test/core/command-generation/invocation.test.ts:118-134]()`

---

## Bridging Natural Language Commands to Code Entities

To visualize the chain from natural language slash command references in templates to actual code entities, here are two additional bridging diagrams:

### Diagram 1: Slash Command Reference to Skill Names (Natural Language Space to Code Entity Space)

```mermaid
graph LR
    NL["NaturalLanguageTemplateText<br/>'/opsx:apply then /opsx:archive'"]
    Transform["transformToSkillReferences<br/>src/utils/command-references.ts"]
    Map["COMMAND_TO_SKILL_NAME<br/>src/utils/command-references.ts"]
    Result["SkillReferenceOutput<br/>'/openspec-apply-change'"]

    NL --> Transform
    Transform --> Map
    Map --> Result
```

### Diagram 2: Slash Command to Tool Adapter Delivery (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    Canonical["CanonicalCommandReference<br/>'/opsx:apply'"]

    InvocationStyle["resolveCommandInvocation<br/>src/core/command-surface.ts"]
    AdapterLookup["CommandAdapterRegistryGet<br/>src/core/command-generation/registry.ts"]
    FormatFile["ToolCommandAdapterFormatFile<br/>src/core/command-generation/types.ts"]

    ContinueAdapter["continueAdapter<br/>src/core/command-generation/adapters/continue.ts"]
    TraeAdapter["traeAdapter<br/>src/core/command-generation/adapters/trae.ts"]

    Canonical --> InvocationStyle
    InvocationStyle --> AdapterLookup
    AdapterLookup --> FormatFile

    FormatFile --> ContinueAdapter
    FormatFile --> TraeAdapter
```

These diagrams clarify how text references traverse transformation logic and adapter patterns to become concrete command and skill files.

Sources: `[src/utils/command-references.ts:20-67]()`, `[src/core/command-surface.ts:12-38]()`, `[src/core/command-generation/registry.ts:40-80]()`, `[src/core/command-generation/adapters/continue.ts:16-37]()`, `[src/core/command-generation/adapters/trae.ts:16-32]()`

---

## Summary

The `/opsx:` slash commands in OpenSpec are a canonical textual abstraction of workflow actions. These commands are generated from workflow definitions and dynamically rewritten across tools using an adapter pattern. Skills complement commands for seamless cross-tool AI assistant use. This system maintains synchronization between the abstract workflow specification and concrete editor/tool command interfaces, supporting multiple delivery modes and 20+ AI coding assistant tools with varying formats and conventions.

---

## References

- Core mapping of workflows to commands: `COMMAND_TO_SKILL_NAME` in `src/utils/command-references.ts` `[src/utils/command-references.ts:54-67]()`
- Command reference transformations: `transformCommandInvocations` and `transformToSkillReferences` in `src/utils/command-references.ts` `[src/utils/command-references.ts:38-47]()`, `[src/utils/command-references.ts:142-166]()`
- Command invocation styles and formatting: `resolveCommandInvocation`, `formatCommandInvocation` in `src/core/command-surface.ts` `[src/core/command-surface.ts:1-39]()`, and invocation tests `[test/core/command-generation/invocation.test.ts:15-134]()`
- Tool adapters example: Continue prompt adapter `[src/core/command-generation/adapters/continue.ts:16-37]()`, Trae Markdown adapter `[src/core/command-generation/adapters/trae.ts:16-32]()`
- Adapter registry and generation logic: `CommandAdapterRegistry` in `src/core/command-generation/registry.ts` `[src/core/command-generation/registry.ts:40-80]()`, and `generateCommand` in `[src/core/command-generation/generator.ts:26-44]()`
- Command invocation rewriting tested comprehensively `[test/utils/command-references.test.ts:1-135]()`

Sources: `[src/utils/command-references.ts:20-47]()`, `[src/utils/command-references.ts:54-67]()`, `[src/utils/command-references.ts:142-166]()`, `[src/core/command-surface.ts:1-39]()`, `[src/core/command-generation/registry.ts:40-80]()`, `[src/core/command-generation/generator.ts:26-44]()`, `[src/core/command-generation/adapters/continue.ts:16-37]()`, `[src/core/command-generation/adapters/trae.ts:16-32]()`, `[test/core/command-generation/invocation.test.ts:15-134]()`, `[test/utils/command-references.test.ts:1-135]()`

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/pack-version-check.mjs](scripts/pack-version-check.mjs)
- [src/core/command-generation/adapters/easycode.ts](src/core/command-generation/adapters/easycode.ts)
- [src/core/command-generation/adapters/gemini.ts](src/core/command-generation/adapters/gemini.ts)
- [src/core/command-generation/toml.ts](src/core/command-generation/toml.ts)
- [src/utils/line-endings.ts](src/utils/line-endings.ts)
- [test/core/specs-apply.line-endings.test.ts](test/core/specs-apply.line-endings.test.ts)
- [test/utils/line-endings.test.ts](test/utils/line-endings.test.ts)
- [test/utils/marker-updates.test.ts](test/utils/marker-updates.test.ts)
- [test/utils/path-containment.test.ts](test/utils/path-containment.test.ts)

</details>



This page documents the configuration file formats used by AI tools when integrating with OpenSpec. It covers YAML frontmatter, TOML, and `.prompt` file structures, how OpenSpec marks managed content, and how update mechanisms preserve user customizations while handling tool integrations.

For detailed information about the adapter system that generates these files, see [5.5 Command Adapter System](). For tool-specific command reference transformations, see [5.7 Command Reference Transformations]().

---

## File Format Overview

OpenSpec generates configuration files for AI tools based on their native capabilities. The format used depends on the tool's native configuration system. OpenSpec supports three primary format types:

| Format Type     | File Extension       | Tools Using This Format                                                                                                                         |
|-----------------|----------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| YAML Frontmatter | `.md`, `.prompt.md`  | Claude Code, Cursor, Devin Desktop, Cline, GitHub Copilot, Amazon Q, Antigravity, Auggie, CodeBuddy, Codex, CoStrict, Crush, Factory, iFlow, Kilo Code, OpenCode, Pi, Qoder, RooCode, Trae |
| TOML            | `.toml`              | Gemini CLI, EasyCode                                                                                                                           |
| Prompt Format   | `.prompt`            | Continue, Kiro                                                                                                                                 |

**Sources:**  
* [src/core/config.ts:40-85]()  
* [src/core/command-generation/registry.ts:42-76]()  
* [test/core/command-generation/adapters.test.ts:42-120]()  

---

## Format Type 1: YAML Frontmatter

The most common format uses Markdown files with YAML frontmatter delimited by `---` markers. This format is widely adopted by tools like Claude Code, Cursor, and Devin Desktop.

### Structure

```mermaid
graph TB
    File["File: opsx-command.md"]
    File --> Frontmatter["YAML Frontmatter<br>metadata"]
    File --> Body["Markdown Body<br>instructions"]
    
    Frontmatter --> Name["name: string"]
    Frontmatter --> Desc["description: string"]
    Frontmatter --> Category["category: string"]
    Frontmatter --> Tags["tags: string[]"]
    
    Body --> Instructions["Natural language<br>instructions for AI"]
    Body --> CLICommands["CLI command<br>invocations"]
```

**Sources:**
* [test/core/command-generation/adapters.test.ts:52-85]()

### Implementation: YAML Escaping

To ensure generated files are valid YAML, adapters use escaping logic centralized in string utilities. This emits double-quoted YAML scalars and escapes special characters such as backslashes, double quotes, line feeds, carriage returns, and non-printable control characters.

**Sources:**
* [src/core/command-generation/adapters/pi.ts:29-40]()
* [src/core/command-generation/adapters/bob.ts:10-10]()

### Example: Claude Code Command

Claude Code defines commands using this YAML-frontmatter markdown format stored under the directory `.claude/commands/opsx`. The adapter generates these files including fields like `name`, `description`, `allowed-tools`, `category`, and `tags`.

Example file content:

```yaml
---
name: "OpenSpec Explore"
description: "Enter explore mode for thinking"
allowed-tools: Bash(openspec:*)
category: "Workflow"
tags: ["workflow", "explore", "experimental"]
---

This is the command body.
```

**Sources:**
* [test/core/command-generation/adapters.test.ts:52-85]()

**Sources for this section:**
* [src/core/command-generation/adapters/pi.ts:29-40]()
* [test/core/command-generation/adapters.test.ts:52-85]()

---

## Format Type 2: TOML

Tools like Gemini CLI and EasyCode utilize TOML format for command definitions. These files consist of a basic string `description` field and a multiline basic string `prompt` field [src/core/command-generation/adapters/gemini.ts:24-31](), [src/core/command-generation/adapters/easycode.ts:27-31]().

### Structure and Escaping

OpenSpec implements shared TOML string escaping in `src/core/command-generation/toml.ts` to handle both single-line basic strings and multiline basic strings (`"""`) [src/core/command-generation/toml.ts:16-41]().

- `escapeTomlBasicString`: Escapes backslashes, double quotes, newlines, carriage returns, tabs, and C0 control characters [src/core/command-generation/toml.ts:16-24]().
- `escapeTomlMultilineBasicString`: Normalizes CRLF to LF, doubles backslashes, escapes triple quotes (`"""` to `""\\"`), and protects control characters while preserving raw newlines and tabs [src/core/command-generation/toml.ts:34-41]().

### Example: Gemini / EasyCode TOML Command

```toml
description = "Command description"

prompt = """
Multi-line prompt content
with instructions for the AI
"""
```

**Sources:**
* [src/core/command-generation/adapters/gemini.ts:24-31]()
* [src/core/command-generation/adapters/easycode.ts:27-31]()
* [src/core/command-generation/toml.ts:16-41]()

---

## Format Type 3: Prompt Format

OpenSpec supports a simple prompt format used by tools like Continue and Kiro.

### Tool-Specific Paths

| Tool    | Command Path Pattern               | Example                            |
|---------|----------------------------------|----------------------------------|
| Continue| `.continue/prompts/opsx-<id>.prompt`  | `.continue/prompts/opsx-explore.prompt` |
| Kiro    | `.kiro/prompts/opsx-<id>.prompt.md` | `.kiro/prompts/opsx-explore.prompt.md` |

**Sources:**  
* [src/core/command-generation/registry.ts:56-66]()  

---

## Managed Content and Markers

OpenSpec configuration files often mix **managed content** generated by the system with **user content** manually authored or edited. To safely update files without overwriting user content, OpenSpec uses explicit markers to delimit managed sections.

### OpenSpec Markers

The markers are:

```plaintext
<!-- OPENSPEC:START -->
... (managed content) ...
<!-- OPENSPEC:END -->
```

The region between these markers is fully managed by OpenSpec and replaced during updates. Content outside these markers is treated as user content and preserved [test/utils/marker-updates.test.ts:82-103]().

#### Marker Content Model

```mermaid
graph TD
    FileContent["FileContent"] --> UserTop["UserContentBefore"]
    FileContent --> MarkerStart["OPENSPEC:START"]
    FileContent --> Managed["ManagedContent"]
    FileContent --> MarkerEnd["OPENSPEC:END"]
    FileContent --> UserBottom["UserContentAfter"]
```

**Sources:**
* [test/utils/marker-updates.test.ts:9-11]()

### Updating Files with Markers

File updates are performed by utilities in `FileSystemUtils` such as `updateFileWithMarkers` [src/utils/file-system.js:5-30]():

- Creates the file if missing, writing the managed content wrapped by markers [test/utils/marker-updates.test.ts:21-34]().
- Prepends markers and managed content if the file exists without markers [test/utils/marker-updates.test.ts:38-55]().
- Replaces content between existing markers with new managed content [test/utils/marker-updates.test.ts:59-80]().
- Throws an error if only one marker is found (invalid marker state) [test/utils/marker-updates.test.ts:144-174]().
- Operates idempotently: applying the same content repeatedly does not produce diff noise [test/utils/marker-updates.test.ts:176-191]().

**Sources:**
* [test/utils/marker-updates.test.ts:7-191]()

### Preserving Line Endings

When updating spec files or command files with existing content, OpenSpec preserves the original line-ending convention (`\n` or `\r\n`). The code detects dominant line endings via `detectLineEnding`, normalizes via `applyLineEnding`, and reapplies them using `matchLineEnding` [src/utils/line-endings.ts:21-50](), [test/core/specs-apply.line-endings.test.ts:55-129]().

**Sources:**  
* [src/utils/line-endings.ts:21-50]()  
* [test/core/specs-apply.line-endings.test.ts:55-129]()  

---

## Update and Migration Logic

The `openspec update` command manages configuration files through several key mechanisms to preserve user customizations and handle AI tool ecosystem changes.

### Migration Flow Diagram

```mermaid
graph LR
    Update["UpdateCommand.execute"] --> MigrateDirs["migrateLegacyToolDirs"]
    Update --> LegacyClean["handleLegacyCleanup"]
    Update --> ProfileSync["getToolsNeedingProfileSync"]
    Update --> GenCommands["generateCommands"]

    MigrateDirs --> Preservation["Preserves user files in legacy directories"]
```

**Sources:**
* [src/core/update.ts:130-188]()

### Key Points

- **Legacy Directory Migration:** When tools are rebranded, `openspec update` migrates managed files to new directories while preserving unmanaged user files [src/core/update.ts:130-188]().
- **Legacy Cleanup:** Old managed configuration files with obsolete markers or naming patterns are removed or cleaned up [src/core/legacy-cleanup.ts:34-67]().
- **Path Containment:** File paths are verified to prevent traversal outside project boundaries via `FileSystemUtils.assertPathWithin` [test/utils/path-containment.test.ts:18-90]().

**Sources:**  
* [src/core/update.ts:130-188]()  
* [src/core/legacy-cleanup.ts:34-67]()  
* [test/utils/path-containment.test.ts:18-90]()  

---

## Diagrams Bridging Natural Language Space and Code Entity Space

### Diagram 1: OpenSpec Update Flow and Code Entities

```mermaid
graph LR
    UI["CLICommand: openspec update"] --> Update["UpdateCommand.execute"]
    Update --> Migrate["migrateLegacyToolDirs"]
    Update --> Cleanup["handleLegacyCleanup"]
    Update --> Sync["getToolsNeedingProfileSync"]
    Update --> Generate["generateCommands"]

    Generate --> Markers["FileSystemUtils.updateFileWithMarkers"]
    Markers --> MarkerSyntax["Markers: OPENSPEC:START / OPENSPEC:END"]
```

**Sources:**
* [src/core/update.ts:130-188]()
* [src/core/legacy-cleanup.ts:34-67]()

### Diagram 2: AI Tool Config File Format to Code Adapters

```mermaid
graph TB
    NLSpace["NaturalLanguageInstructions"] --> Claude["claudeAdapter"]
    NLSpace --> Gemini["geminiAdapter"]
    NLSpace --> EasyCode["easycodeAdapter"]

    Claude --> FileClaude["File: .claude/commands/opsx/id.md"]
    Gemini --> FileGemini["File: .gemini/commands/opsx/id.toml"]
    EasyCode --> FileEasyCode["File: .easycode/commands/opsx/id.toml"]

    FileClaude --> FS["FileSystemUtils.updateFileWithMarkers"]
    FileGemini --> FS
    FileEasyCode --> FS
```

**Sources:**
* [src/core/command-generation/adapters/gemini.ts:17-32]()
* [src/core/command-generation/adapters/easycode.ts:20-32]()
* [test/utils/marker-updates.test.ts:7-191]()

---

# Summary

This page detailed the configuration file formats generated by OpenSpec for AI coding assistants (YAML frontmatter, TOML, and prompt files), how managed sections are protected via marker blocks (`OPENSPEC:START` / `OPENSPEC:END`), and how path containment and line-ending preservation ensure reliable, clean diffs during incremental updates.

**Sources:**  
* [test/utils/marker-updates.test.ts:7-191]()  
* [src/utils/line-endings.ts:21-50]()  
* [src/core/command-generation/adapters/gemini.ts:17-32]()  
* [src/core/command-generation/adapters/easycode.ts:20-32]()  
* [src/core/command-generation/toml.ts:16-41]()  
* [test/utils/path-containment.test.ts:18-90]()

---

# Page: Command Adapter System

# Command Adapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs-lab/reference/supported-tools.md](docs-lab/reference/supported-tools.md)
- [src/core/command-generation/adapters/amazon-q.ts](src/core/command-generation/adapters/amazon-q.ts)
- [src/core/command-generation/adapters/auggie.ts](src/core/command-generation/adapters/auggie.ts)
- [src/core/command-generation/adapters/codebuddy.ts](src/core/command-generation/adapters/codebuddy.ts)
- [src/core/command-generation/adapters/continue.ts](src/core/command-generation/adapters/continue.ts)
- [src/core/command-generation/adapters/costrict.ts](src/core/command-generation/adapters/costrict.ts)
- [src/core/command-generation/adapters/crush.ts](src/core/command-generation/adapters/crush.ts)
- [src/core/command-generation/adapters/factory.ts](src/core/command-generation/adapters/factory.ts)
- [src/core/command-generation/adapters/github-copilot.ts](src/core/command-generation/adapters/github-copilot.ts)
- [src/core/command-generation/adapters/index.ts](src/core/command-generation/adapters/index.ts)
- [src/core/command-generation/adapters/qwen.ts](src/core/command-generation/adapters/qwen.ts)
- [src/core/command-generation/generator.ts](src/core/command-generation/generator.ts)
- [src/core/command-generation/registry.ts](src/core/command-generation/registry.ts)
- [src/core/config.ts](src/core/config.ts)
- [test/core/available-tools.test.ts](test/core/available-tools.test.ts)
- [test/core/command-generation/adapters.test.ts](test/core/command-generation/adapters.test.ts)
- [test/core/command-generation/registry.test.ts](test/core/command-generation/registry.test.ts)
- [test/core/init.test.ts](test/core/init.test.ts)
- [test/core/shared/tool-detection.test.ts](test/core/shared/tool-detection.test.ts)
- [test/core/update.test.ts](test/core/update.test.ts)

</details>



The Command Adapter System in OpenSpec abstracts the generation of AI tool-specific command files and prompt structures, enabling seamless integration with 25+ AI coding assistants. Each AI tool expects command instructions in a distinct directory layout, file extension, and format. The adapter system encapsulates these variations behind a shared interface, decoupling core command generation logic from tool-specific syntaxes.

Sources: [src/core/command-generation/registry.ts:1-121](), [src/core/command-generation/adapters/continue.ts:1-37]()

---

## Architecture Overview

OpenSpec’s command generation pipeline is triggered during project initialization (`openspec init`) or updates (`openspec update`) [test/core/init.test.ts:63-67](), [test/core/update.test.ts:178-184](). A centralized registry manages all tool-specific adapters, allowing uniform lookup and invocation by tool identifier (`toolId`) [src/core/command-generation/registry.ts:47-121]().

### Diagram: Command Generation Flow & Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLCommand["UserSlashCommand<br/>'/opsx:explore'"]
    end

    subgraph "CodeEntitySpace"
        InitCmd["InitCommand<br/>test/core/init.test.ts:65"]
        UpdateCmd["UpdateCommand<br/>test/core/update.test.ts:141"]
        Registry["CommandAdapterRegistry<br/>src/core/command-generation/registry.ts:47"]
        Adapter["ToolCommandAdapter<br/>• toolId<br/>• getFilePath()<br/>• formatFile()"]
        TargetAdapter["claudeAdapter / continueAdapter / etc.<br/>src/core/command-generation/adapters/"]
    end

    NLCommand -->|invokes| InitCmd
    NLCommand -->|invokes| UpdateCmd
    InitCmd --> Registry
    UpdateCmd --> Registry
    Registry -->|CommandAdapterRegistry.get(toolId)| Adapter
    Adapter --> TargetAdapter
```

Sources: [src/core/command-generation/registry.ts:47-121](), [test/core/init.test.ts:63-67](), [test/core/update.test.ts:141-143]()

---

## ToolCommandAdapter Interface & Contract

Each tool integration implements the `ToolCommandAdapter` interface [test/core/command-generation/adapters.test.ts:37-40](). The contract ensures consistent file path resolution and content formatting across all supported assistants.

| Method / Property | Return Type | Description |
|-------------------|-------------|-------------|
| `toolId` | `string` | Unique string identifier for the tool (e.g., `'claude'`, `'cursor'`, `'continue'`) [test/core/command-generation/adapters.test.ts:59-60](), [src/core/command-generation/adapters/continue.ts:16-17](). |
| `getFilePath(commandId: string)` | `string` | Returns the relative file path where the generated command file should be written [test/core/command-generation/adapters.test.ts:62-64](), [src/core/command-generation/adapters/continue.ts:19-21](). |
| `formatFile(content: CommandContent)` | `string` | Transforms normalized `CommandContent` into the tool's specific file format (frontmatter, TOML, prompt syntax) [test/core/command-generation/adapters.test.ts:72-83](), [src/core/command-generation/adapters/continue.ts:23-36](). |

### CommandContent Descriptor

Adapters consume a standardized `CommandContent` object containing:
- `id`: Command identifier (e.g., `'explore'`, `'new'`) [test/core/command-generation/adapters.test.ts:48-49]()
- `name`: Human-readable display name [test/core/command-generation/adapters.test.ts:50]()
- `description`: Purpose summary [test/core/command-generation/adapters.test.ts:51]()
- `category`: Grouping category [test/core/command-generation/adapters.test.ts:52]()
- `tags`: Classification tags [test/core/command-generation/adapters.test.ts:53]()
- `body`: Main execution text for the agent [test/core/command-generation/adapters.test.ts:54]()

Sources: [src/core/command-generation/registry.ts:8-8](), [test/core/command-generation/adapters.test.ts:37-55](), [src/core/command-generation/adapters/continue.ts:1-37]()

---

## CommandAdapterRegistry

The `CommandAdapterRegistry` acts as the central lookup authority for all built-in adapters [src/core/command-generation/registry.ts:47-121](). It uses a static initialization block to eagerly register all tool adapters upon module load.

```typescript
export class CommandAdapterRegistry {
  private static adapters: Map<string, ToolCommandAdapter> = new Map();

  static {
    CommandAdapterRegistry.register(amazonQAdapter);
    CommandAdapterRegistry.register(claudeAdapter);
    CommandAdapterRegistry.register(cursorAdapter);
    CommandAdapterRegistry.register(continueAdapter);
    // ... additional adapters registered
  }

  static register(adapter: ToolCommandAdapter): void {
    this.adapters.set(adapter.toolId, adapter);
  }

  static get(toolId: string): ToolCommandAdapter | undefined {
    return this.adapters.get(toolId);
  }

  static getAll(): ToolCommandAdapter[] {
    return Array.from(this.adapters.values());
  }

  static has(toolId: string): boolean {
    return this.adapters.has(toolId);
  }
}
```

Sources: [src/core/command-generation/registry.ts:47-121](), [test/core/command-generation/registry.test.ts:1-118]()

---

## Adapter Formats and Transformations

Different AI assistants require distinct markup conventions, metadata frontmatters, and argument injection mechanisms.

### 1. Full YAML Frontmatter
Used by tools like Claude Code and Devin, incorporating tool permissions and tags [test/core/command-generation/adapters.test.ts:72-83]().
- Path resolution: `.claude/commands/opsx/<commandId>.md` [test/core/command-generation/adapters.test.ts:63-64]()

### 2. Prompt-Specific YAML Frontmatter & Context Injection
Used by tools like Continue (`continueAdapter`). Continue injects invoked prompts into the model context while preventing smaller local models from mistaking the workflow name for a tool call [src/core/command-generation/adapters/continue.ts:23-36]().
- Path resolution: `.continue/prompts/opsx-<commandId>.prompt` [src/core/command-generation/adapters/continue.ts:19-21]()

Sources: [test/core/command-generation/adapters.test.ts:57-154](), [src/core/command-generation/adapters/continue.ts:1-37]()

---

## Bridging Natural Language Space to Code Entity Space

### Diagram: Workflow Invocation to Adapter Execution Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLAction["User Prompt<br/>'/opsx:explore'"]
    end

    subgraph "CodeEntitySpace"
        RegistryGet["CommandAdapterRegistry.get()<br/>src/core/command-generation/registry.ts:101"]
        ClaudeImpl["claudeAdapter.getFilePath()<br/>test/core/command-generation/adapters.test.ts:63"]
        ContinueImpl["continueAdapter.formatFile()<br/>src/core/command-generation/adapters/continue.ts:23"]
        FileSystem["FileSystemUtils.writeFile()<br/>test/core/update.test.ts:116"]
    end

    NLAction --> RegistryGet
    RegistryGet -->|Returns Adapter| ClaudeImpl
    RegistryGet -->|Returns Adapter| ContinueImpl
    ClaudeImpl --> FileSystem
    ContinueImpl --> FileSystem
```

Sources: [src/core/command-generation/registry.ts:101-103](), [src/core/command-generation/adapters/continue.ts:16-37](), [test/core/command-generation/adapters.test.ts:62-83]()

---

## Summary Table: Key Command Adapters

| Tool ID | Adapter File | Path Pattern | Format Style |
|---|---|---|---|
| `claude` | `claude.ts` | `.claude/commands/opsx/<id>.md` | Full YAML Frontmatter + Markdown [test/core/command-generation/adapters.test.ts:63-83]() |
| `cursor` | `cursor.ts` | `.cursor/commands/opsx-<id>.md` | Cursor YAML Frontmatter [test/core/command-generation/adapters.test.ts:98-117]() |
| `continue` | `continue.ts` | `.continue/prompts/opsx-<id>.prompt` | Prompt YAML Frontmatter + Context Guard [src/core/command-generation/adapters/continue.ts:19-36]() |
| `command-code` | `command-code.ts` | `.commandcode/commands/opsx-<id>.md` | Markdown with `$ARGUMENTS` injection [test/core/command-generation/registry.test.ts:141-143]() |

Sources: [src/core/command-generation/registry.ts:47-86](), [src/core/command-generation/adapters/continue.ts:1-37](), [test/core/command-generation/adapters.test.ts:1-154]()

---

# Page: Extending Tool Support

# Extending Tool Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/changes/add-tool-command-surface-capabilities/proposal.md](openspec/changes/add-tool-command-surface-capabilities/proposal.md)
- [openspec/changes/add-tool-command-surface-capabilities/tasks.md](openspec/changes/add-tool-command-surface-capabilities/tasks.md)
- [openspec/changes/archive/2026-08-15-add-dsh-support/.openspec.yaml](openspec/changes/archive/2026-08-15-add-dsh-support/.openspec.yaml)
- [openspec/changes/archive/2026-08-15-add-dsh-support/design.md](openspec/changes/archive/2026-08-15-add-dsh-support/design.md)
- [openspec/changes/archive/2026-08-15-add-dsh-support/proposal.md](openspec/changes/archive/2026-08-15-add-dsh-support/proposal.md)
- [openspec/changes/archive/2026-08-15-add-dsh-support/specs/ai-tool-paths/spec.md](openspec/changes/archive/2026-08-15-add-dsh-support/specs/ai-tool-paths/spec.md)
- [openspec/changes/archive/2026-08-15-add-dsh-support/tasks.md](openspec/changes/archive/2026-08-15-add-dsh-support/tasks.md)
- [openspec/specs/command-generation/spec.md](openspec/specs/command-generation/spec.md)
- [src/core/command-generation/adapters/trae.ts](src/core/command-generation/adapters/trae.ts)

</details>



This page provides a detailed technical guide for adding support for a new AI tool in OpenSpec. It covers the creation of a new command adapter (or a skills-only integration), registering it with the central registry, configuring tool metadata and command-surface capabilities, wiring skill transformers, setting up skill directories, writing tests, and following the PR process.

For background on how commands are formatted and installed across different tools, see [Command Adapter System](5.5). For a list of tools with existing adapters, see [Supported Tools](5.1).

Sources: [openspec/changes/archive/2026-08-15-add-dsh-support/proposal.md:1-13](), [openspec/specs/command-generation/spec.md:1-8]()

---

## Overview

Adding support for a new AI tool in OpenSpec typically requires touching several layers of the core codebase, ranging from command adapter formatting to CLI configuration, capability classification, and skill transformation logic. Tools may either provide a file-backed command surface via a `ToolCommandAdapter` or operate as skills-only integrations (relying on built-in tool prompts or prompt catalogs).

| Step | Location | Description |
|-------|----------|-------------|
| 1 | `src/core/command-generation/adapters/<toolid>.ts` | Implement a new `ToolCommandAdapter` defining command paths, frontmatter, and argument injection (skip if skills-only) |
| 2 | `src/core/command-generation/adapters/index.ts` | Export the new adapter for inclusion |
| 3 | `src/core/command-generation/registry.ts` | Register the adapter in the static `CommandAdapterRegistry` |
| 4 | `src/core/config.ts` | Register the tool metadata in `AI_TOOLS` (including `skillsDir`, availability, and command-surface capability) |
| 5 | `src/core/init.ts` & `src/core/update.ts` | Wire skill transformers (e.g., `transformToHyphenCommands`) if the tool uses filename-based command invocation |
| 6 | `src/core/legacy-cleanup.ts` | Add legacy path patterns if migrating older directory layouts |
| 7 | `test/core/command-generation/adapters.test.ts` | Add unit tests covering adapter correctness and formatting |

Sources: [src/core/command-generation/adapters/trae.ts:1-32](), [openspec/changes/archive/2026-08-15-add-dsh-support/proposal.md:1-13](), [openspec/changes/add-tool-command-surface-capabilities/proposal.md:1-35]()

---

## Key Types and Interfaces

The core extension system relies on several data structures and capability classifications:

### CommandContent

Passed into every adapter’s `formatFile` method, it represents a single workflow command:

| Field       | Type        | Description                                   |
|-------------|-------------|-----------------------------------------------|
| `id`        | `string`    | Short command identifier, e.g., `explore`   |
| `name`      | `string`    | Human-readable name, e.g., `OpenSpec Explore` |
| `description` | `string`  | Single-line summary of the command’s purpose |
| `category`  | `string`    | Category such as `Workflow`                   |
| `tags`      | `string[]`  | An array of strings used for tool indexing   |
| `body`      | `string`    | The instruction content (prompt text)        |

### ToolCommandAdapter

The core interface every file-backed tool adapter must implement:

| Member           | Signature                           | Description                                     |
|------------------|-----------------------------------|-------------------------------------------------|
| `toolId`         | `string`                          | Unique identifier for the AI tool, e.g., `trae` |
| `getFilePath`    | `(commandId: string) => string`   | Returns the relative path to write the command file |
| `formatFile`     | `(content: CommandContent) => string` | Formats the command content with tool-specific frontmatter |
| `invocationPrefix` | `string` (optional)              | Character to invoke commands (default is `/`)  |

### Command-Surface Capabilities

OpenSpec classifies tools into distinct command-surface capabilities (`src/core/config.ts`):
- `adapter`: Command files are generated through a `ToolCommandAdapter`.
- `skills-invocable`: Skills are directly invocable as commands by the AI assistant (e.g., via `/skill:openspec-*` or native skill tools).
- `none`: No OpenSpec command surface; skills-only or unsupported file layout (e.g., DeepSeek Harness `dsh`).

Sources: [openspec/specs/command-generation/spec.md:8-33](), [openspec/changes/add-tool-command-surface-capabilities/proposal.md:17-26]()

---

## Step 1 — Implement the Adapter (or Configure Skills-Only)

### Option A: File-Backed Command Adapter
Create a new command adapter file at `src/core/command-generation/adapters/<toolid>.ts`. For example, the Trae adapter defines its relative path and YAML frontmatter structure:

```ts
export const traeAdapter: ToolCommandAdapter = {
  toolId: 'trae',

  getFilePath(commandId: string): string {
    return path.join('.trae', 'commands', `opsx-${commandId}.md`);
  },

  formatFile(content: CommandContent): string {
    return `---
name: ${escapeYamlValue(content.name)}
description: ${escapeYamlValue(content.description)}
---

${content.body}
`;
  },
};
```

### Option B: Skills-Only Tools
If the target tool discovers workflows entirely via project-local skill directories (such as `.dsh/skills`) without supporting custom file-based command directories, no `ToolCommandAdapter` is required. The tool relies strictly on its skill catalog integration.

Sources: [src/core/command-generation/adapters/trae.ts:16-32](), [openspec/changes/archive/2026-08-15-add-dsh-support/design.md:1-23]()

---

## Step 2 — Register Tool Metadata in Config

To make the tool selectable in `openspec init` and detectable via workspace markers, register the tool in `AI_TOOLS` within `src/core/config.ts`.

| Metadata Field | Description |
|----------------|-------------|
| `name` | Human-readable name displayed in interactive prompts |
| `value` | Canonical tool ID (matches `toolId` or skills-only identifier) |
| `available` | Boolean flag indicating general availability |
| `skillsDir` | Project subdirectory where skill files are generated (e.g., `.trae` or `.dsh`) |
| `commandSurface` | Optional capability token (`adapter`, `skills-invocable`, or `none`) |

Sources: [openspec/changes/archive/2026-08-15-add-dsh-support/proposal.md:5-13](), [openspec/changes/add-tool-command-surface-capabilities/proposal.md:17-34]()

---

## Step 3 — Wire Skill Transformers and Delivery

Some AI agents use filename-based slash commands or specialized invocation prefixes. If your tool requires command name rewriting or specialized delivery handling, ensure it is wired in initialization (`src/core/init.ts`) and update (`src/core/update.ts`) logic.

Capability-aware delivery planning ensures that `delivery=commands` behaves correctly depending on whether a tool uses an `adapter`, is `skills-invocable`, or has capability `none`.

Sources: [openspec/changes/add-tool-command-surface-capabilities/proposal.md:36-57]()

---

## Step 4 — Export and Register in Registry

For file-backed adapters:
1. Export the new adapter from `src/core/command-generation/adapters/index.ts`.
2. Register the adapter instance inside the static initializer of `src/core/command-generation/registry.ts`:

```ts
import { traeAdapter } from './adapters/trae.ts';
CommandAdapterRegistry.register(traeAdapter);
```

Sources: [src/core/command-generation/registry.ts:1-50]()

---

## Step 5 — Testing and Verification

Add targeted unit tests for your new tool integration:
- Verify detection logic under `test/core/available-tools.test.ts` or `test/core/shared/tool-detection.test.ts`.
- Verify path resolution under `test/core/shared/skill-paths.test.ts`.
- Add command generation and formatting tests under `test/core/command-generation/registry.test.ts` or adapter test suites.

Run the test suite and build verification:
```bash
pnpm test
pnpm build
```

Sources: [openspec/changes/archive/2026-08-15-add-dsh-support/tasks.md:8-17]()

---

## Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Tool Adapter Resolution and Execution Flow

```mermaid
flowchart TD
    NL["Natural Language Request: /opsx:explore"]
    cli["src/core/init.ts CLI Command Execution"]
    registry["CommandAdapterRegistry\n(src/core/command-generation/registry.ts)"]
    adapter["ToolCommandAdapter\n(src/core/command-generation/adapters/trae.ts)"]
    filePath["getFilePath('explore')\n(.trae/commands/opsx-explore.md)"]
    format["formatFile(content: CommandContent)\n(escapeYamlValue)"]
    fs["File System Output"]

    NL --> cli
    cli --> registry
    registry -->|"get('trae')"| adapter
    adapter --> filePath
    adapter --> format
    filePath --> fs
    format --> fs
```

Sources: [src/core/command-generation/adapters/trae.ts:16-32](), [src/core/command-generation/registry.ts:1-50]()

### Diagram 2: Extending Tool Support Architecture

```mermaid
flowchart LR
    configReg["Tool Metadata\n(src/core/config.ts)"]
    newAdapter["New Adapter File\n(src/core/command-generation/adapters/trae.ts)"]
    indexExport["Module Export\n(src/core/command-generation/adapters/index.ts)"]
    registryReg["Static Registration\n(src/core/command-generation/registry.ts)"]
    deliveryEngine["Capability-Aware Delivery\n(src/core/init.ts & src/core/update.ts)"]

    configReg --> newAdapter
    newAdapter --> indexExport
    indexExport --> registryReg
    configReg --> deliveryEngine
    registryReg --> deliveryEngine
```

Sources: [src/core/command-generation/adapters/trae.ts:1-32](), [src/core/command-generation/registry.ts:1-50](), [openspec/changes/add-tool-command-surface-capabilities/proposal.md:17-57]()

---

Sources:
- [src/core/command-generation/adapters/trae.ts:1-32]()
- [src/core/command-generation/registry.ts:1-50]()
- [openspec/specs/command-generation/spec.md:1-105]()
- [openspec/changes/archive/2026-08-15-add-dsh-support/proposal.md:1-31]()
- [openspec/changes/archive/2026-08-15-add-dsh-support/design.md:1-86]()
- [openspec/changes/archive/2026-08-15-add-dsh-support/tasks.md:1-30]()
- [openspec/changes/add-tool-command-surface-capabilities/proposal.md:1-115]()

---

# Page: Command Reference Transformations

# Command Reference Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/command-generation/adapters/bob.ts](src/core/command-generation/adapters/bob.ts)
- [src/core/command-generation/adapters/claude.ts](src/core/command-generation/adapters/claude.ts)
- [src/core/command-generation/adapters/cursor.ts](src/core/command-generation/adapters/cursor.ts)
- [src/core/command-generation/adapters/opencode.ts](src/core/command-generation/adapters/opencode.ts)
- [src/core/command-generation/adapters/pi.ts](src/core/command-generation/adapters/pi.ts)
- [src/core/command-generation/yaml.ts](src/core/command-generation/yaml.ts)
- [src/utils/command-references.ts](src/utils/command-references.ts)
- [test/core/command-generation/yaml.test.ts](test/core/command-generation/yaml.test.ts)
- [test/utils/command-references.test.ts](test/utils/command-references.test.ts)

</details>



This page documents how OpenSpec transforms command references and file content to match the syntax requirements of specific AI tools. The transformation system applies to both the *content* of skill files (via instruction post-processors) and the *formatting* of tool-specific command files (via the Adapter pattern).

---

## Purpose and Scope

The purpose of this page is to explain the implementation, data flow, key functions, and class contracts governing how OpenSpec adapts command references (`/opsx:*`), skill names, argument placeholders, and YAML frontmatter across diverse AI coding assistants.

Sources: [src/utils/command-references.ts:1-44](), [src/core/command-generation/yaml.ts:1-42]()

---

## Background and Two-Layer Architecture

All OPSX workflow commands are canonically defined using colon-separated notation: `/opsx:new`, `/opsx:apply`, `/opsx:archive`, etc. This notation is used in skill templates and referenced throughout instruction text [src/utils/command-references.ts:17-23]().

However, AI tools have divergent requirements for command naming and file structure:
- **OpenCode** and **Bob Shell** do not support colons in command names; they require hyphens (e.g., `/opsx-new`) [src/core/command-generation/adapters/opencode.ts:33-48](), [src/core/command-generation/adapters/bob.ts:21-37]().
- **Pi** requires specific YAML escaping for descriptions in frontmatter and a specific prompt format using `$@` for arguments [src/core/command-generation/adapters/pi.ts:14-49]().
- **Cursor** uses a specific `id` field in frontmatter that must match the slash command name [src/core/command-generation/adapters/cursor.ts:17-35]().
- **Kimi Code** and **Codex** use non-standard skill invocation prefixes like `/skill:` and `$` respectively [src/utils/command-references.ts:71-76]().

OpenSpec handles these differences through a two-layer transformation system: instruction post-processing for skills and the `ToolCommandAdapter` registry for commands.

Sources: [src/utils/command-references.ts:1-120](), [src/core/command-generation/adapters/pi.ts:1-49](), [src/core/command-generation/adapters/cursor.ts:1-35]()

---

## Skill Instruction Transformations

OpenSpec applies transformations to `/opsx:*` command references embedded in skill instruction bodies. This ensures these references match the expectations of the target AI tool.

The main utility functions defined in `src/utils/command-references.ts` are:

- `transformCommandInvocations(text, invocation)`: Converts canonical `/opsx:<command>` references into the tool-specific invocation style, which may replace the colon with a hyphen, alter the prefix (e.g., from `/` to `@`), or leave the command unchanged if the tool uses namespaced commands [src/utils/command-references.ts:35-44]().
- `transformToSkillReferences(text)`: Converts `/opsx:<command>` references to generic skill references like `/openspec-apply-change`, mapping each command ID to the corresponding skill name [src/utils/command-references.ts:149-151]().
- `getSkillReferenceTransformer(toolId)`: Returns the appropriate skill reference transformer depending on whether the target tool uses natural language references or custom prefixes [src/utils/command-references.ts:153-162]().

### Command Invocation Transformation Details

Transformation is based on the provided `CommandInvocation` style, which encodes:
- `style`: either `"flat"` (e.g., `/opsx-new`) or `"namespaced"` (e.g., `/opsx:new`)
- `prefix`: a string prefix for the command (`/`, `@`, or `$`)

Known command IDs are transformed; unknown or mistyped commands remain unaltered [test/utils/command-references.test.ts:46-79](), [src/utils/command-references.ts:35-44]().

Sources: [src/utils/command-references.ts:35-151](), [test/utils/command-references.test.ts:46-135]()

---

### Skill Generation and Reference Transformation Flow

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    T["SkillTemplateBodyText"]
  end

  subgraph "CodeEntitySpace"
    TR["src/utils/command-references.ts:transformCommandInvocations"]
    SR["src/utils/command-references.ts:transformToSkillReferences"]
    CNTRL["src/utils/command-references.ts:getSkillReferenceTransformer"]
  end

  T --> CNTRL
  TR --> CNTRL
  SR --> CNTRL
  CNTRL --> OUT["FormattedSkillContent"]
```

Sources: [src/utils/command-references.ts:35-162](), [test/utils/command-references.test.ts:1-177]()

---

## Command Adapter Transformations

Command files are the concrete CLI command definitions or prompt files delivered to tools that support command invocation. Their file naming, directory structure, and content formatting vary significantly per tool, managed by the `ToolCommandAdapter` interface.

### Pi and OpenCode Adapter Details

Pi requires prompt templates to reside in `.pi/prompts/opsx-<id>.md` with description frontmatter and an argument injection handler [src/core/command-generation/adapters/pi.ts:34-49](). OpenCode stores commands in `.opencode/commands/opsx-<id>.md` [src/core/command-generation/adapters/opencode.ts:33-48]().

Key points:
- Files have a `description:` field in YAML frontmatter [src/core/command-generation/adapters/pi.ts:41-47](), [src/core/command-generation/adapters/opencode.ts:40-47]().
- `injectPiArgs(body)` scans for an `**Input**` heading and appends `**Provided arguments**: $@` if `$@` or `$ARGUMENTS` is absent [src/core/command-generation/adapters/pi.ts:14-23]().
- `injectOpenCodeArgs(body)` ensures `$ARGUMENTS` is injected after the input block [src/core/command-generation/adapters/opencode.ts:15-25]().

Sources: [src/core/command-generation/adapters/pi.ts:14-49](), [src/core/command-generation/adapters/opencode.ts:15-48]()

### Adapter Interface and Implementations

The `ToolCommandAdapter` interface defines:
- `toolId: string`: AI tool identifier
- `getFilePath(commandId: string): string`: Determines exact file path for the command
- `formatFile(content: CommandContent): string`: Formats the command content according to tool specification [src/core/command-generation/types.ts:1-40]()

Other adapters like `claudeAdapter`, `cursorAdapter`, and `bobAdapter` implement this contract with their respective paths and frontmatter schemas [src/core/command-generation/adapters/claude.ts:17-36](), [src/core/command-generation/adapters/cursor.ts:17-35](), [src/core/command-generation/adapters/bob.ts:21-37]().

Sources: [src/core/command-generation/adapters/claude.ts:17-36](), [src/core/command-generation/adapters/cursor.ts:17-35](), [src/core/command-generation/adapters/bob.ts:21-37]()

---

## Placeholder and Argument Handling

Adapters may require specific placeholder tokens to indicate where command arguments should be injected:
- OpenCode and Bob use `$ARGUMENTS` or explicit placeholders [src/core/command-generation/adapters/opencode.ts:13-25]().
- Pi prompt format uses `$@` to represent all arguments in one token [src/core/command-generation/adapters/pi.ts:14-23]().
- If no explicit placeholders are found, injection utilities enrich the template to comply with tool expectations.

Sources: [src/core/command-generation/adapters/pi.ts:14-23](), [src/core/command-generation/adapters/opencode.ts:13-25]()

---

## YAML Frontmatter Escaping

Tools use YAML frontmatter in command files. To maintain valid YAML syntax and prevent parser failures, OpenSpec relies on `escapeYamlValue(value)` defined in `src/core/command-generation/yaml.ts` [src/core/command-generation/yaml.ts:1-41]().

Key behaviors of `escapeYamlValue`:
- Unconditionally emits a double-quoted scalar to prevent unquoted booleans, numbers, or block indicators from breaking YAML structure [src/core/command-generation/yaml.ts:10-41]().
- Escapes backslashes, double quotes, line feeds (`\n`), carriage returns (`\r`), and non-printable control characters as `\xHH` hexadecimal sequences [src/core/command-generation/yaml.ts:29-41]().

Sources: [src/core/command-generation/yaml.ts:1-41](), [test/core/command-generation/yaml.test.ts:1-122]()

---

## Codex Compatibility and Skill Naming Variants

The `transformToCodexCompatibleSkillReferences(text)` function creates references formatted for Codex CLI usage, combining the `$` prefix with the canonical `/openspec-*` form for other agents [src/utils/command-references.ts:113-120]().

Example output:
`$openspec-apply-change (Codex) or /openspec-apply-change (other agents)`

Sources: [src/utils/command-references.ts:113-120]()

---

## End-to-End Command Transformation Data Flow

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        NL["TemplateBodyText"]
    end

    subgraph "CodeEntitySpace"
        TRANS["src/utils/command-references.ts:transformCommandInvocations"]
        PI_AD["src/core/command-generation/adapters/pi.ts:formatFile"]
        YAML_HELP["src/core/command-generation/yaml.ts:escapeYamlValue"]
    end

    subgraph "ToolSpace"
        PI_TOOL["PiPromptFile"]
    end

    NL --> TRANS
    TRANS --> PI_AD
    PI_AD --> YAML_HELP
    YAML_HELP --> PI_TOOL
```

Sources: [src/utils/command-references.ts:35-44](), [src/core/command-generation/adapters/pi.ts:34-49](), [src/core/command-generation/yaml.ts:29-41]()

---

# Summary

- OpenSpec's command reference transformation system provides a flexible, extensible way to rewrite `/opsx:<command>` references for diverse AI tool invocation patterns.
- It supports multiple invocation styles (flat hyphenated, namespaced, non-slash prefix).
- The system separates skill instruction text rewriting from command file formatting via adapters.
- Placeholder management and robust YAML escaping via `escapeYamlValue` ensure high portability and parser compliance across tools.

Sources: [src/utils/command-references.ts:1-197](), [src/core/command-generation/yaml.ts:1-41](), [src/core/command-generation/adapters/pi.ts:1-49]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [docs/cli.md](docs/cli.md)
- [docs/commands.md](docs/commands.md)
- [docs/how-commands-work.md](docs/how-commands-work.md)
- [docs/supported-tools.md](docs/supported-tools.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)

</details>



This page provides a high-level reference for the OpenSpec command-line interface (`openspec`), covering command structure, global options, registration patterns, and execution flow. For detailed documentation of individual commands and their options, see the subpages listed in the command reference table below.

For information about the OPSX workflow commands that AI agents invoke (`/opsx:*`), see [OPSX Workflow System](#3). This page focuses on the underlying CLI commands that implement those workflows.

---

## CLI Architecture

The OpenSpec CLI is built on the `commander` library (`Command` in `src/cli/index.ts:1-150`) and implements a hierarchical command structure with hooks for telemetry, error handling, and global option processing. It maintains a centralized command registry (`COMMAND_REGISTRY` in `src/core/completions/command-registry.ts:3-15`) for parity between CLI implementation and shell completion metadata.

**CLI Architecture: Command Registration and Execution Pipeline**

```mermaid
graph TB
    Entry["bin/openspec.js"]
    ProgramSetup["Command() in src/cli/index.ts:71-150"]
    GlobalHooks["program.hook() hooks in src/cli/index.ts:151-169"]
    CommandReg["program.command() registration in src/cli/index.ts:179-241"]
    
    subgraph "Setup Subsystems"
        Init["InitCommand in src/core/init.ts"]
        Update["UpdateCommand in src/core/update.ts"]
    end
    
    subgraph "Browsing Subsystems"
        List["ListCommand in src/core/list.ts"]
        View["ViewCommand in src/core/view.ts"]
        Show["ShowCommand in src/commands/show.ts"]
    end
    
    subgraph "Change Management"
        Validate["ValidateCommand in src/commands/validate.ts"]
        Archive["ArchiveCommand in src/core/archive.ts"]
    end

    subgraph "Store and Workspace System"
        Store["registerStoreCommand in src/commands/store.ts"]
        Context["registerContextCommand in src/commands/context.ts"]
        Workset["registerWorksetCommand in src/commands/workset.ts"]
        Doctor["registerDoctorCommand in src/commands/doctor.ts"]
    end
    
    subgraph "Configuration Subsystems"
        Spec["registerSpecCommand in src/commands/spec.ts"]
        Config["registerConfigCommand in src/commands/config.ts"]
        Schema["registerSchemaCommand in src/commands/schema.ts"]
    end
    
    subgraph "Workflow Functions"
        Status["statusCommand in src/commands/workflow/index.ts"]
        Instructions["instructionsCommand in src/commands/workflow/index.ts"]
        NewChange["newChangeCommand in src/commands/workflow/index.ts"]
    end
    
    subgraph "Utilities"
        Completion["CompletionCommand in src/commands/completion.ts"]
        Feedback["FeedbackCommand in src/commands/feedback.ts"]
    end
    
    subgraph "Execution Pipeline"
        PreHook["program.hook('preAction') in src/cli/index.ts:151-164"]
        ActionHandler["command.action(async) handlers"]
        PostHook["program.hook('postAction') in src/cli/index.ts:167-169"]
    end
    
    Entry --> ProgramSetup
    ProgramSetup --> GlobalHooks
    GlobalHooks --> CommandReg
    
    CommandReg --> Init
    CommandReg --> Update
    CommandReg --> List
    CommandReg --> View
    CommandReg --> Show
    CommandReg --> Validate
    CommandReg --> Archive
    CommandReg --> Store
    CommandReg --> Context
    CommandReg --> Workset
    CommandReg --> Doctor
    CommandReg --> Spec
    CommandReg --> Config
    CommandReg --> Schema
    CommandReg --> Status
    CommandReg --> Instructions
    CommandReg --> NewChange
    CommandReg --> Completion
    CommandReg --> Feedback
    
    Init --> PreHook
    Update --> PreHook
    List --> PreHook
    View --> PreHook
    Show --> PreHook
    Validate --> PreHook
    Archive --> PreHook
    Store --> PreHook
    Context --> PreHook
    Workset --> PreHook
    Doctor --> PreHook
    Spec --> PreHook
    Config --> PreHook
    Schema --> PreHook
    Status --> PreHook
    Instructions --> PreHook
    NewChange --> PreHook
    Completion --> PreHook
    Feedback --> PreHook
    
    PreHook --> ActionHandler
    ActionHandler --> PostHook
```

Sources: `[src/cli/index.ts:1-170]()`, `[src/core/completions/command-registry.ts:3-15]()`

---

## Command Organization

OpenSpec commands are organized into logical groups reflecting their responsibilities. Metadata for shell completion and help generation is centralized in `COMMAND_REGISTRY` (`[src/core/completions/command-registry.ts:3-254]()`).

**Command Map: Natural Language Intent to Code Entity Space**

```mermaid
graph LR
    UserIntent["User Intent & Command"]
    CLICommand["CLI Command Parser"]
    CodeHandler["Code Entity & Module"]

    UserIntent1["Initialize project (openspec init)"] --> CLICommand1["Command('init')"]
    CLICommand1 --> CodeHandler1["InitCommand in src/core/init.ts"]

    UserIntent2["Check status (openspec status)"] --> CLICommand2["Command('status')"]
    CLICommand2 --> CodeHandler2["statusCommand in src/commands/workflow/index.ts"]

    UserIntent3["Finish work (openspec archive)"] --> CLICommand3["Command('archive')"]
    CLICommand3 --> CodeHandler3["ArchiveCommand in src/core/archive.ts"]

    UserIntent4["Manage stores (openspec store)"] --> CLICommand4["Command('store')"]
    CLICommand4 --> CodeHandler4["registerStoreCommand in src/commands/store.ts"]
```

Sources: `[src/cli/index.ts:179-241]()`, `[src/core/completions/command-registry.ts:3-254]()`

---

## Global Options

Global options apply to all commands and are processed early in the execution pipeline to enable consistent behavior across modules (`[src/cli/index.ts:147-154]()`).

| Option           | Description                           | Implementation Detail                             |
|------------------|-------------------------------------|-------------------------------------------------|
| `--version`, `-V` | Show the OpenSpec version            | Set via `program.version(version)` `[src/cli/index.ts:147-150]()` |
| `--no-color`     | Disable color output                  | Sets `process.env.NO_COLOR = '1'` `[src/cli/index.ts:153-154]()` |
| `--help`, `-h`   | Display help message                 | Built into Commander.js `[src/cli/index.ts:71-74]()` |
| `--store <id>`   | Target a specific registered store  | Resolved with `resolveRootForCommand` `[src/cli/index.ts:30-41]()` |

Sources: `[src/cli/index.ts:147-154]()`, `[src/core/completions/shared-flags.ts]()`

---

## Command Execution Flow

OpenSpec runs commands with telemetry and output formatting hooks. Pre-action hooks set environment variables and record telemetry; post-action hooks perform shutdown tasks (`[src/cli/index.ts:151-169]()`).

**Hook Execution Pipeline**

```mermaid
graph TB
    Entry["Command invoked"]
    PreHook["program.hook('preAction') in src/cli/index.ts:151-164"]
    
    subgraph "preAction Tasks"
        ColorCheck["Detect --no-color option"]
        SetEnv["Set NO_COLOR environment variable"]
        TelemetryNotice["maybeShowTelemetryNotice() in src/telemetry/index.ts"]
        TrackCommand["trackCommand() in src/telemetry/index.ts"]
    end
    
    ActionExec["Execute command action async handler"]
    
    PostHook["program.hook('postAction') in src/cli/index.ts:167-169"]
    Shutdown["telemetry.shutdown()"]
    
    Entry --> PreHook
    PreHook --> ColorCheck
    ColorCheck --> SetEnv
    SetEnv --> TelemetryNotice
    TelemetryNotice --> TrackCommand
    TrackCommand --> ActionExec
    ActionExec --> PostHook
    PostHook --> Shutdown
```

Sources: `[src/cli/index.ts:151-169]()`

---

## Command Reference Table

This table lists primary OpenSpec CLI commands with brief descriptions and links to their detailed child pages.

| Command          | Purpose                                | Documentation Page             |
|------------------|--------------------------------------|-------------------------------|
| `init`           | Initialize OpenSpec in a project.    | [init Command](#6.1)           |
| `update`         | Refresh AI tool skill and command files. | [update Command](#6.2)      |
| `list`           | List changes or specs.                | [list and view Commands](#6.3)|
| `view`           | Show an interactive dashboard.       | [list and view Commands](#6.3)|
| `show`           | Display change or spec details.       | [show Command](#6.4)           |
| `validate`       | Validate specs and changes.           | [validate Command](#6.5)       |
| `archive`        | Archive completed changes.             | [archive Command](#6.6)        |
| `store`          | Manage standalone OpenSpec repos.    | [Store Commands](#9.2)         |
| `workset`        | Manage personal working views.        | [Personal Worksets](#9.5)      |
| `context`        | Assemble the working context.         | [context and doctor Commands](#9.4) |
| `doctor`         | Show health diagnostics of the repo. | [context and doctor Commands](#9.4) |
| `config`         | Manage global OpenSpec configuration.| [config and feedback Commands](#6.8) |
| `schema`         | Schema management (init, fork, validate, etc). | [schema Command](#6.7)   |
| `feedback`       | Submit feedback via GitHub issues.    | [config and feedback Commands](#6.8) |
| `completion`     | Shell completion scripts management.  | [completion Command](#6.9)     |
| `status`         | Query artifact build status.           | [status and instructions Commands](#6.10) |
| `instructions`   | Show instructions for artifacts.       | [status and instructions Commands](#6.10) |
| `new change`     | Create new change directory scaffold. | [status and instructions Commands](#6.10) |
| `change`         | (Deprecated) Legacy noun-form commands.| [Legacy change Command](#6.11) |

Sources: `[src/cli/index.ts:179-500]()`, `[src/core/completions/command-registry.ts:3-254]()`

---

## Implementation Patterns

OpenSpec utilizes two primary implementation patterns for CLI commands:

### 1. Class-based Commands

Core commands are implemented as classes encapsulating state and modular execution logic (`InitCommand` in `[src/core/init.ts:10-120]()`, `ListCommand` in `src/core/list.ts`, `ArchiveCommand` in `src/core/archive.ts`, `ValidateCommand` in `src/commands/validate.ts`, `ShowCommand` in `src/commands/show.ts`, and `UpdateCommand` in `src/core/update.ts`).

### 2. Workflow Commands (Function-based)

Commands designed for AI agent interaction and workflow orchestration (`statusCommand`, `instructionsCommand`, `newChangeCommand` in `[src/commands/workflow/index.ts:5-26]()`) are implemented as standalone asynchronous functions returning structured objects suited for JSON consumption.

Sources: `[src/core/init.ts:10-120]()`, `[src/cli/index.ts:179-240]()`, `[src/commands/workflow/index.ts:5-26]()`

---

## Error Handling and Exit Codes

OpenSpec enforces structured error handling through `failWithError` (`[src/cli/index.ts:43-70]()`). Errors caught in command execution yield human-friendly terminal logs or single structured JSON objects when `--json` is enabled.

Sources: `[src/cli/index.ts:43-70]()`

---

## Non-Interactive Mode

Several commands support non-interactive execution for CI/CD pipelines or automated agentic workflows, accepting flags such as `--tools <list>` for `init` or `--yes` / `--json` for `archive` and `validate` (`[src/core/completions/command-registry.ts:3-254]()`).

Sources: `[src/cli/index.ts:43-60]()`, `[src/core/completions/command-registry.ts:3-254]()`

---

## Child Pages for Command Details

For in-depth documentation of each command's options, usage examples, output formats, and edge cases, see the following child pages:

- [init Command](#6.1) — Document openspec init: tool detection, interactive/non-interactive modes, profile selection, extend mode, legacy cleanup, skill generation
- [update Command](#6.2) — Document openspec update: refreshing instruction files, smart update detection, profile drift resolution, pruning, --force
- [list and view Commands](#6.3) — Document openspec list and openspec view (interactive dashboard), output formats, and use cases
- [show Command](#6.4) — Document openspec show: unified display for changes and specs, type detection, JSON mode, filtering flags
- [validate Command](#6.5) — Document openspec validate: single/bulk modes, interactive selection, strict mode, concurrency, JSON output, findings report
- [archive Command](#6.6) — Document openspec archive: validation gates, task checks, delta application, semantic merging, date-prefixed archiving, flags
- [schema Command](#6.7) — Document openspec schema: init, fork, validate, which, list, show, export, and experimental status
- [config and feedback Commands](#6.8) — Document openspec config subcommands for global configuration and openspec feedback for GitHub issues
- [completion Command](#6.9) — Document openspec completion: shell completion generation for bash/zsh/fish/powershell, install/uninstall, COMMAND_REGISTRY metadata
- [status and instructions Commands](#6.10) — Document openspec status and openspec instructions (template + context + rules), JSON output, and --change/--schema flags
- [Legacy change Command](#6.11) — Document deprecated openspec change subcommands, migration path to verb-first commands, and deprecation warnings
- [version and install Commands](#6.12) — Document openspec version (--check, JSON output, version-check cache) and the install-standalone command for self-installing the standalone binary

Sources: `[src/cli/index.ts:1-170]()`, `[src/core/completions/command-registry.ts:3-254]()`, `[docs/cli.md]()`

---

# Page: init Command

# init Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/init.ts](src/core/init.ts)
- [src/core/migration.ts](src/core/migration.ts)
- [src/core/profile-sync-drift.ts](src/core/profile-sync-drift.ts)
- [src/core/shared/index.ts](src/core/shared/index.ts)
- [src/core/shared/skill-content-equivalence.ts](src/core/shared/skill-content-equivalence.ts)
- [src/core/shared/tool-detection.ts](src/core/shared/tool-detection.ts)
- [src/core/update.ts](src/core/update.ts)
- [test/core/migration.test.ts](test/core/migration.test.ts)
- [test/core/profile-sync-drift.test.ts](test/core/profile-sync-drift.test.ts)
- [test/core/update-dry-run.test.ts](test/core/update-dry-run.test.ts)

</details>



## Purpose and Scope

The `openspec init` command initializes the OpenSpec directory structure within a project and integrates AI coding assistants by generating Agent Skills and tool-specific slash commands. It serves as a unified setup entry point supporting first-time initialization, profile customization, extend mode workflows, and legacy cleanup.

Sources: [src/core/init.ts:1-6]()

---

## Command Syntax and Options

```bash
openspec init [path] [options]
```

### Options Table

| Option | Type | Description |
| ------ | ---- | ----------- |
| `--tools <value>` | string | Tool selection: pass `all`, `none`, or comma-separated tool IDs (e.g., `claude,cursor`). Enables non-interactive execution. [src/core/init.ts:120-134]() |
| `--profile <type>` | string | Profile selection: `core` provides a fixed workflow set; `custom` enables user-defined workflow sets. Overrides global config. [src/core/init.ts:120-134]() |
| `--language <lang>` | string | Specifies the target language for project artifacts, generating language context headers. [src/core/init.ts:120-134]() |
| `--force` | boolean | Skips interactive confirmation prompts and forces cleanup of legacy artifacts. [src/core/init.ts:120-134]() |
| `--no-animation` | boolean | Disables the animated welcome screen banner on first run. [src/core/init.ts:120-134]() |
| `--copilot-cloud` | boolean | Explicit opt-in or opt-out for GitHub Copilot cloud agent files during configuration. [src/core/init.ts:120-134]() |

Sources: [src/core/init.ts:120-134]()

---

## Execution Pipeline

The core orchestration logic resides in the `InitCommand` class (`[src/core/init.ts:159-176]()`), which executes a structured initialization pipeline via its `execute` method (`[src/core/init.ts:178-189]()`):

1. **Validation & Extend Mode Check**: Canonicalizes the target path and determines whether an `openspec/` directory already exists (`[src/core/init.ts:179-184]()`). Pointer guards check for externalized stores (`[src/core/init.ts:186-192]()`).
2. **Legacy Artifact Detection & Migration**: Scans for pre-1.0 artifacts and legacy tool roots via `detectLegacyArtifacts` (`[src/core/init.ts:37-46]()`) and `migrateIfNeeded` (`[src/core/migration.ts:4-6]()`).
3. **Tool Detection**: Evaluates local directory structures using `getAvailableTools` (`[src/core/available-tools.ts:1-15]()`) and `getToolStates` (`[src/core/shared/index.ts:16]()`).
4. **Profile Resolution**: Resolves the target profile and associated workflows through `getProfileWorkflows` (`[src/core/profiles.ts:1-51]()`).
5. **Tool Selection**: Evaluates the `tools` option or invokes interactive multi-select prompts (`[src/core/init.ts:169]()`).
6. **Directory & Anchor Creation**: Sets up `openspec/specs/`, `openspec/changes/`, and `openspec/changes/archive/` alongside `.gitkeep` anchors (`[src/core/openspec-root.js:1-22]()`).
7. **Skill & Command Generation**: Writes Agent Skills (`SKILL.md`) and compiles tool commands utilizing `CommandAdapterRegistry` (`[src/core/command-generation/index.js]()`).
8. **Configuration Persistence**: Writes configuration files and handles shared skill installations (`[src/core/shared/shared-skill-install.ts:74]()`).

### Natural Language to Code Entity Bridge: Initialization Flow

```mermaid
graph TD
    UserAction["User types openspec init"] --> InitClass["InitCommand.execute() in src/core/init.ts"]
    InitClass --> ValidateMethod["validate() in src/core/init.ts"]
    ValidateMethod --> CleanupMethod["cleanupLegacyArtifacts() in src/core/legacy-cleanup.ts"]
    CleanupMethod --> DetectMethod["getAvailableTools() in src/core/available-tools.ts"]
    DetectMethod --> SelectMethod["getToolStates() in src/core/shared/index.ts"]
    SelectMethod --> DirMethod["ensureDirectoryAnchor() in src/core/openspec-root.js"]
    DirMethod --> GenMethod["installSharedSkills() in src/core/shared/shared-skill-install.ts"]
    GenMethod --> AdapterRegistry["CommandAdapterRegistry in src/core/command-generation/index.js"]
```

Sources: [src/core/init.ts:159-189](), [src/core/available-tools.ts:1-15](), [src/core/legacy-cleanup.ts:37-46](), [src/core/command-generation/index.js]()

---

## Modes of Operation

### Interactive Mode
Activated when the `tools` option is omitted and the environment supports interactive TTY sessions (`[src/core/init.ts:34]()`). It prompts the user with searchable multi-select components, supporting live filtering, preselection of detected tools, and space-bar toggling.

Sources: [src/core/init.ts:34](), [src/core/init.ts:159-176]()

### Non-Interactive Mode
Invoked when the `--tools` flag is provided or inside non-TTY environments (`[src/core/init.ts:34]`). It parses values such as `all`, `none`, or explicit comma-separated tool IDs, validating each entry against the `AI_TOOLS` configuration registry (`[src/core/config.ts:25-32]()`).

Sources: [src/core/init.ts:25-32](), [src/core/init.ts:159-176]()

### Extend Mode
Triggered automatically when the `openspec/` directory already exists (`[src/core/init.ts:184]()`). Rather than failing or overwriting core configurations, extend mode preserves existing user specifications and configuration files while restoring missing directory anchors, updating skills, or integrating newly selected AI tools.

Sources: [src/core/init.ts:184]()

---

## Tool Detection and Selection Mechanics

The engine evaluates tool installation states using `getToolStates` (`[src/core/shared/index.ts:16]()`) and `getAvailableTools` (`[src/core/available-tools.ts:1-15]()`). It verifies whether tools support shared skills via `usesSharedSkills` (`[src/core/shared/skill-paths.ts:25]()`) or tool-specific skill directories via `resolveToolSkillsDir` (`[src/core/shared/skill-paths.ts:23]()`).

### Natural Language to Code Entity Bridge: Tool Selection Mapping

```mermaid
graph LR
    UserToolInput["User Tool Selection (--tools)"] --> ToolConfigEnum["AI_TOOLS in src/core/config.ts"]
    ToolConfigEnum --> ToolStateChecker["getToolStates() in src/core/shared/tool-detection.ts"]
    ToolStateChecker --> AdapterLookup["CommandAdapterRegistry.get(toolId) in src/core/command-generation/index.js"]
    AdapterLookup --> TargetWriter["FileSystemUtils in src/utils/file-system.js"]
```

Sources: [src/core/config.ts:25-32](), [src/core/shared/tool-detection.ts:1-177](), [src/utils/file-system.js:1-13]()

---

## Profile Selection and Workflow Mappings

OpenSpec supports profiles managed by profile resolution modules (`[src/core/profiles.ts:1-51]()`):
- `core`: Installs a curated set of core workflows (`[src/core/profiles.ts:15-36]()`).
- `custom`: Installs workflows configured in project or global settings (`[src/core/profiles.ts:37-51]()`).

Workflows map directly to skill directories via `WORKFLOW_TO_SKILL_DIR` (`[src/core/profile-sync-drift.ts:27-40]()`), which links identifiers like `explore` to `openspec-explore` and `apply` to `openspec-apply-change`.

Sources: [src/core/profiles.ts:1-51](), [src/core/profile-sync-drift.ts:27-40]()

---

## Legacy Cleanup Subsystem

Before generating artifacts, `init` invokes `detectLegacyArtifacts` and `cleanupLegacyArtifacts` (`[src/core/init.ts:37-46]()`) to purge deprecated marker blocks in markdown files and outdated folder structures. Migration utilities handle legacy tool directory relocations via `migrateLegacyToolDirs` (`[src/core/migration.ts:66]()`). Deferred cleanup mechanisms ensure global prompt files are retained until replacement skills are fully compiled.

Sources: [src/core/init.ts:37-46](), [src/core/migration.ts:66]()

---

## Skill and Command Generation

Generation outputs Agent Skills (`.<tool>/skills/openspec-*/SKILL.md` or shared `.agents/skills/`) and tool-specific slash commands according to the configured delivery mode (`[src/core/init.ts:69]()`). The `CommandAdapterRegistry` provides formatters and file path rules for supported tool adapters (`[src/core/command-generation/index.js]()`). Empty directories are preserved in Git using `.gitkeep` anchor files (`[src/core/openspec-root.js:1-22]()`).

Sources: [src/core/init.ts:69](), [src/core/command-generation/index.js](), [src/core/openspec-root.js:1-22]()

---

# Page: update Command

# update Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/init.ts](src/core/init.ts)
- [src/core/migration.ts](src/core/migration.ts)
- [src/core/profile-sync-drift.ts](src/core/profile-sync-drift.ts)
- [src/core/shared/index.ts](src/core/shared/index.ts)
- [src/core/shared/skill-content-equivalence.ts](src/core/shared/skill-content-equivalence.ts)
- [src/core/shared/tool-detection.ts](src/core/shared/tool-detection.ts)
- [src/core/update.ts](src/core/update.ts)
- [test/core/migration.test.ts](test/core/migration.test.ts)
- [test/core/profile-sync-drift.test.ts](test/core/profile-sync-drift.test.ts)
- [test/core/update-dry-run.test.ts](test/core/update-dry-run.test.ts)

</details>



The `update` command refreshes OpenSpec instruction files (skills and commands) to the latest templates, syncing the project state with global configuration preferences. It performs smart update detection, handles profile and delivery mode changes, executes one-time migration for existing users, and prunes artifacts for deselected workflows. This ensures that OpenSpec artifacts stay consistent with the current configuration and tooling landscape without unnecessary overwrites.  
[src/core/update.ts:1-6]()

For initial project setup, see [6.1 init Command](). For global configuration management, see [7.2 Global Configuration and Profiles](). For migration details, see [7.4 Migration and Legacy Cleanup]().

---

## Overview

The `update` command operates exclusively on an existing OpenSpec project directory and accomplishes:

1. **Version Updates**: Refresh instruction files when OpenSpec releases new template versions or when tool integration versions differ from installed artifacts.  
   [src/core/update.ts:4-5]()

2. **Profile and Delivery Sync**: Apply changes to global profile/delivery/workflow settings to align installed skills and commands with the desired state, resolving "drift" caused by configuration changes.  
   [src/core/update.ts:5-6]()

3. **Legacy Migration**: Support for one-time upgrade paths such as tool directory renaming or profile system migration, moving legacy artifacts as needed.  
   [src/core/update.ts:166-173]()

4. **Pruning**: Remove obsolete skills or commands for workflows that are no longer included in the configured profile or delivery mode.

This command differs from `init` in that it does not create the OpenSpec directory from scratch but instead refreshes and cleans existing integration artifacts according to current configuration and OpenSpec version.  
[src/core/update.ts:140-155]()

Sources:  
[src/core/update.ts:1-6](), [src/core/update.ts:140-173]()

---

## Command Signature and Options

```bash
openspec update [projectPath] [--force] [--dry-run]
```

| Option | Description |
|---|---|
| `projectPath` | Directory containing `openspec/` (defaults to current directory) |
| `--force` | Force update even when tools are up to date |
| `--dry-run` | Record what the update would change and write nothing via `UpdatePlanRecorder` |

Sources:  
[src/core/update.ts:122-140](), [src/core/update.ts:159-173]()

---

## Execution Flow and Data Architecture

This section maps natural language update operations to concrete code entities within the OpenSpec core engine.

### Diagram 1: Update Command Natural Language to Code Mapping

Title: "Natural Language to Code Entity Mapping for Update Operations"

```mermaid
graph TD
  NL_Init["\"Check OpenSpec Directory\""] --> Code_FSCheck["FileSystemUtils.directoryExists()"]
  NL_Migration["\"Migrate Legacy Tool Directories\""] --> Code_Migrate["migrateLegacyToolDirs()"]
  NL_Config["\"Load Global Configuration\""] --> Code_GetGlobalConfig["getGlobalConfig()"]
  NL_Profile["\"Resolve Active Workflows Profile\""] --> Code_ProfileWorkflows["getProfileWorkflows()"]
  NL_LegacyCleanup["\"Clean Up Legacy Artifacts\""] --> Code_HandleLegacyCleanup["handleLegacyCleanup()"]
  NL_ToolsDetect["\"Detect Configured Tools\""] --> Code_GetConfiguredTools["getConfiguredToolsForProfileSync()"]
  NL_DriftDetect["\"Detect Profile and Delivery Drift\""] --> Code_GetToolsNeedingSync["getToolsNeedingProfileSync()"]
  NL_Update["\"Generate Updated Skills and Commands\""] --> Code_GenSkills["generateSkillContent()"]
  NL_Update --> Code_GenCommands["generateCommands()"]
  NL_Prune["\"Remove Deselected Workflows\""] --> Code_RemoveDeselected["removeDeselectedWorkflows()"]
  NL_DeliveryPrune["\"Prune Wrong Delivery Artifacts\""] --> Code_RemoveWrongDelivery["removeWrongDeliveryArtifacts()"]
```

Sources:  
[src/core/update.ts:140-489](), [src/core/profile-sync-drift.ts]()

---

## Smart Update Detection and Drift Resolution

The update command avoids unnecessary file overwrites through version checking and profile drift detection.

### Diagram 2: Smart Update and Drift Detection Mapping

Title: "Smart Update Detection and Drift Resolution Mapping"

```mermaid
graph TD
  NL_VersionCheck["\"Version-Based Status Check\""] --> Code_GetVersionStatus["getToolVersionStatus()"]
  NL_DriftCheck["\"Profile and Delivery Drift Check\""] --> Code_HasDrift["hasToolProfileOrDeliveryDrift()"]
  NL_DryRunPlan["\"Dry Run Execution Plan\""] --> Code_PlanRecorder["UpdatePlanRecorder"]
  NL_WriteFiles["\"Actual File System Write\""] --> Code_RealOps["realFileOps"]

  Code_GetVersionStatus --> Code_HasDrift
  Code_HasDrift --> Code_PlanRecorder
  Code_PlanRecorder --> Code_RealOps
```

Sources:  
[src/core/update.ts:22-30](), [src/core/update.ts:85-90](), [src/core/profile-sync-drift.ts:67-162]()

---

## Migration System and Legacy Cleanup

OpenSpec embeds legacy migration logic into the update command to support smooth transitions:
- **Legacy Tool Directory Migration**: Handles renaming and moving skill directories for tools that changed their root directory paths (e.g., `.kimi` to `.kimi-code`, `.windsurf` to `.devin`) via `migrateLegacyToolDirs`.  
  [src/core/update.ts:166-171]()
- **One-Time Profile Migration**: Migrates users from pre-profile system versions into new profiles using `migrateIfNeededShared`.  
  [src/core/update.ts:176-177]()

Sources:  
[src/core/update.ts:166-177](), [src/core/migration.ts:28-83]()

---

## File Operations, Dry Run, and Pruning

### Generation and Recording Pipeline
The generation process uses templates and command contents per workflow to produce instruction files aligned with active profiles. When `--dry-run` is active, operations are intercepted by `UpdatePlanRecorder` using `UpdateFileOps`:
- `getSkillTemplates` / `getCommandContents` fetch raw definitions.  
- `generateSkillContent` writes `SKILL.md` files per workflow directory.  
- `generateCommands` invokes `CommandAdapterRegistry` to write tool-specific command files.  
- `UpdatePlanRecorder` records added, updated, and deleted files without touching the disk.  
[src/core/update.ts:22-32](), [src/core/update.ts:84-90](), [src/core/command-generation/registry.ts]()

### Pruning and Cleanup
To maintain consistency with the configured profile and delivery mode, the update command:
1. Removes skill and command files for workflows removed from the profile (`removeDeselectedWorkflows`).  
2. Removes entire skill directories if delivery mode no longer supports skills (`removeWrongDeliveryArtifacts`).  
[src/core/update.ts:376-489]()

Sources:  
[src/core/update.ts:22-32](), [src/core/update.ts:84-90](), [src/core/update.ts:376-489](), [src/core/command-generation/registry.ts]()

---

# Page: list and view Commands

# list and view Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/specs/cli-view/spec.md](openspec/specs/cli-view/spec.md)
- [src/core/list.ts](src/core/list.ts)
- [src/core/view.ts](src/core/view.ts)
- [test/cli-e2e/view-store-resolution.test.ts](test/cli-e2e/view-store-resolution.test.ts)
- [test/core/list.test.ts](test/core/list.test.ts)
- [test/core/view.test.ts](test/core/view.test.ts)

</details>



This page documents the `openspec list` and `openspec view` commands, which enable browsing and monitoring OpenSpec changes and specifications. These commands provide textual and interactive views respectively, with varied output formats and use cases suited for both humans and tooling.

They serve complementary roles: 
- `openspec list` provides filtered, sortable, and JSON-output listings for programmatic or quick terminal consumption.
- `openspec view` offers a rich interactive dashboard summarizing project status visually, including progress bars and workflow states.

---

## Command Overview

The OpenSpec CLI registers `list` and `view` as core commands for exploration:

| Command            | Purpose                                         | Interactive       |
|--------------------|------------------------------------------------|-------------------|
| `openspec list`     | List changes or specs with sorting/filtering  | No                |
| `openspec view`     | Dashboard summarizing changes, specs, and progress | No (interactive-style styled) |

```mermaid
graph TD
    CLI["cliIndex<br/>src/cli/index.ts"]
    ListCmd["ListCommand"]
    ViewCmd["ViewCommand"]
    ListClass["ListCommand_execute<br/>src/core/list.ts:127"]
    ViewClass["ViewCommand_execute<br/>src/core/view.ts:10"]
    
    CLI --> ListCmd
    CLI --> ViewCmd
    
    ListCmd -->|"create instance"| ListClass
    ViewCmd -->|"create instance"| ViewClass
    
    ListClass -->|"mode changes or specs"| ChangesOrSpecs["ChangesModeOrSpecsMode<br/>src/core/list.ts"]
    
    ChangesOrSpecs --> TaskProgress["getTaskProgressForChange<br/>src/utils/task-progress.ts"]
    ChangesOrSpecs --> LastModified["getLastModified<br/>src/core/list.ts:66"]
    ChangesOrSpecs --> MarkdownParser["MarkdownParser<br/>src/core/parsers/markdown-parser.ts"]
    ChangesOrSpecs --> SpecDiscovery["discoverSpecFiles<br/>src/utils/spec-discovery.ts"]
```
Sources: [src/core/list.ts:126-184](), [src/core/view.ts:9-61]()

---

## openspec list Command

### Usage

```bash
openspec list [--specs] [--changes] [--sort recent|name] [--json] [--archived] [--all]
```

### Options Summary

| Option    | Description                              | Default             |
|-----------|------------------------------------------|---------------------|
| `--specs` | List specification files instead of changes | false               |
| `--changes` | List changes explicitly (default)      | true                |
| `--sort`  | Sort order: "recent" (default) or "name" | "recent"            |
| `--json`  | Output result as JSON for programmatic consumption | false            |
| `--archived` | Include only archived changes           | false               |
| `--all`   | Include both active and archived changes | false               |

**Note:** The `--archived` and `--all` flags are only valid in changes mode, not when listing specs (they throw errors otherwise).

Sources: [src/core/list.ts:127-132](), [test/core/list.test.ts:120-127]()

---

### Changes Mode (Default)

`openspec list` enumerates changes located in `openspec/changes/`, skipping the `archive` subdirectory unless `--archived` or `--all` is specified. Archived changes reside under `openspec/changes/archive/`.

The listing process:

1. Read directory entries of `openspec/changes` via `readChangeDirectoryEntries()` [src/core/list.ts:52-59]();
2. Separate active and archived changes;
3. For each change directory:
   - Collect task progress via `getTaskProgressForChange()` [src/utils/task-progress.ts]();
   - Determine last modification timestamp using `getLastModified()` recursively [src/core/list.ts:66-100]();
   - Detect nested changes namespaces via `findNestedChanges()` [src/core/list.ts:166-172]();
4. Aggregate into a list that distinguishes active vs archived.

```mermaid
graph LR
    ChangesDir["openspecChangesDir<br/>readChangeDirectoryEntries"]
    ArchiveDir["openspecArchiveDir<br/>readChangeDirectoryEntries"]
    
    ChangesDir --> ActiveDirs["FilterActiveChangeDirs<br/>exclude archive"]
    ArchiveDir --> ArchivedDirs["FilterArchivedDirs"]
    
    ActiveDirs & ArchivedDirs --> ForEachChange["ForEachChangeDir"]
    ForEachChange --> TaskProgress["getTaskProgressForChange"]
    ForEachChange --> LastMod["getLastModifiedRecursive"]
    ForEachChange --> NestedDetect["findNestedChanges"]
    
    ForEachChange --> CollectData["CollectChangeInfoStruct"]
    CollectData --> SortOutput["SortByDateOrName"]
    SortOutput --> ConsoleOut["FormatAndOutputTextOrJson"]
```
Sources: [src/core/list.ts:52-184](), [test/core/list.test.ts:35-60]()

---

#### Task Progress

The helper `getTaskProgressForChange` parses `tasks.md` Markdown files, counting checked vs total checklist items. Completed tasks influence the status shown. Absence of tasks counts as zero total, marking changes as draft.

Sources: [src/core/list.ts:175](), [test/core/list.test.ts:35-60]()

#### Last Modified Time

The `getLastModified()` function recursively scans all files under a change directory to find the newest `mtime`. This timestamp is displayed as relative time (e.g. "2h ago") in output.

Sources: [src/core/list.ts:66-100]()

---

### Output Formats

#### Text

When not in JSON mode, the command prints a human-readable list with columns:

- Change name,
- Task progress summary (e.g., `1/3 tasks` or `✓ Complete`),
- Last modified relative time (`2h ago`).

Excerpt:

```
Changes:
  feature-auth           1/3 tasks     2h ago
  fix-styles             ✓ Complete    5d ago
```

Archived changes appear separately with the header `Archived Changes:`.

#### JSON

With `--json`, the output is a JSON object listing changes with these fields:

- `name`: change name,
- `completedTasks`: number of finished tasks,
- `totalTasks`: total tasks,
- `lastModified`: ISO timestamp,
- `status`: derived string `"no-tasks"` | `"complete"` | `"in-progress"`,
- `archived`: boolean flag.

Example:

```json
{
  "changes": [
    {
      "name": "feature-auth",
      "completedTasks": 1,
      "totalTasks": 3,
      "lastModified": "2026-01-02T03:04:05.000Z",
      "status": "in-progress",
      "archived": false
    }
  ],
  "root": {
    "path": "/path/to/project/openspec",
    "source": "nearest"
  }
}
```
Sources: [src/core/list.ts:130-152](), [test/core/list.test.ts:130-165]()

---

### Specs Mode

When invoked with `--specs`, the command lists all specifications found under `openspec/specs/` by recursively searching for all `spec.md` files via `discoverSpecFiles()` [src/core/list.ts:7]().

For each spec:

- The file is parsed using `MarkdownParser` [src/core/list.ts:164]();
- The number of requirements is counted [src/core/list.ts:166]();
- The specs are sorted by requirement count (descending).

Example output:

```
Specs:
  api-gateway            requirements 15
  user-service           requirements 8
```

Specs with invalid or unparseable files are reported with zero requirement counts to avoid breaking listings.

Sources: [src/core/list.ts:168-217](), [src/core/list.ts:195-202]()

---

## openspec view Command

The `openspec view` command provides a unified dashboard that aggregates and visualizes the state of the OpenSpec project, including changes, specifications, and task progress via `ViewCommand.execute()` [src/core/view.ts:10-89]().

It prints colored sections grouping changes into:

- **Draft Changes** (no tasks defined yet),
- **Active Changes** (tasks in-progress),
- **Completed Changes** (all tasks completed),
- **Archived Changes** (in `archive` subfolder),
- **Specifications** (sorted by requirement count).

This dashboard aids quick project health assessment.

```mermaid
graph TD
    ViewClass["ViewCommand_execute<br/>src/core/view.ts:10"]
    OpenSpecDir["CheckOpenspecDirectoryExists"]
    GetChangesData["getChangesData<br/>src/core/view.ts:91"]
    GetSpecsData["getSpecsData<br/>src/core/view.ts:152"]
    DisplaySections["DisplaySummaryAndSections"]
    DraftSection["DraftChangesSection"]
    ActiveSection["ActiveChangesSection"]
    CompletedSection["CompletedChangesSection"]
    ArchivedSection["ArchivedChangesSection"]
    SpecsSection["SpecificationsSection"]
    
    ViewClass --> OpenSpecDir
    OpenSpecDir -->|exists| GetChangesData
    OpenSpecDir -->|missing| ErrorExit["ExitWithError_NoOpenspecDirectoryFound"]
    
    GetChangesData --> DisplaySections
    GetSpecsData --> DisplaySections
    
    DisplaySections --> DraftSection
    DisplaySections --> ActiveSection
    DisplaySections --> CompletedSection
    DisplaySections --> ArchivedSection
    DisplaySections --> SpecsSection
```
Sources: [src/core/view.ts:9-98](), [openspec/specs/cli-view/spec.md]()

---

### Change Classification Logic

From the data collected by `ViewCommand#getChangesData()` [src/core/view.ts:91-150]():

| Category       | Criteria                                            | Visual Indicator / Color       |
|----------------|-----------------------------------------------------|-------------------------------|
| **Draft**      | No tasks defined (`progress.total === 0`)           | Gray `○`                      |
| **Active**     | Tasks defined, some incomplete (`completed < total`) | Yellow `◉` with progress bars |
| **Completed**  | Tasks defined and all complete (`completed === total`)| Green `✓`                     |
| **Archived**   | Changes under `archive` folder                       | Dim Gray `◦`                  |

Workflow states for active changes are displayed as dependency-ordered artifact statuses (done, ready, blocked, skipped) obtained from `formatChangeStatus()` and `loadChangeContext()` [src/core/view.ts:7](). They do not affect task progress values or classification but provide rich insights on current workflow step completion [src/core/view.ts:146-178]().

If workflows fail to load due to invalid metadata or missing schemas, warnings are printed and the dashboard still shows task progress only.

Sources: [src/core/view.ts:100-160](), [test/core/view.test.ts:34-72]()

---

### Visual Features and Formatting

- **Progress Bars:** Active changes render visual bars of filled and empty blocks proportionate to task completion.

- **Summary Metrics:** Dashboard shows counts of draft, active, completed changes, total specs, and total requirements.

- **Sorting:**
  - Active changes are sorted by ascending completion percentage (lowest first), breaking ties alphabetically.
  - Specifications are sorted descending by requirement count.

- **Color Coding:**

| Visual Element          | Color          |
|------------------------|----------------|
| Specification Items      | Cyan           |
| Active Changes           | Yellow         |
| Completed Changes        | Green          |
| Draft & Archived Changes | Gray / Dim Gray |

A footer suggests using `openspec list` for more granular views.

Sources: [src/core/view.ts:40-74](), [openspec/specs/cli-view/spec.md:95-116]()

---

### Sample Dashboard Output

```
OpenSpec Dashboard
════════════════════════════════════════════════════

Draft Changes
─────────────
  ○ feature-new-api
  ○ ui-refresh

Active Changes
──────────────
  ◉ feature-auth               ███░░░░░░░░░ 60%
    └─ [spec-driven] proposal✓ specs→ design→ tasks✓
  ◉ fix-styles                █████████░░ 90%

Completed Changes
─────────────────
  ✓ database-migration

Archived Changes
───────────────
  ◦ old-release-2024

Specifications
──────────────
  ▪ user-service                 12 requirements
  ▪ billing                     10 requirements
════════════════════════════════════════════════════

Use openspec list --changes or openspec list --specs for detailed views
```
Sources: [src/core/view.ts:18-89]()

---

### Error Handling

- If the `openspec` directory does not exist in the target path, the command prints `No openspec directory found` and exits [src/core/view.ts:13-16]().
- If `archive` directory is missing or a file, archived changes section is gracefully skipped.
- Individually malformed changes or spec entries do not break the dashboard. Appropriate warnings are output and listing continues.

Sources: [src/core/view.ts:13-15](), [src/core/view.ts:120-140]()

---

## Data Flow and Implementation Summary

```mermaid
flowchart LR
    subgraph list_flow ["List Execution Flow"]
        ListCmd["ListCommand_execute<br/>src/core/list.ts:127"]
        ReadChanges["readChangeDirectoryEntries<br/>src/core/list.ts:52"]
        TaskProgress["getTaskProgressForChange<br/>src/utils/task-progress.ts"]
        LastModified["getLastModified<br/>src/core/list.ts:66"]
        NestedChanges["findNestedChanges<br/>src/utils/nested-change.ts"]
        ParseSpecs["MarkdownParserAndDiscoverSpecFiles"]
        
        ListCmd -->|mode changes| ReadChanges
        ReadChanges --> TaskProgress
        ReadChanges --> LastModified
        ReadChanges --> NestedChanges
        ListCmd -->|mode specs| ParseSpecs
    end

    subgraph view_flow ["View Execution Flow"]
        ViewCmd["ViewCommand_execute<br/>src/core/view.ts:10"]
        ChangesData["getChangesData<br/>src/core/view.ts:91"]
        SpecsData["getSpecsData<br/>src/core/view.ts:152"]
        LoadContext["loadChangeContext<br/>src/core/artifact-graph/index.ts"]
        WorkflowStatus["formatChangeStatus<br/>src/core/artifact-graph/index.ts"]
        
        ViewCmd --> ChangesData
        ViewCmd --> SpecsData
        ChangesData --> LoadContext
        LoadContext --> WorkflowStatus
    end
```
Sources: [src/core/list.ts:126-184](), [src/core/view.ts:9-98](), [test/core/list.test.ts:1-166](), [test/core/view.test.ts:1-152]()

---

## Use Cases

| Use Case                              | Command         | Notes                                                           |
|-------------------------------------|-----------------|-----------------------------------------------------------------|
| Quickly list active changes          | `openspec list --changes` | Default list mode, text output with task progress             |
| View archived changes                | `openspec list --changes --archived` | Only archived changes, text or JSON                            |
| Combined active and archived changes| `openspec list --changes --all` | Both active and archived listed separately                     |
| Get machine-readable JSON changelist| `openspec list --changes --json` | JSON with status field, task counts, timestamps                |
| List specifications and requirement counts | `openspec list --specs` | Sorted by requirement count, text output                        |
| Visual overview of project states   | `openspec view`  | Dashboard with progress bars, workflow states, sections         |
| Inspect active change workflow states | `openspec view` | Shows schema name and artifact states (done/ready/skipped)     |

Sources: [src/core/list.ts:126-132](), [src/core/view.ts:10-89]()

---

## Summary

- `openspec list` provides granular terminal or JSON listings of changes or specs.
- `openspec view` delivers a colorful, organized dashboard designed for human understanding of the project's current status.
- Both commands share utility code for task progress parsing and discovery but cater to distinct usage modes.
- The dashboard also enhances visibility into workflow statuses for active changes without altering their classification.
- Archival browsing improvements added via flags and view support have enhanced user visibility into project history.

Sources: [src/core/list.ts:1-184](), [src/core/view.ts:1-171]()

---

## References to Source Code

- List command implementation details: [src/core/list.ts:1-184]()
- Task progress utility used by list & view: [src/utils/task-progress.ts]()
- View command implementation and dashboard rendering: [src/core/view.ts:1-98]()
- Nested changes discovery related to list: [src/utils/nested-change.ts:9-44]()
- Test coverage for list command correctness: [test/core/list.test.ts:1-166]()
- Test coverage for view dashboard behavior: [test/core/view.test.ts:1-152]()
- CLI integration and end-to-end tests validating store resolution for view: [test/cli-e2e/view-store-resolution.test.ts:1-184]()

---

# Page: show Command

# show Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/change.ts](src/commands/change.ts)
- [src/commands/show.ts](src/commands/show.ts)
- [src/commands/spec.ts](src/commands/spec.ts)
- [src/commands/validate.ts](src/commands/validate.ts)
- [src/utils/interactive.ts](src/utils/interactive.ts)
- [src/utils/item-discovery.ts](src/utils/item-discovery.ts)
- [test/core/commands/change-command.list.test.ts](test/core/commands/change-command.list.test.ts)
- [test/core/commands/change-command.show-validate.test.ts](test/core/commands/change-command.show-validate.test.ts)
- [test/core/converters/json-converter.test.ts](test/core/converters/json-converter.test.ts)
- [test/core/parsers/change-parser.test.ts](test/core/parsers/change-parser.test.ts)
- [test/core/validation.archive-preflight.test.ts](test/core/validation.archive-preflight.test.ts)
- [test/utils/interactive.test.ts](test/utils/interactive.test.ts)
- [test/utils/item-discovery.test.ts](test/utils/item-discovery.test.ts)

</details>



## Purpose and Scope

The `show` command in OpenSpec provides a unified interface for displaying the contents of specification and change proposal artifacts. It intelligently detects the artifact type—whether it is a change proposal or a specification—and displays its content accordingly. The command supports:

- Human-readable raw markdown output for direct inspection.
- Structured JSON output suitable for tooling integration.
- Filtering flags to narrow the view, such as showing only requirements or specific requirements/scenarios.
- Interactive prompts for selecting the item if no identifier is provided.
- Root-awareness to resolve artifacts in either the local project or registered stores.

This command serves as the primary means to inspect change and spec artifacts in an accessible yet scriptable way.

Sources: [src/commands/show.ts:30-58](), [src/commands/change.ts:65-166](), [src/commands/spec.ts:86-141](), [src/utils/item-discovery.ts:16-33]()

---

## Command Syntax and Options

```bash
openspec show [item-name] [options]
```

### Global Options

| Option               | Description                                                      |
|----------------------|------------------------------------------------------------------|
| `--json`             | Output the content in JSON format instead of raw markdown.      |
| `--type <change|spec>`| Explicitly specify artifact type to disambiguate.               |
| `--no-interactive`   | Disable interactive selection prompts when no item-id is given. |
| `--store <id>`        | Resolve the artifact in a registered standalone store.          |

### Change-Specific Options

| Option            | Description                                                                                     |
|-------------------|-------------------------------------------------------------------------------------------------|
| `--deltas-only`   | JSON only: Show only delta specifications, omitting proposal metadata.                         |
| `--requirements-only` | Deprecated alias for `--deltas-only` (retained for backward compatibility).              |

### Spec-Specific Options

| Option                     | Description                                                            |
|----------------------------|------------------------------------------------------------------------|
| `--requirements`           | JSON only: Show only requirements, excluding the scenario sections.   |
| `--no-scenarios`           | JSON only: Exclude scenario content inside requirements.               |
| `-r, --requirement <id>`   | JSON only: Show a single requirement by its 1-based index.            |

Sources: [src/commands/show.ts:17-27](), [src/commands/change.ts:94-166](), [src/commands/spec.ts:27-35]()

---

## Command Architecture

The `show` command functionality is organized using a delegation pattern that separates responsibility between change and specification domain handlers. The main `show` CLI command (`ShowCommand`) resolves the artifact type (change or spec) and routes processing to the appropriate subsystem class:

### Primary Classes and Modules
- **`ShowCommand`**: Defined in `src/commands/show.ts`, manages root resolution, artifact type detection (`normalizeType`), and delegation [src/commands/show.ts:29-188]().
- **`ChangeCommand`**: Defined in `src/commands/change.ts`, handles showing change proposals (`proposal.md`), JSON conversion via `JsonConverter`, and delta filtering [src/commands/change.ts:65-166]().
- **`SpecCommand`**: Defined in `src/commands/spec.ts`, handles showing specifications (`spec.md`), filtering via `filterSpec()`, and JSON formatting [src/commands/spec.ts:37-141]().

### Supporting Components
- **`MarkdownParser`**: Core parser to convert markdown files into structured objects by parsing sections, requirements, scenarios, and deltas [src/commands/spec.ts:37-42]().
- **`JsonConverter`**: Utility (found in `src/core/converters/json-converter.ts`) to convert parsed `Change` and `Spec` objects into JSON representations [test/core/converters/json-converter.test.ts:38-121]().
- **`item-discovery.ts`**: Provides item resolution logic via `getActiveChangeIds()` and `getSpecIds()` [src/utils/item-discovery.ts:16-33]().

### Diagram: Execution Flow and Delegation (Code Entity Space)

```mermaid
graph TB
    CLI["openspec show [item]"]

    subgraph Root Resolution & Detection
        RootRes["resolveRootForCommand()"]
        Detect["Type Detection: getActiveChangeIds(), getSpecIds()"]
        Ambiguity{"Is item ambiguous?"}
    end

    subgraph Show Handlers
        ShowCmd["ShowCommand.showDirect()"]
        ChangeCmd["ChangeCommand.show()"]
        SpecCmd["SpecCommand.show()"]
    end

    subgraph Parsing & Output
        CParser["JsonConverter.convertChangeToJson()"]
        MParser["MarkdownParser / filterSpec()"]
        FS["File System\n(proposal.md / spec.md)"]
    end

    CLI --> RootRes
    RootRes --> Detect
    Detect --> Ambiguity
    Ambiguity -->|Yes| Error["Error: Ambiguous item\nSuggest using --type flag"]
    Ambiguity -->|No & Change| ChangeCmd
    Ambiguity -->|No & Spec| SpecCmd

    ShowCmd --> ChangeCmd
    ShowCmd --> SpecCmd
    ChangeCmd --> CParser
    SpecCmd --> MParser
    CParser --> FS
    MParser --> FS
```

Sources: [src/commands/show.ts:30-188](), [src/commands/change.ts:65-166](), [src/commands/spec.ts:37-141](), [src/utils/item-discovery.ts:16-33]()

---

## Item Type Detection

The `show` command resolves whether the requested `item-name` corresponds to a change or specification by performing lookup operations on the file system:

- **Changes**: Checked via `getActiveChangeIds()` which reads directories under `openspec/changes/` excluding `archive` and hidden entries [src/utils/item-discovery.ts:16-27]().
- **Specifications**: Handled by locating `spec.md` files under hierarchical directories in `openspec/specs/` via `getSpecIds()` [src/utils/item-discovery.ts:29-33]().

### Diagram: Artifact Discovery and Mapping (Natural Language Space to Code Entity Space)

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NC["Change Request Name"]
        NS["Specification Request Name"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GAC["getActiveChangeIds()\n(src/utils/item-discovery.ts)"]
        GSI["getSpecIds()\n(src/utils/item-discovery.ts)"]
    end

    subgraph Filesystem["Filesystem Space"]
        CDir["openspec/changes/*"]
        SDir["openspec/specs/*/spec.md"]
    end

    NC --> GAC
    NS --> GSI

    GAC --> CDir
    GSI --> SDir
```

If the provided item name matches entries in both changes and specs, the command rejects the request and asks the user to explicitly specify the type using `--type` [src/commands/show.ts:148-178]().

Sources: [src/commands/show.ts:104-124](), [src/utils/item-discovery.ts:16-33]()

---

## Output Formats and Filtering

The `show` command supports two primary output modes: raw text (markdown) and structured JSON.

### Raw Text Mode (Default)
- Reads and outputs the raw markdown content of `proposal.md` for a change or `spec.md` for a specification [src/commands/spec.ts:80-84]().
- Provides a deterministic output ideal for direct inspection or piping.

### JSON Mode
When invoked with `--json`, the output is a structured representation parsed into typed fields:
- **Change JSON**: Includes `name`, `why`, `whatChanges`, and an array of `deltas` [src/commands/change.ts:157-166]().
- **Spec JSON**: Includes `name`, `overview`, `requirements`, and nested `scenarios` with filtering flags (`--requirements`, `--no-scenarios`, `-r/--requirement`) [src/commands/spec.ts:121-137]().

### Diagram: Output Formatting Pipeline (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        JSONFlag["User passes --json"]
        ReqFlag["User passes -r or --no-scenarios"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Converter["JsonConverter.convertSpecToJson() / convertChangeToJson()"]
        Filter["filterSpec() requirement filtering logic"]
    end

    subgraph OutputSpace["Output Space"]
        Stdout["Formatted JSON stdout"]
    end

    JSONFlag --> Converter
    ReqFlag --> Filter
    Converter --> Stdout
    Filter --> Stdout
```

Sources: [src/commands/spec.ts:53-74](), [src/commands/change.ts:157-166](), [src/core/converters/json-converter.js:1]()

---

## Interactive Mode

If no artifact ID is supplied, and the environment supports interactivity (TTY, no `--no-interactive`), the command prompts the user to select from available changes or specs:

- **Discovery**: Uses `getActiveChangeIds()` or `getSpecIds()` to list available artifacts [src/utils/item-discovery.ts:16-33]().
- **Prompting**: Uses `@inquirer/prompts` to provide an interactive selection list [src/commands/show.ts:40-49]().
- **Fallback**: In non-interactive environments, it exits non-zero and prints available IDs or usage hints [src/commands/show.ts:190-210]().

Sources: [src/commands/show.ts:39-55](), [src/utils/interactive.ts:25-31](), [src/utils/item-discovery.ts:16-33]()

---

## Security and Path Containment Checks

To avoid directory traversal attacks and invalid file access, the `show` command enforces strict path containment:

- **Changes**: The requested change name must resolve strictly within `openspec/changes/` as a direct child directory and pass `isChangeDirectoryName()` [src/commands/change.ts:47-49]() and `FileSystemUtils.assertPathWithin()` [src/commands/change.ts:158]().
- **Specifications**: Specification paths are validated via `assertSpecPath()` to ensure they reside securely within `openspec/specs/` [src/commands/spec.ts:14-25]().
- **Traversal Protection**: Traversal sequences like `..` or external symlinks pointing outside allowed roots are rejected [src/commands/change.ts:123-125](), [src/commands/spec.ts:16-22]().

Sources: [src/commands/change.ts:47-49](), [src/commands/change.ts:158](), [src/commands/spec.ts:14-25]()

---

## Summary Table: show Command Flags

| Flag / Option          | Applies To   | Description                                               |
|-----------------------|--------------|-----------------------------------------------------------|
| `--json`              | Both         | Output JSON instead of raw markdown                        |
| `--type <change|spec>` | Both         | Explicitly set the artifact type to resolve ambiguity     |
| `--no-interactive`    | Both         | Disable interactive prompts                                |
| `--deltas-only`       | Change (JSON)| Show only delta specs (deprecated alias: --requirements-only)|
| `--requirements`      | Spec (JSON)  | Show only requirements, exclude scenarios                  |
| `--no-scenarios`      | Spec (JSON)  | Exclude scenarios inside requirements                      |
| `-r, --requirement`   | Spec (JSON)  | Show a single specified requirement by 1-based index      |

Sources: [src/commands/show.ts:20-27](), [src/commands/change.ts:94-105](), [src/commands/spec.ts:27-35]()

---

# Page: validate Command

# validate Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/specs/cli-validate/spec.md](openspec/specs/cli-validate/spec.md)
- [src/commands/change.ts](src/commands/change.ts)
- [src/commands/show.ts](src/commands/show.ts)
- [src/commands/spec.ts](src/commands/spec.ts)
- [src/commands/validate.ts](src/commands/validate.ts)
- [src/utils/interactive.ts](src/utils/interactive.ts)
- [test/core/validation.archive-preflight.test.ts](test/core/validation.archive-preflight.test.ts)
- [test/utils/interactive.test.ts](test/utils/interactive.test.ts)

</details>



This page documents the `openspec validate` command — its operation modes, interactive selection, strict mode, concurrency handling, JSON output, and detailed findings reporting. The command is implemented in `src/commands/validate.ts` within the `ValidateCommand` class [src/commands/validate.ts:82-158](). It supports validating single items or bulk scopes of changes and specs, with features to aid interactive usage and automated workflows.

For internals of the validation rules and the `Validator` class, see [Validation System (8.5)]().

---

## Purpose and Scope

`openspec validate` verifies that specs and change delta specs comply with structural validation rules, generate reports enumerating errors, warnings, and info issues, and present actionable remediation steps. It supports:
- Validating a single named item (`change` or `spec`).
- Bulk validation of all changes, all specs, or both.
- Validation of archived changes' task completion via `--archived`.
- Interactive item or scope selection when no item name is provided.
- Strict mode treating warnings as errors via `--strict`.
- JSON and human-readable output formats.
- Producing a distinct "validation findings" JSON report summarizing only items with issues via `--report findings`.

Sources: [src/commands/validate.ts:27-44](), [src/commands/validate.ts:82-158](), [openspec/specs/cli-validate/spec.md:1-128]()

---

## Command Syntax and Flags

```bash
openspec validate [item-name] [options]
```

| Flag | Description |
|---|---|
| `--all` | Validate all active changes and all specs in bulk mode. [src/commands/validate.ts:30](), [src/commands/validate.ts:82-142]() |
| `--changes` | Validate all active changes. [src/commands/validate.ts:31](), [src/commands/validate.ts:137-141]() |
| `--specs` | Validate all specs. [src/commands/validate.ts:32](), [src/commands/validate.ts:137-141]() |
| `--archived` | Validate archived changes by checking task completion (`tasks.md`). [src/commands/validate.ts:33](), [src/commands/validate.ts:126-133]() |
| `--type <change\|spec>` | Force interpretation of ambiguous item name as change or spec. [src/commands/validate.ts:35](), [src/commands/validate.ts:156-157]() |
| `--strict` | Treat warnings as errors; validation fails on warnings as well as errors. [src/commands/validate.ts:37](), [src/commands/validate.ts:140]() |
| `--json` | Output machine-readable JSON validation report instead of human text. [src/commands/validate.ts:38](), [src/commands/validate.ts:113]() |
| `--concurrency <n>` | Override number of parallel validation workers in bulk mode. [src/commands/validate.ts:41](), [src/commands/validate.ts:140]() |
| `--no-interactive` | Disable interactive prompt selection if no item is given. [src/commands/validate.ts:39](), [src/utils/interactive.ts:20-23]() |
| `--report <full\|findings>` | Select output report style (full items collection vs. findings summary of items with issues). [src/commands/validate.ts:35](), [src/commands/validate.ts:85-111]() |
| `--store <id>` | Validate against a named registered standalone store root. [src/commands/validate.ts:42](), [src/core/root-selection.ts]() |

Sources: [src/commands/validate.ts:30-44](), [src/commands/validate.ts:82-142]()

---

## Operating Modes and Data Flow

The `ValidateCommand.execute()` method handles argument parsing, scope resolution via `resolveRootForCommand()`, and dispatching to specific runner methods.

Diagram: "ValidateCommand Execution Dispatch Flow"
```mermaid
flowchart TD
  CLIInvocation["CLI Invocation: openspec validate"] --> ValidateCommandExecute["ValidateCommand.execute() [src/commands/validate.ts:82-158]"]
  ValidateCommandExecute --> CheckArchived{"options.archived?"}
  CheckArchived -->|Yes| RunArchivedTaskValidation["ValidateCommand.runArchivedTaskValidation() [src/commands/validate.ts:126-133]"]
  CheckArchived -->|No| CheckBulk{"bulk flags (--all, --changes, --specs)?"}
  CheckBulk -->|Yes| RunBulkValidation["ValidateCommand.runBulkValidation() [src/commands/validate.ts:137-142]"]
  CheckBulk -->|No| CheckItemName{"itemName provided?"}
  CheckItemName -->|Yes| ValidateDirectItem["ValidateCommand.validateDirectItem() [src/commands/validate.ts:156-157]"]
  CheckItemName -->|No| CheckInteractive{"isInteractive(options)?"}
  CheckInteractive -->|Yes| RunInteractiveSelector["ValidateCommand.runInteractiveSelector() [src/commands/validate.ts:146-149]"]
  CheckInteractive -->|No| PrintNonInteractiveHint["ValidateCommand.printNonInteractiveHint() [src/commands/validate.ts:150-152]"]
```
Sources: [src/commands/validate.ts:82-158](), [src/utils/interactive.ts:25-31]()

---

## Interactive Selection

When run with no item argument and in an interactive terminal environment (`isInteractive()`), the command invokes `runInteractiveSelector()` to present choices via `@inquirer/prompts`. If a single item is requested, it lists available changes and specs.

The interactive check respects environment variables (`CI`, `OPEN_SPEC_INTERACTIVE=0`) and terminal TTY availability using `resolveNoInteractive()` and `isInteractive()` [src/utils/interactive.ts:20-31]().

Sources: [src/commands/validate.ts:146-149](), [src/utils/interactive.ts:20-31](), [test/utils/interactive.test.ts:98-140]()

---

## Strict Mode and Validation Rules

Strict mode (`--strict`) causes validation to fail if **any** warnings are present, not just errors. Without strict mode, warnings do not cause failure, allowing leniency for stylistic or advisory issues (such as RFC 2119 keyword guidance warnings for non-English requirements) [openspec/specs/cli-validate/spec.md:47-69]().

Validation logic is executed by the shared `Validator` class [src/core/validation/validator.ts](), supporting:
- `Validator.validateSpec()` for main specifications.
- `Validator.validateChangeDeltaSpecs()` for change deltas under `openspec/changes/{id}/specs/` [test/core/validation.archive-preflight.test.ts:41-43]().
- Detection of dropped scenarios in `MODIFIED` requirements against main specs [openspec/specs/cli-validate/spec.md:94-122]().
- Actionable remediation suggestions and Next steps footers in human-readable output [openspec/specs/cli-validate/spec.md:8-93]().

Sources: [src/commands/validate.ts:8-10](), [src/core/validation/validator.ts](), [openspec/specs/cli-validate/spec.md:7-122]()

---

## Concurrency and Bulk Processing

In bulk validation mode (`--all`, `--changes`, `--specs`), items are processed concurrently across worker pools. The worker pool size can be customized via `--concurrency <n>` [src/commands/validate.ts:41]().

Results are collected into a `BulkValidationResult` data structure containing item status, duration, issues, and summary statistics [src/commands/validate.ts:56-63]().

Sources: [src/commands/validate.ts:41](), [src/commands/validate.ts:56-63](), [src/commands/validate.ts:137-142]()

---

## Output Formats and Findings Report

`openspec validate` supports human-readable terminal output, structured JSON output (`--json`), and a compact findings report mode (`--report findings`) [src/commands/validate.ts:65-80]().

Diagram: "Validation Findings Pipeline Sequence"
```mermaid
sequenceDiagram
  participant User as CLI User
  participant Cmd as ValidateCommand [src/commands/validate.ts:82]
  participant Validator as Validator [src/core/validation/validator.ts:8]
  participant ReportProj as projectValidationFindings [src/commands/validate.ts:66]

  User->>Cmd: openspec validate --all --report findings --json
  Cmd->>Validator: Run validation on all items
  Validator-->>Cmd: BulkValidationResult (items, summary)
  Cmd->>ReportProj: projectValidationFindings(full, scope)
  ReportProj-->>Cmd: Filtered itemFindings & summary
  Cmd-->>User: JSON output of validation-findings report
```
Sources: [src/commands/validate.ts:65-80](), [src/commands/validate.ts:85-111](), [src/core/validation/validator.ts:8]()

---

## Task Progress Integration (`--archived` mode)

With the `--archived` flag, validation shifts focus to linting task completion (`tasks.md`) of already-archived changes rather than delta specs [src/commands/validate.ts:149-156](). It uses `getTaskProgressDetailForChange()` to check checkbox completion counts and report incomplete tasks.

Sources: [src/commands/validate.ts:23](), [src/commands/validate.ts:149-156](), [src/utils/task-progress.ts]()

---

## Key Classes, Functions, and Sequence

Diagram: "ValidateCommand and Validator Entity Architecture"
```mermaid
classDiagram
  class ValidateCommand {
    +execute(itemName: string, options: ExecuteOptions)
    -runInteractiveSelector(root, opts)
    -validateDirectItem(root, itemName, opts)
    -runBulkValidation(root, scope, opts)
    -runArchivedTaskValidation(root, opts)
  }

  class Validator {
    +validateSpec(filePath: string)
    +validateChangeDeltaSpecs(changeDir: string)
    +validateArchivedTaskChange(changeDir: string)
  }

  class FileSystemUtils {
    +assertPathWithin()
  }

  ValidateCommand --> Validator : "invokes validation routines"
  ValidateCommand --> FileSystemUtils : "checks path safety"
```
Sources: [src/commands/validate.ts:8-24](), [src/commands/validate.ts:82-158]()

---

# References

- Command implementation: [src/commands/validate.ts:1-768]()
- Interactive utilities: [src/utils/interactive.ts:1-197]()
- Interactive tests: [test/utils/interactive.test.ts:1-431]()
- Archive preflight tests: [test/core/validation.archive-preflight.test.ts:1-385]()
- CLI validate spec: [openspec/specs/cli-validate/spec.md:1-752]()

---

# Page: archive Command

# archive Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/archive.ts](src/core/archive.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)

</details>



The `openspec archive` command finalizes a proposed change by validating and applying its delta specifications to the main spec set and then moving the change directory into the `archive/` folder. The archived directory is prefixed by the current date (`YYYY-MM-DD-`) unless it already contains that prefix, ensuring chronological ordering without duplication. 

This command represents the final lifecycle gate in the OpenSpec workflow. It integrates interactive and non-interactive modes, multi-phase validation gates, task completion checking, semantic merging with strict operation ordering, capability retirement, and robust file system operations with fallback handling for cross-device moves.

**Sources:**  
[src/core/archive.ts:1-324](), [test/core/archive.test.ts:1-176]()

---

## Command Syntax

```bash
openspec archive [change-name] [--yes|-y] [--skip-specs] [--no-validate] [--json] [--store <id>]
```

| Flag           | Description                                                                                  |
|----------------|----------------------------------------------------------------------------------------------|
| `change-name`  | Optional. The name of the change to archive. If omitted, prompts an interactive selection.   |
| `-y, --yes`    | Skip all confirmation prompts, useful for CI/automation.                                    |
| `--skip-specs` | Skip spec update phase; simply move the change directory to archive.                        |
| `--no-validate`| Skip validation gates, but requires confirmation unless `--yes` is set.                     |
| `--json`       | Outputs machine-readable JSON results and diagnostics; disables interactivity.              |
| `--store`      | Target a particular registered standalone OpenSpec repository instead of the local project. |

**Sources:**  
[src/core/archive.ts:145-154]()

---

## Command Entry Point and Data Flow

The main entry point for this command is the `ArchiveCommand` class [src/core/archive.ts:1-324](). When `openspec archive` is invoked, the execution passes through root resolution and command initialization.

### Architecture-to-Code Mapping: Archive Entry Point

```mermaid
graph TD
    CLI["Commander.js CLI: openspec archive"] -->|invokes| Execute["ArchiveCommand.execute() [src/core/archive.ts]"]
    Execute -->|resolves root| Resolve["resolveOpenSpecRoot() [src/core/root-selection.ts]"]
    Resolve -->|passes root & options| Run["ArchiveCommand.run() [src/core/archive.ts]"]
```
**Sources:**  
[src/core/archive.ts:1-324]()

---

## Execution Flow Overview

The command proceeds through several sequential phases, managed by `ArchiveCommand.run()`:

1. **Change Selection:** Interactive prompt via `@inquirer/prompts` if no change name is supplied and the session is interactive.  
2. **Change Validation:** Validates `proposal.md` and change structure using `Validator.validateChange()` [src/core/validation/validator.ts:105-149]().  
3. **Task Completion Check:** Scans `tasks.md` via `getTaskProgressForChange()` to ensure tasks are complete.  
4. **Spec Delta Discovery & Validation:** Discovers spec files via `findSpecUpdates()` [src/core/specs-apply.ts:120-161]() and validates them.  
5. **Spec Reconstruction & Semantic Merging:** Rebuilds specs using `buildUpdatedSpec()` [src/core/specs-apply.ts:167-186]() and validates content via `Validator.validateSpecContent()` [src/core/validation/validator.ts:87-103]().  
6. **Archiving Operations:** Moves the change directory to `changes/archive/` with a date prefix using `FileSystemUtils.moveDirectory()`.

### Code-Level Execution Flow

```mermaid
flowchart TD
    Start["ArchiveCommand.run()"] --> ListChanges["listActiveChangeNames()"]
    ListChanges --> SelectChange["confirmPrompt() [src/utils/interactive.ts]"]
    SelectChange --> ValidateChange["Validator.validateChange() [src/core/validation/validator.ts]"]
    ValidateChange --> CheckTasks["getTaskProgressForChange() [src/utils/task-progress.ts]"]
    CheckTaskChoice{"--skip-specs?"}
    CheckTasks --> CheckTaskChoice
    CheckTaskChoice -->|Yes| PrepareArchive["Generate archive directory path"]
    CheckTaskChoice -->|No| FindUpdates["findSpecUpdates() [src/core/specs-apply.ts]"]
    FindUpdates --> HasUpdates{"Are updates found?"}
    HasUpdates -->|No| PrepareArchive
    HasUpdates -->|Yes| BuildSpec["buildUpdatedSpec() [src/core/specs-apply.ts]"]
    BuildSpec --> DecideOutcome["decideSpecOutcome() [src/core/archive.ts]"]
    DecideOutcome --> ApplyChanges["writeUpdatedSpec() or retireSpec() [src/core/specs-apply.ts]"]
    ApplyChanges --> PrepareArchive
    PrepareArchive --> MoveDir["FileSystemUtils.moveDirectory()"]
    MoveDir --> Complete["Release locks and output summary"]
```
**Sources:**  
[src/core/archive.ts:1-324](), [src/core/specs-apply.ts:120-186](), [src/core/validation/validator.ts:87-149]()

---

## Validation Gates

The archive command enforces strict validation gates to prevent main spec corruption:

### 1. Proposal Validation
`Validator.validateChange()` [src/core/validation/validator.ts:105-149]() inspects `proposal.md` for schema compliance, ensuring required sections exist and metadata keys are recognized.

### 2. Delta Specs Validation (Blocking)
`Validator.validateChangeDeltaSpecs()` [src/core/validation/validator.ts:168-176]() validates delta files under `changes/[change]/specs/`. It checks operation syntax (ADDED, MODIFIED, REMOVED, RENAMED) and prevents conflicting modifications.

### 3. Rebuilt Spec Validation & Capability Retirement
`buildUpdatedSpec()` [src/core/specs-apply.ts:167-186]() computes the merged spec. `Validator.validateSpecContent()` [src/core/validation/validator.ts:87-103]() validates the resulting string. If all requirements are removed, `isRetirableSpec()` checks if capability retirement (`retire_capabilities: true` in `.openspec.yaml`) applies.

**Sources:**  
[src/core/archive.ts:61-132](), [src/core/validation/validator.ts:87-176](), [src/core/specs-apply.ts:167-186]()

---

## Task Completion Checks

Before finalizing the archive, task progress is evaluated via `getTaskProgressForChange()`:
- If incomplete tasks (`- [ ]`) are detected, the user is prompted via `confirmPrompt()` [src/utils/interactive.ts]() unless `--yes` or `--json` is specified.
- Under non-interactive or JSON execution without `--yes`, incomplete tasks block archival with an error.

**Sources:**  
[src/core/archive.ts:271-285](), [test/core/archive.test.ts:107-130]()

---

## Semantic Merging and Retirement

Delta operations are applied in a strict, deterministic sequence to avoid intermediate corruption:
1. **RENAMED**: Applied first to resolve requirement name transitions.
2. **REMOVED**: Deleted next.
3. **MODIFIED**: Existing requirements updated.
4. **ADDED**: New requirements appended.

When all requirements of a capability are removed and `retire_capabilities: true` is set in `.openspec.yaml`, `retireSpec()` deletes the capability's `spec.md` rather than writing an empty file.

**Sources:**  
[src/core/specs-apply.ts:1-186](), [src/core/archive.ts:72-132]()

---

## Archiving and File Operations

### Date-Prefixed Archiving
Archived folders are prefixed with `YYYY-MM-DD-` using `formatLocalDate()`. If the change directory already starts with this pattern (`ARCHIVE_DATE_PREFIX_PATTERN`), the prefix is preserved without duplication.

### Cross-Device Move with Fallback
`FileSystemUtils.moveDirectory()` attempts an atomic `fs.rename()`. If an `EXDEV` cross-device link error occurs, it falls back to a recursive copy followed by source deletion.

**Sources:**  
[src/core/archive.ts:53-57](), [src/core/archive.ts:303-324]()

---

## JSON Mode and Diagnostics

When invoked with `--json`, `ArchiveCommand` suppresses interactive prompts and emits structured JSON containing:
- `archivedAs`: Final destination path of the archive.
- `totals`: Counts of added, modified, removed, and renamed requirements.
- `warnings`: Sanitized string warnings for any ignored metadata or non-blocking diagnostics.

**Sources:**  
[src/core/archive.ts:132-175](), [test/core/archive.test.ts:132-173]()

---

# Page: schema Command

# schema Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/.openspec.yaml](openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/.openspec.yaml)
- [openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/design.md](openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/design.md)
- [openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/proposal.md](openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/proposal.md)
- [openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/specs/schema-init-command/spec.md](openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/specs/schema-init-command/spec.md)
- [openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/tasks.md](openspec/changes/archive/2026-07-28-fix-schema-init-force-validation-order/tasks.md)
- [openspec/specs/schema-init-command/spec.md](openspec/specs/schema-init-command/spec.md)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/commands/workflow/new-change.ts](src/commands/workflow/new-change.ts)
- [src/commands/workflow/templates.ts](src/commands/workflow/templates.ts)
- [src/core/artifact-graph/index.ts](src/core/artifact-graph/index.ts)
- [src/core/artifact-graph/resolver.ts](src/core/artifact-graph/resolver.ts)
- [src/core/artifact-graph/types.ts](src/core/artifact-graph/types.ts)
- [src/core/completions/completion-provider.ts](src/core/completions/completion-provider.ts)
- [test/cli-e2e/startup-modules.test.ts](test/cli-e2e/startup-modules.test.ts)
- [test/commands/schema-fork-fidelity.test.ts](test/commands/schema-fork-fidelity.test.ts)
- [test/commands/schema.test.ts](test/commands/schema.test.ts)
- [test/core/artifact-graph/resolver.test.ts](test/core/artifact-graph/resolver.test.ts)
- [test/core/cli-is-json-run.test.ts](test/core/cli-is-json-run.test.ts)
- [test/core/completions/generators/zsh-generator.test.ts](test/core/completions/generators/zsh-generator.test.ts)

</details>



## Purpose and Scope

The `schema` command manages workflow schemas within the OpenSpec system [src/commands/schema.ts:1-245](). Schemas define custom workflows by specifying artifact types, dependencies, templates, and apply-phase tracking configuration [src/core/artifact-graph/types.ts:39-46](). The CLI supports full lifecycle operations on schemas including initialization (`init`), copying existing schemas for customization (`fork`), structural validation (`validate`), discovery (`which`, `list`, `show`), and exporting schema YAML definitions [src/commands/schema.ts:290-922]().

Schemas influence the behavior of OpenSpec commands by driving artifact graph resolution, template generation, and workflow orchestration. For more detailed conceptual and architectural context, see the pages on [Schema Resolution](#7.3), [Schema-Driven Workflows](#4.6), and [Artifact Graph System](#4.8).

**Note:** The schema commands are currently experimental and may evolve in future OpenSpec releases.

Sources: [src/commands/schema.ts:1-245](), [src/core/artifact-graph/types.ts:39-46]()

---

## Experimental Status

Every execution of the `schema` command triggers a `preAction` hook that emits an experimental warning [src/commands/schema.ts:296-298]():

```typescript
schemaCmd.hook('preAction', () => {
  console.error('Note: Schema commands are experimental and may change.');
});
```

This informs users that the command interfaces and behaviors are not yet stable and might change.

Sources: [src/commands/schema.ts:296-298]()

---

## Command Structure

### Subcommand Overview

The `schema` command delegates execution to core resolution and validation modules in `src/commands/schema.ts` and `src/core/artifact-graph/resolver.ts`.

Title: Subcommand Architecture and Code Entity Mapping

```mermaid
graph TB
    schemaCmd["openspec schema (cli/commands/schema.ts)"]
    
    subgraph Inspection["Inspection Subsystems"]
    which["schema which [name]<br/>getSchemaResolution()"]
    validate["schema validate [name]<br/>validateSchema()"]
    list["schema list<br/>listSchemas()"]
    show["schema show [name]<br/>getSchemaResolution()"]
    export["schema export [name]<br/>parseSchema()"]
    end
    
    subgraph Creation["Creation Subsystems"]
    init["schema init &lt;name&gt;<br/>parseSchema() / createChange()"]
    fork["schema fork &lt;source&gt; [name]<br/>FileSystemUtils"]
    end
    
    schemaCmd --> which
    schemaCmd --> validate
    schemaCmd --> init
    schemaCmd --> fork
    schemaCmd --> list
    schemaCmd --> show
    schemaCmd --> export
    
    which -->|"--all"| listAll["getAllSchemasWithResolution()"]
    which -->|"[name]"| showOne["getSchemaResolution()"]
    
    validate -->|"no name"| validateAll["validateSchema() on all"]
    validate -->|"[name]"| validateOne["validateSchema() single"]
    
    init -->|"interactive"| prompt["searchableMultiSelect()"]
    init -->|"flags"| nonInteractive["Parse SchemaYaml"]
    
    fork -->|"--force"| overwrite["FileSystemUtils.assertPathWithin()"]
```

Sources: [src/commands/schema.ts:1-245](), [src/core/artifact-graph/resolver.ts:1-196]()

---

## schema which

The `schema which` subcommand reveals where a named schema resolves from within the three-tier schema location hierarchy:

- **Project-local**: `openspec/schemas/<name>/` [src/core/artifact-graph/resolver.ts:57-59]()
- **User override**: `~/.local/share/openspec/schemas/<name>/` [src/core/artifact-graph/resolver.ts:48-50]()
- **Package built-in**: The installed OpenSpec package schemas directory [src/core/artifact-graph/resolver.ts:38-43]()

It also reports shadowing if multiple definitions exist for the same schema name, with project-local taking priority.

### Usage

```bash
openspec schema which [name]           # Show resolution for a specific schema
openspec schema which --all            # List all schemas with resolution info
openspec schema which [name] --json    # JSON output
```

### Resolution Mechanism

The command invokes `checkAllLocations(name, projectRoot)` which inspects each possible schema directory, checking if `schema.yaml` exists, producing [src/commands/schema.ts:59-93]():

- `source`: one of `'project'`, `'user'`, or `'package'` [src/commands/schema.ts:26-35]()
- `path`: absolute path to the schema directory [src/commands/schema.ts:26-35]()
- `exists`: boolean [src/commands/schema.ts:26-35]()

These are filtered and sorted by priority: project-local first, then user, then package. The first existing is active; others are shadowed [src/commands/schema.ts:103-121]().

Title: Schema Location Resolution and Shadowing

```mermaid
graph LR
    check["checkAllLocations(name, projectRoot)"]
    
    check --> project["Project<br/>getProjectSchemasDir()"]
    check --> user["User<br/>getUserSchemasDir()"]
    check --> package["Package<br/>getPackageSchemasDir()"]
    
    project --> exists1{exists?}
    user --> exists2{exists?}
    package --> exists3{exists?}
    
    exists1 --> locations["SchemaLocation[]"]
    exists2 --> locations
    exists3 --> locations
    
    locations --> resolution["getSchemaResolution()<br/>First = active<br/>Rest = shadowed"]
```

Sources: [src/commands/schema.ts:52-121](), [src/core/artifact-graph/resolver.ts:38-60]()

---

## schema validate

The `validate` subcommand performs comprehensive validation on schema files and their templates [src/commands/schema.ts:145-244](). It checks:

- Existence of `schema.yaml` [src/commands/schema.ts:156-163]()
- Valid YAML syntax and Zod-based schema structure conformity [src/commands/schema.ts:185-203]()
- Template files existence within `templates/` directory and path trust boundaries [src/commands/schema.ts:209-231]()
- Integrity of artifact dependency graphs (no cycles, unknown references) [src/commands/schema.ts:233-237]()
- Warnings for `apply.tracks` referencing non-existent task checkboxes [src/commands/schema.ts:239-244]()

### Usage

```bash
openspec schema validate [name]         # Validate a specific schema
openspec schema validate                # Validate all project schemas
openspec schema validate --verbose      # Include detailed steps
openspec schema validate --json         # JSON formatted output
```

### Validation Flow

Title: Schema Validation Pipeline

```mermaid
graph TB
    start["validateSchema(schemaDir, verbose)"]
    
    start --> check1["Check schema.yaml exists"]
    check1 -->|missing| error1["Error: schema.yaml not found"]
    check1 -->|exists| read["Read and parse YAML"]
    
    read --> parse["parseSchema(content)"]
    parse -->|SchemaValidationError| error2["Error: Invalid structure"]
    parse -->|success| schema["SchemaYaml object"]
    
    schema --> templates["Check template files"]
    
    templates --> loop["For each artifact"]
    loop --> tryTemplates["Try templates/<template>"]
    tryTemplates -->|not found| error3["Error: Template not found"]
    
    tryTemplates -->|found| next
    
    next --> more{more artifacts?}
    more -->|yes| loop
    more -->|no| deps["Dependency validation<br/>(via parseSchema)"]
    
    deps --> result["Return ValidationIssue[]"]
```

Sources: [src/commands/schema.ts:145-244]()

---

## schema fork

The `fork` subcommand copies an existing schema to a new name under the project-local schemas directory, enabling customization without affecting the original [src/commands/schema.ts:548-662]().

### Usage

```bash
openspec schema fork <source>                    # Fork to <source>-custom by default
openspec schema fork <source> <destination>      # Fork to specified destination name
openspec schema fork <source> --force            # Overwrite existing destination
openspec schema fork <source> --json             # Output as JSON format
```

### Process Overview

Title: Fork Execution Flow

```mermaid
graph TB
    start["schema fork <source> [name]"]
    
    start --> validate["Validate destination schema name"]
    validate -->|invalid| error1["Error: Invalid schema name<br/>Must be kebab-case"]
    validate -->|valid| findSource["Locate source schema directory"]
    
    findSource -->|not found| error2["Error: Source schema not found"]
    findSource -->|found| checkDest["Check if destination schema exists"]
    
    checkDest -->|exists & !force| error3["Error: Destination exists<br/>Use --force to overwrite"]
    checkDest -->|exists & force| remove["Remove destination directory"]
    checkDest -->|!exists| copy
    
    remove --> copy["Copy schema files recursively"]
    
    copy --> updateName["Modify top-level name field in schema.yaml"]
    
    updateName --> success["Report success with paths"]
```

Sources: [src/commands/schema.ts:548-662]()

---

## schema init

Creates a new empty schema skeleton under `openspec/schemas/<name>/` with a `schema.yaml` and default templates [openspec/specs/schema-init-command/spec.md:7](). The command supports both interactive and non-interactive modes, forcing overwrites, and optionally setting the schema as project default [openspec/specs/schema-init-command/spec.md:29-66]().

### Usage

```bash
# Interactive mode (TTY)
openspec schema init <name>

# Non-interactive mode with flags
openspec schema init <name> --description "My workflow" \
  --artifacts proposal,specs,tasks \
  --default

# Force replace existing schema
openspec schema init <name> --force
```

### Options

| Flag              | Description                         |
|-------------------|-----------------------------------|
| `--json`          | JSON output format [openspec/specs/schema-init-command/spec.md:82] |
| `--description`   | Schema description (non-interactive) [openspec/specs/schema-init-command/spec.md:43] |
| `--artifacts`     | Comma-separated artifact IDs [openspec/specs/schema-init-command/spec.md:43] |
| `--default`       | Set as project default [openspec/specs/schema-init-command/spec.md:58] |
| `--no-default`    | Disable default prompt in interactive mode [openspec/specs/schema-init-command/spec.md:64] |
| `--force`         | Overwrite existing schema [openspec/specs/schema-init-command/spec.md:25] |

Sources: [src/commands/schema.ts:664-887](), [openspec/specs/schema-init-command/spec.md:6-112]()

### Validation-First Forced Replacement

When `--force` is used, the command first validates all inputs including artifact IDs before deleting any existing schema directory [openspec/specs/schema-init-command/spec.md:94-95](). If validation fails (e.g., unknown artifact IDs), the operation aborts without changing existing files, ensuring no data loss occurs from recoverable input errors [openspec/specs/schema-init-command/spec.md:94-95]().

Sources: [openspec/specs/schema-init-command/spec.md:77-95]()

### Interactive vs Non-Interactive Modes

Title: Interactive vs Non-Interactive Execution

```mermaid
graph TB
    init["schema init <name>"]
    
    init --> checkMode{Mode detection}
    
    checkMode -->|"Flags present"| nonInteractive["Non-interactive mode"]
    checkMode -->|"TTY and no flags"| interactive["Interactive mode"]
    
    interactive --> inputDesc["Prompt description"]
    interactive --> checkboxArt["searchableMultiSelect()"]
    checkboxArt --> confirmDefault["Prompt for default"]
    
    nonInteractive --> useFlags["Use flag values or defaults"]
    
    confirmDefault --> create
    useFlags --> create
    
    create["Create schema directory"]
    create --> buildArtifacts["Construct artifacts with dependencies"]
    buildArtifacts --> writeSchema["Write schema.yaml"]
    writeSchema --> writeTemplates["Write template files in templates/"]
    writeTemplates --> updateConfig{--default?}
    updateConfig -->|yes| setDefault["Update openspec/config.yaml"]
    updateConfig -->|no| done
    setDefault --> done["Report success"]
```

Sources: [src/commands/schema.ts:664-887](), [src/prompts/searchable-multi-select.ts:35-218]()

---

## Schema Resolution Logic

Schema resolution is centralized in core functions exposed by the artifact-graph module:

Title: Resolution Data Flow

```mermaid
graph TD
    CLI["openspec schema which [name]"] --> Resolv["getSchemaResolution(name, projectRoot)"]
    Resolv --> Check["checkAllLocations(name, projectRoot)"]
    Check --> Dir1["getProjectSchemasDir()"]
    Check --> Dir2["getUserSchemasDir()"]
    Check --> Dir3["getPackageSchemasDir()"]
    
    Check --> Filter["filter(exists)"]
    Filter --> Priority["[0] = Active Source"]
    Priority --> Shadow["[1..n] = Shadowed Sources"]
```

Sources: [src/commands/schema.ts:52-121](), [src/core/artifact-graph/resolver.ts:1-196]()

---

## Error Handling

All schema subcommands use consistent error handling patterns:

- Validation or usage errors set `process.exitCode = 1` and emit descriptive error messages.
- Commands with `--json` flag output JSON objects with error details instead of console logs [openspec/specs/schema-init-command/spec.md:81-92]().
- `ora` spinners report failures using `spinner.fail()` before errors.
- Forced operations (`init --force`, `fork --force`) strictly validate inputs before destructive file system writes for data safety [openspec/specs/schema-init-command/spec.md:94-95]().

Sources: [src/commands/schema.ts:375-506](), [openspec/specs/schema-init-command/spec.md:77-87]()

---

# Summary

The `schema` command provides advanced control over workflow schema management for OpenSpec:

| Subcommand | Purpose |
|------------|----------|
| `init`       | Create new project-local workflow schema skeleton with optional interactive prompts and safe forced overwrite [openspec/specs/schema-init-command/spec.md:6-112] |
| `fork`       | Copy an existing schema from any source, preserving YAML fidelity, renaming, and optionally overwriting [test/commands/schema-fork-fidelity.test.ts:93-98] |
| `validate`   | Perform comprehensive structural and template file validation on schemas [src/commands/schema.ts:145-244] |
| `which`      | Show schema location resolution and shadowing among project, user, and package tiers [src/commands/schema.ts:52-121] |
| `list`       | Alias for `which --all`, lists all available schemas [src/commands/schema.ts:127-141] |
| `show`       | Alias for `which [name]` [src/commands/schema.ts:98-121] |
| `export`     | Output schema YAML content for consumption or backup [src/commands/schema.ts:290-330] |

Sources: [src/commands/schema.ts:1-245](), [src/core/artifact-graph/resolver.ts:1-196]()

---

# Page: config and feedback Commands

# config and feedback Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/specs/cli-feedback/spec.md](openspec/specs/cli-feedback/spec.md)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/feedback.ts](src/commands/feedback.ts)
- [src/core/config-schema.ts](src/core/config-schema.ts)
- [src/core/profiles.ts](src/core/profiles.ts)
- [src/core/templates/workflows/feedback.ts](src/core/templates/workflows/feedback.ts)
- [test/commands/config-edit.test.ts](test/commands/config-edit.test.ts)
- [test/commands/config-profile.test.ts](test/commands/config-profile.test.ts)
- [test/commands/config.test.ts](test/commands/config.test.ts)
- [test/commands/feedback.test.ts](test/commands/feedback.test.ts)
- [test/core/config-schema.test.ts](test/core/config-schema.test.ts)
- [test/core/profiles.test.ts](test/core/profiles.test.ts)

</details>



## Purpose and Scope

This page documents the `openspec config` and `openspec feedback` commands, which provide global configuration management and user feedback submission functionalities. The `config` command manages user preferences stored persistently in a platform-appropriate JSON file, supporting profile and delivery mode settings, as well as workflow customization. The `feedback` command facilitates submitting GitHub issues to the OpenSpec repository, leveraging the GitHub CLI (`gh`) safely when available, or falling back to a manual submission URL when automation is not possible.

For project-level configuration (`openspec/config.yaml`), see [4.1. Directory Structure](). For schema management, see [6.7. schema Command]().

Sources: [src/commands/config.ts:1-201](), [src/commands/feedback.ts:1-132](), [src/core/global-config.ts:1-128]()

---

## Global Configuration System

### Configuration Location and Structure

OpenSpec persists global user preferences in a JSON configuration file. The exact location is determined by the platform and can be overridden by the environment variable `XDG_CONFIG_HOME`. The function `getGlobalConfigPath()` in `src/core/global-config.ts` resolves this path accurately for each operating system environment.

| Platform | Default Path |
|----------|-------------|
| Linux/macOS | `~/.config/openspec/config.json` |
| Windows | `%APPDATA%\openspec\config.json` |
| Env Override | `$XDG_CONFIG_HOME/openspec/config.json` |

The global config schema is defined using Zod via `GlobalConfigSchema` in `src/core/config-schema.ts`. It includes fields such as `featureFlags`, `profile`, `delivery`, `workflows`, `defaultStore`, and `telemetry`. The schema employs `.passthrough()` to preserve unknown fields for forward compatibility [src/core/config-schema.ts:7-43]().

Sources: [src/core/global-config.ts:1-128](), [src/core/config-schema.ts:1-43]()

---

## Configuration Architecture

The `openspec config` command serves as the user interface for viewing and mutating the global configuration. It translates CLI operations into nested object access, applying validation, coercion, and persistence. It integrates with the profile system to manage workflow sets and delivery modes.

```mermaid
---
title: "Global Configuration Architecture and Subcommands"
---
graph TB
    subgraph "CLI_Layer"
        ConfigCmd["registerConfigCommand"]
        FeedbackCmd["FeedbackCommand"]
    end
    
    subgraph "Config_Subcommands"
        PathCmd["config_path"]
        ListCmd["config_list"]
        GetCmd["config_get"]
        SetCmd["config_set"]
        UnsetCmd["config_unset"]
        ResetCmd["config_reset"]
        EditCmd["config_edit"]
        ProfileCmd["config_profile"]
    end
    
    subgraph "Core_Config_Layer"
        GlobalConfig["getGlobalConfig"]
        ConfigPath["getGlobalConfigPath"]
        Schema["validateConfig"]
        NestedOps["getNestedValue_setNestedValue"]
    end
    
    subgraph "Profile_System"
        ProfileResolver["getProfileWorkflows"]
        CoreWorkflows["CORE_WORKFLOWS"]
    end
    
    ConfigCmd --> PathCmd
    ConfigCmd --> ListCmd
    ConfigCmd --> GetCmd
    ConfigCmd --> SetCmd
    ConfigCmd --> UnsetCmd
    ConfigCmd --> ResetCmd
    ConfigCmd --> EditCmd
    ConfigCmd --> ProfileCmd
    
    PathCmd --> ConfigPath
    ListCmd --> GlobalConfig
    GetCmd --> NestedOps
    SetCmd --> NestedOps
    SetCmd --> Schema
    UnsetCmd --> NestedOps
    ResetCmd --> GlobalConfig
    EditCmd --> ConfigPath
    ProfileCmd --> GlobalConfig
    ProfileCmd --> ProfileResolver
    ProfileResolver --> CoreWorkflows
    GlobalConfig --> ConfigPath
```

Sources: [src/commands/config.ts:1-201](), [src/core/global-config.ts:1-128](), [src/core/config-schema.ts:135-221](), [src/core/profiles.ts:1-64]()

---

## config Command Reference

### config path
Prints the absolute path to the global config file by invoking `getGlobalConfigPath()` [src/core/global-config.ts:1-128]().

### config list
Lists all current global config values, showing merged defaults and user overrides via `getGlobalConfig()` [src/core/global-config.ts:1-128](). Supports a `--json` flag for JSON output formatting.

### config get
Retrieves a specific configuration value by a dot-separated key path using `getNestedValue()` [src/core/config-schema.ts:135-157]().

### config set
Sets a configuration key to a given value, coercing input strings into proper types via `coerceValue()` [src/core/config-schema.ts:231-291](). Validates the key path via `validateConfigKeyPath()` and persists changes using `saveGlobalConfig()`.

### config unset
Removes an override for a configuration key using `deleteNestedValue()` [src/core/config-schema.ts:196-221]().

### config reset
Resets the entire global configuration to factory defaults (`DEFAULT_CONFIG`), protected by confirmation flags.

### config edit
Opens the global config file in the user's preferred editor (`EDITOR` or `VISUAL`). Relies on `splitEditorCommand()` and `spawnEditor()` to parse multi-word editor specifications safely and spawn the process without shell involvement [src/commands/config.ts:52-134]().

Sources: [src/commands/config.ts:1-201](), [src/core/config-schema.ts:135-291](), [src/core/global-config.ts:1-128]()

---

## config profile - Interactive Picker

This subcommand provides an interactive flow for users to select their global profile and delivery mode.

- **Profiles:** `core` (default stable set) and `custom` (arbitrary workflow selection).
- **Delivery Modes:** `both`, `skills`, `commands`.

The command uses `getProfileWorkflows()` from `src/core/profiles.ts` to determine active workflows and `deriveProfileFromWorkflowSelection()` to categorize custom selections [src/commands/config.ts:1-201](), [src/core/profiles.ts:38-64]().

```mermaid
---
title: "Profile Selection and State Flow"
---
graph TB
    CurrentState["resolveCurrentProfileState"] --> UserInput["promptUserForWorkflows"]
    UserInput --> ProfileDerivation["deriveProfileFromWorkflowSelection"]
    ProfileDerivation --> Diff["diffProfileState"]
    Diff --> Save["saveGlobalConfig"]
```

Sources: [src/commands/config.ts:1-201](), [src/core/profiles.ts:38-64]()

---

## feedback Command

The `openspec feedback` command enables users to submit feedback as GitHub issues directly to the OpenSpec repository.

### Implementation Details

- **GitHub CLI Detection:** `isGhInstalled()` checks for `which` (Unix/macOS) or `where` (Windows) using `execFileSync` without a shell [src/commands/feedback.ts:13-25]().
- **Authentication Check:** `isGhAuthenticated()` runs `gh auth status` via `execFileSync` [src/commands/feedback.ts:30-37]().
- **Formatting:** `formatTitle()` normalizes whitespace and truncates titles to 72 graphemes [src/commands/feedback.ts:83-111](). `formatBody()` constructs the issue markdown including metadata from `generateMetadata()` [src/commands/feedback.ts:68-132]().
- **Submission:** `submitViaGhCli()` invokes `gh issue create` using `execFileSync` [src/commands/feedback.ts:205-224]().
- **Fallback:** If `gh` is missing or unauthenticated, it displays formatted feedback text and a pre-filled browser URL generated by `generateManualSubmissionUrl()` [src/commands/feedback.ts:141-163]().

```mermaid
---
title: "Feedback Subsystem Execution Flow"
---
graph TD
    Execute["FeedbackCommand.execute"] --> IsGhInstalled["isGhInstalled"]
    IsGhInstalled -->|"true"| IsAuth["isGhAuthenticated"]
    IsGhInstalled -->|"false"| Fallback["displayFormattedFeedback"]
    IsAuth -->|"true"| Submit["submitViaGhCli"]
    IsAuth -->|"false"| Fallback
    Submit --> ExecFileSync["execFileSync"]
    Submit --> CatchError["reportGhFailure"]
    CatchError --> Fallback
```

Sources: [src/commands/feedback.ts:1-230](), [test/commands/feedback.test.ts:1-190](), [openspec/specs/cli-feedback/spec.md:1-54]()

---

## Summary

The `openspec config` commands enable comprehensive global configuration management with schema validation, nested key manipulation, editor integration, and interactive profile customization. The `openspec feedback` command facilitates safe, automated user feedback submission via GitHub issues, respecting security constraints and ensuring a fallback path for manual issue creation.

Sources: [src/commands/config.ts:1-201](), [src/commands/feedback.ts:1-230]()

---

# Page: completion Command

# completion Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/specs/cli-completion/spec.md](openspec/specs/cli-completion/spec.md)
- [src/commands/completion.ts](src/commands/completion.ts)
- [src/core/completions/generators/bash-generator.ts](src/core/completions/generators/bash-generator.ts)
- [src/core/completions/generators/fish-generator.ts](src/core/completions/generators/fish-generator.ts)
- [src/core/completions/generators/powershell-generator.ts](src/core/completions/generators/powershell-generator.ts)
- [src/core/completions/generators/zsh-generator.ts](src/core/completions/generators/zsh-generator.ts)
- [src/core/completions/installers/zsh-installer.ts](src/core/completions/installers/zsh-installer.ts)
- [src/core/completions/templates/bash-templates.ts](src/core/completions/templates/bash-templates.ts)
- [src/core/completions/templates/fish-templates.ts](src/core/completions/templates/fish-templates.ts)
- [src/core/completions/templates/powershell-templates.ts](src/core/completions/templates/powershell-templates.ts)
- [src/core/completions/templates/zsh-templates.ts](src/core/completions/templates/zsh-templates.ts)
- [src/core/completions/types.ts](src/core/completions/types.ts)
- [src/utils/shell-detection.ts](src/utils/shell-detection.ts)
- [test/commands/completion.test.ts](test/commands/completion.test.ts)
- [test/core/completions/generators/bash-generator.test.ts](test/core/completions/generators/bash-generator.test.ts)
- [test/core/completions/generators/fish-generator.test.ts](test/core/completions/generators/fish-generator.test.ts)
- [test/core/completions/generators/powershell-generator.test.ts](test/core/completions/generators/powershell-generator.test.ts)
- [test/core/completions/installers/zsh-installer.round-trip.test.ts](test/core/completions/installers/zsh-installer.round-trip.test.ts)
- [test/core/completions/installers/zsh-installer.test.ts](test/core/completions/installers/zsh-installer.test.ts)
- [test/utils/shell-detection.test.ts](test/utils/shell-detection.test.ts)

</details>



The `completion` command manages shell completion scripts for the OpenSpec CLI, providing context-aware tab-completion for commands, subcommands, flags, and dynamic project artifacts across Bash, Zsh, Fish, and PowerShell environments [src/commands/completion.ts:29-34](). It relies on metadata defined in `COMMAND_REGISTRY` and robust shell detection utilities to generate shell-native completion logic [src/commands/completion.ts:3](), [src/utils/shell-detection.ts:115-159]().

---

## Command Structure and Execution Flow

The completion subsystem is exposed via `CompletionCommand` in `src/commands/completion.ts`, which registers three primary subcommands: `generate`, `install`, and `uninstall` [src/commands/completion.ts:29-34](). Shell resolution is handled centrally through `resolveShellOrExit`, which auto-detects the interactive shell using parent process inspection and environment variables [src/commands/completion.ts:42-74](), [src/utils/shell-detection.ts:43-159]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    User["User requests completion management"]
    Generate["Generate completion script"]
    Install["Install script to shell configuration"]
    Uninstall["Uninstall script and clean shell config"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CompletionCmd["CompletionCommand<br/>(src/commands/completion.ts)"]
    ShellDetect["detectShell<br/>(src/utils/shell-detection.ts)"]
    BashGen["BashGenerator<br/>(src/core/completions/generators/bash-generator.ts)"]
    ZshGen["ZshGenerator<br/>(src/core/completions/generators/zsh-generator.ts)"]
    FishGen["FishGenerator<br/>(src/core/completions/generators/fish-generator.ts)"]
    PSGen["PowerShellGenerator<br/>(src/core/completions/generators/powershell-generator.ts)"]
    BashInst["BashInstaller<br/>(src/core/completions/installers/bash-installer.ts)"]
    ZshInst["ZshInstaller<br/>(src/core/completions/installers/zsh-installer.ts)"]
    PSInst["PowerShellInstaller<br/>(src/core/completions/installers/powershell-installer.ts)"]
    FishInst["FishInstaller<br/>(src/core/completions/installers/fish-installer.ts)"]
    end

    User --> CompletionCmd
    CompletionCmd --> ShellDetect
    CompletionCmd --> Generate
    CompletionCmd --> Install
    CompletionCmd --> Uninstall

    Generate --> BashGen
    Generate --> ZshGen
    Generate --> FishGen
    Generate --> PSGen

    Install --> BashInst
    Install --> ZshInst
    Install --> PSInst
    Install --> FishInst
    Uninstall --> BashInst
    Uninstall --> ZshInst
    Uninstall --> PSInst
    Uninstall --> FishInst
```

Sources: [src/commands/completion.ts:29-110](), [src/utils/shell-detection.ts:43-159](), [src/core/completions/generators/bash-generator.ts:13-58](), [src/core/completions/generators/zsh-generator.ts](), [src/core/completions/generators/fish-generator.ts](), [src/core/completions/generators/powershell-generator.ts:13-79]()

---

## Command Registry Metadata System

OpenSpec's CLI commands and flags are modeled declaratively using `CommandDefinition` and `FlagDefinition` structures [src/core/completions/types.ts:6-111](). This metadata registry acts as the single source of truth for all completion generators.

### Metadata Properties:
- `name`: String identifier of the command or subcommand (e.g., `"init"`, `"validate"`, `"archive"`) [src/core/completions/types.ts:69-74]().
- `description`: Human-readable description rendered alongside tab-completions [src/core/completions/types.ts:76-79]().
- `flags`: Array of `FlagDefinition` structures containing `name`, optional shorthand `short`, `description`, `takesValue`, and enumerable `values` [src/core/completions/types.ts:6-36]().
- `positionals`: Ordered positional argument definitions containing `positionalType` hints (such as `change-id`, `spec-id`, `schema-name`, `shell`, `path`) for dynamic expansion [src/core/completions/types.ts:38-64]().
- `subcommands`: Nested `CommandDefinition` arrays representing hierarchical CLI structures [src/core/completions/types.ts:85-89]().

Sources: [src/core/completions/types.ts:6-129]()

---

## Supported Shells and Implementation Mapping

The completion command delegates script generation and installation to specialized modules based on the target shell environment:

| Shell | ID | Generator Class | Installer Class |
| :--- | :--- | :--- | :--- |
| **Bash** | `bash` | `BashGenerator` [src/core/completions/generators/bash-generator.ts:13-81]() | `BashInstaller` [src/core/completions/installers/bash-installer.ts]() |
| **Zsh** | `zsh` | `ZshGenerator` [src/core/completions/generators/zsh-generator.ts]() | `ZshInstaller` [src/core/completions/installers/zsh-installer.ts:31-213]() |
| **Fish** | `fish` | `FishGenerator` [src/core/completions/generators/fish-generator.ts]() | `FishInstaller` [src/core/completions/installers/fish-installer.ts]() |
| **PowerShell** | `powershell` | `PowerShellGenerator` [src/core/completions/generators/powershell-generator.ts:13-79]() | `PowerShellInstaller` [src/core/completions/installers/powershell-installer.ts]() |

Sources: [src/core/completions/generators/bash-generator.ts:13-81](), [src/core/completions/generators/zsh-generator.ts](), [src/core/completions/generators/fish-generator.ts](), [src/core/completions/generators/powershell-generator.ts:13-79](), [src/core/completions/installers/zsh-installer.ts:31-213]()

---

## Subcommand Reference

### generate [shell]
Outputs the generated shell completion script directly to `stdout` [src/commands/completion.ts:81-86](). It resolves the target shell via `resolveShellOrExit`, instantiates the corresponding `CompletionGenerator`, and formats commands, flags, and subcommands according to the shell syntax [src/commands/completion.ts:42-86](), [src/core/completions/generators/powershell-generator.ts:27-79](), [src/core/completions/generators/bash-generator.ts:22-80]().

Sources: [src/commands/completion.ts:42-86](), [src/core/completions/generators/bash-generator.ts:22-80](), [src/core/completions/generators/powershell-generator.ts:27-79]()

### install [shell]
Installs the shell completion script into the appropriate user directory, backs up existing files via `backupExistingFile()`, and updates configuration files (`.bashrc`, `.zshrc`, PowerShell profile) using managed marker blocks (`# OPENSPEC:START` / `# OPENSPEC:END`) [src/commands/completion.ts:93-98](), [src/core/completions/installers/zsh-installer.ts:37-186]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    UserRequest["User runs openspec completion install"]
    ResolveShell["Resolve shell via resolveShellOrExit"]
    GenerateScript["Generate script via CompletionFactory"]
    WriteScript["Write completion file and update RC/profile"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CompletionCmd["CompletionCommand<br/>(src/commands/completion.ts)"]
    DetectShell["detectShell<br/>(src/utils/shell-detection.ts)"]
    ZshInst["ZshInstaller<br/>(src/core/completions/installers/zsh-installer.ts)"]
    FSUtils["FileSystemUtils<br/>(src/utils/file-system.ts)"]
    end

    UserRequest --> CompletionCmd
    CompletionCmd --> DetectShell
    CompletionCmd --> ZshInst
    ZshInst --> FSUtils
    FSUtils --> WriteScript
```

Sources: [src/commands/completion.ts:93-98](), [src/utils/shell-detection.ts:115-159](), [src/core/completions/installers/zsh-installer.ts:37-186](), [src/utils/file-system.ts]()

### uninstall [shell]
Removes installed completion script files and strips configuration blocks enclosed by OpenSpec markers from shell configuration files [src/commands/completion.ts:105-110](). Supports the `-y`/`--yes` flag to bypass confirmation prompts [src/commands/completion.ts:19-20]().

Sources: [src/commands/completion.ts:19-20](), [src/commands/completion.ts:105-110]()

---

## Installer Architecture and Safe Configuration

Installers manage user-local configuration files safely using marker-based block injection, ensuring user customizations remain intact during installation, updates, and uninstallation [src/core/completions/installers/zsh-installer.ts:37-193]().

- **ZshInstaller**: Detects Oh My Zsh via `$ZSH` environment variable or existence of `~/.oh-my-zsh` [src/core/completions/installers/zsh-installer.ts:51-64](). Installs completion scripts into `$ZSH_CUSTOM/completions/_openspec` or `~/.zsh/completions/_openspec` [src/core/completions/installers/zsh-installer.ts:86-102](). It handles `$ZDOTDIR` correctly by evaluating absolute paths where zsh actually reads startup configuration files [src/core/completions/installers/zsh-installer.ts:13-25](), and supports byte-for-byte `.zshrc` round-trip restoration during uninstallation [test/core/completions/installers/zsh-installer.round-trip.test.ts:43-60]().
- **Shell Detection**: The `detectShell` utility inspects the parent process via `ps` on POSIX platforms to identify interactive login or non-login shells (such as running `fish` inside a `bash` login shell) [src/utils/shell-detection.ts:43-70](), and checks `$PSModulePath` alongside `%COMSPEC%` on Windows to accurately distinguish PowerShell sessions from `cmd.exe` [src/utils/shell-detection.ts:73-108]().

Sources: [src/core/completions/installers/zsh-installer.ts:13-213](), [src/utils/shell-detection.ts:43-159](), [test/core/completions/installers/zsh-installer.round-trip.test.ts:43-60]()

---

## References

- Command Implementation: `src/commands/completion.ts`
- Shell Detection: `src/utils/shell-detection.ts`
- Types and Registry: `src/core/completions/types.ts`
- Generators:
  - Bash Generator: `src/core/completions/generators/bash-generator.ts`
  - Zsh Generator: `src/core/completions/generators/zsh-generator.ts`
  - Fish Generator: `src/core/completions/generators/fish-generator.ts`
  - PowerShell Generator: `src/core/completions/generators/powershell-generator.ts`
- Installers:
  - Zsh Installer: `src/core/completions/installers/zsh-installer.ts`

Sources: [src/commands/completion.ts](), [src/utils/shell-detection.ts](), [src/core/completions/types.ts](), [src/core/completions/generators/bash-generator.ts](), [src/core/completions/generators/zsh-generator.ts](), [src/core/completions/generators/fish-generator.ts](), [src/core/completions/generators/powershell-generator.ts](), [src/core/completions/installers/zsh-installer.ts]()

---

# Page: status and instructions Commands

# status and instructions Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-contract.md](docs/agent-contract.md)
- [openspec/specs/instruction-loader/spec.md](openspec/specs/instruction-loader/spec.md)
- [skills/openspec-apply-change/SKILL.md](skills/openspec-apply-change/SKILL.md)
- [skills/openspec-onboard/SKILL.md](skills/openspec-onboard/SKILL.md)
- [src/commands/workflow/instructions.ts](src/commands/workflow/instructions.ts)
- [src/commands/workflow/shared.ts](src/commands/workflow/shared.ts)
- [src/commands/workflow/status.ts](src/commands/workflow/status.ts)
- [src/core/artifact-graph/instruction-loader.ts](src/core/artifact-graph/instruction-loader.ts)
- [src/core/change-status-policy.ts](src/core/change-status-policy.ts)
- [src/core/templates/skill-templates.ts](src/core/templates/skill-templates.ts)
- [src/core/templates/workflows/apply-change.ts](src/core/templates/workflows/apply-change.ts)
- [src/core/templates/workflows/onboard.ts](src/core/templates/workflows/onboard.ts)
- [test/commands/artifact-workflow.test.ts](test/commands/artifact-workflow.test.ts)
- [test/commands/status-all.test.ts](test/commands/status-all.test.ts)
- [test/commands/store-action-context.test.ts](test/commands/store-action-context.test.ts)
- [test/core/artifact-graph/instruction-loader.test.ts](test/core/artifact-graph/instruction-loader.test.ts)

</details>



## Purpose and Scope

This document details the `openspec status` and `openspec instructions` CLI commands, which provide real-time views into artifact completion states and generate context-enriched instructions for artifact creation or task execution. These commands represent the primary dynamic query surface for the OPSX workflow system, enabling AI agents and developers to inspect states, resolve dependencies, and consume schema-defined templates combined with project configuration rules and references.

Sources: [src/commands/workflow/status.ts:67-186](), [src/commands/workflow/instructions.ts:114-181](), [docs/agent-contract.md:1-62]()

---

## Overview

The `status` and `instructions` commands query the artifact dependency graph and the project environment to produce structured outputs that guide both automated agents and human users in progressing changes. Both commands support human-readable and JSON output modes.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| Artifact completion view | Show done, ready, blocked, or skipped artifacts for a change |
| Dependency-aware ordering | Artifacts listed respecting dependency order, highlighting missing prerequisites |
| Enriched instructions | Output templates combined with project context, schema definitions, and rules |
| Multi-format output | Plain text with color indicators and XML-like tags, or structured JSON data |
| Metadata and warning reporting | Surface non-fatal diagnostics such as unknown metadata keys in JSON and text modes |

---

### System Interaction Diagram: Natural Language and Code Entity Spaces

```mermaid
graph TD
    subgraph "CLI Layer [src/commands/workflow]"
        StatusCmd["statusCommand"]
        InstructionsCmd["instructionsCommand"]
        SharedUtils["shared.ts"]
    end

    subgraph "Core Engine [src/core/artifact-graph]"
        Loader["loadChangeContext"]
        InstructionGen["generateInstructions"]
        StatusFmt["formatChangeStatus"]
        GraphClass["ArtifactGraph"]
        Outputs["resolveArtifactOutputs"]
        StateDetect["detectCompleted"]
    end

    subgraph "Data Layer"
        Metadata[".openspec.yaml"]
        Config["openspec/config.yaml"]
        FS["Filesystem"]
    end

    StatusCmd --> Loader
    StatusCmd --> StatusFmt
    StatusCmd --> SharedUtils

    InstructionsCmd --> Loader
    InstructionsCmd --> InstructionGen
    InstructionsCmd --> SharedUtils

    Loader --> Metadata
    Loader --> Config
    Loader --> StateDetect

    StateDetect --> FS
    InstructionGen --> FS
    StatusFmt --> Outputs --> FS
```

**Legend:**
- `statusCommand` — main entry for the status CLI command [src/commands/workflow/status.ts:67]().
- `instructionsCommand` — main entry for instructions CLI command [src/commands/workflow/instructions.ts:114]().
- `loadChangeContext` — loads change graph, detects completion and metadata [src/core/artifact-graph/instruction-loader.ts:50]().
- `generateInstructions` — builds enriched instruction payload [src/core/artifact-graph/instruction-loader.ts:87]().
- `formatChangeStatus` — formats artifact statuses and next steps [src/core/artifact-graph/instruction-loader.ts:175]().
- `ArtifactGraph` — central representation of artifacts and dependencies [src/core/artifact-graph/graph.ts]().
- `resolveArtifactOutputs` — maps artifact patterns to actual files to detect completion [src/core/artifact-graph/outputs.ts:89]().

Sources: [src/commands/workflow/status.ts:67-108](), [src/commands/workflow/instructions.ts:114-181](), [src/core/artifact-graph/instruction-loader.ts:50-188](), [src/core/artifact-graph/outputs.ts:89-124]()

---

## status Command

The `status` command displays the completion status of all artifacts within a specific change directory, providing insights on which artifacts are done, ready, blocked, or skipped.

### Implementation Details

- **Validation**: Uses `validateChangeExists()` to verify change directory existence. Supports scaffolded changes without a `proposal.md` file by directly checking directories on disk [src/commands/workflow/shared.ts:203-210]().
- **Context Loading**: Calls `loadChangeContext()` to load the artifact dependency graph, metadata (e.g., `.openspec.yaml`), and detect completed artifacts from filesystem state [src/core/artifact-graph/instruction-loader.ts:50-75]().
- **Status Formatting**: Uses `formatChangeStatus()` to determine artifact states (`done`, `skipped`, `ready`, `blocked`), identify missing dependencies, and compute next steps [src/core/artifact-graph/instruction-loader.ts:154-188]().
- **Output**: Supports formatted console output with color-coded status indicators and detailed entries or JSON output reflecting the internal `ChangeStatus` interface [src/commands/workflow/status.ts:67-186]().

### Artifact Completion Detection

- The completion state of an artifact is evaluated by detecting the existence of concrete output files defined by the schema's `generates` field.
- Supports glob pattern matching for files (e.g., `specs/**/*.md`), resolved into actual filesystem paths [src/core/artifact-graph/outputs.ts:89-124]().

### Treating Skipped Artifacts via `skip_specs`

- If change metadata declares `skip_specs: true`, artifacts generating spec files are marked as `skipped` without physical files present [src/core/artifact-graph/instruction-loader.ts:120-136]().
- Skipped artifacts satisfy dependency edges as if completed, enabling progress on downstream artifacts like `tasks`.

### Output Features

#### Text Output

- Each artifact is shown with a status indicator:
  - `[x]` — done (files present)
  - `[~]` — skipped (due to `skip_specs`)
  - `[ ]` — ready (all deps met but files missing)
  - `[-]` — blocked (missing dependencies)
- The first `[ ]` artifact represents the recommended next artifact to create.
- Displays summary lines and missing dependencies for blocked artifacts.

#### JSON Output

Outputs a JSON object conforming to `ChangeStatus` with fields including `changeName`, `schemaName`, `isPlanningComplete`, `isComplete`, `artifacts`, `applyRequires`, `nextSteps`, and `root` [docs/agent-contract.md:60-62](). Non-fatal warnings (such as unknown metadata keys) are preserved in both text and JSON diagnostic streams [test/commands/artifact-workflow.test.ts:130-156]().

Sources: [src/commands/workflow/status.ts:67-186](), [src/core/artifact-graph/instruction-loader.ts:120-188](), [test/commands/artifact-workflow.test.ts:77-170](), [docs/agent-contract.md:60-62]()

---

## instructions Command

The `instructions` command generates enriched and dependency-aware instructions for creating or editing a single artifact within a change, or for running operational phases like `apply` and `archive`.

### Workflow Execution

1. **Root and Change Resolution**  
   Uses `resolveRootForCommand()` and `validateChangeExists()` to locate the change root and validate the name [src/commands/workflow/instructions.ts:119-134]().
2. **Schema Validation**  
   If an explicit schema is provided via `--schema`, validates that the schema exists on disk [src/commands/workflow/instructions.ts:137-143]().
3. **Load Context & Config**  
   Calls `loadRootConfigContext()` and `loadChangeContext()` to retrieve the project config, reference index, graph structure, and completion states [src/commands/workflow/instructions.ts:88-152]().
4. **Artifact Lookup & Validation**  
   Resolves the requested `<artifactId>` against the graph, throwing an error if the artifact is missing or invalid [src/commands/workflow/instructions.ts:154-170]().
5. **Instruction Generation & Output**  
   Invokes `generateInstructions()` to combine templates, rules, and project context, printing either pseudo-XML text envelopes or structured JSON payloads [src/commands/workflow/instructions.ts:172-183]().

### Enriched Instruction Output Format (Text)

```xml
<artifact id="proposal" change="change-name" schema="spec-driven">
  <description>The Proposal artifact defines high-level goals and changes.</description>
  <project_context>...</project_context>
  <rules>...</rules>
  <dependencies>
    <dependency id="specs" path="specs/**/*.md" status="done">
      <description>Specification documents</description>
    </dependency>
  </dependencies>
  <unlocks>
    specs
  </unlocks>
  <template>
  # Proposal
  ## Why
  ...
  </template>
</artifact>
```

Sources: [src/commands/workflow/instructions.ts:88-216](), [src/core/artifact-graph/instruction-loader.ts:87-136]()

---

## Flags and Options

Both `status` and `instructions` support a consistent set of flags and options to target changes, schemas, stores, and output formats:

| Flag | Description |
|------|-------------|
| `--change <name>` | Specifies the target change directory name under `openspec/changes/` |
| `--schema <name>` | Overrides schema auto-detection with an explicit schema name |
| `--store <id>` | Scopes the command execution to a registered standalone store |
| `--json` | Suppresses spinners and human prose, outputting structured JSON to stdout |
| `--all` | (status only) Iterates over all discovered changes in batch mode |

Sources: [src/commands/workflow/status.ts:42-49](), [src/commands/workflow/instructions.ts:61-75](), [docs/agent-contract.md:7-10]()

---

## AI Agent Integration & Architecture Flows

The integration between CLI invocations and underlying programmatic classes is structured to support robust agent interaction.

### Execution Sequence Diagram

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant CLI as "openspec CLI"
    participant FS as "Filesystem"

    Note over Agent, CLI: Status Query Phase
    Agent->>CLI: openspec status --change <name> --json
    CLI->>FS: Scan files & read .openspec.yaml
    CLI-->>Agent: Returns ChangeStatus JSON

    Note over Agent, CLI: Instruction Loading Phase
    Agent->>CLI: openspec instructions <artifact> --change <name> --json
    CLI->>FS: Load template, config.yaml, references
    CLI-->>Agent: Returns ArtifactInstructions JSON

    Note over Agent: Execution Phase
    Agent->>FS: Write concrete artifact files
```

### Component Architecture Flow

```mermaid
graph TD
    CLI["CLI Command Layer"] --> StatusRoute["statusCommand"]
    CLI --> InstrRoute["instructionsCommand"]

    StatusRoute --> CtxLoader["loadChangeContext"]
    InstrRoute --> CtxLoader

    CtxLoader --> GraphEngine["ArtifactGraph"]
    CtxLoader --> StateEngine["detectCompleted"]

    InstrRoute --> GenInstr["generateInstructions"]
    GenInstr --> TplLoader["loadTemplate"]

    StatusRoute --> StatusFmt["formatChangeStatus"]

    StatusFmt --> Output[JSON or Text Output]
    GenInstr --> Output
```

Sources: [src/commands/workflow/status.ts:67-118](), [src/commands/workflow/instructions.ts:114-181](), [src/core/artifact-graph/instruction-loader.ts:50-140]()

---

# References

- `src/commands/workflow/status.ts:67-186`  
- `src/commands/workflow/instructions.ts:114-182`  
- `src/core/artifact-graph/instruction-loader.ts:50-188`  
- `src/core/artifact-graph/outputs.ts:89-124`  
- `src/commands/workflow/shared.ts:39-210`  
- `test/commands/artifact-workflow.test.ts:77-170`  
- `docs/agent-contract.md:1-62`

---

# Page: Legacy change Command

# Legacy change Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/change.ts](src/commands/change.ts)
- [src/commands/show.ts](src/commands/show.ts)
- [src/commands/spec.ts](src/commands/spec.ts)
- [src/commands/validate.ts](src/commands/validate.ts)
- [src/commands/workflow/index.ts](src/commands/workflow/index.ts)
- [src/utils/interactive.ts](src/utils/interactive.ts)
- [test/cli-e2e/capstone-journeys.test.ts](test/cli-e2e/capstone-journeys.test.ts)
- [test/commands/legacy-groups-removed.test.ts](test/commands/legacy-groups-removed.test.ts)
- [test/commands/store-git.test.ts](test/commands/store-git.test.ts)
- [test/commands/store-remote.test.ts](test/commands/store-remote.test.ts)
- [test/commands/store-root-selection.test.ts](test/commands/store-root-selection.test.ts)
- [test/commands/workset.test.ts](test/commands/workset.test.ts)
- [test/core/completion-tip.test.ts](test/core/completion-tip.test.ts)
- [test/core/openers.test.ts](test/core/openers.test.ts)
- [test/core/validation.archive-preflight.test.ts](test/core/validation.archive-preflight.test.ts)
- [test/utils/interactive.test.ts](test/utils/interactive.test.ts)

</details>



This page documents the deprecated `openspec change` noun-first subcommand group, which includes `openspec change show`, `openspec change list`, and `openspec change validate`. These commands remain for backward compatibility but emit deprecation warnings on every invocation.

All three functionalities are now available via verb-first top-level commands (`openspec show`, `openspec list`, and `openspec validate`), providing identical behavior without deprecation notices. This page explains the internal architecture, legacy command routing, interactive behaviors, and migration path toward verb-first commands.

Note: The spec-side equivalent noun-based commands (`openspec spec show/list/validate`) follow a similar deprecation pattern; see `[src/commands/spec.ts:156-158]()` for details.

Sources: `[src/commands/change.ts:64-187]()`, `[src/commands/spec.ts:156-158]()`

---

## Deprecation Status

The `openspec change` command group belongs to the legacy noun-first command design. OpenSpec's modern CLI design favors verb-first commands for clarity and uniformity.

A pre-action hook associated with the legacy noun commands prints a warning to `stderr` before any `openspec change *` invocation:

```
Warning: The "openspec change ..." commands are deprecated.
Prefer verb-first commands (e.g., "openspec show", "openspec validate --changes").
```

Despite the deprecation of the CLI surface, the underlying implementation class handling `change` operations, `ChangeCommand` (defined in `[src/commands/change.ts:64-166]()`), remains active and shared by both the legacy and modern verb-first commands.

Sources: `[src/commands/change.ts:64-187]`, `[src/commands/spec.ts:156-158]()`

---

## Command Map

The following diagram shows the mapping of the legacy noun-first commands to their verb-first replacements and the associated key code entities implementing these operations.

### Figure 6.11.1: Legacy Command Mapping to Verb-First Commands
```mermaid
flowchart LR
  subgraph LegacyNounFirst["Legacy Noun-First"]
    A["openspec change show [id]"]
    B["openspec change list"]
    C["openspec change validate [id]"]
  end

  subgraph ModernVerbFirst["Modern Verb-First"]
    D["openspec show [id]"]
    E["openspec list"]
    F["openspec validate [id]"]
  end

  subgraph CodeEntities["Code Entities"]
    G["ChangeCommand.show()"]
    H["ChangeCommand.list()"]
    I["ValidateCommand.execute()"]
  end

  A -->|"deprecated alias"| D
  B -->|"deprecated alias"| E
  C -->|"deprecated alias"| F

  D --> G
  E --> H
  F --> I
```

- The legacy noun commands (`change show/list/validate`) forward calls to the respective verb-first top-level commands (`[src/commands/change.ts:64-166]()`).
- Internally, `ChangeCommand.show()` and `ChangeCommand.list()` implement the show and list operations on changes (`[src/commands/change.ts:64-166]()`).
- The validation logic is encapsulated in `ValidateCommand.execute()`, which also integrates with the new validation subsystems (`[src/commands/validate.ts:81-180]()`).

Sources: `[src/commands/change.ts:64-166]()`, `[src/commands/validate.ts:81-180]`, `[src/utils/item-discovery.ts:16-27]`, `[src/commands/spec.ts:156-158]()`

---

## Subcommands

### `openspec change show [change-id]`

Displays a single change proposal. 

**Behavior Modes:**

| Mode              | Behavior                                                                                                              | Source lines                 |
|-------------------|-----------------------------------------------------------------------------------------------------------------------|------------------------------|
| **Text (default)** | Reads and outputs raw Markdown of `openspec/changes/<id>/proposal.md` without filtering or transformation.            | `[src/commands/change.ts:93-117]()` |
| **`--json`**       | Parses the change proposal into a JSON object containing the change's metadata and delta specs, printed to stdout.     | `[src/commands/change.ts:156-166]()` |
| **`--deltas-only`** / **`--requirements-only`** (deprecated) | Limits JSON output to only the delta records without additional metadata. Warns on deprecated `--requirements-only`. | `[src/commands/change.ts:160-161]()` |

**Options:**

| Flag                | Type    | Description                                |
|---------------------|---------|--------------------------------------------|
| `--json`            | boolean | Output JSON rather than raw Markdown       |
| `--deltas-only`      | boolean | JSON output limited to deltas only         |
| `--requirements-only`| boolean | Deprecated alias for `--deltas-only`       |
| `--no-interactive`   | boolean | Disable interactive prompts                 |

If the `change-id` argument is omitted and the terminal is interactive (`isInteractive()`), it prompts the user to select from active changes via `@inquirer/prompts` select dialog. Otherwise, it prints available change IDs to stderr and exits with code 1 (`[src/commands/change.ts:93-117]()`).

**JSON Output Shape:**

```json
{
  "id": "change-id",
  "title": "Change Title",
  "deltaCount": 3,
  "deltas": [ ... ]
}
```

Here, `deltas` is an array of change delta objects parsed via the internal `JsonConverter.convertChangeToJson()` method (`[src/core/converters/json-converter.ts:62]()`).

Sources: `[src/commands/change.ts:93-166]()`, `[src/core/converters/json-converter.ts:62]()`

---

### `openspec change list`

Lists all active changes (the directories under `openspec/changes/` excluding `archive/` and hidden folders) (`[src/utils/item-discovery.ts:16-27]()`).

**Options:**

| Flag      | Type    | Description                           |
|-----------|---------|-------------------------------------|
| `--json`  | boolean | Output JSON array of change summaries |
| `--long`  | boolean | Extended text output: displays titles and delta/task counts |

**Text Output:**

- The default output lists change IDs, one per line (`[src/commands/change.ts:64-92]()`).
- With `--long`, the output includes title and counts in the format:  
  `<id>: <title> [deltas N] [tasks X/Y]` (`[test/core/commands/change-command.list.test.ts:57-76]()`).

**JSON Output Structure:**

An array of objects:

```json
[
  {
    "id": "change-id",
    "title": "Change Title",
    "deltaCount": 4,
    "taskStatus": { "total": 7, "completed": 3 }
  }
]
```

Active change discovery uses `getActiveChangeIds()` to match directories under `openspec/changes/` (`[src/utils/item-discovery.ts:16-27]()`).

Sources: `[src/commands/change.ts:64-92]()`, `[src/utils/item-discovery.ts:16-27]()`, `[test/core/commands/change-command.list.test.ts:57-76]()`

---

### `openspec change validate [change-id]`

Validates the delta specs inside a change directory.

**Options:**

| Flag            | Type    | Description                   |
|-----------------|---------|-------------------------------|
| `--strict`      | boolean | Treat warnings as errors      |
| `--json`        | boolean | Output detailed validation JSON |
| `--no-interactive` | boolean | Disable interactive selection   |

**Behavior:**

- Resolves the given change directory under `openspec/changes/<id>/`.
- Runs validation rules on the contained delta specs via `Validator` (`[src/core/validation/validator.ts:1-20]()`).
- Reports errors and warnings in text or JSON format (`[src/commands/validate.ts:81-159]()`).
- If `change-id` is omitted and in interactive mode, prompts the user to select an active change.
- In non-interactive mode without an ID, outputs a usage hint and exits with code 1.

The validation operation is handled by the `ValidateCommand` class rather than `ChangeCommand` (`[src/commands/validate.ts:81-159]()`).

Sources: `[src/commands/validate.ts:81-159]`, `[src/core/validation/validator.ts:1-20]()`

---

## Internal Architecture

### Key Classes and Flow

### Figure 6.11.2: Architecture Class Relationships for Change Subcommands
```mermaid
classDiagram
  class ChangeCommand {
    -converter: JsonConverter
    +show(changeName, options) Promise~void~
    +list(options) Promise~void~
    -getChangesPath() string
  }

  class JsonConverter {
    +convertChangeToJson(proposalPath) Promise~string~
    +convertSpecToJson(specPath) string
  }

  class Validator {
    +validateChangeDeltaSpecs(changeDir) Promise~ValidationReport~
  }

  class ValidateCommand {
    +execute(itemName, options) Promise~void~
  }

  ChangeCommand --> JsonConverter : "Uses for JSON output conversion"
  ValidateCommand --> Validator : "Uses to perform validation logic"
  ChangeCommand <.. ValidateCommand : "Related but handled separately"
```

- The `ChangeCommand` class provides legacy handlers for `change show` and `change list` (`[src/commands/change.ts:64-166]()`).
- It uses `JsonConverter` to parse Markdown-based proposals into JSON (`[src/core/converters/json-converter.ts:62]()`).
- Validation is delegated to a separate `ValidateCommand` which uses the `Validator` subsystem (`[src/commands/validate.ts:81-159]()`, `[src/core/validation/validator.ts:1-20]()`).
- This split enables code reuse between legacy noun-first and modern verb-first commands.

Sources: `[src/commands/change.ts:64-166]()`, `[src/commands/validate.ts:81-159]`, `[src/core/converters/json-converter.ts:78-125]`, `[src/core/validation/validator.ts:1-20]()`

---

## Interactive Mode

Legacy `openspec change` commands utilize the `isInteractive()` utility to decide interactive prompting behavior when the required `change-id` argument is omitted (`[src/utils/interactive.ts:20-70]()`).

| Condition                         | Behavior                                |
|----------------------------------|---------------------------------------|
| `--no-interactive` flag is set   | No prompt; print error; exit code 1   |
| `CI` environment variable set    | No prompt; print error; exit code 1   |
| `stdin` not a TTY                | No prompt; print error; exit code 1   |
| TTY with no disabling flags       | Prompt user with `@inquirer/prompts` select dialog |

If interactive prompt fails due to no terminal input (e.g., stdin closed), an error is caught and treated gracefully, suggesting use of alternative inputs.

Sources: `[src/utils/interactive.ts:20-70]`, `[src/commands/change.ts:93-117]`, `[src/utils/item-discovery.ts:16-27]()`

---

## Migration Guide

To migrate from legacy noun-first commands to the current verb-first approach, use the following equivalences:

| Legacy Command                      | Verb-First Replacement             |
|-----------------------------------|-----------------------------------|
| `openspec change show <id>`       | `openspec show <id>`               |
| `openspec change show <id> --json`| `openspec show <id> --json`        |
| `openspec change show --deltas-only` | `openspec show <id> --deltas-only` |
| `openspec change list`             | `openspec list`                    |
| `openspec change list --json`     | `openspec list --json`             |
| `openspec change list --long`     | `openspec list --long`             |
| `openspec change validate <id>`   | `openspec validate <id>`           |
| `openspec change validate --strict` | `openspec validate <id> --strict` |

The modern verb-first commands leverage the same underlying implementations (`ChangeCommand` for show/list, `ValidateCommand` for validation). The main benefit is removal of the deprecation warning and alignment with OpenSpec's current CLI design philosophy (`[src/commands/change.ts:64-187]()`, `[src/commands/validate.ts:81-159]()`).

Sources: `[src/commands/change.ts:64-187]`, `[src/commands/validate.ts:81-159]`, `[src/commands/spec.ts:156-158]()`

---

## Diagrams bridging Natural Language and Code

### Figure 6.11.3: Natural Language to Code: "openspec change show" Execution Flow
```mermaid
flowchart TD
  NL["User runs: openspec change show <id>"]
  CLI["CLI entrypoint: openspec"]
  CMD["ChangeCommand.show(changeName, options)"]
  CONV["JsonConverter.convertChangeToJson(proposalPath)"]
  FS["Filesystem: Read openspec/changes/<id>/proposal.md"]
  OUTPUT["Output: raw Markdown or JSON"]

  NL --> CLI
  CLI --> CMD
  CMD --> FS
  FS --> CONV
  CONV --> OUTPUT
```
Sources: `[src/commands/change.ts:93-166]`, `[src/core/converters/json-converter.ts:62]()`

### Figure 6.11.4: Natural Language to Code: "openspec change validate" Execution Flow
```mermaid
flowchart TD
  NL["User runs: openspec change validate <id>"]
  CLI["CLI entrypoint: openspec"]
  VALIDATE_CMD["ValidateCommand.execute(itemName, options)"]
  VALIDATOR["Validator.validateChangeDeltaSpecs(changeDir)"]
  FS["Filesystem: Read delta specs under openspec/changes/<id>/specs/"]
  REPORT["ValidationReport"]
  OUTPUT["Output: Validation results (text/json)"]

  NL --> CLI
  CLI --> VALIDATE_CMD
  VALIDATE_CMD --> FS
  FS --> VALIDATOR
  VALIDATOR --> REPORT
  VALIDATE_CMD --> OUTPUT
```
Sources: `[src/commands/validate.ts:81-159]`, `[src/core/validation/validator.ts:1-20]()`

---

## Sources

- `[src/commands/change.ts:1-187]()`
- `[src/commands/validate.ts:1-180]()`
- `[src/utils/interactive.ts:1-70]()`
- `[src/utils/item-discovery.ts:16-27]()`
- `[src/core/converters/json-converter.ts:62]()`
- `[src/core/validation/validator.ts:1-20]()`
- `[src/commands/spec.ts:156-158]()`
- `[test/core/commands/change-command.list.test.ts:57-76]()`

---

# Page: version and install Commands

# version and install Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/binaries.yml](.github/workflows/binaries.yml)
- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [docs-lab/start/installation.md](docs-lab/start/installation.md)
- [docs/installation.md](docs/installation.md)
- [install.md](install.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [scripts/binary/install.ps1](scripts/binary/install.ps1)
- [scripts/binary/install.sh](scripts/binary/install.sh)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [test/ci-docs-only.test.ts](test/ci-docs-only.test.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)

</details>



## Purpose and Scope

This page documents two core CLI utility commands in OpenSpec:
- **`openspec version`**: A read-only command reporting the installed OpenSpec CLI version, install context, and optional update checks against the registry [src/cli/index.ts:155-176](), [src/core/version-check.ts:35-45]().
- **`openspec install`**: The self-installing command that acquires and configures the standalone `openspec` binary (enabling execution without Node.js) [src/core/completions/command-registry.ts:67-72](), [docs/installation.md:5-20]().

It covers command syntax, options (`--check`, `--json`), installation context detection, caching/network safeguards, and the standalone distribution pipeline (`scripts/binary/install.sh`, `scripts/binary/install.ps1`, and `.github/workflows/binaries.yml`) [src/core/version-check.ts:1-182](), [scripts/binary/install.sh:1-40](), [.github/workflows/binaries.yml:1-30]().

Sources: `src/cli/index.ts:155-176](), [src/core/version-check.ts:35-45](), [src/core/completions/command-registry.ts:67-72](), [docs/installation.md:5-20](), [scripts/binary/install.sh:1-40](), [.github/workflows/binaries.yml:1-30]()

---

## The `openspec version` Command

The `openspec version` command provides a single authoritative interface to report the local version and inspect upgrade paths [src/cli/index.ts:155-176]().

### Command Options

| Invocation | Description |
|-----------|-------------|
| `openspec version` | Prints the installed CLI version and install metadata locally. No network calls. |
| `openspec version --json` | Outputs a machine-readable JSON document with version metadata and install info [src/cli/index.ts:171-178](). |
| `openspec version --check` | Contacts the configured registry to check for updates and report status [src/cli/index.ts:168-169](). |
| `openspec version --check --json` | Machine-readable update check result included in JSON output [src/cli/index.ts:171-182](). |

Sources: `src/cli/index.ts:155-182](), [test/cli-e2e/basic.test.ts:106-157]()

### Install Context Detection

The command detects how OpenSpec was installed via `getCliInstallInfo()` in `src/core/version-check.ts`:
- **`location`**: Filesystem path of the installed OpenSpec package or binary [test/cli-e2e/basic.test.ts:133-138]().
- **`packageManager`**: Detected package manager name (`npm`, `pnpm`, etc.) or `null` [test/cli-e2e/basic.test.ts:135]().
- **`scope`**: Installation scope (`global`, `project`, `standalone`, or `source`) [test/cli-e2e/basic.test.ts:136]().

Sources: `src/core/version-check.ts:1-100](), [test/cli-e2e/basic.test.ts:106-140]()

---

## The `openspec install` Command

The `openspec install` command allows self-installing or updating the standalone `openspec` binary directly from the CLI [src/core/completions/command-registry.ts:67-72]().

### Purpose and Execution

When invoked, `openspec install` (or when running within a standalone binary, `openspec install`) reinstalls or updates the executable under its own name without requiring Node.js [src/core/version-check.ts:47-60](), [docs/installation.md:5-20]().

- **Version Selection**: Takes an optional version argument (installs latest release if omitted) [src/core/completions/command-registry.ts:68-70]().
- **Standalone Binary Marker**: The standalone binary registers itself via `markStandaloneBinary()` during startup [src/core/version-check.ts:35-39]().
- **Upgrade Path**: `standaloneUpgradeCommand()` handles re-invoking the installer safely with full path resolution [src/core/version-check.ts:52-60]().

Sources: `src/core/completions/command-registry.ts:67-72](), [src/core/version-check.ts:35-60](), [docs/installation.md:5-20]()

---

## Standalone Binary Distribution Pipeline

OpenSpec publishes standalone binaries built via Bun and cross-compiled across multiple operating systems and architectures [,.github/workflows/binaries.yml:1-30]().

### Build and Install Scripts

- **`scripts/binary/install.sh`**: POSIX shell installer script supporting macOS and Linux (glibc and musl/Alpine variants) [scripts/binary/install.sh:1-66](). It validates sources via `check_source()`, downloads release tarballs, verifies `SHA256SUMS`, and installs to `~/.local/bin` (or `OPENSPEC_INSTALL_DIR`) [scripts/binary/install.sh:19-41, 76-162]().
- **`scripts/binary/install.ps1`**: PowerShell installer for Windows supporting PowerShell 5.1 and PowerShell 7 [scripts/binary/install.ps1:1-34](). It verifies TLS 1.2 settings, extracts architecture details via `mscorlib`, validates checksums, and installs to `%LOCALAPPDATA%\Programs\openspec` [scripts/binary/install.ps1:15-52, 92-121]().
- **`binaries.yml` Workflow**: GitHub Actions workflow (`.github/workflows/binaries.yml`) that builds, packages into `.tar.gz` and `.zip` archives with checksums, and executes smoke/E2E verification across platforms (`ubuntu-latest`, `macos-latest`, `windows-latest`, `alpine`) [.github/workflows/binaries.yml:1-165]().

Sources: `scripts/binary/install.sh:1-162](), [scripts/binary/install.ps1:1-121](), [.github/workflows/binaries.yml:1-165]()

---

## Architecture and Data Flow

### Version Check Data Flow Diagram

```mermaid
flowchart TD
  User[""User runs openspec version --check --json""]
  CLI[""Command 'version' action [src/cli/index.ts:156]""]
  InstallDetect[""getCliInstallInfo() [src/core/version-check.ts]""]
  CheckEnabled[""isCheckEnabled() privacy/CI gate [src/core/version-check.ts:71]""]
  VersionCheck[""checkForCliUpdate() [src/core/version-check.ts]""]
  Registry[""registryUrl() TLS endpoint [src/core/version-check.ts:104]""]
  OutputFormat[""JSON / Report formatter [src/cli/index.ts:171]""]

  User --> CLI
  CLI --> InstallDetect
  CLI --> CheckEnabled
  CheckEnabled -->|""Allowed""| VersionCheck
  VersionCheck --> Registry
  Registry --> VersionCheck
  VersionCheck --> CLI
  CLI --> OutputFormat
  OutputFormat --> User
```

Sources: `src/cli/index.ts:155-182](), [src/core/version-check.ts:35-110]()

### System-to-Code Entity Mapping Diagram

```mermaid
classDiagram
    class CLIProgram {
        +version()
        +install()
    }
    class VersionCheckModule {
        +markStandaloneBinary(path)
        +getStandaloneBinaryPath()
        +getCliInstallInfo()
        +checkForCliUpdate(options)
        +isCheckEnabled(requested)
        +registryUrl()
        +compareVersions(a, b)
    }
    class InstallerScripts {
        +install.sh
        +install.ps1
    }
    CLIProgram --> VersionCheckModule : delegates version & install checks
    VersionCheckModule --> InstallerScripts : points to standalone assets
```

Sources: `src/cli/index.ts:1-176](), [src/core/version-check.ts:1-60](), [scripts/binary/install.sh:1-10]()

---

## Security, Privacy, and Network Safeguards

- **Privacy Gating (`isCheckEnabled`)**: Update checks are strictly opt-out and automatically disabled in CI environments (`isCiEnvironment()`), under telemetry opt-outs (`isTelemetryOptedOutByEnv()`), or when `OPENSPEC_NO_UPDATE_CHECK` is set [src/core/version-check.ts:71-82]().
- **Secure Registry URLs (`registryUrl`)**: Only HTTPS registries are accepted; cleartext endpoints are rejected to prevent Man-in-the-Middle spoofing [src/core/version-check.ts:104-109]().
- **Strict Response Limits**: Network requests enforce timeouts (`REQUEST_TIMEOUT_MS`), max response size (`MAX_RESPONSE_BYTES` = 256KB), and strict redirect limits (`MAX_REDIRECTS` = 3) [src/core/version-check.ts:18-21]().
- **Binary Checksum Validation**: Both `install.sh` and `install.ps1` enforce SHA256 checksum verification against official `SHA256SUMS` manifests prior to installation [scripts/binary/install.sh:147-161](), [scripts/binary/install.ps1:93-116]().

Sources: `src/core/version-check.ts:17-82, 104-109](), [scripts/binary/install.sh:147-161](), [scripts/binary/install.ps1:93-116]()

---

## Summary

The `openspec version` and `openspec install` commands provide robust, privacy-respecting mechanisms for inspecting the local CLI execution environment, coordinating self-upgrades, and managing standalone binary distribution across platforms.

Sources: `src/cli/index.ts:155-182](), [src/core/version-check.ts:35-60](), [docs/installation.md:5-20]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/customize/project-config.md](docs-lab/customize/project-config.md)
- [docs-lab/reference/configuration/config-json.md](docs-lab/reference/configuration/config-json.md)
- [docs-lab/reference/configuration/config-yaml.md](docs-lab/reference/configuration/config-yaml.md)
- [docs-lab/reference/configuration/index.md](docs-lab/reference/configuration/index.md)
- [docs-lab/reference/glossary.md](docs-lab/reference/glossary.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/design.md](openspec/changes/archive/2025-12-20-add-global-config-dir/design.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md](openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md](openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md](openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md)
- [openspec/specs/config-loading/spec.md](openspec/specs/config-loading/spec.md)
- [src/core/config-prompts.ts](src/core/config-prompts.ts)
- [src/core/global-config.ts](src/core/global-config.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/core/project-config.ts](src/core/project-config.ts)
- [test/commands/validate-unparseable-config.test.ts](test/commands/validate-unparseable-config.test.ts)
- [test/core/config-prompts.test.ts](test/core/config-prompts.test.ts)
- [test/core/global-config.test.ts](test/core/global-config.test.ts)
- [test/core/project-config.test.ts](test/core/project-config.test.ts)

</details>



This document covers OpenSpec's two-tier configuration system: global user preferences (`config.json`) and project-level team conventions (`config.yaml`). It outlines the profile system, delivery modes, schema resolution hierarchy, migration paths, and multi-language support.

For detailed reference and usage, see the child pages:  
- [openspec/config.yaml](#7.1) — Document project configuration: schema, context, rules, references fields, size limits, and resilient Zod parsing
- [Global Configuration and Profiles](#7.2) — Document global config location, profile types, delivery modes, workflows array, and config drift detection
- [Schema Resolution](#7.3) — Explain the resolution hierarchy (CLI flag → change metadata → project config → default) and search paths
- [Migration and Legacy Cleanup](#7.4) — Document one-time migration, legacy artifact detection, cleanup process, profile inference, and upgrade path
- [Multi-Language Support](#7.5) — Document generating artifacts in languages other than English via the context field and `--language` flag

---

## Overview

OpenSpec organizes configuration into hierarchical layers to balance user preferences and project conventions:

1. **Global User Configuration**  
   Managed via `src/core/global-config.ts` [src/core/global-config.ts:1-190]() and stored in platform-appropriate directories following the XDG specification. It configures user profiles (`core` vs `custom`), delivery modes, installed workflows, and telemetry settings [src/core/global-config.ts:25-43]().

2. **Project-Level Configuration**  
   Parsed via `src/core/project-config.ts` [src/core/project-config.ts:1-122]() using `ProjectConfigSchema` [src/core/project-config.ts:34-88](). Stored as `openspec/config.yaml`, it defines project workflows, technical context, per-artifact rules, and store references.

3. **Change-Level Metadata**  
   Stored in `.openspec.yaml` inside individual change folders, allowing per-change workflow overrides.

### Diagram: Configuration Layers to Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        GlobalPrefs["Global User Preferences"]
        ProjectConventions["Project Team Conventions"]
        ChangeOverrides["Per-Change Overrides"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        GlobalConfigFn["getGlobalConfig src/core/global-config.ts"] --> GlobalConfigObj["GlobalConfig interface"]
        ProjectConfigFn["readProjectConfig src/core/project-config.ts"] --> ProjectSchema["ProjectConfigSchema Zod"]
        ChangeMetaFn["loadChangeContext src/core/artifact-graph.ts"] --> ChangeSchema["ChangeSchema"]
    end

    GlobalPrefs --> GlobalConfigFn
    ProjectConventions --> ProjectConfigFn
    ChangeOverrides --> ChangeMetaFn
```
**Sources:** [src/core/global-config.ts:25-43](), [src/core/project-config.ts:34-88]()

---

## openspec/config.yaml

Project configuration is anchored by `openspec/config.yaml`, which sets team-wide defaults. It is parsed resiliently using Zod (`ProjectConfigSchema`) so that malformed fields generate non-fatal warnings while preserving valid options [src/core/project-config.ts:34-88](), [test/core/project-config.test.ts:27-124]().

For detailed fields, size limits, and Zod parsing rules, see [openspec/config.yaml](#7.1).

### Diagram: Project Configuration Parsing

```mermaid
graph TD
    Title["Project Config Parsing Flow"] --> ReadFile["readFileSync openspec/config.yaml"]
    ReadFile --> ZodParse["ProjectConfigSchema safeParse src/core/project-config.ts"]
    ZodParse -- "Success" --> ValidConfig["Return ProjectConfig object"]
    ZodParse -- "Validation Warning" --> Fallback["Log warning, preserve valid fields"]
```
**Sources:** [src/core/project-config.ts:34-88](), [test/core/project-config.test.ts:27-124]()

---

## Global Configuration and Profiles

Global user configuration is stored as `config.json` inside the platform configuration directory (`getGlobalConfigDir()`) [src/core/global-config.ts:58-79](). It defines profiles (`core` or `custom`), workflow arrays, delivery modes (`both`, `skills`, or `commands`), and fallback stores [src/core/global-config.ts:25-43]().

For detailed global config location, profile types, delivery modes, and drift detection, see [Global Configuration and Profiles](#7.2).

### Diagram: Global Configuration Resolution

```mermaid
graph LR
    UserFile["config.json"] -->|Loaded by| GlobalLoader["getGlobalConfig src/core/global-config.ts"]
    GlobalLoader -->|Defaults applied| ConfigOutput["GlobalConfig object"]
    ConfigOutput --> ProfileCheck["profile core or custom"]
    ConfigOutput --> DeliveryCheck["delivery both skills commands"]
```
**Sources:** [src/core/global-config.ts:25-47](), [src/core/global-config.ts:143-190]()

---

## Schema Resolution

OpenSpec determines the active workflow schema using a strict precedence hierarchy: CLI flags take highest precedence, followed by change metadata (`.openspec.yaml`), project configuration (`openspec/config.yaml`), and finally the built-in default (`spec-driven`) [src/core/project-config.ts:34-39]().

For details on resolution order and search paths, see [Schema Resolution](#7.3).

### Diagram: Schema Resolution Hierarchy

```mermaid
graph TD
    Start["Determine Schema"] --> CLI["1. CLI Flag schema"]
    CLI -- "Missing" --> Change["2. Change Metadata .openspec.yaml"]
    Change -- "Missing" --> Project["3. Project Config openspec/config.yaml"]
    Project -- "Missing" --> Default["4. Default spec-driven"]
```
**Sources:** [src/core/project-config.ts:34-39]()

---

## Migration and Legacy Cleanup

OpenSpec automatically detects legacy artifact structures, outdated configuration files, and profile drift during `init` and `update` commands [src/core/global-config.ts:173-181](). It handles one-time data migrations and cleans up deprecated file markers safely.

For details on cleanup processes and upgrade paths, see [Migration and Legacy Cleanup](#7.4).

**Sources:** [src/core/global-config.ts:173-181]()

---

## Multi-Language Support

OpenSpec supports artifact generation in languages other than English via the `context` field in `openspec/config.yaml` or dynamically through CLI flags [src/core/project-config.ts:43-46](). This enables localized specifications without altering underlying schemas.

For implementation instructions, see [Multi-Language Support](#7.5).

**Sources:** [src/core/project-config.ts:43-46]()

---

# References to Child Pages

- **[openspec/config.yaml (#7.1)]** — Project-level configuration details.
- **[Global Configuration and Profiles (#7.2)]** — User preferences and profiles.
- **[Schema Resolution (#7.3)]** — Precedence hierarchy and search paths.
- **[Migration and Legacy Cleanup (#7.4)]** — Upgrade and cleanup mechanisms.
- **[Multi-Language Support (#7.5)]** — Localization and language flags.

# End of Configuration System

**Sources:**  
[src/core/global-config.ts:1-190](),  
[src/core/project-config.ts:1-122](),  
[test/core/project-config.test.ts:27-124]()

---

# Page: openspec/config.yaml

# openspec/config.yaml

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/customize/project-config.md](docs-lab/customize/project-config.md)
- [docs-lab/reference/configuration/config-json.md](docs-lab/reference/configuration/config-json.md)
- [docs-lab/reference/configuration/config-yaml.md](docs-lab/reference/configuration/config-yaml.md)
- [docs-lab/reference/configuration/index.md](docs-lab/reference/configuration/index.md)
- [docs-lab/reference/glossary.md](docs-lab/reference/glossary.md)
- [openspec/config.yaml](openspec/config.yaml)
- [openspec/specs/config-loading/spec.md](openspec/specs/config-loading/spec.md)
- [src/core/config-prompts.ts](src/core/config-prompts.ts)
- [src/core/project-config.ts](src/core/project-config.ts)
- [test/commands/validate-unparseable-config.test.ts](test/commands/validate-unparseable-config.test.ts)
- [test/core/config-prompts.test.ts](test/core/config-prompts.test.ts)
- [test/core/project-config.test.ts](test/core/project-config.test.ts)

</details>



This page documents the project-level configuration file structure, parsing strategy, validation rules, and integration with the instruction generation system for OpenSpec.

---

## Overview

The `openspec/config.yaml` file is a project-scoped configuration that governs the global OpenSpec environment behavior within a repository. It supplies key parameters for the system to guide the execution and AI artifact generation consistently across changes [src/core/project-config.ts:22-33]().

The primary roles of `openspec/config.yaml` include:

1. **Default Workflow Schema**: Specifies the workflow schema (e.g., `"spec-driven"`) to use for new changes when none is explicitly provided on the CLI or change metadata [src/core/project-config.ts:34-39]().

2. **Project Context Injection**: Defines global textual context—like tech stack, architectural constraints, platform requirements—that is injected into *all* artifact creation instructions and relevant workflows [src/core/project-config.ts:41-46]().

3. **Per-Artifact Rules**: Adds specific constraints or rules keyed by artifact IDs (e.g., proposal, specs, tasks) to supplement or override built-in guidance for those artifacts [src/core/project-config.ts:48-55]().

4. **Operation Guidance**: Supplies advisory instructions for specific workflow operations (`apply` and `archive`), separated from artifact rules, to guide the agent’s behavior during those phases [src/core/project-config.ts:57-64]().

5. **Cross-Root References**: Declares external OpenSpec stores whose specs are indexed and made available for cross-project knowledge without inlining or affecting the root resolution [src/core/project-config.ts:90-99](), [src/core/project-config.ts:192-198]().

6. **Tool Preferences**: Stores project-level integration preferences for tools, for example, GitHub Copilot's cloud coding agent opt-in [src/core/project-config.ts:79-87]().

### Resilient Zod Parsing

The configuration file is parsed using the Zod schema with *resilient validation*. Invalid or unknown fields produce warnings but do not cause the parsing to fail completely. This enables partial application of valid config parts and smooth user experience when editing [src/core/project-config.ts:24-33](), [src/core/project-config.ts:123-183]().

Additionally, the file is read fresh on every relevant command invocation to reflect immediate user changes without caching [src/core/project-config.ts:1-3](), [src/core/project-config.ts:245-255]().

Sources: [src/core/project-config.ts:1-88](), [test/core/project-config.test.ts:29-162]()

---

## File Location and Resolution

### Location in Project

The configuration file lives at:

```
project-root/
├── openspec/
│   ├── config.yaml       # Project configuration file
│   ├── config.yml        # Legacy fallback (ignored if .yaml exists)
│   ├── specs/            # Main specifications directory
│   ├── changes/          # Active and archived change proposals
│   └── schemas/          # Project-local custom workflow schemas
└── ...
```

### Resolution Logic

When OpenSpec attempts to load the configuration:

- It first looks for `openspec/config.yaml`
- If missing, falls back to `openspec/config.yml`
- If both are missing, the config is considered absent and a default schema `"spec-driven"` is used.

This logic is implemented in `readProjectConfig()`, which safely reads, parses, and validates the content if present [src/core/project-config.ts:1-3]().

Title: "Project Configuration Resolution Flow"
```mermaid
flowchart TD
    Start["readProjectConfig(projectRoot)" ] --> TryYaml["Check openspec/config.yaml"]
    TryYaml -- "Exists" --> Read["readFileSync utf-8"]
    TryYaml -- "Absent" --> TryYml["Check openspec/config.yml"]
    TryYml -- "Exists" --> Read
    TryYml -- "Absent" --> ReturnNull["Return null No config"]
    Read --> Parse["parseYaml content"]
    Parse --> Validate["Resilient Zod Validation"]
    Validate --> End["Return parsed ProjectConfig"]
```
Sources: [src/core/project-config.ts:1-3]()

---

## Schema Structure

### Zod Schema Definition

`ProjectConfigSchema` defines the full structure of the project config file using Zod [src/core/project-config.ts:34-88]():

| Field          | Type                         | Required | Size Limits | Description                                                      |
| -------------- | ---------------------------- | -------- | ----------- | ---------------------------------------------------------------- |
| `schema`       | `string`                     | Yes      | N/A         | The workflow schema to use (e.g., `"spec-driven"`)               |
| `context`      | `string`                     | No       | 50 KB max   | Background context injected into all artifact instructions       |
| `rules`        | `Record<string, string[]>`   | No       | N/A         | Artifact-specific extra rules                                     |
| `operations`   | `object` with `apply` and `archive` subfields | No | N/A | Advisory guidance for `apply` and `archive` workflow operations |
| `references`   | `DeclarationEntry[]` (parsed manually) | No  | N/A         | External stores declared by ID and optional remote URL           |
| `store`        | `string`                     | No       | N/A         | Fallback OpenSpec store ID when the repo has no planning shape   |
| `githubCopilot`| `{ cloudAgent?: boolean }`   | No       | N/A         | GitHub Copilot cloud coding agent opt-in flag                    |

Title: "Project Config Schema Architecture"
```mermaid
classDiagram
    class ProjectConfigSchema {
        +string schema
        +string context
        +Record rules
        +OperationsConfig operations
        +string store
        +GitHubCopilotConfig githubCopilot
    }
    class OperationsConfig {
        +OperationConfig apply
        +OperationConfig archive
    }
    class OperationConfig {
        +string[] guidance
    }
    class DeclarationEntry {
        +string id
        +string remote
    }

    ProjectConfigSchema ..> ProjectConfigSchema : "validates & infers"
    ProjectConfigSchema --> OperationsConfig : "contains"
```
Sources: [src/core/project-config.ts:34-99]()

---

### Complete Configuration Example

```yaml
# openspec/config.yaml
schema: spec-driven

context: |
  Tech stack: TypeScript, Node.js (>=20.19.0), ESM modules
  Package manager: pnpm
  CLI framework: Commander.js

references:
  - shared-specs
  - id: internal-api
    remote: https://github.com/org/api-specs.git

rules:
  specs:
    - Include scenarios for Windows path handling
  tasks:
    - Add Windows CI verification tasks

operations:
  apply:
    guidance:
      - Run focused tests before the full suite
  archive:
    guidance:
      - Keep the completion summary concise

githubCopilot:
  cloudAgent: true
```
Sources: [src/core/project-config.ts:34-88](), [test/core/project-config.test.ts:29-58]()

---

## Resilient Parsing Strategy

The core parsing strategy handles errors gracefully by logging warnings and preserving valid sections [src/core/project-config.ts:123-183]():

- It reads the YAML config file contents [src/core/project-config.ts:1-3]().
- Parses with `parseYaml()` [src/core/project-config.ts:3]().
- Uses `ProjectConfigSchema.safeParse()` to validate known fields [src/core/project-config.ts:34]().
- Separately parses and normalizes the `operations` map via `parseOperations()`, logging warnings for malformed or unknown entries but preserving valid ones [src/core/project-config.ts:123-183]().
- The `references` list is parsed manually to normalize entries into `DeclarationEntry` shapes [src/core/project-config.ts:90-99]().
- The context string is validated and checked for size limits to avoid bloated AI prompt injection [src/core/project-config.ts:41-46]().

Title: "Resilient Configuration Parsing Flow"
```mermaid
flowchart TD
    YAMLFile["openspec/config.yaml"] --> YAMLParse["parseYaml(content)"]
    YAMLParse --> ZodValidate["ProjectConfigSchema.safeParse()"]
    ZodValidate --> OperationsParse["parseOperations(raw)"]
    YAMLParse --> ReferencesParse["parseDeclarationList(raw)"]
    ZodValidate --> ContextCheck["Validate context size"]
    OperationsParse & ReferencesParse & ContextCheck --> FinalConfig["Normalized ProjectConfig"]
```
Sources: [src/core/project-config.ts:34-198](), [test/core/project-config.test.ts:29-183]()

---

## Integration with Instruction Generation

OpenSpec merges the project configuration into AI prompt instructions so that agents work with consistent knowledge and rules.

### Data Flow for AI Instruction Generation

- **Artifact Instructions**: Functions fetch context and per-artifact rules from the loaded project config and combine them with the schema's templates and built-in guidance [src/core/project-config.ts:34-55]() [src/core/project-config.ts:106-121]().

- **Operation Instructions**: Operations like `apply` and `archive` request their advisory guidance via `loadOperationInputs()`, extracting `context` plus operation-specific `guidance` arrays from `operations.apply` or `operations.archive` [src/core/project-config.ts:106-121]().

Title: "Natural Language Config to Code Entity Execution Bridge"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Config["openspec/config.yaml"]
        SchemaFile["schema.yaml"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PC["readProjectConfig()"]
        LOI["loadOperationInputs()"]
        OPS["OperationId: apply/archive"]
    end

    Config -- "YAML content" --> PC
    PC -- "ProjectConfig object" --> LOI
    LOI -- "operationGuidance & context" --> OPS
    SchemaFile -- "schema definitions" --> PC
```
Sources: [src/core/project-config.ts:34-121]()

Title: "Configuration Parsing and Normalization Bridge"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        RawConfig["Raw YAML Fields"]
        UserRules["User Rules & Guidance"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ZodParser["ProjectConfigSchema.safeParse()"]
        OpsParser["parseOperations()"]
        RefParser["parseDeclarationList()"]
    end

    RawConfig --> ZodParser
    UserRules --> OpsParser
    UserRules --> RefParser
    ZodParser --> Norm["Normalized ProjectConfig"]
    OpsParser --> Norm
    RefParser --> Norm
```
Sources: [src/core/project-config.ts:34-198]()

---

## Technical Constraints & Limits

- **Re-parsed on every command** — The config file is read fresh every time a relevant command runs to immediately reflect user changes.
- **Context size limit** — Capped to prevent excessively large prompts that degrade performance or cost [src/core/project-config.ts:41-46]().
- **Operation IDs restricted** — Only `apply` and `archive` are recognized as valid operation keys [src/core/project-config.ts:8-13]().
- **Prototype inheritance safety** — The rules parser explicitly preserves keys like `__proto__` and `constructor` as inert data to prevent prototype pollution [test/core/project-config.test.ts:60-79]().
- **Graceful degradation** — Malformed fields produce console warnings and omit the faulty part, leaving the rest of the config intact [src/core/project-config.ts:123-183](), [test/core/project-config.test.ts:124-183]().

| Constraint             | Effect                                         |
|-----------------------|------------------------------------------------|
| Context length limit   | Large context handles validation safely         |
| Allowed operation IDs  | Only `apply` and `archive` supported            |
| Prototype-named keys   | Preserved safely in rules object                 |
| Malformed fields       | Warning logs, drop faulty field but load config |
| Legacy file fallback   | `config.yml` fallback only if `config.yaml` missing|
Sources: [src/core/project-config.ts:8-19](), [src/core/project-config.ts:41-46](), [src/core/project-config.ts:123-183](), [test/core/project-config.test.ts:60-79]()

---

# Summary

The project configuration file `openspec/config.yaml` is a foundational element in OpenSpec’s flexible, AI-native spec-driven development system. It codifies project schemas, global background context, artifact rules, operation guidance, and store references with resilient parsing and Zod validation.

Sources: [src/core/project-config.ts:1-255](), [test/core/project-config.test.ts:1-183]()

---

# Page: Global Configuration and Profiles

# Global Configuration and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/changes/archive/2025-12-20-add-global-config-dir/design.md](openspec/changes/archive/2025-12-20-add-global-config-dir/design.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md](openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md](openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md](openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md)
- [src/commands/config.ts](src/commands/config.ts)
- [src/core/config-schema.ts](src/core/config-schema.ts)
- [src/core/global-config.ts](src/core/global-config.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/core/profiles.ts](src/core/profiles.ts)
- [test/commands/config-edit.test.ts](test/commands/config-edit.test.ts)
- [test/commands/config-profile.test.ts](test/commands/config-profile.test.ts)
- [test/commands/config.test.ts](test/commands/config.test.ts)
- [test/core/config-schema.test.ts](test/core/config-schema.test.ts)
- [test/core/global-config.test.ts](test/core/global-config.test.ts)
- [test/core/profiles.test.ts](test/core/profiles.test.ts)

</details>



## Purpose and Scope

This document details OpenSpec's global configuration system centered at `~/.config/openspec/config.json`. The global config governs user-level preferences including workflow profiles (`core` or `custom`), delivery modes (`skills`, `commands`, or `both`), telemetry settings, and active workflows selection. Drift detection ensures installed project artifacts remain consistent with global config. The system supports schema evolution, resilient parsing, and preserves unknown config fields to maintain forward compatibility.

This page focuses exclusively on user-level global configuration and the profiles system. For project-level configuration, see [src/core/config.ts](). Schema resolution at runtime is covered in [src/core/global-config.ts]().

Sources: [src/core/global-config.ts:1-42](), [src/core/config.ts:1-26]()

---

## Configuration File Location

### File Path Resolution

OpenSpec follows the XDG Base Directory Specification with platform-specific fallbacks to determine the global config path via `getGlobalConfigPath()`:

- If the environment variable `XDG_CONFIG_HOME` is set on any platform, the config directory is at `$XDG_CONFIG_HOME/openspec/`.
- On Unix-like systems (Linux/macOS) without `XDG_CONFIG_HOME`, the default is `~/.config/openspec/`.
- On Windows, if `XDG_CONFIG_HOME` is unset, the default is `%APPDATA%\openspec\`.

The config file name is always `config.json`.

```mermaid
graph TB
    GetPath["getGlobalConfigPath()"]
    CheckXDG["XDG_CONFIG_HOME environment variable set?"]
    UseXDG["$XDG_CONFIG_HOME/openspec/"]
    PlatformCheck["Is platform Windows?"]
    UseWin["%APPDATA%\\openspec\\"]
    UseUnix["~/.config/openspec/"]
    ConfigPath["config.json"]
    
    GetPath --> CheckXDG
    CheckXDG -->|"Yes"| UseXDG
    CheckXDG -->|"No"| PlatformCheck
    PlatformCheck -->|"Yes"| UseWin
    PlatformCheck -->|"No"| UseUnix
    UseXDG --> ConfigPath
    UseWin --> ConfigPath
    UseUnix --> ConfigPath
```
*Figure 7.2.1: XDG Base Directory resolution path for `getGlobalConfigPath()` inside `src/core/global-config.ts`.*

Sources: [src/core/global-config.ts:56-77](), [src/core/global-config.ts:126-130](), [test/core/global-config.test.ts:54-96]()

| Platform       | Default Path                         |
|----------------|------------------------------------|
| Linux/macOS    | `~/.config/openspec/config.json`    |
| Windows        | `%APPDATA%\openspec\config.json`    |
| Any (custom)   | `$XDG_CONFIG_HOME/openspec/config.json` |

Sources: [src/core/global-config.ts:56-77](), [src/core/global-config.ts:126-130]()

---

## Configuration Structure

The global configuration is stored as JSON and accessed via the `GlobalConfig` interface, validated and parsed with the Zod schema `GlobalConfigSchema` for forward compatibility.

### Fields

| Field          | Type                  | Default    | Description                                  |
|----------------|-----------------------|------------|----------------------------------------------|
| `featureFlags` | `Record<string, boolean>` | `{}`       | Experimental feature toggles                  |
| `profile`      | `'core'` or `'custom'` | `'core'`   | Workflow profile determining active workflows |
| `delivery`     | `'both'`, `'skills'`, or `'commands'` | `'skills'` | Mode controlling delivery of artifacts         |
| `workflows`    | `string[] \| undefined`| `undefined`| List of workflows enabled (used for `'custom'` profile) |
| `defaultStore` | `string \| undefined`  | `undefined`| Machine-level fallback store ID for root resolution |
| `telemetry`    | `TelemetryConfig \| undefined` | `undefined`| Anonymous usage analytics and user consent        |
| `openers`      | `unknown`              | `undefined`| IDE workset opener configuration              |

Sources: [src/core/global-config.ts:25-43](), [src/core/config-schema.ts:7-43]()

### Type Definitions

```typescript
export type Profile = 'core' | 'custom';
export type Delivery = 'both' | 'skills' | 'commands';

export interface TelemetryConfig {
  enabled?: boolean; // Opt-out: false disables telemetry, unset or true enables
  anonymousId?: string; // Random UUID for anonymous tracking
  noticeSeen?: boolean; // User has seen first-run telemetry notice
}

export interface GlobalConfig {
  featureFlags?: Record<string, boolean>;
  profile?: Profile;
  delivery?: Delivery;
  workflows?: string[];
  defaultStore?: string;
  telemetry?: TelemetryConfig;
  openers?: unknown;
}
```

Sources: [src/core/global-config.ts:11-43]()

---

## Profile System

### Profile Types

The profile system controls **which** workflows are installed for the user. Delivery modes control **how** these workflows are delivered (via generated skills, commands, or both).

#### Core Profile

The `core` profile activates a fixed set of six standard workflows (`CORE_WORKFLOWS`), designed to provide a streamlined, fully-supported workflow set for most users.

| Workflow ID | Purpose                                    |
|-------------|--------------------------------------------|
| `propose`   | One-step proposal creating change + planning artifacts |
| `explore`   | Investigation and thinking phase           |
| `apply`     | Implementation phase                       |
| `update`    | Revising existing artifacts                |
| `sync`      | Applying deltas without archiving          |
| `archive`   | Completing and archiving changes           |

This profile provides uniform behavior across tools and ensures stability.

#### Custom Profile

The `custom` profile allows arbitrary selection of any subset of available workflows (`ALL_WORKFLOWS`) including extended ones. If the selected workflows do not exactly match the `core` profile workflows, the profile is automatically considered `custom`.

Custom profiles automatically include `sync` via `getProfileWorkflows()` whenever `archive` or `bulk-archive` are selected due to dependency ordering requirements.

Sources: [src/core/profiles.ts:1-40](), [src/core/profiles.ts:43-64]()

---

### Profile Resolution Logic

The function `getProfileWorkflows(profile, customWorkflows?)` returns the active workflow list based on profile:

```mermaid
graph TD
    getPW["getProfileWorkflows(profile, customWorkflows?)"]
    checkCore["profile === 'core'?"]
    returnCore["Return CORE_WORKFLOWS"]
    returnCustom["Return customWorkflows with sync dependency added if needed"]

    getPW --> checkCore
    checkCore -->|Yes| returnCore
    checkCore -->|No| returnCustom
```
*Figure 7.2.2: Workflow resolution mapping inside `src/core/profiles.ts`.*

Sources: [src/core/profiles.ts:43-64]()

- For `core`, the fixed `CORE_WORKFLOWS` list is returned.
- For `custom`, the provided workflows are returned with `sync` injected before `archive` or `bulk-archive` if not present.

Sources: [src/core/profiles.ts:43-64]()

---

## Delivery Modes

Delivery modes control **how** workflows are delivered to AI tools, affecting which artifacts are generated:

| Delivery Mode | Skills Generated | Commands Generated |
|---------------|------------------|--------------------|
| `both`        | Yes              | Yes                |
| `skills`      | Yes              | No                 |
| `commands`    | No               | Yes                |

This is configured at the global level and guides artifact generation during `init` and `update`.

Sources: [src/core/global-config.ts:12-13]()

---

## Workflows Array

The `workflows` field is an optional array of workflow IDs used only by the `custom` profile. When set, it explicitly defines which workflows are enabled and installed.

- If undefined or empty, this defaults to an empty array or `core` workflows depending on profile.
- The `workflows` list is validated against known workflow IDs.
- Modifying the workflows array via CLI or config file triggers migration or update of installed skill/command artifacts accordingly.

Sources: [src/core/global-config.ts:29](), [src/commands/config.ts:25-30]()

---

## Profile Sync and Configuration Drift Detection

OpenSpec implements automatic detection of configuration drift between the user’s global config and currently installed project artifact files (skills and commands). This ensures that the artifacts on disk match the selected profile, delivery mode, and workflows.

### Drift Detection Data Flow

```mermaid
graph LR
    subgraph "User Preferences"
        GC["GlobalConfig (profile, delivery, workflows)"]
    end
    
    subgraph "Code Entity Space"
        GGC["getGlobalConfig()"]
        GPW["getProfileWorkflows(profile, workflows)"]
        HPCD["hasProjectConfigDrift(projectPath, workflows, delivery)"]
    end
    
    subgraph "Persistence Layer"
        JSON["config.json"]
        ART["Project Artifact Files on Disk"]
    end
    
    JSON --> GGC
    GGC --> GC
    GC --> GPW
    GPW --> HPCD
    HPCD -.-> ART
```
*Figure 7.2.3: Data flow bridging `getGlobalConfig()` in `src/core/global-config.ts` and project drift evaluation.*

Sources: [src/core/global-config.ts:143-190](), [src/commands/config.ts:1-200]()

This flow ensures that the system can detect when installed workflows or delivery artifacts on disk diverge from the user's configured preferences.

Sources: [src/core/global-config.ts:143-190]()

---

## Configuration Management and CLI Integration

### Core Functions

- `getGlobalConfig()` loads and merges config with defaults, performing schema evolution.
- `saveGlobalConfig(config)` writes config JSON with directory creation if needed.
- `getGlobalDataDir()` provides a platform-appropriate path for auxiliary global data, e.g., schema overrides.

Sources: [src/core/global-config.ts:58-190]()

### Editing Configuration

The command `openspec config edit` opens the config file in the user's preferred editor by reading the `EDITOR` or `VISUAL` environment variables. The editor command line is parsed safely without shell expansions via `splitEditorCommand()`, supporting quoted arguments and paths with spaces.

Internally, `spawnEditor(editor: string, filePath: string)` starts the process using `cross-spawn`:

```typescript
loadSpawn()(program, [...args, filePath], { stdio: 'inherit', shell: false });
```

This avoids shell injection risks and handles complex editor invocations.

Sources: [src/commands/config.ts:37-121]()

### Config Key Validation

Setting config keys enforces safety by validating nested key paths via `validateConfigKeyPath()` and disallowing unsafe keys like `__proto__` or `constructor`. Values are coerced via `coerceValue()` and validated against the configuration schema before saving.

```mermaid
graph TD
    USER["CLI: openspec config set profile custom"]
    VALIDATE["validateConfigKeyPath('profile')"]
    COERCE["coerceValue('custom')"]
    SET["setNestedValue(config, 'profile', value)"]
    SAVE["saveGlobalConfig(config)"]
    FILE["config.json"]

    USER --> VALIDATE
    VALIDATE --> COERCE
    COERCE --> SET
    SET --> SAVE
    SAVE --> FILE
```
*Figure 7.2.4: Execution path for configuration mutations using `validateConfigKeyPath`, `coerceValue`, and `saveGlobalConfig`.*

Sources: [src/commands/config.ts:1-20](), [src/core/config-schema.ts:88-130]()

---

# Summary Diagram: Global Config to Profile to Workflows

```mermaid
graph TD
    GC[/"GlobalConfig (src/core/global-config.ts)"/]
    PROFILE[/"Profile ('core' | 'custom')"/]
    DELIVERY[/"Delivery ('both'|'skills'|'commands')"/]
    WF_SELECTION["workflows: string[] (optional)"]
    PROFILE_SYS[/"Profile System (src/core/profiles.ts)"/]
    WF_RESOLVED["Resolved Workflows (CORE_WORKFLOWS or custom with sync)"]
    DRIFT[/"Drift Detection (src/core/global-config.ts)"/]
    ARTIFACTS["Project Artifacts (skills/commands)"]

    GC --> PROFILE
    GC --> DELIVERY
    GC --> WF_SELECTION

    PROFILE & WF_SELECTION --> PROFILE_SYS
    PROFILE_SYS --> WF_RESOLVED
    WF_RESOLVED & DELIVERY --> DRIFT
    DRIFT -.-> ARTIFACTS
```
*Figure 7.2.5: Architecture mapping global configuration parameters through workflow resolution and project drift boundaries.*

Sources: [src/core/global-config.ts:1-43](), [src/core/profiles.ts:43-64](), [src/commands/config.ts:1-50]()

---

# References

- `src/core/global-config.ts` — Global config loading, saving, path resolution, default config  
- `src/core/profiles.ts` — Definition of core and custom profiles and workflows  
- `src/commands/config.ts` — CLI commands managing global config, profile editing, and validation  
- `src/core/config-schema.ts` — Zod schemas for config validation and coercion  
- Test suites validating config behavior and profile drift detection

---

# Page: Schema Resolution

# Schema Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/changes/archive/2026-01-09-add-posthog-analytics/.openspec.yaml](openspec/changes/archive/2026-01-09-add-posthog-analytics/.openspec.yaml)
- [openspec/changes/archive/2026-01-09-add-posthog-analytics/design.md](openspec/changes/archive/2026-01-09-add-posthog-analytics/design.md)
- [openspec/changes/archive/2026-01-09-add-posthog-analytics/proposal.md](openspec/changes/archive/2026-01-09-add-posthog-analytics/proposal.md)
- [openspec/changes/archive/2026-01-09-add-posthog-analytics/specs/global-config/spec.md](openspec/changes/archive/2026-01-09-add-posthog-analytics/specs/global-config/spec.md)
- [openspec/changes/archive/2026-01-09-add-posthog-analytics/specs/telemetry/spec.md](openspec/changes/archive/2026-01-09-add-posthog-analytics/specs/telemetry/spec.md)
- [openspec/changes/archive/2026-01-09-add-posthog-analytics/tasks.md](openspec/changes/archive/2026-01-09-add-posthog-analytics/tasks.md)
- [openspec/specs/global-config/spec.md](openspec/specs/global-config/spec.md)
- [openspec/specs/schema-resolution/spec.md](openspec/specs/schema-resolution/spec.md)
- [openspec/specs/telemetry/spec.md](openspec/specs/telemetry/spec.md)
- [src/commands/schema.ts](src/commands/schema.ts)
- [src/commands/workflow/new-change.ts](src/commands/workflow/new-change.ts)
- [src/commands/workflow/templates.ts](src/commands/workflow/templates.ts)
- [src/core/artifact-graph/index.ts](src/core/artifact-graph/index.ts)
- [src/core/artifact-graph/resolver.ts](src/core/artifact-graph/resolver.ts)
- [src/core/artifact-graph/types.ts](src/core/artifact-graph/types.ts)
- [src/core/completions/completion-provider.ts](src/core/completions/completion-provider.ts)
- [test/cli-e2e/startup-modules.test.ts](test/cli-e2e/startup-modules.test.ts)
- [test/commands/schema-fork-fidelity.test.ts](test/commands/schema-fork-fidelity.test.ts)
- [test/commands/schema.test.ts](test/commands/schema.test.ts)
- [test/core/artifact-graph/resolver.test.ts](test/core/artifact-graph/resolver.test.ts)
- [test/core/cli-is-json-run.test.ts](test/core/cli-is-json-run.test.ts)
- [test/core/completions/generators/zsh-generator.test.ts](test/core/completions/generators/zsh-generator.test.ts)

</details>



## Purpose and Scope

Schema resolution determines the workflow schema OpenSpec uses to drive automation, artifact generation, and validation for a change. This page explains the technical architecture of OpenSpec's schema resolution mechanism, detailing the **resolution hierarchy** for selecting the schema name and the tiered **search paths** for locating schema files on disk.

Sources: `openspec/specs/schema-resolution/spec.md:1-5]()`

---

## Resolution Hierarchy

OpenSpec uses a 4-tier precedence hierarchy to determine which schema governs a command or a change. Each tier overrides any lower tiers `[openspec/specs/schema-resolution/spec.md:111-113]().`

| Tier | Source | Description |
|---|---|---|
| 1 | CLI flag (`--schema`) | Explicit schema name passed directly on the CLI overrides all others `[openspec/specs/schema-resolution/spec.md:113-118]()`. |
| 2 | Change metadata (`.openspec.yaml`) | The schema name bound in the change metadata file within a change directory `[openspec/specs/schema-resolution/spec.md:119-122]()`. |
| 3 | Project config (`openspec/config.yaml`) | Default schema defined in the project's config file `[src/commands/workflow/new-change.ts:155-156](), [openspec/specs/schema-resolution/spec.md:123-126]()`. |
| 4 | Hardcoded default (`spec-driven`) | The built-in fallback schema when no other specification is found `[openspec/specs/schema-resolution/spec.md:127-130]()`. |

Sources: `src/commands/workflow/new-change.ts:155-156](), openspec/specs/schema-resolution/spec.md:111-130()`

### Resolution Precedence Diagram

Title: "Schema Resolution Hierarchy and Code Entities"

```mermaid
flowchart TD
    Start["SchemaResolutionRequest"]
    T1{"CliFlag<br/>(--schema)"}
    T2{"ChangeMetadata<br/>(.openspec.yaml)"}
    T3{"ProjectConfig<br/>(config.yaml)"}
    T4["HardcodedDefault<br/>('spec-driven')"]
    
    Resolved["ResolvedSchemaName"]
    
    Start --> T1
    T1 -->|"Provided"| Resolved
    T1 -->|"Not provided"| T2
    T2 -->|"Bound in metadata"| Resolved
    T2 -->|"Missing metadata"| T3
    T3 -->|"Defined in config"| Resolved
    T3 -->|"No config entry"| T4
    T4 --> Resolved

    subgraph Code_Entity_Space ["Code Entity Space"]
        newChangeCommand["newChangeCommand()"]
        readProjectConfig["readProjectConfig()"]
        ProjectConfigSchema["ProjectConfigSchema"]
    end

    T1 -.-> newChangeCommand
    T2 -.-> newChangeCommand
    T3 -.-> readProjectConfig
    T3 -.-> ProjectConfigSchema
    T4 -.-> newChangeCommand
```

Sources: `src/commands/workflow/new-change.ts:155-156](), openspec/specs/schema-resolution/spec.md:111-130()`

---

## Search Path

Once the schema name is determined, OpenSpec locates schema files on disk following a 3-tier search path relative to the authoritative OpenSpec root `[src/core/artifact-graph/resolver.ts:147-184](), [openspec/specs/schema-resolution/spec.md:8-41]()`. Schema names are normalized by stripping `.yaml` or `.yml` extensions `[test/core/artifact-graph/resolver.test.ts:105-117]()`.

The search path prioritizes:
1. **Project-local schemas**: `<projectRoot>/openspec/schemas/<schema-name>/schema.yaml` `[src/core/artifact-graph/resolver.ts:57-59](), [openspec/specs/schema-resolution/spec.md:10-12]()`.
2. **User override schemas**: `${XDG_DATA_HOME}/openspec/schemas/<schema-name>/schema.yaml` `[src/core/artifact-graph/resolver.ts:48-50](), [openspec/specs/schema-resolution/spec.md:24-28]()`.
3. **Package built-in schemas**: `<packageRoot>/schemas/<schema-name>/schema.yaml` `[src/core/artifact-graph/resolver.ts:38-43](), [openspec/specs/schema-resolution/spec.md:30-35]()`.

Sources: `src/core/artifact-graph/resolver.ts:38-59](), test/core/artifact-graph/resolver.test.ts:105-117](), openspec/specs/schema-resolution/spec.md:8-41()`

### Search Order Diagram

Title: "Schema Search Path and Resolution Functions"

```mermaid
flowchart LR
    SchemaName["SchemaName<br/>(e.g., 'spec-driven')"]
    
    Search1["1. getProjectSchemasDir(root)<br/>{root}/openspec/schemas/{name}/"]
    Search2["2. getUserSchemasDir()<br/>XDG_DATA_HOME/openspec/schemas/{name}/"]
    Search3["3. getPackageSchemasDir()<br/>package/schemas/{name}/"]
    
    Check1{{"fs.existsSync<br/>schema.yaml?"}}
    Check2{{"fs.existsSync<br/>schema.yaml?"}}
    Check3{{"fs.existsSync<br/>schema.yaml?"}}
    
    Found["SchemaLocated"]
    NotFound["SchemaNotFound<br/>(Error)"]
    
    SchemaName --> Search1
    Search1 --> Check1
    Check1 -->|"Yes"| Found
    Check1 -->|"No"| Search2
    Search2 --> Check2
    Check2 -->|"Yes"| Found
    Check2 -->|"No"| Search3
    Search3 --> Check3
    Check3 -->|"Yes"| Found
    Check3 -->|"No"| NotFound

    subgraph Code_Entities ["Code Entity Space"]
        getSchemaDir_Func["getSchemaDir()"]
        resolveSchema_Func["resolveSchema()"]
        listSchemas_Func["listSchemas()"]
    end

    SchemaName -.-> resolveSchema_Func
    resolveSchema_Func -.-> getSchemaDir_Func
    listSchemas_Func -.-> getSchemaDir_Func
```

Sources: `src/core/artifact-graph/resolver.ts:38-184()`

---

## Shadowing and Introspection

When a schema name exists in multiple locations, higher-precedence directories shadow lower-precedence ones `[src/commands/schema.ts:98-121]()`. 

OpenSpec provides programmatic and CLI introspection to inspect these locations:
- `getSchemaResolution(name, projectRoot)` returns the active location along with an array of shadowed sources `[src/commands/schema.ts:98-121]()`.
- `checkAllLocations(name, projectRoot)` evaluates project, user, and package tiers for existence `[src/commands/schema.ts:59-93]()`.

Sources: `src/commands/schema.ts:59-121()`

---

## Schema Validation

Before utilization, schemas undergo comprehensive validation via `validateSchema()` and `parseSchema()` `[src/commands/schema.ts:145-204]()`. The checks include:
1. **Structural Validation**: YAML content validated against `SchemaYamlSchema` `[src/core/artifact-graph/types.ts:49-64]()`.
2. **Template File Existence**: Confirms all referenced artifacts point to readable template files within the schema's `templates/` directory `[src/commands/schema.ts:205-220]()`.
3. **Boundary Safety**: Ensures template paths do not escape the schema directory via path traversal `[src/commands/schema.ts:222-230]()`.
4. **Dependency Graph Integrity**: Validates artifact uniqueness, requirement references, and cycle prevention `[src/core/artifact-graph/types.ts:25-27](), [src/commands/schema.ts:233-237]()`.

Sources: `src/commands/schema.ts:145-245](), src/core/artifact-graph/types.ts:25-64()`

---

## Code Entity Reference

| Entity Name | File Location | Role / Purpose |
|---|---|---|
| `getSchemaDir()` | `src/core/artifact-graph/resolver.ts:147-184` | Resolves a schema name across the 3-tier search path |
| `getProjectSchemasDir()` | `src/core/artifact-graph/resolver.ts:57-59` | Returns project-local schemas directory path |
| `getUserSchemasDir()` | `src/core/artifact-graph/resolver.ts:48-50` | Returns user override schemas directory path |
| `getPackageSchemasDir()` | `src/core/artifact-graph/resolver.ts:38-43` | Returns package built-in schemas directory path |
| `getSchemaResolution()` | `src/commands/schema.ts:98-121` | Inspects schema resolution status and shadow hierarchy |
| `validateSchema()` | `src/commands/schema.ts:145-248` | Validates schema structure, templates, and boundaries |
| `parseSchema()` | `src/core/artifact-graph/schema.ts:23-48` | Parses schema YAML against Zod specifications |

Sources: `src/commands/schema.ts:59-248](), src/core/artifact-graph/resolver.ts:38-184()`

---

# Page: Migration and Legacy Cleanup

# Migration and Legacy Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs-lab/customize/profiles.md](docs-lab/customize/profiles.md)
- [docs-lab/help/legacy/migration.md](docs-lab/help/legacy/migration.md)
- [docs-lab/start/setup.md](docs-lab/start/setup.md)
- [scripts/capture-released-fingerprints.mjs](scripts/capture-released-fingerprints.mjs)
- [src/core/legacy-cleanup.ts](src/core/legacy-cleanup.ts)
- [test/core/legacy-cleanup.test.ts](test/core/legacy-cleanup.test.ts)
- [test/setup-docs-claims.test.ts](test/setup-docs-claims.test.ts)
- [test/upgrade-to-2-docs-claims.test.ts](test/upgrade-to-2-docs-claims.test.ts)

</details>



This page documents the one-time migration system that transitions existing OpenSpec projects to the profile-based workflow system, alongside the legacy cleanup mechanisms that detect and remove outdated artifacts from pre-v1.0 OpenSpec installations.

For information about profile configuration after migration, see [7.2 Global Configuration and Profiles](). For schema resolution and workflow definitions, see [4.6 Schema-Driven Workflows]().

---

## Overview

OpenSpec includes two separate but related upgrade systems implemented in the core engine:

1. **Migration System**: A one-time automatic upgrade triggered when an existing OpenSpec project lacks a profile configuration (`profile` field in `config.yaml`). It detects installed workflows using `scanInstalledWorkflows()`, preserves the current setup by setting `profile: custom`, and handles rebranding or relocation of legacy tool directories via `migrateLegacyToolDirs()` [src/core/migration.ts:22-131]().  
2. **Legacy Cleanup System**: Detects legacy OpenSpec artifacts from prior versions (< v1.0) such as old command structures (`LEGACY_SLASH_COMMAND_PATHS`), deprecated files (`LEGACY_CONFIG_FILES`), or embedded OpenSpec marker blocks (`OPENSPEC_MARKERS`), sanitizing or removing them via `cleanupLegacyArtifacts()` while preserving user content outside managed blocks [src/core/legacy-cleanup.ts:1-143]().

Both systems execute automatically during the `openspec init` and `openspec update` CLI commands if legacy artifacts or missing profile configurations are detected [src/core/init.ts:114-122](), [src/core/update.ts:92-95]().

### Data Flow and Code Entity Execution

Title: OpenSpec Upgrade and Cleanup Dispatch Flow

```mermaid
flowchart TB
  InitUpdateCmd["CLI: openspec init / openspec update"] --> DetectLegacy["detectLegacyArtifacts(projectPath)"]
  DetectLegacy --> HasLegacy{{"Has Legacy Artifacts?"}}
  HasLegacy -->|Yes| UserConfirm["Prompt User / Check --force"]
  UserConfirm -->|Accepted| Cleanup["cleanupLegacyArtifacts(projectPath, result)"]
  Cleanup --> SetupSkills["Set up skill-based workflows"]
  HasLegacy -->|No| DetectProfile{{"Profile field in config?"}}
  DetectProfile -->|No| Migrate["migrateIfNeeded(projectPath, tools)"]
  DetectProfile -->|Yes| SetupSkills
  Migrate --> SetupSkills
```

Sources: [src/core/legacy-cleanup.ts:1-143](), [src/core/migration.ts:1-131](), [src/core/init.ts:114-122](), [src/core/update.ts:92-95]()

---

## Migration System

### Purpose and Trigger Conditions

The migration module (`src/core/migration.ts`) runs automatically when:
- The global or project OpenSpec config file exists but lacks the `profile` field [src/core/migration.ts:87-91]().
- The project contains installed workflow files for AI coding assistants [src/core/migration.ts:69-85]().
- Triggered by `init` or `update` CLI execution [src/core/init.ts:121-121](), [src/core/update.ts:95-95]().

When triggered, `migrateIfNeeded()` performs feature detection across registered tool adapters using `CommandAdapterRegistry`, creates a `custom` profile configuration, and updates `config.yaml` [src/core/migration.ts:92-131]().

Sources: [src/core/migration.ts:22-131](), [src/core/init.ts:121-121](), [src/core/update.ts:95-95]()

### Detection and Inference Logic

The migration process scans project directories for workflow files matching `ALL_WORKFLOWS` and infers the active delivery mode (`skills`, `commands`, or `both`) [src/core/migration.ts:69-85]().

Title: Migration Scanning and Inference Code Entities

```mermaid
graph TB
    Start["migrateIfNeeded(projectPath, tools)"] --> ReadConfig["Read project config from disk"]
    ReadConfig --> CheckProfile{"rawConfig.profile defined?"}
    CheckProfile -->|"undefined"| Scan["scanInstalledWorkflows(projectPath, tools)"]
    CheckProfile -->|"defined"| NoOp["Return early (No-op)"]

    Scan --> ScanSkills["Scan .{tool}/skills/ for SKILL.md"]
    Scan --> ScanCommands["Query CommandAdapterRegistry for getFilePath()"]
    ScanSkills --> CheckFs["Check fs.existsSync()"]
    ScanCommands --> CheckFs
    CheckFs --> BuildSet["Aggregate matches into Set<WorkflowId>"]

    BuildSet --> CheckLen{"workflows.size > 0"}
    CheckLen -->|"Yes"| Infer["inferDelivery(rawConfig, workflows)"]
    CheckLen -->|"No"| NoOp

    Infer --> Save["Save custom profile + workflows to openspec/config.yaml"]
    Save --> Log["Display migration message"]
```

Sources: [src/core/migration.ts:22-131](), [src/core/command-generation/registry.ts:41-109]()

### Tool Rebranding and Directory Relocation

Migration also updates tool directory structures when tools undergo renames, managed by `migrateLegacyToolDirs()` [src/core/migration.ts:147-153](). For example, old `.kimi` directories are migrated to `.kimi-code`, and legacy prompt paths are updated.

Sources: [src/core/migration.ts:44-56](), [src/core/migration.ts:147-153]()

---

## Legacy Cleanup System

### Artifact Detection

The legacy cleanup module (`src/core/legacy-cleanup.ts`) detects several categories of obsolete artifacts:
1. **Legacy Config Files**: Root-level files listed in `LEGACY_CONFIG_FILES` (such as `CLAUDE.md`, `CLINE.md`, `CODEBUDDY.md`) containing `OPENSPEC_MARKERS` (`<!-- OPENSPEC:START -->` / `<!-- OPENSPEC:END -->`) [src/core/legacy-cleanup.ts:18-28]().
2. **Legacy Slash Command Directories**: Folders specified in `LEGACY_SLASH_COMMAND_PATHS` (such as `.claude/commands/openspec/`) [src/core/legacy-cleanup.ts:46-95]().
3. **Legacy Kilo Code Workflows**: Outdated files under `.kilocode/workflows/` [src/core/legacy-cleanup.ts:34-39]().
4. **Internal Structure Files**: `openspec/AGENTS.md` and legacy `openspec/project.md` [openspec/specs/legacy-cleanup/spec.md:43-49]().

Detection is executed via `detectLegacyArtifacts()`, which inspects the filesystem and returns a structured detection report [src/core/legacy-cleanup.ts:285-333]().

Sources: [src/core/legacy-cleanup.ts:18-138](), [openspec/specs/legacy-cleanup/spec.md:7-49]()

### Surgical Removal and Marker Sanitization

When cleaning root-level configuration files, `removeMarkerBlock()` isolates and removes only the OpenSpec marker blocks while preserving user content before and after the block [src/core/legacy-cleanup.ts:11-12](). If a configuration file contains *only* OpenSpec content, the file is preserved (not deleted) but emptied or stripped of markers [openspec/specs/legacy-cleanup/spec.md:85-90]().

Shared skill roots are reconciled using ownership markers (`reconcileSharedSkillTargets`) to prevent conflicting writes between different AI coding assistants [src/core/shared-skill-target.ts:6-146]().

Title: Legacy Cleanup State Machine and Execution Flow

```mermaid
stateDiagram-v2
    [*] --> detectLegacyArtifacts
    detectLegacyArtifacts --> CheckFound: "Inspect fs for LEGACY_CONFIG_FILES & LEGACY_SLASH_COMMAND_PATHS"
    
    CheckFound --> Noop: "hasLegacyArtifacts = false"
    CheckFound --> Prompt: "hasLegacyArtifacts = true"
    
    Prompt --> AbortNonInteractive: "CI mode or --no-interactive"
    Prompt --> PerformCleanup: "User confirms OR --force flag passed"
    
    PerformCleanup --> removeMarkerBlock: "Sanitize root config files"
    PerformCleanup --> DeleteDirs: "Remove legacy command directories"
    PerformCleanup --> DeleteFiles: "Delete legacy openspec-*.md files"
    
    removeMarkerBlock --> ReportSummary: "generate formatCleanupSummary()"
    DeleteDirs --> ReportSummary
    DeleteFiles --> ReportSummary
    
    ReportSummary --> [*]
    AbortNonInteractive --> [*]
    Noop --> [*]
```

Sources: [src/core/legacy-cleanup.ts:1-143](), [test/core/legacy-cleanup.test.ts:1-202]()

---

## Profile Inference and Upgrade Path

Post-migration and cleanup:
- `openspec/config.yaml` controls all active workflows and delivery modes [docs-lab/start/setup.md:53-74]().
- If `openspec/project.md` is detected on disk, cleanup preserves it and invokes `formatProjectMdMigrationHint()` to instruct users to migrate project-wide context into `config.yaml`'s `context:` field [docs-lab/start/setup.md:37-51](), [openspec/specs/legacy-cleanup/spec.md:121-135]().

Sources: [docs-lab/start/setup.md:37-51](), [openspec/specs/legacy-cleanup/spec.md:121-135]()

---

## Code Entity Mapping

The relationship between the natural language migration requirements and the underlying TypeScript modules is defined below.

Title: Migration and Legacy Cleanup Code Entity Architecture

```mermaid
classDiagram
    class LegacyCleanupModule {
        +detectLegacyArtifacts(projectPath)
        +cleanupLegacyArtifacts(projectPath, result)
        +removeMarkerBlock(content)
        +hasOpenSpecMarkers(content)
        +isOnlyOpenSpecContent(content)
    }
    class MigrationModule {
        +migrateIfNeeded(projectPath, tools)
        +scanInstalledWorkflows(projectPath, tools)
        +inferDelivery(rawConfig, workflows)
        +migrateLegacyToolDirs(projectPath, toolIds)
    }
    class CommandAdapterRegistry {
        +get(toolId)
        +getAll()
    }
    class FileSystemUtils {
        +removeMarkerBlock(content)
        +fileExists(filePath)
    }

    MigrationModule ..> CommandAdapterRegistry : "Queries adapter paths"
    MigrationModule ..> LegacyCleanupModule : "Invokes artifact detection helpers"
    LegacyCleanupModule ..> FileSystemUtils : "Performs atomic file updates"
```

- **`LegacyCleanupModule`** (`src/core/legacy-cleanup.ts`): Functions for scanning legacy configuration files, surgical marker removal, and directory cleanup [src/core/legacy-cleanup.ts:1-143]().
- **`MigrationModule`** (`src/core/migration.ts`): Orchestrates config schema updates, workflow scanning, and profile inference [src/core/migration.ts:1-131]().
- **`CommandAdapterRegistry`** (`src/core/command-generation/registry.ts`): Provides tool command surface mappings during workflow feature scanning [src/core/command-generation/registry.ts:41-109]().
- **`FileSystemUtils`** (`src/utils/file-system.ts`): Provides robust file system primitives for safe mutations [src/utils/file-system.ts:1-85]().

Sources: [src/core/legacy-cleanup.ts:18-138](), [src/core/migration.ts:1-131](), [src/core/command-generation/registry.ts:41-109](), [src/utils/file-system.ts:1-85]()

---

## Command Reference Transformations During Migration

OpenSpec adapts canonical slash command references to tool-specific syntax variants via reference transformers during updates and migrations:
- Standard tools use `/opsx-<command>` [src/utils/command-references.ts:38-47]().
- Amazon Q maps to `@opsx-<command>` [src/utils/command-references.ts:157-166]().
- Kimi Code maps to `/skill:openspec-<command>` [src/utils/command-references.ts:38-47]().

Sources: [src/utils/command-references.ts:38-47](), [src/utils/command-references.ts:157-166]()

---

# Page: Multi-Language Support

# Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/customize/project-config.md](docs-lab/customize/project-config.md)
- [docs-lab/reference/configuration/config-json.md](docs-lab/reference/configuration/config-json.md)
- [docs-lab/reference/configuration/config-yaml.md](docs-lab/reference/configuration/config-yaml.md)
- [docs-lab/reference/configuration/index.md](docs-lab/reference/configuration/index.md)
- [docs-lab/reference/glossary.md](docs-lab/reference/glossary.md)
- [docs/customization.md](docs/customization.md)
- [openspec/specs/config-loading/spec.md](openspec/specs/config-loading/spec.md)
- [src/core/config-prompts.ts](src/core/config-prompts.ts)
- [src/core/project-config.ts](src/core/project-config.ts)
- [test/commands/validate-unparseable-config.test.ts](test/commands/validate-unparseable-config.test.ts)
- [test/core/config-prompts.test.ts](test/core/config-prompts.test.ts)
- [test/core/project-config.test.ts](test/core/project-config.test.ts)

</details>



OpenSpec enables the generation of planning artifacts—such as proposals, specifications, designs, and tasks—in languages other than English. This is accomplished by injecting natural language instructions into AI prompts via the project configuration's `context` and `rules` fields and through runtime CLI options [src/core/project-config.ts:34-88](), [src/core/config-prompts.ts:16-33](). This architecture harnesses the AI's multilingual capabilities, ensuring generated artifacts conform to the requested language while preserving critical OpenSpec structural keywords and technical terms in English for parser compatibility.

Sources: [src/core/project-config.ts:34-88](), [src/core/config-prompts.ts:16-33]()

---

## Configuration Mechanism

Multi-language support operates through the **Instruction Enrichment Pipeline**, where key components handle configuration parsing and prompt assembly:

- **Project Configuration (`openspec/config.yaml`):** Stores project-level `context` and artifact-specific `rules` that convey language preferences and localization instructions to the AI agent [src/core/project-config.ts:34-55]().
- **Configuration Parsing (`readProjectConfig()`):** Reads and validates the project configuration using `ProjectConfigSchema`, ensuring resilient field-by-field parsing of language directives and rules [src/core/project-config.ts:34-88]().
- **Input Loading (`loadOperationInputs()`):** Extracts project context and operation guidance to inject into instruction generation routines [src/core/project-config.ts:106-121]().

### Data Flow: Natural Language Space to Code Entity Space

```mermaid
flowchart TD
    title "Configuration Data Flow"
    subgraph Natural_Language_Space ["Natural Language Space"]
        ConfigYaml["openspec/config.yaml"]
        ProjectContext["Context & Language Rules"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ProjectConfigModule["src/core/project-config.ts"]
        ReadConfig["readProjectConfig()"]
        LoadInputs["loadOperationInputs()"]
        PromptAssembler["Instruction Assembly Engine"]
        AiPrompt["Final AI Prompt Output"]
    end

    ConfigYaml --> ProjectContext
    ProjectContext --> ReadConfig
    ReadConfig --> ProjectConfigModule
    ProjectConfigModule --> LoadInputs
    LoadInputs --> PromptAssembler
    PromptAssembler --> AiPrompt
```

This diagram illustrates how user-defined natural language directives flow from configuration files through core TypeScript parsing modules into final enriched prompts.

Sources: [src/core/project-config.ts:34-121](), [src/core/config-prompts.ts:16-33]()

---

## Configuring `config.yaml` for Localization

The recommended approach to setting a default project language is to embed explicit language instructions inside the `context` field of `openspec/config.yaml` [docs-lab/customize/project-config.md:75-88](). 

### Example: Japanese Localization

```yaml
schema: spec-driven

context: |
  Language: Japanese
  All artifacts must be written in Japanese.
  Use polite form for proposals and designs.
  Maintain English for standard technical terms such as "middleware" and "endpoint."
  Keep OpenSpec structural headings and SHALL/MUST keywords in English.

rules:
  proposal:
    - 提案の背景と目的を明確に記述してください。
  specs:
    - Use Japanese equivalent phrasing for requirements.
```

This configuration instructs the AI agent to produce localized text while retaining structural and technical fidelity.

Sources: [src/core/project-config.ts:34-55](), [docs-lab/customize/project-config.md:75-88]()

---

## Technical Term Preservation and Mapping

When generating artifacts in non-English languages, maintaining precise technical terminology is critical. Using project `rules` in conjunction with `context` controls how technical terms bridge natural language text and codebase identifiers.

### Translation Control Architecture

```mermaid
flowchart LR
    title "Translation Control Pipeline"
    subgraph Natural_Language_Space ["Natural Language Space"]
        LangContext["context: Language: German"]
        TermRule["rules: Preserve English API terms"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ConfigLoader["src/core/project-config.ts: loadOperationInputs()"]
        SpecDelta["changes/specs/spec.md"]
        DesignDoc["design.md"]
    end

    LangContext --> ConfigLoader
    TermRule --> ConfigLoader
    ConfigLoader --> SpecDelta
    ConfigLoader --> DesignDoc
```

This flow shows how configuration inputs route through `loadOperationInputs()` to guarantee that domain-specific terminology remains intact across delta specs and technical design documents.

Sources: [src/core/project-config.ts:106-121](), [docs-lab/customize/project-config.md:75-88]()

---

## CLI Integration and Runtime Options

In addition to static configuration files, workflow commands and initialization routines process explicit language parameters [src/core/project-config.ts:106-121](). When a language is specified via command-line options, the CLI dynamically formats the context string to instruct the agent on target language requirements.

- **Dynamic Context Formatting:** Appends language directives instructing the model to generate all artifacts in the target language while preserving English structural keywords [src/core/project-config.ts:106-121]().
- **Precedence:** CLI flags and runtime parameters complement project-level configuration settings loaded by `readProjectConfig()` [src/core/project-config.ts:34-88]().

Sources: [src/core/project-config.ts:34-121](), [docs-lab/customize/project-config.md:65-74]()

---

## Verification of Language Settings

To verify that multi-language instructions are correctly resolved and injected into agent prompts, developers can inspect the raw instruction output using the CLI:

```bash
openspec instructions proposal --change <change-id> --json
```

The resulting JSON output includes the combined project context, artifact rules, and built-in templates, confirming that language directives are properly registered prior to AI tool invocation.

Sources: [docs-lab/customize/project-config.md:31-57]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)

</details>



This page provides a deep dive into OpenSpec's internal architecture, design patterns, and implementation details. It covers the execution model, core subsystems, algorithms, and data structures that power the CLI, workflow engine, AI tool integration, and their interplay.

For detailed workflows and usage, see [OPSX Workflow System](#3). For complete CLI command documentation, see [CLI Reference](#6).

---

## System Layers

OpenSpec is architected as a layered system with well-defined responsibilities at each level. These layers interconnect to support extensible AI tool integration, robust command handling, and semantic specification workflows.

### System Overview Diagram

```mermaid
graph TB
    subgraph "UserInterfaceLayer"
        CLI["src/cli/index.ts"]
        AISkills["AISkills"]
    end
    
    subgraph "CommandLayer"
        CommandHandlers["src/commands/"]
        ExecutionHooks["preAction"]
    end
    
    subgraph "CoreEngineLayer"
        ArtifactGraph["ArtifactGraph"]
        Validator["Validator"]
        DeltaApplication["DeltaApplication"]
    end
    
    subgraph "AdapterLayer"
        Registry["CommandAdapterRegistry"]
    end
    
    subgraph "DataLayer"
        MarkdownParser["MarkdownParser"]
        Schemas["Schemas"]
        FileUtilities["FileUtilities"]
    end
    
    subgraph "ConfigurationLayer"
        GlobalConfig["GlobalConfig"]
        ProjectConfig["ProjectConfig"]
    end
    
    CLI -->|invokes| CommandHandlers
    AISkills -->|providePrompts| CLI
    CommandHandlers -->|hooks| ExecutionHooks
    ExecutionHooks -->|invoke| ArtifactGraph
    ExecutionHooks -->|invoke| Validator
    ExecutionHooks -->|invoke| DeltaApplication
    
    CommandHandlers --> Registry
    Validator --> Schemas
    Validator --> MarkdownParser
    DeltaApplication --> MarkdownParser
    
    ArtifactGraph --> FileUtilities
    CommandHandlers --> FileUtilities
```

For details, see [System Overview](#8.1).

Sources: [src/cli/index.ts:1-51](), [src/core/config.ts:6-10]()

---

## Command Execution Flow

OpenSpec’s CLI uses the Commander.js library to parse commands and options [src/cli/index.ts:1-4]. The architecture includes preAction and postAction hooks for global concerns such as environment variable application, telemetry tracking, and error handling [src/cli/index.ts:43-69].

### Execution Pipeline Sequence

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "src/cli/index.ts"
    participant PreHook as "preAction"
    participant CommandHandler as "CommandHandler"
    participant Telemetry as "Telemetry"
    
    User->>CLI: "enterCommand"
    CLI->>PreHook: "runHooks"
    PreHook->>Telemetry: "trackCommand"
    PreHook->>CommandHandler: "execute"
    CommandHandler->>User: "response"
```

For details, see [Command Execution Flow](#8.2).

Sources: [src/cli/index.ts:43-92](), [src/cli/index.ts:109-123]()

---

## Registry Pattern

OpenSpec maintains a static registry pattern for AI tool command adapters using the `AI_TOOLS` constant and `CommandAdapterRegistry`. This design provides static initialization, lookup, tool ID aliases, and eager loading rationale [src/cli/index.ts:6-8], [src/core/completions/command-registry.ts:1-5].

For details, see [Registry Pattern](#8.3).

Sources: [src/cli/index.ts:6-8](), [src/core/completions/command-registry.ts:1-5]()

---

## Parsing and Conversion

The `MarkdownParser` is responsible for reading and interpreting OpenSpec Markdown files. It builds a hierarchical section tree representing headers and their nested content, handles requirement and scenario extraction, delta parsing, code fence masking, and JSON conversion.

For details, see [Parsing and Conversion](#8.4).

Sources: [src/core/completions/command-registry.ts:85-113]()

---

## Validation System

OpenSpec validation consists of two complementary tiers: schema validation using Zod schemas and business rules validation. It enforces domain-specific constraints and produces validation reports.

For details, see [Validation System](#8.5).

Sources: [src/cli/index.ts:25-29](), [src/core/completions/command-registry.ts:122-161]()

---

## Data Model and Schemas

OpenSpec models specifications, changes, requirements, scenarios, and deltas using Zod schemas to guarantee structural validity across all serialization boundaries.

For details, see [Data Model and Schemas](#8.6).

Sources: [src/core/config.ts:6-8]()

---

## Template System

The template architecture combines skill templates, command templates, and a three-layer instruction assembly pipeline with parity hashes and enrichment.

For details, see [Template System](#8.7).

Sources: [src/core/version-check.ts:1-15]()

---

## File System Operations

OpenSpec includes file system utilities for safe operations, `moveDirectory` fallbacks, recursive copy, atomic writes, line endings, and path containment.

For details, see [File System Operations](#8.8).

Sources: [src/core/version-check.ts:10-13]()

---

## Delta Application Algorithm

During the archival process, OpenSpec applies delta specs back onto main specs using a semantic merge algorithm that respects strict operation order (`RENAMED` → `REMOVED` → `MODIFIED` → `ADDED`), header normalization, and scenario-loss detection.

For details, see [Delta Application Algorithm](#8.9).

Sources: [src/core/version-check.ts:1-12]()

---

## Artifact Graph Engine

The Artifact Graph Engine underpins dynamic workflow progression, dependency resolution, topological sorting, state machine execution, and unlock detection.

For details, see [Artifact Graph Engine](#8.10).

Sources: [src/core/version-check.ts:30-45]()

---

## Interactive Mode System

Handles interactive capability detection, TTY/CI checks, `--no-interactive` handling, prompt components, and graceful degradation.

For details, see [Interactive Mode System](#8.11).

Sources: [src/cli/index.ts:143-145]()

---

## Profile Sync and Drift Detection

Detects mismatches between global configuration and installed artifacts, managing smart updates and drift resolution.

For details, see [Profile Sync and Drift Detection](#8.12).

Sources: [src/cli/index.ts:150-170]()

---

## Telemetry and Version Checking

Manages PostHog telemetry events, opt-out flags (`OPENSPEC_NO_UPDATE_CHECK`, `DO_NOT_TRACK`), first-run notices, JSON suppression, and version checking mechanisms (`checkForCliUpdate`, `getCliInstallInfo`) [src/core/version-check.ts:8-13].

For details, see [Telemetry and Version Checking](#8.13).

Sources: [src/cli/index.ts:156-176](), [src/core/version-check.ts:1-110]()

---

## Bridging Natural Language to Code Entity Spaces

### Diagram: AI Tool Integration and Command Adapters

```mermaid
graph LR
    NL["NaturalLanguageSpace"]
    CLI["src/cli/index.ts"]
    Registry["CommandAdapterRegistry"]
    AI_TOOLS["AI_TOOLS"]
    Adapter["ToolCommandAdapter"]

    NL --> CLI
    CLI --> Registry
    Registry --> AI_TOOLS
    Registry --> Adapter
```

Sources: [src/cli/index.ts:1-10](), [src/core/config.ts:6-12]()

### Diagram: Spec Parsing to Validation Flow

```mermaid
graph TB
    InputMD["InputMarkdown"]
    MarkdownParser["MarkdownParser"]
    JSONModel["JSONDataModel"]
    ZodSchemas["ZodSchemas"]
    Validator["Validator"]

    InputMD --> MarkdownParser
    MarkdownParser --> JSONModel
    JSONModel --> ZodSchemas
    ZodSchemas --> Validator
```

Sources: [src/core/completions/command-registry.ts:85-161]()

---

### Child Pages

- [System Overview](#8.1)
- [Command Execution Flow](#8.2)
- [Registry Pattern](#8.3)
- [Parsing and Conversion](#8.4)
- [Validation System](#8.5)
- [Data Model and Schemas](#8.6)
- [Template System](#8.7)
- [File System Operations](#8.8)
- [Delta Application Algorithm](#8.9)
- [Artifact Graph Engine](#8.10)
- [Interactive Mode System](#8.11)
- [Profile Sync and Drift Detection](#8.12)
- [Telemetry and Version Checking](#8.13)

---

# Summary

OpenSpec's internal architecture is designed for extensible AI integration, reliable specification parsing and validation, and robust incremental workflows. The CLI leverages Commander.js with global hooks for environment setup and telemetry. A registry pattern centralizes AI tool adapters. An artifact graph engine manages workflow state. Semantic merge delta algorithms keep specs consistent, all supported by strong schema-driven validation and resilient file system operations.

Sources: [src/cli/index.ts:1-179](), [docs-lab/reference/cli.md:1-172](), [src/core/completions/command-registry.ts:1-235](), [src/core/version-check.ts:1-100]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/design.md](openspec/changes/archive/2025-12-20-add-global-config-dir/design.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md](openspec/changes/archive/2025-12-20-add-global-config-dir/proposal.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md](openspec/changes/archive/2025-12-20-add-global-config-dir/specs/global-config/spec.md)
- [openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md](openspec/changes/archive/2025-12-20-add-global-config-dir/tasks.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/global-config.ts](src/core/global-config.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/global-config.test.ts](test/core/global-config.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of OpenSpec, detailing the five principal layers that coordinate spec-driven development workflows: the User Interface Layer, AI Tool Integration Layer, Core Engine Layer, Configuration Layer, and Data Layer. It covers internal implementation details, data flows, core subsystems, and provides concrete code entity mappings for technical contributors.

Sources: [src/cli/index.ts:1-176](), [docs-lab/reference/cli.md:1-56]()

---

## Layered Architecture

The OpenSpec codebase is organized into five distinct vertical layers, separating terminal interaction, AI assistant adapter translation, workflow execution logic, project/global configuration, and physical file system artifact stores.

### OpenSpec System Layers Diagram

```mermaid
flowchart TB
    subgraph UI["User Interface Layer"]
        CLI["CLI Entrypoint\nsrc/cli/index.ts"]
        ViewCmd["Dashboard View\nsrc/core/view.ts"]
        ListCmd["Listing Command\nsrc/core/list.ts"]
    end
    
    subgraph Integration["AI Tool Integration Layer"]
        Registry["Command Registry\nsrc/core/completions/command-registry.ts"]
        Tools["AI Tools Definition\nsrc/core/config.ts"]
    end
    
    subgraph Engine["Core Engine Layer"]
        Workflow["Workflow System\nsrc/commands/workflow/"]
        Parser["Markdown Parser\nsrc/core/parsers/markdown-parser.ts"]
        VersionCheck["Version Check\nsrc/core/version-check.ts"]
    end
    
    subgraph Config["Configuration Layer"]
        ProjectConfig["Project Config\nopenspec/config.yaml"]
        GlobalConfig["Global Config\nsrc/core/global-config.ts"]
    end
    
    subgraph Data["Data Layer"]
        Specs["Specifications\nopenspec/specs/"]
        Changes["Changes & Archive\nopenspec/changes/"]
    end
    
    CLI --> Workflow
    CLI --> ViewCmd
    CLI --> ListCmd
    ViewCmd --> Parser
    ListCmd --> Workflow
    Workflow --> ProjectConfig
    GlobalConfig --> CLI
    Changes --> Specs
```

Sources: [src/cli/index.ts:1-176](), [src/core/completions/command-registry.ts:3-50](), [src/core/global-config.ts:143-190]()

---

## Layer Details

### User Interface Layer

The User Interface Layer exposes functionality through command-line execution and interactive dashboards:
- **CLI Entrypoint**: Implemented using `Commander.js` in `[src/cli/index.ts:71-150]`, handling options, subcommands, and version reporting.
- **Error and JSON Formatting**: Standardizes error handling and JSON output streams via `failWithError` and `isJsonRun` (`[src/cli/index.ts:43-69]`, `[src/cli/index.ts:109-114]`).
- **Dashboard (`openspec view`)**: Implemented by `ViewCommand` in `[src/core/view.ts:9-89]`, rendering project metrics, active change progress, workflow artifact states, and specifications sorted by requirement count.
- **Listing (`openspec list`)**: Implemented by `ListCommand` in `[src/core/list.ts:126-184]`, handling active and archived changes, task progress integration, and JSON serialization.

| Component | Code Location | Role |
|---|---|---|
| CLI Program | `[src/cli/index.ts:71-150]()` | Parses commands, arguments, and global flags. |
| Dashboard Engine | `[src/core/view.ts:9-89]()` | Renders the terminal status dashboard and project metrics. |
| List Engine | `[src/core/list.ts:126-184]()` | Enumerates active/archived changes and specifications. |

Sources: [src/cli/index.ts:43-150](), [src/core/view.ts:9-89](), [src/core/list.ts:126-184]()

---

### AI Tool Integration Layer

The AI Tool Integration Layer connects OpenSpec with AI coding assistants by managing command schemas and skill definitions:
- **Command Registry**: Defined in `[src/core/completions/command-registry.ts:3-44]`, cataloging CLI options, positionals, and flags for auto-completion and agent integration.
- **Tool Definitions**: Configured in `[src/cli/index.ts:6-6]` with tool IDs, aliases, and directory mappings.

| Component | Code Location | Role |
|---|---|---|
| Command Registry | `[src/core/completions/command-registry.ts:3-235]()` | Canonical listing of all CLI commands, arguments, and flags. |

Sources: [src/core/completions/command-registry.ts:3-235](), [src/cli/index.ts:6-15]()

---

### Core Engine Layer

The Core Engine Layer drives parsing, schema resolution, and state computation:
- **Markdown Parsing**: `MarkdownParser` extracts structured requirements and scenarios.
- **Version Checking**: Handled via `[src/core/version-check.ts:71-82]()`, managing update availability, self-upgrade paths, and registry timeouts.

| Component | Code Location | Role |
|---|---|---|
| Version Check Engine | `[src/core/version-check.ts:71-170]()` | Validates versions, queries npm registry, and manages updates. |

Sources: [src/core/version-check.ts:71-170]()

---

### Configuration Layer

The Configuration Layer manages project metadata and global preferences:
- **Global Configuration**: Handled via `[src/core/global-config.ts:143-190]()`, implementing XDG Base Directory resolution (`[src/core/global-config.ts:58-79]()`) and robust JSON parsing with defaults (`[src/core/global-config.ts:143-190]()`).
- **Project Configuration**: Stored in `openspec/config.yaml`, declaring workflow schemas, store references, and rule sets.

| Component | Code Location | Role |
|---|---|---|
| Global Config Manager | `[src/core/global-config.ts:58-190]()` | Resolves XDG paths, loads/saves global settings and feature flags. |

Sources: [src/core/global-config.ts:58-190]()

---

### Data Layer

The Data Layer manages project file layout and physical artifacts:
- **Directory Conventions**: Projects maintain an `openspec/` root containing `specs/`, `changes/`, and `changes/archive/` (`[test/cli-e2e/basic.test.ts:64-66]()`).
- **Store-Only Repositories**: Supports lightweight code repositories pointing to external stores (`[docs-lab/reference/cli.md:81-94]()`).

| Component | Code Location | Role |
|---|---|---|
| Directory Fixtures | `[test/cli-e2e/basic.test.ts:64-66]()` | Defines standard `openspec/` filesystem layout. |

Sources: [test/cli-e2e/basic.test.ts:64-66](), [docs-lab/reference/cli.md:81-94]()

---

## Key Data Flows

### Global Configuration Loading Data Flow

1. **Path Resolution**: `getGlobalConfigDir` inspects `$XDG_CONFIG_HOME`, falling back to platform-specific paths like `~/.config/openspec/` or `%APPDATA%/openspec/` (`[src/core/global-config.ts:58-79]()`).
2. **File Reading**: `getGlobalConfig` checks for `config.json` existence (`[src/core/global-config.ts:143-149]()`).
3. **JSON Parsing & Validation**: Reads configuration content, validates the root object type (`[src/core/global-config.ts:152-160]()`), and applies schema evolution defaults (`[src/core/global-config.ts:163-181]()`).

Sources: [src/core/global-config.ts:58-190]()

---

## Bridging Natural Language Space with Code Entities

### User Commands to Code Entity Mapping

```mermaid
flowchart TD
    CommandView["openspec view"] --> ViewClass["ViewCommand\nsrc/core/view.ts"]
    CommandList["openspec list"] --> ListClass["ListCommand\nsrc/core/list.ts"]
    CommandVersion["openspec version"] --> VersionCheck["checkForCliUpdate()\nsrc/core/version-check.ts"]
    CommandInit["openspec init"] --> CLIIndex["CLI Program\nsrc/cli/index.ts"]

    ViewClass --> ChangesData["getChangesData()\nsrc/core/view.ts"]
    ViewClass --> SpecsData["getSpecsData()\nsrc/core/view.ts"]
    ListClass --> TaskProgress["getTaskProgressForChange()\nsrc/core/list.ts"]
    VersionCheck --> GlobalConfig["getGlobalConfig()\nsrc/core/global-config.ts"]
    CLIIndex --> Commander["Command()\nsrc/cli/index.ts"]

    ChangesData --> FileSystem["openspec/changes/\nopenspec/specs/"]
    SpecsData --> MarkdownParser["MarkdownParser\nsrc/core/parsers/markdown-parser.ts"]
```

Sources: [src/cli/index.ts:71-150](), [src/core/view.ts:9-171](), [src/core/version-check.ts:71-170](), [src/core/global-config.ts:143-190]()

### AI Tool Integration and Completion Flow

```mermaid
flowchart LR
    Registry["COMMAND_REGISTRY\nsrc/core/completions/command-registry.ts"] --> Completion["Completion Handler\nsrc/cli/index.ts"]
    Completion --> CLI["CLI Execution\nsrc/cli/index.ts"]
    CLI --> Dashboard["ViewCommand\nsrc/core/view.ts"]
    Dashboard --> Parser["MarkdownParser\nsrc/core/parsers/markdown-parser.ts"]
```

Sources: [src/cli/index.ts:109-145](), [src/core/completions/command-registry.ts:3-50](), [src/core/view.ts:9-171]()

---

# Page: Command Execution Flow

# Command Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)

</details>



This document traces the execution path of OpenSpec commands from CLI invocation through completion, covering Commander.js integration, hook-based lifecycle management, telemetry tracking, error handling patterns, and the shutdown sequence.

Sources: [src/cli/index.ts:1-176]()

## Commander.js Program Structure

OpenSpec uses Commander.js as its CLI framework. The root program is initialized in `src/cli/index.ts` with global configuration and version metadata retrieved from `package.json`. The program sets up the CLI's name, description, and version, and registers global flags such as `--no-color` [src/cli/index.ts:1-176]().

The program's command registration includes core verbs like `init`, `update`, `list`, `archive`, and many specialized commands organized by domain, including grouped workflows, config, schema, store, and feedback commands. This modular registration pattern supports dynamic import and lazy loading for performance.

```mermaid
graph TB
    subgraph "ProgramInitialization"
        PackageJSON["package.json"]
        CreateProgram["new Command()"]
        SetMetadata["program.name and program.version"]
        GlobalOptions["program.option('--no-color')"]
    end
    
    subgraph "CommandRegistration"
        InitCmd["registerSpecCommand() / registerStoreCommand()"]
        Parse["program.parseAsync()"]
    end
    
    PackageJSON --> CreateProgram
    CreateProgram --> SetMetadata
    SetMetadata --> GlobalOptions
    GlobalOptions --> InitCmd
    InitCmd --> Parse
```

Sources: [src/cli/index.ts:1-176](), [src/cli/index.ts:71-154]()

## Command Registration Patterns

Commands are registered using several patterns depending on complexity and legacy status:
- **Simple Command Registration:** Using `.command()` with `.action()` handler inline, for straightforward commands like `version` [src/cli/index.ts:155-176]().
- **Nested Command Groups:** Complex commands grouped with subcommands (e.g., `spec`, `config`, `schema`, `store`, `doctor`, `context`, `workset`) are registered via dedicated helper functions for modularity [src/cli/index.ts:8-14]().
- **Dynamic Command Import:** Deferred imports executed inside `.action()` handlers prevent startup latency by loading only the needed modules at runtime [src/cli/index.ts:25-29]().

Sources: [src/cli/index.ts:1-176](), [src/cli/index.ts:8-14]()

## Command Path Resolution and Helpers

`getCommandPath(command: Command): string` builds hierarchical command identifiers (e.g., `change:show`) used for telemetry, logging, and error reporting. It iteratively traverses the `command.parent` chain to join all ancestor commands except for the root `openspec` command [src/cli/index.ts:79-93]().

Additionally, helper functions inspect execution contexts:
- `isJsonRun(command: Command)`: Detects if JSON output was requested across leaf options, global options, or residual arguments [src/cli/index.ts:109-114]().
- `isCompletionRun(commandPath: string)`: Identifies shell completion tasks [src/cli/index.ts:116-124]().
- `shouldDeferCompletionTip(command: Command, stderrIsTty: boolean)`: Determines whether first-run hints should be deferred [src/cli/index.ts:143-145]().

```mermaid
graph TB
    Start["getCommandPath(command)"]
    Init["Initialize names array"]
    Loop["While current != null"]
    GetName["current.name()"]
    CheckRoot["name !== 'openspec'"]
    AddName["names.unshift(name)"]
    MoveUp["current = current.parent"]
    Return["names.join(':')"]
    
    Start --> Init
    Init --> Loop
    Loop --> GetName
    GetName --> CheckRoot
    CheckRoot -->|true| AddName
    CheckRoot -->|false| MoveUp
    AddName --> MoveUp
    MoveUp --> Loop
    Loop -->|false| Return
```

Sources: [src/cli/index.ts:79-145]()

## Execution Lifecycle Hooks

OpenSpec leverages Commander.js lifecycle hooks for cross-cutting concerns.

### preAction Hook

Triggered before executing command handlers, the `preAction` hook performs global flag setup (such as honoring `--no-color`), evaluates telemetry notices, and initializes run metrics.

### postAction Hook

Runs after the command action completes (success or failure) and invokes the telemetry system's shutdown methods to flush any pending telemetry events before the process exits.

Sources: [src/cli/index.ts:1-176]()

## Command Handler Execution Pattern

After lifecycle hooks, the specific command handler executes the main logic. Handlers consistently use a `try`/`catch` pattern to gracefully handle errors:
- **Try Block:** Executes core command operations.
- **Catch Block:** Calls `failWithError()` helper with error details and JSON mode configuration [src/cli/index.ts:43-60]().

### Centralized Error Handling

`failWithError` distinguishes output based on whether JSON output is requested:
- **JSON Mode:** Outputs a single JSON document with a `status` array containing diagnostic entries [src/cli/index.ts:49-60]().
- **Human Mode:** Uses `ora().fail()` to print a styled message with optional fix instructions if the error object carries a `diagnostic.fix` string [src/cli/index.ts:61-69]().

It never terminates with a direct `process.exit()`, but sets `process.exitCode = 1`, allowing `postAction` hooks to run before exit [src/cli/index.ts:58-68]().

Sources: [src/cli/index.ts:43-70]()

## Telemetry Tracking Flow

OpenSpec implements an anonymous telemetry subsystem tracking command executions while observing environment opt-outs and terminal constraints.

| Code Entity | Role | Summary |
|---|---|---|
| `isJsonRun` | Suppressor | Detects JSON output modes to prevent stdout corruption. |
| `failWithError` | Diagnostic Handler | Formats structured error outputs for human or JSON consumers. |
| `getCommandPath` | Identifier | Resolves hierarchical command names for logging. |

```mermaid
sequenceDiagram
    participant CLI as CLIUser
    participant Prog as program (src/cli/index.ts)
    participant Handler as ActionHandler
    participant ErrorHandler as failWithError()

    CLI->>Prog: Invoke command
    Prog->>Handler: Execute action
    Handler-->>ErrorHandler: Throw error / catch block
    ErrorHandler->>CLI: Output JSON or ora().fail()
```

Sources: [src/cli/index.ts:43-114]()

## Shutdown Sequence

The shutdown sequence ensures that all background operations and telemetry network calls complete before the process terminates:
1. **Command Completion:** After command handler finishes or throws.
2. **postAction Hook Trigger:** Commander.js runs registered post-action handlers.
3. **Process Exit:** The Node.js process exits with the resolved `process.exitCode`.

```mermaid
graph TB
    CmdFinish["Command Completion"]
    PostAction["postAction Hook"]
    ProcessExit["Process Exit (process.exitCode)"]
    
    CmdFinish --> PostAction
    PostAction --> ProcessExit
```

Sources: [src/cli/index.ts:1-176]()

---

# Diagrams Bridging Natural Language Concepts and Code Entities

## CLICommandExecutionPipeline

```mermaid
flowchart TD
    CLIUser["User CLI Invocation"]
    CommanderIndex["Command program (src/cli/index.ts)"]
    CommandPath["getCommandPath() (src/cli/index.ts)"]
    JsonCheck["isJsonRun() (src/cli/index.ts)"]
    ActionHandler["Command Action Handler"]
    ErrorHelper["failWithError() (src/cli/index.ts)"]

    CLIUser --> CommanderIndex
    CommanderIndex --> CommandPath
    CommandPath --> JsonCheck
    JsonCheck --> ActionHandler
    ActionHandler -.->|Exception Thrown| ErrorHelper
```

Sources: [src/cli/index.ts:43-114]()

## ErrorHandlingFlowPipeline

```mermaid
flowchart TD
    CatchBlock["catch (error) block"]
    JsonCheck["isJsonRun(command)"]
    JsonHandler["JSON error output & process.exitCode = 1"]
    HumanHandler["ora().fail() & diagnostic.fix lookup"]
    ExitProcess["Process Exit with exitCode"]

    CatchBlock --> JsonCheck
    JsonCheck -->|true| JsonHandler
    JsonCheck -->|false| HumanHandler
    JsonHandler --> ExitProcess
    HumanHandler --> ExitProcess
```

Sources: [src/cli/index.ts:43-70]()

---

# Page: Registry Pattern

# Registry Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs-lab/reference/supported-tools.md](docs-lab/reference/supported-tools.md)
- [src/core/command-generation/adapters/index.ts](src/core/command-generation/adapters/index.ts)
- [src/core/command-generation/registry.ts](src/core/command-generation/registry.ts)
- [src/core/config.ts](src/core/config.ts)
- [test/core/available-tools.test.ts](test/core/available-tools.test.ts)
- [test/core/command-generation/adapters.test.ts](test/core/command-generation/adapters.test.ts)
- [test/core/command-generation/registry.test.ts](test/core/command-generation/registry.test.ts)
- [test/core/init.test.ts](test/core/init.test.ts)
- [test/core/shared/tool-detection.test.ts](test/core/shared/tool-detection.test.ts)
- [test/core/update.test.ts](test/core/update.test.ts)

</details>



The `CommandAdapterRegistry` class provides centralized lookup for tool-specific command adapters, using static initialization to pre-register all built-in adapters at module load time. This page explains the design rationale, registration mechanics, lookup API, and relationship to the broader AI tool integration system.

---

## Overview

OpenSpec supports numerous AI coding tools, each requiring command files in different formats and directory structures. The codebase separates concerns using registries to map identifiers to execution units. `CommandAdapterRegistry` answers the question *"How do I generate files for tool X?"* by managing mappings from tool IDs to their corresponding serialization and path-resolution logic.

Sources: [src/core/command-generation/registry.ts:47-121](), [src/core/command-generation/registry.ts:92-94]()

---

## The ToolCommandAdapter Interface

To participate in the registry, an adapter implements the `ToolCommandAdapter` interface defined in the command generation subsystem. This interface requires the adapter to define how to resolve file paths for commands and how to format commands into the tool's specific file format.

| Member | Type | Description |
|---|---|---|
| `toolId` | `string` | Unique tool identifier matching the tool name (e.g., `'claude'`) |
| `getFilePath(commandId)` | `string` | Returns the output command file path for a given command ID |
| `formatFile(content)` | `string` | Formats a `CommandContent` object to the tool-specific serialized command file content |

The `CommandContent` object passed to `formatFile` supplies metadata and body content for the command, encapsulating all variations in path conventions, frontmatter syntax, and command invocation styles.

Sources: [src/core/command-generation/registry.ts:47-48](), [test/core/command-generation/adapters.test.ts:37-41]()

---

## The CommandAdapterRegistry Class and Static Initialization

Located at [src/core/command-generation/registry.ts:47-121](), `CommandAdapterRegistry` is a static-only class with no instances created. It maintains a private `Map<string, ToolCommandAdapter>` as its internal store of adapters.

```typescript
private static adapters: Map<string, ToolCommandAdapter> = new Map();
```

### Static Initialization Pattern

At module load time, the registry eagerly registers all built-in adapters in a `static` initializer block. This occurs once when the module is first imported:

```typescript
static {
  CommandAdapterRegistry.register(amazonQAdapter);
  CommandAdapterRegistry.register(antigravityAdapter);
  // ... additional register() calls for each tool adapter
}
```

Each `register` call adds an adapter keyed by its immutable `toolId` to the internal map. This design ensures the registry is fully populated and ready for immediate use, eliminating runtime delay or the risk of missing adapters during execution.

Title: "CommandAdapterRegistry Initialization and Lookup Flow"
```mermaid
flowchart TD
    A["ModuleImportRegistry"] --> B["StaticBlockExecutes"]
    B --> C["registerAmazonQAdapter"]
    B --> D["registerClaudeAdapter"]
    B --> E["registerDevinAdapter"]
    B --> F["registerOtherAdapters"]
    
    C --> G["adaptersSetAmazonQ"]
    D --> H["adaptersSetClaude"]
    E --> I["adaptersSetDevin"]
    F --> J["adaptersSetOthers"]
    
    G --> K["MapFullyPopulated"]
    H --> K
    I --> K
    J --> K
    
    K --> L["CommandAdapterRegistry.get(toolId)"]
```

Sources: [src/core/command-generation/registry.ts:47-86]()

### Why Pre-Registration Instead of Lazy Loading

The registry adopts eager static initialization rather than lazy or on-demand imports for several critical reasons:
1. **Fail-fast on import errors** — If any adapter module is broken or missing dependencies, errors surface immediately during startup, which is critical for commands like `InitCommand` and `UpdateCommand` that depend on reliable adapter presence.
2. **Zero lookup overhead** — All adapters are fully materialized in memory, making queries like `get(toolId)` simple synchronous map lookups without asynchronous or filesystem overhead.
3. **Rebranding and alias consistency** — For tools that have undergone rebranding (e.g., Windsurf becoming `devin`), adapters register under their canonical `toolId` while alias resolution handles mapping.

Sources: [src/core/command-generation/registry.ts:47-121](), [test/core/command-generation/registry.test.ts:19-29]()

---

## API Methods

The `CommandAdapterRegistry` class exposes a clean static API for managing and querying tool command adapters:

| Method | Signature | Description |
|---|---|---|
| `register` | `(adapter: ToolCommandAdapter) => void` | Register an adapter for a given tool ID |
| `get` | `(toolId: string) => ToolCommandAdapter \| undefined` | Retrieve adapter by tool ID, or `undefined` if not found |
| `has` | `(toolId: string) => boolean` | Returns `true` if an adapter exists for `toolId` |
| `getAll` | `() => ToolCommandAdapter[]` | Returns an array of all registered adapters |

Sources: [src/core/command-generation/registry.ts:92-120]()

---

## Registered Adapters and Architecture

The registry statically registers over 29 adapters during module initialization. Each adapter object is imported from dedicated files under `src/core/command-generation/adapters/<tool>.ts` and re-exported via `src/core/command-generation/adapters/index.ts`.

Title: "Command Adapter Class Hierarchy and Registry"
```mermaid
classDiagram
    class CommandAdapterRegistry {
        -Map~string,ToolCommandAdapter~ adapters
        +register(ToolCommandAdapter adapter) void
        +get(string toolId) ToolCommandAdapter
        +has(string toolId) boolean
        +getAll() ToolCommandAdapter[]
    }

    class ToolCommandAdapter {
        <<interface>>
        +string toolId
        +getFilePath(string commandId) string
        +formatFile(CommandContent content) string
    }

    class claudeAdapter {
        +string toolId = "claude"
        +getFilePath(string commandId) string
        +formatFile(CommandContent content) string
    }

    class cursorAdapter {
        +string toolId = "cursor"
        +getFilePath(string commandId) string
        +formatFile(CommandContent content) string
    }

    class devinAdapter {
        +string toolId = "devin"
        +getFilePath(string commandId) string
        +formatFile(CommandContent content) string
    }

    ToolCommandAdapter <|.. claudeAdapter
    ToolCommandAdapter <|.. cursorAdapter
    ToolCommandAdapter <|.. devinAdapter
    CommandAdapterRegistry --> ToolCommandAdapter : "manages"
```

Sources: [src/core/command-generation/registry.ts:8-43](), [src/core/command-generation/adapters/index.ts:1-40]()

---

## Integration with AI Tool Workflows

`CommandAdapterRegistry` is heavily utilized by project initialization and update subsystems (such as `InitCommand` in `src/core/init.ts` and `UpdateCommand` in `src/core/update.ts`) to generate tool-specific command files on disk.

Title: "Code Entity Integration Space for Command Generation"
```mermaid
flowchart TD
    A["InitCommand.execute / UpdateCommand.execute"] --> B["CommandAdapterRegistry.has(toolId)"]
    A --> C["CommandAdapterRegistry.get(toolId)"]
    
    B --> D["ValidationAndCapabilityCheck"]
    C --> E["ToolCommandAdapterInstance"]
    
    E --> F["adapter.getFilePath(commandId)"]
    E --> G["adapter.formatFile(content)"]
    
    F --> H["FileSystemUtils.writeFile"]
    G --> H
    
    H --> I["TargetToolCommandFilesWrittenToDisk"]
```

During execution, these commands query the registry to obtain the correct `ToolCommandAdapter`, resolve output paths, and write formatted instructions into target directories like `.claude/commands/opsx/` or `.cursor/commands/`.

Sources: [src/core/command-generation/registry.ts:92-120](), [test/core/command-generation/adapters.test.ts:62-71]()

---

# Page: Parsing and Conversion

# Parsing and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/archive.ts](src/core/archive.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/code-fence.ts](src/core/parsers/code-fence.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/code-fence.test.ts](test/core/parsers/code-fence.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/parsers/requirement-blocks.test.ts](test/core/parsers/requirement-blocks.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)
- [test/core/validation.scenario-loss.test.ts](test/core/validation.scenario-loss.test.ts)

</details>



This page documents the parsing and conversion subsystem of OpenSpec: the classes and functions responsible for reading raw Markdown files from disk, parsing their contents into structured data objects, and enabling further processing such as validation and delta merging. The key components covered include `MarkdownParser`, `ChangeParser`, section tree building, requirement and scenario extraction (including CommonMark closing sequence handling and UTF-8 BOM stripping), delta parsing strategies, code fence masking, and `JsonConverter`.

For related architectural aspects, see [Data Model and Specs (8.6)](), [Validation System (8.5)](), and [Delta Application Algorithm (8.9)]().

---

## Component Overview

| Component | File | Responsibility |
| --- | --- | --- |
| `MarkdownParser` | `src/core/parsers/markdown-parser.ts` | Core parser for Markdown specs and changes; builds section tree and extracts requirements and scenarios |
| `ChangeParser` | `src/core/parsers/change-parser.ts` | Extends `MarkdownParser` to parse delta spec files nested under a change's `specs/` directory |
| `parseDeltaSpec` | `src/core/parsers/requirement-blocks.ts` | Functional parser converting delta-formatted Markdown specs into a structured `DeltaPlan` |
| `extractRequirementText` | `src/core/parsers/requirement-text.ts` | Utility for extracting normative text from requirement blocks, ignoring metadata and scenarios |
| `JsonConverter` | `src/core/converters/json-converter.ts` | Converts spec and change Markdown files into JSON representations using the parsers |

Sources: `[src/core/parsers/markdown-parser.ts:11-80]()`, `[src/core/parsers/change-parser.ts:21-55]`, `[src/core/parsers/requirement-blocks.ts:163-191]()`

---

### Overall Data Flow of Parsing

```mermaid
flowchart LR
  RawMd["RawMarkdownFile"] --> ParserInit["MarkdownParser\nnormalizeContent"]
  ParserInit --> SectionTree["parseSections\nSection[]"]
  SectionTree --> DocType{"DocumentType"}
  DocType -- "spec.md" --> ParseSpec["parseSpec\nSpec"]
  DocType -- "change.md" --> ParseChange["parseChange\nChange"]
  ParseChange --> ChangeParserExt["ChangeParser\nparseChangeWithDeltas\nChange + Deltas"]
  SectionTree --> ParseDeltaSpecCall["parseDeltaSpec\nDeltaPlan"]
  ParseSpec --> SpecValidation["Validator\nvalidateSpec"]
  ChangeParserExt --> ChangeValidation["Validator\nvalidateChange"]
  ParseDeltaSpecCall --> DeltaSpecValidation["Validator\nvalidateChangeDeltaSpecs"]
```

Sources: `[src/core/parsers/markdown-parser.ts:11-80]()`, `[src/core/parsers/change-parser.ts:21-55]()`, `[src/core/parsers/requirement-blocks.ts:163-191]()`

---

## MarkdownParser

The `MarkdownParser` provides foundational parsing logic for both specification and change Markdown documents `[src/core/parsers/markdown-parser.ts:12-22]()`.

### Construction and Code Fence Masking

On construction, the parser normalizes content by stripping UTF-8 BOMs and normalizing line endings to `\n` `[src/core/parsers/markdown-parser.ts:24-27]()`. It splits content into lines and computes a boolean mask via `buildCodeFenceMask` to identify lines belonging to fenced code blocks `[src/core/parsers/markdown-parser.ts:17-22]()`. This mask ensures headings inside code fences are ignored during section parsing `[src/core/parsers/markdown-parser.ts:87-91]()`.

Fence masking prevents example code blocks from being parsed as real document structure `[src/core/parsers/markdown-parser.ts:17-22]()`, `[src/core/parsers/requirement-text.ts:50-80]()`.

Sources: `[src/core/parsers/markdown-parser.ts:17-27]()`, `[src/core/parsers/requirement-text.ts:50-80]()`

---

### Section Tree Building (`parseSections`)

The parser iterates through content lines `[src/core/parsers/markdown-parser.ts:87-118]()`. For lines outside fenced code blocks, it matches Markdown headers using `/^(#{1,6})\s+(.+)$/` `[src/core/parsers/markdown-parser.ts:89-92]()`. For each header:
- Captures heading level (number of `#` characters) and title text `[src/core/parsers/markdown-parser.ts:95-96]()`.
- Strips CommonMark closing sequences (e.g., `## Purpose ##` resolves to `Purpose`) via `stripClosingSequence` `[src/core/parsers/markdown-parser.ts:97]()`, `[src/core/parsers/requirement-blocks.ts:23-25]()`.
- Reads subsequent lines until the next equal or higher-level header `[src/core/parsers/markdown-parser.ts:97]()`, `[src/core/parsers/markdown-parser.ts:124-139]()`.
- Uses a stack to track nested levels and attach child sections `[src/core/parsers/markdown-parser.ts:106-116]()`.

Sources: `[src/core/parsers/markdown-parser.ts:83-120]()`, `[src/core/parsers/markdown-parser.ts:123-138]()`, `[src/core/parsers/requirement-blocks.ts:23-25]()`

---

### Parsing Specs: `parseSpec(name: string): Spec`

This method extracts:
- The `Purpose` section as the spec overview `[src/core/parsers/markdown-parser.ts:31]()`.
- The `Requirements` section, parsed into discrete requirements `[src/core/parsers/markdown-parser.ts:33-43]()`.

Each requirement section's children are processed `[src/core/parsers/markdown-parser.ts:153-170]()`:
- `extractRequirementText` obtains normative text, excluding metadata and scenarios `[src/core/parsers/markdown-parser.ts:157-159]()`.
- Nested scenario sections (`#### Scenario: ...`) are parsed with their raw text preserved `[src/core/parsers/markdown-parser.ts:161]()`, `[src/core/parsers/markdown-parser.ts:175-190]()`.

Returns a `Spec` object containing `name`, `overview`, `requirements`, and `metadata` `[src/core/parsers/markdown-parser.ts:45-53]()`.

Sources: `[src/core/parsers/markdown-parser.ts:29-54]()`, `[src/core/parsers/markdown-parser.ts:153-170]`, `[src/core/parsers/markdown-parser.ts:175-190]()`

---

### Parsing Changes: `parseChange(name: string): Change`

This method parses change documents for:
- A `Why` section explaining the rationale `[src/core/parsers/markdown-parser.ts:58]()`.
- A `What Changes` section listing deltas `[src/core/parsers/markdown-parser.ts:59]()`.

From `What Changes`, it parses individual delta operations via regex detecting operation keywords (`add`, `remove`, `rename`) `[src/core/parsers/markdown-parser.ts:69]()`, `[src/core/parsers/markdown-parser.ts:193-211]()`.

Sources: `[src/core/parsers/markdown-parser.ts:56-81]()`, `[src/core/parsers/markdown-parser.ts:193-211]()`

---

## ChangeParser and Delta Spec Parsing

`ChangeParser` extends `MarkdownParser` to parse structured delta-formatted specs nested inside a change's `specs/` directory `[src/core/parsers/change-parser.ts:21-52]()`.

### Delta Spec Formats
1. **Simple Bulleted List (Legacy / Fallback)**: Found in `## What Changes` prose, parsed by `parseDeltas` `[src/core/parsers/markdown-parser.ts:193-211]()`.
2. **Structured Delta Specs (Preferred)**: Individual files under `specs/` using sections like `## ADDED Requirements` `[src/core/parsers/change-parser.ts:49-51]()`. `ChangeParser` invokes `parseDeltaSpec` to produce a `DeltaPlan` `[src/core/parsers/change-parser.ts:67-86]()`.

Sources: `[src/core/parsers/change-parser.ts:21-86]()`, `[src/core/parsers/requirement-blocks.ts:163-191]()`

---

## Delta Parsing Nuances and Normalization

Delta parsing differentiates operations:
- `ADDED` and `MODIFIED` deltas yield full `Requirement` objects with scenarios `[src/core/parsers/change-parser.ts:118-142]()`.
- `REMOVED` deltas support header-based blocks or bullet-form references containing requirement names `[src/core/parsers/change-parser.ts:15-19]()`, `[src/core/parsers/change-parser.ts:144-160]()`.
- `RENAMED` entries capture `from` and `to` requirement name pairs `[src/core/parsers/change-parser.ts:161-169]()`.
- Requirement names undergo `normalizeRequirementName` to strip CommonMark closing sequences (e.g., `### Requirement: Foo ###` normalizes to `Foo`) `[src/core/parsers/requirement-blocks.ts:23-45]()`.

Sources: `[src/core/parsers/change-parser.ts:118-172]()`, `[src/core/parsers/requirement-blocks.ts:23-46]()`

---

## JsonConverter

`JsonConverter` converts spec and change Markdown files into JSON representations `[src/core/converters/json-converter.ts:8-62]()`:
- Reads file content and infers names from path segments `[src/core/converters/json-converter.ts:12-14]()`.
- Employs `MarkdownParser` or `ChangeParser` `[src/core/converters/json-converter.ts:14]()`.
- Augments output with metadata including `sourcePath` `[src/core/converters/json-converter.ts:18]()`.
- Returns pretty-printed JSON `[src/core/converters/json-converter.ts:20]()`.

Sources: `[src/core/converters/json-converter.ts:8-62]()`

---

## Technical Diagrams

### Natural Language Space to Code Entity Space: Spec and Delta Parsing

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
  NL1["Markdown Spec .md\n'## Purpose'\n'## Requirements'"]
  NL2["Change Proposal .md\n'## Why'\n'## What Changes'"]
  NL3["Delta Spec .md\n'## ADDED Requirements'\n'### Requirement: Name'"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
  CE1["MarkdownParser.parseSpec\nreturns Spec"]
  CE2["MarkdownParser.parseChange\nreturns Change"]
  CE3["ChangeParser.parseChangeWithDeltas\nreturns Change"]
  CE4["parseDeltaSpec\nreturns DeltaPlan"]
  end

  NL1 --> CE1
  NL2 --> CE2
  NL3 --> CE3
  NL3 --> CE4
```

Sources: `[src/core/parsers/markdown-parser.ts:29-81]()`, `[src/core/parsers/change-parser.ts:29-86]()`, `[src/core/parsers/requirement-blocks.ts:53-131]()`

### Parsing Flow: Section Tree and Requirements Extraction

```mermaid
flowchart TD
  subgraph NaturalLanguageSpace["Markdown Content"]
  Input["Raw Markdown Content"]
  end

  subgraph CodeEntitySpace["Parsing Engine"]
  Mask["buildCodeFenceMask\nboolean[]"] --> Tree["MarkdownParser.parseSections\nSection[]"]
  Tree --> ReqExtract["extractRequirementsSection\nRequirementsSectionParts"]
  ReqExtract --> ParseReqs["MarkdownParser.parseRequirements\nRequirement[]"]
  end

  Input --> Mask
  ParseReqs --> Output["Structured Spec / Change Data"]
  end
```

Sources: `[src/core/parsers/markdown-parser.ts:83-120]()`, `[src/core/parsers/requirement-blocks.ts:53-131]()`, `[src/core/parsers/code-fence.ts]`

---

Sources:  
`[src/core/parsers/markdown-parser.ts]()`,  
`[src/core/parsers/change-parser.ts]()`,  
`[src/core/parsers/requirement-blocks.ts]()`,  
`[src/core/parsers/requirement-text.ts]()`,  
`[src/core/converters/json-converter.ts]()`

---

# Page: Validation System

# Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/schemas/spec-driven/index.md](docs-lab/reference/schemas/spec-driven/index.md)
- [schemas/spec-driven/schema.yaml](schemas/spec-driven/schema.yaml)
- [src/core/archive.ts](src/core/archive.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/requirement-text.ts](src/core/parsers/requirement-text.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)
- [test/core/templates/requirement-length-guidance.test.ts](test/core/templates/requirement-length-guidance.test.ts)
- [test/core/validation.scenario-body-parity.test.ts](test/core/validation.scenario-body-parity.test.ts)
- [test/core/validation.scenario-steps.test.ts](test/core/validation.scenario-steps.test.ts)
- [test/core/validation.test.ts](test/core/validation.test.ts)

</details>



## Purpose and Scope

The Validation System enforces the structural and semantic correctness of OpenSpec specifications and change proposals. It leverages layered validation comprising strict Zod schema enforcement augmented by imperative business rules, including delta-specific validations critical for change proposals. This system produces `ValidationReport`s indicating the state of validity and details any issues found.

This page elaborates on the architecture of the `Validator` class (`[src/core/validation/validator.ts:52-57]()`), the data flow from parsing through validation, the strict mode behavior, specialized delta rules, and the handling of purpose placeholders. For schema definitions, see [8.6 Data Model and Schemas](). For delta application algorithms, see [8.9 Delta Application Algorithm]().

---

## Validation Architecture

OpenSpec employs a three-tier validation architecture combining static schema checks and active business rule enforcement.

### Architecture Diagram: Validation System Overview
```mermaid
graph TB
    subgraph "Entry_Points"
        CLI["ValidateCommand<br/>(src/commands/validate.ts)"]
        ArchiveCmd["ArchiveCommand<br/>(src/core/archive.ts)"]
    end
    
    subgraph "Validator_Class"
        Validator["Validator<br/>(src/core/validation/validator.ts)"]
        ValidateSpec["validateSpec(filePath)<br/>(src/core/validation/validator.ts:59-87)"]
        ValidateSpecContent["validateSpecContent(specName, content)<br/>(src/core/validation/validator.ts:92-108)"]
        ValidateChange["validateChange(filePath)<br/>(src/core/validation/validator.ts:110-154)"]
        ValidateDeltaSpecs["validateChangeDeltaSpecs(changeDir, options)<br/>(src/core/validation/validator.ts:175-177)"]
    end
    
    subgraph "Validation_Layers"
        Layer1["Layer 1: Zod Schema Validation<br/>SpecSchema, ChangeSchema"]
        Layer2["Layer 2: Custom Business Rules<br/>applySpecRules(), applyChangeRules()"]
        Layer3["Layer 3: Delta Validation<br/>parseDeltaSpec(), Cross-section conflicts"]
    end
    
    subgraph "Parsing"
        MarkdownParser["MarkdownParser<br/>(src/core/parsers/markdown-parser.ts)"]
        ChangeParser["ChangeParser<br/>(src/core/parsers/change-parser.ts)"]
        DeltaParser["parseDeltaSpec()<br/>(src/core/parsers/requirement-blocks.ts)"]
    end
    
    subgraph "Output"
        Report["ValidationReport<br/>(src/core/validation/types.ts)"]
    end
    
    CLI --> Validator
    ArchiveCmd --> Validator
    
    Validator --> ValidateSpec
    Validator --> ValidateSpecContent
    Validator --> ValidateChange
    Validator --> ValidateDeltaSpecs
    
    ValidateSpec --> MarkdownParser
    ValidateSpecContent --> MarkdownParser
    ValidateChange --> ChangeParser
    ValidateDeltaSpecs --> DeltaParser
    
    MarkdownParser --> Layer1
    ChangeParser --> Layer1
    DeltaParser --> Layer3
    
    Layer1 --> Layer2
    Layer2 --> Report
    Layer3 --> Report
```

At the entry points (`openspec validate` CLI and `archive` command), the `Validator` class is instantiated and invoked. Depending on the content type, different validation methods are used.

Sources: `[src/core/validation/validator.ts:52-177]`, `[src/core/parsers/markdown-parser.ts:29-81]()`, `[src/core/parsers/requirement-blocks.ts:47-131]()`, `[src/core/validation/types.ts:1-19]()`

---

## Validator Class

The `Validator` class encapsulates validation logic. It can be created for normal or strict modes (`[src/core/validation/validator.ts:52-57]()`).

```typescript
export class Validator {
  private strictMode: boolean;

  constructor(strictMode: boolean = false) {
    this.strictMode = strictMode;
  }

  async validateSpec(filePath: string): Promise<ValidationReport> { ... }
  async validateSpecContent(specName: string, content: string): Promise<ValidationReport> { ... }
  async validateChange(filePath: string): Promise<ValidationReport> { ... }
  async validateChangeDeltaSpecs(changeDir: string, options?: { mainSpecsDir?: string; projectRoot?: string }): Promise<ValidationReport> { ... }
}
```

### Primary Methods

| Method                       | Parameters                           | Description                                                                                      |
|------------------------------|------------------------------------|------------------------------------------------------------------------------------------------|
| `validateSpec`               | `filePath: string`                  | Reads, parses, and validates a main spec file, including Zod checks and business rules (`[src/core/validation/validator.ts:59-87]()`). |
| `validateSpecContent`        | `specName: string, content: string` | Validates spec content from a string (used pre-write, e.g., rebuilt specs during archive) (`[src/core/validation/validator.ts:92-108]()`).|
| `validateChange`             | `filePath: string`                  | Validates a change proposal file, including skip spec marker handling and applying change rules (`[src/core/validation/validator.ts:110-154]()`).|
| `validateChangeDeltaSpecs`   | `changeDir: string`, optional `options` | Validates delta-formatted specs inside a change, enforcing delta rules (`[src/core/validation/validator.ts:175-177]()`). |

Sources: `[src/core/validation/validator.ts:52-177]()`

---

## Validation Layers

### Layer 1: Zod Schema Validation

Validation begins by parsing markdown content into structured objects (`Spec`, `Change`), then applying the Zod schemas (`SpecSchema`, `ChangeSchema`, etc.). These schemas perform structural and type checks, such as verifying fields and nested arrays.

- `SpecSchema` requires a `name`, an `overview`, and at least one requirement.
- `RequirementSchema` demands at least one scenario per requirement.
- `ChangeSchema` enforces minimum `why` text length and structure.

### Layer 2: Custom Business Rules

After schema validation, imperative checks enforce semantic rules unavailable or inconvenient in declarative schemas:

- **Spec Rules**:  
  - Minimum length checks on the `Purpose` (overview) section controlled by `MIN_PURPOSE_LENGTH` (`[src/core/validation/constants.ts:10-13]()`).  
  - Validations on requirement text length, scenario counts, keyword usage (`SHALL`/`MUST`).  
  - Detection of placeholder `Purpose` markers introduced during archiving (see Section "Purpose Placeholders").  

- **Change Rules**:  
  - Enforces limits such as max recommended deltas per change.  
  - Warns on markers in metadata files (`[src/utils/change-metadata.ts:28-44]()`).  

These rules are implemented in methods like `applySpecRules()` and `applyChangeRules()` inside the validator (`[src/core/validation/validator.ts:52-154]()`).

### Layer 3: Delta Spec Validation

Delta specs, which describe changes scoped to requirement blocks, have specialized constraints enforced in `validateChangeDeltaSpecs`:

- **Delta Operations**:  
  - For `ADDED` and `MODIFIED`, each requirement must have at least one scenario and contain normative keywords (guidance is enforced in non-strict mode).  
  - `REMOVED` entries consist of only the requirement names, no descriptions.  
  - `RENAMED` pairs are validated for correctness.  

- **Cross-Section Conflict Detection**:  
  Delta specs prohibit the same requirement appearing in multiple delta sections (e.g., both `MODIFIED` and `REMOVED`) within the same spec file (`[src/core/validation/validator.ts:175-177]()`).

- **Scenario Loss Detection**:  
  When a `mainSpecsDir` option is provided, the validator compares the current main spec with delta modifications to ensure no scenarios are dropped inadvertently (`[src/core/validation/validator.ts:175-177]()`).

---

### Data Flow Diagram: Markdown to ValidationReport
```mermaid
graph LR
    MD["Markdown File<br/>(spec.md / proposal.md)"]
    Parser["MarkdownParser / ChangeParser<br/>(src/core/parsers/markdown-parser.ts)"]
    Entities["Spec / Change Objects<br/>(src/core/schemas/index.js)"]
    Validator["Validator<br/>(src/core/validation/validator.ts)"]
    Report["ValidationReport<br/>(src/core/validation/types.ts)"]

    MD --> Parser
    Parser --> Entities
    Entities --> Validator
    Validator --> Report
```

Sources: `[src/core/validation/validator.ts:52-154]()`, `[src/core/parsers/markdown-parser.ts:29-81]()`, `[src/core/parsers/change-parser.ts:21-63]()`

---

## Validation Reports and Issues

The `ValidationReport` data structure aggregates all issues (`[src/core/validation/types.ts:1-19]()`):

```typescript
export interface ValidationReport {
  valid: boolean;             // True if passes validation rules
  issues: ValidationIssue[];  // Issues including errors, warnings, and info
}
```

### Severity Levels

| Level    | Meaning                                                   | Effect on Validation            |
|----------|-----------------------------------------------------------|--------------------------------|
| ERROR    | Critical structural or semantic violations                | Blocks archive and other actions|
| WARNING  | Quality or style issues (e.g., short justifications)      | Blocks in strict mode only      |
| INFO     | Suggestions, skipped non-canonical headers, or conflicts  | Does not block                 |

The `valid` flag depends on the `strictMode` flag of the `Validator` (`[src/core/validation/validator.ts:52-57]()`):

- Standard mode (`strictMode: false`): valid if no `ERROR`s.
- Strict mode (`strictMode: true`): valid only if no `ERROR`s or `WARNING`s.

Sources: `[src/core/validation/validator.ts:52-57]()`, `[src/core/validation/types.ts:1-19]()`

---

## Strict Mode Behavior

Strict mode is opt-in and enforces additional quality constraints:

- Requires presence of normative keywords (`SHALL`, `MUST`) in requirement bodies.
- Causes warnings to be treated as validation errors.
- Flags brief `Purpose` sections below minimum length.
- Validates the absence of purpose placeholders.

This mode can be enabled when constructing the validator:

```typescript
const validator = new Validator(true);
```

Sources: `[src/core/validation/validator.ts:52-57]()`

---

## Purpose Placeholders

When a change introduces a new capability without an authored `## Purpose`, the archiving process inserts placeholder text in the new main spec (`[src/core/validation/purpose-placeholder.ts:1-142]()`).

To address this, a dedicated check (`[src/core/validation/purpose-placeholder.ts:1-142]()`) identifies whether a `## Purpose` section contains:
- The exact placeholder sentence inserted by archive (identified via constants `PURPOSE_PLACEHOLDER_PREFIX` and `PURPOSE_PLACEHOLDER_SUFFIX`).
- Alternatively, a `TBD` or `TODO` marker opening the `## Purpose`.

### Behavior Summary

| Validation Setting  | Placeholder Present | Validation outcome                                       |
|---------------------|---------------------|---------------------------------------------------------|
| Non-strict Mode      | Yes                 | Warning issued, but spec is still valid                 |
| Strict Mode Enabled  | Yes                 | Warning treated as error; spec fails validation         |
| Placeholder Absent   | N/A                 | Standard validations apply                               |

### Implementation Highlights

- The check is performed inside `applySpecRules()` (`[src/core/validation/validator.ts:59-87]()`).  
- The placeholder detection logic is pure and located in `[src/core/validation/purpose-placeholder.ts:1-142]()`.  
- Unit tests cover scenarios including bare `TBD`, mixed cases, presence of fences, and line number reporting (`[test/core/purpose-placeholder.test.ts:1-155]()`).

---

### Diagram: Purpose Placeholder Validation Flow

```mermaid
flowchart LR
    Purpose["'## Purpose' Section Text"]
    FenceMask["Code Fence Masking<br/>(buildCodeFenceMask)"]
    UnfencedLines["Extract Unfenced Lines"]
    PlaceholderDetector["findPurposePlaceholderIssue()<br/>(src/core/validation/purpose-placeholder.ts)"]
    ValidatorApplyRules["Validator.applySpecRules()<br/>(src/core/validation/validator.ts)"]
    ReportWarning["Add Warning: Placeholder Found"]
    
    Purpose --> FenceMask
    FenceMask --> UnfencedLines
    UnfencedLines --> PlaceholderDetector
    PlaceholderDetector -->|Found| ValidatorApplyRules
    ValidatorApplyRules --> ReportWarning
```

Sources: `[src/core/validation/purpose-placeholder.ts:1-142]()`, `[test/core/purpose-placeholder.test.ts:1-155]()`, `[src/core/validation/validator.ts:300-350]()`

---

## Summary

The Validation System integrates:
- **Robust parsing and schema verification using Zod** for structural correctness.
- **Rich semantic business rules** implemented imperatively for advanced enforcement.
- **Delta rules enforcement** to maintain change proposal integrity (`[src/core/validation/validator.ts:175-177]()`).
- **Special case handling** such as placeholder purposes inserted during archive (`[src/core/validation/purpose-placeholder.ts:1-142]()`).
- **Configurable strict mode** (`[src/core/validation/validator.ts:52-57]()`).
- **Uniform reporting** via `ValidationReport` (`[src/core/validation/types.ts:1-19]()`).

Sources:
- `[src/core/validation/validator.ts:1-250]()`
- `[src/core/validation/purpose-placeholder.ts:1-142]()`
- `[src/core/validation/types.ts:1-19]()`
- `[test/core/purpose-placeholder.test.ts:1-155]()`

---

# Page: Data Model and Schemas

# Data Model and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.js](build.js)
- [src/core/converters/json-converter.ts](src/core/converters/json-converter.ts)
- [src/core/schemas/base.schema.ts](src/core/schemas/base.schema.ts)
- [src/core/schemas/change.schema.ts](src/core/schemas/change.schema.ts)
- [src/core/schemas/spec.schema.ts](src/core/schemas/spec.schema.ts)
- [src/core/validation/constants.ts](src/core/validation/constants.ts)
- [test/fixtures/tmp-init/openspec/changes/c1/proposal.md](test/fixtures/tmp-init/openspec/changes/c1/proposal.md)
- [test/fixtures/tmp-init/openspec/changes/c1/specs/alpha/spec.md](test/fixtures/tmp-init/openspec/changes/c1/specs/alpha/spec.md)
- [test/fixtures/tmp-init/openspec/specs/alpha/spec.md](test/fixtures/tmp-init/openspec/specs/alpha/spec.md)

</details>



This page documents the Zod schemas and TypeScript types that represent the core data structures in OpenSpec. These schemas enforce structural correctness at parse time, power validation error messages, and serve as the canonical shape for data passed between the parsing, validation, and display subsystems.

This page covers the **Document schemas** — models for spec and change Markdown documents (`SpecSchema`, `ChangeSchema`, `RequirementSchema`, `ScenarioSchema`, `DeltaSchema`, and `BaseSchema`).

---

## Schema Module Layout

All document schemas reside under the directory `src/core/schemas/`. The schema files are organized to enable code reuse between common entities like Requirements and Scenarios, which are shared across both main specifications and change deltas.

The primary schema files and their relationships are:

```mermaid
graph TD
    BaseSchema["base.schema.ts"]
    SpecSchema["spec.schema.ts"]
    ChangeSchema["change.schema.ts"]
    IndexFile["schemas/index.ts"]
    Constants["validation/constants.ts"]

    Constants --> BaseSchema
    Constants --> SpecSchema
    Constants --> ChangeSchema

    BaseSchema --> SpecSchema
    BaseSchema --> ChangeSchema
    SpecSchema --> IndexFile
    ChangeSchema --> IndexFile
    BaseSchema --> IndexFile

    Validator["validator.ts"]
    JsonConverter["json-converter.ts"]
    MarkdownParser["markdown-parser.ts"]

    IndexFile --> Validator
    IndexFile --> JsonConverter
    IndexFile --> MarkdownParser
```
Sources: [src/core/schemas/base.schema.ts:1-25](), [src/core/schemas/change.schema.ts:1-42](), [src/core/converters/json-converter.ts:1-44](), [src/core/validation/constants.ts:1-54]()

The `VALIDATION_MESSAGES` constants define minimum lengths and error messages used by the Zod schemas for validation.

---

## Document Schemas

### ScenarioSchema

Defined in `src/core/schemas/base.schema.ts` [src/core/schemas/base.schema.ts:4-9]().

A `Scenario` models the individual scenario blocks nested under a requirement, capturing behavior examples as raw textual blocks typically using BDD style (GIVEN, WHEN, THEN).

| Field  | Zod Type               | Constraint           |
|--------|------------------------|----------------------|
| `name` | `z.string().optional()`| Optional scenario header name |
| `rawText` | `z.string()`         | Must be non-empty    |

Validation ensures the scenario text is present (`min(1)`) with a user-friendly error from `VALIDATION_MESSAGES.SCENARIO_EMPTY`.

**TypeScript type:** `Scenario = z.infer<typeof ScenarioSchema>`

Sources: [src/core/schemas/base.schema.ts:4-9]()

---

### RequirementSchema

Defined in `src/core/schemas/base.schema.ts` [src/core/schemas/base.schema.ts:11-25]().

A `Requirement` represents a normative requirement with a descriptive text and associated scenarios. It is foundational for both specs and change deltas.

| Field      | Zod Type                       | Constraint                |
|------------|--------------------------------|---------------------------|
| `name`     | `z.string().optional()`        | Optional header name      |
| `text`     | `z.string()`                   | Minimum length 1          |
| `scenarios`| `z.array(ScenarioSchema)`      | Minimum length 1 (at least one scenario) |

Keyword enforcement for "SHALL" or "MUST" is deliberately not implemented inside Zod schema validation but instead is handled imperatively within the core `Validator.applySpecRules` validator [src/core/schemas/base.schema.ts:11-25](), which allows for more precise error diagnostics.

**TypeScript type:** `Requirement = z.infer<typeof RequirementSchema>`

Sources: [src/core/schemas/base.schema.ts:11-25]()

---

### SpecSchema

Defined in `src/core/schemas/spec.schema.ts` [src/core/schemas/spec.schema.ts:1-15]().

The `SpecSchema` models the top-level specification document structure as parsed from the spec Markdown files in `openspec/specs/`.

| Field        | Zod Type                         | Constraint                |
|--------------|---------------------------------|---------------------------|
| `name`       | `z.string()`                    | Non-empty string          |
| `overview`   | `z.string()`                    | Non-empty string, maps to the "Purpose" section |
| `requirements` | `z.array(RequirementSchema)`  | Non-empty array (at least one requirement) |
| `metadata`   | object (optional)                | With fields:              |
|              |                                 | - `version: string` (default `"1.0.0"`) |
|              |                                 | - `format: "openspec"` (literal) |
|              |                                 | - `sourcePath?: string` (optional) |

This schema enforces minimum presence of critical fields providing an example of how purpose and requirements are structurally represented from Markdown to stable typed data.

**TypeScript type:** `Spec = z.infer<typeof SpecSchema>`

Sources: [src/core/schemas/spec.schema.ts:1-15]()

---

### DeltaOperationType and DeltaSchema

Defined in `src/core/schemas/change.schema.ts` [src/core/schemas/change.schema.ts:10-22]().

`DeltaOperationType` is a Zod enum for the four recognized operations in a delta spec, crucial for semantic merging of changes:
- `ADDED`: For additions.
- `MODIFIED`: For modifications.
- `REMOVED`: For removals.
- `RENAMED`: For renaming requirements or specs.

The `DeltaSchema` represents metadata about a single change to a specification within the `change/` workflow.

| Field        | Zod Type                         | Constraint               |
|--------------|---------------------------------|--------------------------|
| `spec`       | `z.string()`                    | Non-empty string, spec name |
| `operation`  | `DeltaOperationType`            | One of the enum values    |
| `description`| `z.string()`                   | Non-empty description     |
| `requirement`| `RequirementSchema.optional()` | Optional, single requirement payload |
| `requirements`| `z.array(RequirementSchema).optional()` | Optional batch payload |
| `rename`     | Object `{ from: string; to: string }` (optional) | Required for RENAMED   |

**TypeScript types:** `DeltaOperation`, `Delta = z.infer<typeof DeltaSchema>`

Sources: [src/core/schemas/change.schema.ts:10-22]()

---

### ChangeSchema

Defined in `src/core/schemas/change.schema.ts` [src/core/schemas/change.schema.ts:24-38]().

The `ChangeSchema` models a complete change proposal in the change workflow, typically representing a `proposal.md` and its related delta specs inside a change directory.

| Field       | Zod Type                        | Constraint                                      |
|-------------|--------------------------------|------------------------------------------------|
| `name`      | `z.string()`                   | Non-empty string                                 |
| `why`       | `z.string()`                   | Min length 50, max length 1000 (justification) |
| `whatChanges`| `z.string()`                  | Non-empty string                                 |
| `deltas`    | `z.array(DeltaSchema)`         | Min length 1, max length 10 (encourages atomicity) |
| `metadata`  | object (optional)               | With fields:                                    |
|             |                                | - `version: string` (default "1.0.0")           |
|             |                                | - `format: "openspec-change"` (literal)         |
|             |                                | - `sourcePath?: string` (optional)              |

**TypeScript type:** `Change = z.infer<typeof ChangeSchema>`

Sources: [src/core/schemas/change.schema.ts:24-38]()

---

## Document Schema Relationships

```mermaid
erDiagram
    SpecSchema ||--o{ RequirementSchema : "contains"
    RequirementSchema ||--o{ ScenarioSchema : "has"
    ChangeSchema ||--o{ DeltaSchema : "comprised_of"
    DeltaSchema ||--o| RequirementSchema : "targets_single"
    DeltaSchema ||--o{ RequirementSchema : "targets_batch"
```
Sources: [src/core/schemas/base.schema.ts:4-19](), [src/core/schemas/spec.schema.ts:5-15](), [src/core/schemas/change.schema.ts:10-38]()

---

## Data Flow: Markdown to Schema

OpenSpec converts unstructured Markdown documents into structured data models via parsing components:
- `MarkdownParser` reads raw Markdown and produces structured objects.
- `ChangeParser` extends this for changes including delta spec handling.
- `JsonConverter` serializes these structured objects into JSON.

```mermaid
sequenceDiagram
    participant FS as "FileSystem"
    participant MP as "MarkdownParser"
    participant CP as "ChangeParser"
    participant CS as "ChangeSchema"
    participant JC as "JsonConverter"

    FS->>MP: "ReadMarkdown"
    MP->>CP: "ParseChange"
    CP->>CS: "ValidateWithZod"
    CS-->>MP: "ValidatedObject"
    MP->>JC: "SerializeJSON"
```
Sources: [src/core/parsers/markdown-parser.ts:11-191](), [src/core/parsers/change-parser.ts:5-75](), [src/core/converters/json-converter.ts:4-44]()

---

## Bridging Natural Language and Code Entity Spaces

### Diagram 1: Spec Viewing Workflow — Natural Language to Code Entities

```mermaid
graph TD
    User["UserCommand: openspec spec show"] --> CLI["SpecCommand.show"]
    CLI --> FS["FileSystem: read spec.md"]
    FS --> MP["MarkdownParser.parseSpec"]
    MP --> SpecObj["SpecSchema"]
    SpecObj --> Filter["filterSpec"]
    Filter --> Output["Console Output"]
```
Sources: [src/core/parsers/markdown-parser.ts:29-54](), [src/core/schemas/spec.schema.ts:1-15]()

### Diagram 2: Change Artifact Parsing Pipeline — Natural Language to Code

```mermaid
graph TD
    User["UserEdit: proposal.md"] --> CLI["ChangeCommand.show"]
    CLI --> FS["FileSystem: read proposal and deltas"]
    FS --> CP["ChangeParser.parseChangeWithDeltas"]
    CP --> DeltaObjs["DeltaSchema[]"]
    CP --> ChangeObj["ChangeSchema"]
    ChangeObj --> Validator["Validator.applyChangeRules"]
```
Sources: [src/core/parsers/change-parser.ts:21-75](), [src/core/schemas/change.schema.ts:24-38]()

---

# Summary

The core data model of OpenSpec is rigorously specified with Zod schemas to capture the essential shapes of specs, changes, and their components.

---

# References

- [src/core/schemas/base.schema.ts:1-28]()
- [src/core/schemas/spec.schema.ts:1-17]()
- [src/core/schemas/change.schema.ts:1-42]()
- [src/core/parsers/markdown-parser.ts:11-191]()
- [src/core/parsers/change-parser.ts:1-75]()
- [src/core/converters/json-converter.ts:1-44]()
- [src/core/validation/constants.ts:1-54]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/openspec-explore/SKILL.md](skills/openspec-explore/SKILL.md)
- [src/core/templates/index.ts](src/core/templates/index.ts)
- [src/core/templates/workflows/explore.ts](src/core/templates/workflows/explore.ts)
- [test/core/templates/explore.test.ts](test/core/templates/explore.test.ts)
- [test/core/templates/skill-templates-parity.test.ts](test/core/templates/skill-templates-parity.test.ts)

</details>



The Template System provides the instructional backbone for OpenSpec, covering two distinct layers:
* **Agent Skill and Command Templates**: Canonical instructions for OPSX workflow commands (e.g., `/opsx:new`, `/opsx:explore`) installed into AI tool configuration directories.
* **Schema Artifact Templates**: Markdown output formats tailored to workflow artifacts (e.g., `proposal.md`, `spec.md`), defined within schemas and loaded at runtime to guide AI agents through instruction enrichment.

Sources: `src/core/templates/types.ts:1-20()`, `src/core/templates/skill-templates.ts:1-21()`

---

## Template Architecture

Templates are structured objects containing metadata and instructional content, defined by TypeScript interfaces.

### SkillTemplate Interface

Represents cross-tool "skills" used by multiple AI assistants:

```typescript
export interface SkillTemplate {
  name: string;           // e.g., "openspec-explore"
  description: string;    // One-line summary
  instructions: string;   // Full markdown instructional content
  license?: string;       // Defaults to "MIT"
  metadata?: { author: string; version: string };
  compatibility?: string; // Defaults to "Requires openspec CLI."
}
```

Sources: `src/core/templates/types.ts:12-20()`

### CommandTemplate Interface

Meant for tool-specific command files (e.g., Cursor `.cursorrules` or Windsurf `.windsurfrules`):

```typescript
export interface CommandTemplate {
  name: string;
  description: string;
  category?: string;
  content: string;  // The main instructional content
}
```

Sources: `src/core/templates/types.ts:1-11()`

---

## Template Code Structure and Facade

Canonical templates are implemented as factory functions organized in workflow-focused modules under `src/core/templates/workflows/`. `src/core/templates/skill-templates.ts` re-exports these factories, grouping primary OPSX workflows.

| Workflow Module             | Skill Template Factory                 | Command Template Factory                 | Purpose                          |
|----------------------------|--------------------------------------|----------------------------------------|---------------------------------|
| `explore.ts`               | `getExploreSkillTemplate`             | `getOpsxExploreCommandTemplate`        | Thinking / Investigation        |
| `new-change.ts`            | `getNewChangeSkillTemplate`           | `getOpsxNewCommandTemplate`             | New change initialization       |
| `continue-change.ts`       | `getContinueChangeSkillTemplate`      | `getOpsxContinueCommandTemplate`        | Stepwise artifact creation      |
| `apply-change.ts`          | `getApplyChangeSkillTemplate`          | `getOpsxApplyCommandTemplate`           | Implementation execution        |
| `update-change.ts`         | `getUpdateChangeSkillTemplate`         | `getOpsxUpdateCommandTemplate`           | Revision of existing artifacts  |
| `ff-change.ts`             | `getFfChangeSkillTemplate`             | `getOpsxFfCommandTemplate`               | Fast-forward full planning      |
| `sync-specs.ts`            | `getSyncSpecsSkillTemplate`            | `getOpsxSyncCommandTemplate`             | Apply delta specifications      |
| `archive-change.ts`        | `getArchiveChangeSkillTemplate`         | `getOpsxArchiveCommandTemplate`           | Finalizing and archiving changes|
| `bulk-archive-change.ts`   | `getBulkArchiveChangeSkillTemplate`    | `getOpsxBulkArchiveCommandTemplate`      | Batch archiving of changes      |
| `verify-change.ts`         | `getVerifyChangeSkillTemplate`          | `getOpsxVerifyCommandTemplate`            | Validation checkpoints          |
| `onboard.ts`               | `getOnboardSkillTemplate`               | `getOpsxOnboardCommandTemplate`            | Onboarding and tutorials        |
| `propose.ts`               | `getOpsxProposeSkillTemplate`           | `getOpsxProposeCommandTemplate`            | Single-step change proposal     |

Sources: `src/core/templates/skill-templates.ts:1-35()`, `test/core/templates/skill-templates-parity.test.ts:79-104()`

---

## Three-Layer Instruction Assembly

When an AI agent requests instructions for a specific artifact within a change, the system dynamically assembles instructions from three hierarchical layers:

1. **Context Layer**: Supplies global project background and environmental details from `openspec/config.yaml` or `openspec/config.yml`.
2. **Rules Layer**: Applies artifact-specific constraints and semantic rules extracted from configuration (e.g., mandated keywords like `SHALL`/`MUST`).
3. **Template Layer**: Includes core artifact template content loaded from schema-defined Markdown files.

### Instruction Assembly Diagram

Title: "Three-Layer Instruction Assembly Flow"
```mermaid
graph LR
    PC["ProjectConfig"] --> CL["ContextLayer"]
    SC["SchemaDefinition"] --> TL["TemplateLayer"]
    TF["TemplateFile"] --> TL
    DL["ArtifactGraph"] --> AI["ArtifactInstructionsJSON"]
    PC --> RL["RulesLayer"]

    subgraph "Data Sources"
        PC
        SC
        TF
    end

    subgraph "Assembly Engine"
        CL
        RL
        TL
        DL
    end

    AI --> AGENT["AISkillAgent"]
```
Sources: `skills/openspec-explore/SKILL.md:1-30()`, `src/core/templates/workflows/explore.ts:1-20()`

---

## Parity Hashes for Template Integrity

The codebase maintains cryptographic hashes of template factory functions and generated skill contents to ensure template fidelity and prevent unintended drift. Function hashes (SHA-256) are stored for each skill template factory and validated in test suites (`test/core/templates/skill-templates-parity.test.ts`).

Sources: `test/core/templates/skill-templates-parity.test.ts:1-120()`

---

## Enrichment Pipeline and Dynamic State Queries

The enrichment pipeline synthesizes instructions considering live project and change states via status commands, instruction queries, and dependency resolution (`ArtifactGraph`).

Sources: `src/core/templates/workflows/explore.ts:1-60()`, `test/core/templates/explore.test.ts:1-60()`

---

## Bridging Natural Language to Code Entities

### Workflow Commands to Template Factories Mapping

Title: "Natural Language Workflow to Skill Factory Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EX["/opsx:explore"]
        NEW["/opsx:new"]
        CONT["/opsx:continue"]
        APPLY["/opsx:apply"]
        ARCH["/opsx:archive"]
        BULK["/opsx:bulk-archive"]
        VERIFY["/opsx:verify"]
        ONBOARD["/opsx:onboard"]
        PROPOSE["/opsx:propose"]
        SYNC["/opsx:sync"]
        UPDATE["/opsx:update"]
    end

    subgraph "CodeEntitySpace"
        GETEXP["getExploreSkillTemplate"]
        GETNEW["getNewChangeSkillTemplate"]
        GETCONT["getContinueChangeSkillTemplate"]
        GETAPPLY["getApplyChangeSkillTemplate"]
        GETARCH["getArchiveChangeSkillTemplate"]
        GETBULK["getBulkArchiveChangeSkillTemplate"]
        GETVERIFY["getVerifyChangeSkillTemplate"]
        GETONBOARD["getOnboardSkillTemplate"]
        GETPROPOSE["getOpsxProposeSkillTemplate"]
        GETSYNC["getSyncSpecsSkillTemplate"]
        GETUPDATE["getUpdateChangeSkillTemplate"]
    end

    EX --> GETEXP
    NEW --> GETNEW
    CONT --> GETCONT
    APPLY --> GETAPPLY
    ARCH --> GETARCH
    BULK --> GETBULK
    VERIFY --> GETVERIFY
    ONBOARD --> GETONBOARD
    PROPOSE --> GETPROPOSE
    SYNC --> GETSYNC
    UPDATE --> GETUPDATE
```
Sources: `src/core/templates/skill-templates.ts:8-34()`

---

### Instruction Generation Subsystem Flow

Title: "CLI Instruction Subsystem Flow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI["openspec_instructions_command"]
    end

    subgraph "CodeEntitySpace"
        CTX_LOAD["loadChangeContext"]
        ARTIFACT_GRAPH["ArtifactGraph"]
        TEMPLATE_LOAD["loadTemplateArtifacts"]
        INSTRUCTION_GEN["generateInstructions"]
        PROJ_CONFIG["readProjectConfig"]
        REF_INDEX["assembleReferenceIndex"]
    end

    CLI --> CTX_LOAD
    CTX_LOAD --> ARTIFACT_GRAPH
    CTX_LOAD --> PROJ_CONFIG
    PROJ_CONFIG --> REF_INDEX
    ARTIFACT_GRAPH --> INSTRUCTION_GEN
    TEMPLATE_LOAD --> INSTRUCTION_GEN
    INSTRUCTION_GEN --> CLI
```
Sources: `src/core/templates/workflows/explore.ts:1-40()`, `test/core/templates/explore.test.ts:130-150()`

---

# Page: File System Operations

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/completions/installers/bash-installer.ts](src/core/completions/installers/bash-installer.ts)
- [src/core/completions/installers/fish-installer.ts](src/core/completions/installers/fish-installer.ts)
- [src/core/completions/installers/powershell-installer.ts](src/core/completions/installers/powershell-installer.ts)
- [src/core/file-state.ts](src/core/file-state.ts)
- [src/utils/file-system.ts](src/utils/file-system.ts)
- [src/utils/spec-discovery.ts](src/utils/spec-discovery.ts)
- [src/utils/spec-path-containment.ts](src/utils/spec-path-containment.ts)
- [test/cli-e2e/spec-symlink-into-project.test.ts](test/cli-e2e/spec-symlink-into-project.test.ts)
- [test/core/commands/spec-command.security.test.ts](test/core/commands/spec-command.security.test.ts)
- [test/core/completions/installers/bash-installer.round-trip.test.ts](test/core/completions/installers/bash-installer.round-trip.test.ts)
- [test/core/completions/installers/bash-installer.test.ts](test/core/completions/installers/bash-installer.test.ts)
- [test/core/completions/installers/fish-installer.test.ts](test/core/completions/installers/fish-installer.test.ts)
- [test/core/completions/installers/powershell-installer.test.ts](test/core/completions/installers/powershell-installer.test.ts)
- [test/core/specs-apply.project-linked-spec.test.ts](test/core/specs-apply.project-linked-spec.test.ts)
- [test/core/specs-apply.security.test.ts](test/core/specs-apply.security.test.ts)
- [test/utils/file-system.test.ts](test/utils/file-system.test.ts)
- [test/utils/spec-discovery.test.ts](test/utils/spec-discovery.test.ts)

</details>



This document details the file system utilities and patterns used throughout OpenSpec for directory manipulation, file operations, line ending preservation, and cross-platform compatibility. These utilities handle common challenges like Windows permission errors (`EPERM`), cross-device moves (`EXDEV`), atomic writes, file locking, and secure path containment.

## Purpose and Scope

OpenSpec performs numerous file system operations when managing changes, specs, and archives. The core utilities address cross-platform challenges, particularly Windows-specific issues with directory operations, shell-specific completion installations, and secure file discovery. Key operations include:

- Moving change directories to archive with fallback strategies.
- Recursive directory copying for cross-device moves.
- Atomic file writes using temporary files and renames.
- File locking for shared state-file access.
- Safe file access, existence checking, and permission verification.
- Canonical path resolution to handle Windows short-path aliases.
- Line ending detection and normalization.
- Marker-based file updates for configuration injection.
- Strict path containment enforcement supporting project-linked spec files.

Sources: [src/utils/file-system.ts:1-106](), [src/core/archive.ts:230-262]()

---

## Directory Movement Strategy

### `moveDirectory` Function

The `moveDirectory` function implements a robust two-phase strategy for moving directories, with fallback mechanisms in case the preferred `fs.rename()` operation fails. This function is crucial for operations like moving completed change directories from `openspec/changes/` to `openspec/changes/archive/` in the Archive workflow.

This function attempts an atomic rename first. If this fails with errors `EPERM` or `EXDEV` — representing Windows permission locks or cross-device moves, respectively — it falls back to copying the entire directory recursively and then deleting the source.

**Flow Diagram: `moveDirectory` with EPERM/EXDEV Fallback**

```mermaid
flowchart TD
    Start["moveDirectory(src, dest)"]
    TryRename["Try fs.rename(src, dest)"]
    CheckError{"Error?"}
    CheckCode{"Error code?"}
    Success["✓ Move complete"]
    CopyRecursive["copyDirRecursive(src, dest)"]
    RemoveSource["fs.rm(src, {recursive, force})"]
    FallbackSuccess["✓ Move complete via fallback"]
    ThrowError["throw error"]
    
    Start --> TryRename
    TryRename --> CheckError
    CheckError -->|No error| Success
    CheckError -->|Error| CheckCode
    CheckCode -->|"EPERM or EXDEV"| CopyRecursive
    CheckCode -->|"Other error"| ThrowError
    CopyRecursive --> RemoveSource
    RemoveSource --> FallbackSuccess
```
*Sources: [src/core/archive.ts:250-262]()*

**Error codes and recovery strategies:**

| Error Code | Meaning                                   | Recovery Strategy       |
|------------|-------------------------------------------|------------------------|
| `EPERM`    | Permission denied due to Windows locks    | Fallback to copy & rm  |
| `EXDEV`    | Cross-device link error (different device) | Fallback to copy & rm  |
| Other      | Genuine filesystem error                   | Throw error to caller  |

This ensures cross-device moves or locked directories on Windows can still be moved reliably by falling back to copying.

Sources: [src/core/archive.ts:230-262]()

### `copyDirRecursive` Implementation

The fallback copy operation performs a recursive, depth-first directory traversal to copy all contents. It uses the `withFileTypes: true` option in `fs.readdir()` to optimize by avoiding extra `stat()` calls on each entry.

- For each directory entry, if it is a directory, recursively call `copyDirRecursive`.
- If the entry is a file, copy it directly using `fs.copyFile`.

Sources: [src/core/archive.ts:230-242]()

---

## File System Utility Class: `FileSystemUtils`

The `FileSystemUtils` class consolidates many static utility functions used throughout the OpenSpec codebase to maintain consistent file system interaction behavior. Its cross-platform considerations address path formatting, permission checks, canonicalization, and manipulation.

### Key Methods in `FileSystemUtils`

| Method                       | Description                                                                                                                | Source                          |
|------------------------------|----------------------------------------------------------------------------------------------------------------------------|--------------------------------|
| `toPosixPath`                | Converts Windows-style backslashes in a path to POSIX forward slashes, aiding glob compatibility across platforms.         | [src/utils/file-system.ts:86-89]()       |
| `canonicalizeExistingPath`   | Returns canonical absolute path, preferring native realpath resolution to expand Windows short-path aliases where available.| [src/utils/file-system.ts:94-105]()      |
| `assertPathWithin`           | Refuses a target that leaves an allowed directory, resolving symlinks and missing ancestor path segments safely.           | [src/utils/file-system.ts:113-126]()     |
| `assertPathWithinAllowingLinkedLeaf` | Allows a targeted symlink leaf to point outside if its parent directory is confined and link resolves.         | [src/utils/file-system.ts:134-153]()     |
| `resolveProjectArtifactPath` | Resolves relative artifact paths safely within a project directory to prevent escapes outside project boundaries.           | [src/utils/file-system.ts:155-163]()     |
| `canWriteFile`               | Checks whether a file path is writable, walking up parent directories and using `fs.access`. Handles Windows quirks.         | [src/utils/file-system.ts:16-40](), [test/utils/file-system.test.ts:180-210]() |

Sources: [src/utils/file-system.ts:82-177]()

---

### Canonical Path Resolution

OpenSpec prefers using `nodeFs.realpathSync.native()` where available to canonicalize paths, which resolves Windows short-path aliases (e.g., `PROGRA~1`) transparently, aiding in consistent path comparisons and containment assertions across the codebase.

If the native realpath fails, it falls back to `nodeFs.realpathSync` and then to `path.resolve`.

Example method behavior:

```typescript
static canonicalizeExistingPath(targetPath: string): string {
  try {
    return nodeFs.realpathSync.native(targetPath);
  } catch {
    try {
      return nodeFs.realpathSync(targetPath);
    } catch {
      return path.resolve(targetPath);
    }
  }
}
```

Sources: [src/utils/file-system.ts:94-105]()

---

### Path Containment and Security

The method `assertPathWithin(allowedDirectory, targetPath)` ensures that a file or directory lies strictly inside an allowed directory. This guards against directory traversal and symlink escapes. Additionally, OpenSpec supports project-linked spec files (e.g., capability specs linked to documentation locations within the repository) via specialized assertions like `assertDiscoveredSpecFile` [src/utils/spec-path-containment.ts:100-132]() and spec discovery routines [src/utils/spec-discovery.ts:29-67]().

- `assertPathWithin` compares resolved absolute paths and canonicalized potential paths.
- Symlinked leaves are handled carefully, ensuring parent containment while allowing internal or project-scoped links.

Sources: [src/utils/file-system.ts:113-177](), [src/utils/spec-discovery.ts:29-67]()

---

## Line Endings

OpenSpec includes utilities to detect and match line endings (`\r\n` vs `\n`) across files to preserve original formatting during edits and programmatic generation (`detectLineEnding`, `matchLineEnding`).

Sources: [src/utils/file-system.ts:3]()

---

## Atomic Writes

To prevent corruption during write operations (e.g., crashes or power failures), OpenSpec writes files atomically by:

- Creating required parent directories.
- Writing the new content to a temporary file in the same directory.
- Renaming the temporary file to the final path in a single atomic operation.

This ensures atomicity at the filesystem level.

**Code snippet for atomic write:**

```typescript
export async function writeFileAtomically(filePath: string, content: string): Promise<void> {
  const dirPath = path.dirname(filePath);
  await FileSystemUtils.createDirectory(dirPath);
  const tempPath = path.join(dirPath, `.${path.basename(filePath)}.${process.pid}.${Date.now()}.${Math.random().toString(36).slice(2)}.tmp`);

  try {
    await fs.writeFile(tempPath, content, 'utf-8');
    await fs.rename(tempPath, filePath);
  } catch (error) {
    await fs.rm(tempPath, { force: true }).catch(() => undefined);
    throw error;
  }
}
```

Sources: [src/core/file-state.ts:99-117]()

---

## File Locking Mechanism

OpenSpec employs a lock-file pattern to coordinate exclusive access to shared state files, such as the store registry.

**Lock acquisition process:**

- Attempt to open the lock file with exclusive creation flag (`'wx'`).
- If the file exists, read its creation time.
- If the lock is stale (>30 seconds), remove it and retry.
- Retry acquisition every 25ms until a 5-second acquisition deadline.
- Throws an error if unable to acquire within the deadline.

**Flow Diagram: File Locking Process**

```mermaid
flowchart TD
    Start["acquireFileLock(lockPath)"]
    TryOpen["Try fs.open(lockPath, 'wx')"]
    Success["✓ Lock acquired"]
    CheckEEXIST{"Error EEXIST?"}
    CheckStale{"Is lock stale? (>30s)"}
    StealLock["fs.rm(lockPath)"]
    Wait["Wait 25ms"]
    Timeout{"Deadline reached? (5s)"}
    Throw["Throw timeout error"]

    Start --> TryOpen
    TryOpen -->|Success| Success
    TryOpen -->|Error| CheckEEXIST
    CheckEEXIST -->|Yes| CheckStale
    CheckEEXIST -->|No| Throw
    CheckStale -->|Yes| StealLock
    CheckStale -->|No| Timeout
    StealLock --> TryOpen
    Timeout -->|Yes| Throw
    Timeout -->|No| Wait
    Wait --> TryOpen
```
*Sources: [src/core/file-state.ts:119-162]()*

Parameters:

- Poll interval: 25ms
- Timeout: 5 seconds for lock acquisition
- Stale threshold: 30 seconds

Sources: [src/core/file-state.ts:119-162](), [src/core/file-state.ts:62-64]()

---

## Shell Completion Installation

OpenSpec integrates with popular shells (Bash, Zsh, Fish, PowerShell) for CLI completion scripts. Each shell installer manages:

- User home directory detection.
- Determining installed completion script path.
- Backing up existing completions before overwriting.
- Writing completion scripts atomically.
- Safely modifying shell profile files to enable completions with markers.
- Supporting idempotent operations and user content preservation.

### Code Entity Mapping: Completion Installers

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
    Shell["UserShell(Bash/Fish/Zsh/PowerShell)"]
    Profile["ShellProfileScript(e.g., .bashrc, .zshrc, profile.ps1)"]
    Backup["BackupExistingCompletionScript"]
    end

    subgraph "CodeEntitySpace"
    Installer["BashInstaller / ZshInstaller / FishInstaller / PowerShellInstaller"]
    PathAccess["getInstallationPath() / getProfilePath()"]
    BackupFunc["backupExistingFile()"]
    ConfigureFunc["configureBashrc() / configureZshrc() / configureProfile() / install()"]
    end

    Shell -- managed by --> Installer
    Profile -- path obtained by --> PathAccess
    Backup -- created by --> BackupFunc
    Installer -- writes and configures --> ConfigureFunc
```
*Sources: [src/core/completions/installers/bash-installer.ts:12-166](), [src/core/completions/installers/zsh-installer.ts:12-222](), [src/core/completions/installers/fish-installer.ts:2-167](), [src/core/completions/installers/powershell-installer.ts:12-112]()*

### PowerShell Specifics

PowerShell profiles may be encoded in UTF-16LE or UTF-8, requiring detection and BOM handling to avoid invalid content. The installer uses encoding detection utilities to ensure scripts and profile modifications are saved correctly.

Sources: [src/core/completions/installers/powershell-installer.ts:30-67]()

---

## Code Entity Mapping: File System Utilities

This diagram maps user-level abstractions to their respective functions and classes in the codebase.

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
    Atomic["AtomicWrite"]
    Path["POSIXPathConversion"]
    Containment["PathContainment&LinkedLeafChecks"]
    Move["SafeDirectoryMove"]
    Lock["FileLocking"]
    Marker["Marker-basedFileUpdates"]
    end

    subgraph "CodeEntitySpace"
    WFA["writeFileAtomically(file-state.ts)"]
    FSP["FileSystemUtils.toPosixPath(file-system.ts)"]
    FSC["FileSystemUtils.assertPathWithin(file-system.ts)"]
    MD["moveDirectory(archive.ts)"]
    AFL["acquireFileLock(file-state.ts)"]
    UFM["FileSystemUtils.updateFileWithMarkers(file-system.ts)"]
    end

    Atomic -- implemented by --> WFA
    Path -- implemented by --> FSP
    Containment -- implemented by --> FSC
    Move -- implemented by --> MD
    Lock -- implemented by --> AFL
    Marker -- implemented by --> UFM
```
*Sources: [src/core/file-state.ts:99-162](), [src/utils/file-system.ts:81-177](), [src/core/archive.ts:230-262]()*

---

## Summary of Cross-Platform Utilities

| Category                    | Code Entity                              | Cross-Platform Considerations                                      |
|-----------------------------|----------------------------------------|-------------------------------------------------------------------|
| **Path Normalization**      | `FileSystemUtils.toPosixPath`          | Converts Windows paths to POSIX-style for glob compatibility      |
| **Directory Moves**         | `moveDirectory`                         | Handles `EPERM` and `EXDEV` errors for Windows and cross-device   |
| **Permission Checks**       | `FileSystemUtils.canWriteFile`          | Uses `fs.access` with writable flag, walks parents if missing     |
| **Atomic Writes**           | `writeFileAtomically`                   | Prevents partial writes by writing temp files and renaming        |
| **File Locking**            | `acquireFileLock`                       | Lock files with retry, stale detection, and timeout               |
| **Shell Completion Install**| `*Installer` classes                    | Handles shell-specific locations, backups, marker-based config    |
| **Canonical Paths**         | `canonicalizeExistingPath`              | Uses native realpath for Windows short-path expansion             |
| **Containment Enforcement** | `assertPathWithin`                      | Safely allows internal project symlinks while blocking escapes    |

Sources: [src/utils/file-system.ts:24-177](), [src/core/archive.ts:230-262](), [src/utils/spec-path-containment.ts:100-132]()

---

# End of Section 8.8 - File System Operations

---

# Page: Delta Application Algorithm

# Delta Application Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/archive.ts](src/core/archive.ts)
- [src/core/parsers/change-parser.ts](src/core/parsers/change-parser.ts)
- [src/core/parsers/markdown-parser.ts](src/core/parsers/markdown-parser.ts)
- [src/core/parsers/requirement-blocks.ts](src/core/parsers/requirement-blocks.ts)
- [src/core/parsers/spec-structure.ts](src/core/parsers/spec-structure.ts)
- [src/core/specs-apply.ts](src/core/specs-apply.ts)
- [src/core/validation/purpose-placeholder.ts](src/core/validation/purpose-placeholder.ts)
- [src/core/validation/validator.ts](src/core/validation/validator.ts)
- [test/core/archive.test.ts](test/core/archive.test.ts)
- [test/core/parsers/closed-requirement-heading.test.ts](test/core/parsers/closed-requirement-heading.test.ts)
- [test/core/parsers/closed-section-heading.test.ts](test/core/parsers/closed-section-heading.test.ts)
- [test/core/parsers/markdown-parser.test.ts](test/core/parsers/markdown-parser.test.ts)
- [test/core/purpose-placeholder.test.ts](test/core/purpose-placeholder.test.ts)
- [test/core/specs-apply.serialization.test.ts](test/core/specs-apply.serialization.test.ts)

</details>



This page explains the semantic delta application algorithm central to OpenSpec’s sync and archive workflows. It details how delta spec files stored within change directories are parsed and applied to update main specifications, ensuring semantic correctness, strict operation order, robust normalization, scenario-loss detection, and conflict handling.

---

## Overview

OpenSpec manages specification updates through *delta specs* provided as input in change directories like:

```
openspec/changes/<change>/specs/<capability>/spec.md
```

When a change is archived or synced, OpenSpec applies these delta specs to the corresponding main specifications housed under:

```
openspec/specs/<capability>/spec.md
```

The application algorithm interprets the delta spec's operations—`ADDED`, `MODIFIED`, `REMOVED`, and `RENAMED`—applying them in a strict controlled sequence to produce an updated and semantically merged main spec that reflects requested changes without losing existing content unexpectedly.

**Strict Operation Order:**

| Step | Operation  | Action                                                                                       |
|-------|------------|----------------------------------------------------------------------------------------------|
| 1     | RENAMED    | Rename requirement headers in the target spec first. Ensures subsequent steps see new names. |
| 2     | REMOVED    | Remove matching requirements and their scenarios.                                            |
| 3     | MODIFIED   | Replace existing requirement blocks fully, preserving scenarios correctly.                   |
| 4     | ADDED      | Append new requirements at the end of the Requirements section.                              |

This ordering guarantees that:
- Renames modify the headers so `MODIFIED` and other operations observe the post-rename names.
- Removed requirements are cleared before modifications or additions, preventing conflicts.
- Modifications fully replace blocks and do not cause silent scenario losses.
- Added requirements do not collide with existing names.

Sources: [src/core/specs-apply.ts:118-162](), [src/core/archive.ts:1-167]()

---

## Delta Spec File Format

Delta specs are Markdown files organized by operation-type sections, each denoted by a second-level header:

```markdown
## ADDED Requirements
### Requirement: New Feature
The system SHALL implement this.

#### Scenario: Basic use
- **GIVEN**...

## MODIFIED Requirements
### Requirement: Existing Feature
The system SHALL now do something else.

## REMOVED Requirements
### Requirement: Obsolete Feature

## RENAMED Requirements
- FROM: ### Requirement: Old Feature
- TO: ### Requirement: New Feature
```

**Key rules:**

| Operation | Required Content                 | Matching Method               |
|-----------|--------------------------------|------------------------------|
| ADDED     | Full requirement block + scenarios | Must not already exist      |
| MODIFIED  | Full replacement of requirement block + scenarios | Matches header normalized from main spec |
| REMOVED   | Requirement header/name only   | Matches normalized main spec header |
| RENAMED   | Paired `FROM` and `TO` headers | References normalized names |

Sections are parsed case-insensitively, handling headers with or without closing runs of `#` (e.g., `### Requirement: Foo ###` normalizes to `Foo`).

Sources: [src/core/parsers/requirement-blocks.ts:30-121](), [src/core/specs-apply.ts:118-162]()

---

## Parsing Pipeline

The delta application process proceeds through these main steps:

1. **Discovery:** `findSpecUpdates(changeDir, mainSpecsDir)` [src/core/specs-apply.ts:121-162]() scans the change’s `specs/` subtree to locate delta spec files and compute target locations in main specs.

2. **Parsing Delta Specs:** `parseDeltaSpec(content)` extracts delta headers (`ADDED`, `MODIFIED`, etc.) and their contained requirement blocks, ignoring fenced code blocks to avoid misinterpretations.

3. **Parsing Main Spec:** `extractRequirementsSection(content)` [src/core/parsers/requirement-blocks.ts:53-131]() breaks the target main spec into `before`, `headerLine`, `preamble`, `bodyBlocks`, and `after`.

4. **Merging:** The semantic merge applies operations in strict order via `buildUpdatedSpec()` [src/core/specs-apply.ts:168-185]().

5. **Rebuild:** The merged requirement blocks are serialized back into Markdown with preserved line endings and spacing conventions.

Diagram: Delta Parsing and Application Data Flow

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    DELTA["DeltaSpecFile\nchanges/<change>/specs/<cap>/spec.md"]
    MAIN["MainSpecFile\nspecs/<cap>/spec.md"]
  end

  subgraph "Code Entity Space"
    FS["findSpecUpdates()\nspecs-apply.ts"]
    PDS["parseDeltaSpec()\nrequirement-blocks.ts"]
    ERS["extractRequirementsSection()\nrequirement-blocks.ts"]
    BUILDER["buildUpdatedSpec()\nspecs-apply.ts"]
    VAL["Validator.validateChangeDeltaSpecs()\nvalidator.ts"]
  end

  DELTA --> FS
  FS --> PDS
  MAIN --> ERS
  PDS --> BUILDER
  ERS --> BUILDER
  BUILDER --> VAL
  VAL --> OUT["UpdatedMergedSpecContent"]
```

Sources: [src/core/specs-apply.ts:121-185](), [src/core/parsers/requirement-blocks.ts:30-131](), [src/core/validation/validator.ts:175-176]()

---

## Header Normalization and Requirement Matching

Requirement headers are pivotal identifiers. Matching requirements for merge operations uses normalized names with these functions:

- `normalizeRequirementName(name: string): string` [src/core/parsers/requirement-blocks.ts:30-33]()  
  Strips trailing runs of `#` from CommonMark ATX headers and trims surrounding whitespace.

- `foldRequirementName(name: string): string` [src/core/parsers/requirement-blocks.ts:43-45]()  
  Case-insensitive, whitespace-normalized folding used for typo detection and conflict prevention.

Normalized names are computed consistently for all delta and main spec headers, ensuring precise semantic merges.

Sources: [src/core/parsers/requirement-blocks.ts:30-45](), [test/core/parsers/closed-requirement-heading.test.ts:24-44]()

---

## Detailed Operation Implementation

### 1. RENAMED Application
- Process each `RENAMED` pair in the delta.
- Locate the `FROM` requirement header line in the target main spec.
- Replace that header line with the `TO` header prior to removals and modifications.

### 2. REMOVED Application
- For each `REMOVED` requirement, find the matching normalized header.
- Remove the entire requirement block, including all scenarios and associated content.

### 3. MODIFIED Application
- For each `MODIFIED` requirement, replace the matching requirement block in the main spec with the delta block entirely.
- **Scenario-Loss Check:** Verify that none of the scenarios existing in the current main spec are dropped silently. If a MODIFIED block omits any existing scenario, the merge is refused.

### 4. ADDED Application
- Append all `ADDED` requirement blocks sequentially at the end of the `## Requirements` section.
- Validate that new requirement names do not collide with current or renamed requirements.

Diagram: Semantic Merge Step Sequence

```mermaid
flowchart TD
  start["LoadMainSpecAndDeltaSpec"]
  step1["ApplyRENAMED:ReplaceHeaders"]
  step2["ApplyREMOVED:DeleteMatchedBlocks"]
  step3["ApplyMODIFIED:ReplaceMatchedBlocks"]
  step4["ApplyADDED:AppendNewBlocks"]
  finish["SerializeUpdatedSpecToMarkdown"]

  start --> step1 --> step2 --> step3 --> step4 --> finish
```

Sources: [src/core/specs-apply.ts:168-185]()

---

## Scenario-Loss Detection

Maintaining parity of scenarios is critical. OpenSpec ensures:
- Every scenario header in a main spec must be present in the modified delta unless the requirement is removed.
- Scenarios without body are filtered out.
- Loss detection throws errors during both `validate` and `archive` workflows.

Sources: [src/core/validation/validator.ts:175-176]()

---

## Header and Content Tail Normalization

OpenSpec preserves tailing content after the `## Requirements` header and between requirement blocks using `extractRequirementsSection()` [src/core/parsers/requirement-blocks.ts:53-131](). Warnings are issued if orphaned content would be quietly lost.

Sources: [src/core/parsers/requirement-blocks.ts:53-131](), [src/core/specs-apply.ts:121-185]()

---

## Conflict and Error Handling

Conflicts such as unpaired `RENAMED` lines or missing `REMOVED` requirements produce warnings or errors. Duplicate or ambiguous requirement names cause errors detected by `findMainSpecStructureIssues()` [src/core/parsers/spec-structure.ts:18-97]().

Sources: [src/core/parsers/spec-structure.ts:18-97](), [src/core/validation/validator.ts:110-154]()

---

## Atomic File Writes and Line Ending Preservation

The final merged spec is serialized preserving line endings (`matchLineEnding()` [src/core/specs-apply.ts:35]()) and using atomic write operations via `FileSystemUtils` to avoid partial file states.

Sources: [src/core/specs-apply.ts:33-36](), [test/core/specs-apply.serialization.test.ts:73-85]()

---

## Summary Diagram: Mapping System Components to Code Entities

```mermaid
graph TD
  subgraph "OpenSpec CLI Workflows"
    ARCH["ArchiveCommand.execute()\narchive.ts"]
    SYNC["SpecSyncWorkflow\nspecs-apply.ts"]
  end

  subgraph "Delta Application Core"
    FSUP["findSpecUpdates()\nspecs-apply.ts"]
    PDS["parseDeltaSpec()\nrequirement-blocks.ts"]
    ERS["extractRequirementsSection()\nrequirement-blocks.ts"]
    BUS["buildUpdatedSpec()\nspecs-apply.ts"]
    VAL["Validator.validateChangeDeltaSpecs()\nvalidator.ts"]
  end

  ARCH --> FSUP
  SYNC --> FSUP
  FSUP --> PDS
  FSUP --> ERS
  PDS --> BUS
  ERS --> BUS
  BUS --> VAL
```

Sources: [src/core/archive.ts:1-167](), [src/core/specs-apply.ts:121-185](), [src/core/parsers/requirement-blocks.ts:53-131]()

---

# Page: Artifact Graph Engine

# Artifact Graph Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/schemas/schema-yaml.md](docs-lab/reference/schemas/schema-yaml.md)
- [docs/agent-contract.md](docs/agent-contract.md)
- [openspec/specs/artifact-graph/spec.md](openspec/specs/artifact-graph/spec.md)
- [openspec/specs/instruction-loader/spec.md](openspec/specs/instruction-loader/spec.md)
- [src/commands/workflow/status.ts](src/commands/workflow/status.ts)
- [src/core/artifact-graph/instruction-loader.ts](src/core/artifact-graph/instruction-loader.ts)
- [src/core/artifact-graph/outputs.ts](src/core/artifact-graph/outputs.ts)
- [src/core/change-status-policy.ts](src/core/change-status-policy.ts)
- [src/core/templates/skill-templates.ts](src/core/templates/skill-templates.ts)
- [src/utils/task-progress.ts](src/utils/task-progress.ts)
- [test/cli-e2e/apply-wrapped-tasks.test.ts](test/cli-e2e/apply-wrapped-tasks.test.ts)
- [test/commands/apply-instructions-tasks.test.ts](test/commands/apply-instructions-tasks.test.ts)
- [test/commands/status-all.test.ts](test/commands/status-all.test.ts)
- [test/commands/store-action-context.test.ts](test/commands/store-action-context.test.ts)
- [test/core/artifact-graph/instruction-loader.test.ts](test/core/artifact-graph/instruction-loader.test.ts)
- [test/core/artifact-graph/outputs.test.ts](test/core/artifact-graph/outputs.test.ts)
- [test/core/artifact-graph/state.test.ts](test/core/artifact-graph/state.test.ts)
- [test/utils/task-progress.list-markers.test.ts](test/utils/task-progress.list-markers.test.ts)
- [test/utils/task-progress.test.ts](test/utils/task-progress.test.ts)

</details>



The Artifact Graph Engine is the foundation of OpenSpec's schema-driven workflow architecture. It builds and maintains a dependency graph of artifacts defined by specification schemas, tracks their state from the filesystem, and provides context-enriched instructions for artifact creation and task application. This engine powers OpenSpec's action-oriented workflows via fine-grained dependency resolution, topological ordering, and dynamic unlock detection.

## Purpose and Scope

This page covers the internal implementation of the Artifact Graph Engine, detailing:

- The construction and representation of artifact dependency graphs from `schema.yaml` manifests.
- The artifact state machine determining `done`, `skipped`, `ready`, and `blocked` states.
- The loading of change context via `loadChangeContext()`, including schema resolution, graph building, and completion detection.
- Dynamic instruction generation combining templates, project configuration, change metadata, and graph dependencies.
- Topological sorting used to order artifacts while respecting dependencies and schema declaration order.
- Unlock detection logic determining which artifacts become enabled upon completion of others.

Sources: [src/core/artifact-graph/instruction-loader.ts:1-75](), [openspec/specs/artifact-graph/spec.md:1-5](), [docs-lab/reference/schemas/schema-yaml.md:1-20]()

---

## Core Concepts

### Artifact Dependency Graph Construction

Each OpenSpec schema defines a set of artifacts and their dependencies in a manifest file `schema.yaml`. The engine constructs a Directed Acyclic Graph (DAG) using `ArtifactGraph` where nodes represent artifacts and edges represent `requires` dependencies.

- **Nodes**: Defined by an `id`, a `description`, and output paths specified via `generates` (literal files or glob patterns).
- **Edges**: Capture direct prerequisites; an artifact can only become ready when all artifacts listed in its `requires` field are completed.
- **Roots**: Artifacts with no dependencies (such as `proposal`).

The DAG structure prevents circular references and enforces a strict build order.

Diagram: Artifact Dependency Graph Mapping to Schema Definitions
```mermaid
graph TD
  subgraph "Code Entity Space: schema.yaml"
    artifactProposal["Artifact ID: proposal\ngenerates: proposal.md"]
    artifactSpecs["Artifact ID: specs\ngenerates: specs/**/*.md\nrequires: [proposal]"]
    artifactDesign["Artifact ID: design\ngenerates: design.md\nrequires: [proposal]"]
    artifactTasks["Artifact ID: tasks\ngenerates: tasks.md\nrequires: [specs, design]"]
  end

  subgraph "Natural Language Space: DAG"
    proposal["proposal.md"]
    specs["specs/**/*.md"]
    design["design.md"]
    tasks["tasks.md"]
  end

  artifactProposal -.-> proposal
  artifactSpecs -.-> specs
  artifactDesign -.-> design
  artifactTasks -.-> tasks

  proposal --> specs
  proposal --> design
  specs --> tasks
  design --> tasks
```

Sources: [src/core/artifact-graph/graph.ts:1-50](), [docs-lab/reference/schemas/schema-yaml.md:44-56]()

### Artifact States and State Machine

Artifacts exist in one of four states within the workflow:

| State | Description | Conditions |
|---|---|---|
| **DONE** | Artifact outputs exist on disk | All associated files matching resolved concrete paths or globs are present. |
| **SKIPPED** | Artifact is explicitly skipped | Change metadata `.openspec.yaml` declares `skip_specs: true` for spec-level artifacts. |
| **READY** | All dependencies are satisfied | Every artifact required by this node is in the `done` or `skipped` state. |
| **BLOCKED** | One or more dependencies are missing | At least one required artifact is neither `done` nor `skipped`. |

This state machine controls workflow gating, preventing agents from writing downstream artifacts or entering implementation phases until prerequisites are fulfilled.

Sources: [src/core/artifact-graph/instruction-loader.ts:156-170](), [src/core/artifact-graph/state.ts:1-37]()

### Schema Resolution Hierarchy in `loadChangeContext`

When loading a change context, the engine resolves the target schema using the following precedence:

Diagram: Schema Resolution Hierarchy mapping configuration layers to `resolver.ts`
```mermaid
graph TD
  subgraph "Code Entity Space: resolveSchemaForChange"
    cliFlag["CLI Flag (--schema)"]
    metaFile["Change Metadata (.openspec.yaml schema field)"]
    projConfig["Project Config (openspec/config.yaml schema field)"]
    defSchema["Built-in Default ('spec-driven')"]
  end

  cliFlag -->|Overrides| metaFile
  metaFile -->|Overrides| projConfig
  projConfig -->|Falls Back To| defSchema
```

- Explicit CLI flags override all other settings.
- The `.openspec.yaml` file inside the specific change directory provides a per-change override.
- Project-level configuration (`openspec/config.yaml`) sets the project default.
- The built-in `spec-driven` schema serves as the final fallback.

Sources: [src/core/artifact-graph/instruction-loader.ts:209-234](), [src/utils/change-metadata.ts:6-15](), [src/core/artifact-graph/resolver.ts:1-50]()

---

## Architecture and Subsystems

### Component Overview

```mermaid
graph LR
  subgraph CLI["CLI Command Layer"]
    statusCmd["statusCommand()"]
    instCmd["instructionsCommand()"]
  end

  subgraph Engine["Artifact Graph Engine"]
    loader["instruction-loader.ts\n(loadChangeContext, generateInstructions, formatChangeStatus)"]
    graph["graph.ts\n(ArtifactGraph)"]
    state["state.ts\n(detectCompleted)"]
    outputs["outputs.ts\n(resolveArtifactOutputs)"]
    resolver["resolver.ts\n(resolveSchema)"]
  end

  subgraph Models["Data Structures"]
    ctx["ChangeContext"]
    instr["ArtifactInstructions"]
    status["ChangeStatus"]
  end

  statusCmd --> loader
  instCmd --> loader
  loader --> graph
  loader --> state
  loader --> outputs
  loader --> resolver
  loader --> ctx
  loader --> instr
  loader --> status
```

Sources: [src/core/artifact-graph/instruction-loader.ts:1-126](), [src/commands/workflow/status.ts:100-114](), [src/core/artifact-graph/outputs.ts:1-30]()

---

## Instruction Generation Pipeline

The `generateInstructions()` function compiles structured instruction payloads for individual artifacts by combining multiple context layers:

- The artifact template file loaded from the schema's `templates/` directory.
- Project-level context and rules from `openspec/config.yaml`.
- Change metadata flags (e.g., `skip_specs`).
- Resolved absolute output paths for generated artifacts.
- Dependency completion status and missing dependency lists.
- Upstream store reference indices when cross-root references are active.

```mermaid
graph LR
  subgraph Config ["Configuration Space"]
    cfg["Project Config (openspec/config.yaml)"] --> gen
    meta["Change Metadata (.openspec.yaml)"] --> gen
    refs["Reference Index"] --> gen
  end

  subgraph Schema ["Schema Space"]
    tpl["Template Files (templates/*.md)"] --> gen
    inst["schema.yaml Instruction Field"] --> gen
  end

  gen["generateInstructions()"] --> result["ArtifactInstructions Object"]
  result --> cli["CLI Commands"]
```

Sources: [src/core/artifact-graph/instruction-loader.ts:87-126](), [src/core/artifact-graph/instruction-loader.ts:258-314]()

---

## Technical Implementation Details

### `loadChangeContext`

The `loadChangeContext()` function performs the initial wiring for a change workflow session:
1. Resolves the active schema using the schema resolution hierarchy.
2. Loads the schema definition and constructs the `ArtifactGraph` via `ArtifactGraph.fromSchema()`.
3. Detects completed artifacts on disk using `detectCompleted()`, accounting for `skip_specs` configurations.
4. Returns a `ChangeContext` object encapsulating the graph, completion set, metadata, and path configurations.

Sources: [src/core/artifact-graph/instruction-loader.ts:50-75](), [src/core/artifact-graph/state.ts:1-37]()

### `generateInstructions`

Given a `ChangeContext` and target artifact ID, `generateInstructions()`:
- Validates the artifact's presence in the graph, throwing a `TemplateLoadError` if the template file is missing.
- Resolves all concrete output paths and globs associated with the artifact.
- Compiles project context, rules, dependency states, and potential skip warnings into an `ArtifactInstructions` data transfer object.

Sources: [src/core/artifact-graph/instruction-loader.ts:37-45](), [src/core/artifact-graph/instruction-loader.ts:87-126]()

### `formatChangeStatus`

The `formatChangeStatus()` function transforms a `ChangeContext` into a `ChangeStatus` payload:
- Orders all schema artifacts via topological sorting.
- Computes individual statuses (`done`, `skipped`, `ready`, `blocked`).
- Aggregates missing dependencies for blocked items.
- Derives plain-language next steps using policies from `change-status-policy.ts`.

Sources: [src/core/artifact-graph/instruction-loader.ts:175-188](), [src/core/change-status-policy.ts:118-141]()

---

## Topological Sort and Dependency Resolution

The engine implements Kahn's algorithm for topological sorting with strict tie-breaking rules:
- Nodes with zero unsatisfied incoming edges are placed into an execution queue.
- When multiple artifacts become ready simultaneously (e.g., `specs` and `design` both requiring `proposal`), they are ordered strictly according to their declaration order in `schema.yaml`, rather than alphabetically.

```mermaid
flowchart TD
  start["Initialize Graph & In-Degrees"] --> queue["Enqueue Root Artifacts\n(requires: empty)"]
  queue --> process{"Queue Empty?"}
  process -- No --> pop["Pop Next Ready Node\n(Preserve Schema Declaration Order)"]
  pop --> add["Append to Topological Sort Order"]
  add --> decrement["Decrement In-Degree of Dependents"]
  decrement --> checkDeps["Dependent In-Degree == 0?"]
  checkDeps -- Yes --> enqueueDep["Enqueue Dependent"]
  checkDeps -- No --> process
  enqueueDep --> process
  process -- Yes --> finish["Return Ordered Artifact List"]
```

Sources: [openspec/specs/artifact-graph/spec.md:33-52](), [src/core/artifact-graph/graph.ts:20-70]()

---

## Unlock Detection Logic

Unlock detection identifies which downstream artifacts become enabled upon completing a given artifact ID. The engine inspects all artifact definitions in the graph to find nodes whose `requires` array includes the target artifact identifier.

```ts
const unlocks = graph
  .getAllArtifacts()
  .filter((a) => a.requires.includes(currentArtifactId))
  .map((a) => a.id);
```

Sources: [src/core/artifact-graph/instruction-loader.ts:118-120]()

---

## Summary of Key Functions

| Function | Description | File & Line Range |
|---|---|---|
| `loadChangeContext()` | Resolves schema, builds DAG, detects completion state, and reads change metadata. | [src/core/artifact-graph/instruction-loader.ts:50-75]() |
| `generateInstructions()` | Compiles artifact templates, project rules, dependencies, and unlock info into instruction objects. | [src/core/artifact-graph/instruction-loader.ts:87-126]() |
| `formatChangeStatus()` | Formats change context into status records containing progress, states, and next steps. | [src/core/artifact-graph/instruction-loader.ts:175-188]() |
| `ArtifactGraph.fromSchema()` | Parses manifest and builds the artifact DAG for graph queries and topological sorts. | [src/core/artifact-graph/graph.ts:1-50]() |
| `detectCompleted()` | Scans change directories against artifact output patterns to evaluate completion. | [src/core/artifact-graph/state.ts:1-37]() |
| `resolveArtifactOutputs()` | Resolves literal and glob patterns under containment rules within the change directory. | [src/core/artifact-graph/outputs.ts:1-30]() |

Sources: [src/core/artifact-graph/instruction-loader.ts:50-188](), [src/core/artifact-graph/graph.ts:1-50](), [src/core/artifact-graph/state.ts:1-37](), [src/core/artifact-graph/outputs.ts:1-30]()

---

# Page: Interactive Mode System

# Interactive Mode System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/help/faq.md](docs-lab/help/faq.md)
- [openspec/changes/simplify-skill-installation/proposal.md](openspec/changes/simplify-skill-installation/proposal.md)
- [openspec/changes/simplify-skill-installation/specs/cli-init/spec.md](openspec/changes/simplify-skill-installation/specs/cli-init/spec.md)
- [openspec/changes/simplify-skill-installation/specs/cli-update/spec.md](openspec/changes/simplify-skill-installation/specs/cli-update/spec.md)
- [openspec/changes/simplify-skill-installation/tasks.md](openspec/changes/simplify-skill-installation/tasks.md)
- [src/commands/change.ts](src/commands/change.ts)
- [src/commands/show.ts](src/commands/show.ts)
- [src/commands/spec.ts](src/commands/spec.ts)
- [src/commands/validate.ts](src/commands/validate.ts)
- [src/prompts/searchable-multi-select.ts](src/prompts/searchable-multi-select.ts)
- [src/ui/welcome-screen.ts](src/ui/welcome-screen.ts)
- [src/utils/interactive.ts](src/utils/interactive.ts)
- [test/core/tool-search-aliases.test.ts](test/core/tool-search-aliases.test.ts)
- [test/core/validation.archive-preflight.test.ts](test/core/validation.archive-preflight.test.ts)
- [test/prompts/searchable-multi-select.test.ts](test/prompts/searchable-multi-select.test.ts)
- [test/ui/welcome-screen.test.ts](test/ui/welcome-screen.test.ts)
- [test/utils/interactive.test.ts](test/utils/interactive.test.ts)

</details>



The Interactive Mode System manages OpenSpec's capability to detect interactive terminal environments and adapt its user interfaces accordingly. This system provides seamless interactive prompts when possible (e.g., local TTY sessions), gracefully degrades in Continuous Integration (CI) or non-TTY environments, handles explicit flags like `--no-interactive` or `--yes`, and powers rich selection widgets and confirmation flows without unexpected hangs or noisy log output.

---

## 1. Purpose and Scope

OpenSpec commands often accept optional positional parameters such as change IDs, spec IDs, or workflow options. When these parameters are omitted, OpenSpec attempts to present an interactive prompt allowing the user to select from available options. If the environment does not support interactivity (due to CI, non-TTY stdin, or explicit flags), OpenSpec falls back to non-interactive behavior: printing descriptive error messages or hints and exiting gracefully.

| Component | File | Purpose |
| :--- | :--- | :--- |
| **Interactive State Helpers** | [src/utils/interactive.ts:1-31]() | Detect interactive environment based on TTY, flags, and CI. |
| **No-Interactive Option Resolution** | [src/utils/interactive.ts:20-23]() | Normalize flags like `--no-interactive` and internal booleans. |
| **Prompt Implementation** | [src/utils/interactive.ts:92-106]() | `confirmPrompt` abstraction for TTY and non-TTY user prompts. |
| **Prompt Failure Recognition** | [src/utils/interactive.ts:60-70]() | Detect if prompt failure was due to environment (EOF, pipes). |
| **Searchable Multi-Select Prompt** | [src/prompts/searchable-multi-select.ts:39-162]() | Dynamic multi-select prompt with search filtering and keybindings. |

Sources: [src/utils/interactive.ts:1-31](), [src/prompts/searchable-multi-select.ts:39-162]()

---

## 2. Interactive Detection Logic & Environment Checks

The core user-facing detection check is the function `isInteractive`, which evaluates if OpenSpec can safely prompt the user.

```mermaid
flowchart TD
    A["Call: isInteractive(options)"] --> B["resolveNoInteractive(options)"]
    B -- "true" --> C["Return false: non-interactive mode forced"]
    B -- "false" --> D["Check environment variable OPEN_SPEC_INTERACTIVE"]
    D -- "equals '0'" --> C
    D -- "not '0'" --> E["Check presence of 'CI' environment variable"]
    E -- "set" --> C
    E -- "not set" --> F["Check if stdin is a TTY (process.stdin.isTTY)"]
    F -- "true" --> G["Return true: interactivity allowed"]
    F -- "false" --> C
```

### Implementation Details

- **Flag Resolution**: The helper `resolveNoInteractive` normalizes both the explicit `noInteractive` boolean and the Commander.js style `interactive` flag (which is set to `false` when `--no-interactive` is passed) [src/utils/interactive.ts:20-23]().
- **Environment Variables**: Setting `OPEN_SPEC_INTERACTIVE='0'` forcibly disables interactivity. The presence of any `CI` environment variable disables prompts per common CI conventions [src/utils/interactive.ts:25-31]().
- **TTY Interrogation**: `process.stdin.isTTY` must evaluate to `true` for interactive prompts to be enabled [src/utils/interactive.ts:30-31]().

Sources: [src/utils/interactive.ts:1-31]()

---

## 3. `--no-interactive` Handling & Flag Normalization

Commander.js negated options automatically set a flag `interactive: false` when `--no-interactive` is passed on the CLI. The `resolveNoInteractive` helper correctly handles this pattern combined with the internal `noInteractive` boolean used by API consumers [src/utils/interactive.ts:20-23]().

This behavior is verified in tests to ensure prompts never appear when `--no-interactive` is elected, even if valid prompt choices exist [test/utils/interactive.test.ts:55-95]().

Sources: [src/utils/interactive.ts:20-23](), [test/utils/interactive.test.ts:55-95]()

---

## 4. Prompt Components & Graceful Degradation

OpenSpec provides a unified prompting system through `confirmPrompt()` and advanced components like `searchableMultiSelect()` [src/utils/interactive.ts:92-106](), [src/prompts/searchable-multi-select.ts:39-162]().

```mermaid
sequenceDiagram
    participant CLI as "OpenSpec CLI Command"
    participant UTIL as "src/utils/interactive.ts"
    participant INQ as "@inquirer/prompts"
    participant RL as "node:readline"

    CLI->>UTIL: confirmPrompt(prompt)
    UTIL->>UTIL: Check if stdin && stdout are TTYs
    alt Both stdin and stdout are TTY
        UTIL->>INQ: Invoke interactive confirm prompt
        INQ-->>UTIL: Return boolean answer (yes/no)
    else Non-TTY or piped output/input
        UTIL->>RL: Read single line answer without ANSI escapes
        RL-->>UTIL: Return boolean answer (yes/no)
    end
    UTIL-->>CLI: Return answer to command
```

### Fallback Behavior
- When both `stdin` and `stdout` are TTYs, `confirmPrompt()` uses the rich prompt from `@inquirer/prompts` with interactive navigation and ANSI cursor control [src/utils/interactive.ts:92-106]().
- When either stream is not a TTY (e.g., piped stdin or redirected stdout), it falls back to a simple `readYesNo` implementation using Node.js `readline` without emitting ANSI sequences. This preserves readable logs and non-interactive agents' ability to pipe input like `printf 'y\n' | openspec archive ...` [src/utils/interactive.ts:108-174]().

Sources: [src/utils/interactive.ts:92-174](), [src/prompts/searchable-multi-select.ts:39-162]()

---

## 5. Prompt Failure Classification & EOF Handling

If no input can be read (e.g., EOF on stdin), the fallback throws a special `ExitPromptError`. The CLI commands then classify this as a non-interactive failure using `isNonInteractivePromptError()`, indicating that a confirmation was not possible due to lack of terminal capabilities [src/utils/interactive.ts:60-70]().

Sources: [src/utils/interactive.ts:60-70]()

---

## 6. Command Integration (`ShowCommand`, `ChangeCommand`, `SpecCommand`, `ValidateCommand`)

OpenSpec commands integrate interactive selectors when primary arguments are omitted in a TTY environment.

```mermaid
flowchart TD
    Start["ValidateCommand.execute()"] --> CheckItem{"Is itemName provided?"}
    CheckItem -- Yes --> Direct["Validate direct item"]
    CheckItem -- No --> CheckTTY{"Is isInteractive(options) true?"}
    
    CheckTTY -- Yes --> Interactive["Run runInteractiveSelector()"]
    CheckTTY -- No --> Hint["Print non-interactive hint & exit 1"]
```

- **Show Command**: `ShowCommand` and `ChangeCommand` check `isInteractive(options)` before prompting for missing change or spec IDs [src/commands/show.ts:36-55](), [src/commands/change.ts:97-118]().
- **Validate Command**: `ValidateCommand` invokes `runInteractiveSelector()` if no item name is provided and `isInteractive()` returns true [src/commands/validate.ts:143-175]().

Sources: [src/commands/show.ts:30-55](), [src/commands/change.ts:97-118](), [src/commands/validate.ts:143-175]()

---

## 7. Code Entity Mapping & Architecture Diagrams

This diagram associates natural language concepts and user interactions with precise code entities and functions in the codebase.

```mermaid
graph TD
    NLUser["User invokes command without argument"] --> Detection["Check if terminal is interactive"]
    Detection --> DetectionFunc["isInteractive(options)"]
    DetectionFunc --> ResolveNoInteract["resolveNoInteractive(options)"]
    
    ResolveNoInteract --> TTYCheck{"Is TTY and CI false?"}
    TTYCheck -->|Yes| PromptSelection["Render interactive prompt"]
    TTYCheck -->|No| NonInteractiveError["Print non-interactive hint / Exit 1"]

    PromptSelection --> Confirm["confirmPrompt()"]
    Confirm --> InquirerConfirm["@inquirer/prompts.confirm()"]
    Confirm --> FallbackRead["readYesNo() fallback"]

    PromptSelection --> MultiSelect["searchableMultiSelect()"]
    MultiSelect --> InquirerCore["@inquirer/core createPrompt()"]

    subgraph Code Entity Space
        DetectionFunc
        ResolveNoInteract
        ConfirmPrompt["confirmPrompt()"]
        FallbackRead["readYesNo()"]
        MultiSelect["createSearchableMultiSelect()"]
        CmdShow["ShowCommand.execute()"]
        CmdValidate["ValidateCommand.execute()"]
    end
```

Sources: [src/utils/interactive.ts:20-174](), [src/prompts/searchable-multi-select.ts:39-162](), [src/commands/show.ts:30-55](), [src/commands/validate.ts:143-175]()

---

# Page: Profile Sync and Drift Detection

# Profile Sync and Drift Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/init.ts](src/core/init.ts)
- [src/core/migration.ts](src/core/migration.ts)
- [src/core/profile-sync-drift.ts](src/core/profile-sync-drift.ts)
- [src/core/shared/index.ts](src/core/shared/index.ts)
- [src/core/shared/skill-content-equivalence.ts](src/core/shared/skill-content-equivalence.ts)
- [src/core/shared/tool-detection.ts](src/core/shared/tool-detection.ts)
- [src/core/update.ts](src/core/update.ts)
- [test/core/migration.test.ts](test/core/migration.test.ts)
- [test/core/profile-sync-drift.test.ts](test/core/profile-sync-drift.test.ts)
- [test/core/update-dry-run.test.ts](test/core/update-dry-run.test.ts)

</details>



## Purpose and Scope

This document explains the profile sync and drift detection system within OpenSpec. Its role is to detect mismatches between the global configuration (profile, delivery mode, workflows) and the actual installed workflow artifacts (skills and commands) in a project. Using this detection, the system can smartly determine whether the project requires updates, additions, or removals of workflow files to stay consistent with user preferences.

This page focuses on the detection mechanism, implementation overview, main functions/classes involved, and how this integrates with commands such as `openspec update` and configuration management [src/core/update.ts:1-6](), [src/core/profile-sync-drift.ts:1-175]().

Sources: [src/core/update.ts:1-6](), [src/core/profile-sync-drift.ts:1-175]()

---

## What is Drift?

**Drift** refers to any state where the installed workflow artifacts in a project no longer align with the current global profile and delivery settings. Examples of drift scenarios include:

- Profile workflows changed by the user but some workflow skill or command files are missing or extra.
- Delivery mode changed (e.g., from `both` to `skills`) but old command files remain.
- Legacy workflow files lingering from deprecated tool roots.
- Workflow files are outdated or do not match the expected version/template.

Detecting drift ensures that `openspec update` can repair the project by adding missing artifacts, removing obsolete files, or refreshing existing ones [src/core/update.ts:1-6]().

Sources: [src/core/update.ts:1-6]()

---

## Types of Drift Detected

| Drift Type | Description | Example |
|---|---|---|
| **Missing Required** | Workflow(s) selected in profile but corresponding skill/command files missing | `propose` workflow listed but no `openspec-propose/SKILL.md` or command file exists |
| **Extra Deselected** | Workflow(s) deselected in profile but still installed artifacts | `openspec-onboard/SKILL.md` exists but `onboard` removed from profile |
| **Wrong Delivery** | Artifacts present that do not match delivery mode | Command files exist but delivery is set to `skills` only; or skills exist with `commands` |
| **Legacy Conflict** | Equivalent generated artifacts exist in deprecated legacy tool directories | Legacy skill files in `.codex` conflict with current `.agents` generated artifacts |

Remaining drifts trigger project resync to preserve coherence and expected functionality.

Sources: [src/core/profile-sync-drift.ts:60-162](), [src/core/shared/index.ts:1-44]()

---

## Detection Mechanism

### Overview

The detection process starts with the **desired state** derived from global configuration: the `profile`, selected `workflows`, and `delivery` mode. It then checks the **actual state** by inspecting the file system for installed skill directories and command files for each configured AI tool [src/core/profile-sync-drift.ts:67-73]().

The detection logic is encapsulated in key functions that analyze per-tool artifacts [src/core/profile-sync-drift.ts:52-162]().

### Natural Language to Code Entity Space: Detection Flow

```mermaid
graph TB
    subgraph "Input Desired State"
        GlobalConfig["GlobalConfig<br/>(src/core/global-config.ts)"]
        Profile["profile: 'core' | 'custom'"]
        Delivery["delivery: 'both' | 'skills' | 'commands'"]
        Workflows["workflows: string[]"]
        GlobalConfig --> Profile
        GlobalConfig --> Delivery
        GlobalConfig --> Workflows
    end
    
    subgraph "Input Actual State"
        FileSystem["FileSystemUtils / fs checks"]
        SkillDirs["resolveToolSkillsDir(projectPath, tool)<br/>(src/core/shared/skill-paths.ts)"]
        CommandFiles["CommandAdapter.getFilePath(workflow)<br/>(src/core/command-generation/)"]
        FileSystem --> SkillDirs
        FileSystem --> CommandFiles
    end
    
    subgraph "Comparison Logic"
        CheckRequired["Check Required:<br/>hasToolProfileOrDeliveryDrift()"]
        CheckDelivery["Check Delivery Mode:<br/>delivery matching check"]
        CheckExtra["Check Extra Artifacts:<br/>deselected workflows"]
        CheckLegacy["Check Legacy Roots:<br/>isLegacyCodexSkillEquivalentToCurrent()"]
    end
    
    Profile --> CheckRequired
    Delivery --> CheckRequired
    Workflows --> CheckRequired
    SkillDirs --> CheckRequired
    CommandFiles --> CheckRequired
    
    Delivery --> CheckDelivery
    SkillDirs --> CheckDelivery
    CommandFiles --> CheckDelivery
    
    Workflows --> CheckExtra
    SkillDirs --> CheckExtra
    CommandFiles --> CheckExtra

    CheckLegacy --> SkillDirs
    
    CheckRequired --> DriftResult{Drift Detected?}
    CheckDelivery --> DriftResult
    CheckExtra --> DriftResult
    CheckLegacy --> DriftResult
    
    DriftResult -->|Yes| NeedsSync["Tool needs sync"]
    DriftResult -->|No| UpToDate["Tool up to date"]
```

Sources: [src/core/global-config.ts:1-12](), [src/core/profile-sync-drift.ts:67-162]()

---

### Drift Detection Algorithm Detail

- First, desired workflows are filtered to known workflow IDs using defined workflows in `ALL_WORKFLOWS` [src/core/profile-sync-drift.ts:42-47]().
- Next, legacy skill directories are checked for each desired workflow in legacy roots. If a legacy skill file exists but current skill is missing or files differ materially, drift is detected [src/core/profile-sync-drift.ts:84-112]().
- The function checks for the existence of skill files under `resolveToolSkillsDir` and managed command reconciliation rules [src/core/profile-sync-drift.ts:114-159]().
- It then checks for installed skill/command artifacts corresponding to workflows *not* in the current desired set [src/core/profile-sync-drift.ts:141-150]().

Sources: [src/core/profile-sync-drift.ts:42-162](), [src/core/profiles.ts:1-64]()

---

## Core Functions and Responsibilities

### Workflow-Artifact Mapping

The relationship between workflows and filesystem layout for skills is centralized in a shared map structure inside `src/core/profile-sync-drift.ts`:

```typescript
export const WORKFLOW_TO_SKILL_DIR: Record<WorkflowId, string> = {
  'explore': 'openspec-explore',
  'new': 'openspec-new-change',
  'continue': 'openspec-continue-change',
  'apply': 'openspec-apply-change',
  'update': 'openspec-update-change',
  'ff': 'openspec-ff-change',
  'sync': 'openspec-sync-specs',
  'archive': 'openspec-archive-change',
  'bulk-archive': 'openspec-bulk-archive-change',
  'verify': 'openspec-verify-change',
  'onboard': 'openspec-onboard',
  'propose': 'openspec-propose',
};
```

This mapping is used to locate skill directories under each tool's skill root [src/core/profile-sync-drift.ts:27-40]().

Sources: [src/core/profile-sync-drift.ts:27-40](), [src/core/config.ts:3-16]()

---

### Configuration Detection Functions

Before drift detection, the system identifies which tools are actively configured in the project via detection helpers [src/core/profile-sync-drift.ts:52-57]().

```mermaid
graph LR
    subgraph "Tool Detection Functions"
        getConfiguredTools["getConfiguredTools(projectPath, view)<br/>(src/core/shared/tool-detection.ts)"]
        getConfiguredToolsForProfileSync["getConfiguredToolsForProfileSync(projectPath, view)<br/>(src/core/profile-sync-drift.ts)"]
    end
    
    subgraph "Detection Logic"
        ScanSkills["Scan for skills:<br/>resolveToolSkillsDir() + SKILL.md"]
        ScanCommands["Scan for commands:<br/>CommandAdapter.getFilePath()"]
    end
    
    getConfiguredTools --> ScanSkills
    getConfiguredTools --> ScanCommands
    getConfiguredToolsForProfileSync --> Union["Union tools with skills or commands detected"]
    
    ScanSkills --> Union
    ScanCommands --> Union
    
    Union --> ToolList["Tool IDs: string[]"]
```

**Function Roles:**
- **`getConfiguredTools`**: Scans project directories and global skill targets to identify installed tools [src/core/shared/tool-detection.ts:89-110]().
- **`getConfiguredToolsForProfileSync`**: Gathers the active set of tools requiring profile reconciliation [src/core/profile-sync-drift.ts:52-57]().

Sources: [src/core/shared/tool-detection.ts:89-110](), [src/core/profile-sync-drift.ts:52-57]()

---

## Integration with `openspec update` Command

The `update` command relies heavily on drift detection to decide when to:
- Generate new workflow skill/command artifacts for missing workflows.
- Remove obsolete files if delivery mode changed.
- Refresh existing workflows to latest templates [src/core/update.ts:1-6]().

### Smart Update Decision Logic

Update execution proceeds through specific verification phases:
1. Detect configured tools using `getConfiguredTools` and profile sync checks [src/core/update.ts:54-58]().
2. For each tool, evaluate profile and delivery drift via `hasToolProfileOrDeliveryDrift()` [src/core/profile-sync-drift.ts:67-162]().
3. Regenerate or clean up artifacts based on delta analysis [src/core/update.ts:1-171]().

Sources: [src/core/update.ts:1-171](), [src/core/profile-sync-drift.ts:67-162]()

---

## Performance and Edge Cases

- Drift detection favors fast file existence checks over expensive file content reads for initial queries [src/core/profile-sync-drift.ts:135-138]().
- When content checks are required, the system normalizes UTF-8 BOM and CRLF line endings via `normalizeGeneratedFile` to avoid false positives on Windows clones [src/core/update.ts:125-127]().
- Legacy directories are evaluated carefully; migrations only remove legacy files matching current generated content while preserving user modifications [src/core/migration.ts:103-128]().

Sources: [src/core/update.ts:125-127](), [src/core/migration.ts:103-128]()

---

## Summary

The Profile Sync and Drift Detection subsystem maintains synchronization between global user configurations and project-level AI assistant artifacts. By mapping profiles and delivery modes to concrete file paths and executing differential checks, OpenSpec ensures consistency without manual file management [src/core/update.ts:1-6](), [src/core/profile-sync-drift.ts:67-162]().

---

### Natural Language Space to Code Entity Space: Architecture Mapping

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        GlobalConfigConcept["Global User Preferences"]
        DriftConcept["Artifact Mismatch / Drift"]
        SyncConcept["Smart Update / Reconciliation"]
    end
    
    subgraph "Code Entity Space"
        GlobalConfigEntity["getGlobalConfig()<br/>(src/core/global-config.ts)"]
        DriftEntity["hasToolProfileOrDeliveryDrift()<br/>(src/core/profile-sync-drift.ts)"]
        SyncEntity["UpdateCommand.execute()<br/>(src/core/update.ts)"]
    end
    
    GlobalConfigConcept --> GlobalConfigEntity
    DriftConcept --> DriftEntity
    SyncConcept --> SyncEntity
```

Sources: [src/core/global-config.ts:1-12](), [src/core/profile-sync-drift.ts:67-162](), [src/core/update.ts:1-171]()

---

## Sources

- [src/core/update.ts:1-171]()
- [src/core/profile-sync-drift.ts:1-175]()
- [src/core/global-config.ts:1-12]()
- [src/core/profiles.ts:1-64]()
- [src/core/migration.ts:103-128]()
- [src/core/shared/tool-detection.ts:89-110]()

---

# Page: Telemetry and Version Checking

# Telemetry and Version Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/reference/cli.md](docs-lab/reference/cli.md)
- [openspec/specs/cli-version/spec.md](openspec/specs/cli-version/spec.md)
- [src/cli/index.ts](src/cli/index.ts)
- [src/core/completions/command-registry.ts](src/core/completions/command-registry.ts)
- [src/core/version-check.ts](src/core/version-check.ts)
- [src/telemetry/config.ts](src/telemetry/config.ts)
- [src/telemetry/index.ts](src/telemetry/index.ts)
- [test/cli-e2e/basic.test.ts](test/cli-e2e/basic.test.ts)
- [test/core/version-check.test.ts](test/core/version-check.test.ts)
- [test/telemetry/config.test.ts](test/telemetry/config.test.ts)
- [test/telemetry/index.test.ts](test/telemetry/index.test.ts)

</details>



This page documents the telemetry subsystem and the version-check/update-notice mechanism within OpenSpec. It covers the implementation details, data flow, and key functions/classes for both systems. These features focus on privacy-respecting anonymous usage analytics, first-run user disclosures, opt-out mechanisms, and a read-only version command with an optional update check that respects user privacy and CI environments.

---

## Telemetry Subsystem

OpenSpec telemetry is designed with a **privacy-first approach**, aiming to collect only the minimal anonymous usage data needed to improve the product while respecting user preferences and environments where telemetry should be disabled `[src/telemetry/index.ts:4-10]()`.

### Design and Privacy Features

- **Minimal Data Collection**: Only the command name and OpenSpec version are tracked `[src/telemetry/index.ts:163-184]()`.
- **No Sensitive Data**: Arguments, file paths, or content are never transmitted `[src/telemetry/index.ts:4-10]()`.
- **Anonymous ID**: A randomly generated UUID uniquely identifies sessions/users, unrelated to any personal data `[src/telemetry/index.ts:10-10]()`, `[src/telemetry/index.ts:122-125]()`.
- **Opt-Out Mechanisms**: Users can opt out via environment variables (`OPENSPEC_TELEMETRY=0`, `DO_NOT_TRACK=1`) or by configuring `telemetry.enabled: false` in global config `[src/telemetry/index.ts:7-8]()`, `[src/telemetry/index.ts:78-103]()`.
- **Auto Disable in CI**: Telemetry is automatically disabled in Continuous Integration (CI) environments `[src/telemetry/index.ts:9]`, `[src/telemetry/index.ts:86-89]()`.
- **No Retries & Timeout**: Network requests are fire-and-forget, always time-bounded, never thrown or retried `[src/telemetry/index.ts:129-155]()`.
- **No SDK Dependency**: Instead of using the PostHog SDK, it sends JSON event batches directly over HTTPS to avoid adding heavy dependencies `[src/telemetry/index.ts:12-20]()`.

### Core Data Flow

1. **Telemetry Check**: The system synchronously checks if telemetry is enabled by consulting environment variables, telemetry config, CI detection, and global config `[src/telemetry/index.ts:78-103]()`.
2. **Anonymous ID Management**: On first use, a random UUID is generated and saved inside the telemetry config file in the global configuration directory `[src/telemetry/index.ts:109-126]()`.
3. **Event Tracking**: When the CLI executes commands, an event with the command name and version is sent asynchronously to PostHog via a `/batch/` endpoint `[src/telemetry/index.ts:132-155]`, `[src/telemetry/index.ts:179-184]()`.
4. **First-Run Notice**: A one-time user notice about telemetry is printed, tracked via the `noticeSeen` flag `[src/telemetry/index.ts:173-175]()`.

### Key Functions and Components

#### isTelemetryEnabled()

- Returns a boolean indicating whether telemetry is active for the current run `[src/telemetry/index.ts:78-103]()`.
- Checks in sequence:
  - `OPENSPEC_TELEMETRY` environment variable (disabled if set to anything but on-values) `[src/telemetry/index.ts:82-84]()`
  - `DO_NOT_TRACK` standard opt-out environment variable `[src/telemetry/index.ts:82-84]()`
  - CI environment detection `[src/telemetry/index.ts:86-89]()`
  - Global config `telemetry.enabled` flag `[src/telemetry/index.ts:91-94]()`
  - Disabled if global config is unreadable `[src/telemetry/index.ts:97-100]()`
- Synchronous for simplified usage across code `[src/telemetry/index.ts:75-76]()`.

#### getOrCreateAnonymousId()

- Lazily generates or retrieves an anonymous UUID for the user `[src/telemetry/index.ts:109-126]()`.
- Reads from telemetry config; if absent, generates new with `crypto.randomUUID()` and saves it `[src/telemetry/index.ts:116-125]()`.

#### trackCommand(commandName, version)

- Sends one capture event for a command execution, including:
  - event name: `"command_executed"` `[src/telemetry/index.ts:179]()`
  - properties: command name, version, CLI surface, and excludes IP `[src/telemetry/index.ts:179-184]()`
- Does nothing if telemetry is disabled or the user has not yet seen the telemetry notice `[src/telemetry/index.ts:164-175]()`.
- Fire-and-forget promise with bounded network timeout `[src/telemetry/index.ts:129-131]()`, `[src/telemetry/index.ts:146-151]()`.

#### maybeShowTelemetryNotice(options)

- Shows a standard first-run telemetry disclosure notice on stderr (not stdout, to avoid corrupting JSON output) `[src/cli/index.ts:109-114]()`, `[src/telemetry/index.ts:193-195]()`.
- Defers telemetry sending until after the notice acknowledgment `[src/telemetry/index.ts:173-175]()`.
- Updates telemetry config to record that the notice was shown `[src/telemetry/config.ts:191-196]()`.

#### shutdown()

- Flushes any pending telemetry requests before process exit, ensuring graceful shutdown and event sending completeness `[src/telemetry/index.ts:38-43]()`.

### Configuration and Persistence

- Telemetry config is stored inside the global config directory (XDG compliant) `[src/telemetry/config.ts:139-142]()`.
- Stored keys:
  - `anonymousId`: string UUID `[src/telemetry/config.ts:14-14]()`
  - `noticeSeen`: boolean, whether the user has seen the opt-in notice `[src/telemetry/config.ts:14-14]()`
- Legacy config paths are migrated automatically on read `[src/telemetry/config.ts:100-129]()`.
- Managed via async `getTelemetryConfig()` and `updateTelemetryConfig()` for reading and writing config `[src/telemetry/config.ts:183-196]()`.

---

### Telemetry Data Flow Diagram

Title: "Telemetry Data Flow from CLI to PostHog Endpoint"

```mermaid
flowchart TD
  subgraph "EnvVariables"
    A[""OPENSPEC_TELEMETRY / DO_NOT_TRACK / CI variables""]
  end
  subgraph "GlobalConfig"
    B[""Global Config: telemetry.enabled, unreadable check""]
    C[""Telemetry Config: anonymousId, noticeSeen""]
  end
  subgraph "TelemetrySystem" ["Telemetry Module (`src/telemetry/index.ts`)"]
    D[""isTelemetryEnabled() - Sync check""]
    E[""getOrCreateAnonymousId() - Async UUID persistence""]
    F[""maybeShowTelemetryNotice() - First run disclosure""]
    G[""trackCommand(commandName, version) - Sends event to PostHog""]
    H[""shutdown() - Flushes pending events""]
  end
  subgraph "Network"
    I[""PostHog /batch/ API (via plain fetch)""]
  end

  A --> D
  B --> D
  C --> E
  D -->|If enabled| E
  E --> G
  F -->|Ensures noticeSeen flag| G
  G --> I
  H --> G
```
Sources: `src/telemetry/index.ts:78-188`, `src/telemetry/config.ts:183-196`

---

### Telemetry Detailed Sequence

1. Upon CLI command execution, `trackCommand()` is called with the command name and CLI version `[src/telemetry/index.ts:163-163]()`.
2. `trackCommand()` uses `isTelemetryEnabled()` synchronously to decide if telemetry should be sent `[src/telemetry/index.ts:164-166]()`.
3. If telemetry is enabled but the disclosure notice has *not* been seen (`noticeSeen` is false), no telemetry is sent `[src/telemetry/index.ts:173-175]()`.
4. If allowed, `getOrCreateAnonymousId()` fetches or creates a unique UUID stored in global config `[src/telemetry/index.ts:177]()`.
5. Using the anonymous ID, a JSON "capture" event is constructed and sent via `fetch()` with a 1000 ms timeout `[src/telemetry/index.ts:132-151]()`.
6. Requests are tracked in an internal set to allow `shutdown()` to await in-flight sends `[src/telemetry/index.ts:43]()`, `[src/telemetry/index.ts:153-154]()`.
7. On CLI shutdown, `shutdown()` waits for these sends to complete or timeout `[src/telemetry/index.ts:38-43]()`.
8. Users see the telemetry notice only once, controlled by `maybeShowTelemetryNotice()` during CLI startup or commands `[src/telemetry/index.ts:193-195]()`.

---

### Opt-Out Logic Summary

| Condition | Telemetry Enabled? |
|---|---|
| `OPENSPEC_TELEMETRY` set to false/0/off etc. | No `[src/telemetry/index.ts:82-84]()` |
| `DO_NOT_TRACK` set to true/1/yes/on etc. | No `[src/telemetry/index.ts:82-84]()` |
| Running inside CI (detected by env vars) | No `[src/telemetry/index.ts:86-89]()` |
| Global config `telemetry.enabled === false` | No `[src/telemetry/index.ts:91-94]()` |
| Global config file unreadable | No `[src/telemetry/index.ts:97-100]()` |
| Otherwise | Yes `[src/telemetry/index.ts:102-102]()` |

Sources: `src/telemetry/index.ts:78-103`, `test/telemetry/index.test.ts:73-197`

---

### Telemetry File Structure

- Config Directory: platform-dependent (XDG, APPDATA, etc.) `[src/telemetry/config.ts:139-142]()`
- Config File: `config.json` inside global config directory `[src/telemetry/config.ts:139-142]()`
- Telemetry section shape:
  ```json
  {
    "telemetry": {
      "anonymousId": "uuid-string",
      "noticeSeen": true
    }
  }
  ```

---

## Version Checking and Update Notices

OpenSpec provides the `openspec version` command to report the installed version and installation context, with an optional update check against the configured package registry `[src/core/version-check.ts:15-182]()`.

### Design Goals

- **Read-Only Version Command**: `openspec version` is safe, does not require a project, and never modifies anything.
- **Structured JSON Output**: Supports a `--json` flag for machine-readable output (e.g., for editor integrations).
- **Opt-in Update Check**: Using `--check` triggers a network call to determine if a newer version is available `[src/core/version-check.ts:71-82]()`.
- **Privacy Respectful**: Update checks respect telemetry and privacy opt-outs, are disabled in CI, honor configured registries, and never fall back to unsafe registries `[src/core/version-check.ts:71-82]()`.
- **Install Context Reporting**: Reveals install path, package manager, and scope (global, project, source, temporary, or unknown).
- **Stable Schema**: JSON output uses a `schemaVersion` to allow future-proof clients.

### Version Command Capabilities

- **Show installed version with install info:**
  - Location on disk
  - Package manager detected (`npm`, `pnpm`, etc)
  - Scope (`global`, `project`, `temporary`, `source`, or `null` unknown)
- **Update Check (`--check`) status:**
  - `available`: a newer version is available
  - `current`: already the latest version
  - `disabled`: update check prevented (privacy, unstable config)
  - `offline`: network or registry errors
- Provides command line strings to upgrade when possible.
- Ensures no automatic upgrade or network on normal version.

### Key Functions and Components

#### compareVersions(a, b)

- SemVer compatible comparison function that `[src/core/version-check.ts:164-170]()`:
  - Normalizes versions (strips `v`, build metadata) `[src/core/version-check.ts:166]()`
  - Compares major, minor, patch numerically `[src/core/version-check.ts:168-170]()`
  - Compares prerelease tags with SemVer semantics `[src/core/version-check.ts:131-158]()`
- Returns `1` if `a > b`, `-1` if `a < b`, `0` if equal.

#### isCheckEnabled()

- Determines whether the update check should be performed `[src/core/version-check.ts:71-82]()`:
  - Disabled if `OPENSPEC_NO_UPDATE_CHECK` env var set `[src/core/version-check.ts:72]()`
  - Disabled if telemetry opted out or disabled telemetry globally `[src/core/version-check.ts:76-78]()`
  - Disabled in CI or test environment `[src/core/version-check.ts:73-75]()`
  - Disabled if global config unreadable `[src/core/version-check.ts:80]()`

#### registryUrl()

- Returns the URL of the configured npm registry's latest package metadata endpoint `[src/core/version-check.ts:104-109]()`.
- Rejects non-HTTPS registries with `null` for security `[src/core/version-check.ts:106]()`.

#### checkForCliUpdate()

- Queries remote registry for latest version updates `[src/core/version-check.ts:161-182]()`.
- Validates the returned version string against a safe regex `[src/core/version-check.ts:29]()`.
- Returns structured update information:
  - Status: `available`|`current`|`disabled`|`offline`
  - Latest version string or `null`
  - Upgrade command string or `null`
  - `canSelfUpgrade`: boolean indicating if safe upgrade paths exist

---

### Version Checking Data Flow Diagram

Title: "Version Check Data Flow during openspec version --check"

```mermaid
flowchart TD
  subgraph "CLI" ["`openspec version` Command"]
    A[""Parse flags `--json`, `--check`""]
    B[""Detect CLI version and install info""]
    C[""Decide to perform update check via isCheckEnabled()""]
    D[""Call fetchLatestVersion() asynchronously""]
    E[""Compare installed vs latest version""]
    F[""Generate structured output""]
    G[""Print output to terminal or JSON""]
  end
  subgraph "Registry"
    H[""Npm registry URL""]
  end
  subgraph "EnvAndConfig"
    I[""Environment variables: OPENSPEC_NO_UPDATE_CHECK, telemetry opt-out, CI""]
    J[""Global Config: telemetry.enabled""]
    K[""Configured npm registry URL""]
  end

  CLI --> A
  A --> B
  B --> C
  C -->|true| D
  C -->|false| F
  D --> H
  D --> E
  E --> F
  F --> G
  I --> C
  J --> C
  K --> H
```
Sources: `src/core/version-check.ts:35-182`, `test/core/version-check.test.ts:89-180`

---

## Code Entity Reference

### Telemetry Code Entities

| Code Entity | Purpose | File and Lines |
|---|---|---|
| `isTelemetryEnabled()` | Synchronously check if telemetry is enabled | `[src/telemetry/index.ts:78-103]()` |
| `getOrCreateAnonymousId()` | Lazily generate or read anonymous user UUID | `[src/telemetry/index.ts:109-126]()` |
| `trackCommand(commandName, version)` | Send telemetry event on command execution | `[src/telemetry/index.ts:163-188]()` |
| `maybeShowTelemetryNotice()` | Show first-run notice and delay telemetry until acknowledged | `[src/telemetry/index.ts:193-195]()` |
| `shutdown()` | Flush pending telemetry network events at process shutdown | `[src/telemetry/index.ts:38-43]()` |
| `getTelemetryConfig()`, `updateTelemetryConfig()` | Async global config telemetry read/write | `[src/telemetry/config.ts:183-196]()` |

### Version Checking Code Entities

| Code Entity | Purpose | File and Lines |
|---|---|---|
| `compareVersions(a, b)` | Compare two SemVer versions with pre-release handling | `[src/core/version-check.ts:164-170]()` |
| `isCheckEnabled()` | Determine if the update check should run | `[src/core/version-check.ts:71-82]()` |
| `registryUrl()` | Determine the secure registry URL to query | `[src/core/version-check.ts:104-109]()` |
| `checkForCliUpdate()` | Returns structured update check results (`available`, `current`, `disabled`, `offline`) | `[src/core/version-check.ts:161-182]()` |

---

## Summary Tables

### Telemetry Opt-Out Sources (Priority Order)

| Source | Effect |
|---|---|
| `OPENSPEC_TELEMETRY` env var | Disable if not on-value `[src/telemetry/index.ts:82-84]()` |
| `DO_NOT_TRACK` env var | Disable if any value except false / off `[src/telemetry/index.ts:82-84]()` |
| Environment variable `CI` | Disable telemetry during CI builds `[src/telemetry/index.ts:86-89]()` |
| Global config `telemetry.enabled` | Disable when `false` `[src/telemetry/index.ts:91-94]()` |
| Config file unreadable | Disable telemetry `[src/telemetry/index.ts:97-100]()` |

### Version Check Status Outcomes

| Status | Description |
|---|---|
| `available` | New version available `[src/core/version-check.ts:161-182]()` |
| `current` | Installed version is latest `[src/core/version-check.ts:161-182]()` |
| `disabled` | Update check is disabled (privacy or config) `[src/core/version-check.ts:71-82]()` |
| `offline` | Unable to reach registry or invalid response `[src/core/version-check.ts:161-182]()` |

---

## Summary

OpenSpec's telemetry and version checking subsystems are built with strong privacy considerations and practical reuse of configuration and environment signals `[src/telemetry/index.ts:4-10]()`, `[src/core/version-check.ts:35-45]()`. Telemetry uses minimal, anonymous data respecting opt-out signals and CI environments `[src/telemetry/index.ts:78-103]()`. Version checking adds a user-friendly, read-only command for inspecting version and update availability while integrating privacy and registry safety `[src/core/version-check.ts:71-109]()`.

---

## Sources

- `src/cli/index.ts:1-176`
- `src/telemetry/index.ts:1-243`
- `src/telemetry/config.ts:1-197`
- `src/core/version-check.ts:1-185`
- `test/telemetry/index.test.ts:1-209`
- `test/core/version-check.test.ts:1-179`
- `test/telemetry/config.test.ts:1-186`

---

# Page: Store and Workspace System

# Store and Workspace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/multi-repo/stores.md](docs-lab/multi-repo/stores.md)
- [src/core/id.ts](src/core/id.ts)
- [src/core/root-selection.ts](src/core/root-selection.ts)
- [src/core/store/git.ts](src/core/store/git.ts)
- [test/commands/declared-store-fallback.test.ts](test/commands/declared-store-fallback.test.ts)
- [test/core/root-selection.test.ts](test/core/root-selection.test.ts)
- [test/core/store/git-repo-name.test.ts](test/core/store/git-repo-name.test.ts)
- [test/init-store-docs-claims.test.ts](test/init-store-docs-claims.test.ts)

</details>



The **Store and Workspace System** provides a coordination layer for planning changes across multiple repositories or folders. This system enables standalone OpenSpec repositories (**Stores**) to house shared specs and changes, supports personal worksets for local user views, and facilitates cross-root references for layered planning contexts. It offers a consistent identity and discovery model while preserving local roots and enabling commands to operate transparently across diverse planning environments [docs-lab/multi-repo/stores.md:1-25](), [src/core/root-selection.ts:1-23]().

For details, refer to the child pages listed at the end of this document.

---

## Store and Root Model Overview

OpenSpec distinguishes between conventional project roots (`openspec/` folders inside code repositories) and standalone OpenSpec repositories called **Stores** [docs-lab/multi-repo/stores.md:5-26](). Stores contain their own identity metadata file (`.openspec-store/store.yaml`) and serve as centralized planning sources shared via Git [docs-lab/multi-repo/stores.md:10-24](). 

Depending on project configuration, setups can be `repo-local`, `store-only`, or `store-optional`, determining where specs, changes, and configurations reside [docs-lab/multi-repo/stores.md:128-182]().

### Diagram: Store Identity to Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        StoreConcept["Standalone Store Repository"]
        IdentityMeta["Store Identity Metadata"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StoreYaml[".openspec-store/store.yaml"]
        RegistryModule["readStoreRegistryState() [src/core/store/foundation.ts:28-35]()"]
        GitInit["isGitRepositoryAtRoot() [src/core/store/git.ts:71-78]()"]
    end

    StoreConcept --> StoreYaml
    IdentityMeta --> RegistryModule
    StoreYaml --> GitInit
```
*Sources: [docs-lab/multi-repo/stores.md:1-26](), [src/core/store/foundation.ts:28-35](), [src/core/store/git.ts:71-78]()*

For details on the store model, identities, and setup flows, see [Store Concepts and Setup](#9.1).

---

## Store Commands Overview

The `openspec store` command suite manages lifecycle operations for standalone Stores. Subcommands include `setup`, `register`, `unregister`, `remove`, `list`, and `doctor` [docs-lab/multi-repo/stores.md:60-120](). 

These commands interact with local Git repositories, verifying commit identities via `assertGitCommitIdentity()` [src/core/store/git.ts:105-131]() and probing repository states safely using bounded timeouts (`GIT_EXEC_OPTIONS`) [src/core/store/git.ts:18-23]().

### Diagram: Store Execution Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserSetup["User Setup Command"]
        GitCheck["Git Identity Probing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        InitGit["initGitRepository() [src/core/store/git.ts:80-99]()"]
        AssertIdent["assertGitCommitIdentity() [src/core/store/git.ts:105-131]()"]
        CommitFiles["commitStoreFiles() [src/core/store/git.ts:138-171]()"]
    end

    UserSetup --> InitGit
    GitCheck --> AssertIdent
    InitGit --> CommitFiles
```
*Sources: [src/core/store/git.ts:18-171](), [docs-lab/multi-repo/stores.md:60-120]()*

For detailed options, git probing mechanics, and state effects, see [Store Commands](#9.2).

---

## Cross-Root References

Cross-root references allow project roots to declare dependencies on external Stores inside `openspec/config.yaml` [test/commands/declared-store-fallback.test.ts:134-143](). Referenced Stores are indexed as read-only upstream context during instruction generation and agent sessions [test/commands/declared-store-fallback.test.ts:150-156]().

For specifics on reference syntax, budget limits, and warnings, see [Cross-Root References](#9.3).

*Sources: [test/commands/declared-store-fallback.test.ts:134-156]()*

---

## context and doctor Commands

The CLI provides inspection commands to verify workspace relationships and supply agent briefs:
- `openspec context`: Assembles the current working context, including the resolved root, referenced stores, and workspace layout. It can also generate multi-root VS Code `.code-workspace` files.
- `openspec doctor`: Performs a read-only health check evaluating metadata validity, Git tracking drift, and relationship integrity [src/core/root-selection.ts:16-23]().

For JSON schemas, agent usage patterns, and error diagnostics, see [context and doctor Commands](#9.4).

*Sources: [src/core/root-selection.ts:16-23]() *

---

## Personal Worksets

Personal worksets are local, user-configured groupings of stores and roots used to manage combined multi-root views without modifying repository source control files [docs-lab/multi-repo/stores.md:168-188](). They streamline IDE navigation across decoupled component repositories sharing a common plan, relying on helper functions like `folderStyleNameProblem()` to validate member labels [src/core/id.ts:40-57]().

For detailed opener styles, workspace generation parameters, and differences from legacy workspaces, see [Personal Worksets](#9.5).

*Sources: [docs-lab/multi-repo/stores.md:168-188](), [src/core/id.ts:40-57]() *

---

## Using `--store` Flag with Normal Commands

Normal commands (`new change`, `status`, `instructions`, `validate`, `archive`, etc.) resolve OpenSpec roots through a centralized module [src/core/root-selection.ts:1-23](). The resolver evaluates options in a strict precedence order:
1. Explicit `--store <id>` or `--store-path` flag.
2. Nearest ancestor directory containing `openspec/`.
3. Declared store pointer inside `openspec/config.yaml`.
4. Global `defaultStore` fallback [src/core/root-selection.ts:7-15]().

### Diagram: Root Resolution Precedence
```mermaid
graph LR
    Command["CLI Command Execution"] --> Resolver["resolveOpenSpecRoot() [src/core/root-selection.ts:57-61]()"]
    
    Resolver --> Flag["--store flag"]
    Resolver --> Nearest["Nearest Ancestor openspec/"]
    Resolver --> Declared["Project config store pointer"]
    Resolver --> Default["Global config defaultStore"]

    Flag --> Registry["readStoreRegistryState() [src/core/store/foundation.ts:32-35]()"]
    Declared --> Registry
    Default --> Registry
```
*Sources: [src/core/root-selection.ts:25-71](), [src/core/store/foundation.ts:32-35]() *

For comprehensive resolution precedence rules and JSON root banners, see [Using --store Flag with Normal Commands](#9.6).

---

## Child Pages

For in-depth technical details on each topic, consult the child pages:
- [Store Concepts and Setup](#9.1)
- [Store Commands](#9.2)
- [Cross-Root References](#9.3)
- [context and doctor Commands](#9.4)
- [Personal Worksets](#9.5)
- [Using --store Flag with Normal Commands](#9.6)

*Sources: [docs-lab/multi-repo/stores.md:1-188](), [src/core/root-selection.ts:1-212](), [src/core/store/git.ts:1-200]() *

---

# Page: Store Concepts and Setup

# Store Concepts and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/multi-repo/stores.md](docs-lab/multi-repo/stores.md)
- [src/commands/store.ts](src/commands/store.ts)
- [src/core/id.ts](src/core/id.ts)
- [src/core/root-selection.ts](src/core/root-selection.ts)
- [src/core/store/git.ts](src/core/store/git.ts)
- [src/core/store/operations.ts](src/core/store/operations.ts)
- [src/core/store/registry.ts](src/core/store/registry.ts)
- [test/commands/declared-store-fallback.test.ts](test/commands/declared-store-fallback.test.ts)
- [test/commands/store-remove-nested.test.ts](test/commands/store-remove-nested.test.ts)
- [test/commands/store-setup-no-init-git.test.ts](test/commands/store-setup-no-init-git.test.ts)
- [test/commands/store.test.ts](test/commands/store.test.ts)
- [test/core/root-selection.test.ts](test/core/root-selection.test.ts)
- [test/core/store/git-repo-name.test.ts](test/core/store/git-repo-name.test.ts)
- [test/init-store-docs-claims.test.ts](test/init-store-docs-claims.test.ts)

</details>



This page explains the store model in OpenSpec: what a standalone OpenSpec repository (store) is, the identity and configuration files that define it, and how stores differ from standard in-project OpenSpec roots. It also details the setup and registration flows, including relevant data flows and key internal functions.

Sources: [docs-lab/multi-repo/stores.md:1-35](), [src/core/store/operations.ts:1-170]()

---

## The Store Model

A **Store** in OpenSpec is a standalone repository or directory dedicated to holding specifications and changes independently from a source code project [docs-lab/multi-repo/stores.md:5-8](). Stores provide a neutral planning location for cross-repository collaboration, shared contracts, and large-scale initiatives [docs-lab/multi-repo/stores.md:10-22]().

### Identity and Filesystem

A directory qualifies as an OpenSpec store if it contains the `.openspec-store/` directory, which holds store-specific metadata, most importantly the `store.yaml` identity file [src/core/store/operations.ts:23-26]().

- **Store Identity File**: `.openspec-store/store.yaml` declares a unique `id` (kebab-case string) and version and optionally a canonical Git remote URL for sharing or cloning [src/core/store/foundation.ts:24-35]().
- **Store Config**: Inside the store root, the standard OpenSpec root directory `openspec/` lives with its `config.yaml` which describes the project's schemas, context, and rules [src/core/openspec-root.ts:12-13]().
- **Artifacts**: Stores contain the usual OpenSpec artifacts—`openspec/specs/` for specification documents and `openspec/changes/` for active changes, including an `archive/` subfolder [docs-lab/multi-repo/stores.md:11-15]().

### Stores vs In-Project Roots: Key Differences

| Feature             | In-Project Root            | Standalone Store                          |
| :------------------ | :------------------------- | :-------------------------------------- |
| **Location**        | Nested inside source repo (`/app/openspec/`) | Separate repo or directory (`/plans/` or similar) |
| **Identity**        | Implicit; local filesystem path | Explicit ID declared in `.openspec-store/store.yaml` |
| **Resolution Precedence** | Always preferred if nearby | Requires `--store` flag or local config pointer |
| **Git Handling**    | Part of project repo history | Dedicated Git repo (optional) for store |

Sources: [src/core/store/operations.ts:23-36](), [src/core/store/foundation.ts:24-37](), [test/core/root-selection.test.ts:127-140]()

---

## Store Setup and Registration

Managing stores involves explicit setup of the folder structure and registration of the store ID in the local machine-wide registry to enable resolution by name.

### Setup Flow (`openspec store setup`)

This command creates a new standalone store root, initializes its structure, optionally initializes Git, commits the initial state, and registers it on the local machine [src/core/store/operations.ts:133-146]().

#### Steps:

1. **Input Validation**  
   Validates the store ID syntax and resolves or creates the store root directory [src/core/store/foundation.ts:31-35]().
   
2. **OpenSpec Root Initialization**  
   Ensures the standard OpenSpec directory shape (`openspec/specs/`, `openspec/changes/`, `openspec/changes/archive/`, and `openspec/config.yaml`) is present in the store root [src/core/store/operations.ts:254-259]().
   
3. **Identity Write**  
   Writes or overwrites `.openspec-store/store.yaml` with the store ID, version, and optional remote URL [src/core/store/foundation.ts:31-37]().
   
4. **Git Initialization**  
   Optionally initializes a Git repository (`git init`), creates an initial commit with all store files, and configures remote URLs if provided [src/core/store/git.ts:80-99]().

5. **Store Registration**  
   Records a mapping from store ID to the absolute checked-out path in the local machine registry (`~/.local/share/openspec/registry.yaml`) for subsequent CLI resolution [src/core/store/registry.ts:128-148]().

**Tested Example:** Setup with no Git init, guaranteeing a clean root with valid structure and registry entry is verified by CLI tests [test/commands/store.test.ts:130-186]().

Sources: [src/core/store/operations.ts:133-165](), [test/commands/store.test.ts:130-186]()

---

### Register Flow (`openspec store register`)

If a store repository was cloned or checked out externally, the `register` command makes the OpenSpec CLI aware of it by adding the store to the local registry without modifying the store contents [src/core/store/operations.ts:142-155]().

#### Steps:

1. **Validation**  
   Verifies that the `.openspec-store/store.yaml` exists and is valid at the given path.
   
2. **Path Resolution**  
   Normalizes and resolves the provided path to an absolute canonical path.
   
3. **Registry Update**  
   Adds or updates the store entry in the global registry, preventing duplicate IDs or path conflicts.

Sources: [src/core/store/operations.ts:142-148](), [src/core/store/registry.ts:128-148]()

---

## Data Architecture and Resolution

OpenSpec bridges the natural language space of users referring to a Store ID to the internal code entity space and filesystem layout through a multi-layer resolution and validation system.

### Store Identity Resolution Flow

Diagram: Store Identity Resolution Architecture

```mermaid
graph TD
  CLI["runCLI(['list', '--store', 'team-context'])"]
  REG["readStoreRegistryState() -> registry.yaml"]
  ROOT["Store Root Directory"]
  STORE_ID["readStoreMetadataState() -> .openspec-store/store.yaml"]
  CONFIG["openspec/config.yaml"]
  ARTIFACTS["openspec/specs/, openspec/changes/"]

  CLI -->|"1. Lookup Store ID"| REG
  REG -->|"2. Find Absolute Path"| ROOT
  ROOT -->|"3. Read Identity"| STORE_ID
  STORE_ID -->|"4. Validate ID matches"| REG
  ROOT --> CONFIG
  ROOT --> ARTIFACTS
```

Sources: [src/core/root-selection.ts:147-212](), [src/core/store/registry.ts:150-166](), [test/core/root-selection.test.ts:127-140]()

---

### Implementation of Store Setup: Logical Steps to Components

Diagram: Store Setup Sequence and Code Entities

```mermaid
sequenceDiagram
    participant CLI as "openspec store setup <id>"
    participant OPS as "prepareStoreSetup() / setupPreparedStore()"
    participant FS as "FileSystemUtils"
    participant GIT as "initGitRepository() / commitStoreFiles()"
    participant REG as "commitStoreRegistration()"

    CLI->>OPS: prepareStoreSetup(id, path, options)
    OPS->>OPS: validateStoreId(id)
    OPS->>FS: ensureOpenSpecRoot(path)
    OPS->>OPS: writeStoreMetadataState(path, {id, remote})
    alt initGit = true
        OPS->>GIT: initGitRepository(path)
        OPS->>GIT: commitStoreFiles(path, id, artifacts)
    end
    OPS->>REG: commitStoreRegistration(id, backend)
    REG->>FS: update registry.yaml
    OPS-->>CLI: StoreMutationResult (status, created files, git info)
```

Sources: [src/core/store/operations.ts:133-161](), [src/core/store/registry.ts:67-150](), [src/core/store/git.ts:80-142]()

---

## Technical Specifications

### `.openspec-store/store.yaml`

The core identity file for a standalone store.

| Field    | Type    | Description                                   |
| :--------| :-------| :--------------------------------------------|
| `id`     | string  | Unique kebab-case store identifier           |
| `version`| number  | Metadata schema version (currently 1)        |
| `remote` | string? | Optional canonical Git remote URL for sharing|

This file resides at `.openspec-store/store.yaml` inside the store root [src/core/store/foundation.ts:24-37]().

Sources: [src/core/store/foundation.ts:24-37]()

---

### Store Root vs In-Project Root Directory

Stores are fully autonomous roots and differ from typical local roots inside code repositories in identity and usage semantics.

- **Store Root Layout**  
  ```
  /store-root/
  ├── .openspec-store/
  │   └── store.yaml        # Store identity and metadata
  └── openspec/
      ├── config.yaml      # Store configuration including schema, context
      ├── specs/           # Specification artifacts (contracts)
      └── changes/         # Change artifacts
          └── archive/     # Archived changes
  ```

- **In-Project Root Layout** (inside a code repo)  
  ```
  /project-root/
  └── openspec/
      ├── config.yaml      # Project config (may point to a store)
      ├── specs/
      └── changes/
          └── archive/
  ```

Only the standalone store root has `.openspec-store/store.yaml` which provides explicit identity and is registered in the global machine registry [src/core/store/operations.ts:23-26](), [test/core/root-selection.test.ts:127-140]().

Sources: [src/core/store/operations.ts:23-26](), [src/core/openspec-root.ts:12-21](), [test/core/root-selection.test.ts:127-140]()

---

### Root Resolution Precedence Summary

The OpenSpec CLI resolves which root to use for commands using the following order of precedence [src/core/root-selection.ts:4-23]():

1. `--store <id>`: Explicitly select a registered store root.
2. Nearest `openspec/` ancestor under current directory (local in-project root).
3. `store: <id>` declared in local `openspec/config.yaml` pointer.
4. Machine-level default store configured globally.

This precedence ensures that standalone stores win only when explicitly requested or configured, otherwise local repository roots take priority.

Sources: [src/core/root-selection.ts:4-23](), [test/core/root-selection.test.ts:127-140]()

---

## Summary

- An OpenSpec **Store** is a standalone directory housing specs and changes, identified and managed via `.openspec-store/store.yaml`.
- Stores differ from in-project roots by explicit ID, separate Git history, and resolution precedence.
- Setup flow creates the artifact root, initializes identity metadata, optionally runs Git, and registers the store locally.
- Register flow adds an existing store to the registry without modifying it.
- The global registry maps store IDs to paths enabling CLI commands to target stores explicitly via `--store`.
- The CLI resolves command roots by explicit flags, local roots, pointers, or global defaults.
- Store internal code involves `src/core/store/operations.ts` (setup, register), `src/core/store/registry.ts` (registration management), and Git helpers [src/core/store/operations.ts:1-1267](), [src/core/store/registry.ts:1-235](), [src/core/root-selection.ts:1-216]().

Sources: [src/core/store/operations.ts:1-1267](), [src/core/store/registry.ts:1-235](), [src/core/root-selection.ts:1-216]()

---

# Page: Store Commands

# Store Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/store.ts](src/commands/store.ts)
- [src/commands/workflow/index.ts](src/commands/workflow/index.ts)
- [src/core/store/operations.ts](src/core/store/operations.ts)
- [src/core/store/registry.ts](src/core/store/registry.ts)
- [test/cli-e2e/capstone-journeys.test.ts](test/cli-e2e/capstone-journeys.test.ts)
- [test/commands/legacy-groups-removed.test.ts](test/commands/legacy-groups-removed.test.ts)
- [test/commands/store-git.test.ts](test/commands/store-git.test.ts)
- [test/commands/store-remote.test.ts](test/commands/store-remote.test.ts)
- [test/commands/store-remove-nested.test.ts](test/commands/store-remove-nested.test.ts)
- [test/commands/store-root-selection.test.ts](test/commands/store-root-selection.test.ts)
- [test/commands/store-setup-no-init-git.test.ts](test/commands/store-setup-no-init-git.test.ts)
- [test/commands/store.test.ts](test/commands/store.test.ts)
- [test/commands/workset.test.ts](test/commands/workset.test.ts)
- [test/core/completion-tip.test.ts](test/core/completion-tip.test.ts)
- [test/core/openers.test.ts](test/core/openers.test.ts)

</details>



## Purpose and Scope

This page documents the store subcommands under `openspec store` — covering `setup`, `register`, `unregister`, `remove`, `list`, and `doctor`. It details their supported options, state effects on disk and registries, JSON output schemas, and internal Git repository probing mechanisms.

Stores act as standalone OpenSpec repositories that centralize planning across multiple project roots, managing remote and local synchronization through metadata configuration (`.openspec-store/store.yaml`) and a machine-wide registry (`stores.yaml`) [src/core/store/operations.ts:22-36]().

Sources: [src/core/store/operations.ts:22-36]()

---

## Overview of Store Operations and Architecture

Store commands control the lifecycle of standalone OpenSpec repositories. These repositories are identified by the presence of a `.openspec-store/` directory containing a `store.yaml` metadata file which declares the store's persistent identity [src/core/store/operations.ts:22-36]().

The following diagram bridges the high-level store concepts to their underlying code implementations across core modules and command handlers:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Setup["Setup Store"] --> Reg["Register Store"] --> Unreg["Unregister Store"] --> Rem["Remove Store"] --> Lst["List Stores"] --> Doc["Doctor Check"]
    end

    subgraph "Code Entity Space"
        Setup -->|"calls"| SetupOp["setupPreparedStore() src/core/store/operations.ts"]
        Reg -->|"calls"| RegOp["registerExistingStore() src/core/store/operations.ts"]
        Unreg -->|"calls"| UnregOp["unregisterStore() src/commands/store.ts"]
        Rem -->|"calls"| RemOp["removeStore() src/core/store/operations.ts"]
        Lst -->|"calls"| LstOp["listStores() src/core/store/operations.ts"]
        Doc -->|"calls"| DocOp["doctorStores() src/core/store/operations.ts"]
    end
```

Title: "Store Command Mapping to Code Entities"
Sources: [src/commands/store.ts:7-25](), [src/core/store/operations.ts:64-132]()

### Key Implementation Components

| Component | Responsibility | Relevant Files |
|-----------|----------------|----------------|
| **CLI Commands** | Commander.js registration and option parsing for `store` subcommands | [src/commands/store.ts:1-262]() |
| **Store Core API** | Setup, registration, unregistering, removal, and listing business logic | [src/core/store/operations.ts:1-244]() |
| **Store Registry** | Persistent machine-wide registry handling concurrency and conflict checks | [src/core/store/registry.ts:1-235]() |
| **Git Backend Operations** | Git initialization, initial commits, and state probing (`gitOriginUrl`, `isGitRepositoryAtRoot`) | [test/commands/store-git.test.ts:1-150]() |

Sources: [src/commands/store.ts:1-262](), [src/core/store/operations.ts:1-244](), [src/core/store/registry.ts:1-235](), [test/commands/store-git.test.ts:1-150]()

---

## Subcommand Reference and Options

### setup

Sets up a new standalone OpenSpec store at a specified path.

- **Syntax:** `openspec store setup <id> [--path <path>] [options]`
- **Arguments:**
  - `id` (required): Unique store identifier (kebab-case) [src/commands/store.ts:225-237]().
- **Options:**
  - `--path <path>`: Directory in which to create the store (defaults to `~/openspec/<id>` in interactive prompts or current working directory in CLI) [src/commands/store.ts:239-250]().
  - `--init-git` / `--no-init-git`: Initialize a Git repository and perform an initial commit [test/commands/store-git.test.ts:105-145]().
  - `--remote <url>`: Record a canonical clone URL in the store metadata (`store.yaml`) for teammate sharing [test/commands/store-remote.test.ts:89-105]().
  - `--json`: Output structured JSON information about the mutation result [src/commands/store.ts:130-145]().

#### Behavior & State Effects
- Creates standard OpenSpec directories (`openspec/`, `openspec/specs/`, `openspec/changes/`, `openspec/changes/archive/`) and configuration files (`openspec/config.yaml`) [test/commands/store.test.ts:130-187]().
- Writes `.openspec-store/store.yaml` via `writeStoreMetadataState()` containing store identity [test/commands/store.test.ts:171-174]().
- Initializes Git and commits files if enabled (`initGitRepository()`, `commitStoreFiles()`) [test/commands/store-git.test.ts:140-145]().
- Updates the machine-wide registry (`stores.yaml`) via `commitStoreRegistration()` [src/core/store/registry.ts:67-71]().

Sources: [src/commands/store.ts:28-33](), [src/core/store/operations.ts:134-164](), [test/commands/store.test.ts:130-187](), [test/commands/store-git.test.ts:105-145](), [test/commands/store-remote.test.ts:89-105]()

---

### register

Registers an existing store directory with the local machine registry.

- **Syntax:** `openspec store register <path> [options]`
- **Behavior & State Effects:**
  - Validates the existence of `.openspec-store/store.yaml` and parses the store ID [src/core/store/registry.ts:226-235]().
  - Invokes `assertNoRegisteredStoreConflict()` to prevent duplicate IDs or path collisions [src/core/store/registry.ts:90-126]().
  - Writes/updates the registry entry in `stores.yaml` [src/core/store/registry.ts:128-148]().
  - Supports `--json` output format [src/commands/store.ts:35-39]().

Sources: [src/commands/store.ts:35-39](), [src/core/store/registry.ts:23-148]()

---

### unregister

Unregisters a store by ID, removing it from the global registry without deleting files.

- **Syntax:** `openspec store unregister <id>`
- **Behavior & State Effects:**
  - Removes the entry from the machine registry (`withoutRegisteredStore()`) [src/core/store/registry.ts:205-224]().
  - Leaves all store files and directories intact on disk [src/core/store/operations.ts:91-103]().

Sources: [src/core/store/operations.ts:91-103](), [src/core/store/registry.ts:205-224]()

---

### remove

Removes a registered store completely.

- **Syntax:** `openspec store remove <id> [options]`
- **Options:**
  - `--yes`: Skip interactive confirmation prompt [src/commands/store.ts:41-44]().
  - `--json`: Output detailed JSON summary [src/commands/store.ts:46-48]().

#### Behavior & State Effects
- Unregisters the store and deletes its metadata directory (`.openspec-store/`) [src/core/store/operations.ts:91-103]().
- If recursive deletion runs, deletes the store root folder but refuses deletion if nested registered stores (e.g., git submodules) exist within the path [test/commands/store-remove-nested.test.ts:123-154]().
- Emits diagnostic error code `store_remove_contains_registered_store` upon conflict [test/commands/store-remove-nested.test.ts:143-152]().

Sources: [src/commands/store.ts:41-48](), [src/core/store/operations.ts:91-103](), [test/commands/store-remove-nested.test.ts:1-176]()

---

### list

Lists all registered stores on the current machine.

- **Syntax:** `openspec store list [--json]`
- **Output:**
  - Human-readable listing of known stores and paths [src/core/store/operations.ts:105-107]().
  - Structured JSON object containing a `stores` array of `StoreInfo` records [src/commands/store.ts:163-168]().

Sources: [src/core/store/operations.ts:105-107](), [src/commands/store.ts:163-168]()

---

### doctor

Runs relationship and health checks on registered stores or their references.

- **Syntax:** `openspec store doctor [--json]`
- **Checks Performed:**
  - Verifies filesystem path existence and OpenSpec root structural integrity via `inspectOpenSpecRoot()` [src/core/openspec-root.ts:17-21]().
  - Inspects metadata validity via `readOptionalStoreMetadataState()` [src/core/store/operations.ts:197-210]().
  - Probes Git repository status via `isGitRepositoryAtRoot()` and `gitOriginUrl()` [src/core/store/operations.ts:123-130]().

Sources: [src/core/store/operations.ts:109-132](), [src/core/openspec-root.ts:17-21]()

---

## Git Probing and Diagnostics Architecture

The doctor and setup commands interact closely with Git for verification and initialization. The following diagram illustrates how diagnostic probing maps to underlying validation functions:

```mermaid
graph TD
    subgraph "Diagnostic Execution"
        DocCmd["doctorStores() src/core/store/operations.ts"] --> Inspect["inspectOpenSpecRoot() src/core/openspec-root.ts"]
        DocCmd --> GitProbe["isGitRepositoryAtRoot() src/core/store/git.ts"]
        GitProbe --> Origin["gitOriginUrl() src/core/store/git.ts"]
        GitProbe --> Commits["gitHasCommits() src/core/store/git.ts"]
        GitProbe --> Changes["gitHasUncommittedChanges() src/core/store/git.ts"]
    end

    subgraph "Result State"
        Inspect --> RootStatus["OpenSpecRootInspection"]
        Origin --> StoreInsp["StoreInspection.git"]
    end
```

Title: "Git Probing and Health Diagnostics Data Flow"
Sources: [src/core/store/operations.ts:109-132](), [src/core/openspec-root.ts:17-21](), [src/core/store/git.ts:39-49]()

---

## JSON Output Schemas and Summary

| Command | Key JSON Payload Fields | Notes |
|---------|-------------------------|-------|
| `store setup` | `store`, `registry`, `git`, `created_files`, `status` | Comprehensive mutation report [src/commands/store.ts:60-74]() |
| `store register` | `store`, `registry`, `git`, `created_files`, `status` | Registers existing store path [src/commands/store.ts:60-74]() |
| `store unregister` | `store`, `registry`, `status` | Omits file deletion [src/commands/store.ts:76-88]() |
| `store remove` | `store`, `registry`, `files`, `status` | Reports deleted path or nested conflict [src/commands/store.ts:76-88]() |
| `store list` | `stores[]`, `status` | Array of registered store entries [src/commands/store.ts:90-93]() |
| `store doctor` | `stores[]`, `status` | Detailed Git, metadata, and root health [src/commands/store.ts:112-115]() |

Sources: [src/commands/store.ts:60-115](), [src/core/store/operations.ts:70-132]()

---

# Page: Cross-Root References

# Cross-Root References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/multi-repo/stores.md](docs-lab/multi-repo/stores.md)
- [src/core/id.ts](src/core/id.ts)
- [src/core/references.ts](src/core/references.ts)
- [src/core/root-selection.ts](src/core/root-selection.ts)
- [src/core/store/git.ts](src/core/store/git.ts)
- [test/commands/declared-store-fallback.test.ts](test/commands/declared-store-fallback.test.ts)
- [test/core/root-selection.test.ts](test/core/root-selection.test.ts)
- [test/core/store/git-repo-name.test.ts](test/core/store/git-repo-name.test.ts)
- [test/init-store-docs-claims.test.ts](test/init-store-docs-claims.test.ts)

</details>



This page documents OpenSpec's cross-root references system (`src/core/references.ts`) and declared-store fallback mechanism (`src/core/root-selection.ts`). The cross-root references system enables projects to declare dependencies on external standalone OpenSpec repositories (*stores*), indexing their specifications for prompt enrichment without inlining full content or coupling repositories structurally.

## Reference Declaration and Declared-Store Fallback

OpenSpec projects declare external store dependencies in their project-level configuration file (`openspec/config.yaml`) under the `references` field [src/core/references.ts:4-5](). When commands execute in a pointer repository—a directory containing an `openspec/config.yaml` with a `store: <id>` pointer but no local `openspec/specs/` or `openspec/changes/`—OpenSpec resolves the root using the `declared` source strategy [test/commands/declared-store-fallback.test.ts:34-40]().

The root resolution hierarchy managed by `resolveOpenSpecRoot()` handles these contexts:
- **`store`**: Explicitly selected store via `--store <id>` [src/core/root-selection.ts:47-52]()
- **`nearest`**: Nearest ancestor containing an `openspec/` directory [src/core/root-selection.ts:48-49]()
- **`declared`**: Directory containing `openspec/config.yaml` with a valid `store: <id>` pointer [test/commands/declared-store-fallback.test.ts:60-65]()
- **`global_default`**: Fallback to global default store setting [src/core/root-selection.ts:10-11]()

Sources: [src/core/references.ts:4-5](), [src/core/root-selection.ts:45-55](), [test/commands/declared-store-fallback.test.ts:34-86]()

## Reference Indexing

To bridge human-authored markdown specifications with runtime AI prompts, the indexing subsystem discovers specs in referenced stores, parses section headings safely, and builds structured index entries.

Title: "Natural Language Spec to ReferenceIndexEntry Code Entities"
```mermaid
graph TD
    NL["MarkdownFile: spec.md (NaturalLanguageSpace)"] -->|parsed by| Func1["extractFirstPurposeLine()"]
    Func1 -->|uses| Func2["parseHeadingTitle()"]
    Func2 -->|uses| Func3["stripClosingSequence()"]
    Func3 -->|extracted summary| Func4["collectSpecEntries()"]
    Func4 -->|returns array of| Entity1["ReferenceSpecEntry { id, summary }"]
    
    Reg["StoreRegistryState"] -->|readStoreRegistryState()| Func5["getStoreRootForBackend()"]
    Func5 -->|referencedRoot path| Func4
    
    Entity1 -->|aggregated into| Entity2["ReferenceIndexEntry { store_id, specs, fetch, status }"]

    classDef codeSpace fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class Func1,Func2,Func3,Func4,Func5,Entity1,Entity2 codeSpace;
```

The indexing implementation in `src/core/references.ts` utilizes several key functions:
- `collectSpecEntries(referencedRoot)`: Discovers spec IDs via `getSpecIds()` and iterates through each spec directory [src/core/references.ts:170-188]().
- `extractFirstPurposeLine(markdown)`: Fence-aware markdown parser that ignores code blocks and extracts the first non-empty text line under a `## Purpose` heading, handling CommonMark trailing hashes [src/core/references.ts:134-168]().
- `parseHeadingTitle(line)` and `stripClosingSequence()`: Safely parse ATX headings without backtracking vulnerabilities [src/core/references.ts:86-125]().

Sources: [src/core/references.ts:86-188]()

## Instruction Enrichment Pipeline

When instructions or prompts are generated for AI assistants, referenced store indices are rendered and validated against strict context size limits.

Title: "Instruction Pipeline Integration with Referenced Stores"
```mermaid
graph LR
    Config["config.yaml (references:)"] -->|parsed| RefList["ReferenceIndexEntry[]"]
    RefList -->|checked by| Budget["MAX_RENDERED_INDEX_SIZE"]
    Budget -->|validates byte size| Renderer["renderReferencedStoresBlock()"]
    
    subgraph CodeSpace["Code Entity Rendering Pipeline"]
        Renderer -->|formats recipe via| Recipe["fetchRecipe(storeId)"]
        Recipe -->|produces command string| Output["openspec show <spec-id> --store <store-id>"]
    end
    
    Output -->|injected into| Template["generateInstructions() / AI Prompt"]

    classDef codeSpace fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class Budget,Renderer,Recipe,Template codeSpace;
```

The instruction pipeline enforces safety and usability constraints:
- `MAX_RENDERED_INDEX_SIZE` (tied to `MAX_CONTEXT_SIZE`) limits the UTF-8 byte size of the rendered XML/text block to prevent bloating AI context windows [src/core/references.ts:41-46]().
- `fetchRecipe(storeId)` produces standardized retrieval instructions (`openspec show <spec-id> --type spec --store <store-id>`) so agents can fetch full spec content on-demand [src/core/references.ts:190-192]().

Sources: [src/core/references.ts:41-46](), [src/core/references.ts:190-192]()

## Reference Health, Diagnostics, and Shell-Safe Fixes

The references subsystem maintains resilient error handling and secure remediation guidance when referenced stores are missing or misconfigured:

1. **Diagnostics (`StoreDiagnostic`):** Missing stores or unreadable reference roots do not cause CLI crashes; instead, they produce `warning` severity diagnostics via `warning()` [src/core/references.ts:48-50]().
2. **Remote Safety Validation (`isShellSafeRemote()`):** Remote URLs declared in configuration are validated to ensure they contain no spaces, quotes, metacharacters, or leading hyphens, preventing command injection when execution environments run suggested fixes [src/core/references.ts:59-61]().
3. **Actionable Fixes (`registerFix()`):** When a shell-safe remote is present, `registerFix()` generates a verbatim-pasteable `git clone` and `openspec store register` snippet tailored to the host platform (using single quotes on POSIX and double quotes on Windows) [src/core/references.ts:63-77]().

Sources: [src/core/references.ts:15-20](), [src/core/references.ts:48-77]()

---

# Page: context and doctor Commands

# context and doctor Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/stores-beta/user-guide.md](docs/stores-beta/user-guide.md)
- [src/commands/doctor.ts](src/commands/doctor.ts)
- [src/core/relationship-health.ts](src/core/relationship-health.ts)
- [test/commands/context.test.ts](test/commands/context.test.ts)
- [test/commands/doctor.test.ts](test/commands/doctor.test.ts)
- [test/core/relationship-health.test.ts](test/core/relationship-health.test.ts)

</details>



The purpose of this page is to document the implementation, data flow, JSON output shapes, and AI agent usage patterns for the `openspec context` and `openspec doctor` commands. These commands provide core introspection and relationship health-checking mechanisms for OpenSpec stores, cross-root references, and workspaces.

Sources: [test/commands/context.test.ts:1-166](), [src/commands/doctor.ts:1-192]()

---

## 1. openspec context

The `openspec context` command aggregates the current working set of OpenSpec roots and referenced stores into a structured summary for both human users and AI coding assistants [test/commands/context.test.ts:55-124](). It inspects project configuration (`openspec/config.yaml`), resolves referenced stores from the machine registry, and compiles diagnostics or missing reference warnings. It can also emit a VS Code workspace file via `--code-workspace <path>` [test/commands/context.test.ts:147-166]().

### Implementation and Data Flow

1. **Root Resolution**: The command resolves the active OpenSpec root via `resolveRootForCommand()` [src/core/root-selection.ts:4-14](). Resolution follows a strict precedence: explicit `--store <id>` flag, nearest ancestor with an `openspec/` folder, project configuration `store:` pointer, global default store (`defaultStore`), or an implicit fallback root.
2. **Configuration Reading**: The command loads `openspec/config.yaml` using `readProjectConfig()` to read declared `references` [test/core/relationship-health.test.ts:1-25]().
3. **Registry Cross-Check**: Declared references are verified against the global store registry to locate paths or flag unresolved remotes [test/commands/context.test.ts:68-86]().
4. **Output Generation**: Depending on flags (`--json`, `--code-workspace`), it outputs JSON matching the `WorkingSet` schema, a human-readable summary, or a `.code-workspace` JSON file containing folder arrays for the root and available members [test/commands/context.test.ts:55-166]().

### JSON Shape: WorkingSet Structure

When invoked with `--json`, the command emits a JSON object conforming to this structure:

```ts
interface WorkingSet {
  root: {
    path: string;       // Absolute path to the resolved OpenSpec root
    source: string;     // Resolution source: "store" | "declared" | "nearest" | "global_default"
    store_id?: string;  // Registered store identifier if applicable
    role: string;       // Role description, e.g., "openspec_root"
  };
  members: Array<{
    role: string;       // "referenced_store"
    id: string;         // Referenced store identifier
    path?: string;      // Resolved local path if available
    fetch?: string;     // CLI command hint to fetch specs by ID
    status?: Array<{    // Diagnostics if unresolved (e.g., reference_unresolved)
      code: string;
      message?: string;
      fix?: string;
    }>;
  }>;
  status: Array<{
    code: string;
    message?: string;
    fix?: string;
  }>;
}
```

### Diagram: Context Resolution and Code Entity Mapping

```mermaid
graph TD
    UserQuery[""NaturalLanguageQuery""] --> CLIEntry[""openspec context CLI""]
    CLIEntry --> resolveRootForCommand[""resolveRootForCommand()"" ]
    resolveRootForCommand --> readProjectConfig[""readProjectConfig()"" ]
    readProjectConfig --> gatherRelationshipData[""gatherRelationshipData()"" ]
    gatherRelationshipData --> StoreRegistryLookup[""StoreRegistry.lookup()"" ]
    StoreRegistryLookup --> WorkingSetJson[""WorkingSet JSON / .code-workspace"" ]
```

Sources: [test/commands/context.test.ts:55-166](), [src/core/root-selection.ts:4-14]()

---

## 2. openspec doctor

The `openspec doctor` command performs a read-only evaluation of relationship health across the active root, store metadata, git tracking state, and referenced stores [src/commands/doctor.ts:1-108](). It never mutates files, clones repos, or runs sync operations; instead, it reports health diagnostics and actionable fix instructions [src/commands/doctor.ts:1-5]().

### Implementation and Data Flow

1. **Root Resolution**: Invokes `resolveRootForCommand()` to locate the active root context [src/commands/doctor.ts:189-192]().
2. **Data Gathering**: Calls `gatherRelationshipData()` to inspect root directory integrity via `inspectOpenSpecRoot()`, project configuration, and store registry status [src/commands/doctor.ts:32-38]().
3. **Store & Git Probing**: For store-backed roots, it reads optional metadata state via `readOptionalStoreMetadataState()` and executes read-only git probes (`isGitRepositoryAtRoot()`, `gitOriginUrl()`, `gitTrackingDrift()`) constrained by `GIT_EXEC_OPTIONS` [src/commands/doctor.ts:55-70](), [src/core/store/git.ts:18-23](), [src/core/store/git.ts:193-199]().
4. **Relationship Composition**: Passes collected facts into the pure composition function `inspectRelationships()` in `src/core/relationship-health.ts` [src/core/relationship-health.ts:61-165]().
5. **Output Delivery**: Renders human-readable status diagnostics or outputs JSON conforming to `RelationshipHealth` [test/commands/doctor.test.ts:76-98]().

### RelationshipHealth JSON Structure

```ts
interface RelationshipHealth {
  root: {
    path: string;
    source: 'store' | 'declared' | 'nearest' | 'global_default' | 'implicit';
    store_id?: string;
    healthy: boolean;
    status: StoreDiagnostic[];
  };
  store: {
    id: string;
    metadata: { present: boolean; valid: boolean; remote?: string };
    origin_url?: string;
    drift?: { ahead: number; behind: number };
    status: StoreDiagnostic[];
  } | null;
  references: ReferenceIndexEntry[];
  status: StoreDiagnostic[];
}
```

### Health Checks and Diagnostic Codes

- **`root_pointer_ignored`**: Triggered when a directory with a valid `openspec/` structure also declares an extraneous `store:` pointer in its config [src/core/relationship-health.ts:74-82]().
- **`root_pointer_invalid`**: Triggered when a `store:` pointer value is malformed or unparseable [src/core/relationship-health.ts:84-92]().
- **`store_remote_divergence`**: Info diagnostic when the remote URL in `.openspec-store/store.yaml` differs from the checkout's git origin URL [src/core/relationship-health.ts:108-121]().
- **`store_checkout_drift`**: Info diagnostic when the local store checkout trails its upstream tracking branch [src/core/relationship-health.ts:127-140]().
- **`reference_unresolved`**: Warning diagnostic when a declared reference fails to resolve against the local store registry, providing a pasteable `git clone` fix string [test/commands/context.test.ts:80-84]().

### Diagram: Doctor Relationship Inspection Flow

```mermaid
sequenceDiagram
    participant User as ""NaturalLanguageCommand""
    participant CLI as ""doctorCommand()""
    participant Resolver as ""resolveRootForCommand()""
    participant Gatherer as ""gatherRelationshipData()""
    participant GitProber as ""gitTrackingDrift() / gitOriginUrl()""
    participant Inspector as ""inspectRelationships()""

    User->>CLI: "Invoke openspec doctor"
    CLI->>Resolver: "resolveRootForCommand()"
    Resolver-->>CLI: "ResolvedOpenSpecRoot"
    CLI->>Gatherer: "gatherRelationshipData()"
    Gatherer-->>CLI: "RelationshipData snapshot"
    CLI->>GitProber: "gitTrackingDrift() / gitOriginUrl()"
    GitProber-->>CLI: "Git facts and drift counts"
    CLI->>Inspector: "inspectRelationships(input)"
    Inspector-->>CLI: "RelationshipHealth object"
    CLI-->>User: "Print JSON or human diagnostic summary"
```

Sources: [src/commands/doctor.ts:29-192](), [src/core/relationship-health.ts:61-165](), [src/core/store/git.ts:71-199]()

---

## 3. Agent Usage Patterns

AI coding agents utilize `context` and `doctor` commands to verify environmental readiness and gather structural metadata prior to executing operations [test/commands/context.test.ts:54-86](), [test/commands/doctor.test.ts:145-167]().

### Briefing via openspec context --json

Agents invoke `openspec context --json` to discover the active planning root and all available referenced stores [test/commands/context.test.ts:54-86](). The returned JSON provides explicit file paths and `fetch` commands, allowing agents to query specifications across multiple distributed repositories without guessing paths.

### Automated Validation via openspec doctor --json

Before executing multi-repo specification changes or task implementations, agents call `openspec doctor --json` to evaluate dependency health [test/commands/doctor.test.ts:76-98](). If diagnostics such as `reference_unresolved` or `store_remote_divergence` are returned, the diagnostic payload provides precise `fix` strings (e.g., `git clone` instructions) that the agent can execute or present to the user [test/commands/context.test.ts:80-84]().

### Diagram: Agent Interaction Workflow

```mermaid
graph TD
    Agent[""AIAgentRunner""] --> ContextCmd[""openspec context --json"" ]
    ContextCmd --> WorkingSet[""WorkingSet JSON Payload"" ]
    WorkingSet --> Agent
    Agent --> DoctorCmd[""openspec doctor --json"" ]
    DoctorCmd --> HealthRep[""RelationshipHealth JSON"" ]
    HealthRep --> CheckHealth{"isHealthy?"}
    CheckHealth -->|Yes| Proceed[""ProceedWithTaskExecution"" ]
    CheckHealth -->|No| Fix[""ExecuteDiagnosticFixInstruction"" ]
```

Sources: [test/commands/context.test.ts:54-86](), [test/commands/doctor.test.ts:76-98](), [src/core/relationship-health.ts:61-165]()

---

# Page: Personal Worksets

# Personal Worksets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openspec/explorations/explore-workflow-ux.md](openspec/explorations/explore-workflow-ux.md)
- [openspec/explorations/workspace-architecture.md](openspec/explorations/workspace-architecture.md)
- [openspec/explorations/workspace-roadmap.md](openspec/explorations/workspace-roadmap.md)
- [openspec/explorations/workspace-user-journeys.md](openspec/explorations/workspace-user-journeys.md)
- [openspec/explorations/workspace-ux-simplification.md](openspec/explorations/workspace-ux-simplification.md)
- [src/commands/workflow/index.ts](src/commands/workflow/index.ts)
- [test/cli-e2e/capstone-journeys.test.ts](test/cli-e2e/capstone-journeys.test.ts)
- [test/commands/legacy-groups-removed.test.ts](test/commands/legacy-groups-removed.test.ts)
- [test/commands/store-git.test.ts](test/commands/store-git.test.ts)
- [test/commands/store-remote.test.ts](test/commands/store-remote.test.ts)
- [test/commands/store-root-selection.test.ts](test/commands/store-root-selection.test.ts)
- [test/commands/workset.test.ts](test/commands/workset.test.ts)
- [test/core/completion-tip.test.ts](test/core/completion-tip.test.ts)
- [test/core/openers.test.ts](test/core/openers.test.ts)

</details>



## Purpose and Scope
This document specifies the technical architecture and command interfaces for **Personal Worksets** in OpenSpec. Personal worksets provide a machine-local coordination environment aggregating multiple OpenSpec roots (projects or registered stores) into unified workflows. This wiki covers the workset command group, registry storage mechanics, opener styles, `.code-workspace` generation logic, and architectural transitions from legacy workspace models [test/commands/workset.test.ts:7-16](), [openspec/explorations/workspace-ux-simplification.md:5-8]().

Sources: `test/commands/workset.test.ts:7-16](), `openspec/explorations/workspace-ux-simplification.md:5-8`

---

## Core Concepts and Architecture

A **workset** bundles multiple independent OpenSpec roots into a single working context. Implemented via the workset command group, worksets isolate machine-local absolute paths from version-controlled assets, avoiding path leakage across developer environments [test/commands/workset.test.ts:21-65]().

### Architectural Comparison
| Dimension | Legacy Initiatives | Personal Worksets |
|---|---|---|
| **Storage Layer** | Committed inside a shared "Context Store" repository | Local user config/data directories via `src/core/worksets.ts` [test/commands/workset.test.ts:7-11]() |
| **Path Representation** | Relative store paths | Absolute or canonical filesystem paths [test/commands/workset.test.ts:134-164]() |
| **Persistence Scope** | Git-backed, shared team-wide | Machine-local, optional sharing via export |

Sources: `test/commands/workset.test.ts:7-164]()

---

## The Workset Command Group

The CLI exposes workset capabilities through `src/commands/workset.ts` [test/commands/workset.test.ts:12-15]() and `src/core/worksets.ts` [test/commands/workset.test.ts:7-11]().

### Subcommands
- `workset create <name>`: Validates members, checks uniqueness, and saves the workset to global configuration storage [test/commands/workset.test.ts:134-164]().
- `workset open <name> [--tool]`: Resolves member paths and executes the designated tool opener via `launchOpenerCommand()` [test/commands/workset.test.ts:9-15]().
- `workset list`: Outputs registered worksets and their corresponding members [test/commands/workset.test.ts:134-164]().
- `workset remove <name>`: Deletes the workset entry from the local registry without modifying member files [test/commands/workset.test.ts:166-177]().

### Diagram: Natural Language to Code Entities (Workset Creation)
```mermaid
graph "WorksetCreationFlow"
    CLI_INPUT[""User Input: openspec workset create ci""] --> CMD_HANDLER[""src/commands/workset.ts""]
    CMD_HANDLER --> REG_CHECK[""src/core/worksets.ts:getWorksetsFilePath()""]
    REG_CHECK --> VALIDATE[""validateMemberPaths()""]
    VALIDATE --> PERSIST[""writeRegistryState()""]
```
Sources: `test/commands/workset.test.ts:7-164](), `src/commands/workset.ts:12-15`

---

## Opener Styles and Configuration

Openers are categorized by their **style**, dictating whether they consume a `.code-workspace` file or direct command-line arguments [test/core/openers.test.ts:6-25]().

### Built-in Openers (`src/core/openers.ts`)
- `code`: Style `workspace-file`, invokes VS Code [test/core/openers.test.ts:19-25]().
- `cursor`: Style `workspace-file`, invokes Cursor [test/core/openers.test.ts:19-25]().
- `claude`: Style `style: attach-dirs`, passes `--add-dir` flags [test/core/openers.test.ts:19-33]().
- `codex`: Style `style: attach-dirs`, passes sandbox flags [test/core/openers.test.ts:19-33]().

### Diagram: Natural Language to Code Entities (Opener Resolution)
```mermaid
graph "OpenerResolutionFlow"
    USER_OPEN[""User Input: openspec workset open platform --tool code""] --> EXEC_LAUNCH[""launchOpenerCommand() in src/commands/workset.ts""]
    EXEC_LAUNCH --> TABLE_MERGE[""mergeOpenerTable() in src/core/openers.ts""]
    TABLE_MERGE --> FIND_OPENER[""findOpener() -> OpenerConfig""]
    FIND_OPENER --> AVAIL_CHECK[""isOpenerCommandAvailable()""]
    AVAIL_CHECK --> SPAWN_PROCESS[""spawnChildProcess()""]
```
Sources: `test/core/openers.test.ts:6-33](), `src/commands/workset.test.ts:12-15`

---

## .code-workspace File Generation

For `workspace-file` openers, OpenSpec programmatically generates a VS Code compatible workspace configuration [test/core/openers.test.ts:19-25]().

- **Storage Location**: `getWorksetCodeWorkspacePath()` returns the absolute path under the global data directory (e.g., `~/.local/share/openspec/worksets/<name>.code-workspace`) [test/commands/workset.test.ts:7-11]().
- **Folder Mapping**: Each workset member is mapped into the `folders` JSON array of the workspace schema.

Sources: `test/commands/workset.test.ts:7-11](), `test/core/openers.test.ts:19-25`

---

## Differences from Legacy Workspaces

Personal worksets supersede the deprecated context-store initiatives model [test/commands/legacy-groups-removed.test.ts:13-170](). 

- **Isolation**: Stored in machine-local data paths instead of committed repository structures.
- **Path Resolution**: Employs absolute paths resolved dynamically via `src/core/root-selection.ts` rather than brittle relative paths inside shared stores.
- **Lifecycle Independence**: Deleting or modifying a workset has zero side effects on the underlying repositories.

Sources: `test/commands/legacy-groups-removed.test.ts:13-170](), `openspec/explorations/workspace-ux-simplification.md:45-90`

---

# Sources
- `test/commands/workset.test.ts:7-16`
- `test/commands/workset.test.ts:21-65`
- `test/commands/workset.test.ts:134-177`
- `test/core/openers.test.ts:6-33`
- `test/commands/legacy-groups-removed.test.ts:13-170`
- `openspec/explorations/workspace-ux-simplification.md:5-90`

---

# Page: Using --store Flag with Normal Commands

# Using --store Flag with Normal Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/multi-repo/stores.md](docs-lab/multi-repo/stores.md)
- [openspec/specs/cli-view/spec.md](openspec/specs/cli-view/spec.md)
- [src/core/id.ts](src/core/id.ts)
- [src/core/list.ts](src/core/list.ts)
- [src/core/root-selection.ts](src/core/root-selection.ts)
- [src/core/store/git.ts](src/core/store/git.ts)
- [src/core/view.ts](src/core/view.ts)
- [test/cli-e2e/view-store-resolution.test.ts](test/cli-e2e/view-store-resolution.test.ts)
- [test/commands/declared-store-fallback.test.ts](test/commands/declared-store-fallback.test.ts)
- [test/core/list.test.ts](test/core/list.test.ts)
- [test/core/root-selection.test.ts](test/core/root-selection.test.ts)
- [test/core/store/git-repo-name.test.ts](test/core/store/git-repo-name.test.ts)
- [test/core/view.test.ts](test/core/view.test.ts)
- [test/init-store-docs-claims.test.ts](test/init-store-docs-claims.test.ts)

</details>



The `--store <id>` flag enables core OpenSpec commands to operate on registered standalone repositories, called *stores*, from any location without requiring the user to be within the physical repository root. This allows centralized spec management and interaction across repo boundaries, facilitating advanced multi-root workflows [docs-lab/multi-repo/stores.md:1-15]().

---

## Purpose and Scope

This page explains how the `--store` flag integrates with normal OpenSpec commands (`list`, `show`, `validate`, `status`, `instructions`, `archive`, `view`), enabling them to:

- Act on a registered standalone *store* identified by `<id>`, regardless of current working directory [docs-lab/multi-repo/stores.md:116-121]().
- Override default local root discovery behavior with an explicit store root [src/core/root-selection.ts:1-23]().
- Provide consistent JSON output annotated with store root metadata (`ResolvedOpenSpecRoot`) [src/core/root-selection.ts:63-71]().
- Resolve ambiguous item identifiers relative to the selected store root [src/core/root-selection.ts:1-23]().

This functionality is implemented and controlled by functions in `src/core/root-selection.ts` and verified by tests in `test/core/root-selection.test.ts` and `test/cli-e2e/view-store-resolution.test.ts` [src/core/root-selection.ts:1-40]().

Sources: [`src/core/root-selection.ts:1-40`(), `docs-lab/multi-repo/stores.md:1-15`(), `test/cli-e2e/view-store-resolution.test.ts:138-184`()]

---

## Root Resolution Precedence

When executing commands that access the OpenSpec repository, the root directory is resolved using a strict precedence order within `resolveOpenSpecRoot()` [src/core/root-selection.ts:57-61]():

1. **Explicit `--store <id>` flag** (`source: "store"`): The CLI looks up the store ID from the registry via `readStoreRegistryState()` [src/core/root-selection.ts:32](), retrieves the absolute path, and validates it [src/core/root-selection.ts:147-192]().
2. **Local Project Root Discovery** (`source: "nearest"` or `"declared"`): Searches upward from `cwd` for the nearest ancestor containing `openspec/`. A config-only root pointing to a store resolves to that declared store (`source: "declared"`) [src/core/root-selection.ts:1-23]().
3. **Global Default Store** (`source: "global_default"`): Falls back to a global default store configured via global settings [src/core/root-selection.ts:1-23]().
4. **Error Handling**: Missing roots with registered stores fail with structured diagnostic errors, while uninitialized environments fail with `no_openspec_root` unless implicit roots are permitted [src/core/root-selection.ts:1-23]().

### Root Resolution Logic Diagram

```mermaid
graph TD
  Start["START: Command Invoked"] --> CheckStore{"--store flag provided?"}
  CheckStore -- "Yes" --> ReadRegistry["readStoreRegistryState()"]
  ReadRegistry --> InspectStore["inspectRegisteredStore()"]
  InspectStore --> ReturnRoot["ResolvedOpenSpecRoot"]
  CheckStore -- "No" --> FindNearest["findRepoPlanningRootSync()"]
  FindNearest -- "Found" --> ReturnRoot
  FindNearest -- "Not Found" --> CheckGlobal{"Global defaultStore set?"}
  CheckGlobal -- "Yes" --> ReturnRoot
  CheckGlobal -- "No" --> ThrowError["Throw RootSelectionError"]
```

Sources: [`src/core/root-selection.ts:1-40`(), `src/core/root-selection.ts:147-192`()]

---

## Command Integration and JSON Root Banner

The `--store` flag is integrated into command parsing through the root resolution contract. For commands invoked with `--store <id>` and `--json`, the emitting code injects a `root` object into the JSON output payload via `ResolvedOpenSpecRoot` [src/core/root-selection.ts:63-71]().

```json
{
  "root": {
    "path": "/absolute/path/to/store",
    "source": "store",
    "storeId": "team-context"
  }
}
```

### Supported Commands

| Command | Behavior with `--store` |
| :--- | :--- |
| `openspec new change` | Initializes change structures inside the targeted store's `changes/` directory [docs-lab/multi-repo/stores.md:81-82](). |
| `openspec list` | Enumerates specifications or changes within the selected store root [docs-lab/multi-repo/stores.md:116-121](). |
| `openspec view` | Renders a dashboard of specs and changes relative to the store root [test/cli-e2e/view-store-resolution.test.ts:138-184](). |
| `openspec validate` | Validates store-level artifacts using resolved root paths [src/core/root-selection.ts:57-71](). |
| `openspec status` | Computes artifact graphs and next steps for changes inside the store [test/cli-e2e/view-store-resolution.test.ts:161-174](). |
| `openspec archive` | Merges change delta specifications into main specs within the store [docs-lab/multi-repo/stores.md:7](). |

Sources: [`docs-lab/multi-repo/stores.md:1-125`(), `test/cli-e2e/view-store-resolution.test.ts:138-184`(), `src/core/root-selection.ts:57-71`()]

---

## Implementation and Data Flow

Before operating on a store, the directory is validated by `inspectRegisteredStore()` [src/core/root-selection.ts:192](), which asserts the presence of the `openspec/` directory, configuration files, and subdirectories (`specs/`, `changes/`, `changes/archive/`).

### Execution Flow Overview

```mermaid
sequenceDiagram
  participant CLI as "CLI Command"
  participant RES as "resolveOpenSpecRoot()"
  participant REG as "readStoreRegistryState()"
  participant INS as "inspectRegisteredStore()"
  participant FS as "Filesystem"

  CLI->>RES: resolveOpenSpecRoot(options)
  RES->>REG: readStoreRegistryState()
  REG-->>RES: Store Registry Entries
  RES->>INS: inspectRegisteredStore(id, storeRoot)
  INS-->>RES: StoreInspectionResult (Healthy)
  RES-->>CLI: ResolvedOpenSpecRoot
  CLI->>FS: Read/Write relative to store root
  CLI-->>User: JSON / Human output with root banner
```

Sources: [`src/core/root-selection.ts:147-212`(), `src/core/root-selection.ts:32-36`()]

### Key Implementation Details

- **Absolute Path Resolution:** Commands utilize absolute paths when executing under `--store`, preventing relative path traversal errors [src/core/root-selection.ts:63-71]().
- **Store Identity Verification:** Verifies `.openspec-store/store.yaml` against the requested store identifier. Mismatches trigger a `store_identity_mismatch` error [src/core/root-selection.ts:205-210]().
- **Pointer Protection:** Prevents config-only pointer roots from being registered as standalone stores to avoid recursive ambiguity [src/core/root-selection.ts:1-23]().

Sources: [`src/core/root-selection.ts:63-71`(), `src/core/root-selection.ts:205-210`()]

---

## Error Handling and Diagnostics

Root selection errors throw instances of `RootSelectionError` containing structured diagnostic metadata [src/core/root-selection.ts:81-98]().

| Error Code | Trigger Condition | Code Reference |
| :--- | :--- | :--- |
| `unknown_store` | The specified store ID is missing from the global store registry. | [`src/core/root-selection.ts:179-189`]() |
| `store_identity_mismatch` | The physical store metadata `.openspec-store/store.yaml` ID does not match. | [`src/core/root-selection.ts:205-210`]() |
| `unhealthy_store_root` | The store path lacks required OpenSpec directory structures. | [`src/core/root-selection.ts:211-216`]() |

Sources: [`src/core/root-selection.ts:81-98`(), `src/core/root-selection.ts:179-216`()]

---

## Appendix: Natural Language to Code Entity Mapping

### Natural Language Concept: `--store` Flag Root Resolution

```mermaid
graph TD
  NLRequest["User runs command with --store <id>"] --> ResolveFunc["resolveOpenSpecRoot()"]
  ResolveFunc --> ReadReg["readStoreRegistryState()"]
  ReadReg --> ValidateID["validateStoreId()"]
  ValidateID --> InspectRoot["inspectRegisteredStore()"]
  InspectRoot --> MakeRootStruct["ResolvedOpenSpecRoot"]
```

Sources: [`src/core/root-selection.ts:57-192`(), `src/core/store/foundation.js:30-36`()]

### Natural Language Concept: JSON Root Banner Injection

```mermaid
graph TD
  CmdExecution["Command execution finishes successfully"] --> RootOutput["ResolvedOpenSpecRoot extracts root metadata"]
  RootOutput --> InjectJSON["Injects 'root' object into payload"]
  InjectJSON --> StdoutPrint["CLI prints structured JSON to stdout"]
```

Sources: [`src/core/root-selection.ts:63-71`(), `test/cli-e2e/view-store-resolution.test.ts:161-174`()]

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides a high-level guide for contributors working on the OpenSpec codebase. It covers environment setup, the build and test systems, CI/CD pipelines, security audits, release mechanics, and documentation site maintenance. 

As a parent page, this guide outlines the core development lifecycle and links to detailed child pages for each sub-topic. For technical specifications, command structures, and core engine architecture, consult the child pages linked below.

---

## Development Environment

OpenSpec development relies on modern Node.js environments managed via `pnpm`, with optional devcontainers [.devcontainer/devcontainer.json:1-68]() and Nix development shells for fully reproducible builds.

### Requirements & Setup
- **Node.js**: Version `>= 22.12.0` is required [CONTRIBUTING.md:38] [.devcontainer/README.md:7]().
- **pnpm**: Fast, disk space efficient package manager [.devcontainer/README.md:8] specified for dependency installation and script execution.
- **Dev Container / Nix**: Configuration files support isolated development via Docker containerization [.devcontainer/devcontainer.json:1-68]() or Nix flakes.

To quickly initialize a local development copy:
```bash
git clone https://github.com/Fission-AI/OpenSpec.git
cd OpenSpec
pnpm install
pnpm run build
```

For a comprehensive guide covering IDE recommendations, devcontainers, and Nix setup, see [Development Environment](#10.1).

Sources: [CONTRIBUTING.md:36-47](), [.devcontainer/README.md:1-80](), [.devcontainer/devcontainer.json:1-68]()

---

## Build System

The build system compiles TypeScript source files into distributable JavaScript modules, generates CLI binaries, and bundles AI tool integration skills.

### Diagram: Build Pipeline Architecture (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_Source["TypeScript Source Files"]
        NL_Compiler["Build Orchestrator"]
        NL_Guard["Version Compliance Guard"]
        NL_Output["Distribution Bundle"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_Src["src/**/*.ts"]
        CE_Build["build.js"]
        CE_Pkg["package.json"]
        CE_GuardScript["scripts/pack-version-check.mjs"]
        CE_Dist["dist/index.js"]
        CE_Bin["bin/openspec.js"]
    end

    NL_Source --> CE_Src
    NL_Compiler --> CE_Build
    CE_Src --> CE_Build
    CE_Pkg -- "version metadata" --> CE_Bin
    CE_Build --> CE_Dist
    CE_Build --> CE_Bin
    NL_Guard --> CE_GuardScript
    CE_Dist --> CE_GuardScript
```
Sources: [CONTRIBUTING.md:36-47](), [.devcontainer/README.md:43-62]()

The build is driven by package scripts for production packaging, incremental compilation via `tsc --watch`, and version integrity checks [CONTRIBUTING.md:36-47]() [.devcontainer/README.md:43-62]().

For detailed script breakdowns and maintenance utilities, see [Build System](#10.2).

Sources: [CONTRIBUTING.md:36-47](), [.devcontainer/README.md:43-62]()

---

## Testing

Testing ensures correctness across core parsing logic, command-line interfaces, and workflow validation rules. OpenSpec uses Vitest as its primary test runner.

### Test Suite Structure
- **Unit Tests**: Validate isolated modules, parsers, and validation rules [CONTRIBUTING.md:43-45]().
- **Integration & E2E Tests**: Verify command flows, template parity hashes, and documentation claims [.github/workflows/ci.yml:183-197]().
- **Coverage**: Captured using test coverage engines to track test completeness across modules [.github/workflows/ci.yml:144-150]().

Run the test suite locally with:
```bash
pnpm test          # Run tests once
pnpm test:watch    # Run in watch mode
pnpm run build     # Compile code before running tests
```

For complete details on test layouts, helper utilities, and coverage thresholds, see [Testing](#10.3).

Sources: [CONTRIBUTING.md:36-47](), [.github/workflows/ci.yml:139-197]()

---

## CI Pipeline

Automated workflows ensure code quality, type correctness, security compliance, and package buildability across multiple operating systems.

### Diagram: CI & Release Pipeline Architecture (Natural Language to Code Entities)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_CI["Continuous Integration Matrix"]
        NL_Sec["Dependency & Security Audit"]
        NL_Rel["Release & Version Management"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_CI_Workflow[".github/workflows/ci.yml"]
        CE_Sec_Workflow[".github/workflows/security.yml"]
        CE_Rel_Workflow[".github/workflows/release-prepare.yml"]
        CE_Changeset[".changeset/"]
    end

    NL_CI --> CE_CI_Workflow
    NL_Sec --> CE_Sec_Workflow
    NL_Rel --> CE_Rel_Workflow
    NL_Rel --> CE_Changeset
```
Sources: [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170]()

### Key Workflows
- **`ci.yml`**: Runs multi-OS test matrices (`ubuntu-latest`, `macos-latest`, `windows-latest`) across supported Node versions, checks types with `tsc --noEmit`, and lints code [.github/workflows/ci.yml:71-143]().
- **`security.yml`**: Executes `pnpm audit` and dependency reviews weekly and on pull requests [.github/workflows/security.yml:1-120]().
- **`release-prepare.yml`**: Automates Changesets-based version bumping, version PR generation, and npm OIDC publishing [.github/workflows/release-prepare.yml:1-170]().
- **Dependabot**: Manages automated dependency updates with scheduled cooldowns and grouping [.github/dependabot.yml:1-102]().

For detailed workflow configurations and debugging guidance, see [CI Pipeline](#10.4).

Sources: [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170](), [.github/dependabot.yml:1-102]()

---

## Release Process

OpenSpec uses **Changesets** for automated version management, changelog generation, and package publishing.

Releases follow a structured flow from creating a changeset via `pnpm changeset`, through automated PR generation via GitHub Actions (`release-prepare.yml`), to publishing via secure npm OIDC trusted publishing [.github/workflows/release-prepare.yml:1-170]().

For the complete release checklist, versioning policies, and prerelease workflows, see [Release Process](#10.5).

Sources: [.github/workflows/release-prepare.yml:1-170](), [CONTRIBUTING.md:50-51]()

---

## Contributing Guidelines

Contributions to OpenSpec follow standard open-source conventions with strict attention to startup performance and type safety.

### Contribution Essentials
- **Issue-First Policy**: Start by discussing changes on a GitHub issue before implementation [CONTRIBUTING.md:7-18]().
- **Changesets**: Include a changeset for any user-facing code or documentation modification via `pnpm changeset` [CONTRIBUTING.md:50-51]().
- **Quality Checks**: Run `pnpm lint`, `pnpm build`, and `pnpm exec tsc --noEmit` before opening pull requests [CONTRIBUTING.md:36-47]().
- **CLI Startup Performance**: Keep the CLI startup fast by importing heavy modules lazily inside command actions rather than at top-level definitions [CONTRIBUTING.md:52-60]().

For full coding standards, commit conventions, and pull request workflows, see [Contributing Guidelines](#10.6).

Sources: [CONTRIBUTING.md:1-67]()

---

## Documentation Website

The official documentation site lives under `website/` and is built using Next.js and Fumadocs.

- Documentation content syncs dynamically from `docs/` and `docs-lab/` through an MDX processing pipeline.
- Integrates specialized routing for LLM discoverability (`llms.txt`) and high-performance search.
- Deployed via Cloudflare Workers with a custom router configuration.

For instructions on running the documentation site locally and writing agent documentation skills, see [Documentation Website](#10.7).

---

## Child Pages Overview

| Topic | Description | Link |
|---|---|---|
| **Development Environment** | Setup requirements, pnpm configuration, Nix dev shells, and IDE tooling | [Development Environment](#10.1) |
| **Build System** | Compilation scripts, output structures, and pack version checks | [Build System](#10.2) |
| **Testing** | Vitest configuration, unit/integration suites, and coverage policies | [Testing](#10.3) |
| **CI Pipeline** | GitHub Actions workflows, matrix testing, and security checks | [CI Pipeline](#10.4) |
| **Release Process** | Changesets workflow, version PRs, and npm OIDC publishing | [Release Process](#10.5) |
| **Contributing Guidelines** | Coding standards, commit conventions, and PR requirements | [Contributing Guidelines](#10.6) |
| **Documentation Website** | Fumadocs/Next.js site architecture, MDX pipeline, and deployment | [Documentation Website](#10.7) |

Sources: [CONTRIBUTING.md:1-67](), [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [flake.nix](flake.nix)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



## Purpose and Scope

This document provides comprehensive technical instructions for setting up, configuring, and working within the OpenSpec development environment. It details the runtime requirements, standard local installation via `pnpm`, build pipeline execution, containerized development using VS Code devcontainers, reproducible builds via Nix flakes, and recommended IDE integrations. It is intended for contributors developing the core OpenSpec engine, CLI commands, and schema systems.

Sources: [CONTRIBUTING.md:1-67](), [.devcontainer/README.md:1-92]()

---

## 1. System Requirements and Core Dependencies

OpenSpec is built as a modular TypeScript application running on Node.js. The codebase enforces strict runtime and package manager constraints to ensure deterministic behavior across platforms.

| Dependency | Version Constraint | Codebase Reference / Purpose |
|------------|--------------------|------------------------------|
| Node.js    | `>= 22.12.0`       | Enforced runtime engine constraint in `package.json` [package.json:59-61]() |
| pnpm       | `10.x` (`10.34.5`) | Preferred package manager specified in `package.json` [package.json:20]() and `flake.nix` [flake.nix:63-64]() |
| TypeScript | `^6.0.3`           | Compiler and type-checking engine defined in devDependencies [package.json:70-70]() |
| Vitest     | `^5.0.3`           | Unit and integration testing framework [package.json:73-73]() |

- The project specifies `"type": "module"` in `package.json`, enforcing ECMAScript modules (ESM) across all source and test files [package.json:19-19]().
- CI pipelines execute tests across multiple Node.js runtimes (`22.12.0`, `22`, and `24`) on Linux, macOS, and Windows to guarantee cross-platform compatibility [.github/workflows/ci.yml:80-112]().

### Version Verification Commands

Execute the following commands in your shell to verify your host environment meets the prerequisites:

```bash
node --version  # Expected: >= v22.12.0
pnpm --version  # Expected: >= 10.34.5
git --version   # Recent stable version for source control
```

Sources: [package.json:19-73](), [.github/workflows/ci.yml:80-112]()

---

## 2. Standard Setup and Local Workspace Initialization

To set up a local development workspace, clone the repository and install dependencies using the pinned lockfile.

```bash
git clone https://github.com/Fission-AI/OpenSpec.git
cd OpenSpec

# Enable corepack and activate the project's pnpm version
corepack enable
corepack prepare pnpm@latest --activate

# Install dependencies deterministically
pnpm install --frozen-lockfile
```

### Script Execution and Build Pipeline

The project defines operational scripts in `package.json` [package.json:41-58]() that manage compilation, linting, testing, and artifact generation.

```mermaid
graph TD
  subgraph "Code Entity Space"
    packageJson["package.json"]
    tsconfigJson["tsconfig.json"]
    vitestConfig["vitest.config.ts"]
    lintConfig["eslint.config.js"]
  end

  subgraph "Command Execution"
    pnpmBuild["pnpm run build"]
    pnpmDev["pnpm run dev"]
    pnpmTest["pnpm test"]
    pnpmLint["pnpm lint"]
  end

  subgraph "Output Artifacts"
    distDir["dist/index.js"]
    binCli["bin/openspec.js"]
    testCoverage["coverage/"]
  end

  packageJson --> pnpmBuild
  packageJson --> pnpmDev
  packageJson --> pnpmTest
  packageJson --> pnpmLint
  
  pnpmBuild --> tsconfigJson
  pnpmBuild --> distDir
  distDir --> binCli
  
  pnpmTest --> vitestConfig
  pnpmLint --> lintConfig

  Sources: [package.json:41-58](), [vitest.config.ts]()
```

Sources: [package.json:41-58]()

---

## 3. Build System and Development Scripts

The OpenSpec build system compiles TypeScript sources into distributable JavaScript files via `package.json` build scripts [package.json:41-44](). The resulting entry point is exposed through `bin/openspec.js` [package.json:30-32]().

### Summary of Development Scripts

| Script Name | Command | Description |
|-------------|---------|-------------|
| `build` | `node build.js` | Compiles source files and emits output to `dist/` [package.json:43-44]() |
| `dev` | `tsc --watch` | Runs the TypeScript compiler in live watch mode [package.json:46-46]() |
| `dev:cli` | `pnpm build && node bin/openspec.js` | Rebuilds and executes the local CLI binary [package.json:47-48]() |
| `test` | `vitest run` | Executes the test suite via Vitest [package.json:48-49]() |
| `test:watch` | `vitest` | Runs tests in interactive watch mode [package.json:49-49]() |
| `lint` | `eslint src/` | Runs ESLint static analysis checks [package.json:42-43]() |
| `check:pack-version` | `node scripts/pack-version-check.mjs` | Validates package versions prior to release [package.json:54-57]() |

Sources: [package.json:41-58]()

---

## 4. Containerized Development with VS Code Dev Container

OpenSpec includes a containerized development environment configuration located in `.devcontainer/` to ensure parity across host operating systems [.devcontainer/README.md:1-5]().

### Container Architecture & Configuration Highlights

- **Base Image**: Uses `mcr.microsoft.com/devcontainers/typescript-node:1-22-bookworm`, supplying Node.js 22 LTS [.devcontainer/devcontainer.json:3-3]().
- **Extension Automation**: Automatically installs recommended VS Code extensions including ESLint (`dbaeumer.vscode-eslint`), Prettier (`esbenp.prettier-vscode`), Vitest Explorer (`vitest.explorer`), and GitLens (`eamodio.gitlens`) [.devcontainer/devcontainer.json:33-48]().
- **Post-Create Automation**: The `postCreateCommand` executes Corepack preparation, activates `pnpm`, and installs workspace dependencies [.devcontainer/devcontainer.json:55-57]().
- **Security & Git Mounts**: Bind-mounts host SSH keys (`~/.ssh`) read-only into the container runtime user (`node`), enabling seamless commit and push operations [.devcontainer/devcontainer.json:59-64]().

```mermaid
graph TD
  subgraph "Host Environment"
    HostSSH["~/.ssh (Host Keys)"]
    VSCode["VS Code Remote Container"]
  end

  subgraph "Dev Container Space [.devcontainer/devcontainer.json]"
    NodeContainer["mcr.microsoft.com/devcontainers/typescript-node:1-22-bookworm"]
    NonRootUser["User: node"]
    PostCreate["postCreateCommand: corepack enable && pnpm install"]
  end

  subgraph "Container Tools"
    GitCli["Git + GitHub CLI"]
    VitestExt["Vitest Explorer Extension"]
    EslintExt["ESLint & Prettier Extensions"]
  end

  VSCode --> NodeContainer
  NodeContainer --> NonRootUser
  NonRootUser --> PostCreate
  HostSSH -.->|Mounted Read-Only| NonRootUser
  PostCreate --> GitCli
  NodeContainer --> VitestExt
  NodeContainer --> EslintExt

  Sources: [.devcontainer/devcontainer.json:1-68](), [.devcontainer/README.md:1-92]()
```

Sources: [.devcontainer/devcontainer.json:1-68](), [.devcontainer/README.md:1-92]()

---

## 5. Nix-Based Reproducible Development Shell

For systems leveraging Nix, OpenSpec provides a declarative `flake.nix` defining hermetic development shells and build packaging [flake.nix:1-140]().

### Flake Architecture and Dev Shell

- **Supported Platforms**: `x86_64-linux`, `aarch64-linux`, `x86_64-darwin`, and `aarch64-darwin` [flake.nix:11-16]().
- **Runtime Packages**: Configures `nodejs_22` and `pnpm_10` within `devShells.default` [flake.nix:126-132]().
- **Build Hooks**: Uses `pnpmConfigHook` and `npmInstallHook` alongside hashed `pnpmDeps` to manage offline package resolution during package derivation [flake.nix:52-65]().
- **Shell Hook**: Prints runtime diagnostics and instructions upon entering the Nix shell [flake.nix:132-138]().

```bash
# Enter the reproducible development shell
nix develop

# Verify environment inside Nix shell
node --version  # Node 22.x
pnpm --version  # pnpm 10.x
pnpm install
pnpm run build
```

Sources: [flake.nix:1-140](), [.github/workflows/ci.yml:100-112]()

---

## 6. IDE Recommendations and Tooling Setup

- **Primary Editor**: Visual Studio Code is the recommended IDE, configured to use workspace TypeScript (`node_modules/typescript/lib`) for type-checking parity [.devcontainer/devcontainer.json:21-22]().
- **Formatting & Linting**: ESLint and Prettier are enforced on save via configuration settings defined in `.devcontainer/devcontainer.json` (`editor.formatOnSave: true`, `source.fixAll: explicit`) [.devcontainer/devcontainer.json:23-28]().
- **Telemetry Opt-Out**: Development telemetry can be disabled globally by setting environment variables in your shell profile:
  ```bash
  export OPENSPEC_TELEMETRY=0
  export DO_NOT_TRACK=1
  ```

Sources: [package.json:62-73](), [.devcontainer/devcontainer.json:17-31]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-openspec/SKILL.md](.agents/skills/release-openspec/SKILL.md)
- [CHANGELOG.md](CHANGELOG.md)
- [flake.nix](flake.nix)
- [openspec/changes/archive/2026-01-09-add-flake-update-script/specs/flake-update-script/spec.md](openspec/changes/archive/2026-01-09-add-flake-update-script/specs/flake-update-script/spec.md)
- [openspec/specs/ci-nix-validation/spec.md](openspec/specs/ci-nix-validation/spec.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/README.md](scripts/README.md)
- [scripts/update-flake.sh](scripts/update-flake.sh)
- [test/binary-installer.test.ts](test/binary-installer.test.ts)
- [test/update-flake-script.test.ts](test/update-flake-script.test.ts)

</details>



## Purpose and Scope

This document details the OpenSpec build system, responsible for compiling the TypeScript source code into distributable JavaScript, managing the CLI entry point, ensuring package version alignment, producing standalone binary distributions, and providing utility scripts for maintenance and development workflow support. It covers build orchestration via `build.js`, distribution artifacts under `dist/` and `bin/`, standalone binary builds via `scripts/binary/`, the version consistency guard in `scripts/pack-version-check.mjs`, and auxiliary maintenance scripts under `scripts/`.

Sources: [package.json:41-58](), [scripts/README.md:1-121]()

---

## Build Pipeline Overview

The build process transforms TypeScript source files into a compiled distribution bundle, validates packaging consistency, and supports multi-platform binary compilation.

```mermaid
graph TB
    subgraph "Source Space"
        src["src/**/*.ts"]
        pkg["package.json"]
    end

    subgraph "Orchestration"
        buildjs["build.js"]
        tsc["TypeScript Compiler (tsc)"]
    end

    subgraph "Artifacts"
        dist["dist/ (Compiled JS & .d.ts)"]
        bin["bin/openspec.js"]
        distbin["dist-bin/ (Standalone Executables)"]
    end

    subgraph "Validation & Checks"
        packCheck["scripts/pack-version-check.mjs"]
        flakeScript["scripts/update-flake.sh"]
    end

    src --> tsc
    buildjs --> tsc
    tsc --> dist
    bin --> dist
    dist --> packCheck
    pkg --> packCheck
    pkg --> flakeScript
```

Sources: [package.json:41-58](), [scripts/README.md:1-121](), [flake.nix:28-91]()

---

## Build Scripts and Orchestration

The project configuration defines multiple scripts orchestrating building, development, version checks, and maintenance under `package.json` [package.json:41-58]():

| Script | Command | Role |
|--------|---------|------|
| `build` | `node build.js` | Main production build script: deletes `dist/` and recompiles all TypeScript |
| `dev` | `tsc --watch` | Incremental recompilation for development |
| `dev:cli` | `pnpm build && node bin/openspec.js` | Builds and immediately runs the CLI |
| `regen:parity-hashes` | `node scripts/regen-parity-hashes.mjs` | Regenerates golden hashes for parity testing templates |
| `prepare` | `pnpm run build` | Run before publishing or installations, ensures build is complete |
| `check:pack-version` | `node scripts/pack-version-check.mjs` | Validates that the version reported by the CLI matches `package.json` |
| `generate:skills` | `node scripts/generate-skillssh.mjs` | Generates or updates shared skill definitions |

Sources: [package.json:41-58](), [scripts/README.md:1-64]()

---

## Distribution Artifacts and Package Layout

### `dist/` Directory
- Contains compiled JavaScript code transpiled from TypeScript sources under `src/`.
- Includes generated declaration files (`.d.ts`).
- Excludes source maps, raw test files, and internal test fixtures as defined in the `files` array of `package.json` [package.json:33-40]().

### `bin/openspec.js`
- Serves as the primary CLI entry point wrapper.
- Invokes Node.js on the compiled CLI execution bundle located in `dist/`.
- Referenced directly under the `bin` mapping in `package.json` [package.json:30-32]().

Sources: [package.json:30-40](), [scripts/README.md:1-121]()

---

## Standalone Binary Distribution

OpenSpec provides standalone executables that operate without requiring a pre-installed Node.js runtime [scripts/README.md:74-96](). The binary build and distribution pipeline is managed under `scripts/binary/` and coordinated via GitHub Actions workflows [scripts/README.md:74-96]().

| Script / Component | Role |
|----------------|------|
| `scripts/binary/build.mjs` | Compiles assets into `dist-bin/` (requires `pnpm build` first) [scripts/binary/README.md:84]() |
| `scripts/binary/entry.mjs` | The binary's entry point handling embedded schemas and upgrade advice [scripts/binary/README.md:85]() |
| `scripts/binary/install.sh` / `install.ps1` | Platform-specific install scripts for macOS/Linux and Windows [scripts/binary/README.md:86]() |
| `scripts/binary/smoke.sh` | Quick functional check of a single binary build [scripts/binary/README.md:87]() |
| `scripts/binary/e2e.sh` | Executes full CLI end-to-end test suite against a standalone binary [scripts/binary/README.md:88]() |

The standalone installation pipeline handles asset verification, checksum validation (`SHA256SUMS`), and fallback handling [test/binary-installer.test.ts:10-170]().

```mermaid
graph TD
    start["pnpm build"] --> buildBin["bun scripts/binary/build.mjs --all"]
    buildBin --> assets["Generate OS/Arch Binaries"]
    assets --> tarballs["Pack into .tar.gz / .zip"]
    tarballs --> sums["Generate SHA256SUMS"]
    sums --> release["Attach to GitHub Release"]
    release --> installer["install.sh / install.ps1"]
    installer --> verify["Checksum & Smoke Test"]
    verify --> installTarget["Install to target bin directory"]
```

Sources: [scripts/README.md:74-96](), [test/binary-installer.test.ts:1-170]()

---

## Version Consistency Guard (`pack-version-check.mjs`)

To prevent publishing mismatched versions, `scripts/pack-version-check.mjs` verifies version alignment between the built CLI and `package.json` [package.json:54]().

```mermaid
graph TD
    start["main()"]
    readPkg["Read package.json version"]
    npmPack["npmPack() via npm pack --json"]
    tmpDir["Create temporary directory"]
    installTgz["npm install tarball"]
    execCLI["Run node node_modules/.../openspec.js --version"]
    compare["Verify actual === expected"]
    success["Exit 0: OK"]
    fail["Exit 1: Version Mismatch Error"]

    start --> readPkg --> npmPack --> tmpDir --> installTgz --> execCLI --> compare
    compare -- "Match" --> success
    compare -- "Mismatch" --> fail
```

The script spawns an isolated temporary project workspace, installs the packed `.tgz` tarball locally using `cross-spawn`, executes the bundled entry point via `process.execPath`, and asserts exact equality against `package.json`'s version string.

Sources: [package.json:54](), [scripts/README.md:70-73]()

---

## Maintenance Utilities (`scripts/`)

OpenSpec provides dedicated utility scripts for repository maintenance and build consistency:

### Flake Update Guard (`scripts/update-flake.sh`)
- Automatically updates the `pnpmDeps` hash in `flake.nix` after `pnpm-lock.yaml` changes [scripts/update-flake.sh:1-142]().
- Uses a scoped address range definition (`PNPM_DEPS_BLOCK='/pnpmDeps = /,/};/'`) to ensure rewrites are strictly confined to the `pnpmDeps` derivation block, preventing accidental corruption of other fixed-output derivations [scripts/update-flake.sh:19](), verified by strict unit tests in `test/update-flake-script.test.ts` [test/update-flake-script.test.ts:21-38]().

```mermaid
graph TD
    start["./scripts/update-flake.sh"]
    readVer["Read version from package.json"]
    getHash["Extract current hash using PNPM_DEPS_BLOCK"]
    placeholder["Set placeholder sha256-AAAA..."]
    nixBuild["nix build --no-link (trigger hash mismatch)"]
    extract["Extract 'got:' correct hash from build output"]
    updateFlake["Rewrite flake.nix in place"]
    verify["Verify build with new hash"]

    start --> readVer --> getHash --> placeholder --> nixBuild --> extract --> updateFlake --> verify
```

### Parity Hash Regeneration (`scripts/regen-parity-hashes.mjs`)
- Recomputes golden hashes pinned in `test/core/templates/skill-templates-parity.test.ts` [scripts/README.md:31-64]().
- Validates that `dist/` is fresh before rebuilding hash maps to prevent stale template definitions [scripts/README.md:47-51]().

### Released Fingerprint Capture (`scripts/capture-released-fingerprints.mjs`)
- Records a fingerprint of generated files for each released OpenSpec version into `src/core/shared/released-generated-fingerprints.ts` [scripts/README.md:98-104]().
- Enables `openspec update` to distinguish untouched files from user-edited modifications [scripts/README.md:102-104]().

Sources: [scripts/README.md:1-121](), [scripts/update-flake.sh:1-142](), [test/update-flake-script.test.ts:1-115]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/planning-home.ts](src/core/planning-home.ts)
- [test/AGENTS.md](test/AGENTS.md)
- [test/cli-e2e/store-lifecycle.test.ts](test/cli-e2e/store-lifecycle.test.ts)
- [test/commands/change.interactive-show.test.ts](test/commands/change.interactive-show.test.ts)
- [test/commands/change.interactive-validate.test.ts](test/commands/change.interactive-validate.test.ts)
- [test/commands/show.test.ts](test/commands/show.test.ts)
- [test/commands/spec.interactive-show.test.ts](test/commands/spec.interactive-show.test.ts)
- [test/commands/spec.interactive-validate.test.ts](test/commands/spec.interactive-validate.test.ts)
- [test/commands/spec.test.ts](test/commands/spec.test.ts)
- [test/commands/validate.enriched-output.test.ts](test/commands/validate.enriched-output.test.ts)
- [test/commands/validate.test.ts](test/commands/validate.test.ts)
- [test/core/planning-home.test.ts](test/core/planning-home.test.ts)
- [test/helpers/run-cli.ts](test/helpers/run-cli.ts)
- [vitest.config.ts](vitest.config.ts)
- [vitest.setup.ts](vitest.setup.ts)

</details>



This page documents the testing strategy, framework configuration, test layout, helper utilities, docs-claims tests, and coverage aspects for the OpenSpec codebase. It elaborates on how unit, integration, and end-to-end tests are organized, executed, and how they map from natural language concepts to precise code entities. The guide also describes essential test helpers, template contract tests, and cross-platform path handling.

---

## Test Framework

OpenSpec uses **Vitest** as the core test framework for its speed, type support, and flexibility.

### Vitest Configuration

The test runner is configured in `vitest.config.ts` with important customizations:

- **Environment**: Node.js environment is specified (`environment: 'node'`) so tests run in pure backend mode [vitest.config.ts:32-34]().
- **Global Setup/Teardown**: A global setup (`vitest.setup.ts`) ensures the CLI is built before tests run, and a teardown forcibly terminates any lingering CLI child processes spawned during tests [vitest.setup.ts:3-16]().
- **Worker Pool**: The pool is set to `"forks"` which achieves full process isolation per test file. This isolation is necessary because many tests manipulate `process.cwd()` or spawn CLI subprocesses relying on filesystem context [vitest.config.ts:51-53]().
- **Max Workers**: The number of parallel workers is capped at 4 or the number of available CPU threads (if fewer) to avoid resource exhaustion during parallel test runs. This cap controls overhead from multiple Node.js subprocesses spawned by CLI testing [vitest.config.ts:12-29]().
- **Telemetry Opt-Out**: Test environment variables `OPENSPEC_TELEMETRY=0` and `DO_NOT_TRACK=1` disable telemetry during tests to avoid polluting developer analytics or runtime traces [vitest.config.ts:42-50]().

### Coverage

Coverage reports in formats `text`, `json`, and `html` are generated with exclusion of:

- Build output (`dist/`),
- Node dependencies (`node_modules/`),
- CLI binaries (`bin/`),
- Config files, build scripts, and the test folder itself [vitest.config.ts:55-65]().

Sources: [vitest.config.ts:1-70](), [vitest.setup.ts:1-16]()

---

## Test Organization

The `test/` folder mirrors the source `src/` layout to maintain clarity and separation of concerns.

| Source Directory | Test Location | Test Type           |
|------------------|---------------|---------------------|
| `src/commands/`  | `test/commands/` | Integration/CLI Tests |
| `src/core/`      | `test/core/`     | Unit/Logic Tests      |
| `test/helpers/`  | `test/helpers/`  | Test Utilities        |

Sources: [test/commands/spec.test.ts:1-10](), [test/helpers/run-cli.ts:1-15]()

---

## Natural Language Space to Code Entity Space: Test Suite Mapping

This diagram associates OpenSpec system components with their related test suites and helper utilities, clarifying the testing coverage across layers.

```mermaid
graph TD
    subgraph "src/ (Code Entity Space)"
        S_CMDS["src/commands/"]
        S_CORE["src/core/"]
        S_CLI_ENTRY["dist/cli/index.js"]
    end

    subgraph "test/ (Test Suites)"
        T_CMDS["test/commands/spec.test.ts"]
        T_VAL["test/commands/validate.test.ts"]
        T_SHOW["test/commands/show.test.ts"]
        T_HELP["test/helpers/run-cli.ts"]
    end

    S_CMDS -.->|Covered by| T_CMDS
    S_CMDS -.->|Covered by| T_VAL
    S_CMDS -.->|Covered by| T_SHOW
    
    T_CMDS -->|Use helper| T_HELP
    T_VAL -->|Use helper| T_HELP
    T_SHOW -->|Executes via Node| S_CLI_ENTRY
    T_HELP -->|Spawns CLI| S_CLI_ENTRY
```

Sources: [test/commands/spec.test.ts:1-72](), [test/commands/validate.test.ts:1-10](), [test/commands/show.test.ts:1-15](), [test/helpers/run-cli.ts:1-20]()

---

## Test Types and Coverage

### 1. Unit Tests

Focused on logic/functions without filesystem or CLI side effects, asserting correctness of parsing, validation schemas, and core algorithms.

### 2. Integration (CLI Invocation) Tests

These tests run the actual bundled CLI via Node.js spawn (`runCLI`), simulating real user interactions on filesystem fixtures to verify command behaviors, outputs, and exit codes.

Common patterns:
- Use temporary directories under test root for isolated filesystem state [test/commands/spec.test.ts:8-14]().
- Execute commands via the `runCLI` helper or `execFileSync` to capture stdout/stderr, JSON output, and exit codes [test/commands/spec.test.ts:62-64](), [test/commands/validate.test.ts:67-70]().
- Verify command flags (`--json`, `--no-scenarios`, `--strict`, etc.) and error paths [test/commands/spec.test.ts:74-81](), [test/commands/show.test.ts:78-86]().

Sources: [test/commands/spec.test.ts:1-187](), [test/commands/validate.test.ts:1-124](), [test/commands/show.test.ts:1-87]()

---

## Helper Utilities and Path Guidance

### `runCLI` - CLI Integration Test Helper

Defined in `test/helpers/run-cli.ts`, this function abstracts running the OpenSpec CLI in a subprocess with controlled environment:

- **Build Guard**: Ensures CLI is built beforehand by calling `ensureCliBuilt()` which checks the existence of `dist/cli/index.js`, invoking `pnpm run build` if missing [test/helpers/run-cli.ts:121-138]().
- **Environment Controls**: Forces `OPEN_SPEC_INTERACTIVE='0'`, `OPENSPEC_TELEMETRY='0'`, and manages `XDG_CONFIG_HOME` isolation to prevent telemetry polling and interactive prompts during tests [test/helpers/run-cli.ts:159-167]().
- **Timeout and Cleanup**: Runs the CLI with a default 30s timeout. On timeout or exit, streams and child processes are cleaned up diligently using `terminateProcessTree` to avoid hanging handles or resource leaks [test/helpers/run-cli.ts:155-226]().
- **Return Value**: Provides an `RunCLIResult` object with `exitCode`, `stdout`, `stderr`, `timedOut`, and `command` for assertions [test/helpers/run-cli.ts:32-39]().

### Cross-Platform and Path Canonicalization Guidance (`test/AGENTS.md`)

OpenSpec test guidance (`test/AGENTS.md`) outlines strict rules for robust cross-platform testing:
- **Path Separators**: Do not hard-code Unix path separators in CLI output expectations unless intentional. Use `path.join()`, `path.relative()`, or `FileSystemUtils.toPosixPath()` to normalize backslashes on Windows [test/AGENTS.md:12-18]().
- **Path Identity & Canonicalization**: To prevent CI failures due to Windows short/long paths or symlink aliases, canonicalize paths using `FileSystemUtils.canonicalizeExistingPath()` in project code and `fs.realpathSync.native()` in test expectations [test/AGENTS.md:19-30]().

Sources: [test/helpers/run-cli.ts:1-250](), [test/AGENTS.md:1-30]()

---

## Running Tests

Tests are executed using pnpm scripts with these main commands:

| Command           | Description                                          |
|-------------------|----------------------------------------------------|
| `pnpm test`       | Runs all Vitest tests once in a single process.    |
| `pnpm test:watch` | Runs tests in watch mode for active development.   |
| `pnpm test:coverage` | Runs tests and generates coverage reports.        |

### Build Dependency

Because many tests invoke the CLI binary, `vitest.setup.ts` triggers `ensureCliBuilt()` before any tests run ensuring `dist/cli/index.js` exists [vitest.setup.ts:5-8]().

### Parallelism Management

Parallel test execution uses a capped number of workers (`maxWorkers`) controlled via the `resolveMaxWorkers()` function in the Vitest config, usually 4 or the CPU count. This prevents runaway CPU/memory usage caused by many spawned CLI processes [vitest.config.ts:12-29]().

Sources: [vitest.config.ts:1-70](), [vitest.setup.ts:1-16]()

---

## Summary of Testing Data Flow and Key Functions

```mermaid
sequenceDiagram
    participant Dev as "Developer / Vitest Worker"
    participant Setup as "vitest.setup.ts"
    participant RunHelp as "test/helpers/run-cli.ts"
    participant CLI as "dist/cli/index.js"
    participant FS as "Filesystem (temp test dirs)"

    Dev->>Setup: "test runner start"
    Setup->>CLI: "ensureCliBuilt()"
    Dev->>FS: "Prepare test fixtures (temp dirs, specs, changes)"
    Dev->>RunHelp: "runCLI(args)"
    RunHelp->>CLI: "spawn node dist/cli/index.js with args"
    CLI->>FS: "read & validate spec.md, proposal.md, delta files"
    CLI->>CLI: "perform validation, build report"
    CLI->>RunHelp: "return exitCode, stdout, stderr"
    RunHelp->>Dev: "Test assertions on outputs and exit codes"
```

Sources: [vitest.setup.ts:1-16](), [test/helpers/run-cli.ts:1-250]()

---

## Best Practices

- Always isolate test files and directories to avoid state cross-contamination using temporary directories and cleanup hooks [test/commands/spec.test.ts:13-55]().
- Use the `runCLI` helper for CLI integration tests to standardize environment variables, timeout management, and process cleanup [test/helpers/run-cli.ts:140-236]().
- Assert both human-readable and JSON outputs for commands supporting `--json` [test/commands/spec.test.ts:74-91]().
- Respect cross-platform path rules and path canonicalization practices [test/AGENTS.md:12-30]().

Sources: [test/helpers/run-cli.ts:1-250](), [test/commands/spec.test.ts:1-187](), [test/AGENTS.md:1-30]()

---

# Page: CI Pipeline

# CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/binaries.yml](.github/workflows/binaries.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release-prepare.yml](.github/workflows/release-prepare.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs-lab/start/installation.md](docs-lab/start/installation.md)
- [docs/installation.md](docs/installation.md)
- [install.md](install.md)
- [scripts/binary/install.ps1](scripts/binary/install.ps1)
- [scripts/binary/install.sh](scripts/binary/install.sh)
- [test/ci-docs-only.test.ts](test/ci-docs-only.test.ts)

</details>



This document describes the Continuous Integration (CI) and Continuous Deployment (CD) pipeline for OpenSpec. It covers GitHub Actions workflows for automated testing, binary compilation (`binaries.yml`), security auditing (`security.yml`), release preparation (`release-prepare.yml`), Dependabot updates, and Nix flake validation [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170](), [.github/workflows/binaries.yml:1-180]().

---

## Purpose and Scope

The OpenSpec CI pipeline ensures code quality, cross-platform compatibility, and distribution reliability through:

- **Automated Testing Matrix**: Running unit and integration tests across Linux, macOS, and Windows with multiple Node.js versions [.github/workflows/ci.yml:71-108]().
- **Path-Based Change Detection**: Skipping heavy CLI tests on documentation-only pull requests using `dorny/paths-filter` [.github/workflows/ci.yml:21-70]().
- **Standalone Binary Pipeline**: Cross-compiling standalone executables via Bun (`binaries.yml`), packing them into platform-specific archives (`.tar.gz` and `.zip`), generating `SHA256SUMS`, and executing comprehensive smoke and install tests [.github/workflows/binaries.yml:1-180]().
- **Security Auditing**: Weekly and per-PR dependency audits (`pnpm audit`), dependency reviews, and website lockfile drift detection [.github/workflows/security.yml:1-120]().
- **Release Automation**: Managing version bumps via changesets, creating Version Packages PRs, and publishing to npm using OIDC trusted publishing [.github/workflows/release-prepare.yml:1-170]().
- **Dependabot Automation**: Automated dependency updates with version update rules and grouping [.github/dependabot.yml:1-102]().

Sources: [.github/workflows/ci.yml:1-209](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170](), [.github/workflows/binaries.yml:1-180](), [.github/dependabot.yml:1-102]()

---

## CI Workflow (`ci.yml`)

The primary CI workflow (`.github/workflows/ci.yml`) triggers on pull requests, pushes to `main`, merge groups, and manual dispatches [.github/workflows/ci.yml:3-11](). It uses job concurrency controls to cancel superseded runs [.github/workflows/ci.yml:15-18]().

### Change Detection and Path Filtering

The `changes` job inspects modified files using `dorny/paths-filter` [.github/workflows/ci.yml:21-37](). It outputs two flags:
- `nix`: True if configuration, lockfiles, or completion generators change [.github/workflows/ci.yml:25]().
- `code`: False when pull requests modify documentation files only (`docs/**`, `website/**`, `*.md`), skipping the full test matrix and executing targeted documentation checks instead [.github/workflows/ci.yml:28](), [.github/workflows/ci.yml:53-70]().

### Multi-Platform Test Matrix

When code changes are detected, the `test_matrix` job executes tests concurrently across operating systems and Node.js versions [.github/workflows/ci.yml:71-108]().

| OS | Shell | Label | Node Version | Vitest Workers |
|---|---|---|---|---|
| `ubuntu-latest` | `bash` | `linux-bash` | `22.12.0` | 4 |
| `macos-latest` | `bash` | `macos-bash` | `22.12.0` | 4 |
| `windows-latest` | `pwsh` | `windows-pwsh` | `22.12.0` | 2 |
| `ubuntu-latest` | `bash` | `linux-bash-node22` | `22` | 4 |
| `ubuntu-latest` | `bash` | `linux-bash-node24` | `24` | 4 |

Sources: [.github/workflows/ci.yml:71-108]()

### CI Execution Flow

```mermaid
graph TD
    Trigger["Trigger: PR / Push / Merge Group"] --> Detect["Job: changes<br/>.github/workflows/ci.yml"]
    
    Detect -->|"code == true"| TestMatrix["Job: test_matrix<br/>Run pnpm test across OS"]
    Detect -->|"code == false"| DocsJob["Job: docs<br/>Run docs claim vitest suite"]
    
    TestMatrix --> Upload["Upload Coverage Report<br/>actions/upload-artifact"]
    Upload --> RequiredGate["Job: test_pr_required<br/>PR Gate Check"]
    DocsJob --> RequiredGate

    subgraph "Nix Validation"
    Detect -->|"nix == true"| NixBuild["Nix Derivation Build<br/>flake.nix"]
    end
```

Sources: [.github/workflows/ci.yml:1-209]()

---

## Binaries Pipeline (`binaries.yml`)

The binaries workflow (`.github/workflows/binaries.yml`) builds standalone executables for users without Node.js [.github/workflows/binaries.yml:1-6](). It runs on pull requests, release publications, and manual dispatch [.github/workflows/binaries.yml:7-17]().

### Build and Verification Process

1. **Build Job**: Uses `oven-sh/setup-bun` to compile standalone binaries via `scripts/binary/build.mjs --all` [.github/workflows/binaries.yml:72-78]().
2. **Packaging**: Creates platform-specific `.tar.gz` archives or `.windows.zip` bundles, calculates SHA256 sums into `SHA256SUMS`, and copies install scripts (`install.sh`, `install.ps1`) [.github/workflows/binaries.yml:95-112]().
3. **Verification Matrix**: The `verify` job downloads artifacts and executes smoke tests (`scripts/binary/smoke.sh`), native command checks (`--version` under PowerShell/cmd), and installation script validations across Linux, macOS, Windows, and Alpine musl environments [.github/workflows/binaries.yml:120-180]().

```mermaid
graph TD
    Trigger["Trigger: PR / Release / Dispatch"] --> Changes["Job: Detect changes<br/>.github/workflows/binaries.yml"]
    Changes -->|"code == true"| BuildJob["Job: build<br/>bun scripts/binary/build.mjs"]
    
    BuildJob --> Pack["Create tar.gz / .zip & SHA256SUMS"]
    Pack --> Upload["Upload Artifacts<br/>dist-bin/"]
    
    Upload --> VerifyJob["Job: verify<br/>matrix: linux, macos, windows, musl"]
    VerifyJob --> Smoke["Run scripts/binary/smoke.sh"]
    Smoke --> InstallScript["Verify install.sh / install.ps1"]
```

Sources: [.github/workflows/binaries.yml:1-180]()

---

## Security Workflow (`security.yml`)

OpenSpec maintains a security workflow (`.github/workflows/security.yml`) that runs on pushes, pull requests, and a weekly cron schedule (`17 6 * * 1`) [.github/workflows/security.yml:1-17]().

### Key Security Jobs

- **Dependency Review**: Uses `actions/dependency-review-action` to fail pull requests introducing high-severity vulnerabilities [.github/workflows/security.yml:27-43]().
- **Audit**: Runs `pnpm audit --prod --audit-level high` on published dependencies, build tooling, and the standalone documentation site (`--dir website`) [.github/workflows/security.yml:44-92]().
- **Website Lockfile Drift**: Verifies that `website/pnpm-lock.yaml` is synchronized with `website/package.json` by executing `pnpm install --frozen-lockfile --ignore-scripts --dir website` [.github/workflows/security.yml:102-120]().

```mermaid
graph TD
    SecTrigger["Trigger: Push / PR / Weekly Cron"] --> DepRev["Job: dependency-review<br/>actions/dependency-review-action"]
    SecTrigger --> Audit["Job: audit<br/>pnpm audit --prod"]
    SecTrigger --> WebsiteLock["Job: website-lockfile<br/>pnpm install --dir website"]

    Audit --> RootAudit["Audit Production Dependencies"]
    Audit --> ToolingAudit["Audit Build/Test Tooling"]
    Audit --> WebAudit["Audit Documentation Site"]
    
    WebsiteLock --> LockCheck["Verify frozen lockfile drift"]
```

Sources: [.github/workflows/security.yml:1-120]()

---

## Release Pipeline (`release-prepare.yml`)

Orchestrated by `.github/workflows/release-prepare.yml`, the release workflow handles changesets integration and publishing [.github/workflows/release-prepare.yml:1-170]().

### Release Jobs and Authentication

- **Permissions**: Requires `contents: write` and `id-token: write` for OIDC trusted publishing to npm [.github/workflows/release-prepare.yml:11-13]().
- **Prepare Job**: Generates a GitHub App Token, checks out the repo, and runs `changesets/action` to open or update the "Version Packages" PR [.github/workflows/release-prepare.yml:20-66]().
- **Beta Job**: Manually dispatched (`workflow_dispatch`), computes a `-beta.N` version per pending changesets, publishes to npm under the `beta` dist-tag, and creates a GitHub prerelease [.github/workflows/release-prepare.yml:79-167]().

```mermaid
graph LR
    PushMain["Push to main / Manual Dispatch"] --> PrepareJob["Job: prepare<br/>changesets/action"]
    PrepareJob --> VersionPR["Create/Update Version Packages PR"]
    VersionPR --> MergePR["Merge Version PR"]
    MergePR --> Publish["pnpm run release:ci<br/>npm publish via OIDC"]

    BetaTrigger["Workflow Dispatch: Beta"] --> ComputeBeta["Compute -beta.N Version"]
    ComputeBeta --> BetaPublish["npm publish --tag beta"]
```

Sources: [.github/workflows/release-prepare.yml:1-170]()

---

## Dependabot Configuration (`dependabot.yml`)

Automated dependency updates are managed via `.github/dependabot.yml` [.github/dependabot.yml:1-102]().

- **Ecosystems**: Covers npm (root directory), npm (`/website`), and github-actions [.github/dependabot.yml:16-102]().
- **Cooldowns**: Enforces default delays (7 days for minor/patch, 30 days for major updates) to let compromised releases stabilize [.github/dependabot.yml:23-30]().
- **Ignored Updates**: Ignores semver-major updates for `@types/node` and `typescript` [.github/dependabot.yml:32-38]().

Sources: [.github/dependabot.yml:1-102]()

---

## Bridging Natural Language to Code Entities

### CI and Binary Workflows to Implementation Files

```mermaid
graph TD
    NaturalCI[""Natural Language Space: CI Pipeline & Binaries""] --> FileCI["".github/workflows/ci.yml""]
    NaturalCI --> FileBin["".github/workflows/binaries.yml""]
    NaturalCI --> FileSec["".github/workflows/security.yml""]
    NaturalCI --> FileRel["".github/workflows/release-prepare.yml""]
    
    FileBin --> CodeBun[""scripts/binary/build.mjs""]
    FileBin --> CodeSmoke[""scripts/binary/smoke.sh""]
    FileRel --> CodeRelease[""scripts/pack-version-check.mjs""]
    FileCI --> CodeFlake[""flake.nix""]

    classDef natural fill:none,stroke:none,color:black;
    class NaturalCI natural;
```

Sources: [.github/workflows/ci.yml:1-209](), [.github/workflows/binaries.yml:1-180](), [.github/workflows/security.yml:1-120](), [.github/workflows/release-prepare.yml:1-170](), [scripts/binary/build.mjs:1-50]()

### Security and Dependabot Configurations

```mermaid
graph TD
    NaturalSec[""Natural Language Space: Security & Dependency Management""] --> FileSec["".github/workflows/security.yml""]
    NaturalSec --> FileDep["".github/dependabot.yml""]

    FileSec --> CodeAudit[""pnpm audit --prod --audit-level high""]
    FileSec --> CodeLock[""website/pnpm-lock.yaml""]
    FileDep --> CodeGroup[""dependabot.yml production/development groups""]

    classDef natural fill:none,stroke:none,color:black;
    class NaturalSec natural;
```

Sources: [.github/workflows/security.yml:1-120](), [.github/dependabot.yml:1-102]()

# References

- [.github/workflows/ci.yml:1-209]()
- [.github/workflows/security.yml:1-120]()
- [.github/workflows/release-prepare.yml:1-170]()
- [.github/workflows/binaries.yml:1-180]()
- [.github/dependabot.yml:1-102]()
- [flake.nix:1-115]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-openspec/SKILL.md](.agents/skills/release-openspec/SKILL.md)
- [.agents/skills/release-openspec/agents/openai.yaml](.agents/skills/release-openspec/agents/openai.yaml)
- [.agents/skills/release-openspec/references/release-notes.md](.agents/skills/release-openspec/references/release-notes.md)
- [.changeset/README.md](.changeset/README.md)
- [.changeset/config.json](.changeset/config.json)
- [scripts/README.md](scripts/README.md)
- [test/binary-installer.test.ts](test/binary-installer.test.ts)

</details>



## Purpose and Scope

This document details the automated release workflow used by OpenSpec. It explains the use of [Changesets](https://github.com/changesets/changesets) for managing version bumps and release notes [.changeset/README.md:1-21](), the Version Packages pull request (PR) mechanism [.github/workflows/release-prepare.yml:20-70](), npm publishing via OpenID Connect (OIDC) [.github/workflows/release-prepare.yml:11-13](), the `pack-version-check` guard [scripts/README.md:70-73](), and the `release-openspec` AI agent skill [.agents/skills/release-openspec/SKILL.md:1-10]() that orchestrates auditing and release progression. For related aspects, see also the build system [10.2 Build System]() and CI pipeline [10.4 CI Pipeline]().

---

## Release Workflow Overview

The OpenSpec release process is an automated pipeline that cleanly separates developer responsibilities from CI operations:
- **Developers' responsibility:** Creating changesets documenting version bump types and change descriptions [.changeset/README.md:1-21]().
- **CI responsibility:** Automating version bumps, generating release notes, publishing to npm, handling beta prereleases, and preparing GitHub Releases [.github/workflows/release-prepare.yml:1-188]().

### Release Flow: Mapping Natural Language to Code Artifacts

This diagram relates high-level release concepts to concrete files, scripts, and workflows used in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        Step1["1. Create Changeset"]
        Step2["2. Version PR"]
        Step3["3. Publication"]
        Step4["4. Agent-Led Audit"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        CmdChangeset["pnpm changeset"]
        WorkflowFile[".github/workflows/release-prepare.yml"]
        ActionChangesets["changesets/action@ae32849"]
        ScriptRelease["pnpm run release:ci"]
        AgentSkill[".agents/skills/release-openspec/SKILL.md"]
        PackCheck["scripts/pack-version-check.mjs"]
    end

    Step1 --> CmdChangeset
    Step2 --> WorkflowFile
    WorkflowFile --> ActionChangesets
    Step3 --> ScriptRelease
    ScriptRelease --> PackCheck
    Step4 --> AgentSkill
```

Sources: [.github/workflows/release-prepare.yml:1-61](), [.agents/skills/release-openspec/SKILL.md:1-10](), [package.json:57-60]()

---

## Release Lifecycle Table

| Step                   | Actor          | Action                          | Outcome / Artifact               |
|------------------------|----------------|---------------------------------|---------------------------------|
| 1. Create Changeset     | Developer      | Run `pnpm changeset`            | `.changeset/*.md` file           |
| 2. Include in PR        | Developer      | Commit changeset with code      | Feature/fix PR with changeset    |
| 3. Merge to `main`      | Maintainer     | Merge feature PR                | Changeset lands on `main`        |
| 4. Version Packages PR  | CI (GitHub)    | `changesets/action` aggregates  | "Version Packages" PR opened     |
| 5. Merge Version PR     | Maintainer     | Merge Version Packages PR       | `package.json` version bumped    |
| 6. Compose Release      | CI (GitHub)    | `pnpm run release:ci` script    | npm publish & GitHub Release     |

Sources: [.github/workflows/release-prepare.yml:48-60](), [package.json:57-60](), [.changeset/README.md:13-21]()

---

## Creating Changesets

### Running the Command

Developers create changesets interactively using:

```bash
pnpm changeset
```

This script is defined in root `package.json` [package.json:57-60]() and invokes the Changesets CLI [.changeset/README.md:5-11]() to prompt for version bump types (`patch`, `minor`, `major`) and descriptive notes. The output Markdown file is saved in the `.changeset/` directory and committed alongside code changes [.changeset/README.md:11]().

Sources: [package.json:57-60](), [.changeset/README.md:5-11]()

### Version Bump Types Explained

| Type    | Description                                  | Example [.changeset/README.md:56-60]() |
|---------|----------------------------------------------|---------|
| **patch**  | Bug fixes, minor improvements                | Fixed crash when config missing |
| **minor**  | Backwards-compatible features or enhancements | Added `--verbose` flag |
| **major**  | Breaking changes or removals                   | Renamed `init` to `setup` |

Sources: [.changeset/README.md:54-61](), [CHANGELOG.md:3-35]()

---

## Publishing Flow

### The Release-Prepare GitHub Actions Workflow

The `.github/workflows/release-prepare.yml` workflow orchestrates the automated release process [.github/workflows/release-prepare.yml:1-70]().

```mermaid
graph TB
    subgraph "ReleasePreparation"["Release Preparation"]
        Trigger["Push to main"]
        AppToken["Generate GitHub App Token"]
        Setup["Setup Node 24 + pnpm"]
        Install["pnpm install --frozen-lockfile"]
    end

    subgraph "ChangesetsLogic"["Changesets Logic"]
        CSAction["changesets/action@ae32849"]
        VersionPR["Create/Update Version PR"]
        ReleaseCI["pnpm run release:ci"]
    end

    subgraph "SafetyGuards"["Safety Guards"]
        PackCheck["check:pack-version"]
    end

    Trigger --> AppToken
    AppToken --> Setup
    Setup --> Install
    Install --> CSAction
    
    CSAction -->|"PR not merged"| VersionPR
    CSAction -->|"PR merged"| ReleaseCI
    ReleaseCI --> PackCheck
```

Sources: [.github/workflows/release-prepare.yml:1-70](), [package.json:54-57]()

### Key Implementation Details

1. **GitHub App Token**: Generated via `actions/create-github-app-token` for authenticated git operations that trigger workflow runs, overcoming limitations where `GITHUB_TOKEN` cannot trigger subsequent workflows [.github/workflows/release-prepare.yml:31-36]().

2. **Node 24 Usage**: Node 24 is specified in CI to ensure availability of npm 11.5.1+ features required for OIDC trusted publishing [.github/workflows/release-prepare.yml:47]().

3. **Version Packages PR**: The `changesets/action` detects pending changesets and maintains a PR titled `chore(release): version packages` [.github/workflows/release-prepare.yml:54-60]().

4. **Release Script (`release:ci`)**: Upon merging the Version PR, executes `pnpm run release:ci`, which runs `check:pack-version` via `scripts/pack-version-check.mjs` before invoking `changeset publish` [scripts/README.md:70-73]().

5. **OIDC Authentication**: OpenSpec utilizes GitHub's OIDC token-based trust system for npm publishing via `id-token: write` permissions, eliminating static tokens [.github/workflows/release-prepare.yml:11-13]().

Sources: [.github/workflows/release-prepare.yml:1-70](), [package.json:54-57](), [scripts/README.md:70-73]()

---

## Beta Prereleases

OpenSpec supports manual beta prereleases triggered via GitHub Actions `workflow_dispatch` on `main` [.github/workflows/release-prepare.yml:79-80](). The pipeline:

1. **Compute Beta Version**: Fetches tags and runs `changeset status` to determine the upcoming stable release version, appending a `-beta.N` suffix [.github/workflows/release-prepare.yml:99-140]().
2. **Publish to npm**: Executes `npm publish --tag beta` under OIDC trust [.github/workflows/release-prepare.yml:150-158]().
3. **Create GitHub Prerelease**: Tags the commit and creates a prerelease-flagged GitHub Release [.github/workflows/release-prepare.yml:160-170]().

Sources: [.github/workflows/release-prepare.yml:79-188]()

---

## Release Agent Skill

The `release-openspec` agent skill implements an automated state machine for auditing release status [.agents/skills/release-openspec/SKILL.md:1-90]().

### Agent Skill: Mapping to Commands and Tools

```mermaid
graph LR
    subgraph "AgentSkillLogic"["Agent Skill Logic"]
        Audit["Perform Release Audit"]
        Decide["Decide Changeset Coverage"]
        Notes["Polish Release Notes"]
    end

    subgraph "GitHubCLI"["GitHub and Git Commands"]
        GhRelease["gh release list"]
        GitLog["git log --first-parent"]
        GhPr["gh pr list"]
        GhNotes["gh api /repos/.../generate-notes"]
    end

    Audit --> GhRelease
    Audit --> GitLog
    Audit --> GhPr
    Notes --> GhNotes
```

Sources: [.agents/skills/release-openspec/SKILL.md:1-28](), [.agents/skills/release-openspec/references/release-notes.md:1-10]()

### Release Audit States

The skill categorizes repository states into conditions such as `missing-tracking`, `awaiting-changeset-review`, `awaiting-version-update`, `awaiting-version-review`, and `ready-to-publish` [.agents/skills/release-openspec/SKILL.md:29-90](). Release notes are formatted according to standards defined in `.agents/skills/release-openspec/references/release-notes.md` [.agents/skills/release-openspec/references/release-notes.md:1-10]().

Sources: [.agents/skills/release-openspec/SKILL.md:29-90](), [.agents/skills/release-openspec/references/release-notes.md:1-10]()

---

## Summary

The OpenSpec release process unifies developer workflows through Changesets with automated CI pipelines, OIDC security, version verification guards, and specialized agent skills.

Sources:
- [package.json:41-58]()
- [.github/workflows/release-prepare.yml:1-192]()
- [.agents/skills/release-openspec/SKILL.md:1-90]()
- [.agents/skills/release-openspec/references/release-notes.md:1-10]()
- [.changeset/README.md:1-97]()
- [scripts/README.md:70-73]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [MAINTAINERS.md](MAINTAINERS.md)
- [docs/community.md](docs/community.md)

</details>



This page outlines the coding standards, commit conventions, PR and issue workflows, CODEOWNERS rules, security policies, and documentation requirements for contributing to OpenSpec. Our codebase enforces strict type safety, modular design, and an AI-native spec-driven development philosophy.

Sources: [.github/CODEOWNERS:1-5](), MAINTAINERS.md:1-24()

---

## Contribution Philosophy & Issue-First Workflow

Every contribution to OpenSpec begins with a GitHub issue. Maintainers and contributors discuss the problem, and upon agreement, execution proceeds via structured pull requests.

- **Issue First**: Open a bug report, feature request, or documentation issue via `.github/ISSUE_TEMPLATE/` templates. Issues are the mandatory gateway for changes, enforced by repository guidelines [.github/ISSUE_TEMPLATE/config.yml:1-10]().
- **Two-PR Feature Workflow**: For substantial features, contributions are split into a proposal-only PR (`openspec/changes/<name>/`) and an implementation PR (`Closes #123`).
- **Tool Agnostic Compatibility**: Code changes must preserve cross-editor and cross-tool compatibility through the adapter and registry patterns.

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-10](), .github/PULL_REQUEST_TEMPLATE.md:1-24()

---

## Development Environment & Build Setup

OpenSpec requires specific runtime and package manager versions:

- **Node.js**: Version `20.19.0` or higher.
- **Package Manager**: `pnpm` (run with `--frozen-lockfile` in CI).
- **Testing**: `vitest` suite.

### Setup Commands

```bash
git clone https://github.com/Fission-AI/OpenSpec.git
cd OpenSpec
pnpm install --frozen-lockfile
pnpm run build
pnpm test
```

The build process emits compiled assets into `dist/` and references `bin/openspec.js` as the primary CLI entrypoint.

Sources: [MAINTAINERS.md:1-24]()

---

## Coding Standards & CLI Startup Optimization

### Commit Conventions

OpenSpec enforces **Conventional Commits** for clear changelog generation and history tracking:

```text
<type>(<scope>): <subject>
```

- `type`: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`
- `scope`: Affected component (e.g., `cli`, `archive`, `config`)
- `subject`: Concise description of the change

### CLI Startup Performance Rule

Editors, coding agents, and user desktops invoke the `openspec` CLI frequently. To maintain low latency, the CLI avoids loading heavy modules during startup.

- **Definitions**: Command names, help text, and option registrations go in `src/cli/index.ts` or `src/cli/commands/<name>.ts`. Do not import heavy libraries (such as `zod`, `yaml`, `tinyglobby`, or `ora`) in definition files.
- **Implementations**: Core command logic resides in `src/commands/<name>.ts` or `src/core/`, dynamically loaded inside command actions using `await import()`.
- **Validation**: The test suite audits imported modules per command and fails if a definition pulls in an implementation module.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

---

## PR and Issue Templates

GitHub issue templates capture precise diagnostic and workflow information:

- **Bug Reports**: Captured via `.github/ISSUE_TEMPLATE/bug_report.yml`, requiring the task goal, actual vs. expected behavior, reproduction steps, OpenSpec version (`openspec --version`), and optional agent traces [.github/ISSUE_TEMPLATE/bug_report.yml:1-88]().
- **Feature Requests**: Captured via `.github/ISSUE_TEMPLATE/feature_request.yml`, focusing on the underlying problem, affected user groups, considered alternatives, and trade-offs [.github/ISSUE_TEMPLATE/feature_request.yml:1-55]().
- **Documentation Issues**: Captured via `.github/ISSUE_TEMPLATE/docs.yml`, specifying the affected document location and expected corrections [.github/ISSUE_TEMPLATE/docs.yml:1-28]().
- **Pull Requests**: Follows [.github/PULL_REQUEST_TEMPLATE.md:1-23]() with verification checklists, changeset requirements, and coding agent attribution.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-88](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-55](), [.github/ISSUE_TEMPLATE/docs.yml:1-28](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

---

## Code Ownership and Review Process

Code ownership rules are enforced through repository configuration in `.github/CODEOWNERS`:

- Default ownership is assigned to `@Fission-AI/openspec-maintainers` [.github/CODEOWNERS:1-2]().
- Documentation changes under `/docs-lab/` are owned by `@TabishB` [.github/CODEOWNERS:4-5]().
- Maintainer rosters and automation roles are tracked in `MAINTAINERS.md` (listing core maintainers Tabish Bidiwale and Clay Good, automation maintainer Alfred, and advisor Hari Krishnan) [MAINTAINERS.md:1-24]().

```mermaid
graph TD
    "PR_Open"["Open Pull Request"] --> "Check_Codeowners"["Evaluate CODEOWNERS"]
    "Check_Codeowners" --> "Assign_Maintainer"["Assign @Fission-AI/openspec-maintainers"]
    "Assign_Maintainer" --> "Review_Code"["Maintainer Review & Verification"]
    "Review_Code" --> "Approve_Merge"["Approval & Merge into main"]
```

Sources: [.github/CODEOWNERS:1-5](), [MAINTAINERS.md:1-24]()

---

## Security Policy and Execution Boundary

Security considerations govern external integrations, shell executions, and telemetry:

- Vulnerabilities must be reported privately via GitHub Security Advisories.
- Shell commands must use argument arrays rather than string interpolation to prevent injection vulnerabilities.
- Telemetry data collection is strictly anonymous and opt-in/opt-out.

```mermaid
graph TD
    "CLI_Invocation"["CLI Input (bin/openspec.js)"] --> "Zod_Validation"["Config & Input Validation"]
    "Zod_Validation" --> "Safe_Execution"["Child Process Execution via Argument Arrays"]
    "Safe_Execution" --> "Telemetry_Opt_Out"["Anonymous Telemetry (OPENSPEC_TELEMETRY)"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-88]()

---

## Testing Requirements and CI Pipeline

All modifications require corresponding unit or integration tests in the mirrored `test/` directory.

- Run tests: `pnpm test`
- Run type check: `pnpm exec tsc --noEmit`
- Run linter: `pnpm lint`

```mermaid
graph TD
    "PR_Merge"["Pull Request Merged"] --> "GitHub_Actions"["CI Workflow (ci.yml)"]
    "GitHub_Actions" --> "Vitest_Suite"["Run pnpm test & Lint"]
    "Vitest_Suite" --> "Vulnerability_Audit"["Run pnpm audit --prod"]
    "Vulnerability_Audit" --> "Changesets_Publish"["Changesets Release Action"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

---

## Documentation Updates Requirement

Any contribution altering CLI options, workflow behavior, configuration schemas, or maintenance roles must update:
- Relevant wiki pages and documentation files in `docs/` or `docs-lab/` [.github/CODEOWNERS:4-5]().
- `MAINTAINERS.md` if maintainer rosters change [MAINTAINERS.md:1-24]().
- A changeset file generated via `pnpm changeset` [.github/PULL_REQUEST_TEMPLATE.md:21-23]().

Sources: [.github/CODEOWNERS:4-5](), [MAINTAINERS.md:1-24](), [.github/PULL_REQUEST_TEMPLATE.md:21-23]()

---

# Natural Language Space to Code Entity Space Diagrams

### Diagram 1: Contributor Lifecycle Mapping to Source Modules

```mermaid
graph TD
    "User_Issue"["GitHub Issue / Natural Language Proposal"] --> "CLI_Definition"["src/cli/index.ts & src/cli/commands/"]
    "CLI_Definition" --> "Dynamic_Import"["Dynamic import() into src/commands/"]
    
    subgraph "Core Engine Execution"
        "Dynamic_Import" --> "Config_Schema"["Zod Validation in src/core/config-schema.ts"]
        "Config_Schema" --> "Workflow_Engine"["Workflow Logic & File System Ops"]
    end

    "Workflow_Engine" --> "Test_Suite"["Test Execution in test/core/"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-88](), [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

### Diagram 2: Command Registry and Startup Module Isolation

```mermaid
graph TD
    "Startup_Command"["openspec command invocation"] --> "Lazy_Load"["Load Definition Only (src/cli/)"]
    "Lazy_Load" --> "Check_Startup_Test"["test/cli-e2e/startup-modules.test.ts"]
    "Check_Startup_Test" --> "Action_Execution"["Execute Implementation via src/commands/"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-23]()

---

# Page: Documentation Website

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/pnpm-workspace-config.test.ts](test/pnpm-workspace-config.test.ts)
- [test/website-preview.test.ts](test/website-preview.test.ts)
- [website/README.md](website/README.md)
- [website/app/docs/[[...slug]]/page.tsx](website/app/docs/[[...slug]]/page.tsx)
- [website/app/docs/layout.tsx](website/app/docs/layout.tsx)
- [website/app/global.css](website/app/global.css)
- [website/app/layout.tsx](website/app/layout.tsx)
- [website/app/llms.txt/route.ts](website/app/llms.txt/route.ts)
- [website/app/sitemap.ts](website/app/sitemap.ts)
- [website/cloudflare/router/worker.js](website/cloudflare/router/worker.js)
- [website/cloudflare/router/wrangler.jsonc](website/cloudflare/router/wrangler.jsonc)
- [website/components/mdx.tsx](website/components/mdx.tsx)
- [website/components/mermaid.tsx](website/components/mermaid.tsx)
- [website/docs.sync.config.mjs](website/docs.sync.config.mjs)
- [website/lib/layout.shared.tsx](website/lib/layout.shared.tsx)
- [website/lib/source.ts](website/lib/source.ts)
- [website/package.json](website/package.json)
- [website/pnpm-lock.yaml](website/pnpm-lock.yaml)
- [website/pnpm-workspace.yaml](website/pnpm-workspace.yaml)
- [website/public/docs/apple-icon.png](website/public/docs/apple-icon.png)
- [website/public/docs/icon-32.png](website/public/docs/icon-32.png)
- [website/public/docs/icon-512.png](website/public/docs/icon-512.png)
- [website/public/docs/openspec-pixel.svg](website/public/docs/openspec-pixel.svg)
- [website/scripts/preview.mjs](website/scripts/preview.mjs)
- [website/source.config.ts](website/source.config.ts)

</details>



This document details the implementation, architecture, and deployment pipelines of the OpenSpec documentation website located in the `website/` directory [website/README.md:1-5](). Built using Fumadocs and Next.js [website/README.md:3](), the site functions as a statically exported portal [website/README.md:3]() hosted on Cloudflare Pages [website/README.md:25-29]() and fronted by a routing Worker [website/README.md:45-50]().

---

## 1. Purpose and Overview

The OpenSpec documentation website presents core specifications, guides, and reference materials for users and contributors [website/README.md:1-3](). It is structured to maintain a single source of truth:
- **Canonical Markdown Sources**: Documentation markdown files reside in the root repository under `docs/` and `docs-lab/` [website/README.md:5]().
- **Automated Mirroring**: A synchronization script copies and transforms these files into `website/content/docs/` prior to build time [website/README.md:5]().
- **Framework Stack**: Powered by `fumadocs-core`, `fumadocs-ui`, `fumadocs-mdx`, and Next.js [website/package.json:16-20]().

Sources: `website/README.md:1-14`

---

## 2. Docs Sync Mechanism

To prevent documentation drift, the website does not store canonical markdown files inside `website/content/docs/`. Instead, `scripts/sync-docs.mjs` mechanically synchronizes them [website/README.md:5,66-70]().

- **Configuration Manifest**: `website/docs.sync.config.mjs` maps source files to published routes, organizing them into sidebar groups and specifying icons [website/README.md:75-87]().
- **Frontmatter Injection**: The sync script automatically extracts titles from leading `# H1` headings, generates descriptions from initial paragraphs, injects `githubSource` frontmatter for edit links, and resolves internal `*.md` references into on-site `/docs/...` paths [website/README.md:81-87]().
- **Manifest Generation**: Generates `content/docs/meta.json` and nested meta files for Fumadocs navigation trees [website/README.md:87]().

```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
    A["CanonicalDocs[\"docs/ and docs-lab/\"]"] --> B["AuthorMarkdownContent"]
  end
  subgraph "CodeEntitySpace"
    B --> C["syncConfig[\"website/docs.sync.config.mjs\"]"]
    C --> D["syncScript[\"scripts/sync-docs.mjs\"]"]
    D --> E["generatedContent[\"website/content/docs/\"]"]
  end

  style A fill:none,stroke:#333,stroke-width:1px
  style B fill:none,stroke:#333,stroke-width:1px
  style C fill:none,stroke:#333,stroke-width:1px
  style D fill:none,stroke:#333,stroke-width:1px
  style E fill:none,stroke:#333,stroke-width:1px
```

Sources: `website/README.md:66-91`, `website/package.json:6-12`

---

## 3. MDX Pipeline and Site Architecture

The site uses the Next.js App Router layout located under `website/app/` [website/README.md:117-122]().

- `website/app/(home)/page.tsx`: The marketing landing page [website/README.md:5,118]().
- `website/app/docs/`: Dynamic catch-all route rendering Fumadocs MDX components [website/README.md:119]().
- `website/source.config.ts`: Fumadocs source collection compiler definition [website/README.md:133]().
- `website/lib/source.ts`: Exposes the source helper and sidebar icon mappings [website/README.md:128]().

The build pipeline compiles MDX content via `fumadocs-mdx` and produces a static export in `out/` using `next build` [website/package.json:9]().

Sources: `website/package.json:6-13`, `website/README.md:113-134`

---

## 4. Static Search Infrastructure

Search functionality runs entirely client-side without a persistent server backend [website/README.md:28]().

- **Build-Time Indexing**: Fumadocs generates a static search index during `pnpm run build` [website/README.md:28]().
- **Orama Engine Integration**: Uses `fumadocs-core/search/client/orama-static` to query prebuilt search blobs.
- **Search Dialog Component**: React components from `fumadocs-ui/components/dialog/search` manage interactive search states and instant query feedback.

Sources: `website/README.md:25-36`

---

## 5. Machine-Readable LLM Indexes (`llms.txt` Routes)

The documentation site provides automated machine-readable access points for AI coding assistants and LLMs [website/README.md:120]().

- **Route Implementation**: Implemented as Next.js dynamic endpoints in `website/app/llms.txt/route.ts` and related routes [website/README.md:120]().
- **Index Generation**: Relies on `llms(source).index()` from `fumadocs-core/source` to output markdown representations of documentation trees [website/README.md:120]().

Sources: `website/README.md:120`

---

## 6. Cloudflare Pages and Router Worker

The static export residing in `out/` is deployed to Cloudflare Pages [website/README.md:3-5](). Because the main public root `openspec.dev` is managed separately, a Cloudflare Worker proxies documentation traffic [website/README.md:45-50]().

- **Worker Implementation**: `website/cloudflare/router/worker.js` intercepts requests for `/docs`, `/_next/`, `/api/search`, and `/llms*`, forwarding them to `https://openspec-docs.pages.dev` [website/cloudflare/router/worker.js:19-86]().
- **Wrangler Configuration**: `website/cloudflare/router/wrangler.jsonc` specifies domain routing patterns for `openspec.dev/docs*` and related paths [website/cloudflare/router/wrangler.jsonc:1-15]().

```mermaid
flowchart TD
  subgraph "NaturalLanguageSpace"
    A["UserRequestDocs"] --> B["AccessPublicDomainRoute"]
  end
  subgraph "CodeEntitySpace"
    B --> C["workerScript[\"website/cloudflare/router/worker.js\"]"]
    C --> D["wranglerConfig[\"website/cloudflare/router/wrangler.jsonc\"]"]
    D --> E["pagesUpstream[\"https://openspec-docs.pages.dev\"]"]
  end

  style A fill:none,stroke:#333,stroke-width:1px
  style B fill:none,stroke:#333,stroke-width:1px
  style C fill:none,stroke:#333,stroke-width:1px
  style D fill:none,stroke:#333,stroke-width:1px
  style E fill:none,stroke:#333,stroke-width:1px
```

Sources: `website/cloudflare/router/worker.js:1-89`, `website/cloudflare/router/wrangler.jsonc:1-17`, `website/README.md:45-57`

---

## 7. Integration with OpenSpec `.agents` Doc-Writing Skills

Authoring workflows utilize `.agents` skills to ensure that documentation conforms to repository standards:
- **write-openspec-docs**: Skill configuration for full documentation production workflows.
- **draft-openspec-docs** and **verify-openspec-docs**: Provide structural validation and prompt guidelines for maintaining documentation consistency.

Sources: `website/README.md:1-5`

---

## 8. Package Management and Build Environment

The `website/` directory maintains an isolated dependency tree managed via pnpm [website/package.json:1-35]().

- **Workspace Isolation**: `website/pnpm-workspace.yaml` governs build rules and dependency resolution specifically for the website subtree [test/pnpm-workspace-config.test.ts:39-55]().
- **Preview Utility**: `website/scripts/preview.mjs` provides a dependency-free static preview server replicating Cloudflare Pages routing locally [test/pnpm-workspace-config.test.ts:57-68]().

Sources: `website/package.json:1-35`, `website/pnpm-workspace.yaml:1-19`, `test/pnpm-workspace-config.test.ts:39-87`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-lab/customize/project-config.md](docs-lab/customize/project-config.md)
- [docs-lab/reference/configuration/change-metadata.md](docs-lab/reference/configuration/change-metadata.md)
- [docs-lab/reference/configuration/config-json.md](docs-lab/reference/configuration/config-json.md)
- [docs-lab/reference/configuration/config-yaml.md](docs-lab/reference/configuration/config-yaml.md)
- [docs-lab/reference/configuration/index.md](docs-lab/reference/configuration/index.md)
- [docs-lab/reference/glossary.md](docs-lab/reference/glossary.md)
- [docs/README.md](docs/README.md)
- [docs/concepts.md](docs/concepts.md)
- [docs/examples.md](docs/examples.md)
- [docs/explore.md](docs/explore.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/migration-guide.md](docs/migration-guide.md)
- [docs/opsx.md](docs/opsx.md)
- [docs/overview.md](docs/overview.md)
- [docs/workflows.md](docs/workflows.md)
- [openspec/specs/config-loading/spec.md](openspec/specs/config-loading/spec.md)
- [src/core/config-prompts.ts](src/core/config-prompts.ts)
- [src/core/project-config.ts](src/core/project-config.ts)
- [src/utils/change-metadata.ts](src/utils/change-metadata.ts)
- [src/utils/change-utils.ts](src/utils/change-utils.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [test/commands/validate-unparseable-config.test.ts](test/commands/validate-unparseable-config.test.ts)
- [test/core/config-prompts.test.ts](test/core/config-prompts.test.ts)
- [test/core/project-config.test.ts](test/core/project-config.test.ts)
- [test/core/validation.unknown-metadata-keys.test.ts](test/core/validation.unknown-metadata-keys.test.ts)
- [test/explore-docs-claims.test.ts](test/explore-docs-claims.test.ts)
- [test/utils/change-metadata.test.ts](test/utils/change-metadata.test.ts)
- [test/utils/change-utils.test.ts](test/utils/change-utils.test.ts)

</details>



## Purpose and Scope
This wiki page defines codebase-specific terms, jargon, abbreviations, and architectural concepts used throughout the OpenSpec codebase (`https://github.com/Fission-AI/OpenSpec`). It bridges the gap between natural language workflow descriptions and concrete implementation files, classes, and functions.

---

## Core Architectural Terms

### OPSX (OpenSpec eXperience)
The action-based workflow system that replaces legacy rigid phase-locked workflows with fluid, incremental commands driven by AI slash commands and skills [docs/opsx.md:5-10]().
- **Philosophy:** Instead of a linear progression (Plan → Implement → Done), OPSX promotes actions like proposing, applying, updating, syncing, and archiving that can be executed in any supported order [docs/opsx.md:48-55]().
- **Implementation:** Workflows and profiles are defined in core configuration and shared constants [docs/opsx.md:68]().
- **Runtime Logic:** Utilizes an artifact graph engine that tracks dependencies and states of change artifacts (`proposal.md`, `specs/`, `design.md`, `tasks.md`) to compute readiness [docs/opsx.md:52-54]().

Sources: [docs/opsx.md:5-55](), [docs/workflows.md:5-28]()

### Artifact Graph & State Machine
The dependency graph engine responsible for parsing change contexts, evaluating artifact statuses, performing topological sorting, and determining unlock detection for progressive task execution [docs/opsx.md:52-54]().
- **States:** Artifacts and requirements transition through lifecycle states determining readiness.
- **Usage:** Drives sequencing in workflows, verifying prerequisites before operations proceed.

Sources: [docs/opsx.md:52-54]()

### Skill vs. Command
- **Skill:** A higher-level AI capability encapsulated as a skill file (`SKILL.md`), including prompt templates and YAML frontmatter [docs/migration-guide.md:50](). Cross-editor compatible agent capabilities.
- **Command:** Tool-specific slash commands or prompt files (`.md`, `.prompt`, `.toml`) tailored to specific AI assistant interfaces [docs/migration-guide.md:42-51]().
- **Command Adapter:** The interface and registry system managing generation and adaptation of commands across supported AI tools [docs/migration-guide.md:44-51]().

Sources: [docs/migration-guide.md:42-51]()

### Delta Spec
A partial specification file containing only additions, modifications, removals, or renamings relative to main system specs [docs/concepts.md:24](). Delta specs reside within a change folder's `specs/` directory and are merged into main specs during archiving [docs/workflows.md:85-94]().

Sources: [docs/concepts.md:24](), [docs/workflows.md:85-94]()

### Change Metadata (`.openspec.yaml`)
Structured YAML configuration stored in each change directory [src/utils/change-metadata.ts:13-14](). It defines the workflow `schema`, creation date, `initiative` links, `skip_specs` flags, and arbitrary tool/team `x-*` extension keys [src/utils/change-metadata.ts:18-26](). Unrecognized keys are stripped by Zod schemas or trigger warnings during validation [src/utils/change-metadata.ts:33-46]().

Sources: [src/utils/change-metadata.ts:13-46]()

### Project Configuration (`openspec/config.yaml`)
Project-level configuration validated via `ProjectConfigSchema` [src/core/project-config.ts:34-88](). Defines project defaults, custom schemas, in-jected `context`, per-artifact rules, and operation-specific guidance [src/core/project-config.ts:34-88](). Unrecognized fields or malformed blocks are parsed resiliently with warnings [src/core/project-config.ts:123-183]().

Sources: [src/core/project-config.ts:34-183]()

### Profile & Delivery Mode
- **Profile:** Defines a named collection of workflows and capabilities installed by `openspec init` (e.g., `core` vs `custom`) [docs/opsx.md:68]().
- **Delivery Mode:** Specifies whether OpenSpec installs workflows as `skills`, `commands`, or `both`.

Sources: [docs/opsx.md:68]()

### Store & Workset
- **Store:** A standalone OpenSpec repository registered globally on a machine, enabling shared specifications and cross-root references.
- **Workset:** A personal, local working copy aggregating specific project roots and changes into a `.code-workspace` file for IDE usage.

Sources: [docs/README.md:92-98]()

---

## Natural Language to Code Entity Mapping

### Diagram 1: Workflow Setup and Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserInit["User runs openspec init"]
        UserUpdate["User runs openspec update"]
        AgentSlash["AI Agent invokes /opsx:propose"]
    end

    subgraph "CodeEntitySpace"
        InitCmd["InitCommand src/core/init.ts"]
        UpdateCmd["UpdateCommand src/core/update.ts"]
        Registry["CommandAdapterRegistry"]
        GenSkills["generateSkillContent"]
        SkillFile["SKILL.md files"]

        UserInit --> InitCmd
        UserUpdate --> UpdateCmd
        InitCmd --> Registry
        UpdateCmd --> Registry
        Registry --> GenSkills
        GenSkills --> SkillFile
        AgentSlash --> SkillFile
    end
```
Sources: [src/utils/index.ts:1-27](), [docs/workflows.md:60-98]()

### Diagram 2: Store and Root Resolution Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Store["Registered OpenSpec Store"]
        LocalRoot["Local OpenSpec Root folder"]
        StoreRef["Store reference in config.yaml"]
    end

    subgraph "CodeEntitySpace"
        ConfigYaml["openspec/config.yaml"]
        ProjectConfig["ProjectConfigSchema src/core/project-config.ts"]
        StorePointer["store key in config.yaml"]

        LocalRoot --> ConfigYaml
        ConfigYaml --> ProjectConfig
        ProjectConfig --> StorePointer
        StoreRef --> ConfigYaml
    end
```
Sources: [src/core/project-config.ts:34-88](), [src/utils/change-metadata.ts:1-20]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Delta Spec** | Spec file fragment inside a change representing delta operations (`ADDED`, `MODIFIED`, `REMOVED`, `RENAMED`). | `src/core/specs-apply.ts` |
| **Profile** | Named configuration setting active workflows (e.g., `core`, `custom`). | `src/core/project-config.ts` |
| **Extension Key** | Top-level metadata key prefixed with `x-` in `.openspec.yaml` reserved for custom tools. | `src/utils/change-metadata.ts:26-30` |
| **Semantic Merge** | Algorithmic integration of delta specs into main specs preserving operation sequence and scenarios. | `src/core/specs-apply.ts` |
| **Kebab ID** | Standardized naming convention enforced for change names and identifiers. | `src/utils/change-utils.ts:67-107` |

Sources: [src/utils/change-metadata.ts:26-46](), [src/utils/change-utils.ts:67-107](), [src/core/project-config.ts:34-88]()

---

## Key Files and Functions

### `readProjectConfig` / `ProjectConfigSchema`
- **Location:** `src/core/project-config.ts:34-88`
- **Responsibilities:** Parses and validates project configuration files (`config.yaml`), enforcing types for schemas, context, rules, and operation guidance using Zod [src/core/project-config.ts:21-34]().

Sources: [src/core/project-config.ts:21-88]()

### `validateChangeName`
- **Location:** `src/utils/change-utils.ts:67-107`
- **Responsibilities:** Validates change names against kebab-case grammatical rules, bounding length and rejecting invalid characters [src/utils/change-utils.ts:67-107]().

Sources: [src/utils/change-utils.ts:67-107]()

### `readChangeMetadata` / `writeChangeMetadata`
- **Location:** `src/utils/change-metadata.ts:145-189`
- **Responsibilities:** Serializes, parses, and validates `.openspec.yaml` change metadata files using `ChangeMetadataSchema` [src/utils/change-metadata.ts:145-189]().

Sources: [src/utils/change-metadata.ts:145-189]()

### `ArchiveCommand`
- **Location:** `src/core/archive.ts`
- **Responsibilities:** Validates task completion checkboxes in `tasks.md`, merges delta specs into main specs, and moves change folders to the archive with date prefixes.

Sources: [docs/workflows.md:81-96]()

### `MarkdownParser`
- **Location:** `src/core/parsers/markdown-parser.ts`
- **Responsibilities:** Parses markdown documents into section trees, extracting requirements, scenarios, and delta blocks while masking code fences.

Sources: [src/utils/index.ts:1-27]()

Sources: [src/utils/change-metadata.ts:1-46](), [src/core/project-config.ts:34-88](), [src/utils/change-utils.ts:67-107]()