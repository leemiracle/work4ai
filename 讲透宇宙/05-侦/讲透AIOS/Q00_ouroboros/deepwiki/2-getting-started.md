<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 2 Getting Started · fetched 2026-11-16 -->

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

