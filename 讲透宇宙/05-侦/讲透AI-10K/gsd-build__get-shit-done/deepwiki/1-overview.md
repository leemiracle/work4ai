<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/curious-bears-zip.md](.changeset/curious-bears-zip.md)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTEXT.md](CONTEXT.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/INVENTORY-MANIFEST.json](docs/INVENTORY-MANIFEST.json)
- [docs/INVENTORY.md](docs/INVENTORY.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.39.0-rc.4.md](docs/RELEASE-v1.39.0-rc.4.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [docs/pt-BR/COMMANDS.md](docs/pt-BR/COMMANDS.md)
- [docs/pt-BR/USER-GUIDE.md](docs/pt-BR/USER-GUIDE.md)
- [docs/zh-CN/README.md](docs/zh-CN/README.md)
- [docs/zh-CN/USER-GUIDE.md](docs/zh-CN/USER-GUIDE.md)
- [get-shit-done/bin/lib/project-root.generated.cjs](get-shit-done/bin/lib/project-root.generated.cjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [sdk/package.json](sdk/package.json)
- [sdk/scripts/check-project-root-fresh.mjs](sdk/scripts/check-project-root-fresh.mjs)
- [sdk/scripts/gen-project-root.mjs](sdk/scripts/gen-project-root.mjs)
- [sdk/scripts/gen-state-document.ts](sdk/scripts/gen-state-document.ts)
- [tests/workflow-shell-pinning.test.cjs](tests/workflow-shell-pinning.test.cjs)

</details>



## Purpose and Scope

This document introduces GSD (Get Shit Done), explaining what it is, its core purpose (AI-driven spec-driven development), and its high-level architecture. GSD provides a structured context engineering layer for AI coding assistants, moving away from unstructured "vibecoding" toward reliable, verifiable engineering processes. This overview provides the conceptual foundation for understanding the system's components and data flow.

---

## What is GSD?

GSD (Get Shit Done) is a **meta-prompting, context engineering, and spec-driven development system** for AI runtimes like Claude Code, OpenCode, Gemini, and Codex [package.json:1-4](). It is distributed as an npm package (`get-shit-done-cc`) and supports a wide array of AI runtimes, including Claude Code, OpenCode, Gemini CLI, Kilo, Codex, Copilot, Cursor, Windsurf, Antigravity, Trae, Qwen Code, Cline, and Augment [README.md:7-8]().

The system solves **context rot** — the quality degradation that occurs as AI models fill their context windows — by using a thin orchestrator pattern that spawns specialized agents with fresh contexts for specific tasks [README.md:9-10](). All project state is persisted in structured Markdown files with YAML frontmatter, creating a file-based architecture that is both human-readable and machine-processable [README.md:174-178]().

**Sources:** [package.json:1-52](), [README.md:1-100]()

---

## Core Features

| Feature | Description |
|---------|-------------|
| **Multi-Runtime Support** | Single codebase deploys to 15+ AI runtimes via a transformation engine [README.md:131-137]() |
| **Phase-Based Workflow** | Strict discuss → plan → execute → verify lifecycle [README.md:71-118]() |
| **Thin Orchestrator Pattern** | Lean coordinators spawn specialized agents with fresh 200k+ token contexts [ARCHITECTURE.md:72-75]() |
| **File-Based State** | All state persisted in `.planning/` directory with structured Markdown/JSON [ARCHITECTURE.md:84-90]() |
| **Atomic Git Commits** | One commit per task with standardized messages for traceable history [ARCHITECTURE.md:102]() |
| **Agent Specialization** | Dedicated agents for planning, execution, research, checking, verification [ARCHITECTURE.md:133-142]() |
| **Context Engineering** | Controlled context budgets and prompt thinning prevent degradation [CHANGELOG.md:137-138]() |
| **Nyquist Validation** | Test coverage mapping during research to ensure falsifiable requirements [USER-GUIDE.md:113-126]() |
| **Namespace Meta-Skills** | Hierarchical routing (v1.41+) reduces cold-start overhead from ~2,150 to ~120 tokens [CHANGELOG.md:26-32]() |
| **Headless SDK** | TypeScript SDK (`@gsd-build/sdk`) for autonomous project execution [package.json:7-8]() |

**Sources:** [README.md:50-78](), [CHANGELOG.md:1-130](), [ARCHITECTURE.md:1-150](), [USER-GUIDE.md:23-150]()

---

## System Architecture

### Distribution and Installation

The system is distributed as an npm package that users install via `npx get-shit-done-cc@latest` [package.json:5-7](). The `bin/install.js` script detects the user's AI runtime environment and transforms the source definitions (commands, agents, workflows, hooks) to match that runtime's expected format [README.md:131-137](). v1.41 introduces a `--minimal` install flag (alias `--core-only`) that writes only core skills to further reduce system-prompt overhead [CHANGELOG.md:43-48]().

**Installation Entry Point Diagram**

```mermaid
graph TB
    subgraph "npm_Distribution"
        [package.json]
        ["bin/install.js"]
    end
    
    subgraph "Source_Definitions"
        ["commands/gsd/*.md"]
        ["agents/*.md"]
        ["get-shit-done/workflows/*.md"]
        ["hooks/dist/*.js"]
    end
    
    subgraph "Runtime_Targets"
        ["~/.claude/skills/"]
        ["~/.config/opencode/"]
        ["~/.gemini/"]
        ["~/.codex/skills/"]
        ["~/.github/copilot-instructions.md"]
        ["~/.cursor/"]
        ["~/.windsurf/"]
        ["~/.trae/"]
    end
    
    [package.json] --> ["bin/install.js"]
    ["commands/gsd/*.md"] --> ["bin/install.js"]
    ["agents/*.md"] --> ["bin/install.js"]
    ["get-shit-done/workflows/*.md"] --> ["bin/install.js"]
    ["hooks/dist/*.js"] --> ["bin/install.js"]
    
    ["bin/install.js"] --> ["~/.claude/skills/"]
    ["bin/install.js"] --> ["~/.config/opencode/"]
    ["bin/install.js"] --> ["~/.gemini/"]
    ["bin/install.js"] --> ["~/.codex/skills/"]
    ["bin/install.js"] --> ["~/.github/copilot-instructions.md"]
    ["bin/install.js"] --> ["~/.cursor/"]
    ["bin/install.js"] --> ["~/.windsurf/"]
    ["bin/install.js"] --> ["~/.trae/"]
```

**Sources:** [package.json:1-52](), [CHANGELOG.md:11-15](), [README.md:131-142]()

---

### Command Interface Layer

Users interact with GSD through **slash commands** (e.g., `/gsd-new-project`, `/gsd-plan-phase`). v1.41 implements a two-stage hierarchical routing system using six **namespace meta-skills** (e.g., `gsd:workflow`, `gsd:project`) to keep the initial token cost low while keeping the full command surface invocable [CHANGELOG.md:26-32]().

**Command-to-Workflow Mapping**

```mermaid
graph TB
    subgraph "User_Interface"
        ["/gsd-plan-phase"]
    end
    
    subgraph "Command_Layer"
        ["commands/gsd/plan-phase.md"]
        ["commands/gsd/ns-workflow.md"]
    end
    
    subgraph "Workflow_Layer"
        ["get-shit-done/workflows/plan-phase.md"]
    end
    
    subgraph "Agent_Layer"
        ["gsd-planner"]
        ["gsd-plan-checker"]
        ["gsd-phase-researcher"]
    end
    
    subgraph "Utility_Layer"
        ["gsd-sdk_query"]
        ["gsd-tools.cjs"]
    end
    
    ["/gsd-plan-phase"] --> ["commands/gsd/plan-phase.md"]
    ["commands/gsd/ns-workflow.md"] -- "routes to" --> ["commands/gsd/plan-phase.md"]
    ["commands/gsd/plan-phase.md"] --> ["get-shit-done/workflows/plan-phase.md"]
    ["get-shit-done/workflows/plan-phase.md"] -- "dispatch" --> ["gsd-planner"]
    ["get-shit-done/workflows/plan-phase.md"] -- "dispatch" --> ["gsd-plan-checker"]
    ["get-shit-done/workflows/plan-phase.md"] -- "dispatch" --> ["gsd-phase-researcher"]
    ["get-shit-done/workflows/plan-phase.md"] -- "init/refresh" --> ["gsd-sdk_query"]
    ["get-shit-done/workflows/plan-phase.md"] -- "legacy_ops" --> ["gsd-tools.cjs"]
```

**Sources:** [ARCHITECTURE.md:31-66](), [CHANGELOG.md:26-32](), [docs/COMMANDS.md:17-30]()

---

### Agent Orchestration Pattern

GSD uses a **thin orchestrator pattern** where lean coordinators spawn specialized agents with fresh contexts [ARCHITECTURE.md:76-82](). This eliminates context rot by ensuring no single agent fills its context window with accumulated implementation details.

**Specialized Agent Inventory**

| Agent Name | Primary Responsibility | Source |
|------------|------------------------|--------|
| `gsd-planner` | Creates executable phase plans with task breakdown and goal-backward verification | [docs/INVENTORY.md:25]() |
| `gsd-plan-checker` | Verifies plans achieve phase goals via 8 verification dimensions | [docs/INVENTORY.md:28]() |
| `gsd-executor` | Executes GSD plans with atomic commits and deviation handling | [docs/INVENTORY.md:27]() |
| `gsd-verifier` | Verifies phase goal achievement through goal-backward analysis | [docs/INVENTORY.md:31]() |
| `gsd-debugger` | Investigates bugs using scientific method with persistent state | [docs/INVENTORY.md:35]() |
| `gsd-code-reviewer` | Analyzes source files for bugs and quality; produces REVIEW.md | [docs/INVENTORY.md:42]() |

**Sources:** [ARCHITECTURE.md:49-53](), [docs/INVENTORY.md:13-55](), [CHANGELOG.md:45-53]()

---

### File-Based State Architecture

All GSD state is persisted in the `.planning/` directory using structured Markdown files with YAML frontmatter [ARCHITECTURE.md:84-90](). This creates a human-readable, version-controlled record of project state that survives AI context resets.

**Project Artifact Structure**

```mermaid
graph TB
    subgraph "Planning_Foundation"
        ["PROJECT.md"]
        ["REQUIREMENTS.md"]
        ["ROADMAP.md"]
        ["STATE.md"]
    end
    
    subgraph "Phase_Artifacts"
        ["N-CONTEXT.md"]
        ["N-RESEARCH.md"]
        ["N-M-PLAN.md"]
        ["N-M-SUMMARY.md"]
        ["N-VERIFICATION.md"]
    end
    
    ["PROJECT.md"] --> ["REQUIREMENTS.md"]
    ["REQUIREMENTS.md"] --> ["ROADMAP.md"]
    ["ROADMAP.md"] --> ["N-CONTEXT.md"]
    ["N-CONTEXT.md"] --> ["N-RESEARCH.md"]
    ["N-RESEARCH.md"] --> ["N-M-PLAN.md"]
    ["N-M-PLAN.md"] --> ["N-M-SUMMARY.md"]
    ["N-M-SUMMARY.md"] --> ["N-VERIFICATION.md"]
```

**Sources:** [ARCHITECTURE.md:62-66](), [docs/CONFIGURATION.md:9-10](), [USER-GUIDE.md:88-93]()

---

### Utility Stack

GSD provides a modern TypeScript SDK (`@gsd-build/sdk`) and a centralized CLI utility (`gsd-tools.cjs`) that workflows and agents use for deterministic operations [ARCHITECTURE.md:56-59](). These tools bridge the gap between Natural Language prompts and the local filesystem/environment.

**Utility Command Categories**

| Category | Tools | Source |
|----------|-------|--------|
| **State Management** | `gsd-tools state update`, `gsd-sdk query init` | [ARCHITECTURE.md:57, 80]() |
| **Verification** | `gsd-tools validate context`, `gsd-health --context` | [CHANGELOG.md:33-36]() |
| **Code Intelligence** | `gsd-tools map-codebase`, `gsd-tools graphify` | [CHANGELOG.md:71, 81]() |
| **Phase Operations** | `gsd-tools phase add`, `gsd-tools roadmap get-phase` | [CHANGELOG.md:13, 22]() |

**Sources:** [ARCHITECTURE.md:56-59](), [CHANGELOG.md:13-81](), [docs/CONFIGURATION.md:140-150]()

---

## How Components Fit Together

**End-to-End Workflow Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant Orchestrator as "Workflow Orchestrator"
    participant SDK as "@gsd-build/sdk"
    participant Agent as "Specialized Agent"
    participant Disk as ".planning/ State"
    
    User->>Orchestrator: /gsd-plan-phase 1
    Orchestrator->>SDK: query init.plan-phase
    SDK->>Disk: Read PROJECT.md, ROADMAP.md, CONTEXT.md
    Disk-->>SDK: YAML Frontmatter & Content
    SDK-->>Orchestrator: Injected Context Block
    
    Orchestrator->>Agent: Spawn gsd-phase-researcher
    Agent->>Disk: Write 1-RESEARCH.md
    
    Orchestrator->>Agent: Spawn gsd-planner
    Agent->>Disk: Read 1-RESEARCH.md
    Agent->>Disk: Write 1-1-PLAN.md
    
    Orchestrator->>Agent: Spawn gsd-plan-checker
    Agent-->>Orchestrator: PASS (Verification Dimensions)
    
    Orchestrator->>User: Display Plan & Request Approval
```

**Sources:** [USER-GUIDE.md:134-164](), [ARCHITECTURE.md:31-66](), [CHANGELOG.md:26-32]()

---

