<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 4 User Guide · fetched 2026-11-16 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/bigbang/__init__.py](src/ouroboros/bigbang/__init__.py)
- [src/ouroboros/cli/commands/__init__.py](src/ouroboros/cli/commands/__init__.py)
- [src/ouroboros/cli/commands/qa.py](src/ouroboros/cli/commands/qa.py)
- [src/ouroboros/cli/main.py](src/ouroboros/cli/main.py)
- [src/ouroboros/core/ontology_aspect.py](src/ouroboros/core/ontology_aspect.py)
- [tests/e2e/test_cli_commands.py](tests/e2e/test_cli_commands.py)
- [tests/unit/core/test_ontology_aspect.py](tests/unit/core/test_ontology_aspect.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)

</details>



This guide provides practical instructions for using Ouroboros commands and features. It covers operating modes, the command ecosystem, and common interaction patterns.

For architectural details and implementation specifics, see [Architecture](#5). For setup instructions, see [Getting Started](#2). For conceptual background on the evolutionary loop and ontological thinking, see [Core Concepts](#3).

---

## Operating Modes

Ouroboros operates in two modes depending on whether the MCP server is installed and registered:

| Mode | Requirements | Available Commands | Use Case |
|------|-------------|-------------------|----------|
| **Plugin Mode** | Claude Code plugin only | `interview`, `seed`, `unstuck`, `auto`, `welcome` | Quick requirement clarification or one-command pipeline without system Python |
| **Full Mode** | Python 3.12+ + MCP server | All commands + 18+ MCP tools | Complete workflow with execution, evaluation, evolution, and TUI |

**Mode Detection:** All skills automatically check for MCP tool availability using `ToolSearch` (or `tool discovery query`) before deciding on an execution path. If MCP tools are found, the skill uses structured tool handlers (**Path A**). Otherwise, it falls back to agent-based prompt interactions (**Path B**). [skills/interview/SKILL.md:89-106]()

**Transition:** After generating your first seed in Plugin Mode, Ouroboros prompts you to run `ooo setup` to enable Full Mode features. The `welcome` skill also performs an explicit MCP check to guide users toward setup. [skills/welcome/SKILL.md:167-189]()

Sources: [skills/interview/SKILL.md:89-106](), [skills/seed/SKILL.md:35-46](), [skills/welcome/SKILL.md:167-189]()

---

## Command Ecosystem Overview

### Command-to-Workflow Stage Mapping

```mermaid
graph LR
    subgraph "Clarification Stage"
        interview["ooo interview"]
        seed["ooo seed"]
        auto["ooo auto"]
    end
    
    subgraph "Execution Stage"
        run["ooo run"]
        status["ooo status"]
    end
    
    subgraph "Verification Stage"
        evaluate["ooo evaluate"]
    end
    
    subgraph "Evolution Stage"
        evolve["ooo evolve"]
        unstuck["ooo unstuck"]
    end
    
    subgraph "Persistent Loop"
        ralph["ooo ralph"]
    end
    
    interview -->|"generates session_id"| seed
    seed -->|"produces seed.yaml"| run
    auto -->|"skips manual steps"| run
    run -->|"creates execution_id"| evaluate
    evaluate -->|"if needs refinement"| evolve
    evolve -->|"if stagnated"| unstuck
    unstuck -->|"reframes problem"| evolve
    
    ralph -->|"runs internally"| run
    ralph -->|"runs internally"| evaluate
    ralph -->|"runs internally"| evolve
    
    run -->|"monitor via"| status
    evolve -->|"monitor via"| status
```

**Diagram: Command Workflow Relationships**

Sources: [skills/interview/SKILL.md](), [skills/seed/SKILL.md](), [skills/run/SKILL.md](), [skills/evaluate/SKILL.md](), [skills/evolve/SKILL.md](), [skills/unstuck/SKILL.md](), [skills/ralph/SKILL.md](), [skills/status/SKILL.md](), [CLAUDE.md:10-36]()

### Complete Command Reference

| Command | Natural Language Trigger | Primary Function | Mode Required |
|---------|-------------------------|------------------|---------------|
| `ooo auto` | "auto", "one-command" | Goal → A-grade Seed → Execution pipeline | Plugin or Full |
| `ooo interview` | "interview me", "clarify requirements" | Socratic questioning to crystallize vague ideas | Plugin or Full |
| `ooo seed` | "crystallize", "generate seed" | Convert interview into YAML specification | Plugin or Full |
| `ooo run` | "execute seed", "ouroboros run" | Execute seed through orchestrator | Full |
| `ooo evaluate` | "evaluate this", "3-stage check" | Run mechanical→semantic→consensus verification | Full |
| `ooo evolve` | "evolve", "refine ontology" | Run evolutionary generations with Wonder→Reflect | Full |
| `ooo unstuck` | "I'm stuck", "think sideways" | Apply lateral thinking personas | Plugin or Full |
| `ooo ralph` | "don't stop", "until it works", "keep going" | Persistent loop until QA passes | Full |
| `ooo status` | "am I drifting?", "session status" | Check execution progress and goal drift | Full |
| `ooo welcome` | "welcome", "how do I start" | Interactive onboarding and preference setup | Plugin or Full |

For detailed documentation on each command, see [Command Overview](#4.1).

Sources: [skills/interview/SKILL.md:43](), [skills/seed/SKILL.md:29](), [skills/run/SKILL.md:20](), [skills/evaluate/SKILL.md:16](), [skills/unstuck/SKILL.md:16](), [skills/ralph/SKILL.md:23](), [skills/status/SKILL.md:19](), [skills/welcome/SKILL.md:195-205](), [CLAUDE.md:65-88]()

---

## MCP Tool Mapping to Code Entities

In Full Mode, commands invoke MCP tool handlers. The following diagram bridges the user interface to the core Python implementation.

```mermaid
graph TB
    subgraph "User Commands"
        cmd_interview["ooo interview"]
        cmd_seed["ooo seed"]
        cmd_run["ooo run"]
        cmd_evaluate["ooo evaluate"]
        cmd_evolve["ooo evolve"]
        cmd_unstuck["ooo unstuck"]
        cmd_ralph["ooo ralph"]
        cmd_status["ooo status"]
        cmd_auto["ooo auto"]
    end
    
    subgraph "MCP Tool Handlers"
        tool_interview["ouroboros_interview<br/>InterviewHandler"]
        tool_seed["ouroboros_generate_seed<br/>GenerateSeedHandler"]
        tool_exec_start["ouroboros_start_execute_seed<br/>StartExecuteSeedHandler"]
        tool_job_wait["ouroboros_job_wait<br/>JobWaitHandler"]
        tool_job_result["ouroboros_job_result<br/>JobResultHandler"]
        tool_eval["ouroboros_evaluate<br/>EvaluateHandler"]
        tool_evolve["ouroboros_evolve_step<br/>EvolveStepHandler"]
        tool_ralph["ouroboros_ralph<br/>RalphHandler"]
        tool_lateral["ouroboros_lateral_think<br/>LateralThinkHandler"]
        tool_status["ouroboros_session_status<br/>SessionStatusHandler"]
        tool_hud["ouroboros_ac_tree_hud<br/>ACTreeHudHandler"]
        tool_auto["ouroboros_auto<br/>AutoHandler"]
    end
    
    subgraph "Core Service Classes"
        InterviewEngine["InterviewEngine<br/>src/ouroboros/bigbang/__init__.py"]
        SeedGenerator["SeedGenerator<br/>src/ouroboros/seed/generator.py"]
        OrchestratorRunner["OrchestratorRunner<br/>src/ouroboros/orchestration/runner.py"]
        EvaluationPipeline["EvaluationPipeline<br/>src/ouroboros/evaluation/pipeline.py"]
        EvolutionaryLoop["EvolutionaryLoop<br/>src/ouroboros/evolution/loop.py"]
        JobManager["JobManager<br/>src/ouroboros/mcp/job_manager.py"]
        AutoPipeline["AutoPipeline<br/>src/ouroboros/auto/pipeline.py"]
        AutoStore["AutoStore<br/>src/ouroboros/auto/state.py"]
    end
    
    cmd_interview --> tool_interview
    cmd_seed --> tool_seed
    cmd_run --> tool_exec_start
    cmd_run --> tool_hud
    cmd_evaluate --> tool_eval
    cmd_evolve --> tool_evolve
    cmd_unstuck --> tool_lateral
    cmd_ralph --> tool_ralph
    cmd_status --> tool_status
    cmd_auto --> tool_auto
    
    tool_interview --> InterviewEngine
    tool_seed --> SeedGenerator
    tool_exec_start --> JobManager
    tool_eval --> EvaluationPipeline
    tool_evolve --> JobManager
    tool_lateral --> EvolutionaryLoop
    tool_status --> OrchestratorRunner
    tool_hud --> JobManager
    tool_auto --> AutoPipeline
    tool_status --> AutoStore
    
    JobManager --> OrchestratorRunner
    JobManager --> EvolutionaryLoop
```

**Diagram: Command-to-Code Entity Mapping**

The MCP server exposes tool handlers which delegate to core service classes. Deferred tools are often prefixed with `mcp__plugin_ouroboros_ouroboros__` in Claude Code sessions. [skills/interview/SKILL.md:99]() Note that `ooo auto` authoring phases run in-process within the Ouroboros MCP server. [src/ouroboros/cli/main.py:84-93]()

Sources: [skills/interview/SKILL.md:99](), [skills/run/SKILL.md:42](), [skills/ralph/SKILL.md:59-64](), [src/ouroboros/cli/main.py:81-110](), [src/ouroboros/cli/commands/status.py:16-26]()

---

## Skill Files and Agent Personas

In Plugin Mode or for high-level logic, Ouroboros uses Skill files (procedural logic) and Agent files (personas):

```mermaid
graph LR
    subgraph "Skill Files"
        skill_interview["skills/interview/SKILL.md"]
        skill_seed["skills/seed/SKILL.md"]
        skill_run["skills/run/SKILL.md"]
        skill_evaluate["skills/evaluate/SKILL.md"]
        skill_evolve["skills/evolve/SKILL.md"]
        skill_unstuck["skills/unstuck/SKILL.md"]
        skill_ralph["skills/ralph/SKILL.md"]
        skill_welcome["skills/welcome/SKILL.md"]
    end
    
    subgraph "Agent Personas"
        agent_interviewer["ouroboros:socratic-interviewer"]
        agent_architect["ouroboros:seed-architect"]
        agent_evaluator["ouroboros:evaluator"]
        agent_contrarian["ouroboros:contrarian"]
        agent_hacker["ouroboros:hacker"]
        agent_simplifier["ouroboros:simplifier"]
    end
    
    skill_interview -.uses.-> agent_interviewer
    skill_seed -.uses.-> agent_architect
    skill_evaluate -.uses.-> agent_evaluator
    skill_unstuck -.uses.-> agent_contrarian
    skill_unstuck -.uses.-> agent_hacker
    skill_unstuck -.uses.-> agent_simplifier
```

**Diagram: Skill and Agent File Relationships**

Each skill file defines how to load MCP tools via `ToolSearch` and provides instructions for both MCP-enabled (Path A) and Fallback (Path B) paths. [CLAUDE.md:12-38]()

Sources: [skills/interview/SKILL.md:106-145](), [skills/seed/SKILL.md:48-88](), [skills/run/SKILL.md:34-46](), [skills/unstuck/SKILL.md:75-85](), [CLAUDE.md:12-38]()

---

## Basic Workflow Patterns

### Pattern 1: Greenfield Project (From Scratch)
The standard flow starts with `ooo interview` to reach an ambiguity score ≤ 0.2, followed by `ooo seed` to generate the specification. [skills/interview/SKILL.md:12-13]()

### Pattern 2: Brownfield Project (Existing Codebase)
When `ooo interview` is invoked in an existing project, the system performs a version check and repository inspection. It identifies the tech stack from exact local files before asking the user. [skills/interview/SKILL.md:18-21]()

### Pattern 3: Evolutionary Refinement
Use `ooo evolve` to iteratively refine the ontology and acceptance criteria. The loop continues until ontology similarity reaches a convergence threshold or max generations are hit. [skills/evolve/SKILL.md:1-18]()

### Pattern 4: Persistent Loop (Ralph Mode)
Use `ooo ralph` for long-running tasks. It executes a loop of evolution steps until QA passes, convergence is reached, or `max_generations` (default 10) is reached. [skills/ralph/SKILL.md:27-30]()

---

## TUI Monitoring

For real-time monitoring of background jobs (started via `ooo run`, `ooo evolve`, or `ooo ralph`), use the Terminal UI. [src/ouroboros/cli/main.py:114-125]()

```bash
# Launch the TUI monitor
ouroboros tui monitor
# or shorthand
ouroboros monitor
```

The TUI provides a visual representation of the AC tree, execution phases, and progress counters without consuming the LLM context window. [skills/run/SKILL.md:79-91]()

Sources: [src/ouroboros/cli/main.py:114-125](), [skills/run/SKILL.md:79-91](), [src/ouroboros/cli/commands/tui.py:10-20]()

---

## Detailed Sub-Pages

For more specific guidance, refer to the following child pages:

- **[Command Overview](#4.1)**: Detailed guide for every `ooo` command, including `interview`, `run`, `evaluate`, and the `auto` pipeline.
- **[The MCP Server](#4.2)**: How to configure and interact with the MCP tool handlers, including runtime-specific guides for Claude Code, OpenCode, and Copilot CLI.
- **[TUI Monitoring](#4.3)**: Using the terminal UI (Python Textual and Rust-based) for live session tracking.
- **[Workflows and Patterns](#4.4)**: Advanced recipes for brownfield exploration, PR-based workflows, and lateral thinking.
- **[PM Interview and PRD Generation](#4.5)**: Guide to using `ooo pm` for product manager-focused interviews and PRD generation.

---

