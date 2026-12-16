<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [KNOWLEDGE.md](KNOWLEDGE.md)
- [PLANNING.md](PLANNING.md)
- [PR_DOCUMENTATION.md](PR_DOCUMENTATION.md)
- [README-ja.md](README-ja.md)
- [README-kr.md](README-kr.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [TASK.md](TASK.md)
- [VERSION](VERSION)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)

</details>



This document provides a high-level introduction to the SuperClaude Framework, covering its purpose, core architecture, and primary components. It explains what SuperClaude is, how it transforms Claude Code into a structured development platform, and how its components interact to provide enhanced AI-assisted development capabilities.

**Scope**: This page covers the framework's architectural overview, component structure, and distribution model. For detailed information on specific subsystems, see: Getting Started, System Architecture, and Development Guide.

**Target Audience**: Technical users, developers, and contributors who need to understand the framework's overall design before diving into specific components.

---

## What is SuperClaude Framework?

SuperClaude Framework is a **meta-programming configuration framework** that enhances Claude Code through three primary mechanisms:

1.  **Behavioral Instruction Injection**: Configuration files like `CLAUDE.md`, `PLANNING.md`, and `KNOWLEDGE.md` provide Claude Code with project-specific guidance and absolute rules at session start [README.md:94-106]().
2.  **Component Orchestration**: A Python package featuring an auto-loaded `pytest` plugin and CLI tools [pyproject.toml:62-67]().
3.  **Systematic Workflow Automation**: PM Agent patterns for pre-execution validation (`ConfidenceChecker`), post-execution checking (`SelfCheckProtocol`), and cross-session learning (`ReflexionPattern`) [src/superclaude/__init__.py:12-19]().

The framework operates as a Python package distributed via PyPI (v4.3.0) and an NPM wrapper (v4.3.0), with 30 slash commands installed to `~/.claude/commands/sc/` for user-facing interactions [README.md:116-145]().

**Sources**: [README.md:84-88](), [pyproject.toml:5-8](), [PLANNING.md:9-21](), [src/superclaude/__init__.py:1-21]()

---

## High-Level Architecture

### System Component Map

```mermaid
graph TB
    subgraph "User Layer"
        Developer["Developer"]
        ClaudeCode["Claude Code IDE"]
    end
    
    subgraph "SuperClaude Package (src/superclaude/)"
        PytestPlugin["pytest_plugin.py<br/>Auto-loaded via entry_points"]
        CLI["cli/main.py<br/>superclaude command"]
        
        subgraph "PM Agent Core"
            Confidence["pm_agent/confidence.py<br/>ConfidenceChecker"]
            SelfCheck["pm_agent/self_check.py<br/>SelfCheckProtocol"]
            Reflexion["pm_agent/reflexion.py<br/>ReflexionPattern"]
            TokenBudget["pm_agent/token_budget.py<br/>TokenBudgetManager"]
        end
        
        subgraph "Execution Engine"
            Parallel["execution/parallel.py<br/>Wave-Checkpoint-Wave"]
            Reflection["execution/reflection.py<br/>Meta-reasoning"]
            SelfCorrection["execution/self_correction.py<br/>Error recovery"]
        end
    end
    
    subgraph "Distribution"
        PyPI["PyPI Package<br/>superclaude v4.3.0"]
        NPM["NPM Wrapper<br/>@bifrost_inc/superclaude v4.3.0"]
    end
    
    subgraph "Installation Artifacts"
        Commands["~/.claude/commands/sc/<br/>30 slash commands"]
        Agents["~/.claude/agents/<br/>20 specialized agents"]
        Modes["~/.claude/modes/<br/>7 behavioral modes"]
    end
    
    Developer -->|uses| ClaudeCode
    ClaudeCode -->|imports| PytestPlugin
    ClaudeCode -->|calls| CLI
    
    CLI -->|installs| Commands
    CLI -->|installs| Agents
    CLI -->|installs| Modes
    
    PytestPlugin -->|provides fixtures| Confidence
    PytestPlugin -->|provides fixtures| SelfCheck
    PytestPlugin -->|provides fixtures| Reflexion
    PytestPlugin -->|provides fixtures| TokenBudget
    
    Confidence -->|enables| Parallel
    SelfCheck -->|validates| SelfCorrection
    Reflexion -->|learns from| SelfCorrection
    
    PyPI -->|pipx install| CLI
    NPM -->|wraps| PyPI
```

**Analysis**: The framework consists of a Python package with two primary integration points: (1) an auto-loaded `pytest` plugin that provides fixtures and markers for PM Agent patterns, and (2) a CLI tool (`superclaude`) that manages installation, configuration, and health checks [CLAUDE.md:68-76](). The PM Agent core implements pre-execution confidence checking, post-execution validation, error learning, and token budget management [src/superclaude/__init__.py:12-14]().

**Sources**: [PLANNING.md:24-71](), [CLAUDE.md:19-64](), [pyproject.toml:62-67]()

---

## Core Components

### Python Package Structure

The framework uses a `src/` layout with clear separation between package code, plugin definitions, and tests:

| Directory | Purpose | Key Files / Classes |
|-----------|---------|-----------|
| `src/superclaude/` | Core package code | `pytest_plugin.py`, `__init__.py` |
| `src/superclaude/pm_agent/` | PM Agent quality patterns | `ConfidenceChecker`, `SelfCheckProtocol`, `ReflexionPattern` |
| `src/superclaude/execution/` | Execution engine | `parallel.py`, `reflection.py`, `self_correction.py` |
| `src/superclaude/cli/` | Command-line tools | `main.py`, `doctor.py`, `install_commands.py` |
| `tests/` | Test suite (136 tests) | `unit/`, `integration/`, `conftest.py` |

**Sources**: [CLAUDE.md:39-64](), [pyproject.toml:69-74](), [PLANNING.md:35-53]()

---

### Pytest Plugin Auto-Loading

```mermaid
graph LR
    Install["pip install superclaude"] --> EntryPoint["[project.entry-points.pytest11]<br/>superclaude = superclaude.pytest_plugin"]
    EntryPoint --> PytestDiscover["pytest discovers plugin<br/>automatically on startup"]
    PytestDiscover --> LoadFixtures["Load fixtures:<br/>confidence_checker<br/>self_check_protocol<br/>reflexion_pattern<br/>token_budget<br/>pm_context"]
    LoadFixtures --> AutoMarkers["Auto-apply markers:<br/>tests/unit/* → @pytest.mark.unit<br/>tests/integration/* → @pytest.mark.integration"]
    AutoMarkers --> TestExecution["Test execution with<br/>PM Agent patterns"]
```

**Analysis**: The `pytest` plugin is registered via `pyproject.toml` entry points, allowing `pytest` to discover and load it automatically when the package is installed [pyproject.toml:66-67](). The plugin provides five core fixtures that enable PM Agent patterns in tests and automatically applies markers based on directory structure [CLAUDE.md:114-125]().

**Sources**: [pyproject.toml:65-67](), [CLAUDE.md:114-125](), [pyproject.toml:108-117]()

---

## PM Agent Patterns

### Three-Phase Development Lifecycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Pre as ConfidenceChecker<br/>(pm_agent/confidence.py)
    participant Impl as Implementation
    participant Post as SelfCheckProtocol<br/>(pm_agent/self_check.py)
    participant Learn as ReflexionPattern<br/>(pm_agent/reflexion.py)
    
    Dev->>Pre: assess(context)
    Pre->>Pre: _no_duplicates() 25%<br/>_architecture_compliant() 25%<br/>_has_official_docs() 20%<br/>_has_oss_reference() 15%<br/>_root_cause_identified() 15%
    Pre-->>Dev: confidence_score (0.0-1.0)
    
    alt confidence >= 0.9
        Dev->>Impl: ✅ Proceed with implementation
    else confidence 0.7-0.89
        Dev->>Dev: ⚠️ Present alternatives, continue investigation
    else confidence < 0.7
        Dev->>Dev: ❌ STOP - Ask questions first
    end
    
    Impl->>Post: validate(implementation)
    Post->>Post: Q1: Tests passing?<br/>Q2: Requirements met?<br/>Q3: No assumptions?<br/>Q4: Evidence provided?
    Post-->>Dev: (passed, issues)
    
    alt validation failed
        Post->>Learn: record_error(pattern)
        Learn->>Learn: persist to reflexion.jsonl
        Learn-->>Impl: Suggest fix from patterns
    end
```

**Analysis**: The PM Agent implements a three-phase lifecycle: (1) Pre-execution confidence checking via `ConfidenceChecker` with weighted 5-point assessment [PLANNING.md:96-102](); (2) Post-execution validation via `SelfCheckProtocol` using "The Four Questions" [PLANNING.md:136-143](); (3) Cross-session learning via `ReflexionPattern` that records failures to prevent recurrence [PLANNING.md:18-19]().

**Sources**: [CLAUDE.md:126-140](), [PLANNING.md:94-102](), [KNOWLEDGE.md:13-54]()

---

## Execution Framework

### Parallel Execution: Wave-Checkpoint-Wave Pattern

The execution engine in `src/superclaude/execution/parallel.py` implements a Wave-Checkpoint-Wave pattern, achieving a documented 3.5x speedup over sequential execution [CLAUDE.md:140-146]().

*   **Wave 1**: Independent operations (e.g., reading multiple files) executed in parallel.
*   **Checkpoint**: Sequential analysis requiring context from all Wave 1 results.
*   **Wave 2**: Independent modifications (e.g., editing multiple files) executed in parallel.

**Sources**: [CLAUDE.md:140-146](), [PLANNING.md:103-124](), [KNOWLEDGE.md:65-96]()

---

## Distribution Model

### Dual-Package Strategy

SuperClaude maintains parity between Python and Node.js ecosystems to ensure availability for all Claude Code users.

| Ecosystem | Package Name | Version | Role |
|-----------|--------------|---------|------|
| **Python** | `superclaude` | 4.3.0 | Core logic, `pytest` plugin, CLI [pyproject.toml:6-7]() |
| **Node.js** | `@bifrost_inc/superclaude` | 4.3.0 | Wrapper for installation and updates [package.json:2-3]() |

The `package.json` includes a `postinstall` script that triggers `node ./bin/install.js` to handle the underlying Python environment setup [package.json:6]().

**Sources**: [pyproject.toml:1-15](), [package.json:1-52](), [VERSION:1]()

---

## Command-Line Interface

The `superclaude` CLI (defined in `src/superclaude/cli/main.py`) serves as the primary management interface [pyproject.toml:63]().

| Command | Description |
|---------|-------------|
| `superclaude install` | Installs all 30 slash commands, 20 agents, and 7 modes to `~/.claude/` [README.md:125-126]() |
| `superclaude doctor` | Runs health check diagnostics on the installation [README.md:135]() |
| `superclaude mcp` | Interactive installer for MCP servers like Tavily and Context7 [README.md:128-131]() |

**Sources**: [pyproject.toml:62-63](), [CLAUDE.md:45](), [README.md:120-136]()

---

## Documentation Roadmap

*   **Getting Started**: Installation and quick start guides.
*   **User Guide**: Reference for slash commands, agents, and modes.
*   **System Architecture**: Deep dives into PM Agent patterns and execution engine.
*   **Development Guide**: Instructions for extending the framework.
*   **Reference**: Configuration schemas and memory formats.

**Sources**: [README.md:94-108](), [PLANNING.md:65-71](), [CLAUDE.md:58-64]()

---

