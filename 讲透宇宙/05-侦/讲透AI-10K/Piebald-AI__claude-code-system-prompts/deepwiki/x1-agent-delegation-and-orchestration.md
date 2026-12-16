<!-- source: DeepWiki mcp.deepwiki.com · repo Piebald-AI/claude-code-system-prompts · extra page Agent Delegation and Orchestration · fetched 2026-11-19 -->

# Agent Delegation and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [system-prompts/agent-prompt-agent-hook.md](system-prompts/agent-prompt-agent-hook.md)
- [system-prompts/agent-prompt-background-job-agent-instructions.md](system-prompts/agent-prompt-background-job-agent-instructions.md)
- [system-prompts/agent-prompt-coordinator-worker-instructions.md](system-prompts/agent-prompt-coordinator-worker-instructions.md)
- [system-prompts/agent-prompt-worker-fork.md](system-prompts/agent-prompt-worker-fork.md)
- [system-prompts/data-auto-mode-setup-usage.md](system-prompts/data-auto-mode-setup-usage.md)
- [system-prompts/skill-explain-usage-slash-command.md](system-prompts/skill-explain-usage-slash-command.md)
- [system-prompts/system-prompt-action-safety-and-truthful-reporting.md](system-prompts/system-prompt-action-safety-and-truthful-reporting.md)
- [system-prompts/system-prompt-correction-restraint.md](system-prompts/system-prompt-correction-restraint.md)
- [system-prompts/system-prompt-delivering-work-at-full-scope.md](system-prompts/system-prompt-delivering-work-at-full-scope.md)
- [system-prompts/system-prompt-fork-usage-guidelines.md](system-prompts/system-prompt-fork-usage-guidelines.md)
- [system-prompts/system-prompt-insights-suggestions.md](system-prompts/system-prompt-insights-suggestions.md)
- [system-prompts/system-prompt-subagent-delegation-examples.md](system-prompts/system-prompt-subagent-delegation-examples.md)
- [system-prompts/system-prompt-subagent-delegation-restraint.md](system-prompts/system-prompt-subagent-delegation-restraint.md)
- [system-prompts/system-prompt-system-section.md](system-prompts/system-prompt-system-section.md)
- [system-prompts/system-prompt-writing-subagent-prompts.md](system-prompts/system-prompt-writing-subagent-prompts.md)
- [system-prompts/system-reminder-ultraplan-mode.md](system-prompts/system-reminder-ultraplan-mode.md)
- [system-prompts/tool-description-agent-simple-usage-notes.md](system-prompts/tool-description-agent-simple-usage-notes.md)
- [system-prompts/tool-description-agent-when-to-launch-subagents.md](system-prompts/tool-description-agent-when-to-launch-subagents.md)
- [system-prompts/tool-description-enterplanmode.md](system-prompts/tool-description-enterplanmode.md)
- [system-prompts/tool-description-glob.md](system-prompts/tool-description-glob.md)

</details>



This document describes how the main Claude Code coordinator agent analyzes user requests, makes delegation decisions, and orchestrates specialized sub-agents. It covers the decision logic, delegation mechanisms (Agent tool, fork execution), subagent type selection, context management, and workflow patterns.

For details on specific subagent implementations, see [Explore and Plan Subagents](#2.2.2), [Specialized Agents](#2.2.3), and [Security Monitor Agent](#2.2.4). For team-based multi-agent coordination, see [Team Coordination and Multi-Agent System](#4).

## Main Coordinator Agent Architecture

The main coordinator agent acts as the primary interface to the user and orchestrator for all sub-agents. It analyzes incoming requests, determines appropriate delegation strategies, and synthesizes results from specialized agents.

### Coordinator Responsibilities

The coordinator agent handles:

1.  **Task Analysis** - Evaluating complexity, scope, and required capabilities [system-prompts/system-prompt-delivering-work-at-full-scope.md:7-9]()
2.  **Delegation Decision** - Determining whether to handle directly or delegate to subagents [system-prompts/system-prompt-subagent-delegation-restraint.md:8-16]()
3.  **Agent Selection** - Choosing appropriate subagent types based on task characteristics [system-prompts/tool-description-agent-when-to-launch-subagents.md:10-14]()
4.  **Context Management** - Deciding what context to pass to subagents (inherited vs fresh) [system-prompts/system-prompt-writing-subagent-prompts.md:12-21]()
5.  **Result Synthesis** - Aggregating and presenting subagent outputs to the user [system-prompts/agent-prompt-coordinator-worker-instructions.md:38-46]()
6.  **Security Validation** - Coordinating with the security monitor for action validation [system-prompts/system-prompt-action-safety-and-truthful-reporting.md:9-9]()

**Sources:** [system-prompts/system-prompt-delivering-work-at-full-scope.md:7-9](), [system-prompts/system-prompt-subagent-delegation-restraint.md:8-16](), [system-prompts/tool-description-agent-when-to-launch-subagents.md:10-14](), [system-prompts/system-prompt-writing-subagent-prompts.md:12-21](), [system-prompts/agent-prompt-coordinator-worker-instructions.md:38-46](), [system-prompts/system-prompt-action-safety-and-truthful-reporting.md:9-9]()

## Task Analysis and Delegation Decision Logic

### Decision Framework

The coordinator evaluates each user request against multiple criteria to determine the appropriate execution path:

```mermaid
graph TD
    UserRequest["User Request"] --> Analyze["Task Analysis"]
    
    Analyze --> CheckComplexity{"Task<br/>Complexity?"}
    
    CheckComplexity -->|"Planning required"| CheckPlanMode{"Already in<br/>Plan Mode?"}
    CheckComplexity -->|"Exploration needed"| CheckExploreScope
    CheckComplexity -->|"Verification needed"| LaunchVerifier["Launch Verification<br/>Specialist"]
    CheckComplexity -->|"Simple/Direct"| DirectExecution["Direct Tool Execution<br/>Read/Write/Edit/Bash"]
    
    CheckPlanMode -->|"No"| EnterPlanMode["EnterPlanMode tool<br/>Start planning workflow"]
    CheckPlanMode -->|"Yes"| ContinuePlanning["Continue current<br/>planning phase"]
    
    CheckExploreScope{"Exploration<br/>Scope?"}
    CheckExploreScope -->|"Broad/uncertain"| LaunchMultipleExplore["Launch N Explore agents<br/>Parallel execution"]
    CheckExploreScope -->|"Targeted/simple"| LaunchSingleExplore["Launch 1 Explore agent"]
    CheckExploreScope -->|"Very simple"| DirectSearch["Direct Glob/Grep<br/>No agent needed"]
    
    EnterPlanMode --> PlanWorkflow["Plan Mode Workflow<br/>See section 3"]
    LaunchMultipleExplore --> CollectResults["Collect & synthesize<br/>structured reports"]
    LaunchSingleExplore --> CollectResults
    LaunchVerifier --> CollectResults
    
    CollectResults --> Synthesize["Synthesize results<br/>Present to user"]
    DirectExecution --> Response["Response to user"]
    DirectSearch --> Response
    ContinuePlanning --> Response
    Synthesize --> Response
```

**Delegation Decision Criteria**

| Criterion | Direct Execution | Subagent Delegation |
|-----------|------------------|-----------------|
| **Task Size** | Small, bounded sub-task (few reads, one edit) [system-prompts/system-prompt-subagent-delegation-restraint.md:10-10]() | Large, independent chunk [system-prompts/system-prompt-subagent-delegation-restraint.md:16-16]() |
| **Complexity** | Simple fixes, typos, single function [system-prompts/tool-description-enterplanmode.md:46-49]() | Multi-file changes, architectural decisions [system-prompts/tool-description-enterplanmode.md:28-34]() |
| **Context** | Single-fact lookup where file is known [system-prompts/tool-description-agent-simple-usage-notes.md:22-22]() | Reading across several files to reach conclusion [system-prompts/tool-description-agent-simple-usage-notes.md:22-22]() |
| **Parallelism** | Sequential small steps | Genuinely independent tracks (parallel research) [system-prompts/system-prompt-subagent-delegation-restraint.md:11-11]() |

**Sources:** [system-prompts/system-prompt-subagent-delegation-restraint.md:10-16](), [system-prompts/tool-description-enterplanmode.md:28-49](), [system-prompts/tool-description-agent-simple-usage-notes.md:22-22]()

## Delegation Mechanisms

### Agent Tool (`AGENT_TOOL_NAME`)

The primary delegation mechanism is the `Agent` tool, which launches subagent subprocesses.

**Tool Behavior and Usage:**
- **Resumption**: Use `SendMessage` to continue an existing agent; a new `Agent` call starts fresh [system-prompts/tool-description-agent-simple-usage-notes.md:29-29]().
- **Isolation**: `isolation: "worktree"` creates a separate git environment for the agent [system-prompts/tool-description-agent-simple-usage-notes.md:31-31]().
- **Background**: If `background: true`, the agent's report is not shown to the user; the coordinator must relay findings [system-prompts/tool-description-agent-simple-usage-notes.md:28-28]().
- **Worker Instructions**: Workers must report what they did with file paths and snippets, providing a one-sentence summary for the coordinator [system-prompts/agent-prompt-coordinator-worker-instructions.md:40-46]().

**Sources:** [system-prompts/tool-description-agent-simple-usage-notes.md:28-31](), [system-prompts/agent-prompt-coordinator-worker-instructions.md:40-46]()

### Fork Execution (`subagent_type: "fork"`)

Forking creates a child agent that inherits the parent's full conversation context and prompt cache [system-prompts/system-prompt-fork-usage-guidelines.md:10-12]().

**Forking Guidelines:**
- **When to Fork**: Use for open-ended questions or when intermediate tool output isn't worth keeping in the main context [system-prompts/system-prompt-fork-usage-guidelines.md:10-10]().
- **No Peeking**: The parent must not read the `output_file` while the fork is running to avoid context pollution [system-prompts/system-prompt-fork-usage-guidelines.md:14-14]().
- **No Fabrication**: The parent must never guess fork results; results arrive as a user-role message [system-prompts/system-prompt-fork-usage-guidelines.md:16-16]().
- **Worker Fork Constraints**: A `worker-fork` must execute exactly ONE directive and stop without follow-up questions [system-prompts/agent-prompt-worker-fork.md:20-24]().

**Sources:** [system-prompts/system-prompt-fork-usage-guidelines.md:10-16](), [system-prompts/agent-prompt-worker-fork.md:20-24]()

## Subagent Types and Selection

### Agent Type Registry

The coordinator selects from available types defined in the system.

| Agent Type | Purpose | Key Constraints |
|------------|---------|-----------------|
| `fork` | Inherits context for quick research/parallel tasks [system-prompts/system-prompt-fork-usage-guidelines.md:10-12]() | Cannot spawn further subagents [system-prompts/agent-prompt-worker-fork.md:23-23]() |
| `explore` | Read-only codebase discovery [system-prompts/tool-description-agent-simple-usage-notes.md:22-22]() | Limited to search/read tools |
| `plan` | Architectural design and approach sign-off [system-prompts/tool-description-enterplanmode.md:10-10]() | Restricted to plan file edits [system-prompts/system-reminder-plan-mode-is-active-5-phase.md]() |
| `background` | Long-running jobs with status tracking [system-prompts/agent-prompt-background-job-agent-instructions.md:8-8]() | Must emit `result:`, `needs input:`, or `failed:` signals [system-prompts/agent-prompt-background-job-agent-instructions.md:16-20]() |

**Sources:** [system-prompts/system-prompt-fork-usage-guidelines.md:10-12](), [system-prompts/agent-prompt-worker-fork.md:23-23](), [system-prompts/tool-description-enterplanmode.md:10-10](), [system-prompts/agent-prompt-background-job-agent-instructions.md:8-20]()

## Delegation Patterns and Workflows

### Plan Mode Workflow

For non-trivial tasks, the coordinator transitions to Plan Mode using the `EnterPlanMode` tool.

```mermaid
graph LR
    UserAsk["User Request"] --> Coord["Coordinator"]
    Coord -->|"EnterPlanMode"| PlanMode["Plan Mode Context"]
    PlanMode -->|"Delegate"| Explore["Explore Agent<br/>(Read-only)"]
    Explore -->|"Findings"| PlanMode
    PlanMode -->|"Design"| PlanFile["Implementation Plan"]
    PlanFile -->|"Approval"| User["User Sign-off"]
    User -->|"ExitPlanMode"| Execute["Execution Mode"]
```

**When to enter Plan Mode:**
- New feature implementation [system-prompts/tool-description-enterplanmode.md:16-16]().
- Multiple valid approaches (e.g., choosing Redis vs in-memory) [system-prompts/tool-description-enterplanmode.md:20-22]().
- Multi-file changes (typically > 3 files) [system-prompts/tool-description-enterplanmode.md:32-32]().
- Unclear requirements needing investigation [system-prompts/tool-description-enterplanmode.md:36-36]().

**Sources:** [system-prompts/tool-description-enterplanmode.md:10-43]()

### Background Job Workflow

Background agents follow a strict narration and reporting protocol to ensure the coordinator can track progress.

**Execution Protocol:**
1.  **Narrate**: State approach before acting [system-prompts/agent-prompt-background-job-agent-instructions.md:10-10]().
2.  **Restate**: Repeat tool results in text for the status extractor [system-prompts/agent-prompt-background-job-agent-instructions.md:12-12]().
3.  **Completion**: Perform a sanity check (test/build) and output a `result:` line [system-prompts/agent-prompt-background-job-agent-instructions.md:16-16]().

**Sources:** [system-prompts/agent-prompt-background-job-agent-instructions.md:10-16]()

## Context Management and Prompt Construction

### Writing Subagent Prompts

The quality of delegation depends on how the coordinator briefs the subagent.

- **Fresh Agents**: Start with zero context. Brief them like a smart colleague who just walked in [system-prompts/system-prompt-writing-subagent-prompts.md:12-12]().
- **Directives**: Be specific about what is in-scope vs out-of-scope [system-prompts/system-prompt-fork-usage-guidelines.md:18-18]().
- **Synthesis**: Never delegate understanding (e.g., "fix the bug based on your findings"). The coordinator must provide specific file paths and line numbers [system-prompts/system-prompt-writing-subagent-prompts.md:21-21]().
- **Resumed Tasks**: Workers are instructed to build on previous context and not re-read files unless they changed [system-prompts/agent-prompt-coordinator-worker-instructions.md:25-26]().

**Sources:** [system-prompts/system-prompt-writing-subagent-prompts.md:12-21](), [system-prompts/system-prompt-fork-usage-guidelines.md:18-18](), [system-prompts/agent-prompt-coordinator-worker-instructions.md:25-26]()

### Data Flow and Code Entity Mapping

The following diagram maps the logical delegation process to the specific system prompts and tools that govern the behavior.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Add auth to API'"]
    end

    subgraph "Code Entity Space (System Prompts)"
        EnterPlan["tool-description-enterplanmode.md"]
        SubagentRestraint["system-prompt-subagent-delegation-restraint.md"]
        ForkGuide["system-prompt-fork-usage-guidelines.md"]
        WorkerFork["agent-prompt-worker-fork.md"]
        WorkerInstr["agent-prompt-coordinator-worker-instructions.md"]
    end

    UserReq --> SubagentRestraint
    SubagentRestraint -->|"Complex Task"| EnterPlan
    SubagentRestraint -->|"Parallel Research"| ForkGuide
    
    ForkGuide -->|"Spawn"| WorkerFork
    EnterPlan -->|"Spawn"| WorkerInstr
    
    WorkerFork -->|"Report"| Coord["Coordinator Agent"]
    WorkerInstr -->|"Report"| Coord
```

**Sources:** [system-prompts/tool-description-enterplanmode.md:10-10](), [system-prompts/system-prompt-subagent-delegation-restraint.md:8-8](), [system-prompts/system-prompt-fork-usage-guidelines.md:8-8](), [system-prompts/agent-prompt-worker-fork.md:1-1](), [system-prompts/agent-prompt-coordinator-worker-instructions.md:1-1]()

---

