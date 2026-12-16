<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 9 Advanced Multi-Agent Patterns · fetched 2026-11-13 -->

# Advanced Multi-Agent Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/gem-browser-tester.agent.md](agents/gem-browser-tester.agent.md)
- [agents/gem-devops.agent.md](agents/gem-devops.agent.md)
- [agents/gem-documentation-writer.agent.md](agents/gem-documentation-writer.agent.md)
- [agents/gem-implementer.agent.md](agents/gem-implementer.agent.md)
- [agents/gem-orchestrator.agent.md](agents/gem-orchestrator.agent.md)
- [agents/gem-planner.agent.md](agents/gem-planner.agent.md)
- [agents/gem-researcher.agent.md](agents/gem-researcher.agent.md)
- [agents/gem-reviewer.agent.md](agents/gem-reviewer.agent.md)
- [agents/workshop-ta.agent.md](agents/workshop-ta.agent.md)
- [extensions/signals-dashboard/.github/plugin/plugin.json](extensions/signals-dashboard/.github/plugin/plugin.json)
- [extensions/signals-dashboard/assets/preview.png](extensions/signals-dashboard/assets/preview.png)
- [extensions/signals-dashboard/extension.mjs](extensions/signals-dashboard/extension.mjs)
- [plugins/gem-team/.github/plugin/plugin.json](plugins/gem-team/.github/plugin/plugin.json)
- [plugins/gem-team/README.md](plugins/gem-team/README.md)
- [plugins/the-workshop/.github/plugin/plugin.json](plugins/the-workshop/.github/plugin/plugin.json)
- [plugins/the-workshop/README.md](plugins/the-workshop/README.md)
- [skills/bench-read/SKILL.md](skills/bench-read/SKILL.md)
- [skills/desk-journal/SKILL.md](skills/desk-journal/SKILL.md)
- [skills/desk-open/SKILL.md](skills/desk-open/SKILL.md)
- [skills/signal-write/SKILL.md](skills/signal-write/SKILL.md)
- [skills/workshop-create/SKILL.md](skills/workshop-create/SKILL.md)

</details>



This page documents sophisticated multi-agent architectures for autonomous development workflows. It covers the **GEM Team system**, a coordinated multi-agent platform for spec-driven development, and **The Workshop framework**, a system for long-running AI agents coordinating through shared state and signals.

For basic agent concepts and single-agent patterns, see [Custom Agents](#2). For simpler automation patterns, see [Agentic Workflows](#6).

---

## GEM Team Architecture

The GEM Team is a self-learning multi-agent orchestration framework designed for spec-driven development and automated verification. It utilizes specialized agents with distinct roles, coordinated by a central orchestrator. For details, see [GEM Team Orchestration](#9.1).

### Agent Roster and Responsibilities

| Agent | Role | Primary Responsibilities | Key Constraints |
|-------|------|-------------------------|-----------------|
| `gem-orchestrator` | Team Lead | Phase detection, task routing, result synthesis, Phase 0 assessment | Never executes project work; only delegates [agents/gem-orchestrator.agent.md:19-24]() |
| `gem-researcher` | Research Specialist | Codebase exploration, pattern discovery, dependency mapping | Read-only; uses budget-controlled modes (scan, deep, audit) [agents/gem-researcher.agent.md:37-43]() |
| `gem-planner` | Planning Architect | DAG design, task decomposition, wave scheduling, PRD management | Never implements; creates `plan.yaml` [agents/gem-planner.agent.md:17-101]() |
| `gem-implementer` | Code Writer | TDD implementation (Red-Green-Refactor), test coverage | Surgical edits only; no adjacent fixes [agents/gem-implementer.agent.md:44-55]() |
| `gem-browser-tester` | E2E Tester | Browser automation, UI/UX validation, accessibility audits | Uses cached a11y results via DOM hashing [agents/gem-browser-tester.agent.md:60-64]() |
| `gem-devops` | Infrastructure | CI/CD, container management, idempotent deployments | Requires approval for production/security tasks [agents/gem-devops.agent.md:48-54]() |
| `gem-reviewer` | Security Gatekeeper | OWASP audits, PRD compliance, wave-scope integration checks | Critical issues block completion [agents/gem-reviewer.agent.md:67-70]() |
| `gem-documentation-writer` | Technical Writer | Documentation, diagrams, `AGENTS.md` and context envelope updates | References source lines for all factual claims [agents/gem-documentation-writer.agent.md:44-68]() |
| `gem-debugger` | Debugging Specialist | Root-cause analysis, stack trace diagnosis, error reproduction | Diagnoses for Wave N; consumed by implementer in Wave N+1 [agents/gem-planner.agent.md:97-98]() |

**Sources:** [agents/gem-orchestrator.agent.md:30-47](), [agents/gem-planner.agent.md:17-101](), [agents/gem-researcher.agent.md:13-67](), [agents/gem-implementer.agent.md:13-64](), [agents/gem-browser-tester.agent.md:13-68](), [agents/gem-devops.agent.md:13-65](), [agents/gem-reviewer.agent.md:13-97](), [agents/gem-documentation-writer.agent.md:13-77](), [plugins/gem-team/.github/plugin/plugin.json:7-24]()

### System Architecture Diagram

This diagram bridges the Natural Language orchestration logic to the specific code entities and files that manage the GEM Team state.

```mermaid
graph TB
    User["User Request"]
    
    Orchestrator["gem-orchestrator.agent.md<br/>━━━━━━━<br/>orchestration_work<br/>Phase 0 Assessment"]
    
    subgraph Execution_Context["Natural Language to Code Entity Bridge"]
        PlanYAML["docs/plan/{plan_id}/plan.yaml<br/>━━━━━━━<br/>Task DAG<br/>wave_1_count<br/>risk_score"]
        PRDYAML["docs/PRD.yaml<br/>━━━━━━━<br/>EARS requirements<br/>decisions<br/>acceptance_criteria"]
        ContextEnvelope["context_envelope.json<br/>━━━━━━━<br/>research_digest<br/>reuse_notes<br/>architecture_snapshot"]
    end

    subgraph Agents["Specialized Subagents"]
        Planner["gem-planner.agent.md<br/>━━━━━━━<br/>Synthesize DAG<br/>Assign waves"]
        Researcher["gem-researcher.agent.md<br/>━━━━━━━<br/>exploration_mode<br/>semantic_search"]
        Implementer["gem-implementer.agent.md<br/>━━━━━━━<br/>TDD Cycle<br/>Surgical edits"]
        Reviewer["gem-reviewer.agent.md<br/>━━━━━━━<br/>Plan Review<br/>Wave Review"]
    end
    
    User --> Orchestrator
    Orchestrator -->|"Phase 0: Init & Clarify"| Orchestrator
    Orchestrator -->|"Phase 2: Planning"| Planner
    Planner -->|"Research"| Researcher
    Planner -->|"Write"| PlanYAML
    Planner -->|"Write"| PRDYAML
    Planner -->|"Update"| ContextEnvelope
    
    Orchestrator -->|"Phase 3: Execution"| Implementer
    Implementer -->|"Read"| PlanYAML
    Implementer -->|"Read"| ContextEnvelope
    
    Orchestrator -->|"Validation"| Reviewer
    Reviewer -->|"Check"| PlanYAML
    Reviewer -->|"Verify"| PRDYAML
```

**Sources:** [agents/gem-orchestrator.agent.md:17-152](), [agents/gem-planner.agent.md:130-262](), [agents/gem-documentation-writer.agent.md:100-126]()

---

## Phase-Based Workflow Execution

The orchestrator manages execution through a strictly defined phase sequence, using the `runSubagent` mechanism for delegation. For details, see [Phase-Based Workflow Execution](#9.2).

1.  **Phase 0: Init & Clarify**: Non-delegable assessment. Detects intent, generates `plan_id`, and evaluates complexity [agents/gem-orchestrator.agent.md:66-90]().
2.  **Phase 1: Route**: Determines if the task is a new plan or a continuation [agents/gem-orchestrator.agent.md:91-98]().
3.  **Phase 2: Planning**: For MEDIUM/HIGH complexity, delegates to `gem-planner`. Validates the plan using `gem-reviewer` and `gem-critic` [agents/gem-orchestrator.agent.md:99-115]().
4.  **Phase 3: Delegated Execution**: Executes the wave loop. Reads the `context_envelope.json` once as canonical context [agents/gem-orchestrator.agent.md:116-152]().
5.  **Phase 4: Summary**: Synthesizes results and presents the final status [agents/gem-orchestrator.agent.md:152]().

**Sources:** [agents/gem-orchestrator.agent.md:58-152]()

---

## Task Planning and DAG Architecture

GEM Team utilizes a Directed Acyclic Graph (DAG) for task execution, enabling parallel processing of independent tasks. For details, see [Task Planning and DAG Architecture](#9.3).

*   **Wave Scheduling**: Tasks with no dependencies are assigned to Wave 1. Subsequent tasks are assigned to `dep.wave + 1` [agents/gem-planner.agent.md:90]().
*   **Contracts**: Every dependency edge between tasks must have an explicitly defined data/API contract to prevent integration mismatches [agents/gem-reviewer.agent.md:65]().
*   **Backpressure**: Reviewers assign risk scores; if a score is HIGH+, it blocks the wave completion [agents/gem-reviewer.agent.md:91]().

**Sources:** [agents/gem-planner.agent.md:130-165](), [agents/gem-reviewer.agent.md:48-70]()

---

## Ralph Loop Pattern

The Ralph Loop is an autonomous development pattern where agents iterate with fresh context per session, persisting state on disk. For details, see [Ralph Loop Pattern](#9.4).

*   **Fresh Context**: Each iteration starts from zero to avoid context bloat.
*   **Disk-Based State**: Progress is tracked in an implementation plan on disk.
*   **Two-Mode Operation**: `PLANNING` mode for gap analysis and `BUILDING` mode for implementation.

**Sources:** [plugins/gem-team/README.md:129-150]()

---

## The Workshop Multi-Agent Framework

The Workshop is a framework for coordinating long-running AI agents (Desks) that share a workspace. Unlike one-shot subagents, Desks are peers with persistent history. For details, see [The Workshop Multi-Agent Framework](#9.5).

### Desk Coordination and Signals

Desks communicate through **Signals**—machine-readable JSON files that track state changes and escalations.

| Signal Type | Subtype | Purpose |
|-------------|---------|---------|
| `escalation` | `hands-up` | Two desks disagree and need operator intervention [skills/signal-write/SKILL.md:20-23]() |
| `escalation` | `blocked` | Desk cannot proceed without input or access [skills/signal-write/SKILL.md:25-28]() |
| `execution` | `done` | Work is complete and ready for review [skills/signal-write/SKILL.md:29-31]() |
| `partnership` | `partnership` | The Workshop TA reporting coordination quality [skills/signal-write/SKILL.md:36-43]() |

### The Workshop TA and Dashboard

The **Workshop TA** acts as the room coordinator, routing work to desks and managing the shared "Bench" [agents/workshop-ta.agent.md:8-15](). The system includes a **Signals Dashboard** (Canvas Extension) that provides a live view of desk statuses.

```mermaid
graph LR
    subgraph Workshop_State["The Workshop (Shared Bench)"]
        Journal["journal.md<br/>━━━━━━━<br/>Persistent memory"]
        Signals[".signals/*.json<br/>━━━━━━━<br/>Status markers"]
        Cairn["CAIRN.md<br/>━━━━━━━<br/>Operating disposition"]
    end

    subgraph Extension_Logic["signals-dashboard/extension.mjs"]
        Server["createServer()<br/>━━━━━━━<br/>Dashboard API"]
        Launcher["trySpawn()<br/>━━━━━━━<br/>Desk session launcher"]
        Stash["withStashLock()<br/>━━━━━━━<br/>Mutation serialization"]
    end

    subgraph Roles["Workshop Agents"]
        TA["workshop-ta.agent.md<br/>━━━━━━━<br/>Room coordinator<br/>signal-write"]
        DeskA["Desk A<br/>━━━━━━━<br/>Independent peer"]
        DeskB["Desk B<br/>━━━━━━━<br/>Independent peer"]
    end

    TA -->|"Routes work"| DeskA
    TA -->|"Routes work"| DeskB
    DeskA -->|"Writes signal"| Signals
    DeskB -->|"Writes signal"| Signals
    Server -->|"Scans"| Signals
    Server -->|"Reads"| Journal
```

**Sources:** [agents/workshop-ta.agent.md:1-174](), [extensions/signals-dashboard/extension.mjs:1-150](), [skills/signal-write/SKILL.md:1-108]()

---

