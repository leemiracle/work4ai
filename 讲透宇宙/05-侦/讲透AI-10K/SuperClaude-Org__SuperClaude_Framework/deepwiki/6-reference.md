<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 6 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)

</details>



## Purpose and Scope

This section provides technical reference documentation for the SuperClaude Framework's configuration files, data schemas, and metadata formats. It serves as a centralized directory for understanding how the system is configured and how it persists operational data.

- **Configuration Files**: Specifications for `pyproject.toml`, `package.json`, and behavioral Markdown files (`CLAUDE.md`, etc.).
- **Memory Formats**: Schemas for JSONL-based learning systems (`reflexion.jsonl`, `workflow_metrics.jsonl`).
- **Optimization Schemas**: Data structures for A/B testing and workflow analysis.
- **Testing Metadata**: Custom pytest markers and fixtures used for AI-specific validation.

For detailed usage guides, see [Memory and Learning Systems](#3.6). For architectural implementation, see [PM Agent Quality Patterns](#4.3).

## Reference Materials Overview

SuperClaude relies on a dual-language configuration system (Python/Node.js) and a file-based memory architecture to ensure cross-session persistence and environment consistency.

### System Configuration & Metadata Mapping

The following diagram bridges the natural language configuration files to the code entities that consume them.

```mermaid
graph TD
    subgraph "Natural Language Configs"
        CLAUDE_MD["CLAUDE.md<br/>Behavioral Rules"]
        PLANNING_MD["PLANNING.md<br/>Arch Rules"]
    end

    subgraph "Technical Configs (Code Entity Space)"
        PYPROJECT["pyproject.toml<br/>build-system: hatchling<br/>entry-points: pytest11"]
        PKG_JSON["package.json<br/>scripts: postinstall<br/>engines: node >=16"]
    end

    subgraph "Core Framework Logic"
        CLI_MAIN["superclaude.cli.main:main"]
        PLUGIN_INIT["superclaude.pytest_plugin"]
        INSTALL_JS["bin/install.js"]
    end

    PYPROJECT -->|"Defines CLI"| CLI_MAIN
    PYPROJECT -->|"Registers Plugin"| PLUGIN_INIT
    PKG_JSON -->|"Triggers Wrapper"| INSTALL_JS
    CLAUDE_MD -.->|"Informs"| CLI_MAIN
    PLANNING_MD -.->|"Informs"| PLUGIN_INIT
```
**Sources**: [pyproject.toml:1-68](), [package.json:1-52](), [src/superclaude/__init__.py:1-21]()

## Configuration Files Reference

SuperClaude is configured through standard package manifests and specialized behavioral files.

- **`pyproject.toml`**: The primary configuration for the Python package. It defines dependencies like `pytest`, `click`, and `rich` [pyproject.toml:34-38](), and registers the `superclaude` CLI and pytest plugin [pyproject.toml:61-68]().
- **`package.json`**: The NPM wrapper configuration. It manages the global installation of the framework via Node.js and handles post-install hooks to set up the Python environment [package.json:1-10]().
- **Behavioral Markdown**: Files like `CLAUDE.md` and `PLANNING.md` provide high-level "soft" configuration that guides the AI's decision-making process.

For a full list of configuration keys and template examples, see **[Configuration Files](#6.1)**.

## Memory File Formats

The framework uses JSON Lines (`.jsonl`) for its memory system to allow for efficient, append-only updates during AI execution.

### Memory Data Flow

This diagram shows how runtime execution data is transformed into persistent memory records.

```mermaid
graph LR
    subgraph "Execution Runtime"
        CONF_CHK["ConfidenceChecker"]
        REFL_PAT["ReflexionPattern"]
        SELF_CHK["SelfCheckProtocol"]
    end

    subgraph "Persistence (Memory Space)"
        REFL_JSONL["docs/memory/reflexion.jsonl<br/>mistake, evidence, rule"]
        METRICS_JSONL["docs/memory/workflow_metrics.jsonl<br/>tokens_used, success, time_ms"]
    end

    REFL_PAT -->|"records error"| REFL_JSONL
    CONF_CHK -->|"logs budget"| METRICS_JSONL
    SELF_CHK -->|"logs outcome"| METRICS_JSONL
```
**Sources**: [src/superclaude/__init__.py:12-21](), [pyproject.toml:113-115]()

- **`reflexion.jsonl`**: Stores mistakes, evidence, and corrective rules to prevent error recurrence.
- **`workflow_metrics.jsonl`**: Tracks token consumption, task complexity, and success rates for optimization.

For detailed schema definitions and field types, see **[Memory File Formats](#6.2)**.

## Workflow Metrics and Optimization

SuperClaude includes specialized scripts for analyzing framework performance and conducting A/B tests on different AI workflows.

- **Metrics Analysis**: The system evaluates "tokens per successful task" to measure efficiency.
- **A/B Testing**: Framework variants (e.g., different prompting strategies) are tested using the data stored in `workflow_metrics.jsonl`.

For analysis script documentation and statistical methodology, see **[Workflow Metrics and Optimization](#6.3)**.

## Pytest Markers and Fixtures

The framework extends `pytest` with custom markers to categorize and validate AI-generated code and behavior.

| Marker | Purpose | File Reference |
| :--- | :--- | :--- |
| `hallucination` | Detection of non-existent references | [pyproject.toml:111]() |
| `confidence_check` | Pre-execution assessment | [pyproject.toml:113]() |
| `self_check` | Post-implementation validation | [pyproject.toml:114]() |
| `reflexion` | Error learning and prevention | [pyproject.toml:115]() |
| `complexity` | Task level (simple, medium, complex) | [pyproject.toml:116]() |

For the complete API reference of markers and available fixtures, see **[Pytest Markers and Fixtures](#6.4)**.

**Sources**: [pyproject.toml:98-117](), [src/superclaude/cli/main.py:1-10]()

---

