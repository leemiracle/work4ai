<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 8 Reference · fetched 2026-11-16 -->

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

