# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/config-reference.md](docs/config-reference.md)
- [docs/contributing/findings-registry.md](docs/contributing/findings-registry.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/guides/windows-wsl-troubleshooting.md](docs/guides/windows-wsl-troubleshooting.md)
- [docs/platform-support.md](docs/platform-support.md)
- [docs/runtime-capability-matrix.md](docs/runtime-capability-matrix.md)
- [docs/runtime-guides/claude-code.md](docs/runtime-guides/claude-code.md)
- [docs/runtime-guides/codex.md](docs/runtime-guides/codex.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [src/ouroboros/cli/commands/setup.py](src/ouroboros/cli/commands/setup.py)
- [tests/unit/cli/test_setup.py](tests/unit/cli/test_setup.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of how to install and begin using Ouroboros. It covers the basic installation paths, first commands, and system architecture to help you understand how the pieces fit together. For detailed installation steps, see [Installation and Setup](#2.1). For your first complete workflow, see [Your First Interview](#2.2). To understand the architectural differences between modes, see [Understanding Plugin vs Full Mode](#2.3).

---

## Prerequisites

Before installing Ouroboros, you need:

| Requirement | Plugin Mode | Full Mode (MCP) | Standalone CLI |
|-------------|-------------|-----------------|----------------|
| **AI Agent CLI** | ✓ Claude Code | ✓ Codex/Kiro/Copilot | ✗ Not required |
| **Python 3.12+** | ✗ Not required | ✓ Required | ✓ Required |
| **uv or pip** | ✗ Not required | ✓ Recommended | ✓ Required |
| **API Keys** | ✗ Not required | ✗ (via Agent) | ✓ Required |

**Sources:** [scripts/install.sh:16-16](), [pyproject.toml:9-9](), [docs/getting-started.md:156-165]()

---

## Installation Paths

Ouroboros offers multiple installation modes depending on your preferred runtime environment:

### Recommended: Claude Code Plugin (`ooo`)
Install via the Claude marketplace to use Ouroboros skills directly within your AI agent sessions. This is the fastest way to get started without managing Python environments.

```bash
# In your terminal
claude plugin marketplace add Q00/ouroboros
claude plugin install ouroboros@ouroboros
```

Then inside a Claude Code session:
```
ooo setup
```
**Sources:** [README.md:153-155](), [docs/getting-started.md:12-28](), [docs/getting-started.md:93-107]()

### Standalone CLI (`ouroboros`)
Use the standard Python package for terminal-based workflows or other runtimes like Codex, OpenCode, or GitHub Copilot CLI.

```bash
# Recommended installer (auto-detects environment)
curl -fsSL https://raw.githubusercontent.com/Q00/ouroboros/main/scripts/install.sh | bash

# Or via pip
pip install 'ouroboros-ai[all]'
ouroboros setup
```
**Sources:** [README.md:105-107](), [README.md:159-165](), [scripts/install.sh:1-12]()

---

## MCP Server Registration Architecture

The `setup` command [src/ouroboros/cli/commands/setup.py:144-148]() configures the Model Context Protocol (MCP) server to bridge your agent runtime with the Ouroboros engine. It detects whether to use `uvx`, a direct binary, or `python3 -m` [src/ouroboros/cli/commands/setup.py:59-82]().

**Ouroboros System Bridge**
```mermaid
graph TB
    subgraph "Agent_Runtime_Layer"
        [ClaudeCode] --> ["Claude Code session"]
        [CodexCLI] --> ["Codex CLI session"]
        [CopilotCLI] --> ["GitHub Copilot CLI"]
    end
    
    subgraph "MCP_Configuration"
        [ClaudeConfig] --> ["~/.claude/mcp.json"]
        [CodexConfig] --> ["~/.codex/config.toml"]
        [CopilotConfig] --> ["~/.copilot/mcp-config.json"]
    end
    
    subgraph "MCP_Server_Process"
        [MCPServe] --> ["ouroboros mcp serve"]
        [MCPServerAdapter] --> ["MCPServerAdapter"]
        [ToolHandlers] --> ["ToolHandlers (interview, auto, run)"]
    end
    
    subgraph "Core_Logic"
        [InterviewEngine] --> ["InterviewEngine"]
        [AutoPipelineState] --> ["AutoPipelineState"]
        [EventStore] --> ["EventStore (ouroboros.db)"]
    end
    
    [ClaudeCode] --> [ClaudeConfig]
    [CodexCLI] --> [CodexConfig]
    [CopilotCLI] --> [CopilotConfig]
    
    [ClaudeConfig] --> [MCPServe]
    [CodexConfig] --> [MCPServe]
    [CopilotConfig] --> [MCPServe]
    
    [MCPServe] --> [MCPServerAdapter]
    [MCPServerAdapter] --> [ToolHandlers]
    [ToolHandlers] --> [InterviewEngine]
    [ToolHandlers] --> [AutoPipelineState]
    [InterviewEngine] --> [EventStore]
    [AutoPipelineState] --> [EventStore]
```

**Key Components:**
- **~/.claude/mcp.json**: Global config where `_ensure_claude_mcp_entry` [src/ouroboros/cli/commands/setup.py:85-142]() registers the server.
- **AutoPipelineState**: Manages the high-level `ooo auto` workflow across interview and execution phases [docs/cli-reference.md:168-172]().
- **EventStore**: Persistent storage for the specification-first workflow engine [README.md:59-59]().

**Sources:** [src/ouroboros/cli/commands/setup.py:59-142](), [docs/getting-started.md:164-165](), [README.md:59-66]()

---

## Your First Command Sequence

After setup, use `ooo auto` (or `ouroboros auto`) for a guided pipeline, or the manual sequence below to transform an idea into a specification:

```bash
# 1. Start a Socratic interview
# CLI: ouroboros init "Build a personal finance tracker"
# Claude: ooo interview "Build a personal finance tracker"

# 2. Answer clarifying questions
# Goal: Ambiguity score ≤ 0.2

# 3. Generate the seed
# ooo seed -> outputs YAML specification
```

**Seed Specification Example:**
```yaml
goal: "Build a personal finance tracker"
ontology:
  entities: [Transaction, Category, Budget]
acceptance_criteria:
  - "Store transactions in SQLite"
  - "Calculate monthly spending by category"
metadata:
  ambiguity_score: 0.15
  seed_id: "seed_finance_123"
```

**Sources:** [docs/cli-reference.md:56-62](), [README.md:111-113](), [docs/getting-started.md:23-28]()

---

## Command Execution Flow

This diagram illustrates how a command moves from user input to code execution through the `Orchestrator`:

**Natural Language to Code Dispatch**
```mermaid
graph LR
    subgraph "Entry_Points"
        [CLI] --> ["ouroboros run"]
        [Skill] --> ["ooo auto (Skill)"]
    end

    subgraph "CLI_MCP_Layer"
        [AutoCmd] --> ["cli/commands/auto.py"]
        [AutoHandler] --> ["mcp/tools/auto_handler.py"]
        [RunCmd] --> ["cli/commands/run.py"]
    end

    subgraph "Orchestration"
        [AutoPipeline] --> ["AutoPipelineState"]
        [OrchestratorRunner] --> ["OrchestratorRunner"]
    end

    subgraph "Runtimes"
        [ClaudeRuntime] --> ["ClaudeCodeAdapter"]
        [CodexRuntime] --> ["CodexCliRuntime"]
        [CopilotRuntime] --> ["CopilotCliRuntime"]
    end

    [CLI] --> [RunCmd]
    [Skill] --> [AutoHandler]
    [AutoHandler] --> [AutoPipeline]
    [AutoPipeline] --> [OrchestratorRunner]
    [RunCmd] --> [OrchestratorRunner]
    [OrchestratorRunner] --> [ClaudeRuntime]
    [OrchestratorRunner] --> [CodexRuntime]
    [OrchestratorRunner] --> [CopilotRuntime]
```

**Key Code Entities:**
- **AutoPipelineState**: The state machine driving the `interview -> seed -> run` transition [docs/cli-reference.md:168-172]().
- **OrchestratorRunner**: Manages the execution of workflows from crystallized seed files [README.md:59-59]().
- **Runtime Adapters**: Backend-specific implementations (e.g., `ClaudeCodeAdapter`) that translate Ouroboros actions into agent commands [README.md:143-146]().

**Sources:** [docs/cli-reference.md:83-108](), [src/ouroboros/cli/commands/setup.py:166-200](), [README.md:115-115]()

---

## Environment Detection

The `setup` command performs automated discovery of your local environment:

1. **Runtime Detection**: Scans `PATH` for `claude`, `codex`, `opencode`, `hermes`, `gemini`, `goose`, `kiro-cli`, and `copilot` [src/ouroboros/cli/commands/setup.py:166-200]().
2. **Installation Method**: Determines if Ouroboros is running via `uvx`, `pipx`, or `pip` to build the correct MCP command [src/ouroboros/cli/commands/setup.py:59-82]().
3. **Configuration**: Writes defaults to `~/.ouroboros/config.yaml` [src/ouroboros/cli/commands/setup.py:155-164]().

**Sources:** [src/ouroboros/cli/commands/setup.py:59-82](), [src/ouroboros/cli/commands/setup.py:166-200](), [docs/getting-started.md:169-173]()

---

## Monitoring with TUI

For long-running executions or complex evolutionary loops, use the Terminal UI (TUI) to monitor progress in real-time.

```bash
ouroboros tui monitor
```
The TUI provides a live dashboard showing real-time progress, cost tracking, and quality assurance progress [docs/cli-reference.md:49-51]().

**Sources:** [docs/cli-reference.md:49-51](), [pyproject.toml:30-30]()

---

## Next Steps

- **[Installation and Setup](#2.1)** — Detailed guide for pip, uv, and marketplace installs.
- **[Your First Interview](#2.2)** — Deep dive into the Socratic process and seed generation.
- **[Understanding Plugin vs Full Mode](#2.3)** — Comparing lightweight vs. persistent execution modes.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/config-reference.md](docs/config-reference.md)
- [docs/contributing/findings-registry.md](docs/contributing/findings-registry.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/guides/windows-wsl-troubleshooting.md](docs/guides/windows-wsl-troubleshooting.md)
- [docs/platform-support.md](docs/platform-support.md)
- [docs/runtime-capability-matrix.md](docs/runtime-capability-matrix.md)
- [docs/runtime-guides/claude-code.md](docs/runtime-guides/claude-code.md)
- [docs/runtime-guides/codex.md](docs/runtime-guides/codex.md)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/cli/commands/setup.py](src/ouroboros/cli/commands/setup.py)
- [tests/unit/cli/test_setup.py](tests/unit/cli/test_setup.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)

</details>



This page covers the installation and initial configuration of Ouroboros. It explains the installation via the automated shell script, marketplace plugins, manual methods (pip/uv), and the guided setup wizard.

---

## Prerequisites

### Required for All Modes
- **Python 3.12+** — Required for the core engine and MCP server [docs/getting-started.md:46](), [docs/getting-started.md:161]().
- **uv** (recommended) or **pip/pipx** — For package management [docs/getting-started.md:136-148]().
- **A supported runtime CLI** — Claude Code, Codex CLI, OpenCode, Hermes, Gemini, Kiro, or GitHub Copilot CLI [docs/getting-started.md:160-165](), [src/ouroboros/cli/commands/setup.py:167-200]().

### Checking Your Environment
The setup wizard automatically performs environment detection [skills/setup/SKILL.md:117-147](). You can also check manually:

```bash
# Check Python version (Must be >= 3.12)
python3 --version

# Check for uv (Preferred installer)
uv --version

# Check for Claude Code
claude --version
```

**Sources**: [skills/setup/SKILL.md:117-147](), [docs/getting-started.md:46](), [src/ouroboros/cli/commands/setup.py:121-125]()

---

## Installation Methods

### 1. Automated Installation (Recommended)
The universal installer script auto-detects your environment and installs the correct extras for your available runtimes.

```bash
curl -fsSL https://raw.githubusercontent.com/Q00/ouroboros/main/scripts/install.sh | bash
```

The script logic:
1. **Installer Selection**: Prioritizes `uv` > `pipx` > `pip` [skills/setup/SKILL.md:181-182]().
2. **Python Management**: If using `uv`, it ensures a `3.12+` toolchain is used [skills/setup/SKILL.md:127-133]().
3. **Runtime Mapping**: Maps detected CLIs to package extras (e.g., `claude` triggers `[mcp,claude]`) [docs/getting-started.md:112-117]().

### 2. Claude Marketplace
For Claude Code users, Ouroboros can be installed as a plugin directly from the marketplace [.claude-plugin/marketplace.json:9-37]().

```bash
# Inside a Claude Code session
claude plugin marketplace add Q00/ouroboros
claude plugin install ouroboros@ouroboros
```

### 3. Manual Installation
If you prefer manual control, use `uv` or `pip`. Always include the `[mcp]` extra for tool support.

```bash
# Using uv (Best performance)
uv tool install 'ouroboros-ai[mcp,claude]'

# Using pip
pip install 'ouroboros-ai[all]'
```

**Sources**: [docs/getting-started.md:95-120](), [.claude-plugin/marketplace.json:1-38](), [CLAUDE.md:3-7]()

---

## MCP Server Registration

The Model Context Protocol (MCP) server allows Ouroboros tools (like Socratic interviewing and seed execution) to be called directly by AI agents.

### Registration Data Flow
The setup process bridges the Python package to the various runtime configuration files.

**Registration Logic Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Trigger: 'ooo setup'"]
        Wizard["Setup Wizard (SKILL.md)"]
    end

    subgraph "Code Entity Space (Registration)"
        CLI["setup.py: _ensure_claude_mcp_entry()"]
        Detect["setup.py: _detect_mcp_entry()"]
        CodexReg["setup.py: _register_codex_mcp_server()"]
    end

    subgraph "Filesystem (Persistence)"
        ClaudeCfg["~/.claude/mcp.json"]
        CodexCfg["~/.codex/config.toml"]
        CopilotCfg["~/.copilot/mcp-config.json"]
        OuroCfg["~/.ouroboros/config.yaml"]
        Prefs["~/.ouroboros/prefs.json"]
    end

    User --> Wizard
    Wizard --> CLI
    CLI --> Detect
    Detect -->|"Priority: uvx > binary"| ClaudeCfg
    CodexReg --> CodexCfg
    Wizard -->|"Set backend"| OuroCfg
    Wizard -->|"Register Copilot"| CopilotCfg
    Wizard -->|"Update Prefs"| Prefs
```

**Sources**: [src/ouroboros/cli/commands/setup.py:60-143](), [skills/setup/SKILL.md:14-20](), [tests/unit/cli/test_setup.py:59-82](), [docs/runtime-guides/codex.md:108-120]()

### Running the Setup Wizard
After installation, run the setup command to configure your environment:

```bash
# Standalone terminal
ouroboros setup

# Inside Claude Code
ooo setup
```

The wizard performs:
1. **Environment Detection**: Checks Python, `uvx`, and runtime CLIs [skills/setup/SKILL.md:117-147]().
2. **MCP Registration**: Writes the server entry to `~/.claude/mcp.json` [src/ouroboros/cli/commands/setup.py:86-115]() or `~/.codex/config.toml` [tests/unit/cli/test_setup.py:59-82]().
3. **Backend Configuration**: Sets `runtime_backend` and `llm.backend` in `~/.ouroboros/config.yaml` [skills/setup/SKILL.md:17-18]().
4. **Brownfield Discovery**: Scans for existing repositories to index using `scan_and_register` [src/ouroboros/cli/commands/setup.py:6-10](), [src/ouroboros/cli/commands/setup.py:31]().

**Sources**: [src/ouroboros/cli/commands/setup.py:60-143](), [skills/setup/SKILL.md:40-147]()

---

## Configuration Reference

Ouroboros maintains state in several standard locations [docs/config-reference.md:16-28]():

| Path | Purpose | Key Code Entity |
|------|---------|-----------------|
| `~/.ouroboros/config.yaml` | Primary user settings | `_get_current_backend()` [src/ouroboros/cli/commands/setup.py:155-164]() |
| `~/.ouroboros/prefs.json` | UI and community preferences | `star_asked` [skills/setup/SKILL.md:65-92]() |
| `~/.ouroboros/ouroboros.db` | SQLite event store | `EventStore` [docs/config-reference.md:22]() |
| `~/.ouroboros/seeds/` | Generated seed YAMLs | `SeedStore` [docs/config-reference.md:23]() |

### Runtime Backend Selection
You can toggle backends in `~/.ouroboros/config.yaml`. The orchestrator uses `runtime_backend` to determine the execution surface [src/ouroboros/cli/commands/setup.py:162]().

```yaml
orchestrator:
  runtime_backend: codex # Options: claude, codex, opencode, hermes, gemini, kiro, copilot
```

**Sources**: [src/ouroboros/cli/commands/setup.py:155-164](), [docs/runtime-guides/codex.md:58-61](), [docs/config-reference.md:179-183]()

---

## Verification

### CLI Entry Points
Ouroboros uses a multi-level command structure managed by Typer [src/ouroboros/cli/commands/setup.py:145-149]().

**Command Mapping Diagram**
```mermaid
graph LR
    subgraph "CLI Dispatch (main.py)"
        Main["ouroboros"]
        Init["init (Interview)"]
        Run["run (Execution)"]
        Setup["setup (Config)"]
        Auto["auto (Pipeline)"]
        TUI["tui (Monitor)"]
    end

    subgraph "Function Mapping"
        Init --> Start["init_start()"]
        Setup --> Scan["scan_and_register()"]
        Run --> Workflow["run_workflow()"]
        Auto --> Pipeline["AutoPipelineState"]
    end
```

### Verification Commands
1. **Check Version**: `ouroboros --version` [src/ouroboros/__init__.py:16-24]()
2. **Check Status**: `ouroboros status` [docs/cli-reference.md:49]()
3. **Check Configuration**: `ouroboros setup list` (Lists registered brownfield repos) [src/ouroboros/cli/commands/setup.py:8]()

**Sources**: [src/ouroboros/cli/commands/setup.py:1-10](), [src/ouroboros/__init__.py:16-24](), [docs/cli-reference.md:39-52]()

---

## Updating Ouroboros

To upgrade the package and its runtime integrations, use the `update` command:

```bash
# Inside Claude Code
ooo update

# In Terminal
ouroboros update
```

The setup logic automatically refreshes the MCP registration during updates to remove legacy keys like `timeout` [src/ouroboros/cli/commands/setup.py:118-121]() and ensure the command path matches the current installation method (e.g., updating `uvx` arguments via `_build_uvx_mcp_args`) [src/ouroboros/cli/commands/setup.py:55-57](), [src/ouroboros/cli/commands/setup.py:127-135]().

**Sources**: [src/ouroboros/cli/commands/setup.py:116-140](), [CLAUDE.md:32](), [src/ouroboros/cli/commands/setup.py:55-57]()

---

# Page: Your First Interview

# Your First Interview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/agents/codebase-explorer.md](src/ouroboros/agents/codebase-explorer.md)
- [src/ouroboros/agents/seed-architect.md](src/ouroboros/agents/seed-architect.md)
- [src/ouroboros/agents/socratic-interviewer.md](src/ouroboros/agents/socratic-interviewer.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_interview_research_prefix.py](tests/unit/bigbang/test_interview_research_prefix.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)

</details>



**Purpose**: This page walks through your first Socratic interview session with Ouroboros, demonstrating the question-and-answer flow that transforms vague ideas into clear specifications. For installation instructions, see [Installation and Setup](). For the underlying theory and algorithms, see [Socratic Interview and Ambiguity Scoring]().

**Scope**: You'll see a concrete example of interviewing, understand the execution modes (MCP and Plugin), learn how questions are generated and scored, and know when you're ready to proceed to seed generation.

---

## What the Interview Does

The interview phase uses Socratic questioning to expose hidden assumptions in your project idea. Instead of asking you to write a detailed specification upfront, it asks targeted questions that reveal what you haven't thought about yet.

**Key Characteristics**:
- **No hard round limit**: You control when to stop; the system recommends at least 3 rounds before early exit is considered [src/ouroboros/bigbang/interview.py:35]().
- **Ambiguity-driven**: Each question targets the largest source of uncertainty using internal perspectives like `RESEARCHER`, `ARCHITECT`, and `SIMPLIFIER` [src/ouroboros/bigbang/interview.py:90-97]().
- **User-controlled completion**: The system never force-completes; you decide when requirements are clear enough [src/ouroboros/bigbang/interview.py:156]().
- **Persistent state**: Interview sessions are stored in an `InterviewState` model [src/ouroboros/bigbang/interview.py:162-182]().

**Two Execution Modes**:

| Mode | Trigger | Persistence | Ambiguity Scoring |
|------|---------|-------------|-------------------|
| **Path A: MCP Mode** | `ouroboros_interview` tool available | SQLite / EventStore | Automatic (≤0.2 gate) |
| **Path B: Plugin Mode** | MCP unavailable | Conversation context | Manual judgment |

Sources: [src/ouroboros/bigbang/interview.py:35-97](), [skills/interview/SKILL.md:106-114]()

---

## Interview Flow Architecture

```mermaid
graph TB
    User["User: 'I want to build X'"]
    
    subgraph "Interview Skill (skills/interview/SKILL.md)"
        VersionCheck["Step 0: Version Check<br/>(GitHub API)"]
        ToolLoad["Step 0.5: ToolSearch<br/>(Load Deferred Tools)"]
        PathChoice{"Path A: MCP Tool<br/>Available?"}
    end
    
    subgraph "MCP Mode (Preferred)"
        MCPStart["ouroboros_interview<br/>(initial_context)"]
        InterviewEngine["InterviewEngine<br/>(generate_question)"]
        MCPState["InterviewState<br/>(Pydantic Model)"]
        AskUser["AskUserQuestion<br/>(Routing Paths 1 & 2)"]
        MCPLoop{"User says 'done' or<br/>Score Streak met?"}
    end
    
    subgraph "Plugin Mode (Fallback)"
        Agent["Load socratic-interviewer.md"]
        PluginQuestion["Generate Question<br/>(Context-based)"]
        PluginLoop{"Continue?"}
    end
    
    subgraph "Ambiguity Scoring (src/ouroboros/bigbang/ambiguity.py)"
        Scorer["AmbiguityScorer<br/>(Weighted Dimensions)"]
        Gate{"Score ≤ 0.2?"}
    end
    
    Done["Interview Complete<br/>→ Generate Seed"]
    
    User --> VersionCheck
    VersionCheck --> ToolLoad
    ToolLoad --> PathChoice
    
    PathChoice -->|Yes| MCPStart
    PathChoice -->|No| Agent
    
    MCPStart --> InterviewEngine
    InterviewEngine --> MCPState
    MCPState --> AskUser
    AskUser --> MCPLoop
    MCPLoop -->|No| InterviewEngine
    MCPLoop -->|Yes| Scorer
    
    Agent --> PluginQuestion
    PluginQuestion --> PluginLoop
    PluginLoop -->|Yes| PluginQuestion
    PluginLoop -->|No| Done
    
    Scorer --> Gate
    Gate -->|Yes| Done
    Gate -->|No| InterviewEngine
```

**Figure 1: Interview Execution Paths**

Sources: [skills/interview/SKILL.md:49-114](), [src/ouroboros/bigbang/interview.py:162-182](), [src/ouroboros/bigbang/ambiguity.py:35-43]()

---

## Starting Your First Interview

### MCP Mode (Full Experience)

If you've completed setup, the MCP server is registered and the `ouroboros_interview` tool is available. The skill first performs a `tool discovery query` to load the deferred tool [skills/interview/SKILL.md:93-97]().

**Command**:
```bash
ooo interview "Build a CLI tool for task management"
```

**What Happens Behind the Scenes**:

```mermaid
sequenceDiagram
    participant U as User
    participant S as Interview Skill (SKILL.md)
    participant H as MCPServer (InterviewHandler)
    participant E as InterviewEngine (interview.py)
    participant L as LLM (Claude)
    
    U->>S: "Build a CLI tool"
    S->>H: ouroboros_interview(initial_context)
    H->>E: InterviewState.initial_context = context
    E-->>H: session_id + first question
    H-->>S: question + metadata
    S->>U: AskUserQuestion (Human Judgment)
    U->>S: "Task management"
    S->>H: session_id + answer="Task management"
    H->>E: record_response()
    E->>L: Generate question using InterviewPerspectiveStrategy
    L-->>E: "What is the target OS?"
    E-->>H: next question
    H-->>S: next question
```

**Figure 2: MCP Mode Request Flow**

**Key Code Entities**:
- `InterviewEngine`: The core logic that maintains the `InterviewState` and selects `InterviewPerspectiveStrategy` [src/ouroboros/bigbang/interview.py:101-135]().
- `InterviewState`: The Pydantic model tracking rounds, ambiguity, and brownfield status [src/ouroboros/bigbang/interview.py:162-182]().
- `InterviewRound`: Represents a single Q&A pair in the session [src/ouroboros/bigbang/interview.py:146-160]().

Sources: [src/ouroboros/bigbang/interview.py:35-182](), [skills/interview/SKILL.md:106-130]()

---

## Brownfield Detection and Auto-Confirmation

If you run the interview in an existing project, Ouroboros performs **Brownfield Detection**. The main session (Claude) is responsible for reading the codebase to answer factual questions automatically using the `inspect_code` capability [skills/interview/SKILL.md:18]().

**The Routing Paths**:
- **PATH 1 — Code Answer (Auto-confirm)**: High-confidence facts (e.g., language from `pyproject.toml`) are sent to the MCP with a `[from-code][auto-confirmed]` prefix [skills/interview/SKILL.md:146-155]().
- **PATH 1b — Code Confirmation**: Inferred patterns are presented to the user for verification before being sent to the MCP [skills/interview/SKILL.md:157-172]().
- **PATH 2 — User Answer (Human Judgment)**: Questions about goals or business logic are routed directly to the user [skills/interview/SKILL.md:174-177]().

Sources: [skills/interview/SKILL.md:146-177]()

---

## When to Stop: Ambiguity Scoring

After each round, the `AmbiguityScorer` assesses the interview state. You can only generate a Seed when the overall ambiguity score is **≤ 0.2** [src/ouroboros/bigbang/ambiguity.py:35]().

### Scoring Algorithm

The scoring evaluates weighted components:

| Component | Weight (Greenfield) | Weight (Brownfield) | Floor (Min Clarity) |
|-----------|---------------------|---------------------|---------------------|
| Goal Clarity | 40% | 35% | 0.75 |
| Constraint Clarity | 30% | 25% | 0.65 |
| Success Criteria | 30% | 25% | 0.70 |
| Context Clarity | N/A | 15% | 0.60 |

Sources: [src/ouroboros/bigbang/ambiguity.py:40-54]()

### Milestones

The system provides qualitative feedback based on the current score range via `AmbiguityMilestone` [src/ouroboros/bigbang/ambiguity.py:68-77]():

| Score Range | Milestone | Description |
|-------------|-----------|-------------|
| 1.0 - 0.4 | `INITIAL` | Core requirements identified. Major gaps remain [src/ouroboros/bigbang/ambiguity.py:86-91](). |
| 0.4 - 0.3 | `PROGRESS` | Most requirements captured [src/ouroboros/bigbang/ambiguity.py:92-96](). |
| 0.3 - 0.2 | `REFINED` | Success criteria partially defined [src/ouroboros/bigbang/ambiguity.py:97-101](). |
| **≤ 0.2** | **`READY`** | **Ready for Seed generation** [src/ouroboros/bigbang/ambiguity.py:102-106](). |

Sources: [src/ouroboros/bigbang/ambiguity.py:85-107]()

---

## Completing the Interview

Once requirements are stable, the system detects a completion signal. If the ambiguity score is below the threshold and the `AUTO_COMPLETE_STREAK_REQUIRED` (2 rounds) is met, the system will suggest closing the interview [src/ouroboros/bigbang/ambiguity.py:37-38]().

**Next Steps**:
- Run `ooo seed` to crystallize your interview into a YAML specification.
- The `SeedGenerator` will extract structured requirements (Goal, Constraints, Acceptance Criteria, and Ontology) from the `InterviewState` [src/ouroboros/bigbang/seed_generator.py:170-196]().

Sources: [src/ouroboros/bigbang/ambiguity.py:35-38](), [src/ouroboros/bigbang/seed_generator.py:170-196]()

---

# Page: Understanding Plugin vs Full Mode

# Understanding Plugin vs Full Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/cli/commands/mcp.py](src/ouroboros/cli/commands/mcp.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/orchestrator/agent_runtime_context.py](src/ouroboros/orchestrator/agent_runtime_context.py)
- [src/ouroboros/orchestrator/control_bus.py](src/ouroboros/orchestrator/control_bus.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/cli/test_mcp_nested_guard.py](tests/unit/cli/test_mcp_nested_guard.py)
- [tests/unit/mcp/server/test_adapter.py](tests/unit/mcp/server/test_adapter.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/orchestrator/test_agent_runtime_context.py](tests/unit/orchestrator/test_agent_runtime_context.py)
- [tests/unit/orchestrator/test_control_bus.py](tests/unit/orchestrator/test_control_bus.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)

</details>



## Purpose and Scope

This page explains the two operational modes of Ouroboros and their architectural differences. Ouroboros can operate as a lightweight Claude Code plugin without a persistent Python installation (**Plugin Mode**), or as a full-featured development system with a Python backend and MCP server integration (**Full Mode**).

For installation instructions, see [Installation and Setup](2.1). For the MCP server architecture, see [The MCP Server](4.2).

---

## Mode Comparison

Ouroboros implements a progressive feature model where Plugin Mode provides immediate value without setup friction, and Full Mode unlocks advanced capabilities for power users.

| Capability | Plugin Mode | Full Mode |
|:-----------|:------------|:----------|
| **Prerequisites** | Claude Code only | Claude Code + Python 3.12+ + MCP server |
| **Installation** | `claude plugin install` | Plugin + `ooo setup` |
| **Interview Engine** | ✓ Via skills | ✓ Via MCP tools |
| **Seed Generation** | ✓ Via skills | ✓ Via MCP tools |
| **Seed Execution** | ✗ Not available | ✓ `ooo run` |
| **TUI Monitoring** | ✗ Not available | ✓ Real-time dashboard |
| **3-Stage Evaluation** | ✗ Not available | ✓ Mechanical → Semantic → Consensus |
| **Evolutionary Loop** | ✗ Not available | ✓ `ooo evolve` |
| **Ralph (Persistent Loop)** | ✗ Not available | ✓ Cross-session execution |
| **Drift Detection** | ✗ Not available | ✓ Goal/Constraint/Ontology tracking |
| **Event Sourcing** | ✗ Not available | ✓ Full audit trail |
| **Lateral Thinking (unstuck)** | ✓ Via skills | ✓ Via MCP tools |

**Sources:** [skills/setup/SKILL.md:133-147](), [.claude-plugin/plugin.json:1-24]()

---

## Plugin Mode Architecture

### Overview

Plugin Mode operates entirely within Claude Code's plugin system using `SKILL.md` files and agent personas. No persistent Python process is required for core interactions; functionality is implemented via Claude's natural language understanding and tool execution.

### Plugin Mode Component Diagram

```mermaid
graph TB
    subgraph "Claude_Code_Session"
        User["User: 'ooo interview'"]
        SkillRouter["Skill_Router<br/>CLAUDE.md_command_mapping"]
        ReadTool["Read_Tool<br/>Reads_SKILL.md_files"]
    end
    
    subgraph "Plugin_Files_(.claude-plugin/)"
        PluginJSON["plugin.json<br/>Plugin_metadata"]
        SkillsDir["skills/<br/>SKILL.md_files"]
    end
    
    subgraph "Available_Skills_(Plugin_Mode)"
        WelcomeSkill["skills/welcome/SKILL.md<br/>First-touch_experience"]
        InterviewSkill["skills/interview/SKILL.md<br/>Socratic_Q&A"]
        SeedSkill["skills/seed/SKILL.md<br/>Spec_crystallization"]
        UnstuckSkill["skills/unstuck/SKILL.md<br/>Lateral_personas"]
        SetupSkill["skills/setup/SKILL.md<br/>Onboarding_wizard"]
    end
    
    subgraph "Available_Agents_(src/ouroboros/agents/)"
        SocraticAgent["socratic-interviewer.md"]
        SeedArchitect["seed-architect.md"]
        Evaluator["evaluator.md"]
    end
    
    User --> SkillRouter
    SkillRouter -->|"Maps 'ooo interview' to"| InterviewSkill
    SkillRouter --> ReadTool
    ReadTool --> SkillsDir
    
    InterviewSkill --> SocraticAgent
    SeedSkill --> SeedArchitect
    
    PluginJSON -.references.-> SkillsDir
```

**Sources:** [.claude-plugin/plugin.json:1-24](), [.claude-plugin/marketplace.json:1-38](), [skills/setup/SKILL.md:6-12](), [CLAUDE.md:10-36]()

### Command Routing in Plugin Mode

The routing table in the plugin configuration maps user commands to `SKILL.md` files. When a command is triggered, Claude reads the corresponding skill file and adopts the instructions.

| User Input | Skill File | Processing |
|:-----------|:-----------|:-----------|
| `ooo` or `ooo welcome` | `skills/welcome/SKILL.md` | Read file, execute instructions |
| `ooo interview` | `skills/interview/SKILL.md` | Load `ouroboros:socratic-interviewer` agent |
| `ooo seed` | `skills/seed/SKILL.md` | Load `ouroboros:seed-architect` agent |
| `ooo setup` | `skills/setup/SKILL.md` | MCP registration wizard |
| `ooo auto` | `skills/auto/SKILL.md` | Autonomous execution pipeline |

**Sources:** [.claude-plugin/plugin.json:22-23](), [skills/setup/SKILL.md:22-28](), [CLAUDE.md:16-27]()

---

## Full Mode Architecture

### Overview

Full Mode integrates the Claude Code plugin with a Python 3.12+ backend via an MCP (Model Context Protocol) server. This unlocks advanced capabilities implemented in the Python core, such as asynchronous job management, brownfield repository scanning, and multi-stage evaluation.

### Full Mode Component Diagram

```mermaid
graph TB
    subgraph "Claude_Code_Session"
        User2["User: 'ooo run'"]
        MCPClient["MCP_Client<br/>Claude_SDK"]
    end
    
    subgraph "MCP_Server_Process"
        MCPServerAdapter["MCPServerAdapter<br/>src/ouroboros/mcp/server/adapter.py"]
        MCPServeCommand["ooo_mcp_serve<br/>src/ouroboros/cli/commands/mcp.py"]
    end
    
    subgraph "Python_Backend_(Python_3.12+)"
        BrownfieldHandler["BrownfieldHandler<br/>src/ouroboros/mcp/tools/brownfield_handler.py"]
        ExecuteSeedHandler["ExecuteSeedHandler<br/>src/ouroboros/mcp/tools/execution_handlers.py"]
        InterviewHandler["InterviewHandler<br/>src/ouroboros/mcp/tools/authoring_handlers.py"]
        EventStore["EventStore<br/>src/ouroboros/persistence/event_store.py"]
    end
    
    User2 --> MCPClient
    MCPClient -->|"JSON-RPC (stdio/sse)"| MCPServeCommand
    MCPServeCommand --> MCPServerAdapter
    MCPServerAdapter --> ExecuteSeedHandler
    MCPServerAdapter --> BrownfieldHandler
    MCPServerAdapter --> InterviewHandler
    ExecuteSeedHandler --> EventStore
    BrownfieldHandler --> EventStore
    InterviewHandler --> EventStore
```

**Sources:** [src/ouroboros/mcp/server/adapter.py:1-6](), [src/ouroboros/cli/commands/mcp.py:183-200](), [src/ouroboros/mcp/tools/authoring_handlers.py:1-6](), [src/ouroboros/mcp/tools/definitions.py:92-118]()

### MCP Server Registration

The MCP server is registered globally in the host's MCP configuration (e.g., `~/.claude/mcp.json` or `~/.copilot/mcp-config.json`) during setup. The command used depends on the installation method:

1. **uvx (Recommended)**: Registration utilizes `uvx` to handle Python environment isolation. [skills/setup/SKILL.md:133-147]()
2. **Binary/Pip**: Registration uses the `ouroboros` binary or `python3 -m ouroboros` if `[claude]` extras are present. [skills/setup/SKILL.md:159-191]()

**Sources:** [skills/setup/SKILL.md:30-34](), [src/ouroboros/cli/commands/mcp.py:204-218]()

---

## Mode Detection and Setup Flow

### Environment Detection

The `ooo setup` wizard (implemented in `skills/setup/SKILL.md`) detects the user's environment to determine if Full Mode can be enabled:

| Environment | Mode | Action |
|:------------|:-----|:-------|
| uvx + Python >= 3.12 | **Ready** | Proceed to MCP registration (uvx mode) |
| No uvx + `ouroboros` in PATH | **Check deps** | Verify `[claude]` extras (e.g. `claude-agent-sdk`) |
| uvx + Python < 3.12 | **Install needed** | Run `uv python install 3.12` |
| No uvx + no Python | **Install needed** | Install `uv` first |

**Sources:** [skills/setup/SKILL.md:117-158]()

### Technical Implementation of Setup

The setup wizard verifies dependencies using shell commands to ensure the environment supports the asynchronous requirements of the MCP server:
- `python3 --version` [skills/setup/SKILL.md:122]()
- `uv python list` to find managed interpreters >= 3.12 [skills/setup/SKILL.md:130]()
- `pipx runpip ouroboros-ai show claude-agent-sdk` for pipx-managed installations [skills/setup/SKILL.md:169]()
- The server itself implements `_ensure_shell_env` to recover environment variables like `ANTHROPIC_API_KEY` when launched by an agent host. [src/ouroboros/cli/commands/mcp.py:114-173]()

---

## Architecture Differences Summary

### Plugin Mode Architecture Pattern

- **Stateless**: Functions by reading markdown files (`SKILL.md`) and adopting system prompts on-demand.
- **Conversation-bound**: State exists primarily within the current LLM context window.
- **Natural Language Space**: Logic is defined in English instructions within the `skills/` directory and `src/ouroboros/agents/` markdown definitions.

**Sources:** [.claude-plugin/plugin.json:22-23](), [CLAUDE.md:38-42](), [skills/setup/SKILL.md:1-4]()

### Full Mode Architecture Pattern

- **Stateful**: Uses `EventStore` for persistence and structured session tracking.
- **Process-bound**: Runs a persistent Python process for the MCP server using `MCPServerAdapter`.
- **Code Entity Space**: Logic is defined in Python classes like `BrownfieldHandler`, `ExecuteSeedHandler`, and `InterviewHandler`.

**Sources:** [src/ouroboros/mcp/server/adapter.py:1-6](), [src/ouroboros/mcp/tools/authoring_handlers.py:1-6](), [src/ouroboros/cli/commands/mcp.py:222-228]()

### Summary Table

| Feature | Plugin Mode | Full Mode |
|:---|:---|:---|
| **Persistence** | Filesystem (YAML/MD) | SQLite (Event Sourcing via `EventStore`) |
| **State Tracking** | Context Window | `EventStore` / Session ID [src/ouroboros/mcp/tools/authoring_handlers.py:73-77]() |
| **Tooling** | Claude Built-ins | Custom `ToolHandler` classes (e.g., `ExecuteSeedHandler`) |
| **Monitoring** | Text Output | TUI / Real-time progress tracking [skills/setup/SKILL.md:54-60]() |

**Sources:** [src/ouroboros/mcp/tools/definitions.py:9-20](), [skills/setup/SKILL.md:54-60]()

---

# Page: Core Concepts

# Core Concepts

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
- [src/ouroboros/auto/ledger_seed.py](src/ouroboros/auto/ledger_seed.py)
- [src/ouroboros/core/seed.py](src/ouroboros/core/seed.py)
- [src/ouroboros/core/seed_contract.py](src/ouroboros/core/seed_contract.py)
- [src/ouroboros/core/seed_contract_prompt.py](src/ouroboros/core/seed_contract_prompt.py)
- [tests/e2e/test_full_workflow.py](tests/e2e/test_full_workflow.py)
- [tests/e2e/test_session_persistence.py](tests/e2e/test_session_persistence.py)
- [tests/unit/auto/test_ledger_seed.py](tests/unit/auto/test_ledger_seed.py)
- [tests/unit/orchestrator/test_seed_prompt.py](tests/unit/orchestrator/test_seed_prompt.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)
- [uv.lock](uv.lock)

</details>



This page introduces the fundamental concepts that differentiate Ouroboros from traditional AI development tools. It covers the specification-first philosophy, the structure of a Seed specification, the evolutionary loop architecture, Socratic interview methodology, ambiguity scoring, and convergence detection.

For detailed implementation guidance, see:
- [The Ouroboros Philosophy](#3.1)
- [The Evolutionary Loop](#3.2)
- [Socratic Interview and Ambiguity Scoring](#3.3)
- [Seed Generation and Ontology](#3.4)
- [Convergence and Termination](#3.5)

---

## Overview

Ouroboros is a self-improving AI workflow system designed to turn vague ideas into verified, working codebases. It functions as an **Agent OS** [README.md:41-45]() that replaces ad-hoc prompting with a structured execution contract. 

The system is defined by a multi-phase orchestration pipeline:
1.  **Interview & Crystallization** — Refining requirements through Socratic questioning [README.md:44-45]().
2.  **Seed Generation** — Transforming interviews into a YAML-based `Seed` specification once ambiguity is sufficiently low [README.md:156-156]().
3.  **Execution** — Running workflows through various backends (Claude Code, Codex, GitHub Copilot, etc.) via the `OrchestratorRunner` [README.md:115-115]().
4.  **Evaluation** — A 3-stage verification pipeline (Mechanical, Semantic, Consensus) to ensure quality [README.md:158-158]().
5.  **Evolution** — Refining the specification based on execution results via the `EvolutionaryLoop` [README.md:181-185]().

Sources: [README.md:41-45](), [README.md:154-159](), [README.md:181-185]()

---

## Specification-First Development

Ouroboros operates on the principle that most AI coding fails at the input stage, not the output. The bottleneck is human clarity, not AI capability [README.md:91-91](). The system enforces a workflow where intent is locked into an immutable `Seed` before code is written.

### The Problem: Input Ambiguity
- **Vague prompts**: AI guesses intent, leading to rework.
- **No spec**: Architecture drifts mid-build without a source of truth.
- **Manual QA**: Subjective "looks good" review is not a verification gate [README.md:93-97]().

### The Solution: Bridging Space
Ouroboros bridges the gap between natural language intent and code entity execution through formal gates.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["'Vague Idea'"]
        B["'Socratic Interview'"]
    end

    subgraph "Code Entity Space"
        C["socratic-interviewer"]
        D["Seed (YAML)"]
        E["OrchestratorRunner"]
    end

    A -->|"ooo interview"| C
    C -->|"Ambiguity ≤ 0.2"| D
    D -->|"ooo run"| E
    E -->|"Results"| F["EvaluationPipeline"]
    
    C -->|"Ambiguity > 0.2"| B
    B --> C
```
**Diagram: Bridging Natural Language to Code Execution**

For details, see [The Ouroboros Philosophy](#3.1).

Sources: [README.md:91-97](), [CLAUDE.md:73-75]()

---

## The Evolutionary Loop

The evolutionary loop is the mechanism that drives continuous improvement. Ouroboros (the serpent eating its own tail) symbolizes this architecture: the output of the evaluation phase becomes the input for the next generation's specification [README.md:187-189]().

### Loop Architecture
The system uses an evolutionary cycle to transition between generations, utilizing "Wonder" to identify unknowns and "Reflect" to update the ontology [README.md:185-185]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        W["'Wonder: What is unknown?'"]
        R["'Reflect: How to improve?'"]
    end

    subgraph "Code Entity Space"
        WE["WonderEngine"]
        RE["ReflectEngine"]
        EL["EvolutionaryLoop"]
        S["Seed (YAML)"]
    end

    W --> WE
    R --> RE
    WE --> EL
    RE --> EL
    EL -->|"Generates"| S
    S -->|"Execute"| OR["OrchestratorRunner"]
    OR -->|"Evaluate"| EP["EvaluationPipeline"]
    EP --> WE
```
**Diagram: The Evolutionary Cycle Entities**

For details, see [The Evolutionary Loop](#3.2).

Sources: [README.md:172-177](), [README.md:181-185]()

---

## Socratic Interview and Ambiguity Scoring

The system blocks execution until requirements reach a mathematical clarity threshold. This is managed by the `socratic-interviewer` agent [CLAUDE.md:93-93]().

### Ambiguity Formula
Ambiguity is calculated as: `1 − Σ(clarityᵢ × weightᵢ)` [README.md:210-210]().
The system requires an **Ambiguity score ≤ 0.2** before it will allow the generation of an executable `Seed` [README.md:222-222]().

### Scoring Dimensions
Weights vary based on whether the project is Greenfield or Brownfield [README.md:215-220]():
- **Goal Clarity**: 35-40% weight.
- **Constraint Clarity**: 25-30% weight.
- **Success Criteria**: 25-30% weight.
- **Context Clarity**: 15% (Brownfield only).

For details, see [Socratic Interview and Ambiguity Scoring](#3.3).

Sources: [README.md:207-233](), [CLAUDE.md:93-93]()

---

## Seed Generation and Ontology

A `Seed` is an immutable specification that serves as the execution contract [README.md:41-45](). It crystallizes the interview into a structured format.

### Seed Components
- **Goal**: The primary objective.
- **Constraints**: Hard limitations (e.g., tech stack).
- **Acceptance Criteria (AC)**: Measurable success conditions.
- **Ontology**: The schema defining the data model and structural definitions of the domain [README.md:239-243]().

For details, see [Seed Generation and Ontology](#3.4).

Sources: [README.md:156-156](), [README.md:239-243]()

---

## Convergence and Termination

The loop does not run indefinitely. It terminates when the specification "converges"—meaning the requirements have stabilized across generations.

### Termination Conditions
- **Convergence**: Reaching a similarity threshold (default ≥0.95) between successive ontologies [README.md:191-191]().
- **Stagnation**: Detecting when the loop no longer yields improvements.
- **Exhaustion**: Reaching a maximum generation limit.

For details, see [Convergence and Termination](#3.5).

Sources: [README.md:191-191](), [README.md:198-203]()

---

## Ralph: Persistent Loops

`ooo ralph` is a specialized mode for persistent, long-running loops. It continues to evolve the project until convergence is reached, even across session boundaries [README.md:193-195](). It reconstructs the project lineage from the `EventStore` to ensure continuity [README.md:195-195]().

Sources: [README.md:193-203](), [CLAUDE.md:81-81]()

---

# Page: The Ouroboros Philosophy

# The Ouroboros Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributing/agent-os-kernel-terminology.md](docs/contributing/agent-os-kernel-terminology.md)
- [docs/events.md](docs/events.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/events/base.py](src/ouroboros/events/base.py)
- [src/ouroboros/orchestrator/workflow_lifecycle.py](src/ouroboros/orchestrator/workflow_lifecycle.py)
- [tests/unit/events/test_base.py](tests/unit/events/test_base.py)
- [tests/unit/orchestrator/test_workflow_lifecycle.py](tests/unit/orchestrator/test_workflow_lifecycle.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_conformance.py](tests/unit/orchestrator/test_workflow_lifecycle_conformance.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_events.py](tests/unit/orchestrator/test_workflow_lifecycle_events.py)
- [tests/unit/orchestrator/workflow_ir_conformance_fixtures.py](tests/unit/orchestrator/workflow_ir_conformance_fixtures.py)
- [tests/unit/persistence/test_schema.py](tests/unit/persistence/test_schema.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)
- [uv.lock](uv.lock)

</details>



**Purpose**: This page explains the core philosophical principles behind Ouroboros: specification-first development, the Socratic method of questioning toward ontological clarity, and the Double Diamond framework that structures the system's approach.

---

## The Core Problem: Fixing the Human, Not the Machine

Most AI coding systems fail at the **input**, not the output. The bottleneck is not AI capability — it is human clarity. Users provide vague prompts, and AI generates code that technically works but does not solve the actual problem [README.md:91-98]().

Ouroboros inverts this paradigm. Instead of improving the AI's ability to interpret vague requests, it improves the human's ability to articulate precise specifications. The system applies Socratic questioning to expose hidden assumptions **before** any code is written [README.md:41-45]().

The system enforces this through a mathematical gate: the ambiguity score must be $\le 0.2$ before execution begins [README.ko.md:222](). This threshold represents 80% weighted clarity across goal, constraints, and success criteria. Below this threshold, the remaining unknowns are small enough that code-level decisions can resolve them. Above it, the specification is still guessing at architecture [README.ko.md:234-236]().

**Sources**: [README.md:41-45](), [README.md:91-98](), [README.ko.md:222-236]()

---

## The Socratic Method: From Wonder to Ontology

Ouroboros embeds a 2,500-year-old philosophical technique into its architecture. Socrates' method was simple: ask questions until you expose what someone truly knows versus what they assume. Every great question leads to a deeper question — and that deeper question is always **ontological**: not "how do I do this?" but "what IS this, really?" [README.ko.md:51-52]().

```text
   Wonder                          Ontology
     💡                               🔬
"What do I want?"    →    "What IS the thing I want?"
"Build a task CLI"   →    "What IS a task? What IS priority?"
"Fix the auth bug"   →    "Is this the root cause, or a symptom?"
```

This is not abstraction for its own sake. When you answer "What IS a task?" — deletable or archivable? solo or team? — you eliminate an entire class of rework [README.ko.md:61-62](). The ontological question is the most practical question because it forces precision at the domain model level.

### Diagram: Wonder to Ontology Flow

This diagram illustrates how Natural Language intent is transformed into Code Entity specifications.

```mermaid
graph LR
    Wonder["'Wonder'<br/>(Natural Language Intent)"]
    Questions["'InterviewEngine'<br/>(ouroboros.bigbang.InterviewEngine)"]
    Assumptions["'InterviewState'<br/>(ouroboros.bigbang.InterviewState)"]
    Ontology["'OntologySchema'<br/>(Seed Specification)"]
    Seed["'Seed'<br/>(Executable Contract)"]
    
    Wonder --> Questions
    Questions --> Assumptions
    Assumptions --> Ontology
    Ontology --> Seed
```

**Sources**: [README.ko.md:48-62](), [src/ouroboros/__init__.py:12-14](), [README.md:41-45]()

---

## The Double Diamond Framework

Ouroboros structures its entire workflow around the Double Diamond design methodology, adapted for AI development [README.ko.md:63-75]():

```text
    ◇ Wonder          ◇ Design
   ╱  (diverge)      ╱  (diverge)
  ╱    explore      ╱    create
 ╱                 ╱
◆ ──────────── ◆ ──────────── ◆
 ╲                 ╲
  ╲    define       ╲    deliver
   ╲  (converge)     ╲  (converge)
    ◇ Ontology        ◇ Evaluation
```

The first diamond is **Socratic**: diverge into questions, converge into ontological clarity. The second diamond is **pragmatic**: diverge into design options, converge into verified delivery. Each diamond requires the one before it — you cannot design what you have not understood [README.ko.md:77-78]().

### First Diamond: Socratic Clarity (Wonder → Ontology)

**Diverge (Wonder)**: The `socratic-interviewer` agent asks progressively deeper questions [CLAUDE.md:73](). The `WonderEngine` examines execution results and evaluation feedback to identify knowledge gaps: "What do we still not know?" [README.ko.md:185]().

**Converge (Ontology)**: The `seed-architect` agent crystallizes the interview into an `OntologySchema` — a typed data structure that defines the problem domain [CLAUDE.md:74]().

| Phase | Agent / Component | Purpose |
|-------|-----------|---------|
| **Wonder** | `WonderEngine` | Generate questions, explore tensions |
| **Interview** | `socratic-interviewer` | Ask focused clarifying questions |
| **Ontology** | `seed-architect` | Crystallize into structured schema |

### Second Diamond: Pragmatic Delivery (Design → Evaluation)

**Diverge (Design)**: The `OrchestratorRunner` decomposes the `Seed` into parallel execution tasks [README.md:59]().

**Converge (Evaluation)**: The `evaluator` agent runs the three-stage evaluation pipeline to validate the output [CLAUDE.md:77]():
1. **Mechanical**: Linting, build validation, test execution — free/low cost [README.ko.md:184]().
2. **Semantic**: AC compliance and goal alignment [README.ko.md:158]().
3. **Consensus**: Multi-model voting for high-stakes decisions [README.ko.md:158]().

### Diagram: Double Diamond Mapped to System Components

This diagram bridges the conceptual design phases to the specific Python classes and MCP tools that execute them.

```mermaid
graph TB
    subgraph "First Diamond: Socratic Clarity"
        Wonder["'Wonder'<br/>(Diverge)"]
        Interview["'socratic-interviewer'<br/>(src.ouroboros.agents)"]
        WonderEngine["'WonderEngine'<br/>(Evolutionary Loop)"]
        Ontology["'Ontology'<br/>(Converge)"]
        SeedGen["'seed-architect'<br/>(src.ouroboros.agents)"]
    end
    
    subgraph "Second Diamond: Pragmatic Delivery"
        Design["'Design'<br/>(Diverge)"]
        Executor["'OrchestratorRunner'<br/>(src.ouroboros.orchestrator)"]
        Evaluation["'Evaluation'<br/>(Converge)"]
        EvalHandler["'evaluator'<br/>(src.ouroboros.agents)"]
        Lifecycle["'WorkflowLifecycleEvent'<br/>(ouroboros.orchestrator.workflow_lifecycle)"]
    end
    
    Wonder --> Interview
    Wonder --> WonderEngine
    Interview --> Ontology
    WonderEngine --> Ontology
    Ontology --> SeedGen
    
    SeedGen --> Design
    Design --> Executor
    Executor --> Evaluation
    Evaluation --> EvalHandler
    EvalHandler --> Lifecycle
    
    Lifecycle -. "feedback loop" .-> WonderEngine
```

**Sources**: [README.ko.md:63-78](), [README.ko.md:158](), [CLAUDE.md:72-81](), [src/ouroboros/orchestrator/workflow_lifecycle.py:89-103]()

---

## Philosophical Principles in Code

### Principle 1: Specification-First Development

**Philosophical Statement**: "Stop prompting. Start specifying." [README.md:19]()

**Code Implementation**:
- The `AmbiguityScorer` (used by `ooo interview`) quantifies clarity as a weighted metric across goal, constraints, and success criteria [README.ko.md:205-211]().
- Ambiguity must be $\le 0.2$ before a `Seed` can be generated [README.ko.md:222]().

| Dimension | Greenfield Weight | Brownfield Weight |
|-----------|-------------------|-------------------|
| Goal Clarity | 40% | 35% |
| Constraint Clarity | 30% | 25% |
| Success Criteria | 30% | 25% |
| Context Clarity | — | 15% |

**Formula**: `Ambiguity = 1 − Σ(clarityᵢ × weightᵢ)` [README.ko.md:210]()

**Sources**: [README.md:19-22](), [README.ko.md:205-222]()

### Principle 2: Ontological Precision

**Philosophical Statement**: "The ontological question is the most practical question." [README.ko.md:61]()

**Code Implementation**:
- Domain entities are defined in the `Seed` specification [README.md:41-45]().
- Convergence occurs when consecutive generations have similarity $\ge 0.95$ [README.ko.md:191]().

**Sources**: [README.ko.md:61-62](), [README.ko.md:185-191]()

### Principle 3: Evolutionary Loops

**Philosophical Statement**: "The serpent completed one loop. Each loop, it knows more than the last." [README.ko.md:161-163]()

**Code Implementation**:
- The evolutionary cycle (`Interview` → `Seed` → `Execute` → `Evaluate`) is tracked via the `WorkflowLifecycleEvent` system [src/ouroboros/orchestrator/workflow_lifecycle.py:89-103]().
- `ooo ralph` implements persistent loops that continue across session boundaries until convergence is reached [README.ko.md:193-203]().
- Every action is a `Seed`-bound, ledger-recorded, replayable event [README.md:68-70]().

**Sources**: [README.ko.md:161-163](), [README.ko.md:172-203](), [src/ouroboros/orchestrator/workflow_lifecycle.py:39-47]()

---

## Mapping Philosophy to Architecture

### The Complete Philosophical Pipeline

| Stage | Philosophy | Code Component | Input | Output |
|-------|-----------|-----------|-------|--------|
| **1. Wonder** | "What do I want?" | `socratic-interviewer` | User request | Socratic questions |
| **2. Ontology** | "What IS this?" | `seed-architect` | User answers | Immutable `Seed` |
| **3. Delivery** | "Does it work?" | `evaluator` | Execution artifacts | 3-stage verdict |
| **4. Evolution** | "What to improve?" | `evolve_step` (MCP) | Evaluation verdict | Evolution strategy |
| **5. Convergence** | "Is it stable?" | `EvolutionaryLoop` | Generation history | `CONVERGED` signal |

**Sources**: [README.ko.md:179-186](), [CLAUDE.md:72-81](), [src/ouroboros/orchestrator/workflow_lifecycle.py:89-103]()

---

# Page: The Evolutionary Loop

# The Evolutionary Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ralph-rewind.py](scripts/ralph-rewind.py)
- [scripts/ralph.py](scripts/ralph.py)
- [scripts/ralph.sh](scripts/ralph.sh)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/core/text.py](src/ouroboros/core/text.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/convergence.py](src/ouroboros/evolution/convergence.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/evolution/reflect.py](src/ouroboros/evolution/reflect.py)
- [src/ouroboros/evolution/wonder.py](src/ouroboros/evolution/wonder.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_backend_drift.py](tests/unit/evolution/test_backend_drift.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/scripts/test_ralph_shell_project_dir.py](tests/unit/scripts/test_ralph_shell_project_dir.py)
- [tests/unit/test_convergence.py](tests/unit/test_convergence.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)
- [tests/unit/test_ralph_parser.py](tests/unit/test_ralph_parser.py)
- [tests/unit/test_ralph_shell.py](tests/unit/test_ralph_shell.py)

</details>



## Purpose and Scope

This page explains the evolutionary loop mechanism that enables Ouroboros to autonomously refine project specifications and implementations across generations. The loop transforms a static seed specification into a self-improving system that iterates until convergence through a closed-loop cycle of execution, evaluation, and ontological mutation [src/ouroboros/evolution/loop.py:1-12]().

For the philosophical foundation behind this approach, see [The Ouroboros Philosophy](3.1). For implementation details of the underlying engines, see [Evolutionary Loop](5.2.3) in the Architecture section.

---

## The Two-Phase Design

The evolutionary loop operates differently for Generation 1 versus subsequent generations. This distinction reflects the fundamental transition from human-guided crystallization to autonomous machine refinement.

### Generation 1: Interview-Driven
Generation 1 begins with human input through the Socratic interview process. The `InterviewEngine` interacts with the user to clarify requirements until the ambiguity score drops below the gate threshold of 0.2.

**Gen 1 Lifecycle:**
`User Input → Interview → Seed Generation → Execute → Evaluate`

The interview produces a `Seed` specification [src/ouroboros/core/seed.py:23]() that serves as the initial ontology (`O₁`). This seed is then executed and evaluated, but **no Wonder or Reflect phases occur** in Generation 1—there is no previous execution data to learn from [src/ouroboros/evolution/loop.py:184-187]().

### Generation 2+: Autonomous Evolution
From Generation 2 onward, the system operates autonomously. Each generation examines the delta between what was intended and what was built in the previous generation [src/ouroboros/evolution/loop.py:189-197]().

**Gen 2+ Lifecycle:**
`Wonder(Oₙ, Eₙ) → Reflect → Seed(Oₙ₊₁) → Execute → Evaluate`

This is the "eating its tail" mechanism: the output of evaluation and execution becomes the input for the next generation's seed specification [src/ouroboros/evolution/reflect.py:6-7]().

**Diagram: Two-Phase Design and Code Entities**

```mermaid
graph TB
    subgraph "Generation_1_External_Input"
        UI["User Context"]
        Interview["InterviewEngine"]
        SeedGen1["ooo seed"]
        Exec1["EvolutionaryLoop.execute_generation(gen=1)"]
        Eval1["EvaluationPipeline"]
    end
    
    subgraph "Generation_2_Autonomous_Loop"
        Wonder["WonderEngine.wonder()"]
        Reflect["ReflectEngine.reflect()"]
        SeedGen2["SeedGenerator.generate_from_reflect()"]
        Exec2["EvolutionaryLoop.execute_generation(gen=n)"]
        Eval2["EvaluationPipeline"]
    end
    
    UI --> Interview
    Interview --> SeedGen1
    SeedGen1 --> Exec1
    Exec1 --> Eval1
    
    Eval1 -. "EvaluationSummary" .-> Wonder
    Wonder --> Reflect
    Reflect --> SeedGen2
    SeedGen2 --> Exec2
    Exec2 --> Eval2
    Eval2 -. "EvaluationSummary" .-> Wonder
```
Sources: [src/ouroboros/evolution/loop.py:182-197](), [src/ouroboros/evolution/wonder.py:1-9](), [src/ouroboros/evolution/reflect.py:1-11]()

---

## Generation Phases

### Wonder Phase
The Wonder phase identifies the "unknown unknowns." The `WonderEngine` examines the current `OntologySchema`, `EvaluationSummary`, and the raw execution output to identify gaps and tensions [src/ouroboros/evolution/wonder.py:1-9]().

It produces `WonderOutput` [src/ouroboros/evolution/wonder.py:37]() containing:
*   **questions**: Ontological gaps and hidden assumptions [src/ouroboros/evolution/wonder.py:44]().
*   **ontology_tensions**: Contradictions between the specification and reality [src/ouroboros/evolution/wonder.py:45]().
*   **should_continue**: A boolean flag indicating if the loop should proceed [src/ouroboros/evolution/wonder.py:46]().
*   **reasoning**: Philosophical justification for the proposed inquiries [src/ouroboros/evolution/wonder.py:47]().

The phase includes a **degraded mode**: if the LLM call fails, it generates fallback questions from evaluation gaps to prevent loop halting [src/ouroboros/evolution/wonder.py:57-59](), emitting a `lineage_wonder_degraded` event [src/ouroboros/events/lineage.py:51]().

### Reflect Phase
The Reflect phase proposes mutations. The `ReflectEngine` synthesizes the `WonderOutput` and execution results to produce a `ReflectOutput` [src/ouroboros/evolution/reflect.py:50-62]().

*   **OntologyMutation**: Specific field-level changes (`ADD`, `MODIFY`, `REMOVE`) to the domain model [src/ouroboros/evolution/reflect.py:40-48]().
*   **refined_acs**: Updated acceptance criteria that address the questions raised in the Wonder phase [src/ouroboros/evolution/reflect.py:59]().

**Minimal Change Principle**: If the evaluation score is high (≥ 0.8) and approved, Reflect minimizes mutations to encourage convergence [src/ouroboros/evolution/reflect.py:74-75]().

Sources: [src/ouroboros/evolution/wonder.py:145-164](), [src/ouroboros/evolution/reflect.py:174-181]()

---

## Convergence and Termination

The loop is governed by `ConvergenceCriteria`, which determines when the system has reached a stable state [src/ouroboros/evolution/convergence.py:38-48]().

### Termination Signals
1.  **Ontology Stability**: The similarity between the current ontology and the previous one exceeds the `convergence_threshold` (default 0.95) [src/ouroboros/evolution/convergence.py:102]().
2.  **Stagnation**: Similarity remains high for a `stagnation_window` (default 3) without achieving full approval [src/ouroboros/evolution/convergence.py:43]().
3.  **Oscillation**: The system detects it is toggling between two states [src/ouroboros/evolution/convergence.py:54](). Pattern detection (e.g., A, B, A) triggers convergence with an oscillation reason [tests/unit/test_convergence.py:83-93]().
4.  **Hard Cap**: Reaching `max_generations` (default 30) [src/ouroboros/evolution/convergence.py:83-84]().

### Gating Mechanisms
Convergence can be blocked even if similarity is high if:
*   **Evaluation Gate**: The score is below `eval_min_score` (default 0.7) [src/ouroboros/evolution/convergence.py:104-109]().
*   **Regression Gate**: Current performance is worse than previous generations on specific ACs, detected by the `RegressionDetector` [src/ouroboros/evolution/convergence.py:139-143]().
*   **Validation Gate**: The implementation fails structural validation checks [src/ouroboros/evolution/convergence.py:174]().
*   **Evolution Gate**: Convergence is withheld if the ontology never actually evolved across generations [src/ouroboros/evolution/convergence.py:160-171]().

Sources: [src/ouroboros/evolution/convergence.py:41-61](), [src/ouroboros/evolution/convergence.py:101-174](), [tests/unit/test_convergence.py:80-106]()

---

## Ralph and Lateral Thinking

The `ralph.sh` script and `ralph.py` client provide a persistent execution environment that handles the loop's lifecycle across potentially unstable connections [scripts/ralph.sh:1-12]().

### Breaking Stagnation
When the loop returns a `StepAction.STAGNATED` result, Ralph invokes `ouroboros_lateral_think` [scripts/ralph.py:180-190](). This uses the `Unstuck` mechanism to apply a "contrarian" persona, forcing the system to reconsider its fundamental approach rather than repeating failing logic [scripts/ralph.py:187]().

### Persistence and Lineage Tracking
Ralph tracks the `lineage_id` across cycles and can perform git snapshots. After each successful generation, it creates a git tag `ooo/{lineage_id}/gen_{N}` [scripts/ralph.sh:110-112](). If a generation fails, it can rollback the working tree to the previous generation's tag [scripts/ralph.sh:140-170]().

**Diagram: Persistence and Control Flow**

```mermaid
graph LR
    subgraph "External_Control"
        RalphSH["scripts/ralph.sh"]
        RalphPY["scripts/ralph.py"]
    end

    subgraph "MCP_Server"
        Handler["EvolveStepHandler"]
        Loop["EvolutionaryLoop"]
        Projector["LineageProjector"]
        Store["EventStore_SQLite"]
    end

    RalphSH --> RalphPY
    RalphPY -- "ouroboros_evolve_step" --> Handler
    Handler --> Loop
    Loop -- "Append Events" --> Store
    Store -- "BaseEvent list" --> Projector
    Projector -- "OntologyLineage" --> Loop
    Loop -- "StepResult" --> Handler
    Handler -- "Markdown + Metadata" --> RalphPY
    RalphPY -- "If stagnated" --> Lateral["ouroboros_lateral_think"]
```

Sources: [scripts/ralph.sh:197-220](), [scripts/ralph.py:134-192](), [src/ouroboros/evolution/projector.py:31-48](), [src/ouroboros/evolution/loop.py:144-152]()

---

## State and Event Mapping

The loop translates execution outcomes into `StepAction` values which are then mapped to `Directive` events to signal the control plane [src/ouroboros/evolution/loop.py:132-140]().

| StepAction | Directive | Terminal? |
| :--- | :--- | :--- |
| `CONTINUE` | N/A | No |
| `CONVERGED` | `CONVERGE` | Yes |
| `STAGNATED` | `UNSTUCK` | No |
| `EXHAUSTED` | `CANCEL` | Yes |
| `FAILED` | `RETRY` / `CANCEL` | Budget dependent |
| `INTERRUPTED`| N/A | Yes |

Sources: [src/ouroboros/evolution/loop.py:132-140](), [src/ouroboros/evolution/directive_mapping.py:54-58]()

---

# Page: Socratic Interview and Ambiguity Scoring

# Socratic Interview and Ambiguity Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/agents/codebase-explorer.md](src/ouroboros/agents/codebase-explorer.md)
- [src/ouroboros/agents/seed-architect.md](src/ouroboros/agents/seed-architect.md)
- [src/ouroboros/agents/socratic-interviewer.md](src/ouroboros/agents/socratic-interviewer.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_interview_research_prefix.py](tests/unit/bigbang/test_interview_research_prefix.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)

</details>



## Purpose and Scope

This document explains the Socratic interview process and ambiguity scoring system that gates seed generation in Ouroboros. The interview uses iterative questioning to expose hidden assumptions and refine vague ideas into clear requirements. Ambiguity scoring quantifies requirement clarity using weighted dimensions, enforcing a mathematical threshold (≤0.2) before allowing seed generation.

For information about seed generation that follows the interview, see [3.4 Seed Generation and Ontology](). For the broader evolutionary loop that uses seeds, see [3.2 The Evolutionary Loop]().

---

## Interview Process Flow

```mermaid
graph TB
    Start["User invokes<br/>ooo interview"]
    
    subgraph "Entry Point"
        SkillFile["skills/interview/SKILL.md"]
        VersionCheck["Step 0: Version Check<br/>curl GitHub API"]
        LoadMCP["Step 0.5: Load MCP Tools<br/>ToolSearch +ouroboros interview"]
    end
    
    subgraph "Path Decision"
        MCPAvailable{"MCP Tool Found?"}
        PathA["Path A: MCP Mode<br/>ouroboros_interview tool"]
        PathB["Path B: Plugin Fallback<br/>agents/socratic-interviewer.md"]
    end
    
    subgraph "Interview Session (MCP)"
        StartSession["InterviewEngine.start_interview()<br/>Create InterviewState"]
        BrownfieldCheck{"cwd provided?<br/>detect_brownfield()"}
        Explore["CodebaseExplorer.explore()<br/>Scan tech stack"]
        AskQuestion["InterviewEngine.ask_next_question()<br/>LLM generates question"]
        AskUser["AskUserQuestion tool<br/>Structured options"]
        RecordResponse["InterviewEngine.record_response()<br/>Append InterviewRound"]
        SaveState["InterviewEngine.save_state()<br/>~/.ouroboros/data/interview_*.json"]
        UserDone{"User says 'done'?"}
        Complete["InterviewEngine.complete_interview()<br/>Set status=COMPLETED"]
    end
    
    subgraph "Next Phase"
        NextStep["ooo seed<br/>Generate specification"]
    end
    
    Start --> SkillFile
    SkillFile --> VersionCheck
    VersionCheck --> LoadMCP
    LoadMCP --> MCPAvailable
    
    MCPAvailable -->|Yes| PathA
    MCPAvailable -->|No| PathB
    
    PathA --> StartSession
    StartSession --> BrownfieldCheck
    BrownfieldCheck -->|Yes| Explore
    BrownfieldCheck -->|No| AskQuestion
    Explore --> AskQuestion
    
    AskQuestion --> AskUser
    AskUser --> RecordResponse
    RecordResponse --> SaveState
    SaveState --> UserDone
    UserDone -->|No| AskQuestion
    UserDone -->|Yes| Complete
    
    PathB --> AskQuestion
    
    Complete --> NextStep
    
    style PathA stroke-dasharray: 5 5
    style PathB stroke-dasharray: 5 5
```

**Interview Process Flow**

The interview begins when a user invokes `ooo interview`. The system attempts to load MCP tools; if the `ouroboros_interview` MCP tool is available (Path A), it creates a persistent `InterviewState` [src/ouroboros/bigbang/interview.py:162-182]() and enters a question-answer loop. If not (Path B), it falls back to the `socratic-interviewer.md` persona for in-memory conversation.

In MCP mode, the `InterviewHandler` [src/ouroboros/mcp/tools/authoring_handlers.py:5-6]() manages the session, delegating to `InterviewEngine` [src/ouroboros/bigbang/interview.py:35-37](). Brownfield projects trigger `CodebaseExplorer` to scan the codebase for tech stacks. Each round uses the LLM to generate questions [src/ouroboros/bigbang/interview.py:330-380](), and records responses in `InterviewState`. The user controls when to stop—there is no automatic completion based on round count, though scoring begins after 3 rounds [src/ouroboros/bigbang/interview.py:33-35]().

**Sources:** [src/ouroboros/bigbang/interview.py:1-40](), [src/ouroboros/mcp/tools/authoring_handlers.py:1-50]()

---

## Ambiguity Scoring System

### Weighted Clarity Formula

Ambiguity is calculated as the inverse of weighted clarity [src/ouroboros/bigbang/ambiguity.py:1-10](). Each dimension is scored 0.0–1.0 by an LLM (temperature 0.1 for reproducibility [src/ouroboros/bigbang/ambiguity.py:57]()), then multiplied by its weight:

| Dimension | Greenfield Weight | Brownfield Weight | Description |
|:----------|:-----------------:|:-----------------:|:------------|
| **Goal Clarity** | 40% [src/ouroboros/bigbang/ambiguity.py:46]() | 35% [src/ouroboros/bigbang/ambiguity.py:51]() | Is the objective specific and measurable? |
| **Constraint Clarity** | 30% [src/ouroboros/bigbang/ambiguity.py:47]() | 25% [src/ouroboros/bigbang/ambiguity.py:52]() | Are hard limitations defined? |
| **Success Criteria** | 30% [src/ouroboros/bigbang/ambiguity.py:48]() | 25% [src/ouroboros/bigbang/ambiguity.py:53]() | Are outcomes testable and concrete? |
| **Context Clarity** | — | 15% [src/ouroboros/bigbang/ambiguity.py:54]() | Is the existing codebase understood? |

### Threshold Gate (The 0.2 Gate)

**Ambiguity ≤ 0.2** is the mandatory threshold (`AMBIGUITY_THRESHOLD`) [src/ouroboros/bigbang/ambiguity.py:35]() required before seed generation can proceed. Above this threshold, architectural assumptions remain too unclear for reliable execution.

### Milestone Progression

Scores are categorized into qualitative milestones to guide the `InterviewEngine` [src/ouroboros/bigbang/ambiguity.py:68-107]():
- **INITIAL (1.0 - 0.4)**: Core requirements identified.
- **PROGRESS (0.4 - 0.3)**: Most requirements captured.
- **REFINED (0.3 - 0.2)**: Success criteria partially defined.
- **READY (≤ 0.2)**: Ready for Seed generation.

### Storage in InterviewState

```mermaid
graph LR
    subgraph "InterviewState Model"
        State["InterviewState"]
        AmbScore["ambiguity_score: float | None<br/>(0.0-1.0)"]
        AmbBreak["ambiguity_breakdown: dict | None"]
        Methods["store_ambiguity()<br/>clear_stored_ambiguity()"]
    end
    
    subgraph "Breakdown Structure"
        GoalClarity["goal_clarity:<br/>name, clarity_score,<br/>weight, justification"]
        ConstraintClarity["constraint_clarity:<br/>name, clarity_score,<br/>weight, justification"]
        SuccessClarity["success_criteria_clarity:<br/>name, clarity_score,<br/>weight, justification"]
        ContextClarity["context_clarity:<br/>(brownfield only)<br/>name, clarity_score,<br/>weight, justification"]
    end
    
    State --> AmbScore
    State --> AmbBreak
    State --> Methods
    
    AmbBreak --> GoalClarity
    AmbBreak --> ConstraintClarity
    AmbBreak --> SuccessClarity
    AmbBreak --> ContextClarity
```

**Ambiguity Storage in InterviewState**

The `InterviewState` model persists ambiguity snapshots. The `ambiguity_score` field caches the most recent calculation [src/ouroboros/bigbang/interview.py:188](), while `ambiguity_breakdown` stores the per-dimension analysis [src/ouroboros/bigbang/interview.py:189](). These fields are cleared via `clear_stored_ambiguity()` when new rounds are added to ensure the score reflects the latest user input [src/ouroboros/bigbang/interview.py:195-199]().

**Sources:** [src/ouroboros/bigbang/ambiguity.py:144-187](), [src/ouroboros/bigbang/interview.py:162-237]()

---

## Interview State Management

```mermaid
classDiagram
    class InterviewState {
        +string interview_id
        +InterviewStatus status
        +list~InterviewRound~ rounds
        +string initial_context
        +datetime created_at
        +datetime updated_at
        +bool is_brownfield
        +list~string~ codebase_paths
        +string codebase_context
        +bool explore_completed
        +float ambiguity_score
        +dict ambiguity_breakdown
        +int current_round_number
        +bool is_complete
        +mark_updated()
        +clear_stored_ambiguity()
    }
    
    class InterviewRound {
        +int round_number (ge=1)
        +string question
        +string user_response
        +datetime timestamp
    }
    
    class InterviewStatus {
        <<enumeration>>
        IN_PROGRESS
        COMPLETED
        ABORTED
    }
    
    class InterviewEngine {
        +LLMAdapter llm_adapter
        +Path state_dir
        +string model
        +float temperature
        +int max_tokens
        +start_interview()
        +ask_next_question()
        +record_response()
        +complete_interview()
        +save_state()
        +load_state()
    }
    
    InterviewState *-- InterviewRound : contains
    InterviewState --> InterviewStatus : uses
    InterviewEngine --> InterviewState : manages
```

**Interview State Class Diagram**

The `InterviewState` [src/ouroboros/bigbang/interview.py:162-182]() model is a Pydantic `BaseModel` that holds all session data. Key properties:

- **`current_round_number`**: Returns `len(self.rounds) + 1` dynamically [src/ouroboros/bigbang/interview.py:184-186]().
- **`is_complete`**: Only `True` when `status == InterviewStatus.COMPLETED` [src/ouroboros/bigbang/interview.py:189-191]().
- **`mark_updated()`**: Updates the `updated_at` timestamp [src/ouroboros/bigbang/interview.py:192-194]().

**Sources:** [src/ouroboros/bigbang/interview.py:138-237](), [src/ouroboros/bigbang/interview.py:239-289]()

---

## Technical Implementation Details

### Perspective-Driven Questioning

The `InterviewEngine` rotates through internal perspectives to ensure breadth and depth [src/ouroboros/bigbang/interview.py:90-135]():
- **RESEARCHER**: Focuses on feasibility and technical discovery.
- **SIMPLIFIER**: Attempts to reduce complexity and scope.
- **ARCHITECT**: Concentrates on structure, patterns, and hard constraints.
- **BREADTH-KEEPER**: Ensures the interview doesn't get stuck in a single sub-topic.
- **SEED-CLOSER**: Activates when ambiguity is near the threshold (≤0.25) to push for finalization [src/ouroboros/bigbang/ambiguity.py:36]().

### Context Safety and Truncation

To prevent CLI prompt failures, the engine monitors the size of the initial context. If it exceeds `MAX_PROMPT_SAFE_INITIAL_CONTEXT_CHARS` (3500 chars), the system requires a summary [src/ouroboros/bigbang/interview.py:40-46](). The engine also estimates the total serialized prompt size to stay below the `AGENT_SDK_CLI_SAFE_PROMPT_CHARS` (14,000 chars) cliff [src/ouroboros/bigbang/interview.py:58-69]().

### Client-Side Gates

For seed generation, the `GenerateSeedHandler` checks for mandatory client-side acknowledgments [src/ouroboros/mcp/tools/authoring_handlers.py:83-89]():
- `seed_ready_acceptance_guard`: Confirms the user is satisfied with the current state.
- `restate_goal_approved`: Confirms the final goal restatement is accurate.

Failure to provide these gates can block generation if `OUROBOROS_REQUIRE_CLIENT_GATES=1` is set [src/ouroboros/mcp/tools/authoring_handlers.py:120-139]().

### PM Interview Variant

A specialized `PMInterviewEngine` [src/ouroboros/mcp/tools/pm_handler.py:39]() exists for product-focused requirement gathering. It adds features like:
- **Deferred Items**: Questions categorized as "development-time" decisions rather than "planning-time" requirements [src/ouroboros/mcp/tools/pm_handler.py:8-12]().
- **Decide Later**: Items explicitly marked to be resolved during implementation [src/ouroboros/mcp/tools/pm_handler.py:103-106]().
- **Diff Computation**: Tracking exactly which items were added to the deferred/decide-later lists during a specific round [src/ouroboros/mcp/tools/pm_handler.py:8-12]().

**Sources:** [src/ouroboros/bigbang/interview.py:32-118](), [src/ouroboros/bigbang/ambiguity.py:35-58](), [src/ouroboros/mcp/tools/authoring_handlers.py:81-146](), [src/ouroboros/mcp/tools/pm_handler.py:1-150]()

---

# Page: Seed Generation and Ontology

# Seed Generation and Ontology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/auto/answerer.py](src/ouroboros/auto/answerer.py)
- [src/ouroboros/auto/auto_fill.py](src/ouroboros/auto/auto_fill.py)
- [src/ouroboros/auto/grading.py](src/ouroboros/auto/grading.py)
- [src/ouroboros/auto/ledger.py](src/ouroboros/auto/ledger.py)
- [src/ouroboros/auto/ledger_seed.py](src/ouroboros/auto/ledger_seed.py)
- [src/ouroboros/auto/seed_repairer.py](src/ouroboros/auto/seed_repairer.py)
- [src/ouroboros/auto/seed_reviewer.py](src/ouroboros/auto/seed_reviewer.py)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/core/seed.py](src/ouroboros/core/seed.py)
- [src/ouroboros/core/seed_contract.py](src/ouroboros/core/seed_contract.py)
- [src/ouroboros/core/seed_contract_prompt.py](src/ouroboros/core/seed_contract_prompt.py)
- [src/ouroboros/orchestrator/heartbeat.py](src/ouroboros/orchestrator/heartbeat.py)
- [tests/e2e/test_full_workflow.py](tests/e2e/test_full_workflow.py)
- [tests/e2e/test_session_persistence.py](tests/e2e/test_session_persistence.py)
- [tests/unit/auto/test_auto_fill.py](tests/unit/auto/test_auto_fill.py)
- [tests/unit/auto/test_ledger_grading_answerer.py](tests/unit/auto/test_ledger_grading_answerer.py)
- [tests/unit/auto/test_ledger_seed.py](tests/unit/auto/test_ledger_seed.py)
- [tests/unit/auto/test_pipeline_partial_product_terminal.py](tests/unit/auto/test_pipeline_partial_product_terminal.py)
- [tests/unit/auto/test_seed_repairer_bounded.py](tests/unit/auto/test_seed_repairer_bounded.py)
- [tests/unit/auto/test_state.py](tests/unit/auto/test_state.py)
- [tests/unit/auto/test_user_preference_and_floor.py](tests/unit/auto/test_user_preference_and_floor.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/orchestrator/test_seed_prompt.py](tests/unit/orchestrator/test_seed_prompt.py)

</details>



This page explains how Ouroboros crystallizes interview conversations into executable specifications called **Seeds**, and how the **Ontology Schema** defines the domain model that evolves across generations. Seeds serve as the contract between human intent and machine execution, encoding goals, constraints, acceptance criteria, and the ontological structure of the system being built.

**Related pages:**
- For the interview process that produces seed inputs, see **3.3 Socratic Interview and Ambiguity Scoring**
- For how seeds are executed, see **4.1.3 ooo run**
- For how ontologies evolve across generations, see **3.2 The Evolutionary Loop**

---

## Seed YAML Structure

A Seed is a YAML document that captures the complete specification of what needs to be built. It is defined by the `Seed` Pydantic model [src/ouroboros/core/seed.py:156-201](). It is designed to be immutable once generated, ensuring consistency throughout the workflow lifecycle [src/ouroboros/core/seed.py:159-165]().

| Section | Required | Purpose | Code Reference |
|---------|----------|---------|----------------|
| `goal` | Yes | Primary objective in natural language | [src/ouroboros/core/seed.py:168-168]() |
| `constraints` | Yes | Hard limitations and requirements | [src/ouroboros/core/seed.py:169-169]() |
| `acceptance_criteria` | Yes | Measurable success conditions | [src/ouroboros/core/seed.py:170-170]() |
| `ontology_schema` | Yes | Domain model structure | [src/ouroboros/core/seed.py:171-171]() |
| `evaluation_principles` | No | Quality criteria with weights | [src/ouroboros/core/seed.py:172-172]() |
| `exit_conditions` | No | When to stop execution | [src/ouroboros/core/seed.py:173-173]() |
| `metadata` | Yes | Provenance and scoring | [src/ouroboros/core/seed.py:174-174]() |

### Complete Example

```yaml
goal: Build a CLI task management tool with SQLite persistence
constraints:
  - Python 3.14+
  - No external database (SQLite only)
acceptance_criteria:
  - Tasks can be created with title and description
  - Tasks can be listed in table format
ontology_schema:
  name: TaskManager
  description: Task management domain model
  fields:
    - name: tasks
      type: array
      description: Collection of all tasks
      required: true
evaluation_principles:
  - name: completeness
    description: All requirements implemented
    weight: 0.4
exit_conditions:
  - name: verified
    description: Checks pass
    evaluation_criteria: "All acceptance criteria pass"
metadata:
  seed_id: seed_a1b2c3d4e5f6
  version: "1.0.0"
  ambiguity_score: 0.15
  interview_id: test_001
```

**Sources:** [src/ouroboros/core/seed.py:156-201](), [src/ouroboros/bigbang/seed_generator.py:1-40](), [tests/unit/auto/test_ledger_grading_answerer.py:42-63]()

---

## Ontology Schema

The **Ontology Schema** (`OntologySchema`) is the structural heart of a Seed [src/ouroboros/core/seed.py:74-90](). It defines the domain model—the entities, their properties, and relationships—the system must preserve throughout iterations. It acts as a "conceptual lens" rather than a mandatory output shape [src/ouroboros/core/seed.py:77-79]().

### Schema Structure

Every ontology schema has three mandatory components:

```yaml
ontology_schema:
  name: "SchemaName"          # Root identifier [src/ouroboros/core/seed.py:87]
  description: "purpose"      # Purpose and scope [src/ouroboros/core/seed.py:88]
  fields: [...]               # Tuple of OntologyField objects [src/ouroboros/core/seed.py:89]
```

### OntologyField Definition

Each `OntologyField` specifies [src/ouroboros/core/seed.py:56-72]():

| Property | Required | Description | Code Reference |
|----------|----------|-------------|----------------|
| `name` | Yes | Field identifier | [src/ouroboros/core/seed.py:68-68]() |
| `field_type` | Yes | Data type (string, array, etc.) | [src/ouroboros/core/seed.py:69-69]() |
| `description` | Yes | Semantic meaning | [src/ouroboros/core/seed.py:70-70]() |
| `required` | Yes | Whether the field is mandatory | [src/ouroboros/core/seed.py:71-71]() |

### Ontological Lens in Execution

During execution, the ontology is rendered as a **Conceptual Lens** via `render_ontology_lens_section` [src/ouroboros/core/seed_contract_prompt.py:57-97](). It instructs execution agents to:
- Preserve concepts and boundaries when decisions are ambiguous [src/ouroboros/core/seed_contract_prompt.py:88-89]().
- Avoid introducing concepts that contradict the ontology [src/ouroboros/core/seed_contract_prompt.py:90]().
- Ensure required concepts remain represented in reasoning or artifacts [src/ouroboros/core/seed_contract_prompt.py:94]().

**Sources:** [src/ouroboros/core/seed.py:56-90](), [src/ouroboros/core/seed_contract_prompt.py:57-97]()

---

## Ambiguity Scoring: The 0.2 Threshold Gate

Before a Seed can be generated from an interview, it must pass an **ambiguity gate**: the score must be **≤ 0.2** [src/ouroboros/bigbang/ambiguity.py:35]().

### Diagram: Ambiguity Scoring System

```mermaid
graph TD
    "InterviewState"["InterviewState"]
    "AmbiguityScorer"["AmbiguityScorer.score()"]
    "Dimensions"["Clarity Dimensions"]
    
    "Goal"["Goal Clarity (40%)"]
    "Constraint"["Constraint Clarity (30%)"]
    "Success"["Success Criteria (30%)"]
    "Context"["Context (15% - Brownfield)"]
    
    "LLM"["LLM Scoring (JSON)"]
    "WeightedSum"["Weighted Sum Calculation"]
    "AmbiguityScore"["AmbiguityScore.overall_score"]
    
    "Gate"{"score <= 0.2?"}
    "Error"["ValidationError"]
    "SeedGen"["SeedGenerator.generate()"]
    
    "InterviewState" --> "AmbiguityScorer"
    "AmbiguityScorer" --> "Dimensions"
    "Dimensions" --> "Goal"
    "Dimensions" --> "Constraint"
    "Dimensions" --> "Success"
    "Dimensions" --> "Context"
    
    "Goal" --> "LLM"
    "Constraint" --> "LLM"
    "Success" --> "LLM"
    "Context" --> "LLM"
    
    "LLM" --> "WeightedSum"
    "WeightedSum" --> "AmbiguityScore"
    "AmbiguityScore" --> "Gate"
    
    "Gate" -->|No| "Error"
    "Gate" -->|Yes| "SeedGen"
```

### Scoring Weights

The `AmbiguityScorer` uses different weights depending on whether the project is Greenfield or Brownfield [src/ouroboros/bigbang/ambiguity.py:46-54]():

| Component | Greenfield Weight | Brownfield Weight |
|-----------|-------------------|-------------------|
| Goal Clarity | 0.40 | 0.35 |
| Constraint Clarity | 0.30 | 0.25 |
| Success Criteria | 0.30 | 0.25 |
| Context Clarity | N/A | 0.15 |

**Sources:** [src/ouroboros/bigbang/ambiguity.py:1-54](), [src/ouroboros/bigbang/ambiguity.py:189-210](), [src/ouroboros/bigbang/interview.py:178-185]()

---

## Seed Generation and Repair

The `SeedGenerator` transforms an `InterviewState` into an immutable `Seed` [src/ouroboros/bigbang/seed_generator.py:51-81](). In auto-mode, the system utilizes a **Seed Draft Ledger** to track convergence [src/ouroboros/auto/ledger.py:1-20]().

### Diagram: Interview to Seed Pipeline

```mermaid
graph LR
    subgraph "Phase 1: Validation"
        "CheckAmbig"["ambiguity_score.is_ready_for_seed"]
    end
    
    subgraph "Phase 2: Extraction"
        "LLMExtract"["SeedGenerator._extract_requirements()"]
        "Structure"["Structured Requirements"]
    end
    
    subgraph "Phase 3: Assembly"
        "BuildSeed"["SeedGenerator._build_seed()"]
        "Metadata"["SeedMetadata creation"]
    end
    
    "CheckAmbig" -->|True| "LLMExtract"
    "LLMExtract" --> "Structure"
    "Structure" --> "BuildSeed"
    "BuildSeed" --> "Metadata"
    "Metadata" --> "FinalSeed"["Immutable Seed Object"]
```

### Seed Draft Ledger and Grading

In automated workflows, the `SeedDraftLedger` tracks requirements from multiple sources including `USER_GOAL`, `REPO_FACT`, and `EXISTING_CONVENTION` [src/ouroboros/auto/ledger.py:11-27](). Before execution, the `GradeGate` ensures the seed meets "A-grade" standards [src/ouroboros/auto/grading.py:109-110]().

If a seed fails grading (e.g., due to `vague_acceptance_criteria`), the `SeedRepairer` attempts to deterministically fix the failures [src/ouroboros/auto/seed_repairer.py:82-91](). Common repairs include replacing vague terms with observable predicates [src/ouroboros/auto/seed_repairer.py:150-153]().

### Brownfield Context

For Brownfield projects, the seed incorporates discovered state. The `AutoAnswerer` routes questions about project structure or frameworks to `runtime_context` using `REPO_FACT` evidence [src/ouroboros/auto/answerer.py:66-80](). This ensures the generated Seed respects the existing codebase's patterns [src/ouroboros/auto/ledger.py:72]().

**Sources:** [src/ouroboros/bigbang/seed_generator.py:90-195](), [src/ouroboros/auto/ledger.py:1-73](), [src/ouroboros/auto/grading.py:147-188](), [src/ouroboros/auto/seed_repairer.py:107-168]()

---

## Code Architecture

### Key Classes and Roles

| Class | File | Responsibility |
|-------|------|----------------|
| `Seed` | [src/ouroboros/core/seed.py:156]() | The immutable Pydantic model representing the final specification. |
| `SeedGenerator` | [src/ouroboros/bigbang/seed_generator.py:51]() | Orchestrates transformation from `InterviewState` to `Seed`. |
| `SeedDraftLedger` | [src/ouroboros/auto/ledger.py:1]() | Tracks facts and gaps during auto-mode convergence. |
| `GradeGate` | [src/ouroboros/auto/grading.py:109]() | Deterministic quality gate preventing low-grade Seeds from executing. |
| `SeedRepairer` | [src/ouroboros/auto/seed_repairer.py:82]() | Applies deterministic fixes to Seeds that fail grading. |

### Data Flow: Natural Language to Code Entity

1. **User Response**: String captured in `InterviewRound.user_response` [src/ouroboros/bigbang/interview.py:158]().
2. **Analysis**: `AmbiguityScorer` evaluates the `InterviewState` to produce an `AmbiguityScore` [src/ouroboros/bigbang/ambiguity.py:231]().
3. **Ledger Tracking**: In auto-mode, the `AutoAnswerer` classifies intent and updates the `SeedDraftLedger` [src/ouroboros/auto/answerer.py:143-162]().
4. **Validation**: `SeedGenerator.generate` checks the `AMBIGUITY_THRESHOLD` gate [src/ouroboros/bigbang/seed_generator.py:141]().
5. **Crystallization**: `SeedGenerator._build_seed` instantiates the `Seed` Pydantic model with immutable configuration [src/ouroboros/bigbang/seed_generator.py:187]().

**Sources:** [src/ouroboros/bigbang/seed_generator.py:1-210](), [src/ouroboros/bigbang/ambiguity.py:1-210](), [src/ouroboros/auto/ledger.py:1-160](), [src/ouroboros/auto/answerer.py:116-162]()

---

# Page: Convergence and Termination

# Convergence and Termination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/watchdog-cancellation.md](docs/contributing/watchdog-cancellation.md)
- [scripts/ralph-rewind.py](scripts/ralph-rewind.py)
- [scripts/ralph.py](scripts/ralph.py)
- [scripts/ralph.sh](scripts/ralph.sh)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/convergence.py](src/ouroboros/evolution/convergence.py)
- [src/ouroboros/evolution/directive_mapping.py](src/ouroboros/evolution/directive_mapping.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/material_progress.py](src/ouroboros/evolution/material_progress.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/evolution/watchdog.py](src/ouroboros/evolution/watchdog.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_directive_mapping.py](tests/unit/evolution/test_directive_mapping.py)
- [tests/unit/evolution/test_generation_watchdog.py](tests/unit/evolution/test_generation_watchdog.py)
- [tests/unit/evolution/test_material_progress.py](tests/unit/evolution/test_material_progress.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/scripts/test_ralph_shell_project_dir.py](tests/unit/scripts/test_ralph_shell_project_dir.py)
- [tests/unit/test_convergence.py](tests/unit/test_convergence.py)
- [tests/unit/test_evolve_step.py](tests/unit/test_evolve_step.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)
- [tests/unit/test_ralph_parser.py](tests/unit/test_ralph_parser.py)
- [tests/unit/test_ralph_shell.py](tests/unit/test_ralph_shell.py)

</details>



This page explains how the evolutionary loop determines when to stop iterating. The convergence and termination system prevents infinite loops while ensuring the ontology has stabilized and performance requirements are met before halting evolution.

For information about the evolutionary loop itself, see [3.2 The Evolutionary Loop](). For details on how Wonder and Reflect produce ontology mutations, see [3.4 Seed Generation and Ontology]().

---

## Purpose and Scope

The evolutionary loop runs through Wonder → Reflect → Seed → Execute → Evaluate cycles, refining the ontology with each generation. Without termination logic, this loop would run indefinitely. The convergence system provides mathematical criteria for detecting when:

1.  **The ontology has stabilized**: Consecutive generations produce similar schemas.
2.  **The system is stuck**: Oscillating or spinning without progress.
3.  **The hard limit is reached**: Safety valve after `max_generations`.
4.  **Evaluation satisfaction is met**: Passing acceptance criteria and quality gates.
5.  **Runtime safety is threatened**: Watchdog timeouts for idle or hung processes.

This page documents the algorithms, thresholds, and code mechanisms that implement these stopping conditions.

---

## Ontology Similarity Calculation

### The Similarity Formula

Convergence is measured by comparing ontology schemas across generations. The similarity score is calculated using a weighted comparison of three dimensions in `OntologyDelta.compute()`.

| Component | Weight | Measures |
| :--- | :---: | :--- |
| **Name Overlap** | 50% | Proportion of field names present in both schemas (Jaccard-like) |
| **Type Match** | 30% | Of shared fields, how many have identical types |
| **Exact Match** | 20% | Of shared fields, how many have identical name + type + description |

**Sources:** [src/ouroboros/core/lineage.py:270-320](), [src/ouroboros/evolution/convergence.py:101-102]()

### Algorithm Details

The calculation is implemented as part of the `OntologyDelta` logic which compares two `OntologySchema` instances.

```mermaid
graph TB
    subgraph "OntologyDelta Logic"
        Input["OntologySchema old<br/>OntologySchema new"]
        ExtractNames["Extract field names<br/>old_names = {f.name for f in old.fields}<br/>new_names = {f.name for f in new.fields}"]
        NameOverlap["name_overlap =<br/>len(old_names ∩ new_names) ÷<br/>len(old_names ∪ new_names)"]
        
        SharedFields["shared_fields =<br/>old_names ∩ new_names"]
        TypeMatch["For each shared field:<br/>type_match +=<br/>1 if old[f].type == new[f].type"]
        ExactMatch["For each shared field:<br/>exact_match +=<br/>1 if name + type + desc all match"]
        
        Weighted["similarity =<br/>0.5 × name_overlap +<br/>0.2 × (type_match ÷ |shared|) +<br/>0.3 × (exact_match ÷ |shared|)"]
        Output["OntologyDelta<br/>similarity: float<br/>added_fields: tuple<br/>removed_fields: tuple<br/>modified_fields: tuple"]
        
        Input --> ExtractNames
        ExtractNames --> NameOverlap
        ExtractNames --> SharedFields
        SharedFields --> TypeMatch
        SharedFields --> ExactMatch
        NameOverlap --> Weighted
        TypeMatch --> Weighted
        ExactMatch --> Weighted
        Weighted --> Output
    end
```

**Sources:** [src/ouroboros/core/lineage.py:270-320]()

---

## Termination Conditions

The evolutionary loop can terminate in several ways, each producing a different `StepAction` in the `EvolutionaryLoop`.

### Termination States

```mermaid
graph LR
    Running["LineageStatus.ACTIVE"]
    Converged["LineageStatus.CONVERGED<br/>(similarity ≥ 0.95)"]
    Stagnated["LineageStatus.CONVERGED<br/>(stagnation pattern)"]
    Exhausted["LineageStatus.EXHAUSTED<br/>(gen ≥ max_generations)"]
    Interrupted["LineageStatus.ACTIVE<br/>(SIGINT / Shutdown)"]
    Failed["LineageStatus.ABORTED<br/>(error / timeout)"]
    
    Running -->|"StepAction.CONVERGED"| Converged
    Running -->|"StepAction.STAGNATED"| Stagnated
    Running -->|"StepAction.EXHAUSTED"| Exhausted
    Running -->|"StepAction.INTERRUPTED"| Interrupted
    Running -->|"StepAction.FAILED"| Failed
```

**Sources:** [src/ouroboros/evolution/loop.py:132-141](), [src/ouroboros/core/lineage.py:24-31]()

### StepAction Enum

The `StepAction` enum returned by `EvolutionaryLoop.evolve_step()` dictates the behavior of the orchestrator or CLI.

| Action | Meaning | Next Step |
| :--- | :--- | :--- |
| `CONTINUE` | Evolution should proceed to next generation | Call `evolve_step()` again |
| `CONVERGED` | Ontology stability ≥ threshold and quality gates passed | Stop loop, success |
| `STAGNATED` | Detected pathological pattern (oscillation, repetition) | Stop loop, success with warning |
| `EXHAUSTED` | Reached `max_generations` or terminal watchdog event | Stop loop, manual review |
| `INTERRUPTED` | Graceful shutdown requested (SIGINT) | Stop loop, save state for resume |
| `FAILED` | Critical error or watchdog timeout during execution | Stop loop, report error |

**Sources:** [src/ouroboros/evolution/loop.py:132-141]()

---

## Convergence Detection Logic

### ConvergenceCriteria Class

The `ConvergenceCriteria` class implements the decision logic. It evaluates the `OntologyLineage` (reconstructed via `LineageProjector`) against configured thresholds.

```python
# Default Configuration in EvolutionaryLoopConfig
@dataclass
class EvolutionaryLoopConfig:
    max_generations: int = 30
    convergence_threshold: float = 0.95
    stagnation_window: int = 3
    min_generations: int = 3
    enable_oscillation_detection: bool = True
    eval_gate_enabled: bool = True
    eval_min_score: float = 0.7
```

**Sources:** [src/ouroboros/evolution/loop.py:81-93](), [src/ouroboros/evolution/convergence.py:38-61]()

### Convergence Evaluation Pipeline

The `evaluate()` method processes signals in a specific order:

1.  **Hard Cap**: Checks if `num_completed >= max_generations` [src/ouroboros/evolution/convergence.py:81-84]().
2.  **Minimum Generations**: Ensures `min_generations` (default 3) are met [src/ouroboros/evolution/convergence.py:86-89]().
3.  **Similarity Threshold**: Checks if the latest similarity is ≥ `convergence_threshold` (default 0.95) [src/ouroboros/evolution/convergence.py:91-105]().
4.  **Quality Gates**: If similarity is high, it checks:
    *   **Eval Gate**: Blocks if `final_approved` is false or score < `eval_min_score` [src/ouroboros/evolution/convergence.py:107-124]().
    *   **AC Gate**: Blocks if specific Acceptance Criteria are failing [src/ouroboros/evolution/convergence.py:126-137]().
    *   **Regression Gate**: Blocks if ACs that passed previously are now failing [src/ouroboros/evolution/convergence.py:139-154]().
    *   **Evolution Gate**: Blocks if the ontology never actually changed from Gen 1 [src/ouroboros/evolution/convergence.py:156-161]().
5.  **Stagnation Detection**: Checks for oscillation or repetitive patterns [src/ouroboros/evolution/convergence.py:163-171]().

**Sources:** [src/ouroboros/evolution/convergence.py:62-171]()

---

## Stagnation and Watchdog Patterns

Stagnation indicates the loop is spinning without meaningful improvement or is hung at the process level.

### 1. Oscillation Detection
The system detects if the ontology is bouncing between two states (e.g., A → B → A). If `similarity(gen[n], gen[n-2]) >= threshold`, an oscillation is flagged.
**Sources:** [src/ouroboros/evolution/convergence.py:54-54](), [tests/unit/test_convergence.py:83-94]()

### 2. Regression Detection
The `RegressionDetector` compares the current `EvaluationSummary` against the best previous results. If an AC regresses from "Pass" to "Fail", convergence is blocked.
**Sources:** [src/ouroboros/evolution/convergence.py:139-154](), [src/ouroboros/evolution/regression.py:1-20]()

### 3. Generation Progress Watchdog
The `GenerationProgressWatchdog` monitors the `EventStore` in real-time to detect stalled generations [src/ouroboros/evolution/watchdog.py:53-74](). It maps specific timeouts to `Directive` signals via `watchdog_timeout_to_directive` [src/ouroboros/evolution/directive_mapping.py:125-153]().

| Timeout Kind | Directive | Logic |
| :--- | :--- | :--- |
| `safety_timeout` | `CANCEL` | Absolute upper bound on generation time. |
| `idle_timeout` | `CANCEL` | No events of any kind recorded in window. |
| `no_material_progress_timeout` | `UNSTUCK` | Events occur, but no ACs completed or files changed. |

**Sources:** [src/ouroboros/evolution/watchdog.py:149-153](), [src/ouroboros/evolution/directive_mapping.py:125-153](), [src/ouroboros/evolution/loop.py:166-174]()

---

## Graceful Interruption and Resume

Ouroboros supports graceful termination via SIGINT (Ctrl+C).

1.  **Detection**: `EvolutionaryLoop` handles interruption signals which transition the phase to `INTERRUPTED` [src/ouroboros/evolution/loop.py:438-444]().
2.  **Checkpointing**: At the end of each step, the loop checks for interruptions.
3.  **Event Emission**: If shutdown is requested, it emits a `lineage.generation.interrupted` event carrying `last_completed_phase` and `partial_state` [src/ouroboros/events/lineage.py:116-149]().
4.  **Resume**: `LineageProjector` scans the event history to reconstruct the `GenerationRecord` with the interrupted status, allowing `EvolutionaryLoop` to restart from the correct phase [src/ouroboros/evolution/projector.py:144-169]().

```mermaid
sequenceDiagram
    participant U as User (Ctrl+C)
    participant L as EvolutionaryLoop
    participant ES as EventStore
    participant P as LineageProjector

    U->>L: SIGINT
    Note over L: Signal received
    L->>L: poll loop state
    L->>ES: append(lineage_generation_interrupted)
    Note over L: Return StepAction.INTERRUPTED
    
    Note over U: User runs 'ooo evolve' again
    P->>ES: replay_lineage(id)
    ES-->>P: List[BaseEvent]
    P->>P: find_resume_point()
    P-->>L: (gen_num, phase)
    L->>L: Resume from phase
```

**Sources:** [src/ouroboros/evolution/loop.py:132-141](), [src/ouroboros/evolution/projector.py:144-169](), [src/ouroboros/events/lineage.py:116-149]()

---

## Persistent Loops (Ralph)

The `ralph.sh` script and `ralph.py` client facilitate long-running loops that survive process exits and handle stagnation autonomously.

*   **Logic**: `ralph.sh` calls `ralph.py` in a shell while-loop, piping JSON results between cycles [scripts/ralph.sh:197-220]().
*   **Stagnation Recovery**: If `ralph.py` receives a `stagnated` action (similarity plateau or oscillation), it invokes the `ouroboros_lateral_think` tool with a "contrarian" persona to force a change in approach [scripts/ralph.py:180-193]().
*   **Git Snapshots**: `ralph.sh` creates git tags (`ooo/{id}/gen_{n}`) after each successful generation to provide a physical lineage of the codebase [scripts/ralph.sh:110-137]().

**Sources:** [scripts/ralph.sh:197-220](), [scripts/ralph.py:180-193](), [src/ouroboros/evolution/directive_mapping.py:67-80]()

---

## Configuration Reference

| Parameter | Default | Purpose |
| :--- | :--- | :--- |
| `max_generations` | 30 | Safety cap to prevent infinite cost. |
| `convergence_threshold` | 0.95 | Mathematical similarity required to stop. |
| `stagnation_window` | 3 | Generations of stability required to trigger stagnation. |
| `eval_gate_enabled` | True | If True, similarity is ignored if evaluation fails. |
| `generation_no_progress_timeout_seconds` | (Config) | Watchdog threshold for material progress detection. |
| `enable_oscillation_detection` | True | Detects period-2 loops in ontology evolution. |

**Sources:** [src/ouroboros/evolution/loop.py:81-93](), [src/ouroboros/evolution/watchdog.py:80-92]()

---

# Page: User Guide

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

# Page: Command Overview

# Command Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/bigbang/__init__.py](src/ouroboros/bigbang/__init__.py)
- [src/ouroboros/cli/commands/__init__.py](src/ouroboros/cli/commands/__init__.py)
- [src/ouroboros/cli/commands/qa.py](src/ouroboros/cli/commands/qa.py)
- [src/ouroboros/cli/main.py](src/ouroboros/cli/main.py)
- [src/ouroboros/core/ontology_aspect.py](src/ouroboros/core/ontology_aspect.py)
- [src/ouroboros/router/command_parser.py](src/ouroboros/router/command_parser.py)
- [src/ouroboros/router/dispatch.py](src/ouroboros/router/dispatch.py)
- [tests/e2e/test_cli_commands.py](tests/e2e/test_cli_commands.py)
- [tests/unit/core/test_ontology_aspect.py](tests/unit/core/test_ontology_aspect.py)
- [tests/unit/router/test_command_parser.py](tests/unit/router/test_command_parser.py)
- [tests/unit/router/test_dispatch_result_shapes.py](tests/unit/router/test_dispatch_result_shapes.py)
- [tests/unit/router/test_extract_first_argument.py](tests/unit/router/test_extract_first_argument.py)
- [tests/unit/router/test_router_resolution_pipeline.py](tests/unit/router/test_router_resolution_pipeline.py)
- [tests/unit/router/test_valid_dispatch_normalization.py](tests/unit/router/test_valid_dispatch_normalization.py)

</details>



This page provides a comprehensive overview of all Ouroboros commands, their purposes, execution modes, and how they interact within the system workflow. Ouroboros commands are designed to support a self-improving loop, moving from requirement crystallization to verified execution.

For detailed usage and options for individual commands, see the child pages:
- [ooo interview](#4.1.1) — Socratic requirement clarification.
- [ooo seed](#4.1.2) — Seed generation and validation.
- [ooo run](#4.1.3) — Workflow execution.
- [ooo evaluate](#4.1.4) — 3-stage verification.
- [ooo evolve](#4.1.5) — Evolutionary iteration.
- [ooo unstuck](#4.1.6) — Lateral thinking recovery.
- [ooo ralph](#4.1.7) — Persistent loop mode.
- [ooo status](#4.1.8) — Session and drift monitoring.

## Command Execution Modes

Ouroboros commands execute through two distinct paths. The system uses a "Path A/B" decision logic where Path A (MCP Mode) is preferred for persistent, structured workflows, and Path B (Plugin Mode) serves as a stateless fallback using agent definitions.

| Mode | Execution Path | Requirements | Key Files |
|------|---------------|--------------|-----------|
| **MCP Mode** (Path A) | `ooo {cmd}` → `ToolSearch` → `ouroboros_{cmd}` MCP tool | Python >= 3.12, MCP server registered | [src/ouroboros/router/dispatch.py:98-116]() |
| **Plugin Mode** (Path B) | `/ouroboros:{cmd}` → `SKILL.md` → Agent role | `.claude-plugin/plugin.json` installed | [skills/interview/SKILL.md:1-45]() |

The `ouroboros.router` module handles the deterministic dispatch of these commands, normalizing user prompts into canonical tool calls and substituting templates like `$CWD` or `$1` [src/ouroboros/router/dispatch.py:1-14]().

**Diagram: Natural Language to Code Dispatch**

```mermaid
graph TB
    Prompt["User Prompt: 'ooo run seed.yaml'"]
    Router["src/ouroboros/router/dispatch.py:<br/>resolve_skill_dispatch"]
    Parser["src/ouroboros/router/command_parser.py:<br/>parse_ooo_command"]
    Registry["src/ouroboros/router/registry.py:<br/>packaged_skill_dispatch_registry"]
    
    subgraph "Code_Entity_Space"
        MCPTarget["src/ouroboros/router/types.py:<br/>MCPDispatchTarget"]
        MCPTool["mcp_tool: 'ouroboros_execute_seed'"]
        MCPArgs["mcp_args: {'seed_path': 'seed.yaml'}"]
    end
    
    Prompt --> Router
    Router --> Parser
    Router --> Registry
    Parser --> MCPTarget
    Registry --> MCPTarget
    MCPTarget --> MCPTool
    MCPTarget --> MCPArgs
```
Sources: [src/ouroboros/router/dispatch.py:1-14](), [src/ouroboros/router/types.py:34-52](), [tests/unit/router/test_valid_dispatch_normalization.py:127-146]()

## Core Command Reference

### 1. Specification & Authoring
| Command | Purpose | Mode |
|---------|---------|------|
| `ooo interview` | Socratic questioning to expose hidden assumptions. | Plugin/MCP |
| `ooo seed` | Crystallize interview results into an immutable YAML specification. | Plugin/MCP |

### 2. Execution & Verification
| Command | Purpose | Mode |
|---------|---------|------|
| `ooo run` | Execute seed specification via the Orchestrator. | MCP |
| `ooo evaluate` | 3-stage verification pipeline (Mechanical → Semantic → Consensus). | MCP |

### 3. Iteration & Evolution
| Command | Purpose | Mode |
|---------|---------|------|
| `ooo evolve` | Autonomous Wonder → Reflect loop until ontology converges. | MCP |
| `ooo ralph` | Persistent "boulder" loop that runs until completion. | Plugin/MCP |
| `ooo unstuck` | Lateral thinking with 5 personas to break stagnation. | Plugin |

### 4. System Management
| Command | Purpose | Mode |
|---------|---------|------|
| `ooo auto` | Unified pipeline: Interview → Seed → Execute. | MCP |
| `ooo status` | Check session status, job progress, and drift measurements. | MCP |
| `ooo setup` | Installation wizard and MCP registration. | Plugin |
| `ooo welcome` | Interactive onboarding experience for new users. | Plugin |

Sources: [src/ouroboros/cli/main.py:80-110](), [skills/ralph/SKILL.md:1-11](), [skills/welcome/SKILL.md:1-15]()

## Natural Language Triggers

The system maps common phrases to specific skills to lower friction. These triggers are defined in the frontmatter of each `SKILL.md` and handled by the `router` [src/ouroboros/router/dispatch.py:32-33]().

| Phrase | Triggered Command |
|--------|-------------------|
| "interview me", "clarify requirements" | `ooo interview` |
| "crystallize", "generate seed" | `ooo seed` |
| "execute seed", "run workflow" | `ooo run` |
| "evaluate this", "3-stage check" | `ooo evaluate` |
| "i'm stuck", "think sideways" | `ooo unstuck` |
| "ralph", "don't stop", "keep going" | `ooo ralph` |

Sources: [skills/interview/SKILL.md:43](), [skills/seed/SKILL.md:29](), [skills/run/SKILL.md:20](), [skills/ralph/SKILL.md:23]()

## Command-to-Code Mapping

This diagram bridges the user-facing CLI commands to the underlying tool handlers and state management classes within the `src/ouroboros` directory.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CLI_Run["'ooo run'"]
        CLI_Status["'ooo status'"]
        CLI_Ralph["'ooo ralph'"]
    end
    
    subgraph "Code_Entity_Space"
        RunHandler["skills/run/SKILL.md:<br/>ouroboros_execute_seed"]
        StatusCmd["src/ouroboros/cli/commands/status.py:<br/>status_command"]
        RalphHandler["skills/ralph/SKILL.md:<br/>ouroboros_ralph"]
        
        JobWait["src/ouroboros/mcp/tools/job_handlers.py:<br/>JobWaitHandler"]
        Convergence["src/ouroboros/evolution/convergence.py:<br/>ConvergenceCriteria"]
    end
    
    CLI_Run --> RunHandler
    CLI_Status --> StatusCmd
    CLI_Ralph --> RalphHandler
    
    RunHandler --> JobWait
    RalphHandler --> Convergence
```
Sources: [src/ouroboros/cli/main.py:95-98](), [skills/run/SKILL.md:61-69](), [skills/ralph/SKILL.md:102-111](), [docs/guides/evolution-loop.md:58-65]()

## Decision Guide: The Ouroboros Workflow

1. **Start** with `ooo interview` to define the goal and resolve ambiguity. The `interview` skill enforces a version check before starting [skills/interview/SKILL.md:49-56]().
2. **Crystallize** with `ooo seed` once the ambiguity score is ≤ 0.2. This involves a QA refinement loop with a `pass_threshold` of 0.90 [skills/seed/SKILL.md:91-95]().
3. **Execute** with `ooo run`. This command can automatically detect git workflows and create feature branches [skills/run/SKILL.md:49-54]().
4. **Monitor** using `ooo status` or the TUI shorthand `ooo monitor` [src/ouroboros/cli/main.py:114-125]().
5. **Verify** with `ooo evaluate` to ensure the output matches the seed specification.
6. **Iterate** with `ooo evolve` or `ooo ralph` if requirements or implementation need further refinement. `ralph` mode uses `ouroboros_job_wait` for long polling progress [skills/ralph/SKILL.md:114-120]().
7. **Recover** with `ooo unstuck` if the loop stagnates.

Sources: [skills/seed/SKILL.md:91-95](), [skills/ralph/SKILL.md:151-155](), [src/ouroboros/cli/main.py:7-15](), [docs/guides/evolution-loop.md:116-123]()

---

# Page: ooo interview

# ooo interview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/events/interview.py](src/ouroboros/events/interview.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_interview_start_persist_failure.py](tests/unit/bigbang/test_interview_start_persist_failure.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/mcp/tools/test_interview_lateral_review_advisory.py](tests/unit/mcp/tools/test_interview_lateral_review_advisory.py)
- [tests/unit/mcp/tools/test_interview_persists_session_on_failure.py](tests/unit/mcp/tools/test_interview_persists_session_on_failure.py)
- [tests/unit/mcp/tools/test_interview_response_diagnostics.py](tests/unit/mcp/tools/test_interview_response_diagnostics.py)

</details>



## Purpose and Scope

The `ooo interview` command implements the **Big Bang** phase of Ouroboros, transforming vague project ideas into clear, executable requirements through a Socratic questioning process. This phase is governed by an interactive `InterviewEngine` that iteratively refines the project's goal, constraints, and success criteria [src/ouroboros/bigbang/interview.py:1-5](). The process is gated by an **ambiguity score**; only when requirements reach a clarity threshold (score ≤ 0.2) can the system proceed to generate an immutable **Seed** [src/ouroboros/bigbang/ambiguity.py:35]().

The interview system is designed to handle both **Greenfield** (new projects) and **Brownfield** (existing codebases) scenarios, using specialized perspectives and automated codebase exploration to minimize human effort [src/ouroboros/bigbang/interview.py:172-176]().

---

## Architecture and Data Flow

The interview system bridges natural language requirements with structured code entities. It utilizes a stateful engine that persists data via an event-driven or file-based architecture.

### Interview System Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent["User Idea / Vague Prompt"]
        SocraticQuest["Socratic Questions"]
        UserResp["User Responses"]
    end
    
    subgraph "Code Entity Space (Big Bang)"
        InitCMD["InitCommand<br/>src/ouroboros/cli/commands/init.py"]
        PMCMD["PMCommand<br/>src/ouroboros/cli/commands/pm.py"]
        Engine["InterviewEngine<br/>src/ouroboros/bigbang/interview.py"]
        State["InterviewState<br/>(Pydantic Model)"]
        Scorer["AmbiguityScorer<br/>src/ouroboros/bigbang/ambiguity.py"]
    end
    
    subgraph "Persistence & Infrastructure"
        LLM["LLMAdapter<br/>src/ouroboros/providers/base.py"]
        SkillMD["Skill Metadata<br/>skills/interview/SKILL.md"]
        MCP["MCP Tool: ouroboros_interview<br/>skills/interview/SKILL.md"]
    end

    UserIntent --> InitCMD
    UserIntent --> PMCMD
    InitCMD --> Engine
    PMCMD --> Engine
    Engine --> State
    
    Engine --> Scorer
    Scorer --> LLM
    Scorer --> State
    
    SocraticQuest -.-> UserIntent
    UserResp -.-> Engine
    
    SkillMD -.-> InitCMD
    MCP -.-> Engine
```
**Sources:** [src/ouroboros/bigbang/interview.py:162-182](), [src/ouroboros/cli/commands/init.py:19-24](), [src/ouroboros/bigbang/ambiguity.py:1-10](), [skills/interview/SKILL.md:1-8](), [skills/interview/SKILL.md:108-115]()

---

## Interview State and Rounds

The `InterviewState` acts as the single source of truth for an ongoing session. It tracks the evolution of requirements through `InterviewRound` objects.

### Data Models

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `InterviewState` | [src/ouroboros/bigbang/interview.py:162-182]() | Tracks `interview_id`, `status`, `rounds`, and `ambiguity_score`. |
| `InterviewRound` | [src/ouroboros/bigbang/interview.py:146-160]() | Stores `round_number`, `question`, and `user_response`. |
| `InterviewStatus` | [src/ouroboros/bigbang/interview.py:138-143]() | Enum: `IN_PROGRESS`, `COMPLETED`, `ABORTED`. |

**Key Properties:**
- **Round Numbering**: 1-based index starting from 1 [src/ouroboros/bigbang/interview.py:156]().
- **Brownfield Detection**: The `is_brownfield` flag triggers specialized exploration logic and directory tracking [src/ouroboros/bigbang/interview.py:172-175]().
- **Prompt Safety**: Large initial contexts are truncated to `MAX_PROMPT_SAFE_INITIAL_CONTEXT_CHARS` (3500) to prevent CLI failures [src/ouroboros/bigbang/interview.py:40-46](). The engine also monitors empirical CLI response limits (~16k chars) and budgets for framing overhead [src/ouroboros/bigbang/interview.py:58-69]().

---

## Ambiguity Scoring Strategy

The system uses an `AmbiguityScorer` to evaluate the quality of the gathered requirements. The interview cannot be finalized for seed generation until the `overall_score` is ≤ `0.2` [src/ouroboros/bigbang/ambiguity.py:35]().

### Scoring Components

The score is a weighted average of three (greenfield) or four (brownfield) dimensions:

| Component | Greenfield Weight | Brownfield Weight | Floor Threshold |
| :--- | :--- | :--- | :--- |
| **Goal Clarity** | 40% | 35% | 0.75 |
| **Constraint Clarity** | 30% | 25% | 0.65 |
| **Success Criteria** | 30% | 25% | 0.70 |
| **Context Clarity** | N/A | 15% | 0.60 |

**Sources:** [src/ouroboros/bigbang/ambiguity.py:40-54]()

### Ambiguity Milestones
The system categorizes progress into semantic milestones used for both display and LLM context adaptation [src/ouroboros/bigbang/ambiguity.py:68-77]():
1. **INITIAL** (Score up to 1.0): Major gaps in requirements [src/ouroboros/bigbang/ambiguity.py:87-91]().
2. **PROGRESS** (Score ≤ 0.4): Most requirements captured [src/ouroboros/bigbang/ambiguity.py:92-96]().
3. **REFINED** (Score ≤ 0.3): Success criteria partially defined [src/ouroboros/bigbang/ambiguity.py:97-101]().
4. **READY** (Score ≤ 0.2): Ready for Seed generation [src/ouroboros/bigbang/ambiguity.py:102-106]().

**Sources:** [src/ouroboros/bigbang/ambiguity.py:68-107]()

---

## Execution Logic: The Interview Loop

The interview is conducted through the `init` command or via the `interview` skill. In MCP mode, the main session acts as a router, while the MCP tool generates questions and manages state [skills/interview/SKILL.md:110-121]().

### Sequence Diagram: Round Execution

```mermaid
sequenceDiagram
    participant U as User
    participant C as InitCommand / MCP Skill
    participant E as InterviewEngine
    participant S as AmbiguityScorer
    participant L as LLMAdapter

    U->>C: ooo interview "Build a tool"
    C->>E: start_interview(initial_context)
    E->>L: generate_question(state)
    L-->>C: Socratic Question
    C-->>U: Display Question
    
    U->>C: "It should be a CLI"
    C->>E: record_response(state, response)
    
    alt Rounds >= 3 (MIN_ROUNDS_BEFORE_EARLY_EXIT)
        C->>S: score_interview(state)
        S-->>C: AmbiguityScore
        C->>E: update_state(score)
    end

    alt score <= 0.2
        C-->>U: "Ready for Seed. Generate? (y/n)"
    else
        C->>L: generate_question(state)
        L-->>C: Next Socratic Question
        C-->>U: Display Question
    end
```
**Sources:** [src/ouroboros/cli/commands/init.py:187-208](), [src/ouroboros/bigbang/interview.py:33-35](), [src/ouroboros/bigbang/ambiguity.py:35-37](), [skills/interview/SKILL.md:123-150]()

---

## Questioning Strategies and Personas

The `InterviewEngine` uses specific `InterviewPerspective` strategies to keep the interview broad and practical. These are lazy-loaded from agent persona data [src/ouroboros/bigbang/interview.py:90-117]().

### Perspective Mapping

| Perspective | Role |
| :--- | :--- |
| `RESEARCHER` | Focuses on technical feasibility and deep-dive details. |
| `SIMPLIFIER` | Attempts to reduce scope and find the MVP. |
| `ARCHITECT` | Focuses on structural decisions and system boundaries. |
| `BREADTH_KEEPER` | Ensures multiple tracks of a request are not collapsed. |
| `SEED_CLOSER` | Activates when ambiguity is near threshold (≤ 0.25) to wrap up. |

**Sources:** [src/ouroboros/bigbang/interview.py:90-97](), [src/ouroboros/bigbang/ambiguity.py:36]()

---

## Brownfield Detection and Exploration

For projects targeting existing codebases, the system initiates an automated exploration phase.

### Codebase Exploration Mapping

```mermaid
graph LR
    subgraph "Exploration Logic"
        State["InterviewState<br/>(is_brownfield=True)"]
        Paths["codebase_paths"]
        Explorer["CodebaseExplorer<br/>(src/ouroboros/bigbang/interview.py)"]
    end

    subgraph "Context Tools"
        Grep["Grep Tool"]
        Read["Read Tool"]
        Glob["Glob Tool"]
    end

    State --> Paths
    Paths --> Explorer
    Explorer --> Grep
    Explorer --> Read
    Explorer --> Glob
    Explorer --> ContextSummary["codebase_context<br/>(Summary in State)"]
```
**Sources:** [src/ouroboros/bigbang/interview.py:172-176](), [src/ouroboros/cli/commands/init.py:172-182](), [skills/interview/SKILL.md:18-21]()

---

## Seed Generation and Readiness

An interview is considered complete when the user explicitly stops or the ambiguity score triggers auto-completion.

### Transition to Seed
Once the ambiguity gate is passed (score ≤ 0.2), the `SeedGenerator` extracts structured requirements from the `InterviewState` [src/ouroboros/bigbang/seed_generator.py:170-176]().

- **Extraction**: Uses LLM to transform free-text rounds into Goals, Constraints, and Acceptance Criteria [src/ouroboros/bigbang/seed_generator.py:9-12]().
- **Validation**: Ensures initial context summaries are present if the context was too long [src/ouroboros/bigbang/seed_generator.py:161-168]().
- **Immutability**: Produces a `Seed` object with a unique `seed_id` and provenance metadata including the final ambiguity score [src/ouroboros/bigbang/seed_generator.py:179-187]().

**Sources:** [src/ouroboros/bigbang/seed_generator.py:1-12](), [src/ouroboros/bigbang/seed_generator.py:133-160]()

---

# Page: ooo seed

# ooo seed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)

</details>



This document describes the `ooo seed` command, which crystallizes interview results into validated Seed specifications. A Seed is a structured YAML document that serves as the executable specification for workflow execution.

For the interview process that precedes seed generation, see [ooo interview](4.1.1). For executing a generated seed, see [ooo run](4.1.3). For the broader evolutionary context, see [The Evolutionary Loop](3.2).

---

## What is a Seed?

A Seed is a machine-readable specification that transforms conversational requirements into executable workflow definitions. It bridges the gap between human intent (captured during interview) and automated execution (via the orchestrator). In the Ouroboros architecture, the `Seed` class is an immutable Pydantic model (`frozen=True`) that acts as the "constitution" for a workflow [[src/ouroboros/core/seed.py:155-173]]().

The Seed format contains:

| Component | Purpose | Required |
|-----------|---------|----------|
| `goal` | Primary objective statement | Yes |
| `constraints` | Hard limitations (tech stack, dependencies, exclusions) | Yes |
| `acceptance_criteria` | Measurable success criteria for validation | Yes |
| `ontology_schema` | Domain model structure (name, fields, types) | Yes |
| `evaluation_principles` | Quality principles with weights | No |
| `exit_conditions` | Workflow termination criteria | No |
| `metadata` | Version, timestamp, ambiguity score, interview ID | Yes |

**Sources:** [[src/ouroboros/core/seed.py:155-173]](), [[src/ouroboros/bigbang/seed_generator.py:1-12]]()

---

## Execution Modes

Seed generation is handled by the `SeedGenerator` class [[src/ouroboros/bigbang/seed_generator.py:51-74]](). It transforms an `InterviewState` into a `Seed` by extracting requirements via an `LLMAdapter` [[src/ouroboros/bigbang/seed_generator.py:90-98]]().

### MCP Mode (Preferred)

In MCP mode, the `GenerateSeedHandler` manages the transition from interview to seed [[src/ouroboros/mcp/tools/authoring_handlers.py:4-5]](). This handler acts as the bridge between the MCP tool interface and the underlying `SeedGenerator`.

**Diagram: Seed Generation Request Flow**

```mermaid
graph TD
    "mcp_client" -- "call_tool(ouroboros_generate_seed)" --> "GenerateSeedHandler[handle]"
    "GenerateSeedHandler[handle]" -- "load_state" --> "EventStore"
    "GenerateSeedHandler[handle]" -- "generate(state, score)" --> "SeedGenerator[generate]"
    
    subgraph "SeedGenerator Logic"
        "SeedGenerator[generate]" -- "check" --> "AmbiguityScore[is_ready_for_seed]"
        "AmbiguityScore[is_ready_for_seed]" -- "score <= 0.2" --> "Extractor[_extract_requirements]"
        "Extractor[_extract_requirements]" -- "LLM Prompt" --> "LLMAdapter[complete]"
        "LLMAdapter[complete]" -- "YAML Content" --> "SeedBuilder[_build_seed]"
    end
    
    "SeedBuilder[_build_seed]" -- "Seed Object" --> "GenerateSeedHandler[handle]"
    "GenerateSeedHandler[handle]" -- "MCPToolResult" --> "mcp_client"
```

**Sources:** [[src/ouroboros/mcp/tools/authoring_handlers.py:38-58]](), [[src/ouroboros/bigbang/seed_generator.py:90-122]](), [[src/ouroboros/bigbang/ambiguity.py:202-206]]()

### Plugin Mode

When running in "plugin" mode (e.g., via OpenCode), the handler does not execute the generation locally. Instead, it returns a `_subagent` dispatch payload [[src/ouroboros/mcp/tools/authoring_handlers.py:44-50]](). This allows the client (like Claude) to perform the heavy lifting of requirement extraction using its own context window. The `GenerateSeedHandler` in plugin mode specifically preserves `client_gates` acknowledgements in the subagent context [[src/ouroboros/mcp/tools/authoring_handlers.py:164-178]]().

**Sources:** [[src/ouroboros/mcp/tools/subagent.py:44-50]](), [[src/ouroboros/mcp/tools/authoring_handlers.py:164-178]]()

---

## The Ambiguity Gate

Seed generation is strictly gated by an **ambiguity score**. The system enforces a threshold of `AMBIGUITY_THRESHOLD = 0.2` [[src/ouroboros/bigbang/ambiguity.py:35]](). If the score is above this value, the `SeedGenerator` will return a `ValidationError` unless the `force=True` flag is used [[src/ouroboros/bigbang/seed_generator.py:134-159]]().

**Diagram: Ambiguity Scoring and Gating**

```mermaid
graph LR
    "InterviewState" --> "AmbiguityScorer[score]"
    
    subgraph "Scoring Components"
        "AmbiguityScorer[score]" --> "GoalClarity[0.40]"
        "AmbiguityScorer[score]" --> "ConstraintClarity[0.30]"
        "AmbiguityScorer[score]" --> "SuccessCriteria[0.30]"
    end
    
    "GoalClarity[0.40]" & "ConstraintClarity[0.30]" & "SuccessCriteria[0.30]" --> "AmbiguityScore[overall_score]"
    
    "AmbiguityScore[overall_score]" --> "Gate{Score <= 0.2?}"
    "Gate{Score <= 0.2?}" -- "No" --> "Error[ValidationError]"
    "Gate{Score <= 0.2?}" -- "Yes" --> "Success[Proceed to Extraction]"
```

### Scoring Dimensions

The `AmbiguityScorer` uses an LLM to evaluate the interview transcript across several dimensions [[src/ouroboros/bigbang/ambiguity.py:6-10]]().

| Dimension | Greenfield Weight | Brownfield Weight | Floor Threshold |
|-----------|-------------------|-------------------|-----------------|
| Goal Clarity | 40% [[src/ouroboros/bigbang/ambiguity.py:46]]() | 35% [[src/ouroboros/bigbang/ambiguity.py:51]]() | 0.75 [[src/ouroboros/bigbang/ambiguity.py:40]]() |
| Constraint Clarity | 30% [[src/ouroboros/bigbang/ambiguity.py:47]]() | 25% [[src/ouroboros/bigbang/ambiguity.py:52]]() | 0.65 [[src/ouroboros/bigbang/ambiguity.py:41]]() |
| Success Criteria | 30% [[src/ouroboros/bigbang/ambiguity.py:48]]() | 25% [[src/ouroboros/bigbang/ambiguity.py:53]]() | 0.70 [[src/ouroboros/bigbang/ambiguity.py:42]]() |
| Context Clarity | N/A | 15% [[src/ouroboros/bigbang/ambiguity.py:54]]() | 0.60 [[src/ouroboros/bigbang/ambiguity.py:43]]() |

**Sources:** [[src/ouroboros/bigbang/ambiguity.py:35-54]](), [[src/ouroboros/bigbang/seed_generator.py:133-159]]()

---

## Seed Component Specification

### Requirement Extraction
The `SeedGenerator._extract_requirements` method uses a specific prompt to pull structured data from the interview [[src/ouroboros/bigbang/seed_generator.py:171-176]](). It looks for:
- **GOAL**: The high-level objective.
- **CONSTRAINTS**: Technical and process boundaries.
- **ACCEPTANCE_CRITERIA**: Testable requirements.
- **ONTOLOGY**: The data structures (entities and fields) the workflow will manipulate.

### Ontology Schema
The `OntologySchema` defines the "shape" of the solution [[src/ouroboros/core/seed.py:74-89]](). It includes `OntologyField` definitions specifying names, types (string, number, boolean, array, object), and descriptions [[src/ouroboros/core/seed.py:56-72]]().

### Client Gates
In the MCP implementation, seed generation may also require explicit "Client Gates" to be acknowledged by the user, such as `seed_ready_acceptance_guard` and `restate_goal_approved` [[src/ouroboros/mcp/tools/authoring_handlers.py:83-89]](). These are passed as `client_gates` in the tool arguments [[src/ouroboros/mcp/tools/authoring_handlers.py:102-110]](). If `OUROBOROS_REQUIRE_CLIENT_GATES=1` is set, missing gates will hard-block generation [[src/ouroboros/mcp/tools/authoring_handlers.py:120-139]]().

**Sources:** [[src/ouroboros/bigbang/seed_generator.py:171-196]](), [[src/ouroboros/core/seed.py:56-89]](), [[src/ouroboros/mcp/tools/authoring_handlers.py:83-139]]()

---

## Evolutionary Generation (Gen 2+)

When generating a Seed as part of an evolutionary loop (Gen 2 and beyond), the process differs:
1. The `reflect_output` from a previous evaluation is provided [[src/ouroboros/bigbang/seed_generator.py:95]]().
2. The `SeedGenerator` calls `generate_from_reflect` [[src/ouroboros/bigbang/seed_generator.py:123-125]]().
3. **Ambiguity gating is bypassed**, as the requirements are being refined based on execution feedback rather than initial discovery [[src/ouroboros/bigbang/seed_generator.py:101-104]]().

**Sources:** [[src/ouroboros/bigbang/seed_generator.py:90-125]]()

---

# Page: ooo run

# ooo run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/opencode-subagent-bridge.md](docs/guides/opencode-subagent-bridge.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/cli/commands/run.py](src/ouroboros/cli/commands/run.py)
- [src/ouroboros/core/project_paths.py](src/ouroboros/core/project_paths.py)
- [src/ouroboros/mcp/tools/evolution_handlers.py](src/ouroboros/mcp/tools/evolution_handlers.py)
- [src/ouroboros/mcp/tools/execution_handlers.py](src/ouroboros/mcp/tools/execution_handlers.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [tests/unit/cli/test_run_qa.py](tests/unit/cli/test_run_qa.py)
- [tests/unit/core/test_project_paths.py](tests/unit/core/test_project_paths.py)
- [tests/unit/core/test_seed_project_path_callers.py](tests/unit/core/test_seed_project_path_callers.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)

</details>



The `ooo run` command executes a Seed specification through the Ouroboros workflow engine. This page covers the execution architecture, parallel AC decomposition, job management, progress tracking, and QA verification.

For generating seeds from interviews, see [4.1.2 ooo seed](). For evaluating completed executions, see [4.1.4 ooo evaluate](). For persistent execution loops, see [4.1.7 ooo ralph]().

---

## Purpose and Scope

The `ooo run` command converts a Seed YAML specification into an executable workflow using the Claude Agent SDK. It provides:

- **Parallel Execution**: Executes acceptance criteria (ACs) in parallel based on dependency analysis [src/ouroboros/orchestrator/parallel_executor.py:1-9]().
- **Sub-AC Decomposition**: Claude-driven decomposition of complex ACs into atomic Sub-ACs for faster, isolated execution [src/ouroboros/orchestrator/parallel_executor.py:8-9]().
- **Synchronous execution** via `ouroboros_execute_seed` (blocks until completion) [src/ouroboros/mcp/tools/execution_handlers.py:4-4]().
- **Asynchronous execution** via `ouroboros_start_execute_seed` (returns immediately with job tracking) [src/ouroboros/mcp/tools/execution_handlers.py:5-6]().
- **Progress monitoring** via event-driven updates and TUI/HUD snapshots [src/ouroboros/orchestrator/runner.py:62-72]().
- **Automatic QA verification** using typed evidence and verifier contracts [src/ouroboros/orchestrator/parallel_executor.py:112-117]().

**Sources:** [src/ouroboros/mcp/tools/execution_handlers.py:1-6](), [src/ouroboros/orchestrator/parallel_executor.py:1-26](), [src/ouroboros/cli/commands/run.py:1-5]().

---

## Architecture Overview

The execution system is built on an event-sourced orchestration layer that manages the lifecycle of an `AgentRuntime`.

**Execution Component Mapping**

```mermaid
graph TB
    subgraph "MCP_Layer"
        ["ExecuteSeedHandler"]
        ["StartExecuteSeedHandler"]
        ["JobManager"]
    end
    
    subgraph "Orchestration_Layer"
        ["OrchestratorRunner"]
        ["ParallelACExecutor"]
        ["SessionRepository"]
    end
    
    subgraph "Agent_Runtime"
        ["AgentRuntime"]
        ["RuntimeHandle"]
    end
    
    subgraph "Persistence"
        ["EventStore"]
        ["CheckpointStore"]
    end
    
    ["ExecuteSeedHandler"] --> ["OrchestratorRunner"]
    ["StartExecuteSeedHandler"] --> ["JobManager"]
    ["JobManager"] --> ["OrchestratorRunner"]
    
    ["OrchestratorRunner"] --> ["ParallelACExecutor"]
    ["OrchestratorRunner"] --> ["AgentRuntime"]
    ["OrchestratorRunner"] --> ["SessionRepository"]
    
    ["ParallelACExecutor"] --> ["AgentRuntime"]
    ["OrchestratorRunner"] --> ["CheckpointStore"]
    ["SessionRepository"] --> ["EventStore"]
    ["AgentRuntime"] --> ["RuntimeHandle"]
```
**Sources:** [src/ouroboros/orchestrator/runner.py:47-52](), [src/ouroboros/orchestrator/parallel_executor.py:13-26](), [src/ouroboros/mcp/tools/execution_handlers.py:4-6](), [src/ouroboros/orchestrator/session.py:101-101]().

---

## Parallel Execution and Decomposition

Ouroboros uses a `ParallelACExecutor` to accelerate execution by running independent Acceptance Criteria (ACs) simultaneously.

### Dependency Analysis
The executor builds a dependency graph of ACs. ACs are grouped into levels where all ACs in a level can run in parallel because their dependencies are satisfied [src/ouroboros/orchestrator/parallel_executor.py:3-4]().

### Sub-AC Decomposition
If an AC is deemed complex, the `ParallelACExecutor` uses Claude to decompose it into `Sub-ACs` [src/ouroboros/orchestrator/parallel_executor.py:8-9]().
- **Depth Safety**: Decomposition is limited by `MAX_DECOMPOSITION_DEPTH` (default: 2) to prevent infinite recursion [src/ouroboros/orchestrator/parallel_executor.py:133-134]().
- **Isolation**: Each Sub-AC is executed in its own separate Claude session to ensure context isolation [src/ouroboros/orchestrator/parallel_executor.py:9]().

### Outcome Classification
Individual AC results are classified into `ACExecutionOutcome`:
- `SUCCEEDED`: AC met requirements [src/ouroboros/orchestrator/parallel_executor.py:96]().
- `FAILED`: Execution failed or verifier rejected [src/ouroboros/orchestrator/parallel_executor.py:96]().

**Sources:** [src/ouroboros/orchestrator/parallel_executor.py:1-10](), [src/ouroboros/orchestrator/parallel_executor.py:131-137](), [src/ouroboros/orchestrator/parallel_executor_models.py:96-101]().

---

## Execution Flow

**End-to-End Execution Sequence**

```mermaid
sequenceDiagram
    participant User as "User / Claude"
    participant MCP as "MCP Server"
    participant JobMgr as "JobManager"
    participant Runner as "OrchestratorRunner"
    participant PExec as "ParallelACExecutor"
    participant Store as "EventStore"
    
    User->>MCP: "ouroboros_start_execute_seed(seed_content)"
    MCP->>JobMgr: "start_job()"
    JobMgr-->>User: "{job_id, session_id}"
    
    Note over JobMgr, Runner: "Async Task Spawned"
    JobMgr->>Runner: "execute_seed()"
    Runner->>Store: "append(session_started)"
    
    Runner->>PExec: "execute_parallel(seed)"
    loop "For Each Dependency Level"
        PExec->>PExec: "decompose_complex_acs()"
        PExec->>Store: "append(level_started)"
        PExec->>Runner: "run_ac_worker()"
        Runner-->>PExec: "ACExecutionResult"
        PExec->>Store: "append(level_completed)"
    end
    
    Runner->>Store: "append(session_completed)"
    Runner-->>JobMgr: "OrchestratorResult"
```
**Sources:** [src/ouroboros/orchestrator/runner.py:13-18](), [src/ouroboros/orchestrator/parallel_executor.py:13-20](), [src/ouroboros/mcp/tools/execution_handlers.py:5-6]().

---

## Progress Monitoring and TUI

### Event Emission
The `OrchestratorRunner` and `ParallelACExecutor` emit events for real-time tracking:
- `workflow_progress`: Overall percentage and current AC status [src/ouroboros/orchestrator/events.py:71]().
- `heartbeat`: Periodic signals to detect stalled workers [src/ouroboros/orchestrator/parallel_executor.py:70]().
- `ac_stall_detected`: Emitted when an AC worker stops responding [src/ouroboros/orchestrator/parallel_executor.py:69]().

### Session Status Reconstruction
The `SessionRepository` reconstructs the current state of any session by replaying events from the `EventStore` [src/ouroboros/orchestrator/session.py:101-102](). This enables the TUI to show:
- **Messages Processed**: Total turns taken by the agent [src/ouroboros/orchestrator/runner.py:160]().
- **Active Status**: Whether the session is `COMPLETED`, `PAUSED`, or `FAILED` [src/ouroboros/orchestrator/session.py:101-101]().

**Sources:** [src/ouroboros/orchestrator/runner.py:62-72](), [src/ouroboros/orchestrator/parallel_executor.py:68-71](), [src/ouroboros/mcp/tools/execution_handlers.py:189-193]().

---

## QA Verification and Evidence

Execution is not considered complete until requirements are verified via `typed_evidence` [src/ouroboros/orchestrator/parallel_executor.py:97]().

- **Evidence Extraction**: The system parses `EvidenceRecord` from agent output, including `files_touched`, `commands_run`, and `tests_passed` [src/ouroboros/orchestrator/parallel_executor.py:77-79]().
- **Verifier Pass**: A separate `Verifier` component issues a `VerifierVerdict` based on the parsed evidence [src/ouroboros/orchestrator/parallel_executor.py:112-115]().
- **Quality Bar**: Derived from the seed's acceptance criteria to guide the agent [src/ouroboros/cli/commands/run.py:74-77]().

**Sources:** [src/ouroboros/orchestrator/parallel_executor_models.py:72-79](), [src/ouroboros/orchestrator/parallel_executor.py:112-117](), [src/ouroboros/cli/commands/run.py:74-77]().

---

## Configuration and Defaults

| Setting | Source | Default | Description |
|---------|--------|---------|-------------|
| `max_decomposition_depth` | `OUROBOROS_MAX_DECOMPOSITION_DEPTH` | `2` | Max levels of AC sub-division [src/ouroboros/orchestrator/parallel_executor.py:133](). |
| `max_parallel_workers` | `OUROBOROS_MAX_PARALLEL_WORKERS` | `get_max_parallel_workers()` | Max concurrent AC jobs [src/ouroboros/mcp/tools/execution_handlers.py:20](). |
| `execution_mode` | `seed.orchestrator.execution_mode` | `fat_harness` | Primary execution strategy [src/ouroboros/mcp/tools/execution_handlers.py:110](). |

**Sources:** [src/ouroboros/orchestrator/parallel_executor.py:131-137](), [src/ouroboros/mcp/tools/execution_handlers.py:20-20](), [src/ouroboros/mcp/tools/execution_handlers.py:101-117]().

---

# Page: ooo evaluate

# ooo evaluate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/bigbang/explore.py](src/ouroboros/bigbang/explore.py)
- [src/ouroboros/cli/commands/uninstall.py](src/ouroboros/cli/commands/uninstall.py)
- [src/ouroboros/cli/opencode_config.py](src/ouroboros/cli/opencode_config.py)
- [src/ouroboros/core/ontology_questions.py](src/ouroboros/core/ontology_questions.py)
- [src/ouroboros/evaluation/consensus.py](src/ouroboros/evaluation/consensus.py)
- [src/ouroboros/evaluation/models.py](src/ouroboros/evaluation/models.py)
- [src/ouroboros/evaluation/pipeline.py](src/ouroboros/evaluation/pipeline.py)
- [src/ouroboros/evaluation/semantic.py](src/ouroboros/evaluation/semantic.py)
- [src/ouroboros/evaluation/trigger.py](src/ouroboros/evaluation/trigger.py)
- [src/ouroboros/events/evaluation.py](src/ouroboros/events/evaluation.py)
- [src/ouroboros/mcp/tools/evaluation_handlers.py](src/ouroboros/mcp/tools/evaluation_handlers.py)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.ts)
- [src/ouroboros/strategies/devil_advocate.py](src/ouroboros/strategies/devil_advocate.py)
- [tests/unit/cli/test_uninstall.py](tests/unit/cli/test_uninstall.py)
- [tests/unit/core/test_ontology_questions.py](tests/unit/core/test_ontology_questions.py)
- [tests/unit/evaluation/test_artifact_collector_file_prefix.py](tests/unit/evaluation/test_artifact_collector_file_prefix.py)
- [tests/unit/evaluation/test_consensus.py](tests/unit/evaluation/test_consensus.py)
- [tests/unit/evaluation/test_pipeline_trigger_consensus.py](tests/unit/evaluation/test_pipeline_trigger_consensus.py)
- [tests/unit/evaluation/test_review_fixes.py](tests/unit/evaluation/test_review_fixes.py)
- [tests/unit/evaluation/test_semantic.py](tests/unit/evaluation/test_semantic.py)
- [tests/unit/evaluation/test_trigger.py](tests/unit/evaluation/test_trigger.py)
- [tests/unit/evaluation/test_trigger_consensus.py](tests/unit/evaluation/test_trigger_consensus.py)
- [tests/unit/mcp/tools/test_checklist_verify.py](tests/unit/mcp/tools/test_checklist_verify.py)
- [tests/unit/mcp/tools/test_evaluate_multi_ac.py](tests/unit/mcp/tools/test_evaluate_multi_ac.py)
- [tests/unit/mcp/tools/test_lateral_think_handler.py](tests/unit/mcp/tools/test_lateral_think_handler.py)

</details>



## Purpose and Scope

The `ooo evaluate` command executes a 3-stage verification pipeline to determine if an execution session's output satisfies its specification. This process bridges the gap between raw code output and validated requirements through mechanical checks, LLM-powered semantic analysis, and multi-model consensus. It is the primary gate for the Ouroboros evolutionary loop and provides the critical feedback loop for `ooo evolve` [skills/evolve/SKILL.md:1-10]() and `ooo ralph` [skills/ralph/SKILL.md:11-12]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:1-7](), [src/ouroboros/evaluation/pipeline.py:1-9]()

---

## Usage

### CLI Interface
```bash
# Evaluate a specific session (latest artifact)
ooo evaluate <session_id>

# Evaluate a specific file artifact
ooo evaluate <session_id> path/to/file.py

# Evaluate a checklist of multiple ACs
ooo evaluate <session_id> --ac "AC-1, AC-2"
```

### MCP Tool Interface
The `ouroboros_evaluate` tool, handled by `EvaluateHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:233-240](), is the primary entry point for agentic evaluation. It supports both single-AC verification and multi-AC checklist modes.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `session_id` | string | Yes | The execution session ID to evaluate |
| `artifact` | string | Yes | The code or output text to evaluate |
| `seed_content` | string | No | YAML content of the seed (bypasses DB lookup) |
| `acceptance_criteria`| array | No | List of ACs for per-item checklist evaluation |
| `trigger_consensus` | boolean| No | Force Stage 3 multi-model deliberation |

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:245-280](), [tests/unit/mcp/tools/test_evaluate_multi_ac.py:78-88]()

---

## 3-Stage Evaluation Pipeline

The pipeline implements a progressive "fail-fast" strategy managed by the `EvaluationPipeline` [src/ouroboros/evaluation/pipeline.py:60-69](). Each stage must pass for the next to trigger, unless overridden by consensus triggers.

### Pipeline Data Flow

```mermaid
graph TD
    subgraph "InputSpace"
        S["Seed (YAML)"]
        A["Artifact (Files/Text)"]
        Ctx["EvaluationContext"]
    end

    subgraph "Stage1:Mechanical"
        MV["MechanicalVerifier"]
        LC["CheckType.LINT"]
        TC["CheckType.TEST"]
        BC["CheckType.BUILD"]
    end

    subgraph "Stage2:Semantic"
        SE["SemanticEvaluator"]
        LLM["Standard Tier LLM"]
        AC["AC Compliance"]
        DM["Drift Measurement"]
    end

    subgraph "Stage3:Consensus"
        CE["ConsensusEvaluator"]
        Judge["VoterRole.JUDGE"]
        Devil["VoterRole.DEVIL"]
        Adv["VoterRole.ADVOCATE"]
    end

    S & A --> Ctx
    Ctx --> MV
    MV -->|All Pass| SE
    SE -->|Uncertainty > Threshold| CE
    CE --> Result["EvaluationResult"]

    style Result stroke-width:4px
```
**Sources:** [src/ouroboros/evaluation/models.py:1-17](), [src/ouroboros/evaluation/pipeline.py:125-185]()

---

## Stage 1: Mechanical Verification

Deterministic verification using local environment tools via the `MechanicalVerifier` [src/ouroboros/evaluation/mechanical.py:18-20](). This stage validates that the code is syntactically correct and functional before attempting expensive semantic reasoning.

*   **LINT**: Checks style and syntax (e.g., `ruff`) [src/ouroboros/evaluation/models.py:51]().
*   **BUILD**: Verifies the artifact compiles or assembles [src/ouroboros/evaluation/models.py:52]().
*   **TEST**: Executes unit and integration tests [src/ouroboros/evaluation/models.py:53]().
*   **COVERAGE**: Measures test coverage against requirements [src/ouroboros/evaluation/models.py:55]().

**Sources:** [src/ouroboros/evaluation/models.py:40-55](), [src/ouroboros/evaluation/pipeline.py:129-164]()

---

## Stage 2: Semantic Evaluation

Uses a `Standard` tier LLM (defined via `get_semantic_model()` [src/ouroboros/evaluation/semantic.py:28]()) to verify if the artifact solves the "intent" of the requirement. The `SemanticEvaluator` [src/ouroboros/evaluation/semantic.py:214-220]() orchestrates this stage.

### Anti-Gaming & Transparency
To prevent "reward hacking" (where an AI produces code that *looks* like it passes but is hardcoded or placeholder), the `SemanticEvaluator` prompt [src/ouroboros/evaluation/semantic.py:152-165]() requires:
1.  **Anti-Gaming Verification**: Checking for hardcoded outputs or test-only branches [src/ouroboros/evaluation/semantic.py:153-158]().
2.  **Socratic Questions**: Populating `questions_used` with verification questions asked during audit [src/ouroboros/evaluation/models.py:116-119]().
3.  **Evidence**: Citing concrete file snippets or observed behavior in the `evidence` field [src/ouroboros/evaluation/models.py:120-122]().

**Sources:** [src/ouroboros/evaluation/semantic.py:31-63](), [src/ouroboros/evaluation/models.py:99-133]()

---

## Stage 3: Multi-Model Consensus

Triggered when Stage 2 uncertainty is high or when `trigger_consensus` is requested [src/ouroboros/evaluation/pipeline.py:187-200](). It supports two modes: `ConsensusEvaluator` (simple voting) and `DeliberativeConsensus` (role-based courtroom model) [src/ouroboros/evaluation/consensus.py:1-18]().

### Deliberation Roles
| Role | Code Entity | Responsibility |
|------|-------------|----------------|
| **ADVOCATE** | `VoterRole.ADVOCATE` | Argues in favor, focuses on strengths and AC compliance [src/ouroboros/evaluation/consensus.py:60-64](). |
| **DEVIL** | `VoterRole.DEVIL` | Critical perspective using ontological gap questions [src/ouroboros/evaluation/consensus.py:67-71](). |
| **JUDGE** | `VoterRole.JUDGE` | Neutral objective evaluator issuing the `FinalVerdict` [src/ouroboros/evaluation/consensus.py:74-79](). |

### Ontological Analysis in Consensus
The `DEVIL` advocate role leverages the `Shared Ontological Question Framework` [src/ouroboros/core/ontology_questions.py:1-21](). It applies questions like `ROOT_CAUSE` ("Is this a symptom?") and `ESSENCE` ("What IS this, really?") to probe the fundamental nature of the solution [src/ouroboros/core/ontology_questions.py:70-81]().

**Sources:** [src/ouroboros/evaluation/models.py:26-38](), [src/ouroboros/evaluation/consensus.py:58-80](), [src/ouroboros/core/ontology_questions.py:201-216]()

---

## Drift Measurement

Drift represents the semantic distance between the current implementation and the original `Seed` specification. The `MeasureDriftHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:70-76]() calculates this using `DriftMeasurement` [src/ouroboros/mcp/tools/evaluation_handlers.py:195]():

*   **Goal Drift (50%)**: Deviation from primary objective.
*   **Constraint Drift (30%)**: Violations of hard constraints.
*   **Ontology Drift (20%)**: Mismatch in defined concepts and fields.

If drift exceeds `DRIFT_THRESHOLD` [src/ouroboros/mcp/tools/evaluation_handlers.py:41](), the system identifies it as a failure requiring lateral thinking or refinement.

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:83-90](), [src/ouroboros/mcp/tools/evaluation_handlers.py:193-210]()

---

## Implementation Details

### Mapping Code Entities to Pipeline Stages

```mermaid
graph LR
    subgraph "Stage_Logic"
        H1["EvaluateHandler"]
        P1["EvaluationPipeline"]
    end

    subgraph "Stage_Execution"
        MV["MechanicalVerifier"]
        SE["SemanticEvaluator"]
        CE["ConsensusEvaluator"]
    end

    subgraph "Data_Models"
        MR["MechanicalResult"]
        SR["SemanticResult"]
        CR["ConsensusResult"]
    end

    H1 --> P1
    P1 --> MV
    P1 --> SE
    P1 --> CE

    MV -.-> MR
    SE -.-> SR
    CE -.-> CR
```
**Sources:** [src/ouroboros/evaluation/pipeline.py:86-89](), [src/ouroboros/evaluation/models.py:1-17]()

### Checklist Evaluation (Multi-AC)
If `acceptance_criteria` is provided as an array to `EvaluateHandler`, the system enters a per-AC checklist path. It runs Stage 1 (Mechanical) once as it is AC-agnostic, then executes parallel Stage 2 (Semantic) evaluations for each criterion [src/ouroboros/evaluation/pipeline.py:109-121](). This is managed by `_handle_multi_ac` in the handler [src/ouroboros/mcp/tools/evaluation_handlers.py:255-265]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:255-265](), [tests/unit/mcp/tools/test_evaluate_multi_ac.py:104-132]()

### Lateral Thinking (The "Unstuck" Loop)
When evaluation fails or progress stagnates, the `LateralThinkHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:440-445]() can be invoked to generate alternative approaches using personas like `hacker`, `contrarian`, or `researcher`. In OpenCode plugin mode, this tool uses `should_dispatch_via_plugin` [src/ouroboros/mcp/tools/evaluation_handlers.py:30]() to emit a `_subagents` envelope for parallel execution [tests/unit/mcp/tools/test_lateral_think_handler.py:23-48](). The `ouroboros-bridge.ts` plugin parses these envelopes to spawn sub-processes [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-202]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:447-465](), [tests/unit/mcp/tools/test_lateral_think_handler.py:127-145](), [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-202]()

---

# Page: ooo evolve

# ooo evolve

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/watchdog-cancellation.md](docs/contributing/watchdog-cancellation.md)
- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/directive_mapping.py](src/ouroboros/evolution/directive_mapping.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/material_progress.py](src/ouroboros/evolution/material_progress.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/evolution/watchdog.py](src/ouroboros/evolution/watchdog.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_directive_mapping.py](tests/unit/evolution/test_directive_mapping.py)
- [tests/unit/evolution/test_generation_watchdog.py](tests/unit/evolution/test_generation_watchdog.py)
- [tests/unit/evolution/test_material_progress.py](tests/unit/evolution/test_material_progress.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/test_evolve_step.py](tests/unit/test_evolve_step.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)

</details>



The `ooo evolve` command orchestrates the evolutionary development loop, where ontology and acceptance criteria are iteratively refined across generations until convergence. Each generation executes Wonder → Reflect → Seed → Execute → Evaluate phases, progressively improving the specification based on execution feedback.

**Purpose:** This page explains how to run evolutionary generations, monitor convergence, and understand the stateless `evolve_step` architecture that enables cross-session resumption.

---

## Command Syntax

The `ooo evolve` command supports usage patterns for starting, monitoring, and rewinding lineages.

| Usage Pattern | Description | MCP Tool Invoked |
|---------------|-------------|------------------|
| `ooo evolve "<request>"` | Start a new evolutionary loop from a user request | `ouroboros_interview` → `ouroboros_generate_seed` → `ouroboros_evolve_step` |
| `ooo evolve --status <lineage_id>` | Check the status of an existing lineage | `ouroboros_lineage_status` |
| `ooo evolve --rewind <lineage_id> <gen>` | Rewind to a previous generation and continue | `ouroboros_evolve_rewind` |

**Fast Mode (ontology-only evolution):**
```bash
ooo evolve "<request>" --no-execute
```
Sets `execute: false` in `ouroboros_evolve_step`, skipping seed execution while still running Wonder → Reflect to explore ontology mutations quickly.

Sources: [skills/ralph/SKILL.md:78-86](), [skills/ralph/SKILL.md:15-21]()

---

## The Evolutionary Cycle

### Generation 1 vs Generation 2+

The evolutionary loop treats Gen 1 differently from subsequent generations. Gen 1 is driven by user interaction (Interview), while Gen 2+ is autonomous (Wonder/Reflect).

**Evolutionary Generation Flow Diagram**
```mermaid
graph TB
    subgraph "Gen1_Interview_Driven"
        I1["User_Request"]
        I2["ouroboros_interview<br/>skills/interview/SKILL.md"]
        I3["ouroboros_generate_seed<br/>skills/seed/SKILL.md"]
        I4["Seed(O₁)"]
        I5["Execute<br/>skills/run/SKILL.md"]
        I6["Evaluate<br/>skills/evaluate/SKILL.md"]
        I1 --> I2
        I2 --> I3
        I3 --> I4
        I4 --> I5
        I5 --> I6
    end
    
    subgraph "Gen2Plus_Autonomous_Evolution"
        W1["WonderEngine<br/>src/ouroboros/evolution/wonder.py"]
        R1["ReflectEngine<br/>src/ouroboros/evolution/reflect.py"]
        S1["SeedGenerator<br/>src/ouroboros/core/seed.py"]
        E1["Execute<br/>src/ouroboros/orchestrator/runner.py"]
        V1["Evaluate<br/>src/ouroboros/evolution/loop.py"]
        W1 --> R1
        R1 --> S1
        S1 --> E1
        E1 --> V1
    end
    
    I6 -->|"EvaluationSummary"| W1
    V1 -->|"check_convergence"| C1{{"similarity_≥_0.95?"}}
    C1 -->|No| W1
    C1 -->|Yes| Done["Converged"]
    C1 -->|"max_generations"| Exhausted["Exhausted"]
    C1 -->|"stagnation"| Stagnated["Stagnated"]
```

**Key Differences:**
- **Gen 1:** Lifecycle begins with an external seed generated from a Socratic interview. [src/ouroboros/evolution/loop.py:184-187]()
- **Gen 2+:** Autonomous lifecycle involving `WonderEngine` to identify gaps and `ReflectEngine` to propose ontology mutations and refined ACs. [src/ouroboros/evolution/loop.py:189-197](), [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

Sources: [src/ouroboros/evolution/loop.py:1-12](), [src/ouroboros/evolution/loop.py:181-197](), [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

---

## EvolutionaryLoop Architecture

### Core Classes and Their Roles

The `EvolutionaryLoop` class manages the lifecycle of an evolution session, relying on `LineageProjector` to reconstruct state from events.

**EvolutionaryLoop Class Structure**
```mermaid
graph TB
    subgraph "EvolutionaryLoop_System"
        EL["EvolutionaryLoop<br/>src/ouroboros/evolution/loop.py"]
        Run["run(initial_seed, lineage_id)<br/>→ EvolutionaryResult"]
        Step["evolve_step(lineage_id, initial_seed?)<br/>→ StepResult"]
        RunGen["_run_generation(lineage, gen_number, seed)<br/>→ GenerationResult"]
    end
    
    subgraph "Convergence_Logic"
        CC["ConvergenceCriteria<br/>src/ouroboros/evolution/convergence.py"]
        Eval["evaluate(lineage, wonder_output)<br/>→ ConvergenceSignal"]
    end
    
    subgraph "State_Projection"
        LP["LineageProjector<br/>src/ouroboros/evolution/projector.py"]
        Project["project(events) → OntologyLineage"]
    end
    
    EL --> Run
    EL --> Step
    Run --> RunGen
    Step --> LP
    Step --> RunGen
    RunGen --> CC
    CC --> Eval
    LP --> Project
```

**Key Components:**
- `EvolutionaryLoop`: Orchestrates transitions between phases (`WONDERING`, `REFLECTING`, `SEEDING`, `EXECUTING`, `EVALUATING`). [src/ouroboros/evolution/loop.py:181-215](), [src/ouroboros/core/lineage.py:33-44]()
- `LineageProjector`: Reconstructs the `OntologyLineage` read model by folding historical events from the `EventStore`. [src/ouroboros/evolution/projector.py:31-48](), [src/ouroboros/evolution/projector.py:57-170]()
- `WonderEngine` & `ReflectEngine`: The "philosophical heart" of the loop, identifying what is still unknown and how the ontology should evolve. [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

Sources: [src/ouroboros/evolution/loop.py:181-215](), [src/ouroboros/evolution/projector.py:31-170](), [src/ouroboros/evolution/wonder.py:65-65](), [src/ouroboros/evolution/reflect.py:60-60]()

---

## Convergence and Termination

The loop terminates when one of the following criteria is met. These outcomes are mapped to `StepAction` and `Directive` values.

| StepAction | Directive | Description |
|-----------|-----------|---------------|
| `CONVERGED` | `CONVERGE` | `ontology_similarity` ≥ 0.95. [src/ouroboros/evolution/loop.py:136](), [src/ouroboros/evolution/loop.py:85]() |
| `STAGNATED` | `UNSTUCK` | No material progress within the `stagnation_window`. [src/ouroboros/evolution/loop.py:137](), [src/ouroboros/evolution/loop.py:86]() |
| `EXHAUSTED` | `CANCEL` | `max_generations` (default 30) reached. [src/ouroboros/evolution/loop.py:138](), [src/ouroboros/evolution/loop.py:84]() |
| `FAILED` | `RETRY` / `CANCEL` | Hard failure in generation execution. [src/ouroboros/evolution/loop.py:139]() |

**Watchdog Integration:**
A `GenerationProgressWatchdog` monitors for progress. If a timeout occurs (e.g., no material progress for a configured duration), it emits a `lineage_generation_watchdog_decision` event which triggers termination or recovery. [src/ouroboros/evolution/loop.py:61-64](), [src/ouroboros/evolution/watchdog.py:17-17](), [src/ouroboros/evolution/watchdog.py:142-168]()

Sources: [src/ouroboros/evolution/loop.py:81-93](), [src/ouroboros/evolution/loop.py:132-141](), [src/ouroboros/evolution/watchdog.py:100-168](), [src/ouroboros/evolution/directive_mapping.py:1-25]()

---

## Stateless evolve_step Design

The `evolve_step` method is the core of Ouroboros's persistence model. It allows the system to run exactly one generation at a time, making it resilient to session timeouts and allowing "Ralph" (persistent loop mode) to resume work across sessions.

**Stateless Step Data Flow**
```mermaid
sequenceDiagram
    participant MCP as "ouroboros_evolve_step<br/>mcp/tools/evolution_handlers.py"
    participant EL as "EvolutionaryLoop<br/>evolution/loop.py"
    participant ES as "EventStore<br/>persistence/event_store.py"
    participant LP as "LineageProjector<br/>evolution/projector.py"
    
    MCP->>EL: evolve_step(lineage_id)
    EL->>ES: replay_lineage(lineage_id)
    ES-->>EL: events[]
    EL->>LP: project(events)
    LP-->>EL: OntologyLineage (Current State)
    
    Note over EL: Determine next phase (Wonder/Reflect/Execute)
    
    EL->>EL: _run_generation()
    
    EL->>ES: append(lineage_generation_completed)
    EL->>ES: append(lineage_ontology_evolved)
    
    EL-->>MCP: StepResult (action="continue" | "converged")
```

**Key Implementation Details:**
- **Event Sourcing:** State is reconstructed via `replay_lineage` at the start of every step. [src/ouroboros/evolution/projector.py:35-37]()
- **Graceful Interruption:** If a SIGINT is received or the session is interrupted, the loop emits a `lineage_generation_interrupted` event carrying `partial_state` and the `last_completed_phase` to allow resumption. [src/ouroboros/evolution/projector.py:144-169](), [src/ouroboros/evolution/loop.py:46-46]()
- **Ralph Integration:** The `ooo ralph` command wraps `evolve_step` in a persistent loop, ensuring "the boulder never stops" until convergence or terminal failure. [skills/ralph/SKILL.md:11-34]()

Sources: [src/ouroboros/evolution/loop.py:143-158](), [src/ouroboros/evolution/projector.py:31-50](), [skills/ralph/SKILL.md:1-34]()

---

## Monitoring and Jobs

Evolutionary steps are long-running and are typically dispatched as background jobs via the MCP `JobManager`.

**Job Lifecycle:**
The `JobManager` tracks background tasks, providing status updates via `mcp.job.*` events. [src/ouroboros/mcp/job_manager.py:25-35](), [src/ouroboros/mcp/job_manager.py:139-148]()

**Progress Monitoring:**
Users can monitor evolution progress using the `ouroboros_job_status` tool, which returns a `JobSnapshot` containing:
- **Current Step**: Derived from the current generation and phase (e.g., "Gen 4 wondering"). [src/ouroboros/mcp/job_manager.py:47-61](), [src/ouroboros/mcp/job_manager.py:155-168]()
- **Watchdog Feedback**: If a watchdog timeout occurs, the job message includes the specific reason (e.g., "Job failed: workflow progress accounting stalled"). [src/ouroboros/mcp/job_manager.py:189-206]()
- **AC Progress**: For execution phases, the snapshot tracks completed vs total Acceptance Criteria. [skills/run/SKILL.md:130-141]()

Sources: [src/ouroboros/mcp/job_manager.py:47-69](), [src/ouroboros/mcp/job_manager.py:189-206](), [skills/run/SKILL.md:130-141]()

---

# Page: ooo unstuck

# ooo unstuck

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/cli/commands/uninstall.py](src/ouroboros/cli/commands/uninstall.py)
- [src/ouroboros/cli/opencode_config.py](src/ouroboros/cli/opencode_config.py)
- [src/ouroboros/core/ac_tree.py](src/ouroboros/core/ac_tree.py)
- [src/ouroboros/mcp/tools/evaluation_handlers.py](src/ouroboros/mcp/tools/evaluation_handlers.py)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.test.ts)
- [src/ouroboros/opencode/plugin/ouroboros-bridge.ts](src/ouroboros/opencode/plugin/ouroboros-bridge.ts)
- [src/ouroboros/resilience/__init__.py](src/ouroboros/resilience/__init__.py)
- [src/ouroboros/resilience/lateral.py](src/ouroboros/resilience/lateral.py)
- [src/ouroboros/resilience/recovery.py](src/ouroboros/resilience/recovery.py)
- [src/ouroboros/resilience/stagnation.py](src/ouroboros/resilience/stagnation.py)
- [src/ouroboros/routing/tiers.py](src/ouroboros/routing/tiers.py)
- [tests/unit/cli/test_uninstall.py](tests/unit/cli/test_uninstall.py)
- [tests/unit/mcp/tools/test_lateral_think_handler.py](tests/unit/mcp/tools/test_lateral_think_handler.py)
- [tests/unit/resilience/__init__.py](tests/unit/resilience/__init__.py)
- [tests/unit/resilience/test_lateral.py](tests/unit/resilience/test_lateral.py)
- [tests/unit/resilience/test_recovery.py](tests/unit/resilience/test_recovery.py)
- [tests/unit/resilience/test_stagnation.py](tests/unit/resilience/test_stagnation.py)

</details>



## Purpose and Scope

The `ooo unstuck` command breaks through stagnation by applying lateral thinking personas to reframe blocked problems. It provides 5 distinct cognitive approaches—each embodied by a specialized agent—that challenge assumptions, simplify complexity, or restructure the problem space entirely. This skill is critical for the "Evolutionary Loop" [skills/welcome/SKILL.md:129-131](), particularly when the system detects patterns like oscillation or diminishing returns during autonomous execution.

This page documents the unstuck command's mechanics, persona selection logic, and integration with the evolutionary loop's stagnation detection. For the broader evolutionary workflow context, see [4.1.5](). For the MCP tool architecture that powers unstuck in Full Mode, see [5.2.5]().

**Sources:** [skills/unstuck/SKILL.md:1-10](), [skills/welcome/SKILL.md:129-131](), [src/ouroboros/resilience/lateral.py:1-30]()

---

## The Five Lateral Thinking Personas

Each persona represents a different mode of attacking stuck situations. The system selects the appropriate persona based on failure patterns detected in the `ExecutionHistory` or via explicit user request.

| Persona | Style | When to Use | Cognitive Strategy |
|---------|-------|-------------|-------------------|
| **hacker** | "Make it work first, elegance later" | When overthinking blocks progress | Unconventional, finds workarounds |
| **researcher** | "What information are we missing?" | When the problem is unclear | Seeks additional information |
| **simplifier** | "Cut scope, return to MVP" | When complexity is overwhelming | Reduces complexity, removes assumptions |
| **architect** | "Restructure the approach entirely" | When the current design is wrong | Restructures fundamentally |
| **contrarian** | "What if we're solving the wrong problem?" | When assumptions need challenging | Inverts assumptions, questions everything |

**Sources:** [src/ouroboros/resilience/lateral.py:50-80](), [src/ouroboros/resilience/__init__.py:20-26]()

---

## Execution Flow

### Lateral Thinking Decision Process

```mermaid
graph TB
    Invoke["User: ooo unstuck"]
    ToolSearch["ToolSearch query: '+ouroboros lateral'"]
    MCPCheck{"MCP tool<br/>loaded?"}
    
    ContextAnalysis["Analyze context:<br/>- Recent failures<br/>- Approaches tried<br/>- Stagnation Pattern"]
    
    PersonaRequest{"Persona<br/>requested?"}
    AutoSelect["Auto-select persona:<br/>- SPINNING → hacker/contrarian<br/>- NO_DRIFT → researcher/architect<br/>- DIMINISHING → simplifier/researcher<br/>- OSCILLATION → architect/simplifier"]
    
    UseRequested["Use requested<br/>persona"]
    
    MCPCall["ouroboros_lateral_think<br/>problem_context<br/>current_approach<br/>persona<br/>failed_attempts"]
    
    FallbackAgent["Delegate to agent:<br/>ouroboros:contrarian<br/>ouroboros:hacker<br/>ouroboros:simplifier<br/>ouroboros:researcher<br/>ouroboros:architect"]
    
    Present["Present:<br/>- Approach summary<br/>- Reframing prompt<br/>- Questions to consider"]
    
    Invoke --> ToolSearch
    ToolSearch --> MCPCheck
    
    MCPCheck -->|Yes| ContextAnalysis
    MCPCheck -->|No| FallbackAgent
    
    ContextAnalysis --> PersonaRequest
    PersonaRequest -->|Yes| UseRequested
    PersonaRequest -->|No| AutoSelect
    
    UseRequested --> MCPCall
    AutoSelect --> MCPCall
    MCPCall --> Present
    
    FallbackAgent --> Present
```

**Diagram: Unstuck Command Execution Flow**

The command begins with discovery of the `ouroboros_lateral_think` MCP tool. If MCP is unavailable, it falls back to internal persona strategies defined in `skills/unstuck/SKILL.md`. Persona selection is either explicit or automatically derived using `suggest_lateral_persona_for_pattern`.

**Sources:** [skills/unstuck/SKILL.md:15-45](), [src/ouroboros/resilience/lateral.py:196-210](), [src/ouroboros/resilience/recovery.py:46-47]()

---

## MCP Tool Integration

### Tool Loading Pattern

```mermaid
graph LR
    subgraph "MCP Tool Discovery"
        TS["ToolSearch tool"]
        Query["query: '+ouroboros lateral'"]
        DeferredTool["ouroboros_lateral_think"]
    end
    
    subgraph "Tool Call"
        Args["Arguments:<br/>- problem_context: str<br/>- current_approach: str<br/>- persona: str<br/>- failed_attempts: list[str]"]
        Response["Response:<br/>- approach_summary<br/>- reframing_prompt<br/>- questions"]
    end
    
    TS --> Query
    Query --> DeferredTool
    DeferredTool --> Args
    Args --> Response
```

**Diagram: ouroboros_lateral_think MCP Tool Structure**

The `LateralThinkHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260]() manages the tool interface. It validates inputs and can handle multiple personas simultaneously when dispatched via the bridge plugin. In `ooo auto` mode, the `EVALUATE → UNSTUCK_LATERAL` recovery loop uses these tools to automatically resolve blockers [src/ouroboros/mcp/tools/evaluation_handlers.py:6-7]().

**Sources:** [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260](), [src/ouroboros/mcp/tools/evaluation_handlers.py:6-7]()

---

## Persona Implementations

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Core Resilience"
        LateralThinker["LateralThinker (src/ouroboros/resilience/lateral.py)"]
        StagnationDetector["StagnationDetector (src/ouroboros/resilience/stagnation.py)"]
        LateralThinkHandler["LateralThinkHandler (src/ouroboros/mcp/tools/evaluation_handlers.py)"]
        RecoveryPlanner["RecoveryPlanner (src/ouroboros/resilience/recovery.py)"]
    end
    
    subgraph "Bridge Plugin Space"
        BridgeTS["ouroboros-bridge.ts (src/ouroboros/opencode/plugin/ouroboros-bridge.ts)"]
        SubagentParser["parse() / build()"]
    end
    
    subgraph "Agent Logic"
        ThinkingPersona["ThinkingPersona Enum"]
        PersonaStrategy["PersonaStrategy Data Class"]
    end
    
    LateralThinkHandler -->|"calls"| LateralThinker
    LateralThinker -->|"uses"| PersonaStrategy
    LateralThinker -->|"maps"| ThinkingPersona
    
    LateralThinkHandler -->|"if plugin mode"| BridgeTS
    BridgeTS -->|"dispatches"| SubagentParser
    
    StagnationDetector -.->|"provides pattern to"| RecoveryPlanner
    RecoveryPlanner -.->|"selects persona for"| LateralThinker
```

**Diagram: Persona Implementation Architecture**

The implementation is split between the high-level `LateralThinker` [src/ouroboros/resilience/lateral.py:32-114]() which manages the cognitive strategies and the `LateralThinkHandler` [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260]() which handles the execution backend.

**Sources:** [src/ouroboros/resilience/lateral.py:32-114](), [src/ouroboros/resilience/stagnation.py:153-196](), [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260](), [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:1-200]()

---

## Persona Deep Dive

### 1. Contrarian
**Purpose:** Challenge core assumptions when repeated failures suggest the wrong problem is being solved.
**Affinity Patterns:** `SPINNING`, `OSCILLATION`, `NO_DRIFT`, `DIMINISHING_RETURNS`.
**Sources:** [src/ouroboros/resilience/lateral.py:61-68](), [src/ouroboros/resilience/lateral.py:107-112]()

### 2. Hacker
**Purpose:** Overcome analysis paralysis by prioritizing working code over perfect design.
**Affinity Patterns:** `SPINNING`.
**Sources:** [src/ouroboros/resilience/lateral.py:64](), [src/ouroboros/resilience/lateral.py:94]()

### 3. Simplifier
**Purpose:** Cut complexity when too many options or features overwhelm the execution path.
**Affinity Patterns:** `DIMINISHING_RETURNS`, `OSCILLATION`.
**Sources:** [src/ouroboros/resilience/lateral.py:66](), [src/ouroboros/resilience/lateral.py:99-102]()

### 4. Researcher
**Purpose:** Stop coding and gather missing information when the problem is unclear.
**Affinity Patterns:** `NO_DRIFT`, `DIMINISHING_RETURNS`.
**Sources:** [src/ouroboros/resilience/lateral.py:65](), [src/ouroboros/resilience/lateral.py:95-98]()

### 5. Architect
**Purpose:** Identify structural causes and propose foundational redesigns.
**Affinity Patterns:** `OSCILLATION`, `NO_DRIFT`.
**Sources:** [src/ouroboros/resilience/lateral.py:67](), [src/ouroboros/resilience/lateral.py:103-106]()

---

## Stagnation Detection Integration

The `StagnationDetector` [src/ouroboros/resilience/stagnation.py:1-15]() identifies when to suggest `ooo unstuck` by analyzing `ExecutionHistory`. This is particularly visible in `ooo ralph` mode, where "the boulder never stops" and failures are used as data for subsequent attempts [skills/ralph/SKILL.md:151-154]().

| Pattern | Detection Criteria | Typical Persona Affinity |
|---------|-------------------|--------------------------|
| **SPINNING** | Same output/error repeated (Default: 3 times) | Hacker, Contrarian |
| **OSCILLATION** | A→B→A→B alternating pattern (Default: 2 cycles) | Architect, Simplifier |
| **NO_DRIFT** | Drift score delta < 0.01 for 3 iterations | Researcher, Architect |
| **DIMINISHING_RETURNS** | Improvement rate < 0.01 | Simplifier, Researcher |

**Sources:** [skills/ralph/SKILL.md:151-154](), [src/ouroboros/resilience/stagnation.py:58-82](), [src/ouroboros/resilience/stagnation.py:168-172](), [src/ouroboros/resilience/lateral.py:83-114]()

---

## Multi-Persona Fan-out

The `LateralThinkHandler` supports a multi-persona fan-out path [tests/unit/mcp/tools/test_lateral_think_handler.py:23-49](). When `opencode_mode="plugin"` is active, it emits a `_subagents` envelope for the bridge plugin [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-200]() to consume. This allows the system to generate multiple reframing strategies in parallel.

**Key Implementation Details:**
- **Plugin Mode:** Emits JSON containing `_subagents` key [tests/unit/mcp/tools/test_lateral_think_handler.py:41-47]().
- **Subprocess/Fallback Mode:** Concatenates persona prompts inline with delimiters (`\n\n---\n\n`) [tests/unit/mcp/tools/test_lateral_think_handler.py:73-77]().
- **Recovery Integration:** On non-plugin job termination, Ralph may suggest `ooo unstuck` if progress has stalled [skills/ralph/SKILL.md:133-135]().

**Sources:** [skills/ralph/SKILL.md:133-135](), [src/ouroboros/mcp/tools/evaluation_handlers.py:218-260](), [tests/unit/mcp/tools/test_lateral_think_handler.py:1-11](), [src/ouroboros/opencode/plugin/ouroboros-bridge.ts:193-200]()

---

## Related Components

- **[4.1.5 ooo evolve]()** - Integrates `StagnationDetector` to trigger recovery loops.
- **[4.1.7 ooo ralph]()** - Uses lateral thinking when session wall-clocks are exhausted or progress stalls [skills/ralph/SKILL.md:133-135]().
- **[5.2.6 Evaluation Pipeline]()** - Provides the drift metrics [src/ouroboros/mcp/tools/evaluation_handlers.py:70-123]() that feed into stagnation detection.

**Sources:** [skills/ralph/SKILL.md:133-135](), [src/ouroboros/mcp/tools/evaluation_handlers.py:70-123](), [src/ouroboros/resilience/stagnation.py:1-15]()

---

# Page: ooo ralph

# ooo ralph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [scripts/ralph-rewind.py](scripts/ralph-rewind.py)
- [scripts/ralph.py](scripts/ralph.py)
- [scripts/ralph.sh](scripts/ralph.sh)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/evolution/convergence.py](src/ouroboros/evolution/convergence.py)
- [src/ouroboros/mcp/tools/ralph_handlers.py](src/ouroboros/mcp/tools/ralph_handlers.py)
- [src/ouroboros/mcp/tools/subagent.py](src/ouroboros/mcp/tools/subagent.py)
- [src/ouroboros/ralph_loop.py](src/ouroboros/ralph_loop.py)
- [tests/unit/mcp/tools/test_ralph_handler.py](tests/unit/mcp/tools/test_ralph_handler.py)
- [tests/unit/mcp/tools/test_subagent.py](tests/unit/mcp/tools/test_subagent.py)
- [tests/unit/scripts/test_ralph_shell_project_dir.py](tests/unit/scripts/test_ralph_shell_project_dir.py)
- [tests/unit/test_convergence.py](tests/unit/test_convergence.py)
- [tests/unit/test_ralph_loop_timeout.py](tests/unit/test_ralph_loop_timeout.py)
- [tests/unit/test_ralph_parser.py](tests/unit/test_ralph_parser.py)
- [tests/unit/test_ralph_shell.py](tests/unit/test_ralph_shell.py)

</details>



This page documents the persistent loop mode for evolutionary workflows in Ouroboros. It focuses on the **`ooo ralph`** command, the **`RalphLoopRunner`** architecture, and the convergence logic that governs autonomous execution across sessions.

---

## Purpose and Scope

`ooo ralph` provides a persistent, self-referential loop that runs until completion across sessions. Unlike `ooo evolve`, which performs a single evolutionary step, Ralph mode automates the repeated cycle of `evolve_step` generations until a terminal condition—such as convergence, QA success, or a hard cap—is reached [skills/ralph/SKILL.md:27-30]().

In Ouroboros, Ralph is the implementation of the "Relentless" principle: "The boulder never stops." [skills/ralph/SKILL.md:11](). The system continues to question and refine its own output until the ontology stabilizes or requirements are fully satisfied [skills/ralph/SKILL.md:151-155]().

**Sources:** [skills/ralph/SKILL.md:11-34](), [skills/ralph/SKILL.md:151-155]()

---

## How It Works

Ralph is owned by the `ouroboros_ralph` MCP tool [src/ouroboros/mcp/tools/ralph_handlers.py:80](). The behavior differs based on the runtime environment:

1.  **Job-Backed Runtimes (CLI/Desktop):** The tool starts a background `RalphLoopRunner` job [src/ouroboros/mcp/tools/ralph_handlers.py:250-265](). The server manages the loop via a `JobManager`, and the client monitors progress via job IDs [src/ouroboros/mcp/tools/ralph_handlers.py:85-86]().
2.  **OpenCode Plugin Mode:** The tool returns a `delegated_to_plugin` envelope [src/ouroboros/mcp/tools/ralph_handlers.py:87-88](). The Ouroboros bridge plugin then dispatches a native OpenCode child Task session to own the loop using a `_subagent` payload [src/ouroboros/mcp/tools/subagent.py:8-18]().

### Ralph Control Flow

The loop executes generations of the evolutionary cycle (Interview → Seed → Execute → Evaluate → Wonder → Reflect).

| Step | Action | Logic |
| :--- | :--- | :--- |
| **1** | **QA Check** | Stop if `skip_qa` is false and QA verdict is "pass" [src/ouroboros/ralph_loop.py:218-223](). |
| **2** | **Convergence** | Stop if ontology similarity meets threshold [src/ouroboros/ralph_loop.py:230-235](). |
| **3** | **Stagnation** | Apply `lateral_think` if no progress is made [scripts/ralph.py:179-195](). |
| **4** | **Iteration** | Call `ouroboros_evolve_step` for the next generation [src/ouroboros/mcp/tools/ralph_handlers.py:207-215](). |

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:78-88](), [src/ouroboros/ralph_loop.py:125-143](), [scripts/ralph.sh:2-12]()

---

## Implementation Detail

### RalphLoopRunner and Configuration

The `RalphLoopRunner` (defined in `src/ouroboros/ralph_loop.py`) is the core engine for persistent execution. It consumes an `EvolveStepLike` handler to perform mutations and executions [src/ouroboros/ralph_loop.py:130-135]().

**Ralph Configuration Parameters (`RalphLoopConfig`):**

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `lineage_id` | Required | Unique identifier for the evolutionary history [src/ouroboros/ralph_loop.py:44](). |
| `max_generations` | 10 | Hard cap on the number of iterations [src/ouroboros/mcp/tools/ralph_handlers.py:133](). |
| `per_iteration_timeout` | 1800s | Wall-clock bound for a single generation [src/ouroboros/mcp/tools/ralph_handlers.py:153](). |
| `oscillation_window` | 3 | Number of trailing iterations whose findings must match to detect cycles [src/ouroboros/mcp/tools/ralph_handlers.py:167](). |

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:91-170](), [src/ouroboros/ralph_loop.py:43-58]()

### Data Flow: Natural Language to Code

When a user triggers Ralph via natural language (e.g., "don't stop until it works"), the system must first pass the **Ambiguity Gate** via `ooo interview` and `ooo seed` before starting the mutation loop [skills/ralph/SKILL.md:78-83](). If raw text is provided instead of a `lineage_id` and validated Seed, the handler returns structured input guidance [skills/ralph/SKILL.md:41-44]().

**Bridge to Code Diagram: Command Dispatch**
Title: Natural Language Trigger to "RalphHandler" Dispatch
```mermaid
graph TD
    User["User Input: 'ooo ralph'"] -- "Natural Language Trigger" --> Skill["skills/ralph/SKILL.md"]
    Skill -- "Tool Search" --> MCP_Discovery["mcp__plugin_ouroboros__ouroboros_ralph"]
    MCP_Discovery -- "Invoke with lineage_id" --> Handler["RalphHandler.handle()"]
    
    subgraph "src/ouroboros/mcp/tools/ralph_handlers.py"
        Handler --> JobGate{"is OpenCode?"}
        JobGate -- "No" --> JobMgr["JobManager.start_job()"]
        JobGate -- "Yes" --> Subagent["build_ralph_subagent()"]
    end
    
    JobMgr --> Runner["RalphLoopRunner.run()"]
    Subagent --> Bridge["OpenCode Subagent Bridge"]
```
**Sources:** [skills/ralph/SKILL.md:50-67](), [src/ouroboros/mcp/tools/ralph_handlers.py:175-200](), [src/ouroboros/mcp/tools/subagent.py:189-195]()

---

## Convergence and Termination

The loop terminates based on logic that evaluates the `OntologyLineage` to determine if the system has reached a stable state.

### Termination Signals

1.  **QA Success:** If `skip_qa` is false and the latest generation returns a "pass" verdict [src/ouroboros/ralph_loop.py:218-223]().
2.  **Convergence:** Similarity between the current and previous generation meets the stability threshold (typically $\ge 0.95$) [src/ouroboros/ralph_loop.py:230-235]().
3.  **Oscillation Detection:** The system detects if findings toggle between known states within the `oscillation_window` [src/ouroboros/mcp/tools/ralph_handlers.py:156-168]().
4.  **Max Generations:** Reaches the `max_generations` limit (default 10) [src/ouroboros/mcp/tools/ralph_handlers.py:133]().

### Lateral Thinking Recovery
If the loop detects stagnation (repeated similarity scores without convergence), it can invoke `ouroboros_lateral_think` with a `contrarian` persona to break the pattern before retrying the evolution step [scripts/ralph.py:179-195]().

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:131-170](), [src/ouroboros/ralph_loop.py:215-245](), [scripts/ralph.py:179-195]()

---

## OpenCode Plugin Delegation

In OpenCode environments, the Ralph loop is delegated to a child Task session to ensure the TUI remains responsive and the loop can persist even if the main session is interrupted [skills/ralph/SKILL.md:31-34]().

**Bridge to Code Diagram: Subagent Delegation**
Title: Ralph Subagent Delegation Flow
```mermaid
graph LR
    subgraph "MCP Entity Space"
        H["RalphHandler"] --> B["build_subagent_payload"]
        B --> P["SubagentPayload"]
        P --> R["build_subagent_result"]
    end
    
    subgraph "OpenCode Runtime"
        R -- "meta._subagent" --> Bridge["Bridge Plugin"]
        Bridge -- "spawn" --> Child["Child Task Session"]
        Child -- "runs" --> Loop["RalphLoopRunner"]
    end
```

The `_ralph_timeout_metadata` function ensures that the bridge enforces a session-wide ceiling based on `max_total_seconds` while the child session self-enforces per-iteration bounds [src/ouroboros/mcp/tools/subagent.py:153-187]().

**Sources:** [src/ouroboros/mcp/tools/subagent.py:8-31](), [src/ouroboros/mcp/tools/subagent.py:153-187](), [src/ouroboros/mcp/tools/ralph_handlers.py:231-247]()

---

## Code Entity Reference

| Entity | Location | Role |
| :--- | :--- | :--- |
| `RalphHandler` | [src/ouroboros/mcp/tools/ralph_handlers.py:59]() | Entry point for the `ouroboros_ralph` MCP tool. |
| `RalphLoopRunner` | [src/ouroboros/ralph_loop.py:125]() | Orchestrates the multi-generation loop. |
| `RalphLoopConfig` | [src/ouroboros/ralph_loop.py:43]() | Configuration schema for the loop (timeouts, windows, caps). |
| `build_ralph_subagent` | [src/ouroboros/mcp/tools/subagent.py:280]() | Wraps Ralph parameters for OpenCode delegation. |
| `ralph.sh` | [scripts/ralph.sh:1]() | Shell wrapper for running Ralph loops in CLI environments. |
| `ralph.py` | [scripts/ralph.py:1]() | Standalone MCP client that executes single Ralph cycles. |

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:59-75](), [src/ouroboros/ralph_loop.py:125-135](), [src/ouroboros/mcp/tools/subagent.py:280-290](), [scripts/ralph.sh:1-18](), [scripts/ralph.py:1-13]()

---

# Page: ooo status

# ooo status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agentos/release-readiness.md](docs/agentos/release-readiness.md)
- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/brownfield/SKILL.md](skills/brownfield/SKILL.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/auto/progress.py](src/ouroboros/auto/progress.py)
- [src/ouroboros/bigbang/brownfield.py](src/ouroboros/bigbang/brownfield.py)
- [src/ouroboros/cli/commands/status.py](src/ouroboros/cli/commands/status.py)
- [src/ouroboros/cli/commands/workflow_ir.py](src/ouroboros/cli/commands/workflow_ir.py)
- [src/ouroboros/mcp/tools/brownfield_handler.py](src/ouroboros/mcp/tools/brownfield_handler.py)
- [src/ouroboros/mcp/tools/query_handlers.py](src/ouroboros/mcp/tools/query_handlers.py)
- [src/ouroboros/persistence/brownfield.py](src/ouroboros/persistence/brownfield.py)
- [src/ouroboros/persistence/schema.py](src/ouroboros/persistence/schema.py)
- [tests/integration/auto/test_status_unified.py](tests/integration/auto/test_status_unified.py)
- [tests/unit/auto/test_cli_progress.py](tests/unit/auto/test_cli_progress.py)
- [tests/unit/auto/test_progress.py](tests/unit/auto/test_progress.py)
- [tests/unit/bigbang/test_brownfield.py](tests/unit/bigbang/test_brownfield.py)
- [tests/unit/cli/test_main.py](tests/unit/cli/test_main.py)
- [tests/unit/cli/test_mcp_startup_cleanup.py](tests/unit/cli/test_mcp_startup_cleanup.py)
- [tests/unit/cli/test_status.py](tests/unit/cli/test_status.py)
- [tests/unit/cli/test_status_run.py](tests/unit/cli/test_status_run.py)
- [tests/unit/mcp/tools/test_brownfield_handler.py](tests/unit/mcp/tools/test_brownfield_handler.py)
- [tests/unit/persistence/test_brownfield_store.py](tests/unit/persistence/test_brownfield_store.py)

</details>



**Purpose**: Guide to checking session status and drift measurements. This page documents the `ooo status` command, which provides real-time monitoring of execution sessions and quantifies how far an implementation has deviated from its original specification.

---

## Overview

The `ooo status` command serves three primary functions:

1.  **Session Status Tracking**: Queries the current state of an execution session, including its phase (e.g., `ralph_handoff`), progress (AC completion), and terminal status. [src/ouroboros/cli/commands/status.py:37-58](), [src/ouroboros/cli/commands/status.py:153-192]()
2.  **Drift Measurement**: Measures semantic and structural deviation from the original `seed` goal and ontology by projecting event history. [src/ouroboros/cli/commands/status.py:186-192]()
3.  **Brownfield Context**: Manages and queries registered repositories used as context for interviews and execution. [src/ouroboros/mcp/tools/brownfield_handler.py:72-84]()

In the Ouroboros architecture, status is a critical feedback mechanism used to determine if a loop has converged or if "the boulder" (the task) needs to keep rolling. [src/ouroboros/cli/commands/status.py:1-4](), [skills/ralph/SKILL.md:11-11]()

---

## Command Invocation

### CLI Structure
The `status` command group is registered in the main Typer application and includes several subcommands for inspecting different aspects of the system. [tests/unit/cli/test_main.py:68-72](), [src/ouroboros/cli/commands/status.py:30-34]()

*   `ooo status health`: Checks system configuration, database connectivity, and backend credentials. [src/ouroboros/cli/commands/status.py:220-224](), [tests/unit/cli/test_main.py:147-152]()
*   `ooo status run [RUN_ID]`: Builds a read-only projection of a specific execution run from the event store. [src/ouroboros/cli/commands/status.py:153-192]()
*   `ooo status auto [AUTO_SESSION_ID]`: Shows unified status for an automated pipeline session, including internal Ralph loop state. [src/ouroboros/cli/commands/status.py:113-134]()

**Sources**: [src/ouroboros/cli/commands/status.py:30-224](), [tests/unit/cli/test_main.py:68-158](), [skills/status/SKILL.md:1-20]()

---

## Session Status Architecture

### Status Query Flow

The status query flow relies on two distinct storage backends: the `EventStore` (SQL-based event sourcing for standard sessions) and the `AutoStore` (JSON-based persistence for `ooo auto` pipelines). [src/ouroboros/persistence/event_store.py:48-60](), [src/ouroboros/cli/commands/status.py:129-132](), [src/ouroboros/auto/state.py:18-18]()

Title: Status Projection and Data Flow
```mermaid
graph TB
    User["User 'ooo status run'"]
    
    subgraph "Code Entity Space"
        StatusCmd["ouroboros.cli.commands.status:run_projection"]
        ProjHandler["ouroboros.mcp.tools.projection_handlers:ProjectionQueryHandler"]
        EventStore["ouroboros.persistence.event_store:EventStore"]
        EventsTable["ouroboros.persistence.schema:events_table"]
    end

    User --> StatusCmd
    StatusCmd --> ProjHandler
    ProjHandler --> EventStore
    EventStore --> EventsTable
    
    EventsTable -- "SELECT payload" --> EventStore
    EventStore -- "List[BaseEvent]" --> ProjHandler
    ProjHandler -- "MCPToolResult (meta)" --> StatusCmd
    StatusCmd -- "JSON/Table" --> User
```
**Sources**: [src/ouroboros/cli/commands/status.py:153-192](), [src/ouroboros/mcp/tools/projection_handlers.py:28-40](), [src/ouroboros/persistence/event_store.py:31-31](), [src/ouroboros/mcp/tools/query_handlers.py:37-45]()

---

## Health and Connectivity

The `ooo status health` command performs a multi-point check of the environment to ensure Ouroboros can operate. [tests/unit/cli/test_main.py:153-157]()

### Checked Components

| Component | Logic | Success Condition |
| :--- | :--- | :--- |
| **Configuration** | `_load_config()` | `config.yaml` is valid and parseable. [src/ouroboros/cli/commands/status.py:24-24]() |
| **Database** | `_resolve_db_path()` | SQLite file exists or can be created. [src/ouroboros/cli/commands/status.py:24-24]() |
| **Runtime Backend** | `resolve_runtime_backend_name()` | CLI tool (e.g., `claude`, `opencode`) is in PATH. [src/ouroboros/cli/commands/status.py:22-22]() |
| **Event Store** | `EventStore.initialize()` | Database connection and schema are ready. [src/ouroboros/mcp/tools/query_handlers.py:57-61]() |

**Sources**: [src/ouroboros/cli/commands/status.py:18-28](), [src/ouroboros/mcp/tools/query_handlers.py:57-61](), [tests/unit/cli/test_main.py:147-158]()

---

## Implementation Details

### `ProjectionQueryHandler` (MCP Integration)

The `run_projection` command is a thin surface over the `ProjectionQueryHandler`. It uses event aggregate IDs to reconstruct the history of a run. [src/ouroboros/cli/commands/status.py:186-192]()

*   **Standard Projections**: Queries the `EventStore` using `execution_id` or `session_id`. [src/ouroboros/cli/commands/status.py:165-172]()
*   **JSON Output**: When `--json` is passed, the CLI emits the raw meta-payload from the MCP handler, allowing for machine-readable drift and progress tracking. [src/ouroboros/cli/commands/status.py:181-184]()

### Auto and Ralph Status Rendering

The `ooo status auto` command uses `_format_auto_status` to render a unified view of the `AutoPhase` and any associated `ooo ralph` (evolutionary) jobs. [src/ouroboros/cli/commands/status.py:37-110]()

Title: Auto State Reconstruction
```mermaid
graph TD
    subgraph "ouroboros.auto.state:AutoStore"
        Load["load(auto_session_id)"]
    end

    subgraph "ouroboros.cli.commands.status"
        Format["_format_auto_status(state)"]
        Phase["state.phase (AutoPhase)"]
        RalphJob["state.ralph_job_id"]
        RalphLineage["state.ralph_lineage_id"]
        RalphDispatch["state.ralph_dispatch_mode"]
    end

    Load --> Phase
    Load --> RalphJob
    Load --> RalphLineage
    Load --> RalphDispatch
    Phase --> Format
    RalphJob --> Format
    RalphLineage --> Format
    RalphDispatch --> Format
    Format --> Console["'Phase: ralph_handoff'<br/>'Ralph (job): running'"]
```
**Sources**: [src/ouroboros/cli/commands/status.py:37-134](), [src/ouroboros/auto/state.py:18-18](), [src/ouroboros/mcp/tools/query_handlers.py:88-126]()

---

## Brownfield Status

The `ouroboros_brownfield` tool allows users to query the status of registered repositories. This is used to determine which codebase context is currently active for the system. [src/ouroboros/mcp/tools/brownfield_handler.py:6-14]()

*   **Query Action**: Lists all registered repositories or fetches the default repo. [src/ouroboros/mcp/tools/brownfield_handler.py:109-112]()
*   **Default Context**: The `set_default` action toggles which repository is used for PM interviews. [src/ouroboros/mcp/tools/brownfield_handler.py:110-111]()

**Sources**: [src/ouroboros/mcp/tools/brownfield_handler.py:72-116](), [tests/unit/mcp/tools/test_brownfield_handler.py:153-164]()

---

## Exit Codes

The `status run` command follows a specific exit code convention to allow for automated pipeline integration. [src/ouroboros/cli/commands/status.py:142-145]()

| Code | Meaning |
| :--- | :--- |
| `0` | Projection rendered successfully. |
| `1` | Generic error (handler failure). |
| `2` | Unknown run anchor (run_id/session_id not found). |
| `64` | Malformed input (missing or conflicting selectors). |

**Sources**: [src/ouroboros/cli/commands/status.py:136-145]()

---

# Page: The MCP Server

# The MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/mcp-bridge.md](docs/guides/mcp-bridge.md)
- [src/ouroboros/cli/commands/mcp.py](src/ouroboros/cli/commands/mcp.py)
- [src/ouroboros/mcp/client/adapter.py](src/ouroboros/mcp/client/adapter.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/mcp/types.py](src/ouroboros/mcp/types.py)
- [src/ouroboros/orchestrator/agent_runtime_context.py](src/ouroboros/orchestrator/agent_runtime_context.py)
- [src/ouroboros/orchestrator/control_bus.py](src/ouroboros/orchestrator/control_bus.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/cli/test_mcp_nested_guard.py](tests/unit/cli/test_mcp_nested_guard.py)
- [tests/unit/mcp/client/test_adapter.py](tests/unit/mcp/client/test_adapter.py)
- [tests/unit/mcp/client/test_adapter_transport_lifecycle.py](tests/unit/mcp/client/test_adapter_transport_lifecycle.py)
- [tests/unit/mcp/server/test_adapter.py](tests/unit/mcp/server/test_adapter.py)
- [tests/unit/mcp/test_types.py](tests/unit/mcp/test_types.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/orchestrator/test_agent_runtime_context.py](tests/unit/orchestrator/test_agent_runtime_context.py)
- [tests/unit/orchestrator/test_control_bus.py](tests/unit/orchestrator/test_control_bus.py)

</details>



The MCP Server is Ouroboros's central coordination point for stateful operations. It exposes the core interview, execution, evaluation, and evolution engines as standardized tools that Claude Code (and other MCP-compatible clients) can call during development workflows.

This page explains the MCP Server architecture, how it handles tool registration, its security model, and how it integrates with the Ouroboros event-sourced architecture.

---

## Architecture Overview

The MCP Server is built on the Model Context Protocol (MCP), specifically utilizing the FastMCP SDK to handle JSON-RPC transport. It acts as an adapter layer between external LLM clients and Ouroboros's internal service engines.

### System Components and Data Flow

```mermaid
graph TB
    subgraph "External_Clients"
        ClaudeCode["Claude Code (stdio)"]
        CustomClient["Custom Client (SSE)"]
    end
    
    subgraph "MCPServerAdapter_[adapter.py]"
        FastMCP["FastMCP Instance"]
        ToolRegistry["_tool_handlers: dict[str, ToolHandler]"]
        ResourceRegistry["_resource_handlers: dict[str, ResourceHandler]"]
        Security["SecurityLayer (Auth + RateLimit)"]
    end
    
    subgraph "Tool_Handlers_[definitions.py]"
        InterviewH["InterviewHandler"]
        ExecuteH["ExecuteSeedHandler"]
        StatusH["SessionStatusHandler"]
        QueryH["QueryEventsHandler"]
        BrownfieldH["BrownfieldHandler"]
        PMInterviewH["PMInterviewHandler"]
    end
    
    subgraph "Core_Services"
        IE["InterviewEngine"]
        PMIE["PMInterviewEngine"]
        OR["OrchestratorRunner"]
        ES["EventStore (SQLite)"]
        BS["BrownfieldStore"]
    end
    
    ClaudeCode -->|"JSON-RPC (stdio)"| FastMCP
    CustomClient -->|"JSON-RPC (SSE)"| FastMCP
    
    FastMCP --> Security
    Security --> ToolRegistry
    
    ToolRegistry --> InterviewH
    ToolRegistry --> ExecuteH
    ToolRegistry --> StatusH
    ToolRegistry --> QueryH
    ToolRegistry --> BrownfieldH
    ToolRegistry --> PMInterviewH
    
    InterviewH --> IE
    PMInterviewH --> PMIE
    ExecuteH --> OR
    StatusH --> ES
    QueryH --> ES
    BrownfieldH --> BS
    
    OR --> ES
```

**Sources:** [src/ouroboros/mcp/server/adapter.py:1-43](), [src/ouroboros/mcp/tools/definitions.py:1-62](), [src/ouroboros/cli/commands/mcp.py:183-228](), [src/ouroboros/mcp/tools/pm_handler.py:1-17]()

---

## Server Lifecycle and Startup

The MCP server supports three primary transports: `stdio` (standard input/output), `sse` (Server-Sent Events), and `streamable-http`. The `stdio` transport is the default for local integration with Claude Code. [src/ouroboros/mcp/server/adapter.py:45-45]()

### Transport Initialization and Hardening

When the server starts via `ooo mcp serve`, it performs several critical initialization steps:
1. **Shell Environment Recovery**: `_ensure_shell_env()` sources the user's shell profile (e.g., `.zshrc`) to recover `PATH` and `ANTHROPIC_API_KEY` when spawned by gateway processes. [src/ouroboros/cli/commands/mcp.py:114-173]()
2. **Stale Instance Detection**: Uses a PID file at `~/.ouroboros/mcp-server.pid` to prevent multiple conflicting server instances. [src/ouroboros/cli/commands/mcp.py:24-25](), [src/ouroboros/cli/commands/mcp.py:79-112]()
3. **SSRF Protection**: For network-based transports (`sse`, `http`), the server validates URLs against common SSRF vectors, blocking loopback, private IP ranges, and credential smuggling in URLs. [src/ouroboros/mcp/types.py:74-115]()

### Connection Sequence

The `MCPServerAdapter` manages the server lifecycle, handling the registration of tool and resource handlers. [src/ouroboros/mcp/server/adapter.py:3-6]()

```mermaid
sequenceDiagram
    participant CLI as "ooo mcp serve"
    participant Adapter as "MCPServerAdapter"
    participant ES as "EventStore"
    participant Server as "FastMCP Server"
    
    CLI->>ES: "EventStore(db_path).initialize()"
    CLI->>Adapter: "create_ouroboros_server()"
    Adapter->>Adapter: "register_tool(handler)"
    Adapter->>Server: "run(transport)"
    Server-->>CLI: "JSON-RPC Stream"
```

**Sources:** [src/ouroboros/cli/commands/mcp.py:183-228](), [src/ouroboros/mcp/server/adapter.py:1-40]()

---

## Tool Handler Implementation

Ouroboros uses a decentralized handler pattern. Each tool is defined by a class implementing the `ToolHandler` protocol, which requires a `definition` property and an async `handle()` method. [src/ouroboros/mcp/server/protocol.py:27-27]()

### Signature Synthesis and Parameter Sanitization

FastMCP infers JSON schema from function signatures. Ouroboros dynamically synthesizes these signatures to ensure clients can send flat argument dicts.

| Component | Role | Code Reference |
|:---|:---|:---|
| `_TOOL_TYPE_MAP` | Maps MCP types (string, integer) to Python types. | [src/ouroboros/mcp/server/adapter.py:154-162]() |
| `_to_safe_signature_name` | Sanitizes parameter names (e.g., `file-path` to `file_path`) and avoids Python keywords (e.g., `class` to `_class`). | [src/ouroboros/mcp/server/adapter.py:179-194]() |
| `_build_tool_signature_with_aliases` | Constructs an `inspect.Signature` and a mapping from sanitized names back to original MCP parameter names. | [src/ouroboros/mcp/server/adapter.py:196-209]() |

### Subagent Dispatch Pattern

For handlers requiring LLM capabilities (like `QAHandler` or `InterviewHandler`), Ouroboros uses a **Subagent Dispatch** pattern when running in `plugin` mode. Instead of calling an LLM directly, the handler returns a `_subagent` payload in the result metadata, instructing the host client (like Claude Code) to perform the LLM call. [tests/unit/mcp/tools/test_handler_subagent_wiring.py:3-9](), [src/ouroboros/mcp/tools/authoring_handlers.py:44-50]()

**Sources:** [src/ouroboros/mcp/server/adapter.py:154-209](), [tests/unit/mcp/tools/test_handler_subagent_wiring.py:41-61]()

---

## Authoring and PM Tools

The authoring phase is handled by specialized handlers that manage the transition from natural language requirements to executable specifications.

### Interview and Seed Generation

- **`InterviewHandler`**: Manages interactive requirement-clarification sessions. It tracks `InterviewState` and uses `AmbiguityScorer` to determine when requirements are sufficiently "crystallized" (typically a score ≤ 0.2). [src/ouroboros/mcp/tools/authoring_handlers.py:31-37](), [src/ouroboros/mcp/tools/authoring_handlers.py:151-176]()
- **`GenerateSeedHandler`**: Converts completed interview sessions into immutable YAML Seeds. It enforces "client gates" (like `restate_goal_approved`) to ensure human alignment before generation. [src/ouroboros/mcp/tools/authoring_handlers.py:83-117](), [src/ouroboros/mcp/tools/authoring_handlers.py:38-38]()

### PM Interviewing

The `PMInterviewHandler` mirrors the standard interview pattern but is optimized for product management tasks. It wraps the `PMInterviewEngine` and provides specific metadata persistence for "decide-later" items and codebase context. [src/ouroboros/mcp/tools/pm_handler.py:1-17](), [src/ouroboros/mcp/tools/pm_handler.py:78-129]()

**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:1-50](), [src/ouroboros/mcp/tools/pm_handler.py:1-148]()

---

## Execution and Job Management

Execution tools manage the lifecycle of long-running orchestrator tasks.

### `ExecuteSeedHandler`

Bridges MCP requests to the `OrchestratorRunner`. It supports both inline `seed_content` and file-based `seed_path`. [tests/unit/mcp/tools/test_definitions.py:82-98]()

1. **Context Discovery**: It determines the correct working directory by looking for `primary` brownfield references in the seed or environment. [tests/unit/mcp/server/test_adapter.py:124-134]()
2. **Resume Support**: The handler can restore session contracts (like `fat_harness_mode`) from the `SessionTracker` during resume operations. [tests/unit/mcp/tools/test_definitions.py:126-139]()

### Job Control

For long-running executions, Ouroboros provides a suite of job management tools:
- **`JobStatusHandler`**: Polls the status of a background execution. [src/ouroboros/mcp/tools/definitions.py:157-159]()
- **`JobWaitHandler`**: Blocks until a job completes or times out. [src/ouroboros/mcp/tools/definitions.py:162-164]()
- **`CancelJobHandler`**: Terminates a running execution job. [src/ouroboros/mcp/tools/definitions.py:177-179]()

**Sources:** [src/ouroboros/mcp/tools/definitions.py:44-54](), [tests/unit/mcp/tools/test_definitions.py:74-115]()

---

## Security and Control Bus

### Security Layer

The `SecurityLayer` provides a middleware-like wrapper around tool execution, enforcing authentication and usage quotas. [src/ouroboros/mcp/server/security.py:28-28]()

- **Rate Limiting**: Implements a Token Bucket algorithm to prevent resource exhaustion, tracking requests per client. [src/ouroboros/mcp/server/security.py:116-162]()
- **Safe CWD**: The `_safe_cwd()` helper ensures the server doesn't attempt to operate in non-writable roots like `/` when spawned by certain launchers. [src/ouroboros/mcp/server/adapter.py:56-66]()

### In-Process Control Bus

The `ControlBus` is a reactive surface exposed via `AgentRuntimeContext`. It allows components to subscribe to `control.directive.emitted` events, enabling concurrent, non-blocking delivery of system directives within a session. [src/ouroboros/orchestrator/control_bus.py:1-32](), [src/ouroboros/orchestrator/control_bus.py:83-89]()

**Sources:** [src/ouroboros/mcp/server/security.py:1-162](), [src/ouroboros/orchestrator/control_bus.py:1-123]()

---

# Page: TUI Monitoring

# TUI Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ouroboros-tui/src/db.rs](crates/ouroboros-tui/src/db.rs)
- [crates/ouroboros-tui/src/main.rs](crates/ouroboros-tui/src/main.rs)
- [crates/ouroboros-tui/src/mock.rs](crates/ouroboros-tui/src/mock.rs)
- [crates/ouroboros-tui/src/state.rs](crates/ouroboros-tui/src/state.rs)
- [crates/ouroboros-tui/src/views/dashboard.rs](crates/ouroboros-tui/src/views/dashboard.rs)
- [crates/ouroboros-tui/src/views/execution.rs](crates/ouroboros-tui/src/views/execution.rs)
- [crates/ouroboros-tui/src/views/lineage.rs](crates/ouroboros-tui/src/views/lineage.rs)
- [crates/ouroboros-tui/src/views/logs.rs](crates/ouroboros-tui/src/views/logs.rs)
- [crates/ouroboros-tui/src/views/mod.rs](crates/ouroboros-tui/src/views/mod.rs)
- [crates/ouroboros-tui/src/views/session_selector.rs](crates/ouroboros-tui/src/views/session_selector.rs)
- [src/ouroboros/mcp/tools/ac_tree_hud_handler.py](src/ouroboros/mcp/tools/ac_tree_hud_handler.py)
- [src/ouroboros/orchestrator/events.py](src/ouroboros/orchestrator/events.py)
- [src/ouroboros/tui/app.py](src/ouroboros/tui/app.py)
- [src/ouroboros/tui/events.py](src/ouroboros/tui/events.py)
- [src/ouroboros/tui/screens/dashboard_v3.py](src/ouroboros/tui/screens/dashboard_v3.py)
- [src/ouroboros/tui/screens/lineage_detail.py](src/ouroboros/tui/screens/lineage_detail.py)
- [src/ouroboros/tui/screens/lineage_selector.py](src/ouroboros/tui/screens/lineage_selector.py)
- [src/ouroboros/tui/widgets/lineage_tree.py](src/ouroboros/tui/widgets/lineage_tree.py)
- [tests/unit/mcp/tools/test_ac_tree_hud_handler.py](tests/unit/mcp/tools/test_ac_tree_hud_handler.py)
- [tests/unit/orchestrator/test_events.py](tests/unit/orchestrator/test_events.py)
- [tests/unit/test_evolve_rewind.py](tests/unit/test_evolve_rewind.py)
- [tests/unit/test_projector_rewind.py](tests/unit/test_projector_rewind.py)
- [tests/unit/test_ralph_rewind.py](tests/unit/test_ralph_rewind.py)
- [tests/unit/tui/test_app.py](tests/unit/tui/test_app.py)
- [tests/unit/tui/test_events.py](tests/unit/tui/test_events.py)
- [tests/unit/tui/test_lineage_viewer.py](tests/unit/tui/test_lineage_viewer.py)

</details>



The TUI (Terminal User Interface) provides real-time visual monitoring of Ouroboros workflow executions. It displays live updates of session progress, acceptance criteria trees, drift metrics, cost tracking, and event timelines by polling the `EventStore` database. The TUI allows you to monitor workflows while they execute, providing deep visibility into the agent's thinking and tool usage.

For information about the EventStore architecture that powers TUI updates, see [Event Store and Persistence](). For information about launching workflows that the TUI monitors, see [ooo run]().

---

## Architecture Overview

The TUI monitoring system consists of dual implementations (Rust and Python) that both read from the same SQLite-backed EventStore using an incremental polling pattern.

```mermaid
graph TB
    subgraph "Workflow Execution (Python)"
        Runner["OrchestratorRunner"]
        Eval["EvaluationPipeline"]
        Evol["EvolutionaryLoop"]
    end
    
    subgraph "Persistence Layer"
        ES[("EventStore<br/>SQLite DB<br/>~/.ouroboros/ouroboros.db")]
        Schema["events table<br/>aggregate_type/id<br/>event_type<br/>timestamp<br/>payload (JSON)"]
    end
    
    subgraph "TUI Implementations"
        RustTUI["ouroboros-tui<br/>(Rust binary)<br/>slt framework"]
        PyTUI["OuroborosTUI<br/>(Python)<br/>Textual framework"]
    end
    
    subgraph "Polling Mechanism"
        Poll["Poll Loop<br/>Every 0.5s"]
        Cursor["last_seen_id<br/>incremental cursor"]
    end
    
    subgraph "UI Rendering"
        Screens["Screens:<br/>DashboardScreenV3<br/>ExecutionScreen<br/>LogsScreen<br/>DebugScreen<br/>LineageDetailScreen<br/>SessionSelectorScreen"]
        State["TUIState / AppState<br/>ac_tree<br/>drift/cost metrics<br/>tool history<br/>logs"]
    end
    
    Runner --> ES
    Eval --> ES
    Evol --> ES
    ES --> Schema
    
    RustTUI --> Poll
    PyTUI --> Poll
    Poll --> Cursor
    Cursor --> ES
    ES --> State
    State --> Screens
```
**Sources:** [src/ouroboros/tui/app.py:1-8](), [crates/ouroboros-tui/src/main.rs:50-154](), [crates/ouroboros-tui/src/db.rs:26-30]()

---

## Dual Implementation Strategy

Ouroboros provides two TUI implementations that share the same data source and UI design. While they use different languages and frameworks, they adhere to the same visual patterns and polling logic.

### Implementation Comparison

| Aspect | Rust (`ouroboros-tui`) | Python (`OuroborosTUI`) |
|--------|------------------------|-------------------------|
| **Framework** | `slt` (Simple Layered TUI) | `textual` |
| **File Path** | `crates/ouroboros-tui/src/main.rs` | `src/ouroboros/tui/app.py` |
| **DB Access** | Direct SQLite via `rusqlite` | Python `EventStore` API |
| **Polling** | Sync loop (every 30 frames) | Async `_subscribe_to_events` |
| **Cursor** | `last_seen_id` (String UUID) | `_last_row_id` (Integer) |
| **Theme** | Rose Pine Iris/Gold [crates/ouroboros-tui/src/main.rs:12-30]() | Standard Textual palette |

**Sources:** [crates/ouroboros-tui/src/main.rs:12-30](), [src/ouroboros/tui/app.py:202-231](), [src/ouroboros/tui/app.py:17-45](), [crates/ouroboros-tui/src/db.rs:26-30]()

---

## Data Pipeline and State Mapping

The TUI transforms raw database events into structured application state. In the Python implementation, the `OuroborosTUI` class manages a `TUIState` object which is updated as events arrive.

### Event-to-Message Flow (Python)
In the Python implementation, the background subscription task fetches events and converts them into Textual `Message` types to update the UI components via `create_message_from_event` [src/ouroboros/tui/events.py:35]().

```mermaid
graph LR
    subgraph "Data Source"
        ES["EventStore"]
    end
    
    subgraph "Processing Loop"
        Sub["_subscribe_to_events()"]
        Map["create_message_from_event()"]
    end
    
    subgraph "UI Messaging"
        Msg1["PhaseChanged"]
        Msg2["ACUpdated"]
        Msg3["DriftUpdated"]
        Msg4["CostUpdated"]
    end
    
    ES -->|poll 0.5s| Sub
    Sub --> Map
    Map --> Msg1
    Map --> Msg2
    Map --> Msg3
    Map --> Msg4
```
**Sources:** [src/ouroboros/tui/events.py:1-16](), [src/ouroboros/tui/events.py:35-36](), [src/ouroboros/tui/app.py:202-208]()

### Key State Components
The `AppState` (Rust) and `TUIState` (Python) track metrics and tree structures:
- **AC Tree:** Hierarchical structure of Acceptance Criteria nodes managed in `TUIState.ac_tree` [src/ouroboros/tui/events.py:231]().
- **Drift Metrics:** Tracking Goal, Constraint, and Ontology drift via `DriftUpdated` messages [src/ouroboros/tui/events.py:99-118]().
- **Cost Metrics:** Token usage and estimated USD cost via `CostUpdated` messages [src/ouroboros/tui/events.py:139-155]().
- **Tool History:** Records of tool calls and completions tracked via `ToolCallStarted` and `ToolCallCompleted` [src/ouroboros/tui/events.py:31-32]().

---

## Monitoring Screens

The TUI provides several specialized screens for different aspects of the workflow.

### 1. Dashboard (Key: 1)
The primary monitoring view featuring a "Double Diamond" phase bar and an AC Execution Tree.
- **Phase Bar:** `DoubleDiamondBar` shows progress through Discover, Define, Design, and Deliver phases [src/ouroboros/tui/screens/dashboard_v3.py:93-112]().
- **AC Tree:** Hierarchical view of requirements. Icons indicate status: `○` (Pending), `⊘` (Blocked), `◐` (Executing), `●` (Completed), `✖` (Failed) [src/ouroboros/tui/screens/dashboard_v3.py:69-80]().
- **Node Detail:** `NodeDetailPanel` shows the full content and active tool usage for the selected AC [src/ouroboros/tui/screens/dashboard_v3.py:159-163]().

### 2. Execution (Key: 2)
Provides a detailed timeline of events and tool calls.
- **Event Timeline:** A chronological list of all execution events, handled by `ExecutionScreen` [src/ouroboros/tui/app.py:40]().
- **Tool Tracking:** Displays active tool calls and their durations via `ToolCallStarted` and `ToolCallCompleted` messages [src/ouroboros/tui/events.py:31-32]().

### 3. Logs (Key: 3 / L)
A filterable log viewer for system-level messages.
- **Severity Levels:** INFO, WARNING, ERROR, DEBUG [src/ouroboros/tui/events.py:171-180]().
- **Log Routing:** Events are dispatched as `LogMessage` objects and stored in `TUIState.logs` [src/ouroboros/tui/events.py:171-189](), [src/ouroboros/tui/events.py:232]().

### 4. Session Selector (Key: S)
Allows users to browse and switch between historical execution sessions stored in the database.
- **Session Metadata:** Displays the goal, start time, and status for each session [crates/ouroboros-tui/src/main.rs:105-146]().
- **Data Loading:** `read_events_for_session` performs a scoped read of events for a specific `session_aggregate_id` and its associated `execution_id` [crates/ouroboros-tui/src/db.rs:121-137]().

### 5. Lineage (Key: E)
Monitors the evolutionary loop across generations.
- **Generation Tracking:** The `LineageDetailScreen` and `LineageSelectorScreen` show evolutionary history [src/ouroboros/tui/app.py:41-44]().

**Sources:** [src/ouroboros/tui/app.py:37-45](), [src/ouroboros/tui/screens/dashboard_v3.py:1-25](), [crates/ouroboros-tui/src/db.rs:121-137]()

---

## Polling and Persistence Logic

The TUI uses an incremental fetching strategy to minimize database overhead.

### Rust Incremental Polling
The Rust implementation tracks `last_seen_id` (the UUID of the event) and uses a subquery to find events with a later timestamp.

```rust
// crates/ouroboros-tui/src/db.rs:72-88
pub fn read_new_events(&mut self) -> Vec<EventRow> {
    let last_id = match &self.last_seen_id {
        Some(id) => id.clone(),
        None => return self.read_all_events(),
    };

    let mut stmt = match self.conn.prepare(
        "SELECT id, aggregate_type, aggregate_id, event_type, payload, timestamp \
         FROM events WHERE timestamp > (SELECT timestamp FROM events WHERE id = ?1) \
         ORDER BY timestamp ASC",
    ) { ... };
    // ...
}
```

**Sources:** [crates/ouroboros-tui/src/db.rs:72-110]()

---

## Visual Summary of TUI Entities

The following diagram maps UI concepts to the specific code entities that handle them.

```mermaid
graph TD
    subgraph "UI Element"
        PhaseBar["DoubleDiamondBar"]
        Tree["AC Execution Tree"]
        Timeline["ExecutionScreen"]
        Selector["SessionSelectorScreen"]
    end

    subgraph "Code Entity"
        P_State["TUIState.current_phase"]
        T_Node["ACUpdated.ac_id"]
        E_Row["EventRow"]
        S_Row["SessionRow"]
    end

    subgraph "Event Source"
        E_Phase["PhaseChanged"]
        E_Prog["WorkflowProgressUpdated"]
        E_Tool["ToolCallStarted"]
        E_Sess["orchestrator.session.started"]
    end

    PhaseBar --- P_State
    Tree --- T_Node
    Timeline --- E_Row
    Selector --- S_Row

    E_Phase --> P_State
    E_Prog --> T_Node
    E_Tool --> E_Row
    E_Sess --> S_Row
```
**Sources:** [src/ouroboros/tui/screens/dashboard_v3.py:93-112](), [src/ouroboros/tui/events.py:207-226](), [crates/ouroboros-tui/src/db.rs:9-24](), [src/ouroboros/tui/events.py:67-96](), [src/ouroboros/orchestrator/events.py:30-57]()

---

## MCP HUD Handler
For environments without a terminal (like Codex or Claude Desktop), the `ACTreeHUDHandler` provides a render-ready Markdown snapshot of the AC tree. This is particularly useful for live execution monitoring when the full Textual TUI is unavailable.

- **Status Mapping:** Maps execution states to compact glyphs (`●`, `◐`, `○`) using `_STATUS_ICONS` [src/ouroboros/mcp/tools/ac_tree_hud_handler.py:52-60]().
- **Activity Hinting:** `_extract_tool_input_path_hint` extracts path hints (e.g., `file_path`, `target`) to show exactly what the agent is currently working on in the HUD [src/ouroboros/mcp/tools/ac_tree_hud_handler.py:149-159]().
- **Verbosity Levels:** Supports different views including `tree` (default), `compact`, and `summary` [src/ouroboros/mcp/tools/ac_tree_hud_handler.py:68-77]().

**Sources:** [src/ouroboros/mcp/tools/ac_tree_hud_handler.py:1-25](), [src/ouroboros/mcp/tools/ac_tree_hud_handler.py:149-159](), [src/ouroboros/mcp/tools/ac_tree_hud_handler.py:68-77]()

---

# Page: Workflows and Patterns

# Workflows and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/auto/SKILL.md](skills/auto/SKILL.md)
- [src/ouroboros/auto/__init__.py](src/ouroboros/auto/__init__.py)
- [src/ouroboros/auto/adapters.py](src/ouroboros/auto/adapters.py)
- [src/ouroboros/auto/checkpoint_commits.py](src/ouroboros/auto/checkpoint_commits.py)
- [src/ouroboros/auto/domain_profile.py](src/ouroboros/auto/domain_profile.py)
- [src/ouroboros/auto/interview_driver.py](src/ouroboros/auto/interview_driver.py)
- [src/ouroboros/auto/pipeline.py](src/ouroboros/auto/pipeline.py)
- [src/ouroboros/auto/policies.py](src/ouroboros/auto/policies.py)
- [src/ouroboros/auto/profiles/__init__.py](src/ouroboros/auto/profiles/__init__.py)
- [src/ouroboros/auto/profiles/coding.py](src/ouroboros/auto/profiles/coding.py)
- [src/ouroboros/auto/profiles/research.py](src/ouroboros/auto/profiles/research.py)
- [src/ouroboros/auto/state.py](src/ouroboros/auto/state.py)
- [src/ouroboros/auto/worktree.py](src/ouroboros/auto/worktree.py)
- [src/ouroboros/cli/commands/auto.py](src/ouroboros/cli/commands/auto.py)
- [src/ouroboros/cli/commands/codex.py](src/ouroboros/cli/commands/codex.py)
- [src/ouroboros/codex/ouroboros.md](src/ouroboros/codex/ouroboros.md)
- [src/ouroboros/mcp/tools/auto_handler.py](src/ouroboros/mcp/tools/auto_handler.py)
- [tests/integration/auto/__init__.py](tests/integration/auto/__init__.py)
- [tests/integration/auto/test_dispatch_to_seed_e2e.py](tests/integration/auto/test_dispatch_to_seed_e2e.py)
- [tests/integration/auto/test_domain_profile_plurality.py](tests/integration/auto/test_domain_profile_plurality.py)
- [tests/unit/auto/test_domain_profile_coding_parity.py](tests/unit/auto/test_domain_profile_coding_parity.py)
- [tests/unit/auto/test_domain_profile_contracts.py](tests/unit/auto/test_domain_profile_contracts.py)
- [tests/unit/auto/test_interview_pipeline.py](tests/unit/auto/test_interview_pipeline.py)
- [tests/unit/auto/test_pipeline_defaulted_sections_surface.py](tests/unit/auto/test_pipeline_defaulted_sections_surface.py)
- [tests/unit/auto/test_pipeline_evaluate.py](tests/unit/auto/test_pipeline_evaluate.py)
- [tests/unit/auto/test_pipeline_ralph_handoff.py](tests/unit/auto/test_pipeline_ralph_handoff.py)
- [tests/unit/auto/test_research_profile.py](tests/unit/auto/test_research_profile.py)
- [tests/unit/auto/test_safe_default_observability.py](tests/unit/auto/test_safe_default_observability.py)
- [tests/unit/auto/test_surface.py](tests/unit/auto/test_surface.py)
- [tests/unit/cli/test_auto_command.py](tests/unit/cli/test_auto_command.py)
- [tests/unit/cli/test_auto_domain_activation.py](tests/unit/cli/test_auto_domain_activation.py)
- [tests/unit/cli/test_codex_command.py](tests/unit/cli/test_codex_command.py)
- [tests/unit/router/test_packaged_auto_dispatch.py](tests/unit/router/test_packaged_auto_dispatch.py)
- [tests/unit/test_codex_artifacts.py](tests/unit/test_codex_artifacts.py)
- [tests/unit/test_detached_auto_docs.py](tests/unit/test_detached_auto_docs.py)

</details>



This page describes common workflow patterns for using Ouroboros, including when to use each pattern, how commands compose, and concrete examples of end-to-end execution flows. For detailed command reference, see [Command Overview](). For architectural details about how workflows are implemented, see [Core Components]().

---

## Workflow Categories

Ouroboros supports six primary workflow patterns, each optimized for different development scenarios:

| Workflow Pattern | Use Case | Entry Point | Termination | Typical Duration |
|:-----------------|:---------|:------------|:------------|:-----------------|
| **Auto Pipeline** | Hands-off, quality-gated automation | `ooo auto` | After A-grade execution | 5-20 minutes |
| **Linear** | Greenfield projects with clear requirements | `ooo interview` | After `ooo evaluate` pass | 5-15 minutes |
| **Evolutionary** | Complex projects requiring iterative refinement | `ooo evolve` | Ontology convergence | 15-60 minutes |
| **Brownfield** | Extending existing codebases | `ooo interview` | After `ooo evaluate` pass | 10-30 minutes |
| **Persistent** | Mission-critical tasks requiring completion | `ooo ralph` | QA pass + evaluation pass | Until complete |
| **Domain-Specific**| Research or specialized tasks | `ooo auto --domain` | Domain-specific verification | Variable |

**Sources:** [src/ouroboros/auto/pipeline.py:53-63](), [src/ouroboros/cli/commands/auto.py:105-158](), [src/ouroboros/auto/state.py:21-55]()

---

## Pattern 1: The Auto Pipeline (`ooo auto`)

The `ooo auto` command provides a bounded, full-quality supervisor that manages the transition from a goal to an A-grade gated execution. It automates the handoff between the interview engine, seed generation, and execution runners.

### Auto Pipeline Logic Space to Code Entity Space

The `AutoHandler` [src/ouroboros/mcp/tools/auto_handler.py:101]() serves as the MCP entry point, orchestrating the `AutoPipeline` [src/ouroboros/auto/pipeline.py:48]() and its associated state.

```mermaid
graph TD
    UserGoal["User Goal"]
    AutoCmd["ooo auto (cli/commands/auto.py)"]
    Pipeline["AutoPipeline (auto/pipeline.py)"]
    State["AutoPipelineState (auto/state.py)"]
    
    subgraph "Phase: INTERVIEW"
        Driver["AutoInterviewDriver (auto/interview_driver.py)"]
        Backend["HandlerInterviewBackend (auto/adapters.py)"]
        IntHandler["InterviewHandler (mcp/tools/authoring_handlers.py)"]
    end
    
    subgraph "Phase: SEED_GENERATION & REVIEW"
        SeedGen["HandlerSeedGenerator (auto/adapters.py)"]
        Reviewer["SeedReviewer (auto/seed_reviewer.py)"]
        Repairer["SeedRepairer (auto/seed_repairer.py)"]
    end
    
    subgraph "Phase: RUN & RALPH_HANDOFF"
        RunStart["HandlerRunStarter (auto/adapters.py)"]
        Ralph["HandlerRalphStarter (auto/adapters.py)"]
    end

    UserGoal --> AutoCmd
    AutoCmd --> Pipeline
    Pipeline --> State
    Pipeline --> Driver
    Driver --> Backend
    Backend --> IntHandler
    Pipeline --> SeedGen
    Pipeline --> Reviewer
    Reviewer --> Repairer
    Pipeline --> RunStart
    Pipeline --> Ralph
```

**Sources:** [src/ouroboros/auto/pipeline.py:48-63](), [src/ouroboros/auto/adapters.py:111-165](), [src/ouroboros/cli/commands/auto.py:105-158](), [src/ouroboros/mcp/tools/auto_handler.py:101-116]()

### Execution Flow
1.  **Interview**: Conducts Socratic rounds using `AutoInterviewDriver` [src/ouroboros/auto/interview_driver.py:10](). It uses an ambiguity threshold (default 0.20) to determine when the interview is sufficient [src/ouroboros/auto/interview_driver.py:120]().
2.  **Seed Creation**: Generates a `Seed` [src/ouroboros/core/seed.py:21]() using `HandlerSeedGenerator` [src/ouroboros/auto/adapters.py:25]() and validates it against the `A-grade` gate [src/ouroboros/auto/grading.py:24]().
3.  **Repair Loop**: If the Seed is sub-par, `SeedRepairer` [src/ouroboros/auto/seed_repairer.py:51]() attempts to fix it up to `max_repair_rounds` (default 5) [src/ouroboros/cli/commands/auto.py:138-149]().
4.  **Execution Handoff**: Dispatches to the runtime backend via `HandlerRunStarter` [src/ouroboros/auto/adapters.py:24]().
5.  **Ralph Integration**: For complex evolutions, the pipeline chains to `RALPH_HANDOFF` [src/ouroboros/auto/state.py:30]() and waits for terminal statuses from the evolutionary loop [src/ouroboros/auto/pipeline.py:43]().

**Sources:** [src/ouroboros/auto/pipeline.py:154-172](), [src/ouroboros/cli/commands/auto.py:105-158](), [src/ouroboros/auto/interview_driver.py:120-130]()

---

## Pattern 2: Domain Profiles (Coding vs. Research)

Ouroboros uses `DomainProfile` to specialize behavior for different task types. This moves domain knowledge (like what makes an Acceptance Criterion "verifiable") out of core logic.

### Domain Activation Diagram

```mermaid
graph LR
    CWD["Working Directory (Path)"]
    Registry["DEFAULT_REGISTRY (auto/domain_profile.py)"]
    Detector["derive_domain_from_ledger() (auto/domain_inference.py)"]
    Coding["'coding' Profile (auto/profiles/coding.py)"]
    Research["'research' Profile (auto/profiles/research.py)"]
    
    CWD --> Registry
    Registry --> Detector
    Detector -->|"Inferred"| Coding
    Detector -->|"Inferred"| Research
    
    Coding -->|"apply_domain_policy_defaults()"| Context["AutoPolicy"]
```

**Sources:** [src/ouroboros/auto/domain_profile.py:22-33](), [src/ouroboros/auto/profiles/coding.py:1-19](), [src/ouroboros/auto/domain_inference.py:21]()

### Supported Profiles
*   **Coding**: Optimized for software development. Registers verifiable predicates for technical tasks [src/ouroboros/auto/profiles/coding.py:1-19]().
*   **Research**: Optimized for literature surveys and data analysis [src/ouroboros/auto/profiles/research.py:1-10]().

**Sources:** [src/ouroboros/auto/domain_profile.py:22-33](), [src/ouroboros/auto/profiles/coding.py:1-19](), [src/ouroboros/auto/profiles/research.py:1-10]()

---

## Pattern 3: Recovery and Lateral Thinking

When the pipeline is blocked (e.g., QA fails repeatedly), Ouroboros enters a recovery loop using the `UNSTUCK_LATERAL` phase [src/ouroboros/auto/state.py:32]().

### The EVALUATE → UNSTUCK_LATERAL Loop
1.  **Failure Detection**: `MAX_EVALUATE_ROUNDS` (default 3) is reached without success [src/ouroboros/auto/state.py:154]().
2.  **Persona Selection**: `select_persona_for_qa_failure` chooses a `ThinkingPersona` (e.g., hacker, architect, researcher, simplifier, contrarian) [src/ouroboros/auto/state.py:167-169]().
3.  **Lateral Advice**: The `HandlerLateralThinker` [src/ouroboros/auto/adapters.py:21]() provides advisory feedback to break the stagnation.
4.  **Human Intervention**: If lateral recovery fails, the pipeline transitions to `BLOCKED` [src/ouroboros/auto/state.py:54](), presenting the user with functional choices: re-interview or abandon [src/ouroboros/auto/pipeline.py:101-104]().

**Sources:** [src/ouroboros/auto/state.py:21-55](), [src/ouroboros/auto/pipeline.py:101-104](), [src/ouroboros/auto/state.py:154-172]()

---

## Pattern 4: Persistent Execution (Ralph Mode)

The `ooo ralph` workflow (and `ralph_handoff` in auto) handles long-running evolutionary cycles until the product is complete.

### Ralph Handoff Logic
*   **Stop Reasons**: Maps Ralph's terminal reasons (e.g., `wall_clock_exhausted`, `oscillation_detected`) to recoverable `BLOCKED` auto phases [src/ouroboros/auto/pipeline.py:25]().
*   **Deadlines**: Enforces a top-level `DEFAULT_PIPELINE_TIMEOUT_SECONDS` (default 7200s/2h) across the entire chain [src/ouroboros/auto/state.py:174-179]().
*   **Idempotency**: Uses an `idempotency_key` (populated from `auto_session_id`) to ensure that retrying a run-start does not create duplicate executions [src/ouroboros/auto/pipeline.py:169-172]().

**Sources:** [src/ouroboros/auto/pipeline.py:25-33](), [src/ouroboros/auto/state.py:174-179](), [src/ouroboros/auto/pipeline.py:169-172]()

---

## Workflow Decision Matrix

| Requirement | Recommended Pattern | Key Flags |
|:------------|:-------------------|:----------|
| "Build X" (Hands-off) | `ooo auto` | `goal` |
| "Build X" (Iterative/Deep) | `ooo auto --complete-product` | `--complete-product` |
| "Analyze this repo" | `ooo auto` (Research) | `--runtime` |
| Resume failed task | `ooo auto --resume` | `--resume <id>` |
| Stop at specification | `ooo auto --skip-run` | `--skip-run` |
| Debug a stuck session | `ooo auto --status` | `--resume <id> --status` |

**Sources:** [src/ouroboros/cli/commands/auto.py:106-184](), [src/ouroboros/auto/state.py:21-55](), [tests/unit/auto/test_surface.py:96-101]()

---

# Page: PM Interview and PRD Generation

# PM Interview and PRD Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/pm/SKILL.md](skills/pm/SKILL.md)
- [src/ouroboros/bigbang/pm_completion.py](src/ouroboros/bigbang/pm_completion.py)
- [src/ouroboros/bigbang/pm_document.py](src/ouroboros/bigbang/pm_document.py)
- [src/ouroboros/bigbang/pm_interview.py](src/ouroboros/bigbang/pm_interview.py)
- [src/ouroboros/bigbang/pm_seed.py](src/ouroboros/bigbang/pm_seed.py)
- [src/ouroboros/bigbang/question_classifier.py](src/ouroboros/bigbang/question_classifier.py)
- [src/ouroboros/cli/commands/pm.py](src/ouroboros/cli/commands/pm.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/bigbang/test_decide_later_items.py](tests/unit/bigbang/test_decide_later_items.py)
- [tests/unit/bigbang/test_pm_document_generator.py](tests/unit/bigbang/test_pm_document_generator.py)
- [tests/unit/bigbang/test_pm_document_writer.py](tests/unit/bigbang/test_pm_document_writer.py)
- [tests/unit/bigbang/test_pm_interview.py](tests/unit/bigbang/test_pm_interview.py)
- [tests/unit/bigbang/test_pm_interview_brownfield_db.py](tests/unit/bigbang/test_pm_interview_brownfield_db.py)
- [tests/unit/bigbang/test_pm_seed_ac12.py](tests/unit/bigbang/test_pm_seed_ac12.py)
- [tests/unit/bigbang/test_question_classifier.py](tests/unit/bigbang/test_question_classifier.py)
- [tests/unit/cli/test_pm.py](tests/unit/cli/test_pm.py)
- [tests/unit/cli/test_pm_interactive_logging.py](tests/unit/cli/test_pm_interactive_logging.py)
- [tests/unit/cli/test_pm_runtime_adapter.py](tests/unit/cli/test_pm_runtime_adapter.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_pm_handler.py](tests/unit/mcp/tools/test_pm_handler.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/providers/test_gemini_cli_adapter.py](tests/unit/providers/test_gemini_cli_adapter.py)

</details>



The Ouroboros PM system provides a specialized workflow for Product Managers to define product requirements through a guided, Socratic interview process. Unlike the standard engineering interview, the PM interview automatically classifies questions to shield users from technical implementation details, focuses on user stories and success criteria, and explicitly manages uncertainty through a "decide-later" flow.

## Overview and Implementation

The PM interview logic is implemented using a composition pattern where `PMInterviewEngine` wraps the standard `InterviewEngine` [src/ouroboros/bigbang/pm_interview.py:108-155](). This allows the PM system to leverage existing state management and persistence while adding a classification layer that intercepts and reframes questions.

### Data Flow and Classification

When a question is generated by the inner engine, the `PMInterviewEngine` passes it through a `QuestionClassifier` [src/ouroboros/bigbang/question_classifier.py:28-45](). The classifier assigns the question to one of four categories which dictates the UI behavior:

| Category | Action | Result |
| :--- | :--- | :--- |
| `PASSTHROUGH` | Presented as-is | Standard PM question (e.g., "Who is the target user?") |
| `REFRAMED` | Rewritten for PM | Technical question simplified (e.g., "Postgres or Mongo?" becomes "Do we need high-scale data?") |
| `DEFERRED` | Hidden from PM | Question is moved to `deferred_items` for the engineering phase [src/ouroboros/bigbang/pm_interview.py:162-162]() |
| `DECIDE_LATER` | Optional skip | User can explicitly defer the decision to a later date [src/ouroboros/bigbang/pm_interview.py:163-170]() |

**Sources:** [src/ouroboros/bigbang/pm_interview.py:108-176](), [src/ouroboros/mcp/tools/pm_handler.py:1-17]()

## System Architecture: PM Interview Flow

The following diagram illustrates the transition from the Natural Language Space (User Interaction) to the Code Entity Space (Implementation).

### Interview and Classification Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["PM User"]
        Response["User Response"]
        Question["PM-Friendly Question"]
    end

    subgraph "Code Entity Space (src/ouroboros/bigbang/)"
        PMIE["PMInterviewEngine"]
        IE["InterviewEngine"]
        QC["QuestionClassifier"]
        IS["InterviewState"]
    end

    subgraph "Persistence"
        DB["~/.ouroboros/data/pm_meta_{id}.json"]
    end

    User -->| "ooo pm" | PMIE
    PMIE -->| "generate_question" | IE
    IE -->| "raw_technical_q" | QC
    QC -->| "ClassificationResult" | PMIE
    PMIE -->| "reframed_q" | Question
    Question --> User
    User -->| "input" | Response
    Response --> PMIE
    PMIE -->| "record_response" | IE
    IE -->| "save_state" | IS
    PMIE -->| "save_pm_meta" | DB
```
**Sources:** [src/ouroboros/bigbang/pm_interview.py:108-155](), [src/ouroboros/mcp/tools/pm_handler.py:72-148](), [src/ouroboros/cli/commands/pm.py:81-178]()

## PRD Generation and Handoff

Once the interview reaches a sufficient ambiguity score (typically ≤ 0.2) or the user terminates the session, the system triggers the generation of two primary artifacts:

1.  **PMSeed**: A machine-readable JSON specification containing the goal, user stories, constraints, and decide-later items [src/ouroboros/bigbang/pm_seed.py:39-103]().
2.  **PM Document (PRD)**: A human-readable Markdown file (`pm.md`) generated via `save_pm_document` [src/ouroboros/bigbang/pm_document.py:38-38]().

### The Decide-Later Flow

Uncertainty is treated as a first-class citizen. If a user chooses to "decide later" on a question, the `PMInterviewHandler` snapshots the state of the engine's `decide_later_items` list [src/ouroboros/mcp/tools/pm_handler.py:8-12](). These items are persisted in `pm_meta` and eventually surfaced in the PRD as explicit unresolved decisions [src/ouroboros/bigbang/pm_interview.py:163-170]().

### Handoff to Engineering

The final step in the PM workflow is generating the handoff command. The function `build_pm_dev_handoff_command` creates the exact `ooo interview` command needed for an engineer to take the PRD and begin the technical implementation phase [src/ouroboros/cli/commands/pm.py:31-31]().

## MCP Integration: PMHandler

The `PMInterviewHandler` adapts the engine for the Model Context Protocol (MCP), allowing tools like Claude Desktop to drive the PM interview.

```mermaid
graph LR
    subgraph "MCP Client"
        Claude["Claude / IDE"]
    end

    subgraph "MCPServer (src/ouroboros/mcp/)"
        Adapter["MCPServerAdapter"]
        PMH["PMInterviewHandler"]
    end

    subgraph "Core Logic"
        PMIE["PMInterviewEngine"]
    end

    Claude -->| "call_tool('pm_interview')" | Adapter
    Adapter -->| "handle()" | PMH
    PMH -->| "compute_diff" | PMIE
    PMH -->| "MCPToolResult + meta" | Adapter
    Adapter -->| "JSON Response" | Claude
```

### Key MCP Metadata
The `PMInterviewHandler` returns a `diff` in the tool metadata to inform the LLM about what was added during the turn:
*   `new_deferred`: Questions hidden from the PM but saved for dev.
*   `new_decide_later`: Items the PM explicitly opted to resolve later.
*   `deferred_count`: Total count of items awaiting the engineering phase.

**Sources:** [src/ouroboros/mcp/tools/pm_handler.py:1-62](), [src/ouroboros/mcp/server/adapter.py:1-43](), [src/ouroboros/bigbang/pm_completion.py:20-37]()

## Technical Reference

### Key Classes and Functions

| Entity | File Path | Role |
| :--- | :--- | :--- |
| `PMInterviewEngine` | `src/ouroboros/bigbang/pm_interview.py` | Orchestrates the PM-specific interview logic and composition. |
| `PMInterviewHandler` | `src/ouroboros/mcp/tools/pm_handler.py` | MCP tool wrapper providing diff computation and persistence. |
| `QuestionClassifier` | `src/ouroboros/bigbang/question_classifier.py` | Uses LLM to categorize questions into planning vs development. |
| `save_pm_document` | `src/ouroboros/bigbang/pm_document.py` | Renders the final `pm.md` PRD from the interview state. |
| `_save_pm_meta` | `src/ouroboros/mcp/tools/pm_handler.py` | Persists PM-specific state (deferred items, classifications) to disk. |

**Sources:** [src/ouroboros/bigbang/pm_interview.py:108-155](), [src/ouroboros/mcp/tools/pm_handler.py:78-148](), [src/ouroboros/bigbang/question_classifier.py:28-45]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributing/agent-os-kernel-terminology.md](docs/contributing/agent-os-kernel-terminology.md)
- [docs/events.md](docs/events.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [src/ouroboros/events/base.py](src/ouroboros/events/base.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [src/ouroboros/orchestrator/workflow_lifecycle.py](src/ouroboros/orchestrator/workflow_lifecycle.py)
- [tests/unit/events/test_base.py](tests/unit/events/test_base.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)
- [tests/unit/orchestrator/test_workflow_lifecycle.py](tests/unit/orchestrator/test_workflow_lifecycle.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_conformance.py](tests/unit/orchestrator/test_workflow_lifecycle_conformance.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_events.py](tests/unit/orchestrator/test_workflow_lifecycle_events.py)
- [tests/unit/orchestrator/workflow_ir_conformance_fixtures.py](tests/unit/orchestrator/workflow_ir_conformance_fixtures.py)
- [tests/unit/persistence/test_schema.py](tests/unit/persistence/test_schema.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [uv.lock](uv.lock)

</details>



This document provides a technical overview of Ouroboros' architecture, including its deployment model, core components, and design patterns. For detailed implementation documentation:
- System deployment and component relationships: [System Architecture Overview](#5.1)
- Deep dives into engines and runners: [Core Components](#5.2)
- Event sourcing patterns: [Data Flow and State Management](#5.3)
- Skill/agent loading mechanisms: [Plugin System](#5.4)
- LLM provider integration: [LLM Integration and Adapters](#5.5)

## Architectural Principles

Ouroboros is built on three foundational patterns:

**1. Event Sourcing**  
All state mutations emit events to an event store, enabling audit trails, time-travel debugging, and cross-session resumability. The system uses a dedicated `workflow_ir` aggregate type for durable lifecycle events [src/ouroboros/orchestrator/workflow_lifecycle.py:39-47]().

**2. Hexagonal Architecture**  
Core domain logic is isolated from external concerns. The system supports multiple runtime backends (Claude, Codex, OpenCode, Hermes, etc.) through a unified `AgentRuntime` interface and `AgentRuntime` implementations [src/ouroboros/orchestrator/runner.py:47-52]().

**3. Parallel Execution & Decomposition**  
Complex Acceptance Criteria (ACs) are decomposed into sub-ACs and executed in parallel using the `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:1-10](). This allows the system to scale execution horizontally across multiple Claude sessions while maintaining dependency safety.

**Sources**: [src/ouroboros/orchestrator/workflow_lifecycle.py:39-47](), [src/ouroboros/orchestrator/runner.py:47-52](), [src/ouroboros/orchestrator/parallel_executor.py:1-10]()

## System Topology

```mermaid
graph TB
    subgraph "User Layer"
        CLI["ouroboros CLI<br/>(Typer app)"]
        Claude["Claude Code<br/>(ooo commands)"]
        Kiro["Kiro CLI<br/>(ooo commands)"]
    end
    
    subgraph "Orchestration Layer"
        MCPServer["MCPServerAdapter<br/>(mcp package)"]
        OrchestratorRunner["OrchestratorRunner<br/>(Execution Lifecycle)"]
        ParallelExecutor["ParallelACExecutor<br/>(Parallel Sub-ACs)"]
    end
    
    subgraph "Domain Layer"
        InterviewEngine["InterviewEngine<br/>(Socratic/Ambiguity)"]
        EvolutionaryLoop["EvolutionaryLoop<br/>(Wonder/Reflect)"]
        DependencyAnalyzer["DependencyAnalyzer<br/>(AC Graph)"]
        Verifier["Verifier<br/>(AC Validation)"]
    end
    
    subgraph "Persistence Layer"
        EventStore["EventStore<br/>(SQLite/aiosqlite)"]
        CheckpointStore["CheckpointStore<br/>(State Persistence)"]
        WorkflowIR["Workflow IR<br/>(Lifecycle Events)"]
    end
    
    subgraph "Integration Layer"
        AgentRuntime["AgentRuntime<br/>(Interface)"]
        ClaudeAdapter["ClaudeCodeAdapter"]
        CopilotAdapter["CopilotRuntime"]
    end
    
    CLI --> MCPServer
    Claude --> MCPServer
    Kiro --> MCPServer
    
    MCPServer --> OrchestratorRunner
    OrchestratorRunner --> ParallelExecutor
    ParallelExecutor --> DependencyAnalyzer
    ParallelExecutor --> Verifier
    
    OrchestratorRunner --> EventStore
    OrchestratorRunner --> CheckpointStore
    EventStore --> WorkflowIR
    
    ParallelExecutor --> AgentRuntime
    AgentRuntime --> ClaudeAdapter
    AgentRuntime --> CopilotAdapter
```

**Component Responsibilities**

| Component | Purpose | Primary Entities |
|-----------|---------|-----------------|
| **OrchestratorRunner** | Manages the top-level execution lifecycle of a `Seed` | `OrchestratorRunner` [src/ouroboros/orchestrator/runner.py:14-18]() |
| **ParallelACExecutor** | Executes ACs in parallel based on dependency analysis | `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:13-26]() |
| **DependencyAnalyzer** | Analyzes AC dependencies to build execution levels | `DependencyGraph` [src/ouroboros/orchestrator/parallel_executor.py:123-126]() |
| **Workflow Lifecycle** | Tracks IR-level state transitions (PENDING, STARTED, etc.) | `WorkflowLifecycleEvent` [src/ouroboros/orchestrator/workflow_lifecycle.py:89-102]() |
| **Event Store** | Durable asynchronous event persistence | `EventStore` [src/ouroboros/orchestrator/runner.py:118-118]() |

**Sources**: [src/ouroboros/orchestrator/runner.py:14-118](), [src/ouroboros/orchestrator/parallel_executor.py:13-126](), [src/ouroboros/orchestrator/workflow_lifecycle.py:89-102]()

## Deployment Model

```mermaid
graph LR
    subgraph "Distribution"
        PyPI["PyPI<br/>ouroboros-ai"]
    end
    
    subgraph "Installation"
        InstallScript["install.sh<br/>(uv/pipx detection)"]
    end
    
    subgraph "Runtime Environment"
        PythonEnv["Python 3.12+"]
        MCPServer["MCP Server<br/>(FastMCP/mcp)"]
    end
    
    subgraph "Host Agents"
        ClaudeCode["Claude Code"]
        Codex["Codex CLI"]
        Copilot["GitHub Copilot CLI"]
    end
    
    PyPI --> InstallScript
    InstallScript --> PythonEnv
    PythonEnv --> MCPServer
    MCPServer --> ClaudeCode
    MCPServer --> Codex
    MCPServer --> Copilot
```

**Python Package** (`ouroboros-ai`)  
Requires Python 3.12+ [pyproject.toml:9-9](). Distribution is managed via `hatch` [pyproject.toml:36-38](). The installer `scripts/install.sh` automatically detects available runtimes and installs corresponding extras like `[claude]` or `[mcp]` [scripts/install.sh:197-204]().

**MCP Server Registration**  
The system acts as an MCP server. Registration occurs during `ouroboros setup`, which detects the host environment (e.g., Claude Code, Codex, or Copilot) and writes the appropriate configuration to the agent's plugin directory [README.md:115-116]().

**Sources**: [pyproject.toml:9-38](), [scripts/install.sh:197-204](), [README.md:115-116]()

## Core Component Mapping

This diagram bridges the high-level system functions with specific code entities responsible for them.

```mermaid
graph TB
    subgraph "System Function"
        F1["Seed Execution"]
        F2["Parallel Dispatch"]
        F3["AC Verification"]
        F4["State Recovery"]
    end
    
    subgraph "Code Entity (Entity Space)"
        E1["OrchestratorRunner"]
        E2["ParallelACExecutor"]
        E3["Verifier"]
        E4["CheckpointStore"]
    end
    
    subgraph "Data Structures"
        D1["Seed"]
        D2["ACExecutionResult"]
        D3["VerifierVerdict"]
        D4["WorkflowLifecycleEvent"]
    end
    
    F1 --> E1
    F2 --> E2
    F3 --> E3
    F4 --> E4
    
    E1 --> D1
    E2 --> D2
    E3 --> D3
    E1 --> D4
```

**Execution Orchestration**  
The `OrchestratorRunner` converts a `Seed` into a system prompt using `render_seed_contract_for_execution` [src/ouroboros/orchestrator/runner.py:38-42](). It delegates the heavy lifting of multi-AC execution to the `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:27-28]().

**Verification Pipeline**  
Every AC execution results in an `ACExecutionResult` [src/ouroboros/orchestrator/parallel_executor.py:97-97](). The `Verifier` then issues a `VerifierVerdict` to determine if the criteria were actually met [src/ouroboros/orchestrator/parallel_executor.py:112-117]().

**Sources**: [src/ouroboros/orchestrator/runner.py:38-42](), [src/ouroboros/orchestrator/parallel_executor.py:27-117]()

## Data Flow: Requirement to Verification

```mermaid
sequenceDiagram
    participant User
    participant Runner as OrchestratorRunner
    participant Parallel as ParallelACExecutor
    participant Verifier as Verifier
    participant ES as EventStore
    
    User->>Runner: execute_seed(seed)
    Runner->>ES: create_workflow_progress_event(STARTED)
    Runner->>Parallel: execute_parallel(plan)
    
    loop For each Dependency Level
        Parallel->>Parallel: Decompose AC into Sub-ACs
        Parallel->>ES: create_subtask_event(STARTED)
        Parallel->>Verifier: verify(evidence)
        Verifier-->>Parallel: VerifierVerdict(SUCCESS)
        Parallel->>ES: create_subtask_event(COMPLETED)
    end
    
    Parallel-->>Runner: ParallelExecutionResult
    Runner->>ES: create_session_completed_event()
    Runner-->>User: OrchestratorResult
```

**Event Sourcing and Replay**  
The `WorkflowLifecycleEvent` provides a replay-safe record of the execution [src/ouroboros/orchestrator/workflow_lifecycle.py:4-7](). It filters out "replay-unsafe" keys like API tokens or raw stderr to ensure the ledger can be shared or re-executed safely [src/ouroboros/orchestrator/workflow_lifecycle.py:49-71]().

**Persistence and Checkpoints**  
State is periodically saved to the `CheckpointStore` [src/ouroboros/orchestrator/runner.py:103-103](). This allows long-running loops like `ralph` to reconstruct state across process restarts [README.ko.md:193-195]().

**Sources**: [src/ouroboros/orchestrator/workflow_lifecycle.py:4-71](), [src/ouroboros/orchestrator/runner.py:103-103](), [README.ko.md:193-195]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributing/agent-os-kernel-terminology.md](docs/contributing/agent-os-kernel-terminology.md)
- [docs/events.md](docs/events.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/events/base.py](src/ouroboros/events/base.py)
- [src/ouroboros/orchestrator/workflow_lifecycle.py](src/ouroboros/orchestrator/workflow_lifecycle.py)
- [tests/unit/events/test_base.py](tests/unit/events/test_base.py)
- [tests/unit/orchestrator/test_workflow_lifecycle.py](tests/unit/orchestrator/test_workflow_lifecycle.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_conformance.py](tests/unit/orchestrator/test_workflow_lifecycle_conformance.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_events.py](tests/unit/orchestrator/test_workflow_lifecycle_events.py)
- [tests/unit/orchestrator/workflow_ir_conformance_fixtures.py](tests/unit/orchestrator/workflow_ir_conformance_fixtures.py)
- [tests/unit/persistence/test_schema.py](tests/unit/persistence/test_schema.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

Ouroboros is a specification-first workflow engine designed to sit between a user and an AI coding agent (e.g., Claude Code, Codex, OpenCode). Its primary purpose is to crystallize ambiguous requirements into executable, verified specifications through Socratic interviews and evolutionary loops [[README.md:41-45]](). It transforms non-deterministic agent work into a replayable, observable execution contract [[README.md:68-70]]().

This page provides a high-level overview of the system architecture, including its layered design, major components, and the relationships between Natural Language skills and the underlying Python implementation.

## Architectural Layers

Ouroboros is organized into a six-phase orchestration architecture that separates user interaction from core logic, state management, and persistence:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Presentation** | Rich TUI and CLI entry points | CLI (`src/ouroboros/cli/`), TUI Dashboard (`src/ouroboros/tui/`), `rich`, `textual` |
| **Skills & Agents** | Bundled workflow skills and specialized personas | 14+ core skills (interview, seed, run, etc.), specialized agents (socratic-interviewer, ontologist) [[CLAUDE.md:12-36]](), [[CLAUDE.md:89-95]]() |
| **Orchestration** | 6-phase pipeline management | `BigBang`, `PALRouter`, `DoubleDiamond`, `EvolutionaryLoop`, `EvaluationPipeline` |
| **Core Layer** | Immutable data models and specifications | `Seed`, `WorkflowSpec` [[src/ouroboros/orchestrator/workflow_lifecycle.py:21-27]](), `WorkflowNode` [[src/ouroboros/orchestrator/workflow_lifecycle.py:105-113]]() |
| **Execution** | Task execution via multi-backend adapters | `ClaudeCodeAdapter`, `CodexCliRuntime`, `CopilotRuntime` [[scripts/install.sh:198-204]]() |
| **State Layer** | Event-sourced persistence | `EventStore` (SQLite), `WorkflowLifecycleEvent` [[src/ouroboros/orchestrator/workflow_lifecycle.py:89-103]]() |

**Sources:** [[README.md:49-66]](), [[CLAUDE.md:10-36]](), [[src/ouroboros/orchestrator/workflow_lifecycle.py:1-103]]()

## System Architecture with Code Entities

The following diagram bridges the "Natural Language Space" (where users interact via commands like `ooo interview`) and the "Code Entity Space" (the actual Python classes and files).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace(Skills)"
        SkillAuto["ooo auto<br/>skills/auto/SKILL.md"]
        SkillInterview["ooo interview<br/>skills/interview/SKILL.md"]
        SkillRun["ooo run<br/>skills/run/SKILL.md"]
        SkillSetup["ooo setup<br/>skills/setup/SKILL.md"]
    end
    
    subgraph "MCPServerLayer(Bridge)"
        MCPServer["MCPServerAdapter<br/>src/ouroboros/mcp/server/adapter.py"]
        WorkflowHandler["WorkflowLifecycleEvent<br/>src/ouroboros/orchestrator/workflow_lifecycle.py"]
    end
    
    subgraph "CoreEngineSpace(Python)"
        InterviewEng["InterviewEngine<br/>src/ouroboros/bigbang/interview.py"]
        WorkflowSpec["WorkflowSpec<br/>src/ouroboros/orchestrator/workflow_ir.py"]
        Orchestrator["OrchestratorRunner<br/>src/ouroboros/orchestrator/runner.py"]
        EvolutionaryLoop["EvolutionaryLoop<br/>src/ouroboros/evolution/loop.py"]
    end
    
    subgraph "ExecutionAdapters"
        ClaudeAdapter["ClaudeCodeAdapter<br/>src/ouroboros/adapters/claude.py"]
        CodexRuntime["CodexCliRuntime<br/>src/ouroboros/codex/runtime.py"]
        CopilotAdapter["CopilotRuntime<br/>scripts/install.sh"]
    end
    
    subgraph "Persistence"
        EventStore["EventStore<br/>src/ouroboros/persistence/event_store.py"]
        LifecycleEvent["WorkflowLifecycleEvent<br/>src/ouroboros/orchestrator/workflow_lifecycle.py"]
    end

    SkillAuto -.->|Triggers| MCPServer
    SkillInterview -.->|Triggers| InterviewEng
    SkillRun -.->|Triggers| Orchestrator
    SkillSetup -.->|Triggers| MCPServer
    
    MCPServer --> WorkflowHandler
    Orchestrator --> ClaudeAdapter
    Orchestrator --> CodexRuntime
    Orchestrator --> CopilotAdapter
    
    WorkflowHandler --> LifecycleEvent
    LifecycleEvent --> EventStore
    InterviewEng --> EventStore
    EvolutionaryLoop --> EventStore
```

**Sources:** [[CLAUDE.md:10-36]](), [[src/ouroboros/orchestrator/workflow_lifecycle.py:89-103]](), [[scripts/install.sh:194-204]](), [[skills/setup/SKILL.md:6-36]]()

## Deployment Model: Plugin vs. Full Mode

Ouroboros operates in two distinct modes depending on the environment and setup:

### 1. Plugin-Only Mode (Lightweight)
In this mode, Ouroboros functions as a set of instructions (Skills and Agents) within the AI agent's native environment (e.g., Claude Code).
- **Capabilities**: Socratic interviews and basic seed generation through direct skill invocation [[CLAUDE.md:3-8]]().
- **Components**: `.claude-plugin/plugin.json`, `skills/*.md`, `src/ouroboros/agents/*.md` [[.claude-plugin/plugin.json:1-24]]().
- **Limitation**: No persistent event store or multi-runtime orchestration.

### 2. Full Mode (with MCP Server)
Full mode is activated via `ooo setup` or `ouroboros setup`. It registers an MCP server that the AI agent connects to [[skills/setup/SKILL.md:30-34]]().
- **Capabilities**: Parallel execution, 3-stage evaluation, drift detection, and persistent event store [[skills/setup/SKILL.md:53-58]]().
- **Registration**: Handles registration in `~/.claude/mcp.json` or `~/.copilot/mcp-config.json` [[skills/setup/SKILL.md:14-18]]().
- **Runtimes**: Supports `claude`, `codex`, `opencode`, `hermes`, `gemini`, `kiro`, and `copilot` [[scripts/install.sh:156-183]]().

**Sources:** [[skills/setup/SKILL.md:1-60]](), [[scripts/install.sh:147-192]](), [[README.md:101-115]]()

## Request Flow: The Evolutionary Loop

The "Ouroboros" name reflects the system's circular, self-improving architecture. Data flows through a cycle where the output of evaluation becomes the input for the next generation's specification [[README.ko.md:167-175]]().

```mermaid
sequenceDiagram
    participant User as "User / Agent"
    participant Skill as "Skill (e.g. ooo interview)"
    participant Engine as "InterviewEngine / Orchestrator"
    participant Event as "WorkflowLifecycleEvent"
    participant Store as "EventStore (SQLite)"

    User->>Skill: ooo interview "Goal X"
    Skill->>Engine: start_interview()
    Engine-->>User: Socratic Questions (Ambiguity <= 0.2)
    Engine->>Event: RUN_CREATED
    Event->>Store: Persist Event
    User->>Skill: ooo run
    Skill->>Engine: execute_workflow(WorkflowSpec)
    Engine->>Event: NODE_STARTED
    Event->>Store: Persist Node State
    Engine->>Event: NODE_COMPLETED
    Event->>Store: Persist Result
    Note over User,Store: Evaluation -> Evolve -> Next Gen Seed
```

**Sources:** [[src/ouroboros/orchestrator/workflow_lifecycle.py:89-103]](), [[README.ko.md:179-185]](), [[CLAUDE.md:59-63]]()

## Core Component Composition

The system uses event sourcing to manage the lifecycle of AI workflows.

| Component | Responsibility |
|-----------|----------------|
| `EventStore` | Durable event-family anchor for lifecycle events [[src/ouroboros/orchestrator/workflow_lifecycle.py:39-47]](). |
| `WorkflowSpec` | Intermediate Representation (IR) defining nodes and edges of a task [[src/ouroboros/orchestrator/workflow_lifecycle.py:21-27]](). |
| `WorkflowLifecycleEvent` | Bounded lifecycle records (RUN_CREATED, NODE_STARTED, etc.) for replay-safe persistence [[src/ouroboros/orchestrator/workflow_lifecycle.py:89-103]](). |
| `InterviewEngine` | Logic for Socratic questioning and ambiguity scoring (threshold $\le 0.2$) [[README.ko.md:205-222]](). |
| `EvolutionaryLoop` | Manages generations and convergence (Similarity $\ge 0.95$) [[README.ko.md:237-246]](). |

**Sources:** [[src/ouroboros/orchestrator/workflow_lifecycle.py:1-110]](), [[README.ko.md:167-246]]()

## Technology Stack

- **Runtime**: Python >= 3.12 [[pyproject.toml:9]]().
- **CLI**: `typer` [[pyproject.toml:21]](), [[src/ouroboros/__init__.py:34-36]]().
- **Persistence**: `aiosqlite` and `sqlalchemy[asyncio]` [[pyproject.toml:11-19]]().
- **AI Integration**: Model Context Protocol (MCP) via `mcp` SDK [[pyproject.toml:29]]().
- **TUI**: `textual` for the interactive dashboard [[pyproject.toml:30]]().

**Sources:** [[pyproject.toml:1-34]](), [[src/ouroboros/__init__.py:1-36]]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)

</details>



This page provides an architectural overview of Ouroboros's major subsystems. Each subsystem is documented in detail in its own child section ([Interview Engine](#5.2.1) through [Evaluation Pipeline](#5.2.6)). For high-level architecture patterns and data flow, see [System Architecture Overview](#5.1).

---

## Overview

Ouroboros is built around six core subsystems that work together to implement the evolutionary development loop:

| Subsystem | Primary Classes | Purpose |
|-----------|----------------|---------|
| **Interview Engine** | `InterviewEngine`, `InterviewState`, `SeedGenerator`, `AmbiguityScorer` | Conducts Socratic interviews to clarify requirements and generate initial Seeds |
| **Orchestrator Runner** | `OrchestratorRunner`, `ParallelACExecutor`, `ClaudeAgentAdapter` | Executes Seeds through Claude Agent SDK with parallel AC execution |
| **Evolutionary Loop** | `EvolutionaryLoop`, `WonderEngine`, `ReflectEngine`, `LineageProjector` | Orchestrates generation-level evolution cycles and convergence detection |
| **Event Store** | `EventStore`, `CheckpointStore`, `SessionRepository`, `JobManager` | Provides event-sourced persistence, state reconstruction, and async job tracking |
| **MCP Server** | `MCPServerAdapter`, `JobStatusHandler`, `JobWaitHandler` | Exposes Ouroboros functionality via Model Context Protocol with async job support |
| **Evaluation Pipeline** | `EvaluationPipeline`, `Verifier`, `EvidenceRecord` | 3-stage verification (mechanical → semantic → consensus) |

These components are wired together through dependency injection at the composition root and communicate through an event-driven architecture.

---

## Component Architecture Map

The following diagram maps natural language system concepts to concrete code entities and file locations:

```mermaid
graph TB
    subgraph "bigbang/ [Interview Subsystem]"
        IE["InterviewEngine<br/>(interview.py)"]
        IS["InterviewState<br/>(interview.py)"]
        SG["SeedGenerator<br/>(seed_generator.py)"]
        AS["AmbiguityScorer<br/>(ambiguity.py)"]
    end
    
    subgraph "orchestrator/ [Execution Subsystem]"
        OR["OrchestratorRunner<br/>(runner.py)"]
        PAE["ParallelACExecutor<br/>(parallel_executor.py)"]
        CAA["ClaudeAgentAdapter<br/>(adapter.py)"]
        SR["SessionRepository<br/>(session.py)"]
        ST["SessionTracker<br/>(session.py)"]
    end
    
    subgraph "evolution/ [Evolution Subsystem]"
        EL["EvolutionaryLoop<br/>(loop.py)"]
        WE["WonderEngine<br/>(wonder.py)"]
        RE["ReflectEngine<br/>(reflect.py)"]
        LP["LineageProjector<br/>(projector.py)"]
    end
    
    subgraph "persistence/ [Persistence Subsystem]"
        ES["EventStore<br/>(event_store.py)"]
        CS["CheckpointStore<br/>(checkpoint.py)"]
        JM["JobManager<br/>(mcp/job_manager.py)"]
    end
    
    subgraph "mcp/ [Interface Subsystem]"
        MSA["MCPServerAdapter<br/>(server/adapter.py)"]
        JSH["JobStatusHandler<br/>(tools/job_handlers.py)"]
    end
    
    IE --> IS
    IE --> AS
    SG --> IS
    
    OR --> PAE
    OR --> ES
    OR --> CAA
    OR --> SR
    SR --> ST
    
    EL --> WE
    EL --> RE
    EL --> LP
    EL --> ES
    
    ES --> JM
    JM --> CS
    
    MSA --> JSH
    MSA --> IE
    MSA --> EL
    MSA --> ES
    
    CAA --> OR
```

**Sources:** [src/ouroboros/orchestrator/runner.py:36-120](), [src/ouroboros/mcp/tools/authoring_handlers.py:31-38](), [src/ouroboros/evolution/loop.py:181-209](), [src/ouroboros/mcp/job_manager.py:47-81](), [src/ouroboros/mcp/server/adapter.py:1-43]()

---

## Component Interaction Flow

This diagram illustrates the bridge between Natural Language triggers and the underlying Code Entity Space during an asynchronous execution flow managed by the `JobManager`:

```mermaid
sequenceDiagram
    participant User
    participant MCP as "MCPServerAdapter (server/adapter.py)"
    participant JM as "JobManager (mcp/job_manager.py)"
    participant OR as "OrchestratorRunner (orchestrator/runner.py)"
    participant ES as "EventStore (persistence/event_store.py)"

    Note over User, ES: Natural Language Trigger: "ooo run"
    User->>MCP: call_tool("ouroboros_execute_seed")
    MCP->>JM: start_job(job_type="execute_seed")
    JM->>OR: execute_seed(Seed)
    OR->>ES: append(create_workflow_progress_event)
    JM-->>MCP: JobSnapshot (Status: RUNNING)
    MCP-->>User: "Job started. ID: job_123"

    Note over User, ES: Natural Language Trigger: "ooo status"
    User->>MCP: call_tool("ouroboros_job_status")
    MCP->>JM: get_snapshot(job_id="job_123")
    JM->>ES: replay_job_events()
    ES-->>JM: List[BaseEvent]
    JM-->>MCP: JobSnapshot (Status: COMPLETED)
    MCP-->>User: "Execution complete: 3/3 ACs passed"
```

**Sources:** [src/ouroboros/mcp/job_manager.py:171-207](), [src/ouroboros/orchestrator/runner.py:143-164](), [src/ouroboros/mcp/job_manager.py:47-70](), [src/ouroboros/mcp/server/adapter.py:69-81]()

---

## 1. Interview Engine
The Interview Engine is responsible for the "Big Bang" phase of the Ouroboros lifecycle. It conducts Socratic interviews to clarify user intent and generates a structured `Seed` specification.

*   **Key Entities:** `InterviewEngine` [src/ouroboros/mcp/tools/authoring_handlers.py:35](), `InterviewState` [src/ouroboros/mcp/tools/authoring_handlers.py:36](), `AmbiguityScorer` [src/ouroboros/mcp/tools/authoring_handlers.py:24]().
*   **Role:** Prevents "garbage in, garbage out" by enforcing an ambiguity threshold (`AMBIGUITY_THRESHOLD = 0.2`) [src/ouroboros/mcp/tools/authoring_handlers.py:21]() before allowing `Seed` generation. It supports brownfield exploration via `BrownfieldHandler` [src/ouroboros/mcp/tools/definitions.py:16]().
*   **For details, see [Interview Engine](#5.2.1).**

**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:1-69](), [src/ouroboros/mcp/tools/pm_handler.py:1-17]()

---

## 2. Orchestrator Runner
The `OrchestratorRunner` is the primary execution engine. It takes a crystallized `Seed` and drives the agent to implement the requirements.

*   **Key Entities:** `OrchestratorRunner` [src/ouroboros/orchestrator/runner.py:36](), `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:28](), `AgentRuntime` [src/ouroboros/orchestrator/adapter.py:122]().
*   **Role:** Manages the lifecycle of an execution session, converting Seeds into executable prompts via `render_seed_contract_for_execution` [src/ouroboros/orchestrator/runner.py:41](). It delegates complex criteria to the `ParallelACExecutor` for sub-AC decomposition [src/ouroboros/orchestrator/parallel_executor.py:8-10]().
*   **For details, see [Orchestrator Runner](#5.2.2).**

**Sources:** [src/ouroboros/orchestrator/runner.py:1-120](), [src/ouroboros/orchestrator/parallel_executor.py:1-129]()

---

## 3. Evolutionary Loop
The `EvolutionaryLoop` manages the recursive improvement of the system. It uses "Wonder" and "Reflect" cycles to evolve the ontology and implementation across multiple generations.

*   **Key Entities:** `EvolutionaryLoop` [src/ouroboros/evolution/loop.py:181](), `WonderEngine` [src/ouroboros/evolution/loop.py:65](), `ReflectEngine` [src/ouroboros/evolution/loop.py:60](), `LineageProjector` [src/ouroboros/evolution/loop.py:59]().
*   **Role:** Coordinates the autonomous transition from Gen N to Gen N+1 [src/ouroboros/evolution/loop.py:189-197](). It uses `LineageProjector` to reconstruct the `OntologyLineage` state from the `EventStore` [src/ouroboros/evolution/loop.py:59]().
*   **For details, see [Evolutionary Loop](#5.2.3).**

**Sources:** [src/ouroboros/evolution/loop.py:1-70](), [src/ouroboros/core/lineage.py:29-36]()

---

## 4. Event Store and Persistence
Ouroboros uses an event-sourcing architecture. Every significant action (tool calls, state changes, LLM responses) is captured as an immutable event.

*   **Key Entities:** `EventStore` [src/ouroboros/mcp/tools/authoring_handlers.py:65](), `CheckpointStore` [src/ouroboros/mcp/job_manager.py:21](), `JobManager` [src/ouroboros/mcp/job_manager.py:1]().
*   **Role:** Enables cross-session state reconstruction and async job tracking. The `JobManager` persists background job status as events (e.g., `mcp.job.completed`) [src/ouroboros/mcp/job_manager.py:171-186]() to allow recovery after server restarts.
*   **For details, see [Event Store and Persistence](#5.2.4).**

**Sources:** [src/ouroboros/mcp/job_manager.py:1-109](), [src/ouroboros/orchestrator/runner.py:101-103]()

---

## 5. MCP Server and Tools
The Model Context Protocol (MCP) layer acts as the primary interface between the Ouroboros core and external LLM clients.

*   **Key Entities:** `MCPServerAdapter` [src/ouroboros/mcp/server/adapter.py:1](), `JobStatusHandler` [src/ouroboros/mcp/tools/definitions.py:52](), `JobWaitHandler` [src/ouroboros/mcp/tools/definitions.py:53]().
*   **Role:** Maps natural language tool calls to internal engine methods. It provides a "long-polling" mechanism via `JobWaitHandler` to bridge synchronous MCP tool calls with long-running Ouroboros tasks [src/ouroboros/mcp/job_manager.py:25-34]().
*   **For details, see [MCP Server and Tools](#5.2.5).**

**Sources:** [src/ouroboros/mcp/server/adapter.py:1-43](), [src/ouroboros/mcp/tools/definitions.py:1-63]()

---

## 6. Evaluation Pipeline
The Evaluation Pipeline provides a multi-stage verification process to ensure that the generated code meets the requirements defined in the Seed.

*   **Key Entities:** `Verifier` [src/ouroboros/orchestrator/parallel_executor.py:113](), `EvidenceRecord` [src/ouroboros/orchestrator/parallel_executor.py:74](), `ACExecutionResult` [src/ouroboros/orchestrator/parallel_executor.py:97]().
*   **Role:** Verifies execution outcomes against acceptance criteria by extracting evidence (files touched, commands run) [src/ouroboros/orchestrator/parallel_executor.py:72-79](). It uses the `Verifier` to produce a `VerifierVerdict` for each AC [src/ouroboros/orchestrator/parallel_executor.py:115]().
*   **For details, see [Evaluation Pipeline](#5.2.6).**

**Sources:** [src/ouroboros/orchestrator/parallel_executor.py:72-117](), [tests/unit/orchestrator/test_parallel_executor.py:157-195]()

---

# Page: Interview Engine

# Interview Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/brownfield/SKILL.md](skills/brownfield/SKILL.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/brownfield.py](src/ouroboros/bigbang/brownfield.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/brownfield_handler.py](src/ouroboros/mcp/tools/brownfield_handler.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/persistence/brownfield.py](src/ouroboros/persistence/brownfield.py)
- [src/ouroboros/persistence/schema.py](src/ouroboros/persistence/schema.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_brownfield.py](tests/unit/bigbang/test_brownfield.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/cli/test_mcp_startup_cleanup.py](tests/unit/cli/test_mcp_startup_cleanup.py)
- [tests/unit/mcp/tools/test_brownfield_handler.py](tests/unit/mcp/tools/test_brownfield_handler.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/persistence/test_brownfield_store.py](tests/unit/persistence/test_brownfield_store.py)

</details>



## Purpose and Scope

The Interview Engine implements the **Socratic questioning protocol** that refines vague user ideas into clear, executable specifications. This document covers the `InterviewEngine` and `PMInterviewEngine` classes, their state management, brownfield project detection via `CodebaseExplorer`, and the question generation pipeline.

For information about how interview results are converted into YAML specifications, see [3.4 Seed Generation and Ontology](). For the MCP tool handlers that expose interview functionality, see [5.2.5 MCP Server and Tools](). For the command-line interface, see [4.1.1 ooo interview]().

---

## System Overview

The Interview Engine orchestrates multi-round conversations between the user and an LLM-based Socratic interviewer. It persists state between sessions, automatically detects brownfield projects, and generates questions that target the highest sources of ambiguity.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| **Question Generation** | Uses LLM with Socratic interviewer persona to generate targeted questions [src/ouroboros/bigbang/interview.py:252-270]() |
| **State Persistence** | Saves/loads interview state to JSON files with file locking [src/ouroboros/bigbang/interview.py:440-520]() |
| **Brownfield Detection** | Auto-detects existing codebases and triggers exploration [src/ouroboros/bigbang/interview.py:270-285]() |
| **Conversation Tracking** | Maintains round-by-round Q&A history in `InterviewState` [src/ouroboros/bigbang/interview.py:162-180]() |
| **Ambiguity Storage** | Caches ambiguity scores and breakdowns to avoid redundant calculations [src/ouroboros/bigbang/interview.py:191-192]() |
| **PM Reframing** | Intercepts technical questions and reframes them for Product Managers [src/ouroboros/mcp/tools/pm_handler.py:99-112]() |

**Sources:** [src/ouroboros/bigbang/interview.py:1-200](), [src/ouroboros/mcp/tools/pm_handler.py:9-17]()

---

## Core Components

### Component Relationships

The following diagram illustrates the relationship between core Interview Engine classes and external services.

```mermaid
graph TB
    subgraph "Interview_Engine_Components"
        [Engine] --> [InterviewEngine]
        [PMEngine] --> [PMInterviewEngine]
        [State] --> [InterviewState]
        [Round] --> [InterviewRound]
    end
    
    subgraph "Brownfield_Support"
        [Explorer] --> [CodebaseExplorer]
        [BStore] --> [BrownfieldStore]
    end
    
    subgraph "Ambiguity_Assessment"
        [Scorer] --> [AmbiguityScorer]
        [Score] --> [AmbiguityScore]
        [Breakdown] --> [ScoreBreakdown]
    end
    
    subgraph "External_Dependencies"
        [LLM] --> [LLMAdapter]
        [FileLock] --> [file_lock]
    end
    
    [PMEngine] -->|wraps| [Engine]
    [Engine] -->|manages| [State]
    [State] -->|contains| [Round]
    [Engine] -->|uses| [LLM]
    [Engine] -->|uses| [Explorer]
    [Engine] -->|persists_with| [FileLock]
    [Explorer] -->|queries| [BStore]
    [Scorer] -->|produces| [Score]
    [Score] -->|contains| [Breakdown]
    [Engine] -.->|gated_by| [Scorer]
```

**Sources:** [src/ouroboros/bigbang/interview.py:162-230](), [src/ouroboros/bigbang/ambiguity.py:144-200](), [src/ouroboros/mcp/tools/pm_handler.py:3-17]()

### InterviewState

Pydantic model representing the persistent state of an interview session.

| Field | Type | Description |
|-------|------|-------------|
| `interview_id` | `str` | Unique identifier for the session [src/ouroboros/bigbang/interview.py:178]() |
| `status` | `InterviewStatus` | Current status (IN_PROGRESS, COMPLETED, ABORTED) [src/ouroboros/bigbang/interview.py:179]() |
| `rounds` | `list[InterviewRound]` | Ordered list of Q&A rounds [src/ouroboros/bigbang/interview.py:180]() |
| `initial_context` | `str` | User's initial idea or context [src/ouroboros/bigbang/interview.py:181]() |
| `is_brownfield` | `bool` | Whether this is an existing codebase [src/ouroboros/bigbang/interview.py:184]() |
| `codebase_paths` | `list[Path]` | Directories to explore for brownfield context [src/ouroboros/bigbang/interview.py:185]() |
| `ambiguity_score` | `float \| None` | Cached overall ambiguity score (0.0-1.0) [src/ouroboros/bigbang/interview.py:192]() |

**Sources:** [src/ouroboros/bigbang/interview.py:162-196]()

---

## Interview Lifecycle

### State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> IN_PROGRESS: "start_interview()"
    IN_PROGRESS --> IN_PROGRESS: "ask_next_question()"
    IN_PROGRESS --> IN_PROGRESS: "record_response()"
    IN_PROGRESS --> COMPLETED: "complete_interview()"
    IN_PROGRESS --> ABORTED: "abort"
    
    note right of IN_PROGRESS
        Gated by Ambiguity Score (<= 0.2)
        MIN_ROUNDS_BEFORE_EARLY_EXIT = 3
        AUTO_COMPLETE_STREAK_REQUIRED = 2
    end note
```

**Sources:** [src/ouroboros/bigbang/interview.py:35](), [src/ouroboros/bigbang/ambiguity.py:35-37]()

### PM Perspective and Metadata Persistence

The `PMInterviewHandler` manages `PMInterviewEngine` sessions, tracking `deferred_items` and `decide_later_items` which are persisted in a dedicated `pm_meta` JSON file [src/ouroboros/mcp/tools/pm_handler.py:72-112]().

```mermaid
sequenceDiagram
    participant User
    participant Handler as "PMInterviewHandler"
    participant Engine as "PMInterviewEngine"
    participant Meta as "pm_meta_*.json"

    Handler->>Meta: "load_pm_meta(session_id)"
    Handler->>Engine: "restore_meta(meta)"
    Handler->>Engine: "ask_next_question(answer)"
    Engine-->>Handler: "New Question + Metadata Diff"
    Handler->>Meta: "save_pm_meta(engine)"
    Handler-->>User: "Question + PM-specific context"
```

**Sources:** [src/ouroboros/mcp/tools/pm_handler.py:72-147]()

---

## Brownfield Detection and Exploration

### CodebaseExplorer and BrownfieldHandler

The `BrownfieldHandler` provides MCP tools to scan and manage existing project contexts [src/ouroboros/mcp/tools/brownfield_handler.py:72-84]().

| Action | Functionality |
|---------|----------------|
| **scan** | Walks directories to discover local repositories [src/ouroboros/mcp/tools/brownfield_handler.py:77-78]() |
| **register** | Manually adds a single repository by path [src/ouroboros/mcp/tools/brownfield_handler.py:78]() |
| **set_default** | Sets a repository as the primary context for interviews [src/ouroboros/mcp/tools/brownfield_handler.py:79-80]() |

**Sources:** [src/ouroboros/mcp/tools/brownfield_handler.py:72-84](), [src/ouroboros/persistence/brownfield.py:100-126]()

### Brownfield Context Injection

The following diagram bridges the user's natural language request with the underlying code entities managed by the system.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        [UserReq] --> ["'Add auth to my app'"]
        [AIQuest] --> ["'How should the new auth module integrate with existing JWT middleware?'"]
    end
    
    subgraph "Code_Entity_Space"
        [Repo] --> ["BrownfieldRepo(path='/app')"]
        [Store] --> ["BrownfieldStore (SQLite)"]
        [Context] --> ["codebase_context summary"]
    end
    
    [UserReq] -->|Triggers| [Store]
    [Store] -->|Loads| [Repo]
    [Repo] -->|Provides| [Context]
    [Context] -->|Injected_into| [AIQuest]
```

**Sources:** [src/ouroboros/mcp/tools/pm_handler.py:111-114](), [src/ouroboros/mcp/tools/brownfield_handler.py:103-115](), [src/ouroboros/persistence/brownfield.py:23-35]()

---

## Ambiguity Scoring (The Gate)

The interview process is governed by an **Ambiguity Threshold of 0.2** [src/ouroboros/bigbang/ambiguity.py:35](). Seed generation is blocked until this clarity level is reached.

### Scoring Dimensions

| Dimension | Weight (Greenfield) | Weight (Brownfield) | Floor (Auto-complete) |
|-----------|---------------------|---------------------|-----------------------|
| **Goal Clarity** | 40% | 35% | 0.75 |
| **Constraint Clarity** | 30% | 25% | 0.65 |
| **Success Criteria** | 30% | 25% | 0.70 |
| **Context Clarity** | N/A | 15% | 0.60 |

**Sources:** [src/ouroboros/bigbang/ambiguity.py:40-54]()

---

## Seed Generation

Once the interview reaches the ambiguity threshold, the `SeedGenerator` transforms the conversation into a structured YAML `Seed` [src/ouroboros/bigbang/seed_generator.py:51-74]().

```mermaid
graph TD
    [State] --> ["InterviewState<br/>(rounds + codebase_context)"]
    [Generator] --> ["SeedGenerator"]
    [SeedYAML] --> ["Seed (YAML)"]
    
    [State] --> [Generator]
    [Generator] -->|Extracts| [Goal] --> ["goal"]
    [Generator] -->|Extracts| [AC] --> ["acceptance_criteria"]
    [Generator] -->|Extracts| [Onto] --> ["ontology"]
    
    [Goal] & [AC] & [Onto] --> [SeedYAML]
```

**Sources:** [src/ouroboros/bigbang/seed_generator.py:90-122](), [src/ouroboros/mcp/tools/authoring_handlers.py:38-40]()

---

# Page: Orchestrator Runner

# Orchestrator Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/issue-176-subagent-mcp-inheritance.md](docs/guides/issue-176-subagent-mcp-inheritance.md)
- [src/ouroboros/orchestrator/adapter.py](src/ouroboros/orchestrator/adapter.py)
- [src/ouroboros/orchestrator/coordinator.py](src/ouroboros/orchestrator/coordinator.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/rate_limit.py](src/ouroboros/orchestrator/rate_limit.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [src/ouroboros/orchestrator/session.py](src/ouroboros/orchestrator/session.py)
- [tests/unit/orchestrator/test_adapter.py](tests/unit/orchestrator/test_adapter.py)
- [tests/unit/orchestrator/test_coordinator.py](tests/unit/orchestrator/test_coordinator.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_rate_limit.py](tests/unit/orchestrator/test_rate_limit.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)
- [tests/unit/orchestrator/test_session.py](tests/unit/orchestrator/test_session.py)

</details>



The Orchestrator Runner is the core execution engine of Ouroboros. It is responsible for transforming a `Seed` specification into an executable workflow, managing the lifecycle of agent sessions, and coordinating complex, multi-step implementation tasks through parallel execution and acceptance criteria (AC) decomposition.

## Purpose and Scope

The `OrchestratorRunner` acts as the bridge between the high-level requirement space (Seeds) and the low-level execution space (Agent Runtimes). It handles:
- **Prompt Engineering**: Synthesizing system and task prompts from Seed data [src/ouroboros/orchestrator/runner.py:38-42]().
- **Session Tracking**: Managing event-sourced session state and persistence via `SessionRepository` and `SessionTracker` [src/ouroboros/orchestrator/runner.py:101-101]().
- **Execution Strategy**: Selecting appropriate toolsets and personas based on the task type via `get_strategy` [src/ouroboros/orchestrator/runner.py:77-77]().
- **Parallelism**: Orchestrating concurrent AC execution while respecting dependency constraints using `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:1-26]().

## Architecture and Data Flow

The runner integrates multiple components to manage the transition from a static specification to a dynamic execution.

### System to Code Entity Mapping

The following diagram maps high-level architectural concepts to their specific implementation classes and files.

```mermaid
graph TD
    subgraph "Orchestration_Logic"
        Runner["OrchestratorRunner [runner.py]"]
        Result["OrchestratorResult [runner.py]"]
        SessionRepo["SessionRepository [session.py]"]
    end

    subgraph "Execution_Strategy"
        Strategy["ExecutionStrategy [execution_strategy.py]"]
        Profile["ExecutionProfile [profile_loader.py]"]
        Policy["CapabilityPolicy [policy.py]"]
    end

    subgraph "Runtime_Abstraction"
        Adapter["ClaudeAgentAdapter [adapter.py]"]
        Handle["RuntimeHandle [adapter.py]"]
        Runtime["AgentRuntime [adapter.py]"]
    end

    subgraph "Parallel_Execution"
        ParallelExec["ParallelACExecutor [parallel_executor.py]"]
        Outcome["ACExecutionOutcome [parallel_executor_models.py]"]
        Coord["LevelCoordinator [coordinator.py]"]
        Context["LevelContext [level_context.py]"]
    end

    Runner --> Strategy
    Runner --> ParallelExec
    Runner --> SessionRepo
    ParallelExec --> Coord
    ParallelExec --> Adapter
    ParallelExec --> Context
    Strategy --> Profile
    Strategy --> Policy
    Adapter --> Runtime
    Runtime -.-> Handle
```
**Sources:** [src/ouroboros/orchestrator/runner.py:33-101](), [src/ouroboros/orchestrator/parallel_executor.py:48-117](), [src/ouroboros/orchestrator/parallel_executor_models.py:26-34](), [src/ouroboros/orchestrator/session.py:205-215]()

### Execution Flow

The execution follows a structured pipeline to ensure reliable execution and observability.

```mermaid
sequenceDiagram
    participant CLI as "ooo run"
    participant Runner as "OrchestratorRunner"
    participant Repo as "SessionRepository"
    participant Parallel as "ParallelACExecutor"
    participant Adapter as "ClaudeAgentAdapter"

    CLI->>Runner: execute_seed(seed, parallel=True)
    Runner->>Repo: create_session(execution_id)
    Runner->>Runner: build_system_prompt(seed)
    
    alt "Parallel Execution"
        Runner->>Parallel: execute_parallel(seed, execution_plan)
        Parallel->>Adapter: execute_task(sub_ac_prompt)
        Adapter-->>Parallel: "AgentMessage (Stream)"
        Parallel-->>Runner: ParallelExecutionResult
    else "Sequential Execution"
        Runner->>Adapter: execute_task(full_seed_prompt)
        Adapter-->>Runner: "AgentMessage (Stream)"
    end

    Runner->>Repo: update_session_status()
    Runner-->>CLI: OrchestratorResult
```
**Sources:** [src/ouroboros/orchestrator/runner.py:347-444](), [src/ouroboros/orchestrator/parallel_executor.py:14-20](), [src/ouroboros/orchestrator/session.py:213-225]()

## OrchestratorRunner

The `OrchestratorRunner` class [src/ouroboros/orchestrator/runner.py:33-36]() is the primary coordinator. It encapsulates the logic for converting a `SeedContract` into a set of prompts and managing the resulting session.

### Key Functions
- **`execute_seed`**: The main entry point. It initializes the session, prepares prompts, and dispatches to either the parallel executor or a direct runtime task [src/ouroboros/orchestrator/runner.py:347-444]().
- **`build_system_prompt`**: Constructs the agent's identity and constraints using the `Seed`'s goal, constraints, and evaluation principles [tests/unit/orchestrator/test_runner.py:96-147]().
- **`_evaluate_tool_catalog_policy`**: Filters available tools based on the current execution profile and capability policies [src/ouroboros/orchestrator/runner.py:128-140]().

**Sources:** [src/ouroboros/orchestrator/runner.py:212-444](), [tests/unit/orchestrator/test_runner.py:94-147]()

## Parallel AC Execution and Decomposition

When parallel execution is enabled, the system uses `ParallelACExecutor` [src/ouroboros/orchestrator/parallel_executor.py:28-28]() to run multiple acceptance criteria simultaneously.

### Dependency Analysis and Leveling
The executor groups ACs into levels based on a dependency graph. ACs in Level 0 have no dependencies and run first. Subsequent ACs run only after their dependencies succeed [src/ouroboros/orchestrator/parallel_executor.py:7-9]().

### Sub-AC Decomposition
If an AC is deemed too complex, the `ParallelACExecutor` can trigger a decomposition phase:
1. **LLM Analysis**: The agent is asked to break the AC into 2-5 "Sub-ACs" using the `build_decomposition_system_prompt` [src/ouroboros/orchestrator/parallel_executor.py:63-65](), [src/ouroboros/orchestrator/parallel_executor.py:135-136]().
2. **Recursive Execution**: These Sub-ACs are executed in parallel in separate sessions [src/ouroboros/orchestrator/parallel_executor.py:9-9]().
3. **Safety Nets**: Decomposition is capped by `DEFAULT_MAX_DECOMPOSITION_DEPTH` (default 2) to prevent infinite loops [src/ouroboros/orchestrator/parallel_executor.py:133-134]().

### Level Context and Continuity
To ensure continuity between levels, the system extracts a `LevelContext`. This includes modified files, public API signatures, and summaries of work completed in previous levels to inform the next set of agents [src/ouroboros/orchestrator/level_context.py:1-15](), [src/ouroboros/orchestrator/parallel_executor.py:87-93]().

**Sources:** [src/ouroboros/orchestrator/parallel_executor.py:1-137](), [src/ouroboros/orchestrator/parallel_executor_models.py:37-85](), [src/ouroboros/orchestrator/level_context.py:1-172]()

## Session Tracking and Persistence

Ouroboros uses an event-sourced model for session management to ensure reliability and replayability.

- **`SessionRepository`**: Handles the persistence and reconstruction of session state from the `EventStore` [src/ouroboros/orchestrator/session.py:205-215]().
- **`SessionTracker`**: An immutable snapshot of session state, including progress, status, and processed message counts [src/ouroboros/orchestrator/session.py:76-101]().
- **`RuntimeHandle`**: A backend-neutral identifier that allows a session to be resumed even if the underlying process was interrupted [src/ouroboros/orchestrator/adapter.py:135-137]().
- **`ExecutionRuntimeScope`**: Provides stable identities and state paths for persisted runtime state, ensuring implementation and coordinator sessions remain distinct [src/ouroboros/orchestrator/execution_runtime_scope.py:16-22]().

**Sources:** [src/ouroboros/orchestrator/session.py:76-215](), [src/ouroboros/orchestrator/execution_runtime_scope.py:1-22]()

---

# Page: Evolutionary Loop

# Evolutionary Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/watchdog-cancellation.md](docs/contributing/watchdog-cancellation.md)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/core/text.py](src/ouroboros/core/text.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/directive_mapping.py](src/ouroboros/evolution/directive_mapping.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/material_progress.py](src/ouroboros/evolution/material_progress.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/evolution/reflect.py](src/ouroboros/evolution/reflect.py)
- [src/ouroboros/evolution/watchdog.py](src/ouroboros/evolution/watchdog.py)
- [src/ouroboros/evolution/wonder.py](src/ouroboros/evolution/wonder.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_backend_drift.py](tests/unit/evolution/test_backend_drift.py)
- [tests/unit/evolution/test_directive_mapping.py](tests/unit/evolution/test_directive_mapping.py)
- [tests/unit/evolution/test_generation_watchdog.py](tests/unit/evolution/test_generation_watchdog.py)
- [tests/unit/evolution/test_material_progress.py](tests/unit/evolution/test_material_progress.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/test_evolve_step.py](tests/unit/test_evolve_step.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)

</details>



## Purpose and Scope

This document describes the **Evolutionary Loop** subsystem, which implements the generational refinement cycle at the heart of Ouroboros. The Evolutionary Loop orchestrates the Wonder → Reflect → Seed → Execute → Evaluate cycle that transforms user requirements into progressively refined implementations across multiple generations.

For information about the initial interview that produces the first seed, see [Interview Engine](#5.2.1). For details on execution of individual seeds, see [Orchestrator Runner](#5.2.2). For the evaluation process that assesses each generation, see [Evaluation Pipeline](#5.2.6).

**Sources:** [src/ouroboros/evolution/loop.py:1-12]()

---

## Architectural Overview

The Evolutionary Loop serves as the central orchestrator that coordinates multiple subsystems to implement a closed feedback cycle. It manages state across generations, detects convergence, and handles both continuous execution (`run()`) and stateless single-step execution (`evolve_step()`).

### Component Relationships

```mermaid
graph TB
    subgraph "Evolutionary Loop Orchestration"
        EL["EvolutionaryLoop"]
        Config["EvolutionaryLoopConfig"]
        CC["ConvergenceCriteria"]
        WD["GenerationProgressWatchdog"]
    end
    
    subgraph "Generation Phases"
        WE["WonderEngine"]
        RE["ReflectEngine"]
        SG["SeedGenerator"]
        Exec["OrchestratorRunner"]
        EP["EvaluationPipeline"]
        Val["Validator"]
    end
    
    subgraph "State Management"
        ES["EventStore"]
        LP["LineageProjector"]
        OL["OntologyLineage"]
    end
    
    subgraph "Outputs"
        WO["WonderOutput"]
        RO["ReflectOutput"]
        GR["GenerationResult"]
        ER["EvolutionaryResult"]
        SR["StepResult"]
    end
    
    EL -->|"uses"| WE
    EL -->|"uses"| RE
    EL -->|"uses"| SG
    EL -->|"uses"| Exec
    EL -->|"uses"| EP
    EL -->|"uses"| Val
    EL -->|"uses"| CC
    EL -->|"monitors with"| WD
    EL -->|"configures"| Config
    
    EL -->|"appends events"| ES
    EL -->|"replays lineage"| ES
    LP -->|"reconstructs from"| ES
    LP -->|"builds"| OL
    
    WE -->|"produces"| WO
    RE -->|"produces"| RO
    EL -->|"produces"| GR
    EL -->|"produces"| ER
    EL -->|"produces"| SR
    
    CC -->|"evaluates"| OL
    CC -->|"checks"| WO
```

**Sources:** [src/ouroboros/evolution/loop.py:181-209](), [src/ouroboros/evolution/projector.py:31-40](), [src/ouroboros/evolution/watchdog.py:53-74]()

---

## Generation Lifecycle

The Evolutionary Loop executes different phases depending on generation number. Generation 1 starts from a user-provided seed (from interview), while Generation 2+ autonomously evolve through Wonder and Reflect.

### Generation Flow by Type

```mermaid
graph TB
    subgraph "Generation 1 Flow"
        G1Start["Initial Seed<br/>from Interview"]
        G1Exec["Execute(Seed₁)<br/>OrchestratorRunner"]
        G1Eval["Evaluate(output)<br/>EvaluationPipeline"]
        G1Record["Record GenerationRecord<br/>emit events"]
        
        G1Start --> G1Exec
        G1Exec --> G1Eval
        G1Eval --> G1Record
    end
    
    subgraph "Generation N Flow (N > 1)"
        GNWonder["Wonder(Oₙ, Eₙ)<br/>WonderEngine.wonder()"]
        GNReflect["Reflect(Seedₙ, output, Eₙ, wonder)<br/>ReflectEngine.reflect()"]
        GNSeed["Generate Seed(Oₙ₊₁)<br/>SeedGenerator"]
        GNExec["Execute(Seedₙ₊₁)<br/>OrchestratorRunner"]
        GNVal["Validate(output)<br/>Validator"]
        GNEval["Evaluate(output)<br/>EvaluationPipeline"]
        GNRecord["Record GenerationRecord<br/>emit events"]
        
        GNWonder --> GNReflect
        GNReflect --> GNSeed
        GNSeed --> GNExec
        GNExec --> GNVal
        GNVal --> GNEval
        GNEval --> GNRecord
    end
    
    subgraph "Convergence Check"
        Check{"ConvergenceCriteria<br/>evaluate()"}
        Continue["action = CONTINUE"]
        Converged["action = CONVERGED"]
        Stagnated["action = STAGNATED"]
        Exhausted["action = EXHAUSTED"]
        
        G1Record --> Check
        GNRecord --> Check
        Check -->|"similarity < 0.95"| Continue
        Check -->|"similarity ≥ 0.95"| Converged
        Check -->|"stagnation detected"| Stagnated
        Check -->|"max generations"| Exhausted
    end
```

**Sources:** [src/ouroboros/evolution/loop.py:182-197](), [src/ouroboros/evolution/loop.py:132-140]()

---

## Core Components

### EvolutionaryLoop Class

The `EvolutionaryLoop` class is the main orchestrator located in [src/ouroboros/evolution/loop.py:181-209](). It manages generation execution, convergence detection, and event emission.

| Component | Type | Purpose |
|-----------|------|---------|
| `event_store` | `EventStore` | Persists generation events and enables stateless replay [src/ouroboros/persistence/event_store.py:52-146]() |
| `config` | `EvolutionaryLoopConfig` | Controls loop behavior (max generations, convergence threshold) [src/ouroboros/evolution/loop.py:81-102]() |
| `wonder_engine` | `WonderEngine` | Identifies ontological gaps for Gen 2+ [src/ouroboros/evolution/wonder.py:51-143]() |
| `reflect_engine` | `ReflectEngine` | Proposes ontology mutations for Gen 2+ [src/ouroboros/evolution/reflect.py:65-173]() |
| `seed_generator` | `Any` | Creates evolved seeds from reflect output |
| `executor` | `Any` | Executes seeds (typically `OrchestratorRunner`) |
| `evaluator` | `Any` | Evaluates execution results (typically `EvaluationPipeline`) |
| `validator` | `Any` | Reconciles parallel execution artifacts |
| `watchdog` | `GenerationProgressWatchdog` | Monitors for material progress and timeouts [src/ouroboros/evolution/watchdog.py:53-74]() |

**Sources:** [src/ouroboros/evolution/loop.py:199-209]()

### EvolutionaryLoopConfig

Configuration dataclass that controls loop termination and behavior:

```python
@dataclass
class EvolutionaryLoopConfig:
    max_generations: int = 30
    convergence_threshold: float = 0.95
    stagnation_window: int = 3
    min_generations: int = 3
    generation_timeout_seconds: int = 0
    runtime_controls: RuntimeControlsConfig = field(default_factory=_default_runtime_controls)
    enable_oscillation_detection: bool = True
    eval_gate_enabled: bool = True
    eval_min_score: float = 0.7
```

**Sources:** [src/ouroboros/evolution/loop.py:81-93]()

### Result Types

The loop produces structured result types for different execution patterns:

| Type | Purpose | Key Fields |
|------|---------|------------|
| `GenerationResult` | Single generation outcome | `generation_number`, `seed`, `execution_output`, `evaluation_summary`, `wonder_output`, `reflect_output`, `ontology_delta` [src/ouroboros/evolution/loop.py:106-119]() |
| `EvolutionaryResult` | Full loop completion | `lineage`, `total_generations`, `converged`, `final_seed`, `generation_results` [src/ouroboros/evolution/loop.py:122-129]() |
| `StepResult` | Single `evolve_step()` call | `generation_result`, `convergence_signal`, `lineage`, `action`, `next_generation` [src/ouroboros/evolution/loop.py:144-152]() |
| `StepAction` | Next action directive | `CONTINUE`, `CONVERGED`, `STAGNATED`, `EXHAUSTED`, `FAILED`, `INTERRUPTED` [src/ouroboros/evolution/loop.py:132-140]() |

**Sources:** [src/ouroboros/evolution/loop.py:106-152]()

---

## Wonder Phase: Identifying Ontological Gaps

The **Wonder Phase** examines the current ontology and evaluation results to identify what is still unknown. It asks Socratic questions about the domain rather than implementation details.

### WonderEngine Architecture

```mermaid
graph TB
    subgraph "WonderEngine Inputs"
        CO["current_ontology<br/>OntologySchema"]
        ES["evaluation_summary<br/>EvaluationSummary"]
        EO["execution_output<br/>str"]
        Lin["lineage<br/>OntologyLineage"]
    end
    
    subgraph "WonderEngine Process"
        WE["WonderEngine"]
        SP["_system_prompt<br/>Socratic questioning"]
        BP["_build_prompt<br/>Context assembly"]
        LLM["LLMAdapter.complete"]
        Parse["_parse_response<br/>JSON extraction"]
        Degrade["_degraded_output<br/>Heuristic fallback"]
    end
    
    subgraph "WonderOutput"
        Questions["questions<br/>tuple of str"]
        Tensions["ontology_tensions<br/>tuple of str"]
        Continue["should_continue<br/>bool"]
        Reason["reasoning<br/>str"]
    end
    
    CO --> BP
    ES --> BP
    EO --> BP
    Lin --> BP
    
    SP --> WE
    BP --> LLM
    LLM -->|"success"| Parse
    LLM -->|"failure"| Degrade
    Parse --> Questions
    Parse --> Tensions
    Parse --> Continue
    Parse --> Reason
    Degrade --> Questions
```

**Sources:** [src/ouroboros/evolution/wonder.py:51-66](), [src/ouroboros/evolution/wonder.py:145-192]()

### Backend Drift and Adapter Freshness

`WonderEngine` and `ReflectEngine` implement logic to handle changes in the LLM backend during execution. If `adapter_factory` is provided, the engine invokes it per call to ensure the live configuration is honored. If the backend drifts from the captured state, the adapter is rebuilt via `create_llm_adapter`.

**Sources:** [src/ouroboros/evolution/wonder.py:88-135](), [src/ouroboros/evolution/reflect.py:116-164]()

### Degraded Mode

If the LLM call fails, Wonder enters **degraded mode** with heuristic question generation based on evaluation gaps to avoid halting the loop. This emits a `lineage_wonder_degraded` event.

**Sources:** [src/ouroboros/evolution/wonder.py:57-59](), [src/ouroboros/evolution/wonder.py:185-190]()

---

## Reflect Phase: Ontological Evolution

The **Reflect Phase** examines execution results, evaluation feedback, and Wonder questions to propose specific ontology mutations and refined acceptance criteria for the next generation.

### ReflectEngine Architecture

```mermaid
graph TB
    subgraph "ReflectEngine Inputs"
        CS["current_seed<br/>Seed"]
        EO["execution_output<br/>str"]
        EV["evaluation_summary<br/>EvaluationSummary"]
        WO["wonder_output<br/>WonderOutput"]
        Lin["lineage<br/>OntologyLineage"]
    end
    
    subgraph "ReflectEngine Process"
        RE["ReflectEngine"]
        SP["_system_prompt<br/>Ontological thinking"]
        BP["_build_prompt<br/>Context assembly"]
        LLM["LLMAdapter.complete"]
        Parse["_parse_response<br/>JSON + validation"]
    end
    
    subgraph "ReflectOutput"
        RG["refined_goal<br/>str"]
        RC["refined_constraints<br/>tuple of str"]
        RAC["refined_acs<br/>tuple of str"]
        OM["ontology_mutations<br/>tuple of OntologyMutation"]
        Rsn["reasoning<br/>str"]
    end
    
    CS --> BP
    EO --> BP
    EV --> BP
    WO --> BP
    Lin --> BP
    
    SP --> RE
    BP --> LLM
    LLM --> Parse
    Parse --> RG
    Parse --> RC
    Parse --> RAC
    Parse --> OM
    Parse --> Rsn
```

**Sources:** [src/ouroboros/evolution/reflect.py:65-87](), [src/ouroboros/evolution/reflect.py:174-181]()

### OntologyMutation Structure

Each mutation specifies a precise change to the ontology schema:

```python
class OntologyMutation(BaseModel, frozen=True):
    action: MutationAction  # "add" | "modify" | "remove"
    field_name: str
    field_type: str | None = None
    description: str | None = None
    reason: str = ""
```

**Sources:** [src/ouroboros/evolution/reflect.py:40-48](), [src/ouroboros/core/lineage.py:47-52]()

---

## Directive Mapping and Control Plane

The system translates `StepAction` outcomes and `GenerationProgressWatchdog` timeouts into a unified `Directive` vocabulary for the control plane.

| `StepAction` | `Directive` | Terminal? |
|--------------|-------------|-----------|
| `CONVERGED`  | `CONVERGE`  | Yes       |
| `STAGNATED`  | `UNSTUCK`   | No        |
| `EXHAUSTED`  | `CANCEL`    | Yes       |
| `FAILED`     | `RETRY` / `CANCEL` | Budget dependent |
| `INTERRUPTED`| `CANCEL`    | Yes       |

**Sources:** [src/ouroboros/evolution/directive_mapping.py:44-98](), [src/ouroboros/evolution/directive_mapping.py:101-108]()

### Watchdog Integration

The `GenerationProgressWatchdog` monitors for absolute time limits (`safety_timeout`), inactivity (`idle_timeout`), and lack of progress (`no_material_progress_timeout`). These are mapped to `CANCEL` or `UNSTUCK` directives.

**Sources:** [src/ouroboros/evolution/directive_mapping.py:149-173](), [src/ouroboros/evolution/loop.py:166-174](), [src/ouroboros/evolution/watchdog.py:100-168]()

---

## Stateless Execution and Persistence

The Evolutionary Loop is designed for resumability through the `EventStore`.

### Lineage Projection

The `LineageProjector` reconstructs the state of an `OntologyLineage` by replaying events from the `EventStore`. It handles:
- `lineage.created`: Initializing the lineage [src/ouroboros/events/lineage.py:13-25]().
- `lineage.generation.completed`: Adding completed generation records [src/ouroboros/events/lineage.py:47-80]().
- `lineage.generation.interrupted`: Tracking partial progress for resume [src/ouroboros/events/lineage.py:116-149]().

**Sources:** [src/ouroboros/evolution/projector.py:31-172]()

### Graceful Shutdown and Resume

The loop handles `SIGINT` (Ctrl+C) by setting a `_shutdown_requested` flag. If a generation is interrupted:
1. It emits a `lineage_generation_interrupted` event [src/ouroboros/events/lineage.py:116-149]().
2. It stores the `last_completed_phase` and the `seed_json` to enable phase-level resume.
3. `LineageProjector` marks the generation phase as `INTERRUPTED` [src/ouroboros/evolution/projector.py:144-169]().

**Sources:** [src/ouroboros/evolution/loop.py:154-157](), [src/ouroboros/core/lineage.py:33-44]()

---

# Page: Event Store and Persistence

# Event Store and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contributing/control-contract.md](docs/contributing/control-contract.md)
- [docs/rfc/interview-hardening.md](docs/rfc/interview-hardening.md)
- [src/ouroboros/auto/execution_acceptance.py](src/ouroboros/auto/execution_acceptance.py)
- [src/ouroboros/core/control_contract.py](src/ouroboros/core/control_contract.py)
- [src/ouroboros/core/errors.py](src/ouroboros/core/errors.py)
- [src/ouroboros/core/types.py](src/ouroboros/core/types.py)
- [src/ouroboros/events/control.py](src/ouroboros/events/control.py)
- [src/ouroboros/mcp/errors.py](src/ouroboros/mcp/errors.py)
- [src/ouroboros/mcp/tools/job_handlers.py](src/ouroboros/mcp/tools/job_handlers.py)
- [src/ouroboros/persistence/checkpoint.py](src/ouroboros/persistence/checkpoint.py)
- [src/ouroboros/persistence/event_store.py](src/ouroboros/persistence/event_store.py)
- [src/ouroboros/persistence/uow.py](src/ouroboros/persistence/uow.py)
- [src/ouroboros/providers/claude_code_adapter.py](src/ouroboros/providers/claude_code_adapter.py)
- [src/ouroboros/secondary/scheduler.py](src/ouroboros/secondary/scheduler.py)
- [src/ouroboros/secondary/todo_registry.py](src/ouroboros/secondary/todo_registry.py)
- [tests/unit/auto/test_adapters_client_gates.py](tests/unit/auto/test_adapters_client_gates.py)
- [tests/unit/auto/test_adapters_ralph_poller.py](tests/unit/auto/test_adapters_ralph_poller.py)
- [tests/unit/auto/test_execution_acceptance.py](tests/unit/auto/test_execution_acceptance.py)
- [tests/unit/core/test_control_contract.py](tests/unit/core/test_control_contract.py)
- [tests/unit/events/test_control_events.py](tests/unit/events/test_control_events.py)
- [tests/unit/mcp/test_job_manager.py](tests/unit/mcp/test_job_manager.py)
- [tests/unit/mcp/tools/test_auto_interview_construction.py](tests/unit/mcp/tools/test_auto_interview_construction.py)
- [tests/unit/mcp/tools/test_start_auto.py](tests/unit/mcp/tools/test_start_auto.py)
- [tests/unit/persistence/test_checkpoint.py](tests/unit/persistence/test_checkpoint.py)
- [tests/unit/persistence/test_event_store.py](tests/unit/persistence/test_event_store.py)
- [tests/unit/providers/test_claude_code_adapter.py](tests/unit/providers/test_claude_code_adapter.py)

</details>



## Purpose and Scope

This document describes the event sourcing architecture and persistence layer in Ouroboros. All state changes in the system flow through the `EventStore`, which provides an append-only log of immutable events. State is never persisted directly; instead, read models are reconstructed on-demand by replaying events through projector functions. This architecture supports the evolutionary nature of Ouroboros by providing a complete audit trail of ontology mutations, execution results, and evaluation scores. It additionally incorporates a robust checkpointing system for workflow state recovery and integrity validation.

---

## Event Sourcing Architecture

Ouroboros uses **event sourcing** as its primary persistence pattern. Every state change is captured as an immutable event and appended to the event store. Read models are ephemeral and reconstructed by folding events through projector functions.

### Core Principles

| Principle | Implementation |
|-----------|----------------|
| **Append-Only** | Events are never modified or deleted after writing [src/ouroboros/persistence/event_store.py:101-103](). |
| **Immutable Events** | `BaseEvent` instances represent discrete state changes [src/ouroboros/persistence/event_store.py:24](). |
| **Payload Sanitization** | Replay-unsafe keys and raw subscribed event stream payloads are stripped before persistence to ensure the store contains only normalized records [src/ouroboros/persistence/event_store.py:191-197](). |
| **Event Replay** | Aggregates are reconstructed by replaying events filtered by `aggregate_type` and `aggregate_id` [src/ouroboros/persistence/event_store.py:112-113](). |

**Data Flow: Event Sourcing Lifecycle**
```mermaid
graph TB
    subgraph "Event_Append_Flow"
        StateChange["State Change<br/>(e.g., Job Progress Updated)"]
        EventFactory["BaseEvent<br/>(Normalization)"]
        EventStore_append["EventStore.append()<br/>(Transactional)"]
        SQLite["SQLite Database<br/>~/.ouroboros/ouroboros.db<br/>events_table"]
    end
    
    subgraph "State_Reconstruction_Flow"
        Query["Query Request<br/>(e.g., Job Snapshot)"]
        Replay["EventStore.replay()<br/>aggregate_type + aggregate_id"]
        Projector["Job Projector<br/>(fold events → state)"]
        ReadModel["JobSnapshot<br/>(JobStatus, Message)"]
    end
    
    StateChange --> EventFactory
    EventFactory --> EventStore_append
    EventStore_append --> SQLite
    
    Query --> Replay
    Replay --> Projector
    SQLite --> Projector
    Projector --> ReadModel
```
**Sources:** [src/ouroboros/persistence/event_store.py:100-117](), [src/ouroboros/mcp/job_manager.py:14](), [src/ouroboros/persistence/schema.py:25]()

---

## EventStore Implementation

The `EventStore` class provides async methods for appending and replaying events using SQLAlchemy Core with an `aiosqlite` backend. It handles transaction management and strict payload sanitization.

### Initialization and Configuration

The `EventStore` defaults to a local SQLite database at `~/.ouroboros/ouroboros.db` [src/ouroboros/persistence/event_store.py:143-146](). It supports a strict `read_only` mode which rewrites the URL to enforce the contract at the connection layer via `mode=ro` [src/ouroboros/persistence/event_store.py:149-152]().

### Core Operations

| Operation | Method | Behavior |
|-----------|--------|----------|
| **Append** | `append(event)` | Persists a single `BaseEvent`. It strictly rejects raw subscribed event stream payloads to prevent circular dependencies or bloat [src/ouroboros/persistence/event_store.py:191-197](). |
| **Replay** | `replay(agg_type, agg_id)` | Retrieves events for a specific aggregate ordered by their sequence in the store [src/ouroboros/persistence/event_store.py:112-113](). |
| **Query** | `query_events(...)` | Provides filtered access to events by type, ID, or time range for complex reconstructions like job monitoring [src/ouroboros/mcp/tools/job_handlers.py:168-173](). |

**Code Entity Mapping: Persistence Layer**
```mermaid
classDiagram
    class EventStore {
        +initialize(create_schema: bool)
        +append(event: BaseEvent)
        +replay(aggregate_type: str, aggregate_id: str)
        +query_events(aggregate_id: str, event_type: str)
        -_coerce_to_readonly_url(database_url: str)
    }
    class BaseEvent {
        +id: str
        +type: str
        +aggregate_type: str
        +aggregate_id: str
        +data: dict
        +timestamp: datetime
    }
    class events_table {
        +id: Integer
        +event_type: String
        +aggregate_id: String
        +payload: JSON
    }
    EventStore ..> BaseEvent : manages
    BaseEvent ..> events_table : persists to
```
**Sources:** [src/ouroboros/persistence/event_store.py:99-175](), [src/ouroboros/persistence/schema.py:25](), [src/ouroboros/events/base.py:24]()

---

## Job and Execution Persistence

Background operations, such as those triggered by `ooo auto` or `ooo run`, rely on the `EventStore` to maintain job state across process restarts.

### Job Management
The `JobManager` uses the `EventStore` to track the lifecycle of background tasks [src/ouroboros/mcp/job_manager.py:76](). It persists events such as `mcp.job.started`, `mcp.job.completed`, and `mcp.job.failed` [tests/unit/mcp/test_job_manager.py:193-194](). 

### State Reconstruction
When a user queries a job's status via the MCP `JobStatusHandler`, the system:
1. Replays events for the job's `aggregate_id` [src/ouroboros/mcp/tools/job_handlers.py:153-154]().
2. Filters for progress updates like `workflow.progress.updated` or `execution.subtask.updated` [src/ouroboros/mcp/tools/job_handlers.py:46-51]().
3. Derives a `JobSnapshot` containing the current status and a human-readable summary [src/ouroboros/mcp/job_manager.py:30]().

**Sources:** [src/ouroboros/mcp/job_manager.py:14-31](), [src/ouroboros/mcp/tools/job_handlers.py:4-13](), [tests/unit/mcp/test_job_manager.py:76-87]()

---

## Checkpoint System

The `CheckpointStore` provides a secondary persistence mechanism for heavy workflow state that requires integrity validation and rollback capabilities.

### CheckpointData and Integrity
`CheckpointData` is an immutable model containing `seed_id`, `phase`, `state`, and a SHA-256 `hash` [src/ouroboros/persistence/checkpoint.py:29-44](). Integrity is validated by recomputing the hash of the serialized state and comparing it to the stored hash [src/ouroboros/persistence/checkpoint.py:77-94]().

### Recovery and Rollback
The `CheckpointStore` supports rollback up to 3 levels (`MAX_ROLLBACK_DEPTH`) [src/ouroboros/persistence/checkpoint.py:151](). If the latest checkpoint is corrupted (hash mismatch), the system can fall back to previous valid versions stored with numeric suffixes (e.g., `.json.1`, `.json.2`) [src/ouroboros/persistence/checkpoint.py:172-173]().

**Checkpoint Lifecycle**
1. **Create**: `CheckpointData.create()` generates timestamp and hash [src/ouroboros/persistence/checkpoint.py:47-75]().
2. **Save**: `CheckpointStore.save()` writes to `~/.ouroboros/data/checkpoints/` using a `file_lock` to prevent concurrent write corruption [src/ouroboros/persistence/checkpoint.py:133-143]().
3. **Load**: `CheckpointStore.load()` performs integrity checks and triggers recovery logic if the primary file is missing or invalid [src/ouroboros/persistence/checkpoint.py:145-149]().

**Sources:** [src/ouroboros/persistence/checkpoint.py:28-175](), [tests/unit/persistence/test_checkpoint.py:38-71]()

---

# Page: MCP Server and Tools

# MCP Server and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/cli/commands/mcp.py](src/ouroboros/cli/commands/mcp.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/server/protocol.py](src/ouroboros/mcp/server/protocol.py)
- [src/ouroboros/mcp/server/security.py](src/ouroboros/mcp/server/security.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/orchestrator/agent_runtime_context.py](src/ouroboros/orchestrator/agent_runtime_context.py)
- [src/ouroboros/orchestrator/control_bus.py](src/ouroboros/orchestrator/control_bus.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/cli/test_mcp_nested_guard.py](tests/unit/cli/test_mcp_nested_guard.py)
- [tests/unit/mcp/server/test_adapter.py](tests/unit/mcp/server/test_adapter.py)
- [tests/unit/mcp/server/test_security.py](tests/unit/mcp/server/test_security.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/orchestrator/test_agent_runtime_context.py](tests/unit/orchestrator/test_agent_runtime_context.py)
- [tests/unit/orchestrator/test_control_bus.py](tests/unit/orchestrator/test_control_bus.py)

</details>



## Purpose and Scope

This document describes the MCP (Model Context Protocol) server architecture and the suite of tools exposed by Ouroboros. The MCP server provides a standardized interface for external clients (like Claude Desktop) to access Ouroboros functionality through JSON-RPC protocol handlers. This page covers the `MCPServerAdapter` implementation, the security layer, tool registration patterns, and the integration with specialized handlers for authoring, execution, and evolution.

For information about how the MCP server integrates with the CLI commands, see [Command Overview](). For details on the execution engine that powers the `execute_seed` tool, see [Orchestrator Runner](). For event persistence used by status and query tools, see [Event Store and Persistence]().

---

## MCP Server Architecture

The MCP server is implemented as an adapter over the `FastMCP` library, providing JSON-RPC endpoints for tools, resources, and prompts. The server supports three transport modes: `stdio` (for Claude Desktop integration), `sse` (Server-Sent Events), and `streamable-http` [src/ouroboros/mcp/server/adapter.py:45]().

### Core Components

**MCPServerAdapter** [src/ouroboros/mcp/server/adapter.py:214-411]()
The main server implementation that:
- Registers tool, resource, and prompt handlers using `register_tool`, `register_resource`, and `register_prompt` [src/ouroboros/mcp/server/adapter.py:269-322]().
- Manages the FastMCP server lifecycle and transport validation [src/ouroboros/mcp/server/adapter.py:109-118]().
- Handles tool signature generation for correct JSON schema inference, ensuring flat argument dictionaries for clients [src/ouroboros/mcp/server/adapter.py:165-176]().
- Converts internal `Result` types to `MCPToolResult` protocol responses while preserving metadata [src/ouroboros/mcp/server/adapter.py:69-81]().

**SecurityLayer** [src/ouroboros/mcp/server/security.py:437-530]()
Enforces authentication, authorization, and rate limiting before requests reach the tool handlers.

**ControlBus** [src/ouroboros/orchestrator/control_bus.py:83-100]()
An in-process concurrent publish/subscribe surface for control events (e.g., `control.directive.emitted`). It allows handlers to react to system directives without blocking the primary execution flow [src/ouroboros/orchestrator/control_bus.py:3-8]().

### Architecture Diagram: Code Entity Space

This diagram shows how high-level MCP concepts map to specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "MCP Protocol Entry"
        [Adapter] --> ["MCPServerAdapter (adapter.py)"]
        [CreateServer] --> ["create_ouroboros_server() (adapter.py)"]
    end
    
    subgraph "Reactive Surface"
        [Bus] --> ["ControlBus (control_bus.py)"]
        [Pub] --> ["ControlBus.publish() (control_bus.py)"]
    end
    
    subgraph "Tool Logic"
        [Definitions] --> ["get_ouroboros_tools() (definitions.py)"]
        [Authoring] --> ["InterviewHandler (authoring_handlers.py)"]
        [PMAuthoring] --> ["PMInterviewHandler (pm_handler.py)"]
        [ExecHandler] --> ["ExecuteSeedHandler (execution_handlers.py)"]
    end

    [CreateServer] --> [Adapter]
    [Adapter] --> [Definitions]
    [Definitions] --> [Authoring]
    [Definitions] --> [PMAuthoring]
    [Definitions] --> [ExecHandler]
    [ExecHandler] --> [Bus]
```
**Sources:** [src/ouroboros/mcp/server/adapter.py:214-411](), [src/ouroboros/mcp/tools/definitions.py:26-62](), [src/ouroboros/orchestrator/control_bus.py:83-164]()

---

## Tool Registration and Handler Pattern

Ouroboros uses a decentralized handler pattern where each tool's logic is encapsulated in a dedicated class.

### Signature Inference and Sanitization
FastMCP generates JSON schemas from Python function signatures. To ensure clients can send flat argument dictionaries, `MCPServerAdapter` dynamically builds signatures using `inspect.Signature` [src/ouroboros/mcp/server/adapter.py:165-176](). It also sanitizes parameter names to ensure they are valid Python identifiers (e.g., converting `file-path` to `file_path`) while maintaining a mapping to the original MCP parameter names via `_build_tool_signature_with_aliases` [src/ouroboros/mcp/server/adapter.py:196-203]().

### Tool Handler Implementation
Each handler must implement a `definition` property and a `handle` method [src/ouroboros/mcp/server/protocol.py]().

| Component | Role | Code Reference |
|-----------|------|----------------|
| `definition` | Returns `MCPToolDefinition` (metadata) | [src/ouroboros/mcp/tools/authoring_handlers.py:255-275]() |
| `handle` | Executes tool logic and returns `Result` | [src/ouroboros/mcp/tools/authoring_handlers.py:277-310]() |

**Sources:** [src/ouroboros/mcp/server/adapter.py:165-207](), [src/ouroboros/mcp/tools/authoring_handlers.py:255-310](), [tests/unit/mcp/tools/test_definitions.py:77-80]()

---

## Authoring and PM Tools

The authoring phase is handled by specialized interview engines that crystallize natural language into seeds.

### Interview and Seed Generation
- **`InterviewHandler`**: Manages interactive requirement-clarification interviews using `InterviewEngine` [src/ouroboros/mcp/tools/authoring_handlers.py:5-6](). It tracks `InterviewState` and detects completion signals like "done" or "generate seed" [src/ouroboros/mcp/tools/authoring_handlers.py:151-175]().
- **`GenerateSeedHandler`**: Converts completed interviews into immutable Seeds. It requires specific client-side gates to be acknowledged, such as `seed_ready_acceptance_guard` [src/ouroboros/mcp/tools/authoring_handlers.py:83-89]().
- **`PMInterviewHandler`**: A specialized handler for product-manager-focused interviews. It tracks `decide_later_items` and computes diffs for deferred requirements [src/ouroboros/mcp/tools/pm_handler.py:8-12]().

**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:1-175](), [src/ouroboros/mcp/tools/pm_handler.py:1-17]()

---

## Tool Catalog and Execution Flow

The system provides a wide range of tools for the evolutionary loop, managed via convenience factories in `definitions.py` [src/ouroboros/mcp/tools/definitions.py:86-226]().

### Key Handlers
- **`ouroboros_execute_seed`**: Synchronous execution of a task specification. It accepts either `seed_content` or `seed_path` [tests/unit/mcp/tools/test_definitions.py:82-98]().
- **`ouroboros_qa`**: Evaluates code or document artifacts against a `quality_bar` [tests/unit/mcp/tools/test_handler_subagent_wiring.py:50-61]().
- **`ouroboros_lateral_think`**: Invokes lateral thinking personas to break stagnation patterns [src/ouroboros/mcp/tools/definitions.py:34]().
- **`ouroboros_query_events`**: Queries the `EventStore` for historical session data [src/ouroboros/mcp/tools/definitions.py:182-186]().

### Natural Language to Code Mapping
This diagram bridges the natural language "triggers" to the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Triggers"
        [T1] --> ["'start interview'"]
        [T2] --> ["'run this seed'"]
        [T3] --> ["'pm interview'"]
    end

    subgraph "MCP Tool Layer"
        [M1] --> ["ouroboros_interview"]
        [M2] --> ["ouroboros_execute_seed"]
        [M3] --> ["ouroboros_pm_interview"]
    end

    subgraph "Code Entity Space"
        [C1] --> ["InterviewHandler.handle() (authoring_handlers.py)"]
        [C2] --> ["ExecuteSeedHandler.handle() (execution_handlers.py)"]
        [C3] --> ["PMInterviewHandler.handle() (pm_handler.py)"]
    end

    [T1] --> [M1]
    [M1] --> [C1]
    [T2] --> [M2]
    [M2] --> [C2]
    [T3] --> [M3]
    [M3] --> [C3]
```
**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:277-310](), [src/ouroboros/mcp/tools/pm_handler.py:197-205](), [tests/unit/mcp/tools/test_definitions.py:77-117]()

---

## Subagent Dispatch and Plugin Mode

To support restrictive environments (like the Claude Desktop plugin), many handlers implement a "Subagent Dispatch" pattern [tests/unit/mcp/tools/test_handler_subagent_wiring.py:3-9]().

### Plugin Delegation
When running in `plugin` mode, handlers like `QAHandler` or `GenerateSeedHandler` do not call LLMs directly. Instead, they return an `_subagent` payload in the `MCPToolResult` metadata [tests/unit/mcp/tools/test_handler_subagent_wiring.py:59-61](). This payload instructs the host client (e.g., Claude) to execute the tool using its own internal agent, passing along the necessary context [src/ouroboros/mcp/tools/authoring_handlers.py:44-50]().

### Job Management
For long-running tasks like evolution, `StartExecuteSeedHandler` and `StartEvolveStepHandler` manage job IDs. In plugin mode, these handlers return a `delegated_to_plugin` status and a `None` job ID, as the host client is responsible for tracking the execution [tests/unit/mcp/tools/test_round5_fixes.py:79-87]().

**Sources:** [src/ouroboros/mcp/tools/authoring_handlers.py:44-50](), [tests/unit/mcp/tools/test_handler_subagent_wiring.py:1-91](), [tests/unit/mcp/tools/test_round5_fixes.py:57-97]()

---

# Page: Evaluation Pipeline

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agentos/projection-followups.md](docs/agentos/projection-followups.md)
- [docs/agentos/workflow-ir-projection-mapping.md](docs/agentos/workflow-ir-projection-mapping.md)
- [src/ouroboros/bigbang/explore.py](src/ouroboros/bigbang/explore.py)
- [src/ouroboros/core/ontology_questions.py](src/ouroboros/core/ontology_questions.py)
- [src/ouroboros/evaluation/consensus.py](src/ouroboros/evaluation/consensus.py)
- [src/ouroboros/evaluation/models.py](src/ouroboros/evaluation/models.py)
- [src/ouroboros/evaluation/pipeline.py](src/ouroboros/evaluation/pipeline.py)
- [src/ouroboros/evaluation/semantic.py](src/ouroboros/evaluation/semantic.py)
- [src/ouroboros/evaluation/trigger.py](src/ouroboros/evaluation/trigger.py)
- [src/ouroboros/events/evaluation.py](src/ouroboros/events/evaluation.py)
- [src/ouroboros/harness/projection_builder.py](src/ouroboros/harness/projection_builder.py)
- [src/ouroboros/mcp/tools/projection_handlers.py](src/ouroboros/mcp/tools/projection_handlers.py)
- [src/ouroboros/strategies/devil_advocate.py](src/ouroboros/strategies/devil_advocate.py)
- [tests/fixtures/projection/mechanical_evaluation_events.json](tests/fixtures/projection/mechanical_evaluation_events.json)
- [tests/integration/test_ir_projection_consistency.py](tests/integration/test_ir_projection_consistency.py)
- [tests/unit/core/test_ontology_questions.py](tests/unit/core/test_ontology_questions.py)
- [tests/unit/evaluation/test_artifact_collector_file_prefix.py](tests/unit/evaluation/test_artifact_collector_file_prefix.py)
- [tests/unit/evaluation/test_consensus.py](tests/unit/evaluation/test_consensus.py)
- [tests/unit/evaluation/test_pipeline_trigger_consensus.py](tests/unit/evaluation/test_pipeline_trigger_consensus.py)
- [tests/unit/evaluation/test_review_fixes.py](tests/unit/evaluation/test_review_fixes.py)
- [tests/unit/evaluation/test_semantic.py](tests/unit/evaluation/test_semantic.py)
- [tests/unit/evaluation/test_trigger.py](tests/unit/evaluation/test_trigger.py)
- [tests/unit/evaluation/test_trigger_consensus.py](tests/unit/evaluation/test_trigger_consensus.py)
- [tests/unit/harness/test_projection_builder.py](tests/unit/harness/test_projection_builder.py)
- [tests/unit/mcp/tools/test_checklist_verify.py](tests/unit/mcp/tools/test_checklist_verify.py)
- [tests/unit/mcp/tools/test_evaluate_multi_ac.py](tests/unit/mcp/tools/test_evaluate_multi_ac.py)

</details>



The Evaluation Pipeline is a three-stage verification system that validates execution artifacts against seed specifications. It orchestrates mechanical checks ($0 cost), semantic LLM evaluation (Standard tier), and optional multi-model consensus voting (Frontier tier) to determine whether an execution meets its acceptance criteria.

For post-execution quality assurance within the MCP server, see the `EvaluateHandler` tool in [5.2.5](). For drift measurement and observability, see [6.5]().

---

## Pipeline Architecture

The evaluation pipeline implements a staged gate pattern where each stage must pass before advancing to the next. Stage 3 (Consensus) is only triggered under specific uncertainty conditions or manual overrides.

### Three-Stage Flow Diagram

```mermaid
graph TB
    Input["EvaluationContext<br/>(execution_id, artifact,<br/>current_ac, seed)"]
    
    subgraph Stage1["Stage 1: Mechanical ($0)"]
        S1Start["MechanicalVerifier.verify()"]
        S1Checks["Run checks:<br/>LINT, BUILD, TEST,<br/>STATIC, COVERAGE"]
        S1Result["MechanicalResult<br/>(passed, checks, coverage)"]
        S1Gate{"passed?"}
    end
    
    subgraph Stage2["Stage 2: Semantic (Standard)"]
        S2Start["SemanticEvaluator.evaluate()"]
        S2LLM["LLM call:<br/>AC compliance,<br/>goal alignment,<br/>drift scoring"]
        S2Result["SemanticResult<br/>(score, compliance,<br/>drift, reasoning)"]
        S2Gate{"compliance?"}
    end
    
    subgraph Trigger["Consensus Trigger"]
        TriggerCheck["ConsensusTrigger.evaluate()"]
        TriggerDecision{"should_trigger?"}
    end
    
    subgraph Stage3["Stage 3: Consensus (3x Frontier)"]
        S3Start["ConsensusEvaluator.evaluate()"]
        S3Votes["3 LLM calls:<br/>Advocate, Devil's Advocate,<br/>Judge"]
        S3Result["ConsensusResult<br/>(approved, votes,<br/>majority_ratio)"]
    end
    
    FinalOK["EvaluationResult<br/>final_approved=true<br/>highest_stage=2/3"]
    FinalFail["EvaluationResult<br/>final_approved=false<br/>failure_reason"]
    
    Input --> S1Start
    S1Start --> S1Checks
    S1Checks --> S1Result
    S1Result --> S1Gate
    S1Gate -->|"false"| FinalFail
    S1Gate -->|"true"| S2Start
    
    S2Start --> S2LLM
    S2LLM --> S2Result
    S2Result --> S2Gate
    S2Gate -->|"false"| FinalFail
    S2Gate -->|"true"| TriggerCheck
    
    TriggerCheck --> TriggerDecision
    TriggerDecision -->|"false"| FinalOK
    TriggerDecision -->|"true"| S3Start
    
    S3Start --> S3Votes
    S3Votes --> S3Result
    S3Result --> FinalOK
```

**Sources:** [src/ouroboros/evaluation/pipeline.py:60-205](), [src/ouroboros/evaluation/models.py:18-133]()

---

## Core Components

### Class Relationships

```mermaid
classDiagram
    class EvaluationPipeline {
        -LLMAdapter _llm
        -PipelineConfig _config
        -MechanicalVerifier _mechanical
        -SemanticEvaluator _semantic
        -ConsensusEvaluator _consensus
        -ConsensusTrigger _trigger
        +evaluate(context) Result~EvaluationResult~
    }
    
    class PipelineConfig {
        +bool stage1_enabled
        +bool stage2_enabled
        +bool stage3_enabled
        +MechanicalConfig mechanical
        +SemanticConfig semantic
        +ConsensusConfig consensus
        +TriggerConfig trigger
    }
    
    class EvaluationContext {
        +str execution_id
        +str artifact
        +str current_ac
        +ArtifactBundle artifact_bundle
        +Seed seed
    }
    
    class EvaluationResult {
        +str execution_id
        +MechanicalResult stage1_result
        +SemanticResult stage2_result
        +ConsensusResult stage3_result
        +bool final_approved
        +list~BaseEvent~ events
    }
    
    class MechanicalResult {
        +bool passed
        +tuple~CheckResult~ checks
        +float coverage_score
    }
    
    class SemanticResult {
        +float score
        +bool ac_compliance
        +float goal_alignment
        +float drift_score
        +float uncertainty
        +float reward_hacking_risk
        +tuple~str~ questions_used
        +tuple~str~ evidence
    }
    
    EvaluationPipeline --> PipelineConfig
    EvaluationPipeline --> EvaluationContext
    EvaluationPipeline --> EvaluationResult
    EvaluationResult --> MechanicalResult
    EvaluationResult --> SemanticResult
```

**Sources:** [src/ouroboros/evaluation/pipeline.py:38-89](), [src/ouroboros/evaluation/models.py:76-148]()

---

## Stage 1: Mechanical Verification

Stage 1 runs deterministic, zero-cost checks using local tools. Ouroboros utilizes a `.ouroboros/mechanical.toml` file to define the specific commands for linting, building, and testing that are appropriate for the project.

### Configuration and Security

The `MechanicalVerifier` trusts the project's TOML configuration but enforces strict security boundaries via an allowlist of permitted executables (e.g., `uv`, `cargo`, `npm`, `go`, `pytest`). It specifically blocks absolute paths and shell operators like `&&` or `|` to prevent remote code execution.

| Check Type | TOML Key | Default Behavior |
|----------|--------|---------------|
| `LINT` | `lint` | Code style/formatting check [src/ouroboros/evaluation/models.py:51-51]() |
| `BUILD` | `build` | Compilation/build validation [src/ouroboros/evaluation/models.py:52-52]() |
| `TEST` | `test` | Unit and integration tests [src/ouroboros/evaluation/models.py:53-53]() |
| `STATIC` | `static` | Type checking/static analysis [src/ouroboros/evaluation/models.py:54-54]() |
| `COVERAGE` | `coverage` | Coverage threshold verification [src/ouroboros/evaluation/models.py:55-55]() |

**Sources:** [src/ouroboros/evaluation/models.py:40-56](), [src/ouroboros/evaluation/mechanical.py:16-19]()

---

## Stage 2: Semantic Evaluation

Stage 2 uses an LLM (Standard tier) to evaluate whether the artifact semantically satisfies the acceptance criteria. The `SemanticEvaluator` builds a detailed prompt including the artifact content, original goal, and specific acceptance criteria [src/ouroboros/evaluation/semantic.py:97-165]().

### Artifact Collection

The `ArtifactCollector` extracts file paths from tool calls. It reads the actual source files and bundles them into an `ArtifactBundle` [src/ouroboros/evaluation/semantic.py:117-129](). This allows the evaluator to inspect the real code rather than just a summary. When file artifacts are available, the pipeline omits inline artifact text in favor of file-based evaluation to keep prompts manageable [src/ouroboros/evaluation/semantic.py:97-104]().

**Sources:** [src/ouroboros/evaluation/semantic.py:97-134]()

### Anti-Gaming Mechanisms

To prevent "reward hacking" (where an agent appears to solve a task through hardcoded values or placeholders), the evaluator must:
1. **Show Evidence**: Populate `evidence` with concrete references to file snippets or observed behavior [src/ouroboros/evaluation/semantic.py:49-53]().
2. **Socratic Inquiry**: Populate `questions_used` with the ontology-gap questions it used to verify the artifact [src/ouroboros/evaluation/semantic.py:44-48]().
3. **Risk Scoring**: Assign a `reward_hacking_risk` score (0.0-1.0) [src/ouroboros/evaluation/semantic.py:39-42]().

**Sources:** [src/ouroboros/evaluation/models.py:99-133](), [src/ouroboros/evaluation/semantic.py:31-63]()

---

## Stage 3: Consensus

Stage 3 provides multi-model verification for complex or high-drift scenarios. It can operate in a simple voting mode or a deliberative mode [src/ouroboros/evaluation/consensus.py:3-17]().

### Deliberative Consensus

The deliberative mode involves role-based perspectives to ensure deep analysis:
*   **ADVOCATE**: Focuses on strengths and how the artifact meets criteria [src/ouroboros/evaluation/consensus.py:62-64]().
*   **DEVIL'S ADVOCATE**: Uses ontological questions (e.g., "Is this a root cause or a symptom?") to find hidden flaws [src/ouroboros/evaluation/consensus.py:67-71]().
*   **JUDGE**: Weighs both sides to provide a `FinalVerdict` (Approved, Rejected, or Conditional) [src/ouroboros/evaluation/consensus.py:74-79]().

The Devil's Advocate role is specifically powered by the `DevilAdvocateStrategy` which applies the `ONTOLOGICAL_QUESTIONS` framework [src/ouroboros/core/ontology_questions.py:201-216]().

**Sources:** [src/ouroboros/evaluation/consensus.py:3-80](), [src/ouroboros/core/ontology_questions.py:201-216]()

### Consensus Triggering

The `ConsensusTrigger` evaluates the `TriggerContext` (including `drift_score` and `uncertainty`) to decide if Stage 3 is required [src/ouroboros/evaluation/pipeline.py:188-200](). A manual override can be requested via the `trigger_consensus` flag in the context [src/ouroboros/evaluation/pipeline.py:177-184]().

**Sources:** [src/ouroboros/evaluation/pipeline.py:180-205]()

---

## MCP Tool Integration

The pipeline is exposed via the `EvaluateHandler` tool in the MCP server.

### Multi-AC Checklist

The `EvaluateHandler` supports an `acceptance_criteria` array. When multiple ACs are provided, the handler runs Stage 1 (Mechanical) once and then parallelizes Stage 2 (Semantic) for each criterion, sharing the mechanical results via the `stage1_result` injection parameter [src/ouroboros/evaluation/pipeline.py:103-115](). This relies on the invariant that Stage 1 checks (lint/build/test) are AC-agnostic quality gates [src/ouroboros/evaluation/pipeline.py:109-115]().

**Sources:** [src/ouroboros/evaluation/pipeline.py:100-120](), [tests/unit/mcp/tools/test_evaluate_multi_ac.py:104-133]()

---

## Verification Mechanisms and Event Sourcing

The evaluation pipeline is deeply integrated with the `EventStore`. All results are projected into a read-only vocabulary for auditing.

### Projection Mapping

The `ProjectionBuilder` walks an ordered sequence of `BaseEvent` records to produce `VerdictRecord` and `ArtifactRecord` rows.

```mermaid
graph LR
    subgraph Events["EventStore (Journal)"]
        E1["harness.artifact.recorded"]
        E2["evaluation.verdict.recorded"]
    end
    
    subgraph Builder["ProjectionBuilder.build()"]
        PB["ProjectionBuilder"]
    end
    
    subgraph Projection["Read Model Projection"]
        AR["ArtifactRecord"]
        VR["VerdictRecord"]
    end
    
    E1 --> PB
    E2 --> PB
    PB --> AR
    PB --> VR
```

| Event Type | Projection Target | Identifier Logic |
|------------|-------------------|------------------|
| `harness.artifact.recorded` | `ArtifactRecord` | Attached to the current `StepRecord` [src/ouroboros/harness/projection_builder.py:19-20]() |
| `evaluation.verdict.recorded` | `VerdictRecord` | Projected with snapshot-safe evidence links [src/ouroboros/harness/projection_builder.py:21-23]() |

**Sources:** [src/ouroboros/harness/projection_builder.py:1-64](), [docs/agentos/workflow-ir-projection-mapping.md:40-48]()

---

# Page: Data Flow and State Management

# Data Flow and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/contributing/agent-os-kernel-terminology.md](docs/contributing/agent-os-kernel-terminology.md)
- [docs/events.md](docs/events.md)
- [src/ouroboros/auto/execution_acceptance.py](src/ouroboros/auto/execution_acceptance.py)
- [src/ouroboros/events/base.py](src/ouroboros/events/base.py)
- [src/ouroboros/events/io.py](src/ouroboros/events/io.py)
- [src/ouroboros/mcp/tools/job_handlers.py](src/ouroboros/mcp/tools/job_handlers.py)
- [src/ouroboros/orchestrator/workflow_lifecycle.py](src/ouroboros/orchestrator/workflow_lifecycle.py)
- [src/ouroboros/persistence/event_store.py](src/ouroboros/persistence/event_store.py)
- [tests/unit/auto/test_adapters_client_gates.py](tests/unit/auto/test_adapters_client_gates.py)
- [tests/unit/auto/test_adapters_ralph_poller.py](tests/unit/auto/test_adapters_ralph_poller.py)
- [tests/unit/auto/test_execution_acceptance.py](tests/unit/auto/test_execution_acceptance.py)
- [tests/unit/events/test_base.py](tests/unit/events/test_base.py)
- [tests/unit/events/test_io_events.py](tests/unit/events/test_io_events.py)
- [tests/unit/mcp/test_job_manager.py](tests/unit/mcp/test_job_manager.py)
- [tests/unit/mcp/tools/test_auto_interview_construction.py](tests/unit/mcp/tools/test_auto_interview_construction.py)
- [tests/unit/mcp/tools/test_start_auto.py](tests/unit/mcp/tools/test_start_auto.py)
- [tests/unit/orchestrator/test_workflow_lifecycle.py](tests/unit/orchestrator/test_workflow_lifecycle.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_conformance.py](tests/unit/orchestrator/test_workflow_lifecycle_conformance.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_events.py](tests/unit/orchestrator/test_workflow_lifecycle_events.py)
- [tests/unit/orchestrator/workflow_ir_conformance_fixtures.py](tests/unit/orchestrator/workflow_ir_conformance_fixtures.py)
- [tests/unit/persistence/test_event_store.py](tests/unit/persistence/test_event_store.py)
- [tests/unit/persistence/test_schema.py](tests/unit/persistence/test_schema.py)

</details>



## Purpose and Scope

This page explains how data flows through Ouroboros and how state is managed using event sourcing. Unlike traditional systems that persist read models directly, Ouroboros uses an append-only event log as the single source of truth. All state is reconstructed on-demand by replaying events through projector functions.

This architecture ensures that the system can survive crashes, support distributed execution across different CLI sessions (such as `ooo ralph`), and provide a full audit trail of the evolutionary process.

**Sources:** [src/ouroboros/persistence/event_store.py:1-114](), [src/ouroboros/events/base.py:1-61]()

---

## Event Sourcing Architecture

Ouroboros uses **event sourcing** as its primary persistence strategy. Every state change is recorded as an immutable event in the `EventStore`. Read models are projected from events each time they are needed.

### Core Principles

| Principle | Implementation |
|-----------|----------------|
| **Single Source of Truth** | Events in `~/.ouroboros/ouroboros.db` (SQLite) [src/ouroboros/persistence/event_store.py:119-144]() |
| **Append-Only** | Events are never updated or deleted. `EventStore` enforces `BaseEvent` types [src/ouroboros/persistence/event_store.py:174-201]() |
| **Immutable Models** | All events are Pydantic models with schema versions [src/ouroboros/events/base.py:62-62](), [src/ouroboros/orchestrator/workflow_lifecycle.py:18-29]() |
| **Stateless Reconstruction** | State is built by replaying events for a specific aggregate ID [src/ouroboros/persistence/event_store.py:218-245]() |
| **Data Sanitization** | Raw LLM/Runtime payloads and secrets are stripped before persistence [src/ouroboros/events/base.py:47-59](), [src/ouroboros/orchestrator/workflow_lifecycle.py:49-82]() |

### Architecture Diagram: Natural Language to Code Entities

The following diagram maps high-level system concepts to the specific classes and files that handle data flow.

```mermaid
graph TB
    subgraph "Event Producers (Logic Space)"
        Orchestrator["OrchestratorRunner<br/>(runner.py)"]
        Watchdog["lineage_generation_watchdog_decision<br/>(lineage.py)"]
        EvolutionLoop["EvolutionaryLoop<br/>(loop.py)"]
        JobManager["JobManager<br/>(job_manager.py)"]
    end
    
    subgraph "Persistence Layer (Storage Space)"
        BaseEvent["BaseEvent<br/>(base.py)"]
        EventStore["EventStore<br/>(event_store.py)"]
        EventsTable["events_table<br/>(schema.py)"]
        SQLite[("ouroboros.db<br/>(aiosqlite)")]
    end
    
    subgraph "State Reconstruction (Projection Space)"
        SessionRepository["SessionRepository<br/>(session.py)"]
        LineageProjector["LineageProjector<br/>(projector.py)"]
        WorkflowProjector["WorkflowLifecycleProjection<br/>(workflow_lifecycle.py)"]
    end
    
    subgraph "Read Models (State Space)"
        SessionStatus["SessionStatus<br/>(session.py)"]
        OntologyLineage["OntologyLineage<br/>(lineage.py)"]
        JobSnapshot["JobSnapshot<br/>(job_manager.py)"]
        WorkflowState["WorkflowNodeLifecycleState<br/>(workflow_lifecycle.py)"]
    end
    
    Orchestrator -- "Emits" --> BaseEvent
    Watchdog -- "Emits" --> BaseEvent
    EvolutionLoop -- "Emits" --> BaseEvent
    JobManager -- "Emits" --> BaseEvent
    
    BaseEvent -- "append()" --> EventStore
    EventStore -- "INSERT" --> EventsTable
    EventsTable -- "Persists" --> SQLite
    
    SQLite -- "replay()" --> EventStore
    EventStore -- "Yields events" --> SessionRepository
    EventStore -- "Yields events" --> LineageProjector
    EventStore -- "replay_workflow_lifecycle()" --> WorkflowProjector
    
    SessionRepository -- "reconstruct_session()" --> SessionStatus
    LineageProjector -- "project()" --> OntologyLineage
    JobManager -- "get_snapshot()" --> JobSnapshot
    WorkflowProjector -- "effective_node_states()" --> WorkflowState
```

**Sources:** [src/ouroboros/persistence/event_store.py:75-93](), [src/ouroboros/orchestrator/session.py:205-215](), [src/ouroboros/mcp/job_manager.py:189-205](), [src/ouroboros/orchestrator/workflow_lifecycle.py:101-110](), [src/ouroboros/events/lineage.py:12-13]()

---

## EventStore Operations

The `EventStore` class provides async methods for appending and replaying events using SQLAlchemy Core with an `aiosqlite` backend. It supports both standard and read-only modes for safety during inspection [src/ouroboros/persistence/event_store.py:120-138]().

### Core Methods

| Method | Role | Behavior |
|--------|------|----------|
| `initialize()` | Setup | Creates the SQLite database and `events` table if they don't exist [src/ouroboros/persistence/event_store.py:202-230](). |
| `append(event)` | Write | Persists a single `BaseEvent`. Rejects raw subscribed event payloads [src/ouroboros/persistence/event_store.py:186-194](). |
| `append_batch(events)` | Write | Persists a list of events in a single atomic transaction [src/ouroboros/persistence/event_store.py:247-260](). |
| `replay(agg_type, agg_id)` | Read | Retrieves all events for a specific aggregate, ordered by timestamp [src/ouroboros/persistence/event_store.py:262-289](). |

### Data Flow: Persistence and Sanitization

Before an event is written to the database, its `data` payload is sanitized. Ouroboros automatically strips keys like `raw_event`, `subscribed_events`, or `resume_token` to prevent the database from swelling with redundant LLM stream data [src/ouroboros/events/base.py:15-44](). Additionally, `WorkflowLifecycleEvent` validation rejects "replay-unsafe" keys such as `stdout`, `stderr`, or `api_key` to ensure credentials and large raw outputs are never persisted [src/ouroboros/orchestrator/workflow_lifecycle.py:49-82]().

```mermaid
sequenceDiagram
    participant App as Application Logic
    participant BE as BaseEvent
    participant ES as EventStore
    participant DB as SQLite (aiosqlite)
    
    App->>BE: Create(type, aggregate_id, data)
    App->>ES: append(event)
    ES->>BE: to_db_dict()
    Note over BE: sanitize_event_data_for_persistence()
    BE-->>ES: payload (sanitized JSON)
    ES->>DB: BEGIN TRANSACTION
    ES->>DB: INSERT INTO events (id, aggregate_id, payload, ...)
    ES->>DB: COMMIT
    DB-->>ES: Success
    ES-->>App: Return
```

**Sources:** [src/ouroboros/events/base.py:47-59](), [src/ouroboros/persistence/event_store.py:174-201](), [src/ouroboros/orchestrator/workflow_lifecycle.py:189-204]()

---

## State Management: Reconstructing Complex State

Complex system states like `OntologyLineage`, `JobSnapshot`, and `WorkflowLifecycleProjection` are reconstructed by "folding" event streams into a target model.

### Job Management and Snapshots
The `JobManager` uses the `EventStore` to track background job lifecycles. It derives `JobSnapshot` objects by querying events such as `workflow.progress.updated` and `execution.terminal` [src/ouroboros/mcp/job_manager.py:152-163](). The `JobStatusHandler` and `JobWaitHandler` in the MCP layer use these snapshots to provide real-time feedback to the user [src/ouroboros/mcp/tools/job_handlers.py:15-25]().

### Workflow Lifecycle Projection
The `WorkflowLifecycleProjection` class tracks the state of nodes and runs within a workflow [src/ouroboros/orchestrator/workflow_lifecycle.py:42-46](). Functions like `effective_node_states` and `next_runnable_node_ids` use historical events to determine which parts of a workflow can be executed next [src/ouroboros/orchestrator/workflow_lifecycle.py:24-27]().

### Code Entity Mapping: Control and Workflows

```mermaid
graph LR
    subgraph "Control Events"
        C1["control.directive.emitted"]
    end
    
    subgraph "Workflow Events"
        W1["workflow.run.created"]
        W2["workflow.node.started"]
        W3["workflow.node.completed"]
    end
    
    C1 -- "project()" --> CP["ControlContract"]
    W1 -- "project_workflow_lifecycle()" --> WP["WorkflowLifecycleProjection"]
    W2 -- "fold" --> WP
    W3 -- "fold" --> WP
    
    CP -- "Determines" --> D["Directive (EVOLVE, RETRY, etc)"]
    WP -- "Builds" --> WS["WorkflowNodeLifecycleState"]
```

**Sources:** [src/ouroboros/mcp/job_manager.py:1-30](), [src/ouroboros/orchestrator/workflow_lifecycle.py:101-110](), [src/ouroboros/mcp/tools/job_handlers.py:5-9]()

---

## Orchestrator and Auto Data Flow

The `OrchestratorRunner` and `AutoHandler` manage the flow of requirements through execution.

### Execution Acceptance Normalization
For auto-generated seeds, the system performs `normalize_execution_acceptance` to strip meta-reporting criteria (e.g., "final report includes session id") from the worker's implementation tasks [src/ouroboros/auto/execution_acceptance.py:117-134](). This ensures the agent focuses on the technical goal rather than the Ouroboros reporting protocol [src/ouroboros/auto/execution_acceptance.py:1-28]().

### Job Monitoring and Handoff
When a job is started via `ooo run` or `ooo auto`, the `JobManager` creates a monitor task [src/ouroboros/mcp/job_manager.py:43-43](). This monitor watches the `EventStore` for terminal events like `execution.terminal` to mark the background job as completed, even if the primary runner process is disconnected [tests/unit/mcp/test_job_manager.py:138-159]().

### Event Schema Summary

| Event Category | Primary Aggregate | Key Events |
|----------------|-------------------|------------|
| **Job/MCP** | `job` | `mcp.job.started`, `mcp.job.completed`, `mcp.job.failed` [tests/unit/mcp/test_job_manager.py:188-195]() |
| **Lineage** | `lineage` | `lineage.created`, `lineage.generation.watchdog.decision` [tests/unit/mcp/test_job_manager.py:81-87]() |
| **Workflow IR** | `workflow_ir` | `workflow.run.created`, `workflow.node.started`, `workflow.edge.traversed`, `workflow.checkpoint.saved` [src/ouroboros/orchestrator/workflow_lifecycle.py:85-99]() |
| **Execution** | `execution` | `execution.terminal`, `execution.node.updated`, `execution.subtask.updated` [src/ouroboros/mcp/tools/job_handlers.py:46-51]() |

**Sources:** [src/ouroboros/persistence/event_store.py:78-96](), [src/ouroboros/orchestrator/workflow_lifecycle.py:85-99](), [src/ouroboros/mcp/job_manager.py:152-163](), [src/ouroboros/auto/execution_acceptance.py:1-50]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rfc/userlevel-plugins.md](docs/rfc/userlevel-plugins.md)
- [src/ouroboros/cli/commands/plugin.py](src/ouroboros/cli/commands/plugin.py)
- [src/ouroboros/plugin/firewall.py](src/ouroboros/plugin/firewall.py)
- [src/ouroboros/plugin/hooks.py](src/ouroboros/plugin/hooks.py)
- [src/ouroboros/plugin/lockfile.py](src/ouroboros/plugin/lockfile.py)
- [src/ouroboros/plugin/manifest.py](src/ouroboros/plugin/manifest.py)
- [src/ouroboros/plugin/schemas/0.1/audit-event.schema.json](src/ouroboros/plugin/schemas/0.1/audit-event.schema.json)
- [src/ouroboros/plugin/schemas/0.3/_source.json](src/ouroboros/plugin/schemas/0.3/_source.json)
- [src/ouroboros/plugin/schemas/0.3/audit-event.schema.json](src/ouroboros/plugin/schemas/0.3/audit-event.schema.json)
- [src/ouroboros/plugin/schemas/0.3/plugin.schema.json](src/ouroboros/plugin/schemas/0.3/plugin.schema.json)
- [src/ouroboros/plugin/schemas/0.4/_source.json](src/ouroboros/plugin/schemas/0.4/_source.json)
- [src/ouroboros/plugin/schemas/0.4/audit-event.schema.json](src/ouroboros/plugin/schemas/0.4/audit-event.schema.json)
- [src/ouroboros/plugin/schemas/0.4/plugin.schema.json](src/ouroboros/plugin/schemas/0.4/plugin.schema.json)
- [src/ouroboros/plugin/trust_store.py](src/ouroboros/plugin/trust_store.py)
- [src/ouroboros/plugin/userlevel_registry.py](src/ouroboros/plugin/userlevel_registry.py)
- [tests/integration/plugin/test_wheel_packaging.py](tests/integration/plugin/test_wheel_packaging.py)
- [tests/unit/cli/test_plugin_command.py](tests/unit/cli/test_plugin_command.py)
- [tests/unit/cli/test_plugin_command_mutating.py](tests/unit/cli/test_plugin_command_mutating.py)
- [tests/unit/plugin/test_firewall.py](tests/unit/plugin/test_firewall.py)
- [tests/unit/plugin/test_hook_permission_scopes.py](tests/unit/plugin/test_hook_permission_scopes.py)
- [tests/unit/plugin/test_hooks_contract.py](tests/unit/plugin/test_hooks_contract.py)
- [tests/unit/plugin/test_lifecycle_observability.py](tests/unit/plugin/test_lifecycle_observability.py)
- [tests/unit/plugin/test_lockfile.py](tests/unit/plugin/test_lockfile.py)
- [tests/unit/plugin/test_manifest_hook_validation.py](tests/unit/plugin/test_manifest_hook_validation.py)
- [tests/unit/plugin/test_manifest_schema_0_3.py](tests/unit/plugin/test_manifest_schema_0_3.py)
- [tests/unit/plugin/test_manifest_schema_0_4.py](tests/unit/plugin/test_manifest_schema_0_4.py)
- [tests/unit/plugin/test_trust_store.py](tests/unit/plugin/test_trust_store.py)
- [tests/unit/plugin/test_userlevel_registry.py](tests/unit/plugin/test_userlevel_registry.py)

</details>



## Purpose and Scope

The Plugin System is the primary interface layer for Ouroboros, enabling it to operate as a native extension within the Claude Code environment. It provides a decentralized architecture for command routing, on-demand agent persona loading, and a secure **UserLevel** plugin framework [docs/rfc/userlevel-plugins.md:1-61](). The system supports two distinct modes: **Plugin-only** (stateless, agent-based fallback) and **Full Mode** (stateful, MCP-powered execution), protected by a cryptographic trust store and an invocation firewall [src/ouroboros/plugin/firewall.py:3-19]().

The plugin layer exists specifically to **keep core small** by providing a home for operational workflows (e.g., GitHub PR ops, Jira sync) that are not part of the Ouroboros OS primitives [docs/rfc/userlevel-plugins.md:63-76]().

---

## Plugin Architecture and Dispatch

The system uses a multi-layered dispatch mechanism to resolve user intent. This ranges from natural language keyword detection in Claude Code hooks to a formal `ooo plugin` management system for third-party extensions.

### Keyword Detection and Setup Gate
Before a command reaches the Python core, the `keyword-detector.py` script intercepts user prompts via the `UserPromptSubmit` hook.

- **Routing Logic**: Maps natural language phrases to specific skill identifiers.
- **Setup Gate**: If the MCP server is not registered, the detector redirects commands to the `ooo setup` skill.
- **First-Run Experience**: Detects first-time users by checking for `welcomeCompleted` in the local preferences.

### Plugin Dispatcher
The main CLI implements a `_PluginAwareGroup` that falls back to the plugin system when a command is not found in the core Ouroboros toolset.

- **Dynamic Command Building**: If `ooo <name>` is invoked and `<name>` isn't a core command, the system resolves it against the installed plugin lockfile.
- **Firewall Integration**: All external plugin executions are routed through `invoke_plugin` to enforce security policies [src/ouroboros/plugin/firewall.py:3-9]().

---

## Data Flow: Natural Language to Code Entity

The following diagram illustrates how a user's natural language intent is transformed into a specific code execution path, including the security checks performed by the Firewall.

### Diagram: Command Dispatch and Security Gate

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Input["User Prompt: 'ooo github-pr review'"]
    end

    subgraph "ClaudeHookLayer"
        KWD["keyword-detector.py<br/>Matches 'ooo github-pr'"]
    end

    subgraph "CLIDispatch"
        Main["main.py: _PluginAwareGroup"]
        Dispatch["plugin_dispatch.py:<br/>build_plugin_dispatch_command()"]
    end

    subgraph "SecurityAndTrust"
        Lock["Lockfile.read()<br/>Resolves plugin_home"]
        Trust["TrustStore.read()<br/>Checks granted_scopes"]
        Firewall["firewall.py: invoke_plugin()"]
    end

    subgraph "Execution"
        Subprocess["subprocess.run()<br/>Plugin Entrypoint"]
    end

    Input --> KWD
    KWD --> Main
    Main --> Dispatch
    Dispatch --> Lock
    Lock --> Trust
    Trust --> Firewall
    Firewall --> Subprocess
```

**Sources:** [src/ouroboros/plugin/firewall.py:3-19](), [src/ouroboros/cli/commands/plugin.py:65-71](), [src/ouroboros/plugin/manifest.py:118-142]()

---

## Security and Trust Management

Ouroboros implements a "Trust Identity" model where permissions are bound to specific versions and artifact digests of a plugin [src/ouroboros/cli/commands/plugin.py:182-190]().

### The Trust Store
The `TrustStore` manages per-plugin trust metadata [src/ouroboros/plugin/trust_store.py:1-20]().

- **Version-Bump Invalidation**: Trust is reset when a plugin's version changes. Users must re-grant scopes via `ooo plugin trust` [src/ouroboros/cli/commands/plugin.py:117-118]().
- **Subject Matching**: The system validates the `artifact_digest` (canonical tree hash) before allowing execution [src/ouroboros/plugin/digest.py:45-49](). If the installed files change, trust is voided [src/ouroboros/cli/commands/plugin.py:127-130]().
- **Exact Scopes**: Permissions are non-hierarchical; granting a parent scope does not imply access to sub-scopes.

### The Invocation Firewall
The `firewall.py` module acts as the single chokepoint for all UserLevel plugin commands [src/ouroboros/plugin/firewall.py:1-4]().

- **Argv Redaction**: Automatically redacts secrets like `--token`, `--password`, or high-confidence patterns (GitHub PATs, OpenAI keys) from the audit ledger [src/ouroboros/plugin/firewall.py:126-159]().
- **Audit Logging**: Emits `plugin.invoked`, `plugin.permission_used`, and terminal `plugin.completed` or `plugin.failed` events to the system ledger [src/ouroboros/plugin/firewall.py:13-19]().
- **Confirmation Gate**: Forces a user prompt if the plugin manifest specifies `requires_confirmation: true` [src/ouroboros/plugin/firewall.py:10-12]().

---

## Plugin Lifecycle Hooks

V1 of the plugin system introduces a typed vocabulary for lifecycle hooks, allowing plugins to observe or intercept Ouroboros operations [src/ouroboros/plugin/hooks.py:1-28]().

### Hook Vocabulary (v1)
| Hook Name | Description | Failure Policy |
|-----------|-------------|----------------|
| `before_invocation` | Runs after trust check but before execution. | `fail_closed` |
| `after_invocation` | Runs after completion/failure for observability. | `fail_open` |
| `on_error` | Runs after a terminal failure event. | `fail_open` |
| `on_cancel` | Runs after a cancellation signal. | `fail_open` |
| `before_tool_call` | Observation/intercept hook for tool calls (v0.4+). | `fail_closed` |
| `after_tool_call` | After-call observation hook (v0.4+). | `fail_open` |

**Sources:** [src/ouroboros/plugin/hooks.py:36-92](), [src/ouroboros/plugin/manifest.py:173-180](), [src/ouroboros/plugin/schemas/0.3/plugin.schema.json:244-265]()

### Diagram: Hook Execution Flow

```mermaid
sequenceDiagram
    participant C as Caller
    participant F as firewall.py:invoke_plugin
    participant H as Hook Entrypoint
    participant P as Plugin Entrypoint

    C->>F: invoke_plugin()
    F->>F: Trust Check
    F->>H: [Hook] before_invocation
    alt fail_closed and Hook Fails
        H-->>F: Exit code > 0
        F-->>C: InvocationResult(status="blocked")
    else Hook Success
        F->>P: subprocess.run(Plugin)
        P-->>F: Exit code
        F->>H: [Hook] after_invocation
        F-->>C: InvocationResult(status="success")
    end
```

**Sources:** [src/ouroboros/plugin/firewall.py:49-57](), [src/ouroboros/plugin/hooks.py:36-57](), [tests/unit/plugin/test_firewall.py:105-118]()

---

## Ledger Integration

The `ledger_adapter.py` bridges firewall audit events to the core Ouroboros event store [src/ouroboros/plugin/ledger_adapter.py:1-9]().

- **Wrapping**: `wrap_plugin_event` creates a row-shaped envelope for the ledger, adding `aggregate_id` and `timestamp` while preserving the original event in the `payload` [src/ouroboros/plugin/ledger_adapter.py:59-85]().
- **Isolation**: Both wrapping and unwrapping perform deep copies to ensure that mutations in memory do not corrupt the audit trail [src/ouroboros/plugin/ledger_adapter.py:98-102](), [src/ouroboros/plugin/ledger_adapter.py:130-134]().
- **Audit Vocabulary**: The adapter recognizes a closed set of event types, including core plugin events (`plugin.invoked`, `plugin.failed`) and hook-specific events like `plugin.hook.invoked` [src/ouroboros/plugin/ledger_adapter.py:47-56]().

---

## Plugin Management CLI

The `ooo plugin` command group provides tools for managing the plugin lifecycle [src/ouroboros/cli/commands/plugin.py:1-12]().

| Subcommand | Description | Implementation |
|------------|-------------|----------------|
| `discover` | Validates a local directory against `plugin.schema.json`. | [src/ouroboros/cli/commands/plugin.py:86-99]() |
| `install`  | Registers a plugin in the `plugins.lock` file. | [src/ouroboros/cli/commands/plugin.py:6-7]() |
| `trust`    | Grants specific permission scopes to a plugin. | [src/ouroboros/cli/commands/plugin.py:51]() |
| `inspect`  | Displays detailed trust state and digest drift. | [src/ouroboros/cli/commands/plugin.py:134-165]() |
| `list`     | Lists all installed plugins and their trust status. | [src/ouroboros/cli/commands/plugin.py:5]() |

### Manifest Validation
Manifests are validated against versioned JSON schemas (e.g., `v0.3`, `v0.4`) [src/ouroboros/plugin/manifest.py:1-5]().
- **Schema 0.3**: Tightens the hook vocabulary to the v1 `HookKind` set and requires specific lifecycle permissions (`plugin:lifecycle:read` or `plugin:lifecycle:policy`) for hook declarations [src/ouroboros/plugin/schemas/0.3/_source.json:1-12]().
- **Schema 0.4**: Promotes tool-call hooks into the schema and reserves `plugin.tool.*` audit event names [src/ouroboros/plugin/manifest.py:209-214]().
- **PluginManifest**: A frozen dataclass representation of the validated manifest [src/ouroboros/plugin/manifest.py:213-236]().

**Sources:** [src/ouroboros/cli/commands/plugin.py:1-165](), [src/ouroboros/plugin/manifest.py:1-236](), [src/ouroboros/plugin/hooks.py:1-130](), [src/ouroboros/plugin/firewall.py:1-160]()

---

# Page: LLM Integration and Adapters

# LLM Integration and Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rfc/interview-hardening.md](docs/rfc/interview-hardening.md)
- [src/ouroboros/config/__init__.py](src/ouroboros/config/__init__.py)
- [src/ouroboros/config/loader.py](src/ouroboros/config/loader.py)
- [src/ouroboros/config/models.py](src/ouroboros/config/models.py)
- [src/ouroboros/core/context.py](src/ouroboros/core/context.py)
- [src/ouroboros/core/errors.py](src/ouroboros/core/errors.py)
- [src/ouroboros/core/types.py](src/ouroboros/core/types.py)
- [src/ouroboros/events/io_recorder.py](src/ouroboros/events/io_recorder.py)
- [src/ouroboros/mcp/errors.py](src/ouroboros/mcp/errors.py)
- [src/ouroboros/orchestrator/runtime_factory.py](src/ouroboros/orchestrator/runtime_factory.py)
- [src/ouroboros/orchestrator/runtime_message_projection.py](src/ouroboros/orchestrator/runtime_message_projection.py)
- [src/ouroboros/persistence/checkpoint.py](src/ouroboros/persistence/checkpoint.py)
- [src/ouroboros/persistence/uow.py](src/ouroboros/persistence/uow.py)
- [src/ouroboros/providers/__init__.py](src/ouroboros/providers/__init__.py)
- [src/ouroboros/providers/anthropic_adapter.py](src/ouroboros/providers/anthropic_adapter.py)
- [src/ouroboros/providers/claude_code_adapter.py](src/ouroboros/providers/claude_code_adapter.py)
- [src/ouroboros/providers/factory.py](src/ouroboros/providers/factory.py)
- [src/ouroboros/providers/litellm_adapter.py](src/ouroboros/providers/litellm_adapter.py)
- [src/ouroboros/secondary/scheduler.py](src/ouroboros/secondary/scheduler.py)
- [src/ouroboros/secondary/todo_registry.py](src/ouroboros/secondary/todo_registry.py)
- [src/ouroboros/tui/widgets/parallel_graph.py](src/ouroboros/tui/widgets/parallel_graph.py)
- [tests/unit/config/test_loader.py](tests/unit/config/test_loader.py)
- [tests/unit/config/test_loader_env.py](tests/unit/config/test_loader_env.py)
- [tests/unit/config/test_models.py](tests/unit/config/test_models.py)
- [tests/unit/core/test_context.py](tests/unit/core/test_context.py)
- [tests/unit/events/test_io_recorder.py](tests/unit/events/test_io_recorder.py)
- [tests/unit/orchestrator/test_runtime_factory.py](tests/unit/orchestrator/test_runtime_factory.py)
- [tests/unit/persistence/test_checkpoint.py](tests/unit/persistence/test_checkpoint.py)
- [tests/unit/providers/test_anthropic_adapter_io_recorder.py](tests/unit/providers/test_anthropic_adapter_io_recorder.py)
- [tests/unit/providers/test_claude_code_adapter.py](tests/unit/providers/test_claude_code_adapter.py)
- [tests/unit/providers/test_factory.py](tests/unit/providers/test_factory.py)
- [tests/unit/providers/test_litellm_adapter.py](tests/unit/providers/test_litellm_adapter.py)
- [tests/unit/providers/test_litellm_adapter_io_recorder.py](tests/unit/providers/test_litellm_adapter_io_recorder.py)
- [tests/unit/test_dependencies_configured.py](tests/unit/test_dependencies_configured.py)
- [tests/unit/test_tooling_configuration.py](tests/unit/test_tooling_configuration.py)

</details>



This document describes Ouroboros's LLM integration layer, which abstracts language model interactions through a unified adapter interface. While Ouroboros supports multiple backends—including Claude Code, Codex CLI, Gemini CLI, Goose, and OpenCode—it defaults to `ClaudeCodeAdapter` for primary workflows, leveraging Claude Code Max Plan authentication to eliminate API key management.

---

## Adapter Architecture

Ouroboros defines a base adapter interface `LLMAdapter` in `[src/ouroboros/providers/base.py]()`. The system uses a factory pattern in `[src/ouroboros/providers/factory.py]()` to instantiate the appropriate provider based on configuration.

### Provider Class Relationships

```mermaid
graph TB
    subgraph "Provider Factory"
        Factory["factory.create_llm_adapter()"]
    end
    
    subgraph "Implementation Adapters"
        CCA["ClaudeCodeAdapter<br/>(claude_agent_sdk)"]
        Codex["CodexCliLLMAdapter<br/>(codex exec)"]
        Gemini["GeminiCLIAdapter<br/>(gemini cli)"]
        Lite["LiteLLMAdapter<br/>(litellm)"]
        Goose["GooseCliLLMAdapter<br/>(goose run)"]
        OpenCode["OpenCodeLLMAdapter<br/>(opencode run)"]
    end
    
    subgraph "Core Types"
        Msg["Message<br/>(role + content)"]
        Config["CompletionConfig<br/>(model, temp, format)"]
        Result["Result[CompletionResponse]"]
    end
    
    Factory --> CCA
    Factory --> Codex
    Factory --> Gemini
    Factory --> Lite
    Factory --> Goose
    Factory --> OpenCode
    
    CCA & Codex & Gemini & Lite & Goose & OpenCode -.->|implements| Base["LLMAdapter Interface"]
    
    Config --> Factory
    Msg --> Factory
    Factory --> Result
```

**Sources:** [src/ouroboros/providers/factory.py:111-127](), [src/ouroboros/providers/base.py:1-51](), [src/ouroboros/providers/factory.py:160-200]()

### Message and Role Mapping
The adapter uses a strongly-typed message system. In CLI-backed adapters like `CodexCliLLMAdapter` and `GooseCliLLMAdapter`, these are often flattened into a plain-text prompt for the underlying tool.

| Role | Purpose | CLI Translation |
|------|---------|-----------------|
| `MessageRole.SYSTEM` | Authoritative instructions | Usually placed in `## System Instructions` block |
| `MessageRole.USER` | User-provided content | Prefixed with `User:` |
| `MessageRole.ASSISTANT` | Previous responses | Prefixed with `Assistant:` |

**Sources:** [src/ouroboros/providers/base.py:45-51](), [src/ouroboros/providers/codex_cli_adapter.py:191-235](), [src/ouroboros/providers/goose_cli_adapter.py:128-140]()

---

## ClaudeCodeAdapter Implementation

`ClaudeCodeAdapter` is the primary LLM provider. It uses the `claude_agent_sdk` to interact with the local Claude CLI.

### CLI Path Resolution
The adapter resolves the Claude CLI binary path using a prioritized search:
1. Constructor `cli_path` parameter `[src/ouroboros/providers/claude_code_adapter.py:159]()`.
2. `OUROBOROS_CLI_PATH` environment variable `[src/ouroboros/providers/claude_code_adapter.py:24]()`.
3. Fallback to the SDK's bundled CLI if `None` is provided `[src/ouroboros/providers/claude_code_adapter.py:136-138]()`.

**Sources:** [src/ouroboros/providers/claude_code_adapter.py:158-174](), [src/ouroboros/providers/claude_code_adapter.py:119-156]()

### System Prompt Handling
Unlike standard API calls, the SDK treats the system prompt as a specific option. `ClaudeCodeAdapter` extracts `MessageRole.SYSTEM` messages and passes them to `ClaudeAgentOptions` via `options_kwargs["system_prompt"]` rather than embedding them in the user prompt.

**Sources:** [src/ouroboros/providers/claude_code_adapter.py:225-232](), [tests/unit/providers/test_claude_code_adapter.py:77-105]()

---

## CLI-Based Adapters (Codex, Goose, OpenCode)

These adapters shell out to local CLI tools (`codex exec`, `goose run`, etc.) in non-interactive mode.

### Prompt Construction for CLI Backends
Since these CLIs often take a text stream, the adapters assemble a structured Markdown prompt to enforce behavior.

```mermaid
graph TD
    Start["_build_prompt(messages)"] --> Sys["Add '## System Instructions'"]
    Sys --> Tools{"allowed_tools set?"}
    Tools -->|Yes| Const["Add '## Tool Constraints'"]
    Tools -->|No| Budget["Add '## Execution Budget'"]
    Const --> Budget
    Budget --> Loop["Iterate Messages"]
    Loop --> Role{"Role?"}
    Role -->|User| UText["Add 'User: ...'"]
    Role -->|Assistant| AText["Add 'Assistant: ...'"]
    UText & AText --> Done["Append 'Please respond...'"]
```

**Sources:** [src/ouroboros/providers/codex_cli_adapter.py:191-235](), [src/ouroboros/providers/goose_cli_adapter.py:128-135]()

### Hard vs Soft Tool Enforcement
Different backends handle the `allowed_tools` envelope differently:
- **Hard Enforcement:** `ClaudeCodeAdapter` (SDK `allowed_tools`) and `CodexCliLLMAdapter` (`--sandbox` flag) strictly block unauthorized tool calls at the runtime level `[src/ouroboros/providers/factory.py:60-64]()`.
- **Soft Enforcement:** `GeminiCLIAdapter`, `OpenCodeLLMAdapter`, and `GooseCliLLMAdapter` inject tool restrictions into the prompt and detect violations post-hoc, as the underlying CLIs lack native allow-listing flags `[src/ouroboros/providers/factory.py:36-58]()`.

**Sources:** [src/ouroboros/providers/factory.py:36-65](), [src/ouroboros/providers/factory.py:130-148]()

---

## Recursive Depth Guard
To prevent infinite loops where Ouroboros calls a tool that triggers another Ouroboros instance, the CLI runtimes and adapters use an environment variable `_OUROBOROS_DEPTH`. If the depth exceeds `DEFAULT_MAX_OUROBOROS_DEPTH` (5), execution is aborted.

**Sources:** [src/ouroboros/codex/cli_policy.py:22-25](), [src/ouroboros/orchestrator/codex_cli_runtime.py:90-94](), [src/ouroboros/providers/codex_cli_adapter.py:117-118]()

---

## LLM Tier Selection and Config

Ouroboros routes tasks to different LLM "tiers" to balance cost and intelligence. This is defined in `[src/ouroboros/config/models.py]()`.

| Tier | Purpose | Default Model (Example) |
|------|---------|-------------------------|
| `frugal` | Simple tasks | `gpt-3.5-turbo` |
| `standard` | General logic | `claude-sonnet-4-6` |
| `frontier` | Complex reasoning | `claude-opus-4-6` |

**Sources:** [src/ouroboros/config/models.py:101-105](), [src/ouroboros/config/models.py:179-180]()

### Permission Mode Selection
The `factory.py` logic selects the `permission_mode` based on the use case. For example, the `interview` use case defaults to `bypassPermissions` because generating questions shouldn't require manual approval of the LLM's "thinking" steps `[src/ouroboros/providers/factory.py:96-107]()`.

**Sources:** [src/ouroboros/providers/factory.py:81-109]()

---

## Retry Logic and Error Handling

Adapters implement retry logic for transient provider errors.

### Retryable Patterns
Adapters scan error messages for specific substrings to determine if a retry is appropriate:
- `concurrency`, `rate`, `timeout`, `overloaded` `[src/ouroboros/providers/claude_code_adapter.py:64-67]()`.
- `empty response` (often indicates a CLI startup race condition) `[src/ouroboros/providers/claude_code_adapter.py:69]()`.
- `temporarily unavailable` `[src/ouroboros/providers/codex_cli_adapter.py:58]()`.

**Sources:** [src/ouroboros/providers/claude_code_adapter.py:63-72](), [src/ouroboros/providers/codex_cli_adapter.py:56-63](), [src/ouroboros/providers/goose_cli_adapter.py:56-63]()

### JSON Format Retries
When a structured response is required (e.g., for seed generation), `ClaudeCodeAdapter` performs extra retries if the LLM returns prose instead of valid JSON `[src/ouroboros/providers/claude_code_adapter.py:59-62]()`.

**Sources:** [src/ouroboros/providers/claude_code_adapter.py:59-62](), [src/ouroboros/providers/claude_code_adapter.py:245-260]()

---

## Streaming and Callbacks

Adapters support an `on_message` callback for real-time monitoring.

```mermaid
graph LR
    Adapter["LLMAdapter.complete()"] --> Stream["Stream Parser"]
    Stream --> Type{"Event Type?"}
    Type -->|Thinking| CB1["on_message('thinking', content)"]
    Type -->|ToolStarted| CB2["on_message('tool_started', tool_name)"]
    Type -->|ToolDone| CB3["on_message('tool', tool_result)"]
```

**Sources:** [src/ouroboros/providers/claude_code_adapter.py:145-147](), [src/ouroboros/providers/codex_cli_adapter.py:92-108](), [src/ouroboros/providers/goose_cli_adapter.py:44-51]()

---

## Observability and I/O Recording

The `LiteLLMAdapter` integrates with `IOJournalRecorder` to persist LLM calls to the `EventStore`. This enables detailed auditing and debugging of model interactions.

### I/O Journaling Flow
When an `IOJournalRecorder` is provided to the adapter, it computes a deterministic `prompt_hash` for the request payload and records both the request and the normalized response.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        SystemMsg["System Prompt"]
    end

    subgraph "Code Entity Space"
        LiteAdapter["LiteLLMAdapter.complete()"]
        IORecorder["IOJournalRecorder.record_llm_call()"]
        EventStore["EventStore.append()"]
    end

    UserMsg & SystemMsg --> LiteAdapter
    LiteAdapter --> IORecorder
    IORecorder --> EventStore
```

**Sources:** [src/ouroboros/providers/litellm_adapter.py:122-145](), [src/ouroboros/providers/litellm_adapter.py:44-62](), [src/ouroboros/providers/litellm_adapter.py:65-76]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/auto/adapters.py](src/ouroboros/auto/adapters.py)
- [src/ouroboros/auto/interview_driver.py](src/ouroboros/auto/interview_driver.py)
- [src/ouroboros/auto/pipeline.py](src/ouroboros/auto/pipeline.py)
- [src/ouroboros/auto/state.py](src/ouroboros/auto/state.py)
- [src/ouroboros/cli/commands/auto.py](src/ouroboros/cli/commands/auto.py)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [src/ouroboros/mcp/tools/auto_handler.py](src/ouroboros/mcp/tools/auto_handler.py)
- [src/ouroboros/mcp/tools/ralph_handlers.py](src/ouroboros/mcp/tools/ralph_handlers.py)
- [src/ouroboros/mcp/tools/subagent.py](src/ouroboros/mcp/tools/subagent.py)
- [src/ouroboros/ralph_loop.py](src/ouroboros/ralph_loop.py)
- [tests/unit/auto/test_interview_pipeline.py](tests/unit/auto/test_interview_pipeline.py)
- [tests/unit/auto/test_pipeline_defaulted_sections_surface.py](tests/unit/auto/test_pipeline_defaulted_sections_surface.py)
- [tests/unit/auto/test_pipeline_evaluate.py](tests/unit/auto/test_pipeline_evaluate.py)
- [tests/unit/auto/test_pipeline_ralph_handoff.py](tests/unit/auto/test_pipeline_ralph_handoff.py)
- [tests/unit/auto/test_safe_default_observability.py](tests/unit/auto/test_safe_default_observability.py)
- [tests/unit/auto/test_surface.py](tests/unit/auto/test_surface.py)
- [tests/unit/cli/test_auto_command.py](tests/unit/cli/test_auto_command.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/mcp/tools/test_ralph_handler.py](tests/unit/mcp/tools/test_ralph_handler.py)
- [tests/unit/mcp/tools/test_subagent.py](tests/unit/mcp/tools/test_subagent.py)
- [tests/unit/test_detached_auto_docs.py](tests/unit/test_detached_auto_docs.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)
- [tests/unit/test_ralph_loop_timeout.py](tests/unit/test_ralph_loop_timeout.py)

</details>



This page covers advanced features and patterns for power users who need fine-grained control over Ouroboros workflows, integration points, and execution strategies. Topics include persistent evolutionary loops (Ralph), asynchronous job management, brownfield codebase exploration, and the fully automated pipeline.

For basic command usage and workflows, see [User Guide](#4). For system architecture and component details, see [Core Components](#5.2).

---

## Ralph and Persistent Loops

Ralph implements a persistent evolutionary loop that manages the lifecycle of an ontology across multiple generations (O₁ → O₂ → ... → Oₙ). Unlike a standard run, Ralph mode can reconstruct state across sessions using an event-sourced architecture.

### Evolutionary Cycle Architecture

```mermaid
graph TD
    subgraph "Generation N"
        Wonder["WonderEngine<br/>(Generate Questions)"]
        Reflect["ReflectEngine<br/>(Analyze Feedback)"]
        SeedGen["SeedGenerator<br/>(Evolve Specification)"]
        Execute["OrchestratorRunner<br/>(Apply Changes)"]
        Evaluate["EvaluationPipeline<br/>(Verify Results)"]
    end

    Wonder --> Reflect
    Reflect --> SeedGen
    SeedGen --> Execute
    Execute --> Evaluate
    Evaluate -->|"Not Converged"| Wonder
    Evaluate -->|"Similarity >= 0.95"| Converged["Converged Status"]

    subgraph "Persistence Layer"
        Events[("EventStore<br/>(SQLite/JSONL)")]
        Projector["LineageProjector<br/>(State Reconstruction)"]
    end

    Wonder -.->|Emit Event| Events
    Execute -.->|Emit Event| Events
    Events -.-> Projector
    Projector -.->|"Rebuild Lineage"| Wonder
```

The loop is managed by the `EvolutionaryLoop` class [src/ouroboros/evolution/loop.py:181](), which coordinates the `WonderEngine` [src/ouroboros/evolution/loop.py:65]() and `ReflectEngine` [src/ouroboros/evolution/loop.py:60]() to drive autonomous evolution. It uses `ConvergenceCriteria` [src/ouroboros/evolution/loop.py:53]() to determine when the specification has stabilized.

For details, see [Ralph and Persistent Loops](#6.1).

**Sources:** [src/ouroboros/evolution/loop.py:1-198](), [src/ouroboros/core/lineage.py:33-44]()

---

## Job Management and Async Execution

For long-running operations triggered via MCP, Ouroboros uses a `JobManager` to handle background execution, status polling, and state reconstruction from events.

### Job Lifecycle

| Status | Description |
|--------|-------------|
| `QUEUED` | Job created but not yet picked up by the event loop [src/ouroboros/mcp/job_manager.py:28](). |
| `RUNNING` | Active execution; `JobSnapshot` provides real-time progress [src/ouroboros/mcp/job_manager.py:29](). |
| `CANCEL_REQUESTED` | User signaled cancellation via `request_cancellation` [src/ouroboros/mcp/job_manager.py:30](). |
| `COMPLETED` | Terminal state; results available in `result_text` [src/ouroboros/mcp/job_manager.py:31](). |
| `FAILED` | Terminal state; error details captured in `error` field [src/ouroboros/mcp/job_manager.py:32](). |

The `JobManager` [src/ouroboros/mcp/job_manager.py:189]() persists lifecycle transitions as events (e.g., `mcp.job.completed` [src/ouroboros/mcp/job_manager.py:171]()), allowing long-running tasks to survive server restarts or client disconnections.

For details, see [Job Management and Async Execution](#6.2).

**Sources:** [src/ouroboros/mcp/job_manager.py:25-69](), [src/ouroboros/mcp/job_manager.py:189-205]()

---

## Brownfield Project Exploration

Ouroboros handles existing codebases through deep context injection. During the `ooo auto` or `ooo interview` phase, the system uses a `CodebaseExplorer` (via the interview backend) to ground the `Seed` in actual repository constraints.

### Context Injection Flow

```mermaid
graph LR
    User["User Goal"]
    Explorer["CodebaseExplorer<br/>(Repo Scan)"]
    Driver["AutoInterviewDriver"]
    Backend["HandlerInterviewBackend"]
    LLM["Claude / OpenCode"]

    User --> Driver
    Explorer -->|Repo Context| Driver
    Driver --> Backend
    Backend -->|Subagent Payload| LLM
    LLM -->|Context-Aware Question| User
```

The `AutoInterviewDriver` [src/ouroboros/auto/interview_driver.py:9]() utilizes `repo_auto_answer_context` [src/ouroboros/auto/interview_driver.py:33]() to ensure that interview questions and answers are relevant to the local development environment. It interacts with the `HandlerInterviewBackend` [src/ouroboros/auto/adapters.py:111]() to manage session persistence.

For details, see [Brownfield Project Exploration](#6.3).

**Sources:** [src/ouroboros/auto/interview_driver.py:1-132](), [src/ouroboros/auto/adapters.py:111-165]()

---

## Lineage Tracking and Evolution

Every change in the ontology is tracked as a `GenerationRecord` [src/ouroboros/core/lineage.py:32]() within an `OntologyLineage` [src/ouroboros/core/lineage.py:35]().

### Lineage Projection

The `LineageProjector` [src/ouroboros/evolution/projector.py:59]() reconstructs the history of an evolutionary loop by replaying events. It processes `lineage_generation_started` [src/ouroboros/evolution/loop.py:48]() and `lineage_generation_completed` [src/ouroboros/evolution/loop.py:44]() to build a consistent view of how the `Seed` evolved across generations.

For details, see [Lineage Tracking and Evolution](#6.4).

**Sources:** [src/ouroboros/evolution/projector.py:59-69](), [src/ouroboros/core/lineage.py:35-45](), [src/ouroboros/evolution/loop.py:40-52]()

---

## Drift Detection and Observability

To prevent the AI from drifting away from the original user intent, Ouroboros tracks `DriftMeasurement` [src/ouroboros/evolution/loop.py:66]() and emits `DriftMeasuredEvent` during the evolutionary cycle.

### Observability Metrics

| Metric | Code Entity | Description |
|--------|-------------|-------------|
| **Drift Score** | `DriftMeasurement` | Measures goal/constraint divergence [src/ouroboros/evolution/loop.py:66](). |
| **Ambiguity Score** | `BACKEND_READY_AMBIGUITY_THRESHOLD` | Threshold (0.20) for interview completion [src/ouroboros/auto/interview_driver.py:120](). |
| **Convergence** | `ConvergenceCriteria` | Measures similarity between generations [src/ouroboros/evolution/loop.py:85](). |

For details, see [Drift Detection and Observability](#6.5).

**Sources:** [src/ouroboros/evolution/loop.py:53-66](), [src/ouroboros/auto/interview_driver.py:120-130]()

---

## Auto Pipeline and Domain Profiles

The `ooo auto` command [src/ouroboros/cli/commands/auto.py:106]() runs a bounded, full-quality pipeline (`AutoPipeline`) that automates the interview, seed generation, and execution handoff.

### Recovery Loop

If an evaluation fails, the pipeline can enter an `UNSTUCK_LATERAL` phase [src/ouroboros/auto/state.py:32](). It uses `build_lateral_recovery_plan` [src/ouroboros/auto/pipeline.py:48]() to select a `ThinkingPersona` [src/ouroboros/auto/state.py:167]() (e.g., hacker, architect, researcher) to provide advisory feedback, attempting to break stagnation patterns without human intervention.

For details, see [Auto Pipeline and Domain Profiles](#6.6).

**Sources:** [src/ouroboros/auto/pipeline.py:1-85](), [src/ouroboros/auto/state.py:21-55](), [src/ouroboros/cli/commands/auto.py:106-189]()

---

## Human-in-the-Loop (HITL) and Session Resume

Ouroboros supports persistent session state [src/ouroboros/auto/state.py:58](), allowing complex workflows to be paused and resumed across process restarts. The `AutoStore` [src/ouroboros/auto/state.py:62]() manages the serialization of `AutoPipelineState`, including the `hitl_state` and `hitl_resume` contracts that define how a human can intervene when the system reaches a `BLOCKED` state [src/ouroboros/auto/state.py:54]().

For details, see [Human-in-the-Loop (HITL) and Session Resume](#6.7).

**Sources:** [src/ouroboros/auto/state.py:53-110](), [src/ouroboros/auto/pipeline.py:85-104]()

---

# Page: Ralph and Persistent Loops

# Ralph and Persistent Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/ralph-rewind.py](scripts/ralph-rewind.py)
- [scripts/ralph.py](scripts/ralph.py)
- [scripts/ralph.sh](scripts/ralph.sh)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/convergence.py](src/ouroboros/evolution/convergence.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [src/ouroboros/mcp/tools/ralph_handlers.py](src/ouroboros/mcp/tools/ralph_handlers.py)
- [src/ouroboros/mcp/tools/subagent.py](src/ouroboros/mcp/tools/subagent.py)
- [src/ouroboros/ralph_loop.py](src/ouroboros/ralph_loop.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/mcp/tools/test_ralph_handler.py](tests/unit/mcp/tools/test_ralph_handler.py)
- [tests/unit/mcp/tools/test_subagent.py](tests/unit/mcp/tools/test_subagent.py)
- [tests/unit/scripts/test_ralph_shell_project_dir.py](tests/unit/scripts/test_ralph_shell_project_dir.py)
- [tests/unit/test_convergence.py](tests/unit/test_convergence.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)
- [tests/unit/test_ralph_loop_timeout.py](tests/unit/test_ralph_loop_timeout.py)
- [tests/unit/test_ralph_parser.py](tests/unit/test_ralph_parser.py)
- [tests/unit/test_ralph_shell.py](tests/unit/test_ralph_shell.py)

</details>



## Purpose and Scope

This page documents the **Ralph mode** execution pattern and its underlying persistent loop architecture. Ralph is a continuous execution mode that runs the evolutionary loop until completion—defined as ontology convergence, QA verification, or resource exhaustion.

Ralph is implemented as a first-class, server-side loop that moves the complexity of multi-generation orchestration out of client-side skills and into the Ouroboros core. The system is colloquially referred to as "The boulder never stops," emphasizing its commitment to autonomous completion [src/ouroboros/mcp/tools/ralph_handlers.py:81-89]().

Key capabilities include:
- **Autonomous Evolution**: Repeatedly calls `evolve_step` until a terminal state is reached [src/ouroboros/ralph_loop.py:186-224]().
- **State Reconstruction**: Rebuilds lineage state from the `EventStore` to enable cross-session continuity [src/ouroboros/mcp/tools/ralph_handlers.py:68-75]().
- **OpenCode Integration**: Supports native delegation to OpenCode child sessions for LLM-intensive tasks [src/ouroboros/mcp/tools/ralph_handlers.py:86-88]().

---

## Architectural Overview

Ralph transitions the system from a linear tool to a persistent agent. In non-plugin runtimes, it operates as a background job managed by the `JobManager`. In plugin mode (e.g., OpenCode), it delegates the loop to a child task session [src/ouroboros/mcp/tools/ralph_handlers.py:86-88]().

### Ralph System Flow: Natural Language to Code Entities

```mermaid
graph TB
    User["User Request: 'ooo ralph'"]
    Dispatcher["MCPServerAdapter Dispatch"]
    
    subgraph "MCP Tool Layer"
        RalphTool["ouroboros_ralph<br/>(RalphHandler)"]
        Subagent["build_ralph_subagent<br/>(subagent.py)"]
    end

    subgraph "Iteration Loop"
        Runner["RalphLoopRunner.run()"]
        Evolve["evolve_handler.handle()<br/>(EvolveStepHandler)"]
        QA["QA Verdict Check<br/>(qa_verdict == 'pass')"]
        Conv["ConvergenceCriteria<br/>(stability/oscillation)"]
    end
    
    subgraph "Persistence & Jobs"
        JobMgr["JobManager<br/>(job_manager.py)"]
        Events[("EventStore<br/>(event_store.py)")]
    end
    
    User --> Dispatcher
    Dispatcher --> RalphTool
    RalphTool --> Subagent
    RalphTool --> JobMgr
    JobMgr --> Runner
    Runner --> Evolve
    Evolve -.-> QA
    Evolve -.-> Conv
    Runner -.writes.-> Events
```

**Sources:** [src/ouroboros/mcp/tools/ralph_handlers.py:59-75](), [src/ouroboros/ralph_loop.py:130-141](), [src/ouroboros/mcp/tools/subagent.py:1-31](), [src/ouroboros/mcp/job_manager.py:1-22]()

---

## The Ralph Loop Runner

The `RalphLoopRunner` is the central engine for persistent execution. It manages the lifecycle of a lineage across multiple generations, enforcing timeouts and detecting progress patterns [src/ouroboros/ralph_loop.py:130-141]().

### Loop Control and Termination Signals

The loop continues as long as the `StepAction` returned by the evolution handler is "continue" and no termination signals are tripped [src/ouroboros/ralph_loop.py:186-224]().

| Signal | Logic | Default / Range |
| :--- | :--- | :--- |
| **QA Success** | Stops if `qa_verdict == "pass"` | Enabled by default [src/ouroboros/ralph_loop.py:221-224]() |
| **Convergence** | Stops if ontology similarity ≥ threshold | Threshold: 0.95 [src/ouroboros/evolution/loop.py:85-85]() |
| **Oscillation** | Stops if the same findings hash repeats over a window | Window: 3 [src/ouroboros/ralph_loop.py:25-26]() |
| **Exhaustion** | Hard cap on total generations | Default: 10 [src/ouroboros/mcp/tools/ralph_handlers.py:44-44]() |
| **Wall Clock** | Hard cap on total execution time | `max_total_seconds` [src/ouroboros/ralph_loop.py:152-156]() |

### Oscillation Detection and Stagnation Recovery
Ralph tracks a `findings_hash` for each iteration. If the hash repeats within the `oscillation_window`, the runner terminates with `stop_reason='oscillation_detected'` [src/ouroboros/ralph_loop.py:246-261](). 

The `RalphLoopRunner` utilizes the `findings_hash` to detect when the system is repeating itself without making substantive progress [src/ouroboros/ralph_loop.py:73-73]().

**Sources:** [src/ouroboros/ralph_loop.py:130-173](), [src/ouroboros/ralph_loop.py:246-261](), [src/ouroboros/mcp/tools/ralph_handlers.py:161-166](), [src/ouroboros/evolution/loop.py:81-93]()

---

## Stateless State Reconstruction

Ralph's persistent nature relies on the ability to reconstruct the state of a lineage from the `EventStore` at any time. This allows the `ouroboros_ralph` tool to continue a lineage started in a previous session by simply providing the `lineage_id` [src/ouroboros/mcp/tools/ralph_handlers.py:91-96]().

### Lineage Reconstruction Flow

```mermaid
graph TB
    Tool["ouroboros_ralph(lineage_id)"]
    
    subgraph "State Reconstruction"
        Replay["EventStore.replay_lineage()"]
        Projector["LineageProjector.project()"]
        State["OntologyLineage"]
    end
    
    subgraph "Execution Pipeline"
        Evolve["EvolveStepHandler"]
        Wonder["WonderEngine"]
        Reflect["ReflectEngine"]
    end

    Tool --> Replay
    Replay --> Projector
    Projector --> State
    State --> Evolve
    Evolve --> Wonder
    Wonder --> Reflect
```

**Key Entities:**
- **`lineage_id`**: The stable identifier for the entire evolutionary chain. It is required for both starting and continuing loops [src/ouroboros/mcp/tools/ralph_handlers.py:91-96]().
- **`seed_content`**: Provided only for Generation 1. Subsequent generations are derived from the projected lineage state [src/ouroboros/mcp/tools/ralph_handlers.py:98-102]().
- **`LineageProjector`**: The fold/reduce function that consumes events to rebuild the `OntologyLineage` read model [src/ouroboros/evolution/projector.py:31-40]().

**Sources:** [src/ouroboros/ralph_loop.py:136-143](), [src/ouroboros/mcp/tools/ralph_handlers.py:90-101](), [src/ouroboros/evolution/projector.py:1-40]()

---

## OpenCode and Subagent Delegation

When running in **OpenCode plugin mode**, Ralph changes its execution strategy. Instead of spawning a local background job, the `RalphHandler` builds a dispatch payload for the bridge [src/ouroboros/mcp/tools/ralph_handlers.py:19-24]().

### Delegation Mechanism
1. **Subagent Payload**: The handler builds a `SubagentPayload` via `build_ralph_subagent` containing the `lineage_id` and configuration [src/ouroboros/mcp/tools/subagent.py:102-144]().
2. **Bridge Interception**: The OpenCode bridge plugin intercepts the `_subagent` envelope in the `MCPToolResult.meta` [src/ouroboros/mcp/tools/subagent.py:8-17]().
3. **Child Session**: OpenCode spawns a native child Task session that owns the loop. The parent session monitors the child's lifecycle [src/ouroboros/mcp/tools/subagent.py:14-17]().

### Timeout Enforcement
In plugin mode, timeouts are handled via `_ralph_timeout_metadata` [src/ouroboros/mcp/tools/subagent.py:159-163]():
- **Session Ceiling**: The bridge enforces a `max_total_seconds` ceiling on the whole child session via `timeout_ms` [src/ouroboros/mcp/tools/subagent.py:186-193]().
- **Advisory Bounds**: The `per_iteration_timeout_seconds` is passed as metadata for in-child self-enforcement but cannot be hard-interrupted by the parent MCP process [src/ouroboros/mcp/tools/ralph_handlers.py:168-174]().

**Sources:** [src/ouroboros/mcp/tools/subagent.py:1-31](), [src/ouroboros/mcp/tools/ralph_handlers.py:19-32](), [src/ouroboros/mcp/tools/subagent.py:159-194]()

---

## Operational Guide

### The Ralph Shell Script
For local CLI users, `scripts/ralph.sh` provides a robust wrapper around the Ralph logic, adding git-based snapshots [scripts/ralph.sh:2-5]().

```bash
# Start a Ralph loop with git tagging for each generation
./scripts/ralph.sh --lineage-id my-feature --seed-file seed.yaml --project-dir ./my-repo
```

**Key Script Features:**
- **Git Tagging**: Creates `ooo/{lineage_id}/gen_{N}` tags after each cycle [scripts/ralph.sh:110-112]().
- **Rollback**: On failure, it can roll back the working tree to the previous successful generation using `rollback_to_previous` [scripts/ralph.sh:140-147]().
- **JSON Piping**: Communicates with the MCP server via `scripts/ralph.py` and parses results using `parse_evolve_text` [scripts/ralph.py:74-79](), [scripts/ralph.sh:4-5]().

### Monitoring and Control
For non-plugin jobs, the following MCP tools provide control over the Ralph loop:

| Tool | Purpose |
| :--- | :--- |
| `ouroboros_job_status` | Returns current iteration, action, and phase from the `JobManager` [src/ouroboros/mcp/job_manager.py:25-35](). |
| `ouroboros_cancel_job` | Gracefully terminates the loop and preserves state via `request_cancellation` [src/ouroboros/mcp/job_manager.py:19-19](). |

**Sources:** [scripts/ralph.sh:1-138](), [scripts/ralph.py:1-13](), [src/ouroboros/mcp/tools/ralph_handlers.py:78-88](), [scripts/ralph.py:74-111](), [src/ouroboros/mcp/job_manager.py:1-25]()

---

# Page: Job Management and Async Execution

# Job Management and Async Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [src/ouroboros/auto/execution_acceptance.py](src/ouroboros/auto/execution_acceptance.py)
- [src/ouroboros/cli/commands/tui.py](src/ouroboros/cli/commands/tui.py)
- [src/ouroboros/mcp/client/manager.py](src/ouroboros/mcp/client/manager.py)
- [src/ouroboros/mcp/tools/job_handlers.py](src/ouroboros/mcp/tools/job_handlers.py)
- [src/ouroboros/opencode/plugin/opencode-plugin.d.ts](src/ouroboros/opencode/plugin/opencode-plugin.d.ts)
- [src/ouroboros/orchestrator/agent_process.py](src/ouroboros/orchestrator/agent_process.py)
- [src/ouroboros/persistence/event_store.py](src/ouroboros/persistence/event_store.py)
- [tests/integration/mcp/conftest.py](tests/integration/mcp/conftest.py)
- [tests/integration/orchestrator/test_agent_process_three_surface_acceptance.py](tests/integration/orchestrator/test_agent_process_three_surface_acceptance.py)
- [tests/unit/auto/test_adapters_client_gates.py](tests/unit/auto/test_adapters_client_gates.py)
- [tests/unit/auto/test_adapters_ralph_poller.py](tests/unit/auto/test_adapters_ralph_poller.py)
- [tests/unit/auto/test_execution_acceptance.py](tests/unit/auto/test_execution_acceptance.py)
- [tests/unit/cli/commands/test_tui_command.py](tests/unit/cli/commands/test_tui_command.py)
- [tests/unit/evolution/test_evolve_step_agent_process_integration.py](tests/unit/evolution/test_evolve_step_agent_process_integration.py)
- [tests/unit/mcp/client/test_manager.py](tests/unit/mcp/client/test_manager.py)
- [tests/unit/mcp/test_job_manager.py](tests/unit/mcp/test_job_manager.py)
- [tests/unit/mcp/tools/test_auto_interview_construction.py](tests/unit/mcp/tools/test_auto_interview_construction.py)
- [tests/unit/mcp/tools/test_job_instance_cancel_keys.py](tests/unit/mcp/tools/test_job_instance_cancel_keys.py)
- [tests/unit/mcp/tools/test_start_auto.py](tests/unit/mcp/tools/test_start_auto.py)
- [tests/unit/mcp/tools/test_start_execute_seed_idempotency.py](tests/unit/mcp/tools/test_start_execute_seed_idempotency.py)
- [tests/unit/orchestrator/test_agent_process.py](tests/unit/orchestrator/test_agent_process.py)
- [tests/unit/persistence/test_event_store.py](tests/unit/persistence/test_event_store.py)

</details>



This document describes the async job management system in Ouroboros, which enables long-running MCP operations to execute in the background while providing real-time progress updates through event sourcing and cursor-based polling.

**Scope**: This page covers the `JobManager` class, job lifecycle states, event persistence, and the MCP tool handlers for async execution (`job_wait`, `job_status`, `job_result`, `cancel_job`).

---

## Asynchronous Execution Pattern

The Ouroboros MCP server operates primarily in **stdio mode**, where stdout serves as the JSON-RPC communication channel. Blocking operations prevent the server from processing other requests or sending progress updates. The async job pattern solves this by:

1.  **Starting a job immediately** and returning a `job_id` [src/ouroboros/mcp/job_manager.py:228-251]().
2.  **Running the actual work in a background task** using `asyncio.create_task` [src/ouroboros/mcp/job_manager.py:246-247]().
3.  **Emitting events** to the `EventStore` as the job progresses [src/ouroboros/mcp/job_manager.py:260-310]().
4.  **Polling for updates** using cursor-based `get_events_after` via `job_wait` [src/ouroboros/mcp/job_manager.py:433-454]().
5.  **Retrieving final results** when the job completes [src/ouroboros/mcp/job_manager.py:379-431]().

This pattern is essential for tools that exceed the typical 120s MCP timeout, such as:
*   **Seed execution** via `ouroboros_start_execute_seed`.
*   **Evolutionary steps** via `ouroboros_start_evolve_step`.
*   **Evaluation pipelines** via `ouroboros_start_evaluate`.

**Sources**: [src/ouroboros/mcp/job_manager.py:1-454](), [src/ouroboros/mcp/tools/job_handlers.py:1-10]()

---

## JobManager Architecture

The `JobManager` class [src/ouroboros/mcp/job_manager.py:189-454]() orchestrates background tasks and persists their state as events. It maintains internal registries to track active work:

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `_tasks` | `dict[str, asyncio.Task]` | Maps `job_id` to the internal `_run_job` task [src/ouroboros/mcp/job_manager.py:197](). |
| `_runner_tasks` | `dict[str, asyncio.Task]` | Maps `job_id` to the actual workload (e.g., the runner) [src/ouroboros/mcp/job_manager.py:198](). |
| `_monitors` | `dict[str, asyncio.Task]` | Maps `job_id` to a monitoring task that updates status [src/ouroboros/mcp/job_manager.py:199](). |
| `_event_store` | `EventStore` | Persistence layer for job-related events [src/ouroboros/mcp/job_manager.py:195](). |

### Code to System Mapping: Execution Flow

The following diagram maps high-level execution concepts to specific code entities in `job_manager.py` and the tool handlers.

```mermaid
graph TB
    subgraph "JobManager [src/ouroboros/mcp/job_manager.py]"
        StartJob["start_job() [line 228]"]
        RunJob["_run_job() [line 260]"]
        MonitorJob["_monitor_job() [line 290]"]
        UpdateStatus["update_status() [line 356]"]
        GetSnapshot["get_snapshot() [line 379]"]
        WaitChange["wait_for_change() [line 433]"]
    end
    
    subgraph "Tool Handlers [src/ouroboros/mcp/tools/job_handlers.py]"
        JobStatusH["JobStatusHandler"]
        JobWaitH["JobWaitHandler"]
        JobResultH["JobResultHandler"]
    end
    
    subgraph "Event Persistence [EventStore]"
        JobCreated["mcp.job.created"]
        JobUpdated["mcp.job.updated"]
        JobCompleted["mcp.job.completed"]
        JobFailed["mcp.job.failed"]
    end
    
    StartJob -->|"asyncio.create_task"| RunJob
    StartJob -->|"asyncio.create_task"| MonitorJob
    StartJob -->|"_append_event"| JobCreated
    
    RunJob -->|"on success"| JobCompleted
    RunJob -->|"on exception"| JobFailed
    
    MonitorJob -->|"queries EventStore"| DeriveStatus["_derive_status_message()"]
    DeriveStatus -->|"calls"| UpdateStatus
    UpdateStatus -->|"_append_event"| JobUpdated
    
    JobStatusH -->|"calls"| GetSnapshot
    JobWaitH -->|"calls"| WaitChange
    JobResultH -->|"calls"| GetSnapshot
```

**Sources**: [src/ouroboros/mcp/job_manager.py:189-454](), [src/ouroboros/mcp/tools/job_handlers.py:1-10]()

---

## Job Lifecycle

Jobs transition through states defined by the `JobStatus` enum [src/ouroboros/mcp/job_manager.py:25-34]():

| Status | Description |
| :--- | :--- |
| `QUEUED` | Job created but execution hasn't started. |
| `RUNNING` | The background task is currently active. |
| `CANCEL_REQUESTED` | User requested cancellation; waiting for task to stop. |
| `COMPLETED` | Task finished successfully. |
| `FAILED` | Task stopped due to an unhandled exception. |
| `CANCELLED` | Task was successfully cancelled. |
| `INTERRUPTED` | Task stopped due to an external interrupt (e.g. timeout). |

**Terminal states** (`COMPLETED`, `FAILED`, `CANCELLED`, `INTERRUPTED`) are identified by the `JobSnapshot.is_terminal` property [src/ouroboros/mcp/job_manager.py:63-69](). Once terminal, jobs remain in the event store for 1 hour (`_JOB_TTL`) before cleanup [src/ouroboros/mcp/job_manager.py:83]().

### Cooperative Cancellation
Long-running jobs utilize the `AgentProcess` pattern for cooperative lifecycle management [src/ouroboros/orchestrator/agent_process.py:1-40](). 
* `cancel()` sets a flag that the work loop checks at deterministic points (start of AC iteration, before LLM/tool calls) [src/ouroboros/orchestrator/agent_process.py:15-18]().
* `pause()` and `resume()` land `control.directive.emitted` events in the journal to maintain a durable replayable history [src/ouroboros/orchestrator/agent_process.py:74-76]().

**Sources**: [src/ouroboros/mcp/job_manager.py:25-83](), [src/ouroboros/orchestrator/agent_process.py:1-128]()

---

## Tool Integration and Dispatch

### Async Start Handlers
Handlers like `StartExecuteSeedHandler` and `StartEvaluateHandler` do not perform work themselves. Instead, they wrap a synchronous handler and delegate it to the `JobManager`.

```mermaid
graph LR
    subgraph "MCP Client (e.g. Claude)"
        Call["Tool Call: start_execute_seed"]
    end
    
    subgraph "MCP Tool [src/ouroboros/mcp/tools/job_handlers.py]"
        StartH["StartExecuteSeedHandler.handle()"]
    end
    
    subgraph "Job Infrastructure"
        Manager["JobManager.start_job()"]
        InnerH["ExecuteSeedHandler.handle()"]
    end
    
    Call --> StartH
    StartH -->|"wraps InnerH as runner"| Manager
    Manager -->|"returns job_id"| Call
```

### Specialized Dispatch: Execution Recovery
The `JobManager` includes logic to recover jobs from persisted execution events if the process restarts or the accounting stalls [src/ouroboros/mcp/job_manager.py:132-167](). If an execution is marked as terminal in the `EventStore`, the `JobManager` can synthesize a completion event to resolve the pending job [src/ouroboros/mcp/job_manager.py:171-186]().

**Sources**: [src/ouroboros/mcp/job_manager.py:132-167](), [src/ouroboros/mcp/tools/job_handlers.py:1-10](), [tests/unit/mcp/test_job_manager.py:138-186]()

---

## Monitoring and Status Updates

The `_monitor_job()` task [src/ouroboros/mcp/job_manager.py:290-306]() derives human-readable status by querying the `EventStore` for linked events. This allows a generic "Job" to report specific progress like "3/5 Acceptance Criteria completed".

### Status Derivation Logic
The `_derive_status_message()` method [src/ouroboros/mcp/job_manager.py:308-354]() checks linked entities in priority order:
1.  **Execution Progress**: If an `execution_id` is linked, it fetches `workflow.progress.updated` events [src/ouroboros/mcp/job_manager.py:314-325]().
2.  **Session State**: If a `session_id` is linked, it checks the `SessionRepository` for message counts and state changes [src/ouroboros/mcp/job_manager.py:327-339]().
3.  **Evolutionary Lineage**: If a `lineage_id` is linked, it checks for generation-level progress or watchdog decisions [src/ouroboros/mcp/job_manager.py:341-352]().

Special handling exists for **watchdog decisions** (e.g., timeout due to stagnation), which are projected into the job message to inform the user why an evolution step was interrupted [src/ouroboros/mcp/job_manager.py:344-352](), [tests/unit/mcp/test_job_manager.py:74-107]().

**Sources**: [src/ouroboros/mcp/job_manager.py:290-354](), [src/ouroboros/mcp/tools/job_handlers.py:19-30](), [tests/unit/mcp/test_job_manager.py:74-136]()

---

## Job Management Tools

The following tools provide the interface for interacting with background jobs [src/ouroboros/mcp/tools/job_handlers.py:1-9]():

| Tool Name | Handler Class | Purpose |
| :--- | :--- | :--- |
| `ouroboros_job_status` | `JobStatusHandler` | Returns a `JobSnapshot` with the current message and status [src/ouroboros/mcp/tools/job_handlers.py:17](). |
| `ouroboros_job_wait` | `JobWaitHandler` | Blocks (long-polls) until the job's event cursor advances [src/ouroboros/mcp/tools/job_handlers.py:18](). |
| `ouroboros_job_result` | `JobResultHandler` | Returns the final `MCPToolResult` text and metadata [src/ouroboros/mcp/tools/job_handlers.py:16](). |
| `ouroboros_cancel_job` | `CancelJobHandler` | Terminates the background task and associated runners [src/ouroboros/mcp/tools/job_handlers.py:8](). |
| `ouroboros_cancel_execution` | `CancelExecutionHandler` | Specialized cancellation for session-based executions [src/ouroboros/mcp/tools/job_handlers.py:4](). |

**Sources**: [src/ouroboros/mcp/tools/job_handlers.py:1-167](), [src/ouroboros/mcp/job_manager.py:433-454]()

---

# Page: Brownfield Project Exploration

# Brownfield Project Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/config-reference.md](docs/config-reference.md)
- [docs/runtime-guides/codex.md](docs/runtime-guides/codex.md)
- [skills/brownfield/SKILL.md](skills/brownfield/SKILL.md)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/brownfield.py](src/ouroboros/bigbang/brownfield.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/cli/commands/setup.py](src/ouroboros/cli/commands/setup.py)
- [src/ouroboros/mcp/tools/brownfield_handler.py](src/ouroboros/mcp/tools/brownfield_handler.py)
- [src/ouroboros/persistence/brownfield.py](src/ouroboros/persistence/brownfield.py)
- [src/ouroboros/persistence/schema.py](src/ouroboros/persistence/schema.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_brownfield.py](tests/unit/bigbang/test_brownfield.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/cli/test_mcp_startup_cleanup.py](tests/unit/cli/test_mcp_startup_cleanup.py)
- [tests/unit/cli/test_setup.py](tests/unit/cli/test_setup.py)
- [tests/unit/mcp/tools/test_brownfield_handler.py](tests/unit/mcp/tools/test_brownfield_handler.py)
- [tests/unit/persistence/test_brownfield_store.py](tests/unit/persistence/test_brownfield_store.py)

</details>



Brownfield project exploration is Ouroboros's mechanism for automatically discovering and understanding existing codebases during the interview phase. When a user initiates an interview from within an existing project directory, the system detects configuration files, analyzes the tech stack, discovers key type definitions, identifies architectural patterns, and produces a structured summary that is injected into the interview system prompt. This allows the Socratic interviewer to ask informed, confirmation-based questions rather than open-ended discovery questions.

For information about the broader interview process, see [Interview Engine](#5.2.1). For details on how this context affects the evolutionary loop, see [Lineage Tracking and Evolution](#6.4).

---

## Detection Phase

Brownfield detection happens automatically when `InterviewEngine.start_interview()` receives a `cwd` parameter. The system checks for the presence of any recognized configuration files to determine whether the directory contains an existing codebase.

### Detection Logic

The detection logic is integrated into the interview initialization flow. If a `cwd` is provided, the system marks the state as brownfield and triggers asynchronous exploration.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserDir["User's Project Directory"]
        UserIntent["'I want to add a feature to this repo'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        IE["InterviewEngine.start_interview()"]
        IS["InterviewState"]
        CE["CodebaseExplorer"]
        Store["BrownfieldStore"]
    end

    UserDir --> IE
    UserIntent --> IE
    IE -->|Initializes| IS
    IS -->|is_brownfield = True| CE
    CE -->|Persists Discovery| Store
```

**Sources:** [src/ouroboros/bigbang/interview.py:172-175](), [src/ouroboros/persistence/brownfield.py:100-126]()

### Recognized Configuration Files

The system identifies technology stacks by looking for specific markers. The following files trigger brownfield status:

| Config File | Technology Stack |
|-------------|------------------|
| `go.mod`, `go.sum` | Go |
| `Cargo.toml` | Rust |
| `package.json`, `tsconfig.json` | JavaScript/TypeScript |
| `pyproject.toml`, `setup.py`, `requirements.txt` | Python |
| `pom.xml`, `build.gradle` | Java/Kotlin |
| `Gemfile` | Ruby |
| `mix.exs` | Elixir |
| `composer.json` | PHP |

---

## Exploration Architecture

Once brownfield status is confirmed, the `CodebaseExplorer` scans directories to extract actionable context. The exploration is guarded by the `explore_completed` flag in `InterviewState` to ensure it runs exactly once per interview.

### CodebaseExplorer Component Diagram

```mermaid
graph TB
    subgraph "InterviewEngine"
        TriggerMethod["_trigger_codebase_exploration(state)"]
        Guard{"explore_completed?"}
        InstantiateExplorer["CodebaseExplorer(llm_adapter, model)"]
    end
    
    subgraph "CodebaseExplorer"
        ExploreMethod["explore(paths)"]
        ScanDir["_scan_directory(dir_path)"]
        SummarizeLLM["_summarize_with_llm(scan)"]
    end
    
    subgraph "DataStructures" ["Data Structures"]
        ScanDict["scan: dict<br/>{tech_stack, key_types,<br/>key_patterns, dependencies}"]
        ExploreResult["CodebaseExploreResult"]
    end
    
    subgraph "Persistence"
        BS["BrownfieldStore"]
        Table["brownfield_repos_table"]
    end
    
    TriggerMethod --> Guard
    Guard -->|False| InstantiateExplorer
    InstantiateExplorer --> ExploreMethod
    ExploreMethod --> ScanDir
    ScanDir --> ScanDict
    ScanDict --> SummarizeLLM
    SummarizeLLM --> ExploreResult
    ExploreResult --> BS
    BS --> Table
```

**Sources:** [src/ouroboros/bigbang/interview.py:172-176](), [src/ouroboros/persistence/brownfield.py:100-126](), [src/ouroboros/persistence/schema.py:19-20]()

### Exploration Flow

The exploration process follows these steps:

1. **Path Validation**: Verifies paths are directories and accessible.
2. **Directory Scanning**: Iterates through files, excluding noisy directories like `node_modules` or `.git`.
3. **LLM Summarization**: Uses `_summarize_with_llm()` to condense technical findings into a concise narrative.
4. **State Update**: The resulting summary is stored in `state.codebase_context` [src/ouroboros/bigbang/interview.py:174-174]().

**Sources:** [src/ouroboros/bigbang/interview.py:172-176](), [src/ouroboros/mcp/tools/brownfield_handler.py:131-134]()

---

## Tech Stack and Dependency Analysis

The scanner identifies tech stacks by detecting configuration files and extracting their contents. It uses specific weights to calculate ambiguity when brownfield context is present.

### Ambiguity Scoring Weights

When `is_brownfield` is true, the `AmbiguityScorer` shifts weights to account for codebase context.

| Component | Weight |
|-----------|--------|
| Goal Clarity | 0.35 |
| Constraint Clarity | 0.25 |
| Success Criteria Clarity | 0.25 |
| **Context Clarity** | **0.15** |

**Sources:** [src/ouroboros/bigbang/ambiguity.py:51-54]()

### Clarity Floors for Auto-Completion

To prevent premature termination of a brownfield interview, the system enforces specific clarity floors:

| Metric | Floor |
|--------|-------|
| `GOAL_CLARITY_FLOOR` | 0.75 |
| `CONSTRAINT_CLARITY_FLOOR` | 0.65 |
| `SUCCESS_CRITERIA_CLARITY_FLOOR` | 0.70 |
| `BROWNFIELD_CONTEXT_CLARITY_FLOOR` | 0.60 |

**Sources:** [src/ouroboros/bigbang/ambiguity.py:40-43]()

---

## Brownfield Repository Management (MCP)

The `BrownfieldHandler` provides an MCP tool (`ouroboros_brownfield`) for managing repository registrations. This allows external agents (like Claude) to interact with the Ouroboros brownfield database.

### MCP Tool Actions

The tool supports several actions dispatched via `_detect_action()`:

*   **scan**: Walks a root (defaulting to `~`) to find git repos and worktrees [src/ouroboros/mcp/tools/brownfield_handler.py:107-108]().
*   **register**: Manually adds a single repository path to the database [src/ouroboros/mcp/tools/brownfield_handler.py:108-109]().
*   **query**: Lists registered repos or retrieves the default context [src/ouroboros/mcp/tools/brownfield_handler.py:109-110]().
*   **set_default**: Marks a specific repo as the primary context for future interviews [src/ouroboros/mcp/tools/brownfield_handler.py:110-112]().

**Sources:** [src/ouroboros/mcp/tools/brownfield_handler.py:46-68](), [src/ouroboros/mcp/tools/brownfield_handler.py:92-116]()

### Git Worktree Support

The `scan` action specifically handles Git worktrees. If a normal repo root is found, Ouroboros registers discovered local repositories including Git-reported linked worktrees from normal repo roots [src/ouroboros/mcp/tools/brownfield_handler.py:6-8]().

---

## Persistence and Data Flow

All brownfield data is persisted in a SQLite database via the `BrownfieldStore`.

### Data Flow Diagram

```mermaid
graph LR
    subgraph "MCPInterface" ["MCP Interface"]
        Handler["BrownfieldHandler"]
    end

    subgraph "CoreLogic" ["Core Logic"]
        BR["register_repo()"]
        SR["scan_and_register()"]
    end

    subgraph "PersistenceLayer" ["Persistence Layer"]
        Store["BrownfieldStore"]
        Repo["BrownfieldRepo (Model)"]
        DB[("ouroboros.db")]
    end

    Handler -->|Action: register| BR
    Handler -->|Action: scan| SR
    BR --> Store
    SR --> Store
    Store -->|Maps to| Repo
    Repo -->|SQLAlchemy| DB
```

**Sources:** [src/ouroboros/mcp/tools/brownfield_handler.py:72-84](), [src/ouroboros/persistence/brownfield.py:100-126](), [src/ouroboros/persistence/brownfield.py:23-35]()

### BrownfieldRepo Model

The `BrownfieldRepo` is an immutable representation of a registered codebase:
*   `path`: Absolute filesystem path [src/ouroboros/persistence/brownfield.py:31]().
*   `name`: Human-readable identifier [src/ouroboros/persistence/brownfield.py:32]().
*   `is_default`: Boolean flag indicating if it should be auto-injected as context [src/ouroboros/persistence/brownfield.py:34]().

**Sources:** [src/ouroboros/persistence/brownfield.py:23-35]()

---

## Seed Generation with Context

When an interview reaches the ambiguity threshold (`AMBIGUITY_THRESHOLD = 0.2`), the `SeedGenerator` captures the brownfield findings into the immutable `Seed` object.

*   **Ambiguity Gating**: The generator validates that the `ambiguity_score` is within the threshold before proceeding [src/ouroboros/bigbang/seed_generator.py:182-195]().
*   **Context Injection**: Discovered paths and summaries are embedded into the `SeedMetadata` and `BrownfieldContext` [src/ouroboros/bigbang/seed_generator.py:179-183]().

**Sources:** [src/ouroboros/bigbang/seed_generator.py:146-200](), [src/ouroboros/bigbang/ambiguity.py:35]()

---

# Page: Lineage Tracking and Evolution

# Lineage Tracking and Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agentos/projection-followups.md](docs/agentos/projection-followups.md)
- [docs/agentos/workflow-ir-projection-mapping.md](docs/agentos/workflow-ir-projection-mapping.md)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/harness/projection_builder.py](src/ouroboros/harness/projection_builder.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [src/ouroboros/mcp/tools/projection_handlers.py](src/ouroboros/mcp/tools/projection_handlers.py)
- [src/ouroboros/tui/screens/lineage_detail.py](src/ouroboros/tui/screens/lineage_detail.py)
- [src/ouroboros/tui/screens/lineage_selector.py](src/ouroboros/tui/screens/lineage_selector.py)
- [src/ouroboros/tui/widgets/lineage_tree.py](src/ouroboros/tui/widgets/lineage_tree.py)
- [tests/fixtures/projection/mechanical_evaluation_events.json](tests/fixtures/projection/mechanical_evaluation_events.json)
- [tests/integration/test_ir_projection_consistency.py](tests/integration/test_ir_projection_consistency.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/harness/test_projection_builder.py](tests/unit/harness/test_projection_builder.py)
- [tests/unit/test_evolve_rewind.py](tests/unit/test_evolve_rewind.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)
- [tests/unit/test_projector_rewind.py](tests/unit/test_projector_rewind.py)
- [tests/unit/test_ralph_rewind.py](tests/unit/test_ralph_rewind.py)
- [tests/unit/tui/test_lineage_viewer.py](tests/unit/tui/test_lineage_viewer.py)

</details>



## Purpose and Scope

This document describes how Ouroboros tracks, visualizes, and manages ontology evolution across generations. The lineage system provides:

- **Event-sourced lineage tracking** using `LineageProjector` to reconstruct `OntologyLineage` from events.
- **Interactive TUI visualization** with split-view tree and generation details.
- **Time-travel rewind operations** with state recovery and discarded generation history.
- **Ontology delta computation** to measure structural changes between generations.
- **Graceful interruption and resume** via `lineage.generation.interrupted` events.
- **Async Job Monitoring** for evolutionary steps via `JobManager`.
- **Harness Projections** for read-only Run/Stage/Step analysis of execution events.

For information about the evolutionary loop mechanics (Wonder → Reflect cycle), see [The Evolutionary Loop (3.2)](). For event storage internals, see [Event Store and Persistence (5.2.4)]().

---

## Lineage as an Event-Sourced Read Model

The `OntologyLineage` data structure is a **read model** projected from events stored in the `EventStore`. This architecture provides complete auditability and enables phase-level resume capabilities [src/ouroboros/core/lineage.py:7-10]().

### Event Sourcing Foundation

All lineage state changes are captured as immutable events:

| Event Type | Purpose | Key Data |
|------------|---------|----------|
| `lineage.created` | New lineage initialized | `goal` [src/ouroboros/events/lineage.py:13-25]() |
| `lineage.generation.started` | Generation begins | `generation_number`, `phase` [src/ouroboros/events/lineage.py:28-44]() |
| `lineage.generation.completed` | Generation succeeds | `ontology_snapshot`, `evaluation_summary` [src/ouroboros/events/lineage.py:47-80]() |
| `lineage.generation.interrupted` | Graceful SIGINT shutdown | `last_completed_phase`, `seed_json` [src/ouroboros/events/lineage.py:116-149]() |
| `lineage.generation.failed` | Generation fails | `error`, `phase` [src/ouroboros/events/lineage.py:97-113]() |
| `lineage.rewound` | User rewinds to previous gen | `from_generation`, `to_generation` [src/ouroboros/events/lineage.py:232-246]() |
| `lineage.converged` | Loop termination reached | `similarity`, `reason` [src/ouroboros/events/lineage.py:196-212]() |
| `lineage.generation.watchdog_decision` | Watchdog control event | `action`, `reason` [src/ouroboros/events/lineage.py:152-176]() |

**Sources:** [src/ouroboros/events/lineage.py:1-246](), [src/ouroboros/core/lineage.py:1-10]()

### LineageProjector Pattern

The `LineageProjector` implements the fold/reduce logic. It processes a stream of `BaseEvent` objects to reconstruct the current `OntologyLineage` state [src/ouroboros/evolution/projector.py:31-40]().

```mermaid
graph LR
    subgraph "Event Store (SQLite)"
        ES["EventStore<br/>(persistence.event_store)"]
    end

    subgraph "Projection Logic"
        LP["LineageProjector.project()<br/>(evolution.projector)"]
        FR["find_resume_point()"]
    end

    subgraph "Read Models"
        OL["OntologyLineage<br/>(core.lineage)"]
        GR["GenerationRecord"]
    end

    ES -- "replay_lineage(id)" --> LP
    LP -- "folds events" --> OL
    OL -- "contains" --> GR
    LP -- "determines" --> FR
```
**Diagram: Lineage Projection from Code Entities**

The projector handles complex state transitions, such as mapping `lineage.generation.interrupted` to the `INTERRUPTED` phase, which allows `EvolutionaryLoop` to resume from the last successful phase [src/ouroboros/evolution/projector.py:144-168](). It also tracks `directive_emissions` to provide a history of control decisions made during the evolution [src/ouroboros/evolution/projector.py:55-57]().

**Sources:** [src/ouroboros/evolution/projector.py:31-168](), [tests/unit/test_graceful_shutdown.py:64-105]()

---

## Lineage Data Structures

### OntologyLineage Model

`OntologyLineage` is a frozen Pydantic model representing the complete evolutionary history [src/ouroboros/core/lineage.py:229-231]().

```mermaid
classDiagram
    class OntologyLineage {
        +str lineage_id
        +str goal
        +tuple~GenerationRecord~ generations
        +tuple~RewindRecord~ rewind_history
        +tuple~ControlDirectiveEmission~ directive_emissions
        +LineageStatus status
        +datetime created_at
    }
    
    class GenerationRecord {
        +int generation_number
        +str seed_id
        +OntologySchema ontology_snapshot
        +EvaluationSummary evaluation_summary
        +GenerationPhase phase
        +str seed_json
        +str execution_output
        +str failure_error
    }
    
    class EvaluationSummary {
        +bool final_approved
        +float score
        +float drift_score
        +float reward_hacking_risk
        +tuple~ACResult~ ac_results
        +tuple~FeedbackMetadata~ feedback_metadata
    }
    
    OntologyLineage "1" *-- "0..*" GenerationRecord
    GenerationRecord "1" *-- "0..1" EvaluationSummary
```
**Diagram: Code Entity Relationship - Lineage Models**

**Sources:** [src/ouroboros/core/lineage.py:150-265](), [src/ouroboros/evolution/projector.py:53-56]()

### GenerationPhase Lifecycle

The `GenerationPhase` enum tracks the lifecycle of a single generation, enabling fine-grained error recovery and status reporting [src/ouroboros/core/lineage.py:33-44]().

| Phase | Description |
|-------|-------------|
| `WONDERING` | `WonderEngine` is identifying ambiguities [src/ouroboros/evolution/wonder.py:65](). |
| `REFLECTING` | `ReflectEngine` is synthesizing improvements [src/ouroboros/evolution/reflect.py:60](). |
| `SEEDING` | `SeedGenerator` is producing the new YAML spec. |
| `EXECUTING` | `OrchestratorRunner` is executing the seed. |
| `EVALUATING` | The 3-stage evaluation pipeline is running. |
| `INTERRUPTED` | Execution was stopped via SIGINT (Ctrl+C) [src/ouroboros/events/lineage.py:123-127](). |
| `FAILED` | Generation crashed or hit a terminal error. |

**Sources:** [src/ouroboros/core/lineage.py:33-44](), [src/ouroboros/evolution/loop.py:106-119]()

---

## Ontology Evolution and Deltas

The system tracks how the ontology evolves (O₁ → O₂ → Oₙ). The `OntologyDelta` class computes structural changes between two snapshots.

### Wonder and Reflect Engines

Evolution is driven by two primary engines:
- **WonderEngine**: Analyzes current ontology and evaluation results to identify gaps and "tensions" [src/ouroboros/evolution/wonder.py:65]().
- **ReflectEngine**: Proposes `OntologyMutation` actions (ADD, MODIFY, REMOVE) based on `WonderOutput` and execution results [src/ouroboros/evolution/reflect.py:60]().

### Similarity and Convergence

The similarity score (0.0 to 1.0) is used by `ConvergenceCriteria` to determine when the loop should terminate [src/ouroboros/evolution/loop.py:85-86](). Convergence is reached when the structural similarity between generations meets the `convergence_threshold` (default 0.95) [src/ouroboros/evolution/loop.py:85]().

**Sources:** [src/ouroboros/evolution/loop.py:80-92]()

---

## Job Management and Async Evolution

Evolutionary steps are often long-running and managed via the `JobManager` [src/ouroboros/mcp/job_manager.py:1-20]().

### Job Lifecycle Monitoring

The `JobManager` tracks background tasks using `JobSnapshot` objects [src/ouroboros/mcp/job_manager.py:47-61](). It provides:
- **Status Derivation**: Translates internal events into human-readable job messages [src/ouroboros/mcp/job_manager.py:25-34]().
- **Execution Terminal Recovery**: If a job's runner task is lost but the underlying execution completes, the `JobManager` can reconstruct the completion state from the synthetic `mcp.job.completed` event [src/ouroboros/mcp/job_manager.py:171-186]().

```mermaid
graph TD
    subgraph "JobManager (mcp.job_manager)"
        JM["JobManager"]
        JT["Runner Task"]
        JS["JobSnapshot"]
    end

    subgraph "Evolution (evolution.loop)"
        EL["EvolutionaryLoop.evolve_step()"]
    end

    EL -- "start_job" --> JM
    JM -- "spawns" --> JT
    JT -- "emits lineage events" --> ES["EventStore"]
    JM -- "reconstructs" --> JS
```
**Diagram: Job Management and Evolution Flow**

**Sources:** [src/ouroboros/mcp/job_manager.py:47-191]()

---

## Harness Projections

Beyond ontology lineage, the system provides **Harness Projections** to reconstruct the mechanical execution history (Runs, Stages, and Steps) from lower-level events [src/ouroboros/harness/projection_builder.py:1-15]().

### Projection Architecture
The `ProjectionBuilder` performs a pure read transformation over `BaseEvent` sequences [src/ouroboros/harness/projection_builder.py:29-30](). It pairs start/return events for tools and LLM calls into stable records:

- **StepRecord**: Represents a discrete unit of work (e.g., a `Bash` command or a model request) [src/ouroboros/harness/projection_builder.py:49-50]().
- **ArtifactRecord**: Links produced files or data to specific steps [src/ouroboros/harness/projection_builder.py:45]().
- **VerdictRecord**: Captures evaluation results and evidence for specific steps [src/ouroboros/harness/projection_builder.py:52]().

### MCP Query Surface
The `ProjectionQueryHandler` exposes these projections via the `ouroboros_query_projection` MCP tool [src/ouroboros/mcp/tools/projection_handlers.py:52-57](). This allows external agents or TUIs to inspect the execution history of any session or execution aggregate without direct database access.

```mermaid
graph LR
    subgraph "Event Source"
        E1["tool.call.started"]
        E2["tool.call.returned"]
    end

    subgraph "Projection Logic (harness.projection_builder)"
        PB["ProjectionBuilder"]
        BP["build_projection()"]
    end

    subgraph "Output Model (harness.projection)"
        RR["RunRecord"]
        SR["StepRecord (kind: SHELL_COMMAND)"]
    end

    E1 & E2 --> PB
    PB --> BP
    BP --> RR
    RR --> SR
```
**Diagram: Harness Event Projection Flow**

**Sources:** [src/ouroboros/harness/projection_builder.py:1-81](), [src/ouroboros/mcp/tools/projection_handlers.py:39-100](), [tests/unit/harness/test_projection_builder.py:148-176]()

---

## Rewind and Time Travel

Rewind operations allow users to discard unsuccessful branches and resume from a previous stable generation.

### Rewind Mechanics
1. **Event Persistence**: A `lineage.rewound` event is appended to the `EventStore` carrying `from_generation` and `to_generation` [src/ouroboros/events/lineage.py:232-246]().
2. **State Truncation**: `LineageProjector` detects the rewind event and updates the `rewind_history` [src/ouroboros/evolution/projector.py:182-201]().
3. **Resume Determination**: `find_resume_point()` scans events to find the latest valid generation and phase [src/ouroboros/evolution/projector.py:215-240]().

**Sources:** [src/ouroboros/events/lineage.py:232-246](), [src/ouroboros/evolution/projector.py:182-240]()

---

## Integration with Evolutionary Loop

The `EvolutionaryLoop` manages the execution of generations and utilizes lineage tracking to maintain continuity.

### Graceful Shutdown and Resume
When a user interrupts the loop (SIGINT), the `EvolutionaryLoop` catches the signal and emits a `lineage.generation.interrupted` event [src/ouroboros/evolution/loop.py:144-156](). This event captures the `last_completed_phase` and the current `seed_json`, allowing subsequent runs to resume exactly where they left off [src/ouroboros/events/lineage.py:116-149]().

### Control Directives and Watchdogs
The loop uses a `GenerationProgressWatchdog` to detect stagnation [src/ouroboros/evolution/loop.py:61-64](). Decisions made by the watchdog (e.g., timeout) are emitted as `lineage.generation.watchdog_decision` events [src/ouroboros/events/lineage.py:152-176]().

**Sources:** [src/ouroboros/evolution/loop.py:132-156](), [src/ouroboros/events/lineage.py:152-176](), [tests/unit/test_graceful_shutdown.py:147-184]()

---

# Page: Drift Detection and Observability

# Drift Detection and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agentos/release-readiness.md](docs/agentos/release-readiness.md)
- [hooks/hooks.json](hooks/hooks.json)
- [scripts/drift-monitor.py](scripts/drift-monitor.py)
- [scripts/keyword-detector.py](scripts/keyword-detector.py)
- [src/ouroboros/auto/progress.py](src/ouroboros/auto/progress.py)
- [src/ouroboros/cli/commands/status.py](src/ouroboros/cli/commands/status.py)
- [src/ouroboros/cli/commands/workflow_ir.py](src/ouroboros/cli/commands/workflow_ir.py)
- [src/ouroboros/core/__init__.py](src/ouroboros/core/__init__.py)
- [src/ouroboros/core/directive.py](src/ouroboros/core/directive.py)
- [src/ouroboros/mcp/tools/query_handlers.py](src/ouroboros/mcp/tools/query_handlers.py)
- [src/ouroboros/observability/logging.py](src/ouroboros/observability/logging.py)
- [tests/integration/auto/test_status_unified.py](tests/integration/auto/test_status_unified.py)
- [tests/unit/auto/test_cli_progress.py](tests/unit/auto/test_cli_progress.py)
- [tests/unit/auto/test_progress.py](tests/unit/auto/test_progress.py)
- [tests/unit/cli/test_main.py](tests/unit/cli/test_main.py)
- [tests/unit/cli/test_status.py](tests/unit/cli/test_status.py)
- [tests/unit/cli/test_status_run.py](tests/unit/cli/test_status_run.py)
- [tests/unit/core/test_directive.py](tests/unit/core/test_directive.py)
- [tests/unit/observability/test_logging.py](tests/unit/observability/test_logging.py)
- [tests/unit/scripts/test_hook_script_stdio.py](tests/unit/scripts/test_hook_script_stdio.py)
- [tests/unit/scripts/test_keyword_detector.py](tests/unit/scripts/test_keyword_detector.py)
- [tests/unit/test_main_entry_point.py](tests/unit/test_main_entry_point.py)

</details>



This page documents the drift detection and observability subsystem in Ouroboros, which measures deviation from seed specifications during execution and tracks execution metrics for monitoring and debugging.

**Purpose**: The drift detection system quantifies how far execution has deviated from the original goal, constraints, and ontology, enabling early detection of specification violations. The observability layer emits structured events and unified status reports for real-time monitoring and post-execution analysis.

**Scope**: This page covers drift measurement triggers, observability event schemas, and the status projection system used to track session health. For execution tracking and session management, see [Orchestrator Runner [5.2.2]](). For event persistence and querying, see [Event Store and Persistence [5.2.4]]().

---

## Drift Measurement Components

The drift measurement system calculates deviation from the original seed specification using weighted components. Drift monitoring is integrated directly into the Claude environment via `PostToolUse` hooks that trigger on `Write` or `Edit` operations [hooks/hooks.json:27-38]().

### Drift Monitoring Hook

Title: Drift Monitor Execution Logic
```mermaid
graph TD
    subgraph "Claude Code Environment"
        UserPrompt["User Prompt"]
        ToolUse["PostToolUse Hook (Write|Edit)"]
    end

    subgraph "drift-monitor.py"
        Trigger["scripts/drift-monitor.py"]
        Invoke["Invoke /ouroboros:status via MCP"]
    end

    subgraph "Ouroboros MCP Server"
        StatusSkill["/ouroboros:status"]
        SessionHandler["SessionStatusHandler"]
        MeasureDrift["Measure Goal/Ontology Drift"]
    end

    ToolUse --> Trigger
    Trigger --> Invoke
    Invoke --> StatusSkill
    StatusSkill --> SessionHandler
    SessionHandler --> MeasureDrift
```
Sources: [hooks/hooks.json:27-38](), [src/ouroboros/mcp/tools/query_handlers.py:37-41](), [scripts/keyword-detector.py:120-128]()

### Drift and Status Triggers
The `keyword-detector.py` script maps natural language queries to the drift detection skill [scripts/keyword-detector.py:120-128]().

| Trigger Pattern | Target Skill |
|:---|:---|
| `ooo status` | `/ouroboros:status` |
| `ooo drift` | `/ouroboros:status` |
| `am i drifting` | `/ouroboros:status` |
| `goal deviation` | `/ouroboros:status` |
| `check drift` | `/ouroboros:status` |

Sources: [scripts/keyword-detector.py:54-54](), [scripts/keyword-detector.py:120-128]()

---

## Unified Status and Projections

Ouroboros provides a unified observability surface that merges high-level pipeline state with low-level execution events. This is surfaced through the `ooo status` command and the `ouroboros_session_status` MCP tool [src/ouroboros/cli/commands/status.py:30-34]().

### Auto + Ralph Status Block
For `ooo auto` sessions, the system reconciles the `AutoPhase` with the underlying `ralph` job status [src/ouroboros/mcp/tools/query_handlers.py:128-149](). This includes tracking the "gap window" where a job is dispatched but not yet recorded [src/ouroboros/mcp/tools/query_handlers.py:172-180]().

| Field | Source | Description |
|:---|:---|:---|
| `Phase` | `AutoPhase` | Current stage of the evolutionary loop (e.g., `INTERVIEW`, `RUN`) [src/ouroboros/cli/commands/status.py:50-50](). |
| `Job ID` | `ralph_job_id` | The specific execution job identifier [src/ouroboros/cli/commands/status.py:97-97](). |
| `Generation` | `ralph_current_generation` | Current iteration in the evolutionary cycle [src/ouroboros/cli/commands/status.py:100-100](). |
| `Stop Reason` | `ralph_stop_reason` | Why the last execution stopped (e.g., `qa passed`) [src/ouroboros/cli/commands/status.py:101-101](). |

Sources: [src/ouroboros/cli/commands/status.py:37-110](), [src/ouroboros/mcp/tools/query_handlers.py:88-126]()

### Status Run Projections
The `ooo status run` command builds a read-only projection from persisted events using `ProjectionQueryHandler` [src/ouroboros/cli/commands/status.py:153-192](). This command follows a strict exit code contract:
- `0`: Success [src/ouroboros/cli/commands/status.py:142-142]().
- `2`: Unknown run/execution ID [src/ouroboros/cli/commands/status.py:144-144]().
- `64`: Malformed input [src/ouroboros/cli/commands/status.py:145-145]().

Sources: [src/ouroboros/cli/commands/status.py:136-146](), [tests/unit/cli/test_status_run.py:1-11]()

---

## Structured Progress Events

Observers such as the CLI and TUI subscribe to `AutoProgressEvent` streams to monitor the `ooo auto` pipeline without polling the disk [src/ouroboros/auto/progress.py:1-7]().

### Progress Event Schema
Each `AutoProgressEvent` is a snapshot of the pipeline state at a point in time [src/ouroboros/auto/progress.py:21-26]().

| Kind | Trigger | Context Provided |
|:---|:---|:---|
| `phase` | Phase transition | `message` [src/ouroboros/auto/progress.py:30-34](). |
| `grade` | Seed review | `grade` [src/ouroboros/auto/progress.py:35-36](). |
| `repair` | Repair cycle | `round` [src/ouroboros/auto/progress.py:37-38](). |
| `question` | Interview prompt | `question` [src/ouroboros/auto/progress.py:39-39](). |
| `answer` | Auto-answerer | `answer`, `answer_source` [src/ouroboros/auto/progress.py:40-40](). |

Sources: [src/ouroboros/auto/progress.py:17-53](), [tests/unit/auto/test_cli_progress.py:25-54]()

---

## Observability and Control Plane

The Ouroboros core uses a `Directive` vocabulary to express workflow control decisions based on observability data [src/ouroboros/core/directive.py:1-15]().

### Workflow Directives
Directives act as "runtime syscalls" that determine the next phase of the evolutionary loop.

| Directive | Type | Meaning |
|:---|:---|:---|
| `CONTINUE` | Non-terminal | Proceed with the current plan. |
| `EVALUATE` | Non-terminal | Hand off artifacts to the evaluation pipeline. |
| `EVOLVE` | Non-terminal | Emit a next-generation proposal based on feedback. |
| `UNSTUCK` | Non-terminal | Invoke a lateral-thinking persona for stagnation. |
| `CONVERGE` | **Terminal** | Success: Seed's acceptance threshold reached. |
| `CANCEL` | **Terminal** | Terminate execution without success. |

Sources: [src/ouroboros/core/directive.py:1-113]()

### Token and Cost Tracking
Core utilities track context usage to prevent context window overflow and monitor API costs.

- `count_tokens`: Measures token usage for strings [src/ouroboros/core/__init__.py:43-43]().
- `ContextMetrics`: Stores token counts and compression ratios [src/ouroboros/core/__init__.py:40-40]().
- `CostUnits`: Standardized representation of execution costs [src/ouroboros/core/__init__.py:17-17]().
- `DriftScore`: Quantitative measurement of specification deviation [src/ouroboros/core/__init__.py:18-18]().

Sources: [src/ouroboros/core/__init__.py:14-58]()

---

## System Hooks Architecture

Ouroboros leverages Claude Code hooks to provide "always-on" observability and routing without manual command invocation.

Title: Hook Dispatch Architecture
```mermaid
graph LR
    subgraph "Claude Code Settings"
        HooksJson["hooks/hooks.json"]
    end

    subgraph "Hook Scripts"
        KWD["scripts/keyword-detector.py"]
        DM["scripts/drift-monitor.py"]
        SS["scripts/session-start.py"]
    end

    subgraph "Event Context"
        UPS["UserPromptSubmit"]
        PTU["PostToolUse (Write/Edit)"]
        SStart["SessionStart"]
    end

    HooksJson --> UPS
    HooksJson --> PTU
    HooksJson --> SStart
    UPS --> KWD
    PTU --> DM
    SStart --> SS
```
Sources: [hooks/hooks.json:1-38](), [scripts/keyword-detector.py:1-13]()

### Hook Performance and Reliability
- **Timeouts**: `keyword-detector.py` is capped at 5 seconds; `drift-monitor.py` is capped at 3 seconds to minimize latency [hooks/hooks.json:10-34]().
- **Standard I/O**: The system uses `_configure_utf8_stdio` to ensure safe output on non-UTF-8 locales [scripts/keyword-detector.py:21-30]().
- **Setup Gate**: `keyword-detector.py` redirects all commands to `ooo setup` if MCP is not configured, except for bypass skills like `qa` and `resume-session` [scripts/keyword-detector.py:32-41]().

Sources: [hooks/hooks.json:1-40](), [scripts/keyword-detector.py:21-41]()

---

# Page: Auto Pipeline and Domain Profiles

# Auto Pipeline and Domain Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ouroboros/auto/__init__.py](src/ouroboros/auto/__init__.py)
- [src/ouroboros/auto/adapters.py](src/ouroboros/auto/adapters.py)
- [src/ouroboros/auto/answerer.py](src/ouroboros/auto/answerer.py)
- [src/ouroboros/auto/auto_fill.py](src/ouroboros/auto/auto_fill.py)
- [src/ouroboros/auto/checkpoint_commits.py](src/ouroboros/auto/checkpoint_commits.py)
- [src/ouroboros/auto/domain_profile.py](src/ouroboros/auto/domain_profile.py)
- [src/ouroboros/auto/grading.py](src/ouroboros/auto/grading.py)
- [src/ouroboros/auto/interview_driver.py](src/ouroboros/auto/interview_driver.py)
- [src/ouroboros/auto/ledger.py](src/ouroboros/auto/ledger.py)
- [src/ouroboros/auto/pipeline.py](src/ouroboros/auto/pipeline.py)
- [src/ouroboros/auto/policies.py](src/ouroboros/auto/policies.py)
- [src/ouroboros/auto/profiles/__init__.py](src/ouroboros/auto/profiles/__init__.py)
- [src/ouroboros/auto/profiles/coding.py](src/ouroboros/auto/profiles/coding.py)
- [src/ouroboros/auto/profiles/research.py](src/ouroboros/auto/profiles/research.py)
- [src/ouroboros/auto/seed_repairer.py](src/ouroboros/auto/seed_repairer.py)
- [src/ouroboros/auto/seed_reviewer.py](src/ouroboros/auto/seed_reviewer.py)
- [src/ouroboros/auto/state.py](src/ouroboros/auto/state.py)
- [src/ouroboros/auto/worktree.py](src/ouroboros/auto/worktree.py)
- [src/ouroboros/cli/commands/auto.py](src/ouroboros/cli/commands/auto.py)
- [src/ouroboros/mcp/tools/auto_handler.py](src/ouroboros/mcp/tools/auto_handler.py)
- [src/ouroboros/orchestrator/heartbeat.py](src/ouroboros/orchestrator/heartbeat.py)
- [tests/integration/auto/test_domain_profile_plurality.py](tests/integration/auto/test_domain_profile_plurality.py)
- [tests/unit/auto/test_auto_fill.py](tests/unit/auto/test_auto_fill.py)
- [tests/unit/auto/test_domain_profile_coding_parity.py](tests/unit/auto/test_domain_profile_coding_parity.py)
- [tests/unit/auto/test_domain_profile_contracts.py](tests/unit/auto/test_domain_profile_contracts.py)
- [tests/unit/auto/test_interview_pipeline.py](tests/unit/auto/test_interview_pipeline.py)
- [tests/unit/auto/test_ledger_grading_answerer.py](tests/unit/auto/test_ledger_grading_answerer.py)
- [tests/unit/auto/test_pipeline_defaulted_sections_surface.py](tests/unit/auto/test_pipeline_defaulted_sections_surface.py)
- [tests/unit/auto/test_pipeline_evaluate.py](tests/unit/auto/test_pipeline_evaluate.py)
- [tests/unit/auto/test_pipeline_partial_product_terminal.py](tests/unit/auto/test_pipeline_partial_product_terminal.py)
- [tests/unit/auto/test_pipeline_ralph_handoff.py](tests/unit/auto/test_pipeline_ralph_handoff.py)
- [tests/unit/auto/test_research_profile.py](tests/unit/auto/test_research_profile.py)
- [tests/unit/auto/test_safe_default_observability.py](tests/unit/auto/test_safe_default_observability.py)
- [tests/unit/auto/test_seed_repairer_bounded.py](tests/unit/auto/test_seed_repairer_bounded.py)
- [tests/unit/auto/test_state.py](tests/unit/auto/test_state.py)
- [tests/unit/auto/test_surface.py](tests/unit/auto/test_surface.py)
- [tests/unit/auto/test_user_preference_and_floor.py](tests/unit/auto/test_user_preference_and_floor.py)
- [tests/unit/cli/test_auto_command.py](tests/unit/cli/test_auto_command.py)
- [tests/unit/cli/test_auto_domain_activation.py](tests/unit/cli/test_auto_domain_activation.py)
- [tests/unit/test_detached_auto_docs.py](tests/unit/test_detached_auto_docs.py)

</details>



The `ooo auto` pipeline is a high-level supervisor designed to drive a goal from initial requirements crystallization to a verified execution. It implements a spec-first philosophy by enforcing an **A-grade gate**: execution only begins once a high-quality `Seed` (specification) has been generated and validated through a Socratic interview.

## Overview of the Auto Pipeline

The pipeline is governed by `AutoPipeline` [src/ouroboros/auto/pipeline.py:48](), which orchestrates the transition between distinct phases of development. Unlike raw execution, the auto pipeline uses a deterministic state machine to ensure that requirements are bounded, unambiguous, and aligned with the user's goal before any code is generated or modified.

### Pipeline Data Flow
The following diagram illustrates how a user goal is transformed into a running job through the various code entities.

**Diagram: Goal to Execution Flow**
```mermaid
graph TD
    User["User Goal (CLI/MCP)"] --> AP["AutoPipeline.run()"]
    AP --> AID["AutoInterviewDriver.run()"]
    AID --> AB["InterviewBackend (HandlerInterviewBackend)"]
    AB --> IH["InterviewHandler.handle()"]
    
    subgraph "Crystallization Space"
        IH -- "Socratic Questions" --> AA["AutoAnswerer.answer()"]
        AA -- "Conservative Answers" --> SDL["SeedDraftLedger"]
    end
    
    SDL -- "is_seed_ready()" --> SG["SeedGenerator (HandlerSeedGenerator)"]
    SG --> GSH["GenerateSeedHandler"]
    GSH --> S["Seed (YAML Artifact)"]
    
    S -- "A-Grade Gate" --> RS["RunStarter (HandlerRunStarter)"]
    RS --> ESH["StartExecuteSeedHandler"]
    ESH --> J["Job (Ralph/Executor)"]
```
Sources: [src/ouroboros/auto/pipeline.py:107-125](), [src/ouroboros/auto/interview_driver.py:1-41](), [src/ouroboros/auto/adapters.py:111-145](), [src/ouroboros/mcp/tools/auto_handler.py:101-125]()

## AutoPipelineState Machine

The pipeline's lifecycle is managed by the `AutoPhase` enum and persisted via `AutoPipelineState` [src/ouroboros/auto/state.py:21-55](). This allows sessions to be resumed across process restarts using the `--resume` flag [src/ouroboros/cli/commands/auto.py:108-110]().

### Phase Transitions
The state machine enforces a strict linear progression with specific recovery loops:

| Phase | Description | Next Phase(s) |
| :--- | :--- | :--- |
| `CREATED` | Initial state. | `INTERVIEW` |
| `INTERVIEW` | Socratic dialogue to fill the `SeedDraftLedger`. | `SEED_GENERATION` |
| `SEED_GENERATION` | Generating the `Seed` YAML from the ledger. | `REVIEW` |
| `REVIEW` | Automated review of the generated Seed. | `REPAIR` (if < A-grade), `RUN` |
| `REPAIR` | LLM-driven repair of Seed deficiencies. | `REVIEW` |
| `RUN` | Handoff to the execution engine. | `RALPH_HANDOFF`, `COMPLETE` |
| `RALPH_HANDOFF` | Persistent loop mode tracking Ralph execution. | `EVALUATE`, `COMPLETE` |
| `EVALUATE` | Post-execution verification against AC. | `COMPLETE`, `UNSTUCK_LATERAL` |
| `UNSTUCK_LATERAL` | Lateral thinking recovery after failure. | `EVALUATE`, `BLOCKED` |

Sources: [src/ouroboros/auto/state.py:21-55](), [src/ouroboros/auto/pipeline.py:48-63](), [src/ouroboros/mcp/tools/auto_handler.py:53-64]()

## Domain Profiles

Domain Profiles allow the `AutoAnswerer` [src/ouroboros/auto/answerer.py:116-142]() to adapt its behavior based on the type of project. A profile provides domain-specific intent classification, vague term detection, and verifiable predicates.

### Profile Architecture
Profiles are registered in the `DEFAULT_REGISTRY` [src/ouroboros/auto/domain_profile.py:22]().

*   **Coding Profile**: Optimized for software development. It detects terms like "clean code" or "efficient" as vague and requires concrete acceptance criteria [src/ouroboros/auto/profiles/coding.py:10-50]().
*   **Research Profile**: Optimized for information gathering and analysis. It prioritizes source verification and depth of inquiry [src/ouroboros/auto/profiles/research.py:10-45]().

**Diagram: Domain Profile Integration**
```mermaid
classDiagram
    class DomainProfile {
        <<Protocol>>
        +name: str
        +vague_terms: frozenset
        +intent_classifier: IntentClassifier
        +verifiable_predicates: Iterable
    }
    class AutoAnswerer {
        -active_profile: DomainProfile
        +answer(question, ledger)
    }
    class IntentClassifier {
        <<Protocol>>
        +classify(question)
    }
    
    AutoAnswerer --> DomainProfile : delegates
    DomainProfile --> IntentClassifier : uses
    DomainProfile --> VerifiablePredicate : contains
```
Sources: [src/ouroboros/auto/domain_profile.py:13-33](), [src/ouroboros/auto/answerer.py:140-170]()

## The EVALUATE → UNSTUCK_LATERAL Recovery Loop

When a run completes, the pipeline enters the `EVALUATE` phase to check if the execution satisfied the Seed's Acceptance Criteria (AC). If evaluation fails, the system attempts a "Lateral Thinking" recovery.

### Recovery Logic
1.  **EVALUATE**: The `Evaluator` compares the execution output against the `Seed`. If it fails, the `AutoPhase` transitions to `UNSTUCK_LATERAL` [src/ouroboros/auto/state.py:31-32]().
2.  **UNSTUCK_LATERAL**: The system selects a `ThinkingPersona` (e.g., `hacker`, `architect`, `researcher`, `simplifier`, `contrarian`) to analyze the failure and provide advice via a `LateralResult` [src/ouroboros/auto/pipeline.py:17]().
3.  **Loop Bounds**: To prevent infinite loops, the pipeline enforces `MAX_EVALUATE_ROUNDS` (default: 3) [src/ouroboros/auto/state.py:154]().

### Deterministic Guards
The recovery loop is protected by several guards to ensure it remains bounded:
*   **Round Budget**: Total rounds cannot exceed `MAX_EVALUATE_ROUNDS` [src/ouroboros/auto/state.py:154]().
*   **Fingerprint Guard**: If the failure state (fingerprint) is identical to a previous attempt, the loop terminates to prevent oscillation [src/ouroboros/auto/pipeline.py:80-83]().
*   **Persona Exhaustion**: Each persona can only be invoked once per session, tracked via `_VALID_RECOVERY_PERSONAS` [src/ouroboros/auto/state.py:167-169]().

### Operator Choices
If the recovery budget is exhausted, the session enters `BLOCKED` status. The operator is presented with two functional paths [src/ouroboros/auto/pipeline.py:101-104]():
1.  **Re-interview**: Refine the goal to clarify requirements (the in-state Seed cannot be edited mid-session).
2.  **Abandon**: Terminate the session.

Sources: [src/ouroboros/auto/pipeline.py:75-104](), [src/ouroboros/auto/state.py:145-172](), [src/ouroboros/auto/lateral_routing.py:30-37]()

---

# Page: Human-in-the-Loop (HITL) and Session Resume

# Human-in-the-Loop (HITL) and Session Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rfc/runtime-delegation-contract.md](docs/rfc/runtime-delegation-contract.md)
- [src/ouroboros/auto/execution_acceptance.py](src/ouroboros/auto/execution_acceptance.py)
- [src/ouroboros/core/hitl_contract.py](src/ouroboros/core/hitl_contract.py)
- [src/ouroboros/core/hitl_resume.py](src/ouroboros/core/hitl_resume.py)
- [src/ouroboros/core/hitl_state.py](src/ouroboros/core/hitl_state.py)
- [src/ouroboros/core/runtime_transition.py](src/ouroboros/core/runtime_transition.py)
- [src/ouroboros/events/hitl.py](src/ouroboros/events/hitl.py)
- [src/ouroboros/mcp/tools/job_handlers.py](src/ouroboros/mcp/tools/job_handlers.py)
- [src/ouroboros/persistence/event_store.py](src/ouroboros/persistence/event_store.py)
- [tests/unit/auto/test_adapters_client_gates.py](tests/unit/auto/test_adapters_client_gates.py)
- [tests/unit/auto/test_adapters_ralph_poller.py](tests/unit/auto/test_adapters_ralph_poller.py)
- [tests/unit/auto/test_execution_acceptance.py](tests/unit/auto/test_execution_acceptance.py)
- [tests/unit/core/test_hitl_contract.py](tests/unit/core/test_hitl_contract.py)
- [tests/unit/core/test_hitl_resume.py](tests/unit/core/test_hitl_resume.py)
- [tests/unit/core/test_hitl_state.py](tests/unit/core/test_hitl_state.py)
- [tests/unit/core/test_runtime_transition.py](tests/unit/core/test_runtime_transition.py)
- [tests/unit/events/test_hitl_events.py](tests/unit/events/test_hitl_events.py)
- [tests/unit/mcp/test_job_manager.py](tests/unit/mcp/test_job_manager.py)
- [tests/unit/mcp/tools/test_auto_interview_construction.py](tests/unit/mcp/tools/test_auto_interview_construction.py)
- [tests/unit/mcp/tools/test_start_auto.py](tests/unit/mcp/tools/test_start_auto.py)
- [tests/unit/persistence/test_event_store.py](tests/unit/persistence/test_event_store.py)

</details>



This page documents the technical implementation of the Human-in-the-Loop (HITL) system and the mechanisms that allow Ouroboros sessions to pause for human intervention and resume across process restarts.

## Overview

Ouroboros implements a durable HITL contract that allows long-running autonomous workflows to request human intervention (approvals, text input, or decision-making) without losing execution state [src/ouroboros/core/hitl_contract.py:1-20](). This is achieved through an event-sourced architecture where HITL requests and answers are persisted as first-class events in the `EventStore` [src/ouroboros/persistence/event_store.py:1-10]().

### Key Objectives
*   **Durability**: Sessions can be interrupted by process restarts or network loss and resumed exactly where they left off [src/ouroboros/core/hitl_resume.py:1-7]().
*   **Contract Safety**: HITL responses are validated against the original request schema to prevent stale or malformed input from corrupting execution [src/ouroboros/core/hitl_resume.py:32-47]().
*   **Asynchronous Execution**: Background jobs (e.g., `ooo run` or `ooo evolve`) can pause and wait for user input via the MCP server or TUI [src/ouroboros/mcp/job_manager.py:152-163]().

---

## HITL State and Lifecycle

The HITL lifecycle is managed by projecting the `hitl.*` event stream into a `HumanInputState` [src/ouroboros/core/hitl_state.py:23-27]().

### HITL Event Flow

| Event Type | Purpose | Source |
| :--- | :--- | :--- |
| `hitl.requested` | Signals that a workflow is blocked waiting for human input. | Orchestrator / Plugin Firewall |
| `hitl.answered` | Captures the user's response (approval, text, choice). | MCP Client / CLI / TUI |
| `hitl.timed_out` | Signals that a request expired without a response. | Watchdog / Job Manager |

### State Projection
The `project_human_input_state` function processes events to determine the current status of any request [src/ouroboros/core/hitl_state.py:23-27]().

1.  **PENDING**: A `hitl.requested` event has been seen without a corresponding terminal event [src/ouroboros/core/hitl_resume.py:93-96]().
2.  **ANSWERED**: A valid `hitl.answered` event matches the request ID [src/ouroboros/core/hitl_resume.py:45-47]().
3.  **TIMED_OUT**: The request reached its `timeout_seconds` and the `timeout_action` was triggered [src/ouroboros/core/hitl_resume.py:50-56]().

**Sources**: [src/ouroboros/core/hitl_state.py](), [src/ouroboros/core/hitl_resume.py](), [src/ouroboros/events/hitl.py]()

---

## The HITL Contract

The system uses a formal contract defined in `HumanInputRequest` and `HumanInputResponse` to ensure type safety across the IPC boundary.

### HumanInputRequest Schema
Defined in `[src/ouroboros/core/hitl_contract.py:32-51]()`, this class encapsulates:
*   **Context**: `session_id`, `run_id`, and `invocation_id`.
*   **Kind**: `HumanInputKind` (e.g., `APPROVAL`, `TEXT`, `CHOICE`, `DESTRUCTIVE_CONFIRMATION`) [src/ouroboros/core/hitl_contract.py:42]().
*   **Risk**: `HumanInputRiskClass` (e.g., `MATERIAL_BRANCH`, `DESTRUCTIVE`) [src/ouroboros/core/hitl_contract.py:44]().
*   **Constraints**: `options` for choices and `timeout_seconds` for expiration [src/ouroboros/core/hitl_contract.py:148-150]().

### Code Entity Space: HITL Contract Mapping

The following diagram maps the Natural Language concepts of "Asking a Question" to the internal Code Entities.

Title: HITL Contract Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Approve this plan?'"]
        B["'Yes / No'"]
    end

    subgraph "Code Entity Space (src/ouroboros/core/hitl_contract.py)"
        C["HumanInputRequest"]
        D["HumanInputResponse"]
        E["HumanInputKind.APPROVAL"]
        F["HumanInputResponseKind.APPROVAL"]
    end

    A -->|reconstructed by| C
    B -->|encapsulated in| D
    C -->|specifies| E
    D -->|provides| F
    C -.->|persisted as| G["hitl.requested (Event)"]
    D -.->|persisted as| H["hitl.answered (Event)"]
```
**Sources**: [src/ouroboros/core/hitl_contract.py](), [src/ouroboros/core/hitl_resume.py:130-163](), [src/ouroboros/events/hitl.py]()

---

## Session Resume Mechanics

Ouroboros supports resuming sessions across process restarts by replaying events from the `EventStore` [src/ouroboros/persistence/event_store.py:112-114]().

### Resume Validation
When a user provides a response, the `create_validated_hitl_resume_event` function performs several safety checks:
1.  **Existence**: Replays history to ensure the `request_id` exists [src/ouroboros/core/hitl_resume.py:86-91]().
2.  **Status**: Verifies the request is still in `PENDING` state [src/ouroboros/core/hitl_resume.py:93-96]().
3.  **Context**: Validates that the `session_id` in the response matches the request [src/ouroboros/core/hitl_resume.py:126-127]().
4.  **Shape**: Ensures the response kind matches the requested kind (e.g., cannot provide text for an approval request) [src/ouroboros/core/hitl_resume.py:101-112]().

### Job Resumption in MCP
The `JobManager` monitors the `EventStore` for terminal events. If a job is interrupted, the `JobManager` can reconstruct the `JobSnapshot` from the event log [src/ouroboros/mcp/job_manager.py:61-68]().

Title: Cross-Process Session Resume Data Flow
```mermaid
sequenceDiagram
    participant P1 as Process A (Orchestrator)
    participant DB as EventStore (SQLite)
    participant P2 as Process B (Resume Handler)

    P1->>DB: append(hitl.requested)
    Note over P1: Process A Exits
    
    P2->>DB: replay(session_id)
    DB-->>P2: [hitl.requested]
    P2->>P2: project_human_input_state()
    Note right of P2: State = PENDING
    
    P2->>DB: append(hitl.answered)
    Note over P2: Session Resumes
```
**Sources**: [src/ouroboros/core/hitl_resume.py](), [src/ouroboros/persistence/event_store.py](), [src/ouroboros/mcp/job_manager.py]()

---

## Runtime Transitions

For long-running flows, Ouroboros uses a `RuntimeTransition` boundary to validate state changes [src/ouroboros/core/runtime_transition.py:1-8]().

### Transition Validation
The `evaluate_runtime_transition` function checks:
*   **Revisions**: Ensures the `expected_revision` matches the `current_revision` in the database to prevent race conditions [src/ouroboros/core/runtime_transition.py:77-89]().
*   **State Legality**: Validates that the transition from `from_state` to `to_state` is allowed by the state machine [src/ouroboros/core/runtime_transition.py:21-26]().
*   **Evidence**: Requires `evidence_refs` (event IDs) to justify the transition [src/ouroboros/core/runtime_transition.py:62-70]().

### Failure Classification
Rejected transitions are classified to guide the UI:
*   **RETRYABLE**: Stale revision or temporary drift [src/ouroboros/core/runtime_transition.py:90-91]().
*   **BLOCKING**: Missing permissions or manual intervention required [src/ouroboros/core/runtime_transition.py:91]().
*   **TERMINAL**: The session has already reached a final state (Completed/Failed) [src/ouroboros/core/runtime_transition.py:92]().

**Sources**: [src/ouroboros/core/runtime_transition.py](), [tests/unit/core/test_runtime_transition.py]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing/findings-registry.md](docs/contributing/findings-registry.md)
- [docs/contributing/issue-quality-policy.md](docs/contributing/issue-quality-policy.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/guides/windows-wsl-troubleshooting.md](docs/guides/windows-wsl-troubleshooting.md)
- [docs/platform-support.md](docs/platform-support.md)
- [docs/runtime-capability-matrix.md](docs/runtime-capability-matrix.md)
- [docs/runtime-guides/claude-code.md](docs/runtime-guides/claude-code.md)
- [src/ouroboros/bigbang/__init__.py](src/ouroboros/bigbang/__init__.py)
- [src/ouroboros/cli/commands/__init__.py](src/ouroboros/cli/commands/__init__.py)
- [src/ouroboros/cli/commands/qa.py](src/ouroboros/cli/commands/qa.py)
- [src/ouroboros/cli/main.py](src/ouroboros/cli/main.py)
- [src/ouroboros/core/ontology_aspect.py](src/ouroboros/core/ontology_aspect.py)
- [tests/e2e/test_cli_commands.py](tests/e2e/test_cli_commands.py)
- [tests/unit/core/test_ontology_aspect.py](tests/unit/core/test_ontology_aspect.py)

</details>



This guide provides technical documentation for developers who want to extend, modify, or contribute to Ouroboros. It covers the development environment setup, codebase organization, and key extension points.

**For end-user documentation**, see [User Guide](#4). **For architectural deep dives**, see [Architecture](#5). This page focuses on practical development workflows and code-level details.

---

## Development Environment Setup

### Prerequisites

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.12+ | Main runtime (3.14+ for source checkouts) |
| uv | Latest | Recommended package manager and virtual environment |
| Git | Any | Version control |
| Rust | Stable | Required for building the `ouroboros-tui` crate |

**Sources:** [CONTRIBUTING.md:44-46](), [docs/platform-support.md:9-10](), [docs/platform-support.md:66-67]()

### Installation for Development

```bash
# Clone repository
git clone https://github.com/Q00/ouroboros
cd ouroboros

# Install with dev dependencies using uv
uv sync --all-extras

# Verify installation
uv run ouroboros --version
```

**Sources:** [CONTRIBUTING.md:37-42](), [docs/getting-started.md:131-139]()

### Running Tests

The project uses `pytest` for unit and integration testing, enforcing the use of the `Result[T, E]` type for expected failures instead of exceptions.

```bash
# Run full unit test suite
uv run pytest tests/unit/ -v

# Run with coverage report
uv run pytest tests/unit/ --cov=src/ouroboros --cov-report=term-missing
```

**Sources:** [CONTRIBUTING.md:78-92](), [tests/e2e/test_cli_commands.py:48-63]()

### Code Quality Tools

The codebase enforces strict linting, formatting, and type checking via `ruff` and `mypy`.

| Tool | Purpose | Command |
|------|---------|---------|
| **ruff** | Linting and formatting | `uv run ruff check src/` |
| **mypy** | Static type checking | `uv run mypy src/ouroboros` |
| **auto-boundary** | Domain keyword enforcement | `python3 scripts/check-auto-boundary.py` |

**Sources:** [CONTRIBUTING.md:98-112]()

---

## Codebase Organization

### Package Structure

The following diagram maps module paths to their responsibilities, illustrating the flow from the CLI/MCP entry points down to the persistence and provider layers.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["cli/commands/<br/>Typer commands<br/>auto.py, run.py"]
        MCP_Server["mcp/server.py<br/>MCPServerAdapter<br/>Tool exposure"]
    end

    subgraph "Core Engine"
        Auto["auto/<br/>AutoPipelineState<br/>Workflow orchestration"]
        Orchestrator["orchestrator/<br/>OrchestratorRunner<br/>AC decomposition"]
        BigBang["bigbang/<br/>InterviewEngine<br/>Socratic logic"]
    end

    subgraph "Infrastructure"
        Persistence["persistence/<br/>EventStore<br/>SQLite ledger"]
        Providers["providers/<br/>LLMAdapter<br/>Model abstraction"]
        Evaluation["evaluation/pipeline.py<br/>EvaluationPipeline<br/>3-stage verification"]
    end

    CLI --> Auto
    MCP_Server --> Auto
    Auto --> Orchestrator
    Auto --> BigBang
    Orchestrator --> Evaluation
    Orchestrator --> Persistence
    Evaluation --> Providers
    
    style Auto stroke-dasharray: 5 5
    style Persistence stroke-dasharray: 5 5
    style Evaluation stroke-dasharray: 5 5
```

**Sources:** [src/ouroboros/cli/main.py:24-43](), [src/ouroboros/cli/commands/__init__.py:1-12](), [src/ouroboros/bigbang/__init__.py:1-48]()

### Key Modules by Responsibility

| Module Path | Primary Entities | Responsibility |
|-------------|----------------|----------------|
| `src/ouroboros/auto/` | `AutoPipelineState` | Orchestration of the full pipeline including recovery loops |
| `src/ouroboros/bigbang/` | `InterviewEngine`, `SeedGenerator` | Requirement clarification and spec generation |
| `src/ouroboros/orchestrator/` | `OrchestratorRunner` | Execution of Seed specifications and AC tracking |
| `src/ouroboros/evaluation/` | `EvaluationPipeline` | 3-stage verification (Mechanical, Semantic, Consensus) |
| `src/ouroboros/persistence/` | `EventStore` | SQLite-backed event sourcing and auditability |

**Sources:** [src/ouroboros/bigbang/__init__.py:31-48](), [src/ouroboros/cli/main.py:83-110]()

---

## Core Abstractions and Interfaces

This diagram bridges natural language concepts like "The Loop" to specific code entities and interfaces.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Interview["Socratic Interview<br/>Ambiguity <= 0.2"]
        Seed["The Seed<br/>Executable Spec"]
        Evaluation["3-Stage Evaluation<br/>Verification"]
    end
    
    subgraph "Code Entity Space"
        InterviewEngine["bigbang.interview.InterviewEngine<br/>Question generation"]
        SeedGenerator["bigbang.seed_generator.SeedGenerator<br/>YAML generation"]
        QAHandler["cli.commands.qa.QAHandler<br/>Verdict generation"]
        ResultType["core.types.Result<br/>Success/Failure monad"]
    end
    
    Interview -.-> InterviewEngine
    Seed -.-> SeedGenerator
    Evaluation -.-> QAHandler
    
    InterviewEngine --> ResultType
    SeedGenerator --> ResultType
    QAHandler --> ResultType
    
    style InterviewEngine stroke-width:2px
    style SeedGenerator stroke-width:2px
    style QAHandler stroke-width:2px
```

**Sources:** [src/ouroboros/bigbang/__init__.py:7-15](), [src/ouroboros/bigbang/__init__.py:31-48](), [src/ouroboros/cli/commands/qa.py:1-10](), [CONTRIBUTING.md:77-78]()

---

## Extension Points Overview

Ouroboros is designed for extensibility across several dimensions. This page serves as the entry point for these detailed guides:

| Extension Point | Subsection | Purpose | Key File Locations |
|----------------|------------|---------|----------------|
| **Codebase Structure** | [Codebase Structure](#7.1) | Repository and package organization | `src/ouroboros/`, `CONTRIBUTING.md` |
| **MCP Tools** | [Adding New MCP Tools](#7.2) | Add new tool handlers to the server | `src/ouroboros/mcp/tools/` |
| **Skills & Agents** | [Creating Custom Skills and Agents](#7.3) | Define procedural skills and personas | `src/ouroboros/skills/`, `agents/` |
| **Event Store** | [Event Store Extension](#7.4) | Extend persistence and event types | `src/ouroboros/persistence/` |
| **LLM Providers** | [Adding LLM Providers](#7.5) | Add new model backends | `src/ouroboros/providers/` |

**Sources:** [CONTRIBUTING.md:13-25](), [src/ouroboros/cli/main.py:48-70]()

---

## Development Workflows

### Auto Pipeline Boundary Enforcement
A critical constraint for developers is the **product boundary check**. Core auto-pipeline code (`src/ouroboros/auto/`) and the auto CLI command must not contain domain-specific keywords (e.g., `github`, `slack`, `jira`). These belong in UserLevel plugins. This is enforced via `scripts/check-auto-boundary.py`.

**Sources:** [CONTRIBUTING.md:110-134]()

### Result Pattern
Ouroboros uses the `Result[T, E]` type for all operations that can fail expectedly. Developers should avoid throwing exceptions for logic errors and instead return a `Failure` variant to maintain type safety and explicit error handling.

**Sources:** [CONTRIBUTING.md:78-79]()

---

## Next Steps

For detailed guides on extending Ouroboros, see the child pages:

- **Codebase Structure**: See [Codebase Structure](#7.1) for module dependencies and package organization.
- **Adding New MCP Tools**: See [Adding New MCP Tools](#7.2) for implementing `ToolHandler` classes.
- **Creating Custom Skills and Agents**: See [Creating Custom Skills and Agents](#7.3) for agent persona and skill definition.
- **Event Store Extension**: See [Event Store Extension](#7.4) for working with events and persistence.
- **Adding LLM Providers**: See [Adding LLM Providers](#7.5) for implementing new `LLMAdapter` classes.

**Sources:** [CONTRIBUTING.md:5-24](), [src/ouroboros/cli/main.py:11-15]()

---

# Page: Codebase Structure

# Codebase Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/install.sh](scripts/install.sh)
- [src/ouroboros/bigbang/__init__.py](src/ouroboros/bigbang/__init__.py)
- [src/ouroboros/cli/commands/__init__.py](src/ouroboros/cli/commands/__init__.py)
- [src/ouroboros/cli/commands/qa.py](src/ouroboros/cli/commands/qa.py)
- [src/ouroboros/cli/main.py](src/ouroboros/cli/main.py)
- [src/ouroboros/config/__init__.py](src/ouroboros/config/__init__.py)
- [src/ouroboros/config/loader.py](src/ouroboros/config/loader.py)
- [src/ouroboros/config/models.py](src/ouroboros/config/models.py)
- [src/ouroboros/core/ontology_aspect.py](src/ouroboros/core/ontology_aspect.py)
- [src/ouroboros/orchestrator/runtime_factory.py](src/ouroboros/orchestrator/runtime_factory.py)
- [src/ouroboros/orchestrator/runtime_message_projection.py](src/ouroboros/orchestrator/runtime_message_projection.py)
- [src/ouroboros/providers/factory.py](src/ouroboros/providers/factory.py)
- [tests/e2e/test_cli_commands.py](tests/e2e/test_cli_commands.py)
- [tests/unit/config/test_loader.py](tests/unit/config/test_loader.py)
- [tests/unit/config/test_loader_env.py](tests/unit/config/test_loader_env.py)
- [tests/unit/config/test_models.py](tests/unit/config/test_models.py)
- [tests/unit/core/test_ontology_aspect.py](tests/unit/core/test_ontology_aspect.py)
- [tests/unit/orchestrator/test_runtime_factory.py](tests/unit/orchestrator/test_runtime_factory.py)
- [tests/unit/providers/test_factory.py](tests/unit/providers/test_factory.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of the Ouroboros repository organization, including directory layout, module hierarchy, and the command dispatch system. It serves as a map for developers who want to understand where code lives and how the system is organized.

For detailed information about specific subsystems, see:
- System architecture and component interactions: [5.1 System Architecture Overview]()
- Core components and their responsibilities: [5.2 Core Components]()
- Plugin system internals: [5.4 Plugin System]()

---

## Repository Overview

The Ouroboros repository follows a standard Python package structure with additional plugin-specific directories for Claude integration. The project uses `uv` for dependency management and `hatchling` as the build backend [pyproject.toml:37-38]().

**High-Level Repository Structure**

```mermaid
graph TB
    Root["Repository Root"]
    
    Root --> Src["src/ouroboros/<br/>Core Python Package"]
    Root --> Skills["skills/<br/>Skill Definitions (SKILL.md)"]
    Root --> Scripts["scripts/<br/>Installer & Utilities"]
    Root --> Tests["tests/<br/>Unit, Integration, E2E"]
    
    Src --> CLI["cli/<br/>Typer Commands & Dispatch"]
    Src --> Config["config/<br/>Pydantic Models & Loader"]
    Src --> Providers["providers/<br/>LLM Backend Adapters"]
    Src --> Core["core/<br/>Errors & Ontology Primitives"]
    
    Root --> PyProject["pyproject.toml<br/>Build & Dependency Spec"]
```

**Sources:** [pyproject.toml:1-60](), [pyproject.toml:70-82](), [src/ouroboros/cli/main.py:23-43](), [scripts/install.sh:1-12]()

---

## Core Package Structure

The `src/ouroboros/` directory contains the main Python application organized into logical subsystems. Each subdirectory represents a distinct architectural layer or functional area.

**Package Organization Under `src/ouroboros/`**

```mermaid
graph TB
    subgraph "src/ouroboros/"
        MainCLI["cli/main.py<br/>Typer App Entry"]
        ConfigLoader["config/loader.py<br/>YAML/Env Resolution"]
        ProviderFactory["providers/factory.py<br/>Adapter Construction"]
    end
    
    MainCLI --> ConfigLoader
    ProviderFactory --> ConfigLoader
    MainCLI --> ProviderFactory
```

**Sources:** [src/ouroboros/cli/main.py:73-80](), [src/ouroboros/config/loader.py:7-37](), [src/ouroboros/providers/factory.py:111-127]()

### Module Categories

| Directory | Purpose | Key Components |
|-----------|---------|----------------|
| `cli/` | Command-line interface using Typer | `main.py` (app entry), `commands/` submodules [src/ouroboros/cli/main.py:24-43]() |
| `config/` | Configuration and validation | `models.py` (Pydantic), `loader.py` (YAML/Env) [src/ouroboros/config/loader.py:1-37]() |
| `providers/` | LLM runtime adapters | `factory.py`, `claude_code_adapter.py`, `litellm_adapter.py` [src/ouroboros/providers/factory.py:21-27]() |
| `core/` | System-wide primitives | `errors.py`, `ontology_aspect.py` [src/ouroboros/config/loader.py:59]() |
| `profiles/` | YAML-based execution profiles | Bundled in wheel via `force-include` [pyproject.toml:80-82]() |

**Sources:** [src/ouroboros/cli/main.py:24-43](), [src/ouroboros/config/models.py:1-22](), [src/ouroboros/providers/factory.py:1-27]()

---

## Entry Points and Command Routing

Ouroboros features a flexible command routing system that handles first-party CLI commands and dispatches to UserLevel plugins.

**Natural Language to Code Mapping**

```mermaid
graph LR
    subgraph "Natural Language & UI"
        TerminalCLI["Terminal:<br/>'ooo auto'"]
        PluginCmd["Terminal:<br/>'ooo my-plugin cmd'"]
        DirectCLI["Terminal:<br/>'ouroboros run'"]
    end
    
    subgraph "Dispatch Logic"
        TyperApp["ouroboros.cli.main:app<br/>Typer Application"]
        PluginAware["_PluginAwareGroup<br/>Dynamic Dispatcher"]
        Factory["create_llm_adapter<br/>Backend Selector"]
    end
    
    subgraph "Implementation"
        AutoCmd["ouroboros.cli.commands.auto"]
        PluginBridge["cli.commands.plugin_dispatch"]
        ClaudeAdapter["providers.claude_code_adapter"]
    end
    
    TerminalCLI --> TyperApp
    DirectCLI --> TyperApp
    TyperApp --> AutoCmd
    
    PluginCmd --> PluginAware
    PluginAware --> PluginBridge
    
    AutoCmd --> Factory
    Factory --> ClaudeAdapter
```

### Command Dispatch Logic

The system distinguishes between built-in commands and external plugins:

1. **Typer Application**: The main entry point is `ouroboros.cli.main:app`, which registers subcommands like `init`, `run`, and `status` [src/ouroboros/cli/main.py:73-110]().
2. **Plugin Dispatch**: A custom `_PluginAwareGroup` class intercepts unknown commands and attempts to resolve them against installed UserLevel plugins via `build_plugin_dispatch_command` [src/ouroboros/cli/main.py:48-70]().
3. **Shorthand Aliases**: Top-level convenience commands like `monitor` provide quick access to nested functionality (e.g., `ouroboros tui monitor`) [src/ouroboros/cli/main.py:114-125]().

**Sources:** [src/ouroboros/cli/main.py:1-110](), [pyproject.toml:34]()

---

## Setup and Installation Logic

The codebase includes an automated setup process that handles runtime detection and configuration persistence.

**Setup Data Flow**

```mermaid
graph TB
    subgraph "Detection"
        InstallSh["scripts/install.sh<br/>Python & CLI Probing"]
        SetupCmd["cli/commands/setup.py<br/>Runtime Configurator"]
    end
    
    subgraph "Configuration"
        ConfigYaml["~/.ouroboros/config.yaml<br/>OuroborosConfig Model"]
        CredsYaml["~/.ouroboros/credentials.yaml<br/>CredentialsConfig Model"]
    end
    
    subgraph "Validation"
        Pydantic["config/models.py<br/>Schema Enforcement"]
    end
    
    InstallSh --> SetupCmd
    SetupCmd --> ConfigYaml
    SetupCmd --> CredsYaml
    ConfigYaml --> Pydantic
    CredsYaml --> Pydantic
```

### Key Setup Components

- **`scripts/install.sh`**: Auto-detects available runtimes (Claude, Codex, Hermes, etc.) and handles installation via `uv`, `pipx`, or `pip` [scripts/install.sh:2-11](), [scripts/install.sh:146-183]().
- **`config/loader.py`**: Manages the loading of configuration from `~/.ouroboros/`. It enforces a strict trust boundary, denying certain environment variables from untrusted project-local `.env` files [src/ouroboros/config/loader.py:121-140]().
- **`config/models.py`**: Defines the system configuration using Pydantic v2, including settings for economics, clarification (Phase 0), and execution (Phase 2) [src/ouroboros/config/models.py:1-22](), [src/ouroboros/config/models.py:167-182]().

**Sources:** [scripts/install.sh:1-183](), [src/ouroboros/config/loader.py:1-140](), [src/ouroboros/config/models.py:1-182]()

---

## Dependency and Build Configuration

The project uses `pyproject.toml` to manage a modular dependency tree.

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| `claude` | Anthropic/Claude integration | `claude-agent-sdk`, `anthropic` [pyproject.toml:25]() |
| `mcp` | Model Context Protocol | `mcp` [pyproject.toml:29]() |
| `tui` | Terminal User Interface | `textual` [pyproject.toml:30]() |
| `litellm` | Multi-provider LLM support | `litellm` [pyproject.toml:27]() |
| `all` | Full feature set | Aggregates all optional groups [pyproject.toml:31]() |

**Build Hooks**: The version is dynamically managed via `hatch-vcs` [pyproject.toml:40-41](). Assets like `skills` and `profiles` are explicitly included in the wheel via `force-include` to ensure they are available at runtime [pyproject.toml:69-82]().

**Sources:** [pyproject.toml:1-82](), [uv.lock:1-34]()

---

# Page: Adding New MCP Tools

# Adding New MCP Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/mcp-bridge.md](docs/guides/mcp-bridge.md)
- [src/ouroboros/cli/commands/mcp.py](src/ouroboros/cli/commands/mcp.py)
- [src/ouroboros/mcp/client/adapter.py](src/ouroboros/mcp/client/adapter.py)
- [src/ouroboros/mcp/server/adapter.py](src/ouroboros/mcp/server/adapter.py)
- [src/ouroboros/mcp/tools/__init__.py](src/ouroboros/mcp/tools/__init__.py)
- [src/ouroboros/mcp/tools/authoring_handlers.py](src/ouroboros/mcp/tools/authoring_handlers.py)
- [src/ouroboros/mcp/tools/definitions.py](src/ouroboros/mcp/tools/definitions.py)
- [src/ouroboros/mcp/tools/pm_handler.py](src/ouroboros/mcp/tools/pm_handler.py)
- [src/ouroboros/mcp/types.py](src/ouroboros/mcp/types.py)
- [src/ouroboros/orchestrator/agent_runtime_context.py](src/ouroboros/orchestrator/agent_runtime_context.py)
- [src/ouroboros/orchestrator/control_bus.py](src/ouroboros/orchestrator/control_bus.py)
- [tests/integration/mcp/test_server_adapter.py](tests/integration/mcp/test_server_adapter.py)
- [tests/unit/cli/test_mcp_nested_guard.py](tests/unit/cli/test_mcp_nested_guard.py)
- [tests/unit/mcp/client/test_adapter.py](tests/unit/mcp/client/test_adapter.py)
- [tests/unit/mcp/client/test_adapter_transport_lifecycle.py](tests/unit/mcp/client/test_adapter_transport_lifecycle.py)
- [tests/unit/mcp/server/test_adapter.py](tests/unit/mcp/server/test_adapter.py)
- [tests/unit/mcp/test_types.py](tests/unit/mcp/test_types.py)
- [tests/unit/mcp/tools/test_definitions.py](tests/unit/mcp/tools/test_definitions.py)
- [tests/unit/mcp/tools/test_handler_subagent_wiring.py](tests/unit/mcp/tools/test_handler_subagent_wiring.py)
- [tests/unit/mcp/tools/test_round5_fixes.py](tests/unit/mcp/tools/test_round5_fixes.py)
- [tests/unit/orchestrator/test_agent_runtime_context.py](tests/unit/orchestrator/test_agent_runtime_context.py)
- [tests/unit/orchestrator/test_control_bus.py](tests/unit/orchestrator/test_control_bus.py)

</details>



This guide explains how to extend Ouroboros by creating new MCP tool handlers. It covers the tool handler protocol, parameter definitions, result formatting, registration, and integration with the cooperative `AgentProcess` lifecycle.

---

## Tool Handler Architecture

MCP tools in Ouroboros follow a handler pattern where each tool is implemented as a class implementing the `ToolHandler` protocol. The `MCPServerAdapter` registers these handlers and routes tool calls through a security layer before execution.

### Tool Handler Lifecycle

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["User Intent<br/>(e.g. 'Execute this seed')"]
        Claude["Claude / LLM<br/>(Tool Selection)"]
    end

    subgraph "Code Entity Space"
        Adapter["MCPServerAdapter<br/>[src/ouroboros/mcp/server/adapter.py]"]
        Security["SecurityLayer<br/>[src/ouroboros/mcp/server/security.py]"]
        Handler["ToolHandler.handle()<br/>[src/ouroboros/mcp/server/protocol.py]"]
        Result["MCPToolResult<br/>[src/ouroboros/mcp/types.py]"]
    end
    
    User --> Claude
    Claude -->|"JSON-RPC: call_tool"| Adapter
    Adapter -->|"check_request()"| Security
    Security -->|"execute"| Handler
    Handler -->|"return Result"| Result
    Result -->|"JSON-RPC response"| Claude
```

**Sources:** [src/ouroboros/mcp/server/adapter.py:1-41](), [src/ouroboros/mcp/server/protocol.py:27-42]()

---

## Tool Handler Protocol

A tool handler must implement the `ToolHandler` protocol. This ensures that the `MCPServerAdapter` can inspect the tool's schema and route requests correctly.

| Member | Type | Description |
| :--- | :--- | :--- |
| `definition` | `property -> MCPToolDefinition` | Returns metadata including name, description, and parameters [src/ouroboros/mcp/server/protocol.py:31-33](). |
| `handle()` | `async method` | Logic to execute the tool, returning a `Result[MCPToolResult, MCPServerError]` [src/ouroboros/mcp/server/protocol.py:35-42](). |

### Parameter Schema Mapping

Ouroboros uses the MCP SDK for the underlying server. To ensure correct JSON schema generation, the `MCPServerAdapter` maps `ToolInputType` to Python types for signature inference [src/ouroboros/mcp/server/adapter.py:155-162]().

| ToolInputType | Python Type |
| :--- | :--- |
| `STRING` | `str` |
| `INTEGER` | `int` |
| `NUMBER` | `float` |
| `BOOLEAN` | `bool` |
| `ARRAY` | `list` |
| `OBJECT` | `dict` |

**Sources:** [src/ouroboros/mcp/server/adapter.py:155-162](), [src/ouroboros/mcp/types.py:1-53]()

---

## Implementation Steps

### 1. Define the Handler Class

Create a class in a module within `src/ouroboros/mcp/tools/`. The class must provide a `definition` property and an async `handle` method. 

```python
from typing import Any
from ouroboros.core.types import Result
from ouroboros.mcp.types import (
    MCPToolDefinition, 
    MCPToolParameter, 
    ToolInputType, 
    MCPToolResult, 
    ContentType, 
    MCPContentItem
)
from ouroboros.mcp.errors import MCPServerError, MCPToolError

class MyNewToolHandler:
    @property
    def definition(self) -> MCPToolDefinition:
        return MCPToolDefinition(
            name="ouroboros_my_tool",
            description="Performs a specific action",
            parameters=(
                MCPToolParameter(
                    name="input_val",
                    type=ToolInputType.STRING,
                    description="The input to process",
                    required=True
                ),
            )
        )

    async def handle(self, arguments: dict[str, Any]) -> Result[MCPToolResult, MCPServerError]:
        input_val = arguments.get("input_val")
        if not input_val:
            return Result.err(MCPToolError("input_val is required", tool_name="ouroboros_my_tool"))
            
        return Result.ok(MCPToolResult(content=(
            MCPContentItem(type=ContentType.TEXT, text=f"Processed: {input_val}"),
        )))
```

**Sources:** [src/ouroboros/mcp/server/protocol.py:27-42](), [tests/unit/mcp/server/test_adapter.py:55-82]()

### 2. Integration with Runtime Context

Handlers often require access to the `AgentRuntimeContext` to interact with the orchestrator or manage MCP bridges. Factory functions in `definitions.py` use `_resolve_bridge_fields` to inject bridge settings from the context [src/ouroboros/mcp/tools/definitions.py:68-84]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["Tool Call Request"]
    end

    subgraph "Code Entity Space"
        Context["AgentRuntimeContext<br/>[src/ouroboros/orchestrator/agent_runtime_context.py]"]
        Factory["Factory Function<br/>[src/ouroboros/mcp/tools/definitions.py]"]
        Handler["Handler Instance<br/>(e.g. ExecuteSeedHandler)"]
    end

    Request --> Factory
    Context --> Factory
    Factory --> Handler
```

**Sources:** [src/ouroboros/mcp/tools/definitions.py:68-84](), [src/ouroboros/mcp/tools/definitions.py:92-118]()

---

## Registration and Factory Patterns

Ouroboros uses factory functions in `src/ouroboros/mcp/tools/definitions.py` to instantiate handlers. These factories resolve dependencies like `llm_backend` and `runtime_backend` [src/ouroboros/mcp/tools/definitions.py:192-203]().

### Mapping Definitions to the Server

```mermaid
graph LR
    subgraph "Tool Definition Layer [src/ouroboros/mcp/tools/definitions.py]"
        Factory["Factory Function<br/>(e.g. execute_seed_handler)"]
        HandlerInstance["Handler Instance<br/>(e.g. ExecuteSeedHandler)"]
    end

    subgraph "Server Adapter [src/ouroboros/mcp/server/adapter.py]"
        Reg["register_tool()"]
        Info["self.info.tools: list"]
    end

    Factory --> HandlerInstance
    HandlerInstance --> Reg
    Reg --> Info
```

**Sources:** [src/ouroboros/mcp/tools/definitions.py:92-118](), [src/ouroboros/mcp/server/adapter.py:1-41](), [tests/integration/mcp/test_server_adapter.py:73-88]()

### Adding to the Default Toolset

1.  **Add a factory function** in `src/ouroboros/mcp/tools/definitions.py` (e.g., `execute_seed_handler`) [src/ouroboros/mcp/tools/definitions.py:92-118]().
2.  **Add the handler class** to the imports in `src/ouroboros/mcp/tools/definitions.py` [src/ouroboros/mcp/tools/definitions.py:26-62]().
3.  **Register the tool** in the server's initialization logic using `server.register_tool(handler)` [src/ouroboros/mcp/server/adapter.py:1-41]().

---

## Advanced Features

### Handling Async Background Jobs
If a tool triggers a long-running process, it should return a job ID immediately. Use the `Start` variant pattern (e.g., `StartExecuteSeedHandler`) which wraps the primary handler and manages asynchronous execution via the `job_manager` [src/ouroboros/mcp/tools/definitions.py:121-149](). In plugin mode, these handlers return a `delegated_to_plugin` status and a `None` job ID [tests/unit/mcp/tools/test_round5_fixes.py:79-87]().

### Sanitizing Parameter Names
The `MCPServerAdapter` automatically sanitizes parameter names that are not valid Python identifiers (e.g., `file-path` becomes `file_path`) using `_to_safe_signature_name` [src/ouroboros/mcp/server/adapter.py:179-194]().

### Subagent Dispatch (Plugin Mode)
Many handlers (e.g., `QAHandler`, `GenerateSeedHandler`, `InterviewHandler`) support a "plugin" mode where they return a `_subagent` dispatch payload instead of calling an LLM directly [tests/unit/mcp/tools/test_handler_subagent_wiring.py:41-61](). This is triggered by setting `opencode_mode="plugin"` and allows the client to handle the LLM interaction [tests/unit/mcp/tools/test_handler_subagent_wiring.py:48-49]().

**Sources:** [src/ouroboros/mcp/server/adapter.py:179-194](), [src/ouroboros/mcp/tools/definitions.py:121-149](), [tests/unit/mcp/tools/test_round5_fixes.py:79-87](), [tests/unit/mcp/tools/test_handler_subagent_wiring.py:41-61]()

---

## Summary of Key Files

| File | Role |
| :--- | :--- |
| `src/ouroboros/mcp/server/protocol.py` | Defines `ToolHandler` and `ResourceHandler` protocols [27-42]() |
| `src/ouroboros/mcp/server/adapter.py` | Implements the MCP server adapter, handles registration and tool routing [1-41]() |
| `src/ouroboros/mcp/tools/definitions.py` | Central registry and factory for all tool handlers [1-62]() |
| `src/ouroboros/mcp/types.py` | Defines data models for MCP tools, parameters, and results [1-53]() |
| `src/ouroboros/mcp/tools/subagent.py` | Logic for building subagent dispatch payloads [44-50]() |

**Sources:** [src/ouroboros/mcp/server/protocol.py](), [src/ouroboros/mcp/server/adapter.py](), [src/ouroboros/mcp/tools/definitions.py](), [src/ouroboros/mcp/tools/subagent.py]()

---

# Page: Creating Custom Skills and Agents

# Creating Custom Skills and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/rfc/userlevel-plugins.md](docs/rfc/userlevel-plugins.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/agents/codebase-explorer.md](src/ouroboros/agents/codebase-explorer.md)
- [src/ouroboros/agents/seed-architect.md](src/ouroboros/agents/seed-architect.md)
- [src/ouroboros/agents/socratic-interviewer.md](src/ouroboros/agents/socratic-interviewer.md)
- [src/ouroboros/plugin/hooks.py](src/ouroboros/plugin/hooks.py)
- [src/ouroboros/plugin/manifest.py](src/ouroboros/plugin/manifest.py)
- [src/ouroboros/plugin/schemas/0.3/_source.json](src/ouroboros/plugin/schemas/0.3/_source.json)
- [src/ouroboros/plugin/schemas/0.3/audit-event.schema.json](src/ouroboros/plugin/schemas/0.3/audit-event.schema.json)
- [src/ouroboros/plugin/schemas/0.3/plugin.schema.json](src/ouroboros/plugin/schemas/0.3/plugin.schema.json)
- [src/ouroboros/plugin/schemas/0.4/_source.json](src/ouroboros/plugin/schemas/0.4/_source.json)
- [src/ouroboros/plugin/schemas/0.4/audit-event.schema.json](src/ouroboros/plugin/schemas/0.4/audit-event.schema.json)
- [src/ouroboros/plugin/schemas/0.4/plugin.schema.json](src/ouroboros/plugin/schemas/0.4/plugin.schema.json)
- [tests/unit/bigbang/test_interview_research_prefix.py](tests/unit/bigbang/test_interview_research_prefix.py)
- [tests/unit/plugin/test_hook_permission_scopes.py](tests/unit/plugin/test_hook_permission_scopes.py)
- [tests/unit/plugin/test_hooks_contract.py](tests/unit/plugin/test_hooks_contract.py)
- [tests/unit/plugin/test_manifest_hook_validation.py](tests/unit/plugin/test_manifest_hook_validation.py)
- [tests/unit/plugin/test_manifest_schema_0_3.py](tests/unit/plugin/test_manifest_schema_0_3.py)
- [tests/unit/plugin/test_manifest_schema_0_4.py](tests/unit/plugin/test_manifest_schema_0_4.py)

</details>



This page explains how to extend Ouroboros by creating custom skills and agents for the Claude plugin system and MCP environment. Skills define reusable workflows that can be invoked by commands or natural language, while agents define AI personas with specific expertise used during interviews, execution, and evolution.

---

## Overview

The Ouroboros system uses a modular architecture where high-level intent is defined in **Skills** and specialized behavior is encapsulated in **Agents**.

| Component | Purpose | Location | Format |
|-----------|---------|----------|--------|
| **Skills** | Reusable workflow templates and "runbooks" for the LLM. | `skills/*/SKILL.md` | Markdown with YAML frontmatter |
| **Agents** | AI persona definitions and role-specific instructions. | `src/ouroboros/agents/*.md` | Markdown role descriptions |
| **Plugins** | Sandboxed UserLevel programs that extend the core OS. | `ouroboros.plugin.json` | JSON Manifest (v0.4) |

**Skills** act as the entry point for user interaction, coordinating between the human, the LLM, and the MCP tools. **Agents** are specialized roles that the LLM adopts (e.g., `seed-architect`) when a skill requires specific domain expertise. **Plugins** provide a defense-oriented layer to keep the core OS small while allowing for third-party integrations like GitHub PR ops or Jira sync [docs/rfc/userlevel-plugins.md:63-74]().

Sources: [skills/interview/SKILL.md:1-8](), [src/ouroboros/agents/seed-architect.md:1-5](), [docs/rfc/userlevel-plugins.md:80-115]()

---

## Skill File Structure and Lifecycle

Every skill is defined by a `SKILL.md` file. This file serves as both a configuration file for the system and a set of instructions for the LLM.

### 1. YAML Frontmatter
The frontmatter defines the skill's identity and how it maps to the underlying MCP (Model Context Protocol) tools.
- `name`: The unique identifier (e.g., `interview`).
- `mcp_tool`: The canonical name of the MCP tool to be invoked.
- `mcp_args`: Mapping of skill arguments to MCP parameters (e.g., `cwd: "$CWD"`).

Sources: [skills/interview/SKILL.md:1-8](), [skills/run/SKILL.md:1-8]()

### 2. Deferred Tool Loading
Ouroboros MCP tools are often registered as **deferred tools**. Skills must explicitly instruct the LLM to search for and load these tools before execution.
- **ToolSearch**: Skills use `ToolSearch` or `tool discovery` queries (e.g., `"+ouroboros interview"`) to locate the relevant MCP surface [skills/interview/SKILL.md:89-105](), [skills/run/SKILL.md:34-45]().

### 3. Execution Paths (The Path A/B Pattern)
To ensure resilience, skills implement a dual-path logic:
- **Path A (MCP Mode)**: The preferred path. Uses structured MCP tools (like `ouroboros_interview` or `ouroboros_generate_seed`) for stateful, persistent management [skills/interview/SKILL.md:106-120](), [skills/seed/SKILL.md:48-73]().
- **Path B (Plugin Fallback)**: Used when the MCP server is unavailable. The LLM adopts a specific agent role (e.g., `seed-architect.md`) to simulate the skill's logic using its local context [skills/seed/SKILL.md:75-87]().

**Diagram: Skill Execution and Tool Dispatch**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User: 'ooo interview'"]
        Trigger["Trigger Keywords<br/>'clarify requirements'"]
    end

    subgraph "Code Entity Space: Skill Logic"
        SkillMD["SKILL.md<br/>(e.g. skills/interview/SKILL.md)"]
        ToolDiscovery["ToolSearch Query<br/>+ouroboros interview"]
    end

    subgraph "MCP Entity Space"
        MCPHandler["InterviewHandler<br/>mcp/tools/authoring_handlers.py"]
        MCPTool["ouroboros_interview"]
    end

    UserCmd --> SkillMD
    Trigger --> SkillMD
    SkillMD --> ToolDiscovery
    ToolDiscovery -->|"Load Deferred Tool"| MCPTool
    MCPTool --> MCPHandler
    MCPHandler -->|"Returns Question/Meta"| SkillMD
```

Sources: [skills/interview/SKILL.md:36-45](), [skills/interview/SKILL.md:89-105](), [skills/run/SKILL.md:34-45]()

---

## Defining Agent Personas

Agents are the "actors" in the Ouroboros ecosystem. They are defined by markdown files that set the boundaries, tone, and specific tasks for the LLM.

### Core Agents and Responsibilities

| Agent Persona | Role Description | Key File |
|---------------|------------------|----------|
| `socratic-interviewer` | Asks probing questions to find hidden assumptions. | [src/ouroboros/agents/socratic-interviewer.md:1-5]() |
| `seed-architect` | Transforms interview transcripts into valid YAML Seed specs. | [src/ouroboros/agents/seed-architect.md:1-5]() |
| `codebase-explorer` | Explores tech stacks and local context for brownfield projects. | [src/ouroboros/agents/codebase-explorer.md:1-5]() |

### The Lateral Thinking Pool
The `unstuck` skill utilizes a specific pool of **stateless mindset personas** designed to break stagnation:
- **Hacker**: Focuses on "make it work first."
- **Researcher**: Identifies missing information.
- **Simplifier**: Aggressively cuts scope to MVP.
- **Architect**: Proposes fundamental restructuring.
- **Contrarian**: Challenges the underlying problem definition.

Sources: [skills/unstuck/SKILL.md:23-34](), [docs/runtime-guides/opencode.md:118-127]()

---

## Plugin Manifest and Lifecycle Hooks

For advanced extensions, Ouroboros supports a UserLevel plugin layer defined by `ouroboros.plugin.json`.

### Manifest v0.4 Contract
The v0.4 manifest schema includes support for tool-call interception and complete hook lifecycle vocabulary [src/ouroboros/plugin/manifest.py:71-77]().
- **Required Fields**: `schema_version`, `name`, `version`, `source`, `commands`, `capabilities`, `permissions`, `entrypoint` [src/ouroboros/plugin/schemas/0.3/plugin.schema.json:6-15]().
- **Source Types**: Supports `local_path`, `plugin_home`, and `first_party` [src/ouroboros/plugin/schemas/0.3/plugin.schema.json:45-48]().

### Lifecycle Hooks
Plugins can hook into the core OS lifecycle using specific `HookKind` values [src/ouroboros/plugin/hooks.py:36-45]():
1. `before_invocation`: Runs before the command entrypoint [src/ouroboros/plugin/hooks.py:51]().
2. `after_invocation`: Runs after completion (fail-open only) [src/ouroboros/plugin/hooks.py:57]().
3. `on_error`: Observability hook for failures [src/ouroboros/plugin/hooks.py:59]().
4. `on_cancel`: Observability hook for cancellations [src/ouroboros/plugin/hooks.py:68]().
5. `before_tool_call`: Tool-call observation / intercept [src/ouroboros/plugin/hooks.py:76]().
6. `after_tool_call`: Tool-call after-call observation [src/ouroboros/plugin/hooks.py:86]().

**Diagram: Plugin Firewall and Hook Dispatch**

```mermaid
graph TD
    subgraph "Natural Language Space"
        PluginCmd["User: 'ooo github-pr-ops'"]
    end

    subgraph "Code Entity Space: Plugin Layer"
        Manifest["PluginManifest<br/>ouroboros.plugin.json"]
        Firewall["firewall.py:invoke_plugin"]
        HookRegistry["HookKind Enum<br/>src/ouroboros/plugin/hooks.py"]
    end

    subgraph "Audit and Safety"
        Audit["AuditSpec<br/>plugin.hook.invoked"]
        TrustGate["Permission Check<br/>plugin:lifecycle:read"]
    end

    PluginCmd --> Firewall
    Firewall --> Manifest
    Firewall --> TrustGate
    TrustGate -->|"If Authorized"| HookRegistry
    HookRegistry -->|"Dispatch"| Audit
```

Sources: [src/ouroboros/plugin/manifest.py:118-184](), [src/ouroboros/plugin/hooks.py:36-94](), [src/ouroboros/plugin/schemas/0.3/plugin.schema.json:189-219]()

---

## Advanced Skill Patterns

### 1. Non-Skippable Gates
Skills like `interview` implement "Gates" to ensure quality. For example, the `interview` skill requires a **Restate gate** (re-stating the goal for user approval) and an **Ambiguity Gate** (scoring < 0.2) before allowing seed generation [skills/interview/SKILL.md:27-35]().

### 2. The Ralph Loop ("The Boulder Never Stops")
The `ralph` skill manages a persistent loop that runs background `evolve_step` jobs. It handles long-polling via `ouroboros_job_wait` and manages the transition between execution and evaluation until convergence is reached [skills/ralph/SKILL.md:11-35](), [skills/ralph/SKILL.md:114-119]().

### 3. QA Refinement Loop
The `seed` skill implements a required QA loop after generation. It targets a `pass_threshold: 0.90` and allows up to 5 iterations of direct YAML edits to refine the specification [skills/seed/SKILL.md:89-98]().

Sources: [skills/seed/SKILL.md:89-98](), [skills/ralph/SKILL.md:11-35](), [skills/interview/SKILL.md:27-35]()

---

## Implementation Checklist for New Skills

When creating a new skill (e.g., `skills/my-skill/SKILL.md`):

1.  **Define Metadata**: Set `name`, `description`, and map any `mcp_tool` arguments [skills/interview/SKILL.md:1-8]().
2.  **Add Keywords**: List trigger phrases for the keyword detector (e.g., "crystallize", "generate seed") [skills/seed/SKILL.md:29-30]().
3.  **Implement Version Check**: Use the standard Step 0 pattern to check for Ouroboros updates [skills/interview/SKILL.md:49-56]().
4.  **Enforce Tool Discovery**: Ensure the LLM calls `ToolSearch` or `tool discovery` before attempting to use MCP tools [skills/run/SKILL.md:34-45](), [skills/seed/SKILL.md:35-46]().
5.  **Provide Relay Loop**: For background jobs, implement the low-token relay loop with `ouroboros_job_wait` to keep the user informed [skills/run/SKILL.md:98-162]().

Sources: [skills/interview/SKILL.md:49-56](), [skills/seed/SKILL.md:35-46](), [skills/run/SKILL.md:98-162]()

---

# Page: Event Store Extension

# Event Store Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [docs/contributing/agent-os-kernel-terminology.md](docs/contributing/agent-os-kernel-terminology.md)
- [docs/contributing/control-contract.md](docs/contributing/control-contract.md)
- [docs/events.md](docs/events.md)
- [src/ouroboros/auto/execution_acceptance.py](src/ouroboros/auto/execution_acceptance.py)
- [src/ouroboros/core/control_contract.py](src/ouroboros/core/control_contract.py)
- [src/ouroboros/events/base.py](src/ouroboros/events/base.py)
- [src/ouroboros/events/control.py](src/ouroboros/events/control.py)
- [src/ouroboros/mcp/tools/job_handlers.py](src/ouroboros/mcp/tools/job_handlers.py)
- [src/ouroboros/orchestrator/workflow_lifecycle.py](src/ouroboros/orchestrator/workflow_lifecycle.py)
- [src/ouroboros/persistence/event_store.py](src/ouroboros/persistence/event_store.py)
- [tests/unit/auto/test_adapters_client_gates.py](tests/unit/auto/test_adapters_client_gates.py)
- [tests/unit/auto/test_adapters_ralph_poller.py](tests/unit/auto/test_adapters_ralph_poller.py)
- [tests/unit/auto/test_execution_acceptance.py](tests/unit/auto/test_execution_acceptance.py)
- [tests/unit/core/test_control_contract.py](tests/unit/core/test_control_contract.py)
- [tests/unit/events/test_base.py](tests/unit/events/test_base.py)
- [tests/unit/events/test_control_events.py](tests/unit/events/test_control_events.py)
- [tests/unit/mcp/test_job_manager.py](tests/unit/mcp/test_job_manager.py)
- [tests/unit/mcp/tools/test_auto_interview_construction.py](tests/unit/mcp/tools/test_auto_interview_construction.py)
- [tests/unit/mcp/tools/test_start_auto.py](tests/unit/mcp/tools/test_start_auto.py)
- [tests/unit/orchestrator/test_workflow_lifecycle.py](tests/unit/orchestrator/test_workflow_lifecycle.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_conformance.py](tests/unit/orchestrator/test_workflow_lifecycle_conformance.py)
- [tests/unit/orchestrator/test_workflow_lifecycle_events.py](tests/unit/orchestrator/test_workflow_lifecycle_events.py)
- [tests/unit/orchestrator/workflow_ir_conformance_fixtures.py](tests/unit/orchestrator/workflow_ir_conformance_fixtures.py)
- [tests/unit/persistence/test_event_store.py](tests/unit/persistence/test_event_store.py)
- [tests/unit/persistence/test_schema.py](tests/unit/persistence/test_schema.py)

</details>



This guide explains how to extend and work with the EventStore system in Ouroboros. It covers creating custom projectors, adding new event types, querying patterns, and integration strategies for building event-driven features.

For general event store architecture, see [Architecture - Event Store and Persistence](5.2.2.4). For information about specific event types emitted by core components, see [Data Flow and State Management](5.3).

---

## EventStore API Overview

The `EventStore` class provides the core persistence layer for event sourcing. All state changes in Ouroboros are recorded as immutable events in a SQLite database using SQLAlchemy Core with an `aiosqlite` backend [src/ouroboros/persistence/event_store.py:1-5]().

### Core Methods

The EventStore API is organized around primary operations for appending and replaying events:

| Method | Purpose | Return Type | Transaction |
|--------|---------|-------------|-------------|
| `append(event)` | Write single `BaseEvent` | `None` | Atomic (with retries on lock) [src/ouroboros/persistence/event_store.py:188-203]() |
| `append_batch(events)` | Write multiple events | `None` | Atomic (all-or-nothing) [src/ouroboros/persistence/event_store.py:206-245]() |
| `replay(agg_type, agg_id)` | Fetch all events for aggregate | `list[BaseEvent]` | Ordered by timestamp [src/ouroboros/persistence/event_store.py:274-310]() |
| `get_events_after(...)` | Incremental fetch since `rowid` | `tuple[list[BaseEvent], int]` | Cursor-based pagination [src/ouroboros/persistence/event_store.py:322-371]() |

### Initialization Pattern

The store defaults to `~/.ouroboros/ouroboros.db` if no URL is provided [src/ouroboros/persistence/event_store.py:142-146](). It supports a `read_only` mode which rewrites the URL to use SQLite URI parameters (`mode=ro`) to enforce safety at the connection layer [src/ouroboros/persistence/event_store.py:123-137]().

```python
from ouroboros.persistence.event_store import EventStore

store = EventStore()
# Initialize connection and create tables if create_schema=True (default)
await store.initialize() 

# Append an event
await store.append(event)

# Close when done
await store.close()
```

**Sources:** [src/ouroboros/persistence/event_store.py:99-175](), [src/ouroboros/persistence/event_store.py:206-210]()

---

## Event Schema and Structure

### Database Entity Mapping

The following diagram bridges the natural language concepts of "Events" to the specific code entities used in the persistence layer.

**Event Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        BE["BaseEvent Class"]
        ED["to_db_dict()"]
        ET["events_table (SQLAlchemy)"]
        PV["event_version (int)"]
        SE["sanitize_event_data_for_persistence()"]
    end

    subgraph "Natural Language Space"
        EV["Event Record"]
        PL["Payload"]
        TS["Timestamp"]
        ID["Aggregate ID"]
    end

    EV --- BE
    PL --- PV
    TS --- BE
    ID --- BE
    BE --> SE
    SE --> ED
    ED --> ET
```
**Sources:** [src/ouroboros/events/base.py:62-118](), [src/ouroboros/persistence/schema.py:25-25]()

### Data Normalization and Safety

The `EventStore` enforces strict normalization. It rejects raw subscribed event stream payloads from runtimes to prevent database bloat and schema leakage [src/ouroboros/persistence/event_store.py:191-197](). The `sanitize_event_data_for_persistence` function recursively strips keys like `raw_event` or `subscribed_payload` and keys starting with `raw_` [src/ouroboros/events/base.py:15-59]().

**Sources:** [src/ouroboros/persistence/event_store.py:29-75](), [src/ouroboros/events/base.py:15-45]()

---

## Workflow Lifecycle Events (#956)

A specialized event family, `workflow_ir`, is used to track the durable lifecycle of Workflow IR runs [src/ouroboros/orchestrator/workflow_lifecycle.py:39-47](). These events are replay-safe and redact large or sensitive data like `stdout`, `stderr`, or `api_key` [src/ouroboros/orchestrator/workflow_lifecycle.py:49-82]().

### Lifecycle Event Types
The `WorkflowLifecycleEventType` enum defines the vocabulary for these events [src/ouroboros/orchestrator/workflow_lifecycle.py:89-102]():
- `RUN_CREATED`, `RUN_COMPLETED`, `RUN_FAILED`, `RUN_CANCELLED`
- `NODE_SCHEDULED`, `NODE_STARTED`, `NODE_COMPLETED`, `NODE_FAILED`, `NODE_RETRIED`
- `EDGE_TRAVERSED`
- `CHECKPOINT_SAVED`

### Validation and Conformance
Lifecycle events are subject to strict validation rules. For example, `NODE_FAILED` requires a `reason_code` [src/ouroboros/orchestrator/workflow_lifecycle.py:341-347](), and `EDGE_TRAVERSED` requires an `edge_id` but must not contain a `node_id` [src/ouroboros/orchestrator/workflow_lifecycle.py:349-358](). Conformance is verified using `validate_workflow_lifecycle_conformance` [src/ouroboros/orchestrator/workflow_lifecycle.py:319-323]().

**Sources:** [src/ouroboros/orchestrator/workflow_lifecycle.py:1-150](), [src/ouroboros/orchestrator/workflow_lifecycle.py:319-370]()

---

## Adding New Event Types

### 1. Define the Factory Function
New event types should be defined as factory functions in `src/ouroboros/events/`. They must use the `dot.notation.past_tense` naming convention [src/ouroboros/events/base.py:1-5]().

```python
def create_sample_event(agg_id: str, data: dict) -> BaseEvent:
    return BaseEvent(
        type="sample.entity.updated",
        aggregate_type="sample",
        aggregate_id=agg_id,
        data=data,
    )
```
**Sources:** [src/ouroboros/events/base.py:62-88]()

### 2. Versioning
All events include an `event_version` (defaulting to `1`) inside the JSON payload [src/ouroboros/events/base.py:97-109](). This allows consumers to handle schema changes without database migrations [docs/events.md:8-23]().

---

## Creating Custom Projectors

Projectors are functions or classes that reconstruct state from an ordered event stream.

### The Projection Flow
```mermaid
sequenceDiagram
    participant S as EventStore
    participant P as ProjectorLogic
    participant ST as StateObject

    S->>P: replay(agg_type, agg_id)
    Note over P: Loop through events
    P->>P: handle "orchestrator.session.started"
    create entity ST
    P->>ST: Initialize(execution_id, timestamp)
    P->>P: handle "orchestrator.session.completed"
    P->>ST: set status = "completed"
    P-->>S: Return reconstructed State
```
**Sources:** [tests/unit/tui/test_session_selector_replay.py:43-85](), [src/ouroboros/events/base.py:120-149]()

### Target-Oriented Aggregation
Control events (directives) use **target-oriented aggregation**. Instead of a generic `control` bucket, `control.directive.emitted` events are aggregated by the object the decision is *about* (e.g., `target_type="lineage"`). This allows projectors filtering by a specific aggregate to naturally see interleaved directives [src/ouroboros/events/control.py:10-20](), [src/ouroboros/events/control.py:60-83]().

**Sources:** [src/ouroboros/events/control.py:1-49]()

---

## Workflow State Projection

The `project_workflow_lifecycle` function reconstructs the state of a workflow run from its event stream [src/ouroboros/orchestrator/workflow_lifecycle.py:530-555]().

**Workflow State Mapping**
```mermaid
graph LR
    subgraph "Event Store (Durable)"
        E1["NODE_STARTED"]
        E2["NODE_COMPLETED"]
        E3["EDGE_TRAVERSED"]
    end

    subgraph "Projector (Logic)"
        PJ["project_workflow_lifecycle()"]
        ENS["effective_node_states()"]
    end

    subgraph "In-Memory Projection"
        WPS["WorkflowLifecycleProjection"]
        NPS["node_states: dict"]
        RPS["run_state: StrEnum"]
    end

    E1 & E2 & E3 --> PJ
    PJ --> ENS
    ENS --> NPS
    PJ --> RPS
    NPS & RPS --> WPS
```
**Sources:** [src/ouroboros/orchestrator/workflow_lifecycle.py:530-580](), [src/ouroboros/orchestrator/workflow_lifecycle.py:440-475]()

### Reconstructing Session Status
The `SessionSelectorScreen` demonstrates replaying lifecycle events to determine the final display status [tests/unit/tui/test_session_selector_replay.py:43-85]().

| Event Type | State Transition |
|------------|------------------|
| `orchestrator.session.started` | status = "started" [tests/unit/tui/test_session_selector_replay.py:68-68]() |
| `orchestrator.session.completed` | status = "completed" [tests/unit/tui/test_session_selector_replay.py:75-76]() |
| `orchestrator.session.failed` | status = "failed" [tests/unit/tui/test_session_selector_replay.py:77-78]() |
| `orchestrator.session.cancelled` | status = "cancelled" [tests/unit/tui/test_session_selector_replay.py:79-80]() |

---

## Summary of Best Practices

1. **Immutability**: Inherit from `BaseEvent` which uses `frozen=True` (Pydantic) to ensure events are immutable records [src/ouroboros/events/base.py:62-66]().
2. **Correlation**: When emitting control directives, include optional correlation fields like `session_id`, `execution_id`, and `lineage_id` to assist projection filtering [src/ouroboros/events/control.py:33-37](), [src/ouroboros/events/control.py:99-110]().
3. **Atomic Batches**: Use `append_batch` when multiple events represent a single logical transaction [src/ouroboros/persistence/event_store.py:206-215]().
4. **Sanitization**: Large runtime payloads are stripped automatically using `sanitize_event_data_for_persistence` before persistence [src/ouroboros/events/base.py:47-59]().
5. **Replay Safety**: For workflow events, ensure no secrets or raw outputs are included in the `data` payload to maintain a clean audit log [src/ouroboros/orchestrator/workflow_lifecycle.py:49-82]().

**Sources:** [src/ouroboros/persistence/event_store.py:99-435](), [src/ouroboros/events/base.py:1-150](), [src/ouroboros/orchestrator/workflow_lifecycle.py:1-150]()

---

# Page: Adding LLM Providers

# Adding LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/rfc/interview-hardening.md](docs/rfc/interview-hardening.md)
- [src/ouroboros/config/__init__.py](src/ouroboros/config/__init__.py)
- [src/ouroboros/config/loader.py](src/ouroboros/config/loader.py)
- [src/ouroboros/config/models.py](src/ouroboros/config/models.py)
- [src/ouroboros/core/context.py](src/ouroboros/core/context.py)
- [src/ouroboros/core/errors.py](src/ouroboros/core/errors.py)
- [src/ouroboros/core/types.py](src/ouroboros/core/types.py)
- [src/ouroboros/events/io_recorder.py](src/ouroboros/events/io_recorder.py)
- [src/ouroboros/mcp/errors.py](src/ouroboros/mcp/errors.py)
- [src/ouroboros/orchestrator/runtime_factory.py](src/ouroboros/orchestrator/runtime_factory.py)
- [src/ouroboros/orchestrator/runtime_message_projection.py](src/ouroboros/orchestrator/runtime_message_projection.py)
- [src/ouroboros/persistence/checkpoint.py](src/ouroboros/persistence/checkpoint.py)
- [src/ouroboros/persistence/uow.py](src/ouroboros/persistence/uow.py)
- [src/ouroboros/providers/__init__.py](src/ouroboros/providers/__init__.py)
- [src/ouroboros/providers/anthropic_adapter.py](src/ouroboros/providers/anthropic_adapter.py)
- [src/ouroboros/providers/claude_code_adapter.py](src/ouroboros/providers/claude_code_adapter.py)
- [src/ouroboros/providers/factory.py](src/ouroboros/providers/factory.py)
- [src/ouroboros/providers/litellm_adapter.py](src/ouroboros/providers/litellm_adapter.py)
- [src/ouroboros/secondary/scheduler.py](src/ouroboros/secondary/scheduler.py)
- [src/ouroboros/secondary/todo_registry.py](src/ouroboros/secondary/todo_registry.py)
- [src/ouroboros/tui/widgets/parallel_graph.py](src/ouroboros/tui/widgets/parallel_graph.py)
- [tests/unit/config/test_loader.py](tests/unit/config/test_loader.py)
- [tests/unit/config/test_loader_env.py](tests/unit/config/test_loader_env.py)
- [tests/unit/config/test_models.py](tests/unit/config/test_models.py)
- [tests/unit/core/test_context.py](tests/unit/core/test_context.py)
- [tests/unit/events/test_io_recorder.py](tests/unit/events/test_io_recorder.py)
- [tests/unit/orchestrator/test_runtime_factory.py](tests/unit/orchestrator/test_runtime_factory.py)
- [tests/unit/persistence/test_checkpoint.py](tests/unit/persistence/test_checkpoint.py)
- [tests/unit/providers/test_anthropic_adapter_io_recorder.py](tests/unit/providers/test_anthropic_adapter_io_recorder.py)
- [tests/unit/providers/test_claude_code_adapter.py](tests/unit/providers/test_claude_code_adapter.py)
- [tests/unit/providers/test_factory.py](tests/unit/providers/test_factory.py)
- [tests/unit/providers/test_litellm_adapter.py](tests/unit/providers/test_litellm_adapter.py)
- [tests/unit/providers/test_litellm_adapter_io_recorder.py](tests/unit/providers/test_litellm_adapter_io_recorder.py)
- [tests/unit/test_dependencies_configured.py](tests/unit/test_dependencies_configured.py)
- [tests/unit/test_tooling_configuration.py](tests/unit/test_tooling_configuration.py)

</details>



## Purpose and Scope

This page provides a technical guide for implementing and integrating new LLM (Large Language Model) providers into the Ouroboros ecosystem. Ouroboros uses an adapter pattern to abstract provider-specific SDKs and APIs behind a unified interface, allowing core engines like the `InterviewEngine` and `OrchestratorRunner` to remain model-agnostic.

**Key Files:**
- **Protocol Definition:** `src/ouroboros/providers/base.py`
- **Factory Logic:** [src/ouroboros/providers/factory.py:111-204]()
- **Reference Implementation (SDK):** [src/ouroboros/providers/claude_code_adapter.py:95-473]()
- **Reference Implementation (CLI):** [src/ouroboros/providers/codex_cli_adapter.py:89-408]()
- **LiteLLM Implementation:** [src/ouroboros/providers/litellm_adapter.py:92-145]()

**Sources:** [src/ouroboros/providers/base.py:1-50](), [src/ouroboros/providers/factory.py:1-30]()

---

## Provider Abstraction Architecture

The architecture separates the **Natural Language Space** (agent reasoning and engine logic) from the **Code Entity Space** (adapter implementations and external transport). All providers must implement the `LLMAdapter` protocol.

### Architecture Overview

```mermaid
graph TB
    subgraph "Natural Language Space (Engines)"
        IE["InterviewEngine"]
        WE["WonderEngine"]
        RE["ReflectEngine"]
        OR["OrchestratorRunner"]
    end
    
    subgraph "Code Entity Space (Adapters)"
        LF["factory.py:create_llm_adapter"]
        Base["base.py:LLMAdapter (Protocol)"]
        CCA["claude_code_adapter.py:ClaudeCodeAdapter"]
        CLA["codex_cli_adapter.py:CodexCliLLMAdapter"]
        LLA["litellm_adapter.py:LiteLLMAdapter"]
        GCA["goose_cli_adapter.py:GooseCliLLMAdapter"]
    end
    
    subgraph "External Providers"
        SDK["Claude Agent SDK"]
        CCLI["Codex CLI"]
        LIT["LiteLLM Library"]
        GCLI["Goose CLI"]
    end
    
    IE & WE & RE & OR --> LF
    LF --> Base
    Base -. "implements" .-> CCA & CLA & LLA & GCA
    CCA --> SDK
    CLA --> CCLI
    LLA --> LIT
    GCA --> GCLI
```
**Sources:** [src/ouroboros/providers/factory.py:128-204](), [src/ouroboros/providers/claude_code_adapter.py:95-117](), [src/ouroboros/providers/codex_cli_adapter.py:89-108](), [src/ouroboros/providers/goose_cli_adapter.py:89-100]()

---

## Implementing a New Adapter

To add a provider, implement the `complete` method. This method is responsible for message transformation, executing the request (via SDK or subprocess), and mapping errors.

### 1. Define the Adapter Class
The class should handle configuration parameters such as `cli_path`, `timeout`, and `permission_mode` to maintain compatibility with the factory.

```python
class MyNewProviderAdapter:
    def __init__(self, cli_path: str | Path | None = None, timeout: float | None = None, **kwargs):
        self._cli_path = cli_path
        self._timeout = timeout

    async def complete(
        self, 
        messages: list[Message], 
        config: CompletionConfig
    ) -> Result[CompletionResponse, ProviderError]:
        # Transformation and execution logic
        ...
```
**Sources:** [src/ouroboros/providers/claude_code_adapter.py:119-174](), [src/ouroboros/providers/codex_cli_adapter.py:121-150](), [src/ouroboros/providers/goose_cli_adapter.py:121-149]()

### 2. Message Transformation
Providers have different requirements for system prompts and conversation history. 
- **ClaudeCodeAdapter:** Extracts `SYSTEM` messages and passes them via `ClaudeAgentOptions(system_prompt=...)` to avoid XML leakage in the user prompt [src/ouroboros/providers/claude_code_adapter.py:202-235]().
- **CodexCliLLMAdapter:** Flattens messages into a text block with headers like `## System Instructions` and `User: ...` [src/ouroboros/providers/codex_cli_adapter.py:191-230]().
- **LiteLLMAdapter:** Serializes messages for hashing to support I/O Journaling [src/ouroboros/providers/litellm_adapter.py:44-62]().

```mermaid
graph LR
    subgraph "Ouroboros Entity Space"
        M["list[Message]"]
    end
    subgraph "Adapter Logic"
        T["_build_prompt()"]
        S["System Prompt Extraction"]
    end
    subgraph "External Provider Format"
        P["Provider-Specific Payload"]
        O["Options / Kwargs"]
    end
    M --> T --> P
    M --> S --> O
```
**Sources:** [src/ouroboros/providers/claude_code_adapter.py:532-557](), [src/ouroboros/providers/codex_cli_adapter.py:191-230](), [tests/unit/providers/test_claude_code_adapter.py:77-105]()

### 3. Error Mapping and Retries
Internal exceptions must be mapped to `ProviderError`. 
- **Transient Errors:** Patterns like "rate", "timeout", or "overloaded" should trigger retries [src/ouroboros/providers/claude_code_adapter.py:63-72]().
- **LiteLLM Specifics:** Maps `litellm.RateLimitError` and `litellm.ServiceUnavailableError` to retriable exceptions [src/ouroboros/providers/litellm_adapter.py:35-41]().

**Sources:** [src/ouroboros/providers/claude_code_adapter.py:57-72](), [src/ouroboros/providers/litellm_adapter.py:35-41]()

---

## Integrating with the Factory

The `create_llm_adapter` function in `src/ouroboros/providers/factory.py` acts as the central registry.

1.  **Backend Resolution:** Update `resolve_llm_backend` to map your new provider string to a canonical name [src/ouroboros/providers/factory.py:68-79]().
2.  **Instantiation:** Add a branch in `create_llm_adapter` to instantiate your class with the resolved `permission_mode` and `timeout` [src/ouroboros/providers/factory.py:160-204]().

### Soft Tool Enforcement
If the new provider does not have a native "allow-list" for tools, it must be added to `_BACKENDS_WITH_SOFT_TOOL_ENFORCEMENT`. This tells Ouroboros to inject tool constraints via the prompt rather than a hard CLI flag [src/ouroboros/providers/factory.py:130-148](). Examples include `GeminiCLIAdapter` and `OpenCodeLLMAdapter` [src/ouroboros/providers/factory.py:44-58]().

**Sources:** [src/ouroboros/providers/factory.py:65-66](), [src/ouroboros/providers/factory.py:130-148]()

---

## Data Flow: Completion Request

This sequence shows how a request flows from an engine through the adapter to an external CLI (like Codex).

```mermaid
sequenceDiagram
    participant Engine as InterviewEngine
    participant Factory as factory.py:create_llm_adapter
    participant Adapter as codex_cli_adapter.py:CodexCliLLMAdapter
    participant CLI as Codex CLI (Subprocess)
    
    Engine->>Factory: create_llm_adapter(backend="codex")
    Factory-->>Engine: return CodexCliLLMAdapter
    Engine->>Adapter: complete(messages, config)
    Adapter->>Adapter: _build_prompt(messages)
    Adapter->>Adapter: _build_permission_args()
    Adapter->>CLI: spawn [codex, exec, --json, --prompt-file]
    CLI-->>Adapter: JSONL Stream (thinking, tool, assistant)
    Adapter->>Adapter: collect_stream_lines()
    Adapter-->>Engine: Result.ok(CompletionResponse)
```
**Sources:** [src/ouroboros/providers/codex_cli_adapter.py:232-330](), [src/ouroboros/providers/factory.py:175-185]()

---

## Specialized Features

### I/O Recording
Adapters can optionally integrate with `IOJournalRecorder` to log every LLM request and response to the `EventStore`. Currently, `LiteLLMAdapter` supports this via explicit wiring [src/ouroboros/providers/factory.py:154-159](). It populates `LLMCallRecord` from the parsed response to keep the journal aligned with adapter-visible truncation [src/ouroboros/providers/litellm_adapter.py:65-76]().

### Recursion Guard
When using `ClaudeCodeAdapter` for interviews within an MCP tool, `strict_mcp_config=True` must be passed to prevent the spawned `claude` process from recursively booting the Ouroboros MCP server [src/ouroboros/providers/claude_code_adapter.py:176-193](), [src/ouroboros/providers/factory.py:160-174]().

### Path Resolution and Security
Adapters must resolve CLI paths through the configuration subsystem, which enforces an `_UNTRUSTED_ENV_DENYLIST` to prevent malicious repositories from overriding executable paths or permission modes via local `.env` files [src/ouroboros/config/loader.py:140-155]().

**Sources:** [src/ouroboros/config/loader.py:140-155](), [src/ouroboros/providers/claude_code_adapter.py:176-193](), [src/ouroboros/providers/litellm_adapter.py:65-76]()

---

## Testing Requirements

New adapters must include unit tests covering:
1.  **Prompt Construction:** Ensure roles (System, User, Assistant) are mapped correctly [tests/unit/providers/test_claude_code_adapter.py:28-72]().
2.  **System Prompt Extraction:** Verify that system messages are extracted and passed as separate options when supported by the SDK [tests/unit/providers/test_claude_code_adapter.py:73-105]().
3.  **Error Mapping:** Mock provider failures and verify they return `ProviderError` [tests/unit/providers/test_claude_code_adapter.py:182-210]().
4.  **Factory Integration:** Verify `create_llm_adapter` returns the expected instance and correctly resolves aliases like "claude" to "claude_code" [tests/unit/providers/test_factory.py:32-35](), [tests/unit/providers/test_factory.py:79-86]().
5.  **I/O Recorder Wiring:** For adapters supporting it, verify the `IOJournalRecorder` is correctly forwarded [tests/unit/providers/test_factory.py:143-154]().

**Sources:** [tests/unit/providers/test_claude_code_adapter.py:1-150](), [tests/unit/providers/test_factory.py:1-154]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/config-reference.md](docs/config-reference.md)
- [docs/runtime-guides/codex.md](docs/runtime-guides/codex.md)
- [docs/runtime-guides/goose.md](docs/runtime-guides/goose.md)
- [src/ouroboros/bigbang/__init__.py](src/ouroboros/bigbang/__init__.py)
- [src/ouroboros/cli/commands/__init__.py](src/ouroboros/cli/commands/__init__.py)
- [src/ouroboros/cli/commands/mcp_doctor.py](src/ouroboros/cli/commands/mcp_doctor.py)
- [src/ouroboros/cli/commands/qa.py](src/ouroboros/cli/commands/qa.py)
- [src/ouroboros/cli/commands/setup.py](src/ouroboros/cli/commands/setup.py)
- [src/ouroboros/cli/main.py](src/ouroboros/cli/main.py)
- [src/ouroboros/core/ontology_aspect.py](src/ouroboros/core/ontology_aspect.py)
- [tests/e2e/test_cli_commands.py](tests/e2e/test_cli_commands.py)
- [tests/unit/cli/test_mcp_doctor.py](tests/unit/cli/test_mcp_doctor.py)
- [tests/unit/cli/test_setup.py](tests/unit/cli/test_setup.py)
- [tests/unit/core/test_ontology_aspect.py](tests/unit/core/test_ontology_aspect.py)

</details>



This page provides high-level reference material for the Ouroboros system, including command routing, system thresholds, configuration hierarchies, and troubleshooting strategies. It serves as the entry point for detailed technical specifications and links to child pages for specific command and configuration details.

For specific details, see the following child pages:
- **[Command Reference](#8.1)** — Complete reference of all `ooo` and `ouroboros` commands, CLI flags, and options.
- **[Configuration Options](#8.2)** — Reference for `config.yaml`, environment variables, and MCP server configuration.
- **[Update and Version Management](#8.3)** — Guide to updating Ouroboros, version checking, and the update system.
- **[Troubleshooting](#8.4)** — Common issues, error messages, and debugging strategies.

---

## Command Routing Architecture

Ouroboros maps natural language intent to specific code entities through a layered architecture. The system supports both a standalone CLI (`ouroboros`) and a Claude Code plugin surface (`ooo` skills). The `ouroboros auto` command orchestrates a full pipeline from goal to execution.

**Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_AUTO["'ooo auto' / 'auto'"]
        NL_SETUP["'ooo setup' / 'setup'"]
        NL_INIT["'ooo init' / 'init'"]
        NL_QA["'ooo qa' / 'qa'"]
    end
    
    subgraph "EntryPoints"
        CLI_MAIN["src/ouroboros/cli/main.py"]
        CMD_AUTO["src/ouroboros/cli/commands/auto.py"]
        CMD_SETUP["src/ouroboros/cli/commands/setup.py"]
        CMD_QA["src/ouroboros/cli/commands/qa.py"]
    end
    
    subgraph "CoreHandlers"
        QA_HANDLER["QAHandler"]
        AUTO_PIPELINE["AutoPipelineState"]
        BROWNFIELD_STORE["BrownfieldStore"]
    end
    
    subgraph "MCP_Bridge"
        MCP_SERVER["MCPServer"]
    end
    
    NL_AUTO --> CLI_MAIN
    NL_SETUP --> CLI_MAIN
    NL_QA --> CLI_MAIN
    
    CLI_MAIN --> CMD_AUTO
    CLI_MAIN --> CMD_SETUP
    CLI_MAIN --> CMD_QA
    
    CMD_AUTO --> AUTO_PIPELINE
    CMD_SETUP --> BROWNFIELD_STORE
    CMD_QA --> QA_HANDLER
    
    QA_HANDLER -.-> MCP_SERVER
```

**Sources:** [src/ouroboros/cli/main.py:83-110](), [src/ouroboros/cli/commands/auto.py:1-20](), [src/ouroboros/cli/commands/setup.py:1-10](), [src/ouroboros/cli/commands/qa.py:26-93]()

---

## System Thresholds and Formulas

Ouroboros uses deterministic gates to manage the transition between workflow phases.

### Ambiguity Gate (Interview to Seed)
Before a Seed YAML is generated, the interview must reach a specific clarity level.
- **Threshold:** `AMBIGUITY_THRESHOLD` = 0.2 [src/ouroboros/bigbang/ambiguity.py:8-8]()
- **Evaluation:** Handled by `AmbiguityScorer` which computes a `ScoreBreakdown` [src/ouroboros/bigbang/ambiguity.py:9-12]()

### Convergence Gate (Evolutionary Loop)
The loop terminates when the generated ontology stabilizes across generations.
- **Threshold:** Similarity $\ge 0.95$ (documented in [README.ko.md:191-191]())
- **Logic:** Managed by `OntologyAspect` comparison in the core engine [src/ouroboros/core/ontology_aspect.py:1-15]()

### MCP Server Health
- **Doctor Check:** `ouroboros mcp doctor` performs environment diagnostics including Python version (>= 3.12) and dependency imports [src/ouroboros/cli/commands/mcp_doctor.py:58-73]()

**Sources:** [src/ouroboros/bigbang/ambiguity.py:7-15](), [src/ouroboros/cli/commands/mcp_doctor.py:1-10](), [src/ouroboros/core/ontology_aspect.py:1-10]()

---

## Configuration and File System

Ouroboros centralizes configuration and state in the user's home directory.

### File Layout
| Path | Purpose |
|:-----|:--------|
| `~/.ouroboros/config.yaml` | Primary system configuration [src/ouroboros/cli/commands/setup.py:157-157]() |
| `~/.ouroboros/credentials.yaml` | API keys (chmod 600) [docs/config-reference.md:21-21]() |
| `~/.ouroboros/ouroboros.db` | SQLite event store [docs/config-reference.md:22-22]() |
| `~/.ouroboros/seeds/` | Generated seed YAML files [docs/config-reference.md:23-23]() |

### Configuration Hierarchy
Precedence is resolved in the following order:
1. **Environment Variables**: e.g., `OUROBOROS_RUNTIME_PROFILE` [docs/runtime-guides/codex.md:134-138]()
2. **User Config**: `~/.ouroboros/config.yaml` [docs/config-reference.md:19-20]()
3. **Provider Profiles**: e.g., `llm_profiles` and `llm_role_profiles` [docs/config-reference.md:53-97]()

**Sources:** [docs/config-reference.md:16-28](), [src/ouroboros/cli/commands/setup.py:155-164](), [docs/runtime-guides/codex.md:70-101]()

---

## Runtime Capability Reference

Ouroboros abstracts AI agents into pluggable runtime backends. The `setup` command detects available runtimes and configures the `orchestrator.runtime_backend` [src/ouroboros/cli/commands/setup.py:167-177]().

**Runtime to Code Entity Mapping**

```mermaid
graph LR
    subgraph "CLI_Selection"
        SETUP["ouroboros setup"]
    end
    
    subgraph "Runtime_Backends"
        CLAUDE["claude"]
        CODEX["codex"]
        OPENCODE["opencode"]
        GEMINI["gemini"]
        GOOSE["goose"]
    end
    
    subgraph "Code_Implementations"
        CL_ADAPTER["ClaudeCodeAdapter"]
        CX_RUNTIME["CodexCliRuntime"]
        OC_RUNTIME["OpenCodeRuntime"]
    end
    
    SETUP -- "detects" --> CLAUDE
    SETUP -- "detects" --> CODEX
    SETUP -- "detects" --> OPENCODE
    
    CLAUDE --> CL_ADAPTER
    CODEX --> CX_RUNTIME
    OPENCODE --> OC_RUNTIME
```

| Backend | Configuration Path | Setup Helper |
|:---|:---|:---|
| **Claude** | `~/.claude/mcp.json` | `_ensure_claude_mcp_entry` [src/ouroboros/cli/commands/setup.py:86-86]() |
| **Codex** | `~/.codex/config.toml` | `_register_codex_mcp_server` [tests/unit/cli/test_setup.py:59-59]() |
| **OpenCode** | `~/.opencode/config.json` | `_ensure_opencode_mcp_entry` [tests/unit/cli/test_setup.py:19-19]() |

**Sources:** [src/ouroboros/cli/commands/setup.py:167-200](), [docs/runtime-guides/codex.md:108-121](), [docs/cli-reference.md:70-70]()

---

## Troubleshooting Quick-Start

Common issues are typically related to environment configuration or runtime permissions.

- **Missing Dependencies:** Run `ouroboros mcp doctor` to check for missing packages like `mcp`, `claude-agent-sdk`, or `litellm` [src/ouroboros/cli/commands/mcp_doctor.py:104-215]().
- **Stale MCP Entry:** `ouroboros setup` will refresh `uvx` arguments and update the MCP server entry to match the current install method [src/ouroboros/cli/commands/setup.py:123-135]().
- **Brownfield Detection:** If a repository isn't recognized, use `ouroboros setup scan [ROOT]` to re-register local worktrees [src/ouroboros/cli/commands/setup.py:7-7]().
- **Job Status:** For detached `auto` jobs, use `ouroboros job status JOB_ID` to diagnose background failures [docs/cli-reference.md:91-91]().

For detailed decision trees and error codes, see **[Troubleshooting](#8.4)**.

**Sources:** [src/ouroboros/cli/commands/mcp_doctor.py:1-10](), [src/ouroboros/cli/commands/setup.py:1-10](), [docs/cli-reference.md:81-114]()

---

# Page: Command Reference

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/config-reference.md](docs/config-reference.md)
- [docs/guides/evolution-loop.md](docs/guides/evolution-loop.md)
- [docs/guides/tui-usage.md](docs/guides/tui-usage.md)
- [docs/runtime-guides/codex.md](docs/runtime-guides/codex.md)
- [docs/runtime-guides/opencode.md](docs/runtime-guides/opencode.md)
- [skills/evaluate/SKILL.md](skills/evaluate/SKILL.md)
- [skills/evolve/SKILL.md](skills/evolve/SKILL.md)
- [skills/interview/SKILL.md](skills/interview/SKILL.md)
- [skills/ralph/SKILL.md](skills/ralph/SKILL.md)
- [skills/run/SKILL.md](skills/run/SKILL.md)
- [skills/seed/SKILL.md](skills/seed/SKILL.md)
- [skills/status/SKILL.md](skills/status/SKILL.md)
- [skills/unstuck/SKILL.md](skills/unstuck/SKILL.md)
- [skills/welcome/SKILL.md](skills/welcome/SKILL.md)
- [src/ouroboros/bigbang/__init__.py](src/ouroboros/bigbang/__init__.py)
- [src/ouroboros/cli/commands/__init__.py](src/ouroboros/cli/commands/__init__.py)
- [src/ouroboros/cli/commands/qa.py](src/ouroboros/cli/commands/qa.py)
- [src/ouroboros/cli/commands/setup.py](src/ouroboros/cli/commands/setup.py)
- [src/ouroboros/cli/main.py](src/ouroboros/cli/main.py)
- [src/ouroboros/core/ontology_aspect.py](src/ouroboros/core/ontology_aspect.py)
- [tests/e2e/test_cli_commands.py](tests/e2e/test_cli_commands.py)
- [tests/unit/cli/test_setup.py](tests/unit/cli/test_setup.py)
- [tests/unit/core/test_ontology_aspect.py](tests/unit/core/test_ontology_aspect.py)

</details>



This page provides a complete technical reference for all Ouroboros commands, their options, and flags. It covers both the Python CLI (`ouroboros` binary) and the agent-integrated interface (`ooo` commands).

Ouroboros supports multiple runtime backends (Claude Code, Codex CLI, OpenCode, Hermes, Gemini, Kiro, and GitHub Copilot) via a pluggable `AgentRuntime` protocol [docs/cli-reference.md:69](). The CLI automatically delegates complex setup and configuration tasks to these backends to ensure side effects like MCP registration and managed skill installation are handled correctly [src/ouroboros/cli/commands/setup.py:112-134]().

---

## Command Hierarchy

```mermaid
graph TB
    subgraph "Python CLI (ouroboros)"
        CLI["ouroboros"]
        CLI --> Auto["auto"]
        CLI --> Init["init"]
        CLI --> Run["run"]
        CLI --> Config["config"]
        CLI --> Status["status"]
        CLI --> MCP["mcp"]
        CLI --> TUI["tui"]
        CLI --> Setup["setup"]
        CLI --> Cancel["cancel"]
        CLI --> Uninstall["uninstall"]
        CLI --> Plugin["plugin"]
        CLI --> PM["pm"]
        CLI --> Resume["resume"]
        CLI --> QA["qa"]
        
        Init --> InitStart["start"]
        Init --> InitList["list"]
        
        Run --> RunWorkflow["workflow"]
        Run --> RunResume["resume"]
        
        Config --> ConfigShow["show"]
        Config --> ConfigInit["init"]
        Config --> ConfigSet["set"]
        Config --> ConfigValidate["validate"]
        
        Setup --> SetupScan["scan"]
        Setup --> SetupList["list"]
        Setup --> SetupDefault["default"]
        
        Status --> StatusAuto["auto"]
        Status --> StatusRun["run"]
        Status --> StatusHealth["health"]
        
        MCP --> MCPServe["serve"]
        MCP --> MCPInfo["info"]
        
        TUI --> TUIMonitor["monitor"]
    end
    
    subgraph "Skill Interface (ooo)"
        OOO["ooo"]
        OOO --> OOOAuto["auto"]
        OOO --> Interview["interview"]
        OOO --> Seed["seed"]
        OOO --> OOORun["run"]
        OOO --> Evaluate["evaluate"]
        OOO --> Evolve["evolve"]
        OOO --> Unstuck["unstuck"]
        OOO --> OOOStatus["status"]
        OOO --> Ralph["ralph"]
        OOO --> OOOSetup["setup"]
        OOO --> Help["help"]
        OOO --> Welcome["welcome"]
    end
```
**Sources:** [src/ouroboros/cli/main.py:83-110](), [docs/cli-reference.md:39-51](), [skills/interview/SKILL.md:39](), [skills/ralph/SKILL.md:16]()

---

## Core CLI Commands

### `ouroboros auto`
Runs the bounded A-grade pipeline: Goal → Socratic Interview → Seed Generation → Seed Repair → Execution Handoff [docs/cli-reference.md:56-62]().

| Option | Description |
|--------|-------------|
| `--resume TEXT` | Resume an existing auto session ID [docs/cli-reference.md:69]() |
| `--runtime TEXT` | Backend for the handoff phase (`claude`, `codex`, `opencode`, etc.) [docs/cli-reference.md:70]() |
| `--max-interview-rounds` | Maximum automatic interview rounds [docs/cli-reference.md:71]() |
| `--max-repair-rounds` | Maximum Seed repair rounds [docs/cli-reference.md:72]() |
| `--skip-run` | Stop after creating an A-grade Seed [docs/cli-reference.md:73]() |
| `--show-ledger` | Print assumptions and non-goals captured during convergence [docs/cli-reference.md:74]() |

**Sources:** [docs/cli-reference.md:57-77](), [src/ouroboros/cli/main.py:83-93]()

### `ouroboros setup`
Configures Ouroboros for the environment. It detects runtimes in `PATH` and registers MCP servers [src/ouroboros/cli/commands/setup.py:1-10]().

| Subcommand | Description |
|------------|-------------|
| `(none)` | Main setup flow (detect runtimes, register MCP) [src/ouroboros/cli/commands/setup.py:145-149]() |
| `scan [ROOT]` | Re-scan a root directory for brownfield repos [src/ouroboros/cli/commands/setup.py:7]() |
| `list` | List registered brownfield repositories [src/ouroboros/cli/commands/setup.py:8]() |
| `default` | Toggle default brownfield repositories [src/ouroboros/cli/commands/setup.py:9]() |

**Sources:** [src/ouroboros/cli/commands/setup.py:1-149](), [docs/cli-reference.md:41]()

### `ouroboros qa`
A top-level command for evaluating any artifact against a natural-language quality bar. It delegates to the `QAHandler` [src/ouroboros/cli/main.py:106]().

| Option | Description |
|--------|-------------|
| `artifact` | Positional: The artifact content or path to evaluate [tests/e2e/test_cli_commands.py:121]() |
| `--quality-bar` | The NL description of the required quality [tests/e2e/test_cli_commands.py:122]() |
| `--artifact-type` | Type of artifact (code, document, etc.) [tests/e2e/test_cli_commands.py:124]() |
| `--reference` | Optional path to a "golden" reference [tests/e2e/test_cli_commands.py:126]() |

**Sources:** [src/ouroboros/cli/commands/qa.py:1-10](), [tests/e2e/test_cli_commands.py:90-150]()

---

## Skill Commands (`ooo`)

These commands are available as skills inside agent sessions via the MCP server. Most skills require loading "deferred tools" via `ToolSearch` or `runtime tool discovery` before they become callable [skills/interview/SKILL.md:89-105](), [skills/run/SKILL.md:34-45]().

| Command | Primary Role | Implementation Detail |
|---------|--------------|-----------------------|
| `ooo interview` | Requirement gathering | Invokes `ouroboros_interview` MCP tool [skills/interview/SKILL.md:4]() |
| `ooo seed` | Crystallization | Generates Seed YAML from interview session [docs/cli-reference.md:42]() |
| `ooo run` | Execution | Triggers `ouroboros_start_execute_seed` background job [skills/run/SKILL.md:61-69]() |
| `ooo ralph` | Persistence | "The boulder never stops" - background loop until convergence [skills/ralph/SKILL.md:11]() |
| `ooo welcome` | Onboarding | First-touch experience and MCP health check [skills/welcome/SKILL.md:1-8]() |

**Sources:** [skills/interview/SKILL.md:1-105](), [skills/run/SKILL.md:1-110](), [skills/ralph/SKILL.md:1-150](), [skills/welcome/SKILL.md:1-192]()

---

## Technical Data Flow: MCP Registration

The `setup` command performs runtime-specific registration logic. For Claude, it modifies `mcp.json` [src/ouroboros/cli/commands/setup.py:86-144](). For Codex, it writes to `config.toml` and creates profile-v2 anchors [docs/runtime-guides/codex.md:108-120]().

```mermaid
sequenceDiagram
    participant User as "User/Shell"
    participant Setup as "cli/commands/setup.py"
    participant Claude as "~/.claude/mcp.json"
    participant Codex as "~/.codex/config.toml"
    participant Config as "~/.ouroboros/config.yaml"

    User->>Setup: ouroboros setup
    Setup->>Setup: _detect_mcp_entry()
    Setup->>Claude: _ensure_claude_mcp_entry()
    Setup->>Setup: _detect_runtimes()
    Setup->>Config: Update orchestrator.runtime_backend
    Setup->>Codex: _register_codex_mcp_server()
    Note over Setup, Codex: Writes [mcp_servers.ouroboros]<br/>and env vars
```
**Sources:** [src/ouroboros/cli/commands/setup.py:60-144](), [tests/unit/cli/test_setup.py:59-82](), [docs/runtime-guides/codex.md:108-120]()

---

## Technical Data Flow: Background Job Monitoring

Skills like `ooo run` and `ooo ralph` use a background job pattern. The skill starts the job and then enters a low-token relay loop using `ouroboros_job_wait` [skills/run/SKILL.md:98-162]().

```mermaid
graph TD
    subgraph "Skill Session (Agent)"
        Start["ouroboros_start_execute_seed"]
        Wait["ouroboros_job_wait (long poll)"]
        Result["ouroboros_job_result"]
    end

    subgraph "MCP Server (Background)"
        JM["JobManager"]
        Runner["OrchestratorRunner"]
        ES["EventStore"]
    end

    Start -->|Creates| JM
    JM -->|Spawns| Runner
    Runner -->|Writes Events| ES
    Wait -->|Polls| JM
    JM -->|Reads| ES
    Result -->|Fetches Final| JM
```
**Sources:** [skills/run/SKILL.md:61-110](), [skills/ralph/SKILL.md:114-132](), [docs/cli-reference.md:81-111]()

---

## Configuration & Environment

| Variable | Default | Purpose |
|----------|---------|---------|
| `OUROBOROS_RUNTIME_PROFILE` | `None` | Selects specific profile (e.g., `worker`) [docs/runtime-guides/codex.md:134-138]() |
| `OUROBOROS_CHILD_TIMEOUT_MS` | `1200000` | Per-child wall clock for OpenCode bridge [docs/runtime-guides/opencode.md:133]() |
| `OUROBOROS_SUB_RETRIES` | `2` | Retry count for subagent spawn [docs/runtime-guides/opencode.md:134]() |

**Sources:** [docs/runtime-guides/codex.md:124-138](), [docs/runtime-guides/opencode.md:129-135](), [docs/config-reference.md:8-28]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mcp.json](.mcp.json)
- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/config-reference.md](docs/config-reference.md)
- [docs/runtime-guides/codex.md](docs/runtime-guides/codex.md)
- [src/ouroboros/cli/commands/setup.py](src/ouroboros/cli/commands/setup.py)
- [src/ouroboros/config/__init__.py](src/ouroboros/config/__init__.py)
- [src/ouroboros/config/loader.py](src/ouroboros/config/loader.py)
- [src/ouroboros/config/models.py](src/ouroboros/config/models.py)
- [src/ouroboros/orchestrator/runtime_factory.py](src/ouroboros/orchestrator/runtime_factory.py)
- [src/ouroboros/orchestrator/runtime_message_projection.py](src/ouroboros/orchestrator/runtime_message_projection.py)
- [src/ouroboros/providers/factory.py](src/ouroboros/providers/factory.py)
- [tests/unit/cli/test_setup.py](tests/unit/cli/test_setup.py)
- [tests/unit/config/test_loader.py](tests/unit/config/test_loader.py)
- [tests/unit/config/test_loader_env.py](tests/unit/config/test_loader_env.py)
- [tests/unit/config/test_models.py](tests/unit/config/test_models.py)
- [tests/unit/orchestrator/test_runtime_factory.py](tests/unit/orchestrator/test_runtime_factory.py)
- [tests/unit/providers/test_factory.py](tests/unit/providers/test_factory.py)

</details>



This page documents all configuration options available in Ouroboros, including `config.yaml`, environment variables, and MCP server configuration. Ouroboros uses a multi-level configuration system where settings can be defined at different scopes, from global system defaults to session-specific overrides.

## Configuration Hierarchy

Ouroboros resolves configuration through a specific priority order. More specific configurations (like environment variables) override general ones (like `config.yaml`). The system also supports loading from `.env` files. To protect against Remote Code Execution (RCE), Ouroboros implements an `_UNTRUSTED_ENV_DENYLIST` that prevents project-level `.env` files from overriding sensitive keys like `PATH` or `OUROBOROS_CLI_PATH` [src/ouroboros/config/loader.py:140-160]().

Title: Ouroboros Configuration Resolution Order
```mermaid
graph TB
    subgraph "1._Runtime_Configuration"
        CLIFlags["CLI_Flags<br/>--runtime,--resume,--llm-backend"]
        EnvVars["Environment_Variables<br/>OUROBOROS_AGENT_RUNTIME"]
    end
    
    subgraph "2._Project-Level_Configuration"
        LocalEnv[".env<br/>Local_API_Keys_&_Overrides"]
    end
    
    subgraph "3._System-Wide_Configuration"
        Config["~/.ouroboros/config.yaml<br/>Main_OuroborosConfig"]
        Creds["~/.ouroboros/credentials.yaml<br/>API_Provider_Keys"]
    end
    
    subgraph "4._External_Integration"
        MCP["~/.claude/mcp.json<br/>MCP_Server_Registration"]
        CodexConfig["~/.codex/config.toml<br/>Codex_MCP_Hookup"]
    end

    EnvVars -->|"overrides"| Config
    CLIFlags -->|"overrides"| EnvVars
    LocalEnv -->|"loads_into"| EnvVars
    Config -->|"references"| Creds
```

**Sources:** [src/ouroboros/config/loader.py:121-152](), [docs/config-reference.md:8-28](), [src/ouroboros/config/models.py:81-88](), [src/ouroboros/config/loader.py:140-160]()

---

## The `config.yaml` File

The primary configuration file is located at `~/.ouroboros/config.yaml`. It is mapped to the `OuroborosConfig` Pydantic model defined in [src/ouroboros/config/models.py:221-255]().

### Top-Level Sections

| Section | Class | Purpose |
|---------|-------|---------|
| `orchestrator` | `OrchestratorConfig` | Runtime backend selection (Claude, Codex, OpenCode, Gemini, etc.) |
| `llm` | `LLMConfig` | LLM-only flow defaults (QA models, analysis models) |
| `economics` | `EconomicsConfig` | PAL Router tier definitions and escalation logic |
| `clarification` | `ClarificationConfig` | Phase 0 — Interview and seed generation settings |
| `execution` | `ExecutionConfig` | Phase 2 — Double Diamond execution and AC decomposition |
| `resilience` | `ResilienceConfig` | Phase 3 — Stagnation detection and lateral thinking |
| `evaluation` | `EvaluationConfig` | Phase 4 — 3-stage evaluation pipeline settings |
| `consensus` | `ConsensusConfig` | Phase 5 — Multi-model consensus settings |
| `llm_profiles` | `dict[str, LLMTaskProfileConfig]` | Provider-neutral LLM task profiles |
| `llm_role_profiles` | `dict[str, str]` | Logical role to LLM task profile mapping |
| `persistence` | `PersistenceConfig` | SQLite event store and checkpoint settings |
| `runtime_controls` | `RuntimeControlsConfig` | Long-running workflow timeout/progress controls |

**Sources:** [src/ouroboros/config/models.py:221-255](), [docs/config-reference.md:158-176]()

### Key Execution Settings

| Option | Default | Description |
|--------|---------|-------------|
| `orchestrator.runtime_backend` | `claude` | The agent runtime used for execution (`claude`, `codex`, `opencode`, etc.) |
| `llm.backend` | `claude_code` | Backend for LLM-only flows (interviews, QA) |
| `clarification.ambiguity_threshold` | `0.2` | Maximum ambiguity score allowed to generate a seed |
| `execution.max_iterations_per_ac` | `10` | Maximum iterations per acceptance criteria |
| `persistence.database_path` | `~/.ouroboros/ouroboros.db` | Path to the SQLite event store |
| `runtime_controls.mcp_tool_timeout_seconds` | `300` | Timeout for MCP tool executions |

**Sources:** [src/ouroboros/config/models.py:120-220](), [docs/config-reference.md:179-200](), [src/ouroboros/config/loader.py:84-90]()

---

## Environment Variables

Environment variables provide high-priority overrides. The `loader.py` module handles `.env` loading and parses values with `_parse_env_value` [src/ouroboros/config/loader.py:93-108]().

### Core Variables

| Variable | Config Key | Description |
|----------|------------|-------------|
| `OUROBOROS_AGENT_RUNTIME` | `orchestrator.runtime_backend` | Override the execution runtime |
| `OUROBOROS_LLM_BACKEND` | `llm.backend` | Override the LLM-only flow backend |
| `OUROBOROS_RUNTIME_PROFILE` | `orchestrator.runtime_profile.backend_profile` | Set backend-specific profile (e.g., `worker`) |
| `OUROBOROS_MCP_TOOL_TIMEOUT_SECONDS` | `runtime_controls.mcp_tool_timeout_seconds` | Override MCP tool timeout |
| `OUROBOROS_CLI_PATH` | `orchestrator.cli_path` | Custom path to the Claude CLI binary |

**Sources:** [src/ouroboros/config/loader.py:84-90](), [docs/config-reference.md:116-122](), [src/ouroboros/config/loader.py:93-108]()

---

## MCP Server Configuration

Ouroboros acts as an MCP (Model Context Protocol) server. The `setup` command automatically detects the installation method to register the server [src/ouroboros/cli/commands/setup.py:60-83]().

### Claude Code Registration
Registration is managed in `~/.claude/mcp.json`. The `_ensure_claude_mcp_entry` function ensures the correct command and arguments are present, prioritizing `uvx` if available [src/ouroboros/cli/commands/setup.py:86-144]().

Title: MCP Registration Logic (setup.py)
```mermaid
graph LR
    "setup.py" -->|"_detect_mcp_entry()"| Detect["Detection_Logic"]
    Detect -->|"Priority_1"| UVX["uvx_--from_ouroboros-ai[mcp]"]
    Detect -->|"Priority_2"| Bin["ouroboros_mcp_serve"]
    Detect -->|"Priority_3"| Py["python3_-m_ouroboros"]
    UVX --> JSON["~/.claude/mcp.json"]
    Bin --> JSON
    Py --> JSON
```

**Sources:** [src/ouroboros/cli/commands/setup.py:60-83](), [src/ouroboros/cli/commands/setup.py:86-144]()

### Codex Registration
For Codex, the server is registered in `~/.codex/config.toml`. The setup process writes a managed `[mcp_servers.ouroboros]` block and explains the config split via comments [tests/unit/cli/test_setup.py:59-82]().

**Sources:** [tests/unit/cli/test_setup.py:59-82](), [docs/runtime-guides/codex.md:108-120]()

---

## Runtime Backend Configuration

Ouroboros supports multiple backends. The selection is governed by the `orchestrator.runtime_backend` setting, which is resolved by `resolve_agent_runtime_backend()` [src/ouroboros/orchestrator/runtime_factory.py:28-38]().

Title: Orchestrator Runtime Resolution (Code Entity Space)
```mermaid
graph LR
    "OuroborosConfig" -->|"orchestrator.runtime_backend"| "loader.py:get_agent_runtime_backend()"
    "loader.py:get_agent_runtime_backend()" -->|"claude"| "ClaudeAgentAdapter"
    "loader.py:get_agent_runtime_backend()" -->|"codex"| "CodexCliRuntime"
    "loader.py:get_agent_runtime_backend()" -->|"opencode"| "OpenCodeRuntime"
    
    subgraph "Adapter_Implementations"
        "ClaudeAgentAdapter"
        "CodexCliRuntime"
        "OpenCodeRuntime"
    end
```

**Sources:** [src/ouroboros/orchestrator/runtime_factory.py:41-150](), [src/ouroboros/config/loader.py:155-164](), [docs/runtime-guides/codex.md:54-61]()

---

## Portable Task Profiles

Ouroboros implements a provider-neutral profiling system. `llm_profiles` define generic settings (temperature, max_turns), while `llm_role_profiles` map internal system roles to these profiles [src/ouroboros/config/models.py:140-165]().

```yaml
# ~/.ouroboros/config.yaml
llm_profiles:
  deep:
    max_turns: 5
    providers:
      codex:
        profile: ouroboros-deep
      claude_code:
        model: claude-opus-4-6

llm_role_profiles:
  seed_generation: deep
```

**Sources:** [src/ouroboros/config/models.py:140-165](), [docs/config-reference.md:53-127]()

---

## PAL Router (Economics) Configuration

The PAL (Progressive Adaptive LLM) Router manages cost and intelligence tiers via `EconomicsConfig` [src/ouroboros/config/models.py:91-105]().

### Tier Definitions
Tiers are defined in the `economics.tiers` section. The system validates that `intelligence_range` min is less than or equal to max [src/ouroboros/config/models.py:59-67]().

```yaml
economics:
  default_tier: frugal
  escalation_threshold: 2
  tiers:
    frugal:
      cost_factor: 1
      intelligence_range: [1, 10]
      models:
        - provider: openai
          model: gpt-4o-mini
```

### Escalation Logic
The system monitors task success. After `escalation_threshold` consecutive failures, the system upgrades the task to the next intelligence tier [src/ouroboros/config/models.py:103]().

**Sources:** [src/ouroboros/config/models.py:44-68](), [src/ouroboros/config/models.py:91-105]()

---

## Persistence and State

Ouroboros uses an event-sourcing architecture for state management.

### SQLite Event Store
Configured via `persistence.database_path` [src/ouroboros/config/models.py:210-218](). By default, this is `~/.ouroboros/ouroboros.db`. The `ensure_config_dir()` function ensures the directory and subdirectories for `data` and `logs` exist [src/ouroboros/config/loader.py:119-123]().

**Sources:** [src/ouroboros/config/loader.py:119-123](), [src/ouroboros/config/models.py:210-218]()

---

# Page: Update and Version Management

# Update and Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.github/workflows/dev-publish.yml](.github/workflows/dev-publish.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [scripts/session-start.py](scripts/session-start.py)
- [scripts/sync-plugin-version.py](scripts/sync-plugin-version.py)
- [scripts/version-check.py](scripts/version-check.py)
- [skills/help/SKILL.md](skills/help/SKILL.md)
- [skills/setup/SKILL.md](skills/setup/SKILL.md)
- [skills/update/SKILL.md](skills/update/SKILL.md)
- [src/ouroboros/__init__.py](src/ouroboros/__init__.py)
- [src/ouroboros/cli/commands/tui.py](src/ouroboros/cli/commands/tui.py)
- [src/ouroboros/mcp/client/manager.py](src/ouroboros/mcp/client/manager.py)
- [src/ouroboros/opencode/plugin/opencode-plugin.d.ts](src/ouroboros/opencode/plugin/opencode-plugin.d.ts)
- [tests/integration/mcp/conftest.py](tests/integration/mcp/conftest.py)
- [tests/unit/cli/commands/test_tui_command.py](tests/unit/cli/commands/test_tui_command.py)
- [tests/unit/mcp/client/test_manager.py](tests/unit/mcp/client/test_manager.py)
- [tests/unit/scripts/test_session_start.py](tests/unit/scripts/test_session_start.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)
- [tests/unit/scripts/test_version_check.py](tests/unit/scripts/test_version_check.py)

</details>



This page documents how Ouroboros manages version checking, update notifications, and the upgrade process. It covers the automatic session-start checks, manual update commands, and the synchronization of versions across multiple components (PyPI package, Claude plugin, and CLAUDE.md marker).

---

## Overview

Ouroboros maintains version consistency across three primary components:
- **PyPI package** (`ouroboros-ai`) - The core Python distribution, containing the CLI, MCP server, and core logic. [`src/ouroboros/__init__.py`:22-22](), [`.claude-plugin/plugin.json`:3-3]()
- **Claude Code plugin** (`.claude-plugin/plugin.json`) - The marketplace plugin metadata used by the Claude interface. [`.claude-plugin/plugin.json`:3-4]()
- **CLAUDE.md version marker** - An embedded comment in the local project's `CLAUDE.md` that tracks the last-used version. [`CLAUDE.md`:45-45]()

The system provides a dedicated `ooo update` command that handles the logic of identifying current vs. latest versions, specifically managing stable vs. pre-release (alpha/beta/rc/dev) tracks. [`skills/update/SKILL.md`:39-61]()

**Sources:** [`skills/update/SKILL.md`:1-15](), [`.claude-plugin/plugin.json`:1-24]()

---

## Version Sources

### Installed Version Detection

```mermaid
graph TB
    subgraph "Code Entity Space"
        SkillUpdate["ooo update skill"]
        PluginJSON[".claude-plugin/plugin.json"]
        CLI_Version["ouroboros --version"]
        OuroInit["src/ouroboros/__init__.py"]
        ImportLib["importlib.metadata.version('ouroboros-ai')"]
    end

    subgraph "Natural Language Space"
        Return["Return Version String"]
    end
    
    SkillUpdate --> CLI_Version
    CLI_Version -->|"failure"| PluginJSON
    PluginJSON -->|"read via python3"| Return
    OuroInit --> ImportLib
    ImportLib --> Return
```

The system determines the installed version through several layers of fallback as defined in the update skill and the package initialization:

1. **CLI Binary** (`ouroboros --version`) - Checked first by the update skill to identify the active version in the user's PATH. [`skills/update/SKILL.md`:25-28]()
2. **Plugin JSON** (`.claude-plugin/plugin.json`) - Used as a fallback if the CLI command fails, ensuring the system can identify the version in a plugin-only context. [`skills/update/SKILL.md`:30-33]()
3. **Internal version file** (`src/ouroboros/_version.py`) - The primary source for the Python runtime, with a fallback to `importlib.metadata`. [`src/ouroboros/__init__.py`:16-24]()

**Sources:** [`skills/update/SKILL.md`:21-35](), [`src/ouroboros/__init__.py`:16-26]()

### Latest Version Detection

```mermaid
graph TB
    subgraph "Code Entity Space"
        SkillUpdate["ooo update skill"]
        PyPI_API["https://pypi.org/pypi/ouroboros-ai/json"]
        PythonURLLib["urllib.request.urlopen"]
    end

    subgraph "Process Flow"
        CheckPre["Check if current is pre-release"]
        FetchPyPI["Fetch JSON from PyPI"]
        FilterReleases["Scan 'releases' for max(Version)"]
        GetStable["Get ['info']['version']"]
    end
    
    SkillUpdate --> CheckPre
    CheckPre -->|"is pre-release"| FetchPyPI
    FetchPyPI --> FilterReleases
    CheckPre -->|"is stable"| FetchPyPI
    FetchPyPI --> GetStable
```

The latest version is fetched directly from the PyPI JSON API during the update check. [`skills/update/SKILL.md`:43-61]()

- **Pre-release Awareness**: If the current version contains pre-release identifiers (`a`, `b`, `rc`, or `dev`), the system uses a specialized Python snippet to scan all available releases on PyPI and find the absolute highest version number. [`skills/update/SKILL.md`:39-51]()
- **Stable Track**: For users on stable releases, the system simply retrieves the standard `info.version` field from the PyPI metadata. [`skills/update/SKILL.md`:53-61]()

**Sources:** [`skills/update/SKILL.md`:37-62]()

---

## Manual Update Process

### Update Command Flow

When a user runs `ooo update` or `/ouroboros:update`, the system executes a multi-stage upgrade sequence. [`CLAUDE.md`:32-32](), [`skills/update/SKILL.md`:6-15]()

```mermaid
graph TB
    subgraph "User Actions"
        UserCmd["'ooo update' command"]
    end

    subgraph "Skill Implementation (skills/update/SKILL.md)"
        CheckVersions["Compare current vs PyPI"]
        UserPrompt["AskUserQuestion: Update now?"]
        UpgradeSequence["Run Upgrade Sequence"]
    end

    subgraph "External Tooling"
        UV["uv tool install --upgrade"]
        PIPX["pipx install --force"]
        ClaudePlugin["claude plugin marketplace update"]
        OuroSetup["ouroboros setup --non-interactive"]
    end
    
    UserCmd --> CheckVersions
    CheckVersions -->|"Update available"| UserPrompt
    UserPrompt -->|"Yes"| UpgradeSequence
    UpgradeSequence --> UV
    UpgradeSequence --> PIPX
    UpgradeSequence --> ClaudePlugin
    UpgradeSequence --> OuroSetup
```

**Sources:** [`skills/update/SKILL.md`:21-168](), [`CLAUDE.md`:10-36]()

### Component Update Details

#### 1. PyPI Package Update
The update process detects the original installer (uv, pipx, or pip) and preserves the `[claude]` extras required for MCP tools. [`skills/update/SKILL.md`:83-117]()
- **uv tool**: `uv tool install --upgrade ouroboros-ai[claude]` [`skills/update/SKILL.md`:94-100]()
- **pipx**: `pipx install --force ouroboros-ai[claude]` (reinstalling to ensure extras are applied correctly as `pipx upgrade` does not support adding extras). [`skills/update/SKILL.md`:102-109]()

#### 2. Claude Plugin Update
The skill refreshes the marketplace installation to sync the latest skills and metadata. [`skills/update/SKILL.md`:125-129]()
```bash
claude plugin marketplace update ouroboros
claude plugin install ouroboros@ouroboros
```

#### 3. MCP Server and Runtime Integration
The system runs `ooo setup --non-interactive` to refresh the MCP server configuration in `~/.claude/mcp.json`. This ensures that the command paths and arguments (like the `ouroboros-ai[claude]` requirement) are current. [`skills/update/SKILL.md`:136-148](), [`skills/setup/SKILL.md`:31-32]()

#### 4. CLAUDE.md Version Marker
The skill attempts to find and update the `ooo:VERSION` marker in the project's `CLAUDE.md` file using `sed`. [`skills/update/SKILL.md`:150-163](), [`CLAUDE.md`:45-45]()

**Sources:** [`skills/update/SKILL.md`:81-168](), [`skills/setup/SKILL.md`:10-35]()

---

## Release and Distribution CI

Ouroboros uses GitHub Actions to automate the creation of releases and the distribution of artifacts across PyPI and GitHub.

- **Automated Releases**: The `release.yml` workflow triggers on version tags (`v*.*.*`). It builds the Python package and publishes it to PyPI using `uv`. [` .github/workflows/release.yml`:1-164]()
- **Cross-Platform TUI Binaries**: The CI matrix builds the Rust-based TUI (`ouroboros-tui`) for macOS (aarch64/x86_64), Linux, and Windows. These are attached as artifacts to the GitHub Release. [` .github/workflows/release.yml`:63-109]()
- **Pre-release Detection**: The workflow automatically detects pre-release tags (alpha, beta, rc) and marks the GitHub Release as a "Pre-release" accordingly. [` .github/workflows/release.yml`:44-51]()

**Sources:** [`.github/workflows/release.yml`:1-164](), [`CHANGELOG.md`:1-7]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/cli-reference.md](docs/cli-reference.md)
- [docs/config-reference.md](docs/config-reference.md)
- [docs/contributing/findings-registry.md](docs/contributing/findings-registry.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/guides/windows-wsl-troubleshooting.md](docs/guides/windows-wsl-troubleshooting.md)
- [docs/platform-support.md](docs/platform-support.md)
- [docs/runtime-capability-matrix.md](docs/runtime-capability-matrix.md)
- [docs/runtime-guides/claude-code.md](docs/runtime-guides/claude-code.md)
- [docs/runtime-guides/codex.md](docs/runtime-guides/codex.md)
- [docs/runtime-guides/goose.md](docs/runtime-guides/goose.md)
- [src/ouroboros/cli/commands/mcp_doctor.py](src/ouroboros/cli/commands/mcp_doctor.py)
- [src/ouroboros/cli/commands/setup.py](src/ouroboros/cli/commands/setup.py)
- [tests/unit/cli/test_mcp_doctor.py](tests/unit/cli/test_mcp_doctor.py)
- [tests/unit/cli/test_setup.py](tests/unit/cli/test_setup.py)

</details>



This page provides diagnostic procedures and solutions for common issues in Ouroboros. It covers the core CLI, the MCP server, and specific runtime backends including Claude Code, Codex, and OpenCode.

---

## Diagnostic Overview

When troubleshooting Ouroboros, issues typically fall into five categories:

| Category | Symptoms | First Check |
|----------|----------|-------------|
| **Installation** | Command not found, plugin missing | `ooo setup`, `pip show ouroboros-ai` |
| **Configuration** | Auth failures, backend mismatch | `~/.ouroboros/config.yaml`, env vars |
| **Execution** | Empty responses, timeouts | `~/.ouroboros/logs/ouroboros.log` |
| **MCP Server** | Tool not found, transport error | `mcp-server.pid`, `mcp.json` |
| **Persistence** | State loss, DB/Checkpoint errors | `~/.ouroboros/ouroboros.db` integrity |

To quickly diagnose environment issues, use the built-in diagnostic tool:
```bash
ouroboros mcp doctor
```
This command performs automated checks on Python version (requires >= 3.12), platform, installed packages (`mcp`, `claude-agent-sdk`, `litellm`), and file system permissions [src/ouroboros/cli/commands/mcp_doctor.py:1-10](), [src/ouroboros/cli/commands/mcp_doctor.py:58-73]().

**Sources**: [src/ouroboros/cli/commands/mcp_doctor.py:1-10](), [src/ouroboros/cli/commands/mcp_doctor.py:58-73]()

---

## Installation and Setup Issues

### Command or Plugin Not Recognized

**Symptom**: Running `ooo` commands produces "unknown command" or the `ouroboros` CLI is not found.

**Solutions**:
1. **Claude Code MCP Entry**: `ooo setup` automatically detects your installation method (uvx, binary, or python module) and updates `~/.claude/mcp.json` [src/ouroboros/cli/commands/setup.py:59-82]().
2. **Missing Extras**: Ensure you installed the necessary extras for your backend. `mcp doctor` will flag missing dependencies like `claude-agent-sdk` for the Claude backend [src/ouroboros/cli/commands/mcp_doctor.py:156-193]().
3. **OpenCode Configuration**: Ouroboros bridge plugins are installed to specific directories managed by `opencode_config_dir` [src/ouroboros/cli/commands/setup.py:45-51]().

### Clean Uninstallation

If the environment becomes corrupted, use the `uninstall` command to reverse changes made during setup, including MCP registrations in `~/.claude/mcp.json` and `~/.codex/config.toml` [docs/cli-reference.md:48-48]().

**Sources**: [src/ouroboros/cli/commands/setup.py:59-114](), [src/ouroboros/cli/commands/mcp_doctor.py:156-193](), [docs/cli-reference.md:48-48]()

---

## Configuration and Backend Issues

### Runtime Detection and Overrides

**Symptom**: "Runtime backend not found" or "CLI path not found" warnings.

**Diagnosis**:
The setup command detects available runtimes (Claude, Codex, OpenCode, Gemini, Goose, Kiro) in your `PATH` but also honors explicit configuration overrides like `get_gemini_cli_path` [src/ouroboros/cli/commands/setup.py:167-200]().

**Solutions**:
1. **Verify Config**: Check `~/.ouroboros/config.yaml` for the `orchestrator.runtime_backend` key [docs/config-reference.md:184-185]().
2. **Codex CLI**: Ensure `codex` is on your path or set `orchestrator.codex_cli_path` [docs/runtime-guides/codex.md:79-81]().
3. **Platform Compatibility**: Native Windows support is experimental; WSL 2 is the recommended path for all backends [docs/platform-support.md:19-20](), [docs/platform-support.md:44-54]().

**Sources**: [src/ouroboros/cli/commands/setup.py:167-200](), [docs/config-reference.md:184-185](), [docs/runtime-guides/codex.md:79-81](), [docs/platform-support.md:19-54]()

---

## Execution and Evaluation Issues

### Auto Mode Stagnation

**Symptom**: `ooo auto` hangs or enters an infinite loop.

**Diagnosis**:
`ooo auto` uses bounded loops for interviews and seed repairs to prevent infinite cycles [docs/cli-reference.md:77-78]().
- **Interview Rounds**: Controlled by `--max-interview-rounds` [docs/cli-reference.md:71-71]().
- **Repair Rounds**: Controlled by `--max-repair-rounds` [docs/cli-reference.md:72-72]().

**Solutions**:
- **Resume Session**: If auto mode stops, use the `auto_session_id` to resume with `ooo auto --resume <id>` [docs/getting-started.md:28-28]().
- **Check Job Status**: For detached jobs, use `ouroboros job status JOB_ID` to see if the lifecycle is `running`, `failed`, or `cancelled` [docs/cli-reference.md:81-114]().

### Code Entity Mapping: Auto Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Auto Session"["Auto Session"]
        "Handoff"["Handoff"]
        "Job Handle"["Job Handle"]
    end

    subgraph "Code Entity Space"
        AC["auto.py"]
        JR["job_result"]
        JS["job_status"]
        
        AC -- "returns" --> JS
        JS -- "lifecycle" --> JR
    end

    "Auto Session" <--> AC
    "Handoff" <--> JS
    "Job Handle" <--> JR
```
*Sources: [docs/cli-reference.md:57-114](), [docs/getting-started.md:28-28]()*

**Sources**: [docs/cli-reference.md:57-114](), [docs/getting-started.md:28-28]()

---

## MCP Server Troubleshooting

### Environment Integrity

**Symptom**: MCP server crashes or fails to import dependencies.

**Diagnosis**:
The `mcp doctor` command verifies the presence of required libraries for specific backends. For example, it checks for `claude-agent-sdk` but downgrades the failure to a warning if the active backend is `codex` or `opencode` [src/ouroboros/cli/commands/mcp_doctor.py:156-193]().

### Stale Instances and PID Files

**Symptom**: MCP server fails to start, reporting another instance is running.

**Diagnosis**:
The server tracks its state via a PID file at `~/.ouroboros/mcp-server.pid` [src/ouroboros/cli/commands/mcp_doctor.py:53-53](). Use `ouroboros mcp doctor` to check for orphaned PID files [src/ouroboros/cli/commands/mcp_doctor.py:270-285]().

**Sources**: [src/ouroboros/cli/commands/mcp_doctor.py:53-53](), [src/ouroboros/cli/commands/mcp_doctor.py:156-193](), [src/ouroboros/cli/commands/mcp_doctor.py:270-285]()

---

## Data Flow: Setup to MCP Registration

The following diagram illustrates how `ouroboros setup` configures the environment and where registration failures typically occur.

```mermaid
sequenceDiagram
    participant CLI as "ouroboros setup"
    participant DET as "_detect_mcp_entry"
    participant CFG as "~/.claude/mcp.json"
    participant COD as "~/.codex/config.toml"

    CLI->>DET: Scan for uvx/binary/python
    DET-->>CLI: detected_command + args
    
    alt Claude Runtime
        CLI->>CFG: _ensure_claude_mcp_entry()
        Note over CFG: Updates command/args if changed
    else Codex Runtime
        CLI->>COD: _register_codex_mcp_server()
        Note over COD: Writes TOML block with env vars
    end
    
    CLI-->>User: print_success("Registered MCP server")
```
*Sources: [src/ouroboros/cli/commands/setup.py:59-114](), [tests/unit/cli/test_setup.py:59-82]()*

---

## Error Message Reference

| Error Category | Component | Resolution |
|----------------------|-----------|------------|
| `python_version` | MCP Doctor | Upgrade to Python 3.12+ [src/ouroboros/cli/commands/mcp_doctor.py:58-73](). |
| `mcp_import` | MCP Doctor | Install with `pip install 'ouroboros-ai[mcp]'` [src/ouroboros/cli/commands/mcp_doctor.py:104-129](). |
| `claude_agent_sdk_import` | MCP Doctor | Install with `pip install 'ouroboros-ai[claude]'` if using Claude backend [src/ouroboros/cli/commands/mcp_doctor.py:156-193](). |
| `Job handle not found` | Job Manager | Verify the `job_id` from the detached auto run [docs/cli-reference.md:142-143](). |
| `Job handle expired` | Job Manager | The terminal result is no longer available in the event store [docs/cli-reference.md:163-164](). |

**Sources**: [src/ouroboros/cli/commands/mcp_doctor.py:58-193](), [docs/cli-reference.md:142-164]()

---

# Page: Glossary

# Glossary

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
- [src/ouroboros/auto/adapters.py](src/ouroboros/auto/adapters.py)
- [src/ouroboros/auto/answerer.py](src/ouroboros/auto/answerer.py)
- [src/ouroboros/auto/auto_fill.py](src/ouroboros/auto/auto_fill.py)
- [src/ouroboros/auto/grading.py](src/ouroboros/auto/grading.py)
- [src/ouroboros/auto/interview_driver.py](src/ouroboros/auto/interview_driver.py)
- [src/ouroboros/auto/ledger.py](src/ouroboros/auto/ledger.py)
- [src/ouroboros/auto/pipeline.py](src/ouroboros/auto/pipeline.py)
- [src/ouroboros/auto/seed_repairer.py](src/ouroboros/auto/seed_repairer.py)
- [src/ouroboros/auto/seed_reviewer.py](src/ouroboros/auto/seed_reviewer.py)
- [src/ouroboros/auto/state.py](src/ouroboros/auto/state.py)
- [src/ouroboros/bigbang/ambiguity.py](src/ouroboros/bigbang/ambiguity.py)
- [src/ouroboros/bigbang/interview.py](src/ouroboros/bigbang/interview.py)
- [src/ouroboros/bigbang/seed_generator.py](src/ouroboros/bigbang/seed_generator.py)
- [src/ouroboros/cli/commands/auto.py](src/ouroboros/cli/commands/auto.py)
- [src/ouroboros/cli/commands/init.py](src/ouroboros/cli/commands/init.py)
- [src/ouroboros/core/lineage.py](src/ouroboros/core/lineage.py)
- [src/ouroboros/events/lineage.py](src/ouroboros/events/lineage.py)
- [src/ouroboros/evolution/loop.py](src/ouroboros/evolution/loop.py)
- [src/ouroboros/evolution/projector.py](src/ouroboros/evolution/projector.py)
- [src/ouroboros/mcp/job_manager.py](src/ouroboros/mcp/job_manager.py)
- [src/ouroboros/mcp/tools/auto_handler.py](src/ouroboros/mcp/tools/auto_handler.py)
- [src/ouroboros/orchestrator/execution_runtime_scope.py](src/ouroboros/orchestrator/execution_runtime_scope.py)
- [src/ouroboros/orchestrator/heartbeat.py](src/ouroboros/orchestrator/heartbeat.py)
- [src/ouroboros/orchestrator/level_context.py](src/ouroboros/orchestrator/level_context.py)
- [src/ouroboros/orchestrator/parallel_executor.py](src/ouroboros/orchestrator/parallel_executor.py)
- [src/ouroboros/orchestrator/parallel_executor_models.py](src/ouroboros/orchestrator/parallel_executor_models.py)
- [src/ouroboros/orchestrator/runner.py](src/ouroboros/orchestrator/runner.py)
- [tests/unit/auto/test_auto_fill.py](tests/unit/auto/test_auto_fill.py)
- [tests/unit/auto/test_interview_pipeline.py](tests/unit/auto/test_interview_pipeline.py)
- [tests/unit/auto/test_ledger_grading_answerer.py](tests/unit/auto/test_ledger_grading_answerer.py)
- [tests/unit/auto/test_pipeline_defaulted_sections_surface.py](tests/unit/auto/test_pipeline_defaulted_sections_surface.py)
- [tests/unit/auto/test_pipeline_evaluate.py](tests/unit/auto/test_pipeline_evaluate.py)
- [tests/unit/auto/test_pipeline_partial_product_terminal.py](tests/unit/auto/test_pipeline_partial_product_terminal.py)
- [tests/unit/auto/test_pipeline_ralph_handoff.py](tests/unit/auto/test_pipeline_ralph_handoff.py)
- [tests/unit/auto/test_safe_default_observability.py](tests/unit/auto/test_safe_default_observability.py)
- [tests/unit/auto/test_seed_repairer_bounded.py](tests/unit/auto/test_seed_repairer_bounded.py)
- [tests/unit/auto/test_state.py](tests/unit/auto/test_state.py)
- [tests/unit/auto/test_surface.py](tests/unit/auto/test_surface.py)
- [tests/unit/auto/test_user_preference_and_floor.py](tests/unit/auto/test_user_preference_and_floor.py)
- [tests/unit/bigbang/test_ambiguity.py](tests/unit/bigbang/test_ambiguity.py)
- [tests/unit/bigbang/test_interview.py](tests/unit/bigbang/test_interview.py)
- [tests/unit/bigbang/test_seed_generator.py](tests/unit/bigbang/test_seed_generator.py)
- [tests/unit/cli/test_auto_command.py](tests/unit/cli/test_auto_command.py)
- [tests/unit/cli/test_init_hitl.py](tests/unit/cli/test_init_hitl.py)
- [tests/unit/cli/test_init_runtime.py](tests/unit/cli/test_init_runtime.py)
- [tests/unit/core/test_lineage.py](tests/unit/core/test_lineage.py)
- [tests/unit/evolution/test_wonder_scope.py](tests/unit/evolution/test_wonder_scope.py)
- [tests/unit/orchestrator/test_execution_runtime_scope.py](tests/unit/orchestrator/test_execution_runtime_scope.py)
- [tests/unit/orchestrator/test_level_context.py](tests/unit/orchestrator/test_level_context.py)
- [tests/unit/orchestrator/test_parallel_executor.py](tests/unit/orchestrator/test_parallel_executor.py)
- [tests/unit/orchestrator/test_runner.py](tests/unit/orchestrator/test_runner.py)
- [tests/unit/scripts/test_install_runtime_selection.py](tests/unit/scripts/test_install_runtime_selection.py)
- [tests/unit/scripts/test_sync_plugin_version.py](tests/unit/scripts/test_sync_plugin_version.py)
- [tests/unit/test_detached_auto_docs.py](tests/unit/test_detached_auto_docs.py)
- [tests/unit/test_graceful_shutdown.py](tests/unit/test_graceful_shutdown.py)
- [tests/unit/test_lineage.py](tests/unit/test_lineage.py)
- [tests/unit/test_projector_directives.py](tests/unit/test_projector_directives.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for the domain-specific language, technical jargon, and architectural components used within the Ouroboros codebase.

## Core Conceptual Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Ambiguity Score** | A quantitative measure (0.0 to 1.0) of requirement clarity. A score $\le 0.2$ is typically required to transition from Interview to Seed. | [src/ouroboros/bigbang/interview.py:120-120]() |
| **Seed** | An immutable YAML specification containing the crystallized intent of a project, including goals, constraints, and acceptance criteria. | [src/ouroboros/core/seed.py:65-65]() |
| **Ontology** | The structural definition of the system being built, represented as a schema of entities and relationships. | [src/ouroboros/core/seed.py:57-60]() |
| **Brownfield** | An existing codebase or project environment. Ouroboros uses "auto-explore" to detect tech stacks in these environments. | [src/ouroboros/bigbang/interview.py:172-176]() |
| **The Loop** | The recursive evolutionary cycle where evaluation results feed back into the next generation's "Wonder" and "Reflect" phases. | [src/ouroboros/evolution/loop.py:3-12]() |
| **Lineage** | The historical record of a project's evolution across multiple generations, tracking changes in the ontology. | [src/ouroboros/core/lineage.py:29-36]() |
| **Ralph** | A persistent loop mode that runs until convergence or completion across sessions, handling state reconstruction. | [src/ouroboros/evolution/loop.py:181-197]() |
| **Sub-AC** | A complex Acceptance Criterion that has been decomposed into smaller, parallelizable units of work. | [src/ouroboros/orchestrator/parallel_executor.py:8-9]() |
| **Auto Pipeline** | A high-level supervisor that automates the transition from goal to verified execution through a multi-phase state machine. | [src/ouroboros/auto/pipeline.py:1-49]() |
| **Ledger** | A structured record (`SeedDraftLedger`) of assumptions and progress used during the interview phase to drive closure. | [src/ouroboros/auto/ledger.py:46-47]() |

**Sources:** [src/ouroboros/bigbang/interview.py:120-176](), [src/ouroboros/evolution/loop.py:3-12](), [src/ouroboros/core/seed.py:57-65](), [src/ouroboros/orchestrator/parallel_executor.py:1-10](), [src/ouroboros/auto/pipeline.py:1-49](), [src/ouroboros/auto/ledger.py:41-47]()

---

## Code Entity Mapping: Interview to Seed

The following diagram bridges the natural language requirements gathered during an interview to the structured code entities that form a `Seed`.

**Interview to Seed Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Input"]
        Questions["Socratic Questions"]
    end

    subgraph "CodeEntitySpace: InterviewState"
        IS["InterviewState"]
        IR["InterviewRound"]
        IS -- "contains" --> IR
        IR -- "stores" --> User
        IR -- "stores" --> Questions
    end

    subgraph "CodeEntitySpace: SeedGeneration"
        SG["SeedGenerator Protocol"]
        Seed["Seed Class"]
        AS["AmbiguityScore Formula"]
        
        IS -- "passed to" --> SG
        SG -- "produces" --> Seed
        SG -- "validates via" --> AS
    end

    AS -- "gate <= 0.2" --> Seed
```
**Sources:** [src/ouroboros/bigbang/interview.py:146-182](), [src/ouroboros/auto/pipeline.py:107-123](), [src/ouroboros/bigbang/ambiguity.py:1-10]()

---

## Technical Jargon & Components

### Evolutionary Phases
The system moves through specific phases defined in the `EvolutionaryLoop`.
*   **Wonder**: The `WonderEngine` analyzes evaluation failures and "wonders" why acceptance criteria weren't met [src/ouroboros/evolution/loop.py:65-65]().
*   **Reflect**: The `ReflectEngine` takes "Wonder" insights and proposes specific modifications to the next generation's `Seed` [src/ouroboros/evolution/loop.py:60-60]().
*   **Convergence**: The state where the `OntologyLineage` reaches a similarity threshold (default 0.95), indicating the system has stabilized [src/ouroboros/evolution/loop.py:85-85]().

### Orchestration & Execution
*   **Adapter**: A translation layer (e.g., `ClaudeCodeAdapter`, `MCPServerAdapter`) that allows Ouroboros to communicate with different AI runtimes [src/ouroboros/orchestrator/adapter.py:48-52]().
*   **AC (Acceptance Criterion)**: An individual testable requirement. The `ParallelACExecutor` decomposes complex ACs into Sub-ACs [src/ouroboros/orchestrator/parallel_executor.py:1-9]().
*   **ParallelACExecutor**: Executes multiple ACs in parallel based on dependency analysis [src/ouroboros/orchestrator/parallel_executor.py:13-26]().
*   **MCP (Model Context Protocol)**: The protocol used to expose Ouroboros tools (like `ouroboros_auto`) to external clients [src/ouroboros/mcp/tools/auto_handler.py:121-125]().
*   **Lateral Thinking**: A recovery mechanism using different `ThinkingPersona` types (e.g., ARCHITECT, SIMPLIFIER) to break stagnation [src/ouroboros/auto/lateral_routing.py:30-37]().

### Auto Pipeline States
The `AutoPipeline` utilizes a specialized state machine to manage the end-to-end flow:
*   **AutoPhase**: Enumeration of phases including `INTERVIEW`, `SEED_GEN`, `RUN_HANDOFF`, `EVALUATE`, and `UNSTUCK_LATERAL` [src/ouroboros/auto/state.py:57-59]().
*   **AutoStore**: Handles the persistence and retrieval of `AutoPipelineState` [src/ouroboros/auto/state.py:60-62]().

**Sources:** [src/ouroboros/evolution/loop.py:60-85](), [src/ouroboros/orchestrator/parallel_executor.py:1-26](), [src/ouroboros/auto/state.py:53-62](), [src/ouroboros/mcp/tools/auto_handler.py:100-125]()

---

## Architectural State Machine

This diagram maps the high-level evolutionary loop and the `ooo auto` pipeline to the specific Python classes and methods responsible for state transitions.

**Evolutionary Loop & Auto Pipeline Implementation**
```mermaid
stateDiagram-v2
    [*] --> AutoHandler : "ooo auto"
    
    state "AutoPipeline" as AP {
        AutoHandler --> AutoInterviewDriver : "INTERVIEW"
        AutoInterviewDriver --> SeedReviewer : "SEED_GEN"
        SeedReviewer --> RunStarter : "RUN_HANDOFF"
    }

    state "Execution & Evolution" as Loop {
        RunStarter --> ParallelACExecutor : "Seed Object"
        ParallelACExecutor --> EvaluateResult : "Execution Output"
        EvaluateResult --> WonderEngine : "Analysis"
        WonderEngine --> ReflectEngine : "Proposal"
        ReflectEngine --> ParallelACExecutor : "Next Generation"
    }
    
    EvaluateResult --> [*] : "Converged"
    
    state "Recovery" as Recovery {
        EvaluateResult --> LateralThinkHandler : "BLOCKED"
        LateralThinkHandler --> SeedRepairer : "Advisory"
        SeedRepairer --> AP : "Repaired Seed"
    }
```
**Sources:** [src/ouroboros/auto/pipeline.py:45-60](), [src/ouroboros/mcp/tools/auto_handler.py:100-112](), [src/ouroboros/orchestrator/parallel_executor.py:95-101](), [src/ouroboros/auto/interview_driver.py:31-41]()

---

## Key Class Reference

| Class | Responsibility | Source |
| :--- | :--- | :--- |
| `InterviewEngine` | Conducts Socratic questioning and manages `InterviewState`. | [src/ouroboros/bigbang/interview.py:1-30]() |
| `EvolutionaryLoop` | Orchestrates the multi-generation cycle of Wonder $\rightarrow$ Reflect $\rightarrow$ Execute. | [src/ouroboros/evolution/loop.py:181-197]() |
| `ParallelACExecutor` | Handles the decomposition and parallel execution of acceptance criteria. | [src/ouroboros/orchestrator/parallel_executor.py:1-26]() |
| `AutoPipeline` | Supervises the goal-to-execution workflow with automated recovery. | [src/ouroboros/auto/pipeline.py:100-112]() |
| `AutoInterviewDriver` | Drives the automated interview phase until ledger completion or agreement. | [src/ouroboros/auto/interview_driver.py:1-30]() |
| `EventStore` | Provides event sourcing persistence for session replay and audit. | [src/ouroboros/persistence/event_store.py:93-93]() |
| `JobManager` | Manages asynchronous task execution and job lifecycle (status, wait, cancel). | [src/ouroboros/mcp/job_manager.py:70-71]() |
| `AutoHandler` | MCP tool handler for the `ouroboros_auto` command. | [src/ouroboros/mcp/tools/auto_handler.py:100-112]() |

**Sources:** [src/ouroboros/bigbang/interview.py:1-30](), [src/ouroboros/evolution/loop.py:181-197](), [src/ouroboros/orchestrator/parallel_executor.py:1-26](), [src/ouroboros/auto/pipeline.py:1-49](), [src/ouroboros/auto/interview_driver.py:1-43](), [src/ouroboros/mcp/tools/auto_handler.py:100-112]()