<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 1 Overview · fetched 2026-11-19 -->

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

