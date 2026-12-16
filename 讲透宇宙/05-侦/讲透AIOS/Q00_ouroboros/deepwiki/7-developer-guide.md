<!-- source: DeepWiki mcp.deepwiki.com · repo Q00/ouroboros · page 7 Developer Guide · fetched 2026-11-16 -->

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

