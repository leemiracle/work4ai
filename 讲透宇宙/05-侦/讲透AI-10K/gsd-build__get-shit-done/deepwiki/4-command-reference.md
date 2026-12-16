<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 4 Command Reference · fetched 2026-11-19 -->

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/sturdy-moles-bark.md](.changeset/sturdy-moles-bark.md)
- [commands/gsd/help.md](commands/gsd/help.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/COMMANDS.md](docs/COMMANDS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/README.md](docs/README.md)
- [docs/RELEASE-v1.42.1.md](docs/RELEASE-v1.42.1.md)
- [docs/RELEASE-v1.42.3.md](docs/RELEASE-v1.42.3.md)
- [docs/USER-GUIDE.md](docs/USER-GUIDE.md)
- [get-shit-done/workflows/help/modes/brief.md](get-shit-done/workflows/help/modes/brief.md)
- [get-shit-done/workflows/help/modes/default.md](get-shit-done/workflows/help/modes/default.md)
- [get-shit-done/workflows/help/modes/full.md](get-shit-done/workflows/help/modes/full.md)
- [get-shit-done/workflows/help/modes/topic.md](get-shit-done/workflows/help/modes/topic.md)
- [tests/bug-2836-audit-open-summary-uat-drift.test.cjs](tests/bug-2836-audit-open-summary-uat-drift.test.cjs)
- [tests/bug-2950-stale-command-refs.test.cjs](tests/bug-2950-stale-command-refs.test.cjs)
- [tests/bug-2954-help-md-slash-command-stubs.test.cjs](tests/bug-2954-help-md-slash-command-stubs.test.cjs)

</details>



This page provides a comprehensive reference for all GSD slash commands (`/gsd:*`). Commands are the primary interface for interacting with GSD workflows. Each command is a thin meta-prompting wrapper that delegates execution to specialized workflows and agents.

For detailed documentation of specific command categories, see:
- [Project Initialization Commands](#4.1) — Document `/gsd:new-project`, `/gsd:new-milestone`, `/gsd:map-codebase`, `/gsd:ingest-docs`
- [Phase Management Commands](#4.2) — Document `/gsd:add-phase`, `/gsd:insert-phase`, `/gsd:remove-phase`, `/gsd:list-phase-assumptions`, `/gsd:edit-phase`, `/gsd:mvp-phase`
- [Discussion and Planning Commands](#4.3) — Document `/gsd:discuss-phase`, `/gsd:plan-phase`, `/gsd:research-phase`, `/gsd:ui-phase`, `/gsd:spec-phase`
- [Execution Commands](#4.4) — Document `/gsd:execute-phase`, `/gsd:execute-plan`, `/gsd:quick`, `/gsd:autonomous`, `/gsd:fast`, `/gsd:ship`, `/gsd:ultraplan-phase`
- [Verification Commands](#4.5) — Document `/gsd:verify-work`, `/gsd:audit-milestone`, `/gsd:ui-review`, `/gsd:code-review`, `/gsd:code-review-fix`, `/gsd:secure-phase`, `/gsd:audit-uat`
- [Milestone Commands](#4.6) — Document `/gsd:complete-milestone`, `/gsd:plan-milestone-gaps`, `/gsd:milestone-summary`
- [Utility Commands](#4.7) — Document `/gsd:progress`, `/gsd:help`, `/gsd:settings`, `/gsd:health`, `/gsd:stats`, `/gsd:debug`, `/gsd:pause-work`, `/gsd:resume-work`, `/gsd:next`, `/gsd:note`, `/gsd:review`, `/gsd:workstreams`, `/gsd:thread`, `/gsd:plant-seed`, `/gsd:forensics`, `/gsd:session-report`, `/gsd:spike`, `/gsd:sketch`, `/gsd:spike-wrap-up`, `/gsd:sketch-wrap-up`, `/gsd:explore`, `/gsd:scan`, `/gsd:add-tests`, `/gsd:docs-update`

---

## Command Architecture

GSD implements a **thin orchestrator pattern** where commands contain minimal logic and delegate to workflows. This architecture reduces token usage and eliminates **context rot**—the quality degradation that happens as an AI fills its context window—by spawning specialized agents with fresh 200k-token context windows for specific tasks. [docs/ARCHITECTURE.md:72-74]()

### Namespace Meta-Skills (v1.40+)
To reduce cold-start overhead, v1.40 introduces six namespace **meta-skills** that replace the flat skill listing. This reduces system-prompt overhead from ~2,150 tokens to ~120 tokens. [docs/COMMANDS.md:17-31]()

| Namespace | Router Command | Focus Area |
|-----------|----------------|------------|
| Phase Pipeline | `/gsd-workflow` | Discuss, Plan, Execute, Verify, Progress [docs/COMMANDS.md:23-23]() |
| Project Lifecycle | `/gsd-project` | Milestones, Audits, Summary [docs/COMMANDS.md:24-24]() |
| Quality Gates | `/gsd-quality` | Code Review, Debug, Security, Eval, UI [docs/COMMANDS.md:25-25]() |
| Intelligence | `/gsd-context` | Map, Graphify, Docs, Learnings [docs/COMMANDS.md:26-26]() |
| Management | `/gsd-manage` | Config, Workspace, Update, Ship [docs/COMMANDS.md:27-27]() |
| Ideation | `/gsd-ideate` | Explore, Sketch, Spike, Spec [docs/COMMANDS.md:28-28]() |

**Sources:** [docs/ARCHITECTURE.md:22-30](), [docs/ARCHITECTURE.md:123-128](), [docs/COMMANDS.md:17-31](), [docs/USER-GUIDE.md:37-50]()

---

## Command-to-Workflow Delegation Flow

The diagram below illustrates how a user command bridges the gap between the natural language interface and the underlying code entities and state files.

**Command Entity Mapping**

```mermaid
graph TB
    User["User Interface"]
    CommandFile["'commands/gsd/plan-phase.md'<br/>(Command Definition)"]
    WorkflowFile["'get-shit-done/workflows/plan-phase.md'<br/>(Orchestration Logic)"]
    
    subgraph "Code Entity Space"
        GSDTools["'gsd-tools.cjs'<br/>(CLI Utility)"]
        Planner["'gsd-planner'<br/>(Specialized Agent)"]
        Researcher["'gsd-phase-researcher'<br/>(Research Agent)"]
        SDKQuery["'gsd-sdk query'<br/>(SDK Interface)"]
    end
    
    subgraph "Project Artifacts (State)"
        Roadmap["'ROADMAP.md'"]
        State["'STATE.md'"]
        Requirements["'REQUIREMENTS.md'"]
        Config["'config.json'"]
    end
    
    User -->|"/gsd-plan-phase 1"| CommandFile
    CommandFile -->| "delegates to" | WorkflowFile
    WorkflowFile -->| "spawns" | Researcher
    WorkflowFile -->| "spawns" | Planner
    WorkflowFile -->| "calls" | SDKQuery
    SDKQuery -->| "executes" | GSDTools
    
    GSDTools -->| "updates" | Roadmap
    GSDTools -->| "updates" | State
    GSDTools -->| "reads" | Config
    Planner -->| "references" | Requirements
```

**Sources:** [docs/ARCHITECTURE.md:31-66](), [docs/ARCHITECTURE.md:133-141](), [docs/CONFIGURATION.md:7-9](), [docs/AGENTS.md:154-165]()

---

## Command Invocation Patterns

### Runtime Prefixing
Commands are invoked using runtime-specific prefixes. The installer handles these formats automatically across the 15+ supported runtimes. [docs/COMMANDS.md:7-13]()

| Runtime | Prefix | Verification Command |
|---------|--------|----------------------|
| Claude Code / Copilot / OpenCode | `/gsd-` | `/gsd-help` [docs/COMMANDS.md:9-9]() |
| Gemini CLI | `/gsd:` | `/gsd:help` [docs/COMMANDS.md:10-10]() |
| Codex | `$gsd-` | `$gsd-help` [docs/COMMANDS.md:11-11]() |

**Sources:** [docs/COMMANDS.md:7-13](), [docs/USER-GUIDE.md:28-36](), [docs/RELEASE-v1.42.3.md:38-46]()

### Automation and Quality Flags
GSD supports various flags to modify command behavior, allowing for faster execution or fully autonomous runs.

| Flag | Purpose |
|------|---------|
| `--auto` | Runs workflow without manual approval at checkpoints. [docs/COMMANDS.md:42-42]() |
| `--research` | Force re-research even if `RESEARCH.md` exists. [docs/COMMANDS.md:145-145]() |
| `--skip-verify` | Skips the plan-checker validation loop. [docs/COMMANDS.md:150-150]() |
| `--batch` | Groups questions for batch intake in discussion mode. [docs/COMMANDS.md:97-97]() |
| `--fast` | Executes trivial inline tasks without subagent overhead. [docs/FEATURES.md:57-57]() |

**Sources:** [docs/COMMANDS.md:40-166](), [docs/FEATURES.md:57-57]()

---

## Core Workflow Cycle

The GSD lifecycle is driven by a sequence of commands that transition the project through different states of maturity, using a **goal-backward** methodology.

**Lifecycle Command Flow**

```mermaid
stateDiagram-v2
    [*] --> Init: "/gsd-new-project"
    Init --> Spec: "/gsd-spec-phase"
    Spec --> Discuss: "/gsd-discuss-phase"
    Discuss --> Plan: "/gsd-plan-phase"
    Plan --> Execute: "/gsd-execute-phase"
    Execute --> Verify: "/gsd-verify-work"
    Verify --> Discuss: "Next Phase"
    Verify --> Milestone: "/gsd-complete-milestone"
    
    subgraph "State Artifacts"
        Init --> REQUIREMENTS["'REQUIREMENTS.md'"]
        Spec --> SPEC["'SPEC.md'"]
        Plan --> PLAN["'{N}-PLAN.md'"]
        Execute --> SUMMARY["'{N}-SUMMARY.md'"]
        Verify --> UAT["'UAT.md'"]
    end
```

**Sources:** [docs/USER-GUIDE.md:54-180](), [docs/FEATURES.md:9-17](), [docs/ARCHITECTURE.md:28-28]()

---

## Category Detail Pages

### [Project Initialization Commands](#4.1)
*   `/gsd-new-project`: Initializes project structure, requirements, and roadmap. [docs/COMMANDS.md:36-52]()
*   `/gsd-map-codebase`: Scans and indexes current codebase state for brownfield projects. [docs/FEATURES.md:40-40]()
*   `/gsd-ingest-docs`: Bootstraps `.planning/` from existing PRDs/ADRs with conflict detection. [docs/COMMANDS.md:152-153]()

### [Phase Management Commands](#4.2)
*   `/gsd-phase --edit`: Modifies existing phase fields in `ROADMAP.md` in-place. [docs/COMMANDS.md:213-213]()
*   `/gsd-add-phase`: Appends a new phase to the roadmap. [docs/FEATURES.md:19-19]()
*   `/gsd-list-phase-assumptions`: Surfaces structured assumptions via `gsd-assumptions-analyzer`. [docs/COMMANDS.md:100-100]()

### [Discussion and Planning Commands](#4.3)
*   `/gsd-spec-phase`: Performs Socratic spec refinement with ambiguity scoring. [docs/FEATURES.md:116-116]()
*   `/gsd-discuss-phase`: Captures implementation preferences into `CONTEXT.md`. [docs/COMMANDS.md:85-113]()
*   `/gsd-plan-phase`: Researches and generates atomic implementation plans. [docs/COMMANDS.md:134-166]()
*   `/gsd-ui-phase`: Generates UI design contracts for frontend phases. [docs/COMMANDS.md:117-132]()

### [Execution Commands](#4.4)
*   `/gsd-execute-phase`: Executes plans in parallel waves with atomic commits. [docs/COMMANDS.md:184-192]()
*   `/gsd-fast`: Executes trivial inline tasks without subagent overhead. [docs/FEATURES.md:57-57]()
*   `/gsd-ultraplan-phase`: (BETA) Offloads plan generation to Claude Code's cloud infrastructure. [docs/RELEASE-v1.42.3.md:84-88]()

### [Verification Commands](#4.5)
*   `/gsd-verify-work`: Performs goal-backward verification and identifies gaps. [docs/USER-GUIDE.md:181-209]()
*   `/gsd-code-review`: Spawns `gsd-code-reviewer` for analysis at configurable depth. [docs/FEATURES.md:115-115]()
*   `/gsd-secure-phase`: Verifies threat mitigations from the `PLAN.md` threat register. [docs/FEATURES.md:62-62]()

### [Milestone Commands](#4.6)
*   `/gsd-complete-milestone`: Archives current roadmap and tags release. [docs/USER-GUIDE.md:239-240]()
*   `/gsd-milestone-summary`: Generates high-level progress reporting. [docs/FEATURES.md:67-67]()

### [Utility Commands](#4.7)
*   `/gsd-spike` / `/gsd-sketch`: Rapid feasibility validation and UI prototyping. [docs/FEATURES.md:111-111]()
*   `/gsd-progress`: Visualizes project status and current position. [docs/FEATURES.md:24-24]()
*   `/gsd-help`: Displays the comprehensive command reference. [commands/gsd/help.md:1-25]()
*   `/gsd-explore`: Provides Socratic ideation for project features. [docs/FEATURES.md:116-116]()

**Sources:** [docs/COMMANDS.md:1-215](), [docs/FEATURES.md:9-141](), [docs/USER-GUIDE.md:1-209]()

---

