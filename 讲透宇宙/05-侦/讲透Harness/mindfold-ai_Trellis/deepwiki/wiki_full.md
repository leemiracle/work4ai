# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/scripts/common/workflow_phase.py](.trellis/scripts/common/workflow_phase.py)
- [.trellis/tasks/archive/2026-03/03-04-init-download-ux/prd.md](.trellis/tasks/archive/2026-03/03-04-init-download-ux/prd.md)
- [.trellis/tasks/archive/2026-03/03-04-init-download-ux/task.json](.trellis/tasks/archive/2026-03/03-04-init-download-ux/task.json)
- [.trellis/tasks/archive/2026-03/03-04-update-skip-spec/task.json](.trellis/tasks/archive/2026-03/03-04-update-skip-spec/task.json)
- [COPYRIGHT](COPYRIGHT)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/feishu-group-qr.jpg](assets/feishu-group-qr.jpg)
- [assets/trellis-demo-zh.gif](assets/trellis-demo-zh.gif)
- [assets/trellis-demo.gif](assets/trellis-demo.gif)
- [assets/wx_link11.jpg](assets/wx_link11.jpg)
- [assets/wx_link6.jpg](assets/wx_link6.jpg)
- [assets/wx_link7.jpg](assets/wx_link7.jpg)
- [package.json](package.json)
- [packages/cli/src/templates/shared-hooks/index.ts](packages/cli/src/templates/shared-hooks/index.ts)
- [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py](packages/cli/src/templates/trellis/scripts/common/workflow_phase.py)
- [packages/cli/test/registry-invariants.test.ts](packages/cli/test/registry-invariants.test.ts)
- [packages/cli/test/templates/shared-hooks.test.ts](packages/cli/test/templates/shared-hooks.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



Trellis is an out-of-the-box engineering framework for AI coding. While AI writes code rapidly, it often lacks project-specific context, architectural memory, and disciplined workflows required for professional software engineering. Trellis addresses this gap by persisting specs, tasks, and project memory directly into your repository, ensuring any coding agent adheres to your team's engineering standards [README.md:10-12]().

The framework supports over 22 AI coding platforms—including Claude Code, Cursor, OpenCode, Gemini, Oh My Pi, and Trae—bridging natural language developer intent to automated code generation across diverse AI tools [README.md:47-48](), [.trellis/spec/cli/backend/platform-integration.md:3]().

---

### High-Level Architecture

Trellis is delivered as a TypeScript-based CLI tool (`@mindfoldhq/trellis`) that manages a `.trellis/` directory within your project. This directory is the **Single Source of Truth (SoT)** containing essential artifacts that drive AI-powered coding workflows.

| Component | Directory | Purpose |
|---|---|---|
| **Auto-injected Specs** | `.trellis/spec/` | Captures scoped coding conventions and architectural standards automatically injected into AI sessions [README.md:43](). |
| **Task-Centered Workflow** | `.trellis/tasks/` | Maintains PRDs, implementation & review context, and tracks task status [README.md:44](). |
| **Project Memory** | `.trellis/workspace/` | Per-developer session journals preserving work context across AI sessions [README.md:45](). |
| **Multi-Platform Setup** | `.claude/`, `.cursor/`, etc. | Platform-specific generated commands, hooks, and configs for 22+ AI coding platforms [README.md:47](). |
| **Shared Skills Layer** | `.agents/skills/` | Reusable AI capabilities standardized via the `agentskills.io` format, shared across platforms [.trellis/workspace/taosu/journal-4.md:107-108](). |

Sources: [README.md:41-48](), [README_CN.md:41-48](), [.trellis/workspace/taosu/journal-4.md:107-114]()

---

### System Workflow: From Natural Language to Code Entities

Trellis maps developer's natural language instructions into concrete code entities and project state through a combination of CLI commands, AI agent scripts, and repository files.

Title: Developer Intent to System Interaction Diagram
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["`trellis init -u <user>`"]
        TaskPRD["`trellis-brainstorm` (Generates `prd.md`)"]
        FinishCmd["`/trellis:finish-work` (Archives Task)"]
    end

    subgraph "CodeEntitySpace"
        CLIInit["packages/cli/src/commands/init.ts"]
        TaskScript["`.trellis/scripts/task.py`"]
        UpdateSpecSkill["`trellis-update-spec` Skill"]
        FinishWorkCommand["`.claude/commands/trellis/finish-work.md` (Platform Skill)"]
    end

    subgraph "FilesystemState"
        TaskJSON["`.trellis/tasks/{MM-DD-name}/task.json`"]
        JournalMD["`.trellis/workspace/<user>/journal-N.md`"]
        SpecDir["`.trellis/spec/`"]
    end

    UserIntent -->|Bootstrap & Init| CLIInit
    TaskPRD -->|Executes| TaskScript
    TaskScript -->|Updates state| TaskJSON
    FinishCmd -->|Triggers| FinishWorkCommand
    FinishWorkCommand -->|Calls| TaskScript
    FinishWorkCommand -->|Calls| UpdateSpecSkill
    UpdateSpecSkill -->|Updates specs| SpecDir
    TaskScript -->|Appends session logs| JournalMD
```

This flow shows how explicit user commands and AI sub-agents update and consume persistent task and spec data, maintaining developer and project context transparently across sessions.

Sources: [README.md:54-85](), [README_CN.md:54-85](), [.trellis/workspace/taosu/journal-3.md:95-99](), [.trellis/workspace/taosu/journal-4.md:28-34]()

---

### Multi-Platform Integration Bridge

Trellis dynamically generates platform-specific configuration, commands, hooks, and skills to bridge its SoT with AI coding platform environments. This is configured via TypeScript registries and Python scripts that inject task, workspace, and spec context.

Title: Multi-Platform Integration Bridge
```mermaid
graph LR
    subgraph "TrellisCore"
        TaskScript["`.trellis/scripts/task.py`"]
        AIToolsRegistry["`packages/cli/src/types/ai-tools.ts`"]
        PLATFORM_FUNCTIONS["`packages/cli/src/configurators/index.ts`"]
        WorkflowPhaseScript["`packages/cli/src/templates/trellis/scripts/common/workflow_phase.py`"]
    end

    subgraph "PlatformEntryPoints"
        ClaudeHook["`.claude/hooks/session-start.py`"]
        CursorRules["`.cursorrules`"]
        OpenCodePlugin["`.opencode/plugin/session-start.js`"]
        CodexAgents["`.codex/agents/trellis.toml`"]
        GeminiHook["`.gemini/hooks/inject-workflow-state.py`"]
        TraeHooks["`.trae/hooks.json`"]
        KiroAgent["`kiro/agents/trellis.json`"]
    end

    AIToolsRegistry -->|Metadata defines| ClaudeHook
    AIToolsRegistry -->|Metadata defines| CursorRules
    AIToolsRegistry -->|Metadata defines| OpenCodePlugin
    AIToolsRegistry -->|Metadata defines| CodexAgents
    AIToolsRegistry -->|Metadata defines| KiroAgent
    
    PLATFORM_FUNCTIONS -->|Populates config| ClaudeHook
    PLATFORM_FUNCTIONS -->|Populates config| CursorRules
    PLATFORM_FUNCTIONS -->|Populates config| OpenCodePlugin
    PLATFORM_FUNCTIONS -->|Populates config| CodexAgents
    PLATFORM_FUNCTIONS -->|Populates config| TraeHooks
    PLATFORM_FUNCTIONS -->|Populates config| KiroAgent
    
    TaskScript -->|Supplies task/session state| ClaudeHook
    TaskScript -->|Supplies task/session state| CodexAgents
    WorkflowPhaseScript -->|Extracts workflow state| GeminiHook
    WorkflowPhaseScript -->|Extracts workflow state| KiroAgent
```

Here, `packages/cli/src/types/ai-tools.ts` defines AI tool metadata, `packages/cli/src/configurators/index.ts` directs how to generate per-platform files, and Python scripts like `task.py` and `workflow_phase.py` handle runtime task state and workflow extraction to inject context properly [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-192]().

Sources: [.trellis/spec/cli/backend/platform-integration.md:9-19](), [packages/cli/test/registry-invariants.test.ts:94-197](), [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-192](), [.trellis/workspace/taosu/journal-4.md:107-114]()

---

### Repository Organization

The Trellis repository is a pnpm-managed monorepo containing two primary packages: the CLI tool and the core SDK. This arrangement supports modular development and streamlined CI/CD workflows.

Title: Repository Structure Diagram
```mermaid
graph TD
    Root["Trellis Repository Root"]
    Packages["packages/"]
    CLI["packages/cli (@mindfoldhq/trellis)"]
    Core["packages/core (@mindfoldhq/trellis-core)"]
    
    Root --> Packages
    Packages --> CLI
    Packages --> Core
    
    subgraph "CLI Package Internals"
        SrcCLI["packages/cli/src/"]
        Templates["packages/cli/src/templates/"]
        Migrations["packages/cli/src/migrations/"]
        Configurators["packages/cli/src/configurators/"]
    end
    
    subgraph "Core SDK Internals"
        SrcCore["packages/core/src/"]
        Channel["packages/core/src/channel/"]
        Mem["packages/core/src/mem/"]
        Task["packages/core/src/task/"]
    end

    CLI --> SrcCLI
    SrcCLI --> Templates
    SrcCLI --> Migrations
    SrcCLI --> Configurators

    Core --> SrcCore
    SrcCore --> Channel
    SrcCore --> Mem
    SrcCore --> Task
```

- The **CLI package** (`packages/cli`) provides the primary user interface, command structure, platform configurators, and template systems.
- The **Core SDK** (`packages/core`) implements fundamental primitives such as event-sourced channels, memory management, and task APIs.

Sources: [package.json:1-22](), [.trellis/spec/cli/backend/platform-integration.md:7-21]()

---

### Key Features

- **Task-Centered Workflow**  
  Trellis maintains stateful task tracking stored persistently in `.trellis/tasks/` rather than ephemeral sessions, enabling structured development, review, and traceability [README.md:44]().

- **4-Phase Execution Loop**  
  The standardized phases are Plan (`trellis-brainstorm` producing PRDs), Implement (`trellis-implement` coding), Verify (`trellis-check` linting/testing), and Finish (`trellis-update-spec` updating specs and archives). Each is automated and lifecycle-managed [README.md:80-85]().

- **Auto-Injected Specs**  
  Coding standards in `.trellis/spec/` are automatically included in AI prompts, eliminating repetitive specification and improving consistency [README.md:43]().

- **Project Memory**  
  Per-developer journals in `.trellis/workspace/` preserve previous session context, enabling smarter AI interactions over time [README.md:45]().

- **Multi-Platform Portability**  
  Trellis supports a broad range of AI coding platforms with platform-specific adapters and config directories, allowing unified workflows across tools [README.md:47](), [.trellis/spec/cli/backend/platform-integration.md:3]().

- **Skills and Slash Commands**  
  Reusable AI command patterns and skills standardize developer interactions, e.g., `/trellis:start`, `/trellis:finish-work` [README.md:69-76]().

Sources: [README.md:39-48](), [README.md:78-86](), [README_CN.md:39-48](), [README_CN.md:78-86]()

---

### Navigation

To explore Trellis in detail, see these child wiki pages:

- **[Getting Started](#1.1)** – Install the CLI, run `trellis init`, choose platforms, and understand `.trellis/` layout [README.md:54-67]().
- **[Core Concepts and Terminology](#1.2)** – Explanation of Specs, Tasks, Journals, Workflows, Skills, Lifecycle Hooks, and the Single Source of Truth model [README.md:78-86]().
- **[CLI Architecture](#2)** – The TypeScript CLI internals, build pipeline, command structure, and platform configurators [.trellis/spec/cli/backend/platform-integration.md:7-21]().
- **[Task Management System](#3)** – Python task lifecycle, session scripts, workflow state machine, and multi-agent execution details [packages/cli/src/templates/trellis/workflow.md:40-72]().
- **[Platform Integration Layer](#4)** – Platform-specific hook systems, adapters, and command/agent structures [.trellis/spec/cli/backend/platform-integration.md:1-67]().
- **[Skills and Slash Commands](#5)** – Skill system, built-in commands, marketplace, and templates [.trellis/workspace/taosu/journal-4.md:10-35]().
- **[Spec System and Coding Guidelines](#6)** – Spec organization, coding standards, unit tests, and AI thinking guides [packages/cli/src/templates/trellis/workflow.md:27-39]().
- **[Core SDK (@mindfoldhq/trellis-core)](#9)** – Event-sourced channel store and task API references [package.json:6-13]().

Sources: [README.md:15-32](), [package.json:6-22](), [.trellis/spec/cli/backend/platform-integration.md:7-21]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/config.yaml](.trellis/config.yaml)
- [.trellis/scripts/common/config.py](.trellis/scripts/common/config.py)
- [.trellis/scripts/common/git_context.py](.trellis/scripts/common/git_context.py)
- [.trellis/scripts/common/trellis_config.py](.trellis/scripts/common/trellis_config.py)
- [packages/cli/src/cli/index.ts](packages/cli/src/cli/index.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/commands/update.ts](packages/cli/src/commands/update.ts)
- [packages/cli/src/configurators/codex.ts](packages/cli/src/configurators/codex.ts)
- [packages/cli/src/configurators/index.ts](packages/cli/src/configurators/index.ts)
- [packages/cli/src/configurators/shared.ts](packages/cli/src/configurators/shared.ts)
- [packages/cli/src/configurators/zcode.ts](packages/cli/src/configurators/zcode.ts)
- [packages/cli/src/templates/opencode/package.json](packages/cli/src/templates/opencode/package.json)
- [packages/cli/src/templates/trellis/config.yaml](packages/cli/src/templates/trellis/config.yaml)
- [packages/cli/src/templates/trellis/scripts/common/config.py](packages/cli/src/templates/trellis/scripts/common/config.py)
- [packages/cli/src/templates/trellis/scripts/common/git_context.py](packages/cli/src/templates/trellis/scripts/common/git_context.py)
- [packages/cli/src/templates/trellis/scripts/common/trellis_config.py](packages/cli/src/templates/trellis/scripts/common/trellis_config.py)
- [packages/cli/src/types/ai-tools.ts](packages/cli/src/types/ai-tools.ts)
- [packages/cli/src/utils/template-hash.ts](packages/cli/src/utils/template-hash.ts)
- [packages/cli/test/commands/init-internals.test.ts](packages/cli/test/commands/init-internals.test.ts)
- [packages/cli/test/commands/init.integration.test.ts](packages/cli/test/commands/init.integration.test.ts)
- [packages/cli/test/commands/update.integration.test.ts](packages/cli/test/commands/update.integration.test.ts)
- [packages/cli/test/configurators/index.test.ts](packages/cli/test/configurators/index.test.ts)
- [packages/cli/test/configurators/platforms.test.ts](packages/cli/test/configurators/platforms.test.ts)
- [packages/cli/test/configurators/shared.test.ts](packages/cli/test/configurators/shared.test.ts)
- [packages/cli/test/utils/template-hash.test.ts](packages/cli/test/utils/template-hash.test.ts)

</details>



This guide provides step-by-step instructions for installing the Trellis CLI, running `trellis init` to bootstrap a project, selecting AI platforms, and understanding the resulting `.trellis/` directory structure. Trellis acts as a **single source of truth** for AI coding workflows by embedding project specs, task definitions, and platform configurations into your repository, enabling consistent AI-driven development sessions [README.md:10-12](), [README_CN.md:10-12]().

---

## Installation

Trellis CLI is distributed as a global npm package that orchestrates AI tool integration and task workflows:

```bash
# Install Trellis CLI globally
npm install -g @mindfoldhq/trellis@latest
```

### Prerequisites

- **Node.js** ≥ 18 is required to run the CLI [README.md:51-51]().
- **Python** ≥ 3.9 is needed since Trellis relies on Python scripts for tasks, hooks, and workflow management [README.md:52-52]().

The CLI automatically detects the appropriate Python command by probing known candidates per platform via `resolveSupportedPython()`: on Windows (`win32`) it tries `"python"`, `"python3"`, and `"py -3"`, and on other platforms it tries `"python3"` and `"python"` in order [packages/cli/src/commands/init.ts:174-211](). This routine calls `detectPythonVersion()` and verifies versions using `isSupportedPythonVersion()` [packages/cli/src/commands/init.ts:93-124]().  

You can override the Python command by setting the environment variable `TRELLIS_PYTHON_CMD`. To skip the Python version check (useful in restricted sandbox environments that block process spawning), set `TRELLIS_SKIP_PYTHON_CHECK=1` [packages/cli/src/commands/init.ts:126-160](), [packages/cli/src/configurators/shared.ts:37-47]().

Sources:
- [packages/cli/src/commands/init.ts:93-211]()
- [packages/cli/src/configurators/shared.ts:37-47]()
- [README.md:10-58]()

---

## Initializing a Project with `trellis init`

Running `trellis init` bootstraps Trellis inside your project directory. It performs several coordinated actions:

- **Detects project type** using heuristics in `detectProjectType()` and checks for monorepo layout with `detectMonorepo()` to tailor the workflow structure appropriately [packages/cli/src/commands/init.ts:33-38]().
- **Discover platforms** to setup, either from default checked platforms or from explicit CLI flags [packages/cli/src/cli/index.ts:71-136]().
- **Detects and locks Python command** via `resolveSupportedPython()` to ensure platform-dependent scripts run correctly [packages/cli/src/commands/init.ts:192-211]().
- **Creates the core Trellis directory structure** including `.trellis/spec/`, `.trellis/tasks/`, `.trellis/workspace/`, along with platform-specific subdirectories like `.claude/`, `.cursor/` etc. [packages/cli/src/commands/init.ts:8-38](), [packages/cli/test/commands/init.integration.test.ts:89-114]().
- **Adds `.gitattributes`** enforcing a `merge=union` rule for journal markdown files to prevent merge conflicts [packages/cli/test/commands/init.integration.test.ts:150-161]().
- **Adds bootstrap and onboarding tasks** to guide initial users through basic setup and onboarding workflows [packages/cli/src/commands/init.ts:20-31](), [packages/cli/test/commands/init.integration.test.ts:111-130]().

### Basic Usage

```bash
# Set developer identity name (for scoped journals)
trellis init -u your-name
```

### Platform Selection

You can specify AI coding platforms to enable on init using flags. Each selected platform corresponds to a directory containing commands, hooks, skills, and other integration files defined in `AI_TOOLS` [packages/cli/src/types/ai-tools.ts:181-236]():

| CLI Flag | Platform      | Config Directory     |
| -------- | ------------- | -------------------- |
| `--claude` | Claude Code  | `.claude/`           |
| `--cursor` | Cursor       | `.cursor/`           |
| `--opencode` | OpenCode   | `.opencode/`         |
| `--codex` | Codex        | `.codex/` and `.agents/skills/` |
| `--gemini` | Gemini CLI  | `.gemini/`           |
| `--devin` | Devin (formerly Windsurf) | `.devin/`     |
| `--copilot` | GitHub Copilot | `.github/copilot/` |
| `--trae` | Trae IDE     | `.trae/`             |
| `--omp` | Oh My Pi      | `.omp/`              |
| `--kilo` | Kilo CLI     | `.kilo/`             |
| `--kiro` | Kiro Code   | `.kiro/`              |
| `--qoder` | Qoder        | `.qoder/`            |
| `--codebuddy` | CodeBuddy | `.codebuddy/`         |
| `--pi` | Pi Agent      | `.pi/`               |
| `--grok` | Grok Build  | `.grok/`              |
| `--kimi` | Kimi Code   | `.kimi-code/`         |
| `--snow` | Snow CLI    | `.snow/`              |

If no platform flags are provided, Trellis activates default platforms: Cursor and Claude Code [packages/cli/src/types/ai-tools.ts:181-236](), [packages/cli/src/cli/index.ts:71-136]().

Sources:
- [packages/cli/src/commands/init.ts:33-38]()
- [packages/cli/src/cli/index.ts:71-136]()
- [packages/cli/src/types/ai-tools.ts:181-236]()
- [packages/cli/test/commands/init.integration.test.ts:89-161]()

---

### Initialization Data Flow

Below is a detailed data flow mapping the `trellis init` command from user action through the core implementation (`init()`) to resulting directory state and the domain concepts it represents.

```mermaid
graph TD
  A["User runs 'trellis init'"] --> B["init() in packages/cli/src/commands/init.ts"]
  B --> C["detectProjectType(), detectMonorepo() in project-detector.ts"]
  B --> D["Platform functions from PLATFORM_FUNCTIONS registry in configurators/index.ts"]
  D --> E["createWorkflowStructure() in configurators/workflow.js to scaffold workflow directory"]
  E --> F["Write baseline specs, bootstrap tasks, and initialize hashes via template-hash.ts"]
  F --> G["Create '.trellis/' with core directories and files"]
  G --> H["Write platform-specific config dirs (.claude/, .cursor/, etc.) via writeTemplateMap()"]

  subgraph Natural_Language_Space
    I["User's natural language intent: 'Describe feature', 'Define standards'"]
  end
  subgraph Code_Entity_Space
    K[".trellis/spec/ - documentation of specs"]
    L[".trellis/tasks/ - task.json, PRD docs, task states"]
    M[".trellis/workspace/ - developer journaling and session memory"]
  end

  I -.->K
  I -.->L
  I -.->M
  H --> L
  F --> M
```

Sources:
- [packages/cli/src/commands/init.ts:8-38]()
- [packages/cli/src/configurators/index.ts:59-111]()
- [packages/cli/src/utils/template-hash.ts:1-35]()

---

## The `.trellis/` Directory Structure

When `trellis init` runs, it creates a `.trellis/` directory at the root of your project. This directory acts as the **Single Source of Truth** for your AI development workflows.

Below is a breakdown of the main subdirectories and files and their roles:

| Path                     | Purpose                                                     | Details & Implementation Notes                                      |
|--------------------------|-------------------------------------------------------------|--------------------------------------------------------------------|
| `.trellis/spec/`          | Project-specific specifications and code guidelines        | Markdown and other documentation files describing coding standards [README.md:43]() |
| `.trellis/tasks/`         | Task definitions, PRD documents, task lifecycle state       | Each task has a `task.json` capturing its state and AI instructions [packages/cli/src/utils/task-json.ts]() |
| `.trellis/workspace/`     | Developer-scoped journals and session memory                | Journals maintained per developer identity, supporting session continuity [README_CN.md:45]() |
| `.trellis/.version`       | Tracks Trellis framework version                             | The CLI reads this to check for updates and notify users [packages/cli/src/cli/index.ts:29-53]() |
| `.trellis/.template-hashes.json` | Hashes of generated files for update conflict detection | Managed by template-hash utilities to safely upgrade generated content [packages/cli/src/utils/template-hash.ts]() |
| `.trellis/.gitattributes` | Git merge behavior rules                                     | Contains `merge=union` for journal markdown files to reduce merge conflicts [packages/cli/test/commands/init.integration.test.ts:150-161]() |
| Platform directories (e.g., `.claude/`, `.cursor/`, `.codex/`) | Platform-specific agent commands, hooks, and skills | Written from templates and configurators; define how AI tools integrate with your project [packages/cli/src/types/ai-tools.ts]() |

Sources:
- [packages/cli/src/cli/index.ts:29-53]()
- [packages/cli/src/utils/template-hash.ts:1-35]()
- [packages/cli/test/commands/init.integration.test.ts:150-161]()

---

## Onboarding Flow in `trellis init`

Trellis distinguishes two onboarding archetypes to create appropriate starting conditions:

### 1. **Creator Bootstrap**

When no `.trellis/` folder or tasks exist, Trellis assumes this user is the initial project creator. It:

- Creates the essential workflow directory structure (`.trellis/spec/`, `.trellis/tasks/`, `.trellis/workspace/`) [packages/cli/src/configurators/workflow.ts:8]()
- Writes baseline specification files and the first bootstrap task (`00-bootstrap-guidelines`) to guide the dev workflow and set conventions
- Initializes the template hash registry via `initializeHashes()` to track generated file versions [packages/cli/src/commands/init.ts:39]()

### 2. **Joiner Onboarding**

If `.trellis/` exists but no `.developer` identity file is found, the CLI prompts the new developer to enter a username or accepts the `-u` option. It then creates an onboarding task for that user, helping them pick up the team workflow smoothly [packages/cli/src/cli/index.ts:101-104](), [packages/cli/test/commands/init.integration.test.ts:111-130]().

```mermaid
graph LR
  A["init() in init.ts"] --> B{".trellis/ directory exists?"}
  B -- No --> C["Create core workflow, bootstrap tasks, specs via createWorkflowStructure()"]
  B -- Yes --> D{".developer identity file present?"}
  D -- No --> E["Prompt for username; create joiner onboarding task"]
  D -- Yes --> F["Skip onboarding task creation"]

  subgraph Onboarding Tasks
    G["task.json (state: in_progress)"]
    H["prd.md (task spec)"]
  end

  C --> G
  C --> H
  E --> G
  E --> H
```

Sources:
- [packages/cli/src/commands/init.ts:39-53]()
- [packages/cli/src/cli/index.ts:101-104]()
- [packages/cli/test/commands/init.integration.test.ts:111-130]()

---

## Platform Configuration and Template Resolution

Trellis manages platform integration using centralized platform configurators located in `src/configurators/`. Each configurator defines which template files constitute the platform's configuration and exposes a `configure` function that writes these templates during `init` or `update` [packages/cli/src/configurators/index.ts:59-111]().

The full platform registry `PLATFORM_FUNCTIONS` maps AI tool IDs (like `"claude-code"`, `"cursor"`, `"codex"`) to these configurators for install and update operations [packages/cli/src/configurators/index.ts:85-111]().

### Python Command Resolution in Platform Templates

Since many platforms use Python scripts (hooks, commands), Trellis resolves the correct Python interpreter command for the host OS during `init`. This resolution feeds into placeholder replacement in templates via `replacePythonCommandLiterals()` in `src/configurators/shared.ts` to ensure that all references to `python3` are replaced with the resolved command (e.g. `python`, `py -3`) except in shebang lines [packages/cli/src/configurators/shared.ts:68-87]().

```mermaid
graph TD
  subgraph Code_Entity_Space
    A["replacePythonCommandLiterals() in configurators/shared.ts"]
    B["resolveSupportedPython() in commands/init.ts"]
    C["getPythonCommandForPlatform() in configurators/shared.ts"]
  end

  subgraph Environment_Space
    D["process.platform (win32 or other)"]
    E["Environment variable TRELLIS_PYTHON_CMD"]
  end

  D --> C
  E --> B
  B --> C
  C --> F["File templates (.claude/settings.json, commands, hooks)"]
  A --> F
```

Sources:
- [packages/cli/src/configurators/index.ts:59-111]()
- [packages/cli/src/configurators/shared.ts:37-87]()
- [packages/cli/src/commands/init.ts:174-211]()

---

# Summary

By following this guide, you will:

- Install the Trellis CLI globally.
- Run `trellis init` to prepare your project by auto-detecting environment and project type, setting your developer identity, and initializing AI integration platforms.
- Choose which platforms to activate via CLI flags, configuring per-platform directories with commands, skills, and hooks tailored to your tools.
- Understand the `.trellis/` directory as the centralized hub for specs, task definitions, session memory, and platform configurations that together form your AI coding infrastructure.

Sources:
- [README.md:10-58]()
- [packages/cli/src/commands/init.ts:1-240]()
- [packages/cli/src/configurators/index.ts:1-130]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/scripts/common/workflow_phase.py](.trellis/scripts/common/workflow_phase.py)
- [.trellis/workflow.md](.trellis/workflow.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/feishu-group-qr.jpg](assets/feishu-group-qr.jpg)
- [assets/trellis-demo-zh.gif](assets/trellis-demo-zh.gif)
- [assets/trellis-demo.gif](assets/trellis-demo.gif)
- [assets/wx_link11.jpg](assets/wx_link11.jpg)
- [assets/wx_link6.jpg](assets/wx_link6.jpg)
- [assets/wx_link7.jpg](assets/wx_link7.jpg)
- [packages/cli/src/migrations/manifests/0.5.7.json](packages/cli/src/migrations/manifests/0.5.7.json)
- [packages/cli/src/migrations/manifests/0.6.5.json](packages/cli/src/migrations/manifests/0.6.5.json)
- [packages/cli/src/templates/shared-hooks/index.ts](packages/cli/src/templates/shared-hooks/index.ts)
- [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py](packages/cli/src/templates/trellis/scripts/common/workflow_phase.py)
- [packages/cli/src/templates/trellis/workflow.md](packages/cli/src/templates/trellis/workflow.md)
- [packages/cli/test/registry-invariants.test.ts](packages/cli/test/registry-invariants.test.ts)
- [packages/cli/test/templates/shared-hooks.test.ts](packages/cli/test/templates/shared-hooks.test.ts)
- [packages/cli/test/templates/trellis.test.ts](packages/cli/test/templates/trellis.test.ts)

</details>



This wiki page defines the foundational architecture of Trellis. It explains the relationship between the project's state, developer identity, and AI execution context. Trellis operates on a **Single Source of Truth (SSOT)** model where all project intelligence is persisted within the `.trellis/` directory, ensuring strict consistency across supported AI coding platforms [packages/cli/src/templates/trellis/workflow.md:1-12](), [packages/cli/src/templates/trellis/workflow.md:99-142]().

---

## Purpose and Scope

The scope of this page covers the core conceptual entities that make up Trellis:
- **Spec System**: Modular engineering standards and thinking guides.
- **Task Management**: Structured units of work, state machines, and context manifests.
- **Workspace Journal**: Persistent developer session history and project memory.
- **Workflow & Skills**: Per-turn execution control via the workflow-state contract and reusable agent skills.
- **Lifecycle Hooks**: Event-driven automation scripts triggered during task state transitions.
- **Single Source of Truth (SSOT)**: The architectural model unifying natural language specifications with code execution entities.

Sources: [packages/cli/src/templates/trellis/workflow.md:1-12](), [packages/cli/src/templates/trellis/workflow.md:25-97]()

---

## The Trellis Directory Structure

Trellis centralizes all workflow logic inside the `.trellis/` directory. This structure is designed to be versioned alongside the repository, allowing team-wide sharing of standards, guidelines, and task states.

| Directory        | Concept          | Purpose                                                        |
|------------------|------------------|----------------------------------------------------------------|
| `spec/`          | **Spec System**  | Project standards, architecture patterns, and "Thinking Guides". |
| `tasks/`         | **Task Management** | PRDs, context files, and state tracking for active AI work.     |
| `workspace/`     | **Workspace Journal** | Developer-specific session history and project memory.          |
| `scripts/`       | **Core Logic**   | Python utilities driving context injection and task lifecycles. |
| `.runtime/`      | **Session State**| Ephemeral pointers (e.g., active task per session) bridging storage to active turns. |

Sources: [packages/cli/src/templates/trellis/workflow.md:25-33](), [packages/cli/src/templates/trellis/workflow.md:76-76]()

---

## Core Concepts

### 1. Spec (Specification)

A **Spec** is a Markdown-based document defining project-specific engineering rules. Unlike general documentation, Specs are structured for selective auto-injection into AI sessions.

- **Coding Standards**: Hard rules about implementation (`error-handling.md`, `script-conventions.md`), organized by package and layer to support monorepos.
- **Thinking Guides**: Checklists in `spec/guides/` prompting the AI to consider cross-layer or cross-platform implications (`cross-layer-thinking-guide.md`).
- **Spec vs Guide**: Specs define "what the code must be," while Guides provide thinking checklists to assist the AI in identifying edge cases.

Sources: [packages/cli/src/templates/trellis/workflow.md:29-33](), [.trellis/spec/guides/code-reuse-thinking-guide.md:1-205]()

---

### 2. Task

A **Task** is the primary unit of work driving AI interventions. Each task resides in a directory under `.trellis/tasks/{MM-DD-name}/`.

- **State Machine**: Managed through `task.json` with key statuses like `planning`, `in_progress`, and `completed`.
- **Context Injection**: Trellis gathers relevant specs, research artifacts, and Git state for injection into AI sessions. Sub-agents receive context manifests such as `implement.jsonl` and `check.jsonl` for fine-grained control.
- **Hierarchy**: Tasks support parent-child relationships managed via commands `add-subtask` and `remove-subtask`.

Sources: [packages/cli/src/templates/trellis/workflow.md:42-72](), [packages/cli/src/migrations/manifests/0.5.7.json:6]()

---

### 3. Workspace Journal

The **Workspace Journal** acts as project memory, preserving the history of AI development sessions per developer in `.trellis/workspace/{developer}/`.

- **Journal files**: `journal-N.md` files log sessions, capped at ~2000 lines each for context window efficiency. When a journal file exceeds this line limit, a new `journal-(N+1).md` is automatically created.
- **Indexing**: An `index.md` stores session counts, total sessions, last active timestamps, and the current active journal file for the developer.

Sources: [packages/cli/src/templates/trellis/workflow.md:78-83](), [.trellis/workspace/taosu/index.md:1-88](), [.trellis/workspace/taosu/journal-5.md:1-207]()

---

### 4. Workflow and Skills

- **Workflow**: Trellis uses a per-turn **Workflow-State Breadcrumb Contract**, where current task status and workflow phase are injected as standardized markers into each AI turn's prompt via lifecycle hooks. These markers are parsed by scripts like `packages/cli/src/templates/trellis/scripts/common/workflow_phase.py` from tagged blocks in `workflow.md` [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-192](), [packages/cli/src/templates/trellis/workflow.md:99-142]().
- **Skills**: Skills are modular abilities defined under `.agents/skills/`. They encapsulate common commands (such as PR creation, spec promotion, or context updates) used by AI agents as composable building blocks.

Sources: [packages/cli/src/templates/trellis/workflow.md:99-142](), [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-192]()

---

## Technical Data Flow: Natural Language to Code Entity Space

Trellis bridges the **Natural Language Space** (Markdown documents like Specs, PRDs, Journals) and the **Code Entity Space** (Python executable scripts and JSON state files).

Title: Trellis Data Flow Bridge
```mermaid
graph TD
    subgraph NaturalLanguageSpace[""Natural Language Space (SSOT)""]
        Spec["".trellis/spec/**/*.md""]
        WorkflowMD["".trellis/workflow.md""]
        Journal["".trellis/workspace/{user}/journal-N.md""]
        TaskPRD["".trellis/tasks/{id}/prd.md""]
    end

    subgraph CodeEntitySpace[""Code Entity Space (Execution)""]
        GetContext["".trellis/scripts/get_context.py""]
        SessionContext[""common/session_context.py:get_context_text()""]
        ActiveTask[""common/active_task.py:resolve_active_task()""]
        WorkflowPhase[""common/workflow_phase.py:get_phase_index()""]
        CurrentTask[""common/paths.py:get_current_task()""]
        TaskStore[""common/task_store.py:load_task()""]
        Developer[""common/developer.py:get_developer()""]
        Git[""common/git.py:run_git()""]
        Config[""common/config.py:load_config()""]
        TaskJSON[""task.json (status, branch, etc.)""]
        CLIAdapter[""common/cli_adapter.py:CLIAdapter""]
    end

    subgraph AIPlatformSession[""AI Platform Session""]
        AIIDE[""AI IDE / Agent (Claude Code, Cursor, etc.)""]
        ContextKey[""TRELLIS_CONTEXT_ID""]
        InjectedContext[""AI Session Context""]
    end

    AIIDE -- "Calls hook" --> GetContext
    GetContext -- "Mode: default" --> SessionContext
    GetContext -- "Mode: phase" --> WorkflowPhase

    SessionContext -- "Retrieves active task path" --> CurrentTask
    CurrentTask -- "Resolves active task" --> ActiveTask
    ActiveTask -- "Loads metadata" --> TaskStore
    TaskStore -- "Reads JSON" --> TaskJSON
    ActiveTask -- "Gets developer identity" --> Developer
    ActiveTask -- "Gets git status" --> Git
    ActiveTask -- "Reads config" --> Config

    WorkflowPhase -- "Parses workflow.md phases" --> WorkflowMD
    ActiveTask -- "Platform abstraction & dispatch" --> CLIAdapter

    Spec --> SessionContext
    Journal --> SessionContext
    TaskPRD --> SessionContext

    ContextKey --> ActiveTask

    SessionContext --> InjectedContext
    WorkflowPhase --> InjectedContext

    InjectedContext --> AIIDE
```

Sources: [packages/cli/src/templates/trellis/workflow.md:91-95](), [packages/cli/src/templates/trellis/workflow.md:104-107](), [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-192]()

---

## Lifecycle Hooks

Trellis supports **Lifecycle Hooks**, which are scripts or commands automatically invoked at specific points in a task's lifecycle. They execute with the `TASK_JSON_PATH` environment variable set to identify the active task context. Hook failures are non-blocking.

| Hook Name      | Trigger Point               | Description                              |
|----------------|-----------------------------|------------------------------------------|
| `after_create` | After `task.py create`        | Called after new task directory is created.  |
| `after_start`  | After `task.py start`         | Called when task status changes to `in_progress`. |
| `after_finish` | After `task.py finish`        | Called when active task pointer is cleared.  |
| `after_archive`| After `task.py archive`       | Called after task is archived (moved).  |

Sources: [packages/cli/src/templates/trellis/workflow.md:45-52]()

---

### Task Lifecycle Implementation

The following sequence diagram illustrates how lifecycle hooks integrate into task execution commands and file system updates.

Title: Task Lifecycle Sequence
```mermaid
sequenceDiagram
    participant User as "Developer/AI"
    participant CLI as "Platform CLI (/trellis:<cmd>)"
    participant TaskPy as ".trellis/scripts/task.py"
    participant TaskStore as "common/task_store.py"
    participant HookRunner as "common/task_utils.py:run_task_hooks()"
    participant FS as ".trellis/tasks/{id}/task.json"
    participant RuntimeFS as ".trellis/.runtime/sessions/"

    User->>CLI: "trellis:create 'Feature-X'"
    CLI->>TaskPy: "cmd_create()"
    TaskPy->>TaskStore: "Create task.json (status='planning')"
    TaskStore->>FS: "Write task.json"
    TaskStore->>HookRunner: "run_task_hooks('after_create')"

    User->>CLI: "trellis:start Feature-X"
    CLI->>TaskPy: "cmd_start()"
    TaskPy->>RuntimeFS: "set_active_task() for session"
    TaskPy->>FS: "Update task.json status to 'in_progress'"
    TaskPy->>HookRunner: "run_task_hooks('after_start')"

    User->>CLI: "Work-in-AI session"

    User->>CLI: "trellis:finish-work"
    CLI->>TaskPy: "cmd_finish()"
    TaskPy->>RuntimeFS: "clear_active_task()"
    TaskPy->>HookRunner: "run_task_hooks('after_finish')"

    User->>CLI: "trellis:archive Feature-X"
    CLI->>TaskPy: "cmd_archive()"
    TaskPy->>TaskStore: "cmd_archive()"
    TaskStore->>FS: "Update status='completed' and move directory to archive/"
    TaskStore->>HookRunner: "run_task_hooks('after_archive')"
```

Sources: [packages/cli/src/templates/trellis/workflow.md:45-52]()

---

## Single Source of Truth (SSOT) Model

Trellis enforces an SSOT architecture where all critical project state resides in `.trellis/`, eliminating implicit runtime state.

1. **Multi-Platform Parity**: All supported AI coding agents use identical `.trellis/spec/` specs, `.trellis/workflow.md` manifests, and task state files.
2. **Team Alignment**: Version control of `.trellis/` ensures all team members share consistent specs and task definitions.
3. **Auditability**: AI sessions log to Workspace Journals and adhere to workflow-state breadcrumbs for inspectable agent interactions.

Sources: [packages/cli/src/templates/trellis/workflow.md:1-12](), [packages/cli/src/templates/trellis/workflow.md:99-142]()

---

## Summary Diagram: Natural Language to Code Entity Mapping

Title: SSOT Bridge Mapping
```mermaid
graph TD
    NL[""Natural Language Space""] --> Spec[""Specs (.trellis/spec/**/*.md)""]
    NL --> PRD[""Task PRD (.trellis/tasks/{id}/prd.md)""]
    NL --> Journal[""Workspace Journal (.trellis/workspace/{user}/journal-N.md)""]
    NL --> WorkflowMD[""Workflow Manifest (.trellis/workflow.md)""]

    Code[""Code Entity Space""] --> GetContext[""get_context.py""]
    Code --> TaskPy[""task.py""]
    Code --> Hooks[""Lifecycle Hooks (after_create, after_start, after_finish, after_archive)""]
    Code --> TaskJSON[""task.json files (.trellis/tasks/{id}/)""]
    Code --> RuntimeSess["".trellis/.runtime/sessions/ active task pointers""]

    Spec -.->|""Injects context""| GetContext
    PRD -.->|""Injects context""| GetContext
    Journal -.->|""Injects context""| GetContext
    WorkflowMD -.->|""Workflow phase parsing""| GetContext

    GetContext -.->|""Builds AI session context""| AIPlatform[""AI platform session (Claude Code, Codex, etc.)""]

    TaskPy -.->|""Manages Task lifecycle""| TaskJSON
    TaskPy -.->|""Manages Runtime Session""| RuntimeSess
    TaskPy -.->|""Runs Lifecycle Hooks""| Hooks

    AIPlatform -.->|""Invokes Lifecycle Hooks commands""| Hooks
```

Sources: [packages/cli/src/templates/trellis/workflow.md:25-97](), [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-192]()

---

## Key Classes and Scripts

| Name                          | Role                                            | Location                                                   |
|-------------------------------|-------------------------------------------------|------------------------------------------------------------|
| `task.py`                     | Core task lifecycle management, CLI commands, state machine | `.trellis/scripts/task.py`                                  |
| `get_context.py`              | Assembles AI session context from specs, tasks, and journals | `.trellis/scripts/get_context.py`                           |
| `add_session.py`              | Logs AI session activity to workspace journals   | `.trellis/scripts/add_session.py`                           |
| `common/task_store.py`        | Centralized task JSON read/write and hierarchy management | `packages/cli/src/templates/trellis/scripts/common/task_store.py` |
| `common/task_utils.py`        | Lifecycle hook execution utility                  | `packages/cli/src/templates/trellis/scripts/common/task_utils.py` |
| `common/workflow_phase.py`    | Parses workflow phases and manages breadcrumb states | `packages/cli/src/templates/trellis/scripts/common/workflow_phase.py` |
| `common/active_task.py`       | Resolves current active task for the AI session  | `packages/cli/src/templates/trellis/scripts/common/active_task.py` |
| `common/session_context.py`   | Constructs textual AI context from Trellis files | `packages/cli/src/templates/trellis/scripts/common/session_context.py` |

Sources: [packages/cli/src/templates/trellis/workflow.md:45-52](), [packages/cli/src/templates/trellis/workflow.md:86-87](), [packages/cli/src/templates/trellis/workflow.md:91-95](), [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-192]()

---

# Page: CLI Architecture

# CLI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-docs-changelog.js](packages/cli/scripts/check-docs-changelog.js)
- [packages/cli/scripts/check-manifest-continuity.js](packages/cli/scripts/check-manifest-continuity.js)
- [packages/cli/scripts/create-manifest.js](packages/cli/scripts/create-manifest.js)
- [packages/cli/src/cli/index.ts](packages/cli/src/cli/index.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/commands/update.ts](packages/cli/src/commands/update.ts)
- [packages/cli/src/configurators/codex.ts](packages/cli/src/configurators/codex.ts)
- [packages/cli/src/configurators/index.ts](packages/cli/src/configurators/index.ts)
- [packages/cli/src/configurators/qoder.ts](packages/cli/src/configurators/qoder.ts)
- [packages/cli/src/configurators/shared.ts](packages/cli/src/configurators/shared.ts)
- [packages/cli/src/configurators/zcode.ts](packages/cli/src/configurators/zcode.ts)
- [packages/cli/src/migrations/manifests/0.3.7.json](packages/cli/src/migrations/manifests/0.3.7.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json](packages/cli/src/migrations/manifests/0.5.0-beta.10.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.5.json](packages/cli/src/migrations/manifests/0.5.0-beta.5.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.9.json](packages/cli/src/migrations/manifests/0.5.0-beta.9.json)
- [packages/cli/src/templates/claude/agents/trellis-research.md](packages/cli/src/templates/claude/agents/trellis-research.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-research.md](packages/cli/src/templates/codebuddy/agents/trellis-research.md)
- [packages/cli/src/templates/opencode/package.json](packages/cli/src/templates/opencode/package.json)
- [packages/cli/src/types/ai-tools.ts](packages/cli/src/types/ai-tools.ts)
- [packages/cli/src/utils/template-hash.ts](packages/cli/src/utils/template-hash.ts)
- [packages/cli/test/commands/init-internals.test.ts](packages/cli/test/commands/init-internals.test.ts)
- [packages/cli/test/commands/init.integration.test.ts](packages/cli/test/commands/init.integration.test.ts)
- [packages/cli/test/commands/update.integration.test.ts](packages/cli/test/commands/update.integration.test.ts)
- [packages/cli/test/configurators/index.test.ts](packages/cli/test/configurators/index.test.ts)
- [packages/cli/test/configurators/platforms.test.ts](packages/cli/test/configurators/platforms.test.ts)
- [packages/cli/test/configurators/shared.test.ts](packages/cli/test/configurators/shared.test.ts)
- [packages/cli/test/utils/template-hash.test.ts](packages/cli/test/utils/template-hash.test.ts)
- [packages/core/package.json](packages/core/package.json)

</details>



The Trellis CLI package (`@mindfoldhq/trellis`) is the core command-line interface written in TypeScript that manages AI-assisted development workflows. It orchestrates project lifecycle tasks — from initialization and configuration projection into AI tool directories, to updates and migrations — leveraging a comprehensive type-safe platform registry and template system.

---

## Purpose and Scope

This page provides a high-level overview of the CLI architecture focusing on:

- The CLI package structure and build pipeline.
- Command routing and key commands (`init`, `update`).
- How configurations are projected into directories of supported AI tools via platform configurators.
- The interplay among core CLI subsystems.

Detailed coverage of each major command and subsystem is available on child pages:

- **Init Command**: For details, see [Init Command](#2.1) (covers project type detection, monorepo detection, platform selection, remote template fetching, bootstrap task creation, and Python command detection).
- **Update Command and Migration System**: For details, see [Update Command and Migration System](#2.2) (covers `trellis update`, hash-based change detection, `PROTECTED_PATHS`, update skips, safe file deletions, conflict resolution, backups, versioned migration manifests, `trellis uninstall`, `ablate`, and `restore`).
- **Platform Configurators**: For details, see [Platform Configurators](#2.3) (documents the `PLATFORM_FUNCTIONS` registry, `AI_TOOLS` type system, and platform configuration directory population).
- **Template System**: For details, see [Template System](#2.4) (explains platform-specific templates under `packages/cli/src/templates/`, extraction via `extract.ts` / `index.ts`, and write-time placeholder resolution).

Sources: [packages/cli/package.json:2-11](), [packages/cli/src/cli/index.ts:62-185]()

---

## CLI Package Overview

The CLI is published as the npm package `@mindfoldhq/trellis`, with main entrypoint `bin/trellis.js` supported by a TypeScript codebase under `packages/cli/src/`. The CLI relies on external libraries such as `commander` for command parsing, `inquirer` for interactive prompts, `chalk` for terminal output styling, and `figlet` for ASCII art. The package includes bundled Python scripts and Markdown templates that are installed into projects during initialization and updated thereafter.

| Property | Value |
|---|---|
| Package name | `@mindfoldhq/trellis` |
| Version | `0.6.17` |
| Language | TypeScript |
| Main entrypoint | `bin/trellis.js` |
| Build tools | `tsc` (TypeScript compiler), custom scripts |
| Key dependencies | `commander`, `inquirer`, `chalk`, `figlet`, `zod`, `giget` |

The CLI supports commands such as `init`, `update`, `upgrade`, `uninstall`, and workflow/task management commands. It is carefully versioned with upgrade and file migration flows.

Sources: [packages/cli/package.json:2-15](), [packages/cli/package.json:54-63]()

---

## Build and Distribution Pipeline

The CLI package lives within a pnpm monorepo alongside `@mindfoldhq/trellis-core`. It follows a multi-stage build pipeline structured as follows:

| Stage | Tool / Script | Description |
|---|---|---|
| Compilation | `tsc` | Compiles TypeScript source files in `src/` to JavaScript in `dist/` [packages/cli/package.json:16]() |
| Template bundling | `copy-templates.js` | Copies and bundles embedded Python scripts, Markdown templates, and other assets into `dist/` [packages/cli/package.json:18]() |
| Manifest creation | `create-manifest.js` | Generates JSON manifests for migration support across CLI versions [packages/cli/package.json:38]() |
| Entrypoint | `bin/trellis.js` | Node.js binary linking the compiled CLI code, exposed as `trellis` and `tl` commands [packages/cli/package.json:8-11]() |

This pipeline ensures a single distributable CLI package with embedded assets usable at runtime for initialization and update tasks.

Sources: [packages/cli/package.json:16-18](), [packages/cli/package.json:38](), [packages/cli/package.json:8-11]()

---

## Command Structure and Routing

The CLI commands are registered in the main entrypoint source `packages/cli/src/cli/index.ts`. This uses the `commander` library to define commands with rich options and flags.

### Key Commands

| Command | Description |
|---|---|
| `trellis init` | Initializes Trellis in the current project: detects project type, selects AI platforms, downloads templates, creates scaffolding, detects Python commands [packages/cli/src/cli/index.ts:71-154]() |
| `trellis update` | Updates the project configuration and templates to the latest CLI version including conflict resolution and migrations [packages/cli/src/cli/index.ts:156-175]() |
| `trellis upgrade` | Upgrades the global Trellis CLI package itself [packages/cli/src/cli/index.ts:7]() |
| `trellis uninstall` | Removes Trellis configuration from the project [packages/cli/src/cli/index.ts:8]() |
| `trellis ablate` / `trellis restore` | Experimental commands for cleaning or restoring parts of Trellis [packages/cli/src/cli/index.ts:9]() |
| Workflow and task commands | Includes commands to initiate workflows, run mem store queries, and manage tasks [packages/cli/src/cli/index.ts:10-14]() |

Commands accept typed flags for platform selection (e.g., `--claude`, `--cursor`) and feature toggles (e.g., `--with-statusline`). The handlers implement interactive prompt fallbacks, environment detection, and error handling.

Sources: [packages/cli/src/cli/index.ts:62-185]()

---

## Configuration Projection Model

Trellis centers around a "Single Source of Truth" in the `.trellis/` directory at the project root. This stores the overall spec, task state, and version information and is the immutable backend for AI workflow coordination.

However, AI coding platforms use their own native directory structures and configuration files. Trellis bridges this gap by projecting configuration from `.trellis/` into AI tool directories such as `.claude/`, `.cursor/`, `.codex/`, `.github/copilot/`, and others.

This projection is handled by platform configurators which know how to write the correct files and directory structure expected by each platform.

### Core Components

- **CLI Entrypoint (`bin/trellis.js`)**: Parses user commands and delegates to handlers like `init` (`packages/cli/src/commands/init.ts`) and `update` (`packages/cli/src/commands/update.ts`).
- **`.trellis/` Directory**: Contains immutable project metadata (`spec/`, `tasks/`, `.version`).
- **Platform Configurators (`packages/cli/src/configurators/index.ts`)**: Modules implementing per-platform logic for writing and updating platform-specific directory layouts and templates via `PLATFORM_FUNCTIONS`.
- **Template Registry (`packages/cli/src/templates/`)**: Contains platform-specific command scripts, agents, hooks, and skill templates with placeholder tokens resolved by `resolvePlaceholders()` (`packages/cli/src/configurators/shared.ts`).

Diagram: Configuration Projection Architecture (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    UserSpace["User Terminal Input"] --> CLIEntry["bin/trellis.js"]
    CLIEntry --> InitCmd["packages/cli/src/commands/init.ts::init"]
    CLIEntry --> UpdateCmd["packages/cli/src/commands/update.ts::update"]
    
    InitCmd --> PlatformReg["packages/cli/src/configurators/index.ts::PLATFORM_FUNCTIONS"]
    UpdateCmd --> PlatformReg
    
    PlatformReg --> ClaudeConfig["packages/cli/src/configurators/claude.ts::configureClaude"]
    PlatformReg --> CodexConfig["packages/cli/src/configurators/codex.ts::configureCodex"]
    PlatformReg --> ZcodeConfig["packages/cli/src/configurators/zcode.ts::configureZcode"]
    PlatformReg --> GenericConfig["packages/cli/src/configurators/index.ts::fromTemplates"]

    GenericConfig --> CursorDir[".cursor/"]
    GenericConfig --> CopilotDir[".github/copilot/"]
    GenericConfig --> GeminiDir[".gemini/"]
    GenericConfig --> OpenCodeDir[".opencode/"]
```
Sources: [packages/cli/src/cli/index.ts:62-185](), [packages/cli/src/configurators/index.ts:85-111](), [packages/cli/src/configurators/shared.ts:130-169]()

---

## Platform Configurators and AI Tools Registry

Trellis supports a broad set of AI platforms, each with their own naming conventions, directory structures, and configuration file formats. The CLI maintains a canonical registry and typed interface for AI tools.

### AI Tools Registry (`packages/cli/src/types/ai-tools.ts`)

- Defines supported AI tools as the union type `AITool` (e.g., `"claude-code"`, `"cursor"`, `"codex"`, `"copilot"`, `"gemini"`, etc.) [packages/cli/src/types/ai-tools.ts:10-32]().
- Each tool's `AIToolConfig` specifies display names, configuration directories, supported template directories, CLI flags, Python hook support, and placeholder rendering contexts [packages/cli/src/types/ai-tools.ts:135-168]().
- This registry serves as the single source of truth for platform data and CLI options [packages/cli/src/types/ai-tools.ts:171-180]().

### PLATFORM_FUNCTIONS Registry (`packages/cli/src/configurators/index.ts`)

- Maps each AI tool to platform-specific configurator functions (`configure` and `collectTemplates`) [packages/cli/src/configurators/index.ts:59-64]().
- Uses `fromTemplates()` to wrap standard file set collectors, ensuring `trellis init` and `trellis update` never disagree on file layouts [packages/cli/src/configurators/index.ts:76-83]().
- Specialized configurators handle complex behaviors like Claude's opt-in statusline, Codex's model key preservation, and ZCode setup hints [packages/cli/src/commands/update.ts:61-64]().

Diagram: Command Routing and Platform Configuration Registry (Natural Language Space to Code Entity Space)

```mermaid
graph LR
    subgraph "CLI Entry"
        CliIndex["packages/cli/src/cli/index.ts"] --> InitFn["packages/cli/src/commands/init.ts::init"]
        CliIndex --> UpdateFn["packages/cli/src/commands/update.ts::update"]
    end

    subgraph "Type Definitions"
        InitFn --> AIToolType["packages/cli/src/types/ai-tools.ts::AITool"]
        UpdateFn --> AIToolsObj["packages/cli/src/types/ai-tools.ts::AI_TOOLS"]
    end

    subgraph "Configurator Layer"
        AIToolsObj --> PlatformFuncs["packages/cli/src/configurators/index.ts::PLATFORM_FUNCTIONS"]
        PlatformFuncs --> ConfigureClaude["packages/cli/src/configurators/claude.ts::configureClaude"]
        PlatformFuncs --> ConfigureCodex["packages/cli/src/configurators/codex.ts::configureCodex"]
        PlatformFuncs --> FromTemplates["packages/cli/src/configurators/index.ts::fromTemplates"]
    end
```
Sources: [packages/cli/src/types/ai-tools.ts:10-180](), [packages/cli/src/configurators/index.ts:59-111]()

---

## Template System and Python Command Resolution

The CLI leverages a comprehensive set of templates composed of Bash scripts, Python hook scripts, Markdown skill files, and configuration files.

### Placeholder Resolution

Placeholders are resolved at write time by `resolvePlaceholders()` in `packages/cli/src/configurators/shared.ts`:
- `{{PYTHON_CMD}}`: Resolved via `getPythonCommandForPlatform()` (`packages/cli/src/configurators/shared.ts:57-65`) [packages/cli/src/configurators/shared.ts:134-135]().
- `{{CLI_FLAG}}`: Substituted with the platform's CLI flag [packages/cli/src/configurators/shared.ts:147]().
- Conditional blocks (`{{#AGENT_CAPABLE}}`, `{{#HAS_HOOKS}}`) that toggle features per platform capabilities [packages/cli/src/configurators/shared.ts:150-164]().

### Python Command Resolution

Windows and Unix diverge in naming and availability of Python executables. Trellis detects a working Python ≥ 3.9 during `trellis init` by probing candidates (`python`, `python3`, `py -3`) and caching the result via `setResolvedPythonCommand()` (`packages/cli/src/configurators/shared.ts:39-42`) [packages/cli/src/commands/init.ts:174-205]().

### Migration Manifests and Safe Templates

The CLI uses migration manifests to manage safe renames, deletions, and file updates on version upgrades. It tracks template hashes (`packages/cli/src/utils/template-hash.ts`) to identify user-modified files and avoid overwriting user customizations. Protected paths (`PROTECTED_PATHS` in `packages/cli/src/commands/update.ts:126-132`) are never overwritten or deleted.

Sources: [packages/cli/src/configurators/shared.ts:39-169](), [packages/cli/src/commands/init.ts:174-205](), [packages/cli/src/commands/update.ts:126-132]()

---

## Summary of Major Child Pages

| Section | Topic | Description |
|---|---|---|
| 2.1 | Init Command | Deep dive into `trellis init`: detection, platform selection, template fetching, bootstrap task creation, and Python command detection |
| 2.2 | Update Command and Migration System | Details on `trellis update`: hash-based change detection, protected paths, skip options, conflict resolution, safe deletion, backups, and migration manifests. Also uninstall, ablate, restore commands |
| 2.3 | Platform Configurators | Documentation of the `PLATFORM_FUNCTIONS` registry, AI tools types, and how each supported platform projects configuration directories |
| 2.4 | Template System | Explains platform-specific templates storage, the extraction mechanism, placeholder resolution, and template hashing |

For detailed technical information, see the respective child pages above.

Sources: [packages/cli/src/cli/index.ts:62-185](), [packages/cli/src/configurators/index.ts:85-111]()

---

# Page: Init Command

# Init Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-workflow.md](.trellis/spec/cli/backend/commands-workflow.md)
- [.trellis/spec/cli/backend/quality-guidelines.md](.trellis/spec/cli/backend/quality-guidelines.md)
- [.trellis/spec/core/backend/index.md](.trellis/spec/core/backend/index.md)
- [.trellis/spec/guides/index.md](.trellis/spec/guides/index.md)
- [.trellis/spec/tech/repo/index.md](.trellis/spec/tech/repo/index.md)
- [packages/cli/src/cli/index.ts](packages/cli/src/cli/index.ts)
- [packages/cli/src/commands/init.ts](packages/cli/src/commands/init.ts)
- [packages/cli/src/commands/update.ts](packages/cli/src/commands/update.ts)
- [packages/cli/src/configurators/codex.ts](packages/cli/src/configurators/codex.ts)
- [packages/cli/src/configurators/index.ts](packages/cli/src/configurators/index.ts)
- [packages/cli/src/configurators/shared.ts](packages/cli/src/configurators/shared.ts)
- [packages/cli/src/configurators/zcode.ts](packages/cli/src/configurators/zcode.ts)
- [packages/cli/src/templates/opencode/package.json](packages/cli/src/templates/opencode/package.json)
- [packages/cli/src/types/ai-tools.ts](packages/cli/src/types/ai-tools.ts)
- [packages/cli/src/utils/atomic-write.ts](packages/cli/src/utils/atomic-write.ts)
- [packages/cli/src/utils/file-writer.ts](packages/cli/src/utils/file-writer.ts)
- [packages/cli/src/utils/registry-config.ts](packages/cli/src/utils/registry-config.ts)
- [packages/cli/src/utils/template-fetcher.ts](packages/cli/src/utils/template-fetcher.ts)
- [packages/cli/src/utils/template-hash.ts](packages/cli/src/utils/template-hash.ts)
- [packages/cli/test/commands/init-internals.test.ts](packages/cli/test/commands/init-internals.test.ts)
- [packages/cli/test/commands/init-joiner.integration.test.ts](packages/cli/test/commands/init-joiner.integration.test.ts)
- [packages/cli/test/commands/init.integration.test.ts](packages/cli/test/commands/init.integration.test.ts)
- [packages/cli/test/commands/slugify-developer-name.test.ts](packages/cli/test/commands/slugify-developer-name.test.ts)
- [packages/cli/test/commands/update-internals.test.ts](packages/cli/test/commands/update-internals.test.ts)
- [packages/cli/test/commands/update.integration.test.ts](packages/cli/test/commands/update.integration.test.ts)
- [packages/cli/test/configurators/index.test.ts](packages/cli/test/configurators/index.test.ts)
- [packages/cli/test/configurators/platforms.test.ts](packages/cli/test/configurators/platforms.test.ts)
- [packages/cli/test/configurators/shared.test.ts](packages/cli/test/configurators/shared.test.ts)
- [packages/cli/test/utils/atomic-write.test.ts](packages/cli/test/utils/atomic-write.test.ts)
- [packages/cli/test/utils/download-with-strategy.test.ts](packages/cli/test/utils/download-with-strategy.test.ts)
- [packages/cli/test/utils/file-writer.test.ts](packages/cli/test/utils/file-writer.test.ts)
- [packages/cli/test/utils/registry-config.test.ts](packages/cli/test/utils/registry-config.test.ts)
- [packages/cli/test/utils/template-fetcher-cleanup.test.ts](packages/cli/test/utils/template-fetcher-cleanup.test.ts)
- [packages/cli/test/utils/template-fetcher-overwrite.test.ts](packages/cli/test/utils/template-fetcher-overwrite.test.ts)
- [packages/cli/test/utils/template-fetcher.test.ts](packages/cli/test/utils/template-fetcher.test.ts)
- [packages/cli/test/utils/template-hash.test.ts](packages/cli/test/utils/template-hash.test.ts)

</details>



The `trellis init` command is the entry point for bootstrapping a Trellis-managed project. It performs automated environment analysis, project type detection, and platform-specific configuration to establish a "Single Source of Truth" for AI coding agents. This page provides a comprehensive technical deep dive into the implementation details of `trellis init`, including project and monorepo detection, platform selection, template downloading from remote registries, bootstrap task creation, and the Python command detection logic.

---

## Command Overview

The main implementation of `trellis init` is in the file `packages/cli/src/commands/init.ts` [packages/cli/src/commands/init.ts:1-2079](). The command orchestrates multiple subsystems to prepare a Trellis workspace that integrates with various AI coding platforms including Claude Code, Cursor, Codex, GitHub Copilot, OpenCode, Trae, among others.

**Core Execution Flow of `init` function:**

1.  **Python Environment Detection:**
    Uses `resolveSupportedPython()` to detect a working Python ≥ 3.9 command on the host platform. This probes commands such as `python`, `python3`, and `py -3` on Windows to find a suitable Python executable, enforcing the minimum version requirement. The detected command is cached for template substitution and later use by configurators [packages/cli/src/commands/init.ts:92-231](), [packages/cli/src/configurators/shared.ts:15-90]().

2.  **Project Type and Monorepo Detection:**
    Applies `detectProjectType` and `detectMonorepo` utilities to analyze the project's source layout and determine if it is a frontend, backend, or fullstack project, and whether it uses a monorepo structure. This step yields metadata about workspace packages if applicable [packages/cli/src/commands/init.ts:33-38]().

3.  **Platform Selection:**
    Uses CLI flags and interactive prompts (`inquirer`) to select AI coding platforms. Default platforms include Cursor and Claude Code unless overridden. The full list is maintained in the `AI_TOOLS` registry, which defines platform capabilities, config directories, and template directories [packages/cli/src/types/ai-tools.ts:181-300](), [packages/cli/src/commands/init.ts:7-15]().

4.  **Template Download and Registry Handling:**
    If a remote spec template is specified (`--template` with optional `--registry`), the CLI downloads the template from configured remote registries (such as GitHub-hosted marketplace repositories) into the local `.trellis/spec/` directory. This logic uses `downloadTemplateById` from the template-fetcher module, handling parsing registry sources, fetching indexes, and downloading with timeout and error handling [packages/cli/src/utils/template-fetcher.ts:1-1396](), [packages/cli/src/commands/init.ts:50-65]().

5.  **Creating Workflow Structure:**
    Invokes `createWorkflowStructure()` [packages/cli/src/commands/init.ts:8]() to set up the `.trellis/` directory layout including scripts, tasks, specs, and workspace metadata. This step respects monorepo package layouts, creating subdirectories for each package as needed [packages/cli/src/commands/init.ts:75-91]().

6.  **Platform Configuration:**
    Iterates through each selected platform, calling their respective configurator functions via the `PLATFORM_FUNCTIONS` registry. Each platform writes its managed files and directories under project root, e.g., `.claude/`, `.cursor/`, `.codex/`, etc. Platforms can customize templates, hooks, workflows, and agents. Configuration includes placeholder substitution (notably `{{PYTHON_CMD}}` with the resolved Python command) to ensure cross-platform operability [packages/cli/src/configurators/index.ts:85-111](), [packages/cli/src/commands/init.ts:8-9]().

7.  **Bootstrap Task Creation:**
    -   **Creator Flow:** If the Trellis workspace `.trellis/` is missing or empty, it creates a special task `00-bootstrap-guidelines` as a first task with instructions for AI to fill out specs and get started.
    -   **Joiner Flow:** If the workspace exists but no `.developer` file is found for the current user, it creates a joiner onboarding task `00-join-<username>` to guide the new developer in assimilating the existing workspace [packages/cli/test/commands/init-internals.test.ts:100-115]().

Sources:
- [packages/cli/src/commands/init.ts:1-2079]()
- [packages/cli/src/configurators/shared.ts:15-90]()
- [packages/cli/src/types/ai-tools.ts:181-300]()
- [packages/cli/src/utils/template-fetcher.ts:1-1396]()
- [packages/cli/src/configurators/index.ts:85-111]()

---

## Project and Monorepo Detection

The project type and monorepo detection logic is critical for adapting Trellis configuration to the structure and language stack of the repository.

### Project Type Detection

The `detectProjectType(cwd: string): ProjectType` function detects project nature by analyzing the presence of platform-specific and language artifacts. It classifies projects as:

- **frontend** (e.g., React, Vue, Svelte, Next.js)
- **backend** (e.g., Go, Rust, Python backend frameworks)
- **fullstack** (if both frontend and backend indicators exist)
- **unknown** if no meaningful indicator is found.

This detection influences spec scaffold and workflow choices.

### Monorepo Detection

The `detectMonorepo(cwd: string)` function looks for monorepo workspace manifests and patterns:

- Checks for `pnpm-workspace.yaml`, `package.json` workspace fields, and Cargo workspaces.
- Resolves globs like `packages/*` to discover contained packages.
- Recursively invokes `detectProjectType` on each discovered package.
- Sanitizes package names by removing scopes (`@org/`) for consistent folder names.

This enables Trellis to personalize specs and tasks per package in multi-package repos.

### Data Flow Diagram: Detection to Configuration

```mermaid
flowchart TD
  Init["init() function"]
  DetectProject["detectProjectType(cwd)"]
  DetectMonorepo["detectMonorepo(cwd)"]
  Sanitize["sanitizePkgName(pkgName)"]
  WorkflowStruct["createWorkflowStructure(cwd, packages)"]

  Init --> DetectProject
  Init --> DetectMonorepo
  DetectMonorepo --> Sanitize
  Sanitize --> WorkflowStruct
```
*This diagram shows detection flow from initial command to workspace structure creation.*

Sources:
- [packages/cli/src/commands/init.ts:33-38]()

---

## Platform Selection and Configuration

Platforms are represented by the `AITool` type and configured in the `AI_TOOLS` registry [packages/cli/src/types/ai-tools.ts:181-300](). Each platform's configuration includes:

- Directory name (e.g., `.claude`, `.cursor`)
- Relevant template subdirectories
- CLI flag name (e.g., `--claude`)
- Support for shared skill layers like `.agents/skills`
- Hook presence and Python hook usage

The selection procedure includes:

- Evaluating CLI options or defaulting to common choices (`cursor`, `claude`)
- Prompting interactively if needed (`inquirer`)
- Collecting chosen platforms and invoking respective configurators via `PLATFORM_FUNCTIONS`
- Each configurator employs template collections and file writes with placeholder substitution

This modular platform design allows Trellis to scale support and isolate platform complexity efficiently.

Sources:
- [packages/cli/src/types/ai-tools.ts:181-300]()
- [packages/cli/src/configurators/index.ts:85-111]()
- [packages/cli/src/commands/init.ts:7-15]()
- [packages/cli/src/commands/init.ts:8-9]()

---

## Template Downloading from Remote Registries

When `trellis init` is invoked with the `--template` CLI option (optionally with the `--registry` flag), it fetches spec or skill templates remotely to bootstrap domain-specific scaffolding.

### Registry Source Parsing and Handling

- `parseRegistrySource` interprets remote sources in multiple formats, supporting prefixes like `gh:mindfold-ai/marketplace` or HTTPS URLs [packages/cli/src/utils/template-fetcher.ts:100-160]().

- The CLI fetches a remote template index JSON (default URL or user-provided registry), guarded by a 5-second timeout [packages/cli/src/utils/template-fetcher.ts:20-40]().

- Downloads use the `giget` library with a 30-second timeout, with configurable retries and proxy handling [packages/cli/src/utils/template-fetcher.ts:10-50]().

- Templates are installed into relevant project directories based on their type (e.g., `spec` templates go into `.trellis/spec`, `skill` into `.agents/skills`) [packages/cli/src/utils/template-fetcher.ts:25-35]().

This system abstracts remote spec and skill distribution, letting users easily adopt complex project templates.

Sources:
- [packages/cli/src/utils/template-fetcher.ts:1-1396]()
- [packages/cli/src/commands/init.ts:50-65]()

---

## Python Command Detection Logic

Trellis tasks rely on Python scripts, requiring Python ≥ 3.9 installed on the host.

### Detecting Python Version

- The function `detectPythonVersion(command: string)` executes `${command} --version` and extracts the version string, handling errors such as "EPERM" or "EACCES" which indicate sandbox restrictions [packages/cli/src/commands/init.ts:111-124]().

- `requireSupportedPython(command: string)` verifies the detected version meets the minimum requirement or throws with a descriptive error [packages/cli/src/commands/init.ts:126-160]().

- `resolveSupportedPython()` aggregates the detection flow:
  - Honors explicit override via `TRELLIS_PYTHON_CMD`.
  - Honors the `TRELLIS_SKIP_PYTHON_CHECK=1` environment variable to bypass checks.
  - Probes an ordered list of candidate commands depending on the platform (`python`, `python3`, and `py -3` for Windows; `python3` and `python` for POSIX).
  - Caches the resolved command via `setResolvedPythonCommand` for downstream template processing [packages/cli/src/commands/init.ts:174-231]().

### Placeholder Replacement in Templates

- The resolved Python command is substituted for all literal `python3` occurrences in configuration and script templates, excluding shebang lines. This is done using `replacePythonCommandLiterals(content: string): string` in the shared configurators utilities [packages/cli/src/configurators/shared.ts:78-87]().

- This ensures cross-platform compatibility without modifying template sources and avoids runtime errors on systems where the executable is named differently.

| Platform | Python Candidates                    | Description                                       |
| -------- | ---------------------------------- | ------------------------------------------------ |
| Windows  | `python`, `python3`, `py -3`       | To cover typical Windows Python install variants |
| Others   | `python3`, `python`                 | Common Unix/macOS Python executables             |

Sources:
- [packages/cli/src/commands/init.ts:92-231]()
- [packages/cli/src/configurators/shared.ts:15-90]()

---

## Bootstrap and Joiner Task Creation

Initializing a Trellis workspace involves special task creation to onboard AI and developers.

### Bootstrap Task: `00-bootstrap-guidelines`

- Created when `.trellis/` does not exist or is empty.
- Resides inside `.trellis/tasks/00-bootstrap-guidelines`.
- Contains bare `prd.md` and task metadata encouraging the AI to bootstrap spec scaffolding and populate initial AI tasks.
- Represents the "creator" onboarding flow leveraging Trellis' AI-assisted spec population [packages/cli/test/commands/init-internals.test.ts:100-115]().

### Joiner Task: `00-join-<username>`

- Created for an existing Trellis workspace lacking a `.developer` file indicating the current user.
- This "joiner" onboarding task helps the new developer understand and integrate with the existing workspace.
- The task prompts the AI to ingest the existing workflow and specs, and enumerates tasks (`task.py list`) to assimilate state [packages/cli/test/commands/init-internals.test.ts:117-132]().

### Task Creation Control Flow

```mermaid
graph TD
  Init["init() function"] --> TrellisExists{".trellis/ exists?"}
  TrellisExists -- "No" --> CreateBootstrap["Create 00-bootstrap-guidelines task"]
  TrellisExists -- "Yes" --> DevFileExists{".developer file exists?"}
  DevFileExists -- "No" --> TasksEmpty{Are tasks empty?}
  TasksEmpty -- "Yes" --> CreateBootstrap
  TasksEmpty -- "No" --> CreateJoiner["Create 00-join-<user> task"]
  DevFileExists -- "Yes" --> NormalOp["No new task required, ready for normal operation"]
```

This flow illustrates decision points leading to bootstrap task or joiner task creation, ensuring both new projects and new developers join smoothly.

Sources:
- [packages/cli/test/commands/init-internals.test.ts:100-115]()
- [packages/cli/test/commands/init-internals.test.ts:117-132]()

---

## System Interaction Diagram: Init Command

This sequence diagram details how the `trellis init` command's subsystems collaborate during initialization:

```mermaid
sequenceDiagram
  participant CLI as "init.ts (main)"
  participant PYTHON as "init.ts (Python detection)"
  participant DETECT as "project-detector.ts"
  participant TEMPLATE as "template-fetcher.ts"
  participant FILESYS as "file-writer.js"
  participant PLATFORM as "configurators/index.ts"
  participant TASK as "task creation logic"

  CLI->>PYTHON: resolveSupportedPython()
  PYTHON-->>CLI: Resolved Python ≥ 3.9 command

  CLI->>DETECT: detectProjectType(cwd)
  CLI->>DETECT: detectMonorepo(cwd)
  DETECT-->>CLI: Project metadata, package list

  CLI->>TEMPLATE: downloadTemplateById() (if remote template)
  TEMPLATE-->>CLI: Template files ready

  CLI->>FILESYS: createWorkflowStructure(packages)
  FILESYS-->>CLI: Workspace dirs & files created

  CLI->>PLATFORM: configurePlatform(platform, cwd)
  PLATFORM->>FILESYS: Write platform-specific files & replace placeholders

  CLI->>TASK: create bootstrap or joiner task as needed
```

This diagram encapsulates key functional components and their data exchanges during `trellis init`.

Sources:
- [packages/cli/src/commands/init.ts:1-2079]()
- [packages/cli/src/utils/project-detector.ts]()
- [packages/cli/src/utils/template-fetcher.ts]()
- [packages/cli/src/configurators/index.ts]()
- [packages/cli/src/utils/file-writer.js]()

---

## Summary of Generated Project Structure

The `trellis init` command creates or updates the following directory and file layout, reflecting platform selections and workspace structure:

| Directory / File                 | Constant / Code Entity                                    | Purpose                                                        |
|--------------------------------|----------------------------------------------------------|----------------------------------------------------------------|
| `.trellis/scripts/`             | `PATHS.SCRIPTS` ([packages/cli/src/constants/paths.js]())| Python runtime scripts for task management (e.g., `task.py`)  |
| `.trellis/spec/`               | `PATHS.SPEC`                                              | Markdown specs defining development conventions and AI guides  |
| `.trellis/tasks/`              | `PATHS.TASKS`                                             | Task files (`task.json`, `prd.md`) managing AI task workflows  |
| `.agents/skills/`              | from `AI_TOOLS` indicating platforms supporting skills    | Shared AI skills used by multiple platforms                    |
| `.claude/`                    | `AI_TOOLS["claude-code"]`                                | Claude Code platform-specific files and hooks                  |
| `.cursor/`                    | `AI_TOOLS["cursor"]`                                      | Cursor AI coding platform configuration                        |
| `.codex/`                    | `AI_TOOLS["codex"]`                                       | Codex platform agents, hooks, and skills                       |
| `.github/copilot/`            | `AI_TOOLS["copilot"]`                                     | GitHub Copilot hooks and configuration                         |
| *Other platform-specific dirs*| Corresponding `AI_TOOLS` entries                          | Additional directories as per selected platforms               |

This structure forms the foundation for platform-specific extensions, workflows, and AI-assisted development.

Sources:
- [packages/cli/src/constants/paths.js]()
- [packages/cli/src/types/ai-tools.ts:146-147]()
- [packages/cli/src/types/ai-tools.ts:181-300]()

---

## References

- **Init command implementation:** `packages/cli/src/commands/init.ts:1-2080`
- **Project detection utilities:** `packages/cli/src/commands/init.ts:33-38`
- **Platform configurator registry and functions:** `packages/cli/src/configurators/index.ts:85-111`
- **Python version detection and resolution:** `packages/cli/src/commands/init.ts:92-231`, `packages/cli/src/configurators/shared.ts:15-90`
- **Template fetching from remote registries:** `packages/cli/src/utils/template-fetcher.ts:1-1397`
- **Bootstrap and joiner tasks integration tests:** `packages/cli/test/commands/init-internals.test.ts:100-132`
- **AI platforms type registry:** `packages/cli/src/types/ai-tools.ts:181-300`
- **File writing and placeholder substitution:** `packages/cli/src/configurators/shared.ts:78-87`

---

This detailed exploration clarifies how `trellis init` dynamically determines project context, selects AI platforms, fetches templates, handles environment quirks, and prepares essential tasks to start a Trellis AI-assisted development workflow.

---

# Page: Update Command and Migration System

# Update Command and Migration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-ablate.md](.trellis/spec/cli/backend/commands-ablate.md)
- [.trellis/spec/cli/backend/commands-platforms.md](.trellis/spec/cli/backend/commands-platforms.md)
- [.trellis/spec/cli/backend/commands-uninstall.md](.trellis/spec/cli/backend/commands-uninstall.md)
- [.trellis/spec/cli/backend/commands-update.md](.trellis/spec/cli/backend/commands-update.md)
- [.trellis/spec/cli/backend/index.md](.trellis/spec/cli/backend/index.md)
- [.trellis/spec/cli/backend/migrations.md](.trellis/spec/cli/backend/migrations.md)
- [.trellis/spec/cli/backend/uninstall-scrubbers.md](.trellis/spec/cli/backend/uninstall-scrubbers.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/check.jsonl](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/check.jsonl)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/design.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/design.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.jsonl](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.jsonl)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/prd.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/prd.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/castforge-comparison.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/castforge-comparison.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/final-review.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/final-review.md)
- [packages/cli/src/commands/uninstall.ts](packages/cli/src/commands/uninstall.ts)
- [packages/cli/src/utils/cwd-guard.ts](packages/cli/src/utils/cwd-guard.ts)
- [packages/cli/src/utils/manifest-prune.ts](packages/cli/src/utils/manifest-prune.ts)
- [packages/cli/src/utils/uninstall-scrubbers.ts](packages/cli/src/utils/uninstall-scrubbers.ts)
- [packages/cli/test/commands/init-uninstall-overdelete.integration.test.ts](packages/cli/test/commands/init-uninstall-overdelete.integration.test.ts)
- [packages/cli/test/commands/platforms.integration.test.ts](packages/cli/test/commands/platforms.integration.test.ts)
- [packages/cli/test/commands/uninstall-dirty-guard.integration.test.ts](packages/cli/test/commands/uninstall-dirty-guard.integration.test.ts)
- [packages/cli/test/utils/uninstall-scrubbers.test.ts](packages/cli/test/utils/uninstall-scrubbers.test.ts)

</details>



The `trellis update` command is the core mechanism to keep a Trellis-managed project synchronized with the latest CLI version while protecting user modifications. This system relies on hash-based change detection, configured protected paths, conflict resolution strategies, safe-file deletion policies, and a versioned migration manifest pipeline. It also includes commands for uninstalling (`trellis uninstall`), ablating (`trellis ablate`), and restoring (`trellis restore`) Trellis-managed assets safely.

---

## Purpose and Scope

This page fully documents the implementation and behavior of the `trellis update` command and its related migration and lifecycle commands (`uninstall`, `ablate`, and `restore`). It explains the data flow, key classes and functions, and how protective mechanisms avoid accidental data loss or overwrite of user content, making update and maintenance operations robust and safe.

Sources: [.trellis/spec/cli/backend/commands-update.md:1-21](), [.trellis/spec/cli/backend/commands-uninstall.md:1-22]()

---

## Overview of Change Detection

Trellis uses a **hash-based change detection** system paired with a single source of truth model: a set of managed templates projected into a user repository. The update command compares current on-disk files with recorded hashes of the last deployed templates to determine which files have been modified by the user, which remain pristine, and which should be auto-updated.

### Hash Tracking and Files Classification

- The `.template-hashes.json` file stored under `.trellis/` records SHA256 hashes of each tracked template file content as last written by Trellis. This file uses a versioned format and is loaded and saved via functions like `loadHashes` and `saveHashes` [packages/cli/src/utils/template-hash.ts:24-32]().
- Hashes are computed on normalized LF content (`computeHash`), ensuring consistency across platforms [packages/cli/src/utils/template-hash.ts:7-10]().
- When `trellis update` runs, it collects templates registered for each platform and compares them to on-disk files and stored hashes to classify file status into categories: `newFiles`, `unchangedFiles`, `autoUpdateFiles`, `changedFiles`, and `userDeletedFiles`.

Sources: [packages/cli/src/utils/template-hash.ts:7-32](), [.trellis/spec/cli/backend/commands-update.md:61-105]()

---

## Protection Mechanisms

### PROTECTED_PATHS

Certain directories are considered **true user data** and are **never modified** by `trellis update` or migration operations:
- `.trellis/workspace/` — Workspace Journal data
- `.trellis/tasks/` — Task definitions and AI context
- `.trellis/spec/` — User-defined specifications
- `.trellis/.developer` — Developer identity
- `.trellis/.current-task` — Active task state

These paths are strictly excluded from modification during update and migration steps.

### `update.skip` Configuration

Users can specify file paths or directories to ignore during updates via the `update.skip` section in `.trellis/config.yaml`. These entries apply both to file writes and safe-file-delete migrations.

### Homedir Guard and Uncommitted-Data Guard

- **Homedir Guard**: Destructive commands (`init`, `uninstall`, `ablate`) refuse to run if `process.cwd()` is exactly the user's home directory (`os.homedir()`), preventing accidental wiping of global chat history or runtime data stored under platform directories [packages/cli/src/utils/cwd-guard.ts:32-44]() (bypassable via `TRELLIS_ALLOW_HOMEDIR=1`) [packages/cli/src/utils/cwd-guard.ts:14-14]().
- **Dirty-Data Guard**: `trellis uninstall` inspects git status under `.trellis/spec/`, `.trellis/tasks/`, and `.trellis/workspace/` via `collectUncommittedTrellisData()` [packages/cli/src/commands/uninstall.ts:128-152](). If uncommitted user data is detected during a scripted `--yes` run, the command fails closed rather than destroying user work, unless overridden by `TRELLIS_ALLOW_DIRTY_UNINSTALL=1` [packages/cli/src/commands/uninstall.ts:155-157]().

Sources: [.trellis/spec/cli/backend/commands-update.md:77-77](), [packages/cli/src/commands/uninstall.ts:128-157](), [packages/cli/src/utils/cwd-guard.ts:14-44]()

---

## Conflict Resolution Strategies

When a file is classified as user-modified (`changedFiles`), `trellis update` offers multiple conflict resolution strategies:
- `overwrite` (`--force`): Overwrites the user-modified file with the new template content.
- `skip` (`--skip-all`): Retains user changes without updating.
- `create-new` (`--create-new`): Keeps the user file and writes new template content to a `.new` suffixed file.

Sources: [.trellis/spec/cli/backend/commands-update.md:27-54]()

---

## Filesystem Safety, Atomic Writes, and Backups

- **Atomicity**: Durable files are written atomically via temporary file write + rename sequences to prevent truncation or corruption.
- **Backup Creation**: Before applying file updates or performing migrations, a backup snapshot directory `.trellis/.backup-<timestamp>/` is created.
- **Python Command Resolution**: The update process probes for a working Python interpreter command on the host system, normalizing literal `python3` calls and `{{PYTHON_CMD}}` placeholders across platforms.

Sources: [.trellis/spec/cli/backend/commands-update.md:14-16](), [packages/cli/src/configurators/shared.ts:37-87]()

---

## Versioned Migration Manifest Pipeline

Structural changes such as renames and deletes occur through **versioned migration manifests** stored under `packages/cli/src/migrations/manifests/`. Each manifest targets a specific CLI release version.

### Migration Item Types

- `rename`: Moves a file from one path to another.
- `rename-dir`: Moves all files inside a directory, updating template hashes.
- `delete`: Unconditionally deletes a file.
- `safe-file-delete`: Deletes a file only if its current SHA256 hash matches one of the `allowed_hashes`.
- `configSectionsAdded`: Automatically appends new top-level configuration sections to `.trellis/config.yaml` using sentinel-gated checks without overwriting user customizations [/.trellis/spec/cli/backend/migrations.md:138-161]().

### Breaking Release Requirements

Any manifest with `breaking: true` and `recommendMigrate: true` must provide a `migrationGuide` (narrative for users) and `aiInstructions` (instructions for AI agents) to prevent blind migrations across major versions [/.trellis/spec/cli/backend/migrations.md:43-68]().

```mermaid
graph TD
  ManifestRegistry["ManifestRegistry"] --> LoadManifests["getAllMigrations"]
  LoadManifests --> FilterVersion["getMigrationsForVersion"]
  FilterVersion --> ExecItems["executeMigrations"]
  ExecItems --> SaveHashes["saveHashes"]
```
Sources: [/.trellis/spec/cli/backend/migrations.md:1-161]()

---

## Special Update Logic

- **Managed Markdown Block Merging**: Files like `AGENTS.md` contain managed blocks delineated by `<!-- TRELLIS:START -->` and `<!-- TRELLIS:END -->` markers. Trellis updates only the marked block, preserving surrounding user edits.
- **Platform-Specific Preservation**: Codex agent profiles (`.codex/agents/trellis-*.toml`) preserve user-set `model` and `model_reasoning_effort` fields during template rewrites.

Sources: [.trellis/spec/cli/backend/commands-update.md:80-96]()

---

## Diagram: Protection System Path Filtering

```mermaid
graph TD
    UpdateProcess["UpdateProcess"] --> CheckProtected["IsPathProtected"]
    CheckProtected -->|Yes| SkipModify["SkipModify"]
    CheckProtected -->|No| CheckSkip["IsPathInUpdateSkip"]
    CheckSkip -->|Yes| SkipModify
    CheckSkip -->|No| ApplyUpdate["ApplyUpdateOrMigration"]
```
Sources: [.trellis/spec/cli/backend/commands-update.md:77-77](), [.trellis/spec/cli/backend/migrations.md:163-172]()

---

## Lifecycle Commands: Uninstall, Ablate, and Restore

### `trellis uninstall`

Removes every Trellis-written file based on `.trellis/.template-hashes.json` while leaving user-added files intact [packages/cli/src/commands/uninstall.ts:1-18]().
- **Opaque files** are unlinked outright.
- **Structured config files** (`settings.json`, `hooks.json`, `package.json`, `config.toml`, `AGENTS.md`) pass through scrubbers (`packages/cli/src/utils/uninstall-scrubbers.ts`) that strip only Trellis-owned entries [packages/cli/src/commands/uninstall.ts:10-18](). If a structured file becomes fully empty after scrubbing, it is deleted.

### `trellis ablate` and `trellis restore`

Provide reversible full project subtraction and exact snapshot restoration from backup archives [.trellis/spec/cli/backend/index.md:35]().

---

## Implementation Details and Code Entity Mapping

The following diagrams bridge natural language concepts to exact code entities across the update and uninstallation pipelines.

### Update Pipeline Code Entity Mapping

```mermaid
graph TD
    UserCmd["UserCommandExecution"] --> UpdateFunc["updateFn:packages/cli/src/commands/update.ts:update"]
    UpdateFunc --> CollectTemplates["collectTemplateFiles:packages/cli/src/commands/update.ts:collectTemplateFiles"]
    UpdateFunc --> AnalyzeChanges["analyzeChanges:packages/cli/src/commands/update.ts:analyzeChanges"]
    UpdateFunc --> ExecMigrations["executeMigrations:packages/cli/src/commands/update.ts:executeMigrations"]
    AnalyzeChanges --> LoadHashes["loadHashes:packages/cli/src/utils/template-hash.ts:loadHashes"]
    ExecMigrations --> SaveHashes["saveHashes:packages/cli/src/utils/template-hash.ts:saveHashes"]
```
Sources: [packages/cli/src/commands/update.ts:1-1032](), [packages/cli/src/utils/template-hash.ts:1-40]()

### Uninstall and Scrubber Pipeline Code Entity Mapping

```mermaid
graph TD
    UninstallCmd["UninstallExecution:packages/cli/src/commands/uninstall.ts:uninstall"] --> CheckDirty["collectUncommittedTrellisData:packages/cli/src/commands/uninstall.ts:collectUncommittedTrellisData"]
    UninstallCmd --> BuildPlan["buildManagedRemovalPlan:packages/cli/src/utils/managed-removal.ts:buildManagedRemovalPlan"]
    BuildPlan --> ScrubHooks["scrubHooksJson:packages/cli/src/utils/uninstall-scrubbers.ts:scrubHooksJson"]
    BuildPlan --> ScrubToml["scrubCodexConfigToml:packages/cli/src/utils/uninstall-scrubbers.ts:scrubCodexConfigToml"]
    UninstallCmd --> UnlinkFiles["fs.unlinkSync"]
```
Sources: [packages/cli/src/commands/uninstall.ts:1-300](), [packages/cli/src/utils/uninstall-scrubbers.ts:1-476]()

---

Sources:
- [.trellis/spec/cli/backend/commands-update.md:1-405]()
- [.trellis/spec/cli/backend/commands-uninstall.md:1-330]()
- [.trellis/spec/cli/backend/migrations.md:1-317]()
- [packages/cli/src/commands/uninstall.ts:1-300]()
- [packages/cli/src/utils/cwd-guard.ts:1-68]()
- [packages/cli/src/utils/template-hash.ts:1-40]()
- [packages/cli/src/utils/uninstall-scrubbers.ts:1-476]()

---

# Page: Platform Configurators

# Platform Configurators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [packages/cli/src/configurators/antigravity.ts](packages/cli/src/configurators/antigravity.ts)
- [packages/cli/src/configurators/claude.ts](packages/cli/src/configurators/claude.ts)
- [packages/cli/src/configurators/codebuddy.ts](packages/cli/src/configurators/codebuddy.ts)
- [packages/cli/src/configurators/copilot.ts](packages/cli/src/configurators/copilot.ts)
- [packages/cli/src/configurators/cursor.ts](packages/cli/src/configurators/cursor.ts)
- [packages/cli/src/configurators/droid.ts](packages/cli/src/configurators/droid.ts)
- [packages/cli/src/configurators/gemini.ts](packages/cli/src/configurators/gemini.ts)
- [packages/cli/src/configurators/kilo.ts](packages/cli/src/configurators/kilo.ts)
- [packages/cli/src/templates/extract.ts](packages/cli/src/templates/extract.ts)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)

</details>



Platform Configurators form the critical integration layer between the Trellis CLI and the diverse AI code generation platforms it supports. They handle the creation, maintenance, and updating of platform-specific configuration directories in the user's project workspace (e.g., `.claude/`, `.cursor/`, `.codex/`, `.github/copilot/`, `.pi/`, `.omp/`) throughout the `init` and `update` command lifecycles.

---

## Architecture Overview

Trellis employs a **centralized registry-based architecture** to manage and unify platform support, ensuring platform metadata, template layouts, CLI flags, and configuration behaviors are consistent and easily maintainable [.trellis/spec/cli/backend/platform-integration.md:7-20]().

### Key Registries

- **AI_TOOLS (Data Registry)**:
  A record mapping platform IDs (strings like `"claude-code"`, `"cursor"`) to detailed metadata objects. This includes the platform’s config directory name, CLI flag, which template directories it uses, and capability flags such as `hasPythonHooks` and support for the `.agents/skills/` shared layer. This registry is the single source of truth for all platform properties and is declared in `packages/cli/src/types/ai-tools.ts` [packages/cli/test/regression.test.ts:29-29]().

- **PLATFORM_FUNCTIONS (Function Registry)**:
  A map from platform IDs to platform-specific behavior objects, mainly exposing a `configure` function (run on `init` and `update`) and optionally a `collectTemplates` function for enumeration of managed files. Basic platforms use the generic `fromTemplates` factory to derive a configure function from the collected template files, while platforms needing custom logic implement their own methods (e.g., `claude-code`, `codex`, `zcode`) [.trellis/spec/cli/backend/platform-integration.md:9-16]().

### Types of Data Captured Per Platform in `AI_TOOLS`

| Platform ID   | Config Dir          | CLI Flag   | Python Hooks | Supports `.agents/skills/` | Additional Managed Paths        |
|--------------|---------------------|------------|--------------|---------------------------|-------------------------------|
| `claude-code` | `.claude`           | `claude`   | Yes          | No                        |                               |
| `cursor`     | `.cursor`           | `cursor`   | Yes          | No                        |                               |
| `opencode`   | `.opencode`         | `opencode` | No           | No                        |                               |
| `codex`      | `.codex`            | `codex`    | Yes          | Yes                       | `.agents/skills`               |
| `kilo`       | `.kilocode`         | `kilo`     | No           | No                        |                               |
| `kiro`       | `.kiro`             | `kiro`     | Yes          | No                        |                               |
| `gemini`     | `.gemini`           | `gemini`   | Yes          | Yes                       | `.agents/skills`               |
| `antigravity`| `.agent`            | `antigravity` | No        | No                        |                               |
| `devin`      | `.devin`            | `devin`    | No           | No                        |                               |
| `qoder`      | `.qoder`            | `qoder`    | No           | No                        |                               |
| `codebuddy`  | `.codebuddy`        | `codebuddy`| No           | No                        |                               |
| `copilot`    | `.github/copilot`   | `copilot`  | Yes          | No                        | `.github/copilot`              |
| `droid`      | `.factory`          | `droid`    | No           | No                        |                               |
| `pi`         | `.pi`               | `pi`       | No           | Yes                       | `.agents/skills`               |
| `trae`       | `.trae`             | `trae`     | No           | No                        |                               |
| `omp`        | `.omp`              | `omp`      | No           | No                        |                               |
| `grok`       | `.grok`             | `grok`     | No           | No                        |                               |
| `kimi`       | `.kimi-code`        | `kimi`     | No           | Yes                       | `.agents/skills`               |
| `snow`       | `.snow`             | `snow`     | No           | No                        |                               |
| `zcode`      | `.zcode`            | `zcode`    | No           | No                        |                               |
| `reasonix`   | `.reasonix`         | `reasonix` | No           | No                        |                               |

Sources: [.trellis/spec/cli/backend/platform-integration.md:3-19](), [packages/cli/test/regression.test.ts:29-29]()

---

## The Configuration Process

During both `trellis init` and `trellis update`, Trellis determines the set of platforms to configure (from CLI flags or existing managed config) and calls the corresponding platform's `configure` function in `PLATFORM_FUNCTIONS`. This is the core mechanism that projects platform-specific files into the user workspace.

### Dataflow: Projecting Templates to Disk

```mermaid
graph TD
    subgraph "Trellis CLI Platform Registry"
        AI_TOOLS_REG["AI_TOOLS"] --> PLATFORM_FUNCS_REG["PLATFORM_FUNCTIONS"]
        PLATFORM_FUNCS_REG --> CONFIG_PLATFORM["configurePlatform()"]
    end

    subgraph "Template Sources"
        CONFIG_PLATFORM --> RESOLVE_CMDS["resolveCommands()"]
        CONFIG_PLATFORM --> RESOLVE_SKILLS["resolveSkills()"]
        CONFIG_PLATFORM --> COLLECT_TEMPLATES["collectPlatformTemplates()"]
    end

    subgraph "File System Projection"
        COLLECT_TEMPLATES --> RESOLVE_PLACEHOLDERS["resolvePlaceholders()"]
        RESOLVE_PLACEHOLDERS --> WRITE_TEMPLATE_MAP["writeTemplateMap()"]
        WRITE_TEMPLATE_MAP --> TARGET_DIRS["Platform config directories (.claude/, .cursor/, .codex/, etc)"]
    end
```
*Figure 1: Architectural dataflow from registry definitions to file system projection.*

Sources: [.trellis/spec/cli/backend/platform-integration.md:9-16](), [packages/cli/test/regression.test.ts:60-64]()

---

## Platform-Specific Implementation Patterns

Platform configurators adhere to a few common design patterns, tailored to platform capabilities and Trellis conventions [.trellis/spec/cli/backend/platform-integration.md:7-15]().

### 1. Python Hook Pattern

Platforms like Claude Code, Codex, Copilot, Gemini, and Cursor use Python lifecycle hooks. Their configurators produce Python hook scripts, lifecycle hook registration files, and settings JSON manifests.

- The Python command is dynamically detected and substituted via helper utilities that replace all literal `python3` strings (except shebang lines) with the resolved command on the host (`python`, `python3`, or `py -3` on Windows). This ensures consistency across platforms and machines without requiring template changes [.trellis/spec/cli/backend/platform-integration.md:15-15]().
- Claude Code writes settings and hooks, while Codex writes hook configurations and custom TOML agent configurations with preservation logic for user-edited keys [packages/cli/test/regression.test.ts:31-36]().
- Copilot configures GitHub-specific hook files under `.github/copilot` [packages/cli/test/regression.test.ts:37-37]().

Sources: [.trellis/spec/cli/backend/platform-integration.md:13-16](), [packages/cli/test/regression.test.ts:31-41]()

### 2. Shared Agent Skills Layer

Platforms supporting community skill sharing, e.g., Codex, Gemini, Pi, and Kimi, extend configuration beyond their own directories to include `.agents/skills/`. The `supportsAgentSkills` flag in `AI_TOOLS` activates this [.trellis/spec/cli/backend/platform-integration.md:11-15]().

- Skills in `.agents/skills/` are rendered using a neutral placeholder resolution that avoids platform-specific command references for maximum sharing compatibility [.trellis/spec/cli/backend/platform-integration.md:13-13]().
- For example, the Codex configurator writes `.agents/skills` despite Codex itself lacking distinct skills, providing a canonical place for user skills [.trellis/spec/cli/backend/platform-integration.md:60-67]().

Sources: [.trellis/spec/cli/backend/platform-integration.md:11-16](), [packages/cli/test/regression.test.ts:36-36]()

### 3. Template Map Pattern for Simple Platforms

Most platforms with no complex residual logic adopt the pattern:
- Define a template collection function returning a `Map<string, string>` mapping relative file paths to template content [.trellis/spec/cli/backend/platform-integration.md:52-58]().
- Use the shared factory helper to obtain a `configure()` method that writes the entire map during init and update [.trellis/spec/cli/backend/platform-integration.md:55-58]().

Platforms using this include Cursor, OpenCode, Kilo, Kiro, Gemini, Antigravity, Devin, Qoder, CodeBuddy, Copilot, Droid, Pi, Reasonix, Trae, OMP, Grok, Kimi, and Snow [.trellis/spec/cli/backend/platform-integration.md:3-3]().

Sources: [.trellis/spec/cli/backend/platform-integration.md:3-58]()

---

## Natural Language Space to Code Entity Mapping

### Diagram: Initialization & Configuration Execution Flow

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CLI_CMD["trellisInitCommand() or trellisUpdateCommand()"] --> FLAG_SEL["CLI Flags (--claude, --cursor, etc)"]
        FLAG_SEL --> DETECT_PY["resolveSupportedPython()"]
    end

    subgraph "Code_Entity_Space"
        DETECT_PY ==> SET_PY["setResolvedPythonCommand()"]
        FLAG_SEL --> AI_REG["AI_TOOLS record in ai-tools.ts"]
        AI_REG ==> PLAT_REG["PLATFORM_FUNCTIONS registry in index.ts"]
        PLAT_REG ==> RUN_CFG["configurePlatform() execution"]
        RUN_CFG --> RES_PL["resolvePlaceholders() substitution"]
        RES_PL ==> WRITE_FM["writeTemplateMap() file writer"]
    end
```
*Figure 2: Mapping user invocation down to exact runtime configurator functions.*

Sources: [packages/cli/test/regression.test.ts:28-64](), [.trellis/spec/cli/backend/platform-integration.md:9-16]()

---

## Key Classes, Functions, and Modules

| Symbol                 | Location                                                | Role                                                                                               |
|------------------------|---------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| `AI_TOOLS`             | `packages/cli/src/types/ai-tools.ts`                    | Registry of all supported AI platforms and their static configuration metadata.                   |
| `PLATFORM_FUNCTIONS`   | `packages/cli/src/configurators/index.ts`               | Maps AI tool IDs to their platform-specific `configure` and `collectTemplates` functions.          |
| `fromTemplates()`      | `packages/cli/src/configurators/index.ts`               | Helper to create a basic platform configurator that writes a static template map.                |
| `configurePlatform()`  | `packages/cli/src/configurators/index.ts`               | Utility called by CLI commands to invoke platform configure methods.                              |
| `resolvePlaceholders()`| `packages/cli/src/configurators/shared.ts`              | Replaces template variables (e.g., `{{PYTHON_CMD}}`, `{{CLI_FLAG}}`) in content.                  |
| `getConfiguredPlatforms()` | `packages/cli/src/configurators/index.ts`           | Detects configured platforms in workspace based on Trellis-owned files.                         |

Sources: [packages/cli/test/regression.test.ts:28-64](), [.trellis/spec/cli/backend/platform-integration.md:9-19]()

---

### Sources

- [packages/cli/test/regression.test.ts:28-64]()
- [.trellis/spec/cli/backend/platform-integration.md:3-67]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [packages/cli/src/configurators/workflow.ts](packages/cli/src/configurators/workflow.ts)
- [packages/cli/src/templates/claude/agents/trellis-check.md](packages/cli/src/templates/claude/agents/trellis-check.md)
- [packages/cli/src/templates/claude/agents/trellis-implement.md](packages/cli/src/templates/claude/agents/trellis-implement.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-check.md](packages/cli/src/templates/codebuddy/agents/trellis-check.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-implement.md](packages/cli/src/templates/codebuddy/agents/trellis-implement.md)
- [packages/cli/src/templates/cursor/agents/trellis-check.md](packages/cli/src/templates/cursor/agents/trellis-check.md)
- [packages/cli/src/templates/cursor/agents/trellis-implement.md](packages/cli/src/templates/cursor/agents/trellis-implement.md)
- [packages/cli/src/templates/cursor/agents/trellis-research.md](packages/cli/src/templates/cursor/agents/trellis-research.md)
- [packages/cli/src/templates/kiro/agents/trellis-check.json](packages/cli/src/templates/kiro/agents/trellis-check.json)
- [packages/cli/src/templates/kiro/agents/trellis-implement.json](packages/cli/src/templates/kiro/agents/trellis-implement.json)
- [packages/cli/src/templates/kiro/agents/trellis-research.json](packages/cli/src/templates/kiro/agents/trellis-research.json)
- [packages/cli/src/templates/opencode/agents/trellis-check.md](packages/cli/src/templates/opencode/agents/trellis-check.md)
- [packages/cli/src/templates/opencode/agents/trellis-implement.md](packages/cli/src/templates/opencode/agents/trellis-implement.md)
- [packages/cli/src/templates/trellis/gitattributes.txt](packages/cli/src/templates/trellis/gitattributes.txt)
- [packages/cli/src/templates/trellis/index.ts](packages/cli/src/templates/trellis/index.ts)
- [packages/cli/test/templates/cursor.test.ts](packages/cli/test/templates/cursor.test.ts)

</details>



The Trellis Template System is the core mechanism for projecting platform-specific configurations, AI agents, lifecycle hooks, and developer workflows into a user's repository. It manages platform-specific templates stored under `packages/cli/src/templates/`, exposing them via `extract.ts` and `index.ts` files, and ensures environment-specific placeholders like `{{PYTHON_CMD}}` are resolved correctly during `trellis init` or `trellis update` commands.

## Template Architecture

Templates in Trellis are organized by platform and functional role such as commands, agents, hooks, and skills. The root directory for templates is:

```
packages/cli/src/templates/
```

Each platform or shared component maintains its own subdirectory structure here for modularity and maintainability.

### Directory Structure

- **`trellis/`**  
  Core Trellis infrastructure templates including Python workflow scripts (`scripts/`), markdown references, and workflow artifacts. These contain reusable code libraries common across platforms and dogfooded scripts used internally and deployed to user projects.  
  See: [packages/cli/src/templates/trellis/index.ts:1-20]()

- **Platform Directories**  
  Examples include `claude/`, `cursor/`, `codex/`, `gemini/`, `kiro/`, `copilot/`, `zcode/`, `snow/`, etc. Each contains platform-specific commands, agents (subagents), lifecycle hooks, and platform settings/config files.  
  Example: Kiro agents, hooks, and configuration templates are located under `kiro/`.  
  See: [packages/cli/src/templates/kiro/agents/trellis-check.json:1-26]()

- **`shared-hooks/`**  
  Contains Python hook scripts meant to be reused across multiple platforms for injecting context, workflow state, and session data in AI lifecycle hooks. These hooks improve multi-agent coordination and environment consistency.  
  See: [packages/cli/src/templates/trellis/index.ts:33-66]()

- **`markdown/spec/`**  
  Holds generic markdown templates for specification documentation and developer thinking guides, which are then used or extended by project developers.  
  See: [packages/cli/src/configurators/workflow.ts:17-38]()

Sources: [packages/cli/src/templates/trellis/index.ts:1-20](), [packages/cli/src/templates/kiro/agents/trellis-check.json:1-26](), [packages/cli/src/configurators/workflow.ts:17-38]()

### Template Exposure and Distribution

Each template directory includes `index.ts` or similar modules exporting functions that return templates as structured data:

- `getAllAgents()`, `getAllHooks()`, and `getConfigTemplate()` return arrays or maps of file path → content for platform components, e.g., Kiro or Cursor agents and hooks.  
- `getAllScripts()` returns script templates like Python workflow scripts from the `trellis/` directory.

These export functions are consumed by configurator functions (e.g., in `workflow.ts`) to write templates to disk under the proper project directories during `trellis init` and `update`.

Extraction utilities like `extract.ts` provide a bridge between source code template files and in-memory runtime representations, enabling flexible access and packaging.  
See: [packages/cli/src/configurators/workflow.ts:5-6](), [packages/cli/src/templates/trellis/index.ts:33-66](), [packages/cli/src/templates/trellis/index.ts:137-142]()

#### Diagram: Natural Language to Code Entity Mapping — Template Extraction and Distribution

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["CoreTrellisTaskLogic"]
        S2["PlatformAgentDefinitions"]
        S3["SharedHookLogic"]
        S4["PlatformConfigWorkflow"]
    end

    subgraph "CodeEntitySpace"
        T1["packages/cli/src/templates/trellis/scripts/"]
        T2["packages/cli/src/templates/cursor/agents/"]
        T3["packages/cli/src/templates/trellis/scripts/common/"]
        T4["packages/cli/src/templates/trellis/config.yaml"]
    end

    subgraph "ConfiguratorsAndHelpers"
        C1["copyTrellisDir()"]
        C2["getAllAgents()"]
        C3["getAllScripts()"]
        C4["writeFile()"]
    end

    subgraph "DeployedWorkspaceEntities"
        W1[".trellis/scripts/"]
        W2[".cursor/agents/"]
        W3[".trellis/scripts/common/"]
        W4[".trellis/config.yaml"]
    end

    S1 --> T1
    S2 --> T2
    S3 --> T3
    S4 --> T4

    T1 --> C1
    T2 --> C2
    T3 --> C3
    T4 --> C4

    C1 --> |"fs.cpSync()"| W1
    C2 --> |"writeFile()"| W2
    C3 --> |"writeFile()"| W3
    C4 --> |"writeFile()"| W4
```

Sources: [packages/cli/src/templates/trellis/index.ts:1-20](), [packages/cli/src/configurators/workflow.ts:5-189](), [packages/cli/src/templates/trellis/index.ts:137-142]()

---

## Placeholder Resolution

Trellis templates contain placeholders that must be dynamically substituted with platform- or environment-specific values at the time they are written to disk (typically during `trellis init` or `trellis update`).

### Python Command Resolution at Write-Time

The `{{PYTHON_CMD}}` placeholder is a critical example. Trellis detects the appropriate Python executable command on the host system at runtime because it varies by platform and installation:

- Windows commonly uses `python`.
- Unix-like systems generally use `python3`.

The detected command is cached using `setResolvedPythonCommand()` during initialization. When writing templates, every `{{PYTHON_CMD}}` token is replaced by the resolved command string, except in shebang lines to preserve script execution behavior.

This replacement is efficiently performed by the function `replacePythonCommandLiterals(content: string): string` in `shared.ts`, which applies this replacement broadly within template strings.  
See: [packages/cli/src/configurators/shared.ts:41-90]()

### Resolving Platform-Specific Template Context Placeholders

Other placeholders are resolved via the function `resolvePlaceholders(content: string, context: TemplateContext): string` which supports conditional blocks and dynamic reference tokens.

The typical usage pattern is to provide the platform-specific `TemplateContext` object from the `AI_TOOLS[platform].templateContext` metadata when resolving.  
See: [packages/cli/src/configurators/shared.ts:50-169]()

Sources: [packages/cli/src/configurators/shared.ts:41-169]()

---

## Internal Hook Infrastructure

The Trellis core provides a set of Python lifecycle hook scripts that serve as reusable, platform-agnostic modules injected into AI session contexts to enhance consistency, context sharing, and multi-agent coordination.

These shared hooks are shipped selectively based on platform capabilities encoded in `SHARED_HOOKS_BY_PLATFORM`. Key hooks include:

| Hook Script                   | Function                                                                 | Applicable Platforms / Classes                          |
|------------------------------|-------------------------------------------------------------------------|-------------------------------------------------------|
| `session-start.py`            | Injects initial session context: git state, spec indexes, active tasks  | All platforms with `SessionStart` event, except Codex and Copilot |
| `inject-workflow-state.py`    | Injects workflow-state breadcrumbs into each user prompt (turn)          | All platforms supporting `UserPromptSubmit` event     |
| `inject-subagent-context.py`  | Injects context markers to sub-agents' isolated environments               | Platforms with native subagent support (Claude, Cursor, Kiro, OpenCode) |
| `inject-shell-session-context.py` | Exports active session info before shell commands                      | Enables `task.py` or similar tools to link shell contexts |

These hooks provide crucial cross-cutting capabilities for managing session state, multi-agent workflows, and guarding against agent recursion. Their source scripts are dogfooded internally by Trellis itself for parity and validations.

A regression test ensures that the `packages/cli/src/templates/trellis/scripts/common/` Python files remain byte-identical with the deployed `.trellis/scripts/common/` directory.  
See: [packages/cli/src/templates/trellis/index.ts:33-66]()

#### Diagram: Natural Language to Code Entity Mapping — Initialization Flow with Hooks

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["RunTrellisInitCommand"]
        A2["SelectKiroPlatform"]
        A3["WriteKiroAgentsAndHooks"]
    end

    subgraph "CodeEntitySpace"
        C1["createWorkflowStructure()"]
        C2["getAllAgents()"]
        C3["ensureDir()"]
        C4["replacePythonCommandLiterals()"]
    end

    subgraph "GeneratedFileSystem"
        F1[".trellis/agents/"]
        F2[".kiro/agents/trellis-check.json"]
        F3[".kiro/hooks/inject-subagent-context.py"]
    end

    A1 --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4

    C2 --> F1
    C3 --> F2
    C4 --> F3
```

Sources: [packages/cli/src/templates/trellis/index.ts:33-66](), [packages/cli/src/configurators/workflow.ts:125-175](), [packages/cli/src/templates/kiro/agents/trellis-check.json:1-26]()

---

## Platform Integration Patterns via Templates

### Recursion Guards in Subagent Templates

Templates for sub-agents, such as the Kiro, Cursor, or OpenCode `trellis-implement` and `trellis-check` agents, include explicit developer instructions forbidding spawning recursive sub-agents of the same or sibling types. This is a safeguard against infinite recursive agent spawning and to prevent deadlocks in the multi-agent task execution model.

For example, the `trellis-implement.md` and `trellis-check.md` agent templates contain sections that:

- Assert the current agent is already the dispatched sub-agent.
- Prohibit spawning further `trellis-implement` or `trellis-check` sub-agents.
- Treat workflow metadata as main session instructions only.

This blocking logic is embedded in the markdown or JSON agent template files distributed per platform.  
See: [packages/cli/src/templates/cursor/agents/trellis-implement.md:10-16](), [packages/cli/src/templates/kiro/agents/trellis-check.json:10-18]()

### Configuration Version Compatibility

Certain platform-specific template config files explicitly omit unsupported or incompatible blocks to ensure backward compatibility and smooth initialization.

Trellis enforces safety constraints across template rendering, such as enforcing explicit tool lists and hook bindings in generated platform manifests like Kiro JSON configurations or Cursor markdown frontmatter.  
See: [packages/cli/src/templates/kiro/agents/trellis-implement.json:1-26]()

### Template Marketplace Integration

While many templates are bundled inside the CLI package, others such as spec and skill templates may be remotely fetched from the Trellis marketplace.

The CLI uses `template-fetcher.ts` to download and cache templates from the marketplace registry into `.trellis/spec/` and platform folders during `init` or `update`, ensuring users have the latest approved project scaffolding and shared skills.

This mechanism allows enriching or overriding bundled templates with marketplace-driven variants.  
See: [packages/cli/src/configurators/workflow.ts:60-61]()

Sources: [packages/cli/src/templates/cursor/agents/trellis-implement.md:10-16](), [packages/cli/src/templates/kiro/agents/trellis-check.json:10-18](), [packages/cli/src/templates/kiro/agents/trellis-implement.json:1-26](), [packages/cli/src/configurators/workflow.ts:60-61]()

---

# Summary Table of Key Template Categories and Files

| Template Category   | Directory Location                 | Key Files / Exports                     | Usage                                    |
|--------------------|----------------------------------|---------------------------------------|------------------------------------------|
| Trellis Core       | `templates/trellis/`              | `index.ts` exports script and agents  | Core scripts copied during `trellis init` |
| Kiro               | `templates/kiro/`                | JSON agents (`trellis-check.json`)     | Kiro platform-specific templates         |
| Cursor             | `templates/cursor/`               | Agent markdown files (`trellis-implement.md`) | Cursor platform-specific agents          |
| Shared Hooks       | `templates/trellis/scripts/common/` | Python hook scripts                    | Shared lifecycle hooks injected per platform |
| Markdown Specs      | `templates/markdown/`             | Markdown docs for guides and specs     | Spec docs and thinking guides            |

Sources: [packages/cli/src/templates/trellis/index.ts:1-142](), [packages/cli/src/templates/kiro/agents/trellis-check.json:1-26](), [packages/cli/src/templates/cursor/agents/trellis-implement.md:1-50]()

---

# Conclusion

The Trellis Template System is a foundational layer enabling diverse AI coding platforms to bootstrap consistent environments. It combines:

- Structured template storage by platform and function.
- Export helpers like `getAllAgents()` to access templates programmatically.
- Dynamic placeholder replacement at write time based on system detection and platform context.
- Shared Python lifecycle hooks that unify context injection and agent behavior.
- Compatibility management to handle platform version differences smoothly.

Understanding the data flow from source templates through extractor functions to deployed files on disk, including how placeholders are resolved, equips developers and integrators to extend, customize, or debug Trellis multi-platform workflows effectively.

Sources: [packages/cli/src/templates/trellis/index.ts:1-142](), [packages/cli/src/configurators/workflow.ts:5-189](), [packages/cli/src/configurators/shared.ts:41-169]()

---

# Page: Task Management System

# Task Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/common/tasks.py](.trellis/scripts/common/tasks.py)
- [.trellis/scripts/common/types.py](.trellis/scripts/common/types.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/common/tasks.py](packages/cli/src/templates/trellis/scripts/common/tasks.py)
- [packages/cli/src/templates/trellis/scripts/common/types.py](packages/cli/src/templates/trellis/scripts/common/types.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)

</details>



The **Task Management System** forms the core coordination layer of Trellis, transforming high-level development goals into well-structured, machine-readable tasks that drive AI agent context and decision-making. It provides a clear task lifecycle, a structured directory layout, metadata schemas, and context injection mechanisms to ensure AI agents—alongside human developers—have all necessary information about the current work state.

---

### The Big Picture: From Natural Language Spec to Task Artifacts

Trellis bridges the gap between "Natural Language Space"—documents like specifications and human-readable requirements—and "Code Entity Space"—structured task files, AI context manifests, and task management scripts. The architecture maintains all decision points and progress as accessible, machine-friendly artifacts to both human and AI participants.

```mermaid
%% Task System Context Flow %%
graph TD
    subgraph NaturalLanguageSpace
        Spec[".trellis/spec/**/*.md"]
        PRD["task_dir/prd.md"]
    end

    subgraph CodeEntitySpace
        TaskJSON[".trellis/tasks/task_dir/task.json"]
        ContextFiles[".trellis/tasks/task_dir/*.jsonl"]
        TaskPy[".trellis/scripts/task.py"]
        TaskStore["common.task_store"]
        TaskContext["common.task_context"]
    end

    Spec -->|Informs| PRD
    PRD -->|Defines| TaskJSON
    TaskPy -->|"cmd_create()"| TaskStore
    TaskStore -->|"write_json()"| TaskJSON
    TaskPy -->|"cmd_add_context()"| TaskContext
    TaskContext -->|"append JSONL entries"| ContextFiles
```

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:7-24]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-16]() [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-20]()

---

### Task Directory Structure

Each task resides in its own directory inside `.trellis/tasks/` during active development, and is moved to `.trellis/tasks/archive/` once completed and archived. The structure is uniform to support tooling and AI workflows:

| File             | Role         | Description                                                                                     |
|------------------|--------------|-------------------------------------------------------------------------------------------------|
| `task.json`      | **State**    | Central metadata file containing task status, assignee, priority, task hierarchy links, etc.    |
| `prd.md`         | **Reqs**     | Product Requirements Document containing the feature goals and specifications                    |
| `implement.jsonl`| **Context**  | JSON Lines file listing code files and context for the Implement agent                           |
| `check.jsonl`    | **Verify**   | JSON Lines file listing files and tests relevant for verification and quality assurance         |

Additional optional files include `design.md`, `implement.md`, `codex-review-output.txt` (code review results), and a `research/` folder for exploratory notes. Subtask relationships are encoded by linking child tasks to parents using commands like `add-subtask`.

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:32-42]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:165-186]() [.trellis/scripts/task.py:6-23]()

---

### The Task Lifecycle

Task state and transitions are centrally managed by the Python `task.py` script leveraging a discrete state machine:

**Key Task States:**

- `planning` — Task being scoped and described.
- `in_progress` — Active development; triggered by `task.py start`.
- `completed` — Marked once development finishes and ready for archive.
- `archived` — Task moved under `.trellis/tasks/archive/` (organized by year-month).

```mermaid
%% Task Lifecycle State Machine and Hooks %%
graph LR
    StartNode["[*]"] --> Created["Created planning"]
    Created --> Active["Active in_progress"]
    Active --> Finished["Finished"]
    Finished --> Archived["Archived archived"]

    subgraph LifecycleHooks
        after_create["after_create"]
        after_start["after_start"]
        after_finish["after_finish"]
    end

    Created -.->|run_task_hooks()| after_create
    Active -.->|run_task_hooks()| after_start
    Finished -.->|run_task_hooks()| after_finish
```

- On `create`, the task initializes with `planning` status and empty curated JSONL context files for sub-agent capable platforms.
- The `start` command records the current Git branch and switches status to `in_progress`.
- The `finish` command clears the active task pointer but does **not** automatically archive the task.
- Archiving via `archive` moves the task and related files into the archive directory, partitioned by month.

For full command reference, state machine details, subtask handling, JSONL protocols, and hooks, see [Task Lifecycle and task.py](#3.1).

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:83-169]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:14-70]() [.trellis/scripts/task.py:6-23]()

---

### Context Injection and Session Tracking

The Task Management System anchors the contextual information AI agents require by:

- Utilizing curated JSON Lines context manifests (`implement.jsonl`, `check.jsonl`, etc.) to enumerate relevant code paths and documents.
- Maintaining an active task pointer per developer session in `.trellis/.runtime/sessions/`; resolved dynamically via `resolve_active_task()`.
- Logging developer sessions and AI interactions in `.trellis/workspace/<developer>/` journals.
- Injecting context into AI agents at runtime using hook scripts such as `inject-subagent-context.py` and `get_context.py`.

```mermaid
%% Context Injection Architecture %%
graph TD
    TaskPy[".trellis/scripts/task.py"]
    SessionFiles[".trellis/.runtime/sessions/session"]
    JSONLContext[".trellis/tasks/task/*.jsonl"]
    WorkspaceJournals[".trellis/workspace/dev/journal.md"]
    Hooks["inject-subagent-context.py & get_context.py"]

    TaskPy --> SessionFiles
    TaskPy --> JSONLContext
    SessionFiles --> Hooks
    JSONLContext --> Hooks
    Hooks --> WorkspaceJournals
```

See [Context Injection and Session Scripts](#3.2) for deep exploration.

Sources:  
[packages/cli/src/templates/trellis/scripts/common/task_context.py:60-121]() [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-137]() [.trellis/scripts/task.py:119-135]()

---

### Workflow State Machine

Trellis uses a single source of truth to represent workflow state stored in the `workflow.md` file.

- Tagged breadcrumb blocks `[workflow-state:STATUS]` encode the current phase with machine-parsable status indicators.
- `workflow_phase.py` reads `workflow.md` and extracts active phases programmatically.
- The state supports filtering by platform to tailor workflow for specific AI environments.
- This state is injected into prompt context every AI turn via hooks.

Details and parsing strategies are covered in [Workflow State Machine](#3.3).

Sources:  
[.trellis/spec/cli/backend/platform-integration.md:1-80]() [packages/cli/src/templates/trellis/scripts/task.py:32-40]()

---

### Session Identity and Isolation

Trellis supports concurrent AI sessions running workflows with isolated environments and runtime session pointers:

```mermaid
%% Session Identity and Isolation Overview %%
graph TD
    subgraph SessionRuntime
        SessionDir[".trellis/.runtime/sessions/"]
        ContextKey["contextKey() Resolution"]
        StalePointers["Stale Pointer Detection"]
    end

    subgraph IsolationMechanisms
        Fallback["Single-Session Fallback"]
        IsolationFixes["Fallback Isolation Fixes"]
    end

    SessionDir --> ContextKey
    ContextKey --> StalePointers
    StalePointers --> Fallback
    Fallback --> IsolationFixes
```

- Context keys identify distinct execution contexts across platforms.
- `.trellis/.runtime/sessions/` tracks active session associations.
- `contextKey()` resolution precedence handles stale pointers and fallback isolation.

For thorough descriptions of session isolation and context key resolution, see [Session Identity and Isolation](#3.4).

Sources:  
[packages/cli/src/templates/trellis/scripts/task.py:60-70]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:67-69]() [packages/cli/src/templates/trellis/scripts/task.py:171-178]()

---

This page has provided a concise high-level summary of the Trellis Task Management System, covering:

- Task lifecycle and state transitions
- Directory and file layout in `.trellis/tasks/`
- `task.json` as the single source of truth schema
- Context injection for AI agents via curated JSONL manifests
- Workflow state machine and its role in session context
- Session identity and isolation architecture

For detailed command references, lifecycle hooks, session management scripts, workflow parsing, and pipeline orchestration, please consult these child pages:

- [Task Lifecycle and task.py](#3.1)  
- [Context Injection and Session Scripts](#3.2)  
- [Workflow State Machine](#3.3)  
- [Session Identity and Isolation](#3.4)  

---

**End of Task Management System (Section 3)**

Sources (full list):  
[packages/cli/src/templates/trellis/scripts/task.py:1-189]() [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190]() [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-197]() [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-137]() [.trellis/scripts/task.py:1-189]() [.trellis/spec/cli/backend/platform-integration.md:1-80]()

---

# Page: Task Lifecycle and task.py

# Task Lifecycle and task.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/active_task.py](.trellis/scripts/common/active_task.py)
- [.trellis/scripts/common/paths.py](.trellis/scripts/common/paths.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/common/task_utils.py](.trellis/scripts/common/task_utils.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/active_task.py](packages/cli/src/templates/trellis/scripts/common/active_task.py)
- [packages/cli/src/templates/trellis/scripts/common/paths.py](packages/cli/src/templates/trellis/scripts/common/paths.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/common/task_utils.py](packages/cli/src/templates/trellis/scripts/common/task_utils.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)

</details>



This page provides a detailed technical reference for the Trellis task management system as implemented primarily via the `task.py` script and its auxiliary modules. It explains the task lifecycle, the `task.json` state machine, the subtask hierarchy, JSONL context files used to drive AI agents, and lifecycle hooks hooking into the commands.

---

## Overview

Trellis models each task as a directory under `.trellis/tasks/`, where each task folder contains:

- A `task.json` file representing the task metadata and state.
- Context files in JSON Lines (JSONL) format (e.g., `implement.jsonl`, `check.jsonl`) providing curated context for AI sub-agents.

Task state and lifecycle transitions are orchestrated via CLI commands implemented as Python functions in `task.py`. The design supports hierarchical subtasks, ties with git branch metadata, priority, assignee, and monorepo package scoping.

Sources: [packages/cli/src/templates/trellis/scripts/task.py:1-189](), [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190]()

---

## Task Execution Flow

The typical task lifecycle from creation to archival through the system’s commands is summarized below. This flow shows how commands mutate task state, create directories and JSONL manifests, and manage active task context used by AI agents:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Intent"]
    end

    subgraph "CodeEntitySpace: task.py"
        CmdCreate["cmd_create()"]
        TaskDir[".trellis/tasks/YYYY-MM-DD-slug/"]
        CmdStart["cmd_start()"]
        ActiveTaskFile[".trellis/.runtime/sessions/<session_id>/active_task"]
        CmdFinish["cmd_finish()"]
        CmdArchive["cmd_archive()"]
        ArchiveDir[".trellis/tasks/archive/YYYY-MM/"]
    end

    User -->| "trellis start (new)" | CmdCreate
    CmdCreate -->| "Creates task dir + seeds context" | TaskDir
    TaskDir --> CmdStart
    CmdStart -->| "Runs after_start hooks & records branch" | ActiveTaskFile
    ActiveTaskFile --> CmdFinish
    CmdFinish -->| "Run after_finish hooks and clear active" | TaskDir
    TaskDir --> CmdArchive
    CmdArchive --> ArchiveDir
```

- **Create (`cmd_create`)**: Creates a new task directory with seeded context files if applicable.
- **Start (`cmd_start`)**: Sets the task as the active one, updating status and recording the current git branch.
- **Finish (`cmd_finish`)**: Clears the active task pointer while executing after-finish hooks.
- **Archive (`cmd_archive`)**: Moves completed tasks to the archive folder organized by year-month.

Sources: [packages/cli/src/templates/trellis/scripts/task.py:83-169](), [packages/cli/src/templates/trellis/scripts/common/task_store.py:224-300]()

---

## Command Reference

The `task.py` script routes commands to specific functions, mostly imported from `common.task_store` and `common.task_context`. Key commands and handlers:

| Command | Handler Function        | Description                                                                                  |
|---------|------------------------|----------------------------------------------------------------------------------------------|
| `create` | `cmd_create`           | Create a new task directory and `task.json`, with optional parent linkage and package scoping. Seeds JSONL context files conditionally. |
| `start` | `cmd_start`             | Make task active, flip status from `planning` to `in_progress`, record current git branch if unset. |
| `finish` | `cmd_finish`           | Clear active task pointer, run after-finish hooks.                                          |
| `archive` | `cmd_archive`         | Move completed task directory to archive (organized by year-month).                         |
| `add-context` | `cmd_add_context`  | Append an entry to a JSONL context file inside the task directory.                          |
| `list` | `cmd_list`               | List all active tasks with hierarchy and status details.                                   |
| `add-subtask` | `cmd_add_subtask` | Link child task to parent by updating the parent’s children list and child's parent field.  |
| `remove-subtask` | `cmd_remove_subtask` | Unlink child task from parent.                                                         |
| `set-branch` | `cmd_set_branch`    | Set the git branch associated explicitly with the task.                                  |
| `set-base-branch` | `cmd_set_base_branch` | Set the PR target branch for the task.                                             |
| `set-scope` | `cmd_set_scope`      | Set PR title scope metadata.                                                              |
| `set-meta` | `cmd_set_meta`        | Set arbitrary key-value metadata on a task.                                               |
| `current` | `cmd_current`          | Show current active task information.                                                     |
| `validate` | `cmd_validate`        | Validate JSONL context files for correctness and hygiene.                                 |
| `list-context` | `cmd_list_context` | List entries inside JSONL context files.                                                 |

These commands parse CLI arguments and call underlying functions implemented mainly in `common.task_store.py` and `common.task_context.py` which contain the business logic.

Sources: [packages/cli/src/templates/trellis/scripts/task.py:7-70](), [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190](), [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-197]()

---

## The task.json State Machine and Subtask Hierarchy

### Task JSON Schema

Each task directory contains a `task.json` file which encodes the task metadata and lifecycle state. Important fields:

- `status`: Lifecycle state. Typical values include `"planning"`, `"in_progress"`, `"completed"`.
- `title`, `description`: Task metadata.
- `assignee`: Developer assigned.
- `priority`: Severity or urgency (e.g., P0-P3).
- `branch`: Git branch associated with the task.
- `base_branch`: Git branch targeted for PR merges.
- `package`: Monorepo package scope.
- `parent`: The directory path of a parent task.
- `children`: List of directory paths of child subtasks.

Helper functions enforce that `children` is always a list, repairing malformed or absent values gracefully [packages/cli/src/templates/trellis/scripts/common/task_store.py:165-187]().

### Status Transitions

The main state transitions supported by commands follow:

```mermaid
stateDiagram-v2
    [*] --> planning
    planning --> in_progress : "cmd_start()"
    in_progress --> completed : "cmd_finish()"
    completed --> archived : "cmd_archive()"
```

- `cmd_start` flips `"planning"` to `"in_progress"` and records the current git branch if unset, using a tolerant read-write approach that logs warnings but continues despite malformed JSON [packages/cli/src/templates/trellis/scripts/task.py:83-169]().
- `cmd_finish` marks tasks as completed and clears active task pointer.
- `cmd_archive` moves completed tasks directory under an archive hierarchy by year and month.

### Subtask Hierarchy

- Tasks organize hierarchically via `parent` and `children` fields.
- `cmd_add_subtask` and `cmd_remove_subtask` commands manage these links.
- Progress tracking functions compute completion percent based on subtasks.

The hierarchy enables complex task tree structures with clear dependency navigation.

Sources: [packages/cli/src/templates/trellis/scripts/task.py:83-169](), [packages/cli/src/templates/trellis/scripts/common/task_store.py:165-187]()

---

## Context Injection and JSONL Files

### JSONL Context Manifests

Trellis uses JSON Lines format files inside each task directory to curate AI agent context:

- `implement.jsonl` — For implementation (coding) sub-agents.
- `check.jsonl` — For code review / checking sub-agents.

Each line in these files is a JSON object entry with fields:

- `"file"`: Path relative to repo root, representing a file or directory.
- `"type"`: Optional, `"directory"` if the entry is a directory.
- `"reason"`: Explanation or note for why this context is included.

These files are appended to during planning or manually by the `add-context` command.

### Seeding Context

At task creation, depending on sub-agent platform directories detected in the repo, empty or seed entries are created in `implement.jsonl` and `check.jsonl`:

- The presence of any sub-agent platform directory triggers JSONL seeding [packages/cli/src/templates/trellis/scripts/common/task_store.py:120-139]().
- The seeding creates empty files or a minimal example for guiding AI planning.
- Subsequent calls to `add-context` append new entries.

### Context Assembly Data Flow

```mermaid
graph LR
    subgraph "Storage Layer"
        TaskJSON["task.json"]
        ImplJSONL["implement.jsonl"]
        CheckJSONL["check.jsonl"]
    end

    subgraph "Code Layer: task_store.py"
        HasPlatform["_has_subagent_platform()"]
        WriteSeed["_write_seed_jsonl()"]
        CmdCreate["cmd_create()"]
    end

    subgraph "AI Platform Directories"
        Claude[".claude/"]
        OpenCode[".opencode/"]
        Cursor[".cursor/"]
        Codex[".codex/"]
    end

    CmdCreate --> HasPlatform
    HasPlatform -->| "If any sub-agent platform detected" | WriteSeed
    WriteSeed --> ImplJSONL
    WriteSeed --> CheckJSONL

    ImplJSONL -->| "Read by hooks" | Claude
    ImplJSONL -->| "Read by hooks" | OpenCode
    CheckJSONL -->| "Read by hooks" | Claude
    CheckJSONL -->| "Read by hooks" | OpenCode
```

### Usage by Platform Hooks

Platform-specific hooks like `inject-subagent-context.py` read these JSONL manifests at sub-agent invocation to supply curated context files and directories to AI agents automatically:

- These hooks are implemented per platform and follow a shared pattern.
- The hooks detect the active task and read `implement.jsonl`, `check.jsonl` to assemble context.
- This lets AI agents autonomously access relevant code, spec, and research content.

Sources: [packages/cli/src/templates/trellis/scripts/common/task_store.py:120-139](), [packages/cli/src/templates/trellis/scripts/common/task_context.py:62-121](), [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-188]()

---

## Lifecycle Hooks

Trellis provides extensible lifecycle hooks configured in `.trellis/config.yaml` under the `hooks:` key. These run Python scripts at specific task lifecycle events:

| Hook           | Description                                                                                   |
|----------------|-----------------------------------------------------------------------------------------------|
| `after_create` | Runs immediately after successful creation of a new task directory; useful for post-creation scripts. |
| `after_start`  | Runs after `cmd_start` sets the active task. Prints status and informs on context injection progress. Works in degraded mode, tolerating missing session identity [packages/cli/src/templates/trellis/scripts/task.py:83-169](). |
| `after_finish` | Runs after `cmd_finish` clears the active task.                                              |
| `after_archive`| Triggers after a task is archived; suitable for cleanup or external notification scripts.    |

These hooks are invoked via the common utility `run_task_hooks` [packages/cli/src/templates/trellis/scripts/common/task_utils.py:85-105](), allowing users to customize task lifecycle side effects such as notifying chat systems, logging, or triggering external automation.

Sources: [packages/cli/src/templates/trellis/scripts/task.py:83-169](), [packages/cli/src/templates/trellis/scripts/common/task_utils.py:85-105]()

---

## Monorepo and Package Resolution

For monorepos, task scoping is important to inject appropriate spec context restricted to a package boundary.

- `is_monorepo()` detects if the repo configuration demands per-package handling.
- Validation functions ensure the CLI-supplied package exists.
- `resolve_package()` chooses the package from CLI arg, `task.json.package`, or default config.

During task creation (`cmd_create`), this package resolution controls what spec layers and guides are auto-injected into the task’s AI context, ensuring relevant scoping and avoiding confusion in large monorepos.

Sources: [packages/cli/src/templates/trellis/scripts/common/task_store.py:30-60]()

---

## Summary Diagram: Mapping Natural Language Concepts to Code Entities in task.py

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserIntent["User Intent"]
        TaskLifecycle["Task Lifecycle Management"]
        ContextInjection["AI Agent Context Injection"]
    end

    subgraph "CodeEntitySpace: task.py and Common Modules"
        TaskPy["task.py CLI Entry Point"]
        CmdCreate["cmd_create() in common.task_store"]
        CmdStart["cmd_start() in task.py"]
        CmdFinish["cmd_finish() in task.py"]
        CmdArchive["cmd_archive() in common.task_store"]
        CmdAddContext["cmd_add_context() in common.task_context"]
        HooksRunner["run_task_hooks()"]
        TaskJsonSM["task.json State Machine"]
        JsonlContextFiles["implement.jsonl, check.jsonl"]
        SubtaskLogic["Subtask linkage in task.json"]
    end

    UserIntent -->| "Create / Start / Finish / Archive" | TaskLifecycle
    TaskLifecycle --> TaskPy

    TaskPy --> CmdCreate
    TaskPy --> CmdStart
    TaskPy --> CmdFinish
    TaskPy --> CmdArchive
    TaskPy --> CmdAddContext

    CmdCreate --> TaskJsonSM
    CmdCreate --> JsonlContextFiles
    CmdStart --> TaskJsonSM
    CmdStart --> HooksRunner
    CmdFinish --> HooksRunner
    CmdArchive --> TaskJsonSM

    JsonlContextFiles --> ContextInjection
    SubtaskLogic --> TaskJsonSM
```

Sources: [packages/cli/src/templates/trellis/scripts/task.py:1-189](), [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190](), [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-197]()

---

# Page: Context Injection and Session Scripts

# Context Injection and Session Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/scripts/add_session.py](.trellis/scripts/add_session.py)
- [.trellis/scripts/common/developer.py](.trellis/scripts/common/developer.py)
- [.trellis/scripts/common/git.py](.trellis/scripts/common/git.py)
- [.trellis/scripts/common/io.py](.trellis/scripts/common/io.py)
- [.trellis/scripts/common/packages_context.py](.trellis/scripts/common/packages_context.py)
- [.trellis/scripts/common/session_context.py](.trellis/scripts/common/session_context.py)
- [.trellis/spec/cli/backend/directory-structure.md](.trellis/spec/cli/backend/directory-structure.md)
- [.trellis/spec/cli/backend/filesystem-safety.md](.trellis/spec/cli/backend/filesystem-safety.md)
- [.trellis/spec/cli/backend/script-conventions.md](.trellis/spec/cli/backend/script-conventions.md)
- [.trellis/workspace/index.md](.trellis/workspace/index.md)
- [packages/cli/src/templates/trellis/scripts/add_session.py](packages/cli/src/templates/trellis/scripts/add_session.py)
- [packages/cli/src/templates/trellis/scripts/common/developer.py](packages/cli/src/templates/trellis/scripts/common/developer.py)
- [packages/cli/src/templates/trellis/scripts/common/git.py](packages/cli/src/templates/trellis/scripts/common/git.py)
- [packages/cli/src/templates/trellis/scripts/common/io.py](packages/cli/src/templates/trellis/scripts/common/io.py)
- [packages/cli/src/templates/trellis/scripts/common/packages_context.py](packages/cli/src/templates/trellis/scripts/common/packages_context.py)
- [packages/cli/src/templates/trellis/scripts/common/session_context.py](packages/cli/src/templates/trellis/scripts/common/session_context.py)
- [packages/cli/test/scripts/add-session.integration.test.ts](packages/cli/test/scripts/add-session.integration.test.ts)
- [packages/cli/test/scripts/task-archive.integration.test.ts](packages/cli/test/scripts/task-archive.integration.test.ts)
- [packages/cli/test/setup.ts](packages/cli/test/setup.ts)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)

</details>



This section details the infrastructure responsible for assembling and injecting context into AI agent sessions. It covers developer identity management, task-state resolution, journaling roll-over mechanisms, atomic file safety, and how these components combine to produce rich session context for AI workflows.

---

## Developer Identity and Initialization

Before an AI agent can interactively contribute to development, the system establishes a **developer identity**. This identity personalizes session recording, task assignment, and workspace tracking.

### `init_developer.py`

The `init_developer.py` script initializes the developer environment within the `.trellis` workspace:

- It creates a lightweight, gitignored `.developer` identity file storing the developer's unique handle.
- It provisions the developer's workspace directory structure under `.trellis/workspace/<developer>/`, where journaling and session recording take place [.trellis/spec/cli/backend/script-conventions.md:21]().
- This identity is retrieved by downstream scripts like `get_developer()` in `common/developer.py`, enabling coordinated session data scoping [.trellis/scripts/init_developer.py:1-50](), [packages/cli/src/templates/trellis/scripts/common/developer.py:1-20](), [packages/cli/test/scripts/add-session.integration.test.ts:73-82]().

Sources: [.trellis/scripts/init_developer.py:1-50](), [packages/cli/src/templates/trellis/scripts/common/developer.py:1-20](), [packages/cli/test/scripts/add-session.integration.test.ts:73-82]()

---

## Context Assembly and Entry Points

Trellis injects dynamically assembled context into AI sessions to provide up-to-date information about the active development task, Git status, and project metadata.

### Key Scripts and Modules

| Script / Module | Role | Key Functions / Classes |
|-----------------|------|-----------------------|
| `.trellis/scripts/get_context.py` | CLI tool fetching session context in text or JSON | `main()` entrypoint; calls context assembly utilities |
| `.trellis/scripts/add_session.py` | Session journaling and indexing | `main()`, session commit state logic, journal rollover |
| `.trellis/scripts/init_developer.py` | Initializes developer identity and workspace | Developer setup routines |
| `.trellis/scripts/common/session_context.py` | Core context assembly utilities | `get_context_text()`, `get_context_json()`, `get_context_record_json()` [packages/cli/src/templates/trellis/scripts/common/session_context.py:5-13]() |
| `.trellis/scripts/common/active_task.py` | Resolves platform session IDs to active task path | `resolve_active_task()`, `resolve_context_key()` [packages/cli/src/templates/trellis/scripts/common/session_context.py:24]() |
| `.trellis/scripts/common/developer.py` | Developer identity management | `get_developer()`, `ensure_developer()` [.trellis/scripts/add_session.py:62-65]() |
| `.trellis/scripts/common/packages_context.py` | Package discovery and integration | `get_packages_section()` [packages/cli/src/templates/trellis/scripts/common/session_context.py:27]() |

### Context Resolution Pipeline

1. **Active Task Resolution:**  
   - Using the platform-specific session ID (from environment variables or hook data), `resolve_active_task()` resolves the current active task directory, `.trellis/tasks/<task_id>` [packages/cli/src/templates/trellis/scripts/common/session_context.py:37]().  
   - If none found, falls back to a single session file or empty context.

2. **Git Status and Repo Info:**  
   - Git commands (`git status --porcelain`, branch probes, log inspections) are invoked via `run_git()` in `common/git.py` with bounded timeouts (`_GIT_PROBE_TIMEOUT_SECONDS`) to prevent hangs [packages/cli/src/templates/trellis/scripts/common/session_context.py:70-132](), [packages/cli/src/templates/trellis/scripts/common/git.py:29-55]().

3. **Task Metadata and Curated Context:**  
   - Loads `task.json` metadata and curated context entries providing detailed task specs and prior outputs ready for AI consumption [packages/cli/src/templates/trellis/scripts/common/session_context.py:28]().

4. **Context Text & JSON Output:**  
   - `get_context.py` runs the main routine to output the combined session context as human-readable text or structured JSON, selectable by CLI flags.

### Flow Diagram: Natural Language Space to Code Entity Space (Context Injection)

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    AI_Session_Context["AI Session Context"]
    Workflow_Breadcrumb["<workflow-state> Block"]
    Session_Notice["<first-reply-notice>"]
  end

  subgraph "ContextInjectionScripts"
    SessionStartPy["session-start.py"]
    InjectWorkflowPy["inject-workflow-state.py"]
    GetContextPy["get_context.py"]
  end

  subgraph "CodeEntitySpace"
    ActiveTaskPy["common/active_task.py"]
    SessionContextPy["common/session_context.py"]
    TaskContextPy["common/task_context.py"]
    GitCLI["common/git.py run_git"]
    TaskJson[".trellis/tasks/<task_id>/task.json"]
    SessionMarker[".trellis/.runtime/sessions/*.json"]
  end

  SessionMarker -->|resolve_session_id| ActiveTaskPy
  ActiveTaskPy -->|task_dir| TaskJson
  GitCLI -->|git status/branch| SessionContextPy
  TaskJson -->|task metadata| TaskContextPy
  SessionContextPy -->|assemble context| SessionStartPy
  TaskContextPy --> SessionStartPy
  InjectWorkflowPy --> Workflow_Breadcrumb
  SessionStartPy --> AI_Session_Context
  SessionStartPy --> Session_Notice
  GetContextPy --> AI_Session_Context
```

Sources: [.trellis/scripts/get_context.py:10-16](), [packages/cli/src/templates/trellis/scripts/common/session_context.py:70-180](), [packages/cli/src/templates/trellis/scripts/common/git.py:29-55](), [packages/cli/src/templates/trellis/scripts/common/io.py:1-7]()

---

## Journal Roll-over and Session Recording

Trellis tracks developer session logs in human-readable journals with automatic roll-over to prevent files from growing unboundedly.

### `add_session.py`

- Records a new session entry into the current developer's journal file (e.g., `.trellis/workspace/<developer>/journal-1.md`) [.trellis/scripts/add_session.py:3-4]().
- Checks if the active journal's line count exceeds a configured threshold (`max_journal_lines`) [packages/cli/src/templates/trellis/scripts/add_session.py:80]().
- If exceeded, rolls over to a new journal file (`journal-N+1.md`) for continued session appending.
- Updates a personal `index.md` summary file in the workspace, tracking total sessions [.trellis/scripts/add_session.py:4](), [packages/cli/src/templates/trellis/scripts/add_session.py:153-170]().
- Resolves Git commits and branches associated with the session to include commit evidence [packages/cli/src/templates/trellis/scripts/add_session.py:23-28]().
- Optionally performs a safe auto-commit combining journal files and tracked task directory contents to Git [packages/cli/src/templates/trellis/scripts/add_session.py:78](), [packages/cli/test/scripts/add-session.integration.test.ts:1-15]().
- Uses a retry-safe, convergent state machine (`absent`, `journal-recorded`, `index-recorded`, `committed`) to prevent duplicate session entries on reruns [packages/cli/src/templates/trellis/scripts/add_session.py:30-37](), [packages/cli/src/templates/trellis/scripts/add_session.py:103-107]().
- Employs fingerprint markers (`<!-- trellis-session: ... -->`) embedded in markdown to identify existing entries and updates [packages/cli/src/templates/trellis/scripts/add_session.py:93-99]().

### Flow Diagram: Journaling Roll-over and Session Commit

```mermaid
graph TD
  subgraph "JournalingSpace"
    AddSessionPy["add_session.py"]
    JournalActive["journal-N.md"]
    JournalNew["journal-N+1.md"]
    IndexMD["index.md"]
  end

  subgraph "CodeEntities"
    DeveloperIdentity[".developer file"]
    ConfigYaml[".trellis/config.yaml"]
    GitCLI["common/git.py run_git"]
    TaskDir[".trellis/tasks/<task_id>/"]
  end

  DeveloperIdentity --> AddSessionPy
  ConfigYaml --> AddSessionPy
  AddSessionPy -->|get_latest_journal_info| JournalActive
  JournalActive -->|lines exceed limit| AddSessionPy
  AddSessionPy -->|create new journal file| JournalNew
  AddSessionPy -->|update Total Sessions| IndexMD
  AddSessionPy -->|resolve branch| GitCLI
  AddSessionPy -->|safe_git_add journal + task| GitCLI
```

Sources: [.trellis/scripts/add_session.py:115-200](), [packages/cli/src/templates/trellis/scripts/add_session.py:126-150](), [packages/cli/src/templates/trellis/scripts/add_session.py:153-170](), [packages/cli/src/templates/trellis/scripts/add_session.py:23-28](), [packages/cli/src/templates/trellis/scripts/common/git.py:29-55]()

---

## Filesystem Safety in Session Scripts (`io.py`)

Trellis enforces strict filesystem safety guarantees in `common/io.py` to prevent data loss during session recording or state updates:

- **Atomic Writes:** State files like `task.json`, `config.yaml`, session pointers, and Markdown journals (`add_session.py`) are written using `write_text_atomic()` or `write_json()` [.trellis/spec/cli/backend/filesystem-safety.md:14-48](), [packages/cli/src/templates/trellis/scripts/common/io.py:107-160]().
- **Mechanism:** Writes target a temporary file in the same directory (`tempfile.mkstemp(dir=path.parent)`) before executing an atomic replacement (`os.replace(tmp, path)`) [packages/cli/src/templates/trellis/scripts/common/io.py:131-146](). This ensures that a crash, power failure, or `Ctrl-C` interrupt mid-write leaves the previous state file completely intact rather than truncated [packages/cli/src/templates/trellis/scripts/common/io.py:120-160]().

Sources: [.trellis/spec/cli/backend/filesystem-safety.md:14-48](), [packages/cli/src/templates/trellis/scripts/common/io.py:1-160]()

---

## Summary

Trellis's context injection and session management subsystem integrates developer identity, active task resolution, Git status, and curated task specifications into a robust context pipeline fed to AI agents. 

Key features include:
- Developer initialization and identity management (`init_developer.py`).
- Active task resolution via platform session IDs (`common/active_task.py`).
- Multi-source context assembly including Git state, tasks, and workflow phase (`get_context.py` and `common/session_context.py`).
- Persistent, human-readable session journaling with roll-over and safe Git commits (`add_session.py`).
- Atomic file operations safeguarding durable state against interruption (`common/io.py`).

---

## Bibliography of Sources

- [.trellis/scripts/add_session.py:1-191]()
- [.trellis/scripts/get_context.py:1-16]()
- [.trellis/scripts/init_developer.py:1-50]()
- [.trellis/spec/cli/backend/filesystem-safety.md:14-48]()
- [.trellis/spec/cli/backend/script-conventions.md:21]()
- [packages/cli/src/templates/trellis/scripts/add_session.py:23-37]()
- [packages/cli/src/templates/trellis/scripts/add_session.py:80]()
- [packages/cli/src/templates/trellis/scripts/add_session.py:93-107]()
- [packages/cli/src/templates/trellis/scripts/add_session.py:126-170]()
- [packages/cli/src/templates/trellis/scripts/common/developer.py:1-20]()
- [packages/cli/src/templates/trellis/scripts/common/git.py:29-55]()
- [packages/cli/src/templates/trellis/scripts/common/io.py:1-160]()
- [packages/cli/src/templates/trellis/scripts/common/session_context.py:5-132]()
- [packages/cli/test/scripts/add-session.integration.test.ts:1-82]()

---

# Page: Workflow State Machine

# Workflow State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-workflow-state.py](.claude/hooks/inject-workflow-state.py)
- [.claude/hooks/session-start.py](.claude/hooks/session-start.py)
- [.codex/hooks/inject-workflow-state.py](.codex/hooks/inject-workflow-state.py)
- [.codex/hooks/session-start.py](.codex/hooks/session-start.py)
- [.cursor/hooks/session-start.py](.cursor/hooks/session-start.py)
- [.opencode/lib/context-visibility.js](.opencode/lib/context-visibility.js)
- [.opencode/plugins/inject-workflow-state.js](.opencode/plugins/inject-workflow-state.js)
- [.opencode/plugins/session-start.js](.opencode/plugins/session-start.js)
- [.trellis/.template-hashes.json](.trellis/.template-hashes.json)
- [.trellis/.version](.trellis/.version)
- [.trellis/spec/cli/backend/workflow-state-contract.md](.trellis/spec/cli/backend/workflow-state-contract.md)
- [.trellis/workflow.md](.trellis/workflow.md)
- [packages/cli/src/migrations/manifests/0.5.7.json](packages/cli/src/migrations/manifests/0.5.7.json)
- [packages/cli/src/migrations/manifests/0.6.5.json](packages/cli/src/migrations/manifests/0.6.5.json)
- [packages/cli/src/templates/codex/hooks/session-start.py](packages/cli/src/templates/codex/hooks/session-start.py)
- [packages/cli/src/templates/copilot/hooks/session-start.py](packages/cli/src/templates/copilot/hooks/session-start.py)
- [packages/cli/src/templates/opencode/lib/context-visibility.js](packages/cli/src/templates/opencode/lib/context-visibility.js)
- [packages/cli/src/templates/opencode/plugins/inject-workflow-state.js](packages/cli/src/templates/opencode/plugins/inject-workflow-state.js)
- [packages/cli/src/templates/opencode/plugins/session-start.js](packages/cli/src/templates/opencode/plugins/session-start.js)
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py](packages/cli/src/templates/shared-hooks/inject-workflow-state.py)
- [packages/cli/src/templates/shared-hooks/session-start.py](packages/cli/src/templates/shared-hooks/session-start.py)
- [packages/cli/src/templates/trellis/workflow.md](packages/cli/src/templates/trellis/workflow.md)
- [packages/cli/test/templates/opencode.test.ts](packages/cli/test/templates/opencode.test.ts)
- [packages/cli/test/templates/trellis.test.ts](packages/cli/test/templates/trellis.test.ts)

</details>



This page provides a comprehensive technical deep dive into the Trellis workflow state machine, focusing on the `.trellis/workflow.md` file as the single source of truth for workflow states. It explains the `[workflow-state:STATUS]` breadcrumb blocks embedded in the markdown, the parsing logic implemented by `workflow_phase.py`, how platform filtering is done, the formal workflow-state contract, and the per-turn context injection performed by plugins/hooks across platforms.

---

## Workflow.md as the Single Source of Truth

The file `.trellis/workflow.md` is the authoritative source defining Trellis's development workflow principles and phase states. It contains the official specification of each workflow phase and step, and notably includes special markdown blocks of the form:

```markdown
[workflow-state:STATUS]
<phase-specific context text>
[/workflow-state:STATUS]
```

Each `[workflow-state:STATUS]` block encapsulates the exact guidance or contextual instructions to be injected into the AI's prompt depending on the current workflow state (e.g., `planning`, `in_progress`). This approach externalizes workflow logic into easily version-controlled and human-readable markdown.

These blocks live primarily within the **Phase Index** section of `workflow.md` and are parsed as the single source of truth by injectors in supported AI platforms, ensuring consistent task progression enforcement.

The file also documents key Trellis concepts, such as developer identity, spec and task systems, workspace journaling, and the workflow's four major phases: Plan, Implement, Verify, and Finish.

Sample chunk of the workflow.md excerpt (illustrative):

```markdown
[workflow-state:planning]
...
Detailed instructions for the planning phase, including required checks and preparations.
[/workflow-state:planning]

[workflow-state:in_progress]
...
Instructions for implementation and verification phases.
[/workflow-state:in_progress]
```

Sources:
- [.trellis/workflow.md:1-138]()
- [packages/cli/src/templates/trellis/workflow.md:1-138]()

---

## `[workflow-state:STATUS]` Breadcrumb Blocks

These breadcrumb blocks use the syntax:

```markdown
[workflow-state:STATUS]
<block content>
[/workflow-state:STATUS]
```

- `STATUS` is a string matching `[A-Za-z0-9_-]+` (e.g. `planning`, `in_progress`, `no_task`).
- The block content is arbitrary markdown text describing the workflow phase context.

The Trellis hooks/parser plug-ins query these blocks dynamically at runtime to obtain the exact context text to embed at the start of every user prompt. This design obviates hard-coded status strings or fallback dictionaries inside injection scripts.

If a `STATUS` is not found in the workflow.md, the system gracefully degrades to a generic advisory line:

```
Refer to workflow.md for current step.
```

This visible fallback prompts users to fix missing or malformed state blocks rather than silently failing.

### Examples of Status Tags and Their Semantics

| Status Tag                 | Meaning                                                  |
|----------------------------|----------------------------------------------------------|
| `[workflow-state:no_task]` | No active task; user has not started Phase 1 yet.         |
| `[workflow-state:task_error]` | The active task record is unreadable or corrupted.        |
| `[workflow-state:planning]` | Entire Phase 1: Planning stage (status in task.json = "planning"). |
| `[workflow-state:planning-inline]` | Codex-specific inline variant for Phase 1.             |
| `[workflow-state:in_progress]` | Phases 2 (Implement) + 3.2-3.4 (Verify) (status = "in_progress"). |
| `[workflow-state:in_progress-inline]` | Codex inline variant for Phase 2/3 stages.             |
| `[workflow-state:completed]` | (Currently unused) Phase 4 Finish, usually task archived promptly. |

### Invariant and Enforcement

Every mandatory workflow step marked `[required · once]` in the narrative part of workflow.md must have a corresponding line in the matching `[workflow-state:STATUS]` block. This is enforced under regression tests (`test/regression.test.ts`) because:

- The `<workflow-state>` breadcrumb is the **only per-turn channel** that the AI platform receives to govern task progression.
- Missing the enforcement line means the AI silently skips required steps (e.g., planning gates, pre-commit checks).

Sources:
- [.trellis/workflow.md:100-138]()
- [.trellis/spec/cli/backend/workflow-state-contract.md:1-75]()

---

## Parsing Workflow State with `workflow_phase.py`

The Python script `workflow_phase.py` (located under `.trellis/scripts/common/workflow_phase.py`) is responsible for parsing the `.trellis/workflow.md` file and extracting the content inside `[workflow-state:STATUS]` blocks.

Key functionality (pseudo-code):

```python
import re
from pathlib import Path
from typing import Optional

def get_workflow_phase_content(workflow_md_path: Path, phase_name: str) -> Optional[str]:
    """
    Read the workflow.md file and extract the body of the [workflow-state:phase_name] block.
    Returns None if not found or errors occur.
    """
    try:
        content = workflow_md_path.read_text(encoding="utf-8")
        pattern = re.compile(
            rf"\[workflow-state:{re.escape(phase_name)}\](.*?)(?=\[workflow-state:|\Z)",
            re.DOTALL
        )
        match = pattern.search(content)
        if match:
            return match.group(1).strip()
    except FileNotFoundError:
        return None
```

- Uses a regex to find the block beginning with `[workflow-state:phase_name]`.
- Captures everything inside until another `[workflow-state:` start or EOF.
- Returns the body string with whitespace stripped.

This function is a shared utility used by the `inject-workflow-state.py` hook to dynamically load the current workflow state's breadcrumb text.

Sources:
- [.trellis/scripts/common/workflow_phase.py:1-32]()
- [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py:1-32]()

---

## Platform Filtering and Detection Logic

Since Trellis supports many AI coding platforms, `inject-workflow-state.py` dynamically detects the current active platform and adjusts accordingly.

Detection is done by examining environment variables or the script invocation path. The main logic is:

```python
def _detect_platform(input_data: dict) -> str | None:
    """
    Detects platform id by environment variables or script path.
    Returns platform id string or None if unknown.
    """
    if isinstance(input_data.get("cursor_version"), str):
        return "cursor"

    env_map = {
        "ZCODE_PROJECT_DIR": "zcode",
        "CURSOR_PROJECT_DIR": "cursor",
        "CODEBUDDY_PROJECT_DIR": "codebuddy",
        "FACTORY_PROJECT_DIR": "droid",
        "GEMINI_PROJECT_DIR": "gemini",
        "QODER_PROJECT_DIR": "qoder",
        "KIRO_PROJECT_DIR": "kiro",
        "COPILOT_PROJECT_DIR": "copilot",
        "TRAE_PROJECT_DIR": "trae",
        "CLAUDE_PROJECT_DIR": "claude",
    }
    for env_name, platform in env_map.items():
        if os.environ.get(env_name):
            return platform

    script_parts = set(Path(sys.argv[0]).parts)
    known_platform_markers = {
        ".claude": "claude",
        ".cursor": "cursor",
        ".codex": "codex",
        ".gemini": "gemini",
        ".qoder": "qoder",
        ".codebuddy": "codebuddy",
        ".factory": "droid",
        ".kiro": "kiro",
        ".trae": "trae",
        ".zcode": "zcode",
    }
    for marker, platform in known_platform_markers.items():
        if marker in script_parts:
            return platform
    return None
```

This detection ensures appropriate platform-specific behavior, like using correct hook event names (`UserPromptSubmit` vs `BeforeAgent`) or format variants of the workflow state's breadcrumb.

Sources:
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:100-150]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:8-62]()

---

## The Workflow-State Contract

The workflow-state contract defines the invariant and expectations imposed on all Trellis workflow injections:

1. The `<workflow-state>` breadcrumb emitted on every AI turn is the **only per-turn channel** carrying workflow progress information, besides context injected separately by subagents or other means.

2. Every required step in the workflow narrative has a corresponding matching line in its phase's `[workflow-state:STATUS]` block to guarantee the AI doesn't skip it.

3. The tags and emitted breadcrumbs map precisely to the phases described in `workflow.md`.

4. The contract enforces that missing or corrupted tasks result in fallback statuses like `no_task` or `task_error` which also have defined breadcrumb messages.

5. The hooks that inject these breadcrumbs emit a normalized JSON shape containing:

```json
{
  "hookSpecificOutput": {
    "hookEventName": "<platform-event-name>",
    "additionalContext": "<workflow-state>\nHeader\nBody\n</workflow-state>"
  }
}
```

- `hookEventName` matches platform event names like `"UserPromptSubmit"` or `"BeforeAgent"`.
- `additionalContext` contains the full workflow breadcrumb block text extracted from `workflow.md`.

The contract is documented in `.trellis/spec/cli/backend/workflow-state-contract.md` and rigorously tested.

Sources:
- [.trellis/spec/cli/backend/workflow-state-contract.md:1-100]()
- [.trellis/workflow.md:100-138]()

---

## Per-Turn Workflow State Injection

Trellis injects the workflow state breadcrumb at **every AI turn** to ensure consistent task guidance.

### Python Hook: `inject-workflow-state.py`

For Python-capable platforms, the script `inject-workflow-state.py` injects the breadcrumb on the `UserPromptSubmit` hook (or equivalent). The flow is:

1. **Locate Trellis root** by walking up from the current working directory to find `.trellis/`.

2. **Detect platform** using `_detect_platform()`.

3. **Read active task** via `common.active_task.resolve_active_task()`. If no active task, use `no_task` status.

4. **Load `workflow.md`** and parse for the `[workflow-state:status]` block matching the active task's status.

5. **Format the breadcrumb** with a header containing the task id and status, followed by the phase body.

6. **Print the `<workflow-state>` block** as JSON that the platform interprets as extra context.

#### Injection Data Flow Diagram (Python)

```mermaid
graph TD
    A["User Prompt"] --> B["AI Platform Hook: UserPromptSubmit / BeforeAgent"]
    B --> C["inject-workflow-state.py Script"]
    C --> D["find_trellis_root()"]
    D --> E["_detect_platform()"]
    E --> F["resolve_active_task()"]
    F --> G["Read task.json to get status"]
    G --> H["get_workflow_phase_content(workflow.md, status)"]
    H --> I["Extract workflow-state block content"]
    I --> J["Format as <workflow-state> XML block"]
    J --> K["Print JSON to stdout"]
    K --> L["AI Platform consumes prompt context"]
    L --> M["AI uses workflow context to guide responses"]
```

Sources:
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-36]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:83-94]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:99-157]()

---

### OpenCode Plugin: `inject-workflow-state.js`

OpenCode uses a JavaScript plugin injecting context on the `experimental.chat.messages.transform` hook:

- It reads the active task and workflow state.
- Extracts the breadcrumb text using the same `[workflow-state:STATUS]` syntax.
- Prepends the breadcrumb as ephemeral text to the **copy** of the latest user message sent to the model, leaving original stored messages untouched (preserves UI and history).

#### OpenCode Injection Data Flow Diagram

```mermaid
graph TD
    A["User Prompt"] --> B["OpenCode Plugin: inject-workflow-state.js"]
    B --> C["TrellisContext.buildSessionContext()"]
    C --> D["Read workflow.md"]
    D --> E["Extract [workflow-state:STATUS] block for current status"]
    E --> F["Format as <workflow-state> block"]
    F --> G["Prepend ephemeral text to latest user message"]
    G --> H["Modified user message sent to AI model"]
    H --> I["AI model processes prompt context with injected workflow state"]
```

Sources:
- [packages/cli/src/templates/opencode/plugins/inject-workflow-state.js]()
- [packages/cli/test/templates/opencode.test.ts:1-25]()

---

### Workflow State Injection in Session Start

Additionally, the `session-start.js` plugin (and its Python counterpart `session-start.py`) injects a compact startup context on session begin, which includes workflow state information and developer identity. This allows the AI to start with a rich context snapshot.

Sources:
- [packages/cli/src/templates/shared-hooks/session-start.py:1-20]()
- [packages/cli/src/templates/opencode/plugins/session-start.js:1-65]()

---

## Summary Table: Workflow State Components and Source Locations

| Concept                  | Description                                                       | File/Lines                              |
|--------------------------|-------------------------------------------------------------------|----------------------------------------|
| Workflow Source File     | The authoritative markdown containing `[workflow-state:STATUS]` blocks | `.trellis/workflow.md` (template at `packages/cli/src/templates/trellis/workflow.md:1-138`) |
| Workflow Phase Parsing   | Regex-based extractor for `[workflow-state:STATUS]` blocks        | `.trellis/scripts/common/workflow_phase.py:1-32` |
| Platform Detection       | Detects runtime AI platform for context injection                 | `inject-workflow-state.py:100-150`      |
| Workflow-State Contract  | Defines the runtime breadcrumb contract and invariants            | `.trellis/spec/cli/backend/workflow-state-contract.md:1-100` |
| Python Per-Turn Injector | Injects `<workflow-state>` blocks into AI context on every turn   | `inject-workflow-state.py:1-157`         |
| OpenCode Per-Turn Injector | JS plugin injecting workflow state into OpenCode user messages  | `inject-workflow-state.js` (full)        |

---

## Bridging Natural Language Workflow States to Code Entities

### Diagram 1: Workflow.md to Injection Code Flow

```mermaid
graph LR
    NL_Workflow_md[".trellis/workflow.md [workflow-state:STATUS] blocks"]
    parse_script["workflow_phase.py\n(get_workflow_phase_content)"]
    python_hook["inject-workflow-state.py Hook"]
    opencode_plugin["inject-workflow-state.js Plugin"]

    NL_Workflow_md --> parse_script
    parse_script --> python_hook
    parse_script --> opencode_plugin

    python_hook -.->|"injects context into"| UserPromptSubmit["UserPromptSubmit Hook Event (Python Platforms)"]
    opencode_plugin -.->|"injects context into"| MessageTransform["experimental.chat.messages.transform Hook (OpenCode)"]
```

Sources:
- [.trellis/workflow.md:1-138]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-40]()

---

### Diagram 2: AI Platform Context Injection and Workflow State Source

```mermaid
graph TD
    subgraph Natural Language Space
        markdown_md[".trellis/workflow.md"]
        breadcrumb_blocks["[workflow-state:STATUS] blocks"]
        narrative_steps["Workflow narrative steps with [required · once]"]
    end

    subgraph Code Entity Space
        workflow_phase_py["workflow_phase.py"]
        inject_hook_py["inject-workflow-state.py"]
        inject_plugin_js["inject-workflow-state.js"]
        task_resolver["common.active_task.resolve_active_task()"]
        platform_detect["_detect_platform()"]
    end

    markdown_md --> breadcrumb_blocks
    breadcrumb_blocks --> workflow_phase_py
    narrative_steps -.->|"contract enforces"| workflow_phase_py

    inject_hook_py --> workflow_phase_py
    inject_hook_py --> task_resolver
    inject_hook_py --> platform_detect

    inject_plugin_js --> workflow_phase_py
    inject_plugin_js --> task_resolver

    inject_hook_py -.->|"emits context to"| PythonPlatform["AI Platform (UserPromptSubmit)"]
    inject_plugin_js -.->|"emits context to"| OpenCodePlatform["OpenCode Platform (messages.transform hook)"]
```

Sources:
- [.trellis/workflow.md:1-138]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-157]()

---

## Conclusion

The Trellis workflow state machine relies on `.trellis/workflow.md` as a single true source encoding all major workflow phases and states via `[workflow-state:STATUS]` blocks. Parsing of these blocks is cleanly abstracted in `workflow_phase.py`. Platform detection logic in hooks ensures correct injection semantics per AI host environment. The entire system obeys a strict contract that guarantees required workflow steps are enforced by the per-turn workflow-state breadcrumb — the AI's primary workflow signal channel.

By injecting the current workflow context on every user prompt, Trellis ensures AI agents function aware of structured task progression, consistency gates, and developer-sanctioned workflows, resulting in a robust AI engineering framework.

---

Sources:
- [.trellis/workflow.md:1-138]()
- [packages/cli/src/templates/trellis/workflow.md:100-138]()
- [.trellis/scripts/common/workflow_phase.py:1-32]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:100-150]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:8-62]()
- [.trellis/spec/cli/backend/workflow-state-contract.md:1-100]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-157]()
- [packages/cli/src/templates/opencode/plugins/inject-workflow-state.js]()
- [packages/cli/src/templates/opencode/lib/session-utils.js]()
- [packages/cli/src/templates/opencode/lib/context-visibility.js]()

---

# Page: Session Identity and Isolation

# Session Identity and Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.trellis/spec/guides/code-reuse-thinking-guide.md](.trellis/spec/guides/code-reuse-thinking-guide.md)
- [.trellis/tasks/08-05-opencode-shell-env/check.jsonl](.trellis/tasks/08-05-opencode-shell-env/check.jsonl)
- [.trellis/tasks/08-05-opencode-shell-env/implement.jsonl](.trellis/tasks/08-05-opencode-shell-env/implement.jsonl)
- [.trellis/tasks/08-05-opencode-shell-env/prd.md](.trellis/tasks/08-05-opencode-shell-env/prd.md)
- [.trellis/tasks/08-05-opencode-shell-env/task.json](.trellis/tasks/08-05-opencode-shell-env/task.json)
- [.trellis/tasks/08-05-session-identity-hardening/check.jsonl](.trellis/tasks/08-05-session-identity-hardening/check.jsonl)
- [.trellis/tasks/08-05-session-identity-hardening/implement.jsonl](.trellis/tasks/08-05-session-identity-hardening/implement.jsonl)
- [.trellis/tasks/08-05-session-identity-hardening/prd.md](.trellis/tasks/08-05-session-identity-hardening/prd.md)
- [.trellis/tasks/08-05-session-identity-hardening/task.json](.trellis/tasks/08-05-session-identity-hardening/task.json)
- [.trellis/tasks/08-05-session-identity-propagation/check.jsonl](.trellis/tasks/08-05-session-identity-propagation/check.jsonl)
- [.trellis/tasks/08-05-session-identity-propagation/implement.jsonl](.trellis/tasks/08-05-session-identity-propagation/implement.jsonl)
- [.trellis/tasks/08-05-session-identity-propagation/prd.md](.trellis/tasks/08-05-session-identity-propagation/prd.md)
- [.trellis/tasks/09-09-codex-session-fallback-isolation/check.jsonl](.trellis/tasks/09-09-codex-session-fallback-isolation/check.jsonl)
- [.trellis/tasks/09-09-codex-session-fallback-isolation/design.md](.trellis/tasks/09-09-codex-session-fallback-isolation/design.md)
- [.trellis/tasks/09-09-codex-session-fallback-isolation/implement.jsonl](.trellis/tasks/09-09-codex-session-fallback-isolation/implement.jsonl)
- [.trellis/tasks/09-09-codex-session-fallback-isolation/implement.md](.trellis/tasks/09-09-codex-session-fallback-isolation/implement.md)
- [.trellis/tasks/09-09-codex-session-fallback-isolation/prd.md](.trellis/tasks/09-09-codex-session-fallback-isolation/prd.md)
- [.trellis/tasks/09-09-codex-session-fallback-isolation/task.json](.trellis/tasks/09-09-codex-session-fallback-isolation/task.json)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/check.jsonl](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/check.jsonl)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/design.md](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/design.md)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.jsonl](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.jsonl)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.md](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.md)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/prd.md](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/prd.md)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/task.json](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/task.json)
- [.trellis/workspace/taosu/index.md](.trellis/workspace/taosu/index.md)
- [.trellis/workspace/taosu/journal-3.md](.trellis/workspace/taosu/journal-3.md)
- [.trellis/workspace/taosu/journal-4.md](.trellis/workspace/taosu/journal-4.md)
- [.trellis/workspace/taosu/journal-5.md](.trellis/workspace/taosu/journal-5.md)
- [assets/wx_link2.jpg](assets/wx_link2.jpg)
- [packages/cli/src/migrations/manifests/0.4.0-rc.0.json](packages/cli/src/migrations/manifests/0.4.0-rc.0.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.0.json](packages/cli/src/migrations/manifests/0.5.0-beta.0.json)

</details>



## Purpose and Scope

This page documents the session identity and concurrency isolation mechanisms in Trellis. When multiple AI agent sessions run concurrently within the same repository (e.g., across background channels, parallel terminal tabs, or multi-agent orchestrations), they must not overwrite or borrow active tasks from one another. This document covers `.trellis/.runtime/sessions/` storage layout, context key resolution precedence (`contextKey()`), stale pointer handling, and fallback isolation fixes across Class-1 and Class-2 platforms.

Sources: [`.trellis/workspace/taosu/index.md:36-38](), [`.trellis/tasks/09-09-codex-session-fallback-isolation/prd.md:1-19]()

---

## Runtime Session Storage (`.trellis/.runtime/sessions/`)

Trellis manages concurrent session identity by maintaining isolated runtime metadata files under `.trellis/.runtime/sessions/`. Unlike legacy single-session deployments that relied solely on a global `.trellis/.current-task` pointer, concurrent platforms assign unique session identifiers to differentiate parallel worker executions.

| Entity / Path | Role | Description |
|---|---|---|
| `.trellis/.runtime/` | Runtime Root | Gitignored directory holding volatile session states, locks, and temporary logs. |
| `.trellis/.runtime/sessions/` | Session Store | Directory containing individual session binding files keyed by session ID or environment hash. |
| `.trellis/.current-task` | Legacy Fallback | Global active task pointer used exclusively when session binding is absent or disabled. |

Sources: [`.gitignore:147-151](), [`.trellis/tasks/09-09-codex-session-fallback-isolation/prd.md:11-18]()

---

## Context Keys and Resolution Precedence (`contextKey()`)

Active task resolution follows a strict precedence hierarchy to prevent session cross-contamination:

1. **Explicit Prompt / Payload Binding**: Passes the exact task path or slug specified in the invocation request or dispatch preamble.
2. **Session-Scoped Runtime File**: Checks `.trellis/.runtime/sessions/{sessionId}` for an explicit binding mapping the current session ID to a task path.
3. **Single-Session Fallback (Strictly Controlled)**: If permitted by the caller (e.g., legacy or pull-based child agent entrypoints with `allow_single_session_fallback=True`), it evaluates available session files, subject to strict isolation checks. Otherwise, missing identity or unmatched bindings yield no task (`no_task`), preventing sibling task leakage.

```mermaid
graph TD
  Start["Session Execution Start"] --> CheckExplicit["1. Explicit Prompt Binding"]
  CheckExplicit -- Found --> ReturnTask["Resolve Task Path"]
  CheckExplicit -- Missing --> CheckSessionFile["2. Session-Scoped Runtime File\n.trellis/.runtime/sessions/{sessionId}"]
  
  CheckSessionFile -- Exact Match --> ReturnTask
  CheckSessionFile -- Miss / Unmatched --> CheckFallback{"3. Allow Single-Session\nFallback Enabled?"}
  
  CheckFallback -- Yes --> FallbackResolve["Single-Session Fallback\n(Strictly Guarded)"]
  CheckFallback -- No --> NoTask["Yield No Task / Context Required\n(Prevent Sibling Task Bleed)"]
  
  FallbackResolve -- Valid Single Session --> ReturnTask
  FallbackResolve -- Multiple / Stale --> NoTask
```

Sources: [`.trellis/tasks/09-09-codex-session-fallback-isolation/design.md:1-8](), [`.trellis/tasks/09-09-codex-session-fallback-isolation/prd.md:11-28]()

---

## Stale Pointers and Cleanup Handling

When sessions terminate or tasks are archived, runtime session pointers must be cleaned up without corrupting sibling executions. Trellis enforces strict isolation constraints on deletion:

- **Targeted Cleanup**: `clear_active_task` or session cleanup routines remove *only* the specific resolved context key associated with the active session identifier.
- **No Inferred Sibling Deletion**: Cleanup mechanisms never infer ownership from session file counts or delete sibling session bindings when the current identity does not match.
- **Read-Only Separation**: Read operations (such as context loading and statusline rendering) do not modify, write to, or clean up existing runtime session files.

Sources: [`.trellis/tasks/09-09-codex-session-fallback-isolation/design.md:4-8](), [`.trellis/tasks/09-09-codex-session-fallback-isolation/prd.md:16-18]()

---

## Fallback Isolation Fixes and Platform Specifics

Different AI hosting platforms handle session lifecycles asynchronously, requiring distinct isolation strategies:

- **Class-1 Platforms (Push-Based)**: Platforms such as Claude Code, Cursor, and OpenCode receive hook-injected context per turn or via pre-tool-use hooks, maintaining tight coupling with the active session ID.
- **Class-2 Platforms (Pull-Based)**: Platforms such as Codex, Copilot, Gemini, and Qoder run in decoupled sessions with separate session identifiers. They utilize pull-based preludes and explicit session-fallback resolvers (`resolve_active_task` with session-fallback source types) while enforcing strict isolation guards against multi-session collisions.
- **Pi and Multiplexer Isolation**: Recent platform enhancements (such as Pi concurrent session isolation introduced in v0.6.12) isolate multiple concurrent execution streams by separating runtime workspace states per agent instance.

```mermaid
graph TD
  NLInput["Natural Language / User Prompt"] --> PlatformAdapter["Platform Adapter\n(Class-1 vs Class-2)"]
  
  subgraph SessionIsolation["Session Isolation Layer"]
    Resolver["resolve_active_task()"]
    SessionStore[".trellis/.runtime/sessions/"]
    FallbackGuard["Fallback Policy Check\n(allow_single_session_fallback)"]
  end
  
  PlatformAdapter --> Resolver
  Resolver --> SessionStore
  SessionStore --> FallbackGuard
  
  FallbackGuard -- Valid Match --> TaskJSON["Read task.json / Active Task"]
  FallbackGuard -- Unmatched / Stale --> SafeDegrade["Graceful Degradation / No Task"]
```

Sources: [`.trellis/workspace/taosu/index.md:36-38](), [`.trellis/tasks/09-09-codex-session-fallback-isolation/design.md:1-10](), [`.trellis/tasks/09-09-codex-session-fallback-isolation/prd.md:11-30]()

---

# Page: Platform Integration Layer

# Platform Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/trellis-start/SKILL.md](.agents/skills/trellis-start/SKILL.md)
- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.claude/settings.json](.claude/settings.json)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks.json](.cursor/hooks.json)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [packages/cli/src/templates/claude/hooks/statusline.py](packages/cli/src/templates/claude/hooks/statusline.py)
- [packages/cli/src/templates/claude/settings.json](packages/cli/src/templates/claude/settings.json)
- [packages/cli/src/templates/codex/hooks.json](packages/cli/src/templates/codex/hooks.json)
- [packages/cli/src/templates/copilot/hooks.json](packages/cli/src/templates/copilot/hooks.json)
- [packages/cli/src/templates/cursor/hooks.json](packages/cli/src/templates/cursor/hooks.json)
- [packages/cli/src/templates/droid/settings.json](packages/cli/src/templates/droid/settings.json)
- [packages/cli/src/templates/gemini/settings.json](packages/cli/src/templates/gemini/settings.json)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)
- [packages/cli/test/templates/copilot.test.ts](packages/cli/test/templates/copilot.test.ts)
- [packages/cli/test/templates/hook-timeouts.test.ts](packages/cli/test/templates/hook-timeouts.test.ts)

</details>



The Platform Integration Layer serves as the bridge connecting Trellis's core task and workflow engines to over 20 distinct AI coding platforms [.trellis/spec/cli/backend/platform-integration.md:3-3]. By abstracting platform-specific hook lifecycles, command and agent layouts, and adapter interfaces into a unified framework [.trellis/spec/cli/backend/platform-integration.md:9-16], Trellis ensures consistent behavior whether operating inside Claude Code, Cursor, OpenCode, or other AI hosts.

Sources: [._trellis/spec/cli/backend/platform-integration.md:3-16]()

---

## 4.1 Claude Code Integration

Claude Code is integrated via a dedicated configuration structure under `.claude/` [.claude/settings.json:1-74] that defines hook lifecycles and agent definitions. Trellis deploys Python-based hook scripts like `session-start.py` and `inject-subagent-context.py` into `.claude/hooks/` [.claude/hooks/inject-subagent-context.py:1-22], managing context injection, status lines, and sub-agent task coordination.

For detailed specifications on the `.claude/` directory structure, settings, hooks, agent definitions, and slash commands, see [Claude Code Integration](#4.1).

### Claude Code Natural Language to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Intent: Initialize Claude Code session"]
        NL2["Intent: Run sub-agent context injection"]
    end

    subgraph "Code Entity Space"
        CE1["".claude/hooks/session-start.py""]
        CE2["".claude/hooks/inject-subagent-context.py""]
        CE3["".claude/settings.json""]
    end

    NL1 -->|triggers hook| CE1
    NL1 -->|configured by| CE3
    NL2 -->|triggers hook| CE2
```

Sources: [.claude/settings.json:1-73](), [.claude/hooks/inject-subagent-context.py:1-22]()

---

## 4.2 OpenCode, Pi, OMP, and Other Platforms

Beyond Python hook hosts, Trellis supports JavaScript plugin systems (OpenCode), TypeScript extensions and prompts (Pi and Oh My Pi), YAML agent and config definitions (Codex), and a wide variety of skill-based platforms (such as Kiro, Qoder, Gemini, Copilot, CodeBuddy, Trae, Kimi, Droid, ZCode) [.trellis/spec/cli/backend/platform-integration.md:3-15]. Shared skills are managed centrally through the `.agents/` directory [.trellis/spec/cli/backend/platform-integration.md:16].

For complete details on plugin architectures, TypeScript extensions, Codex configurations, and the shared skills repository, see [OpenCode, Pi, OMP, and Other Platforms](#4.2).

### Multi-Platform Skill Routing

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLS["Intent: Execute shared skill or extension"]
    end

    subgraph "Code Entity Space"
        CE_OPENC["".opencode/ plugin system""]
        CE_PI["".pi/ extensions""]
        CE_CODEX["".codex/config.toml""]
        CE_AGENTS["".agents/skills/""]
    end

    NLS --> CE_AGENTS
    CE_AGENTS --> CE_OPENC
    CE_AGENTS --> CE_PI
    CE_AGENTS --> CE_CODEX
```

Sources: [.trellis/spec/cli/backend/platform-integration.md:3-16]()

---

## 4.3 CLIAdapter and Platform Detection

The Python `CLIAdapter` class (`.trellis/scripts/common/cli_adapter.py`) acts as the normalization layer between Trellis commands and disparate host environments [.trellis/scripts/common/cli_adapter.py:67-202]. It provides critical functions such as `get_cli_adapter()`, `detect_platform()`, and `build_run_command()` to translate abstract operations into platform-specific file lookups and shell commands [.trellis/scripts/common/cli_adapter.py:67-202].

For an in-depth review of platform detection logic, shell session context handling, and normalization strategies, see [CLIAdapter and Platform Detection](#4.3).

### CLIAdapter Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        CMD["Intent: Execute Trellis CLI Workflow"]
    end

    subgraph "Code Entity Space"
        CA["CLIAdapter (.trellis/scripts/common/cli_adapter.py)"]
        DP["detect_platform()"]
        BRC["build_run_command()"]
        GCA["get_cli_adapter()"]
    end

    CMD --> GCA
    GCA --> CA
    CA --> DP
    CA --> BRC
```

Sources: [.trellis/scripts/common/cli_adapter.py:67-202](), [packages/cli/src/templates/trellis/scripts/common/cli_adapter.py:67-202]()

---

## Child Pages Reference

- **[Claude Code Integration](#4.1)** — Detailed hook configuration, script mechanics, and slash commands.
- **[OpenCode, Pi, OMP, and Other Platforms](#4.2)** — Plugin systems, extensions, and shared `.agents/` layer.
- **[CLIAdapter and Platform Detection](#4.3)** — Deep dive into platform normalization and command builders.

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/trellis-start/SKILL.md](.agents/skills/trellis-start/SKILL.md)
- [.claude/hooks/inject-workflow-state.py](.claude/hooks/inject-workflow-state.py)
- [.claude/hooks/session-start.py](.claude/hooks/session-start.py)
- [.claude/settings.json](.claude/settings.json)
- [.claude/skills/gitnexus/gitnexus-cli/SKILL.md](.claude/skills/gitnexus/gitnexus-cli/SKILL.md)
- [.claude/skills/gitnexus/gitnexus-debugging/SKILL.md](.claude/skills/gitnexus/gitnexus-debugging/SKILL.md)
- [.claude/skills/gitnexus/gitnexus-exploring/SKILL.md](.claude/skills/gitnexus/gitnexus-exploring/SKILL.md)
- [.claude/skills/gitnexus/gitnexus-guide/SKILL.md](.claude/skills/gitnexus/gitnexus-guide/SKILL.md)
- [.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md](.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md)
- [.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md](.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/inject-workflow-state.py](.codex/hooks/inject-workflow-state.py)
- [.codex/hooks/session-start.py](.codex/hooks/session-start.py)
- [.cursor/hooks.json](.cursor/hooks.json)
- [.cursor/hooks/session-start.py](.cursor/hooks/session-start.py)
- [.trellis/.template-hashes.json](.trellis/.template-hashes.json)
- [.trellis/.version](.trellis/.version)
- [CLAUDE.md](CLAUDE.md)
- [packages/cli/src/templates/claude/hooks/statusline.py](packages/cli/src/templates/claude/hooks/statusline.py)
- [packages/cli/src/templates/claude/settings.json](packages/cli/src/templates/claude/settings.json)
- [packages/cli/src/templates/codex/hooks.json](packages/cli/src/templates/codex/hooks.json)
- [packages/cli/src/templates/codex/hooks/session-start.py](packages/cli/src/templates/codex/hooks/session-start.py)
- [packages/cli/src/templates/copilot/hooks.json](packages/cli/src/templates/copilot/hooks.json)
- [packages/cli/src/templates/copilot/hooks/session-start.py](packages/cli/src/templates/copilot/hooks/session-start.py)
- [packages/cli/src/templates/cursor/hooks.json](packages/cli/src/templates/cursor/hooks.json)
- [packages/cli/src/templates/droid/settings.json](packages/cli/src/templates/droid/settings.json)
- [packages/cli/src/templates/gemini/settings.json](packages/cli/src/templates/gemini/settings.json)
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py](packages/cli/src/templates/shared-hooks/inject-workflow-state.py)
- [packages/cli/src/templates/shared-hooks/session-start.py](packages/cli/src/templates/shared-hooks/session-start.py)
- [packages/cli/test/templates/copilot.test.ts](packages/cli/test/templates/copilot.test.ts)
- [packages/cli/test/templates/hook-timeouts.test.ts](packages/cli/test/templates/hook-timeouts.test.ts)

</details>



The Trellis integration for Claude Code provides a full-featured multi-agent orchestration system designed specifically for the Claude Code native hook environment. It automates critical lifecycle management tasks such as context injection, sub-agent coordination (e.g., Dispatch, Plan, Implement, Check), and streamlines user interaction by augmenting the AI session with slash commands and detailed project status reporting.

This page provides a comprehensive technical overview of the `.claude/` folder structure, the `settings.json` hook configuration, key Python hook scripts (`session-start.py`, `inject-subagent-context.py`, `inject-workflow-state.py`, `statusline.py`), agent definitions, and slash commands that orchestrate the multi-agent AI workflow within Claude Code.

---

## Directory Structure

All integration components specific to Claude Code reside in the `.claude/` directory at the project root. This directory is generated and kept up-to-date by Trellis commands like `trellis init` and `trellis update`. It serves both as the reference implementation and the active integration layer for the Claude platform.

```
.claude/
├── settings.json             # Hook configuration and platform plugin settings (JSON format)
├── agents/
│   ├── dispatch.md           # Dispatch agent system prompt—controls multi-agent orchestration
│   ├── plan.md               # Plan agent prompt—implementation planning tasks
│   ├── implement.md          # Implement agent prompt—code execution and modifications
│   └── check.md              # Check agent prompt—validation and tests
├── commands/
│   └── trellis/
│       └── create-command.md # Slash command for creating new commands dynamically
└── hooks/
    ├── session-start.py          # SessionStart lifecycle hook for context injection
    ├── inject-subagent-context.py# PreToolUse hook injecting sub-agent context JSONLs
    ├── inject-workflow-state.py  # UserPromptSubmit hook injecting workflow phase breadcrumbs
    ├── statusline.py             # CLI statusline display hook (Claude Code v2.1+)
    └── ralph-loop.py             # Automation loop script for cycling multi-agent workflows
```

This directory tree encapsulates components for hooking into AI session lifecycle events (`session-start.py`), managing sub-agent workflows with curated JSONL context sets (`inject-subagent-context.py`), inserting per-turn workflow state breadcrumbs (`inject-workflow-state.py`), providing CLI statusline information, and defining multi-agent system prompts and slash commands.

Sources: [.claude/settings.json:1-73]()

---

## Hook Configuration: `.claude/settings.json`

The hook configuration for Claude Code is declared in `.claude/settings.json`, defining a set of named hooks linked to lifecycle event matchers and Python hook script paths. The file utilizes `{{PYTHON_CMD}}` placeholders which the project generator resolves to the system Python executable at init/update time.

| Hook Type       | Matcher(s)                 | Script                      | Purpose                                                                                                                                       |
|-----------------|----------------------------|-----------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|
| **SessionStart** | `"startup"`, `"clear"`, `"compact"` | `session-start.py`           | Injects the global structured session context including developer identity, Git status, and current task data at session initialization or context reset. |
| **PreToolUse**   | Parameters `"Tool": "Task"`, `"Tool": "Agent"` | `inject-subagent-context.py` | Injects curated sub-agent context (.jsonl) files before a tool (sub-agent) executes, allowing fine-grained context loading for sub-agents like Implement, Check, Research. |
| **UserPromptSubmit** | (No matcher, triggered per-user prompt) | `inject-workflow-state.py`   | Injects a one-turn breadcrumb commenting on the current workflow phase to keep the model aligned on the project state dynamically with every user prompt.  |

These three hooks form the backbone of the Claude Code integration, establishing lifecycle context injection, controlled context loading for sub-agents, and per-turn AI session reminders linked tightly to the Trellis project workflow.

Sources: [.claude/settings.json:1-73]()

---

## Hook Script Implementations

### `session-start.py`

- **Role:** Runs at session startup and context reset for Claude Code. It injects all essential global context into the AI session to bootstrap workspace awareness.
- **Key Features:**
  - **Platform Detection:** Determines "claude" platform by inspecting environment variables like `CLAUDE_PROJECT_DIR` or hook script invocation path components to ensure correct platform context [`packages/cli/src/templates/shared-hooks/session-start.py:122-149`]().
  - **Windows Path Normalization:** Converts Unix-style shell paths common in Git Bash, Cygwin, MSYS2, WSL on Windows to native Windows paths, improving repository root detection reliability [`packages/cli/src/templates/shared-hooks/session-start.py:22-67`]().
  - **Active Task Resolution:** Imports and calls `resolve_active_task()` from dynamically loaded Trellis scripts (`.trellis/scripts/common/active_task.py`) to identify the currently active task directory or task metadata [`packages/cli/src/templates/shared-hooks/session-start.py:239-245`]().
  - **Context ID Injection:** Persists `TRELLIS_CONTEXT_ID` into files used by Claude to allow downstream scripts and CLI tools to maintain the same AI context session [`packages/cli/src/templates/shared-hooks/session-start.py:248-266`]().
- **First Reply Notice:** Embeds a one-time `<first-reply-notice>` XML block instructing Claude to acknowledge successful loading of Trellis context on the first visible assistant message [`packages/cli/src/templates/shared-hooks/session-start.py:70-82`]().

Sources: [packages/cli/src/templates/shared-hooks/session-start.py:22-266](), [.claude/hooks/session-start.py:1-180]()

---

### `inject-subagent-context.py`

- **Role:** This PreToolUse hook is invoked right before any sub-agent or task tool runs within a Claude Code session, loading focused context JSONL files corresponding to that sub-agent's specialization.
- **Key Features:**
  - **Sub-Agent Context Mapping:** Maps named sub-agents (via `--Tool` parameters) to dedicated `.jsonl` files (`implement.jsonl`, `check.jsonl`, etc.).
  - **Curated Entry Check:** Uses `_has_curated_jsonl_entry()` to inspect each JSONL line for valid `"file"` fields [`packages/cli/src/templates/shared-hooks/session-start.py:129-150`]().
  - **Context Data Budgeting:** Implements a `_Budget` class tracking remaining token/byte allowances to protect prompt length limits.

Sources: [packages/cli/src/templates/shared-hooks/session-start.py:129-150]()

---

### `inject-workflow-state.py`

- **Role:** This per-turn UserPromptSubmit hook emits a concise `<workflow-state>` breadcrumb to maintain AI awareness of the current workflow phase.
- **Key Features:**
  - **Single Source of Truth:** Extracts state and phase descriptions exclusively from `[workflow-state:STATUS]` tagged blocks in `workflow.md` [`packages/cli/src/templates/shared-hooks/inject-workflow-state.py:4-30`]().
  - **Host-Specific Event Naming:** Adapts the emitted `hookEventName` field dynamically (`UserPromptSubmit` vs `BeforeAgent`) [`packages/cli/src/templates/shared-hooks/inject-workflow-state.py:8-12`]().
  - **Robustness:** Silently exits without output if run outside a Trellis project [`packages/cli/src/templates/shared-hooks/inject-workflow-state.py:30-32`]().

Sources: [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-488]()

---

### `statusline.py`

- **Role:** For Claude Code versions 2.1 and later, `statusline.py` provides a hook to render current Trellis project status in the Claude CLI status bar.
- **Displayed Information:** Active task summary, context window usage, rate limits, and developer identity.

Sources: [.claude/settings.json:1-73]()

---

### `ralph-loop.py`

Serves as an automation harness that repeatedly cycles through sub-agents (Dispatch, Plan, Implement, Check) for a task, advancing task progress with minimal human guidance.

Sources: [.claude/settings.json:1-73]()

---

## Agent Definitions

Claude Code integration defines specialized agents as system prompt markdown files in `.claude/agents/`:

| Agent Name | File            | Description                              |
|------------|-----------------|------------------------------------------|
| Dispatch   | `dispatch.md`   | Oversees task lifecycle and coordinates sub-agent executions. |
| Plan       | `plan.md`       | Crafts detailed implementation plans interpreting specs. |
| Implement  | `implement.md`  | Executes actual code modifications according to plans. |
| Check      | `check.md`      | Validates code correctness via testing and review. |

Sources: [.claude/settings.json:1-73]()

---

## Slash Commands

Within `.claude/commands/trellis/` lie markdown files such as `create-command.md` that define Trellis slash commands for Claude Code sessions, enabling dynamic workflow execution from the chat interface.

Sources: [.claude/settings.json:1-73]()

---

## Data Flow Diagrams

### AI Session Lifecycle for Claude Code: Natural Language to Code Entities

```mermaid
graph TD
    User["User Message Input"] --> ClaudeSession["Claude Code Session"]
    ClaudeSession -- "On session start" --> SessionStart["session-start.py"]
    SessionStart -- "Calls resolve_active_task()" --> ActiveTaskJson["Active task.json"]
    SessionStart -- "Loads Spec files" --> SpecMarkdown[".trellis/spec/*.md"]
    SessionStart -- "Injects global context" --> ClaudeSession

    User -- "On each prompt" --> InjectWorkflow["inject-workflow-state.py"]
    InjectWorkflow -- "Reads workflow phases" --> WorkflowMd[".trellis/workflow.md"]
    InjectWorkflow -- "Injects breadcrumb" --> ClaudeSession

    ClaudeSession -- "Tool call" --> AgentToolCall["Sub-agent Tool Invocation"]
    AgentToolCall --> InjectSubagentCtx["inject-subagent-context.py"]
    InjectSubagentCtx -- "Reads curated JSONL" --> TaskJsonlContext[".trellis/tasks/<task_id>/<agent>.jsonl"]
    InjectSubagentCtx -- "Injects context" --> ClaudeSession
```

Sources: [packages/cli/src/templates/shared-hooks/session-start.py:239-245](), [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-488]()

---

### Task Lifecycle and Hook Interaction: Active Task State Transitions

```mermaid
stateDiagram-v2
    [*] --> Planning: "task.py create"
    Planning --> InProgress: "task.py start"

    state "Claude AISession" as AISession {
        [*] --> SessionStart: "session-start.py"
        SessionStart --> ActiveTaskResolved: "resolve_active_task()"
        ActiveTaskResolved --> PreToolUse: "PreToolUse hook"
        PreToolUse --> SubagentContextLoaded: "Context Injected"
        SubagentContextLoaded --> ActiveTaskResolved
    }

    InProgress --> AISession: "Agents operate"
    AISession --> Completed: "task.py archive"
    Completed --> [*]
```

Sources: [packages/cli/src/templates/shared-hooks/session-start.py:239-245](), [.claude/settings.json:1-73]()

---

# Summary

The Claude Code integration within Trellis offers a tightly coupled environment for managing AI agent lifecycles, context injection, and project state awareness native to Claude Code.

Sources: [.claude/settings.json:1-73](), [packages/cli/src/templates/shared-hooks/session-start.py:1-949](), [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-488]()

---

# Page: OpenCode, Pi, OMP, and Other Platforms

# OpenCode, Pi, OMP, and Other Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/config.toml](.codex/config.toml)
- [.omp/agents/trellis-check.md](.omp/agents/trellis-check.md)
- [.omp/agents/trellis-implement.md](.omp/agents/trellis-implement.md)
- [.omp/agents/trellis-research.md](.omp/agents/trellis-research.md)
- [.omp/commands/trellis-continue.md](.omp/commands/trellis-continue.md)
- [.omp/commands/trellis-finish-work.md](.omp/commands/trellis-finish-work.md)
- [.omp/extensions/trellis/index.ts](.omp/extensions/trellis/index.ts)
- [.omp/skills/trellis-before-dev/SKILL.md](.omp/skills/trellis-before-dev/SKILL.md)
- [.omp/skills/trellis-break-loop/SKILL.md](.omp/skills/trellis-break-loop/SKILL.md)
- [.omp/skills/trellis-check/SKILL.md](.omp/skills/trellis-check/SKILL.md)
- [.omp/skills/trellis-meta/references/customize-local/change-workflow.md](.omp/skills/trellis-meta/references/customize-local/change-workflow.md)
- [.omp/skills/trellis-meta/references/local-architecture/context-injection.md](.omp/skills/trellis-meta/references/local-architecture/context-injection.md)
- [.opencode/lib/trellis-context.js](.opencode/lib/trellis-context.js)
- [.opencode/plugins/inject-subagent-context.js](.opencode/plugins/inject-subagent-context.js)
- [.pi/agents/trellis-check.md](.pi/agents/trellis-check.md)
- [.pi/agents/trellis-implement.md](.pi/agents/trellis-implement.md)
- [.pi/agents/trellis-research.md](.pi/agents/trellis-research.md)
- [.pi/extensions/trellis/index.ts](.pi/extensions/trellis/index.ts)
- [AGENTS.md](AGENTS.md)
- [packages/cli/scripts/copy-templates.js](packages/cli/scripts/copy-templates.js)
- [packages/cli/src/configurators/omp.ts](packages/cli/src/configurators/omp.ts)
- [packages/cli/src/configurators/pi.ts](packages/cli/src/configurators/pi.ts)
- [packages/cli/src/migrations/manifests/0.5.0-rc.5.json](packages/cli/src/migrations/manifests/0.5.0-rc.5.json)
- [packages/cli/src/migrations/manifests/0.5.19.json](packages/cli/src/migrations/manifests/0.5.19.json)
- [packages/cli/src/migrations/manifests/0.6.0-beta.20.json](packages/cli/src/migrations/manifests/0.6.0-beta.20.json)
- [packages/cli/src/migrations/manifests/0.6.0-beta.21.json](packages/cli/src/migrations/manifests/0.6.0-beta.21.json)
- [packages/cli/src/templates/codex/config.toml](packages/cli/src/templates/codex/config.toml)
- [packages/cli/src/templates/codex/index.ts](packages/cli/src/templates/codex/index.ts)
- [packages/cli/src/templates/markdown/agents.md](packages/cli/src/templates/markdown/agents.md)
- [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt](packages/cli/src/templates/omp/extensions/trellis/index.ts.txt)
- [packages/cli/src/templates/opencode/lib/trellis-context.js](packages/cli/src/templates/opencode/lib/trellis-context.js)
- [packages/cli/src/templates/opencode/plugins/inject-subagent-context.js](packages/cli/src/templates/opencode/plugins/inject-subagent-context.js)
- [packages/cli/src/templates/pi/agents/trellis-check.md](packages/cli/src/templates/pi/agents/trellis-check.md)
- [packages/cli/src/templates/pi/agents/trellis-implement.md](packages/cli/src/templates/pi/agents/trellis-implement.md)
- [packages/cli/src/templates/pi/agents/trellis-research.md](packages/cli/src/templates/pi/agents/trellis-research.md)
- [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt](packages/cli/src/templates/pi/extensions/trellis/index.ts.txt)
- [packages/cli/test/templates/codex.test.ts](packages/cli/test/templates/codex.test.ts)
- [packages/cli/test/templates/omp.test.ts](packages/cli/test/templates/omp.test.ts)
- [packages/cli/test/templates/pi.test.ts](packages/cli/test/templates/pi.test.ts)

</details>



This page documents the detailed implementation and architecture of Trellis integration with multiple AI coding platforms beyond Claude Code. It covers the OpenCode plugin system, the Pi and Oh My Pi (OMP) platform extensions, Codex agents and `.toml` configuration, as well as Trellis's broader skill-based platform support including Kiro, Qoder, Kilo, Gemini, Copilot, CodeBuddy, Trae, Kimi, Droid, ZCode, and more.

Additionally, it explains the shared `.agents/` skill layer used across many platforms to unify Trellis capabilities under the `agentskills.io` standard.

---

## OpenCode Integration

OpenCode uses a JavaScript-based plugin system allowing dynamic injection of Trellis context through event hooks, particularly via `experimental.chat.messages.transform`. This makes it a class-2 platform with rich integration possibilities that adjust AI session context on-the-fly rather than relying on static markdown prompts.

### Key Plugins

- **Session Start Plugin (`session-start.js`)**

  Injects compact SessionStart context into the latest user message copy sent to the model, preserving persistent message history intact (e.g. SQLite, TUI history). It uses `TrellisContext` as a context collector to ensure context is injected once per session, supporting session deduplication and avoiding redundant context inflation.

  The injected context includes:

  - Active task state from the `.trellis/tasks/` directory,
  - Developer identity and git metadata,
  - Workflow phase breadcrumbs parsed from `.trellis/workflow.md`,
  - A one-shot artificial `FIRST_REPLY_NOTICE` instructing the AI to acknowledge Trellis context in the user's language.

  This plugin is the foundation for consistent per-turn context injection [packages/cli/src/templates/opencode/plugins/session-start.js:1-65](), [packages/cli/test/templates/opencode.test.ts:104-131]().

- **Subagent Context Injection (`inject-subagent-context.js`)**

  Manages injection for multi-agent flows triggered on `tool.execute.before` events. Depending on the subagent name (e.g. "implement", "check", "research"), it selectively injects rich JSONL context files like `implement.jsonl`, `check.jsonl`, and `.trellis/spec/` documents alongside the current task PRD markdowns.

  Prompts for subagents combine this injected context with the user’s request, wrapped inside structured markdown templates.

  This plugin dynamically scans and builds prompt context for enhanced subagent workflows [packages/cli/src/templates/opencode/plugins/inject-subagent-context.js:1-141](), [packages/cli/src/templates/opencode/lib/trellis-context.js:1-207]().

- **Workflow State Injection (`inject-workflow-state.js`)**

  Implements the per-turn "breadcrumb" feature by parsing `[workflow-state:STATUS]` blocks from `.trellis/workflow.md`. It then inserts a `<workflow-state>...</workflow-state>` block into the user message at every AI turn via the same ephemeral transform hook.

  This provides the AI with a stable grounding of development phase and task status, preventing session context drift in multi-turn dialogs [packages/cli/src/templates/opencode/plugins/inject-workflow-state.js:1-180]().

### Data Flow for OpenCode Plugins

Title: "OpenCode Plugin Event Hooks to Code Entity Data Flow"
```mermaid
graph TD
    subgraph "OpenCode_Runtime"
        U["User Message"] --experimental.chat.messages.transform--> SS["session-start.js"]
        U --experimental.chat.messages.transform--> IWS["inject-workflow-state.js"]
        T["Tool Call"] --tool.execute.before--> ISC["inject-subagent-context.js"]
    end

    subgraph "Trellis_Logic"
        SS --buildSessionContext()--> SC["session-utils.js"]
        ISC --readJsonlWithFiles()--> JSONL["TrellisContext::readJsonlWithFiles()"]
        ISC --readdirSync()--> SPEC[".trellis/spec/"]
    end

    subgraph "Filesystem"
        JSONL --reads--> IMP_JSONL["implement.jsonl"]
        JSONL --reads--> CHK_JSONL["check.jsonl"]
    end

    SS --prependEphemeralText()--> AI["AI Session Context"]
    IWS --prependEphemeralText()--> AI
    ISC --buildPrompt()--> AI
```
Sources: [packages/cli/src/templates/opencode/plugins/session-start.js:1-65](), [packages/cli/src/templates/opencode/plugins/inject-subagent-context.js:1-141](), [packages/cli/src/templates/opencode/plugins/inject-workflow-state.js:1-180](), [packages/cli/src/templates/opencode/lib/trellis-context.js:1-207]()

---

## OMP (Oh My Pi) Integration

The OMP platform integrates Trellis via a TypeScript extension template at `.omp/extensions/trellis/index.ts` which provides session identity derivation, project root detection, trusted context roots, and environment variable injection [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:1-184]().

### Core Features

- **Project Root Detection**

  Implements `findProjectRoot()` that climbs parent directory hierarchies looking for a `.trellis` directory to determine the project root [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:11-20]().

- **Session Identity & Context Keys**

  Provides functions to generate sanitized session keys from session IDs or file paths, with fallback hashing to ensure safe environment variables (`TRELLIS_CONTEXT_ID`) for context scoping [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:23-54]().

- **Trusted Context Roots**

  Mirrors Trellis's `.trellis/config.yaml` `trusted_context_dirs` and auto-trust symlinks like `.trellis/tasks` and `.trellis/workspace`.

  This mechanism allows OMP to safely access task and workspace paths even if outside the root, supporting secure file trust boundaries [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:62-124]().

- **Session Start & Tool Call Hooks**

  Registers handlers for `session_start` and `tool_call` (especially for the "bash" tool) events to inject Trellis context strings and environment variables dynamically into the OMP runtime [packages/cli/test/templates/omp.test.ts:146-161]().

### OMP Integration Data Flow

Title: "OMP Extension Lifecycle and Context Resolution Data Flow"
```mermaid
graph TD
    subgraph "OMP_Runtime"
        TC["tool_call:bash"] --on('tool_call')--> EXT[".omp/extensions/trellis/index.ts"]
        SS["session_start"] --on('session_start')--> EXT
    end

    subgraph "Context_Derivation"
        EXT --deriveContextKey()--> CK["Context Key"]
        EXT --resolveProjectFile()--> PF["Project File Resolution"]
    end

    subgraph "Task_Resolution"
        EXT --resolveActiveTaskStatus()--> SESS_DIR[".trellis/.runtime/sessions/"]
        SESS_DIR --parse()--> TSK["task.json"]
    end

    PF --readFile()--> CTX["Session Context Block"]
    TSK --status()--> CTX
    CTX --sendMessage()--> AI_PROMPT["AI System Prompt"]
```
Sources: [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:1-184](), [packages/cli/test/templates/omp.test.ts:146-161]()

---

## Pi Agent Platform (`.pi/` Directory)

The Pi platform uses an extension at `.pi/extensions/trellis/index.ts` combining concepts similar to OMP and OpenCode but with additional capabilities like native progress cards, throttled output, and multi-run traces [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:1-232]().

### Core Mechanisms

- **Native UI Cards**

  Maintains a set of native partial update cards (`nativeCards`) tracked by IDs to provide real-time progress UI for subagents, limiting memory usage to 20 most recent active cards [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:166-185]().

- **Usage and Run Aggregation**

  Aggregates resource usage (input/output tokens, cache reads/writes, cost) across parallel or sequential runs in a subagent dispatch, providing concise cost accounting for each turn [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:187-206]().

- **Tool Intent and Status Parsing**

  Derives human-readable subagent thinking status (`thinkingIntent`) by interpreting AI thought strings and run metadata, driving UI progress messaging [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:230-245]().

- **Agent JSONL Context Source Mapping**

  Defines a lookup mapping from agent names (e.g. `trellis-implement`) to their structured JSONL files like `implement.jsonl` and `check.jsonl` to resolve context to embed per agent [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:89-94]().

### Pi Agent Definitions

The Trellis CLI bundles `trellis-implement`, `trellis-check`, and `trellis-research` as default agents for Pi. These agents' definition files are written as `.agents/skills/` adhering to the agentskills.io spec for shareable skills [packages/cli/test/templates/pi.test.ts:206-217]().

### Pi Platform Data Flow

Title: "Pi Agent Extension Execution and Card Invalidation Flow"
```mermaid
graph TD
    subgraph "Pi_Runtime"
        TC["tool_call:bash"] --on('tool_call')--> EXT[".pi/extensions/trellis/index.ts"]
        SS["session_start"] --on('session_start')--> EXT
        SA_DISPATCH["subagent_dispatch"] --on('subagent_dispatch')--> EXT
    end

    subgraph "Context_Derivation"
        EXT --deriveContextKey()--> CK["Context Key"]
        EXT --resolveProjectFile()--> PF["Project File Resolution"]
    end

    subgraph "Task_Resolution"
        EXT --resolveActiveTaskStatus()--> SESS_DIR[".trellis/.runtime/sessions/"]
        SESS_DIR --parse()--> TSK["task.json"]
    end

    PF --readFile()--> CTX["Session Context Block"]
    TSK --status()--> CTX
    CTX --sendMessage()--> AI_PROMPT["AI System Prompt"]
    SA_DISPATCH --updateNativeCard()--> NC["Native Card UI"]
```
Sources: [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:1-232](), [packages/cli/test/templates/pi.test.ts:206-217]()

---

## Codex and Skill-Based Platforms

### Codex Configuration (`.codex/config.toml`)

Trellis enforces a project-scoped `.codex/config.toml` with:

- `max_depth = 1` to cap subagent recursion depth and prevent deadlocks caused by unbounded subagent calls.
- Specifies `project_doc_fallback_filenames = ["AGENTS.md"]` for fallback instructions [`.codex/config.toml:1-40`](), [packages/cli/src/templates/codex/config.toml:1-39]().

### AGENTS.md Instructions

Serves as a high-level AI assistant guideline pointing to:

- `.trellis/workflow.md` for development phases and skill routing,
- The `.trellis/spec/` folder for coding guidelines,
- `.trellis/tasks/` for active/archived task JSONL context,
- `.trellis/workspace/` for developer journals,
- `.agents/skills/` for reusable cross-platform Trellis skills,
- `.codex/agents/` for Codex custom subagents [AGENTS.md:6-17]().

### Codex Agent Definitions

Three main agents—`trellis-check`, `trellis-implement`, and `trellis-research`—are defined in `.toml` files under `packages/cli/src/templates/codex/agents/`.

Each agent includes detailed metadata, instructions, and sandbox mode settings. For example, `trellis-check.toml` specifies `workspace-write` sandbox mode and direct developer instructions for code reviewing and self-fixing [packages/cli/test/templates/codex.test.ts:1-120]().

---

### Workflow State Breadcrumb Contract

Trellis enforces a runtime contract for the `<workflow-state>` breadcrumb embedded in every AI turn. It relies on `[workflow-state:STATUS]` blocks in `.trellis/workflow.md` parsed identically by platform-specific hooks and stripped from session start context to avoid duplication [`.trellis/spec/cli/backend/workflow-state-contract.md:1-120`]():

- Parser and stripper regexes use the same `\1` backreference to ensure matching pairs,
- Breadcrumb body corresponds to current task status or a fallback message if unrecognized,
- Injected breadcrumb gives AI a phase- and task-aware frame of reference on every turn,
- Hook event names adapt across platforms (e.g., Gemini uses `BeforeAgent`, others use `UserPromptSubmit`).

Sources: [packages/cli/src/templates/codex/config.toml:1-39](), [.codex/config.toml:1-39](), [AGENTS.md:1-64](), [packages/cli/test/templates/codex.test.ts:1-120](), [.trellis/spec/cli/backend/workflow-state-contract.md:1-120]()

---

## Cross-Platform Compatibility and Shared Skills

### Shared `.agents/` Skills Layer

This directory hosts reusable skills following the `agentskills.io` spec to enable cross-platform sharing of Trellis skill capabilities. Popular platforms like Gemini, Pi, and Codex consume `.agents/skills/` natively.

This approach avoids redundant skill replication and ensures feature uniformity across the Trellis AI ecosystem.

### Platform Mapping Reference Skill

The `platform-map.md` skill documents where key Trellis-managed files live per platform:

| Platform       | Trellis Directory         | Skill / Prompt Type                    |
|----------------|--------------------------|---------------------------------------|
| Claude/Cursor  | `.claude/skills/`         | Skill-based markdown                   |
| OpenCode       | `.opencode/plugins/`      | Plugin-based JS                        |
| Pi             | `.pi/extensions/`         | Extension-based TS                    |
| OMP            | `.omp/extensions/`        | Extension-based TS                    |

This reference is a central grounding guide when onboarding to a new platform [AGENTS.md:16]().

Sources: [AGENTS.md:1-64]()

---

# Summary Diagrams: Mapping Natural Language Platforms to Code Entities

### Diagram 1: Platform → Plugin/Extension/Agent Source Files

Title: "Platform Mapping to Source Plugin and Extension Entities"
```mermaid
graph TB
    OPENCODE["OpenCode plugin-based"] --> |"JS Plugin"| OSS[".opencode/plugins/session-start.js"]
    OPENCODE --> |"JS Plugin"| ISAC[".opencode/plugins/inject-subagent-context.js"]
    OPENCODE --> |"JS Plugin"| IWS[".opencode/plugins/inject-workflow-state.js"]
    
    OMP["OMP extension-based"] --> |"TS Extension"| OMP_EXT[".omp/extensions/trellis/index.ts"]
    OMP --> |"Agent Markdown"| OMP_AGENT[".omp/agents/trellis-implement.md"]
    
    PI["Pi extension-based"] --> |"TS Extension"| PI_EXT[".pi/extensions/trellis/index.ts"]
    PI --> |"Agent Skills"| AGENTS_SKILLS[".agents/skills/trellis-meta/"]
    
    CODEX["Codex skill-based"] --> |"Agents TOML"| CODEX_AGENTS["packages/cli/src/templates/codex/agents/*.toml"]
    CODEX --> |"Project Config"| CODEX_CONFIG[".codex/config.toml"]
    
    SKILL_BASED["Skill-Based Platforms"]
    SKILL_BASED --> AGENTS_SKILLS
```
Sources: [packages/cli/src/templates/opencode/plugins/session-start.js:1-65](), [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:1-184](), [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:1-232](), [packages/cli/src/templates/codex/config.toml:1-39]()

### Diagram 2: Natural Language Context Flow to Code Entity Injection

Title: "Natural Language Input to Code Entity Context Injection Pipeline"
```mermaid
graph LR
    USER_REQ["User Request in Natural Language"]
    AI_HOST["AI Platform Host OpenCode/OMP/Pi/Codex"]

    USER_REQ --> AI_HOST

    AI_HOST --> |"Load Trellis Root / Active Task"| TRELLIS_ROOT[".trellis/"]
    TRELLIS_ROOT --> |"Read workflow.md"| WORKFLOW_MD[".trellis/workflow.md"]
    TRELLIS_ROOT --> |"Scan tasks and spec"| TASKS[".trellis/tasks/"]
    TRELLIS_ROOT --> |"Access shared skills"| AGENTS_SKILLS[".agents/skills/"]

    subgraph Platform_Context_Injection
        AI_HOST --> INJECT_PLUGINS["OpenCode JS Plugins"]
        AI_HOST --> INJECT_EXTENSIONS["OMP / Pi Extensions TS"]
        AI_HOST --> INJECT_AGENTS["Codex Agents / Skill manifests"]
    end

    INJECT_PLUGINS --> |"Inject SessionStart & Workflow State"| AI_PROMPT["AI System Prompt"]
    INJECT_EXTENSIONS --> |"Inject Environment & Context Blocks"| AI_PROMPT
    INJECT_AGENTS --> |"Use Agent Skills & Config TOML"| AI_PROMPT

    AI_PROMPT --> |"Final AI Model Context"| AI_MODEL["AI Model"]
```
Sources: [packages/cli/src/templates/opencode/plugins/session-start.js:1-65](), [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:1-184](), [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:1-232](), [AGENTS.md:1-64]()

---

# References

- OpenCode plugin implementations: `.opencode/plugins/session-start.js`, `.opencode/plugins/inject-subagent-context.js`, `.opencode/plugins/inject-workflow-state.js` [packages/cli/src/templates/opencode/plugins/session-start.js:1-65]()
- OMP extension: `.omp/extensions/trellis/index.ts` [packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:1-184]()
- Pi extension: `.pi/extensions/trellis/index.ts` [packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:1-232]()
- Codex agents: `packages/cli/src/templates/codex/agents/*.toml` [packages/cli/test/templates/codex.test.ts:1-120]()
- Codex config: `.codex/config.toml` [packages/cli/src/templates/codex/config.toml:1-39]()
- Shared skills layer: `.agents/skills/` [AGENTS.md:1-64]()
- Workflow contract spec: `.trellis/spec/cli/backend/workflow-state-contract.md` [.trellis/spec/cli/backend/workflow-state-contract.md:1-120]()
- AGENTS.md instructions file for multi-platform guidance [AGENTS.md:1-64]()

Sources:  
[packages/cli/src/templates/opencode/plugins/session-start.js:1-65](),  
[packages/cli/src/templates/opencode/plugins/inject-subagent-context.js:1-141](),  
[packages/cli/src/templates/opencode/plugins/inject-workflow-state.js:1-180](),  
[packages/cli/src/templates/omp/extensions/trellis/index.ts.txt:1-184](),  
[packages/cli/test/templates/omp.test.ts:146-161](),  
[packages/cli/src/templates/pi/extensions/trellis/index.ts.txt:1-232](),  
[packages/cli/test/templates/pi.test.ts:206-217](),  
[.codex/config.toml:1-39](),  
[AGENTS.md:1-64](),  
[packages/cli/src/templates/codex/agents/trellis-check.toml:1-56](),  
[.trellis/spec/cli/backend/workflow-state-contract.md:1-120]()

---

# Page: CLIAdapter and Platform Detection

# CLIAdapter and Platform Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/hooks/inject-shell-session-context.py](.cursor/hooks/inject-shell-session-context.py)
- [.trellis/scripts/common/cli_adapter.py](.trellis/scripts/common/cli_adapter.py)
- [packages/cli/src/templates/codebuddy/settings.json](packages/cli/src/templates/codebuddy/settings.json)
- [packages/cli/src/templates/qoder/settings.json](packages/cli/src/templates/qoder/settings.json)
- [packages/cli/src/templates/shared-hooks/inject-shell-session-context.py](packages/cli/src/templates/shared-hooks/inject-shell-session-context.py)
- [packages/cli/src/templates/trae/agents/trellis-research.md](packages/cli/src/templates/trae/agents/trellis-research.md)
- [packages/cli/src/templates/trae/hooks.json](packages/cli/src/templates/trae/hooks.json)
- [packages/cli/src/templates/trellis/scripts/common/cli_adapter.py](packages/cli/src/templates/trellis/scripts/common/cli_adapter.py)
- [packages/cli/test/templates/trae.test.ts](packages/cli/test/templates/trae.test.ts)

</details>



## Purpose and Scope

This page provides a deep technical dive into the Python `CLIAdapter` and platform detection mechanics within Trellis. The scope encompasses the `CLIAdapter` class implementation, configuration directory resolution, agent name mapping (`get_agent_name`), run command building (`build_run_command`), platform detection heuristics (`detect_platform()`), shell session context bridging via pre-shell hooks (`inject-shell-session-context.py`), and host normalization across diverse AI coding environments [`.trellis/scripts/common/cli_adapter.py:1-68`]().

Sources: [`.trellis/scripts/common/cli_adapter.py:1-68]()`, [packages/cli/src/templates/trellis/scripts/common/cli_adapter.py:1-68]()

---

## 1. Supported Platforms and Normalization Matrix

Trellis supports a wide range of AI coding assistants and IDEs, each requiring distinct configuration structures, agent definitions, and hook protocols. The `CLIAdapter` class abstracts these variations into a unified interface supporting 19 distinct platform targets.

| Platform | Config Directory (`config_dir_name`) | Integration Pattern | Python Hooks Supported? |
| --- | --- | --- | --- |
| `claude` | `.claude` | Python Hooks (`PreToolUse`, `SessionStart`) | Yes |
| `opencode` | `.opencode` | JS Plugins / Subdirectory Commands | No |
| `cursor` | `.cursor` | Prefix Naming (`trellis-<name>`) | Yes |
| `iflow` | `.iflow` | Python Hooks | Yes |
| `codex` | `.codex` | Skills-based TOML agents | Yes |
| `kilo` | `.kilocode` | Workflow-based | No |
| `kiro` | `.kiro` | Skills-based | Yes |
| `gemini` | `.gemini` | Commands-only | Yes |
| `antigravity` | `.agent` | Workflow-based | No |
| `devin` | `.devin` | Workflow-based | No |
| `qoder` | `.qoder` | Hooks / Settings (`settings.json`) | Yes |
| `codebuddy` | `.codebuddy` | Hooks / Settings (`settings.json`) | Yes |
| `copilot` | `.github/copilot` | Hooks / Prompts (`.prompt.md`) | Yes |
| `droid` | `.factory` | Commands-based | No |
| `pi` | `.pi` | Extension-backed | No |
| `trae` | `.trae` | IDE-only / Hooks (`hooks.json`) | Yes |
| `omp` | `.omp` | Commands-based | No |
| `grok` | `.grok` | Pull-based skills/agents | No |
| `kimi` | `.kimi-code` | Pull-based skills | No |

Sources: [`.trellis/scripts/common/cli_adapter.py:44-64,103-147`]()

---

## 2. The `CLIAdapter` Class Architecture

The `CLIAdapter` dataclass is instantiated with a specific `Platform` literal [`.trellis/scripts/common/cli_adapter.py:44-72`](). It exposes configuration properties, path resolution helpers, and command builders.

### 2.1 Agent Name Mapping (`get_agent_name`)

Certain platforms reserve specific agent names (for example, OpenCode reserves the `plan` agent). `CLIAdapter` utilizes a class-level dictionary `_AGENT_NAME_MAP` to remap these identifiers dynamically [`.trellis/scripts/common/cli_adapter.py:80-97`]().

```python
    _AGENT_NAME_MAP: ClassVar[dict[Platform, dict[str, str]]] = {
        "claude": {},  
        "opencode": {
            "plan": "trellis-plan",  
        },
    }
```

When `get_agent_name("plan")` is called on an `opencode` adapter instance, it returns `"trellis-plan"`, avoiding namespace collisions [`.trellis/scripts/common/cli_adapter.py:87-97`]().

Sources: [`.trellis/scripts/common/cli_adapter.py:73-97`]()

### 2.2 Configuration Directory and Agent Path Resolution

The `config_dir_name` property returns the dotted folder string corresponding to the target platform [`.trellis/scripts/common/cli_adapter.py:103-147`](). Methods `get_config_dir(project_root)` and `get_agent_path(agent, project_root)` construct absolute file system paths for agent files [`.trellis/scripts/common/cli_adapter.py:149-174`]().

- **Most platforms**: Agent definitions are stored as Markdown files under `.platform/agents/<agent>.md`.
- **Codex**: Agent definitions are stored as TOML files under `.codex/agents/<agent>.toml` [`.trellis/scripts/common/cli_adapter.py:160-174`]().

Sources: [`.trellis/scripts/common/cli_adapter.py:100-174`]()

---

## 3. Natural Language to Code Entity Mapping: CLIAdapter Flow

The following diagram bridges the natural language concept of executing an agent task (e.g. initiating a planning run) to the specific Python code entities within `CLIAdapter`.

```mermaid
graph TD
    NL[""User Invokes Plan Task""] -->|"Calls get_cli_adapter()"| GetAdapter["CLIAdapter(platform)"]
    GetAdapter -->|"Invokes"| GetAgentName["CLIAdapter.get_agent_name('plan')"]
    GetAgentName -->|"Maps reserved name"| Remap["OpenCode: 'plan' -> 'trellis-plan'"]
    GetAdapter -->|"Invokes"| GetCmdPath["CLIAdapter.get_commands_path()"]
    GetAdapter -->|"Invokes"| BuildRun["CLIAdapter.build_run_command()"]
    
    Remap --> Exec["Subprocess Execution"]
    GetCmdPath --> Exec
    BuildRun --> Exec

    subgraph CodeEntitySpace ["Code Entity Space"]
        GetAdapter
        GetAgentName
        GetCmdPath
        BuildRun
    end
```

Sources: [`.trellis/scripts/common/cli_adapter.py:80-174`]()

---

## 4. Shell Session Context Bridging

### 4.1 The Problem of Host Session Isolation

No researched AI coding platform exports its internal session or conversation ID directly into the environment of child shell processes executed via tool calls. However, hook-capable platforms pass session identifiers in the JSON payload sent to pre-tool or pre-shell hooks on `stdin`.

Trellis solves this via `inject-shell-session-context.py`, a pre-shell hook registered on events such as Cursor's `beforeShellExecution`, Claude-shaped `PreToolUse`, Gemini's `BeforeTool`, Qoder/CodeBuddy's `PreToolUse`, and Trae's `PreToolUse` [`.cursor/hooks/inject-shell-session-context.py:1-140`](), [packages/cli/src/templates/qoder/settings.json:35-46](), [packages/cli/src/templates/codebuddy/settings.json:35-56](), [packages/cli/src/templates/trae/hooks.json:15-26]().

### 4.2 Hook Execution and Ticket Generation Dataflow

When a shell command is invoked (e.g., executing `task.py start`), the pre-shell hook intercepts the execution, extracts the session ID from the host payload, and writes a short-lived runtime ticket [`.cursor/hooks/inject-shell-session-context.py:113-190`]().

```mermaid
graph TD
    Host[""AI Platform Host (Cursor / Trae / CodeBuddy / Qoder)""] -->|"Fires PreToolUse / beforeShellExecution"| Hook[""inject-shell-session-context.py""]
    Hook -->|"Reads JSON payload from stdin"| Parse["_pending_shell_command()"]
    Parse -->|"Extracts command & session ID"| ResolveRoot["_resolve_trellis_root()"]
    ResolveRoot -->|"Identifies host name via sys.argv[0]"| HostName["_host_platform_name()"]
    HostName -->|"Writes JSON ticket (TTL 30s)"| TicketDir["".trellis/.runtime/shell-tickets/*.json""]
    
    TicketDir -->|"Consumed when lacking native env"| TaskPy[""task.py (start / current / finish)""]

    subgraph CodeEntitySpace ["Code Entity Space"]
        Hook
        Parse
        ResolveRoot
        HostName
        TaskPy
    end
```

Sources: [`.cursor/hooks/inject-shell-session-context.py:1-190`](), [packages/cli/src/templates/shared-hooks/inject-shell-session-context.py:1-190]()

---

## 5. Host Normalization and Environment Safety

The CLI adapter and hook infrastructure implement several defensive normalization strategies to handle cross-platform discrepancies:

1. **Payload Shape Agnosticism**: `_pending_shell_command()` handles both top-level command payloads (Cursor shell execution events) and nested `tool_input` command payloads (Claude/CodeBuddy tool use events) [`.cursor/hooks/inject-shell-session-context.py:113-138`]().
2. **Robust Root Discovery**: `_resolve_trellis_root()` checks payload `cwd` values first, falling back to process `os.getcwd()` to tolerate hosts that report incorrect working directory paths (e.g., CodeBuddy reporting `"/"` for tool calls) [`.cursor/hooks/inject-shell-session-context.py:68-96`]().
3. **UTF-8 Stream Forcing**: All Python scripts and hooks reconfigure `sys.stdin` to UTF-8 with replacement error handling to prevent decoding exceptions across Windows and Unix locales [`.cursor/hooks/inject-shell-session-context.py:26-32`]().
4. **Ticket TTL Cleanup**: Expired tickets inside `.trellis/.runtime/shell-tickets/` are automatically purged during hook execution to prevent stale context retention [`.cursor/hooks/inject-shell-session-context.py:186-190`]().

Sources: [`.cursor/hooks/inject-shell-session-context.py:26-138,186-190`]()

---

# Page: Skills and Slash Commands

# Skills and Salary Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/trellis-brainstorm/SKILL.md](.agents/skills/trellis-brainstorm/SKILL.md)
- [.agents/skills/trellis-meta/references/platform-files/agents.md](.agents/skills/trellis-meta/references/platform-files/agents.md)
- [.agents/skills/trellis-meta/references/platform-files/platform-map.md](.agents/skills/trellis-meta/references/platform-files/platform-map.md)
- [.claude/skills/trellis-brainstorm/SKILL.md](.claude/skills/trellis-brainstorm/SKILL.md)
- [.claude/skills/trellis-meta/references/platform-files/agents.md](.claude/skills/trellis-meta/references/platform-files/agents.md)
- [.claude/skills/trellis-meta/references/platform-files/platform-map.md](.claude/skills/trellis-meta/references/platform-files/platform-map.md)
- [.cursor/skills/trellis-brainstorm/SKILL.md](.cursor/skills/trellis-brainstorm/SKILL.md)
- [.cursor/skills/trellis-meta/references/platform-files/agents.md](.cursor/skills/trellis-meta/references/platform-files/agents.md)
- [.cursor/skills/trellis-meta/references/platform-files/platform-map.md](.cursor/skills/trellis-meta/references/platform-files/platform-map.md)
- [.opencode/skills/trellis-brainstorm/SKILL.md](.opencode/skills/trellis-brainstorm/SKILL.md)
- [.opencode/skills/trellis-meta/SKILL.md](.opencode/skills/trellis-meta/SKILL.md)
- [.opencode/skills/trellis-meta/references/platform-files/agents.md](.opencode/skills/trellis-meta/references/platform-files/agents.md)
- [.opencode/skills/trellis-meta/references/platform-files/hooks-and-settings.md](.opencode/skills/trellis-meta/references/platform-files/hooks-and-settings.md)
- [.opencode/skills/trellis-meta/references/platform-files/platform-map.md](.opencode/skills/trellis-meta/references/platform-files/platform-map.md)
- [.pi/skills/trellis-brainstorm/SKILL.md](.pi/skills/trellis-brainstorm/SKILL.md)
- [.pi/skills/trellis-meta/references/platform-files/platform-map.md](.pi/skills/trellis-meta/references/platform-files/platform-map.md)
- [packages/cli/src/templates/common/skills/brainstorm.md](packages/cli/src/templates/common/skills/brainstorm.md)
- [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md](packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md)

</details>



This page provides a high-level overview of the Trellis skill and command system. Trellis uses a dual-layer approach to AI interaction: **Slash Commands** provide a standardized user-facing interface across different AI IDEs and CLIs, while **Skills** represent the underlying logic, prompts, and automation scripts that power these workflows.

As a PARENT page, this section introduces the high-level concepts and relationships. For detailed implementation references, see the child pages:
- [Developer Workflow Commands](#5.1) — Reference for built-in Trellis slash commands and skills.
- [trellis-meta and Bundled Skills](#5.2) — Documents the bundled skill set shipped by the CLI.
- [Marketplace and Template Registry](#5.3) — Documents the marketplace directory and installable skills.

## Skills vs. Slash Commands

In the Trellis architecture, there is a clear separation between the user-facing trigger and the agentic execution logic:

* **Slash Commands**: These are platform-specific configuration files that define how a user invokes a specific workflow. They act as the entry point and often contain a sequence of steps for the AI to follow. Examples include `.md` files in `.claude/commands/` [/.claude/commands/trellis/finish-work.md:1-3]() or `.prompt.md` files for Copilot [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:1-5](). These templates use placeholders like `{{PYTHON_CMD}}` which are resolved during CLI execution to the correct local Python binary [packages/cli/src/templates/common/skills/brainstorm.md:31-33](), [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:36-36]().
* **Skills**: These are the "brains" of the operation, defined in `.agents/skills/` or platform-specific skill directories. Each skill directory contains a `SKILL.md` file that acts as a system prompt and technical guide for the AI to perform complex, multi-step operations [.agents/skills/trellis-brainstorm/SKILL.md:1-4](). Skills are designed to be portable and often enforce strict planning workflows such as the **Non-Negotiable Planning Contract** which prevents implementation before explicit user approval [.agents/skills/trellis-brainstorm/SKILL.md:8-25]().

### Conceptual Mapping: Natural Language to Code Entities

The following diagram illustrates how a user's natural language intent is routed through platform-specific commands to execute the underlying Trellis skill logic and Python scripts.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserIntent["User types '/trellis:finish-work'"]
    end

    subgraph "Platform_Command_Layer"
        ClaudeCmd[".claude/commands/trellis/finish-work.md"]
        CursorCmd[".cursor/commands/trellis-finish-work.md"]
        OpencodeCmd[".opencode/commands/trellis/finish-work.md"]
        CopilotPrompt["copilot/prompts/finish-work.prompt.md"]
        PiPrompt[".pi/prompts/trellis-finish-work.md"]
    end

    subgraph "Skill_and_Logic_Space"
        FinishSkill[".agents/skills/trellis-finish-work/SKILL.md"]
        TaskScript["python3 ./.trellis/scripts/task.py archive"]
        JournalScript["python3 ./.trellis/scripts/add_session.py"]
    end

    UserIntent --> ClaudeCmd
    UserIntent --> CursorCmd
    UserIntent --> OpencodeCmd
    UserIntent --> CopilotPrompt
    UserIntent --> PiPrompt
    
    ClaudeCmd --> FinishSkill
    CursorCmd --> FinishSkill
    OpencodeCmd --> FinishSkill
    CopilotPrompt --> FinishSkill
    PiPrompt --> FinishSkill
    
    FinishSkill --> TaskScript
    FinishSkill --> JournalScript
```

Sources: [.claude/commands/trellis/finish-work.md:1-66](), [.opencode/commands/trellis/finish-work.md:1-61](), [.cursor/commands/trellis-finish-work.md:1-5](), [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:1-136](), [.agents/skills/trellis-brainstorm/SKILL.md:1-140](), [packages/cli/src/templates/common/skills/brainstorm.md:1-165]()

---

## The `.agents/skills/` Directory

The `.agents/skills/` directory is a central repository for AI capabilities shared across platforms. Each subdirectory under this folder represents a discrete "Skill" provided by Trellis. Skills encapsulate complex workflows, system prompts, and usage constraints designed to enforce best practices and structural discipline.

For example, the `trellis-brainstorm` skill enforces rigorous planning before implementation, guiding users to create task directories, seed `prd.md`, ask focused high-value questions, and converge on agreed-upon MVP scope before any code changes [.agents/skills/trellis-brainstorm/SKILL.md:6-130](). Skills rely on common Python scripts, such as `task.py`, for core operations [.agents/skills/trellis-brainstorm/SKILL.md:32-38]().

For detailed coverage of developer workflows, see [Developer Workflow Commands](#5.1).

| Skill Name | Purpose | Key Script Dependencies |
| --- | --- | --- |
| `trellis-brainstorm` | Guides disciplined requirements discovery and planning. | `task.py` [.agents/skills/trellis-brainstorm/SKILL.md:32-38]() |
| `trellis-finish-work` | Archives tasks and records session history. | `task.py`, `add_session.py` [.claude/commands/trellis/finish-work.md:48-61]() |
| `trellis-continue` | Resumes current active tasks by detecting the current phase. | `get_context.py` [.opencode/commands/trellis/continue.md:9-11]() |

### Skill Execution Logic: Trellis Brainstorming

```mermaid
graph TD
    subgraph "Skill_Logic"
        Step1["Capture User Request in prd.md"]
        Step2["Inspect Evidence in Repository"]
        Step3["Ask One High-Value Question"]
        Step4["Run PRD Convergence Pass"]
    end

    subgraph "Trellis_Code_Entities"
        TaskCreate["python3 ./.trellis/scripts/task.py create"]
        PRDFile["prd.md"]
        DesignFile["design.md"]
        ImplementFile["implement.md"]
    end

    Step1 --> TaskCreate
    TaskCreate --> PRDFile
    Step1 --> PRDFile
    Step2 --> PRDFile
    Step4 --> PRDFile
    Step4 --> DesignFile
    Step4 --> ImplementFile
```

Sources: [.agents/skills/trellis-brainstorm/SKILL.md:45-61](), [packages/cli/src/templates/common/skills/brainstorm.md:122-136](), [packages/cli/src/templates/copilot/prompts/brainstorm.prompt.md:128-136]()

---

## Bundled Skills

Trellis ships with a core set of "bundled skills" deployed automatically to each supported platform's skill directory during `trellis init` or `trellis update` [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:3-7](). These skills provide fundamental capabilities powering core workflows.

Bundled skills reside in `packages/cli/src/templates/common/bundled-skills/` and synchronize into platform skill roots [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:38-60](), [.agents/skills/trellis-meta/references/platform-files/platform-map.md:5-30]().

For a complete breakdown of bundled packages and synchronization mechanisms, see [trellis-meta and Bundled Skills](#5.2).

### Bundled Skill Deployment Flow

```mermaid
graph TD
    TrellisCLI["Trellis CLI trellis init / update"]
    BundledSkillsSource["packages/cli/src/templates/common/bundled-skills/"]

    subgraph "Bundled_Skills"
        TrellisMeta["trellis-meta/SKILL.md"]
        TrellisChannel["trellis-channel/SKILL.md"]
        TrellisSessionInsight["trellis-session-insight/SKILL.md"]
        TrellisSpecBootstrap["trellis-spec-bootstrap/SKILL.md"]
    end

    subgraph "Platform_Skill_Roots"
        ClaudeSkills[".claude/skills/"]
        CursorSkills[".cursor/skills/"]
        OpencodeSkills[".opencode/skills/"]
        AgentsSkills[".agents/skills/"]
        CopilotSkills[".github/skills/"]
    end

    TrellisCLI --> BundledSkillsSource
    BundledSkillsSource --> TrellisMeta
    BundledSkillsSource --> TrellisChannel
    BundledSkillsSource --> TrellisSessionInsight
    BundledSkillsSource --> TrellisSpecBootstrap

    TrellisMeta --> ClaudeSkills
    TrellisMeta --> CursorSkills
    TrellisMeta --> OpencodeSkills
    TrellisMeta --> AgentsSkills
    TrellisMeta --> CopilotSkills

    TrellisChannel --> ClaudeSkills
    TrellisChannel --> CursorSkills
    TrellisChannel --> OpencodeSkills
    TrellisChannel --> AgentsSkills
    TrellisChannel --> CopilotSkills

    TrellisSessionInsight --> ClaudeSkills
    TrellisSessionInsight --> CursorSkills
    TrellisSessionInsight --> OpencodeSkills
    TrellisSessionInsight --> AgentsSkills
    TrellisSessionInsight --> CopilotSkills

    TrellisSpecBootstrap --> ClaudeSkills
    TrellisSpecBootstrap --> CursorSkills
    TrellisSpecBootstrap --> OpencodeSkills
    TrellisSpecBootstrap --> AgentsSkills
    TrellisSpecBootstrap --> CopilotSkills
```

Sources: [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:3-7](), [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:38-60](), [.agents/skills/trellis-meta/references/platform-files/platform-map.md:5-30]()

---

## Workflow Commands Across Platforms

Trellis defines a standardized set of workflow commands supported across platforms:

* `/trellis:start` — Initializes session context and restores memory.
* `/trellis:continue` — Resumes an active task based on the current phase [.opencode/commands/trellis/continue.md:18-20]().
* `/trellis:brainstorm` — Initiates requirements discovery and task creation [.agents/skills/trellis-brainstorm/SKILL.md:34-38]().
* `/trellis:finish-work` — Archives the task and logs the session journal [.claude/commands/trellis/finish-work.md:48-61]().

For marketplace configurations, template registries, and installing external skills, see [Marketplace and Template Registry](#5.3).

Sources: [.agents/skills/trellis-brainstorm/SKILL.md:34-38](), [.claude/commands/trellis/finish-work.md:48-61](), [.opencode/commands/trellis/continue.md:18-20]()

---

## Child Pages

- [Developer Workflow Commands](#5.1)
- [trellis-meta and Bundled Skills](#5.2)
- [Marketplace and Template Registry](#5.3)

---

# Page: Developer Workflow Commands

# Developer Workflow Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/trellis-before-dev/SKILL.md](.agents/skills/trellis-before-dev/SKILL.md)
- [.agents/skills/trellis-check/SKILL.md](.agents/skills/trellis-check/SKILL.md)
- [.agents/skills/trellis-continue/SKILL.md](.agents/skills/trellis-continue/SKILL.md)
- [.agents/skills/trellis-finish-work/SKILL.md](.agents/skills/trellis-finish-work/SKILL.md)
- [.agents/skills/trellis-meta/references/local-architecture/context-injection.md](.agents/skills/trellis-meta/references/local-architecture/context-injection.md)
- [.agents/skills/trellis-meta/references/local-architecture/workflow.md](.agents/skills/trellis-meta/references/local-architecture/workflow.md)
- [.claude/commands/trellis/continue.md](.claude/commands/trellis/continue.md)
- [.claude/commands/trellis/finish-work.md](.claude/commands/trellis/finish-work.md)
- [.claude/skills/trellis-before-dev/SKILL.md](.claude/skills/trellis-before-dev/SKILL.md)
- [.claude/skills/trellis-check/SKILL.md](.claude/skills/trellis-check/SKILL.md)
- [.claude/skills/trellis-meta/references/local-architecture/context-injection.md](.claude/skills/trellis-meta/references/local-architecture/context-injection.md)
- [.claude/skills/trellis-meta/references/local-architecture/workflow.md](.claude/skills/trellis-meta/references/local-architecture/workflow.md)
- [.codex/agents/trellis-check.toml](.codex/agents/trellis-check.toml)
- [.codex/agents/trellis-implement.toml](.codex/agents/trellis-implement.toml)
- [.codex/agents/trellis-research.toml](.codex/agents/trellis-research.toml)
- [.cursor/commands/trellis-continue.md](.cursor/commands/trellis-continue.md)
- [.cursor/commands/trellis-finish-work.md](.cursor/commands/trellis-finish-work.md)
- [.cursor/skills/trellis-before-dev/SKILL.md](.cursor/skills/trellis-before-dev/SKILL.md)
- [.cursor/skills/trellis-check/SKILL.md](.cursor/skills/trellis-check/SKILL.md)
- [.cursor/skills/trellis-meta/references/local-architecture/context-injection.md](.cursor/skills/trellis-meta/references/local-architecture/context-injection.md)
- [.cursor/skills/trellis-meta/references/local-architecture/workflow.md](.cursor/skills/trellis-meta/references/local-architecture/workflow.md)
- [.opencode/agents/trellis-check.md](.opencode/agents/trellis-check.md)
- [.opencode/agents/trellis-implement.md](.opencode/agents/trellis-implement.md)
- [.opencode/commands/trellis/continue.md](.opencode/commands/trellis/continue.md)
- [.opencode/commands/trellis/finish-work.md](.opencode/commands/trellis/finish-work.md)
- [.opencode/skills/trellis-before-dev/SKILL.md](.opencode/skills/trellis-before-dev/SKILL.md)
- [.opencode/skills/trellis-check/SKILL.md](.opencode/skills/trellis-check/SKILL.md)
- [.opencode/skills/trellis-meta/references/local-architecture/context-injection.md](.opencode/skills/trellis-meta/references/local-architecture/context-injection.md)
- [.opencode/skills/trellis-meta/references/local-architecture/workflow.md](.opencode/skills/trellis-meta/references/local-architecture/workflow.md)
- [.pi/prompts/trellis-continue.md](.pi/prompts/trellis-continue.md)
- [.pi/prompts/trellis-finish-work.md](.pi/prompts/trellis-finish-work.md)
- [.pi/skills/trellis-meta/references/local-architecture/context-injection.md](.pi/skills/trellis-meta/references/local-architecture/context-injection.md)
- [.pi/skills/trellis-meta/references/local-architecture/workflow.md](.pi/skills/trellis-meta/references/local-architecture/workflow.md)
- [packages/cli/src/migrations/manifests/0.5.0-beta.18.json](packages/cli/src/migrations/manifests/0.5.0-beta.18.json)
- [packages/cli/src/templates/common/commands/finish-work.md](packages/cli/src/templates/common/commands/finish-work.md)
- [packages/cli/src/templates/copilot/prompts/finish-work.prompt.md](packages/cli/src/templates/copilot/prompts/finish-work.prompt.md)

</details>



The Trellis workflow is driven by a suite of built-in slash commands and skills that orchestrate software development activities through a structured AI-assisted process. These commands serve as the primary interface between a developer's natural language instructions and the underlying automation scripts, which manage tasks, session histories, specifications, and workflows.

This page provides a detailed reference to the main developer workflow commands implemented in Trellis, focusing especially on slash commands and skill files such as `start`, `brainstorm`, `continue`, `finish-work`, `before-dev`, `check`, `break-loop`, `update-spec`, `session-insight`, `spec-bootstrap`, and `create-manifest`.

Sources: [.agents/skills/trellis-continue/SKILL.md:1-61](), [.opencode/commands/trellis/continue.md:1-56]()

---

## Overview of Command Architecture

Trellis commands are implemented as markdown-based skill files and platform-specific commands scattered across directories like `.agents/skills/`, `.claude/commands/`, `.cursor/commands/`, and `.opencode/commands/`. Each command or skill defines a protocol for execution, typically involving:

- Invoking Python automation scripts in `.trellis/scripts/`,
- Reading and writing structured artifacts in `.trellis/tasks/` and `.trellis/workspace/`,
- Consulting project specifications in `.trellis/spec/`,
- Managing task lifecycle phases and sub-agent dispatch.

This layered design enforces a clear separation between **Natural Language Space** (user commands and AI instructions) and **Code Entity Space** (scripts, task data, session logs).

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    User["UserInput"] --> Agent["AIAgent"]
    Agent -- "LoadsSkill" --> SkillFile[".agents/skills/trellis-brainstorm/SKILL.md"]
    SkillFile -- "ExecutesScript" --> PyScript[".trellis/scripts/task.py"]
    PyScript -- "ReadsWrites" --> TaskData[".trellis/tasks/{task}/"]
    PyScript -- "AppendsJournal" --> Journal[".trellis/workspace/{dev}/journal-N.md"]

    subgraph CodeEntitySpace["Code Entity Space"]
        PyScript
        TaskData
        Journal
    end
```

Sources: [.agents/skills/trellis-continue/SKILL.md:1-61](), [.opencode/commands/trellis/continue.md:1-56]()

---

## Command Reference

### start

- **Description:** Initializes the AI development session. It performs an "Artificial Memory" restore by reading current developer identity, recent git history, and active tasks.
- **Key Scripts:** Invokes `.trellis/scripts/get_context.py` to assemble session context and `.trellis/scripts/task.py start` to switch task status from `planning` to `in_progress`.
- **Behavior:** After initializing, if the task is complex, the system routes automatically to the `brainstorm` skill to refine requirements.

Sources: [.agents/skills/trellis-continue/SKILL.md:1-61](), [.opencode/commands/trellis/continue.md:1-56]()

### brainstorm

- **Description:** A structured skill guiding collaborative requirements discovery before implementation begins.
- **Implementation Detail:**  
  - Enforces a **task-first** approach by creating a new task directory via `task.py create` using a concise title and description from user input.
  - Seeds a `prd.md` planning document with initial known facts.
  - Inspects codebase evidence before asking follow-up high-value questions designed to clarify product intent, preferences, scope, risk, and acceptance criteria.
  - Enforces strict rules such as the *Non-Negotiable Planning Contract* and the *Evidence Rule*, ensuring no implementation work starts until the user approves a planning summary.
  - Uses a "First Principles Analysis" framework to analyze requirements fundamentally.
- **Key Functions:**  
  - Calls `task.py create` to generate a new task directory with a default `prd.md`.
  - Runs iterative question-answer cycles updating `prd.md` until requirement convergence is achieved.

Sources: [packages/cli/src/templates/common/skills/brainstorm.md:1-134]()

### continue

- **Description:** Resumes work on the current active task by identifying the workflow phase and guiding the user to the appropriate next step.
- **Implementation Detail:**  
  - Calls `python3 ./.trellis/scripts/get_context.py --mode phase` to retrieve the current workflow Phase Index describing Plan, Execute, and Finish phases [.agents/skills/trellis-continue/SKILL.md:15-24]().
  - Reads the active task's `status` field and artifact presence in `.trellis/tasks/{task}/` [.opencode/commands/trellis/continue.md:25-35]().
- **Routing Logic Overview:**

  | Task Status          | Artifact Presence                      | Next Step                       |
  |----------------------|---------------------------------------|--------------------------------|
  | `planning`           | No `prd.md`                           | Load `brainstorm` phase (1.1)  |
  | `planning`           | Only `prd.md`                        | Lightweight: move to review (1.4) |
  | `planning`           | Complex artifacts complete, missing JSONL | Return to brainstorm (1.1) or complex review (1.3) |
  | `in_progress`        | Implementation not started            | Begin implementation (2.1)     |
  | `in_progress`        | Implementation done, not yet checked | Run checks (2.2)               |
  | `in_progress`        | Check passed                         | Update spec (3.3), commit (3.4)|
  | `completed`          | -                                   | Archive flow                   |

Sources: [.agents/skills/trellis-continue/SKILL.md:1-61](), [.opencode/commands/trellis/continue.md:1-56]()

### finish-work

- **Description:** Ends work on the current task, archiving it and recording session progress [.opencode/commands/trellis/finish-work.md:1-3]().
- **Requirements:**  
  - All code commits must be completed in Phase 3.4 [.opencode/commands/trellis/finish-work.md:37-40]().
  - Refuses to proceed if there are uncommitted relevant changes in the git working tree (excluding `.trellis/` internal files) [.opencode/commands/trellis/finish-work.md:27-38]().
- **Steps:**  
  1. Surveys state via `python3 ./.trellis/scripts/get_context.py --mode record` [.opencode/commands/trellis/finish-work.md:7-9]().
  2. Calls `python3 ./.trellis/scripts/task.py archive <task-name>` to archive the task [.opencode/commands/trellis/finish-work.md:47-49]().
  3. Calls `python3 ./.trellis/scripts/add_session.py` to record session commit hashes and summaries in journal files [.opencode/commands/trellis/finish-work.md:57-61]().

Sources: [.opencode/commands/trellis/finish-work.md:1-66](), [packages/cli/src/templates/common/commands/finish-work.md:1-66]()

### before-dev

- **Description:** Injects project-specific knowledge and context before actual development starts [.opencode/skills/trellis-before-dev/SKILL.md:1-4]().
- **Behavior:**  
  - Runs `python3 ./.trellis/scripts/get_context.py --mode packages` to detect and enumerate project packages [.opencode/skills/trellis-before-dev/SKILL.md:16-18]().
  - Reads `.trellis/spec/<package>/<layer>/index.md` files to inject relevant domain knowledge [.opencode/skills/trellis-before-dev/SKILL.md:25-28]().
  - Enforces a protocol where the AI agent describes the change boundary explicitly before making code changes [.opencode/skills/trellis-before-dev/SKILL.md:38-44]().

Sources: [.opencode/skills/trellis-before-dev/SKILL.md:1-51]()

### check (and variants: check-backend, check-frontend, check-cross-layer)

- **Description:** Performs automated spec and code validation, including linting, type checking, spec consistency, and test coverage [.opencode/skills/trellis-check/SKILL.md:1-8]().
- **Implementation Detail:**  
  - Invokes sub-agent configuration in `.codex/agents/trellis-check.toml` designed for mechanical fixes [.codex/agents/trellis-check.toml:1-8]().
  - Enforces a recursion guard ensuring sub-agents do not spawn further recursive check or implement sub-agents [.codex/agents/trellis-check.toml:10-13]().

Sources: [.opencode/skills/trellis-check/SKILL.md:1-111](), [.codex/agents/trellis-check.toml:1-56]()

### break-loop / update-spec / session-insight / spec-bootstrap / create-manifest

- **break-loop:** Post-mortem bug fix analysis skill to capture insights and lessons from difficult bugs.
- **update-spec:** Synchronizes implementation discoveries and operational lessons back to specification files in `.trellis/spec/`.
- **session-insight:** Builds summaries and insights from developer session artifacts.
- **spec-bootstrap:** Automates creation of initial specification files for new projects or modules.
- **create-manifest:** Generates migration or task manifests listing sub-tasks and artifact states for release orchestration.

Sources: [.agents/skills/trellis-continue/SKILL.md:1-61]()

---

## Workflow Execution Flow

```mermaid
graph TD
    Cmd["/trellis:continue"] --> AIAgent["AIAgent"]
    AIAgent --> GetCtx["python3 ./.trellis/scripts/get_context.py --mode phase"]
    GetCtx --> Wf["/trellis/workflow.md"]
    AIAgent --> TaskJ[".trellis/tasks/{task}/task.json"]
    TaskJ --> Decision["RouteByStatus"]
    Decision --> NextStep["LoadStepDetail"]
```

Sources: [.opencode/commands/trellis/continue.md:7-50](), [.agents/skills/trellis-continue/SKILL.md:12-55]()

---

## Core Python Script Roles and Data Flow

| Script Name          | Commands Used In            | Role Description                                                  |
|----------------------|----------------------------|------------------------------------------------------------------|
| `task.py`            | `brainstorm`, `finish-work`, `start`| Manages `task.json` state machine, task creation, start, archiving      |
| `get_context.py`     | `start`, `continue`, `before-dev`, `check` | Aggregates session context, git status, workflow phase index, project packages and specs |
| `add_session.py`     | `finish-work`              | Records session commit summaries to developer journals           |

Sources: [.opencode/commands/trellis/finish-work.md:47-61](), [.opencode/skills/trellis-before-dev/SKILL.md:16-18]()

---

## Summary Table of Developer Workflow Commands

| Command          | Purpose                                              | Key Implementations & Artifacts                              |
|------------------|----------------------------------------------------|--------------------------------------------------------------|
| `start`          | Initialize session & restore context               | `get_context.py`, `task.py start`                            |
| `brainstorm`     | Collaborative requirements discovery               | `task.py create`, updates `prd.md`, enforces planning gates |
| `continue`       | Resume current task at next workflow step          | `get_context.py --mode phase`, task status routing           |
| `finish-work`    | Archive completed task, record session               | `task.py archive`, `add_session.py`, git status check       |
| `before-dev`     | Inject project knowledge and conventions before coding| `get_context.py --mode packages`, spec reads                  |
| `check`          | Automated spec/code review and fix                   | `trellis-check` sub-agent, lint/type/testing verification    |
| `break-loop`     | Post-mortem bug fix knowledge capture               | Capture bug fix learnings in specs                            |
| `update-spec`    | Sync implementation insights to formal specs         | Spec writeback based on task learnings                       |
| `session-insight`| Summarize and analyze session data                  | Session artifact summaries                                   |
| `spec-bootstrap` | Generate base spec files for new projects            | Initial `.trellis/spec/` bootstrapping                       |
| `create-manifest`| Compose migration/task manifests listing sub-artifacts| Workflow orchestration metadata                              |

Sources: [.opencode/commands/trellis/finish-work.md:1-66](), [.opencode/skills/trellis-before-dev/SKILL.md:1-51]()

---

# Page: trellis-meta and Bundled Skills

# trellis-meta and Bundled Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/trellis-session-insight/SKILL.md](.agents/skills/trellis-session-insight/SKILL.md)
- [.agents/skills/trellis-session-insight/references/cli-quick-reference.md](.agents/skills/trellis-session-insight/references/cli-quick-reference.md)
- [.claude/skills/first-principles-thinking/SKILL.md](.claude/skills/first-principles-thinking/SKILL.md)
- [.claude/skills/first-principles-thinking/references/axiom-based-reasoning.md](.claude/skills/first-principles-thinking/references/axiom-based-reasoning.md)
- [.claude/skills/first-principles-thinking/references/bias-and-debiasing.md](.claude/skills/first-principles-thinking/references/bias-and-debiasing.md)
- [.claude/skills/first-principles-thinking/references/case-studies.md](.claude/skills/first-principles-thinking/references/case-studies.md)
- [.claude/skills/first-principles-thinking/references/decomposition-frameworks.md](.claude/skills/first-principles-thinking/references/decomposition-frameworks.md)
- [.claude/skills/first-principles-thinking/references/thinking-models-toolkit.md](.claude/skills/first-principles-thinking/references/thinking-models-toolkit.md)
- [.claude/skills/trellis-session-insight/SKILL.md](.claude/skills/trellis-session-insight/SKILL.md)
- [.claude/skills/trellis-session-insight/references/cli-quick-reference.md](.claude/skills/trellis-session-insight/references/cli-quick-reference.md)
- [.cursor/skills/trellis-session-insight/SKILL.md](.cursor/skills/trellis-session-insight/SKILL.md)
- [.cursor/skills/trellis-session-insight/references/cli-quick-reference.md](.cursor/skills/trellis-session-insight/references/cli-quick-reference.md)
- [.opencode/skills/trellis-session-insight/SKILL.md](.opencode/skills/trellis-session-insight/SKILL.md)
- [.opencode/skills/trellis-session-insight/references/cli-quick-reference.md](.opencode/skills/trellis-session-insight/references/cli-quick-reference.md)
- [.pi/skills/trellis-session-insight/SKILL.md](.pi/skills/trellis-session-insight/SKILL.md)
- [.pi/skills/trellis-session-insight/references/cli-quick-reference.md](.pi/skills/trellis-session-insight/references/cli-quick-reference.md)
- [.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/check.jsonl](.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/check.jsonl)
- [.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/debug.jsonl](.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/debug.jsonl)
- [.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/implement.jsonl](.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/implement.jsonl)
- [.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/prd.md](.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/prd.md)
- [.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/task.json](.trellis/tasks/archive/2026-03/03-27-self-hosted-gitlab/task.json)
- [packages/cli/src/migrations/manifests/0.6.0.json](packages/cli/src/migrations/manifests/0.6.0.json)
- [packages/cli/src/migrations/manifests/0.6.8.json](packages/cli/src/migrations/manifests/0.6.8.json)
- [packages/cli/src/templates/common/bundled-skills/trellis-channel/SKILL.md](packages/cli/src/templates/common/bundled-skills/trellis-channel/SKILL.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-channel/references/command-reference.md](packages/cli/src/templates/common/bundled-skills/trellis-channel/references/command-reference.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-channel/references/forum.md](packages/cli/src/templates/common/bundled-skills/trellis-channel/references/forum.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-channel/references/progress-debugging.md](packages/cli/src/templates/common/bundled-skills/trellis-channel/references/progress-debugging.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-channel/references/workers.md](packages/cli/src/templates/common/bundled-skills/trellis-channel/references/workers.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-channel/references/workflows.md](packages/cli/src/templates/common/bundled-skills/trellis-channel/references/workflows.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/SKILL.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/SKILL.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-agents.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-agents.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/overview.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/overview.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/generated-files.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/generated-files.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/multi-agent-channel.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/multi-agent-channel.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/overview.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/overview.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/hooks-and-settings.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/hooks-and-settings.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/overview.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/overview.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/skills-and-commands.md](packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/skills-and-commands.md)
- [packages/cli/src/templates/kimi/agents/trellis-research.md](packages/cli/src/templates/kimi/agents/trellis-research.md)
- [packages/cli/src/templates/pi/settings.json](packages/cli/src/templates/pi/settings.json)
- [packages/cli/test/templates/kimi.test.ts](packages/cli/test/templates/kimi.test.ts)

</details>



This page documents the bundled skill set shipped by the Trellis CLI, including `trellis-meta`, `trellis-channel`, `trellis-session-insight`, and `trellis-spec-bootstrap`. It explains how these skills are structured, their purpose, and how they are replicated into each platform directory during `trellis init` and `trellis update`.

## What are Bundled Skills?

Bundled skills are multi-file, built-in capabilities shipped as part of the Trellis CLI npm package. Unlike marketplace skills, which users install separately, bundled skills are automatically written into every supported platform's skill root by `trellis init` and kept in sync by `trellis update` [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:3-5](). They are considered an integral part of Trellis.

A bundled skill is a directory located under `packages/cli/src/templates/common/bundled-skills/<skill>/` [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:7-8](). Each skill directory contains its own `SKILL.md` file (with YAML frontmatter) and may include optional `references/`, assets, or other supporting files. The entire directory tree is copied as-is into each platform's skill root, allowing references to be lazy-loaded rather than flattened into a single `SKILL.md` [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:8-10]().

The Trellis CLI only manages files produced by its own template loaders. Any files manually added by a user to a platform skill root are left untouched [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:17-18]().

### Bundled vs. Project-Local Skills

It's crucial to distinguish between bundled skills and project-local skills, as their ownership and update behavior differ significantly [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:52-62]().

| Aspect | Bundled Skills (`trellis-meta`, `trellis-spec-bootstrap`, `trellis-session-insight`, `trellis-channel`) | Project-Local Skills |
| --- | --- | --- |
| **Source of truth** | `packages/cli/src/templates/common/bundled-skills/<name>/` in Trellis CLI repo [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:55]() | Inside the user project itself [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:55]() |
| **Dispatch** | Auto-dispatched to every platform skill root by `getBundledSkillTemplates()` on `trellis init` / `trellis update` [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:58]() | Created by the user (or another skill) and never moved [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:58]() |
| **Hash tracking** | Every file recorded in `.trellis/.template-hashes.json`; conflict prompt on update [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:60]() | Not tracked [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:60]() |
| **Editing locally** | Allowed but will be marked "modified by user" on next update [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:61]() | Free editing [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:61]() |
| **Customization** | Add a *new* project-local skill with a *different* name that supplements (or supersedes) the bundled one [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:62]() | Edit the file directly [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:62]() |

Sources:  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:3-18  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:52-62  

## Current Bundled Skills

The set of bundled skills is discovered at runtime by listing directories under `templates/common/bundled-skills/` [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:21](). The currently included skills in Trellis v0.6.0 and later are:

| Skill | Purpose |
| --- | --- |
| `trellis-meta` | Explains the local Trellis architecture and customization entry points to an AI working inside a user project [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:25](). |
| `trellis-session-insight` | Wraps the `trellis mem` CLI, enabling an AI to access past conversation logs from Claude Code, Codex, or Pi Agent [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:26](). |
| `trellis-spec-bootstrap` | Provides a platform-neutral workflow for creating or refreshing `.trellis/spec/` from the codebase, with optional GitNexus / ABCoder integration [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:27](). |
| `trellis-channel` | Teaches an AI when to use `trellis channel` for multi-agent collaboration, persistent forum/thread boards, and dispatcher-wait patterns [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:28](). |

Sources:  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:21-28  
- packages/cli/src/migrations/manifests/0.6.0.json:1  

## Skill Replication into Platform Directories

Bundled skills are replicated into each platform's skill directory during `trellis init` and `trellis update`. The mechanism for this auto-dispatch lives primarily in two parts of the CLI codebase:

### Dispatch Wiring Overview

1. **`packages/cli/src/templates/common/index.ts`**:  
   - `listDirectories("bundled-skills")` enumerates all bundled skill directories on disk.  
   - `listBundledSkillFiles(skillDir)` recursively walks each skill directory to collect all files and their contents.  
   - `getBundledSkillTemplates()` returns the cached list of all bundled skills as `CommonBundledSkill[]`.  

2. **`packages/cli/src/configurators/shared.ts`**:  
   - `resolveBundledSkills(ctx)` processes bundled skill directory trees into a flat list of `ResolvedSkillFile[]`, resolving any placeholders in file contents or paths.  
   - `collectSkillTemplates(skillsRoot, workflowSkills, bundledSkills)` merges all workflow and bundled skill files into a single `Map<filePath, content>`, rooted at the platform’s skill directory.  
   - `writeTemplateMap(cwd, files)` writes the collected file map onto disk, creating the platform skill directories populated with the bundled skill files.  

Every supported platform implements its own `collect<Platform>Templates()` function, which incorporates these helpers to collect and place bundled skills into the correct per-platform skill root [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:73-86]().

### Target Platform Skill Roots

All 21 supported platforms receive the full bundled skill set on skill root initialization or update. These are the main skill roots by platform:

| Platform | Bundled Skill Root |
|---|---|
| Claude Code | `.claude/skills/<skill>/` |
| Cursor | `.cursor/skills/<skill>/` |
| OpenCode | `.opencode/skills/<skill>/` |
| Codex | `.agents/skills/<skill>/` |
| Gemini CLI | `.agents/skills/<skill>/` |
| Pi | `.agents/skills/<skill>/` |
| Kimi | `.agents/skills/<skill>/` |
| Kilo | `.kilocode/skills/<skill>/` |
| Kiro | `.kiro/skills/<skill>/` |
| Antigravity | `.agent/skills/<skill>/` |
| Devin | `.devin/skills/<skill>/` |
| Qoder | `.qoder/skills/<skill>/` |
| CodeBuddy | `.codebuddy/skills/<skill>/` |
| GitHub Copilot | `.github/skills/<skill>/` |
| Factory Droid | `.factory/skills/<skill>/` |
| Reasonix | `.reasonix/skills/<skill>/` |
| ZCode | `.zcode/skills/<skill>/` |
| Trae | `.trae/skills/<skill>/` |
| OMP | `.omp/skills/<skill>/` |
| Grok | `.grok/skills/<skill>/` |
| Snow | `.snow/skills/<skill>/` |

Note: Codex, Gemini CLI, Pi, and Kimi share the `.agents/skills/` directory as the upstream Agent Skills workspace alias. These platform collector functions ensure that their contents are byte-identical for any files they write in this shared root [packages/cli/test/templates/kimi.test.ts:133-156]().

### Diagram: Bundled Skill Replication Flow

```mermaid
graph TD
    subgraph "TrellisCLI"
        A[packages/cli/src/templates/common/bundled-skills/] --> B["listDirectories('bundled-skills')"]
        B --> C["listBundledSkillFiles(skillDir)"]
        C --> D["getBundledSkillTemplates()"]
    end

    subgraph "TrellisRuntime"
        D --> E["resolveBundledSkills(ctx)"]
        E --> F["collectSkillTemplates(skillsRoot, workflowSkills, bundledSkills)"]
        F --> G["writeTemplateMap(cwd, files)"]
    end

    subgraph "UserProject"
        G --> H1[".claude/skills/<skill>/"]
        G --> H2[".cursor/skills/<skill>/"]
        G --> H3[".opencode/skills/<skill>/"]
        G --> H4[".agents/skills/<skill>/"]
        G --> H5["... other platform skill roots ..."]
    end
```
**Title:** Bundled Skill Replication Flow

Sources:  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:35-63  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:73-86  
- packages/cli/test/templates/kimi.test.ts:133-156  

## `trellis-meta` Reference Tree

The `trellis-meta` skill is a bundled skill whose main purpose is to explain Trellis's local architecture and the customization entry points available within a user project. It acts as a self-documenting guide that an AI inside the project can query for understanding internal Trellis concepts and platform layout [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:25]().

### Key Reference Documents Included within `trellis-meta`

- **`platform-files/platform-map.md`**:  
  Lists where common Trellis files and directories live across platforms, including skill directories, agent directories, hook/extension paths, and describes platform capability groups such as Trellis sub-agent support and native Trellis sub-agent tools [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:1-72]().

- **`platform-files/agents.md`**:  
  Defines core Trellis agents (`trellis-research`, `trellis-implement`, `trellis-check`), their responsibilities, file locations per platform, context loading modes (hook push vs. agent pull), and guidelines for local modification [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md:1-83]().

- **`platform-files/skills-and-commands.md`**:  
  Explains differences between skills, commands, prompts, and workflows, common entry points per platform, skill structure and modification principles [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/skills-and-commands.md:1-86]().

- **`platform-files/hooks-and-settings.md`**:  
  Documents how platform hooks connect Trellis to runtime events via settings/config files, common hook scripts such as `session-start.py` and `inject-subagent-context.py`, and provides modification principles [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/hooks-and-settings.md:1-72]().

- **`local-architecture/generated-files.md`**:  
  Describes the primary local `.trellis/` directory structure and platform directories, notes template hash usage, and local customization boundaries [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/generated-files.md:1-80]().

- **`customize-local/change-skills-or-commands.md`**:  
  Guidance on modifying local skills, commands, prompts, and workflows, explaining how to differentiate bundled vs project-local skills and recommended editing policies [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:1-123]().

Sources:  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:25  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:1-72  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md:1-83  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/skills-and-commands.md:1-86  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/hooks-and-settings.md:1-72  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/generated-files.md:1-80  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:1-123  

## `trellis-channel`

The `trellis-channel` bundled skill teaches the AI when and how to use the `trellis channel` command for multi-agent collaboration scenarios, persistent forum or thread boards, and dispatcher-wait patterns. This capability enriches Trellis with a durable thread/forum channel runtime supporting project/global scopes, idempotent writes, and event recording [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:28](), [packages/cli/src/migrations/manifests/0.6.0.json:1]().

Its reference files provide detailed documentation on progress visualization, debugging, and normal operation in multi-agent channel workflows:

- **`progress-debugging.md`**:  
  Describes how to interpret the `trellis channel` output, distinguishing between pretty output (for operators) and raw event logs (for diagnostics). It explains how to reconstruct streamed text from progress events, diagnose stalled workers by checking PIDs and logs, and why users should prefer subcommands over direct file grepping [packages/cli/src/templates/common/bundled-skills/trellis-channel/references/progress-debugging.md:1-186]().

Sources:  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:28  
- packages/cli/src/migrations/manifests/0.6.0.json:1  
- packages/cli/src/templates/common/bundled-skills/trellis-channel/references/progress-debugging.md:1-186  

## `trellis-session-insight`

The `trellis-session-insight` skill encapsulates knowledge about `trellis mem`, the Trellis CLI's memory subsystem that reads local conversation logs for Claude Code, Codex, or Pi Agent. This enables AI agents to perform cross-session recall by reaching into historical conversation logs [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:26]().

The `trellis mem` CLI supports subcommands including `projects`, `list`, `search`, `context`, and `extract` and handles memory slicing by different workflow phases (brainstorm, implement, all) corresponding to task lifecycle boundaries [packages/cli/src/migrations/manifests/0.6.0.json:1]().

Sources:  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/local-architecture/bundled-skills.md:26  
- packages/cli/src/migrations/manifests/0.6.0.json:1  

## `first-principles-thinking` (Example of a Bundled Skill)

An example of a bundled skill shipped by Trellis is `first-principles-thinking`. Although not explicitly listed with the main four bundled skills, this skill provides an AI a framework for decomposing complex problems into fundamental assumptions and reasoning up from there.

Typical structure and content includes:

- `SKILL.md`: The primary entry file, describing the purpose, when to apply first principles thinking, and how AI should invoke this skill.
- `references/`: A directory with detailed guides covering:  
  - `thinking-models-toolkit.md`: Collections of mental models for complex reasoning.  
  - `case-studies.md`: Real-world examples applying first-principles decomposition.  
  - `axiom-based-reasoning.md`: Strategies for identifying and challenging basic assumptions.  
  - `decomposition-frameworks.md`: Frameworks for breaking problems into manageable parts.  
  - `bias-and-debiasing.md`: Insight on recognizing and mitigating cognitive biases.

This multi-file structure allows AI sessions to start with the core summary in `SKILL.md` and lazily load deep references when needed, supporting efficient reasoning.

Sources:  
- .claude/skills/first-principles-thinking/SKILL.md  
- .claude/skills/first-principles-thinking/references/thinking-models-toolkit.md  
- .claude/skills/first-principles-thinking/references/case-studies.md  
- .claude/skills/first-principles-thinking/references/axiom-based-reasoning.md  
- .claude/skills/first-principles-thinking/references/decomposition-frameworks.md  
- .claude/skills/first-principles-thinking/references/bias-and-debiasing.md  

## Agent Definitions and Responsibilities

Bundled skills often define or interact with Trellis agents. Agent files are platform-specific but share consistent responsibility boundaries. The primary Trellis agents are:

| Agent | Responsibility |
| --- | --- |
| `trellis-research` | Investigates questions and writes findings into the current task's `research/` directory [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md:15](). |
| `trellis-implement` | Implements changes against `prd.md` and optionally `design.md` / `implement.md` plus related specs and research [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md:16](). |
| `trellis-check` | Reviews changes, fixes issues, and runs checks [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md:17](). |

Agent files specify input reading order (starting from active task context, JSONL files, specs), write boundaries, permitted code change scope, and result reporting [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/agents.md:19-20]().

### Example: `trellis-research` Agent for Kimi Code

The `trellis-research` agent for Kimi Code, defined under `packages/cli/src/templates/kimi/agents/trellis-research.md`, embodies the principle: **do one thing — find, explain, and persist information**.

Key traits:

- Allowed to write **only** under `{TASK_DIR}/research/` directory.
- Forbids code or spec modifications and any git operations.
- Dispatched as a custom sub-agent via the Agent tool.
- The dispatch prompt starts with active task path fetched via `python3 ./.trellis/scripts/task.py current --source`.

This agent ensures that research findings are persisted as files rather than ephemeral chat messages, providing durable knowledge accumulation [packages/cli/src/templates/kimi/agents/trellis-research.md:17-27, 69-85]().

### Diagram: Natural Language Space to Code Entity Space (trellis-research)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_RESEARCH["trellis-researchAgent"] --> NL_PURPOSE["InvestigateFindExplainPersistInfo"]
        NL_PURPOSE --> NL_OUTPUT["OutputFilesUnderTaskDirResearch"]
        NL_PURPOSE --> NL_LIMITS["NoCodeModificationsOutsideResearch"]
    end

    subgraph "CodeEntitySpace"
        CE_RESEARCH_AGENT["packages/cli/src/templates/kimi/agents/trellis-research.md"]
        CE_RESEARCH_AGENT --> CE_NAME["name: trellis-research"]
        CE_RESEARCH_AGENT --> CE_DESC["description: Code and tech search expert..."]
        CE_RESEARCH_AGENT --> CE_TOOLS["tools: Read, Write, Glob, Grep, Bash, Skill, mcp__*"]
        CE_RESEARCH_AGENT --> CE_DISPATCH["DispatchNote: Kimi Code dispatches sub-agent via Agent tool"]
        CE_RESEARCH_AGENT --> CE_CORE_PRINCIPLE["CorePrinciple: find, explain, and PERSIST information"]
        CE_RESEARCH_AGENT --> CE_WRITE_ALLOWED["WriteAllowed: {TASK_DIR}/research/*.md"]
        CE_RESEARCH_AGENT --> CE_WRITE_FORBIDDEN["WriteForbidden: Code files, Spec files, .trellis/scripts/, git"]
        CE_RESEARCH_AGENT --> CE_WORKFLOW_STEP1["WorkflowStep1: Run task.py current --source"]
    end

    NL_RESEARCH --> CE_RESEARCH_AGENT
```
**Title:** Mapping 'trellis-research' Agent from Natural Language to Code

Sources:  
- packages/cli/src/templates/kimi/agents/trellis-research.md:2-9,17-27,69-85  
- packages/cli/src/templates/kimi/agents/trellis-research.md:42-45,73-85   

## Customization and Modification Principles

When modifying bundled skills or related platform files, adhere to the following:

1. If the user specified a single platform, modify only that platform’s directory unless shared workflow or spec files must also change [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:81]().
2. If the user intends "all platforms should do this", synchronize equivalent entry points across all relevant platform directories; do not change only one without others [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:82]().
3. If only "my AI" is mentioned, inspect the existing configuration directories in the project and infer the platform in use [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:83]().
4. For project rules, prefer `.trellis/spec/` or project-local skills over editing bundled skills [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:84]().
5. To change Trellis behavior, edit `.trellis/workflow.md` plus platform hooks, agents, skills, or commands [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:85]().

### Important Note on Bundled Skill Edits

Local edits inside bundled skill directories (e.g., `.{platform}/skills/trellis-meta/`) will not persist after `trellis update` because these files are overwritten with their upstream versions. Recommended approaches are:

- **Contribute upstream**: Submit changes in the Trellis CLI repo under `packages/cli/src/templates/common/bundled-skills/`.
- **Add a project-local skill**: Create a sibling skill with a different name inside the platform’s skill directory to supplement or override intent [packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:121-123]().

Choosing “keep” during update conflict resolution means manually maintaining divergence; otherwise, accept overwrite and re-apply as a project-local skill to ensure smoother updates.

Sources:  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/platform-files/platform-map.md:81-85  
- packages/cli/src/templates/common/bundled-skills/trellis-meta/references/customize-local/change-skills-or-commands.md:121-123

---

# Page: Marketplace and Template Registry

# Marketplace and Template Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-workflow.md](.trellis/spec/cli/backend/commands-workflow.md)
- [.trellis/spec/cli/backend/quality-guidelines.md](.trellis/spec/cli/backend/quality-guidelines.md)
- [.trellis/spec/core/backend/index.md](.trellis/spec/core/backend/index.md)
- [.trellis/spec/guides/index.md](.trellis/spec/guides/index.md)
- [.trellis/spec/tech/repo/index.md](.trellis/spec/tech/repo/index.md)
- [.trellis/workflow.md](.trellis/workflow.md)
- [packages/cli/src/migrations/manifests/0.5.7.json](packages/cli/src/migrations/manifests/0.5.7.json)
- [packages/cli/src/migrations/manifests/0.6.5.json](packages/cli/src/migrations/manifests/0.6.5.json)
- [packages/cli/src/templates/trellis/workflow.md](packages/cli/src/templates/trellis/workflow.md)
- [packages/cli/src/utils/template-fetcher.ts](packages/cli/src/utils/template-fetcher.ts)
- [packages/cli/test/templates/trellis.test.ts](packages/cli/test/templates/trellis.test.ts)
- [packages/cli/test/utils/download-with-strategy.test.ts](packages/cli/test/utils/download-with-strategy.test.ts)
- [packages/cli/test/utils/registry-config.test.ts](packages/cli/test/utils/registry-config.test.ts)
- [packages/cli/test/utils/template-fetcher-cleanup.test.ts](packages/cli/test/utils/template-fetcher-cleanup.test.ts)
- [packages/cli/test/utils/template-fetcher-overwrite.test.ts](packages/cli/test/utils/template-fetcher-overwrite.test.ts)
- [packages/cli/test/utils/template-fetcher.test.ts](packages/cli/test/utils/template-fetcher.test.ts)

</details>



The Marketplace and Template Registry system provides a centralized mechanism for distributing reusable architectural specifications ("specs") and AI agent capabilities ("skills"). It allows developers to bootstrap new projects with high-quality coding guidelines and extend their AI agents with specialized workflows via a remote fetching mechanism powered by `giget`.

---

## Overview and Structure

The marketplace is logically organized to support different types of resources, primarily hosted on GitHub but supporting arbitrary Git providers (GitLab, Bitbucket, self-hosted) via `packages/cli/src/utils/template-fetcher.ts` [packages/cli/src/utils/template-fetcher.ts:1-6](). The registry facilitates the "Specs injected, not remembered" core principle of the Trellis workflow, aligning with `.trellis/workflow.md` [packages/cli/src/templates/trellis/workflow.md:1-12]().

### Registry Source Normalization

To handle diverse input formats, the CLI normalizes various Git URLs into a standard `giget` source string using `normalizeRegistrySource()` [packages/cli/src/utils/template-fetcher.ts:131-155](). This allows users to provide standard browser URLs, which get converted to API-friendly download paths.

Sources: [packages/cli/src/utils/template-fetcher.ts:1-6](), [packages/cli/src/templates/trellis/workflow.md:1-12](), [packages/cli/src/utils/template-fetcher.ts:131-155]()

---

## Marketplace Index (`index.json`)

At the root of the marketplace repository is the `index.json` file, which serves as the manifest of all available templates and skills. The `TEMPLATE_INDEX_URL` constant points to the official marketplace index [packages/cli/src/utils/template-fetcher.ts:19-20]().

Each entry conforms to the `SpecTemplate` interface [packages/cli/src/utils/template-fetcher.ts:44-51]():

```ts
export interface SpecTemplate {
  id: string;
  type: string;
  name: string;
  description?: string;
  path: string;
  tags?: string[];
}
```

Sources: [packages/cli/src/utils/template-fetcher.ts:19-20](), [packages/cli/src/utils/template-fetcher.ts:44-51]()

---

## Available Spec Templates and Bundled Skills

Spec templates are collections of architectural guidelines and quality standards installed into `.trellis/spec/` [packages/cli/src/utils/template-fetcher.ts:25-26](). 

### Bundled vs Marketplace Skills

- **Bundled Skills**: Built-in features shipped with the CLI (`trellis-meta`, `trellis-spec-bootstrap`, `trellis-channel`, `trellis-session-insight`) replicated into platform-native skill directories (`.agents/skills/`) [packages/cli/src/templates/trellis/index.js]().
- **Marketplace Skills**: Remotely stored prompts and workflows installed on demand [packages/cli/src/utils/template-fetcher.ts:19-22]().

Sources: [packages/cli/src/utils/template-fetcher.ts:19-26](), [packages/cli/src/templates/trellis/index.js]()

---

## Installation and Data Flow

The CLI installs templates by mapping their `type` field to the appropriate project directory via `INSTALL_PATHS` [packages/cli/src/utils/template-fetcher.ts:25-30]().

### Diagram: Natural Language to Code Entity Pipeline

```mermaid
graph TD
    User["UserRunTrellisInit"] --> Input["TemplateIdOrGitUrl"]
    Input --> A[normalizeRegistrySource]
    A --> B[parseRegistrySource]
    B --> C[buildRegistryGitUrl]
    C --> D[downloadTemplate]
    D --> E[downloadWithStrategy]
    E --> F[getInstallPath]
    F --> G[LocalProjectDirectory]
```

Sources: [packages/cli/src/utils/template-fetcher.ts:25-30](), [packages/cli/src/utils/template-fetcher.ts:131-201]()

---

## Download Strategies and Robustness

The `downloadWithStrategy()` function governs download behavior based on strategies: `skip`, `overwrite`, or `append` [packages/cli/src/utils/template-fetcher.ts:58](). It omits `preferOffline: true` to ensure fresh content is fetched instead of stale cached copies, addressing issue #383 [packages/cli/test/utils/download-with-strategy.test.ts:1-72]().

Temporary directory cleanup is handled as best-effort to prevent file-lock issues on Windows from crashing download operations [packages/cli/test/utils/template-fetcher-cleanup.test.ts:1-75]().

### Diagram: Publishing Pipeline

```mermaid
graph LR
    SkillDir["marketplace/skills/[name]"] --> Command["trellis:publish-skill"]
    Command --> Identify["IdentifySkillId"]
    Identify --> SyncDocs["UpdateDocsSiteReferences"]
    SyncDocs --> UpdateIdx["UpdateMarketplaceIndexJson"]
    UpdateIdx --> Git["CommitAndPushMarketplace"]
```

Sources: [packages/cli/src/utils/template-fetcher.ts:58](), [packages/cli/test/utils/download-with-strategy.test.ts:1-72](), [packages/cli/test/utils/template-fetcher-cleanup.test.ts:1-75]()

---

# Page: Spec System and Coding Guidelines

# Spec System and Coding Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-ablate.md](.trellis/spec/cli/backend/commands-ablate.md)
- [.trellis/spec/cli/backend/commands-uninstall.md](.trellis/spec/cli/backend/commands-uninstall.md)
- [.trellis/spec/cli/backend/index.md](.trellis/spec/cli/backend/index.md)
- [.trellis/spec/cli/backend/uninstall-scrubbers.md](.trellis/spec/cli/backend/uninstall-scrubbers.md)
- [.trellis/spec/guides/cross-platform-thinking-guide.md](.trellis/spec/guides/cross-platform-thinking-guide.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/check.jsonl](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/check.jsonl)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/design.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/design.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.jsonl](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.jsonl)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/implement.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/prd.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/prd.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/castforge-comparison.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/castforge-comparison.md)
- [.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/final-review.md](.trellis/tasks/archive/2026-08/08-10-full-trellis-ablation/research/final-review.md)
- [packages/cli/src/configurators/opencode.ts](packages/cli/src/configurators/opencode.ts)
- [packages/cli/src/templates/markdown/spec/guides/cross-platform-thinking-guide.md.txt](packages/cli/src/templates/markdown/spec/guides/cross-platform-thinking-guide.md.txt)

</details>



The Trellis Spec System is a curated collection of machine-readable and human-readable markdown files under the `.trellis/spec/` directory. These specs define project-specific coding standards, architectural conventions, and workflows, serving as the **Single Source of Truth** (SSOT) for AI-assisted development within the codebase [.trellis/spec/cli/backend/index.md:9-10](). They are dynamically aggregated and auto-injected into AI coding sessions, ensuring the AI agent and developers share a common understanding of conventions and quality expectations.

This is a parent page. Below is a high-level overview of the spec system, its structural organization, and its runtime role. For deep technical details, refer to the child pages: [Backend and Script Conventions](#6.1), [Unit Test Conventions and Thinking Guides](#6.2), and [Docs-Site Spec and Documentation Workflow](#6.3).

Sources: [.trellis/spec/cli/backend/index.md:9-10]()

---

## Overview of `.trellis/spec/`

Specs are organized by package and layer to target distinct concerns and platform domains. This modular organization enables Trellis to selectively include relevant specs into AI context depending on the active package or development phase.

### Spec Directory Structure and Scope

| Directory | Purpose | Representative Files |
|---|---|---|
| `cli/backend/` | Backend Python script standards and CLI logic | `directory-structure.md`, `script-conventions.md`, `migrations.md`, `quality-guidelines.md`, `platform-integration.md` |
| `cli/unit-test/` | Unit and integration test guidelines, mock and assertion patterns | `conventions.md`, `mock-strategies.md`, `integration-patterns.md` |
| `docs-site/` | Documentation site style guide and release workflow | `style-guide.md`, `sync-on-change.md`, `mdx-guidelines.md` |
| `guides/` | Cross-cutting "Thinking Guides" to head off common pitfalls | `cross-platform-thinking-guide.md`, `cross-layer-thinking-guide.md`, `code-reuse-thinking-guide.md` |

The Trellis spec system distinguishes between:

- **Static Specs**: Stable project rules and implementation conventions maintained as markdown artifacts.
- **Thinking Guides**: Dynamic checklists and cross-cutting best practice summaries designed to catch implicit assumptions or lapses in reasoning, notably for cross-platform and code reuse issues.

These are injected into AI sessions to influence prompt construction and decision-making biases.

Sources: [.trellis/spec/cli/backend/index.md:13-37](), [.trellis/spec/guides/cross-platform-thinking-guide.md:1-183]()

---

## Thinking Guides

Thinking Guides in `.trellis/spec/guides/` compile distilled knowledge about recurrent complexities faced by developers and AI agents, aiming to reduce technical debt and defects.

### Key Thinking Guides

- **Cross-Platform Thinking Guide**: Addresses frequent implicit platform assumptions causing bugs. Topics include Python interpreter resolution (`python3` vs `python`), path separator normalization, line endings, and command availability disparities between macOS/Linux and Windows. It enforces usage of `pathlib.Path` in Python and a centralized `toPosix()` utility in TypeScript when logical paths cross OS boundaries or are persisted [.trellis/spec/guides/cross-platform-thinking-guide.md:3-183]().
- **Code Reuse Thinking Guide**: Encourages thorough search for existing logic before adding new code, and adherence to Trellis synchronization rules such as a single registration point for scripts in `packages/cli/src/templates/trellis/index.ts`.
- **Exhaustive Logic Guide**: Enforces exhaustive branching in TypeScript and Python control flow to prevent silent failures or forgotten cases, especially when extending platforms or workflow statuses.
- **Filesystem Safety Guide**: Codifies the Atomic Write paradigm — writing first to a temp file in the target directory and then renaming atomically — to avoid partial writes corrupting durable state [.trellis/spec/cli/backend/filesystem-safety.md:13-20]().
- **Workflow Continuity**: The Workflow-State Contract spec describes `[workflow-state:STATUS]` breadcrumb syntax, lifecycle hooks, and per-turn state handling ensuring robust workflow transitions [.trellis/spec/cli/backend/index.md:27]().

These guides form cognitive scaffolding and AI prompt checklists to improve cross-layer consistency and recall.

Sources: [.trellis/spec/guides/cross-platform-thinking-guide.md:1-183](), [.trellis/spec/cli/backend/filesystem-safety.md:13-20](), [.trellis/spec/cli/backend/index.md:27]()

---

## Script and Backend Conventions

Trellis backs most internal automation and platform integration on Python 3.9+ scripts living under `.trellis/scripts/`. These scripts follow rigorous architectural conventions to remain dependency-free, portable, and standardized [.trellis/spec/cli/backend/index.md:18]().

### Script Architecture Overview

- **Tiered Python Module Design**: Core shared utilities are isolated in `common/` modules (e.g., `common/paths.py`, `common/io.py`) that provide path safety, atomic writes, and task/session management abstractions.
- **Dogfood Twin Sync**: The `.trellis/scripts/` directory containing runtime Python code must be byte-identical to the corresponding `packages/cli/src/templates/trellis/scripts/` copy, ensuring that the implementation shipped by the CLI and run internally remains fully synchronized with the checked-in source.
- **Atomic Write Enforcement**: All durable file writes are performed using the atomic pattern (temp file within target dir + `os.replace`) to guarantee crash-safe updates [.trellis/spec/cli/backend/filesystem-safety.md:13-20]().

### Bridge Between Natural Language Conventions and Code Entities

Natural Language Space to Code Entity Space: Script Architecture
```mermaid
graph TD
    subgraph Natural_Language_Space_Conventions
        AtomicWrite["Atomic Write Rule"]
        SafePath["Path & Name Safety"]
        ScriptSync["Dogfood Twin Sync"]
        PythonStdLib["Python 3.9+ Standard Library Only"]
    end

    subgraph Code_Entity_Space_Scripts
        PythonScriptsDir[".trellis/scripts/"]
        TemplateScriptsDir["packages/cli/src/templates/trellis/scripts/"]
        CommonIO["common/io.py"]
        CommonPaths["common/paths.py"]
        CommonTaskUtils["common/task_utils.py"]
        AddSessionPy["add_session.py"]
        AtomicWriteUtil["writeFileAtomic (TypeScript)"]

        PythonScriptsDir -->|"Byte-identical"| TemplateScriptsDir
        PythonStdLib --> PythonScriptsDir
        AtomicWrite --> CommonIO
        AtomicWrite --> AtomicWriteUtil
        SafePath --> CommonPaths
        SafePath --> CommonTaskUtils
        CommonIO -->|"Used by"| AddSessionPy
    end
```

Sources: [.trellis/spec/cli/backend/script-conventions.md:9-78](), [.trellis/spec/cli/backend/filesystem-safety.md:13-20]()

---

## AI Session Injection of Specs

Specs are not passive documentation but actively injected into developer AI sessions, enabling agents to dynamically adapt their behavior to project conventions.

1. **Platform Detection & Python Command Resolution**: The spec system contains logic to detect the platform context and resolve the correct Python invocation command (`python3`, `python`, or platform-specific executables) dynamically, abstracted via placeholders like `{{PYTHON_CMD}}` in templates [.trellis/spec/guides/cross-platform-thinking-guide.md:45-58]().
2. **Markdown Aggregation**: Scripts like `get_context.py` scan `.trellis/spec/` subdirectories and compile relevant markdown files into the AI prompt context according to current session mode flags (e.g., `--mode packages`).
3. **Placeholder Expansion**: During config provisioning, placeholders in templates are replaced with platform-aware values, ensuring cross-OS correctness and clean runtime execution.
4. **Workflow-State Breadcrumb Injection**: The `[workflow-state:STATUS]` blocks in `.trellis/workflow.md` serve as the canonical state model for Trellis workflows, injected turn-wise by `inject-workflow-state.py`.
5. **Task Context Inclusion**: The `task.py` command can curate implementation and check spec fragments into JSONL manifests (`implement.jsonl`, `check.jsonl`) that are injected as context for sub-agents to specialize behavior.

### Spec to AI Session Injection Flow

Natural Language Space to Code Entity Space: Spec Injection
```mermaid
graph LR
    subgraph Natural_Language_Space_Docs
        SpecMD[".trellis/spec/cli/backend/*.md"]
        GuideMD[".trellis/spec/guides/*.md"]
        WorkflowMD[".trellis/workflow.md"]
        TaskContext["implement.jsonl / check.jsonl"]
    end

    subgraph Code_Entity_Space_Scripts
        CtxPy["get_context.py"]
        WorkflowState["inject-workflow-state.py"]
        TaskPy["task.py"]
        PythonCmdResolver["getPythonCommand()"]
        PlaceholderReplacer["replacePlaceholders()"]
    end

    SpecMD --> CtxPy
    GuideMD --> CtxPy
    WorkflowMD --> WorkflowState
    TaskContext --> TaskPy
    PythonCmdResolver -->|"Determines"| PlaceholderReplacer
    PlaceholderReplacer -->|"Applies to"| CtxPy
    CtxPy --> AISession["AI Session (Claude/Cursor/OpenCode)"]
    WorkflowState --> AISession
    TaskPy --> AISession
```

Sources: [.trellis/spec/guides/cross-platform-thinking-guide.md:45-58]()

---

## Child Pages

For detailed technical coverage of each major aspect of the spec system, see the following child pages:

- **[Backend and Script Conventions](#6.1)** — Details backend spec files: directory-structure, platform-integration, script-conventions, filesystem-safety, migrations, quality-guidelines, and the Python script architecture used by Trellis itself.
- **[Unit Test Conventions and Thinking Guides](#6.2)** — Covers the unit-test spec, the guides/ directory (cross-layer, cross-platform, code-reuse thinking guides), and how guides act as AI checklists.
- **[Docs-Site Spec and Documentation Workflow](#6.3)** — Covers `.trellis/spec/docs-site/` (style guide, release lifecycle, sync-on-change, config/plugin guidelines) and the changelog/docs gating scripts used before release.

Sources: [.trellis/spec/cli/backend/index.md:17-30]()

---

# Page: Backend and Script Conventions

# Backend and Script Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/config.yaml](.trellis/config.yaml)
- [.trellis/scripts/add_session.py](.trellis/scripts/add_session.py)
- [.trellis/scripts/common/config.py](.trellis/scripts/common/config.py)
- [.trellis/scripts/common/git.py](.trellis/scripts/common/git.py)
- [.trellis/scripts/common/git_context.py](.trellis/scripts/common/git_context.py)
- [.trellis/scripts/common/io.py](.trellis/scripts/common/io.py)
- [.trellis/scripts/common/trellis_config.py](.trellis/scripts/common/trellis_config.py)
- [.trellis/spec/cli/backend/directory-structure.md](.trellis/spec/cli/backend/directory-structure.md)
- [.trellis/spec/cli/backend/filesystem-safety.md](.trellis/spec/cli/backend/filesystem-safety.md)
- [.trellis/spec/cli/backend/script-conventions.md](.trellis/spec/cli/backend/script-conventions.md)
- [packages/cli/src/templates/trellis/config.yaml](packages/cli/src/templates/trellis/config.yaml)
- [packages/cli/src/templates/trellis/scripts/add_session.py](packages/cli/src/templates/trellis/scripts/add_session.py)
- [packages/cli/src/templates/trellis/scripts/common/config.py](packages/cli/src/templates/trellis/scripts/common/config.py)
- [packages/cli/src/templates/trellis/scripts/common/git.py](packages/cli/src/templates/trellis/scripts/common/git.py)
- [packages/cli/src/templates/trellis/scripts/common/git_context.py](packages/cli/src/templates/trellis/scripts/common/git_context.py)
- [packages/cli/src/templates/trellis/scripts/common/io.py](packages/cli/src/templates/trellis/scripts/common/io.py)
- [packages/cli/src/templates/trellis/scripts/common/trellis_config.py](packages/cli/src/templates/trellis/scripts/common/trellis_config.py)
- [packages/cli/test/scripts/add-session.integration.test.ts](packages/cli/test/scripts/add-session.integration.test.ts)
- [packages/cli/test/scripts/task-archive.integration.test.ts](packages/cli/test/scripts/task-archive.integration.test.ts)

</details>



This page details the architectural standards and implementation patterns for the Trellis backend, specifically focusing on the Python workflow scripts located in `.trellis/scripts/` and the TypeScript conventions governing the CLI package. It covers directory structure, cross-platform compatibility strategies, platform integration patterns, the migration system, and the quality guidelines that govern backend development.

## Purpose and Scope

Trellis utilizes a Python-based backend to ensure cross-platform consistency across different AI coding environments (Claude Code, Cursor, OpenCode, Gemini, Codex, etc.). These scripts manage the core lifecycle of tasks, context injection, and multi-agent orchestration. By adhering to a strict "no external dependencies" rule and targeting **Python 3.9+**, Trellis remains portable and easy to initialize in any environment.

Sources: [.trellis/spec/cli/backend/script-conventions.md:7-11]()

## Directory Structure

The backend is organized into a modular hierarchy. Library modules providing shared utilities are separated from entry scripts that are invoked by the CLI or AI agents. The source code follows a **dogfooding architecture** where Trellis uses its own configuration files as templates for new projects.

### Python Backend Layout

The Python scripts under `.trellis/scripts/` are divided into foundational utilities, domain logic, and entry points.

```text
.trellis/scripts/
├── __init__.py           # Package init
├── common/               # Library Modules (Never run directly)
│   ├── __init__.py       # Centralized Windows encoding fix
│   ├── paths.py          # Path constants and repo root discovery
│   ├── io.py             # Standardized JSON read/write (read_json/write_json)
│   ├── tasks.py          # Typed task access (load_task, iter_active_tasks)
│   ├── cli_adapter.py    # Multi-platform CLI abstraction layer
│   ├── task_store.py     # Task CRUD operations (create, archive, set-branch)
│   ├── task_context.py   # JSONL context management (add-context, validate, list-context)
│   ├── active_task.py    # Session-scoped active task resolver
│   ├── config.py         # Config reader (config.yaml, hooks)
│   ├── developer.py      # Developer identity management
│   ├── log.py            # Colors class + log_info/log_error/log_warn/log_success
│   ├── git.py            # run_git() — git command wrapper
│   ├── types.py          # TaskData (TypedDict), TaskInfo (dataclass), AgentRecord
│   ├── task_utils.py     # resolve_task_dir(), run_task_hooks()
│   ├── task_queue.py     # Task queue CRUD
│   ├── git_context.py    # Entry shim → session_context + packages_context
│   ├── session_context.py    # Session context generation (text/json/record)
│   └── packages_context.py  # Package discovery and context
├── hooks/                # Project-specific lifecycle hook scripts
│   └── linear_sync.py    # Example: sync tasks to Linear
├── task.py               # Main CLI shim for task operations (Entry Script)
├── get_context.py        # Logic for assembling AI session context (Entry Script)
├── add_session.py        # Logic for recording agent interactions (Entry Script)
├── init_developer.py     # Developer initialization (Entry Script)
└── get_developer.py      # Get current developer
```

Sources: [.trellis/spec/cli/backend/script-conventions.md:13-46](), [.trellis/spec/cli/backend/directory-structure.md:61-65]()

### TypeScript CLI Layout

The CLI source is organized by responsibility, separating command logic from platform-specific configuration generators.

| Directory          | Responsibility                                                                    |
|--------------------|----------------------------------------------------------------------------------|
| `src/cli/`         | Entry point and argument parsing using Commander.js [.trellis/spec/cli/backend/directory-structure.md:26-27]() |
| `src/commands/`    | High-level command implementations (`init.ts`, `update.ts`, `mem.ts`) [.trellis/spec/cli/backend/directory-structure.md:28-32]() |
| `src/configurators/`| Platform-specific generators (Claude, Cursor, OpenCode, etc.) [.trellis/spec/cli/backend/directory-structure.md:34]() |
| `src/templates/`   | Template utilities, shared hooks, and platform-specific content [.trellis/spec/cli/backend/directory-structure.md:36]() |
| `src/types/`       | TypeScript type definitions [.trellis/spec/cli/backend/directory-structure.md:37]() |
| `src/utils/`       | Shared helpers (semver, file-writer, template-fetcher) [.trellis/spec/cli/backend/directory-structure.md:38]() |

Sources: [.trellis/spec/cli/backend/directory-structure.md:13-42]()

---

## Script Architecture and Data Flow

The following diagrams illustrate how the Python backend bridges the gap between the user's Natural Language requirements (Tasks) and the Code Entity Space (File System and Git).

### Task Lifecycle and Context Assembly

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TaskTitle["TaskTitle/PRD"]
        SessionLog["AgentSessionOutput"]
    end

    subgraph "CodeEntitySpace"
        TaskPy[".trellis/scripts/task.py"]
        TaskStore["common/task_store.py"]
        TaskJSON[".trellis/tasks/{id}/task.json"]
        GetContext[".trellis/scripts/get_context.py"]
        ContextManager["common/task_context.py"]
        ContextJSONL[".trellis/tasks/{id}/context.jsonl"]
        SessionContext["common/session_context.py"]
        PackagesContext["common/packages_context.py"]
        GitContext["common/git_context.py"]
    end

    TaskTitle --> TaskPy
    TaskPy --> TaskStore
    TaskStore --> TaskJSON
    
    SessionLog --> ContextManager
    ContextManager --> ContextJSONL
    
    TaskJSON --> GetContext
    ContextJSONL --> GetContext
    SessionContext --> GetContext
    PackagesContext --> GetContext
    GitContext --> GetContext
    GetContext --> |"Injected Context"| AIAgent["AISession(Claude/Cursor)"]
```

Sources: [.trellis/spec/cli/backend/script-conventions.md:25-44]()

### Workflow State Injection Mechanics

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WorkflowMD[".trellis/workflow.md"]
        Breadcrumb["[workflow-state:STATUS] block"]
    end

    subgraph "CodeEntitySpace"
        InjectHook["shared-hooks/inject-workflow-state.py"]
        ActiveTask["common/active_task.py"]
        TaskJSON["task.json"]
        PlatformHost["PlatformHost(Claude/OpenCode)"]
    end

    WorkflowMD --> InjectHook
    ActiveTask --> InjectHook
    TaskJSON --> |"status field"| ActiveTask
    InjectHook --> |"additionalContext"| PlatformHost
    Breadcrumb -.-> |"Parsed by _TAG_RE"| InjectHook
```

Sources: [.trellis/spec/cli/backend/script-conventions.md:27-34]()

## Filesystem Safety and Atomic Writes

Trellis enforces a strict **Atomic Write** policy for durable state files (e.g., `task.json`, `config.yaml`, journal files). In-place writes are forbidden because they truncate the target on entry, risking data loss during crashes.

### Implementation Pattern

The standard implementation uses a **temp-in-same-dir + rename** strategy.

- **TypeScript**: `writeFileAtomic(filePath, data)` in `packages/cli/src/utils/atomic-write.ts` [.trellis/spec/cli/backend/filesystem-safety.md:28-31]().
- **Python**: `write_text_atomic(path, text)` in `.trellis/scripts/common/io.py` [.trellis/scripts/common/io.py:120-129](). It uses `os.replace()` to ensure the final swap is atomic [.trellis/scripts/common/io.py:146]().

### Path Safety Chokepoints

To prevent path traversal attacks (e.g., `../../victim`), validation occurs at the chokepoint before path operations such as `path.join` or `shutil.move`.

- **Channel Names**: `assertSafeName(name)` rejects problematic names like `.` or `..` segments [.trellis/spec/cli/backend/filesystem-safety.md:75]().
- **Task Archives**: `is_within_tasks_dir()` ensures operations stay within `.trellis/tasks/` [.trellis/spec/cli/backend/filesystem-safety.md:76]().

Sources: [.trellis/spec/cli/backend/filesystem-safety.md:1-93](), [.trellis/scripts/common/io.py:107-160]()

## Platform Integration Layer

The platform integration design centralizes support for different AI coding platforms through registries and shared hooks.

### Integration Components

- **Data Registry**: `src/types/ai-tools.ts` — `AI_TOOLS` record containing platform metadata.
- **Function Registry**: `src/configurators/index.ts` — `PLATFORM_FUNCTIONS` mapping platform IDs to configurator functions.
- **Shared Hooks**: Scripts under `src/templates/shared-hooks/` are platform-independent and written into platform-specific hook directories. For example, `inject-subagent-context.py` handles platform detection using environment variables and script paths [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-188]().
- **CLI Adapter**: The Python module `common/cli_adapter.py` abstracts differences across platforms, including building run commands and normalizing shell session context.

Sources: [.trellis/spec/cli/backend/platform-integration.md:1-80](), [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-188]()

## Update and Migration System

The `trellis update` command synchronizes a user's project with the current CLI version, managing updates of templates and configuration files safely.

### Update Plan Composition

1. **Hash Detection**: The CLI uses `.trellis/.template-hashes.json` to detect modified files, protecting user edits.
2. **Conflict Resolution**: Supports strategies like `overwrite`, `create-new`, and `skip` to handle protected files, ensuring safe merges or backups.
3. **Idempotency**: File hash tracking guarantees that re-running the update on the same unchanged project results in no modifications.

### Migration Manifests

Migration manifests define upgrade steps as JSON files under `packages/cli/src/migrations/manifests/` (e.g., `0.6.13.json`). These include operation types like `rename`, `rename-dir`, `delete`, and `safe-file-delete` that Trellis executes during update phases.

Sources: [.trellis/spec/cli/backend/migrations.md:1-100]()

## Cross-Platform Conventions

### Windows Encoding Fix

Python scripts running on Windows need stream reconfiguration for UTF-8 support. The file `common/__init__.py` applies a centralized fix to Python's `sys.stdout` and `sys.stderr` streams, falling back to `TextIOWrapper` or `detach()` as needed.

Sources: [.trellis/scripts/common/__init__.py](), [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:36-50]()

### Script Standards

- **Python Version**: Python 3.9+ is required for all workflow scripts to leverage modern syntax features without external dependencies.
- **Type Hints**: Use of PEP 604 union type syntax (`str | None`) is allowed only with `from __future__ import annotations`.
- **Path Handling**: Use `pathlib.Path` for filesystem paths in Python and `toPosix()` utility in TS for logical keys.
- **Python Command Placeholder**: The `{{PYTHON_CMD}}` placeholder must resolve to `python` on Windows and `python3` on Linux/macOS.
- **Argument Parsing**: CLI scripts use Python's `argparse` module to parse command-line arguments, e.g., in `task.py` and `add_session.py`.
- **JSON I/O**: Use standardized read/write functions from `common.io` (`read_json_checked`, `write_json`) that distinguish error types and safely write atomic files.

Sources: [.trellis/spec/cli/backend/script-conventions.md:1-2838](), [.trellis/spec/guides/cross-platform-thinking-guide.md:1-100](), [.trellis/scripts/task.py:1-189](), [.trellis/scripts/add_session.py:1-191](), [.trellis/scripts/common/task_store.py:1-190]()

## Twin Script Parity

Trellis maintains two identical Python script trees to ensure consistency between internal usage and user-facing templates.

### Parity Contract

- **Identical Path Sets**: Both trees must have the exact same set of `.py` files.
- **Byte-identical Content**: Each file pair must be exactly equal byte-for-byte, including line endings and trailing whitespace.
- **Test Coverage**: The `regression.test.ts` suite includes a test that compares all Python scripts for parity. Any drift breaks the CI builds.
- **Maintenance**: Edits must be applied to both copies and parity restored via a synchronizing `rsync` command.

Sources: [.trellis/spec/cli/backend/script-conventions.md:50-125](), [.trellis/spec/cli/backend/filesystem-safety.md:115-125](), [packages/cli/test/regression.test.ts:1-178]()

---

# Page: Unit Test Conventions and Thinking Guides

# Unit Test Conventions and Thinking Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [.husky/pre-commit](.husky/pre-commit)
- [.lintstagedrc](.lintstagedrc)
- [.trellis/spec/cli/unit-test/conventions.md](.trellis/spec/cli/unit-test/conventions.md)
- [.trellis/spec/cli/unit-test/index.md](.trellis/spec/cli/unit-test/index.md)
- [.trellis/spec/guides/code-reuse-thinking-guide.md](.trellis/spec/guides/code-reuse-thinking-guide.md)
- [.trellis/spec/guides/cross-platform-thinking-guide.md](.trellis/spec/guides/cross-platform-thinking-guide.md)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/check.jsonl](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/check.jsonl)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/implement.jsonl](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/implement.jsonl)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/prd.md](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/prd.md)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/task.json](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/task.json)
- [.trellis/tasks/archive/2026-07/07-27-fallback-session-cleanup/check.jsonl](.trellis/tasks/archive/2026-07/07-27-fallback-session-cleanup/check.jsonl)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/check.jsonl](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/check.jsonl)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/design.md](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/design.md)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.jsonl](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.jsonl)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.md](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/implement.md)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/prd.md](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/prd.md)
- [.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/task.json](.trellis/tasks/archive/2026-08/08-01-pi-concurrent-session-isolation/task.json)
- [.trellis/workspace/taosu/index.md](.trellis/workspace/taosu/index.md)
- [.trellis/workspace/taosu/journal-3.md](.trellis/workspace/taosu/journal-3.md)
- [.trellis/workspace/taosu/journal-4.md](.trellis/workspace/taosu/journal-4.md)
- [.trellis/workspace/taosu/journal-5.md](.trellis/workspace/taosu/journal-5.md)
- [assets/wx_link2.jpg](assets/wx_link2.jpg)
- [packages/cli/src/configurators/opencode.ts](packages/cli/src/configurators/opencode.ts)
- [packages/cli/src/migrations/manifests/0.4.0-rc.0.json](packages/cli/src/migrations/manifests/0.4.0-rc.0.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.0.json](packages/cli/src/migrations/manifests/0.5.0-beta.0.json)
- [packages/cli/src/templates/markdown/spec/guides/cross-platform-thinking-guide.md.txt](packages/cli/src/templates/markdown/spec/guides/cross-platform-thinking-guide.md.txt)
- [pyrightconfig.json](pyrightconfig.json)

</details>



This section documents the testing standards, directory organization, and cognitive frameworks used to maintain code quality and architectural consistency in Trellis. It covers both the automated test suites (TypeScript/Vitest) and the "Thinking Guides" used as checklists for AI agents and developers to prevent regressions across layers and platforms.

---

## Unit Test Conventions

Trellis uses **Vitest 4.x** as its primary TypeScript testing framework [[.trellis/spec/cli/unit-test/conventions.md:11-11]](.trellis/spec/cli/unit-test/conventions.md). The test suite focuses on validating behavior over implementation, favoring fast-running unit tests and integration tests for critical CLI commands and platform template logic.

### Test Infrastructure Overview

The core testing infrastructure uses TypeScript ESM modules and Vitest, configured in `vitest.config.ts` [[.trellis/spec/cli/unit-test/conventions.md:12-15]](.trellis/spec/cli/unit-test/conventions.md).

| Feature           | Implementation Description                                                     |
|-------------------|-------------------------------------------------------------------------------|
| **Framework**     | Vitest 4.x testing framework                                                  |
| **Module System** | ESM (`"type": "module"` + `"module": "NodeNext"`)                            |
| **Test Files**    | All files matching `test/**/*.test.ts`, excluding `third/**`                 |
| **Setup Files**   | `test/setup.ts` runs before any test; strips environment variables for isolation |
| **Coverage**      | Instrumented via `@vitest/coverage-v8` with scope `src/**/*.ts` (excludes `src/cli/index.ts`) |

Sources: [.trellis/spec/cli/unit-test/conventions.md:7-22]()

### Test Isolation and Environment Variable Management

A cornerstone of test reliability is strict test isolation. To prevent interference from a developer's active shell session environment, the `test/setup.ts` file deletes key environment variables that production resolvers treat as user overrides [[.trellis/spec/cli/unit-test/conventions.md:27-89]](.trellis/spec/cli/unit-test/conventions.md):

- **Group 1 - Production Overrides**: Variables like `TRELLIS_CONTEXT_ID` hijack resolver logic if present and are therefore cleared.
- **Group 2 - Hook Write Targets**: Variables such as `CLAUDE_ENV_FILE` which hooks append to, are cleared so tests don't corrupt real user shell configs.
- **Group 3 - Repo Redirection Vars**: Project directory environment variables (e.g., `CLAUDE_PROJECT_DIR`, `GEMINI_PROJECT_DIR`) are reset so that tests target isolated temporary directories rather than the developer's real Trellis repo.

Sources: [.trellis/spec/cli/unit-test/conventions.md:27-89]()

### Test Naming and Structure

The test directory mirrors the source structure under `src/`. File naming uses `.test.ts` suffix for unit tests and `.integration.test.ts` for integration tests like CLI command end-to-end flows [[.trellis/spec/cli/unit-test/conventions.md:135-153]](.trellis/spec/cli/unit-test/conventions.md). Usually a one-to-one correspondence between test files and source modules is maintained for clarity.

Typical test files use the standard Vitest pattern:

```typescript
import { describe, it, expect } from "vitest";

describe("functionName", () => {
  it("does X when given Y", () => {
    const result = functionName(input);
    expect(result).toBe(expected);
  });
});
```

Setup/teardown hooks clean up temporary directories, restore mocks, and ensure environment cleanliness [[.trellis/spec/cli/unit-test/conventions.md:171-187]](.trellis/spec/cli/unit-test/conventions.md).

Sources: [.trellis/spec/cli/unit-test/conventions.md:135-187]()

### Assertion Patterns and Quality

Prefer **exact match** assertions (`toBe` or `toEqual`) to avoid brittle loose checks (`toBeTruthy`, `.length > 0`) that can obscure subtle bugs [[.trellis/spec/cli/unit-test/conventions.md:193-203]](.trellis/spec/cli/unit-test/conventions.md).

Use snapshot tests sparingly to verify that no-op or structural output matches expectations, especially for complex data like JSON structures.

Sources: [.trellis/spec/cli/unit-test/conventions.md:193-206]()

### Platform Template Integration Tests

Platform-specific integration tests sandbox platform template code (e.g., for Pi or OMP platforms), evaluating transpiled TypeScript in a virtual machine context to verify that slots like `SessionStart` context keys and tool call handlers behave correctly [[packages/cli/test/templates/pi.test.ts:93-117]](packages/cli/test/templates/pi.test.ts), [[packages/cli/test/templates/omp.test.ts:25-50]](packages/cli/test/templates/omp.test.ts).

Sources: [packages/cli/test/templates/pi.test.ts:93-117](), [packages/cli/test/templates/omp.test.ts:25-50]()

---

## Thinking Guides

Thinking Guides are markdown-based, human-readable checklists living under `.trellis/spec/guides/`. They act as AI and human cognitive buffers to catch errors and maintain architectural integrity where automated tests have limited coverage [[.trellis/spec/cli/backend/directory-structure.md:69-71]](.trellis/spec/cli/backend/directory-structure.md).

### Core Thinking Guides Overview

| Guide Name              | Key Concept                   | Primary Purpose                                                                 |
|-------------------------|------------------------------|---------------------------------------------------------------------------------|
| **Cross-Platform Thinking Guide**  | Operating system neutrality | Catch assumptions on OS, shell, path separators; prevent Windows vs Unix bugs [[.trellis/spec/guides/cross-platform-thinking-guide.md:1-4]](.trellis/spec/guides/cross-platform-thinking-guide.md) |
| **Code Reuse Thinking Guide**      | Single source of truth       | Avoid duplication and divergence by searching first, abstracting shared logic [[.trellis/spec/guides/code-reuse-thinking-guide.md:20-21]](.trellis/spec/guides/code-reuse-thinking-guide.md) |

Sources: [.trellis/spec/guides/cross-platform-thinking-guide.md:1-4](), [.trellis/spec/guides/code-reuse-thinking-guide.md:20-21]()

---

### Cross-Platform Thinking Guide Summary

The Cross-Platform Thinking Guide enumerates common assumptions that lead to bugs, especially between Unix-like and Windows systems:

- Assuming Unix shebang (`#!/usr/bin/env python3`) works on Windows fails.
- Assuming path separators `/` instead of native `\` on Windows leads to bugs.
- Assuming line endings (`\n` vs `\r\n`) and shell commands (`grep` vs `findstr`) behave the same.
- Python command naming differences (`python` vs `python3`) by platform.

It prescribes strict rules such as:

- Explicitly note platform-dependent commands in user-facing text, or provide placeholder substitution supported by the CLI [[.trellis/spec/guides/cross-platform-thinking-guide.md:23-58]](.trellis/spec/guides/cross-platform-thinking-guide.md).
- Normalize persistent/structural path strings to POSIX style (`/`) when used as keys in maps or JSON fields to avoid cross-OS mismatches. Use native paths only at the boundary to the filesystem [[.trellis/spec/guides/cross-platform-thinking-guide.md:120-165]](.trellis/spec/guides/cross-platform-thinking-guide.md).
- Use Python's `sys.executable` when spawning Python processes from Python to ensure the same interpreter is used [[.trellis/spec/guides/cross-platform-thinking-guide.md:90-101]](.trellis/spec/guides/cross-platform-thinking-guide.md).

Sources: [.trellis/spec/guides/cross-platform-thinking-guide.md:23-165]()

---

### Code Reuse Thinking Guide Summary

The Code Reuse Guide strives to eliminate duplication that is the primary source of inconsistency bugs. It creates awareness of common duplication "anti-patterns", such as copied validation functions or repeated extraction of JSON fields.

**Key steps before coding:**

1. Search thoroughly (e.g. `grep -r "keyword" .`).
2. Check for existing similar functions or patterns.
3. Prefer extending or sharing existing utilities or abstractions.

**When to abstract or share:**

- Abstract when similar code appears in 3 or more places.
- Avoid abstracting trivial or unique one-off code.

**Additional best practices:**

- Follow exhaustive structure patterns in reducers/action handlers to prevent subtle bugs from missed cases.
- Use a single registration point for template files to avoid desync between `init` and `update` code paths.
- Add regression tests for asymmetrical code paths controlling the same outputs (e.g. `getAllScripts()` for templates) [[.trellis/spec/guides/code-reuse-thinking-guide.md:1-217]](.trellis/spec/guides/code-reuse-thinking-guide.md).

Sources: [.trellis/spec/guides/code-reuse-thinking-guide.md:1-217]()

---

## Data Flow: Thinking Guide and Specification Integration

### Diagram 1: Spec and Guide to Code Entity Mapping

The following diagram bridges Natural Language Spec files (Thinking Guides) to their associated Code Entities tested or realized in the codebase, showing how AI checklists translate into enforced code practices.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G_CODE_REUSE[".trellis/spec/guides/code-reuse-thinking-guide.md"]
        G_CROSS_PLAT[".trellis/spec/guides/cross-platform-thinking-guide.md"]
        S_SCRIPT_CONV[".trellis/spec/cli/backend/script-conventions.md"]
    end

    subgraph "CodeEntitySpace"
        T_ADD_SESSION_INTEGRATION["packages/cli/test/scripts/add-session.integration.test.ts"]
        T_REGRESSION["packages/cli/test/regression.test.ts"]
        T_POSSIBLE_POSIX["packages/cli/src/utils/posix.ts"]
        T_FETCH["packages/cli/src/utils/template-fetcher.ts"]
        T_INIT["packages/cli/src/commands/init.ts"]
        T_PI_TEST["packages/cli/test/templates/pi.test.ts"]
        P_ADD_SESSION[".trellis/scripts/add_session.py"]
        P_ADD_SESSION_TEMPLATE["packages/cli/src/templates/trellis/scripts/add_session.py"]
    end

    G_CROSS_PLAT -- "Requires toPosix() for Map keys" --> T_POSSIBLE_POSIX
    G_CROSS_PLAT -- "Mandates platform-aware Python detection" --> T_INIT
    G_CODE_REUSE -- "Mandates probeRegistryIndex before download" --> T_FETCH
    T_FETCH -- "Used by" --> T_INIT
    S_SCRIPT_CONV -- "Enforces byte-identical content" --> T_REGRESSION
    T_REGRESSION -- "Verifies dogfooding parity" --> P_ADD_SESSION
    T_REGRESSION -- "Verifies dogfooding parity" --> P_ADD_SESSION_TEMPLATE
    T_ADD_SESSION_INTEGRATION -- "Tests add_session.py behavior" --> P_ADD_SESSION
    T_PI_TEST -- "Validates Pi template against platform rules" --> T_INIT
```

Sources: [.trellis/spec/guides/cross-platform-thinking-guide.md:1-183](), [.trellis/spec/guides/code-reuse-thinking-guide.md:1-217](), [.trellis/spec/cli/backend/script-conventions.md:1-60]()

### Diagram 2: Unit Test Suite Architecture and Assertion Mapping

The following diagram associates natural language unit test guidelines with concrete test execution files and source packages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        U_CONV[".trellis/spec/cli/unit-test/conventions.md"]
        U_INDEX[".trellis/spec/cli/unit-test/index.md"]
    end

    subgraph "CodeEntitySpace"
        T_SETUP["test/setup.ts"]
        T_UPDATE_INTEG["packages/cli/test/commands/update.integration.test.ts"]
        T_INIT_INTEG["packages/cli/test/commands/init.integration.test.ts"]
        T_AI_TOOLS["packages/cli/test/types/ai-tools.test.ts"]
        S_VITEST["vitest.config.ts"]
    end

    U_CONV -- "Defines env-leak guard" --> T_SETUP
    U_CONV -- "Defines integration test patterns" --> T_UPDATE_INTEG
    U_CONV -- "Defines integration test patterns" --> T_INIT_INTEG
    U_CONV -- "Defines unit test structure" --> T_AI_TOOLS
    U_INDEX -- "Configures coverage and execution" --> S_VITEST
```

Sources: [.trellis/spec/cli/unit-test/conventions.md:1-220](), [.trellis/spec/cli/unit-test/index.md:1-75]()

---

## Implementation Patterns and Constraints

### Python Script Quality and Compatibility

The Python back-end automation layer enforces strict quality and compatibility rules:

- Python version pinned to 3.9 in CI for maximum compatibility [[.github/workflows/ci.yml:41-49]](.github/workflows/ci.yml).
- Static type checking with `basedpyright` applied on all Python scripts ensures type safety [[pyrightconfig.json:1-1]](pyrightconfig.json).
- Exhaustiveness checks: Given Python’s lack of compile-time exhaustive checking on `if/elif/else` chains, developers must add explicit branches for all enum or Literal types to avoid silent fallback to wrong defaults [[.trellis/spec/guides/code-reuse-thinking-guide.md:147-175]](.trellis/spec/guides/code-reuse-thinking-guide.md).

Sources: [.github/workflows/ci.yml:41-49](), [pyrightconfig.json:1-1](), [.trellis/spec/guides/code-reuse-thinking-guide.md:147-175]()

### CI/CD Pipeline Integration of Testing

The continuous integration pipeline orchestrates all static checks, types, builds, and tests in sequence before merging changes.

```mermaid
flowchart TD
    subgraph "Validation_Steps"
        PY_SYNTAX["py_compile (Python 3.9)"]
        TS_TYPECHECK["pnpm typecheck"]
        PY_TYPECHECK["pnpm lint:py (basedpyright)"]
        VITEST["pnpm test"]
    end

    subgraph "Artifacts"
        CORE_DIST["packages/core/dist/"]
        CLI_DIST["packages/cli/dist/"]
    end

    START([Push/PR]) --> PY_SYNTAX
    PY_SYNTAX --> TS_TYPECHECK
    TS_TYPECHECK --> PY_TYPECHECK
    PY_TYPECHECK --> BUILD["pnpm build"]
    BUILD --> VITEST
    VITEST --> VERIFY["Verify Build Output"]
    VERIFY --> CORE_DIST
    VERIFY --> CLI_DIST
```

This flow ensures Python syntax compatibility, TypeScript type safety, lint compliance, successful build, and passing test suites before artifact deployment [[.github/workflows/ci.yml:27-86]](.github/workflows/ci.yml), [[.trellis/spec/cli/unit-test/index.md:53-62]](.trellis/spec/cli/unit-test/index.md).

Sources: [.github/workflows/ci.yml:27-85](), [.trellis/spec/cli/unit-test/index.md:53-62]()

### Critical Checklist for Implementation

1. **Search First**: Before any code change, grep for existing functions or patterns to prevent duplication or inconsistency [[.trellis/spec/guides/code-reuse-thinking-guide.md:20-30]](.trellis/spec/guides/code-reuse-thinking-guide.md).
2. **Exhaustive Branches**: Add explicit branches for all known enum or Literal types in Python if-else chains to avoid silent fallbacks [[.trellis/spec/guides/code-reuse-thinking-guide.md:147-175]](.trellis/spec/guides/code-reuse-thinking-guide.md).
3. **Path Normalization**: Always normalize persistent keys (i.e., for Map keys, JSON fields) to POSIX paths using `toPosix()` [[.trellis/spec/guides/cross-platform-thinking-guide.md:133-134]](.trellis/spec/guides/cross-platform-thinking-guide.md).
4. **Test Isolation**: Extend the environment variable scrub list in `test/setup.ts` whenever new variables act as production overrides [[.trellis/spec/cli/unit-test/conventions.md:81-86]](.trellis/spec/cli/unit-test/conventions.md).

Sources: [.trellis/spec/guides/code-reuse-thinking-guide.md:20-175](), [.trellis/spec/guides/cross-platform-thinking-guide.md:133-134](), [.trellis/spec/cli/unit-test/conventions.md:81-86]()

---

Sources:  
[.trellis/spec/cli/unit-test/conventions.md:1-220](),  
[.trellis/spec/cli/unit-test/index.md:1-75](),  
[.trellis/spec/guides/cross-platform-thinking-guide.md:1-183](),  
[.trellis/spec/guides/code-reuse-thinking-guide.md:1-217](),  
[.trellis/spec/cli/backend/directory-structure.md:69-71](),  
[.trellis/spec/cli/backend/script-conventions.md:50-60](),  
[packages/cli/test/templates/pi.test.ts:1-235](),  
[packages/cli/test/templates/omp.test.ts:1-182](),  
[packages/cli/test/scripts/add-session.integration.test.ts:1-15](),  
[.trellis/scripts/add_session.py:1-44](),  
[packages/cli/src/templates/trellis/scripts/add_session.py:1-44](),  
[.github/workflows/ci.yml:1-85](),  
[pyrightconfig.json:1-1]()

---

# Page: Docs-Site Spec and Documentation Workflow

# Docs-Site Spec and Documentation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/trellis/create-manifest.md](.claude/commands/trellis/create-manifest.md)
- [.codex/skills/create-manifest/SKILL.md](.codex/skills/create-manifest/SKILL.md)
- [.cursor/commands/trellis-create-manifest.md](.cursor/commands/trellis-create-manifest.md)
- [.trellis/spec/cli/backend/configurator-shared.md](.trellis/spec/cli/backend/configurator-shared.md)
- [.trellis/spec/cli/backend/release-process.md](.trellis/spec/cli/backend/release-process.md)
- [.trellis/spec/docs-site/docs/ascii-art-alignment.md](.trellis/spec/docs-site/docs/ascii-art-alignment.md)
- [.trellis/spec/docs-site/docs/config-guidelines.md](.trellis/spec/docs-site/docs/config-guidelines.md)
- [.trellis/spec/docs-site/docs/directory-structure.md](.trellis/spec/docs-site/docs/directory-structure.md)
- [.trellis/spec/docs-site/docs/index.md](.trellis/spec/docs-site/docs/index.md)
- [.trellis/spec/docs-site/docs/plugin-guidelines.md](.trellis/spec/docs-site/docs/plugin-guidelines.md)
- [.trellis/spec/docs-site/docs/release-lifecycle.md](.trellis/spec/docs-site/docs/release-lifecycle.md)
- [.trellis/spec/docs-site/docs/style-guide.md](.trellis/spec/docs-site/docs/style-guide.md)
- [.trellis/spec/docs-site/docs/sync-on-change.md](.trellis/spec/docs-site/docs/sync-on-change.md)
- [packages/cli/scripts/release.js](packages/cli/scripts/release.js)
- [packages/cli/src/migrations/manifests/0.6.13.json](packages/cli/src/migrations/manifests/0.6.13.json)
- [packages/cli/src/migrations/manifests/0.6.2.json](packages/cli/src/migrations/manifests/0.6.2.json)
- [packages/cli/src/templates/common/commands/continue.md](packages/cli/src/templates/common/commands/continue.md)

</details>



This page details the structure and guidelines for the Trellis documentation site, located under `.trellis/spec/docs-site/`. It covers the style guide, the release lifecycle for documentation, the critical "sync-on-change" matrix for keeping documentation consistent with code changes, configuration and plugin guidelines, and the changelog/docs gating scripts used before releases.

---

## Documentation Site Structure and Style

The Trellis documentation site is built using Mintlify and uses MDX (Markdown + JSX) for content. The core documentation guidelines and styles are defined within the `.trellis/spec/docs-site/` directory.

### Directory Structure

Documentation files adhere to `kebab-case` naming conventions for both files and directories to promote consistency and SEO-friendly URLs. Key folders include:

| Directory | Purpose |
|---|---|
| Root (`/`) | Top-level pages like `index.mdx` and `quickstart.mdx` |
| `essentials/` | Core platform documentation |
| `api-reference/` | API docs and OpenAPI specifications |
| `ai-tools/` | Guides for AI platforms |
| `snippets/` | Reusable content fragments |
| `images/` & `logo/` | Assets like screenshots and branding |

Internationalization is structured by mirroring all English content in a corresponding `zh/` subdirectory that maintains the same structure [.trellis/spec/docs-site/docs/directory-structure.md:1-188]().

### Style Guide

The style guide enforces a consistent and clear writing style tailored for technical audiences [.trellis/spec/docs-site/docs/style-guide.md:1-245]():

- **Voice & Tone**: Professional, friendly, and direct. Use present tense and second person with imperative mood for instructions.
- **Page Structure**: Titles are provided in frontmatter; heading levels: `H2` for major sections, `H3` for subsections; `H1` is never used.
- **Writing Guidelines**:
  - Titles use Title Case; section headings are sentence case.
  - Technical architecture pages open with a clear thesis and immediately ground the reader in concrete scope and source files.
  - Use bulleted lists for non-sequential items and numbered lists for processes.
  - Inline code and fenced code blocks use backticks with explicit syntax highlighting.
- **Content Types**: Categorized as conceptual, procedural, reference, or architecture content for clarity and reader guidance.
- **Changelog & Release Notes Voice**: Written as concise, reference-oriented technical documents, similar to `kubectl` or Rust release notes, avoiding marketing or narrative styles.

Sources: [.trellis/spec/docs-site/docs/style-guide.md:1-245](), [.trellis/spec/docs-site/docs/directory-structure.md:1-188]()

---

## Configuration and Plugin Guidelines

The documentation configuration is maintained in `docs.json`. Manual updates to this file for both English and Chinese navigation groups are required when adding or modifying documentation pages, as Mintlify does not auto-discover pages [.trellis/spec/docs-site/docs/directory-structure.md:7-46](). Configuration patterns and guidelines for Claude Code plugins are detailed separately [.trellis/spec/docs-site/docs/index.md:19-20](). 

Sources: [.trellis/spec/docs-site/docs/index.md:1-65](), [.trellis/spec/docs-site/docs/directory-structure.md:1-188]()

---

## Documentation Release Lifecycle

Trellis documentation handles multiple release tracks for stable, beta, and release candidate (RC) versions, carefully managing which content is live under which path [.trellis/spec/docs-site/docs/release-lifecycle.md:6-116]().

### Versioned Paths and Content Separation

| Path | Role |
|---|---|
| `docs-site/{start,advanced,...}` | Current stable GA (General Availability) docs |
| `docs-site/beta/{start,advanced,...}` | Active beta release infrastructure |
| `docs-site/rc/{start,advanced,...}` | Active release candidate cycle (renamed from beta) |

Non-versioned directories like `blog/`, `marketplace/`, and `images/` live only at the root level and are shared by all docs versions.

### Lifecycle States and Script Automation

Four main lifecycle states enable the phased management of documentation content, driven by shell scripts located under `docs-site/scripts/`:

Diagram: Documentation Lifecycle States Mapped to Code Scripts
```mermaid
graph TD
    T0[T0_ReleaseOnly] -->|"docs-beta-start.sh"| T1[T1_ReleaseAndBeta]
    T1 -->|"docs-beta-to-rc.sh"| T2[T2_ReleaseAndRC]
    T2 -->|"docs-promote.sh"| T3[T3_ReleaseOnlyPromote]
    T3 --> T0
    T0 -- "docs.json: versions = ['Release']"
    T1 -- "docs.json: versions = ['Release', 'Beta']"
    T2 -- "docs.json: versions = ['Release', 'RC']"
    T3 -- "docs.json: versions = ['Release']"
```

- **T0 (Release-only)**: Default steady-state with only stable docs paths visible.
- **T1 (Release + beta)**: Beta content branches off via `docs-beta-start.sh`, and `docs.json` adds a "Beta" version group.
- **T2 (Release + RC)**: Beta content renamed to RC via `docs-beta-to-rc.sh`; `docs.json` updates accordingly.
- **T3 (Release-only GA promote)**: RC content is promoted to stable via `docs-promote.sh`; dev copies are removed, `docs.json` retracts dev versions.

> These scripts only perform content copies or renames. Updates to `docs.json`, navigation banners, or other metadata are manual followups [.trellis/spec/docs-site/docs/release-lifecycle.md:94-117]().

Sources: [.trellis/spec/docs-site/docs/release-lifecycle.md:1-226]()

---

## Documentation Workflow and Consistency Gating

### Sync-on-Change Matrix

Due to frequent updates to the Trellis workflow, platforms, commands, and skills, a rigorous "Sync-on-Change" matrix exists to audit which docs files require updates when core code or templates change [.trellis/spec/docs-site/docs/sync-on-change.md:1-111]().

- Any changes touching `packages/cli/src/templates/` or `packages/cli/src/migrations/` must check the matrix before merging.
- Changes are constrained by commit scope and release channel to avoid incorrectly promoting beta content into stable:
  - Stable content lives under root versioned paths.
  - Beta content lives only under `beta/`.
  - RC content lives only under `rc/`.

**Example: Phase Structure Changes**
When `workflow.md`'s phases or steps change (added, removed, renamed), several doc pages must be updated to reflect new phase indices or transitions. Furthermore, routing references in files like `packages/cli/src/templates/common/commands/continue.md` must be audited using bare-number grep patterns to prevent stale routing pointers [packages/cli/src/migrations/manifests/0.6.2.json:1-9]().

Diagram: Sync-on-Change Pipeline Mapped to Repository Code Entities
```mermaid
graph TD
    CodeChange[CodeChangeInTemplatesOrMigrations] --> SyncMatrixDecision{ConsultSyncMatrix}
    SyncMatrixDecision -- "Trigger1: PhaseStructureChange" --> PhaseDocUpdate[UpdateDocsInRootOrBeta]
    SyncMatrixDecision -- "Trigger2: PlatformChange" --> PlatformDocUpdate[UpdateAiToolsDocsAndDocsJson]
    PhaseDocUpdate --> AuditRouting[AuditBareNumberRoutingInContinueMd]
    PlatformDocUpdate --> UpdateNav[UpdateNavigationInDocsJson]
    AuditRouting --> PreCommitCheck{PreCommitAudit}
    UpdateNav --> PreCommitCheck
    PreCommitCheck -- "PathScopeAudit" --> CommitAndPush[CommitAndPushSubmodules]
```

Sources: [.trellis/spec/docs-site/docs/sync-on-change.md:1-270](), [packages/cli/src/migrations/manifests/0.6.2.json:1-9](), [packages/cli/src/templates/common/commands/continue.md:1-56]()

---

## Changelog and Documentation Gating in Release Process

Releasing Trellis involves strict gating of changelog content and consistency checks on documentation, orchestrated via CLI commands and scripts.

### Manifest and Changelog Creation

The `create-manifest` command generates migration manifests and changelogs as part of each release cycle [.claude/commands/trellis/create-manifest.md:1-170]():

- Identify last release tag via `git tag`.
- Gather commits since last release scoped to relevant source files under `packages/cli/src/` and `packages/core/src/`.
- Classify changes as `feat`, `fix`, `refactor`, or `chore`.
- Draft changelog entries observing the style guide voice.
- Populate manifest fields: `breaking`, `recommendMigrate`, `migrations`, `migrationGuide`, `aiInstructions`, and `notes`.
- Pipe the manifest JSON into `packages/cli/scripts/create-manifest.js`.
- Create matching changelog MDX files in `docs-site/changelog/v<version>.mdx` and `docs-site/zh/changelog/v<version>.mdx` with mirrored structure.
- Update `docs-site/docs.json` changelog page lists and navbar links.

### Release Gating Script (`release.js`)

The `packages/cli/scripts/release.js` script centralizes release operations for the CLI and core package pair with strict gating steps:

- Verify manifest continuity with `check-manifest-continuity.js` [.trellis/spec/cli/backend/release-process.md:1-328]().
- For `beta`, `rc`, or `promote` releases, run the docs guard which calls `check-docs-changelog.js` to verify changelog and docs updates [packages/cli/scripts/release.js:61-64]().
- Run test suites on core and CLI packages.
- Pre-release git commit for non-`.trellis` changes including `docs-site` submodule pointer updates.
- Version bump via `bump-versions.js`.
- Additional invariants check with `release-preflight.js`.
- Commit version bump and tag the release.
- Push commits and tags to remote, confirming the push landed successfully.

### Submodule Commit Ordering

Since `docs-site` is managed as a git submodule, it is critical that:
- The submodule commit and push occurs **first** in the release flow.
- Then commit and push the main repo's updated submodule pointer referencing the pushed SHA.

If the submodule SHA referenced in the main repo does not exist on the submodule remote (due to push ordering errors), CI checkout will fail [.trellis/spec/cli/backend/release-process.md:100-155](). A helper script verifies submodule commit reachability with `git merge-base --is-ancestor` [.trellis/spec/cli/backend/release-process.md:100-155]().

Sources: [.claude/commands/trellis/create-manifest.md:1-170](), [packages/cli/scripts/release.js:1-162](), [.trellis/spec/cli/backend/release-process.md:1-328]()

---

# References

- [.trellis/spec/docs-site/docs/style-guide.md]()
- [.trellis/spec/docs-site/docs/directory-structure.md]()
- [.trellis/spec/docs-site/docs/release-lifecycle.md]()
- [.trellis/spec/docs-site/docs/sync-on-change.md]()
- [.trellis/spec/docs-site/docs/index.md]()
- [.claude/commands/trellis/create-manifest.md]()
- [packages/cli/scripts/release.js]()
- [.trellis/spec/cli/backend/release-process.md]()
- [packages/cli/src/migrations/manifests/0.6.2.json]()
- [packages/cli/src/templates/common/commands/continue.md]()
- [.trellis/spec/cli/backend/configurator-shared.md]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.husky/pre-commit](.husky/pre-commit)
- [.lintstagedrc](.lintstagedrc)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [.trellis/spec/cli/unit-test/conventions.md](.trellis/spec/cli/unit-test/conventions.md)
- [.trellis/spec/cli/unit-test/index.md](.trellis/spec/cli/unit-test/index.md)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/check.jsonl](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/check.jsonl)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/implement.jsonl](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/implement.jsonl)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/prd.md](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/prd.md)
- [.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/task.json](.trellis/tasks/archive/2026-07/07-27-codex-hook-truncation-recovery/task.json)
- [.trellis/tasks/archive/2026-07/07-27-fallback-session-cleanup/check.jsonl](.trellis/tasks/archive/2026-07/07-27-fallback-session-cleanup/check.jsonl)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)
- [pyrightconfig.json](pyrightconfig.json)

</details>



Trellis employs a comprehensive, multi-layered testing approach to guarantee the robustness of both the TypeScript-based CLI package (`@mindfoldhq/trellis`) and the Python agent orchestration scripts projected into user environments. The strategies span unit, integration, regression, and golden output tests across TypeScript and Python codebases, orchestrated within automated CI/CD workflows.

---

## Test Infrastructure Overview

The test infrastructure is divided primarily into two domains of responsibility:

- **TypeScript Tests**: Utilize Vitest to validate CLI commands, platform configurators, the migration system, and template integrity. These tests are located under `packages/cli/test/` [packages/cli/test/regression.test.ts:1-20]().
- **Python Tests**: Leverage Pytest-style harnesses executed on Python scripts generated into `.trellis/` directories. These tests validate task management scripts, context injection limits, and use golden output files for regression verification.

A core concern is cross-platform and encoding consistency, especially for Windows environments, where path handling and output encoding bugs have historically occurred [packages/cli/test/regression.test.ts:81-125]().

| Test Category       | Primary Tool         | Location               | Focus                                              |
|---------------------|----------------------|------------------------|----------------------------------------------------|
| **TypeScript Tests** | Vitest               | `packages/cli/test/`   | CLI workflows, migrations, template fidelity       |
| **Python Tests**     | Pytest-compatible TS harness | `packages/cli/test/` (driver), `.trellis/` (scripts) | Python agent orchestration, context injection, golden outputs |
| **CI/CD Pipeline**   | GitHub Actions       | `.github/workflows/`   | Cross-platform automation, build, test, and release|

### Testing System Map: Natural Language Space to Code Entity Space Bridge

```mermaid
graph TD
    subgraph "TypeScript_Verification"
        vitest["VitestRunner"] --> regTest["regressionTestFile"]
        regTest --> migrations["migrationsIndex"]
        regTest --> configurators["configuratorsIndex"]
        regTest --> fileWriter["fileWriterUtil"]
    end

    subgraph "Python_Verification"
        pytestRunner["PytestLikeRunner"] --> trellisIndex["trellisTemplateIndex"]
        trellisIndex --> taskScript["taskScriptPy"]
        trellisIndex --> addSessionScript["addSessionScriptPy"]
        trellisIndex --> commonCliAdapter["commonCliAdapter"]
    end

    subgraph "Golden_Testing_Data"
        goldenEngine["GoldenRegressionEngine"] --> stdoutFiles["StdoutFiles"]
        goldenEngine --> stderrFiles["StderrFiles"]
        goldenEngine --> exitCodeFiles["ExitCodeFiles"]
    end
```
*Figure 1: Bridge between testing concepts and code entity modules.*

Sources: [packages/cli/test/regression.test.ts:1-20](), [packages/cli/test/regression.test.ts:46-58](), [packages/cli/src/templates/trellis/index.ts:20-58]()

---

## TypeScript Test Suite

The TypeScript test suite forms the backbone of CLI validation, with tests organized by historically important regression categories to prevent recurrence of past bugs. These are managed using Vitest under `packages/cli/test/`.

- **Regression Testing**: Organized by known bug classes, such as Windows encoding issues, path handling, migration engine correctness, template integrity, and platform registry consistency [packages/cli/test/regression.test.ts:1-13]().
- **Windows Encoding and Platform Consistency**: Tests confirm the presence of `_configure_stream` and reconfiguration patterns in `common/__init__.py` to enforce UTF-8 encoding on Windows subprocesses, mitigating `UnicodeEncodeError` risks [packages/cli/test/regression.test.ts:81-92]().
- **Migration Engine Validation**: Using methods like `getAllMigrations()` and `hasPendingMigrations()`, the suite ensures correct detection and application of workspace migrations throughout version updates [packages/cli/test/regression.test.ts:21-27]().

For full structure, regression categories, and individual test suites, see [TypeScript Test Suite](#7.1).

Sources: [packages/cli/test/regression.test.ts:1-160](), [packages/cli/src/templates/trellis/index.ts:20-58]()

---

## Python Script Tests and Golden Tests

The Python test harnesses live in the `.trellis` workflow directories and are triggered from the TypeScript suite, verifying the behavior of task management and context injection scripts:

- **Task Management Validation**: Tests target the command implementations of `task.py` such as `cmd_start`, `cmd_create`, and `cmd_archive` that govern task lifecycle state [packages/cli/src/templates/trellis/scripts/task.py:171-172](), [.trellis/scripts/common/task_store.py:1-190]().
- **Context File Hygiene and Validation**: The `cmd_validate` function scans JSONL manifest files (`implement.jsonl`, `check.jsonl`) to ensure they contain valid entries and warn on potential issues like code files incorrectly included in AI context [packages/cli/src/templates/trellis/scripts/common/task_context.py:157-158](), [.trellis/scripts/common/task_context.py:35-56]().
- **Context Injection Limits**: Integration tests confirm Python hooks (e.g. `inject-subagent-context.py`) correctly enforce file size limits to avoid AI context overflow during sub-agent calls [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:177-185]().

For detailed patterns, harness structures, and golden test descriptions, see [Python Script Tests and Golden Tests](#7.2).

Sources: [.trellis/scripts/task.py:1-189](), [packages/cli/src/templates/trellis/scripts/common/task_context.py:1-197](), [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-188]()

---

## CI/CD Pipeline

Trellis leverages GitHub Actions workflows defined under `.github/workflows/` to automate the build, test, and release processes on Linux, macOS, and Windows runners.

### CI/CD Workflow Architecture

```mermaid
graph TD
    subgraph "Local_Prehook_Checks"
        husky["HuskyPreCommitHook"] --> lintStaged["LintStagedTask"]
        husky --> testsLocal["VitestLocalRun"]
    end

    subgraph "GitHub_Actions_CI"
        trigger["GitPushOrPR"] --> setupNode["SetupNodeAction"]
        setupNode --> setupPython["SetupPythonAction"]
        setupPython --> pyCompile["PyCompileStep"]
        pyCompile --> build["PnpmBuildStep"]
        build --> test["PnpmTestStep"]
    end

    subgraph "Release_Pipeline"
        tagPush["PushVersionTag"] --> preflight["ReleasePreflightScript"]
        preflight --> publishCore["PublishCoreSdk"]
        publishCore --> publishCli["PublishCliPackage"]
    end
```
*Figure 2: CI/CD pipeline and release workflow integration.*

- **Syntax Verification**: The Python code is verified with `python -m py_compile` to detect syntax errors early [`.github/workflows/ci.yml:46-50`]().
- **Environment Setup**: Uses Node.js 20 and Python 3.9 to ensure consistent build and test environments across platforms [`.github/workflows/ci.yml:36-54`]().
- **Type Checking**: Runs both TypeScript checks with `pnpm typecheck` and Python static analysis via Pyright for rigorous validation [`.github/workflows/ci.yml:59-64`]().

Sources: [.github/workflows/ci.yml:1-85](), [.github/workflows/publish.yml:1-92](), [pyrightconfig.json:1-14]()

---

## Summary

- Trellis testing harnesses Vitest for robust CLI testing and carefully constructed Python test harnesses for integration and golden output verification.
- Cross-platform encoding and environment isolation are critical and explicitly tested to prevent regressions [packages/cli/test/regression.test.ts:81-125]().
- The platform registry and migration systems have targeted regression suites to avoid breakdowns in the complex initialization and update workflows [packages/cli/test/regression.test.ts:21-28]().
- The CI/CD workflows use GitHub Actions to orchestrate multi-platform builds, tests, and publishing ensuring continuous integration and stable releases [`.github/workflows/ci.yml:1-85`]().

---

## Navigating Further

- For comprehensive details on Vitest test structure, regression categories, and CLI command tests, see [TypeScript Test Suite](#7.1).
- For an in-depth exploration of the Python test harness, golden test methodology, and context injection testing, see [Python Script Tests and Golden Tests](#7.2).

Sources: [packages/cli/test/regression.test.ts:1-160](), [.github/workflows/ci.yml:1-85]()

---

# Page: TypeScript Test Suite

# TypeScript Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/scripts/common/workflow_phase.py](.trellis/scripts/common/workflow_phase.py)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/feishu-group-qr.jpg](assets/feishu-group-qr.jpg)
- [assets/trellis-demo-zh.gif](assets/trellis-demo-zh.gif)
- [assets/trellis-demo.gif](assets/trellis-demo.gif)
- [assets/wx_link11.jpg](assets/wx_link11.jpg)
- [assets/wx_link6.jpg](assets/wx_link6.jpg)
- [assets/wx_link7.jpg](assets/wx_link7.jpg)
- [packages/cli/src/migrations/manifests/0.4.0-beta.1.json](packages/cli/src/migrations/manifests/0.4.0-beta.1.json)
- [packages/cli/src/templates/shared-hooks/index.ts](packages/cli/src/templates/shared-hooks/index.ts)
- [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py](packages/cli/src/templates/trellis/scripts/common/workflow_phase.py)
- [packages/cli/src/utils/atomic-write.ts](packages/cli/src/utils/atomic-write.ts)
- [packages/cli/src/utils/file-writer.ts](packages/cli/src/utils/file-writer.ts)
- [packages/cli/src/utils/registry-config.ts](packages/cli/src/utils/registry-config.ts)
- [packages/cli/test/commands/init-joiner.integration.test.ts](packages/cli/test/commands/init-joiner.integration.test.ts)
- [packages/cli/test/commands/slugify-developer-name.test.ts](packages/cli/test/commands/slugify-developer-name.test.ts)
- [packages/cli/test/commands/update-internals.test.ts](packages/cli/test/commands/update-internals.test.ts)
- [packages/cli/test/migrations/index.test.ts](packages/cli/test/migrations/index.test.ts)
- [packages/cli/test/registry-invariants.test.ts](packages/cli/test/registry-invariants.test.ts)
- [packages/cli/test/templates/shared-hooks.test.ts](packages/cli/test/templates/shared-hooks.test.ts)
- [packages/cli/test/utils/atomic-write.test.ts](packages/cli/test/utils/atomic-write.test.ts)
- [packages/cli/test/utils/file-writer.test.ts](packages/cli/test/utils/file-writer.test.ts)

</details>



The Trellis TypeScript test suite is designed using **Vitest** and provides comprehensive coverage primarily for the CLI package located at `packages/cli/test/`. This suite verifies the correctness and robustness of core Trellis features including initialization, updates, migrations, platform configurators, shared hooks, templates, and registry consistency. The suite categorizes tests into regression tests, integration tests, invariant checks, and capability contract assertions.

---

## Test Suite Purpose and Scope

- **Ensure correctness and resilience** of the Trellis CLI features under continuous code evolution.
- Prevent recurrence of historical bugs via targeted regression suites [packages/cli/test/regression.test.ts:1-27]().
- Validate that project initialization, joiner onboarding, and update flows operate correctly in realistic temporary environments [packages/cli/test/commands/init-joiner.integration.test.ts:1-50](), [packages/cli/test/commands/update-internals.test.ts:1-20]().
- Guarantee configurator, registry, and shared hook consistency across all supported AI coding platforms [packages/cli/test/registry-invariants.test.ts:1-30](), [packages/cli/test/templates/shared-hooks.test.ts:1-35]().

Sources: [packages/cli/test/regression.test.ts:1-27](), [packages/cli/test/commands/init-joiner.integration.test.ts:1-50](), [packages/cli/test/registry-invariants.test.ts:1-30]()

---

## Test Architecture Overview

The test suite maps major CLI components and platform subsystems ("Natural Language Space" and high-level architecture) to their corresponding Vitest modules ("Code Entity Space").

### Component-to-Test Mapping

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        InitCmd["packages/cli/src/commands/init.ts"]
        UpdateCmd["packages/cli/src/commands/update.ts"]
        PlatformReg["packages/cli/src/configurators/index.ts"]
        AiToolsReg["packages/cli/src/types/ai-tools.ts"]
        SharedHooks["packages/cli/src/templates/shared-hooks/index.ts"]
    end

    subgraph "TestSpace"
        InitIntTest["packages/cli/test/commands/init-joiner.integration.test.ts"]
        UpdateIntTest["packages/cli/test/commands/update-internals.test.ts"]
        RegistryInvTest["packages/cli/test/registry-invariants.test.ts"]
        SharedHooksTest["packages/cli/test/templates/shared-hooks.test.ts"]
    end

    InitCmd -->|"Joiner Onboarding Flow"| InitIntTest
    UpdateCmd -->|"Cleanup and Skip Paths"| UpdateIntTest
    PlatformReg -->|"Registry Invariants"| RegistryInvTest
    AiToolsReg -->|"AI_TOOLS Metadata"| RegistryInvTest
    SharedHooks -->|"Capability Mapping"| SharedHooksTest
```

Sources: [packages/cli/test/commands/init-joiner.integration.test.ts:1-45](), [packages/cli/test/commands/update-internals.test.ts:1-25](), [packages/cli/test/registry-invariants.test.ts:1-40](), [packages/cli/test/templates/shared-hooks.test.ts:1-20]()

---

## Registry Invariants and Internal Consistency

Inspired by database-style invariant checks and dependency injection testing, `registry-invariants.test.ts` validates cross-module consistency across platform definitions [packages/cli/test/registry-invariants.test.ts:1-17]().

### Key Invariant Checks

- **Platform ID Parity**: Asserts that `PLATFORM_IDS.length` matches `Object.keys(AI_TOOLS).length` [packages/cli/test/registry-invariants.test.ts:24-27]().
- **Unique CLI Flags & Config Dirs**: Validates that all `cliFlag` and `configDir` properties are unique across platforms, and all `configDir` strings start with a dot (`.`) and never collide with `.trellis` [packages/cli/test/registry-invariants.test.ts:29-59]().
- **Commander Reserved Flag Safety**: Confirms no platform `cliFlag` collides with Commander.js reserved flags (`help`, `version`, `V`, `h`) [packages/cli/test/registry-invariants.test.ts:61-65]().
- **Template Context Sync**: Ensures `templateContext.cliFlag` strictly mirrors outer `AIToolConfig.cliFlag` for every platform [packages/cli/test/registry-invariants.test.ts:82-87]().
- **Hook Wiring Validation**: Inspects vendor hook configuration JSON files under templates (e.g., Claude, Qoder, CodeBuddy, Droid, Gemini, Copilot, Codex, Trae) to confirm proper event-name wiring (such as `UserPromptSubmit`, `BeforeAgent`, or `userPromptSubmitted`) and script references [packages/cli/test/registry-invariants.test.ts:95-163]().

Sources: [packages/cli/test/registry-invariants.test.ts:1-197]()

---

## Update Internals and Migration Tests

Tests in `update-internals.test.ts` cover internal helper functions exported from `update.ts`, ensuring robust directory cleanup, YAML quote handling, and migration sorting [packages/cli/test/commands/update-internals.test.ts:1-20]().

### Covered Helper Functions

- `cleanupEmptyDirs`: Verifies that empty subdirectories under managed paths are cleaned up recursively, while protecting root directories like `.claude/` and `.trellis/` from accidental deletion [packages/cli/test/commands/update-internals.test.ts:25-88](). It also guards against path traversal and symlink escapes [packages/cli/test/commands/update-internals.test.ts:94-122]().
- `loadUpdateSkipPaths`: Tests YAML quote-stripping (single, double, and unquoted paths) when loading `update.skip` rules from `.trellis/config.yaml` [packages/cli/test/commands/update-internals.test.ts:129-172]().
- `sortMigrationsForExecution`: Ensures directory renames execute prior to file renames and deletions during version upgrades [packages/cli/test/commands/update-internals.test.ts:175-188]().

Sources: [packages/cli/test/commands/update-internals.test.ts:1-188]()

---

## Shared Hooks and Template Capability Tests

The test suite in `shared-hooks.test.ts` enforces contract rules between platform-independent Python hook scripts under `packages/cli/src/templates/shared-hooks/` and vendor distribution tables [packages/cli/src/templates/shared-hooks/index.ts:1-10](), [packages/cli/test/templates/shared-hooks.test.ts:1-25]().

### Capability Contract Rules

- **No Dead Templates**: Every shared hook file under `shared-hooks/` must be distributed to at least one platform in `SHARED_HOOKS_BY_PLATFORM` [packages/cli/test/templates/shared-hooks.test.ts:38-49]().
- **StatusLine Exclusion**: Asserts that `statusline.py` is not installed by default unless explicitly opted in via initialization flags [packages/cli/test/templates/shared-hooks.test.ts:51-62]().
- **Sub-Agent Context Restrictions**: Restricts `inject-subagent-context.py` to platforms with native push-based sub-agent delivery or Codex support, preventing inappropriate inclusion on class-2 pull-based hosts [packages/cli/test/templates/shared-hooks.test.ts:64-82]().
- **Config Invocation Parity**: Dynamically checks that any platform declaring a shared hook in `SHARED_HOOKS_BY_PLATFORM` actually invokes it from its own configuration templates, and vice-versa [packages/cli/test/templates/shared-hooks.test.ts:97-157]().

Sources: [packages/cli/src/templates/shared-hooks/index.ts:1-178](), [packages/cli/test/templates/shared-hooks.test.ts:1-173]()

---

## Summary of Test Modules

| Test File | Primary Focus | Key Verifications |
|-----------|---------------|-------------------|
| `registry-invariants.test.ts` | Platform Registry & Hooks | Unique flags/dirs, tool metadata parity, hook event wiring [packages/cli/test/registry-invariants.test.ts:1-197]() |
| `update-internals.test.ts` | Update & Migration Helpers | `cleanupEmptyDirs`, YAML skip path parsing, migration sorting [packages/cli/test/commands/update-internals.test.ts:1-188]() |
| `shared-hooks.test.ts` | Shared Python Hook Scripts | Capability table consistency, dead template prevention, hook invocation checks [packages/cli/test/templates/shared-hooks.test.ts:1-173]() |
| `init-joiner.integration.test.ts` | Initialization & Onboarding | Creator bootstrap, joiner onboarding tasks, empty task fallback [packages/cli/test/commands/init-joiner.integration.test.ts:1-172]() |
| `regression.test.ts` | Bug Prevention | UTF-8 encoding fixes, path resolution, semver upgrades [packages/cli/test/regression.test.ts:1-184]() |

Sources: [packages/cli/test/registry-invariants.test.ts:1-197](), [packages/cli/test/commands/update-internals.test.ts:1-188](), [packages/cli/test/templates/shared-hooks.test.ts:1-173](), [packages/cli/test/commands/init-joiner.integration.test.ts:1-172](), [packages/cli/test/regression.test.ts:1-184]()

---

# Page: Python Script Tests and Golden Tests

# Python Script Tests and Golden Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/scripts/add_session.py](.trellis/scripts/add_session.py)
- [.trellis/scripts/common/git.py](.trellis/scripts/common/git.py)
- [.trellis/scripts/common/io.py](.trellis/scripts/common/io.py)
- [.trellis/scripts/common/packages_context.py](.trellis/scripts/common/packages_context.py)
- [.trellis/scripts/common/session_context.py](.trellis/scripts/common/session_context.py)
- [.trellis/spec/cli/backend/directory-structure.md](.trellis/spec/cli/backend/directory-structure.md)
- [.trellis/spec/cli/backend/filesystem-safety.md](.trellis/spec/cli/backend/filesystem-safety.md)
- [.trellis/spec/cli/backend/script-conventions.md](.trellis/spec/cli/backend/script-conventions.md)
- [packages/cli/src/templates/trellis/scripts/add_session.py](packages/cli/src/templates/trellis/scripts/add_session.py)
- [packages/cli/src/templates/trellis/scripts/common/git.py](packages/cli/src/templates/trellis/scripts/common/git.py)
- [packages/cli/src/templates/trellis/scripts/common/io.py](packages/cli/src/templates/trellis/scripts/common/io.py)
- [packages/cli/src/templates/trellis/scripts/common/packages_context.py](packages/cli/src/templates/trellis/scripts/common/packages_context.py)
- [packages/cli/src/templates/trellis/scripts/common/session_context.py](packages/cli/src/templates/trellis/scripts/common/session_context.py)
- [packages/cli/test/scripts/add-session.integration.test.ts](packages/cli/test/scripts/add-session.integration.test.ts)
- [packages/cli/test/scripts/task-archive.integration.test.ts](packages/cli/test/scripts/task-archive.integration.test.ts)
- [packages/cli/test/setup.ts](packages/cli/test/setup.ts)
- [packages/cli/vitest.config.ts](packages/cli/vitest.config.ts)

</details>



This page documents the testing infrastructure for the Trellis Python script suite. The testing strategy combines traditional integration tests driven from the TypeScript suite (`vitest`) with Python execution layers, conftest patterns, and "Golden Test" regression patterns for validating CLI output consistency and preventing regressions in agent-facing context generation.

Sources: 
`packages/cli/test/scripts/add-session.integration.test.ts:1-37`(), 
`.trellis/spec/cli/backend/script-conventions.md:1-25`()

---

## Test Infrastructure Overview

The test suite exercises the Python script suite located under `.trellis/scripts/` and mirrored in `packages/cli/src/templates/trellis/scripts/`. All workflow scripts target **Python 3.9+** and rely solely on the standard library to guarantee cross-platform compatibility [.trellis/spec/cli/backend/script-conventions.md:1-10]().

- **Cross-Platform Compatibility:** Scripts are built for macOS, Linux, and Windows, utilizing `pathlib.Path` for path manipulations and `sys.executable` when invoking sub-scripts [.trellis/spec/cli/backend/script-conventions.md:9-10]().
- **PEP 604 Annotations:** Union annotations (such as `str | None`) require the `from __future__ import annotations` import to remain compatible with Python 3.9 [.trellis/spec/cli/backend/script-conventions.md:9-10]().
- **Environment Sanitization:** The TypeScript test environment sanitizes host-level environment variables via `test/setup.ts`, stripping keys like `TRELLIS_CONTEXT_ID` and platform-specific project directories to avoid leakages during test executions [packages/cli/test/setup.ts:1-22]().

Sources: 
`.trellis/spec/cli/backend/script-conventions.md:1-10`(), 
`packages/cli/test/setup.ts:1-23`()

---

## Unit and Integration Tests

The integration test suite stamps real script templates into temporary Git repositories to exercise command handlers like `add_session.py` and task archiving workflows [packages/cli/test/scripts/add-session.integration.test.ts:1-83]().

### Configuration Validation and Git Safety

- **Scope-Creep Prevention:** Integration tests such as `add-session.integration.test.ts` and `task-archive.integration.test.ts` confirm that automated session commits stage exclusively the current developer's journal/index files and the active task directory, leaving other parallel task directories untouched [packages/cli/test/scripts/add-session.integration.test.ts:10-15]().
- **Atomic Writes:** Durable state changes (such as `task.json`, journals, and `index.md`) use `write_json` and `write_text_atomic` in `.trellis/scripts/common/io.py` to write to temporary files within the same directory before executing an atomic `os.replace` [packages/cli/scripts/common/io.py:107-161]() [.trellis/spec/cli/backend/filesystem-safety.md:14-47]().
- **Path Traversal Guards:** Path verification utilities in `common/task_utils.py` prevent directory traversal attacks or escaping out of `.trellis/tasks/` [.trellis/spec/cli/backend/filesystem-safety.md:66-78]().

Sources: 
`packages/cli/test/scripts/add-session.integration.test.ts:1-83`(), 
`.trellis/scripts/common/io.py:107-161`(), 
`.trellis/spec/cli/backend/filesystem-safety.md:14-78`()

---

## Golden Test Pattern

Trellis employs a Golden Test paradigm to lock down CLI outputs, ensuring that JSON and Markdown context payloads expected by AI coding agents remain completely stable across code refactors.

### Implementation Logic

Golden tests capture command outputs (`stdout`, `stderr`, and exit codes) and match them against stored reference files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ReferenceOutput"]
        B["RegressionCheck"]
        C["ContextVerification"]
    end

    subgraph "CodeEntitySpace"
        A --> F1["StdoutStderrExitCodeFiles"]
        B --> F2["VitestAndPythonGoldenComparisons"]
        C --> F3["getContextPy"]
        C --> F4["addSessionPy"]
    end

    F3 --> S1[".trellis/scripts/get_context.py"]
    F4 --> S2[".trellis/scripts/add_session.py"]
    F1 --> D1["test/scripts/golden-tests/"]
```

Sources: 
`.trellis/scripts/add_session.py:1-44`(), 
`.trellis/scripts/common/session_context.py:1-43`()

---

### Data Flow for Hook Validation

The hook data flow aggregates workspace context, active tasks, git status, and developer identity before formatting output.

```mermaid
flowchart LR
    subgraph "InputSources"
        WF["workflowMd"]
        TASK["taskJson"]
        ENV["PlatformEnvVars"]
        DEV["developerPy"]
        GIT["gitPy"]
        PKG["packagesContextPy"]
    end

    subgraph "ProcessingLayer"
        AT["activeTaskPy"]
        SC["sessionContextPy"]
        GC["gitContextPy"]
    end

    subgraph "OutputBranching"
        JSON["JsonOutput"]
        TEXT["MarkdownTextOutput"]
    end

    WF --> SC
    TASK --> AT
    ENV --> AT
    DEV --> SC
    GIT --> SC
    PKG --> SC
    AT --> SC
    SC --> GC
    GC --> TEXT
    GC --> JSON
```

- `active_task.py` resolves active tasks from `task.json` and session state pointers [.trellis/scripts/common/session_context.py:24-42]().
- `session_context.py` aggregates configuration, git status, and package metrics [.trellis/scripts/common/session_context.py:134-178]().
- `git_context.py` acts as a shim formatting the combined output into structured JSON or text views [.trellis/spec/cli/backend/script-conventions.md:36-37]().

Sources: 
`.trellis/scripts/common/session_context.py:24-178`(), 
`.trellis/spec/cli/backend/script-conventions.md:30-38`()

---

## CI and Syntax Validation

The CI pipeline enforces strict checks on all Python assets:

- **Syntax & Byte-Identity:** All Python scripts are compiled using `python3 -m py_compile`, and a Vitest integration assertion ensures that `.trellis/scripts/` remains byte-identical to `packages/cli/src/templates/trellis/scripts/` via `Buffer.equals` [.trellis/spec/cli/backend/script-conventions.md:65-78]() [packages/cli/test/scripts/add-session.integration.test.ts:23-26]().
- **Type Checking:** `pnpm lint:py` runs `basedpyright` across codebases to ensure type safety.

Sources: 
`.trellis/spec/cli/backend/script-conventions.md:65-78`(), 
`packages/cli/test/scripts/add-session.integration.test.ts:23-26`()

---

## Key Python Scripts Covered by Tests

| Script | Role in Testing | Notes |
|--------|-----------------|-------|
| `.trellis/scripts/add_session.py` | Journal record additions and auto-commits. | Validated via integration tests verifying commit scopes and idempotency [.trellis/scripts/add_session.py:1-44]() |
| `.trellis/scripts/common/io.py` | Atomic read/write operations. | Prevents truncation on failure via temp-file rotation [.trellis/scripts/common/io.py:107-160]() |
| `.trellis/scripts/common/git.py` | Git command wrapper with lock retries. | Mitigates race conditions on `.git/index.lock` [.trellis/scripts/common/git.py:29-86]() |
| `.trellis/scripts/common/session_context.py` | Aggregates developer, task, and git state. | Powers context injection payloads for AI agents [.trellis/scripts/common/session_context.py:1-43]() |

Sources: 
`.trellis/scripts/add_session.py:1-44`(), 
`.trellis/scripts/common/io.py:107-160`(), 
`.trellis/scripts/common/git.py:29-86`(), 
`.trellis/scripts/common/session_context.py:1-43`()

---

Sources:  
`.trellis/spec/cli/backend/script-conventions.md:1-153`(),  
`.trellis/scripts/add_session.py:1-191`(),  
`packages/cli/src/templates/trellis/scripts/add_session.py:1-191`(),  
`packages/cli/test/scripts/add-session.integration.test.ts:1-212`(),  
`.trellis/spec/cli/backend/directory-structure.md:1-177`(),  
`.trellis/scripts/common/io.py:1-161`(),  
`packages/cli/src/templates/trellis/scripts/common/io.py:1-161`(),  
`.trellis/scripts/common/git.py:1-183`(),  
`packages/cli/src/templates/trellis/scripts/common/session_context.py:1-100`(),  
`.trellis/scripts/common/session_context.py:1-100`(),  
`.trellis/scripts/common/git_context.py:1-106`(),  
`packages/cli/src/templates/trellis/scripts/common/packages_context.py:1-100`(),  
`packages/cli/test/setup.ts:1-23`(),  
`.trellis/spec/cli/backend/filesystem-safety.md:1-135`(),  
`packages/cli/vitest.config.ts:1-10`()

---

# Page: Monorepo Structure and Build System

# Monorepo Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/tasks/archive/2026-03/03-04-init-download-ux/prd.md](.trellis/tasks/archive/2026-03/03-04-init-download-ux/prd.md)
- [.trellis/tasks/archive/2026-03/03-04-init-download-ux/task.json](.trellis/tasks/archive/2026-03/03-04-init-download-ux/task.json)
- [.trellis/tasks/archive/2026-03/03-04-update-skip-spec/task.json](.trellis/tasks/archive/2026-03/03-04-update-skip-spec/task.json)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-docs-changelog.js](packages/cli/scripts/check-docs-changelog.js)
- [packages/cli/scripts/check-manifest-continuity.js](packages/cli/scripts/check-manifest-continuity.js)
- [packages/cli/scripts/create-manifest.js](packages/cli/scripts/create-manifest.js)
- [packages/cli/src/configurators/qoder.ts](packages/cli/src/configurators/qoder.ts)
- [packages/cli/src/migrations/manifests/0.3.7.json](packages/cli/src/migrations/manifests/0.3.7.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json](packages/cli/src/migrations/manifests/0.5.0-beta.10.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.5.json](packages/cli/src/migrations/manifests/0.5.0-beta.5.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.9.json](packages/cli/src/migrations/manifests/0.5.0-beta.9.json)
- [packages/cli/src/templates/claude/agents/trellis-research.md](packages/cli/src/templates/claude/agents/trellis-research.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-research.md](packages/cli/src/templates/codebuddy/agents/trellis-research.md)
- [packages/core/package.json](packages/core/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Trellis codebase is organized as a **pnpm monorepo** designed to support a high-velocity release cycle for the TypeScript CLI while maintaining a large suite of Python-based automation scripts. The build system bridges these two worlds, ensuring that Python templates and Markdown specifications are correctly bundled into the final NPM distribution.

### High-Level Repository Layout

The repository employs a workspace-based structure centered around two main packages:

- **`packages/cli/`**: The primary TypeScript package providing the `@mindfoldhq/trellis` CLI. It contains the command logic, templates, scripts for build and release, and supports installation as an NPM package with bin executables `trellis` and `tl` [packages/cli/package.json:2-11]().

- **`packages/core/`**: The core SDK package (`@mindfoldhq/trellis-core`) implemented primarily in TypeScript. It contains submodules for channel, memory, task management, and testing utilities utilized by the CLI and downstream services [packages/core/package.json:2-35]().

Supporting these are various build and utility scripts under `packages/cli/scripts/` such as `copy-templates.js` (synchronizes platform templates), `create-manifest.js` (migration manifest creation), `check-manifest-continuity.js` (ensures migration manifest integrity), and `check-docs-changelog.js` (validates release changelog readiness) [packages/cli/package.json:18,32,38]().

At the repository root, the `package.json` orchestrates workspace-wide tasks using pnpm filters such as `build`, `test`, `lint`, and multi-package release commands [package.json:3-13]().

---

### System Architecture Diagram

This diagram visualizes the main code entities and how they flow through the build and release system into the final CLI deliverable:

```mermaid
---
title: "Build and Distribution Pipeline Flow"
---
graph TD
    subgraph "SourceSpace [packages/cli/src/]"
        TS["TypeScript Source (*.ts)"]
        PY["Python Templates (*.py)"]
        MD["Spec Templates (*.md)"]
        MAN_SRC["Migration Manifest JSON"]
    end

    subgraph "BuildPipeline"
        TSC["tsc (TypeScript Compiler)"]
        CT["copy-templates.js (Template Sync)"]
        CM["create-manifest.js (Manifest Creation)"]
    end

    subgraph "DistributionSpace [packages/cli/dist/]"
        JS["Compiled JavaScript"]
        BPY["Bundled Python Scripts"]
        BMD["Bundled Markdown Specs"]
        MAN_DIST["Migration Manifests JSON"]
    end

    TS --> TSC --> JS
    PY --> CT --> BPY
    MD --> CT --> BMD
    MAN_SRC --> CM --> MAN_DIST

    JS & BPY & BMD & MAN_DIST --> BIN

    BIN["bin/trellis.js (Entrypoint CLI)"]
```

Sources: [packages/cli/package.json:16-18](), [packages/cli/package.json:38](), [packages/cli/package.json:8-11](), [packages/cli/scripts/create-manifest.js:45-46]()

---

### Build Pipeline and Scripts

The build lifecycle centers around pnpm scripts defined in `packages/cli/package.json`. The main build command orchestrates cleaning the `dist/` directory, compiling TypeScript files using `tsc`, and synchronizing templates via `copy-templates.js` [packages/cli/package.json:16-18]().

Additionally, `create-manifest.js` generates migration manifests that document versioned schema changes, enabling safe upgrade paths for users. This script supports interactive CLI prompts or JSON input and ensures manifests are not overwritten for versions already published on NPM [packages/cli/scripts/create-manifest.js:1-186]().

For granular details on the build commands, scripts, and template handling, see [Build Pipeline and Scripts](#8.1).

Sources: [packages/cli/package.json:16-18](), [packages/cli/scripts/create-manifest.js:1-186]()

---

### Migration Manifest and Release Pipeline

Migration manifests are stored as versioned JSON files in `src/migrations/manifests/`. They describe breaking changes, recommended migrations, and controlled file rename/deletion steps. The `create-manifest.js` script is the entrypoint for authoring these manifests and enforces guards against overwriting manifests for any version already published on NPM [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:1-9](), [packages/cli/scripts/create-manifest.js:71-92]().

To protect release integrity, the release pipeline includes:

- **Manifest Continuity Check**: Before publishing, `check-manifest-continuity.js` confirms that all published versions have corresponding local migration manifests, preventing silent upgrade failures for end-users [packages/cli/scripts/check-manifest-continuity.js:1-136]().

- **Docs Changelog Validation**: The `check-docs-changelog.js` script ensures the documentation site contains the appropriate changelog files for the target release version before allowing beta, RC, or stable promotions [packages/cli/scripts/check-docs-changelog.js:1-93]().

The release workflow is codified in npm scripts in `packages/cli/package.json`, supporting patch, minor, major, beta, rc, and promote flows [packages/cli/package.json:32-37](). The root `package.json` provides convenience pnpm commands which filter into the CLI package release commands [package.json:14-19]().

---

**Release Workflow Mapping: Natural Language to Code**

```mermaid
---
title: "Release Workflow and Guard Entities"
---
graph LR
    subgraph "CodeEntities"
        PKG_CLI["packages/cli/package.json"]
        MANIFESTS["src/migrations/manifests/*.json"]
        SCRIPT_CREATE["scripts/create-manifest.js"]
        SCRIPT_CHECK_DOCS["scripts/check-docs-changelog.js"]
        SCRIPT_CHECK_MANIFEST["scripts/check-manifest-continuity.js"]
    end

    subgraph "ReleaseGuards"
        GUARD_PUB["guardAgainstPublishedManifest()"]
        GUARD_NPM["versionOnNpm()"]
        PRE_FLIGHT["release-preflight.js"]
    end

    subgraph "ReleaseActions"
        RELEASE_BETA["pnpm release:beta"]
        RELEASE_RC["pnpm release:rc"]
        RELEASE_PROMOTE["pnpm release:promote"]
        RELEASE_PATCH["pnpm release"]
    end

    RELEASE_BETA & RELEASE_RC & RELEASE_PROMOTE --> SCRIPT_CREATE
    SCRIPT_CREATE --> GUARD_PUB
    GUARD_PUB --> GUARD_NPM
    GUARD_NPM --> PKG_CLI
    PRE_FLIGHT --> GUARD_NPM

    MANIFESTS -.-> PKG_CLI
    PKG_CLI -.-> GIT_TAG["Git Tag vX.Y.Z"]

    RELEASE_BETA --> SCRIPT_CHECK_DOCS
    RELEASE_RC --> SCRIPT_CHECK_DOCS
    RELEASE_PROMOTE --> SCRIPT_CHECK_DOCS
    RELEASE_BETA --> SCRIPT_CHECK_MANIFEST
    RELEASE_RC --> SCRIPT_CHECK_MANIFEST
    RELEASE_PROMOTE --> SCRIPT_CHECK_MANIFEST
```

Sources: [packages/cli/package.json:32-37](), [packages/cli/scripts/create-manifest.js:54-92](), [package.json:20-21](), [packages/cli/scripts/check-docs-changelog.js:1-93](), [packages/cli/scripts/check-manifest-continuity.js:1-136]()

For complete details, see [Release and Versioning](#8.2).

---

### CI/CD Configuration

Continuous Integration for Trellis is implemented using GitHub Actions. The CI system orchestrates:

- **Validation**: Runs on every pull request, invoking workspace-wide linting (`pnpm lint`), TypeScript type checking (`pnpm typecheck`), and test suites (`vitest`) [package.json:4-13](). Python linting is also executed using `basedpyright`, ensuring consistent style and syntax for Python components [packages/cli/package.json:29]().

- **Build Verification**: Confirms `pnpm build` produces expected output for both `@mindfoldhq/trellis-core` and the CLI before running tests, ensuring code correctness in all workspace packages [package.json:6-13](), [packages/cli/package.json:16-18]().

- **Pre-commit Hooks**: Managed by `husky` and `lint-staged` ensure code quality and that submodules remain synchronized pre-commit [package.json:23-26]().

The Node.js version requirement (`>=18.17.0`) is enforced via `engines` in package manifests for consistent runtime environments [packages/core/package.json:71-73](), [packages/cli/package.json:77-79]().

Sources: [package.json:1-13](), [packages/cli/package.json:15-38](), [packages/cli/package.json:29](), [package.json:23-26]()

---

### Monorepo Package Dependencies Relation

```mermaid
---
title: "Monorepo Workspace Dependencies"
---
graph TD
    CLI["@mindfoldhq/trellis packages/cli"]
    CORE["@mindfoldhq/trellis-core packages/core"]

    CLI -->|workspace| CORE
```

Sources: [packages/cli/package.json:55-56](), [package.json:3-13]()

---

This page provides a high-level overview of the monorepo layout, build tools, manifest system, release workflow, and CI configuration. For deep dives into the build scripts and release procedures, refer to these child pages:

- [Build Pipeline and Scripts](#8.1)  
- [Release and Versioning](#8.2)

---

# Summary

- The Trellis monorepo uses pnpm workspaces with main packages in `packages/core` and `packages/cli`.
- The CLI package bundles TypeScript source, Python templates, and Markdown specs through a multi-step build pipeline into a distributable NPM package with CLI executables.
- Migration manifests safeguard upgrade paths and are tightly integrated into the release scripts, with continuity checks guarding published releases.
- The release procedure includes pre-flight checks ensuring changelog docs presence and manifest integrity.
- CI uses GitHub Actions to rigorously validate code quality, test passing, and reproducible builds across the monorepo.

Sources:  
[packages/cli/package.json](), [packages/core/package.json](), [package.json](), [packages/cli/scripts/create-manifest.js](), [packages/cli/scripts/check-manifest-continuity.js](), [packages/cli/scripts/check-docs-changelog.js]()

---

# Page: Build Pipeline and Scripts

# Build Pipeline and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/config.toml](.codex/config.toml)
- [AGENTS.md](AGENTS.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-docs-changelog.js](packages/cli/scripts/check-docs-changelog.js)
- [packages/cli/scripts/check-manifest-continuity.js](packages/cli/scripts/check-manifest-continuity.js)
- [packages/cli/scripts/copy-templates.js](packages/cli/scripts/copy-templates.js)
- [packages/cli/scripts/create-manifest.js](packages/cli/scripts/create-manifest.js)
- [packages/cli/src/configurators/qoder.ts](packages/cli/src/configurators/qoder.ts)
- [packages/cli/src/migrations/manifests/0.3.7.json](packages/cli/src/migrations/manifests/0.3.7.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json](packages/cli/src/migrations/manifests/0.5.0-beta.10.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.5.json](packages/cli/src/migrations/manifests/0.5.0-beta.5.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.9.json](packages/cli/src/migrations/manifests/0.5.0-beta.9.json)
- [packages/cli/src/migrations/manifests/0.5.0-rc.5.json](packages/cli/src/migrations/manifests/0.5.0-rc.5.json)
- [packages/cli/src/migrations/manifests/0.5.19.json](packages/cli/src/migrations/manifests/0.5.19.json)
- [packages/cli/src/migrations/manifests/0.6.0-beta.20.json](packages/cli/src/migrations/manifests/0.6.0-beta.20.json)
- [packages/cli/src/migrations/manifests/0.6.0-beta.21.json](packages/cli/src/migrations/manifests/0.6.0-beta.21.json)
- [packages/cli/src/templates/claude/agents/trellis-research.md](packages/cli/src/templates/claude/agents/trellis-research.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-research.md](packages/cli/src/templates/codebuddy/agents/trellis-research.md)
- [packages/cli/src/templates/codex/config.toml](packages/cli/src/templates/codex/config.toml)
- [packages/cli/src/templates/codex/index.ts](packages/cli/src/templates/codex/index.ts)
- [packages/cli/src/templates/markdown/agents.md](packages/cli/src/templates/markdown/agents.md)
- [packages/cli/test/templates/codex.test.ts](packages/cli/test/templates/codex.test.ts)
- [packages/core/package.json](packages/core/package.json)

</details>



This page details the build infrastructure for the Trellis CLI (`@mindfoldhq/trellis`). The pipeline transforms TypeScript source code into a distributable package, bundles essential Python scripts and Markdown templates, validates manifest continuity and docs changelogs, and manages versioned migration manifests used for system updates.

---

## Pipeline Overview

The Trellis build process is managed via `pnpm` in a monorepo structure, primarily building two packages:

- `@mindfoldhq/trellis-core`: The core SDK package [packages/core/package.json:2]().
- `@mindfoldhq/trellis`: The CLI package providing user-facing commands, template assets, and migration tools [packages/cli/package.json:2]().

The overall pipeline includes TypeScript compilation to JavaScript, copying and bundling of platform templates, manifest creation, and pre-flight release checks.

### Build Pipeline Data Flow

```mermaid
graph TD
    subgraph "Source_Space_[packages/cli/src]"
        TS[""TypeScript source (index.ts, cli/*.ts)""]
        PY_SRC[""Python template files (templates/**/*.py)""]
        MD_SRC[""Markdown templates (templates/**/*.md)""]
        TPL_JSON[""JSON template files (templates/**/*.json)""]
        TPL_TOML[""TOML template files (templates/**/*.toml)""]
        PKG[""package.json (version info)""]
    end

    subgraph "Build_Processes_[scripts/]"
        TSC[""TypeScript compiler tsc [packages/cli/package.json:16]""]
        CT[""copy-templates.js [packages/cli/scripts/copy-templates.js:1]""]
        CM[""create-manifest.js [packages/cli/scripts/create-manifest.js:1]""]
        CMC[""check-manifest-continuity.js""]
        CDC[""check-docs-changelog.js [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:6]""]
    end

    subgraph "Distribution_Space_[packages/cli/dist]"
        JS[""JavaScript output (index.js, cli/*.js)""]
        DTS[""Type definitions (index.d.ts)""]
        TPL_DIST[""Copied templates (templates/)""]
        SCR_DIST[""Python hook scripts (templates/trellis/hooks/)""]
        MAN[""Migration manifests (migrations/manifests/*.json)""]
    end

    TS -- "compiles" --> TSC
    TSC -- "outputs" --> JS
    TSC -- "outputs" --> DTS

    PY_SRC -- "copied by" --> CT
    MD_SRC -- "copied by" --> CT
    TPL_JSON -- "copied by" --> CT
    TPL_TOML -- "copied by" --> CT
    CT -- "outputs" --> TPL_DIST
    CT -- "includes hooks" --> SCR_DIST

    PKG -- "version read by" --> CM
    CM -- "writes" --> MAN
    CMC -- "validates" --> MAN
    CDC -- "pre-flights" --> MAN
```

Sources: [packages/cli/package.json:6-18](), [packages/cli/scripts/copy-templates.js:1-75](), [packages/cli/scripts/create-manifest.js:1-10](), [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:6]()

---

## TypeScript Compilation

The core CLI logic is authored in TypeScript under `packages/cli/src/`. The build system uses the TypeScript compiler (`tsc`) to produce JavaScript and type declarations for distribution.

- **Compiler**: TypeScript version `^5.7.2` runs to compile source code [packages/cli/package.json:73]().
- **Output**: Compiled JS and type definition files emitted into `dist/` [packages/cli/package.json:6-7,81]().
- **Entry Point**: `dist/index.js` serves as the CLI's main entrypoint referenced from `package.json` [packages/cli/package.json:6]().
- **Type Checking**: Run separately with `tsc --noEmit` as a CI/lint step [packages/cli/package.json:28]().
- **Linting**: ESLint validates TS/JS code; Python linting handled by `basedpyright` [packages/cli/package.json:24-30]().

Relevant npm scripts include:

| Script      | Command                | Description                         |
|-------------|------------------------|-----------------------------------|
| `build`     | `pnpm run clean && tsc && pnpm run copy-templates` | Clean, compile TypeScript, and copy templates [packages/cli/package.json:16] |
| `typecheck` | `tsc --noEmit`         | Type check only [packages/cli/package.json:28] |
| `lint`      | `eslint src/ test/`    | Run TypeScript linting [packages/cli/package.json:24] |

Sources: [packages/cli/package.json:6-30,55,73]()

---

## Template Bundling (`copy-templates.js`)

Trellis uses a template-driven approach to manage reusable platform-specific scripts, configuration files, and guides. These templates are stored under `src/templates/` and copied to the distribution directory for runtime consumption.

### Responsibilities of `copy-templates.js`

- Recursively copies all non-TypeScript template files (Python scripts, Markdown files, JSON, TOML) from `src/templates/` to `dist/templates/` and migration manifests from `src/migrations/manifests/` to `dist/migrations/manifests/` [packages/cli/scripts/copy-templates.js:47-73]().
- Excludes transient or build-time artifacts such as `__pycache__` directories, `.pyc`, `.pyo`, and `.ts` files to keep the distribution clean [packages/cli/scripts/copy-templates.js:28-36]().
- Supports multiple platform namespaces under `src/templates/` (`trellis/`, `claude/`, `codex/`, `cursor/`, `iflow/`, `opencode/`, `kilo/`, `kiro/`, `gemini/`, `antigravity/`, `markdown/`) [packages/cli/scripts/copy-templates.js:9-19]().

### Data Flow and Key Functions

- The main recursive function `copyDir(src, dest)` walks through directories creating destination folders and copying eligible files [packages/cli/scripts/copy-templates.js:47-65]().
- Filtering logic uses `shouldSkipTemplateEntry(entry)` for excluding known unwanted files or directories (`__pycache__`, `.DS_Store`, `.pyc`, `.pyo`, `.ts`) [packages/cli/scripts/copy-templates.js:31-36]().

Sources: [packages/cli/scripts/copy-templates.js:1-75]()

---

## Manifest Creation and Validation (`create-manifest.js`, `check-manifest-continuity.js`, `check-docs-changelog.js`)

The migration manifest system enables tracking and applying system upgrades safely. Manifests describe version milestones, breaking flags, notes, and associated migration steps. Each manifest is a JSON file stored under `src/migrations/manifests/`.

### Manifest Scripts and Responsibilities

- **`create-manifest.js`**: Supports interactive prompt mode, CLI flags, and JSON input via STDIN to generate version manifests [packages/cli/scripts/create-manifest.js:5-19](). It validates that breaking releases with migration recommendations include a `migrationGuide`, and guards against overwriting manifests for versions already published to npm by querying `npm view` [packages/cli/scripts/create-manifest.js:54-92]().
- **`check-manifest-continuity.js`**: Verifies unbroken version chains across migration manifests before release.
- **`check-docs-changelog.js`**: Acts as a pre-flight release check (`release:beta`, `release:rc`, `release:promote`) to catch missing docs-site changelog pages before tagging [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:6]().

### Manifest Generation Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer / AI Author"
    participant Script as "create-manifest.js"
    participant NPM as "npm registry"
    participant FS as "File System"

    Dev->>Script: "Provide manifest data (flags/JSON/interactive)"
    Script->>NPM: "Check if version already published (npm view)"
    NPM-->>Script: "Not published (or fail open on error)"
    Script->>Script: "Validate manifest fields (breaking, migrationGuide)"
    Script->>FS: "Write JSON manifest file to dist/migrations/manifests/"
    FS-->>Script: "Confirm write success"
    Script->>Dev: "Output manifest creation success"
```

Sources: [packages/cli/scripts/create-manifest.js:54-92, 150-198](), [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:6]()

---

## CLI Entrypoint (`bin/trellis.js`)

The CLI is exposed via the `trellis` and `tl` command binaries declared in `package.json` [packages/cli/package.json:8-11]().

- The `bin/trellis.js` shim script executes when the binary is invoked [packages/cli/package.json:9]().
- It runs in an ESM Node.js environment (`Node >=18.17.0`) [packages/cli/package.json:5, 78]().
- The script delegates execution to the compiled bundle located at `dist/cli/index.js` or `dist/index.js` [packages/cli/package.json:6, 20]().

Sources: [packages/cli/package.json:5-11, 20, 78]()

---

## Build and Release Scripts Overview

The monorepo's CLI `package.json` defines an extensive set of npm scripts to coordinate building, testing, templating, and releasing [packages/cli/package.json:15-39]().

| Script             | Command                                       | Purpose                                                   |
|--------------------|-----------------------------------------------|-----------------------------------------------------------|
| `build`            | `pnpm run clean && tsc && pnpm run copy-templates` | Cleans, compiles TypeScript, and copies templates [packages/cli/package.json:16] |
| `clean`            | `node -e "require('node:fs').rmSync('dist', ...)"` | Removes `dist/` directory [packages/cli/package.json:17] |
| `copy-templates`   | `node scripts/copy-templates.js`              | Copies template files and manifests to `dist/` [packages/cli/package.json:18, scripts/copy-templates.js:68] |
| `manifest`         | `node scripts/create-manifest.js`             | Creates migration manifests [packages/cli/package.json:38] |
| `release` / `release:beta` / `release:rc` | `node scripts/release.js ...` | Executes release and versioning workflows [packages/cli/package.json:32-37] |
| `typecheck`        | `tsc --noEmit`                                | Type validation without emitting files [packages/cli/package.json:28] |
| `test`             | `vitest run`                                  | Runs test suite [packages/cli/package.json:21] |

Sources: [packages/cli/package.json:15-39](), [packages/cli/scripts/copy-templates.js:68-73]()

---

# Entity Mapping: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Pipeline["Build Pipeline & Compilation"]
        Templating["Template Bundling"]
        ManifestSystem["Migration & Release Checks"]
        EntryPoint["CLI Binary Entrypoint"]
    end

    subgraph "Code_Entity_Space"
        TSC["tsc [packages/cli/package.json:16]"]
        CopyTpl["copyDir() [packages/cli/scripts/copy-templates.js:47]"]
        CreateMan["create-manifest.js [packages/cli/scripts/create-manifest.js:163]"]
        CheckDocs["check-docs-changelog.js [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:6]"]
        BinScript["bin/trellis.js [packages/cli/package.json:9]"]
    end

    Pipeline --> TSC
    Templating --> CopyTpl
    ManifestSystem --> CreateMan
    ManifestSystem --> CheckDocs
    EntryPoint --> BinScript
```

Sources: [packages/cli/package.json:9,16](), [packages/cli/scripts/copy-templates.js:47](), [packages/cli/scripts/create-manifest.js:163](), [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:6]()

---

# Build Pipeline to Platform Template Mapping

```mermaid
graph TD
    Build["Build Process [packages/cli/package.json:16]"]

    subgraph Templates
        TrellisTpl["src/templates/trellis/"]
        ClaudeTpl["src/templates/claude/"]
        CodexTpl["src/templates/codex/"]
        CursorTpl["src/templates/cursor/"]
        IflowTpl["src/templates/iflow/"]
        OpencodeTpl["src/templates/opencode/"]
        KiloTpl["src/templates/kilo/"]
        KiroTpl["src/templates/kiro/"]
        GeminiTpl["src/templates/gemini/"]
        AntigravityTpl["src/templates/antigravity/"]
        MarkdownTpl["src/templates/markdown/"]
    end

    CopyScript["copy-templates.js [packages/cli/scripts/copy-templates.js:1]"]
    DistDir["dist/templates/ [packages/cli/scripts/copy-templates.js:68]"]

    Build --> CopyScript
    CopyScript --> TrellisTpl
    CopyScript --> ClaudeTpl
    CopyScript --> CodexTpl
    CopyScript --> CursorTpl
    CopyScript --> IflowTpl
    CopyScript --> OpencodeTpl
    CopyScript --> KiloTpl
    CopyScript --> KiroTpl
    CopyScript --> GeminiTpl
    CopyScript --> AntigravityTpl
    CopyScript --> MarkdownTpl

    CopyScript --> DistDir

    note right of DistDir
        "Contains bundled platform templates\n(Python scripts, TOML configs, Markdown docs)"
    end
```

Sources: [packages/cli/package.json:16](), [packages/cli/scripts/copy-templates.js:1-68]()

---

# Sources

- [packages/cli/package.json:1-90]()
- [packages/core/package.json:1-78]()
- [packages/cli/scripts/copy-templates.js:1-75]()
- [packages/cli/scripts/create-manifest.js:1-200]()
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json:1-9]()
- [packages/cli/test/templates/codex.test.ts:25-33]()

---

# Page: Release and Versioning

# Release and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/commands/trellis/create-manifest.md](.claude/commands/trellis/create-manifest.md)
- [.claude/hooks/inject-workflow-state.py](.claude/hooks/inject-workflow-state.py)
- [.claude/hooks/session-start.py](.claude/hooks/session-start.py)
- [.codex/hooks/inject-workflow-state.py](.codex/hooks/inject-workflow-state.py)
- [.codex/hooks/session-start.py](.codex/hooks/session-start.py)
- [.codex/skills/create-manifest/SKILL.md](.codex/skills/create-manifest/SKILL.md)
- [.cursor/commands/trellis-create-manifest.md](.cursor/commands/trellis-create-manifest.md)
- [.cursor/hooks/session-start.py](.cursor/hooks/session-start.py)
- [.trellis/.template-hashes.json](.trellis/.template-hashes.json)
- [.trellis/.version](.trellis/.version)
- [.trellis/spec/cli/backend/configurator-shared.md](.trellis/spec/cli/backend/configurator-shared.md)
- [.trellis/spec/cli/backend/release-process.md](.trellis/spec/cli/backend/release-process.md)
- [.trellis/spec/docs-site/docs/ascii-art-alignment.md](.trellis/spec/docs-site/docs/ascii-art-alignment.md)
- [.trellis/spec/docs-site/docs/config-guidelines.md](.trellis/spec/docs-site/docs/config-guidelines.md)
- [.trellis/spec/docs-site/docs/directory-structure.md](.trellis/spec/docs-site/docs/directory-structure.md)
- [.trellis/spec/docs-site/docs/index.md](.trellis/spec/docs-site/docs/index.md)
- [.trellis/spec/docs-site/docs/plugin-guidelines.md](.trellis/spec/docs-site/docs/plugin-guidelines.md)
- [.trellis/spec/docs-site/docs/release-lifecycle.md](.trellis/spec/docs-site/docs/release-lifecycle.md)
- [.trellis/spec/docs-site/docs/style-guide.md](.trellis/spec/docs-site/docs/style-guide.md)
- [packages/cli/scripts/release.js](packages/cli/scripts/release.js)
- [packages/cli/src/migrations/manifests/0.6.11.json](packages/cli/src/migrations/manifests/0.6.11.json)
- [packages/cli/src/migrations/manifests/0.6.13.json](packages/cli/src/migrations/manifests/0.6.13.json)
- [packages/cli/src/migrations/manifests/0.7.0-beta.0.json](packages/cli/src/migrations/manifests/0.7.0-beta.0.json)
- [packages/cli/src/migrations/manifests/0.7.0-beta.1.json](packages/cli/src/migrations/manifests/0.7.0-beta.1.json)
- [packages/cli/src/templates/codex/hooks/session-start.py](packages/cli/src/templates/codex/hooks/session-start.py)
- [packages/cli/src/templates/copilot/hooks/session-start.py](packages/cli/src/templates/copilot/hooks/session-start.py)
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py](packages/cli/src/templates/shared-hooks/inject-workflow-state.py)
- [packages/cli/src/templates/shared-hooks/session-start.py](packages/cli/src/templates/shared-hooks/session-start.py)

</details>



This page documents the release workflow and versioning mechanisms for the Trellis CLI. It covers the transition from development to production, the automated scripts for managing release channels (`beta`, `rc`, `promote`), the tracking of template integrity via hashes (`.trellis/.template-hashes.json`), local version recording (`.trellis/.version`), npm publishing invariants, and the runtime update checks performed by the CLI.

## Versioning Strategy and Invariants

Trellis follows Semantic Versioning (SemVer). The monorepo uses `pnpm` workspace features to manage versions consistently across packages, targeting two primary npm packages:

- `@mindfoldhq/trellis` (CLI)
- `@mindfoldhq/trellis-core` (SDK)

These packages always share the same version string to ensure strict runtime and static compatibility.

### Release Invariants

The release system enforces strict invariants for version consistency across the monorepo:

- **Shared Version**: The CLI and core SDK packages must have identical version fields at all times.
- **Exact Version Locking**: The CLI package depends on `@mindfoldhq/trellis-core` using an exact protocol that resolves to the exact published version, avoiding floating ranges.
- **Git Tagging**: Every release is tagged in git with a `v<version>` tag matching the package versions.
- **Consistent npm Dist-Tags**: Prereleases use `beta`, release candidates use `rc`, and full general availability releases use `latest` as the npm distribution tags.

```mermaid
graph TD
    subgraph "Monorepo Packages"
        CLI["packages/cli/package.json"]
        Core["packages/core/package.json"]
    end

    subgraph "Versioning Engine"
        ReleaseScript["packages/cli/scripts/release.js"]
    end

    subgraph "Distribution Artifacts"
        GitTag["git tag vX.Y.Z"]
        NpmDist["npm dist-tag (latest / beta / rc)"]
    end

    CLI -->|Shared Version| ReleaseScript
    Core -->|Shared Version| ReleaseScript
    ReleaseScript -->|Creates| GitTag
    ReleaseScript -->|Publishes| NpmDist
```

Sources:
- [packages/cli/src/migrations/manifests/0.6.13.json:1-9]()
- [packages/cli/scripts/release.js:1-50]()
- [.github/workflows/ci.yml:1-12]()

---

## Release Channels and Scripts

The CLI package defines several npm scripts to trigger different types of releases. These scripts delegate to the central release orchestrator script (`packages/cli/scripts/release.js`), which handles version bumping, tag verification, and npm publishing parameters.

| Script | Purpose | Implementation Detail |
|---|---|---|
| `release` | Standard patch release (e.g. `0.6.14` → `0.6.15`) | `node scripts/release.js patch` |
| `release:minor` | Minor feature release (e.g. `0.6.14` → `0.7.0`) | `node scripts/release.js minor` |
| `release:major` | Major breaking change release (e.g. `0.6.14` → `1.0.0`) | `node scripts/release.js major` |
| `release:beta` | Publish a prerelease beta version | `node scripts/release.js beta` |
| `release:rc` | Publish a release candidate | `node scripts/release.js rc` |
| `release:promote` | Promote a prerelease to stable | `node scripts/release.js promote` |

Each release script validates git workspace cleanliness, runs package compilation and test suites, updates version strings across workspace configuration files, creates the corresponding git tag, and pushes to the registry with the correct dist-tag.

Sources:
- [packages/cli/scripts/release.js:1-124]()
- [.claude/commands/trellis/create-manifest.md:1-35]()

---

## Release Workflow Implementation

The release process involves local verification, CI-driven building, migration manifest validation, and publishing.

### Build and Publish Pipeline

1. **Testing**: Run the TypeScript test suite via Vitest (`vitest run`) to verify code correctness.
2. **Compilation**: Compile TypeScript sources to JavaScript in `./dist` by running `tsc`.
3. **Template Bundling**: Execute `node scripts/copy-templates.js` to bundle platform-specific Python hooks and Markdown templates into the `dist/` directory for CLI packaging.
4. **Manifest Generation**: Generate JSON migration manifests describing changes for updates using `node scripts/create-manifest.js`.
5. **Preflight Verification**: Run automated checks to verify inter-package version locking and manifest continuity.

```mermaid
graph TD
    subgraph "Local Preparation Space"
        Test["pnpm test"]
        Build["pnpm build"]
        CopyTpl["node scripts/copy-templates.js"]
        GenManifest["node scripts/create-manifest.js"]
    end

    subgraph "Execution Space"
        ReleaseJs["packages/cli/scripts/release.js"]
        GitTag["git tag vX.Y.Z"]
    end

    subgraph "CI Registry Space"
        GHWorkflow["GitHub Actions CI"]
        NpmPub["npm publish (@mindfoldhq/trellis & trellis-core)"]
    end

    Test --> Build
    Build --> CopyTpl
    CopyTpl --> GenManifest
    GenManifest --> ReleaseJs
    ReleaseJs --> GitTag
    GitTag --> GHWorkflow
    GHWorkflow --> NpmPub
```

Sources:
- [packages/cli/scripts/release.js:50-100]()
- [.github/workflows/ci.yml:40-85]()
- [.claude/commands/trellis/create-manifest.md:20-40]()

---

## Migration Manifests

Each release version includes a migration manifest stored under `packages/cli/src/migrations/manifests/`. These JSON files inform `trellis update` about necessary file migrations, breaking changes, and changelog notes to display during workspace upgrades.

### Manifest Structure

An example manifest contains fields governing the update behavior:

| Field | Description | Implementation Rule |
|---|---|---|
| `version` | Target release version | Must match `package.json` version |
| `breaking` | Whether release contains breaking changes | Triggers upgrade safety checks and warnings |
| `recommendMigrate` | Whether running migrations is recommended | Required if `breaking=true` |
| `changelog` | Markdown string listing changes | Shown to operator during `trellis update` |
| `migrations` | Array of migration actions | Actions like `rename`, `delete`, `safe-file-delete` |

For breaking changes that require migrations, manifests must include a human-readable `migrationGuide` and optional AI instructions explaining how to migrate.

Sources:
- [packages/cli/src/migrations/manifests/0.6.13.json:1-9]()
- [.claude/commands/trellis/create-manifest.md:88-115]()

---

## Template Hash Tracking and Local Versioning

Trellis tracks the integrity of platform-specific templates (skills, hooks, agents) installed in the workspace to prevent overwriting user customizations during updates.

### Hash Tracking Files

- `.trellis/.version` records the exact Trellis version currently installed in the project [.trellis/.version:1-1]().
- `.trellis/.template-hashes.json` records the SHA-256 hashes of every file included in the installed templates [.trellis/.template-hashes.json:1-45]().
- During `trellis update`, the CLI computes the SHA-256 hash of files on disk and compares them against saved hashes in `.template-hashes.json`.
- If the hash differs, indicating user modification, the CLI refrains from silently overwriting the file, instead preserving user edits or generating conflict markers.

```mermaid
graph LR
    subgraph "Project State"
        VersionFile[".trellis/.version"]
        HashFile[".trellis/.template-hashes.json"]
        TemplateFile["Installed Platform Template File"]
    end

    subgraph "Update Engine"
        ReadVer["Read Version"]
        ComputeSHA["Compute SHA-256 Hash"]
        CompareHash["Compare with .template-hashes.json"]
    end

    VersionFile --> ReadVer
    TemplateFile --> ComputeSHA
    HashFile --> CompareHash
    ComputeSHA --> CompareHash

    CompareHash -- "Matches Saved Hash" --> Overwrite["Safe to Overwrite with New Template"]
    CompareHash -- "Differs (User Modified)" --> Skip["Skip Overwrite / Create .new File"]
```

Sources:
- [.trellis/.version:1-1]()
- [.trellis/.template-hashes.json:1-45]()
- [packages/cli/src/templates/shared-hooks/session-start.py:129-150]()

---

## Runtime Versioning and Update Checks

Trellis CLI performs runtime version checks and provides update hints inside AI platform hooks to ensure users and agents remain aware of current maintenance needs.

- **Update Hints**: The `session-start.py` hook script runs at the start of AI chat sessions and can inject a "first-reply notice" carrying a Trellis update reminder if an update is available [packages/cli/src/templates/shared-hooks/session-start.py:85-102]().
- **First-Reply Notice Builder**: The core helper `_build_first_reply_notice` appends a maintenance hint string (`TRELLIS_UPDATE_HINT`) to the predefined `FIRST_REPLY_NOTICE`, guaranteeing the user gets alerted in the AI assistant's first visible reply [packages/cli/src/templates/shared-hooks/session-start.py:85-102]().
- **Platform Detection**: Hooks determine which platform is running by inspecting environment variables or the script path (`_detect_platform`), supporting wide platform compatibility across Claude Code, Codex, Cursor, Gemini, Copilot, and other hosts [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:101-149]().

Sources:
- [packages/cli/src/templates/shared-hooks/session-start.py:70-102]()
- [packages/cli/src/templates/shared-hooks/inject-workflow-state.py:1-175]()
- [.claude/hooks/inject-workflow-state.py:1-175]()
- [.codex/hooks/inject-workflow-state.py:1-175]()

---

# Page: Core SDK (@mindfoldhq/trellis-core)

# Core SDK (@mindfoldhq/trellis-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-mem.md](.trellis/spec/cli/backend/commands-mem.md)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/scripts/check-docs-changelog.js](packages/cli/scripts/check-docs-changelog.js)
- [packages/cli/scripts/check-manifest-continuity.js](packages/cli/scripts/check-manifest-continuity.js)
- [packages/cli/scripts/create-manifest.js](packages/cli/scripts/create-manifest.js)
- [packages/cli/src/commands/mem.ts](packages/cli/src/commands/mem.ts)
- [packages/cli/src/configurators/qoder.ts](packages/cli/src/configurators/qoder.ts)
- [packages/cli/src/migrations/manifests/0.3.7.json](packages/cli/src/migrations/manifests/0.3.7.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.10.json](packages/cli/src/migrations/manifests/0.5.0-beta.10.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.5.json](packages/cli/src/migrations/manifests/0.5.0-beta.5.json)
- [packages/cli/src/migrations/manifests/0.5.0-beta.9.json](packages/cli/src/migrations/manifests/0.5.0-beta.9.json)
- [packages/cli/src/templates/claude/agents/trellis-research.md](packages/cli/src/templates/claude/agents/trellis-research.md)
- [packages/cli/src/templates/codebuddy/agents/trellis-research.md](packages/cli/src/templates/codebuddy/agents/trellis-research.md)
- [packages/cli/src/templates/common/bundled-skills/trellis-session-insight/SKILL.md](packages/cli/src/templates/common/bundled-skills/trellis-session-insight/SKILL.md)
- [packages/cli/test/commands/mem-helpers.test.ts](packages/cli/test/commands/mem-helpers.test.ts)
- [packages/cli/test/commands/mem-integration.test.ts](packages/cli/test/commands/mem-integration.test.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/mem/adapters/opencode.ts](packages/core/src/mem/adapters/opencode.ts)
- [packages/core/src/mem/adapters/pi.ts](packages/core/src/mem/adapters/pi.ts)
- [packages/core/src/mem/adapters/zcode.ts](packages/core/src/mem/adapters/zcode.ts)
- [packages/core/src/mem/internal/paths.ts](packages/core/src/mem/internal/paths.ts)
- [packages/core/src/mem/projects.ts](packages/core/src/mem/projects.ts)
- [packages/core/src/mem/sessions.ts](packages/core/src/mem/sessions.ts)
- [packages/core/src/mem/types.ts](packages/core/src/mem/types.ts)
- [packages/core/test/mem/adapters.test.ts](packages/core/test/mem/adapters.test.ts)
- [packages/core/test/mem/api.test.ts](packages/core/test/mem/api.test.ts)
- [packages/core/test/mem/phase.test.ts](packages/core/test/mem/phase.test.ts)

</details>



The `@mindfoldhq/trellis-core` package provides the foundational TypeScript SDK for Trellis. It encapsulates core domain primitives related to agent communication channels, memory management, and task lifecycle. This package is primarily consumed by the Trellis CLI (`@mindfoldhq/trellis`) and other downstream Node.js services that interact with the Trellis ecosystem [packages/core/package.json:2-4]().

The SDK is organized into four main sub-packages exported via the package manifest: `channel`, `mem`, `task`, and `testing` [packages/core/package.json:8-34]().

---

## Sub-packages Overview

### Channel API

The `channel` sub-package provides core primitives for inter-agent communication and state management. It defines `ChannelEvent` types, `ChannelScope`, `WorkerState`, and `InboxPolicy`, managing the flow and persistence of agent interactions.

The underlying architecture is event-sourced, storing every interaction as an immutable event in a JSONL file (`events.jsonl`). The core is responsible for sequence allocation, including logic to reconcile event sequences reliably even if the events file is partially corrupted (e.g., a "torn tail" or incomplete JSONL line) to ensure monotonically increasing `seq` numbers.

This event-sourced design underpins the Trellis supervisory and agent concurrency model, supporting CLI worker adapters such as Claude and Codex.

For thorough technical details on the channel API, including event types, event-sourcing mechanism, the CLI supervisor, worker adapters, and channel subcommands, see [Channel API and trellis channel Command](#9.1).

Sources:  
- [packages/core/package.json:8-34]()

---

### Mem and Task APIs

The `mem` sub-package acts as an offline retrieval engine for local AI session stores. It reads conversation history and session metadata from multiple AI coding platforms including Claude Code, Codex, Devin CLI, Grok, Pi Agent, ZCode, and OpenCode [packages/core/src/mem/internal/paths.ts:13-22]().

To accommodate the diverse platform storage formats (JSONL, SQLite databases), it provides adapters to normalize these into a unified dialogue model (`DialogueTurn`). It also includes complex logic for platform-specific path sanitation (e.g., Claude replaces path separators with dashes) and database location resolution functions such as `opencodeDbPath()` and `devinCliDbPath()` [packages/core/src/mem/internal/paths.ts:38-88]().

The `task` sub-package defines the `TrellisTaskRecord` schema and utilities to load, write, and manage task lifecycle state, including phase inference and record validation.

The `testing` sub-package offers utilities and fixtures to facilitate testing of persisted-session adapters, including mocking home directories and file systems [packages/core/test/mem/adapters.test.ts:24-44]().

For a detailed exploration of the memory retrieval APIs and task primitives, see [Mem and Task APIs](#9.2).

Sources:  
- [packages/core/src/mem/internal/paths.ts:13-171]()  
- [packages/core/test/mem/adapters.test.ts:24-63]()  

---

## Core SDK Architecture

The `@mindfoldhq/trellis-core` package forms the backbone for the Trellis ecosystem, providing essential data structures and logic consumed by the CLI and downstream services [packages/cli/package.json:54-55]().

### Core SDK Dependencies and Consumers

The diagram below bridges the high-level sub-packages to their code entities and consumers inside the Trellis monorepo.

```mermaid
graph TD
    subgraph "TrellisMonorepo"
        CORE["@mindfoldhq/trellis-core"] --> CLI["@mindfoldhq/trellis (CLI)"]
        CORE --> SERVICES["Downstream Node Services"]

        subgraph "Sub-Package Exports"
            CH["channel/"]
            ME["mem/"]
            TA["task/"]
            TE["testing/"]
        end

        CORE --- CH
        CORE --- ME
        CORE --- TA
        CORE --- TE
    end

    CLI -- "imports @mindfoldhq/trellis-core/mem" --> ME
    CLI -- "imports @mindfoldhq/trellis-core/channel" --> CH
    CLI -- "imports @mindfoldhq/trellis-core/task" --> TA

    subgraph "Code Entity Space"
        D1["ChannelEvent / InboxPolicy / reconcileSeq"]
        E1["claudeSearch / piListSessions / opencodeDbPath / devinCliDbPath"]
        F1["TrellisTaskRecord / loadTaskRecord"]
        G1["vi.hoisted / snapshotTestState"]
    end

    CH --- D1
    ME --- E1
    TA --- F1
    TE --- G1
```
*Title: Core SDK Structure and Code Entities*

Sources:  
- [packages/core/package.json:2-34]()  
- [packages/cli/package.json:54-55]()

---

### Memory Retrieval and Platform Adaptation

The `mem` sub-package implements adapters for AI session history from various platforms, each with unique storage conventions [packages/core/src/mem/internal/paths.ts:13-22]().

These adapters translate the diverse raw formats into a common `DialogueTurn` model, enabling unified search, context extraction, and dialogue slicing [packages/core/src/mem/sessions.ts:77-114]().

The illustration below maps platform adapters to internal helpers and the unified dialogue model used throughout the SDK.

```mermaid
graph TD
    subgraph "PlatformAdapters"
        CL["claude.ts (JSONL)"]
        CX["codex.ts (JSONL)"]
        PI["pi.ts (JSONL Tree)"]
        ZC["zcode.ts (SQLite)"]
        OC["opencode.ts (SQLite)"]
        DV["devin.ts (SQLite)"]
        GR["grok.ts (JSONL)"]
    end

    subgraph "InternalRetrieval"
        PTH["paths.ts (HOME Discovery)"]
        SQL["sqlite-readonly.ts (Zero-Dep Parser)"]
    end

    subgraph "UnifiedModel"
        DT["DialogueTurn"]
        SH["SearchHit"]
    end

    CL -- "uses" --> PTH
    CX -- "uses" --> PTH
    PI -- "uses" --> PTH
    GR -- "uses" --> PTH
    OC -- "uses" --> PTH
    DV -- "uses" --> PTH
    ZC -- "uses" --> PTH

    OC -- "uses" --> SQL
    ZC -- "uses" --> SQL
    DV -- "uses" --> SQL

    CL -- "produces" --> DT
    CX -- "produces" --> DT
    PI -- "produces" --> DT
    ZC -- "produces" --> DT
    OC -- "produces" --> DT
    DV -- "produces" --> DT
    GR -- "produces" --> DT

    DT -- "queried via" --> SH
```
*Title: Memory Retrieval and Platform Adaptation Pipeline*

Sources:  
- [packages/core/src/mem/internal/paths.ts:13-102]()  
- [packages/core/src/mem/adapters/opencode.ts:1-23]()  
- [packages/core/src/mem/sessions.ts:77-114]()

---

## Navigation to Child Pages

This page serves as a high-level overview of the core SDK. For in-depth technical details, configuration, and usage examples, consult the corresponding child pages:

- [Channel API and trellis channel Command](#9.1)  
  Detailed documentation of the `channel` sub-package, including event types, the event-sourced storage, the CLI supervisor pattern, worker adapter implementations (Claude, Codex), idle timers, and channel-related CLI subcommands.

- [Mem and Task APIs](#9.2)  
  Comprehensive guide to the `mem` sub-package’s session retrieval, dialogue extraction, platform adapters, session search, and SQLite readonly adapters; plus the `trellis mem` CLI command. Also covers the `task` sub-package schema helpers and the testing utilities bundled in the core package.

Sources:  
- [packages/core/package.json:8-34]()

---

# Summary

- The Core SDK provides foundational abstractions for communication channels, memory session retrieval, task lifecycle management, and testing utilities [packages/core/package.json:2-4]().
- It is structured into four main sub-packages: `channel`, `mem`, `task`, and `testing` [packages/core/package.json:8-34]().
- The event-sourced channel model records immutable agent events for robust supervision.
- The memory package normalizes diverse AI session data across platforms to enable powerful offline search and extraction [packages/core/src/mem/sessions.ts:62-114]().
- The task package encodes task metadata schema and phase management useful across AI workflows.
- The testing utilities assist in robust validation of persisted session adapters [packages/core/test/mem/adapters.test.ts:1-10]().
- The Trellis CLI and downstream services depend on this package to implement AI workflows, platform integration, and developer tooling [packages/cli/package.json:54-55]().

For detailed API and usage guidance, explore the linked child pages.

Sources:  
- [packages/core/package.json:2-34]()  
- [packages/cli/package.json:54-55]()  
- [packages/core/src/mem/sessions.ts:62-114]()  
- [packages/core/test/mem/adapters.test.ts:1-10]()

---

# Page: Channel API and trellis channel Command

# Channel API and trellis channel Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/spec/cli/backend/commands-channel.md](.trellis/spec/cli/backend/commands-channel.md)
- [packages/cli/src/commands/channel/adapters/claude.ts](packages/cli/src/commands/channel/adapters/claude.ts)
- [packages/cli/src/commands/channel/adapters/codex.ts](packages/cli/src/commands/channel/adapters/codex.ts)
- [packages/cli/src/commands/channel/adapters/index.ts](packages/cli/src/commands/channel/adapters/index.ts)
- [packages/cli/src/commands/channel/agent-loader.ts](packages/cli/src/commands/channel/agent-loader.ts)
- [packages/cli/src/commands/channel/context-loader.ts](packages/cli/src/commands/channel/context-loader.ts)
- [packages/cli/src/commands/channel/context-trust.ts](packages/cli/src/commands/channel/context-trust.ts)
- [packages/cli/src/commands/channel/guard.ts](packages/cli/src/commands/channel/guard.ts)
- [packages/cli/src/commands/channel/index.ts](packages/cli/src/commands/channel/index.ts)
- [packages/cli/src/commands/channel/kill.ts](packages/cli/src/commands/channel/kill.ts)
- [packages/cli/src/commands/channel/spawn.ts](packages/cli/src/commands/channel/spawn.ts)
- [packages/cli/src/commands/channel/store/events.ts](packages/cli/src/commands/channel/store/events.ts)
- [packages/cli/src/commands/channel/store/paths.ts](packages/cli/src/commands/channel/store/paths.ts)
- [packages/cli/src/commands/channel/store/watch.ts](packages/cli/src/commands/channel/store/watch.ts)
- [packages/cli/src/commands/channel/supervisor.ts](packages/cli/src/commands/channel/supervisor.ts)
- [packages/cli/src/commands/channel/supervisor/stdout.ts](packages/cli/src/commands/channel/supervisor/stdout.ts)
- [packages/cli/test/commands/channel-claude-adapter.test.ts](packages/cli/test/commands/channel-claude-adapter.test.ts)
- [packages/cli/test/commands/channel-codex-adapter.test.ts](packages/cli/test/commands/channel-codex-adapter.test.ts)
- [packages/cli/test/commands/channel-events-seq.test.ts](packages/cli/test/commands/channel-events-seq.test.ts)
- [packages/cli/test/commands/channel-guard.test.ts](packages/cli/test/commands/channel-guard.test.ts)
- [packages/cli/test/commands/channel-name-safety.test.ts](packages/cli/test/commands/channel-name-safety.test.ts)
- [packages/cli/test/commands/channel-supervisor-path.test.ts](packages/cli/test/commands/channel-supervisor-path.test.ts)
- [packages/cli/test/commands/channel-wait-warning.test.ts](packages/cli/test/commands/channel-wait-warning.test.ts)
- [packages/cli/test/commands/channel-watch.test.ts](packages/cli/test/commands/channel-watch.test.ts)
- [packages/cli/test/commands/channel.test.ts](packages/cli/test/commands/channel.test.ts)
- [packages/core/src/channel/index.ts](packages/core/src/channel/index.ts)
- [packages/core/src/channel/internal/store/events.ts](packages/core/src/channel/internal/store/events.ts)
- [packages/core/src/channel/internal/store/paths.ts](packages/core/src/channel/internal/store/paths.ts)
- [packages/core/src/channel/internal/store/seq.ts](packages/core/src/channel/internal/store/seq.ts)
- [packages/core/src/channel/internal/store/watch.ts](packages/core/src/channel/internal/store/watch.ts)
- [packages/core/test/channel/name-safety.test.ts](packages/core/test/channel/name-safety.test.ts)
- [packages/core/test/channel/seq.test.ts](packages/core/test/channel/seq.test.ts)
- [packages/core/test/channel/watch.test.ts](packages/core/test/channel/watch.test.ts)

</details>



The `@mindfoldhq/trellis-core/channel` sub-package and its CLI bridge under `packages/cli/src/commands/channel/` provide foundational primitives for the Trellis **Event-Sourced Store**. It defines the communication protocol and state management for AI agents and background workers, enabling multi-agent coordination, forum-style persistent boards, and real-time event monitoring.

The Channel API is consumed by the Trellis CLI to implement the `trellis channel` command suite and by the bundled `trellis-channel` skill to teach AI agents how to collaborate [packages/cli/src/commands/channel/index.ts:42-47]().

## Architecture and Data Flow

The Channel API operates on a **Single Source of Truth** model where all state transitions are recorded as discrete events in an append-only `events.jsonl` file. The `runSupervisor()` process acts as the bridge between raw worker processes (Claude/Codex) and this event log [packages/cli/src/commands/channel/supervisor.ts:1-13]().

### Supervisor and Event Flow

The supervisor process owns a single worker and manages three concurrent loops:
1. A stdout reader (`startStdoutPump()`) that parses worker stdout lines into channel events and appends them via `appendEvent()` [packages/cli/src/commands/channel/supervisor/stdout.ts:68-180]().
2. An inbox watcher (`runInboxWatcher()`) that observes events designated for the worker, encodes them via the adapter, and writes them to the worker's stdin.
3. A signal handler (`createShutdown()`) that manages graceful termination with escalating signals and records a terminal `killed` event [packages/cli/src/commands/channel/supervisor.ts:1-13]().

```mermaid
graph TD
    subgraph "Natural Language Space: Worker Supervision"
        NL_Sup["Supervisor Process Lifecycle"] -->|spawns| NL_Work["AI Worker (Claude/Codex)"]
        NL_Work -->|stdout stream| NL_Pipe["Stdout Pipeline"]
    end

    subgraph "Code Entity Space: supervisor.ts & stdout.ts"
        RS["runSupervisor()"] --> SSP["startStdoutPump()"]
        RS --> RIW["runInboxWatcher()"]
        RS --> CSD["createShutdown()"]
    end

    subgraph "Storage Layer: store/"
        SSP -->|appendEvent()| EJL["events.jsonl"]
        SSP -->|workerFile()| SID["Session/Thread ID persistence"]
        RS -->|workerFile()| WLOG["worker.pid / worker.log files"]
    end

    NL_Pipe --> SSP
    RIW -->|encodeUserMessage() → stdin| NL_Work
```
Sources: [packages/cli/src/commands/channel/supervisor.ts:1-13](), [packages/cli/src/commands/channel/supervisor/stdout.ts:68-180](), [packages/cli/src/commands/channel/store/paths.ts:1-50]().

## Key Primitives

### ChannelEvent Types

The channel protocol classifies events by `kind`. Critical event kinds include:
- `create`: Channel creation with metadata (`cwd`, `task`, `type`, `description`)
- `spawned`: Worker process start with `pid`, `provider`, `agent`, `files`, and durable `inboxPolicy`
- `message`: User or agent messages
- `progress`: Incremental updates such as typing deltas or tool states
- `done` / `error`: Terminal indications of completion or failure for a turn
- `turn_started` / `turn_finished`: Turn lifecycle markers emitted by the `TurnTracker` [packages/cli/src/commands/channel/supervisor/turns.ts:1-30]()
- `killed`: Worker termination reason and timing
- `interrupt_requested` / `interrupted`: Worker turn interruption flow
- `supervisor_warning`: Supervisor emits pre-timeout warnings [packages/cli/src/commands/channel/supervisor/stdout.ts:188-223]().

Sources: [packages/cli/src/commands/channel/supervisor/stdout.ts:188-223]().

### ChannelScope and Storage Paths

Channels are namespaced either by **Project Scope** or **Global Scope**:
- **Project Scope** (default): Channels reside under `~/.trellis/channels/<project>/`, where `<project>` is a normalized project key derived from the sanitized absolute working directory path via `projectKey()` [packages/cli/src/commands/channel/store/paths.ts:12-40]().
- **Global Scope**: Channels reside under `~/.trellis/channels/_global/` [packages/cli/src/commands/channel/store/paths.ts:12-40]().

Per scope, channels and workers maintain dedicated subdirectories and files. Key files include:
- `events.jsonl`: The append-only event stream
- `<worker>.pid`, `<worker>.log`, `<worker>.spawnlock`: Supervisor runtime files
- `.seq`: A sidecar file for last event sequence tracking [packages/cli/src/commands/channel/store/paths.ts:41-88]().

Name and path safety is enforced by `assertSafeName()` to prevent path traversal or injection [packages/cli/src/commands/channel/store/paths.ts:76-88]().

```mermaid
graph TD
    subgraph "Natural Language Space: Storage Layout"
        NL_Root["Channel Root Directory"] --> NL_Proj["Project Specific Channels"]
        NL_Root --> NL_Glob["Global Channels"]
    end

    subgraph "Code Entity Space: paths.ts"
        CR["channelRoot()"] --> PK1["projectKey()"]
        CR --> GLB["_global"]
        PK1 --> CN1["channelDir()"]
        CN1 --> EJ1["eventsPath()"]
        CN1 --> WPID["workerFile() (.pid, .log, .spawnlock)"]
        CN1 --> SEQ["seqSidecarPath() (.seq)"]
    end
```
Sources: [packages/cli/src/commands/channel/store/paths.ts:12-88]().

### Event-Sourced Store and Sequence Management

The `events.jsonl` file is a JSON Lines format log where each event is appended with an increasing sequence number `seq`.

- `truncateIncompleteTail()` safely handles a torn `events.jsonl` tail (missing newline or partial write) by truncating to the last complete event line [packages/core/src/channel/internal/store/seq.ts:107-134]().
- `reconcileSeq()` reconciles the `.seq` sidecar file with the JSONL tail, supporting atomic reservation and state recovery [packages/core/src/channel/internal/store/seq.ts:145-165]().
- Reads use tail buffering and full scans as fallbacks for robust last sequence recovery without loading the entire file [packages/core/src/channel/internal/store/seq.ts:38-95]().

Sources: [packages/core/src/channel/internal/store/seq.ts:38-165]().

## Worker Lifecycle and Supervisor Components

### SupervisorConfig

The supervisor configuration interface `SupervisorConfig` specifies:
- `provider`: Worker provider (`claude` or `codex`) [packages/cli/src/commands/channel/supervisor.ts:41]()
- `cwd`: Working directory [packages/cli/src/commands/channel/supervisor.ts:42]()
- `systemPrompt`: Combined worker system prompt [packages/cli/src/commands/channel/supervisor.ts:43-49]()
- `timeoutMs`, `warnBeforeMs`, and `idleTimeoutMs`: Anti-zombie and OOM-guard TTLs [packages/cli/src/commands/channel/supervisor.ts:59-68]()

Sources: [packages/cli/src/commands/channel/supervisor.ts:40-82]().

### Supervisor Process and Loops

Launched via `trellis channel __supervisor <channel> <worker> <config-path>`, the supervisor runs three main loops:
- **Stdout reader**: `startStdoutPump()` parses worker output lines and updates state via `applyParseResult()` [packages/cli/src/commands/channel/supervisor/stdout.ts:68-180]().
- **Inbox watcher**: `runInboxWatcher()` monitors `events.jsonl` for incoming messages addressed to the worker [packages/cli/src/commands/channel/supervisor.ts:31]().
- **Signal handler**: Gracefully tears down child processes on `SIGTERM` [packages/cli/src/commands/channel/supervisor.ts:32]().

Sources: [packages/cli/src/commands/channel/supervisor.ts:1-39](), [packages/cli/src/commands/channel/supervisor/stdout.ts:68-227]().

## Worker Adapters

Trellis supports multiple worker backends through the `WorkerAdapter` interface (`packages/cli/src/commands/channel/adapters/index.ts`). It abstracts CLI arguments, context initialization, handshakes, readiness checks, output line parsing, and stdin message encoding [packages/cli/src/commands/channel/adapters/index.ts:68-103]().

### Claude Adapter
- Uses stream-json over stdio without a handshake (`claudeAdapter`) [packages/cli/src/commands/channel/adapters/index.ts:106-131]().
- Supports `--append-system-prompt-file` to bypass OS command line length limits.

### Codex Adapter
- Uses JSON-RPC 2.0 via `app-server`, requiring an explicit handshake (`initialize` + `thread/start`) [packages/cli/src/commands/channel/adapters/codex.ts:4-14](), [packages/cli/src/commands/channel/adapters/index.ts:133-187]().
- Maintains pending request maps and thread IDs via `CodexCtx` [packages/cli/src/commands/channel/adapters/codex.ts:50-65]().

Sources: [packages/cli/src/commands/channel/adapters/index.ts:68-187](), [packages/cli/src/commands/channel/adapters/codex.ts:1-76]().

## CLI `trellis channel` Command Tree

The `trellis channel` command provides subcommands registered via `registerChannelCommand()` [packages/cli/src/commands/channel/index.ts:42]():

| Command | Description | Key Options |
|---|---|---|
| `create <name>` | Create a new channel | `--scope`, `--type`, `--task`, `--project`, `--labels`, `--description`, `--force`, `--ephemeral` [packages/cli/src/commands/channel/index.ts:49-119]() |
| `spawn <name>` | Spawn a worker in a channel | `--agent`, `--provider`, `--as`, `--cwd`, `--model`, `--resume`, `--sandbox`, `--timeout`, `--warn-before`, `--file`, `--jsonl`, `--by`, `--inbox-policy`, `--idle-timeout`, `--max-live-workers` [packages/.trellis/spec/cli/backend/commands-channel.md:67-99]() |
| `send <name> [text]` | Send a message into the channel | `--as (required)`, `--scope`, `--to`, `--stdin`, `--text-file`, `--delivery-mode` [packages/cli/src/commands/channel/index.ts:121-172]() |
| `interrupt <name>` | Interrupt a worker's current turn | `--as (required)`, `--to (required)`, `--scope`, `--stdin`, `--text-file` [packages/.trellis/spec/cli/backend/commands-channel.md:111-120]() |
| `wait <name>` | Block until matching event arrives | `--as (required)`, `--scope`, `--timeout`, `--from`, `--kind`, `--thread`, `--action`, `--to`, `--include-progress`, `--all` [packages/cli/src/commands/channel/index.ts:174-195]() |
| `kill <name>` | Terminate a worker process | `--scope`, `--worker` |
| `list` | List active channels | `--scope`, `--all` |
| `prune` | Remove ephemeral or idle channels | `--ephemeral`, `--idle`, `--scope`, `--yes` |

Sources: [packages/cli/src/commands/channel/index.ts:42-195](), [packages/.trellis/spec/cli/backend/commands-channel.md:47-124]().

## Channel Spawn and Guard

The `channelSpawn()` function validates environment preconditions, resolves agent definitions, assembles context files via `assembleContext()`, builds a prompt with `buildSystemPrompt()`, and enforces live-worker budgets through `enforceSpawnBudget()` before spawning the supervisor [packages/cli/src/commands/channel/spawn.ts:73-199](). `safeIdentifier()` sanitizes names to prevent prompt injection [packages/cli/src/commands/channel/spawn.ts:156-159]().

Sources: [packages/cli/src/commands/channel/spawn.ts:73-199]().

## Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
flowchart TB
    subgraph "Natural Language Space: User & Agent Operations"
        NL_Create["Create Channel Request"]
        NL_Spawn["Spawn Worker Request"]
        NL_Send["Send Message Request"]
    end

    subgraph "Code Entity Space: CLI & Core Implementations"
        CLI_Index["index.ts: registerChannelCommand()"]
        CLI_Create["create.ts: createChannel()"]
        CLI_Spawn["spawn.ts: channelSpawn()"]
        CLI_Send["send.ts: channelSend()"]
        Supervisor_Main["supervisor.ts: runSupervisor()"]
        Store_Events["store/events.ts: appendEvent()"]
        Seq_Store["internal/store/seq.ts: reconcileSeq()"]
    end

    NL_Create --> CLI_Index
    CLI_Index --> CLI_Create
    NL_Spawn --> CLI_Spawn
    CLI_Spawn --> Supervisor_Main
    NL_Send --> CLI_Send
    CLI_Send --> Store_Events
    Store_Events --> Seq_Store
```
Sources: [packages/cli/src/commands/channel/index.ts:42-195](), [packages/cli/src/commands/channel/spawn.ts:161-199](), [packages/cli/src/commands/channel/supervisor.ts:178-182](), [packages/core/src/channel/internal/store/seq.ts:145-165]().

---

Sources:
- [packages/cli/src/commands/channel/supervisor.ts:1-182]()
- [packages.cli/src/commands/channel/spawn.ts:73-199]()
- [packages/cli/src/commands/channel/supervisor/stdout.ts:68-227]()
- [packages/cli/src/commands/channel/adapters/index.ts:68-187]()
- [packages/cli/src/commands/channel/adapters/codex.ts:1-76]()
- [packages/cli/src/commands/channel/store/paths.ts:12-88]()
- [packages/core/src/channel/internal/store/seq.ts:38-165]()
- [packages/cli/src/commands/channel/index.ts:42-195]()
- [packages/.trellis/spec/cli/backend/commands-channel.md:47-124]()

---

# Page: Mem and Task APIs

# Mem and Task APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trellis/scripts/common/tasks.py](.trellis/scripts/common/tasks.py)
- [.trellis/scripts/common/types.py](.trellis/scripts/common/types.py)
- [.trellis/spec/cli/backend/commands-mem.md](.trellis/spec/cli/backend/commands-mem.md)
- [packages/cli/src/commands/mem.ts](packages/cli/src/commands/mem.ts)
- [packages/cli/src/templates/common/bundled-skills/trellis-session-insight/SKILL.md](packages/cli/src/templates/common/bundled-skills/trellis-session-insight/SKILL.md)
- [packages/cli/src/templates/trellis/scripts/common/tasks.py](packages/cli/src/templates/trellis/scripts/common/tasks.py)
- [packages/cli/src/templates/trellis/scripts/common/types.py](packages/cli/src/templates/trellis/scripts/common/types.py)
- [packages/cli/test/commands/mem-helpers.test.ts](packages/cli/test/commands/mem-helpers.test.ts)
- [packages/cli/test/commands/mem-integration.test.ts](packages/cli/test/commands/mem-integration.test.ts)
- [packages/core/src/mem/adapters/opencode.ts](packages/core/src/mem/adapters/opencode.ts)
- [packages/core/src/mem/adapters/pi.ts](packages/core/src/mem/adapters/pi.ts)
- [packages/core/src/mem/adapters/zcode.ts](packages/core/src/mem/adapters/zcode.ts)
- [packages/core/src/mem/internal/paths.ts](packages/core/src/mem/internal/paths.ts)
- [packages/core/src/mem/internal/sqlite-readonly.ts](packages/core/src/mem/internal/sqlite-readonly.ts)
- [packages/core/src/mem/projects.ts](packages/core/src/mem/projects.ts)
- [packages/core/src/mem/sessions.ts](packages/core/src/mem/sessions.ts)
- [packages/core/src/mem/types.ts](packages/core/src/mem/types.ts)
- [packages/core/test/mem/adapters.test.ts](packages/core/test/mem/adapters.test.ts)
- [packages/core/test/mem/api.test.ts](packages/core/test/mem/api.test.ts)
- [packages/core/test/mem/phase.test.ts](packages/core/test/mem/phase.test.ts)
- [packages/core/test/mem/sqlite-readonly.test.ts](packages/core/test/mem/sqlite-readonly.test.ts)

</details>



The `@mindfoldhq/trellis-core` package provides foundational domain primitives for the Trellis ecosystem, divided into sub-packages responsible for session memory extraction (`mem`), task lifecycle management (`task`), and event-sourced communication (`channel`). These APIs serve the Trellis CLI and downstream services, maintaining consistent state across multiple AI platforms.

---

## Mem API (`@mindfoldhq/trellis-core/mem`)

The Mem API indexes, searches, and extracts dialogue from on-disk session files generated by various AI coding assistants. It acts as an offline unified retrieval engine that does not communicate with remote services, instead reading and parsing local files produced by platform-specific CLIs [.trellis/spec/cli/backend/commands-mem.md:12-16]().

### Platform Adapters and Session Roots

Sessions are stored differently per platform. Adapters normalize these disparate storage schemes into a common schema of dialogue turns and task events:

| Platform        | Storage Location                                                                                 | Adapter Details                                                                |
|-----------------|------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| Claude Code     | `~/.claude/projects/<sanitized-cwd>/<id>.jsonl`                                                | JSONL files indexed by directory slugifying; sanitizes paths for Windows [packages/core/src/mem/internal/paths.ts:14-14]() |
| Codex           | `~/.codex/sessions/**/rollout-<ts>-<id>.jsonl`                                                 | Standard JSONL session files [packages/core/src/mem/internal/paths.ts:15-15]() |
| Devin CLI       | `~/.local/share/devin/cli/sessions.db`                                                        | SQLite database read via zero-dependency parser [packages/core/src/mem/internal/paths.ts:55-88]() |
| OpenCode        | `~/.local/share/opencode/opencode.db`                                                          | SQLite WAL-mode database read-only via custom parser [packages/core/src/mem/internal/paths.ts:38-42]() |
| Pi Agent        | `~/.pi/agent/sessions/--<encoded-cwd>--/` or as overridden by settings                         | JSONL session files with tree-structured parent-child message linkage [packages/core/src/mem/internal/paths.ts:142-148]() |
| ZCode           | `~/.zcode/cli/db/db.sqlite` plus WAL and SHM companion files                                  | Zero-dependency SQLite read-only parsing [packages/core/src/mem/internal/paths.ts:16-18]() |
| Grok            | `~/.grok/sessions/<url-encoded-cwd>/<session-id>/chat_history.jsonl`                          | JSONL session files indexed by URL-encoded cwd [packages/core/src/mem/internal/paths.ts:19-22]() |

The adapters rely on home-directory-based roots read from `os.homedir()` at module load time. Tests mock `os.homedir()` for controlled environments [packages/core/src/mem/internal/paths.ts:1-172](), [packages/core/test/mem/adapters.test.ts:1-45]().

### Path Sanitization Functions

Each platform applies its own transformation for storing per-project session data keyed by the current working directory (cwd):

- **Claude** replaces every path separator (`/`, `\`), drive colon (`:`), underscore (`_`), and dot (`.`) with a hyphen (`-`) to form a sanitized project directory name, implemented by `claudeProjectDirFromCwd()` [packages/core/src/mem/internal/paths.ts:169-171]().
- **Pi Agent** encodes the absolute resolved cwd into a safe directory name surrounded by double dashes, e.g. `--/path/to/cwd--` [packages/core/test/mem/api.test.ts:62-68]().
- **Grok** URL-encodes the absolute cwd path for its session storage directories [packages/core/src/mem/internal/paths.ts:19-22]().

Sources: [packages/core/src/mem/internal/paths.ts:1-172](), [packages/core/test/mem/adapters.test.ts:1-45](), [packages/core/test/mem/api.test.ts:62-68]()

### Zero-Dependency SQLite Read-Only Parser

To avoid native build chain breakages on restricted networks or Windows platforms (e.g., issues encountered with `better-sqlite3`), `@mindfoldhq/trellis-core` implements a zero-dependency read-only SQLite parser in `packages/core/src/mem/internal/sqlite-readonly.ts` [packages/core/src/mem/internal/sqlite-readonly.ts:1-28](). 

Key capabilities and error classes:
- **`openSqliteReadOnly(dbPath)`**: Opens a database file, validates the header magic bytes (`SQLite format 3\0`), parses pages, and traverses B-Tree leaf (`0x0d`) and interior (`0x05`) nodes [packages/core/src/mem/internal/sqlite-readonly.ts:47-59]().
- **WAL Replay**: Replays Write-Ahead Log frames to construct a stable main/WAL snapshot, verifying frame headers and checksums [packages/core/src/mem/internal/sqlite-readonly.ts:11-18]().
- **`SqliteParseError`**: Thrown when structural corruption is encountered; adapters catch this and degrade gracefully to an empty result [packages/core/src/mem/internal/sqlite-readonly.ts:65-73]().
- **`SqliteSnapshotUnstableError`**: Thrown when the database files change during snapshot capture attempts [packages/core/src/mem/internal/sqlite-readonly.ts:80-87]().

Sources: [packages/core/src/mem/internal/sqlite-readonly.ts:1-191]()

### Dialogue Extraction and Phase Slicing

The Mem API exposes methods that:
- Extract cleaned dialogues with injected metadata and remove internal Trellis/session tags [packages/core/src/mem/sessions.ts:77-82]().
- Search sessions' dialogue turns for multi-token AND keyword matches, returning ranked search hits with excerpts [packages/core/src/mem/sessions.ts:84-90]().
- Support "phase slicing" to segment a session by Trellis task boundaries such as brainstorming and implementation phases [packages/core/src/mem/sessions.ts:176-211]().

Phase slicing works by correlating dialogue turns with `TaskPyEvent` events derived from markers like `task.py create` (start brainstorming) and `task.py start` (begin implementation). This enables filtered extraction, e.g., just the brainstorm phase or only the implementation dialogue slice [packages/core/src/mem/sessions.ts:176-211]().

Sources: [packages/core/src/mem/sessions.ts:1-358]()

### Sub-Agent Session Support (OpenCode)

OpenCode is unique in having native `parent_id` fields allowing sub-agent task chains. The Mem API can build a flattened parent-to-descendants map and merge dialogue from all children when the `--include-children` flag is enabled. This merging ensures browsing or searching a parent captures its entire sub-agent history [packages/core/src/mem/sessions.ts:117-154]().

Sources: [packages/core/src/mem/sessions.ts:117-154]()

### Core Public API Functions

- `listMemSessions(filter: MemFilter)`: Returns an array of session metadata (`MemSessionInfo`) filtered by platform, date range, directory, and limit [packages/core/src/mem/sessions.ts:62-75]().
- `searchMemSessions(options: SearchMemSessionsOptions)`: Searches sessions for a keyword, returning ranked matches [packages/core/src/mem/sessions.ts:84-90]().
- `readMemContext(sessionId: string, options)`: Returns context-relevant dialogue turns around search hits or filtered by phase [packages/core/src/mem/sessions.ts:176-211]().
- `extractMemDialogue(sessionId: string, options)`: Dumps the full cleaned dialogue of a specified session [packages/core/src/mem/sessions.ts:77-82]().
- `listMemProjects()`: Lists active projects with platform-specific session counts [packages/core/src/mem/projects.ts:1-50]().

Sources: [packages/core/src/mem/sessions.ts:62-211](), [packages/core/src/mem/projects.ts:1-50]()

### Mem API Architecture Diagram

Diagram 1: Bridging Natural Language / Platform Storage to Code Entities in `mem`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User asks for past session logs or debug history"]
        CLIInvocation["CLI executes trellis mem search/list"]
    end

    subgraph "Platform_Storage"
        Claude_JSONL["~/.claude/projects/<cwd-slug>/*.jsonl"]
        Codex_JSONL["~/.codex/sessions/**/*.jsonl"]
        Devin_SQLite["~/.local/share/devin/cli/sessions.db"]
        OpenCode_SQLite["~/.local/share/opencode/opencode.db"]
    end

    subgraph "CodeEntitySpace"
        InternalPaths["internal/paths.ts: claudeProjectDirFromCwd()"]
        SqliteParser["internal/sqlite-readonly.ts: openSqliteReadOnly()"]
        ClaudeAdapter["adapters/claude.ts: claudeExtractDialogue()"]
        OpenCodeAdapter["adapters/opencode.ts: opencodeExtractDialogue()"]
        DialogueCleaning["dialogue.ts: stripInjectionTags()"]
        PhaseSlicing["phase.ts: buildBrainstormWindows()"]
        SearchLogic["search.ts: searchInDialogue()"]
        SessionOps["sessions.ts: listMemSessions(), searchMemSessions()"]
    end

    UserQuery --> CLIInvocation
    CLIInvocation --> SessionOps

    Claude_JSONL --> InternalPaths
    Codex_JSONL --> InternalPaths
    Devin_SQLite --> InternalPaths
    OpenCode_SQLite --> InternalPaths

    InternalPaths --> ClaudeAdapter
    InternalPaths --> OpenCodeAdapter
    Devin_SQLite --> SqliteParser
    OpenCode_SQLite --> SqliteParser

    SqliteParser --> OpenCodeAdapter
    ClaudeAdapter --> DialogueCleaning
    OpenCodeAdapter --> DialogueCleaning

    DialogueCleaning --> PhaseSlicing
    DialogueCleaning --> SearchLogic
    PhaseSlicing --> SessionOps
    SearchLogic --> SessionOps

    SessionOps --> Output["MemSessionInfo[], MemExtractResult, MemSearchResult"]
```

_Sources_: [packages/core/src/mem/internal/paths.ts:1-172](), [packages/core/src/mem/adapters/opencode.ts:1-202](), [packages/core/src/mem/sessions.ts:1-358](), [.trellis/spec/cli/backend/commands-mem.md:10-109](), [packages/core/src/mem/internal/sqlite-readonly.ts:1-191](), [packages/core/src/mem/types.ts:21-32](), [packages/core/test/mem/adapters.test.ts:1-175]()

---

## `trellis mem` CLI Command

The `trellis mem` command is a CLI wrapper exposing the Mem API with user-friendly terminal output and flag parsing [packages/cli/src/commands/mem.ts:1-16]().

### Supported Subcommands

| Subcommand             | Function         | Description                                                                                                       |
|------------------------|------------------|-------------------------------------------------------------------------------------------------------------------|
| `list`                 | `cmdList`        | Lists AI session metadata sorted by recency, with filters for platform, date, directory, and subject to a limit [packages/cli/src/commands/mem.ts:160-179]() |
| `search <keyword>`     | `cmdSearch`      | Performs multi-token AND search across all matching sessions' cleaned dialogue, ranked by relevance with excerpts [packages/cli/src/commands/mem.ts:181-221]() |
| `context <session-id>` | `cmdContext`     | Drills down into a single session, returning top-N hit turns plus surrounding context turns [packages/cli/src/commands/mem.ts:1-100]() |
| `extract <session-id>` | `cmdExtract`     | Dumps full cleaned dialogue from a session; supports `--phase` slicing and `--grep` filtering [packages/cli/src/commands/mem.ts:1-100]() |
| `projects`             | `cmdProjects`    | Lists distinct active project directories and per-platform session counts [packages/cli/src/commands/mem.ts:1-100]() |
| `help` / `-h` / `--help`| `cmdHelp`       | Displays detailed flag and subcommand usage information [packages/cli/src/commands/mem.ts:1-100]() |

Sources: [packages/cli/src/commands/mem.ts:1-221](), [.trellis/spec/cli/backend/commands-mem.md:11-109]()

### Cross-Cutting Flags

All subcommands accept global flags to filter and scope the query:

| Flag           | Description                                                                              | Default  |
|----------------|------------------------------------------------------------------------------------------|----------|
| `--platform`   | Limits results to one of: `claude`, `codex`, `devin`, `opencode`, `pi`, `zcode`, `grok` or `all` [packages/cli/src/commands/mem.ts:75-79]() | `all`    |
| `--since`      | Filter sessions updated or created since this ISO date [packages/cli/src/commands/mem.ts:81-83]() | `none`   |
| `--until`      | Filter sessions up to this ISO date (end of day) [packages/cli/src/commands/mem.ts:85-90]() | `none`   |
| `--cwd`        | Restrict to sessions from a specific local project directory [packages/cli/src/commands/mem.ts:92-94]() | Current working directory if unset |
| `--global`     | Treat sessions machine-wide, ignoring project directory limitations [packages/cli/src/commands/mem.ts:92-94]() | `false`  |
| `--limit`      | Maximum number of sessions to return [packages/cli/src/commands/mem.ts:96-96]() | `50`     |

The CLI strictly validates flags, converting them into a typed `MemFilter` that the core API consumes [packages/cli/src/commands/mem.ts:40-99]().

Sources: [packages/cli/src/commands/mem.ts:40-99]()

### Output Formats and Warnings

- By default, output is human-readable listings or excerpts [packages/cli/src/commands/mem.ts:132-148]().
- Passing `--json` yields machine-parsable JSON output with stable field names [packages/cli/src/commands/mem.ts:168-170]().
- Warnings during extraction or search are printed to stderr but do not cause crashes [packages/cli/src/commands/mem.ts:152-158]().
- When OpenCode's SQLite adapter is unavailable, a warning is emitted to inform the user [.trellis/spec/cli/backend/commands-mem.md:71-71]().

Sources: [packages/cli/src/commands/mem.ts:132-221](), [.trellis/spec/cli/backend/commands-mem.md:11-109]()

---

## Task API (`@mindfoldhq/trellis-core/task`)

The Task API provides access helpers to manage `task.json` files and session-scoped active tasks used by Trellis workflow components. It centralizes logic that was previously dispersed across many CLI and backend scripts, now serving as a single source of truth for task data loading, iteration, and status aggregation.

### Task Data Loading and Iteration

Implemented primarily in Python under `.trellis/scripts/common/tasks.py`, this layer exposes:

- **`load_task(task_dir: Path) -> TaskInfo | None`**  
  Loads `task.json` from a directory if present and valid; warns on read errors and returns `None` to exclude corrupt tasks from listings [.trellis/scripts/common/tasks.py:24-61]().

- **`iter_active_tasks(tasks_dir: Path) -> Iterator[TaskInfo]`**  
  Iterates all non-archived task directories sorted by name, skipping the `archive/` subdirectory and invalid `task.json` [.trellis/scripts/common/tasks.py:64-84]().

- **`get_all_statuses(tasks_dir: Path) -> dict[str,str]`**  
  Returns a dictionary mapping each active task directory name to its status, useful for efficiently computing progress of child tasks without loading full objects [.trellis/scripts/common/tasks.py:86-97]().

- **`children_progress(children: list[str]|tuple[str,...], all_statuses: dict) -> str`**  
  Formats progress like `" [2/3 done]"` by counting child tasks completed or archived, avoiding regressions when tasks move to archive [.trellis/scripts/common/tasks.py:100-122]().

Sources: [.trellis/scripts/common/tasks.py:1-122]()

### TaskInfo Python Dataclass Schema

Tasks are represented by the `TaskInfo` dataclass defined in `.trellis/scripts/common/types.py`, containing:

| Field         | Type              | Description                                |
|---------------|-------------------|--------------------------------------------|
| `dir_name`    | `str`             | Directory name of the task [.trellis/scripts/common/tasks.py:51-51]() |
| `directory`   | `Path`            | Absolute path to the task directory [.trellis/scripts/common/tasks.py:52-52]() |
| `title`       | `str`             | Task title (`title` or fallback to `name`) [.trellis/scripts/common/tasks.py:53-53]() |
| `status`      | `str`             | Current task status [.trellis/scripts/common/tasks.py:54-54]() |
| `assignee`    | `str`             | Task assignee [.trellis/scripts/common/tasks.py:55-55]() |
| `priority`    | `str`             | Priority level (e.g., `P1`, `P2`) [.trellis/scripts/common/tasks.py:56-56]() |
| `children`    | `tuple[str, ...]` | Child task directory names [.trellis/scripts/common/tasks.py:57-57]() |
| `parent`      | `str | None`      | Parent task directory [.trellis/scripts/common/tasks.py:58-58]() |
| `package`     | `str | None`      | Associated package [.trellis/scripts/common/tasks.py:59-59]() |
| `raw`         | `dict`            | Raw content of `task.json` [.trellis/scripts/common/tasks.py:60-60]() |

Sources: [.trellis/scripts/common/tasks.py:50-61]()

### Task API Workflow Diagram

Diagram 2: Bridging Natural Language Task Commands to Code Entities in `tasks.py`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        User["User issues 'trellis task start <name>' command"]
        AI["AI agent queries current active task"]
    end

    subgraph "CodeEntitySpace"
        TaskPy["`task.py` CLI"]
        TaskJson["`.trellis/tasks/<dir>/task.json`"]
        TasksDir["`.trellis/tasks/` root directory"]
        TaskInfoClass["`TaskInfo` dataclass in types.py"]
        LoadTaskFunc["`load_task()` in tasks.py"]
        IterActiveTasksFunc["`iter_active_tasks()` in tasks.py"]
    end

    User --> TaskPy
    AI --> TaskPy

    TaskPy -- "Reads / parses" --> TaskJson
    TaskJson -- "Parsed by" --> LoadTaskFunc
    LoadTaskFunc -- "Returns" --> TaskInfoClass
    TasksDir -- "Enumerates" --> IterActiveTasksFunc
    IterActiveTasksFunc -- "Yields" --> TaskInfoClass
    TaskInfoClass -- "Provides task metadata for" --> TaskPy
```

Sources: [.trellis/scripts/common/tasks.py:1-122](), [packages/cli/src/templates/trellis/scripts/common/types.py:1-28]()

---

## Testing Utilities

The `@mindfoldhq/trellis-core/testing` package includes fixture-based tests for verifying Mem adapters and CLI command behaviors.

### Adapter and Platform Tests

- **Platform Path Sanitization**: Tests confirm correct slugification of Windows and POSIX paths for Claude projects, including underscores, dots, drive letters, and path separators [packages/core/test/mem/adapters.test.ts:148-175]().
- **SQLite Read-Only Parsing**: Comprehensive unit and integration tests verify that the zero-dependency SQLite file reader correctly parses tables, respects WAL snapshots, and detects inconsistencies in the file formats used by OpenCode and ZCode [packages/core/test/mem/sqlite-readonly.test.ts:1-196]().
- **Mem API End-to-End**: Realistic fixtures for Claude and Pi support verifying the orchestration of listing, searching, context extraction, and phase slicing, ensuring that `trellis mem` commands deliver accurate results [packages/core/test/mem/api.test.ts:1-160]().

Sources: [packages/core/test/mem/adapters.test.ts:1-175](), [packages/core/test/mem/sqlite-readonly.test.ts:1-196](), [packages/core/test/mem/api.test.ts:1-160]()

### CLI Integration Tests

- The `trellis mem` CLI entry point is tested for correct flag parsing, JSON output, and error handling [packages/cli/src/commands/mem.ts:40-116]().
- Phase slicing is verified by seeding Pi Agent sessions with task boundary events, confirming that brainstorm-phase extraction filters the dialogue correctly [packages/core/test/mem/api.test.ts:99-158]().

Sources: [packages/cli/src/commands/mem.ts:40-116](), [packages/core/test/mem/api.test.ts:99-158]()

---

# Summary

The Mem API provides a robust, platform-agnostic interface for accessing historic AI session dialogues, supporting powerful search and extraction including phase slicing. The `trellis mem` CLI wraps this core functionality into user-friendly commands.

The Task API consolidates task lifecycle management, providing reliable and centralized access to `task.json` data for active and archived workflows.

Together, these APIs enable Trellis to maintain an integrated memory and task view that bridges natural language workflows with precise code and file entities.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/inject-subagent-context.py](.claude/hooks/inject-subagent-context.py)
- [.codex/hooks/inject-subagent-context.py](.codex/hooks/inject-subagent-context.py)
- [.cursor/hooks/inject-subagent-context.py](.cursor/hooks/inject-subagent-context.py)
- [.trellis/scripts/common/task_context.py](.trellis/scripts/common/task_context.py)
- [.trellis/scripts/common/task_store.py](.trellis/scripts/common/task_store.py)
- [.trellis/scripts/common/workflow_phase.py](.trellis/scripts/common/workflow_phase.py)
- [.trellis/scripts/task.py](.trellis/scripts/task.py)
- [.trellis/spec/cli/backend/platform-integration.md](.trellis/spec/cli/backend/platform-integration.md)
- [.trellis/workflow.md](.trellis/workflow.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/feishu-group-qr.jpg](assets/feishu-group-qr.jpg)
- [assets/trellis-demo-zh.gif](assets/trellis-demo-zh.gif)
- [assets/trellis-demo.gif](assets/trellis-demo.gif)
- [assets/wx_link11.jpg](assets/wx_link11.jpg)
- [assets/wx_link6.jpg](assets/wx_link6.jpg)
- [assets/wx_link7.jpg](assets/wx_link7.jpg)
- [packages/cli/src/migrations/manifests/0.5.7.json](packages/cli/src/migrations/manifests/0.5.7.json)
- [packages/cli/src/migrations/manifests/0.6.5.json](packages/cli/src/migrations/manifests/0.6.5.json)
- [packages/cli/src/templates/shared-hooks/index.ts](packages/cli/src/templates/shared-hooks/index.ts)
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py](packages/cli/src/templates/shared-hooks/inject-subagent-context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_context.py](packages/cli/src/templates/trellis/scripts/common/task_context.py)
- [packages/cli/src/templates/trellis/scripts/common/task_store.py](packages/cli/src/templates/trellis/scripts/common/task_store.py)
- [packages/cli/src/templates/trellis/scripts/common/workflow_phase.py](packages/cli/src/templates/trellis/scripts/common/workflow_phase.py)
- [packages/cli/src/templates/trellis/scripts/task.py](packages/cli/src/templates/trellis/scripts/task.py)
- [packages/cli/src/templates/trellis/workflow.md](packages/cli/src/templates/trellis/workflow.md)
- [packages/cli/test/registry-invariants.test.ts](packages/cli/test/registry-invariants.test.ts)
- [packages/cli/test/regression.test.ts](packages/cli/test/regression.test.ts)
- [packages/cli/test/scripts/context-injection-limits.integration.test.ts](packages/cli/test/scripts/context-injection-limits.integration.test.ts)
- [packages/cli/test/templates/shared-hooks.test.ts](packages/cli/test/templates/shared-hooks.test.ts)
- [packages/cli/test/templates/trellis.test.ts](packages/cli/test/templates/trellis.test.ts)

</details>



This page defines the technical terms, abbreviations, and domain concepts used throughout the Trellis codebase. It serves as a reference for onboarding engineers to understand the mapping between conceptual terminology and the underlying implementation details, data flow, and key functions.

---

## Core System Concepts

### Spec (Specification)
A Spec is the centralized store of project-specific coding conventions, architectural rules, and quality guidelines. Specs are stored as Markdown documents in `.trellis/spec/` and are automatically injected into AI sessions to provide on-demand contextual instructions without manual repetition.

- **Implementation**: Specs are organized by package names and layered by concern (e.g., `backend`, `frontend`), and cross-package thinking guides under `guides/`.
- **Data Flow**: The `get_context.py` script extracts relevant specs dynamically for AI context injection.
- **Examples**:
  - `.trellis/spec/<package>/<layer>/index.md` contains linked detailed guidelines.
  - `.trellis/spec/guides/index.md` holds cross-layer engineering thinking guides.

Sources:  
- [packages/cli/src/templates/trellis/workflow.md:29-32]()  
- [README.md:43-43]()

---

### Task
The fundamental unit of work tracked by Trellis. Each Task corresponds to a dedicated directory under `.trellis/tasks/` named by a timestamp and slug, and contains a `task.json` metadata file along with supporting documents such as `prd.md` (product requirements), context JSONL files, and optional design or implementation plans.

- **State Management**: Tasks have status fields (`planning`, `in_progress`, `completed`) managed primarily by the `task.py` script.
- **Key Artifacts**: `task.json` holds metadata including branch info, base branch, scope, assignee, priority, and subtasks.
- **Lifecycle Operations**: Creating, starting, finishing, archiving, and modifying tasks are performed through commands implemented in `task.py` and further modularized in `task_store.py` and `task_context.py`.
- **Subtasks**: Task hierarchy (parent-child relationships) is tracked via explicit linking commands.
  
Sources:  
- [.trellis/scripts/task.py:1-24]()  
- [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190]()  
- [README.md:44-45]()  
- [packages/cli/src/templates/trellis/workflow.md:42-54]()

---

### Workspace Journal
A personal, developer-scoped record of AI sessions and interactions stored under `.trellis/workspace/<developer>/`. Journals preserve history across AI sessions to provide continued context and project memory.

- **File Structure**: The journal is split into chunked Markdown files like `journal-N.md` (max ~2000 lines) with automatic rollover to prevent size bloat.
- **Indexing**: An `index.md` tracks total session count, last active time, and available journals.
- **Usage**: Sessions recorded here improve AI contextual awareness over multiple turns and sessions to avoid repeating information.
  
Sources:  
- [README.md:45-46]()  
- [.trellis/workspace/taosu/index.md:1-13]()  
- [.trellis/workspace/taosu/index.md:19-27]()

---

### CLIAdapter
A Python abstraction layer that normalizes the interface of different AI coding platforms (like Claude Code, Cursor, Codex, etc.) for command construction, platform detection, and session identification.

- **Role**: Provides platform detection (`detect_platform`), runtime command construction (`build_run_command`), and utilities like session ID extraction from logs.
  
Sources:  
- [.trellis/spec/cli/backend/platform-integration.md:111-111]()

---

### Lifecycle Hook
Scripts triggered automatically by task lifecycle events such as `after_create`, `after_start`, or `before_finish`. These hooks enable automated behaviors during task transitions, such as updating journals or regenerating specs.

- **Configurable**: Hook execution is controlled via environment variables (`TRELLIS_HOOKS`, `TRELLIS_DISABLE_HOOKS`) to allow early opt-out.
- **Locations**: Hook scripts reside under `.trellis/scripts/` or platform hook directories.

Sources:  
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:43-44]()  
- [.trellis/workspace/taosu/journal-3.md:56-61]()

---

### Managed Path
A designation for files and directories under Trellis control that are automatically created, updated, or cleaned by commands like `trellis update`. Examples include `.trellis/tasks/`, `.trellis/spec/`, and platform configuration directories like `.claude/`, `.cursor/`, and `.codex/`.

- **Enforcement**: Trellis skips modifying protected user paths such as source code, while maintaining full control over managed directories.
  
Sources:  
- [packages/cli/src/configurators/index.js:28-28]()

---

### Migration Manifest
A versioned JSON manifest describing file changes, hash updates, and config transformations to apply during a `trellis update` operation.

- **Purpose**: Ensure backward compatibility and automatic upgrade of Trellis-controlled files when tool versions change.
- **Format**: Declarative, detailing paths to add, modify, or delete with associated hashes.
  
Sources:  
- [packages/cli/src/migrations/manifests/0.5.7.json:1-1]()

---

### Workflow State
A per-turn status breadcrumb automatically injected into AI prompts, indicating the current task phase.

- **Phases**: no_task, task_error, planning, in_progress, completed.
- **Gating**: Controls AI behavior and enforces workflow correctness.
- **Single Source of Truth (SoT)**: Defined centrally in `.trellis/workflow.md` inside `[workflow-state:STATUS]` blocks and parsed by injection hooks.

Sources:  
- [.trellis/workspace/taosu/journal-5.md:10-18]()  
- [packages/cli/src/templates/trellis/workflow.md:102-140]()  
- [.trellis/scripts/task.py:83-169]()

---

### Agent Skills
Small, versioned, and shareable code units that embody AI capabilities such as planning, brainstorming, code review, or spec updating.

- **Location**: Most skills are stored under `.agents/skills/`.
- **Distribution**: Bundled with the CLI and replicated into platform directories.

Sources:  
- [.trellis/workspace/taosu/journal-4.md:90-100]()

---

### Bootstrap Task
The initial task created during the `trellis init` process that helps onboard the AI with starter requirements and context bridging the gap between "no prior context" and structured workflows.

Sources:  
- [.trellis/workspace/taosu/journal-5.md:124-124]()

---

### Neutral Resolver
A special placeholder resolution strategy in the template system producing content byte-identical across multiple platforms, ensuring perfect file parity for shared scripts like `{{CMD_REF}}`.

Sources:  
- [.trellis/workspace/taosu/journal-5.md:151-151]()

---

### Python Candidates
A prioritized list of potential Python binaries(`python`, `python3`, `py -3`) that the CLI attempts to find and use during initialization for hooking and script execution.

Sources:  
- [packages/cli/src/commands/init.ts:174-177]()

---

### Protected Paths
A whitelist of filepaths and directories (`tasks/`, `spec/`, `.trellis/`) that `trellis update` will not modify or delete to protect user data and code.

Sources:  
- [packages/cli/src/constants/paths.js:10-10]()

---

## Important Environment Variables

| Variable | Purpose | Notes |
|---|---|---|
| `TRELLIS_HOOKS` | Enable or disable Trellis lifecycle hooks | If set to `0`, hooks return early without action. |
| `TRELLIS_DISABLE_HOOKS` | Alternative flag to disable hooks | When set to `1`, performs early return. |

Sources:  
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:103-103]()

---

## System Architecture Diagrams

### Diagram: Natural Language Space to Code Entity Space — Context Injection in AI Sessions

This flow illustrates how a high-level user command like "start a task" drives context injection into AI platform sessions to guide AI agents with current workflow state and relevant specs.

```mermaid
graph TD
  User["User Intent: 'trellis task start'"] -->|"calls"| TaskPy["task.py (cmd_start)"]
  TaskPy -->|"invokes"| SetActive["set_active_task()"]
  SetActive -->|"writes"| RuntimeSession[".trellis/.runtime/sessions/<session_id>"]

  subgraph "Context Detection and Injection"
    InjectWorkflow["inject-workflow-state.py Hook"]
    ResolveActive["resolve_active_task()"]
    TaskJson["task.json (current task)"]
    WorkflowMd["workflow.md [workflow-state:*] blocks"]
  end

  InjectWorkflow --> ResolveActive
  ResolveActive --> RuntimeSession
  ResolveActive --> TaskJson
  InjectWorkflow --> WorkflowMd
  InjectWorkflow -->|"emits"| AISession["AI Platform Prompt"]

  style TaskPy stroke-width:2px
  style InjectWorkflow stroke-width:2px
```

Sources:  
- [.trellis/scripts/task.py:83-169]()  
- [packages/cli/src/templates/trellis/workflow.md:102-140]()  
- [.trellis/workspace/taosu/journal-5.md:10-18]()

---

### Diagram: Natural Language Space to Code Entity Space — Platform Integration Layer and CLI Adapter

This diagram maps from user commands and configuration metadata through the Trellis CLI init/update pipeline to platform directories, showing how `CLIAdapter` normalizes interactions with target AI coding platforms.

```mermaid
graph LR
  subgraph "Registry and Config"
    AITOOLS["AI_TOOLS (src/types/ai-tools.ts)"]
    PLATFUNCS["PLATFORM_FUNCTIONS (src/configurators/index.ts)"]
    COMMON_UTILS["Shared Configurator Utilities (shared.ts)"]
  end

  subgraph "CLI Runtime Layer"
    InitCmd["trellis init (src/commands/init.ts)"]
    PlatformConfig["configurePlatform()"]
    CLIAdapter["CLIAdapter (Python abstraction)"]
  end

  subgraph "Output Directories"
    ClaudeDir[".claude/ directory"]
    CursorDir[".cursor/ directory"]
    CodexDir[".codex/ directory"]
    GeminiDir[".gemini/ directory"]
    PiDir[".pi/ directory"]
  end

  InitCmd -->|"reads"| AITOOLS
  InitCmd -->|"calls"| PlatformConfig
  PlatformConfig -->|"writes"| ClaudeDir
  PlatformConfig -->|"writes"| CursorDir
  PlatformConfig -->|"writes"| CodexDir
  PlatformConfig -->|"writes"| GeminiDir
  PlatformConfig -->|"writes"| PiDir

  AISessions["AI Platform Sessions"] -->|"normalized by"| CLIAdapter
```

Sources:  
- [packages/cli/src/commands/init.ts:8-15]()  
- [packages/cli/src/types/ai-tools.ts:11-12]()  
- [.trellis/spec/cli/backend/platform-integration.md:9-16]()

---

## Key Functions & Classes Reference

### CLIAdapter (Python)
- **Location**: `.trellis/spec/cli/backend/platform-integration.md` (line ~111)
- **Description**: Provides platform-agnostic interfaces to detect the environment, build run commands for AI platforms, and parse session identifiers from logs.
- **Usage**: Used internally by platform integrations and CLI commands to abstract differences between AI hosts.

---

### `_configure_stream` (Python)
- **Location**: `packages/cli/test/regression.test.ts` (lines 82-142)
- **Description**: Function that fixes stdout and stderr encoding issues on Windows by checking if streams support `reconfigure` or `detach` methods. Ensures Unicode outputs work properly in Python hooks.
- **Significance**: Centralizes encoding fixes to avoid diverse hacks in platform hook scripts.

---

### `cmd_create` (Python)
- **Location**: `.trellis/scripts/task.py` and `common.task_store.py` (around lines 60-70)
- **Description**: Creates a new task directory and state files (including `task.json` and seeded JSONL context manifests). Validates inputs such as package and slug names.
- **Workflow**: Called via CLI to create a structured empty task ready for planning and work.

---

### `cmd_start` / `_record_start_state` (Python)
- **Location**: `.trellis/scripts/task.py` (lines 83-171)
- **Description**: Starts a task by setting it as the active task, flipping its status from `planning` to `in_progress`, and recording the current Git branch.
- **Details**: Ignores broken `task.json` files gracefully; warns if the branch conflicts with the PR base branch.

---

### `run_task_hooks` (Python)
- **Location**: `.trellis/scripts/task.py` and `common.task_utils.py`
- **Description**: Runs lifecycle hooks associated with task events like after creation, start, or finish by executing configured scripts.
- **Config**: Hooks are configured in YAML and implemented as Python scripts or platform-specific hook scripts.

---

## Terminology Table

| Term | Definition | Locations / Key Files |
|---|---|---|
| **Agent** | An AI sub-agent specializing in part of the workflow: implement, check, or research | `.trellis/scripts/inject-subagent-context.py` [various] |
| **Active Task** | The current task flagged for the AI session's focus, persisted in `.trellis/.runtime/sessions/` | `.trellis/scripts/task.py:171-189` |
| **PRD (Product Requirements Document)** | Markdown file (`prd.md`) containing user requirements and rationale for the task | In each `.trellis/tasks/<task>/` |
| **JSONL Context Manifests** | Line-delimited JSON files specifying context entries for AI sub-agents (e.g. `implement.jsonl`, `check.jsonl`) | `.trellis/tasks/<task>/implement.jsonl` and `.check.jsonl` |
| **Workflow.md** | Markdown file centralizing the AI workflow states and progress tags used as a single source of truth (SoT) | `.trellis/workflow.md` |
| **Session Log** | AI interaction logs stored in `.trellis/workspace/<developer>/journal-N.md` | `.trellis/workspace/` |
| **Spec Injection** | Automated inclusion of spec content into AI sessions via hooks or skills | `.trellis/spec/`, hooks scripts |
| **Subtask** | Child task linked to a parent task for hierarchy and progress tracking | Managed via CLI commands `add-subtask` and `remove-subtask` |

---

# Summary

This glossary captures the essential vocabulary, architecture, and code implementation points fundamental to understanding Trellis’s engineering framework. It bridges the user-facing domain concepts like Task, Spec, Workflow State, and Agent with the actual code files, classes, and functions that implement these concepts.

By referencing the key source files provided, any new engineer can locate where each concept is instantiated, manipulated, or described, speeding up deep comprehension and productive contributions.

---

# Sources

- [README.md:39-89]()  
- [.trellis/scripts/task.py:1-189]()  
- [packages/cli/src/templates/trellis/workflow.md:1-138]()  
- [packages/cli/src/templates/trellis/scripts/common/task_store.py:1-190]()  
- [packages/cli/src/templates/shared-hooks/inject-subagent-context.py:1-188]()  
- [.trellis/spec/cli/backend/platform-integration.md:1-80]()  
- [packages/cli/src/commands/init.ts:170-180]()  
- [packages/cli/src/types/ai-tools.ts:10-15]()  
- [.trellis/workspace/taosu/index.md:1-27]()  
- [.trellis/workspace/taosu/journal-3.md:56-178]()  
- [.trellis/workspace/taosu/journal-4.md:90-100]()  
- [.trellis/workspace/taosu/journal-5.md:10-18]()  
- [packages/cli/test/regression.test.ts:82-142]()