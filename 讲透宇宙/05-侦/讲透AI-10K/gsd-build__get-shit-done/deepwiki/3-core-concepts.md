<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.zh-CN.md](README.zh-CN.md)
- [commands/gsd/discuss-phase.md](commands/gsd/discuss-phase.md)
- [commands/gsd/execute-phase.md](commands/gsd/execute-phase.md)
- [commands/gsd/plan-phase.md](commands/gsd/plan-phase.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [docs/pt-BR/COMMANDS.md](docs/pt-BR/COMMANDS.md)
- [docs/pt-BR/USER-GUIDE.md](docs/pt-BR/USER-GUIDE.md)
- [docs/zh-CN/README.md](docs/zh-CN/README.md)
- [docs/zh-CN/USER-GUIDE.md](docs/zh-CN/USER-GUIDE.md)
- [get-shit-done/references/planning-config.md](get-shit-done/references/planning-config.md)
- [get-shit-done/templates/context.md](get-shit-done/templates/context.md)
- [get-shit-done/workflows/complete-milestone.md](get-shit-done/workflows/complete-milestone.md)
- [get-shit-done/workflows/discuss-phase.md](get-shit-done/workflows/discuss-phase.md)
- [get-shit-done/workflows/execute-phase.md](get-shit-done/workflows/execute-phase.md)
- [get-shit-done/workflows/execute-plan.md](get-shit-done/workflows/execute-plan.md)
- [get-shit-done/workflows/plan-phase.md](get-shit-done/workflows/plan-phase.md)
- [get-shit-done/workflows/progress.md](get-shit-done/workflows/progress.md)
- [get-shit-done/workflows/quick.md](get-shit-done/workflows/quick.md)
- [get-shit-done/workflows/resume-project.md](get-shit-done/workflows/resume-project.md)
- [get-shit-done/workflows/transition.md](get-shit-done/workflows/transition.md)

</details>



This document introduces the fundamental architectural concepts and design patterns that underpin the GSD system. It covers the file-based architecture, multi-runtime adaptation strategy, phase-based development workflow, agent orchestration patterns, and core artifact types. These concepts form the foundation for understanding how GSD manages AI-driven development projects across multiple runtimes while maintaining clean context windows and preventing context rot. [README.md:7-10]()

For detailed information about specific topics:
- **[Project Structure](#3.1)** — Document the `.planning/` directory structure, purpose of each file and subdirectory, and artifact organization
- **[Development Lifecycle](#3.2)** — Explain the complete project lifecycle from initialization through milestone completion, including the discuss→plan→execute→verify cycle
- **[Phases and Milestones](#3.3)** — Explain phases, milestones, phase numbering (including decimal phases), and milestone archiving
- **[State Management](#3.4)** — Explain `STATE.md` purpose, structure, frontmatter synchronization, and how state is updated throughout workflows
- **[Agents and Orchestration](#3.5)** — Explain the thin orchestrator pattern, agent specialization, context management, and the five core agents
- **[Context Engineering](#3.6)** — Explain how GSD manages AI context windows, context budgets, file-based context passing, and preventing context rot
- **[Requirements Traceability](#3.7)** — Explain how requirements flow from `REQUIREMENTS.md` through plans to verification, including must-haves and goal-backward methodology

---

## File-Based Architecture

GSD uses a **file-based state management system** where all project state, planning artifacts, and execution results are persisted as structured Markdown files with YAML frontmatter. This architecture eliminates the need for databases, enables version control integration, and allows both AI agents and humans to read and modify project state directly. [docs/ARCHITECTURE.md:85-92]()

The system maintains project state across three storage tiers:

1. **Global Installation** (e.g., `~/.claude/`) — Shared workflows, agent definitions, templates, and reference documentation. [docs/ARCHITECTURE.md:112-115]()
2. **Project Root** (`.planning/`) — All project-specific artifacts, state, and configuration. [docs/ARCHITECTURE.md:61-65]()
3. **Local Experiments** (`.planning/spikes/`, `.planning/sketches/`) — Rapid feasibility and UI prototypes created via `/gsd:spike` and `/gsd:sketch`. [docs/COMMANDS.md:28-28]()

Sources: [docs/ARCHITECTURE.md:61-92](), [docs/COMMANDS.md:28-28]()

---

## Multi-Runtime Adaptation Strategy

GSD implements a **write-once, deploy-everywhere** architecture that supports 15+ AI coding runtimes. The system applies runtime-specific transformations during installation to adapt universal formats to each runtime's conventions, such as converting commands into "Skills" for modern Claude Code, Qwen, and Codex versions. [README.md:7-8](), [README.md:137-137](), [docs/ARCHITECTURE.md:112-120]()

### Supported Runtimes and Namespacing

V1.40 introduced **Namespace Meta-Skills** to reduce the token cost of eager skill-listing. Instead of listing 86+ commands, the system presents 6 namespace routers, which then route to concrete sub-skills. [docs/COMMANDS.md:17-30](), [docs/USER-GUIDE.md:37-50]()

| Runtime | Primary Command Format | Example |
|---------|-----------------------|---------|
| **Claude Code / Windsurf / Trae** | Hyphen form | `/gsd-new-project` [docs/COMMANDS.md:9-9]() |
| **Gemini CLI** | Colon form (Namespaced) | `/gsd:new-project` [docs/COMMANDS.md:10-10]() |
| **Codex** | Dollar sign prefix | `$gsd-new-project` [docs/COMMANDS.md:11-11]() |

Sources: [README.md:7-137](), [docs/ARCHITECTURE.md:112-120](), [docs/COMMANDS.md:9-30](), [docs/USER-GUIDE.md:37-50]()

---

## The `.planning/` Directory

The `.planning/` directory is the central storage location for all GSD project artifacts. This directory structure is created during project initialization via `/gsd:new-project` and evolves throughout the project lifecycle. [docs/COMMANDS.md:36-46]()

### Core Project Artifacts

| Category | Purpose | Primary Files |
|----------|---------|--------------|
| **Foundation** | Project vision, requirements, roadmap, current state | `PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md` [docs/COMMANDS.md:45-45]() |
| **Phase Artifacts** | Discussion context, phase research, execution plans | `{phase}-CONTEXT.md`, `{phase}-RESEARCH.md`, `{phase}-{N}-PLAN.md` [docs/COMMANDS.md:103-158]() |
| **Verification** | Execution results, reviews, and UAT results | `{phase}-{N}-SUMMARY.md`, `VERIFICATION.md`, `REVIEW.md` [docs/COMMANDS.md:167-211]() |
| **Configuration** | Project-specific settings and model profiles | `config.json` [docs/CONFIGURATION.md:9-9]() |

Sources: [docs/COMMANDS.md:36-211](), [docs/ARCHITECTURE.md:61-65](), [docs/CONFIGURATION.md:9-9]()

---

## Phase-Based Development Workflow

GSD enforces a strict **four-stage workflow** for each phase: **Discuss → Plan → Execute → Verify**. This structure ensures that implementation decisions are captured before planning, plans are validated before execution, and work is verified before moving forward. [docs/USER-GUIDE.md:54-56]()

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> Discuss: "/gsd:discuss-phase"
    Discuss --> Plan: "CONTEXT.md created"
    Plan --> Execute: "PLAN.md files ready"
    Execute --> Verify: "SUMMARY.md files complete"
    Verify --> PhaseComplete: "All goals verified"
    Verify --> Plan: "Gaps found (Fix plans generated)"
    PhaseComplete --> [*]
```

### Stage Responsibilities

| Stage | Command | Primary Output |
|-------|---------|---------------|
| **Discuss** | `/gsd:discuss-phase` | `{phase}-CONTEXT.md` [docs/COMMANDS.md:103-103]() |
| **Plan** | `/gsd:plan-phase` | `{phase}-RESEARCH.md`, `{phase}-{N}-PLAN.md` [docs/COMMANDS.md:158-158]() |
| **Execute** | `/gsd:execute-phase` | `{phase}-{N}-SUMMARY.md` [docs/USER-GUIDE.md:184-184]() |
| **Verify** | `/gsd:verify-work` | `VERIFICATION.md` [docs/USER-GUIDE.md:179-180]() |

Sources: [docs/USER-GUIDE.md:54-184](), [docs/COMMANDS.md:103-158]()

---

## Thin Orchestrator Pattern

GSD uses a **thin orchestrator architecture** where command workflows (like `get-shit-done/workflows/*.md`) maintain minimal context and spawn specialized subagents with fresh context windows for heavy operations. [docs/ARCHITECTURE.md:76-83](), [get-shit-done/workflows/execute-phase.md:2-7]()

### Agent Specialization

```mermaid
graph TB
    subgraph "Agent Types"
        Researcher["gsd-phase-researcher"]
        Planner["gsd-planner"]
        Checker["gsd-plan-checker"]
        Executor["gsd-executor"]
        Verifier["gsd-verifier"]
    end
    
    subgraph "Core Responsibilities"
        ResearchCap["Domain investigation<br/>Stack & Pitfalls"]
        PlanCap["Task breakdown<br/>Dependency waves"]
        CheckCap["9-dimension validation<br/>Validation criteria"]
        ExecCap["Atomic commits<br/>Task implementation"]
        VerifyCap["Goal-backward checks<br/>Gap analysis"]
    end
    
    Researcher --> ResearchCap
    Planner --> PlanCap
    Checker --> CheckCap
    Executor --> ExecCap
    Verifier --> VerifyCap
```

Sources: [docs/ARCHITECTURE.md:44-59](), [docs/ARCHITECTURE.md:76-83](), [docs/FEATURES.md:9-32](), [get-shit-done/workflows/execute-phase.md:33-49]()

---

## Context Engineering

GSD implements strict **context management patterns** to prevent "context rot" — the quality degradation that occurs as AI agents fill their context windows. [README.md:9-10]()

**Key Strategies:**
- **Fresh Contexts:** Subagents are spawned with clean context windows (up to 200K or 1M tokens) for each plan or phase. [docs/ARCHITECTURE.md:72-75](), [get-shit-done/workflows/execute-phase.md:111-115]()
- **File-Based Passing:** Orchestrators pass context through artifacts in `.planning/` rather than large prompt injections. [docs/ARCHITECTURE.md:26-30]()
- **Namespace Routing:** Reduces cold-start system-prompt overhead from ~2,150 tokens to ~120 tokens. [docs/COMMANDS.md:19-19]()

Sources: [README.md:9-10](), [docs/ARCHITECTURE.md:72-83](), [docs/COMMANDS.md:19-19](), [get-shit-done/workflows/execute-phase.md:111-121]()

---

## GSD SDK and Tools

The system relies on a dual-layer toolset: `gsd-tools.cjs` for legacy CLI operations and the `@gsd-build/sdk` for programmatic access and event-driven orchestration. [docs/ARCHITECTURE.md:55-59](), [docs/FEATURES.md:77-77]()

### Code-to-System Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        SDK["sdk/src/query/"]
        ToolsCLI["bin/gsd-tools.cjs"]
        Workflow["get-shit-done/workflows/"]
        Config["docs/CONFIGURATION.md"]
    end

    subgraph "Natural Language Space"
        StateMgt["State Management"]
        ProjInit["Project Initialization"]
        Orchestration["Agent Orchestration"]
        RuntimeConfig["System Configuration"]
    end

    SDK --> StateMgt
    ToolsCLI --> ProjInit
    Workflow --> Orchestration
    Config --> RuntimeConfig
```

Sources: [docs/ARCHITECTURE.md:55-66](), [docs/FEATURES.md:77-77](), [get-shit-done/workflows/execute-phase.md:68-71](), [docs/CONFIGURATION.md:11-128]()

---

## Interactive Management

For power users, GSD provides an interactive management layer. This allows for managing multiple phases, monitoring blockers, and tracking metrics through the `STATE.md` and `config.json` artifacts. [docs/CONFIGURATION.md:9-14](), [docs/FEATURES.md:90-90]()

### Manager Dashboard
The dashboard provides a real-time view of phase statuses, blockers, and metrics stored in `STATE.md`. [docs/FEATURES.md:69-69]()

Sources: [docs/CONFIGURATION.md:9-14](), [docs/FEATURES.md:69-90]()

---

