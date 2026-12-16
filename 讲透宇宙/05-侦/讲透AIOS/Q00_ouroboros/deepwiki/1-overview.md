<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/core/__init__.py](src/ouroboros/core/__init__.py)
- [src/ouroboros/core/directive.py](src/ouroboros/core/directive.py)
- [src/ouroboros/observability/logging.py](src/ouroboros/observability/logging.py)
- [tests/unit/core/test_directive.py](tests/unit/core/test_directive.py)
- [tests/unit/observability/test_logging.py](tests/unit/observability/test_logging.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)
- [tests/unit/test_main_entry_point.py](tests/unit/test_main_entry_point.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

Ouroboros is a **self-improving AI workflow system** designed to transform vague requirements into verified code through iterative crystallization. It operates on the principle that most AI coding failures stem from unclear inputs rather than poor execution. By forcing a Socratic interview and ontological analysis before any code is written, Ouroboros ensures that AI agents build the right thing the first time. [README.md:91-98](), [.claude-plugin/plugin.json:1-4]()

The system acts as a specification-first layer (the "Agent OS") between the user and AI coding agents (like Claude Code, Codex, or GitHub Copilot CLI), providing a structured loop: **Interview → Seed → Execute → Evaluate → Evolve**. [README.md:41-45](), [README.md:49-60](), [src/ouroboros/__init__.py:1-14]()

---

## Philosophy: Crystallization Through Evolution

Ouroboros implements a workflow where requirements are treated as living specifications that "crystallize" over time. This is modeled after the **Double Diamond** framework: [README.ko.md:63-78]()

1.  **The First Diamond (Wonder to Ontology):** Uses Socratic questioning to diverge (explore assumptions) and then converge (define a precise ontology). [README.ko.md:46-61]()
2.  **The Second Diamond (Design to Evaluation):** Executes the specification and converges on a verified result through a 3-stage evaluation gate. [README.ko.md:183-184]()

The "Ouroboros" name refers to the evolutionary loop where the output of evaluation feeds back as the input for the next generation's specification, refining the system's understanding until it converges on a stable solution (similarity $\ge 0.95$). [README.ko.md:167-178](), [README.ko.md:191-192]()

**Sources:** [README.md:151-175](), [README.ko.md:46-78](), [README.ko.md:191-192]()

---

## System Architecture: Hybrid Skill-MCP Design

Ouroboros uses a dual-layered architecture to integrate with AI agents. It combines a **Skills System** (natural language instructions for the AI) with an **MCP Server** (a Python backend providing specialized tools). [CLAUDE.md:10-42](), [.claude-plugin/plugin.json:22-23]()

### Technical Architecture Overview

The following diagram bridges the natural language "Skills" used by the AI agent to the underlying "Code Entities" in the Python backend.

**Diagram: Skill-to-Code Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace (AI Agent)"
        User["User Input"]
        SkillFile["SKILL.md Files<br/>skills/setup/SKILL.md<br/>skills/interview/SKILL.md"]
        AgentPersona["Agent Personas<br/>(socratic-interviewer, seed-architect)"]
    end
    
    subgraph "BridgeLayer (MCP)"
        MCPServer["MCPServerAdapter<br/>(mcp-server)"]
        ToolHandlers["Tool Handlers<br/>(InterviewHandler, GenerateSeedHandler,<br/>StartExecuteSeedHandler)"]
        SubagentBridge["ouroboros-bridge.ts<br/>(OpenCode Subagent Bridge)"]
    end
    
    subgraph "CodeEntitySpace (Python Core)"
        InterviewEngine["InterviewEngine<br/>src/ouroboros/bigbang/interview.py"]
        Orchestrator["OrchestratorRunner<br/>(src/ouroboros/execution/orchestrator.py)"]
        AutoPipeline["AutoPipelineState<br/>(src/ouroboros/auto/pipeline.py)"]
        EventStore["EventStore (SQLite)<br/>(src/ouroboros/persistence/event_store.py)"]
    end

    User --> SkillFile
    SkillFile --> AgentPersona
    SkillFile --> ToolHandlers
    MCPServer --> ToolHandlers
    MCPServer --> SubagentBridge
    
    ToolHandlers --> InterviewEngine
    ToolHandlers --> Orchestrator
    ToolHandlers --> AutoPipeline
    
    InterviewEngine --> EventStore
    Orchestrator --> EventStore
    AutoPipeline --> EventStore
```
**Sources:** [.claude-plugin/plugin.json:22-23](), [skills/setup/SKILL.md:1-40](), [src/ouroboros/__init__.py:12-14](), [CLAUDE.md:10-36](), [CHANGELOG.md:15-17]()

---

## Core Workflow Components

The system is composed of several specialized engines that manage the lifecycle of a requirement.

### 1. The Interview & Ambiguity Gate
Before execution, the `InterviewEngine` uses Socratic questioning to expose hidden assumptions. A mathematical **Ambiguity Score** acts as a gate; the system refuses to generate a `seed.yaml` specification until ambiguity is $\le 0.2$. [README.ko.md:205-212](), [README.ko.md:222-223]()

*   **Greenfield Weights:** Goal (40%), Constraints (30%), Success Criteria (30%). [README.ko.md:217-219]()
*   **Brownfield Weights:** Goal (35%), Constraints (25%), Success Criteria (25%), Context Clarity (15%). [README.ko.md:217-220]()

**Sources:** [README.ko.md:205-236](), [src/ouroboros/__init__.py:1-14](), [README.ko.md:215-221]()

### 2. The Seed Specification
The `seed.yaml` is an immutable specification containing the ontology, acceptance criteria (AC), and technical constraints. [README.ko.md:182](), [README.md:41-45]()

### 3. The Execution & Evaluation Pipeline
Execution is handled by the `OrchestratorRunner`. Once built, the code passes through a **3-stage Evaluation Gate**: [README.ko.md:183-184]()
1.  **Mechanical:** Lints, tests, and type checks ($0 cost).
2.  **Semantic:** LLM-based check of AC compliance.
3.  **Consensus:** Multi-model agreement on quality and architecture.

**Sources:** [README.md:57](), [README.md:159](), [README.ko.md:184]()

---

## Data Flow and Persistence

Ouroboros uses an **Event Sourcing** architecture. Every state change (an interview answer, a test failure, a spec mutation) is stored as an event in a local SQLite database via the `EventStore`. [README.md:68-70](), [pyproject.toml:11-19]() This allows for **Ralph mode**, which maintains persistent loops across sessions by reconstructing state from the ledger. [README.ko.md:193-203]()

**Diagram: Data Flow and State Reconstruction**
```mermaid
graph LR
    subgraph "ExecutionFlow"
        Action["ooo command / CLI"]
        Tool["MCP Tool / CLI Command"]
        Core["Python Core Logic"]
    end

    subgraph "Persistence (Event Sourcing)"
        EventStore["EventStore.append()<br/>(src/ouroboros/persistence/event_store.py)"]
        SQLite["~/.ouroboros/ouroboros.db<br/>(aiosqlite)"]
    end

    subgraph "StateReconstruction"
        Replay["EventStore.replay()"]
        Projector["LineageProjector / AutoPipelineState"]
        State["Current Session State"]
    end

    Action --> Tool
    Tool --> Core
    Core --> EventStore
    EventStore --> SQLite
    SQLite --> Replay
    Replay --> Projector
    Projector --> State
    State -.-> Core
```
**Sources:** [pyproject.toml:11-22](), [README.ko.md:195-203](), [src/ouroboros/__init__.py:12-13](), [README.md:68-70]()

---

## Deployment and Runtime Modes

Ouroboros supports multiple runtime configurations, detected during the `ooo setup` or `ouroboros setup` wizard. [skills/setup/SKILL.md:117-158](), [scripts/install.sh:147-193]()

| Mode | Entry Point | Backend Configuration |
| :--- | :--- | :--- |
| **Full Mode** | `ooo` commands in Claude Code | Python 3.12+ + MCP Server registered in `~/.claude/mcp.json`. [skills/setup/SKILL.md:146-147]() |
| **CLI Mode** | `ouroboros` in terminal | Python Typer App (`ouroboros.cli.main:app`). [pyproject.toml:33-34]() |
| **Plugin Only** | Skills in Claude Code | Markdown-based instructions from `.claude-plugin/`. [CLAUDE.md:3-8]() |
| **Copilot Mode** | `ooo` in GitHub Copilot CLI | MCP server registered in `~/.copilot/mcp-config.json`. [skills/setup/SKILL.md:18-19]() |
| **Kiro Mode** | `ooo` in Kiro CLI | MCP server registered in `~/.kiro/settings/mcp.json`. [README.md:121-123]() |

**Sources:** [skills/setup/SKILL.md:10-20](), [README.md:75-108](), [pyproject.toml:33-34](), [skills/setup/SKILL.md:31-32](), [CHANGELOG.md:14-17]()

---

