<!-- source: DeepWiki mcp.deepwiki.com · repo Fission-AI/OpenSpec · page 3 OPSX Workflow System · fetched 2026-11-19 -->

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

