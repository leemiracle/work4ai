<!-- source: DeepWiki mcp.deepwiki.com · repo mindfold-ai/Trellis · page 1 Overview · fetched 2026-11-13 -->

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

