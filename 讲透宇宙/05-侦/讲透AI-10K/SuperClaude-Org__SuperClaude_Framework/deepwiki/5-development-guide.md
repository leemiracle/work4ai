<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/quick-check.yml](.github/workflows/quick-check.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CLAUDE.md](CLAUDE.md)
- [KNOWLEDGE.md](KNOWLEDGE.md)
- [PLANNING.md](PLANNING.md)
- [README-ja.md](README-ja.md)
- [README-kr.md](README-kr.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [TASK.md](TASK.md)
- [install.sh](install.sh)
- [plugins/superclaude/scripts/clean_command_names.py](plugins/superclaude/scripts/clean_command_names.py)
- [scripts/ab_test_workflows.py](scripts/ab_test_workflows.py)
- [scripts/analyze_workflow_metrics.py](scripts/analyze_workflow_metrics.py)
- [scripts/build_superclaude_plugin.py](scripts/build_superclaude_plugin.py)
- [setup.py](setup.py)
- [src/superclaude/scripts/clean_command_names.py](src/superclaude/scripts/clean_command_names.py)

</details>



This guide provides technical documentation for developers working on or extending the SuperClaude framework. It covers the codebase architecture, component system, installation mechanisms, and development workflows.

For information about using SuperClaude features, see [User Guide](#3). For system architecture from a user perspective, see [System Architecture](#4).

## Framework Architecture Overview

SuperClaude is built as a modular, component-based framework with a dual-distribution architecture supporting both Python and Node.js ecosystems. The core design separates concerns into distinct layers: CLI management, component orchestration, and runtime integration.

**Core Framework Structure**

```mermaid
graph TD
    subgraph "Entry Points"
        MAIN["src/superclaude/cli/main.py<br/>main()"]
        PYENTRY["pyproject.toml<br/>project.scripts"]
        NPMENTRY["package.json<br/>bin wrapper"]
    end
    
    subgraph "CLI Command System"
        PARSER["main.py<br/>ArgumentParser"]
        DOCTOR["src/superclaude/cli/doctor.py<br/>health_check()"]
        INSTALL_CMD["src/superclaude/cli/install_commands.py<br/>install_slash_commands()"]
        MCP_CMD["src/superclaude/cli/install_mcp.py<br/>install_mcp_servers()"]
        SKILL_CMD["src/superclaude/cli/install_skill.py<br/>install_skill()"]
    end
    
    subgraph "PM Agent Patterns"
        CONF["src/superclaude/pm_agent/confidence.py<br/>ConfidenceChecker"]
        SELF["src/superclaude/pm_agent/self_check.py<br/>SelfCheckProtocol"]
        REFL["src/superclaude/pm_agent/reflexion.py<br/>ReflexionPattern"]
        TOKN["src/superclaude/pm_agent/token_budget.py<br/>TokenBudgetManager"]
    end
    
    subgraph "Execution Engine"
        PARA["src/superclaude/execution/parallel.py<br/>ParallelExecutor"]
        REFC["src/superclaude/execution/reflection.py<br/>ReflectionEngine"]
        CORR["src/superclaude/execution/self_correction.py<br/>SelfCorrection"]
    end
    
    subgraph "Claude Code Integration"
        S_CMD["~/.claude/commands/sc/<br/>Slash Commands"]
        S_AGT["~/.claude/agents/<br/>Specialized Agents"]
        S_MOD["src/superclaude/modes/<br/>Behavioral Modes"]
    end
    
    MAIN --> PARSER
    PYENTRY --> MAIN
    NPMENTRY --> MAIN
    
    PARSER --> DOCTOR
    PARSER --> INSTALL_CMD
    PARSER --> MCP_CMD
    PARSER --> SKILL_CMD
    
    INSTALL_CMD --> S_CMD
    INSTALL_CMD --> S_AGT
    
    PARA --> CONF
    PARA --> SELF
    PARA --> REFL
```

Sources: [CLAUDE.md:40-52](), [PLANNING.md:36-53](), [src/superclaude/cli/main.py:1-20]()

## Development Environment Setup

SuperClaude development relies strictly on the `uv` package manager for dependency handling and virtual environment isolation.

**Essential Tooling**
*   **Python**: 3.10+ required.
*   **Package Manager**: `uv` (Astral).
*   **Linter/Formatter**: `ruff`.
*   **Test Runner**: `pytest`.

For detailed setup instructions, including environment variables and bootstrap scripts, see [Development Environment Setup](#5.6).

Sources: [CLAUDE.md:5-18](), [PLANNING.md:159-164](), [.github/workflows/test.yml:28-40]()

## CLI and Command Architecture

The CLI is the primary interface for managing the SuperClaude lifecycle. It handles the deployment of assets to the user's `~/.claude/` directory and manages MCP configurations.

**CLI Component Map**

| Module | Responsibility | Code Entity |
|--------|----------------|-------------|
| `cli/main.py` | Entry point & argument parsing | `main()` |
| `cli/doctor.py` | Health diagnostics & verification | `health_check()` |
| `cli/install_commands.py` | Deploying slash commands & agents | `install_slash_commands()` |
| `cli/install_mcp.py` | MCP server registration & gateway config | `install_mcp_servers()` |
| `cli/install_skill.py` | Deploying shared utility skills | `install_skill()` |

For a deep dive into the internal command logic and asset distribution, see [CLI Architecture and Commands](#5.1).

Sources: [CLAUDE.md:45-52](), [PLANNING.md:49-52](), [src/superclaude/cli/main.py:1-15]()

## Component Development

SuperClaude follows a "Component-Based Meta-Programming" approach. Developers can extend the framework by creating new specialized agents, slash commands, or behavioral modes.

**Extension Points**
*   **Slash Commands**: Markdown files in `src/superclaude/commands/` that define LLM instructions.
*   **Specialized Agents**: Domain-specific definitions in `src/superclaude/agents/`.
*   **Behavioral Modes**: Orchestration patterns in `src/superclaude/modes/`.

For a guide on creating new components and generating the required manifests, see [Component Development](#5.4).

Sources: [CLAUDE.md:46-50](), [PLANNING.md:54-60](), [src/superclaude/scripts/clean_command_names.py:5-15]()

## Testing and Quality Assurance

SuperClaude includes a robust testing suite (130+ tests) and a custom `pytest` plugin that provides AI-specific fixtures.

**Pytest Integration**
*   **Fixtures**: `confidence_checker`, `self_check_protocol`, `reflexion_pattern`.
*   **Markers**: `@pytest.mark.confidence_check`, `@pytest.mark.self_check`, `@pytest.mark.reflexion`.

**CI/CD Pipeline**
The framework uses GitHub Actions for automated verification:
*   `test.yml`: Runs the full test suite across Python 3.10-3.12.
*   `quick-check.yml`: Runs linter and unit tests on every PR.

For details on writing tests and understanding the CI/CD pipeline, see [Testing and CI/CD Pipeline](#5.3).

Sources: [CLAUDE.md:114-125](), [.github/workflows/test.yml:11-124](), [.github/workflows/quick-check.yml:1-46]()

## Distribution and Troubleshooting

SuperClaude uses a dual-publishing strategy to PyPI and NPM to ensure accessibility for both Python and JavaScript developers.

**Release Process**
1.  Version synchronization across `pyproject.toml`, `package.json`, and `VERSION`.
2.  Building Python wheels via `hatchling`.
3.  Publishing to registries via GitHub Actions.

For details on the build process, see [Package Distribution and Publishing](#5.5). If you encounter issues during development, consult [Troubleshooting and Diagnostics](#5.7).

Sources: [TASK.md:158-169](), [KNOWLEDGE.md:154-172](), [setup.py:1-11]()

---

