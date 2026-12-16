<!-- source: DeepWiki mcp.deepwiki.com · repo gsd-build/get-shit-done · page 7 File Format Reference · fetched 2026-11-19 -->

# File Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [get-shit-done/bin/lib/frontmatter.cjs](get-shit-done/bin/lib/frontmatter.cjs)
- [get-shit-done/references/checkpoints.md](get-shit-done/references/checkpoints.md)
- [get-shit-done/templates/milestone-archive.md](get-shit-done/templates/milestone-archive.md)
- [get-shit-done/templates/phase-prompt.md](get-shit-done/templates/phase-prompt.md)
- [get-shit-done/templates/roadmap.md](get-shit-done/templates/roadmap.md)
- [get-shit-done/templates/state.md](get-shit-done/templates/state.md)
- [get-shit-done/templates/summary.md](get-shit-done/templates/summary.md)
- [get-shit-done/templates/user-setup.md](get-shit-done/templates/user-setup.md)
- [get-shit-done/workflows/list-phase-assumptions.md](get-shit-done/workflows/list-phase-assumptions.md)
- [tests/enh-2447-roadmap-wave-deps.test.cjs](tests/enh-2447-roadmap-wave-deps.test.cjs)
- [tests/frontmatter.test.cjs](tests/frontmatter.test.cjs)

</details>



This page documents the structured markdown file formats used throughout the GSD system. These files serve as the primary data interchange format between orchestrators, agents, and workflows. Each format has a specific YAML frontmatter schema, required sections, and defined relationships with other files.

For information about the commands that create these files, see [Command Reference](#4). For workflow details on when these files are created, see [Workflows Deep Dive](#5).

---

## Document Lifecycle Overview

The following diagram illustrates the progression of file artifacts through a standard GSD phase lifecycle, mapping system names to their corresponding template and logic entities.

```mermaid
graph LR
    subgraph "Phase_Initialization"
        CONTEXT["XX-CONTEXT.md<br/>cmdInitPlanPhase"]
        RESEARCH["XX-RESEARCH.md<br/>gsd-phase-researcher"]
        ASSUMPTIONS["Assumptions Analysis<br/>list-phase-assumptions.md"]
    end
    
    subgraph "Planning_Stage"
        PLAN_TEMP["phase-prompt.md<br/>template fill plan"]
        PLAN1["XX-01-PLAN.md<br/>gsd-planner"]
        PLAN2["XX-02-PLAN.md"]
    end
    
    subgraph "Execution_Stage"
        SUM_TEMP["summary.md<br/>template fill summary"]
        SUM1["XX-01-SUMMARY.md<br/>gsd-executor"]
        SUM2["XX-02-SUMMARY.md"]
        USET["XX-USER-SETUP.md<br/>user-setup.md"]
    end
    
    subgraph "Verification_Stage"
        VERIF["XX-VERIFICATION.md<br/>gsd-verifier"]
        UAT["XX-UAT.md<br/>audit-uat"]
    end
    
    ASSUMPTIONS --> CONTEXT
    CONTEXT --> RESEARCH
    CONTEXT --> PLAN_TEMP
    RESEARCH --> PLAN_TEMP
    PLAN_TEMP --> PLAN1
    PLAN_TEMP --> PLAN2
    
    PLAN1 --> SUM1
    PLAN2 --> SUM2
    SUM1 --> USET
    
    SUM1 --> VERIF
    SUM2 --> VERIF
    
    VERIF --> UAT
    VERIF -.->|gaps| PLAN_TEMP
    UAT -.->|diagnosed gaps| PLAN_TEMP
```

**Phase file lifecycle**: User decisions captured in `CONTEXT`, research findings in `RESEARCH`, and assumptions surfaced in `list-phase-assumptions.md` [get-shit-done/workflows/list-phase-assumptions.md:1-5]() all inform `PLAN` creation. The `gsd-tools` utility provides commands like `template fill plan` [get-shit-done/bin/gsd-tools.cjs:121-123]() and `template fill summary` [get-shit-done/bin/gsd-tools.cjs:118-120]() to bootstrap these files from core templates. Each `PLAN` executes to a `SUMMARY`, potentially generating a `USER-SETUP.md` for human-only tasks. All `SUMMARY` files are verified in `VERIFICATION`, and gaps trigger `UAT` diagnosis via `audit-uat` [get-shit-done/bin/gsd-tools.cjs:75-76]().

**Sources**: [get-shit-done/bin/gsd-tools.cjs:118-126](), [get-shit-done/bin/gsd-tools.cjs:75-76](), [get-shit-done/bin/lib/init.cjs:70-89](), [get-shit-done/workflows/list-phase-assumptions.md:1-5]()

---

## File Relationship Diagram

This diagram bridges the "Natural Language Space" of project management to the "Code Entity Space" by showing how specific template files and logic scripts interact.

```mermaid
graph TB
    subgraph "Global_State_Code_Entities"
        PROJECT["PROJECT.md<br/>project_title extraction"]
        STATE_MD["STATE.md<br/>state.cjs logic"]
        ROADMAP_MD["ROADMAP.md<br/>roadmap.cjs logic"]
        GIT["git-integration.md<br/>execGit helper"]
    end
    
    subgraph "Phase_Artifacts_Template_Space"
        PLAN["XX-YY-PLAN.md<br/>verify-plan-structure"]
        SUMMARY["XX-YY-SUMMARY.md<br/>verify-summary"]
        SETUP["XX-USER-SETUP.md<br/>human_verification"]
        ARCHIVE["milestone complete<br/>milestone-archive logic"]
    end
    
    PROJECT -.->|"Informs"| PLAN
    ROADMAP_MD -->|"Provides Goals"| PLAN
    STATE_MD -->|"Tracks Position"| PLAN
    
    PLAN -->|"Triggers Execution"| SUMMARY
    PLAN -->|"Requires Human"| SETUP
    
    SUMMARY -->|"Updates via state.cjs"| STATE_MD
    SUMMARY -->|"Updates via roadmap.cjs"| ROADMAP_MD
    SUMMARY -->|"Task Commits"| GIT
    
    ROADMAP_MD -->|"Triggers Archive"| ARCHIVE
    STATE_MD -->|"Provides Metrics"| ARCHIVE
```

**File dependency graph**: Global files (`PROJECT.md`, `STATE.md`, `ROADMAP.md`) are the source of truth for all agents. `STATE.md` tracks the "Current Position" via `state.cjs` [get-shit-done/bin/lib/state.cjs:34-42](), while `ROADMAP.md` manages "Phase Details" via `roadmap.cjs` [get-shit-done/bin/lib/roadmap.cjs:142-180](). Execution results flow from `SUMMARY.md` back into these global state files using `state record-metric` [get-shit-done/bin/gsd-tools.cjs:129-131]() and `roadmap update-plan-progress` [get-shit-done/bin/gsd-tools.cjs:51]().

**Sources**: [get-shit-done/bin/lib/state.cjs:31-42](), [get-shit-done/bin/lib/roadmap.cjs:142-180](), [get-shit-done/bin/gsd-tools.cjs:51-52](), [get-shit-done/bin/lib/init.cjs:83-93]()

---

## PLAN.md Format

`PLAN.md` files are executable documents that define execution waves for parallelization and "must-haves" for goal-backward verification. These files follow a specific template [get-shit-done/templates/phase-prompt.md:1-126]() and their frontmatter is parsed by `extractFrontmatter` [get-shit-done/bin/lib/frontmatter.cjs:44-119](). For details, see [PLAN.md Format](#7.1).

### Key Fields
*   **wave**: Pre-computed execution wave (1, 2, 3...) [get-shit-done/templates/phase-prompt.md:19](). This is assigned during `/gsd:plan-phase` and used by `execute-phase` to group plans for parallel execution [get-shit-done/templates/phase-prompt.md:145]().
*   **must_haves**: Truths, artifacts, and key links for verification [get-shit-done/templates/phase-prompt.md:27-30](). These are checked by a verification subagent after all plans complete [get-shit-done/templates/phase-prompt.md:148]().
*   **autonomous**: Boolean flag indicating if human intervention is required (`false` if plan has checkpoints) [get-shit-done/templates/phase-prompt.md:22]().
*   **depends_on**: Array of plan IDs this plan requires (e.g., `["01-01"]`) [get-shit-done/templates/phase-prompt.md:20]().

**Sources**: [get-shit-done/templates/phase-prompt.md:1-126](), [get-shit-done/templates/phase-prompt.md:19-30](), [get-shit-done/templates/phase-prompt.md:145-148](), [get-shit-done/bin/lib/frontmatter.cjs:44-119]()

---

## SUMMARY.md Format

`SUMMARY.md` files document accomplishments, metrics, and deviations. They ensure machine-readability for future planning cycles and state updates. The template for these files is defined in `summary.md` [get-shit-done/templates/summary.md:1-130](). For details, see [SUMMARY.md Format](#7.2).

### Key Sections
*   **Performance Metrics**: Duration, task counts, and file modification counts [get-shit-done/templates/summary.md:53-58]().
*   **Task Commits**: Atomic commit hashes for every task [get-shit-done/templates/summary.md:65-71]().
*   **Deviations from Plan**: Documents auto-fixed issues and their impact [get-shit-done/templates/summary.md:84-105]().

**Sources**: [get-shit-done/templates/summary.md:1-130](), [get-shit-done/templates/summary.md:53-58](), [get-shit-done/templates/summary.md:65-71](), [get-shit-done/templates/summary.md:84-105]()

---

## VERIFICATION.md Format

`VERIFICATION.md` files document the results of the `gsd-verifier` agent, checking the actual codebase against the `must_haves` defined in the original plans. For details, see [VERIFICATION.md Format](#7.3).

---

## UAT.md Format

`UAT.md` (User Acceptance Testing) files capture conversational testing results and diagnosed gaps when automated verification isn't enough. For details, see [UAT.md Format](#7.4).

---

## CONTEXT.md Format

`CONTEXT.md` files capture user decisions from the `/gsd:discuss-phase` workflow, serving as a "Locked Choice" reference for the planner. For details, see [CONTEXT.md Format](#7.5).

---

## ROADMAP.md Format

`ROADMAP.md` defines the project's phase structure, milestone groupings, and requirement traceability. The template for this file is found at [get-shit-done/templates/roadmap.md:1-104](). The `roadmap annotate-dependencies` command [tests/enh-2447-roadmap-wave-deps.test.cjs:71-82]() can insert wave headers and cross-cutting constraints. For details, see [ROADMAP.md Format](#7.6).

### Structure
*   **Phases**: Integer (1, 2, 3) for planned milestone work and Decimal (2.1, 2.2) for urgent insertions [get-shit-done/templates/roadmap.md:16-18]().
*   **Progress Table**: Tracks plan completion status for each phase [get-shit-done/templates/roadmap.md:98-104]().
*   **Requirements Traceability**: Lists requirement IDs (e.g., `[REQ-01, REQ-02]`) that each phase addresses [get-shit-done/templates/roadmap.md:32]().

**Sources**: [get-shit-done/templates/roadmap.md:1-104](), [get-shit-done/templates/roadmap.md:16-18](), [get-shit-done/templates/roadmap.md:98-104](), [get-shit-done/templates/roadmap.md:32](), [tests/enh-2447-roadmap-wave-deps.test.cjs:71-82]()

---

## STATE.md Format

`STATE.md` is the "living memory" of the project, tracking high-level progress and cross-session continuity. It is designed to be a concise digest, typically under 100 lines [get-shit-done/templates/state.md:176](). The template is located at [get-shit-done/templates/state.md:1-82](). For details, see [STATE.md Format](#7.7).

### Sections
*   **Current Position**: Current phase/plan, status, last activity, and progress bar [get-shit-done/templates/state.md:20-26]().
*   **Performance Metrics**: Velocity, total plans completed, average duration, and recent trend [get-shit-done/templates/state.md:31-44]().
*   **Decisions**: Summary of recent decisions, with full log in `PROJECT.md` [get-shit-done/templates/state.md:50-55]().
*   **Blockers/Concerns**: Issues affecting future work [get-shit-done/templates/state.md:63-67]().
*   **Session Continuity**: Last session details and resume file path [get-shit-done/templates/state.md:78-81]().

**Sources**: [get-shit-done/templates/state.md:1-82](), [get-shit-done/templates/state.md:20-26](), [get-shit-done/templates/state.md:31-44](), [get-shit-done/templates/state.md:50-55](), [get-shit-done/templates/state.md:63-67](), [get-shit-done/templates/state.md:78-81](), [get-shit-done/templates/state.md:176]()

---

## Configuration Files

GSD uses `config.json` for global settings and runtime-specific files for environment integration. For details, see [Configuration Files](#7.8).

### Config Properties
*   **model_profile**: Selects model tiers (quality, balanced, budget) [get-shit-done/bin/lib/core.cjs:9]().
*   **sub_repos**: Defines multi-repo workspace structures [get-shit-done/bin/lib/core.cjs:103-112]().
*   **branching_strategy**: Controls git flow (none, phase, milestone) [get-shit-done/bin/lib/init.cjs:153-155]().

**Sources**: [get-shit-done/bin/lib/core.cjs:9-18](), [get-shit-done/bin/lib/core.cjs:100-117](), [get-shit-done/bin/lib/init.cjs:142-160]()

---

## Audit and Archival Formats

### Milestone Archive
The `milestone complete` command archives shipped work, moving phase directories to `milestones/vX.Y-phases/` and updating `MILESTONES.md` [get-shit-done/bin/gsd-tools.cjs:59-61](). The template for these archives is `milestone-archive.md` [get-shit-done/templates/milestone-archive.md:1-54]().

### Open Artifact Audit
The `audit-open` command scans all `.planning/` artifact types for unresolved items, ensuring no hollow artifacts or unverified plans remain before graduation [get-shit-done/bin/gsd-tools.cjs:79-80]().

**Sources**: [get-shit-done/bin/gsd-tools.cjs:59-61](), [get-shit-done/bin/gsd-tools.cjs:79-80](), [get-shit-done/bin/lib/init.cjs:41-56](), [get-shit-done/templates/milestone-archive.md:1-54]()

---

