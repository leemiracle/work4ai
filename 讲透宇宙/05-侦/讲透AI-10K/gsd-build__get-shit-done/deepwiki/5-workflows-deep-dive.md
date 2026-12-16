<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 5 Workflows Deep Dive · fetched 2026-11-19 -->

# Workflows Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



## Purpose and Scope

This document explains the workflow orchestration system in GSD, covering how workflows coordinate multi-agent execution, manage state, handle checkpoints, and chain together. For detailed step-by-step breakdowns of individual workflows, see the sub-pages:

- New project initialization: [New Project Setup Workflow](#5.1)
- Phase discussion and context gathering: [Discuss Phase Workflow](#5.2)
- Phase planning with research and verification: [Plan Phase Workflow](#5.3)
- Wave-based plan execution: [Execute Phase Workflow](#5.4)
- Goal-backward verification: [Verification Workflow](#5.5)
- Milestone archival and PROJECT.md evolution: [Milestone Completion Workflow](#5.6)
- Session resumption: [Progress and Resume Workflows](#5.7)
- AI design contract and evaluation: [AI Integration Phase Workflow](#5.8)

For agent-specific implementation details, see [Agent Reference](#6).

---

## Workflow Architecture Overview

### Workflow Lifecycle and Relationships

**Diagram: Core Workflow Relationships**

```mermaid
graph TB
    subgraph "Project Initialization"
        NewProject["new-project.md<br/>(gsd:new-project)"]
        NewMilestone["new-milestone.md<br/>(gsd:new-milestone)"]
    end
    
    subgraph "Phase Development Cycle"
        Discuss["discuss-phase.md<br/>(gsd:discuss-phase)"]
        AIPhase["ai-integration-phase.md<br/>(gsd:ai-integration-phase)"]
        Plan["plan-phase.md<br/>(gsd:plan-phase)"]
        Execute["execute-phase.md<br/>(gsd:execute-phase)"]
        Verify["verify-phase.md<br/>(gsd:verify-work)"]
        Transition["transition.md<br/>(internal)"]
    end
    
    subgraph "Milestone Completion"
        Audit["audit-milestone.md<br/>(gsd:audit-milestone)"]
        Complete["complete-milestone.md<br/>(gsd:complete-milestone)"]
    end
    
    subgraph "Resumption"
        Resume["progress.md<br/>(gsd:progress)"]
    end
    
    NewProject -->|"creates ROADMAP"| Discuss
    NewMilestone -->|"adds phases"| Discuss
    
    Discuss -->|"creates CONTEXT.md"| AIPhase
    AIPhase -->|"creates AI-SPEC.md"| Plan
    Discuss -.->|"standard flow"| Plan
    
    Plan -->|"creates PLAN.md files"| Execute
    Execute -->|"creates SUMMARY.md files"| Verify
    Verify -->|"if passed"| Transition
    Verify -->|"if gaps_found"| Plan
    
    Transition -->|"if more phases"| Discuss
    Transition -->|"if last phase"| Complete
    
    Complete -->|"archives milestone"| NewMilestone
    
    Resume -->|"routes to"| Discuss
    Resume -->|"routes to"| Plan
    Resume -->|"routes to"| Execute
```

**Key Characteristics:**

- **Linear flow with feedback loops**: `discuss` → `plan` → `execute` → `verify` forms the core cycle. [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/plan-phase.md:2-3]()
- **Verification gates**: `verify-phase.md` and `progress.md` identify gaps and outstanding verification debt. [get-shit-done/workflows/progress.md:153-164](), [get-shit-done/workflows/transition.md:77-88]()
- **Transition boundaries**: Handled by internal routing logic in `progress.md` or the `transition.md` internal workflow. [get-shit-done/workflows/progress.md:138-203](), [get-shit-done/workflows/transition.md:161-178]()
- **Resumption entry points**: `progress.md` (via `/gsd:progress`) and `resume-project.md` route to any stage based on `STATE.md`. [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/resume-project.md:9-11]()

**Sources:** [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/plan-phase.md:1-3](), [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/transition.md:29-35]()

---

## Common Workflow Patterns

### Initialization Pattern

All workflows follow a standardized initialization sequence using `gsd-sdk query init` commands to load context without bloat. [get-shit-done/workflows/execute-phase.md:66-72](), [get-shit-done/workflows/plan-phase.md:30-34](), [get-shit-done/workflows/discuss-phase.md:111-115]()

**Diagram: Initialization Flow**

```mermaid
graph LR
    Workflow["Workflow Starts"]
    Init["Call gsd-sdk query init"]
    Parse["Parse JSON Response"]
    LoadFiles["Read Required Files"]
    Proceed["Execute Workflow Logic"]
    
    Workflow --> Init
    Init -->|"returns @file: or JSON"| Parse
    Parse --> LoadFiles
    LoadFiles --> Proceed
    
    Init -->|"includes"| Context["phase_dir<br/>phase_number<br/>has_plans<br/>state_path<br/>config values"]
```

**Implementation Pattern:**

```bash
# Standard initialization block (appears in all workflows)
INIT=$(gsd-sdk query init.execute-phase "${PHASE_ARG}")
if [[ "$INIT" == @file:* ]]; then INIT=$(cat "${INIT#@file:}"); fi
```

The init command returns a JSON object containing metadata, paths, and model configurations. [get-shit-done/workflows/execute-phase.md:74-78](), [get-shit-done/workflows/plan-phase.md:48-53](), [get-shit-done/workflows/discuss-phase.md:117-120]()

**Sources:** [get-shit-done/workflows/execute-phase.md:65-92](), [get-shit-done/workflows/plan-phase.md:29-55](), [get-shit-done/workflows/discuss-phase.md:108-120]()

---

### Orchestrator Pattern

Workflows use a **thin orchestrator** that coordinates agent execution without loading massive file contents into the main context. [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/plan-phase.md:31-32]()

**Diagram: Thin Orchestrator Architecture**

```mermaid
graph TB
    subgraph "Orchestrator Context (Lean)"
        Workflow["plan-phase.md or<br/>execute-phase.md"]
        Paths["File paths only<br/>(no content)"]
        Init["Init JSON<br/>(metadata)"]
    end
    
    subgraph "Agent Spawning"
        Workflow -->|"spawns via Task()"| Agent1["gsd-planner<br/>(fresh context)"]
        Workflow -->|"spawns via Task()"| Agent2["gsd-executor<br/>(fresh context)"]
    end
    
    subgraph "Agent Context Loading"
        Agent1 -->|"reads explicitly"| Files1["ROADMAP.md<br/>CONTEXT.md"]
        Agent2 -->|"reads explicitly"| Files2["PLAN.md<br/>STATE.md"]
    end
    
    subgraph "Output Artifacts"
        Agent1 -->|"writes"| Output1["PLAN.md files"]
        Agent2 -->|"writes"| Output2["SUMMARY.md<br/>code changes"]
    end
```

**Key Principles:**

1. **Orchestrator never loads file contents**: Uses `@file` references or passes paths to minimize static overhead. [get-shit-done/workflows/plan-phase.md:31-32](), [get-shit-done/workflows/execute-plan.md:29-35]()
2. **Agents load their own context**: Each agent reads files using the Read tool as instructed by the orchestrator. [get-shit-done/workflows/execute-plan.md:122-132]()
3. **Adaptive Context Enrichment**: If `CONTEXT_WINDOW >= 500000`, subagents receive richer historical context (e.g., prior phase `CONTEXT.md` and `SUMMARY.md`). [get-shit-done/workflows/execute-phase.md:111-120](), [get-shit-done/workflows/plan-phase.md:46-47]()
4. **No context bleed**: Orchestrator and agents maintain separate contexts to preserve quality and stay within token budgets. [get-shit-done/workflows/execute-phase.md:1-7]()

**Sources:** [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/plan-phase.md:31-46](), [get-shit-done/workflows/execute-plan.md:29-35]()

---

### Agent Spawning Protocol

Workflows delegate work to specialized agents using the `Agent()` or `Task()` tool. [get-shit-done/workflows/execute-phase.md:11-12](), [get-shit-done/workflows/plan-phase.md:15-21]()

**Diagram: Agent Spawning and Return Protocol**

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant T as Task API
    participant A as Agent (gsd-executor)
    participant F as File System
    
    O->>T: Task(subagent_type="gsd-executor", prompt="...")
    T->>A: Spawn with fresh context
    A->>F: Read PLAN.md
    A->>F: Execute Tasks
    A->>F: Write SUMMARY.md
    A->>T: Return status
    T->>O: Agent completed
    O->>O: Verify via filesystem/git
```

**Runtime Compatibility:**
- **Claude Code**: Uses `Agent(subagent_type="gsd-executor", ...)` which blocks until complete. [get-shit-done/workflows/execute-phase.md:11-11]()
- **Copilot**: Defaults to sequential inline execution because subagent completion signals are unreliable. [get-shit-done/workflows/execute-phase.md:12-16](), [get-shit-done/workflows/execute-plan.md:82-83]()

**Sources:** [get-shit-done/workflows/execute-phase.md:9-24](), [get-shit-done/workflows/execute-plan.md:80-92]()

---

### State and Routing

The `/gsd:progress` command (implemented in `progress.md`) serves as the central router for the development lifecycle. [get-shit-done/workflows/progress.md:1-2]()

**Diagram: Routing Logic**

```mermaid
graph TD
    Start["/gsd:progress"] --> CheckState{"PLAN.md vs SUMMARY.md?"}
    CheckState -->|"summaries < plans"| RouteA["Route A: Execute Plan"]
    CheckState -->|"plans = 0"| RouteB["Route B: Plan Phase"]
    CheckState -->|"UAT gaps > 0"| RouteE["Route E: Fix Gaps"]
    CheckState -->|"summaries = plans"| RouteD["Route D: Complete Phase"]
```

**State Synchronization Points:**
- **Discussion**: Creates `CONTEXT.md` to lock decisions. [get-shit-done/workflows/discuss-phase.md:37-42](), [get-shit-done/templates/context.md:5-5]()
- **Planning**: Generates `PLAN.md` files for execution. [get-shit-done/workflows/plan-phase.md:2-3]()
- **Execution**: Produces `SUMMARY.md` and updates `STATE.md`. [get-shit-done/workflows/execute-plan.md:2-3]()

**Sources:** [get-shit-done/workflows/progress.md:138-203](), [get-shit-done/workflows/discuss-phase.md:37-44](), [get-shit-done/workflows/execute-plan.md:2-3]()

---

### Namespace Meta-Skills

Introduced in v1.40, namespace meta-skills act as hierarchical routers to reduce the cold-start token overhead of listing all available tools. [docs/ARCHITECTURE.md:123-128](), [docs/COMMANDS.md:17-31]()

| Namespace | Command | Purpose |
|-----------|---------|---------|
| Phase Pipeline | `/gsd-workflow` | Routes to discuss, plan, execute, verify, etc. [docs/COMMANDS.md:23-23]() |
| Quality Gates | `/gsd-quality` | Routes to code-review, debug, audit, security, ui. [docs/COMMANDS.md:25-25]() |
| Management | `/gsd-manage` | Routes to config, update, ship, workstreams. [docs/COMMANDS.md:27-27]() |

**Sources:** [docs/ARCHITECTURE.md:123-131](), [docs/COMMANDS.md:17-31]()

---

## Workflow Orchestration & Chaining

### Auto-Advance Chain Mechanics

Workflows can be chained using the `--auto` flag or the `workflow.discuss_mode: "auto"` configuration. [get-shit-done/workflows/discuss-phase.md:22-22](), [get-shit-done/workflows/execute-phase.md:127-133]()

**Chain Management:**
- **Manual invocation**: Clears the `_auto_chain_active` flag to prevent unwanted jumps from previous interrupted runs. [get-shit-done/workflows/execute-phase.md:130-132]()
- **Auto mode**: Automatically selects gray areas and advances to the next phase without manual confirmation. [get-shit-done/workflows/discuss-phase.md:22-22](), [get-shit-done/workflows/transition.md:103-114]()

**Sources:** [get-shit-done/workflows/execute-phase.md:127-133](), [get-shit-done/workflows/discuss-phase.md:22-22](), [get-shit-done/workflows/transition.md:103-114]()

---

### Interactive vs. Autonomous Modes

GSD supports different execution patterns based on user preference and environment.

| Mode | Trigger | Behavior |
|------|---------|----------|
| **Autonomous** | Default / `--auto` | Orchestrator spawns subagents; minimal user interaction. [get-shit-done/workflows/execute-plan.md:90-90]() |
| **Interactive** | Default in Copilot | Executes plans **inline** (no subagents) with user checkpoints. [get-shit-done/workflows/execute-phase.md:12-16](), [get-shit-done/workflows/execute-plan.md:82-82]() |
| **Text Mode** | `--text` | Replaces TUI menus with numbered lists for remote sessions. [get-shit-done/workflows/discuss-phase.md:101-102](), [get-shit-done/workflows/plan-phase.md:44-44]() |

**Sources:** [get-shit-done/workflows/execute-phase.md:9-24](), [get-shit-done/workflows/discuss-phase.md:95-102](), [get-shit-done/workflows/execute-plan.md:80-92]()

---

### Quick Mode Workflow

The `/gsd:quick` command allows for ad-hoc task execution while maintaining GSD quality guarantees like atomic commits and state tracking. [get-shit-done/workflows/quick.md:1-2]()

**Quick Mode Variations:**
- **Full Mode (`--full`)**: Enables discussion, research, plan-checking, and verification. [get-shit-done/workflows/quick.md:4-4]()
- **Validate Mode (`--validate`)**: Enables plan-checking and post-execution verification only. [get-shit-done/workflows/quick.md:6-6]()
- **PRD Express Path**: Using `/gsd:plan-phase --prd <path>` allows skipping the discussion phase by extracting requirements directly from a document. [get-shit-done/workflows/plan-phase.md:107-130]()

**Sources:** [get-shit-done/workflows/quick.md:1-13](), [get-shit-done/workflows/plan-phase.md:107-130]()

---

## Checkpoint System

Checkpoints are stops in execution where the user must intervene or verify work. [get-shit-done/workflows/execute-plan.md:86-93]()

**Diagram: Checkpoint Routing**

```mermaid
graph LR
    Exec["Executor"] --> Check{"Checkpoint?"}
    Check -->|"None"| PatternA["Pattern A: Autonomous"]
    Check -->|"Verify-only"| PatternB["Pattern B: Segmented"]
    Check -->|"Decision"| PatternC["Pattern C: Main Context"]
```

**Checkpoint Types:**
- **human-verify**: User checks the work; executor stops and returns details. [get-shit-done/workflows/execute-plan.md:91-91]()
- **decision**: Requires a choice in the main orchestrator context. [get-shit-done/workflows/execute-plan.md:92-92]()
- **human-action**: Manual step required before continuing. [get-shit-done/workflows/execute-plan.md:92-92]()

**Sources:** [get-shit-done/workflows/execute-plan.md:86-101](), [get-shit-done/workflows/execute-plan.md:122-132]()

---

## Individual Workflow References

For detailed step-by-step documentation of each workflow:

- **[New Project Setup Workflow](#5.1)**: Questioning flow, requirements extraction, roadmap generation.
- **[Discuss Phase Workflow](#5.2)**: Gray area detection, interactive questioning, `CONTEXT.md` generation. [get-shit-done/workflows/discuss-phase.md:1-5]()
- **[Plan Phase Workflow](#5.3)**: Research spawning, planner agent, plan-checker verification loop, and PRD Express Path. [get-shit-done/workflows/plan-phase.md:1-3]()
- **[Execute Phase Workflow](#5.4)**: Wave-based parallel execution, dependency analysis, and runtime-specific compatibility. [get-shit-done/workflows/execute-phase.md:1-7]()
- **[Verification Workflow](#5.5)**: Goal-backward methodology, UAT, and gap detection. [get-shit-done/workflows/progress.md:153-164]()
- **[Milestone Completion Workflow](#5.6)**: Archiving process, release tagging, and milestone transitions. [get-shit-done/workflows/complete-milestone.md:1-5]()
- **[Progress and Resume Workflows](#5.7)**: Routing logic, pause-work handoffs, and resume-work restoration. [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/resume-project.md:9-11]()
- **[AI Integration Phase Workflow](#5.8)**: Design contract generation (`AI-SPEC.md`) via framework selection, domain research, and evaluation planning.

**Sources:** [get-shit-done/workflows/discuss-phase.md:1-5](), [get-shit-done/workflows/plan-phase.md:1-3](), [get-shit-done/workflows/execute-phase.md:1-7](), [get-shit-done/workflows/progress.md:1-3](), [get-shit-done/workflows/complete-milestone.md:1-5]()

---

