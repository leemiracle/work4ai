<!-- source: DeepWiki mcp.deepwiki.com · repo wshobson/agents · page 5 Multi-Agent Workflows · fetched 2026-11-19 -->

# Multi-Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/application-performance/commands/performance-optimization.md](plugins/application-performance/commands/performance-optimization.md)
- [plugins/backend-development/commands/feature-development.md](plugins/backend-development/commands/feature-development.md)
- [plugins/comprehensive-review/commands/full-review.md](plugins/comprehensive-review/commands/full-review.md)
- [plugins/data-engineering/commands/data-driven-feature.md](plugins/data-engineering/commands/data-driven-feature.md)
- [plugins/framework-migration/commands/legacy-modernize.md](plugins/framework-migration/commands/legacy-modernize.md)
- [plugins/full-stack-orchestration/commands/full-stack-feature.md](plugins/full-stack-orchestration/commands/full-stack-feature.md)
- [plugins/git-pr-workflows/commands/git-workflow.md](plugins/git-pr-workflows/commands/git-workflow.md)
- [plugins/incident-response/commands/incident-response.md](plugins/incident-response/commands/incident-response.md)
- [plugins/incident-response/commands/smart-fix.md](plugins/incident-response/commands/smart-fix.md)
- [plugins/multi-platform-apps/commands/multi-platform.md](plugins/multi-platform-apps/commands/multi-platform.md)
- [plugins/security-scanning/commands/security-hardening.md](plugins/security-scanning/commands/security-hardening.md)

</details>



Multi-agent workflows orchestrate multiple specialized agents to complete complex, multi-phase operations requiring domain expertise across different areas. These workflows coordinate agents sequentially or in parallel, passing context between phases to ensure coherent execution of operations like full-stack feature development, incident response, performance optimization, and system modernization.

For individual agent capabilities, see [Agents & Four-Tier Model Selection](#2.2). For command reference and basic usage, see [Commands & Multi-Agent Orchestration](#2.4). For plugin installation and management, see [Plugin Marketplace Architecture](#2.1).

## Core Architecture

Multi-agent workflows are defined as command files in plugin directories that use the `Task` tool to dispatch work to specialized agents based on `subagent_type` identifiers. While some workflows are sequential and phase-gated (using `.feature-dev/state.json` or similar for persistence), the **Agent Teams** plugin enables parallel execution of teammates in isolated environments.

### Workflow Execution Flow (Sequential vs. Parallel)

```mermaid
graph TB
    subgraph "Sequential Orchestration (e.g. full-stack-feature.md)"
        S_START["/full-stack-feature"] --> S_P1["Phase 1: Architecture<br/>(backend-architect)"]
        S_P1 --> S_CHECK["PHASE CHECKPOINT<br/>(User Approval)"]
        S_CHECK --> S_P2["Phase 2: Implementation<br/>(general-purpose)"]
        S_P2 --> S_STATE["state.json Persistence"]
    end

    subgraph "Parallel Orchestration (agent-teams plugin)"
        P_START["/team-spawn"] --> P_LEAD["team-lead Agent"]
        P_LEAD --> P_SPAWN["Task Tool: subagent_type"]
        P_SPAWN --> P_TM1["Teammate 1 (FE)"]
        P_SPAWN --> P_TM2["Teammate 2 (BE)"]
        P_TM1 --- P_COMM["Team Communication<br/>(broadcast/message)"]
        P_TM2 --- P_COMM
    end
    
    style S_CHECK fill:#f9f9f9
    style P_COMM fill:#f9f9f9
```

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:8-17](), [plugins/agent-teams/commands/team-spawn.md:22-63](), [plugins/agent-teams/README.md:15-28]()

### Workflow Command to Agent Mapping

The system maps high-level orchestration commands to specific specialized agent entities defined in the `marketplace.json`.

```mermaid
graph LR
    subgraph "Command Entity Space"
        C_FS["full-stack-feature.md<br/>/full-stack-feature"]
        C_IR["incident-response.md<br/>/incident-response"]
        C_PH["performance-optimization.md<br/>/performance-optimization"]
        C_TS["team-spawn.md<br/>/team-spawn"]
    end
    
    subgraph "Code Agent Space"
        A_BA["backend-architect<br/>(backend-development)"]
        A_IR["incident-responder<br/>(incident-response)"]
        A_PE["performance-engineer<br/>(application-performance)"]
        A_TL["team-lead<br/>(agent-teams)"]
    end
    
    C_FS --> A_BA
    C_IR --> A_IR
    C_PH --> A_PE
    C_TS --> A_TL
```

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:133-138](), [plugins/incident-response/commands/incident-response.md:71-76](), [plugins/application-performance/commands/performance-optimization.md:71-76](), [plugins/agent-teams/commands/team-spawn.md:72-80]()

## Orchestration Patterns

### Phase-Gated Sequential Workflows
Most standard orchestrators follow a strict sequential pattern with local state persistence to ensure reliability and resume-ability.
*   **State Management:** Workflows maintain a `.plugin-name/state.json` file to track `current_step`, `completed_steps`, and `files_created`. [plugins/full-stack-orchestration/commands/full-stack-feature.md:42-57]()
*   **Checkpoints:** `PHASE CHECKPOINT` markers require explicit `AskUserQuestion` tool calls to proceed, preventing autonomous runaway. [plugins/full-stack-orchestration/commands/full-stack-feature.md:154-168]()
*   **Local Scope:** Orchestrators are restricted to using subagents bundled within their own plugin or `general-purpose` agents. [plugins/full-stack-orchestration/commands/full-stack-feature.md:16]()

### Parallel Agent Teams
The `agent-teams` plugin introduces parallel execution where agents operate within a shared team context.
*   **File Ownership:** To prevent merge conflicts, agents use strict ownership strategies (directory or module-based). [plugins/agent-teams/skills/parallel-feature-development/SKILL.md:19-61]()
*   **Protocols:** Agents communicate via `message` (direct) or `broadcast` (global) types. [plugins/agent-teams/skills/team-communication-protocols/SKILL.md:19-51]()

## Standard Workflow Catalog

| Workflow | Plugin | Command | Primary Use Case | Key Agents |
| :--- | :--- | :--- | :--- | :--- |
| **Full-Stack Feature** | `full-stack-orchestration` | `/full-stack-feature` | End-to-end development across layers | `backend-architect`, `general-purpose` |
| **Incident Response** | `incident-response` | `/incident-response` | Rapid triage and resolution of outages | `incident-responder`, `debugger` |
| **Smart Fix** | `incident-response` | `/smart-fix` | Intelligent debugging and verified fixes | `error-detective`, `debugger` |
| **Performance Opt.** | `application-performance` | `/performance-optimization` | Profiling and systematic optimization | `performance-engineer`, `observability-engineer` |
| **Legacy Modernize** | `framework-migration` | `/legacy-modernize` | Strangulating legacy systems | `legacy-modernizer`, `architect-review` |
| **Data-Driven Feature**| `data-engineering` | `/data-driven-feature` | Features guided by A/B testing/EDA | `backend-architect`, `general-purpose` |
| **Comprehensive Review**| `comprehensive-review` | `/full-review` | Multi-dimensional quality audit | `code-reviewer`, `architect-review`, `security-auditor` |

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:1-4](), [plugins/incident-response/commands/incident-response.md:1-4](), [plugins/application-performance/commands/performance-optimization.md:1-4](), [plugins/framework-migration/commands/legacy-modernize.md:1-4](), [plugins/comprehensive-review/commands/full-review.md:1-4]()

## Detailed Workflow Guides (Child Pages)

For deep dives into specific orchestration patterns, refer to the following sub-pages:

*   **[Full-Stack Feature Development](#5.1)** — Coordinates agents through requirements, database design, and implementation. For details, see [Full-Stack Feature Development](#5.1).
*   **[Multi-Platform Development Workflow](#5.2)** — Explains the `multi-platform` command for building across web, iOS, and Android. For details, see [Multi-Platform Development Workflow](#5.2).
*   **[Incident Response & Smart Debugging](#5.3)** — Covers the `incident-response` and `smart-fix` workflows for rapid resolution. For details, see [Incident Response & Smart Debugging](#5.3).
*   **[Performance Optimization Workflow](#5.4)** — Systematic profiling and optimization of hot paths. For details, see [Performance Optimization Workflow](#5.4).
*   **[Comprehensive Code Review](#5.5)** — Multi-reviewer patterns for security and architecture. For details, see [Comprehensive Code Review](#5.5).
*   **[Legacy System Modernization](#5.6)** — Strategies for framework migration and technical debt reduction. For details, see [Legacy System Modernization](#5.6).
*   **[Data-Driven Feature Development](#5.7)** — Integrating A/B testing and statistical analysis. For details, see [Data-Driven Feature Development](#5.7).
*   **[Git & PR Automation Workflow](#5.8)** — Automated PR creation and coordination. For details, see [Git & PR Automation Workflow](#5.8).
*   **[Agent Teams & Parallel Workflows](#5.9)** — Detailed mechanics of parallel teammate spawning and communication. For details, see [Agent Teams & Parallel Workflows](#5.9).

## Best Practices for Orchestration

1.  **Check State Frequently:** If a workflow is interrupted, the orchestrator will look for `state.json` to resume. [plugins/full-stack-orchestration/commands/full-stack-feature.md:25-36]()
2.  **Order of Operations:** Never skip phases; architectural design MUST precede implementation. [plugins/full-stack-orchestration/commands/full-stack-feature.md:12]()
3.  **Output Persistence:** Every step MUST produce an output file in the designated `.workflow-name/` directory. [plugins/full-stack-orchestration/commands/full-stack-feature.md:13]()
4.  **Failure Handling:** If a subagent fails or a test fails, the orchestrator MUST halt immediately and ask for guidance. [plugins/full-stack-orchestration/commands/full-stack-feature.md:15]()

**Sources:** [plugins/full-stack-orchestration/commands/full-stack-feature.md:8-18](), [plugins/incident-response/commands/incident-response.md:9-17]()

---

