# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

</details>



**Purpose**: This page guides you through installing SuperClaude Framework and performing initial setup. For detailed installation instructions and troubleshooting, see [Installation Guide](#2.1). For a hands-on walkthrough of basic usage, see [Quick Start Tutorial](#2.2).

---

## Overview

SuperClaude Framework v4.3.0 is a Python package that provides:
- **30 slash commands** installed to `~/.claude/commands/sc/` [CHANGELOG.md:57-57]()
- **20 specialized agents** deployed to `~/.claude/agents/` [CHANGELOG.md:12-12]()
- **7 behavioral modes** for workflow orchestration [CHANGELOG.md:32-32]()
- **Pytest plugin** auto-loaded via entry points [pyproject.toml:41-42]()
- **SHA-256 integrity verification** for secure component downloads [CHANGELOG.md:13-13]()

The framework transforms Claude Code into a structured development platform through behavioral instruction injection and component orchestration.

**Sources**: [CHANGELOG.md:10-35](), [CONTRIBUTING.md:1-8]()

---

## Prerequisites

### Required

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| **Python** | 3.10+ | Package runtime |
| **pipx** or **pip** | Latest | Installation tool |
| **Claude Code** | Latest | IDE integration [CHANGELOG.md:106-106]() |

### Recommended

| Component | Purpose | Installation |
|-----------|---------|--------------|
| **UV** | Fast Python package manager | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **Docker** | AIRIS MCP Gateway (optional) | [CHANGELOG.md:38-41]() |

**Sources**: [CHANGELOG.md:38-41](), [CHANGELOG.md:102-106](), [SECURITY.md:41-45]()

---

## Installation Methods

SuperClaude offers three primary installation methods. Choose based on your use case:

### Natural Language to Code Entity Space: Installation Flow
```mermaid
graph TB
    Start["Choose Installation Method"]
    
    Start --> Option1["Standard Usage"]
    Start --> Option2["Development/Source"]
    Start --> Option3["Node.js Ecosystem"]
    
    Option1 --> Pipx["pipx install superclaude"]
    Option2 --> Git["git clone + ./install.sh"]
    Option3 --> NPM["npm install -g @bifrost_inc/superclaude"]
    
    Pipx --> Verify["superclaude doctor"]
    Git --> Verify
    NPM --> Verify
    
    Verify --> InstallCmds["superclaude install"]
    InstallCmds --> MCPOptional["superclaude mcp (optional)"]
    
    subgraph "Code Entities Impacted"
        PipxNode["pyproject.toml"]
        GitNode["install.sh"]
        NPMNode["package.json"]
        InstallNode["src/superclaude/cli/commands/install.py"]
        DoctorNode["src/superclaude/cli/doctor.py"]
    end
    
    Pipx -.-> PipxNode
    Git -.-> GitNode
    NPM -.-> NPMNode
    InstallCmds -.-> InstallNode
    Verify -.-> DoctorNode
```
**Sources**: [CHANGELOG.md:58-59](), [CHANGELOG.md:117-124](), [package.json:1-20]()

### Option 1: pipx (Recommended)
Pipx installs Python CLI tools in isolated environments.
```bash
pipx install superclaude
superclaude install
```
For details, see [Installation Guide](#2.1).

### Option 2: npm (Node.js Wrapper)
The npm package wraps the Python package, managing the installation automatically via a postinstall script. [package.json:18-20]()
```bash
npm install -g @bifrost_inc/superclaude
```
For details, see [Installation Guide](#2.1).

### Option 3: From Source (Development)
Install from Git repository for development work using the provided bootstrap script. [CHANGELOG.md:58-58]()
```bash
git clone https://github.com/SuperClaude-Org/SuperClaude_Framework.git
cd SuperClaude_Framework
./install.sh
```
For details, see [Installation Guide](#2.1).

---

## Post-Installation Structure

After installation, SuperClaude components are distributed across several locations.

### Code Entity Mapping: Framework Distribution
```mermaid
graph LR
    subgraph "User Home (~/)"
        ClaudeDir[".claude/"]
        ClaudeDir --> Cmds["commands/sc/*.md"]
        ClaudeDir --> Agnts["agents/*.md"]
        ClaudeDir --> Modes["modes/*.md"]
    end
    
    subgraph "Python Package (src/superclaude/)"
        Core["core/"]
        PM["pm_agent/"]
        CLI["cli/"]
        Hooks["hooks/"]
    end
    
    subgraph "Memory (docs/memory/)"
        Reflexion["reflexion.jsonl"]
        Patterns["patterns_learned.jsonl"]
    end

    CLI -- "installs to" --> ClaudeDir
    PM -- "reads/writes" --> Reflexion
    Core -- "orchestrates" --> Agnts
```
**Sources**: [CHANGELOG.md:12-12](), [CHANGELOG.md:33-33](), [CHANGELOG.md:57-57]()

### Component Locations

| Location | Contents | Purpose |
|----------|----------|---------|
| `~/.claude/commands/sc/` | 30 `.md` files | Slash command definitions [CHANGELOG.md:57-57]() |
| `~/.claude/agents/` | 20 agent files | Specialized domain agents [CHANGELOG.md:12-12]() |
| `src/superclaude/pm_agent/` | Python modules | Quality patterns (Confidence, Self-Check) [CHANGELOG.md:20-20]() |
| `docs/memory/` | `.jsonl` files | Cross-session learning [CHANGELOG.md:23-23]() |

---

## Verification Steps

### 1. Health Check
The `superclaude doctor` utility verifies the integrity of the installation. [CHANGELOG.md:126-126]()
```bash
superclaude doctor
```

### 2. Version Sync
Ensure all components are synchronized to the current version (v4.3.0). [CHANGELOG.md:10-10]()
```bash
superclaude --version
```

### 3. Command Discovery
Verify that slash commands are visible to Claude Code.
```bash
ls ~/.claude/commands/sc/
```

For details on verifying your setup, see [Quick Start Tutorial](#2.2).

---

## Optional: MCP Server Setup

MCP (Model Context Protocol) servers provide enhanced capabilities like web search and documentation lookup.

### AIRIS MCP Gateway
The recommended option is the **AIRIS MCP Gateway**, which provides a unified SSE endpoint at `localhost:9400` and supports 60+ tools with 98% token reduction through HOT/COLD tool management. [CHANGELOG.md:38-41]()

### Individual Servers
Users without Docker can install individual servers:
- **Tavily**: Web search [CHANGELOG.md:60-60]()
- **Context7**: Documentation lookup
- **Chrome DevTools**: Browser debugging [CHANGELOG.md:61-61]()

For details, see [MCP Server Integration](#3.4).

---

## Next Steps

1. **Basic Usage**: Walk through the [Quick Start Tutorial](#2.2) to learn your first `/sc:` commands.
2. **Command Reference**: Browse the [Slash Commands Reference](#3.1) for a full list of capabilities.
3. **Quality Patterns**: Understand how the PM Agent ensures workflow quality in [PM Agent and Workflow Quality](#3.5).

**Sources**: [CHANGELOG.md:1-130](), [CONTRIBUTING.md:134-140]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/quick-check.yml](.github/workflows/quick-check.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/Development/pm-agent-integration.md](docs/Development/pm-agent-integration.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [install.sh](install.sh)
- [plugins/superclaude/scripts/clean_command_names.py](plugins/superclaude/scripts/clean_command_names.py)
- [scripts/ab_test_workflows.py](scripts/ab_test_workflows.py)
- [scripts/analyze_workflow_metrics.py](scripts/analyze_workflow_metrics.py)
- [scripts/build_superclaude_plugin.py](scripts/build_superclaude_plugin.py)
- [setup.py](setup.py)
- [src/superclaude/scripts/clean_command_names.py](src/superclaude/scripts/clean_command_names.py)

</details>



## Purpose and Scope

This document provides comprehensive installation instructions for SuperClaude Framework v4.3.0, including prerequisite verification, package installation via multiple distribution channels, command deployment, and MCP server configuration. SuperClaude enhances Claude Code by injecting behavioral context through markdown-based instructions and specialized agents.

**Coverage**: System prerequisites, PyPI/NPM installation, command installation, pytest plugin verification, MCP server setup, and the `install.sh` bootstrap script.

**Sources**: [docs/getting-started/installation.md:3-11](), [docs/getting-started/quick-start.md:5-13](), [install.sh:1-12]()

---

## Prerequisites

### System Requirements

| Requirement | Minimum Version | Verification Command |
|------------|-----------------|---------------------|
| **Python** | 3.10+ | `python3 --version` |
| **Claude Code** | Latest | `claude --version` |
| **pip** | Latest | `pip --version` |
| **Node.js** (Optional) | 18+ | `node --version` |
| **UV** (Recommended) | Latest | `uv --version` |

### Installing Missing Prerequisites

**UV Package Manager** (Recommended for speed and reliability):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Claude Code**:
```bash
npm install -g @anthropic-ai/claude-code
```

**Sources**: [docs/getting-started/installation.md:42-75](), [install.sh:96-116](), [install.sh:130-141]()

---

## Installation Method Overview

SuperClaude utilizes a dual distribution strategy, allowing installation via Python (pip/pipx) or Node.js (npm).

### Installation Flow Architecture

```mermaid
graph TB
    User["Developer"]
    
    subgraph "Distribution_Channels"
        PyPI["PyPI: SuperClaude"]
        NPM["NPM: @bifrost_inc/superclaude"]
        Source["GitHub: Source Code"]
    end
    
    subgraph "Installation_Tools"
        Pipx["pipx install"]
        NPMInstall["npm install -g"]
        Bootstrap["install.sh"]
    end
    
    subgraph "Core_Entities"
        Package["Python Package<br/>src/superclaude/"]
        CLI["CLI Tool<br/>superclaude command"]
        Commands["Slash Commands<br/>~/.claude/commands/sc/"]
        Plugin["Pytest Plugin<br/>pytest_plugin.py"]
    end
    
    User --> Pipx
    User --> NPMInstall
    User --> Bootstrap
    
    Pipx --> PyPI
    NPMInstall --> NPM
    Bootstrap --> Source
    
    PyPI --> Package
    NPM --> Package
    Source --> Package
    
    Package --> CLI
    Package --> Plugin
    CLI -->|"superclaude install"| Commands
```

**Sources**: [docs/getting-started/installation.md:25-38](), [docs/getting-started/installation.md:92-200](), [pyproject.toml:25-30]()

---

## Method 1: pipx (Recommended)

Installing via `pipx` ensures that SuperClaude and its dependencies are isolated from your global Python environment.

1. **Install the package**:
   ```bash
   pipx install SuperClaude
   ```

2. **Initialize the framework**:
   ```bash
   SuperClaude install
   ```
   This command deploys the 30 slash commands to `~/.claude/commands/sc/` and sets up the necessary profile configurations.

**Sources**: [docs/getting-started/installation.md:100-134](), [install.sh:200-218]()

---

## Method 2: NPM (Node.js Developers)

For developers already using the Node ecosystem, SuperClaude provides a global wrapper.

1. **Install globally**:
   ```bash
   npm install -g @bifrost_inc/superclaude
   ```

2. **Run the installer**:
   ```bash
   superclaude install
   ```
   The NPM package includes a `bin/postinstall.js` script that handles the underlying Python dependency management.

**Sources**: [docs/getting-started/installation.md:170-199](), [package.json:10-20]()

---

## Method 3: Installation from Source

For contributors or users requiring the absolute latest features, installation from the repository is supported via a bootstrap script.

### Source Installation Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant S as install.sh
    participant UV as UV Manager
    participant SC as SuperClaude CLI
    participant FS as File System (~/.claude)

    U->>S: ./install.sh
    S->>S: check_python()
    S->>S: check_uv()
    S->>UV: uv pip install -e ".[dev]"
    Note over UV: Installs in editable mode
    S->>SC: superclaude install
    SC->>FS: Create ~/.claude/commands/sc/
    SC->>FS: Copy 30 .md command files
    S->>SC: superclaude doctor
    SC-->>U: Health Check Report
```

1. **Clone the repository**:
   ```bash
   git clone https://github.com/SuperClaude-Org/SuperClaude_Framework.git
   cd SuperClaude_Framework
   ```

2. **Run the bootstrap script**:
   ```bash
   chmod +x install.sh
   ./install.sh
   ```
   The `install.sh` script performs prerequisite checks, installs the package in editable mode using `uv`, and executes `superclaude install` to deploy assets.

**Sources**: [install.sh:1-20](), [install.sh:177-198](), [docs/getting-started/installation.md:201-238]()

---

## Command Deployment Details

The `superclaude install` command is responsible for moving behavioral context files from the package into the Claude Code configuration directory.

| Component | Target Location | Purpose |
|-----------|-----------------|---------|
| **Slash Commands** | `~/.claude/commands/sc/` | Defines `/sc:` triggers (30 files) |
| **Specialist Agents** | `~/.claude/agents/` | Domain-specific instructions (20 agents) |
| **Settings** | `~/.claude/claude-code-settings.json` | MCP and environment config |
| **Main Entry** | `~/.claude/CLAUDE.md` | Root context loader |

**Sources**: [docs/getting-started/installation.md:289-301](), [install.sh:200-218](), [src/superclaude/scripts/clean_command_names.py:139-147]()

---

## MCP Server Setup

SuperClaude supports integration with Model Context Protocol (MCP) servers to provide external capabilities like web search (Tavily) or advanced memory (Serena).

### Configuration via CLI

Use the built-in MCP manager to configure servers:

```bash
# Interactive setup
superclaude mcp

# Install specific servers
superclaude mcp --servers tavily --servers serena
```

### AIRIS Gateway Integration
For complex setups, the framework recommends the **AIRIS Gateway**, which runs as a Docker container to aggregate multiple MCP sources.

**Sources**: [docs/getting-started/quick-start.md:181-193](), [docs/Development/pm-agent-integration.md:257-276]()

---

## Verification and Diagnostics

After installation, verify the system health using the `doctor` utility.

1. **Run Health Check**:
   ```bash
   superclaude doctor --verbose
   ```
   This verifies package integrity, command presence, and environment variables.

2. **Verify Pytest Plugin**:
   ```bash
   pytest --trace-config 2>&1 | grep -q "superclaude"
   ```
   The framework registers as a `pytest11` entry point, providing fixtures like `confidence_checker` and `self_check_protocol`.

**Sources**: [install.sh:220-234](), [.github/workflows/quick-check.yml:43-45](), [.github/workflows/test.yml:116-123]()

---

## Troubleshooting

| Symptom | Cause | Solution |
|---------|-------|----------|
| `superclaude: command not found` | PATH issue | Run `pipx ensurepath` or add `~/.local/bin` to PATH. |
| `/sc:` commands not appearing | Installation incomplete | Run `superclaude install --force`. |
| Pytest fixtures missing | Plugin not loaded | Ensure `superclaude` is installed in the same venv as `pytest`. |

**Sources**: [docs/getting-started/installation.md:304-319](), [install.sh:156-165]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/Development/pm-agent-integration.md](docs/Development/pm-agent-integration.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/user-guide/commands.md](docs/user-guide/commands.md)

</details>



## Purpose and Scope

This tutorial walks through basic usage of the SuperClaude Framework after installation. It covers the transition from initial setup to executing core workflows using the `/sc:` command namespace, specialized agents, and the PM Agent quality patterns.

**Prerequisites**: Completed installation via `pipx`, `pip`, or `npm` as described in [Installation Guide](#2.1).

**What's Covered**:
*   Verifying the installation and environment.
*   Using the `/sc:` slash command system (30 commands).
*   Understanding the PM Agent's "Confidence-First" execution model.
*   Basic workflows: Research, Indexing, and Implementation.

---

## Post-Installation Verification

Before starting your first session, verify that the framework components are correctly deployed to your local environment.

### Verification Steps

```bash
# 1. Verify CLI availability
SuperClaude --version
# Expected: SuperClaude 4.3.0

# 2. Check installed components
SuperClaude install --list-components
# Expected: core, mcp, modes, agents, commands, skills, hooks

# 3. Verify filesystem deployment
ls ~/.claude/commands/sc/ | wc -l
# Expected: 30 (slash command definitions)

ls ~/.claude/agents/ | wc -l
# Expected: 20 (specialized agent definitions)
```

### CLI Architecture and Command Flow

The SuperClaude CLI acts as the bootstrap mechanism, deploying behavioral instructions into the directory where Claude Code looks for context.

```mermaid
graph TB
    subgraph "User Environment"
        Terminal["Terminal / Shell"]
        ClaudeCode["Claude Code CLI"]
    end

    subgraph "SuperClaude CLI (Python/NPM)"
        Main["main.py / cli.js"]
        InstallCmd["'install' command"]
        McpCmd["'mcp' command"]
    end

    subgraph "Claude Context Space"
        ConfigDir["~/.claude/"]
        CommandsDir["~/.claude/commands/sc/"]
        AgentsDir["~/.claude/agents/"]
        Settings["claude-code-settings.json"]
    end

    Terminal -->|"SuperClaude install"| InstallCmd
    InstallCmd -->|"Deploy 30 .md files"| CommandsDir
    InstallCmd -->|"Deploy 20 .md files"| AgentsDir
    
    Terminal -->|"SuperClaude mcp"| McpCmd
    McpCmd -->|"Configure Servers"| Settings

    ClaudeCode -->|"Reads context on start"| ConfigDir
    ClaudeCode -->|"Executes /sc: triggers"| CommandsDir
```

**Sources**: [src/superclaude/cli/main.py:63-203](), [CHANGELOG.md:10-16](), [docs/getting-started/installation.md:268-300]()

---

## Core Concepts: The PM Agent

SuperClaude is built around the **PM Agent** (Project Manager Agent). Unlike standard Claude Code, SuperClaude enforces a systematic development lifecycle using three core quality patterns implemented in the `pm_agent` module.

### The Systematic Execution Flow

When you run a command like `/sc:implement`, the framework follows this data flow to ensure quality and prevent hallucinations.

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant Claude as "Claude Code (with SC Context)"
    participant Conf as "ConfidenceChecker<br/>(confidence.py)"
    participant Exec as "Execution Engine"
    participant Self as "SelfCheckProtocol<br/>(self_check.py)"
    participant Mem as "ReflexionMemory<br/>(reflexion.jsonl)"

    User->>Claude: /sc:implement "feature X"
    
    Note over Claude,Conf: [PHASE 1: CONFIDENCE]
    Claude->>Conf: assess_task(context, requirements)
    Conf->>Conf: Check duplicates & architecture
    Conf-->>Claude: confidence_score (0.0 - 1.0)
    
    alt score < 0.7
        Claude-->>User: "Insufficient Context - Need Clarification"
    else score >= 0.9
        Note over Claude,Exec: [PHASE 2: EXECUTION]
        Claude->>Exec: perform_task()
        Exec-->>Claude: task_result
        
        Note over Claude,Self: [PHASE 3: VALIDATION]
        Claude->>Self: validate_result(task_result)
        Self->>Self: Verify Tests & Requirements
        
        alt validation fails
            Self->>Mem: record_failure(error_pattern)
            Claude-->>User: "Self-Correction Required"
        else validation passes
            Claude-->>User: "Task Complete (Verified)"
        end
    end
```

**Sources**: [src/superclaude/pm_agent/confidence.py:20-40](), [src/superclaude/pm_agent/self_check.py:20-40](), [docs/user-guide/commands.md:104-110](), [docs/Development/pm-agent-integration.md:26-41]()

---

## Basic Command Usage

SuperClaude adds 30 slash commands to the `/sc:` namespace. These are primarily located in `~/.claude/commands/sc/`.

### 1. Research and Discovery
Use `/sc:research` to perform deep web analysis using the Tavily MCP server.

*   **Command**: `/sc:research "topic"`
*   **Behavior**: Claude uses a multi-hop search strategy to synthesize information, avoiding surface-level summaries.
*   **Output**: A structured report in `claudedocs/research_[topic].md`.

### 2. Repository Indexing
The `/sc:index-repo` command is essential for large projects. It creates a compact map of the codebase to save tokens.

*   **Command**: `/sc:index-repo`
*   **Implementation**: Scans the project structure and entry points, generating a `PROJECT_INDEX.md`.
*   **Benefit**: Reduces context overhead by up to 94% compared to reading all files.

### 3. Feature Implementation
The `/sc:implement` command uses the full PM Agent stack.

*   **Command**: `/sc:implement "description"`
*   **Data Flow**:
    1.  **Plan**: Generates a hypothesis and implementation roadmap.
    2.  **Do**: Writes code and tests.
    3.  **Check**: Runs the `SelfCheckProtocol` to verify the code against requirements.
    4.  **Act**: Updates `CLAUDE.md` and persists learned patterns.

**Sources**: [docs/user-guide/commands.md:142-175](), [docs/getting-started/quick-start.md:209-252](), [docs/Development/pm-agent-integration.md:163-198]()

---

## Using Specialized Agents

Beyond slash commands, SuperClaude provides 20 specialized domain agents. You activate them by name (e.g., `@agent-architect`).

| Agent Name | Domain Expertise | Primary Use Case |
|:---|:---|:---|
| `@agent-architect` | System Design | API design, database schemas, component boundaries |
| `@agent-security` | Security | Vulnerability scanning, auth flow review, penetration testing |
| `@agent-frontend` | UI/UX | React/Vue components, CSS, accessibility, Magic MCP integration |
| `@agent-backend` | Logic/API | Business logic, database optimization, Sequential MCP |
| `@agent-qa` | Testing | E2E test scenarios, Playwright integration, edge case discovery |

**Example Interaction**:
```text
User: @agent-security "Review the login flow in src/auth.py for potential SQL injection"
```

**Sources**: [docs/getting-started/quick-start.md:151-163](), [docs/user-guide/commands.md:96-97](), [CHANGELOG.md:12-12]()

---

## Session Lifecycle Management

SuperClaude is designed for persistence across multiple sessions.

### Starting a Session
Run `/sc:load src/` or `/sc:pm` at the start of a session.
*   The framework reads `pm_context` from memory (via Serena MCP if available).
*   It generates a **User Report** covering:
    *   **Previous**: What was done last time.
    *   **Progress**: Current status.
    *   **Current**: Planned actions for this session.
    *   **Issues**: Blockers.

### Ending a Session
Run `/sc:save "checkpoint-name"`.
*   Saves the current state, `next_actions`, and `pm_context`.
*   Ensures the next session can resume exactly where you left off.

**Sources**: [docs/Development/pm-agent-integration.md:111-140](), [docs/user-guide/commands.md:90-91]()

---

## Summary Table: Quick Start Commands

| Task | Command | Result |
|:---|:---|:---|
| **Discovery** | `/sc:brainstorm "idea"` | Interactive requirements clarification |
| **Indexing** | `/sc:index-repo` | Creates `PROJECT_INDEX.md` for token efficiency |
| **Research** | `/sc:research "topic"` | Deep web research with source citations |
| **Planning** | `/sc:workflow "task"` | Generates a roadmap and implementation plan |
| **Building** | `/sc:implement "feature"` | Systematic code generation with self-checks |
| **Testing** | `/sc:test` | Automated test generation and execution |
| **Help** | `/sc:help` | Lists all 30 commands and usage flags |

**Sources**: [docs/getting-started/quick-start.md:209-252](), [docs/user-guide/commands.md:140-180](), [CHANGELOG.md:57-59]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [KNOWLEDGE.md](KNOWLEDGE.md)
- [PLANNING.md](PLANNING.md)
- [README-ja.md](README-ja.md)
- [README-kr.md](README-kr.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [TASK.md](TASK.md)

</details>



## Purpose and Scope

This document provides comprehensive guidance for using the SuperClaude Framework to enhance AI-assisted development in Claude Code. It covers the fundamental concepts, core components, and typical usage patterns needed to effectively leverage SuperClaude's capabilities.

**What this guide covers:**
- Core framework concepts and components
- Basic usage workflows and patterns
- How the different subsystems work together
- Practical examples and decision guidance

**For detailed references, see:**
- Installation and setup: [Installation Guide](#2.1)
- Complete command documentation: [Slash Commands Reference](#3.1)
- Domain expert agents: [Specialized Agents System](#3.2)
- Execution modes: [Behavioral Modes](#3.3)
- External tool integration: [MCP Server Integration](#3.4)
- Quality assurance patterns: [PM Agent and Workflow Quality](#3.5)
- Learning mechanisms: [Memory and Learning Systems](#3.6)
- Test integration: [Testing with SuperClaude](#3.7)
- Advanced workflows: [Advanced Patterns](#3.8)

---

## Core Concepts

SuperClaude Framework transforms Claude Code into a structured development platform through three primary mechanisms:

### Meta-Programming Configuration

SuperClaude operates as a **behavioral instruction injection system** that guides Claude Code through:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Python Package** | `src/superclaude/` | Core library with pytest plugin, PM Agent patterns, execution framework [CLAUDE.md:40-52]() |
| **CLI Tools** | `superclaude` command | Installation, health checks, MCP management [CLAUDE.md:77-110]() |
| **Slash Commands** | `~/.claude/commands/sc/` | 30 user-facing commands for development workflows [README.md:138-144]() |
| **Specialized Agents** | `~/.claude/agents/` | 20 domain-specialist agents (e.g., `@pm-agent`) [CHANGELOG.md:12-12]() |
| **Pytest Plugin** | Auto-loaded via entry points | Test fixtures, markers, PM Agent integration [CLAUDE.md:114-124]() |

### Quality Assurance Through PM Agent

The PM Agent system provides three critical patterns that prevent common AI development issues:

1. **Pre-execution confidence checking** - Assess readiness before implementing (prevents wrong-direction work) [PLANNING.md:94-102]()
2. **Post-execution validation** - Verify implementation quality with evidence (prevents hallucinations) [PLANNING.md:135-153]()
3. **Cross-session learning** - Record and prevent error patterns via `ReflexionPattern` [PLANNING.md:19-19]()

### Intelligent Execution

SuperClaude enhances execution through:

- **Parallel execution patterns** - Wave→Checkpoint→Wave for 3.5x speedup [PLANNING.md:103-115]()
- **Token efficiency** - Progressive context loading and budget management [PLANNING.md:125-133]()
- **MCP server integration** - Optional 2-3x performance improvements via servers like Serena and Sequential [README.md:168-181]()

**Sources:** [README.md:82-88](), [CLAUDE.md:1-290](), [PLANNING.md:1-220]()

---

## Framework Architecture Overview

```mermaid
graph TB
    subgraph "User Interface"
        User["Developer"]
        Claude["Claude Code CLI"]
    end
    
    subgraph "SuperClaude Package"
        CLI["CLI Tool<br/>superclaude"]
        Commands["30 Slash Commands<br/>~/.claude/commands/sc/"]
        Agents["20 Specialist Agents<br/>~/.claude/agents/"]
        
        subgraph "Core Library src/superclaude/"
            PytestPlugin["pytest_plugin.py<br/>Auto-loaded"]
            
            subgraph "pm_agent/"
                Confidence["confidence.py<br/>ConfidenceChecker"]
                SelfCheck["self_check.py<br/>SelfCheckProtocol"]
                Reflexion["reflexion.py<br/>ReflexionPattern"]
                TokenBudget["token_budget.py<br/>TokenBudgetManager"]
            end
            
            subgraph "execution/"
                Parallel["parallel.py<br/>Wave-Checkpoint-Wave"]
                Reflection["reflection.py<br/>Meta-reasoning"]
                SelfCorrection["self_correction.py<br/>Error recovery"]
            end
            
            subgraph "cli/"
                Main["main.py"]
                Doctor["doctor.py"]
                InstallCmds["install_commands.py"]
                InstallMCP["install_mcp.py"]
            end
        end
    end
    
    subgraph "External Enhancements (Optional)"
        MCP["MCP Servers<br/>Tavily, Context7<br/>Sequential, Serena"]
    end
    
    User -->|uses| Claude
    Claude -->|executes| Commands
    Claude -->|calls| Agents
    User -->|installs| CLI
    CLI -->|manages| Commands
    CLI -->|deploys| Agents
    CLI -->|configures| MCP
    
    Commands -->|orchestrates| Confidence
    Commands -->|orchestrates| SelfCheck
    Commands -->|orchestrates| Reflexion
    Commands -->|uses| Parallel
    
    PytestPlugin -->|provides fixtures| Confidence
    PytestPlugin -->|provides fixtures| SelfCheck
    PytestPlugin -->|provides fixtures| Reflexion
    PytestPlugin -->|provides fixtures| TokenBudget
    
    Commands -.->|enhanced by| MCP
```

**Analysis:** This diagram maps the SuperClaude architecture to actual code entities. The framework consists of a Python package (`src/superclaude/`) containing the pytest plugin, PM Agent patterns (`ConfidenceChecker`, `SelfCheckProtocol`, `ReflexionPattern`, `TokenBudgetManager`), execution framework (`parallel.py`, `reflection.py`, `self_correction.py`), and CLI tools. Users interact through 30 slash commands and 20 specialist agents installed to the user's home directory (`~/.claude/`), which orchestrate the core Python patterns.

**Sources:** [README.md:70-118](), [CLAUDE.md:19-76](), [PLANNING.md:24-71](), [CHANGELOG.md:12-12]()

---

## Basic Usage Workflow

### Initial Setup Verification

After installation, verify the framework is properly configured:

```bash
# Check installation status and health
superclaude doctor

# List installed commands and components
superclaude install --list

# Verify pytest plugin registration
uv run pytest --trace-config 2>&1 | grep superclaude
```

The `superclaude doctor` command performs diagnostics on the environment, including Python package installation, plugin registration, and command deployment [CLAUDE.md:96-96]().

**Sources:** [CLAUDE.md:77-97](), [src/superclaude/cli/doctor.py]()

### Typical Development Session

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Claude as Claude Code
    participant Cmd as Slash Command (/sc:*)
    participant PMAgent as PM Agent (Python)
    participant Exec as Execution Engine
    participant MCP as MCP Servers
    
    Dev->>Claude: Start task
    Dev->>Cmd: /sc:brainstorm feature
    Cmd->>Claude: Activate brainstorming mode
    Claude-->>Dev: Requirements clarification
    
    Dev->>Cmd: /sc:implement feature
    Cmd->>PMAgent: ConfidenceChecker.assess(context)
    PMAgent-->>Cmd: confidence_score (0.0 - 1.0)
    
    alt confidence >= 0.9
        Cmd->>Exec: ParallelExecutor.execute()
        Exec->>MCP: Optimize context (HOT/COLD)
        MCP-->>Exec: Filtered Data
        Exec-->>Cmd: Implementation complete
    else confidence < 0.7
        Cmd-->>Dev: ❌ STOP - Need more info/research
        Dev->>Cmd: /sc:research to gain info
    end
    
    Cmd->>PMAgent: SelfCheckProtocol.validate()
    PMAgent-->>Cmd: (passed, issues)
    
    alt validation failed
        Cmd->>PMAgent: ReflexionPattern.record_error()
        Cmd->>Exec: SelfCorrectionEngine.correct()
        Exec-->>Dev: ⚠️ Corrected implementation
    end
```

**Analysis:** This sequence shows the interplay between Natural Language slash commands and the Python Code Space. The `ConfidenceChecker` (from `src/superclaude/pm_agent/confidence.py`) performs pre-execution assessment [PLANNING.md:94-102](). Post-execution, the `SelfCheckProtocol` (from `src/superclaude/pm_agent/self_check.py`) enforces "The Four Questions" [PLANNING.md:135-143](). Failures trigger the `ReflexionPattern` (from `src/superclaude/pm_agent/reflexion.py`) to prevent regression in future sessions [PLANNING.md:19-19]().

**Sources:** [README.md:138-144](), [CLAUDE.md:126-153](), [KNOWLEDGE.md:13-62]()

---

## Component Overview

### Slash Commands (`~/.claude/commands/sc/`)

SuperClaude provides 30 slash commands organized by development lifecycle phase [README.md:71-78]():

| Category | Key Commands | Purpose |
|----------|--------------|---------|
| **Planning** | `/sc:brainstorm`, `/sc:design` | Requirements and architecture |
| **Execution** | `/sc:implement`, `/sc:build` | Code generation and construction |
| **Quality** | `/sc:test`, `/sc:analyze`, `/sc:pm` | Testing, quality gates, and project management |
| **Research** | `/sc:research` | Deep web research (enhanced by Tavily) |
| **Utilities** | `/sc:help`, `/sc:recommend` | Documentation and discovery |

**For complete command reference, see [Slash Commands Reference](#3.1).**

**Sources:** [README.md:138-144](), [CLAUDE.md:147-153]()

### PM Agent Patterns (`src/superclaude/pm_agent/`)

#### ConfidenceChecker (`confidence.py`)

Pre-execution assessment using 5 weighted checks [KNOWLEDGE.md:14-32]():
- **Duplicate check**: No existing implementation found.
- **Architecture check**: Complies with tech stack (reads `CLAUDE.md`).
- **Documentation check**: Official docs verified (via Context7).
- **OSS reference check**: Working implementations found.
- **Root cause check**: Problem properly identified.

**Sources:** [PLANNING.md:94-102](), [KNOWLEDGE.md:14-32]()

#### SelfCheckProtocol (`self_check.py`)

Post-execution validation using **The Four Questions** [KNOWLEDGE.md:35-62]():
1. Are all tests passing? (Requires actual output)
2. Are all requirements met? (List each item)
3. No assumptions without verification? (Show documentation)
4. Is there evidence? (Test results, code changes)

**Sources:** [PLANNING.md:135-153](), [KNOWLEDGE.md:35-62]()

#### ReflexionPattern (`reflexion.py`)

Cross-session error learning. Records errors to `reflexion.jsonl` and optionally integrates with **Mindbase MCP** for semantic search across sessions [TASK.md:139-160]().

**Sources:** [PLANNING.md:19-19](), [CHANGELOG.md:23-23]()

### Execution Framework (`src/superclaude/execution/`)

#### Parallel Execution (`parallel.py`)

Uses a **Wave → Checkpoint → Wave** pattern to achieve 3.5x speedup [PLANNING.md:103-115]():
- **Wave 1**: Parallel reads (e.g., read 5 files simultaneously).
- **Checkpoint**: Sequential analysis of gathered data.
- **Wave 2**: Parallel edits (e.g., apply transformations to 5 files).

**Sources:** [PLANNING.md:103-124](), [KNOWLEDGE.md:65-96]()

---

## Common Usage Patterns

### Pattern 1: Starting a New Feature
1. Run `/sc:brainstorm "feature description"` to clarify requirements.
2. Run `/sc:design` to establish architecture.
3. Use `/sc:implement` which triggers the `ConfidenceChecker`.
4. If confidence is low, run `/sc:research` to fill knowledge gaps.

### Pattern 2: Debugging and Learning
1. Use `/sc:troubleshoot` to identify the root cause.
2. Implement the fix.
3. `SelfCheckProtocol` verifies the fix with test evidence.
4. `ReflexionPattern` records the error to prevent recurrence [PLANNING.md:19-19]().

---

## Testing with SuperClaude

SuperClaude provides a comprehensive `pytest` plugin (`src/superclaude/pytest_plugin.py`) that is auto-loaded after installation [CLAUDE.md:114-116]().

### Custom Markers
- `@pytest.mark.confidence_check`: For pre-execution assessment tests [CLAUDE.md:124-124]().
- `@pytest.mark.self_check`: For post-implementation validation tests [CLAUDE.md:124-124]().
- `@pytest.mark.reflexion`: For error learning and persistence tests [CLAUDE.md:124-124]().

### Core Fixtures
- `confidence_checker`: Access to the `ConfidenceChecker` class [CLAUDE.md:118-118]().
- `self_check_protocol`: Access to the `SelfCheckProtocol` class [CLAUDE.md:118-118]().
- `reflexion_pattern`: Access to the `ReflexionPattern` class [CLAUDE.md:118-118]().
- `token_budget`: Access to the `TokenBudgetManager` [CLAUDE.md:118-118]().

**For detailed testing documentation, see [Testing with SuperClaude](#3.7).**

**Sources:** [CLAUDE.md:114-124](), [src/superclaude/pytest_plugin.py]()

---

## Getting Help

SuperClaude includes several discovery tools:
- `/sc:help`: General help and command list [CHANGELOG.md:74-74]().
- `/sc:recommend`: Suggests the best command for your current context [README.md:144-144]().
- `superclaude doctor`: Diagnostic tool for framework health [README.md:135-135]().

**Sources:** [README.md:120-144](), [CHANGELOG.md:74-77]()

---

# Page: Slash Commands Reference

# Slash Commands Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/superclaude/commands/pm.md](plugins/superclaude/commands/pm.md)
- [plugins/superclaude/commands/recommend.md](plugins/superclaude/commands/recommend.md)
- [plugins/superclaude/commands/sc.md](plugins/superclaude/commands/sc.md)
- [src/superclaude/commands/README.md](src/superclaude/commands/README.md)
- [src/superclaude/commands/agent.md](src/superclaude/commands/agent.md)
- [src/superclaude/commands/analyze.md](src/superclaude/commands/analyze.md)
- [src/superclaude/commands/brainstorm.md](src/superclaude/commands/brainstorm.md)
- [src/superclaude/commands/business-panel.md](src/superclaude/commands/business-panel.md)
- [src/superclaude/commands/cleanup.md](src/superclaude/commands/cleanup.md)
- [src/superclaude/commands/design.md](src/superclaude/commands/design.md)
- [src/superclaude/commands/estimate.md](src/superclaude/commands/estimate.md)
- [src/superclaude/commands/implement.md](src/superclaude/commands/implement.md)
- [src/superclaude/commands/improve.md](src/superclaude/commands/improve.md)
- [src/superclaude/commands/index-repo.md](src/superclaude/commands/index-repo.md)
- [src/superclaude/commands/pm.md](src/superclaude/commands/pm.md)
- [src/superclaude/commands/recommend.md](src/superclaude/commands/recommend.md)
- [src/superclaude/commands/research.md](src/superclaude/commands/research.md)
- [src/superclaude/commands/sc.md](src/superclaude/commands/sc.md)
- [src/superclaude/commands/spawn.md](src/superclaude/commands/spawn.md)
- [src/superclaude/commands/spec-panel.md](src/superclaude/commands/spec-panel.md)
- [src/superclaude/commands/task.md](src/superclaude/commands/task.md)
- [src/superclaude/commands/troubleshoot.md](src/superclaude/commands/troubleshoot.md)
- [src/superclaude/commands/workflow.md](src/superclaude/commands/workflow.md)

</details>



This page provides a complete reference for all 30 slash commands in the SuperClaude Framework. Commands provide user-facing interfaces for orchestrating specialized workflows including planning, development, testing, documentation, research, and project management.

**Scope**: This page documents command syntax, options, categories, and integration patterns. For information about specialized agents that commands activate, see [3.2 Specialized Agents System](). For behavioral modes that modify command execution, see [3.3 Behavioral Modes](). For PM Agent quality patterns that commands use internally, see [3.5 PM Agent and Workflow Quality]().

---

## Command System Overview

SuperClaude provides 30 slash commands installed to `~/.claude/commands/sc/` after running `superclaude install`. All commands use the `/sc:` namespace to avoid conflicts with user-defined commands.

### Command Installation and Discovery

```bash
# Install all 30 commands
superclaude install

# List installed commands
superclaude install --list

# Show all available commands in Claude Code
/sc
```

**Command Files Location**: Commands are markdown files in `~/.claude/commands/sc/` that provide behavioral instructions to Claude Code [plugins/superclaude/commands/sc.md:124-131](). They are NOT executable scripts but context triggers that activate specialized workflows [src/superclaude/commands/brainstorm.md:12-13]().

**Sources**: [plugins/superclaude/commands/sc.md:1-131](), [src/superclaude/commands/brainstorm.md:10-24]()

### Command Architecture

```mermaid
graph TB
    subgraph "User Interface"
        User["Developer"]
        ClaudeCode["Claude Code IDE"]
    end
    
    subgraph "Command Layer (~/.claude/commands/sc/)"
        SC["/sc - Command List"]
        Research["/sc:research"]
        Implement["/sc:implement"]
        Test["/sc:test"]
        Design["/sc:design"]
        PM["/sc:pm"]
        Brainstorm["/sc:brainstorm"]
        OtherCmds["... 24 other commands"]
    end
    
    subgraph "Execution Framework (src/superclaude/)"
        CommandParser["Command Parser"]
        PersonaRouter["Persona Router"]
        MCPIntegrator["MCP Integrator"]
        PMAgent["PM Agent<br/>ConfidenceChecker<br/>SelfCheckProtocol<br/>ReflexionPattern"]
        ParallelExec["Parallel Executor"]
    end
    
    subgraph "Specialized Resources"
        Personas["16 Specialized Agents<br/>plugins/superclaude/agents/"]
        MCPServers["8 MCP Servers<br/>Tavily, Context7, etc."]
    end
    
    User -->|types /sc:command| ClaudeCode
    ClaudeCode -->|reads markdown| Research
    ClaudeCode -->|reads markdown| Implement
    ClaudeCode -->|reads markdown| Test
    
    Research -->|triggers| CommandParser
    Implement -->|triggers| CommandParser
    Test -->|triggers| CommandParser
    
    CommandParser -->|activates| PersonaRouter
    CommandParser -->|integrates| MCPIntegrator
    CommandParser -->|validates| PMAgent
    CommandParser -->|coordinates| ParallelExec
    
    PersonaRouter -->|selects from| Personas
    MCPIntegrator -->|connects to| MCPServers
```

**Command Execution Flow**: User types command → Claude Code reads markdown frontmatter [src/superclaude/commands/research.md:1-8]() → Command parser activates → Personas selected [src/superclaude/commands/implement.md:7-8]() → MCP servers integrated [src/superclaude/commands/research.md:6-6]() → PM Agent validates → Parallel execution coordinates → Results returned.

**Sources**: [src/superclaude/commands/research.md:1-123](), [src/superclaude/commands/implement.md:1-113](), [plugins/superclaude/commands/sc.md:1-131]()

---

## Command Categories

### Planning & Design Commands (4)

Commands for requirements discovery, system architecture, estimation, and specification analysis.

| Command | Description | Complexity | Key MCPs | Key Personas |
|---------|-------------|------------|----------|--------------|
| `/sc:brainstorm` | Interactive requirements discovery through Socratic dialogue | Advanced | sequential, context7, serena | architect, analyzer, project-manager |
| `/sc:design` | System architecture, API, component, and database design | Basic | - | - |
| `/sc:estimate` | Development time, effort, and complexity estimation | Standard | sequential, context7 | architect, performance, project-manager |
| `/sc:spec-panel` | Multi-expert specification review and improvement | Enhanced | sequential, context7 | technical-writer, system-architect, quality-engineer |

**Sources**: [src/superclaude/commands/brainstorm.md:1-123](), [src/superclaude/commands/design.md:1-96](), [src/superclaude/commands/estimate.md:1-108](), [src/superclaude/commands/spec-panel.md:1-150]()

#### `/sc:brainstorm` - Interactive Requirements Discovery

**Syntax**:
```
/sc:brainstorm [topic/idea] [--strategy systematic|agile|enterprise] [--depth shallow|normal|deep] [--parallel]
```

**Purpose**: Transform ambiguous project ideas into concrete specifications through Socratic dialogue and systematic exploration [src/superclaude/commands/brainstorm.md:27-31]().

**Behavioral Flow**:
1. **Explore**: Socratic questioning to clarify goals [src/superclaude/commands/brainstorm.md:27-27]().
2. **Analyze**: Coordinate multi-persona expertise [src/superclaude/commands/brainstorm.md:28-28]().
3. **Validate**: Feasibility assessment across domains [src/superclaude/commands/brainstorm.md:29-29]().
4. **Specify**: Generate concrete requirements documents [src/superclaude/commands/brainstorm.md:30-30]().
5. **Handoff**: Create actionable briefs for implementation [src/superclaude/commands/brainstorm.md:31-31]().

**Critical Boundary**: STOPS after requirements discovery. Does NOT create architecture or code [src/superclaude/commands/brainstorm.md:104-114]().

**Sources**: [src/superclaude/commands/brainstorm.md:1-123]()

#### `/sc:design` - System and Component Design

**Syntax**:
```
/sc:design [target] [--type architecture|api|component|database] [--format diagram|spec|code]
```

**Purpose**: Create comprehensive design specifications with industry best practices [src/superclaude/commands/design.md:10-16]().

**Output Types**:
- **Architecture**: Scalability planning and component relationships [src/superclaude/commands/design.md:43-43]().
- **API**: RESTful/GraphQL patterns and documentation [src/superclaude/commands/design.md:44-44]().
- **Component**: Interface design and implementation guidance [src/superclaude/commands/design.md:45-45]().
- **Database**: Entity relationship modeling and constraints [src/superclaude/commands/design.md:46-46]().

**Critical Boundary**: Produces DESIGN SPECIFICATIONS only. Use `/sc:implement` for actual coding [src/superclaude/commands/design.md:86-88]().

**Sources**: [src/superclaude/commands/design.md:1-96]()

#### `/sc:estimate` - Development Estimation

**Syntax**:
```
/sc:estimate [target] [--type time|effort|complexity] [--unit hours|days|weeks] [--breakdown]
```

**Purpose**: Provide development estimates with confidence intervals and risk assessment [src/superclaude/commands/estimate.md:10-16]().

**Key Behaviors**:
- Multi-persona coordination (architect, performance, project-manager) [src/superclaude/commands/estimate.md:31-31]().
- Historical benchmark comparison via `context7` MCP [src/superclaude/commands/estimate.md:33-33]().
- Detailed breakdown with confidence intervals (e.g., 85% confidence) [src/superclaude/commands/estimate.md:59-59]().

**Critical Boundary**: Produces ESTIMATION REPORT only. Does NOT start implementation [src/superclaude/commands/estimate.md:90-98]().

**Sources**: [src/superclaude/commands/estimate.md:1-108]()

#### `/sc:spec-panel` - Expert Specification Review

**Syntax**:
```
/sc:spec-panel [specification_content|@file] [--mode discussion|critique|socratic] [--experts "name1,name2"] [--focus requirements|architecture|testing|compliance]
```

**Purpose**: Multi-expert specification review using renowned experts' methodologies [src/superclaude/commands/spec-panel.md:10-16]().

**Expert Panel** (Selection):
- **Karl Wiegers**: Requirements Engineering, SMART criteria [src/superclaude/commands/spec-panel.md:41-44]().
- **Gojko Adzic**: Specification by Example, Given/When/Then [src/superclaude/commands/spec-panel.md:47-49]().
- **Martin Fowler**: API design, system architecture [src/superclaude/commands/spec-panel.md:57-59]().
- **Michael Nygard**: Reliability patterns, failure modes [src/superclaude/commands/spec-panel.md:63-66]().

**Sources**: [src/superclaude/commands/spec-panel.md:1-150]()

---

### Development Commands (5)

Commands for code implementation, building, improvement, cleanup, and explanation.

| Command | Description | Complexity | Key MCPs | Key Personas |
|---------|-------------|------------|----------|--------------|
| `/sc:implement` | Feature and code implementation with intelligent coordination | Standard | context7, sequential, magic, playwright | architect, frontend, backend, security, qa-specialist |
| `/sc:improve` | Code quality, performance, and maintainability improvements | Standard | sequential, context7 | architect, performance, quality, security |
| `/sc:cleanup` | Code cleanup, dead code removal, structure optimization | Standard | sequential, context7 | architect, quality, security |
| `/sc:explain` | Code explanation and documentation generation | Basic | context7 | technical-writer |
| `/sc:build` | Build workflows and compilation orchestration | Standard | - | devops, build-engineer |

**Sources**: [src/superclaude/commands/implement.md:1-113](), [src/superclaude/commands/improve.md:1-114](), [src/superclaude/commands/cleanup.md:1-112]()

#### `/sc:implement` - Feature Implementation

**Syntax**:
```
/sc:implement [feature-description] [--type component|api|service|feature] [--framework react|vue|express] [--safe] [--with-tests]
```

**Purpose**: Coordinate specialist personas and MCP tools for comprehensive implementation [src/superclaude/commands/implement.md:10-18]().

**Behavioral Flow**:
1. **Analyze**: Detect technology context (e.g., React, Express) [src/superclaude/commands/implement.md:27-27]().
2. **Plan**: Activate relevant personas (frontend, backend, security) [src/superclaude/commands/implement.md:28-28]().
3. **Generate**: Create code with framework-specific best practices [src/superclaude/commands/implement.md:29-29]().
4. **Validate**: Apply security and quality validation [src/superclaude/commands/implement.md:30-30]().

**Completion Criteria**: Implementation is "DONE" when code compiles, basic functionality is verified, and files are ready for testing [src/superclaude/commands/implement.md:101-104]().

**Sources**: [src/superclaude/commands/implement.md:1-113]()

#### `/sc:improve` - Code Improvement

**Syntax**:
```
/sc:improve [target] [--type quality|performance|maintainability|style] [--safe] [--interactive]
```

**Purpose**: Apply systematic improvements with domain-specific expertise [src/superclaude/commands/improve.md:10-16]().

**Auto-fix vs Approval**:
- **Auto-fix**: Style fixes, unused variable removal, import organization [src/superclaude/commands/improve.md:97-101]().
- **Approval Required**: Architectural changes, logic refactoring, function signature changes [src/superclaude/commands/improve.md:103-108]().

**Sources**: [src/superclaude/commands/improve.md:1-114]()

#### `/sc:cleanup` - Code and Project Cleanup

**Syntax**:
```
/sc:cleanup [target] [--type code|imports|files|all] [--safe|--aggressive] [--interactive]
```

**Purpose**: Systematically clean code, remove dead code, and optimize structure [src/superclaude/commands/cleanup.md:10-16]().

**Safety Threshold**: If code has ANY usage path or affects a public API, the system MUST prompt the user before removal [src/superclaude/commands/cleanup.md:109-112]().

**Sources**: [src/superclaude/commands/cleanup.md:1-112]()

---

### Testing & Quality Commands (4)

Commands for test generation, code analysis, debugging, and retrospectives.

| Command | Description | Complexity | Key MCPs | Key Personas |
|---------|-------------|------------|----------|--------------|
| `/sc:analyze` | Multi-domain code analysis (quality, security, performance, architecture) | Basic | - | analyzer, security, performance |
| `/sc:test` | Test generation and validation workflows | Standard | playwright, context7 | qa-specialist, security-engineer |
| `/sc:troubleshoot` | Debugging and issue resolution | Standard | sequential, context7 | root-cause-analyst, debugger |
| `/sc:reflect` | Project retrospectives and learning capture | Standard | serena | pm-agent, learning-guide |

**Sources**: [src/superclaude/commands/analyze.md:1-98]()

#### `/sc:analyze` - Code Analysis

**Syntax**:
```
/sc:analyze [target] [--focus quality|security|performance|architecture] [--depth quick|deep] [--format text|json|report]
```

**Purpose**: Comprehensive static code analysis across multiple domains [src/superclaude/commands/analyze.md:10-16]().

**Analysis Domains**:
- **Quality**: Code smells and maintainability issues [src/superclaude/commands/analyze.md:74-77]().
- **Security**: Vulnerability scanning and compliance [src/superclaude/commands/analyze.md:60-63]().
- **Performance**: Bottleneck identification [src/superclaude/commands/analyze.md:67-70]().

**Sources**: [src/superclaude/commands/analyze.md:1-98]()

---

### Research & Analysis Commands (2)

#### `/sc:research` - Deep Research Command

**Syntax**:
```
/sc:research "[query]" [--depth quick|standard|deep|exhaustive] [--strategy planning|intent|unified]
```

**Purpose**: Deep web research with adaptive planning and intelligent search [src/superclaude/commands/research.md:2-3]().

**Research Depths**:
- **Quick**: Basic search, 1 hop, summary output [src/superclaude/commands/research.md:77-77]().
- **Standard**: Extended search, 2-3 hops, structured report [src/superclaude/commands/research.md:78-78]().
- **Deep**: Comprehensive search, 3-4 hops, detailed analysis [src/superclaude/commands/research.md:79-79]().
- **Exhaustive**: Maximum depth, 5 hops, complete investigation [src/superclaude/commands/research.md:80-80]().

**Critical Boundary**: Produces a RESEARCH REPORT ONLY. Explicitly will NOT implement findings or write code [src/superclaude/commands/research.md:107-115]().

**Sources**: [src/superclaude/commands/research.md:1-123]()

#### `/sc:business-panel` - Business Panel Analysis

**Syntax**:
```
/sc:business-panel [document] [--experts "porter,christensen"] [--mode debate]
```

**Purpose**: Multi-expert business analysis with renowned thought leaders [src/superclaude/commands/business-panel.md:1-7]().

**Experts Available**: Clayton Christensen (Disruption), Michael Porter (Strategy), Nassim Taleb (Risk), Donella Meadows (Systems), and others [src/superclaude/commands/business-panel.md:19-28]().

**Sources**: [src/superclaude/commands/business-panel.md:1-113]()

---

### Utility & Orchestration Commands

#### `/sc:spawn` - Meta-System Task Orchestration

**Syntax**:
```
/sc:spawn [complex-task] [--strategy sequential|parallel|adaptive]
```

**Purpose**: Meta-system task orchestration with intelligent breakdown and delegation [src/superclaude/commands/spawn.md:3-3]().

**Breakdown Hierarchy**: Epic → Story → Task → Subtask [src/superclaude/commands/spawn.md:31-31]().

**Critical Boundary**: Produces a TASK HIERARCHY ONLY. Delegates execution to other commands (e.g., `/sc:implement`, `/sc:design`) [src/superclaude/commands/spawn.md:89-102]().

**Sources**: [src/superclaude/commands/spawn.md:1-105]()

---

## Command Execution Architecture

### Command to Code Entity Mapping

```mermaid
graph TB
    subgraph "Command Files (.claude/commands/sc/)"
        ResearchMD["research.md<br/>frontmatter: mcp-servers, personas"]
        ImplementMD["implement.md<br/>frontmatter: mcp-servers, personas"]
        AnalyzeMD["analyze.md<br/>frontmatter: complexity, personas"]
    end
    
    subgraph "Python Execution Layer (src/superclaude/)"
        ConfidenceCheck["pm_agent/ConfidenceChecker<br/>assess_confidence()"]
        SelfCheck["pm_agent/SelfCheckProtocol<br/>validate_execution()"]
        Reflexion["pm_agent/ReflexionPattern<br/>learn_from_error()"]
        ExecutionEngine["execution/ExecutionEngine<br/>run_command()"]
    end
    
    subgraph "CLI Entry Points"
        MainCLI["cli/main.py<br/>install()<br/>mcp()<br/>doctor()"]
    end
    
    ResearchMD -->|triggers pre-execution| ConfidenceCheck
    ImplementMD -->|triggers pre-execution| ConfidenceCheck
    AnalyzeMD -->|triggers pre-execution| ConfidenceCheck
    
    ConfidenceCheck -->|if confidence >= 0.9| ExecutionEngine
    ConfidenceCheck -->|if confidence < 0.7| User["User Query"]
    
    ExecutionEngine -->|after execution| SelfCheck
    SelfCheck -->|if validation fails| Reflexion
    
    MainCLI -->|installs commands to| CommandsDir["~/.claude/commands/sc/"]
```

**Command Execution Path**: Command markdown frontmatter defines required resources [src/superclaude/commands/research.md:1-8](). The `ConfidenceChecker` performs pre-execution assessment. If valid, `ExecutionEngine` runs the task. `SelfCheckProtocol` validates the output, and `ReflexionPattern` captures any learned patterns from failures.

**Sources**: [src/superclaude/commands/research.md:1-8](), [src/superclaude/commands/implement.md:1-8](), [plugins/superclaude/commands/sc.md:126-130]()

### MCP Server Integration by Command

```mermaid
graph LR
    subgraph "Commands"
        Research["/sc:research"]
        Implement["/sc:implement"]
        Brainstorm["/sc:brainstorm"]
        SpecPanel["/sc:spec-panel"]
    end
    
    subgraph "MCP Servers"
        Tavily["tavily<br/>Search & Extraction"]
        Context7["context7<br/>Patterns & Docs"]
        Sequential["sequential<br/>Complex Reasoning"]
        Serena["serena<br/>Persistence"]
        Magic["magic<br/>UI Generation"]
        Playwright["playwright<br/>Browser Auth"]
    end
    
    Research --> Tavily
    Research --> Sequential
    Research --> Playwright
    Research --> Serena
    
    Implement --> Context7
    Implement --> Sequential
    Implement --> Magic
    Implement --> Playwright
    
    Brainstorm --> Sequential
    Brainstorm --> Context7
    Brainstorm --> Magic
    Brainstorm --> Serena
    
    SpecPanel --> Sequential
    SpecPanel --> Context7
```

**MCP Usage Patterns**:
- **Tavily**: Primary for `/sc:research` [src/superclaude/commands/research.md:83-83]().
- **Context7**: Framework patterns for `/sc:implement`, `/sc:improve`, and `/sc:brainstorm` [src/superclaude/commands/implement.md:40-40](), [src/superclaude/commands/brainstorm.md:41-41]().
- **Sequential**: Multi-step reasoning for all complex commands [src/superclaude/commands/spec-panel.md:98-98]().
- **Serena**: Cross-session persistence for `/sc:brainstorm` and `/sc:research` [src/superclaude/commands/brainstorm.md:45-45]().

**Sources**: [src/superclaude/commands/research.md:82-87](), [src/superclaude/commands/implement.md:39-44](), [src/superclaude/commands/brainstorm.md:39-46](), [src/superclaude/commands/spec-panel.md:97-99]()

---

## Command Boundaries and Handoffs

Commands are designed with strict boundaries to ensure modularity and prevent unintended side effects.

| Command | Output Entity | Handoff Target |
|---------|---------------|----------------|
| `/sc:research` | Research Report (`claudedocs/research_*.md`) [src/superclaude/commands/research.md:89-89]() | `/sc:design` or `/sc:implement` [src/superclaude/commands/research.md:123-123]() |
| `/sc:brainstorm` | Requirements Specification [src/superclaude/commands/brainstorm.md:106-106]() | `/sc:design` or `/sc:workflow` [src/superclaude/commands/brainstorm.md:122-122]() |
| `/sc:design` | Architecture/API Spec [src/superclaude/commands/design.md:90-94]() | `/sc:implement` [src/superclaude/commands/design.md:96-96]() |
| `/sc:estimate` | Estimation Report [src/superclaude/commands/estimate.md:92-92]() | `/sc:workflow` or `/sc:implement` [src/superclaude/commands/estimate.md:107-108]() |
| `/sc:spawn` | Task Hierarchy [src/superclaude/commands/spawn.md:91-91]() | Specific `/sc:*` commands [src/superclaude/commands/spawn.md:105-105]() |

**Sources**: [src/superclaude/commands/research.md:105-123](), [src/superclaude/commands/brainstorm.md:102-122](), [src/superclaude/commands/design.md:79-96](), [src/superclaude/commands/estimate.md:88-108](), [src/superclaude/commands/spawn.md:87-105]()

---

# Page: Specialized Agents System

# Specialized Agents System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/memory/last_session.md](docs/memory/last_session.md)
- [docs/memory/next_actions.md](docs/memory/next_actions.md)
- [docs/memory/patterns_learned.jsonl](docs/memory/patterns_learned.jsonl)
- [plugins/superclaude/agents/pm-agent.md](plugins/superclaude/agents/pm-agent.md)
- [src/superclaude/agents/README.md](src/superclaude/agents/README.md)
- [src/superclaude/agents/deep-research.md](src/superclaude/agents/deep-research.md)
- [src/superclaude/agents/pm-agent.md](src/superclaude/agents/pm-agent.md)
- [src/superclaude/agents/repo-index.md](src/superclaude/agents/repo-index.md)
- [src/superclaude/agents/self-review.md](src/superclaude/agents/self-review.md)
- [src/superclaude/hooks/README.md](src/superclaude/hooks/README.md)
- [src/superclaude/hooks/hooks.json](src/superclaude/hooks/hooks.json)
- [src/superclaude/scripts/README.md](src/superclaude/scripts/README.md)
- [src/superclaude/scripts/session-init.sh](src/superclaude/scripts/session-init.sh)

</details>



This document describes the specialized agents system in SuperClaude Framework, covering the domain-specific agents that provide expert knowledge across architecture, security, performance, quality assurance, and repository management.

## Overview

The SuperClaude Specialized Agents System provides domain-specific expertise through persona activation. When users invoke commands like `/sc:implement`, `/sc:research`, or `/sc:agent`, the framework activates relevant domain specialists.

**System Architecture:**

| Aspect | Implementation |
|--------|----------------|
| **Agent Definition** | Markdown persona files (`.md`) with YAML frontmatter |
| **Primary Storage** | `plugins/superclaude/agents/` (Canonical source) |
| **Distribution** | `src/superclaude/agents/` (Package copies) |
| **Activation** | Automatic via command `personas:` field or direct `@agent` mention |
| **Coordination** | Multi-persona collaboration based on task requirements |

**Key Specialized Agents:**

- **Deep Research Agent**: Autonomous web research and information synthesis.
- **Repository Index Agent**: Codebase briefing and token-efficient exploration.
- **Self Review Agent**: Post-implementation validation and reflexion partner.
- **PM Agent**: Session persistence and workflow quality management.

Sources: [src/superclaude/agents/README.md:1-20](), [src/superclaude/agents/deep-research.md:1-5](), [src/superclaude/agents/repo-index.md:1-5](), [src/superclaude/agents/self-review.md:1-5]()

## Agent Architecture and Data Flow

### Coordination Architecture

The system bridges natural language requests to specific code entities through a structured task protocol. The `SC Agent` acts as the primary orchestrator, delegating to specialized agents based on the phase of work.

**Diagram 1: Agent Coordination and Tool Integration**

```mermaid
graph TB
    subgraph "User_Interaction"
        User["User Task Request"]
        SessionStart["/sc:agent Start<br/>session-init.sh"]
    end
    
    subgraph "Orchestrator_Core"
        SCAgent["SC Agent<br/>(src/superclaude/commands/agent.md)"]
        TaskProtocol["Task Protocol<br/>Clarify -> Plan -> Investigate -> Implement -> Review"]
    end
    
    subgraph "Specialized_Agents"
        RepoIndex["@repo-index<br/>(src/superclaude/agents/repo-index.md)"]
        DeepResearch["@deep-research<br/>(src/superclaude/agents/deep-research.md)"]
        SelfReview["@self-review<br/>(src/superclaude/agents/self-review.md)"]
        PMAgent["PM Agent<br/>(plugins/superclaude/agents/pm-agent.md)"]
    end
    
    subgraph "MCP_Tools"
        Tavily["Tavily MCP<br/>(Web Search)"]
        Serena["Serena MCP<br/>(Context Persistence)"]
        Context7["Context7 MCP<br/>(Framework Docs)"]
    end
    
    User --> SCAgent
    SessionStart --> SCAgent
    SCAgent --> TaskProtocol
    
    TaskProtocol --> RepoIndex
    TaskProtocol --> DeepResearch
    TaskProtocol --> SelfReview
    
    DeepResearch --> Tavily
    PMAgent --> Serena
    RepoIndex --> Context7
```

**Implementation Details:**
- **Session Initialization**: `session-init.sh` executes at startup to report core services like "Confidence Check" and "Repository Index" [src/superclaude/scripts/session-init.sh:22-28]().
- **Protocol Adherence**: Agents follow a strict "Clarify → Plan → Investigate → Implement → Review" flow [src/superclaude/agents/deep-research.md:18-23]().
- **Delegation**: The SC Agent invokes specialized helpers using the `@agent-name` syntax within the prompt context.

Sources: [src/superclaude/scripts/session-init.sh:1-30](), [src/superclaude/agents/deep-research.md:9-16](), [src/superclaude/agents/repo-index.md:7-16](), [src/superclaude/agents/self-review.md:7-19]()

## Specialized Domain Agents

### Deep Research Agent
Deploy this agent when authoritative information is needed from outside the repository. It specializes in multi-hop reasoning and source validation.

| Feature | Specification |
|---------|---------------|
| **File Path** | `src/superclaude/agents/deep-research.md` |
| **Category** | `analysis` |
| **Depths** | `quick`, `standard`, `deep`, `exhaustive` |
| **Workflow** | Understand -> Plan -> Execute -> Validate -> Report |
| **Tools** | Tavily, WebFetch, Context7, Sequential |

Sources: [src/superclaude/agents/deep-research.md:1-32]()

### Repository Index Agent
This agent compresses repository context to maintain token efficiency. It is typically activated at the start of a session or after major codebase changes.

| Feature | Specification |
|---------|---------------|
| **File Path** | `src/superclaude/agents/repo-index.md` |
| **Category** | `discovery` |
| **Duties** | Inspect `src/`, `tests/`, `docs/`; surface high-risk files; update `PROJECT_INDEX.md` |
| **Efficiency** | Targets 94% token savings compared to raw directory scans |

Sources: [src/superclaude/agents/repo-index.md:1-31]()

### Self Review Agent
Activated immediately after implementation to confirm production-readiness and capture lessons learned via the Reflexion Pattern.

| Feature | Specification |
|---------|---------------|
| **File Path** | `src/superclaude/agents/self-review.md` |
| **Category** | `quality` |
| **Mandatory Checks** | 1. Tests executed? 2. Edge cases? 3. Requirements matched? 4. Follow-up? |
| **Output** | Checklist-style report focusing on evidence over storytelling |

Sources: [src/superclaude/agents/self-review.md:1-34]()

### PM Agent (Project Management)
The PM Agent is a meta-agent responsible for session persistence and continuous self-improvement. It maintains the "State of the Project" across sessions using Serena MCP.

**Diagram 2: PM Agent PDCA Lifecycle**

```mermaid
graph LR
    subgraph "PDCA_Cycle"
        Plan["Plan (Hypothesis)<br/>write_memory('plan')"]
        Do["Do (Experiment)<br/>TodoWrite tracking"]
        Check["Check (Evaluation)<br/>think_about_task_adherence()"]
        Act["Act (Improvement)<br/>docs/patterns/ vs docs/mistakes/"]
    end
    
    subgraph "Memory_Storage"
        Serena["Serena MCP<br/>list_memories()<br/>read_memory('pm_context')"]
        Docs["docs/memory/<br/>workflow_metrics.jsonl<br/>patterns_learned.jsonl"]
    end
    
    Plan --> Do
    Do --> Check
    Check --> Act
    Act --> Plan
    
    Plan -.-> Serena
    Check -.-> Docs
    Act -.-> Docs
```

**Lifecycle Protocols:**
- **Session Start**: Automatically restores context by calling `read_memory("pm_context")` and `read_memory("next_actions")` [plugins/superclaude/agents/pm-agent.md:29-35]().
- **Continuous Improvement**: Transforms trial-and-error from `docs/temp/` into formal `docs/patterns/` (success) or `docs/mistakes/` (failure prevention) [plugins/superclaude/agents/pm-agent.md:118-125]().

Sources: [plugins/superclaude/agents/pm-agent.md:7-136](), [docs/memory/last_session.md:52-75]()

## Implementation and Distribution

### Agent Definition Format
Agents are defined using a standardized Markdown format that Claude can ingest as a system persona.

```markdown
---
name: [agent-id]
description: [short-summary]
category: [domain]
---
# [Agent Name]
## Core Duties
...
## Operating Procedure
...
```

### File Management
The framework maintains a dual-directory structure to support both development and distribution.

| Directory | Role |
|-----------|------|
| `plugins/superclaude/agents/` | **Canonical Source**: Where updates should be made first [src/superclaude/agents/README.md:13-16](). |
| `src/superclaude/agents/` | **Distribution Copy**: Included in the PyPI package via `MANIFEST.in` [MANIFEST.in:12](). |

### Automation Hooks
The `hooks.json` file defines event-driven automation, such as running the initialization script when a session starts.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "./scripts/session-init.sh",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

Sources: [src/superclaude/hooks/hooks.json:1-16](), [src/superclaude/agents/README.md:1-21](), [MANIFEST.in:10-22]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/pm-agent-auto-activation.md](docs/architecture/pm-agent-auto-activation.md)
- [docs/architecture/pm-agent-responsibility-cleanup.md](docs/architecture/pm-agent-responsibility-cleanup.md)
- [docs/mcp/mcp-optional-design.md](docs/mcp/mcp-optional-design.md)
- [docs/reference/comprehensive-features.md](docs/reference/comprehensive-features.md)
- [docs/research/pm-mode-performance-analysis.md](docs/research/pm-mode-performance-analysis.md)
- [docs/user-guide/mcp-servers.md](docs/user-guide/mcp-servers.md)
- [src/superclaude/mcp/MCP_Airis-Agent.md](src/superclaude/mcp/MCP_Airis-Agent.md)
- [src/superclaude/mcp/MCP_Mindbase.md](src/superclaude/mcp/MCP_Mindbase.md)
- [src/superclaude/mcp/configs/airis-agent.json](src/superclaude/mcp/configs/airis-agent.json)
- [src/superclaude/mcp/configs/mindbase.json](src/superclaude/mcp/configs/mindbase.json)

</details>



This document describes SuperClaude's integration with Model Context Protocol (MCP) servers, covering the dual-mode architecture, available servers, installation process, and configuration. MCP servers extend Claude Code with specialized capabilities including web search, code analysis, UI generation, and persistent memory.

For information about the PM Agent's use of MCP tools in orchestration workflows, see [PM Agent and Workflow Quality](#3.5). For technical details on the installation system architecture, see [System Architecture](#4).

## Architecture Overview

SuperClaude provides two operational modes for MCP server integration:

1.  **Unified Mode** (Recommended): Uses the `airis-mcp-gateway` which bundles over 60 tools into a single server installation.
2.  **Standalone Mode**: Installs individual specialized servers (Tavily, Context7, Sequential, etc.) separately.

The framework is designed with a "Graceful Degradation" philosophy: SuperClaude remains fully functional without any MCP servers by falling back to native tools (e.g., falling back from Serena symbol tracking to standard `grep` and `read` operations) [docs/mcp/mcp-optional-design.md:5-17]().

### Natural Language to Code Entity Mapping

The following diagram bridges the user's intent to the specific MCP code entities and configurations.

**Figure 1: Intent to MCP Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        IntentSearch["'Research latest AI trends'"]
        IntentDocs["'How do I use React Server Components?'"]
        IntentReason["'Analyze this complex bug'"]
        IntentMemory["'What did we decide in the last session?'"]
    end

    subgraph "Code Entity Space (SuperClaude MCP)"
        Tavily["tavily.json / MCP_Tavily.md"]
        Context7["context7.json / MCP_Context7.md"]
        Sequential["sequential.json / MCP_Sequential.md"]
        Mindbase["mindbase.json / MCP_Mindbase.md"]
        Serena["serena.json / MCP_Serena.md"]
    end

    subgraph "Tool Execution (MCP Server)"
        TavTool["tavily_search"]
        C7Tool["context7_search"]
        SeqTool["sequential_thinking"]
        MBTool["memory_read/write"]
    end

    IntentSearch --> Tavily
    IntentDocs --> Context7
    IntentReason --> Sequential
    IntentMemory --> Mindbase

    Tavily --> TavTool
    Context7 --> C7Tool
    Sequential --> SeqTool
    Mindbase --> MBTool
```

Sources: [docs/user-guide/mcp-servers.md:27-38](), [docs/mcp/mcp-optional-design.md:24-48](), [docs/reference/comprehensive-features.md:66-74]()

## Core MCP Servers

SuperClaude integrates 8 primary MCP servers to provide specialized tools [docs/user-guide/mcp-servers.md:5-22]().

| Server | Purpose | Trigger / Usage |
| :--- | :--- | :--- |
| **context7** | Official library documentation | Import statements, API names, `/sc:implement` [docs/user-guide/mcp-servers.md:42-54]() |
| **sequential-thinking** | Multi-step reasoning | Complex debugging, `--think` flags, architecture analysis [docs/user-guide/mcp-servers.md:56-68]() |
| **tavily** | Web search & research | `/sc:research`, "latest" info requests [docs/user-guide/mcp-servers.md:126-141]() |
| **serena** | Semantic code understanding | Symbol operations, large codebases, `/sc:refactor` [docs/user-guide/mcp-servers.md:112-124]() |
| **mindbase** | Semantic memory (PostgreSQL) | Long-term conversation storage and cross-session retrieval [src/superclaude/mcp/MCP_Mindbase.md:1-16]() |
| **playwright** | Browser automation | E2E testing, visual validation, `/sc:test --type e2e` [docs/user-guide/mcp-servers.md:84-96]() |
| **magic** | UI component generation | Frontend requests, `/ui` commands (Requires API key) [docs/user-guide/mcp-servers.md:70-82]() |
| **morphllm** | Pattern-based code transformation | Multi-file refactoring, framework migrations [docs/user-guide/mcp-servers.md:98-110]() |

Sources: [docs/user-guide/mcp-servers.md:13-21](), [docs/reference/comprehensive-features.md:67-74]()

## Unified MCP Gateway (AIRIS)

The recommended installation method is the **AIRIS MCP Gateway**. It provides a single SSE (Server-Sent Events) endpoint instead of multiple stdio connections [docs/user-guide/mcp-servers.md:170-176]().

### AIRIS Components
*   **airis-agent**: Provides `airis_confidence_check`, `airis_deep_research`, and `airis_repo_index` [src/superclaude/mcp/MCP_Airis-Agent.md:7-11]().
*   **Unified Tools**: Includes 50+ tools from servers like context7, fetch, memory, and tavily [docs/user-guide/mcp-servers.md:174]().

### Installation (Docker)
```bash
git clone https://github.com/agiletec-inc/airis-mcp-gateway.git
cd airis-mcp-gateway
docker compose up -d
claude mcp add --scope user --transport sse airis-mcp-gateway http://localhost:9400/sse
```
Sources: [src/superclaude/mcp/MCP_Airis-Agent.md:15-22](), [docs/user-guide/mcp-servers.md:180-188]()

## PM Agent Integration & Memory Strategy

The PM Agent orchestrates MCP servers based on the task lifecycle. It distinguishes between session memory, project documentation, and code understanding [docs/architecture/pm-agent-responsibility-cleanup.md:52-91]().

**Figure 2: PM Agent MCP Orchestration Data Flow**

```mermaid
graph TB
    subgraph "Memory Layers"
        MB["Level 1: Mindbase MCP<br/>(Cross-Session Conversation)"]
        Files["Level 2: File-based Docs<br/>(docs/patterns/, docs/mistakes/)"]
        Serena["Level 3: Serena MCP<br/>(Code Symbols/Structure)"]
        Todo["Level 4: TodoWrite<br/>(Current Task State)"]
    end

    subgraph "PM Agent Workflow"
        Start["Session Start"]
        PreImp["Pre-Implementation"]
        Work["During Work"]
        End["Session End"]
    end

    Start -->|Auto-load| MB
    Start -->|Read| Files
    PreImp -->|Confidence Check| C7["Context7 MCP"]
    Work -->|Analyze Code| Serena
    Work -->|Complex Logic| Seq["Sequential MCP"]
    Work -->|Update| Todo
    End -->|Save Pattern| Files
    End -->|Auto-save| MB
```

### Memory Lifecycle Rules
*   **Mindbase**: Managed automatically by Claude Code for long-term history [docs/architecture/pm-agent-responsibility-cleanup.md:124-128]().
*   **Serena**: Used strictly for code understanding (symbols, structure); state is transient and typically cleared after sessions [docs/architecture/pm-agent-responsibility-cleanup.md:72-81]().
*   **Sequential**: Triggered for complex analysis and architectural design in "Commander" mode [docs/architecture/pm-agent-responsibility-cleanup.md:138-145]().

Sources: [docs/architecture/pm-agent-responsibility-cleanup.md:52-119](), [docs/architecture/pm-agent-auto-activation.md:15-42]()

## Performance Impact

PM Agent orchestration significantly improves tool efficiency when MCP servers are active [docs/research/pm-mode-performance-analysis.md:9-16]().

| Scenario | Tool Call Reduction | Token Efficiency |
| :--- | :--- | :--- |
| **Parallel Reads** | 5x reduction (80%) | +36% overhead (quality focus) |
| **Complex Analysis** | 2x reduction (50%) | +14% (PM+MCP combined) |
| **Batch Edits** | 5x reduction (82%) | -20% savings |

*Note: While MCP servers add a token overhead (avg +36%), they provide the structure required for the PM Agent's high-confidence validation gates [docs/research/pm-mode-performance-analysis.md:120-144]().*

Sources: [docs/research/pm-mode-performance-analysis.md:63-108](), [docs/research/pm-mode-performance-analysis.md:111-144]()

## CLI Installation & Configuration

SuperClaude provides a CLI for managing standalone MCP installations [docs/reference/comprehensive-features.md:47-64]().

### Commands
*   `superclaude mcp --list`: List available servers.
*   `superclaude mcp --servers tavily`: Install specific server.
*   `superclaude mcp --dry-run`: Preview installation steps.

### Standalone Configuration Example
Standalone servers are configured in `~/.claude.json` or through `claude mcp add`.
Example for `mindbase` (Legacy/Standalone):
```json
{
  "mindbase": {
    "command": "npx",
    "args": ["-y", "mcp-remote", "http://localhost:8001/sse", "--allow-http"]
  }
}
```
*Note: Standalone configurations for `mindbase` and `airis-agent` are deprecated in favor of the `airis-mcp-gateway` [src/superclaude/mcp/configs/mindbase.json:1-12](), [src/superclaude/mcp/configs/airis-agent.json:1-11]().*

Sources: [docs/reference/comprehensive-features.md:47-64](), [src/superclaude/mcp/configs/mindbase.json:1-12](), [src/superclaude/mcp/configs/airis-agent.json:1-11]()

---

# Page: PM Agent and Workflow Quality

# PM Agent and Workflow Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp/mcp-integration-policy.md](docs/mcp/mcp-integration-policy.md)
- [docs/memory/README.md](docs/memory/README.md)
- [docs/memory/WORKFLOW_METRICS_SCHEMA.md](docs/memory/WORKFLOW_METRICS_SCHEMA.md)
- [docs/memory/last_session.md](docs/memory/last_session.md)
- [docs/memory/next_actions.md](docs/memory/next_actions.md)
- [docs/memory/patterns_learned.jsonl](docs/memory/patterns_learned.jsonl)
- [docs/memory/pm_context.md](docs/memory/pm_context.md)
- [docs/memory/reflexion.jsonl.example](docs/memory/reflexion.jsonl.example)
- [docs/memory/token_efficiency_validation.md](docs/memory/token_efficiency_validation.md)
- [docs/reference/pm-agent-autonomous-reflection.md](docs/reference/pm-agent-autonomous-reflection.md)
- [docs/research/llm-agent-token-efficiency-2025.md](docs/research/llm-agent-token-efficiency-2025.md)
- [docs/research/reflexion-integration-2025.md](docs/research/reflexion-integration-2025.md)
- [docs/user-guide/memory-system.md](docs/user-guide/memory-system.md)
- [plugins/superclaude/skills/pm/SKILL.md](plugins/superclaude/skills/pm/SKILL.md)
- [src/superclaude/cli/doctor.py](src/superclaude/cli/doctor.py)
- [src/superclaude/cli/install_skill.py](src/superclaude/cli/install_skill.py)
- [src/superclaude/execution/__init__.py](src/superclaude/execution/__init__.py)
- [src/superclaude/execution/parallel.py](src/superclaude/execution/parallel.py)
- [src/superclaude/execution/reflection.py](src/superclaude/execution/reflection.py)
- [src/superclaude/execution/self_correction.py](src/superclaude/execution/self_correction.py)
- [src/superclaude/pm_agent/confidence.py](src/superclaude/pm_agent/confidence.py)
- [src/superclaude/pm_agent/reflexion.py](src/superclaude/pm_agent/reflexion.py)
- [src/superclaude/pytest_plugin.py](src/superclaude/pytest_plugin.py)

</details>



## Purpose and Scope

This document describes the PM Agent's workflow quality assurance system in the SuperClaude Framework. The PM Agent provides three core patterns that prevent wrong-direction work, detect hallucinations, and enable cross-session learning. This page covers pre-execution confidence checking, post-execution validation, error learning (Reflexion), and token budget management.

For information about the PM Agent's progressive context loading strategy, see [Progressive Context Loading](4.2). For details about the execution framework, see [Execution Framework](4.4). For memory system usage, see [Memory and Learning Systems](3.6).

---

## Overview

The PM Agent quality system implements three sequential phases that wrap around every implementation task:

1.  **Phase 1: ConfidenceChecker** - Pre-execution assessment prevents implementing in the wrong direction (100-200 tokens to save 25-250x token costs) [src/superclaude/pm_agent/confidence.py:6-7]().
2.  **Phase 2: Implementation** - Task execution with token budget allocation based on complexity [src/superclaude/pm_agent/token_budget.py:1-40]().
3.  **Phase 3: SelfCheckProtocol** - Post-execution validation with evidence requirements (94% hallucination detection rate) [src/superclaude/pm_agent/self_check.py:1-40]().
4.  **Continuous Learning: ReflexionPattern** - Records failures to prevent error recurrence (<10% recurrence rate) [src/superclaude/pm_agent/reflexion.py:10-12]().

**Sources**: [src/superclaude/pm_agent/confidence.py:1-20](), [src/superclaude/pm_agent/self_check.py:1-20](), [src/superclaude/pm_agent/reflexion.py:1-24]()

---

## PM Agent Architecture

The following diagram bridges the Natural Language "Quality System" concepts to the specific Python classes and storage entities in the codebase.

### System Entity Map
```mermaid
graph TB
    subgraph "Natural Language Space (Workflow)"
        Request["User Request"]
        Pre["Pre-Implementation Check"]
        Exec["Intelligent Execution"]
        Post["Post-Implementation Check"]
        Learn["Error Learning"]
    end

    subgraph "Code Entity Space (Python Classes)"
        CC["ConfidenceChecker<br/>(confidence.py)"]
        IEE["intelligent_execute<br/>(execution/__init__.py)"]
        SCP["SelfCheckProtocol<br/>(self_check.py)"]
        RP["ReflexionPattern<br/>(reflexion.py)"]
        SCE["SelfCorrectionEngine<br/>(self_correction.py)"]
    end

    subgraph "Storage Space (Local Files)"
        RefJSON["docs/memory/reflexion.json"]
        SolJSONL["docs/memory/solutions_learned.jsonl"]
        MetJSONL["docs/memory/workflow_metrics.jsonl"]
    end

    Request --> CC
    Pre --> CC
    CC --> IEE
    Exec --> IEE
    IEE --> SCP
    Post --> SCP
    SCP --> Learn
    Learn --> RP
    Learn --> SCE
    RP --> SolJSONL
    SCE --> RefJSON
    IEE --> MetJSONL
```
**Sources**: [src/superclaude/pm_agent/confidence.py:27-33](), [src/superclaude/execution/__init__.py:41-47](), [src/superclaude/pm_agent/self_check.py:27-33](), [src/superclaude/pm_agent/reflexion.py:32-37](), [src/superclaude/execution/self_correction.py:71-81]()

---

## ConfidenceChecker: Pre-Execution Quality Gate

### Purpose
The `ConfidenceChecker` assesses confidence level before starting implementation to prevent wasted work. It spends 100-200 tokens on investigation to potentially save 5,000-50,000 tokens on wrong-direction implementation [src/superclaude/pm_agent/confidence.py:6-7]().

### Implementation
The checker is implemented in [src/superclaude/pm_agent/confidence.py]() and performs a 5-point weighted assessment [src/superclaude/pm_agent/confidence.py:43-59]():

| Check | Weight | Purpose | Method |
| :--- | :--- | :--- | :--- |
| **No Duplicates** | 25% | Search codebase for existing implementations | `_no_duplicates()` |
| **Architecture** | 25% | Verify alignment with `CLAUDE.md` or tech stack | `_architecture_compliant()` |
| **Official Docs** | 20% | Confirm official documentation is referenced | `_has_official_docs()` |
| **OSS Reference** | 15% | Find working open-source implementations | `_has_oss_reference()` |
| **Root Cause** | 15% | Validate problem analysis completeness | `_root_cause_identified()` |

**Sources**: [src/superclaude/pm_agent/confidence.py:63-97](), [src/superclaude/pm_agent/confidence.py:103-160]()

### Confidence Thresholds
The system logic follows strict thresholds for proceeding [src/superclaude/pm_agent/confidence.py:9-12]():
*   **High (≥90%)**: Proceed immediately [src/superclaude/pm_agent/confidence.py:35-36]().
*   **Medium (70-89%)**: Present options/trade-offs to the user [src/superclaude/pm_agent/confidence.py:37-38]().
*   **Low (<70%)**: STOP and request clarification [src/superclaude/pm_agent/confidence.py:39-40]().

**Sources**: [src/superclaude/pm_agent/confidence.py:27-41]()

---

## SelfCheckProtocol: Post-Execution Validation

### Purpose
The `SelfCheckProtocol` validates implementations after completion using evidence-based verification. It achieves 94% hallucination detection accuracy through "The Four Questions" [src/superclaude/pm_agent/self_check.py:1-20]().

### Implementation Logic
The protocol is implemented in [src/superclaude/pm_agent/self_check.py](). It requires specific evidence for each check:

1.  **Q1: Are all tests passing?** Requires actual test output [src/superclaude/pm_agent/self_check.py:14-15]().
2.  **Q2: Are all requirements met?** Cross-references against the task checklist [src/superclaude/pm_agent/self_check.py:16-17]().
3.  **Q3: No assumptions?** Validates that no unverified assumptions were made [src/superclaude/pm_agent/self_check.py:18-19]().
4.  **Q4: Is there evidence?** Confirms test results, code changes, and validation are present [src/superclaude/pm_agent/self_check.py:20-21]().

**Sources**: [src/superclaude/pm_agent/self_check.py:1-25]()

---

## ReflexionPattern: Error Learning

### Purpose
The `ReflexionPattern` implements cross-session error learning. It records failures, searches for similar past errors, and applies known solutions to achieve <10% error recurrence rate [src/superclaude/pm_agent/reflexion.py:1-12]().

### Search Strategy
The reflexion pattern uses a two-tier search approach [src/superclaude/pm_agent/reflexion.py:76-90]():

1.  **Mindbase MCP (Primary)**: Semantic search via MCP server (if available) [src/superclaude/pm_agent/reflexion.py:93-96]().
2.  **Local Search (Fallback)**: Grep-based text search in `solutions_learned.jsonl` [src/superclaude/pm_agent/reflexion.py:98-100]().

### Execution Integration
The `intelligent_execute` function in [src/superclaude/execution/__init__.py]() orchestrates the full quality loop.

### Execution Engine Data Flow
```mermaid
sequenceDiagram
    participant CLI as "CLI/User"
    participant IE as "intelligent_execute"
    participant RE as "ReflectionEngine"
    participant PE as "ParallelExecutor"
    participant SCE as "SelfCorrectionEngine"
    participant Mem as "ReflexionMemory"

    CLI->>IE: Task Request
    IE->>RE: reflect(task, context)
    RE->>RE: 3-Stage Check (Clarity, Mistakes, Context)
    RE-->>IE: ConfidenceScore (should_proceed?)
    
    alt Confidence < 70%
        IE-->>CLI: BLOCKED (Show Blockers)
    else Confidence >= 70%
        IE->>PE: plan(tasks)
        PE-->>IE: ExecutionPlan
        IE->>PE: execute(plan)
        PE-->>IE: results (with failures)
        
        loop For Each Failure
            IE->>SCE: analyze_root_cause(task, failure)
            SCE->>Mem: Find similar past failures
            SCE->>SCE: Generate prevention_rule
            SCE->>Mem: learn_and_prevent(task, failure, root_cause)
        end
        IE-->>CLI: Execution Results
    end
```
**Sources**: [src/superclaude/execution/__init__.py:41-178](), [src/superclaude/execution/reflection.py:90-154](), [src/superclaude/execution/self_correction.py:116-165]()

---

## TokenBudgetManager: Resource Control

### Purpose
The `TokenBudgetManager` allocates token budgets based on task complexity to prevent token waste [src/superclaude/pm_agent/token_budget.py:1-10]().

### Complexity Levels
The system defines 5 complexity levels with corresponding token targets [docs/memory/pm_context.md:33-40]():

| Level | Token Range | Task Examples |
| :--- | :--- | :--- |
| **Ultra-Light** | 100-500 | progress, status, update |
| **Light** | 500-2K | typo, rename, comment |
| **Medium** | 2-5K | bug, fix, refactor |
| **Heavy** | 5-20K | feature, architecture |
| **Ultra-Heavy** | 20K+ | redesign, migration |

**Sources**: [docs/memory/pm_context.md:33-40](), [docs/memory/token_efficiency_validation.md:19-24]()

---

## Workflow Metrics and Optimization

### Purpose
The workflow metrics system tracks task performance for continuous optimization through A/B testing. Metrics are stored in `docs/memory/workflow_metrics.jsonl` [docs/memory/pm_context.md:49-53]().

### A/B Testing Strategy
The framework uses an **ε-greedy** strategy [docs/memory/pm_context.md:53]():
*   **80% Best Workflow**: Uses the currently most efficient proven path [docs/memory/token_efficiency_validation.md:112]().
*   **20% Experimental**: Tests new context-loading or execution patterns [docs/memory/token_efficiency_validation.md:113]().

**Sources**: [docs/memory/pm_context.md:49-54](), [docs/memory/token_efficiency_validation.md:109-117]()

---

## Testing with PM Quality Patterns

SuperClaude provides a `pytest` plugin that exposes these quality patterns as fixtures and markers [src/superclaude/pytest_plugin.py:1-10]().

### Available Fixtures
*   `confidence_checker`: Instance of `ConfidenceChecker` [src/superclaude/pytest_plugin.py:45-55]().
*   `self_check_protocol`: Instance of `SelfCheckProtocol` [src/superclaude/pytest_plugin.py:58-68]().
*   `reflexion_pattern`: Instance of `ReflexionPattern` [src/superclaude/pytest_plugin.py:71-81]().
*   `token_budget`: Instance of `TokenBudgetManager` (reads `@pytest.mark.complexity`) [src/superclaude/pytest_plugin.py:84-102]().

### Available Markers
*   `@pytest.mark.confidence_check`: Runs pre-test confidence assessment and skips if < 70% [src/superclaude/pytest_plugin.py:136-158]().
*   `@pytest.mark.reflexion`: Records test failures into the reflexion memory [src/superclaude/pytest_plugin.py:160-184]().
*   `@pytest.mark.complexity("level")`: Sets the token budget for the test [src/superclaude/pytest_plugin.py:99-102]().

**Sources**: [src/superclaude/pytest_plugin.py:20-42](), [src/superclaude/pytest_plugin.py:136-184]()

---

# Page: Memory and Learning Systems

# Memory and Learning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/pm-agent-auto-activation.md](docs/architecture/pm-agent-auto-activation.md)
- [docs/architecture/pm-agent-responsibility-cleanup.md](docs/architecture/pm-agent-responsibility-cleanup.md)
- [docs/mcp/mcp-integration-policy.md](docs/mcp/mcp-integration-policy.md)
- [docs/mcp/mcp-optional-design.md](docs/mcp/mcp-optional-design.md)
- [docs/memory/README.md](docs/memory/README.md)
- [docs/memory/WORKFLOW_METRICS_SCHEMA.md](docs/memory/WORKFLOW_METRICS_SCHEMA.md)
- [docs/memory/last_session.md](docs/memory/last_session.md)
- [docs/memory/next_actions.md](docs/memory/next_actions.md)
- [docs/memory/patterns_learned.jsonl](docs/memory/patterns_learned.jsonl)
- [docs/memory/pm_context.md](docs/memory/pm_context.md)
- [docs/memory/reflexion.jsonl.example](docs/memory/reflexion.jsonl.example)
- [docs/memory/solutions_learned.jsonl](docs/memory/solutions_learned.jsonl)
- [docs/memory/token_efficiency_validation.md](docs/memory/token_efficiency_validation.md)
- [docs/mistakes/test_database_connection-2025-11-11.md](docs/mistakes/test_database_connection-2025-11-11.md)
- [docs/mistakes/test_database_connection-2025-11-14.md](docs/mistakes/test_database_connection-2025-11-14.md)
- [docs/mistakes/test_reflexion_with_real_exception-2025-11-11.md](docs/mistakes/test_reflexion_with_real_exception-2025-11-11.md)
- [docs/mistakes/test_reflexion_with_real_exception-2025-11-14.md](docs/mistakes/test_reflexion_with_real_exception-2025-11-14.md)
- [docs/mistakes/unknown-2025-11-11.md](docs/mistakes/unknown-2025-11-11.md)
- [docs/mistakes/unknown-2025-11-14.md](docs/mistakes/unknown-2025-11-14.md)
- [docs/reference/pm-agent-autonomous-reflection.md](docs/reference/pm-agent-autonomous-reflection.md)
- [docs/research/llm-agent-token-efficiency-2025.md](docs/research/llm-agent-token-efficiency-2025.md)
- [docs/research/pm-mode-performance-analysis.md](docs/research/pm-mode-performance-analysis.md)
- [docs/research/reflexion-integration-2025.md](docs/research/reflexion-integration-2025.md)
- [docs/user-guide/memory-system.md](docs/user-guide/memory-system.md)

</details>



## Purpose and Scope

This document describes the Memory and Learning Systems in the SuperClaude Framework, which enable the PM Agent to learn from past errors, optimize workflows, and improve performance across sessions. The system consists of local file-based memory (`ReflexionMemory`), optional external semantic search (Mindbase MCP), workflow metrics collection, and a documentation feedback loop.

The primary goal is to solve the "token explosion" problem caused by repeating mistakes and to establish an evidence-based culture of "showing proof" for all implementations.

---

## System Architecture Overview

The Memory and Learning Systems operate across three tiers: local file storage (always available), optional external memory (Mindbase MCP), and documentation evolution (behavioral feedback).

Title: Memory System Tiered Architecture
```mermaid
graph TB
    subgraph "Input Sources"
        ERROR["Error Events"]
        IMPL["Implementation Results"]
        METRICS["Performance Metrics"]
    end
    
    subgraph "Memory Tier 1: Local Files (Always Available)"
        REFLEXION["reflexion.jsonl<br/>Error patterns & solutions"]
        SOLUTIONS["solutions_learned.jsonl<br/>Detailed error logs"]
        WORKFLOW["workflow_metrics.jsonl<br/>A/B testing data"]
        MISTAKES["docs/mistakes/<br/>Formatted reports"]
    end
    
    subgraph "Memory Tier 2: External (Optional)"
        MINDBASE["Mindbase MCP<br/>PostgreSQL + pgvector<br/>Semantic search"]
        SERENA["Serena MCP<br/>Code understanding<br/>Session persistence"]
    end
    
    subgraph "Memory Tier 3: Documentation Evolution"
        CLAUDEMD["CLAUDE.md"]
        PLANNINGMD["PLANNING.md"]
        KNOWLEDGEMD["KNOWLEDGE.md"]
        TASKMD["TASK.md"]
    end
    
    subgraph "Processing Layer"
        REFLEXION_PATTERN["ReflexionPattern<br/>superclaude/pm_agent/reflexion.py"]
        METRICS_ANALYZER["Metrics Analyzer<br/>Statistical validation"]
    end
    
    subgraph "Learning Outcomes"
        ERROR_PREVENTION["Error Prevention<br/><10% recurrence"]
        WORKFLOW_OPT["Workflow Optimization<br/>A/B tested improvements"]
        BEHAVIOR_CHANGE["Behavior Changes<br/>Next session benefits"]
    end
    
    ERROR --> REFLEXION_PATTERN
    IMPL --> REFLEXION_PATTERN
    METRICS --> METRICS_ANALYZER
    
    REFLEXION_PATTERN --> REFLEXION
    REFLEXION_PATTERN --> SOLUTIONS
    REFLEXION_PATTERN --> MISTAKES
    REFLEXION_PATTERN -.->|"Optional"| MINDBASE
    
    METRICS_ANALYZER --> WORKFLOW
    
    REFLEXION --> ERROR_PREVENTION
    SOLUTIONS --> ERROR_PREVENTION
    MINDBASE -.-> ERROR_PREVENTION
    
    WORKFLOW --> WORKFLOW_OPT
    
    ERROR_PREVENTION --> CLAUDEMD
    ERROR_PREVENTION --> KNOWLEDGEMD
    WORKFLOW_OPT --> PLANNINGMD
    
    CLAUDEMD --> BEHAVIOR_CHANGE
    KNOWLEDGEMD --> BEHAVIOR_CHANGE
    PLANNINGMD --> BEHAVIOR_CHANGE
```

Sources: [docs/memory/pm_context.md:17-60](), [docs/mcp/mcp-integration-policy.md:9-31](), [docs/reference/pm-agent-autonomous-reflection.md:68-232]()

---

## ReflexionMemory: Built-in Local Storage

`ReflexionMemory` is the core memory system, implemented as local JSONL files that persist error patterns and solutions within each repository. It is "Always Available" and does not require external MCP servers.

### Storage Location and Purpose

| File | Purpose | Format | Size Limit |
|------|---------|--------|------------|
| `docs/memory/reflexion.jsonl` | Error patterns with keyword-based search | JSONL (append-only) | None |
| `docs/memory/solutions_learned.jsonl` | Detailed error logs with traceback | JSONL (append-only) | None |
| `docs/mistakes/*.md` | Human-readable mistake reports | Markdown | Per-file |

### Schema: solutions_learned.jsonl

The `solutions_learned.jsonl` file stores comprehensive error details used for debugging and solution retrieval [docs/memory/solutions_learned.jsonl:1-40]().

```json
{
  "test_name": "test_database_connection",
  "error_type": "ConnectionError",
  "error_message": "Could not connect to database",
  "solution": "Ensure database is running and credentials are correct",
  "timestamp": "2025-11-11T18:05:14.947103"
}
```

### Human-Readable Mistake Records

For every recorded error, the system generates a Markdown report in `docs/mistakes/` to facilitate human review and documentation updates [docs/mistakes/test_database_connection-2025-11-14.md:1-45]().

Sources: [docs/memory/pm_context.md:55-63](), [docs/memory/solutions_learned.jsonl:1-40](), [docs/mcp/mcp-integration-policy.md:11-31]()

---

## ReflexionPattern Implementation

The `ReflexionPattern` class (located in `superclaude/core/pm_init/reflexion_memory.py`) orchestrates error learning and solution retrieval [docs/mcp/mcp-integration-policy.md:25-29]().

Title: ReflexionPattern Logic Flow
```mermaid
graph TB
    ERROR_DETECTED["Error Detected<br/>Exception or Test Failure"]
    
    SEARCH_PAST["search_past_errors()<br/>reflexion_memory.py"]
    
    TOOL_SELECTION{"Automatic Tool Selection<br/>Claude chooses best available"}
    
    MINDBASE_SEARCH["mindbase_search<br/>Semantic similarity"]
    REFLEXION_SEARCH["ReflexionMemory<br/>Keyword matching (50% overlap)"]
    
    FOUND{"Similar Error<br/>Found?"}
    
    APPLY_SOLUTION["Apply Known Solution<br/>0 additional tokens"]
    
    ROOT_CAUSE["Root Cause Investigation<br/>record_error()"]
    
    PERSIST_LOCAL["Persist Locally<br/>reflexion.jsonl<br/>solutions_learned.jsonl<br/>docs/mistakes/"]
    
    PERSIST_EXTERNAL["Persist Externally<br/>mindbase_store<br/>(if available)"]
    
    NEXT_IMPL["Next Implementation<br/>Prevents recurrence"]
    
    ERROR_DETECTED --> SEARCH_PAST
    SEARCH_PAST --> TOOL_SELECTION
    
    TOOL_SELECTION -->|"airis-mcp-gateway<br/>installed"| MINDBASE_SEARCH
    TOOL_SELECTION -->|"Always available"| REFLEXION_SEARCH
    
    MINDBASE_SEARCH --> FOUND
    REFLEXION_SEARCH --> FOUND
    
    FOUND -->|"Yes"| APPLY_SOLUTION
    FOUND -->|"No"| ROOT_CAUSE
    
    APPLY_SOLUTION --> NEXT_IMPL
    
    ROOT_CAUSE --> PERSIST_LOCAL
    ROOT_CAUSE -.->|"Optional"| PERSIST_EXTERNAL
    
    PERSIST_LOCAL --> NEXT_IMPL
    PERSIST_EXTERNAL -.-> NEXT_IMPL
```

### Key Implementation Details
- **Search Logic**: Uses keyword-based matching with a **50% overlap threshold** [docs/mcp/mcp-integration-policy.md:28-28]().
- **Persistence**: Errors are recorded in both JSONL format for machine reading and Markdown for human consumption [docs/reference/pm-agent-autonomous-reflection.md:223-226]().
- **Token Efficiency**: Applying a known solution results in **0 additional tokens** spent on investigation [docs/reference/pm-agent-autonomous-reflection.md:208-208]().

Sources: [docs/mcp/mcp-integration-policy.md:11-31](), [docs/reference/pm-agent-autonomous-reflection.md:185-232](), [docs/research/reflexion-integration-2025.md:80-105]()

---

## Mindbase MCP Integration (Optional)

`mindbase` is an optional MCP enhancement provided via the `airis-mcp-gateway`. It provides semantic search (using `qwen3-embedding:8b`) and cross-project knowledge sharing [docs/mcp/mcp-integration-policy.md:33-50]().

### Capabilities
- **Semantic Search**: Replaces keyword matching with vector-based similarity [docs/mcp/mcp-integration-policy.md:42-43]().
- **Persistence**: Stores all conversation history in a PostgreSQL database with `pgvector` [docs/mcp/mcp-integration-policy.md:42-42]().
- **Token Savings**: Provides an additional **10-15% savings** over the built-in `ReflexionMemory` [docs/memory/pm_context.md:57-59]().

### Graceful Degradation
If `mindbase` is not available (e.g., "minimal" profile in `airis-mcp-gateway`), the PM Agent automatically falls back to the built-in `ReflexionMemory` [docs/mcp/mcp-integration-policy.md:60-66]().

Sources: [docs/mcp/mcp-integration-policy.md:33-66](), [docs/memory/pm_context.md:55-60](), [docs/memory/token_efficiency_validation.md:97-105]()

---

## Workflow Metrics and Continuous Optimization

SuperClaude tracks every workflow execution to enable data-driven A/B testing and token optimization [docs/memory/WORKFLOW_METRICS_SCHEMA.md:1-5]().

### Metrics Schema (`workflow_metrics.jsonl`)
The system logs structured data for every session [docs/memory/WORKFLOW_METRICS_SCHEMA.md:11-28]():

```json
{
  "timestamp": "2025-10-17T01:54:21+09:00",
  "session_id": "abc123def456",
  "task_type": "typo_fix",
  "complexity": "light",
  "workflow_id": "progressive_v3_layer2",
  "layers_used": [0, 1, 2],
  "tokens_used": 650,
  "time_ms": 1800,
  "success": true
}
```

### A/B Testing Framework
The framework uses an **ε-greedy strategy** for optimization [docs/memory/WORKFLOW_METRICS_SCHEMA.md:231-245]():
- **80% (Current Best)**: Uses the proven most efficient workflow for the task type.
- **20% (Experimental)**: Tests new workflow variants (e.g., `experimental_parallel_layer3`).
- **Promotion**: A variant is promoted if it shows statistically significant improvement (p < 0.05) after 20 trials [docs/memory/WORKFLOW_METRICS_SCHEMA.md:211-212]().

### Analysis Scripts
- `scripts/analyze_workflow_metrics.py`: Generates weekly reports on token usage and success rates [docs/memory/last_session.md:85-100]().
- `scripts/ab_test_workflows.py`: Performs statistical t-tests to compare workflow variants [docs/memory/last_session.md:102-118]().

Sources: [docs/memory/WORKFLOW_METRICS_SCHEMA.md:1-245](), [docs/memory/token_efficiency_validation.md:37-43](), [docs/memory/last_session.md:50-118]()

---

## Token Efficiency Benchmarks

The transition to a progressive loading and memory-aware architecture has resulted in significant token reductions [docs/memory/token_efficiency_validation.md:68-84]().

| Task Complexity | OLD Tokens | NEW Tokens | Reduction |
|-----------------|------------|------------|-----------|
| Ultra-Light     | 2,300      | 850-1,150  | 63-72%    |
| Light           | 3,500      | 1,350      | 61%       |
| Medium          | 7,100      | 3,850      | 46%       |
| Heavy           | 17,300     | 10,350     | 40%       |

**Memory Integration Savings**:
- **ReflexionMemory**: 20-35% reduction vs. no memory [docs/memory/token_efficiency_validation.md:95-95]().
- **Mindbase Enhancement**: Additional 10-15% reduction [docs/memory/token_efficiency_validation.md:100-100]().

Sources: [docs/memory/token_efficiency_validation.md:57-106](), [docs/research/llm-agent-token-efficiency-2025.md:131-161](), [docs/memory/pm_context.md:71-79]()

---

## Documentation and Knowledge Feedback Loop

Learnings from the memory system are systematically fed back into the codebase's documentation to prevent future errors at the "Natural Language" level.

Title: Knowledge Propagation Flow
```mermaid
graph LR
    subgraph "Execution Space"
        ERR["Error in Test/Bash"]
        RM["ReflexionMemory"]
    end
    
    subgraph "Natural Language Space"
        MISTAKE["docs/mistakes/*.md"]
        KNOWLEDGE["KNOWLEDGE.md"]
        CLAUDE["CLAUDE.md"]
    end
    
    ERR --> RM
    RM --> MISTAKE
    MISTAKE -->|"Manual/AI Review"| KNOWLEDGE
    KNOWLEDGE -->|"Policy Update"| CLAUDE
    CLAUDE -->|"Context Injection"| ERR
```

### Update Triggers
1. **Mistake Recorded**: A new `.md` file is created in `docs/mistakes/` [docs/reference/pm-agent-autonomous-reflection.md:225-225]().
2. **Weekly Analysis**: The `analyze_workflow_metrics.py` script identifies recurring failure patterns [docs/memory/WORKFLOW_METRICS_SCHEMA.md:217-229]().
3. **Knowledge Capture**: Successful solutions are moved from `solutions_learned.jsonl` into the project's permanent `KNOWLEDGE.md` or `CLAUDE.md` to update agent behavior [docs/research/reflexion-integration-2025.md:74-79]().

Sources: [docs/research/reflexion-integration-2025.md:54-107](), [docs/reference/pm-agent-autonomous-reflection.md:185-232](), [docs/memory/last_session.md:153-200]()

---

# Page: Testing with SuperClaude

# Testing with SuperClaude

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [docs/capability-mapping-v5.md](docs/capability-mapping-v5.md)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)
- [src/superclaude/cli/install_commands.py](src/superclaude/cli/install_commands.py)
- [src/superclaude/cli/install_mcp.py](src/superclaude/cli/install_mcp.py)
- [src/superclaude/cli/main.py](src/superclaude/cli/main.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_pytest_plugin.py](tests/integration/test_pytest_plugin.py)
- [tests/unit/test_cli_install.py](tests/unit/test_cli_install.py)
- [tests/unit/test_confidence.py](tests/unit/test_confidence.py)
- [tests/unit/test_parallel.py](tests/unit/test_parallel.py)
- [tests/unit/test_reflection.py](tests/unit/test_reflection.py)
- [tests/unit/test_reflexion.py](tests/unit/test_reflexion.py)
- [tests/unit/test_self_check.py](tests/unit/test_self_check.py)
- [tests/unit/test_token_budget.py](tests/unit/test_token_budget.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure and quality assurance mechanisms provided by the SuperClaude Framework. It covers the **pytest plugin integration**, **custom markers**, **test fixtures**, and the **PM Agent quality gates** that enforce systematic workflows. SuperClaude enhances standard Python testing by integrating AI-specific validation patterns like hallucination detection, confidence assessment, and error learning.

For information about **developing tests and CI/CD workflows**, see [5.3. Testing and CI/CD Pipeline]().  
For technical details on **PM Agent quality patterns**, see [4.3. PM Agent Quality Patterns]().

---

## pytest Plugin Architecture

SuperClaude provides an **auto-loaded pytest plugin** that integrates PM Agent patterns directly into the testing workflow. The plugin is automatically discovered and activated when the `superclaude` package is installed.

### Plugin Registration

The plugin is registered via the `pytest11` entry point in `pyproject.toml` [pyproject.toml:65-67]():

```toml
[project.entry-points.pytest11]
superclaude = "superclaude.pytest_plugin"
```

When pytest runs, it automatically loads `superclaude.pytest_plugin` and makes all fixtures and hooks available without requiring explicit imports.

### Core Fixtures

The plugin provides specialized fixtures that implement PM Agent quality patterns [src/superclaude/__init__.py:11-21]():

| Fixture | Class | Purpose |
|---------|-------|---------|
| `confidence_checker` | `ConfidenceChecker` | Pre-execution confidence assessment to prevent wrong-direction work. |
| `self_check_protocol` | `SelfCheckProtocol` | Post-implementation validation requiring concrete evidence. |
| `reflexion_pattern` | `ReflexionPattern` | Error learning system that searches for known solutions before investigating. |
| `token_budget` | `TokenBudgetManager` | Manages resource allocation based on task complexity. |

**Sources:** [pyproject.toml:65-67](), [src/superclaude/__init__.py:11-21](), [src/superclaude/pytest_plugin.py:45-100]()

### Custom Test Markers

The framework registers custom markers in `pyproject.toml` [pyproject.toml:108-117]() to organize and filter AI-enhanced tests:

| Marker | Description |
|--------|-------------|
| `unit` | Standard unit tests (auto-applied to `tests/unit/`). |
| `integration` | Integration tests (auto-applied to `tests/integration/`). |
| `hallucination` | Tests specifically designed to detect AI hallucinations. |
| `confidence_check` | Triggers pre-execution assessment; skips test if confidence < 70%. |
| `self_check` | Triggers post-implementation validation protocol. |
| `reflexion` | Enables error learning and prevention logic. |
| `complexity` | Sets task complexity level (`simple`, `medium`, `complex`). |

**Sources:** [pyproject.toml:108-117](), [tests/unit/test_confidence.py:163-164]()

---

## Three-Phase Quality Gate System

SuperClaude implements a **three-phase quality gate system** that validates code before, during, and after execution. This bridges the "Natural Language Space" (intents and requirements) to the "Code Entity Space" (actual test execution and validation).

### Quality Gate Flow Diagram

```mermaid
graph TB
    subgraph "Phase 1: Pre-Execution (Intent Space)"
        START["/sc:task or pytest start"]
        CONF["ConfidenceChecker.assess()"]
        GATE1{"Confidence >= 70%?"}
        STOP["SKIP / REQUEST CLARIFICATION"]
    end
    
    subgraph "Phase 2: Execution (Code Space)"
        EXEC["pytest.runtest_protocol()"]
        IMPL["Code Implementation / Execution"]
    end
    
    subgraph "Phase 3: Post-Execution (Validation Space)"
        SELF["SelfCheckProtocol.validate()"]
        GATE2{"Evidence Valid?"}
        PASS["✅ Test PASSED"]
        FAIL["❌ Test FAILED"]
    end
    
    subgraph "Learning Loop"
        REFLEX["ReflexionPattern.record_error()"]
        MEM["docs/memory/solutions_learned.jsonl"]
    end
    
    START --> CONF
    CONF --> GATE1
    GATE1 -->|No| STOP
    GATE1 -->|Yes| EXEC
    EXEC --> IMPL
    IMPL --> SELF
    SELF --> GATE2
    GATE2 -->|Yes| PASS
    GATE2 -->|No| FAIL
    FAIL --> REFLEX
    REFLEX --> MEM
    MEM -.->|Known solution| CONF
```

**Sources:** [src/superclaude/pm_agent/confidence.py:42-100](), [src/superclaude/pm_agent/self_check.py:1-50](), [src/superclaude/pm_agent/reflexion.py:1-24]()

---

## ConfidenceChecker: Pre-Execution Assessment

The `ConfidenceChecker` performs **pre-execution confidence assessment** to prevent wrong-direction work. It evaluates weighted criteria before allowing test execution to proceed [src/superclaude/pm_agent/confidence.py:42-100]().

### Scoring Algorithm and Logic

The `assess()` method calculates a score from 0.0 to 1.0 based on five criteria [tests/unit/test_confidence.py:15-25]():

| Method | Weight | Logic |
|--------|--------|-------|
| `_no_duplicates()` | 25% | Checks `duplicate_check_complete` flag. |
| `_architecture_compliant()` | 25% | Checks `architecture_check_complete` flag. |
| `_has_official_docs()` | 20% | Checks `official_docs_verified` flag. |
| `_has_oss_reference()` | 15% | Checks `oss_reference_complete` flag. |
| `_root_cause_identified()` | 15% | Checks `root_cause_identified` flag. |

### Implementation Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        CLASS["class ConfidenceChecker"]
        M1["_no_duplicates()"]
        M2["_architecture_compliant()"]
        M3["_has_official_docs()"]
    end
    
    subgraph "Natural Language Context"
        K1["'I have checked for existing code'"]
        K2["'This follows project architecture'"]
        K3["'I read the official library docs'"]
    end
    
    K1 --> M1
    K2 --> M2
    K3 --> M3
    M1 & M2 & M3 --> CLASS
```

**Sources:** [src/superclaude/pm_agent/confidence.py:42-160](), [tests/unit/test_confidence.py:12-67]()

---

## SelfCheckProtocol: Post-Execution Validation

The `SelfCheckProtocol` implements **post-execution validation** with mandatory evidence requirements. It targets the "hallucination" problem by requiring concrete proof that tests pass and requirements are met [src/superclaude/pm_agent/self_check.py:1-50]().

### Mandatory Validation Questions
The protocol requires answers to four core questions, typically provided in the test context [tests/conftest.py:52-72]():
1. **Are all tests passing?** (Requires actual test output).
2. **Are all requirements met?** (Requires a checklist).
3. **Are assumptions verified?** (Requires documentation links).
4. **Is there concrete evidence?** (Requires file references/diffs).

**Sources:** [src/superclaude/pm_agent/self_check.py:1-50](), [tests/conftest.py:52-72]()

---

## ReflexionPattern: Error Learning System

The `ReflexionPattern` implements **cross-session error learning** to prevent recurring mistakes. It searches past errors first before investigating new problems [src/superclaude/pm_agent/reflexion.py:1-24]().

### Memory File Interaction
- **Input:** Error signatures generated from failed tests [src/superclaude/pm_agent/reflexion.py:56-110]().
- **Storage:** `docs/memory/solutions_learned.jsonl` and `docs/memory/patterns_learned.jsonl` [pyproject.toml:6.2]().
- **Output:** Solution recommendations for the current session.

**Sources:** [src/superclaude/pm_agent/reflexion.py:1-110](), [tests/unit/test_reflexion.py:1-50]()

---

## Parallel Execution Testing

SuperClaude includes a `ParallelExecutor` for concurrent task processing, which is tested for dependency resolution and speedup calculation [tests/unit/test_parallel.py:1-20]().

### Execution Plan Logic
The `ParallelExecutor` generates an `ExecutionPlan` by grouping independent tasks [tests/unit/test_parallel.py:78-91]():
- **Wave-Checkpoint-Wave:** Independent tasks are grouped together; dependent tasks wait for their dependencies to complete [tests/unit/test_parallel.py:107-136]().
- **Circular Dependency Detection:** The planner raises a `ValueError` if tasks depend on each other in a loop [tests/unit/test_parallel.py:150-160]().

**Sources:** [src/superclaude/execution/parallel.py:12-20](), [tests/unit/test_parallel.py:75-160]()

---

## Running Tests

### Standard Pytest Usage
Since SuperClaude uses the `uv` package manager, tests should be run using `uv run pytest`.

```bash
# Run all tests
uv run pytest

# Run with specific markers
uv run pytest -m confidence_check
uv run pytest -m reflexion

# Run with coverage (configured in pyproject.toml)
uv run pytest --cov=superclaude
```

### Coverage Configuration
Coverage is configured to omit test files and internal caches to provide an accurate view of framework health [pyproject.toml:119-126]().

**Sources:** [pyproject.toml:98-141](), [tests/unit/test_cli_install.py:168-181]()

---

# Page: Advanced Patterns

# Advanced Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/task-tool-parallel-execution-results.md](docs/research/task-tool-parallel-execution-results.md)
- [plugins/superclaude/skills/brainstorm/SKILL.md](plugins/superclaude/skills/brainstorm/SKILL.md)
- [plugins/superclaude/skills/deep-research/SKILL.md](plugins/superclaude/skills/deep-research/SKILL.md)
- [plugins/superclaude/skills/token-efficiency/SKILL.md](plugins/superclaude/skills/token-efficiency/SKILL.md)

</details>



## Purpose and Scope

This page documents advanced usage patterns for the SuperClaude Framework, focusing on mechanisms that extend beyond basic command execution. It details the implementation of true parallel execution via the Task tool, sophisticated task orchestration through specialized modes, the Socratic learning system, and the progressive context loading architecture. These patterns are designed to overcome Python GIL limitations and optimize token efficiency while maintaining high execution quality.

---

## Parallel Execution Patterns

### Task Tool vs. Threading Parallelism

SuperClaude provides two distinct parallel execution strategies. Research and benchmarking have demonstrated that traditional Python threading is limited by the Global Interpreter Lock (GIL), often resulting in performance degradation (0.91x speedup). In contrast, the **Task Tool** implementation achieves true API-level parallelism with a 3.5x to 4.1x speedup.

| Metric | Threading-Based | Task Tool-Based |
| :--- | :--- | :--- |
| **Implementation** | `ThreadPoolExecutor` | Multi-Task Tool Calls |
| **Constraint** | Python GIL (Single-threaded) | None (Independent API calls) |
| **Speedup** | ~0.9x (Slower due to overhead) | **~4.1x (True Parallelism)** |
| **Scalability** | Limited by CPU/IO overhead | Excellent (N tasks = N APIs) |

**Sources**: [docs/research/task-tool-parallel-execution-results.md:15-66](), [docs/research/task-tool-parallel-execution-results.md:195-216]()

### The Task Tool Parallel Indexer

The `task_parallel_indexer.py` utilizes a single message containing multiple `Task` tool calls. This allows Claude Code to orchestrate multiple agents (e.g., "Explore") simultaneously across different repository domains.

```mermaid
graph TD
    subgraph "Claude Code Orchestration Space"
        CC["Claude Code Engine"]
    end

    subgraph "Code Entity Space: task_parallel_indexer.py"
        T1["Task 1: Code Structure"]
        T2["Task 2: Documentation"]
        T3["Task 3: Configuration"]
        T4["Task 4: Tests"]
        T5["Task 5: Scripts"]
    end

    CC -- "Simultaneous Tool Calls" --> T1
    CC -- "Simultaneous Tool Calls" --> T2
    CC -- "Simultaneous Tool Calls" --> T3
    CC -- "Simultaneous Tool Calls" --> T4
    CC -- "Simultaneous Tool Calls" --> T5

    T1 & T2 & T3 & T4 & T5 --> Results["Aggregated JSON Analysis"]
```

**Sources**: [docs/research/task-tool-parallel-execution-results.md:47-59](), [docs/research/task-tool-parallel-execution-results.md:76-189]()

---

## Specialized Behavioral Modes

SuperClaude utilizes "Modes" (defined in `SKILL.md` files) to modify the base behavior of the AI, shifting from standard execution to specialized cognitive patterns.

### Socratic Brainstorming Pattern

The `brainstorm` skill implements a Socratic dialogue pattern. Instead of making assumptions, the agent uses probing questions to uncover requirements and "diverge" ideas before "converging" on a recommendation.

*   **Key Logic**: "Ask, Don't Assume" [plugins/superclaude/skills/brainstorm/SKILL.md:12]()
*   **Technique**: "Yes, and..." thinking for idea building [plugins/superclaude/skills/brainstorm/SKILL.md:14]()
*   **Output**: Structured options with Pros/Cons/Effort/Risk assessment [plugins/superclaude/skills/brainstorm/SKILL.md:28-42]()

**Sources**: [plugins/superclaude/skills/brainstorm/SKILL.md:1-45]()

### Deep Research Protocol

The `deep-research` skill enforces a systematic investigation protocol for high-integrity information gathering.

1.  **Scope Definition**: Boundaries of the research question.
2.  **Source Gathering**: Multi-tool collection (WebSearch, WebFetch, MCP).
3.  **Evidence Evaluation**: Credibility assessment.
4.  **Synthesis**: Coherent analysis with mandatory URLs.

**Sources**: [plugins/superclaude/skills/deep-research/SKILL.md:10-16](), [plugins/superclaude/skills/deep-research/SKILL.md:18-25]()

### Token Efficiency Pattern

For large-scale operations or low-context situations, the `token-efficiency` mode activates ultra-compressed output.

*   **Abbreviation Policy**: `fn`=function, `impl`=implementation, `cfg`=config [plugins/superclaude/skills/token-efficiency/SKILL.md:13]()
*   **Target**: 30-50% token reduction [plugins/superclaude/skills/token-efficiency/SKILL.md:18]()
*   **Rule**: Skip preamble, greetings, and prose explanations [plugins/superclaude/skills/token-efficiency/SKILL.md:16-17]()

**Sources**: [plugins/superclaude/skills/token-efficiency/SKILL.md:1-19]()

---

## Progressive Context Loading

SuperClaude manages context through a 5-layer strategy, ensuring that only the necessary amount of data is loaded for a given task complexity.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["User Request"]
    end

    subgraph "Code Entity Space: pm_context.md"
        L0["Layer 0: Intent (150t)"]
        L1["Layer 1: Minimal (800t)"]
        L2["Layer 2: Target (2Kt)"]
        L3["Layer 3: Related (5Kt)"]
        L4["Layer 4: System (20Kt)"]
        L5["Layer 5: External (50Kt)"]
    end

    Req --> L0
    L0 -- "Classification" --> L1
    L1 -- "Complexity Escalation" --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
```

**Sources**: [docs/memory/pm_context.md:40-68](), [CLAUDE.md:142-156]()

---

## Task Orchestration and Delegation

### Meta-System Orchestration with /sc:spawn

The `/sc:spawn` command serves as a meta-orchestrator. It does not perform the implementation itself but decomposes a complex request into a hierarchy of sub-tasks assigned to specialized commands.

| Command | Role in Chained Workflow | Stop Condition |
| :--- | :--- | :--- |
| `/sc:brainstorm` | Requirements Discovery | Discovery Documented |
| `/sc:spawn` | Task Decomposition | Hierarchy Created |
| `/sc:design` | Architecture Planning | Design Docs Saved |
| `/sc:implement` | Code Generation | Tests Passing |

**Sources**: [src/superclaude/commands/spawn.md:40-73](), [src/superclaude/commands/brainstorm.md:102-122](), [src/superclaude/commands/design.md:86-96]()

---

## Cross-Session Learning (Reflexion)

The `ReflexionPattern` class implements a persistent memory system that records errors and their corresponding solutions in `solutions_learned.jsonl`.

*   **Similarity Matching**: When an error occurs, the system calculates a `_similarity_score` against known patterns [src/superclaude/pm_agent/reflexion.py:187-230]().
*   **Solution Retrieval**: If a match is found, the solution is applied with zero additional investigation cost [src/superclaude/pm_agent/reflexion.py:76-125]().
*   **Learning**: New errors trigger root cause analysis and are stored for future sessions [src/superclaude/pm_agent/reflexion.py:127-185]().

**Sources**: [src/superclaude/pm_agent/reflexion.py:1-250](), [KNOWLEDGE.md:34-62]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [KNOWLEDGE.md](KNOWLEDGE.md)
- [PLANNING.md](PLANNING.md)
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



## Purpose and Scope

This document provides a comprehensive technical overview of SuperClaude Framework's internal architecture, component interactions, and integration model with Claude Code. It serves as the foundation for understanding how the framework transforms Claude Code into a structured development platform through behavioral instruction injection and component orchestration.

For implementation details of specific subsystems, see:
- Core framework components and PM Agent patterns: [Core Framework Architecture](#4.1), [PM Agent Quality Patterns](#4.3)
- Progressive context loading strategy: [Progressive Context Loading](#4.2)
- Execution and optimization patterns: [Execution Framework](#4.4)
- MCP server integration: [MCP Integration Architecture](#4.5)
- Package build and distribution: [Dual Distribution System](#4.6)
- Security architecture: [Security and Validation](#4.7)
- Plugin and hook system: [Plugin and Hook System](#4.8)

**Sources**: [README.md:84-87](), [CLAUDE.md:19-46](), [PLANNING.md:9-21]()

---

## Framework Overview

SuperClaude Framework v4.3.0 is a **meta-programming configuration framework** distributed as a Python package that enhances Claude Code through three integration mechanisms:

1. **Behavioral instruction injection** via `CLAUDE.md` file read at session start [PLANNING.md:11-12]()
2. **Pytest plugin** auto-loaded via entry points providing PM Agent patterns [pyproject.toml:66-67]()
3. **Slash commands** installed to `~/.claude/commands/` directory [CLAUDE.md:68-69]()

The framework provides 30 slash commands, 20 specialized agents, 7 behavioral modes, and 8+ MCP server integrations covering the complete development lifecycle from brainstorming to deployment.

**Sources**: [README.md:70-78](), [CLAUDE.md:21-28](), [PLANNING.md:26-34]()

---

## Three-Layer Architecture

Title: Framework Layers and Code Entities
```mermaid
graph TB
    subgraph "Integration Layer"
        ClaudeCode["Claude Code IDE"]
        CLAUDE_MD["CLAUDE.md<br/>Session Instructions"]
        Commands["~/.claude/commands/sc/<br/>30 Slash Commands"]
    end
    
    subgraph "Core Framework Layer"
        PytestPlugin["src/superclaude/pytest_plugin.py<br/>Auto-loaded Entry Point"]
        
        subgraph "PM Agent Components"
            ConfidenceChecker["src/superclaude/pm_agent/confidence.py<br/>ConfidenceChecker"]
            SelfCheck["src/superclaude/pm_agent/self_check.py<br/>SelfCheckProtocol"]
            Reflexion["src/superclaude/pm_agent/reflexion.py<br/>ReflexionPattern"]
            TokenBudget["src/superclaude/pm_agent/token_budget.py<br/>TokenBudgetManager"]
        end
        
        subgraph "Execution Components"
            Parallel["src/superclaude/execution/parallel.py<br/>Wave→Checkpoint→Wave"]
            Reflection["src/superclaude/execution/reflection.py<br/>Meta-reasoning"]
            SelfCorrection["src/superclaude/execution/self_correction.py<br/>Error Recovery"]
        end
        
        subgraph "CLI Components"
            MainCLI["src/superclaude/cli/main.py<br/>superclaude command"]
            Doctor["src/superclaude/cli/doctor.py<br/>Health Checks"]
            InstallSkill["src/superclaude/cli/install_skill.py<br/>Skill Management"]
        end
    end
    
    subgraph "Distribution Layer"
        PyPI["PyPI Package<br/>superclaude v4.3.0"]
        NPM["NPM Wrapper<br/>@bifrost_inc/superclaude"]
        PluginSource["plugins/superclaude/<br/>v5.0 Plugin Source (Future)"]
    end
    
    ClaudeCode -->|reads| CLAUDE_MD
    ClaudeCode -->|uses| Commands
    ClaudeCode -->|imports| PytestPlugin
    
    PytestPlugin -->|provides| ConfidenceChecker
    PytestPlugin -->|provides| SelfCheck
    PytestPlugin -->|provides| Reflexion
    PytestPlugin -->|provides| TokenBudget
    
    ConfidenceChecker -->|enables| Parallel
    SelfCheck -->|validates| SelfCorrection
    Reflexion -->|informs| Reflection
    
    Commands -->|invokes| MainCLI
    MainCLI -->|executes| Doctor
    MainCLI -->|executes| InstallSkill
    
    PyPI -->|installs| PytestPlugin
    PyPI -->|installs| MainCLI
    NPM -->|wraps| PyPI
```

The framework operates at three distinct layers:

**Integration Layer**: Direct touchpoints with Claude Code
- Session instructions via `CLAUDE.md` read at startup [PLANNING.md:5]()
- Slash commands in `~/.claude/commands/sc/` directory accessible via `/sc:*` syntax [CLAUDE.md:69]()
- Pytest plugin auto-discovery via entry points [pyproject.toml:66-67]()

**Core Framework Layer**: Python package components
- PM Agent patterns in `src/superclaude/pm_agent/` [CLAUDE.md:43]()
- Execution optimization in `src/superclaude/execution/` [CLAUDE.md:44]()
- CLI tools in `src/superclaude/cli/` [CLAUDE.md:45]()

**Distribution Layer**: Package delivery mechanisms
- Python package on PyPI (version 4.3.0) [pyproject.toml:7]()
- NPM wrapper `@bifrost_inc/superclaude` for Node.js ecosystem [package.json:2]()
- Future plugin source in `plugins/superclaude/` [PLANNING.md:54]()

**Sources**: [CLAUDE.md:32-46](), [PLANNING.md:36-71](), [README.md:100-120]()

---

## Package Structure and Entry Points

### Directory Layout

The framework uses a standard Python `src/` layout with clear separation between package code, tests, plugin source, and documentation:

```
SuperClaude_Framework/
├── src/superclaude/              # Python package (installed)
│   ├── pytest_plugin.py          # Entry point: pytest11.superclaude
│   ├── pm_agent/
│   │   ├── confidence.py         # ConfidenceChecker class
│   │   ├── self_check.py         # SelfCheckProtocol class
│   │   ├── reflexion.py          # ReflexionPattern class
│   │   └── token_budget.py       # TokenBudgetManager class
│   ├── execution/
│   │   ├── parallel.py           # Parallel executor
│   │   ├── reflection.py         # Meta-reasoning
│   │   └── self_correction.py    # Error recovery
│   └── cli/
│       ├── main.py               # Entry point: console_scripts.superclaude
│       ├── doctor.py             # Health diagnostics
│       └── install_skill.py      # Skill installation
│
├── plugins/superclaude/          # Plugin source (v5.0, not active)
│   ├── agents/                   # Agent definitions
│   ├── commands/                 # Command markdown files
│   ├── hooks/                    # Hook configurations
│   └── skills/                   # Skill implementations
│
├── tests/                        # Test suite (136 tests)
│   ├── unit/                     # Component unit tests
│   └── integration/               # Integration tests
│
└── docs/                         # Documentation
```

**Sources**: [CLAUDE.md:32-46](), [PLANNING.md:36-71]()

### Entry Point Configuration

The framework registers two entry points in `pyproject.toml`:

| Entry Point | Type | Target | Auto-loaded |
|-------------|------|--------|-------------|
| `superclaude` | `project.scripts` | `superclaude.cli.main:main` | No (manual invocation) |
| `superclaude` | `project.entry-points.pytest11` | `superclaude.pytest_plugin` | Yes (pytest discovery) |

The pytest plugin entry point enables automatic discovery without explicit imports. When pytest runs, it automatically loads `superclaude.pytest_plugin` and registers all fixtures and hooks [pyproject.toml:66-67]().

**Sources**: [CLAUDE.md:86-90](), [PLANNING.md:171-173]()

---

## PM Agent Development Lifecycle

Title: PM Agent Lifecycle and Data Persistence
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CC as "Claude Code"
    participant Conf as "src/superclaude/pm_agent/confidence.py<br/>ConfidenceChecker"
    participant Impl as "Implementation"
    participant Self as "src/superclaude/pm_agent/self_check.py<br/>SelfCheckProtocol"
    participant Reflex as "src/superclaude/pm_agent/reflexion.py<br/>ReflexionPattern"
    participant Memory as "docs/memory/reflexion.jsonl"
    
    Dev->>CC: "Start task"
    
    Note over CC,Conf: PRE-EXECUTION (100-200 tokens)
    CC->>Conf: "assess(context)"
    Conf->>Conf: "Weighted checks:<br/>_no_duplicates() 25%<br/>_architecture_compliant() 25%<br/>_has_official_docs() 20%<br/>_has_oss_reference() 15%<br/>_root_cause_identified() 15%"
    Conf-->>CC: "confidence: float (0.0-1.0)"
    
    alt "confidence >= 0.9"
        CC->>Impl: "✅ Proceed"
    else "confidence 0.7-0.89"
        CC->>Dev: "⚠️ Present alternatives"
        Dev->>CC: "Choose approach"
    else "confidence < 0.7"
        CC->>Dev: "❌ STOP - Ask questions"
        Dev->>CC: "Provide clarification"
        CC->>Conf: "Re-assess"
    end
    
    Note over Impl: IMPLEMENTATION (5,000-50,000 tokens saved)
    Impl->>Impl: "Write code + tests"
    
    Note over Self,Impl: POST-EXECUTION
    Impl->>Self: "validate(implementation)"
    Self->>Self: "Q1: Tests passing?<br/>Q2: Requirements met?<br/>Q3: No assumptions?<br/>Q4: Evidence provided?"
    Self-->>CC: "(passed: bool, issues: List[str])"
    
    alt "validation passed"
        CC->>Dev: "✅ Complete (94% hallucination prevention)"
    else "validation failed"
        CC->>Reflex: "record_error(pattern)"
        Reflex->>Memory: "persist to JSONL"
        Memory-->>Reflex: "stored"
        Reflex->>CC: "Suggest fix from patterns"
        CC->>Impl: "Apply correction"
    end
```

The PM Agent lifecycle operates in three phases using specific classes from `src/superclaude/pm_agent/`:

**Phase 1: Pre-Execution Confidence Check**
- `ConfidenceChecker.assess(context)` evaluates task feasibility [src/superclaude/pm_agent/confidence.py:12]().
- Threshold-based action: ≥0.9 proceed, 0.7-0.89 alternatives, <0.7 stop [CLAUDE.md:129-130]().

**Phase 2: Implementation**
- Executes with parallel optimization from `src/superclaude/execution/parallel.py` [CLAUDE.md:142]().
- Confidence check ROI: 100-200 tokens spent saves 5,000-50,000 tokens [PLANNING.md:101]().

**Phase 3: Post-Execution Validation**
- `SelfCheckProtocol.validate(implementation)` runs four questions [src/superclaude/pm_agent/self_check.py:14]().
- On failure, `ReflexionPattern.record_error(pattern)` persists to `.jsonl` files [src/superclaude/pm_agent/reflexion.py:13]().

**Sources**: [CLAUDE.md:126-139](), [PLANNING.md:94-106](), [KNOWLEDGE.md:14-32]()

---

## Core Component Interactions

The pytest plugin architecture connects entry point registration to test execution:

**Registration Flow**:
1. `pyproject.toml` defines `pytest11.superclaude` entry point [pyproject.toml:66-67]().
2. Pytest discovers and loads `superclaude.pytest_plugin` automatically [CLAUDE.md:115-116]().
3. Plugin registers 5 fixtures and custom markers [CLAUDE.md:118-125]().

**Fixture Instantiation**:
- `confidence_checker` returns `ConfidenceChecker()` [CLAUDE.md:118]().
- `self_check_protocol` returns `SelfCheckProtocol()` [CLAUDE.md:118]().
- `token_budget` reads `@pytest.mark.complexity(level)` marker dynamically [CLAUDE.md:118]().

**Sources**: [CLAUDE.md:85-96](), [PLANNING.md:176-196]()

---

## Command Installation and Deployment

The installation process operates through the CLI entry point:

1. **Package Installation**: `pipx install superclaude` [README.md:122-123]().
2. **Command Installation**: `superclaude install` copies 30 slash commands to `~/.claude/commands/sc/` [README.md:125-126]().
3. **Verification**: `superclaude doctor` runs health checks [README.md:135]().
4. **Activation**: Restart Claude Code to discover new commands [README.md:138]().

**Sources**: [README.md:120-136](), [CLAUDE.md:149-150]()

---

## Execution Optimization Architecture

### Parallel Execution Pattern
The `parallel.py` module implements a **Wave → Checkpoint → Wave** pattern achieving 3.5x speedup [CLAUDE.md:142-143]():
- **Wave 1**: Independent reads/searches (parallel).
- **Checkpoint**: Analyze all results together (sequential).
- **Wave 2**: Independent edits/writes (parallel).

### Token Budget Management
The `TokenBudgetManager` in `token_budget.py` allocates tokens based on complexity markers [PLANNING.md:125-130]():
- **Simple**: 200 tokens.
- **Medium**: 1,000 tokens.
- **Complex**: 2,500 tokens.

**Sources**: [CLAUDE.md:141-153](), [PLANNING.md:103-132](), [KNOWLEDGE.md:65-96]()

---

## Version Management Strategy

The framework uses a dual-versioning strategy:

| File | Version | Purpose |
|------|---------|---------|
| `VERSION` | 4.3.0 | Framework version (user-facing) [VERSION:1]() |
| `pyproject.toml` | 4.3.0 | Python package version [pyproject.toml:7]() |
| `package.json` | 4.3.0 | NPM wrapper version [package.json:3]() |

**Sources**: [PLANNING.md:237-247](), [KNOWLEDGE.md:154-170]()

---

## Summary

SuperClaude Framework v4.3.0 provides a three-layer architecture integrating with Claude Code through session instructions, auto-loaded pytest plugin, and slash commands. The core framework implements PM Agent patterns providing systematic quality control and parallel execution optimization.

For details, see:
- [Core Framework Architecture](#4.1)
- [Progressive Context Loading](#4.2)
- [PM Agent Quality Patterns](#4.3)
- [Execution Framework](#4.4)
- [MCP Integration Architecture](#4.5)
- [Dual Distribution System](#4.6)
- [Security and Validation](#4.7)
- [Plugin and Hook System](#4.8)
- [Future: Capability-Driven Architecture (v5)](#4.9)

---

# Page: Core Framework Architecture

# Core Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [KNOWLEDGE.md](KNOWLEDGE.md)
- [PLANNING.md](PLANNING.md)
- [README-ja.md](README-ja.md)
- [README-kr.md](README-kr.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [TASK.md](TASK.md)
- [docs/Development/ARCHITECTURE.md](docs/Development/ARCHITECTURE.md)
- [docs/Development/PROJECT_STATUS.md](docs/Development/PROJECT_STATUS.md)
- [docs/Development/ROADMAP.md](docs/Development/ROADMAP.md)
- [docs/Development/TASKS.md](docs/Development/TASKS.md)
- [docs/Development/installation-flow-understanding.md](docs/Development/installation-flow-understanding.md)
- [docs/Development/pm-agent-ideal-workflow.md](docs/Development/pm-agent-ideal-workflow.md)
- [docs/Development/project-structure-understanding.md](docs/Development/project-structure-understanding.md)

</details>



## Purpose and Scope

This document provides a technical overview of SuperClaude Framework's core architecture, including its layered component structure, the PM Agent orchestration model, and how the various subsystems interact. For implementation details of specific subsystems, see:

- Progressive loading strategy: [4.2 Progressive Context Loading]()
- PM Agent pattern implementations: [4.3 PM Agent Quality Patterns]()
- Parallel execution mechanics: [4.4 Execution Framework]()
- MCP server integration: [4.5 MCP Integration Architecture]()
- Package build and distribution: [4.6 Dual Distribution System]()

**Sources**: [PLANNING.md:24-71](), [CLAUDE.md:19-46](), [README.md:84-89]()

---

## System Overview

SuperClaude Framework (v4.3.0) is a **meta-programming configuration framework** that transforms Claude Code into a structured development platform through behavioral instruction injection and component orchestration. It provides systematic workflow automation with powerful tools and intelligent agents.

The framework operates as a Python package that integrates with Claude Code through three primary mechanisms:
1. **Slash Commands**: 30 commands installed to `~/.claude/commands/sc/` [CLAUDE.md:69-69]().
2. **Specialized Agents**: 20 domain-specialist agents installed to `~/.claude/agents/` [CLAUDE.md:70-70]().
3. **Quality Patterns**: Core logic for Confidence Checking, Self-Check, and Reflexion [CLAUDE.md:126-139]().

**Sources**: [README.md:84-88](), [CLAUDE.md:21-21](), [PLANNING.md:11-14]()

---

## Component Architecture

The following diagram bridges the Natural Language Space (User Intent) to the Code Entity Space (Implementation).

### System Component Map

```mermaid
graph TB
    subgraph "Natural Language Space (User Interaction)"
        UserIntent["User Intent<br/>'/sc:pm', '/sc:research'"]
        AgentTrigger["Agent Activation<br/>'@pm-agent', '@system-architect'"]
    end

    subgraph "Code Entity Space (src/superclaude/)"
        subgraph "CLI Layer"
            MainCLI["cli/main.py<br/>main(), install(), mcp()"]
            Doctor["cli/doctor.py<br/>check_health()"]
        end

        subgraph "PM Agent Core"
            ConfChk["pm_agent/confidence.py<br/>class ConfidenceChecker"]
            SelfProtocol["pm_agent/self_check.py<br/>class SelfCheckProtocol"]
            ReflexPattern["pm_agent/reflexion.py<br/>class ReflexionPattern"]
            BudgetMgr["pm_agent/token_budget.py<br/>class TokenBudgetManager"]
        end

        subgraph "Execution Engine"
            ParExec["execution/parallel.py<br/>class ParallelExecutor"]
            ReflectEng["execution/reflection.py<br/>ReflectionEngine"]
        end

        subgraph "Integration"
            PytestPlu["pytest_plugin.py<br/>Fixtures: confidence_checker,<br/>self_check_protocol"]
        end
    end

    subgraph "Configuration Space (~/.claude/)"
        CmdMD["commands/sc/*.md<br/>Instruction Injection"]
        AgentMD["agents/*.md<br/>Expertise Context"]
    end

    UserIntent --> MainCLI
    MainCLI --> CmdMD
    AgentTrigger --> AgentMD
    
    PytestPlu --> ConfChk
    PytestPlu --> SelfProtocol
    
    ConfChk --> ParExec
    SelfProtocol --> ReflexPattern
```

**Sources**: [src/superclaude/__init__.py:40-52](), [CLAUDE.md:24-64](), [PLANNING.md:35-52]()

---

## Package Structure and Entry Points

The framework uses a standard Python `src`-layout. It is strictly managed using **UV** for all operations [CLAUDE.md:7-17]().

| Entry Point Type | Configuration | Target Module | Purpose |
|-----------------|---------------|---------------|---------|
| CLI Command | `[project.scripts]` | `superclaude.cli.main:main` | Main CLI for installation/mcp [CLAUDE.md:45-45]() |
| Pytest Plugin | `[project.entry-points.pytest11]` | `superclaude.pytest_plugin` | Auto-loaded test fixtures [CLAUDE.md:42-42]() |

### Core Directory Structure

- `src/superclaude/pm_agent/`: Contains the three core quality patterns [CLAUDE.md:43-43]().
- `src/superclaude/execution/`: Contains parallel execution and reflection logic [CLAUDE.md:44-44]().
- `src/superclaude/cli/`: Handles framework health (`doctor.py`) and component deployment [CLAUDE.md:45-45]().
- `src/superclaude/mcp/`: Configuration for 8+ integrated MCP servers [CLAUDE.md:51-51]().

**Sources**: [CLAUDE.md:40-52](), [PLANNING.md:38-52](), [pyproject.toml:61-67]()

---

## PM Agent Orchestration Model

The PM Agent operates as a **meta-layer** above all other components, managing the session lifecycle and quality gates [docs/Development/ARCHITECTURE.md:97-106]().

### Workflow Quality Patterns

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CC as Claude Code
    participant PM as pm_agent/confidence.py
    participant Exec as execution/parallel.py
    participant SC as pm_agent/self_check.py
    participant Mem as pm_agent/reflexion.py

    Dev->>CC: "/sc:implement new_feature"
    CC->>PM: ConfidenceChecker.assess(context)
    Note over PM: Pre-execution: ≥90% required
    PM-->>CC: score: 0.95

    CC->>Exec: ParallelExecutor.wave_checkpoint_wave()
    Note over Exec: 3.5x Speedup via Task parallel calls
    Exec-->>CC: Implementation Complete

    CC->>SC: SelfCheckProtocol.validate(implementation)
    Note over SC: Post-implementation evidence check
    SC-->>CC: (passed=False, issues=["hallucination detected"])

    CC->>Mem: ReflexionPattern.record_error(pattern)
    Mem->>Mem: Save to reflexion.jsonl
    CC->>Dev: Report Failure + Learning
```

### Component Responsibilities

| Component | Code Entity | Primary Responsibility |
|-----------|-------------|------------------------|
| **ConfidenceChecker** | `pm_agent/confidence.py` | Pre-execution gating; ROI: 25-250x token savings [KNOWLEDGE.md:14-14](). |
| **SelfCheckProtocol** | `pm_agent/self_check.py` | Post-implementation evidence-based validation [CLAUDE.md:132-132](). |
| **ReflexionPattern** | `pm_agent/reflexion.py` | Cross-session error learning and pattern matching [CLAUDE.md:136-136](). |
| **ParallelExecutor** | `execution/parallel.py` | Wave → Checkpoint → Wave execution pattern [CLAUDE.md:142-142](). |

**Sources**: [CLAUDE.md:126-146](), [PLANNING.md:94-114](), [docs/Development/ARCHITECTURE.md:124-148]()

---

## Confidence Checking Architecture

The `ConfidenceChecker` implements a weighted assessment system to prevent "wrong-direction" work.

| Factor | Weight | Method in `confidence.py` |
|--------|--------|---------------------------|
| Duplicate Check | 25% | `_no_duplicates()` [TASK.md:51-51]() |
| Architecture Compliance | 25% | `_architecture_compliant()` [TASK.md:52-52]() |
| Official Documentation | 20% | `_has_official_docs()` [TASK.md:53-53]() |
| OSS Reference | 15% | `_has_oss_reference()` [TASK.md:53-53]() |
| Root Cause Identification | 15% | `_root_cause_identified()` [TASK.md:54-54]() |

**Thresholds**:
- **≥90%**: Proceed [PLANNING.md:97-97]().
- **70-89%**: Present alternatives [PLANNING.md:98-98]().
- **<70%**: STOP - Ask questions [PLANNING.md:99-99]().

**Sources**: [src/superclaude/pm_agent/confidence.py:40-75](), [PLANNING.md:94-102](), [TASK.md:47-54]()

---

## Pytest Plugin Integration

The framework provides an auto-loaded pytest plugin registered via `pyproject.toml` [CLAUDE.md:114-116]().

### Registered Fixtures
- `confidence_checker`: Instance of `ConfidenceChecker` [CLAUDE.md:118-118]().
- `self_check_protocol`: Instance of `SelfCheckProtocol` [CLAUDE.md:118-118]().
- `reflexion_pattern`: Instance of `ReflexionPattern` [CLAUDE.md:118-118]().
- `token_budget`: Resource allocation manager [CLAUDE.md:118-118]().

### Custom Markers
The plugin provides custom markers for systematic testing:
- `@pytest.mark.confidence_check` [CLAUDE.md:124-124]()
- `@pytest.mark.self_check` [CLAUDE.md:124-124]()
- `@pytest.mark.reflexion` [CLAUDE.md:124-124]()

**Sources**: [CLAUDE.md:114-124](), [src/superclaude/pytest_plugin.py:1-42](), [PLANNING.md:182-193]()

---

## Parallel Execution Engine

SuperClaude utilizes a **Wave → Checkpoint → Wave** pattern implemented in `src/superclaude/execution/parallel.py` [CLAUDE.md:142-142]().

1. **Wave 1 (Parallel)**: Multiple independent operations (e.g., `Read(f1)`, `Read(f2)`) [KNOWLEDGE.md:71-72]().
2. **Checkpoint (Sequential)**: Aggregate and analyze results [KNOWLEDGE.md:74-75]().
3. **Wave 2 (Parallel)**: Execute dependent transformations (e.g., `Edit(f1)`, `Edit(f2)`) [KNOWLEDGE.md:77-78]().

**Performance**: This pattern achieves a **3.5x speedup** on average compared to sequential execution [KNOWLEDGE.md:95-95]().

**Sources**: [src/superclaude/execution/parallel.py:1-40](), [PLANNING.md:103-124](), [KNOWLEDGE.md:65-96]()

---

## CLI Architecture

The CLI (`superclaude` command) is built on `src/superclaude/cli/main.py` [CLAUDE.md:45-45]().

### Primary Commands
- `superclaude install`: Deploys 30 slash commands to `~/.claude/commands/sc/` [CLAUDE.md:150-150]().
- `superclaude mcp`: Manages the installation of 8+ MCP servers like **Tavily**, **Serena**, and **Context7** [README.md:128-132]().
- `superclaude doctor`: Diagnostic health check for the framework installation [CLAUDE.md:96-96]().

**Sources**: [src/superclaude/cli/main.py:1-103](), [CLAUDE.md:148-154](), [README.md:120-136]()

---

# Page: Progressive Context Loading

# Progressive Context Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp/mcp-integration-policy.md](docs/mcp/mcp-integration-policy.md)
- [docs/memory/README.md](docs/memory/README.md)
- [docs/memory/WORKFLOW_METRICS_SCHEMA.md](docs/memory/WORKFLOW_METRICS_SCHEMA.md)
- [docs/memory/pm_context.md](docs/memory/pm_context.md)
- [docs/memory/reflexion.jsonl.example](docs/memory/reflexion.jsonl.example)
- [docs/memory/token_efficiency_validation.md](docs/memory/token_efficiency_validation.md)
- [docs/reference/pm-agent-autonomous-reflection.md](docs/reference/pm-agent-autonomous-reflection.md)
- [docs/research/llm-agent-token-efficiency-2025.md](docs/research/llm-agent-token-efficiency-2025.md)
- [docs/research/reflexion-integration-2025.md](docs/research/reflexion-integration-2025.md)
- [docs/user-guide/memory-system.md](docs/user-guide/memory-system.md)
- [plugins/superclaude/skills/token-efficiency/SKILL.md](plugins/superclaude/skills/token-efficiency/SKILL.md)
- [src/superclaude/cli/doctor.py](src/superclaude/cli/doctor.py)
- [src/superclaude/cli/install_skill.py](src/superclaude/cli/install_skill.py)
- [src/superclaude/execution/__init__.py](src/superclaude/execution/__init__.py)
- [src/superclaude/execution/parallel.py](src/superclaude/execution/parallel.py)
- [src/superclaude/execution/reflection.py](src/superclaude/execution/reflection.py)
- [src/superclaude/execution/self_correction.py](src/superclaude/execution/self_correction.py)
- [src/superclaude/pm_agent/confidence.py](src/superclaude/pm_agent/confidence.py)
- [src/superclaude/pm_agent/reflexion.py](src/superclaude/pm_agent/reflexion.py)
- [src/superclaude/pytest_plugin.py](src/superclaude/pytest_plugin.py)

</details>



## Purpose and Scope

This document describes the **Progressive Context Loading** architecture, a token efficiency system that loads context incrementally based on task complexity. The system starts with a minimal bootstrap (150 tokens), classifies user intent, and then loads only the necessary context layers to complete the task. This approach achieves a 55-72% token reduction compared to traditional auto-loading architectures.

Progressive Context Loading is the foundation of the PM Agent's token efficiency strategy. It is supported by the `TokenBudgetManager` [src/superclaude/pm_agent/token_budget.py:17-18]() and the `ConfidenceChecker` [src/superclaude/pm_agent/confidence.py:27-28]() to ensure that context is loaded only when there is sufficient clarity to proceed.

**Sources**: [docs/memory/pm_context.md:26-68](), [docs/memory/token_efficiency_validation.md:8-54](), [src/superclaude/pm_agent/confidence.py:6-20]()

---

## Architecture Overview

Progressive Context Loading implements a 5-layer architecture where each layer adds progressively more context based on task requirements. The system follows a "User Request First" philosophy: no context is loaded until the user's intent is understood.

### Overall System Flow

```mermaid
graph TB
    Start["Session Start"] --> Bootstrap["Layer 0: Bootstrap<br/>(150 tokens)"]
    Bootstrap --> Wait["Wait for User Request"]
    Wait --> Intent["Intent Classification<br/>(100-200 tokens)"]
    
    Intent --> UltraLight{"Ultra-Light?<br/>(progress, status)"}
    Intent --> Light{"Light?<br/>(typo, rename)"}
    Intent --> Medium{"Medium?<br/>(bug, fix)"}
    Intent --> Heavy{"Heavy?<br/>(feature, arch)"}
    Intent --> UltraHeavy{"Ultra-Heavy?<br/>(redesign)"}
    
    UltraLight -->|"Yes"| L1["Layer 1: Minimal<br/>(500-800 tokens)"]
    Light -->|"Yes"| L2["Layer 2: Target<br/>(1,000 tokens)"]
    Medium -->|"Yes"| L3["Layer 3: Related<br/>(3,500 tokens)"]
    Heavy -->|"Yes"| L4["Layer 4: System<br/>(10,000 tokens)"]
    UltraHeavy -->|"Yes"| L5["Layer 5: External<br/>(20,000+ tokens)"]
    
    L1 --> Execute["Execute Task"]
    L2 --> Execute
    L3 --> Execute
    L4 --> Execute
    L5 --> Execute
    
    Execute --> Metrics["Record Metrics<br/>(workflow_metrics.jsonl)"]
```

**Sources**: [docs/memory/pm_context.md:28-48](), [docs/memory/token_efficiency_validation.md:56-83](), [src/superclaude/execution/__init__.py:78-100]()

---

## Layer 0: Bootstrap

Layer 0 is the only context loaded automatically at session start. It provides minimal operational context with no task-specific information.

### Bootstrap Components

| Component | Purpose | Token Cost |
|-----------|---------|------------|
| Time Awareness | Current date/time for context | ~20 tokens |
| Repository Detection | Project root, tech stack identification | ~50 tokens |
| Session Initialization | Session ID, workspace state | ~30 tokens |
| Memory Status | `ReflexionPattern` availability check | ~50 tokens |

**Total**: 150 tokens (95% reduction from old 2,300-token auto-load)

### Bootstrap Operations

```mermaid
graph LR
    SessionStart["Session Start"] --> TimeCheck["Check Current Time"]
    TimeCheck --> RepoDetect["Detect Repository<br/>(git status, package files)"]
    RepoDetect --> SessionInit["Initialize Session ID"]
    SessionInit --> MemoryCheck["Check ReflexionPattern<br/>src/superclaude/pm_agent/reflexion.py"]
    MemoryCheck --> Ready["Ready for User Request<br/>(150 tokens total)"]
```

The bootstrap phase explicitly **does not**:
- Load project files
- Read documentation
- Search error history via `get_solution` [src/superclaude/pm_agent/reflexion.py:76-90]()
- Initialize sub-agents
- Analyze codebase structure

**Sources**: [docs/memory/pm_context.md:28-32](), [docs/memory/token_efficiency_validation.md:10-16](), [src/superclaude/pm_agent/reflexion.py:64-74]()

---

## Intent Classification System

After receiving a user request, the system classifies intent to determine which context layers to load. This is often handled during the `reflect` phase of the `ReflectionEngine` [src/superclaude/execution/reflection.py:90-100]().

### Classification Matrix

| Complexity Level | Keywords | Example Tasks | Target Token Budget |
|-----------------|----------|---------------|---------------------|
| **Ultra-Light** | progress, status, update | "What's the current status?" | 100-500 tokens |
| **Light** | typo, rename, comment | "Fix typo in README" | 500-2K tokens |
| **Medium** | bug, fix, refactor | "Fix authentication bug" | 2-5K tokens |
| **Heavy** | feature, architecture | "Implement OAuth login" | 5-20K tokens |
| **Ultra-Heavy** | redesign, migration | "Migrate to new architecture" | 20-50K tokens |

### Classification Flow

The `ReflectionEngine` uses `_reflect_clarity` [src/superclaude/execution/reflection.py:156-164]() to evaluate the specificity of the task before determining the required context.

```mermaid
graph TB
    UserRequest["User Request"] --> Extract["Extract Keywords"]
    Extract --> Match["Match to Patterns"]
    
    Match --> CheckUL{"Ultra-Light<br/>Keywords?"}
    CheckUL -->|"Yes"| UL["Complexity: ultra-light<br/>Load: Layer 1"]
    CheckUL -->|"No"| CheckL{"Light<br/>Keywords?"}
    
    CheckL -->|"Yes"| L["Complexity: light<br/>Load: Layer 2"]
    CheckL -->|"No"| CheckM{"Medium<br/>Keywords?"}
    
    CheckM -->|"Yes"| M["Complexity: medium<br/>Load: Layer 3"]
    CheckM -->|"No"| CheckH{"Heavy<br/>Keywords?"}
    
    CheckH -->|"Yes"| H["Complexity: heavy<br/>Load: Layer 4"]
    CheckH -->|"No"| UH["Complexity: ultra-heavy<br/>Load: Layer 5"]
    
    UL --> LoadContext["Load Appropriate<br/>Context Layers"]
    L --> LoadContext
    M --> LoadContext
    H --> LoadContext
    UH --> LoadContext
```

**Sources**: [docs/memory/pm_context.md:33-40](), [src/superclaude/execution/reflection.py:170-211]()

---

## Progressive Loading Strategy

Each layer builds on previous layers, adding context as needed.

### Layer 1: Minimal Context
**Purpose**: Handle ultra-light queries without file access.
**Token Budget**: 500-800 tokens.
**Loaded Data**: Recent `FailureEntry` [src/superclaude/execution/self_correction.py:43-54]() items and high-level project status.

### Layer 2: Target Context
**Purpose**: Load specific files needed for light tasks.
**Token Budget**: 500-1,000 tokens (incremental).
**Loaded Data**: Specific file(s) mentioned and corresponding test files via `ConfidenceChecker._has_official_docs` [src/superclaude/pm_agent/confidence.py:103-111]().

### Layer 3: Related Context
**Purpose**: Load dependencies for medium complexity tasks.
**Token Budget**: 3,000-4,500 tokens (incremental).
**Loaded Data**: Files imported by target file and full error history via `ReflexionPattern.get_solution` [src/superclaude/pm_agent/reflexion.py:76-100]().

### Layer 4: System Context
**Purpose**: Load subsystem architecture for heavy tasks.
**Token Budget**: 8,000-12,000 tokens (incremental).
**User Confirmation**: Required. Loads `CLAUDE.md`, `PLANNING.md`, or `ARCHITECTURE.md` as verified by `ConfidenceChecker._architecture_compliant` [src/superclaude/pm_agent/confidence.py:162-184]().

### Layer 5: External Research
**Purpose**: Comprehensive system context and external research.
**Token Budget**: 20,000-50,000 tokens (incremental).
**Tools**: `Tavily MCP` [docs/mcp/mcp-integration-policy.md:198-205]() and `Context7 MCP` [docs/mcp/mcp-integration-policy.md:155-162]().

---

## Memory Integration

Progressive Context Loading integrates with `ReflexionPattern` [src/superclaude/pm_agent/reflexion.py:32-33]() and `SelfCorrectionEngine` [src/superclaude/execution/self_correction.py:71-72]() for error learning.

### Dual Memory Architecture

```mermaid
graph TB
    ErrorOccurs["Error Occurs"] --> SelectTool{"Available<br/>Memory System?"}
    
    SelectTool -->|"Mindbase Installed"| Mindbase["mindbase_search<br/>(Semantic Search)"]
    SelectTool -->|"Not Installed"| Reflexion["ReflexionPattern.get_solution<br/>(Keyword Search)"]
    
    Mindbase --> MBResults["Search Results<br/>(500 tokens)"]
    Reflexion --> RefResults["Search Results<br/>(650 tokens)"]
    
    MBResults --> Found{"Similar Error<br/>Found?"}
    RefResults --> Found
    
    Found -->|"Yes"| ApplySolution["Apply Known Solution<br/>(Skip Investigation)"]
    Found -->|"No"| Investigate["Root Cause Investigation<br/>(SelfCorrectionEngine.analyze_root_cause)"]
    
    ApplySolution --> Record["Record Success<br/>(workflow_metrics.jsonl)"]
    Investigate --> Solve["Solve New Error"]
    Solve --> Save["Save Learning<br/>(ReflexionPattern.record_error)"]
```

**Sources**: [src/superclaude/pm_agent/reflexion.py:76-100](), [src/superclaude/execution/self_correction.py:116-156](), [docs/mcp/mcp-integration-policy.md:33-66]()

---

## Token Efficiency Metrics

| Task Type | Old Tokens | New Tokens | Reduction | Savings |
|-----------|-----------|-----------|-----------|---------|
| Ultra-Light | 2,300 | 850-1,150 | 1,150-1,450 | 63-72% |
| Light | 3,500 | 1,350 | 2,150 | 61% |
| Medium | 7,100 | 3,850 | 3,250 | 46% |
| Heavy | 17,300 | 10,350 | 6,950 | 40% |

**Sources**: [docs/memory/token_efficiency_validation.md:75-84](), [docs/memory/pm_context.md:71-79]()

---

## Implementation Details

The framework uses several key classes to manage this flow:
- `TokenBudgetManager`: Enforces token limits based on complexity [src/superclaude/pm_agent/token_budget.py:17-18]().
- `ReflectionEngine`: Assesses if context is ready before execution [src/superclaude/execution/reflection.py:60-73]().
- `ConfidenceChecker`: Validates architecture compliance and documentation presence [src/superclaude/pm_agent/confidence.py:27-59]().
- `ReflexionPattern`: Manages the local `solutions_learned.jsonl` memory [src/superclaude/pm_agent/reflexion.py:69-70]().

**Sources**: [src/superclaude/pytest_plugin.py:14-17](), [src/superclaude/execution/__init__.py:82-83](), [docs/memory/pm_context.md:49-54]()

---

# Page: PM Agent Quality Patterns

# PM Agent Quality Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/pm-agent-auto-activation.md](docs/architecture/pm-agent-auto-activation.md)
- [docs/architecture/pm-agent-responsibility-cleanup.md](docs/architecture/pm-agent-responsibility-cleanup.md)
- [docs/capability-mapping-v5.md](docs/capability-mapping-v5.md)
- [docs/mcp/mcp-optional-design.md](docs/mcp/mcp-optional-design.md)
- [docs/research/pm-mode-performance-analysis.md](docs/research/pm-mode-performance-analysis.md)
- [src/superclaude/cli/doctor.py](src/superclaude/cli/doctor.py)
- [src/superclaude/cli/install_commands.py](src/superclaude/cli/install_commands.py)
- [src/superclaude/cli/install_mcp.py](src/superclaude/cli/install_mcp.py)
- [src/superclaude/cli/install_skill.py](src/superclaude/cli/install_skill.py)
- [src/superclaude/cli/main.py](src/superclaude/cli/main.py)
- [src/superclaude/execution/__init__.py](src/superclaude/execution/__init__.py)
- [src/superclaude/execution/parallel.py](src/superclaude/execution/parallel.py)
- [src/superclaude/execution/reflection.py](src/superclaude/execution/reflection.py)
- [src/superclaude/execution/self_correction.py](src/superclaude/execution/self_correction.py)
- [src/superclaude/pm_agent/confidence.py](src/superclaude/pm_agent/confidence.py)
- [src/superclaude/pm_agent/reflexion.py](src/superclaude/pm_agent/reflexion.py)
- [src/superclaude/pytest_plugin.py](src/superclaude/pytest_plugin.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_cli_install.py](tests/unit/test_cli_install.py)
- [tests/unit/test_confidence.py](tests/unit/test_confidence.py)

</details>



This page provides technical documentation for the quality assurance and optimization patterns implemented in the SuperClaude PM Agent. These patterns enforce systematic workflows through pre-implementation confidence checking, post-implementation self-verification, error-based reflexion learning, and token resource management.

The core logic for these patterns is implemented in `src/superclaude/pm_agent/` and integrated into the framework via the `superclaude.pytest_plugin`.

---

## Pattern Architecture

### System Component Map
The following diagram bridges the natural language concepts of "Quality Gates" to the specific Python classes and memory files that implement them.

**Title: PM Agent Quality Logic to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Quality Patterns (src/superclaude/pm_agent/)"
        CONF["ConfidenceChecker<br/>(confidence.py)"]
        SELF["SelfCheckProtocol<br/>(self_check.py)"]
        REFLEX["ReflexionPattern<br/>(reflexion.py)"]
    end
    
    subgraph "Execution Logic (src/superclaude/execution/)"
        INTEL["intelligent_execute()<br/>(__init__.py)"]
        CORR["SelfCorrectionEngine<br/>(self_correction.py)"]
        REFL_ENG["ReflectionEngine<br/>(reflection.py)"]
    end
    
    subgraph "Persistent Memory (docs/memory/)"
        SOL_LOG["solutions_learned.jsonl"]
        REFL_LOG["reflexion.json"]
    end

    INTEL -->|"Calls Phase 1"| REFL_ENG
    REFL_ENG -->|"Uses"| CONF
    
    INTEL -->|"Calls Phase 4"| CORR
    CORR -->|"Uses"| REFLEX
    
    REFLEX -->|"Reads/Writes"| SOL_LOG
    CORR -->|"Reads/Writes"| REFL_LOG
    
    INTEL -->|"Validates via"| SELF

    style CONF stroke-width:2px
    style SELF stroke-width:2px
    style REFLEX stroke-width:2px
```
**Sources**: [src/superclaude/execution/__init__.py:41-66](), [src/superclaude/pm_agent/confidence.py:27-41](), [src/superclaude/pm_agent/reflexion.py:32-54](), [src/superclaude/execution/self_correction.py:71-82]()

---

## ConfidenceChecker

The `ConfidenceChecker` class implements a pre-implementation assessment to prevent "wrong-direction" execution. It calculates a score from 0.0 to 1.0 based on five weighted criteria.

### Scoring Algorithm
The `assess()` method evaluates the following weights [src/superclaude/pm_agent/confidence.py:43-59]():
*   **No duplicate implementations (25%)**: Checks if similar code already exists [src/superclaude/pm_agent/confidence.py:63-69]().
*   **Architecture compliance (25%)**: Verifies alignment with tech stack (e.g., `CLAUDE.md`) [src/superclaude/pm_agent/confidence.py:70-76]().
*   **Official documentation verified (20%)**: Confirms README or docs have been read [src/superclaude/pm_agent/confidence.py:77-83]().
*   **OSS implementations referenced (15%)**: Checks for external library research [src/superclaude/pm_agent/confidence.py:84-90]().
*   **Root cause identified (15%)**: Ensures the fundamental issue is understood [src/superclaude/pm_agent/confidence.py:91-97]().

### Thresholds and Recommendations
| Score | Confidence Level | Recommendation |
| :--- | :--- | :--- |
| ≥ 0.9 | High | Proceed immediately [src/superclaude/pm_agent/confidence.py:10](). |
| 0.7 - 0.89 | Medium | Present options to user [src/superclaude/pm_agent/confidence.py:11](). |
| < 0.7 | Low | STOP and request clarification [src/superclaude/pm_agent/confidence.py:12](). |

**Sources**: [src/superclaude/pm_agent/confidence.py:1-101](), [tests/unit/test_confidence.py:15-67]()

---

## SelfCheckProtocol

The `SelfCheckProtocol` handles post-execution verification. It is designed to detect "hallucinations" (where an AI claims a task is done but tests or requirements are missing).

### Verification Logic
The protocol enforces four mandatory checks:
1.  **Test Results**: Are all tests passing with valid output? [src/superclaude/pm_agent/self_check.py:55-60]()
2.  **Requirements Traceability**: Is every requirement explicitly met? [src/superclaude/pm_agent/self_check.py:61-65]()
3.  **Assumption Validation**: Have all implementation assumptions been verified? [src/superclaude/pm_agent/self_check.py:66-70]()
4.  **Evidence Audit**: Is there tangible evidence (code changes, logs)? [src/superclaude/pm_agent/self_check.py:71-75]()

**Sources**: [src/superclaude/pm_agent/self_check.py:12-91](), [tests/conftest.py:51-94]()

---

## ReflexionPattern

The `ReflexionPattern` manages the "Error Learning" loop. It allows the agent to recognize previously encountered errors and apply known solutions without re-investigating.

### Error Signature and Lookup
The pattern generates an `error_signature` by combining the error type, truncated message (with numbers normalized), and the test name [src/superclaude/pm_agent/reflexion.py:130-162]().

**Title: Reflexion Search and Storage Flow**
```mermaid
sequenceDiagram
    participant SC as SelfCorrectionEngine
    participant RP as ReflexionPattern
    participant MB as Mindbase (MCP)
    participant FS as FileSystem (JSONL)

    SC->>RP: get_solution(error_info)
    RP->>RP: _create_error_signature()
    RP->>MB: _search_mindbase(signature)
    Note over MB: Semantic Search (Optional)
    MB-->>RP: Match?
    alt No Mindbase Match
        RP->>FS: _search_local_files(signature)
        Note over FS: grep-based search in solutions_learned.jsonl
        FS-->>RP: Match?
    end
    RP-->>SC: return Solution | None
```
**Sources**: [src/superclaude/pm_agent/reflexion.py:76-100](), [src/superclaude/pm_agent/reflexion.py:164-212]()

### Storage Strategy
*   **Primary**: `docs/memory/solutions_learned.jsonl` stores a flat list of error/solution pairs [src/superclaude/pm_agent/reflexion.py:15-18]().
*   **Secondary**: Integration with the **Mindbase MCP** server for semantic vector search (if available) [src/superclaude/pm_agent/reflexion.py:93-97]().
*   **Detailed Analysis**: Significant errors generate markdown reports in `docs/mistakes/` [src/superclaude/pm_agent/reflexion.py:127-128]().

**Sources**: [src/superclaude/pm_agent/reflexion.py:1-128](), [src/superclaude/execution/self_correction.py:83-105]()

---

## TokenBudgetManager

The `TokenBudgetManager` optimizes resource consumption by assigning token limits based on task complexity.

### Allocation Tiers
| Tier | Token Budget | Typical Tasks |
| :--- | :--- | :--- |
| **Simple** | 200 | Documentation, typo fixes, comments. |
| **Medium** | 1,000 | Bug fixes, small feature additions. |
| **Complex** | 2,500 | Refactoring, new modules, architecture changes. |

### Implementation Details
The manager tracks `tokens_used` against the `limit` and provides warnings when usage exceeds 80% of the allocated budget. This data is fed into `workflow_metrics.jsonl` for long-term efficiency analysis.

**Sources**: [src/superclaude/pm_agent/token_budget.py:12-53](), [docs/memory/WORKFLOW_METRICS_SCHEMA.md:12-28]()

---

## Integration with Pytest
The framework exposes these patterns as **pytest fixtures**, allowing developers to enforce quality gates during automated testing.

```python
# Example of using the confidence marker in a test
@pytest.mark.confidence_check
def test_feature_implementation(confidence_checker, sample_context):
    score = confidence_checker.assess(sample_context)
    assert score >= 0.7  # Ensure we don't test low-confidence plans
```

**Sources**: [tests/unit/test_confidence.py:163-182](), [pyproject.toml:108-117]()

---

# Page: Execution Framework

# Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/research/task-tool-parallel-execution-results.md](docs/research/task-tool-parallel-execution-results.md)
- [src/superclaude/cli/doctor.py](src/superclaude/cli/doctor.py)
- [src/superclaude/cli/install_skill.py](src/superclaude/cli/install_skill.py)
- [src/superclaude/execution/__init__.py](src/superclaude/execution/__init__.py)
- [src/superclaude/execution/parallel.py](src/superclaude/execution/parallel.py)
- [src/superclaude/execution/reflection.py](src/superclaude/execution/reflection.py)
- [src/superclaude/execution/self_correction.py](src/superclaude/execution/self_correction.py)
- [src/superclaude/pm_agent/confidence.py](src/superclaude/pm_agent/confidence.py)
- [src/superclaude/pm_agent/reflexion.py](src/superclaude/pm_agent/reflexion.py)
- [src/superclaude/pytest_plugin.py](src/superclaude/pytest_plugin.py)
- [tests/integration/test_execution_engine.py](tests/integration/test_execution_engine.py)
- [tests/unit/test_parallel.py](tests/unit/test_parallel.py)
- [tests/unit/test_reflection.py](tests/unit/test_reflection.py)

</details>



## Purpose and Scope

The Execution Framework provides three coordinated engines that optimize task execution through automatic parallelization, pre-execution validation, and error learning. This document covers the technical implementation of parallel execution, 3-stage reflection, and self-correction mechanisms found in `src/superclaude/execution/`.

The framework integrates with the PM Agent's quality patterns (ConfidenceChecker, SelfCheckProtocol, ReflexionPattern) to enforce systematic workflows.

## Architecture Overview

The execution framework consists of three complementary engines integrated via the `intelligent_execute` orchestrator in [src/superclaude/execution/__init__.py:41-66]().

```mermaid
graph TB
    subgraph "Execution Framework (src/superclaude/execution/)"
        REFLECT["ReflectionEngine<br/>(reflection.py)"]
        PARALLEL["ParallelExecutor<br/>(parallel.py)"]
        CORRECT["SelfCorrectionEngine<br/>(self_correction.py)"]
    end
    
    subgraph "Integration Layer"
        INTELLIGENT["intelligent_execute()<br/>(__init__.py)"]
    end
    
    subgraph "Input"
        TASK["Task Description"]
        OPS["Operations List"]
        CTX["Context Dict"]
    end
    
    subgraph "Process Flow"
        STAGE1["Phase 1:<br/>Reflection × 3"]
        STAGE2["Phase 2:<br/>Parallel Planning"]
        STAGE3["Phase 3:<br/>Parallel Execution"]
        STAGE4["Phase 4:<br/>Self-Correction"]
    end
    
    TASK --> INTELLIGENT
    OPS --> INTELLIGENT
    CTX --> INTELLIGENT
    
    INTELLIGENT --> STAGE1
    STAGE1 --> REFLECT
    REFLECT -->|"should_proceed == True"| STAGE2
    REFLECT -->|"should_proceed == False"| BLOCKED["Return Blocked Status"]
    
    STAGE2 --> PARALLEL
    PARALLEL --> STAGE3
    
    STAGE3 --> STAGE4
    STAGE4 --> CORRECT
    CORRECT -->|"Success/Partial"| RESULT["Final Result Dict"]
```

**Diagram 1: Execution Framework Architecture**

Sources: [src/superclaude/execution/__init__.py:41-181](), [src/superclaude/execution/reflection.py:60-73](), [src/superclaude/execution/parallel.py:80-98](), [src/superclaude/execution/self_correction.py:71-81]()

---

## Reflection Engine (Phase 1)

### 3-Stage Pre-Execution Check
The `ReflectionEngine` implements the "Triple Reflection" pattern, requiring a confidence score of ≥70% to proceed with execution [src/superclaude/execution/reflection.py:2-9]().

| Stage | Focus | Weight | Implementation |
| :--- | :--- | :--- | :--- |
| **1. Clarity** | Requirement specificity and technical details | 50% | `_reflect_clarity` [src/superclaude/execution/reflection.py:156-220]() |
| **2. Mistakes** | Detection of similar past failure patterns | 30% | `_reflect_mistakes` [src/superclaude/execution/reflection.py:222-284]() |
| **3. Context** | Readiness of code, docs, and tools | 20% | `_reflect_context` [src/superclaude/execution/reflection.py:286-349]() |

### Decision Logic
The engine calculates a weighted `ConfidenceScore` [src/superclaude/execution/reflection.py:34-58](). If the score is below `CONFIDENCE_THRESHOLD` (0.7), execution is blocked and the engine returns specific `blockers` and `recommendations` [src/superclaude/execution/reflection.py:122-148]().

Sources: [src/superclaude/execution/reflection.py:81-88](), [src/superclaude/execution/reflection.py:115-119]()

---

## Parallel Execution Engine (Phase 2 & 3)

### ParallelExecutor Class
The `ParallelExecutor` manages the concurrent execution of independent operations using a `ThreadPoolExecutor` [src/superclaude/execution/parallel.py:100-101]().

```mermaid
graph LR
    subgraph "ParallelExecutor (parallel.py)"
        PLAN["plan(tasks)<br/>Line 103"]
        EXEC["execute(plan)<br/>Line 169"]
        EXECGRP["_execute_group(group)<br/>Line 204"]
    end
    
    subgraph "Data Entities"
        TASK["Task Object<br/>Line 31"]
        EPLAN["ExecutionPlan<br/>Line 60"]
        STATUS["TaskStatus Enum<br/>Line 21"]
    end
    
    TASK --> PLAN
    PLAN --> EPLAN
    EPLAN --> EXEC
    EXEC --> EXECGRP
    EXECGRP --> STATUS
```

**Diagram 2: Parallel Execution Entity Mapping**

Sources: [src/superclaude/execution/parallel.py:21-77](), [src/superclaude/execution/parallel.py:80-244]()

### Dependency and Wave Construction
1. **Planning**: The `plan()` method uses a topological sort to group tasks into `ParallelGroup` objects based on their `depends_on` IDs [src/superclaude/execution/parallel.py:113-142]().
2. **Speedup Estimation**: It calculates a `speedup` ratio by comparing `sequential_time_estimate` vs `parallel_time_estimate` [src/superclaude/execution/parallel.py:147-162]().
3. **Execution**: The `execute()` method processes groups sequentially, but tasks within each group are submitted to the thread pool simultaneously [src/superclaude/execution/parallel.py:182-187]().

Sources: [src/superclaude/execution/parallel.py:103-167](), [src/superclaude/execution/parallel.py:209-213]()

---

## Self-Correction Engine (Phase 4)

### Failure Analysis and Learning
The `SelfCorrectionEngine` is triggered when `intelligent_execute` detects a `TaskStatus.FAILED` or an unhandled exception [src/superclaude/execution/__init__.py:134-144]().

```mermaid
graph TB
    subgraph "Self-Correction Pipeline"
        DETECT["detect_failure()<br/>Line 107"]
        ANALYZE["analyze_root_cause()<br/>Line 116"]
        CATEGORIZE["_categorize_failure()<br/>Line 158"]
        SIMILAR["_find_similar_failures()<br/>Line 189"]
        LEARN["learn_and_prevent()<br/>Line 254"]
    end
    
    subgraph "Persistent Memory"
        REF_FILE["docs/memory/reflexion.json<br/>Line 88"]
    end
    
    DETECT --> ANALYZE
    ANALYZE --> CATEGORIZE
    ANALYZE --> SIMILAR
    SIMILAR --> REF_FILE
    ANALYZE --> LEARN
    LEARN --> REF_FILE
```

**Diagram 3: Self-Correction Data Flow**

Sources: [src/superclaude/execution/self_correction.py:71-114](), [src/superclaude/execution/self_correction.py:116-254]()

### Key Components
- **RootCause**: A dataclass storing the failure `category`, `prevention_rule`, and `validation_tests` [src/superclaude/execution/self_correction.py:24-39]().
- **Categorization**: Errors are classified into `validation`, `dependency`, `logic`, `assumption`, or `type` based on keyword matching in the error message [src/superclaude/execution/self_correction.py:158-187]().
- **Reflexion Memory**: Failures are stored in `reflexion.json` as `FailureEntry` objects [src/superclaude/execution/self_correction.py:43-68]().
- **Prevention**: The engine generates rules (e.g., "ALWAYS validate inputs before processing") to be applied in future executions [src/superclaude/execution/self_correction.py:221-228]().

Sources: [src/superclaude/execution/self_correction.py:88-92](), [src/superclaude/execution/self_correction.py:131-151]()

---

## Integration and Orchestration

### Intelligent Execution Workflow
The `intelligent_execute` function in [src/superclaude/execution/__init__.py:41-47]() serves as the primary entry point.

1. **Phase 1 (Reflection)**: Calls `ReflectionEngine.reflect()`. If confidence is < 0.7, it returns a `blocked` status [src/superclaude/execution/__init__.py:82-100]().
2. **Phase 2 (Planning)**: Converts operations to `Task` objects and creates an `ExecutionPlan` [src/superclaude/execution/__init__.py:108-121]().
3. **Phase 3 (Execution)**: Calls `ParallelExecutor.execute()`. It monitors for failures in the returned results [src/superclaude/execution/__init__.py:128-137]().
4. **Phase 4 (Correction)**: If `auto_correct` is enabled, it passes failures to `SelfCorrectionEngine.analyze_root_cause()` and `learn_and_prevent()` [src/superclaude/execution/__init__.py:139-164]().

### Convenience Functions
- **`quick_execute`**: Runs tasks in parallel without reflection or self-correction [src/superclaude/execution/__init__.py:206-222]().
- **`safe_execute`**: Executes a single operation with reflection [src/superclaude/execution/__init__.py:225-240]().

Sources: [src/superclaude/execution/__init__.py:1-241]()

## Testing the Framework
The execution framework is validated through:
- **Unit Tests**: Testing dependency resolution in `tests/unit/test_parallel.py` [tests/unit/test_parallel.py:75-160]() and reflection logic in `tests/unit/test_reflection.py`.
- **Integration Tests**: Testing the full orchestrator in `tests/integration/test_execution_engine.py` [tests/integration/test_execution_engine.py:37-94]().
- **Pytest Plugin**: Integration via the `reflexion` and `confidence_check` markers [src/superclaude/pytest_plugin.py:20-42]().

Sources: [src/superclaude/pytest_plugin.py:136-186]()

---

# Page: MCP Integration Architecture

# MCP Integration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture/pm-agent-auto-activation.md](docs/architecture/pm-agent-auto-activation.md)
- [docs/architecture/pm-agent-responsibility-cleanup.md](docs/architecture/pm-agent-responsibility-cleanup.md)
- [docs/capability-mapping-v5.md](docs/capability-mapping-v5.md)
- [docs/mcp/mcp-optional-design.md](docs/mcp/mcp-optional-design.md)
- [docs/research/pm-mode-performance-analysis.md](docs/research/pm-mode-performance-analysis.md)
- [docs/user-guide/mcp-servers.md](docs/user-guide/mcp-servers.md)
- [src/superclaude/cli/install_commands.py](src/superclaude/cli/install_commands.py)
- [src/superclaude/cli/install_mcp.py](src/superclaude/cli/install_mcp.py)
- [src/superclaude/cli/main.py](src/superclaude/cli/main.py)
- [src/superclaude/mcp/MCP_Airis-Agent.md](src/superclaude/mcp/MCP_Airis-Agent.md)
- [src/superclaude/mcp/MCP_Mindbase.md](src/superclaude/mcp/MCP_Mindbase.md)
- [src/superclaude/mcp/configs/airis-agent.json](src/superclaude/mcp/configs/airis-agent.json)
- [src/superclaude/mcp/configs/mindbase.json](src/superclaude/mcp/configs/mindbase.json)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_cli_install.py](tests/unit/test_cli_install.py)
- [tests/unit/test_confidence.py](tests/unit/test_confidence.py)

</details>



## Purpose and Scope

This document describes the technical architecture of MCP (Model Context Protocol) server integration within the SuperClaude Framework. It covers the dual deployment strategy (AIRIS Gateway vs. individual servers), installation mechanisms, transport protocols, server selection logic, and the HOT/COLD management system.

For user-facing MCP server usage and command integration, see [MCP Server Integration](#3.4). For information about how PM Agent patterns interact with MCP servers, see [PM Agent Quality Patterns](#4.3).

---

## Overview: MCP Integration Model

MCP servers are external Node.js or Python processes that extend Claude Code's capabilities through specialized tools. SuperClaude provides optional but performance-enhancing integrations with 8 core MCP servers, plus the **AIRIS MCP Gateway** which unifies 60+ tools through a single endpoint.

**Key Architectural Principles**:
- **Optional Enhancement**: Framework functions fully without MCP servers, but performance is degraded.
- **Performance Multiplier**: up to 98% token reduction with AIRIS Gateway [src/superclaude/cli/install_mcp.py:23]().
- **Dual Strategy**: Support for AIRIS Gateway (unified) vs. Individual Servers (standalone) [src/superclaude/cli/install_mcp.py:18-35]().
- **Transport Abstraction**: Support for `stdio` (process pipes) and `sse` (HTTP server-sent events) [src/superclaude/cli/install_mcp.py:24-39]().

### MCP Integration Stack

```mermaid
graph TB
    subgraph "User Layer"
        User["Developer"]
        Commands["SuperClaude Commands<br/>/sc:research, /sc:implement"]
    end
    
    subgraph "SuperClaude Framework [src/superclaude/cli/]"
        CLI["superclaude CLI<br/>main.py"]
        Installer["install_mcp.py<br/>install_mcp_servers()"]
        CLI --> Installer
    end
    
    subgraph "Claude Code Engine"
        ClaudeCLI["claude mcp add<br/>Registration API"]
        MCPClient["MCP Client<br/>Tool Invocation"]
    end
    
    subgraph "MCP Deployment: Option A - Gateway"
        Gateway["AIRIS Gateway [Docker]<br/>localhost:9400/sse"]
        HOT["HOT Tools<br/>tavily, context7, sequential"]
        COLD["COLD Tools<br/>serena, mindbase, playwright"]
        Gateway --> HOT
        Gateway --> COLD
    end
    
    subgraph "MCP Deployment: Option B - Individual"
        Tavily["tavily-mcp<br/>stdio: npx"]
        Context7["context7-mcp<br/>stdio: npx"]
        Sequential["sequential-thinking<br/>stdio: npx"]
    end
    
    User --> Commands
    Installer --> ClaudeCLI
    ClaudeCLI -.->|registers| Gateway
    ClaudeCLI -.->|registers| Tavily
    
    MCPClient -->|SSE| Gateway
    MCPClient -->|stdio| Tavily
```

**Sources**: [src/superclaude/cli/install_mcp.py:18-91](), [src/superclaude/cli/main.py:103-146](), [docs/user-guide/mcp-servers.md:1-21]()

---

## Deployment Strategies

SuperClaude supports two MCP deployment strategies with different trade-offs.

### Strategy Comparison

| Aspect | AIRIS Gateway (Recommended) | Individual Servers (Legacy/Minimal) |
|--------|---------------|-------------------|
| **Tools Available** | 60+ tools unified | 8 core tools |
| **Token Efficiency** | 98% reduction (HOT/COLD) | Standard |
| **Installation** | Docker Compose [src/superclaude/cli/install_mcp.py:172]() | npm/npx per server [src/superclaude/cli/install_mcp.py:35]() |
| **Transport** | `sse` [src/superclaude/cli/install_mcp.py:24]() | `stdio` [src/superclaude/cli/install_mcp.py:39]() |
| **Management** | Single endpoint | Multiple processes |
| **Key File** | `docker-compose.dist.yml` | `MCP_SERVERS` registry |

**Sources**: [src/superclaude/cli/install_mcp.py:18-98](), [docs/user-guide/mcp-servers.md:170-176]()

---

## AIRIS Gateway Architecture

The AIRIS MCP Gateway is the recommended unified solution. It manages tool lifecycle and context window optimization.

### HOT/COLD Management System

The gateway categorizes tools to minimize token overhead in Claude's context window:
- **HOT Tools**: Always active and present in the tool definition list (e.g., `tavily`, `context7`, `sequential-thinking`).
- **COLD Tools**: Definitions are swapped in/out or lazy-loaded to prevent "context bloat" from 60+ simultaneous tool definitions [src/superclaude/cli/install_mcp.py:23]().

### Gateway Deployment Flow

```mermaid
sequenceDiagram
    participant CLI as superclaude CLI<br/>install_mcp.py
    participant Docker as Docker Engine
    participant Gateway as AIRIS Gateway Container
    participant Claude as Claude Code Config
    
    CLI->>Docker: check_docker_available()
    Docker-->>CLI: ✅ Running
    
    CLI->>CLI: Create ~/.superclaude/airis-mcp-gateway/
    CLI->>CLI: Download docker-compose.yml [Line 26]
    
    CLI->>Docker: docker compose up -d
    Docker->>Gateway: Start SSE Server on :9400
    
    CLI->>Claude: claude mcp add --transport sse airis-mcp-gateway http://localhost:9400/sse
    Claude-->>CLI: ✅ Success
```

**Sources**: [src/superclaude/cli/install_mcp.py:172-269](), [src/superclaude/mcp/MCP_Airis-Agent.md:15-22]()

---

## Individual Server Architecture

For users without Docker or requiring specific standalone tools, SuperClaude maintains a registry of high-performance MCP servers.

### Server Registry (`MCP_SERVERS`)

The framework defines individual servers in `src/superclaude/cli/install_mcp.py` [lines 35-98]().

| Server Name | Implementation | Purpose |
|-------------|----------------|---------|
| `sequential-thinking` | `@modelcontextprotocol/server-sequential-thinking` | Multi-step analysis [Line 36] |
| `context7` | `@upstash/context7-mcp` | Documentation retrieval [Line 43] |
| `tavily` | `tavily-mcp@0.1.2` | Web search [Line 82] |
| `serena` | `git+https://github.com/oraios/serena` | Semantic code analysis [Line 66] |
| `playwright` | `@playwright/mcp` | E2E browser testing [Line 59] |

### API Key Handling

The installer automatically detects required environment variables for servers like `tavily` (`TAVILY_API_KEY`) or `magic` (`TWENTYFIRST_API_KEY`) [src/superclaude/cli/install_mcp.py:56, 88]().

```python
# Logic in install_mcp_server()
if "api_key_env" in server_info:
    api_key = os.getenv(server_info["api_key_env"])
    if not api_key:
        api_key = click.prompt(f"Enter {server_info['api_key_description']}")
```

**Sources**: [src/superclaude/cli/install_mcp.py:340-362](), [src/superclaude/cli/install_mcp.py:390-410]()

---

## Installation Logic and Integrity

The `superclaude mcp` command [src/superclaude/cli/main.py:103]() routes to the installation logic in `install_mcp.py`.

### Integrity Verification

To prevent supply-chain attacks during download of configuration templates or Docker files, the framework implements SHA-256 verification.

```python
def _verify_file_integrity(filepath: Path, expected_sha256: Optional[str]) -> bool:
    # Uses hashlib.sha256() to verify downloaded content
    # Returns False on mismatch to halt installation
```

**Sources**: [src/superclaude/cli/install_mcp.py:128-158](), [src/superclaude/cli/install_mcp.py:27-29]()

### Prerequisite Validation

Before installation, `check_prerequisites()` ensures the environment is compatible:
1. **Claude CLI**: Checks `claude --version` [Line 276].
2. **Node.js**: Required for `npx` based servers [Line 294].
3. **Python/UV**: Required for `uvx` based servers like `serena` [Line 307].

**Sources**: [src/superclaude/cli/install_mcp.py:271-316]()

---

## Server Selection Logic

SuperClaude utilizes context-based routing to decide which MCP server to activate. This is handled via the PM Agent and command instructions.

### Routing Table

| Context / Trigger | Primary Server | Secondary Server |
|-------------------|----------------|------------------|
| Web Search / `/sc:research` | `tavily` | `sequential-thinking` |
| UI Generation / `component` | `magic` | `context7` |
| Refactoring / Multi-file | `serena` | `morphllm-fast-apply` |
| Complex Reasoning / `--think`| `sequential-thinking` | `airis-agent` |
| Browser Testing / `e2e` | `playwright` | `chrome-devtools` |

**Sources**: [docs/user-guide/mcp-servers.md:27-39](), [docs/capability-mapping-v5.md:10-18]()

---

## Technical Data Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserReq["User: 'Research latest React 19 features'"]
    end

    subgraph "Logic Space [src/superclaude/pm_agent/]"
        Intent["Intent Detection"]
        Router["Capability Router"]
        Intent --> Router
    end

    subgraph "Code Entity Space [src/superclaude/cli/]"
        Installer["install_mcp.py"]
        Registry["MCP_SERVERS Dictionary"]
        Tavily["tavily-mcp Tool"]
        
        Router -->|Activates| Tavily
        Installer -->|Registers| Registry
    end

    UserReq --> Intent
```

**Sources**: [src/superclaude/cli/install_mcp.py:35-98](), [docs/capability-mapping-v5.md:84-105]()

---

# Page: Dual Distribution System

# Dual Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/quick-check.yml](.github/workflows/quick-check.yml)
- [.github/workflows/readme-quality-check.yml](.github/workflows/readme-quality-check.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [VERSION](VERSION)
- [install.sh](install.sh)
- [package.json](package.json)
- [plugins/superclaude/scripts/clean_command_names.py](plugins/superclaude/scripts/clean_command_names.py)
- [pyproject.toml](pyproject.toml)
- [scripts/README.md](scripts/README.md)
- [scripts/ab_test_workflows.py](scripts/ab_test_workflows.py)
- [scripts/analyze_workflow_metrics.py](scripts/analyze_workflow_metrics.py)
- [scripts/build_superclaude_plugin.py](scripts/build_superclaude_plugin.py)
- [scripts/publish.sh](scripts/publish.sh)
- [setup.py](setup.py)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)
- [src/superclaude/scripts/clean_command_names.py](src/superclaude/scripts/clean_command_names.py)

</details>



## Purpose and Scope

This document describes SuperClaude's dual-channel distribution architecture, which publishes the framework to both PyPI (Python Package Index) and NPM (Node.js Package Manager). The system uses `hatchling` as the build backend for the Python package and wraps it with NPM scripts for cross-platform accessibility. This page covers build configuration, packaging rules, version management, and the installation flow for both distribution channels.

---

## Distribution Architecture

The SuperClaude Framework employs a primary-wrapper distribution model where the Python package serves as the canonical implementation, and the NPM package acts as a convenience wrapper for Node.js developers.

### Natural Language to Code Entity Mapping: Distribution

The following diagram maps high-level distribution concepts to the specific files and configurations that implement them.

```mermaid
graph TB
    subgraph "Source Space (Natural Language)"
        PythonPkg["Python Package Source"]
        PluginsDir["Commands & Agents"]
        Metadata["Package Metadata"]
        VersionVal["Version String"]
    end
    
    subgraph "Code Entity Space (Implementation)"
        Src["src/superclaude/"]
        Plugins["plugins/"]
        PyProject["pyproject.toml"]
        VersionFile["VERSION"]
        PkgJSON["package.json"]
    end
    
    subgraph "Distribution Artifacts"
        Wheel["superclaude-4.3.0-py3-none-any.whl"]
        Tarball["superclaude-4.3.0.tar.gz"]
        NPMPkg["@bifrost_inc/superclaude-4.3.0.tgz"]
    end
    
    PythonPkg --> Src
    PluginsDir --> Plugins
    Metadata --> PyProject
    VersionVal --> VersionFile
    
    PyProject -->|build-backend| Hatchling["hatchling.build"]
    Hatchling --> Wheel
    Hatchling --> Tarball
    
    PkgJSON -->|postinstall| InstallJS["bin/install.js"]
    InstallJS -->|wraps| Wheel
    PkgJSON --> NPMPkg
```

**Sources**: [pyproject.toml:1-15](), [package.json:1-7](), [VERSION:1-1](), [src/superclaude/__init__.py:8-8]()

---

## Python Package Distribution

### Hatchling Build Configuration

SuperClaude uses `hatchling` to manage the Python build process. The configuration ensures that both the core framework code and the external plugin definitions (commands/agents) are bundled into the distribution.

| Configuration Key | File | Purpose |
|:---|:---|:---|
| `build-backend` | [pyproject.toml:3-3]() | Defines `hatchling.build` as the PEP 517 backend. |
| `packages` | [pyproject.toml:70-70]() | Includes the `src/superclaude` directory. |
| `include` | [pyproject.toml:71-74]() | Explicitly bundles `src/` and `plugins/` in the wheel. |
| `force-include` | [pyproject.toml:76-78]() | Maps `src` to `superclaude/_src` and `plugins` to `superclaude/_plugins` within the wheel. |
| `sdist.include` | [pyproject.toml:80-88]() | Defines files for the Source Distribution (README, LICENSE, tests). |

**Sources**: [pyproject.toml:1-88]()

### Entry Points and Discovery

The package registers two critical entry points in `pyproject.toml` to enable CLI usage and automatic test integration.

```mermaid
graph LR
    subgraph "pyproject.toml Entry Points"
        Script["[project.scripts]<br/>superclaude"]
        Plugin["[project.entry-points.pytest11]<br/>superclaude"]
    end
    
    subgraph "Code Implementation"
        CLIMain["superclaude.cli.main:main"]
        PytestHook["superclaude.pytest_plugin"]
    end
    
    subgraph "User Interface"
        Terminal["$ superclaude doctor"]
        PytestRun["$ pytest --trace-config"]
    end
    
    Script --> CLIMain
    Plugin --> PytestHook
    
    CLIMain --> Terminal
    PytestHook --> PytestRun
```

1.  **CLI Entry Point**: Maps the `superclaude` command to the `main` function in `superclaude.cli.main` [pyproject.toml:62-63]().
2.  **Pytest Plugin**: Registers `superclaude.pytest_plugin` as a `pytest11` entry point [pyproject.toml:66-67](). This allows `pytest` to automatically discover and load SuperClaude fixtures and markers without requiring a `conftest.py` entry.

**Sources**: [pyproject.toml:61-68]()

---

## NPM Wrapper Distribution

The NPM package `@bifrost_inc/superclaude` acts as a delivery vehicle for the Python package, primarily targeting environments where Node.js is the primary runtime (like Claude Code).

### Lifecycle Hooks

The NPM distribution relies on Node.js scripts to bridge the gap to the Python environment:

*   **`postinstall`**: Triggers `node ./bin/install.js` [package.json:6-6](). This script is responsible for ensuring `pipx` or `pip` is available and installing the `superclaude` Python package from PyPI.
*   **`update`**: Triggers `node ./bin/update.js` [package.json:7-7]() to synchronize the Python framework with the latest version.

### Package Metadata

| Field | Value | Purpose |
|:---|:---|:---|
| `name` | `@bifrost_inc/superclaude` | Scoped package name on NPM [package.json:2-2](). |
| `preferGlobal` | `true` | Indicates the package should be installed globally [package.json:50-50](). |
| `engines` | `node: >=16` | Minimum Node.js version required for the wrapper scripts [package.json:39-41](). |

**Sources**: [package.json:1-52]()

---

## Version Management and CI/CD

SuperClaude enforces version consistency across multiple files during the build process.

### Version Synchronization

The version string `4.3.0` is synchronized across:
1.  The `VERSION` file [VERSION:1-1]().
2.  The Python package metadata `__version__` in `src/superclaude/__init__.py` [src/superclaude/__init__.py:8-8]().
3.  The `pyproject.toml` project version [pyproject.toml:7-7]().
4.  The `package.json` version [package.json:3-3]().

### Publication Pipeline

The `publish-pypi.yml` workflow automates the validation and distribution to PyPI.

```mermaid
graph TB
    Start["Release Published / Manual Trigger"]
    
    subgraph "Validation Step"
        CheckVer["Verify version consistency<br/>pyproject.toml vs __init__.py"]
        TwineCheck["twine check dist/*"]
    end
    
    subgraph "Build Step"
        BuildCmd["python -m build"]
    end
    
    subgraph "Publish Step"
        TestPyPI["Upload to TestPyPI"]
        ProdPyPI["Upload to PyPI"]
    end
    
    Start --> CheckVer
    CheckVer --> BuildCmd
    BuildCmd --> TwineCheck
    TwineCheck --> TestPyPI
    TwineCheck --> ProdPyPI
```

The workflow explicitly verifies that the `pyproject.toml` version matches the internal package version before proceeding with the build [github/workflows/publish-pypi.yml:60-82]().

**Sources**: [.github/workflows/publish-pypi.yml:1-116](), [src/superclaude/__init__.py:8-8](), [pyproject.toml:7-7]()

---

## Installation and Verification

The system supports multiple installation paths, all leading to the same operational state where the CLI and Pytest plugin are active.

### Verification Matrix

After installation via `pipx`, `npm`, or `install.sh`, the following checks confirm a successful dual distribution setup:

| Check | Command | Expected Result |
|:---|:---|:---|
| **CLI Availability** | `superclaude --version` | Returns `4.3.0` |
| **Plugin Loading** | `pytest --trace-config` | Output contains `superclaude` [github/workflows/test.yml:116-118]() |
| **Fixtures** | `pytest --fixtures` | Lists `confidence_checker`, `self_check_protocol`, etc. [github/workflows/test.yml:120-122]() |
| **Integrity** | `superclaude doctor` | Validates environment and command paths [github/workflows/test.yml:146-148]() |

**Sources**: [.github/workflows/test.yml:116-148](), [pyproject.toml:61-68]()

---

# Page: Security and Validation

# Security and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document describes SuperClaude Framework's security architecture and validation systems. It covers input validation, file system protection, credential management, MCP server security, and the PM Agent validation patterns that prevent errors before and after code execution. This architecture is designed around "secure-by-design" principles, ensuring that AI-assisted workflows do not compromise system integrity or expose sensitive data.

**Related Pages:**
- For PM Agent quality patterns implementation details, see [PM Agent Quality Patterns](4.3)
- For MCP integration architecture, see [MCP Integration Architecture](4.5)
- For configuration file formats, see [Configuration Files](6.1)

---

## Security Architecture Overview

SuperClaude implements defense-in-depth security through multiple validation layers operating at different stages of the development workflow, from pre-execution checks to continuous learning via reflexion.

Title: SuperClaude Security Flow
```mermaid
graph TB
    subgraph "Pre-Execution Layer"
        Input["User Input /sc:command"]
        ConfCheck["ConfidenceChecker.assess"]
        InputVal["Input Validators"]
        ContractVal["ContextContractValidator"]
    end
    
    subgraph "Runtime Layer"
        FileSys["FileSystemProtection"]
        CredMgmt["CredentialManagement"]
        MCPSec["MCPServerSecurity"]
        ExecEng["_run_command (subprocess.run)"]
    end
    
    subgraph "Post-Execution Layer"
        SelfCheck["SelfCheckProtocol.validate"]
        SecRough["SecurityRoughcheckValidator"]
        TestRun["TestRunnerValidator"]
    end
    
    subgraph "Continuous Layer"
        Reflexion["ReflexionPattern (reflexion.jsonl)"]
        ContractEnf["ContractEnforcement"]
    end
    
    Input --> InputVal
    InputVal --> ConfCheck
    ConfCheck --> ContractVal
    ContractVal --> FileSys
    FileSys --> CredMgmt
    CredMgmt --> MCPSec
    MCPSec --> ExecEng
    ExecEng --> SelfCheck
    SelfCheck --> SecRough
    SecRough --> TestRun
    TestRun --> Reflexion
    Reflexion --> ContractEnf
```

**Sources:** [SECURITY.md:5-12](), [CHANGELOG.md:19-21](), [src/superclaude/pm_agent/confidence.py:40-60]()

---

## Input Validation and Sanitization

### Command Parameter Validation

All slash commands undergo strict parameter validation. A critical security enhancement in version 4.3.0 involved the removal of `shell=True` in internal execution to prevent shell injection vulnerabilities.

| Validation Type | Implementation | Purpose |
|-----------------|----------------|---------|
| **Type Checking** | Parameter schemas | Ensure correct data types for CLI arguments |
| **Path Sanitization** | `_run_command` logic | Block `../` sequences and verify absolute paths |
| **Shell Security** | List-based `subprocess.run` | Replaced `shell=True` with direct execution via `$SHELL` |
| **Integrity Verification**| SHA-256 Hashing | Verify downloaded assets (e.g., docker-compose) |

**Sources:** [CHANGELOG.md:13-13](), [CHANGELOG.md:19-20]()

### SHA-256 Integrity Verification

The framework now verifies the integrity of downloaded external resources to prevent Man-in-the-Middle (MitM) attacks or corrupted deployments.

Title: Integrity Verification Flow
```mermaid
sequenceDiagram
    participant CLI as superclaude install
    participant Net as Remote Repository
    participant Sec as Integrity Engine
    participant FS as Local File System

    CLI->>Net: Download mcp-config/docker-compose
    Net-->>CLI: File Content
    CLI->>Sec: SHA-256 Hash Check
    Note over Sec: Compare against hardcoded expected hash
    alt Hash Matches
        Sec->>FS: Write File to ~/.claude/
    else Hash Mismatch
        Sec->>CLI: Raise Security Alert / Abort
    end
```

**Sources:** [CHANGELOG.md:13-13]()

---

## File System Protection

### Access Control and Permissions

SuperClaude enforces strict boundaries to ensure the AI agent only modifies intended files within the project workspace or designated configuration directories.

**File System Protection Matrix:**

| Protection Mechanism | Location | Function |
|---------------------|----------|----------|
| **Path Validation** | All file operations | Prevent traversal attacks using absolute path resolution |
| **Permission Checks** | `~/.claude/` | User-only access (700/600) enforced during `install` |
| **Exclusion Rules** | `.gitignore` | Explicitly block `.claude/settings.json` and `.claude/skills/` from version control |
| **Integrity Validation** | SHA-256 | Verification of `docker-compose.yml` and `mcp-config` |

**Sources:** [CHANGELOG.md:13-13](), [CHANGELOG.md:24-24](), [SECURITY.md:119-123]()

---

## Credential and Configuration Security

### Credential Management Architecture

SuperClaude prioritizes environment variables over file-based secrets to minimize the risk of accidental credential leakage.

Title: Credential Flow and Secret Detection
```mermaid
graph TB
    subgraph "Credential Sources"
        ENV["Environment Variables (OS)"]
        CL_JSON[".claude.json (MCP Config)"]
    end
    
    subgraph "Detection Engine"
        SRV["SecurityRoughcheckValidator"]
        Patterns["SECRET_PATTERNS (Stripe, OpenAI, etc.)"]
    end
    
    subgraph "Protection Actions"
        Redact["Log Redaction"]
        Block["Block .env creation"]
        Alert["Security Alert"]
    end
    
    ENV --> SRV
    CL_JSON --> SRV
    Patterns --> SRV
    SRV --> Block
    SRV --> Redact
    SRV --> Alert
```

**Sources:** [SECURITY.md:150-151](), [CHANGELOG.md:22-22]()

---

## MCP Server Security

### AIRIS Gateway and Tool Management

The AIRIS MCP Gateway introduces a "HOT/COLD" tool management system which, besides performance, provides a security layer by limiting the active tool surface area.

**Security Benefits of AIRIS:**
- **HOT Tools:** Frequently used tools remain active but are strictly monitored.
- **COLD Tools:** Sensitive or rarely used tools are loaded on-demand, reducing the persistent attack surface.
- **Unified Endpoint:** Communication is consolidated through `localhost:9400`, allowing for centralized auditing of MCP traffic.

**Sources:** [CHANGELOG.md:38-41](), [CHANGELOG.md:50-51]()

---

## PM Agent Validation Patterns

### Pre-Execution: ConfidenceChecker

The `ConfidenceChecker` prevents "hallucinated" or incorrect implementations by requiring a high confidence score before proceeding. In version 4.3.0, stub methods were replaced with real logic for codebase searching and architecture documentation validation.

**Location:** `src/superclaude/pm_agent/confidence.py`

| Assessment Method | Implementation Detail | Weight |
|-------------------|-----------------------|--------|
| `_no_duplicates()` | Codebase search for existing logic | 25% |
| `_architecture_compliant()` | Architecture doc verification | 25% |
| `_has_official_docs()` | Research reference validation | 20% |
| `_root_cause_identified()`| Specificity check for root causes | 15% |
| `_has_oss_reference()` | External reference validation | 15% |

**Sources:** [CHANGELOG.md:20-20](), [src/superclaude/pm_agent/confidence.py:40-220]()

### Post-Execution: SelfCheckProtocol

The `SelfCheckProtocol` ensures quality gates are met after a task is performed. It specifically captures actual errors from `intelligent_execute()` to provide feedback for the reflexion system.

**Location:** `src/superclaude/pm_agent/self_check.py`

**The Four Questions (Post-Execution Validation):**
1. **Tests Passing?** - Verified against `TestRunnerValidator` output.
2. **Requirements Met?** - Cross-referenced with task definitions.
3. **No Assumptions?** - Verified against codebase context.
4. **Evidence Provided?** - Required logs or output captured from `subprocess.run`.

**Sources:** [CHANGELOG.md:21-21](), [src/superclaude/pm_agent/self_check.py:1-50]()

### Continuous Learning: ReflexionPattern

The `ReflexionPattern` provides the framework's "memory," allowing it to learn from security mistakes or workflow failures. It now includes HTTP API integration for Mindbase with graceful fallbacks.

**Location:** `src/superclaude/pm_agent/reflexion.py`

Title: Reflexion Learning Loop
```mermaid
graph LR
    Fail["Task Failure / Security Violation"] --> Record["ReflexionPattern.add_entry"]
    Record --> Store["reflexion.jsonl"]
    Store --> Mind["Mindbase HTTP API"]
    Mind --> Search["Semantic Search (Next Session)"]
    Search --> Warn["ConfidenceChecker Warning"]
    Warn --> Prev["Prevention of Repeat Error"]
```

**Sources:** [CHANGELOG.md:23-23](), [src/superclaude/pm_agent/reflexion.py:1-173]()

---

## Vulnerability Reporting and Severity

SuperClaude maintains a formal security policy for reporting vulnerabilities.

**Severity Levels (CVSS Based):**
- **Critical (9.0-10.0):** Remote code execution, arbitrary file access. (Target: 7-day fix).
- **High (7.0-8.9):** Privilege escalation, sensitive data exposure. (Target: 14-day fix).
- **Medium (4.0-6.9):** Information disclosure, DoS. (Target: 30-day fix).

**Contact:** anton.knoery@gmail.com

**Sources:** [SECURITY.md:15-22](), [SECURITY.md:119-138]()

---

# Page: Plugin and Hook System

# Plugin and Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [plugins/superclaude/.claude-plugin/plugin.json](plugins/superclaude/.claude-plugin/plugin.json)
- [plugins/superclaude/.mcp.json](plugins/superclaude/.mcp.json)
- [plugins/superclaude/README.md](plugins/superclaude/README.md)
- [plugins/superclaude/hooks/hooks.json](plugins/superclaude/hooks/hooks.json)
- [src/superclaude/agents/README.md](src/superclaude/agents/README.md)
- [src/superclaude/agents/deep-research.md](src/superclaude/agents/deep-research.md)
- [src/superclaude/agents/repo-index.md](src/superclaude/agents/repo-index.md)
- [src/superclaude/agents/self-review.md](src/superclaude/agents/self-review.md)
- [src/superclaude/hooks/README.md](src/superclaude/hooks/README.md)
- [src/superclaude/hooks/hooks.json](src/superclaude/hooks/hooks.json)
- [src/superclaude/scripts/README.md](src/superclaude/scripts/README.md)
- [src/superclaude/scripts/session-init.sh](src/superclaude/scripts/session-init.sh)

</details>



## Purpose and Scope

The Plugin and Hook System provides SuperClaude's extensibility architecture, enabling automatic discovery of pytest fixtures, event-driven automation through hooks, and deployment of commands/agents/skills to Claude Code. The system uses a dual-distribution strategy with files maintained in both `plugins/superclaude/` (source of truth) and `src/superclaude/` (package distribution), ensuring seamless installation across multiple platforms (PyPI, NPM).

This page covers the pytest plugin entry point mechanism, hook configuration system, agent/command deployment architecture, and the build-time plugin packaging process.

**Sources:** [pyproject.toml:61-67](), [MANIFEST.in:20-30](), [src/superclaude/hooks/README.md:1-19]()

---

## System Architecture Overview

The plugin system consists of three primary subsystems working together:

| Subsystem | Mechanism | Configuration | Deployment Target |
|-----------|-----------|---------------|------------------|
| **Pytest Plugin** | Python entry point auto-discovery | `pyproject.toml` `[project.entry-points.pytest11]` | Pytest plugin registry |
| **Hook System** | Event-driven script execution | `hooks/hooks.json` | Shell scripts in `scripts/` |
| **Agent/Command Deployment** | File copying via CLI | `superclaude install` command | `~/.claude/commands/sc/`, `~/.claude/skills/` |

**Sources:** [pyproject.toml:61-67](), [src/superclaude/hooks/hooks.json:1-15](), [src/superclaude/hooks/README.md:1-19]()

---

## Hook System Architecture

### Event-Driven Automation

The hook system provides event-driven script execution triggered by Claude Code lifecycle events. Hooks are defined in JSON configuration files and execute shell scripts or prompts.

**Diagram: Hook System Execution Flow**

```mermaid
graph TB
    subgraph "HookConfiguration"
        ["hooks.json"] -- "defines" --> ["HookDefinition"]
    end
    
    subgraph "EventTriggers"
        ["SessionStart"] -- "triggers" --> ["Lookup"]
        ["Stop"] -- "triggers" --> ["Lookup"]
        ["PostToolUse"] -- "triggers" --> ["Lookup"]
    end
    
    subgraph "HookExecution"
        ["Lookup"] -- "finds" --> ["hooks.json"]
        ["hooks.json"] -- "validates" --> ["TypeCheck"]
        ["TypeCheck"] -- "command" --> ["ShellExec"]
        ["TypeCheck"] -- "prompt" --> ["AIPrompt"]
    end
    
    subgraph "ScriptsAndPrompts"
        ["ShellExec"] --> ["session-init.sh"]
        ["AIPrompt"] --> ["VerifyEditPrompt"]
        ["AIPrompt"] --> ["CleanupPrompt"]
    end

    ["session-init.sh"] -- "calls" --> ["GitStatus"]
    ["session-init.sh"] -- "calls" --> ["TokenBudgetRemind"]
```

**Sources:** [src/superclaude/hooks/hooks.json:1-15](), [plugins/superclaude/hooks/hooks.json:1-37](), [src/superclaude/scripts/session-init.sh:1-31]()

### Hook Configuration Format

Hooks are defined in `plugins/superclaude/hooks/hooks.json`. The system supports three primary triggers: `SessionStart`, `Stop`, and `PostToolUse`.

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "${CLAUDE_PLUGIN_ROOT}/scripts/session-init.sh",
            "timeout": 10000
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "prompt",
            "prompt": "Verify the edit was correct..."
          }
        ]
      }
    ]
  }
}
```

**Sources:** [plugins/superclaude/hooks/hooks.json:1-37]()

### SessionStart Hook Implementation

The `SessionStart` hook executes `session-init.sh` which performs initialization tasks:

```bash
# src/superclaude/scripts/session-init.sh:5-16
if git status --porcelain > /dev/null 2>&1; then
    status=$(git status --porcelain)
    if [ -z "$status" ]; then
        echo "📊 Git: clean"
    else
        count=$(echo "$status" | wc -l | tr -d ' ')
        echo "📊 Git: ${count} files"
    fi
fi
```

**Sources:** [src/superclaude/scripts/session-init.sh:5-16]()

---

## Agent Deployment System

### Agent File Structure

Agents are defined as markdown files with YAML frontmatter. Claude Code consumes these as specialized behavioral instructions.

**Diagram: Agent Natural Language to Code Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ["DeepResearchAgent"] -- "defines" --> ["ResearchWorkflow"]
        ["RepoIndexAgent"] -- "defines" --> ["IndexingProcedure"]
        ["SelfReviewAgent"] -- "defines" --> ["QualityChecklist"]
    end

    subgraph "CodeEntitySpace"
        ["ResearchWorkflow"] -- "maps_to" --> ["src/superclaude/agents/deep-research.md"]
        ["IndexingProcedure"] -- "maps_to" --> ["src/superclaude/agents/repo-index.md"]
        ["QualityChecklist"] -- "maps_to" --> ["src/superclaude/agents/self-review.md"]
    end

    ["src/superclaude/agents/repo-index.md"] -- "specifies" --> ["PROJECT_INDEX.md"]
    ["src/superclaude/agents/self-review.md"] -- "specifies" --> ["reflexion.jsonl"]
```

**Sources:** [src/superclaude/agents/deep-research.md:1-32](), [src/superclaude/agents/repo-index.md:1-31](), [src/superclaude/agents/self-review.md:1-34]()

### Agent Metadata Format

Each agent file begins with YAML frontmatter used for categorization and discovery.

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Unique identifier | `repo-index` |
| `description` | Functional summary | `Repository indexing assistant` |
| `category` | Domain classification | `discovery`, `quality`, `analysis` |

**Sources:** [src/superclaude/agents/repo-index.md:1-5](), [src/superclaude/agents/self-review.md:1-5]()

---

## Command and Skill Deployment

### Dual-Location Strategy

SuperClaude maintains plugin files in two locations to support both development and distribution.

**Diagram: Deployment and Sync Logic**

```mermaid
graph TB
    subgraph "SourceSpace"
        ["plugins/superclaude/commands/"]
        ["plugins/superclaude/agents/"]
        ["plugins/superclaude/hooks/"]
    end

    subgraph "DistributionSpace"
        ["src/superclaude/commands/"]
        ["src/superclaude/agents/"]
        ["src/superclaude/hooks/"]
    end

    subgraph "TargetSpace"
        ["~/.claude/commands/sc/"]
        ["~/.claude/skills/"]
    end

    ["plugins/superclaude/commands/"] -- "ManualSync" --> ["src/superclaude/commands/"]
    ["src/superclaude/commands/"] -- "MANIFEST.in" --> ["WheelPackage"]
    ["WheelPackage"] -- "superclaude_install" --> ["~/.claude/commands/sc/"]
```

**Sources:** [src/superclaude/agents/README.md:11-19](), [src/superclaude/hooks/README.md:9-18](), [MANIFEST.in:20-30]()

### Packaging Rules

The `MANIFEST.in` file ensures that non-Python assets are included in the distribution:

```text
# MANIFEST.in:10-20
recursive-include src/superclaude *.py *.md *.ts *.json *.sh
recursive-include src/superclaude/hooks *.json
recursive-include plugins/superclaude *.py *.md *.ts *.json *.sh
```

**Sources:** [MANIFEST.in:10-20]()

---

## Plugin Lifecycle and Extension Points

### Pytest Plugin Discovery

SuperClaude registers itself as a pytest plugin using entry points in `pyproject.toml`. This allows the framework to inject custom markers (like `hallucination` or `confidence_check`) and fixtures into the testing environment.

```toml
# pyproject.toml:65-67
[project.entry-points.pytest11]
superclaude = "superclaude.pytest_plugin"
```

**Sources:** [pyproject.toml:65-67]()

### Extension Points

1.  **Custom Hooks**: Users can add new triggers in `hooks.json` to automate pre-session or post-tool execution tasks.
2.  **Specialized Agents**: New `.md` files in the `agents/` directory allow for domain-specific AI personas.
3.  **Slash Commands**: Commands added to the `commands/` directory are automatically discovered by the `superclaude install` CLI tool.

**Sources:** [src/superclaude/hooks/README.md:1-19](), [src/superclaude/agents/README.md:1-21](), [src/superclaude/scripts/README.md:1-20]()

---

## Implementation Details: Repo Index Agent

The `repo-index` agent illustrates the plugin system's ability to define complex multi-step procedures as static assets.

**Core Duties:**
- Inspect directory structures (`src/`, `tests/`, `docs/`). [src/superclaude/agents/repo-index.md:12-12]()
- Surface high-risk or recently changed files. [src/superclaude/agents/repo-index.md:13-13]()
- Regenerate `PROJECT_INDEX.md` if older than 7 days. [src/superclaude/agents/repo-index.md:14-14]()

**Operating Procedure:**
1. Detect freshness of existing index. [src/superclaude/agents/repo-index.md:18-18]()
2. Run parallel glob searches for code, docs, config, tests, and scripts. [src/superclaude/agents/repo-index.md:19-19]()
3. Generate a compact brief for the primary SuperClaude Agent. [src/superclaude/agents/repo-index.md:20-27]()

**Sources:** [src/superclaude/agents/repo-index.md:1-31]()

---

# Page: Future: Capability-Driven Architecture (v5)

# Future: Capability-Driven Architecture (v5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Development/ARCHITECTURE.md](docs/Development/ARCHITECTURE.md)
- [docs/Development/PROJECT_STATUS.md](docs/Development/PROJECT_STATUS.md)
- [docs/Development/ROADMAP.md](docs/Development/ROADMAP.md)
- [docs/Development/TASKS.md](docs/Development/TASKS.md)
- [docs/Development/installation-flow-understanding.md](docs/Development/installation-flow-understanding.md)
- [docs/Development/pm-agent-ideal-workflow.md](docs/Development/pm-agent-ideal-workflow.md)
- [docs/Development/project-structure-understanding.md](docs/Development/project-structure-understanding.md)
- [docs/capability-mapping-v5.md](docs/capability-mapping-v5.md)
- [src/superclaude/cli/install_commands.py](src/superclaude/cli/install_commands.py)
- [src/superclaude/cli/install_mcp.py](src/superclaude/cli/install_mcp.py)
- [src/superclaude/cli/main.py](src/superclaude/cli/main.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_cli_install.py](tests/unit/test_cli_install.py)
- [tests/unit/test_confidence.py](tests/unit/test_confidence.py)

</details>



## Purpose and Scope

This document describes the planned v5 architecture for the SuperClaude Framework, which transitions from a command-driven model to a capability-driven model. The v5 design collapses approximately 30 explicit slash commands into 7 canonical capabilities with natural language intent-based routing. This evolution aims to reduce "command flood" cognitive overhead while maintaining full backward compatibility during the migration phases.

For information about the current v4 command system, see [Slash Commands Reference](). For details on the current MCP integration patterns, see [MCP Integration Architecture]().

## Architecture Evolution: v4 → v5

### Current State (v4.x)

The current v4 architecture implements a large number of explicit slash commands (currently 26-30 depending on the profile) through the `superclaude install` mechanism [src/superclaude/cli/main.py:26-101](). Each command requires the user to know and specify the exact command name (e.g., `/sc:research`), creating cognitive overhead.

**Diagram: v4 Command-Driven Architecture**

```mermaid
graph TB
    User["User"]
    
    subgraph "Command Layer (~30 commands)"
        Research["/sc:research"]
        Brainstorm["/sc:brainstorm"]
        Implement["/sc:implement"]
        Test["/sc:test"]
        Analyze["/sc:analyze"]
        Design["/sc:design"]
        More["... 24 more commands"]
    end
    
    subgraph "Execution Layer"
        PMAgent["PM Agent<br/>ConfidenceChecker<br/>SelfCheckProtocol"]
        Agents["16 Specialized Agents<br/>backend-architect<br/>security-engineer<br/>etc."]
    end
    
    subgraph "MCP Layer"
        Tavily["tavily MCP"]
        Context7["context7 MCP"]
        Sequential["sequential-thinking MCP"]
        Serena["serena MCP"]
    end
    
    User -->|"Must know exact command"| Research
    User -->|"Must know exact command"| Brainstorm
    User -->|"Must know exact command"| Implement
    User -->|"Must know exact command"| Test
    
    Research --> PMAgent
    Brainstorm --> PMAgent
    Implement --> PMAgent
    Test --> PMAgent
    
    PMAgent --> Agents
    Agents --> Tavily
    Agents --> Context7
    Agents --> Sequential
    Agents --> Serena
```

**Sources**: [src/superclaude/cli/main.py:43-101](), [docs/Development/ARCHITECTURE.md:25-43](), [docs/capability-mapping-v5.md:3-6]()

### Proposed State (v5.0.0)

The v5 architecture introduces an intent detection layer that routes natural language requests to 7 canonical capabilities. Users express intent in natural language; the system determines which capability and implementation (MCP server) to use based on a priority routing configuration.

**Diagram: v5 Capability-Driven Architecture**

```mermaid
graph TB
    User["User"]
    
    subgraph "Intent Detection Layer"
        NL["Natural Language Input<br/>'Check if code has security issues'"]
        IntentClassifier["Intent Classifier<br/>security_analysis → summarize"]
    end
    
    subgraph "Capability Layer (7 capabilities)"
        Search["search<br/>Web/docs/code search"]
        Summarize["summarize<br/>Extract, analyze, compare"]
        Retrieve["retrieve<br/>Knowledge base access"]
        Plan["plan<br/>Task decomposition"]
        Edit["edit<br/>File editing, refactoring"]
        Execute["execute<br/>Scripts, workflows, builds"]
        Record["record<br/>Memory storage"]
    end
    
    subgraph "Implementation Layer"
        Gateway["gateway-config.yaml<br/>Priority-based routing"]
        MCPServers["MCP Server Pool<br/>tavily, context7, sequential-thinking<br/>serena, mindbase, bash, etc."]
    end
    
    User --> NL
    NL --> IntentClassifier
    IntentClassifier --> Summarize
    
    Search --> Gateway
    Summarize --> Gateway
    Retrieve --> Gateway
    Plan --> Gateway
    Edit --> Gateway
    Execute --> Gateway
    Record --> Gateway
    
    Gateway --> MCPServers
```

**Sources**: [docs/capability-mapping-v5.md:8-19](), [docs/capability-mapping-v5.md:84-124]()

## The 7-Verb Capability Model

### Capability Definitions

The v5 architecture defines exactly 7 canonical capabilities. Each represents a fundamental developer operation implemented by one or more MCP servers registered in the system [src/superclaude/cli/install_mcp.py:35-98]().

| Capability | Description | Primary MCP Implementations | Current v4 Commands |
|------------|-------------|---------------------------|---------------------|
| **search** | Web/docs/code search and discovery | `tavily`, `fetch`, `context7` | `/sc:research`, `/sc:index-repo`, `/sc:troubleshoot` |
| **summarize** | Extract, analyze, compare information | `sequential-thinking`, `native` | `/sc:analyze`, `/sc:explain`, `/sc:estimate`, `/sc:recommend` |
| **retrieve** | Knowledge base and memory access | `mindbase`, `memory` | `/sc:load`, `/sc:index`, `/sc:help` |
| **plan** | Task decomposition and strategy | `airis-agent`, `sequential-thinking` | `/sc:brainstorm`, `/sc:design`, `/sc:spec-panel`, `/sc:workflow` |
| **edit** | File editing and code refactoring | `serena`, `native` | `/sc:implement`, `/sc:improve`, `/sc:cleanup`, `/sc:document` |
| **execute** | Scripts, workflows, test execution | `bash`, `docker`, `pytest` | `/sc:build`, `/sc:test`, `/sc:git`, `/sc:spawn`, `/sc:task` |
| **record** | Memory storage and observations | `mindbase`, `memory` | `/sc:save`, `/sc:reflect` |

**Sources**: [docs/capability-mapping-v5.md:10-19](), [docs/capability-mapping-v5.md:20-76](), [src/superclaude/cli/install_mcp.py:35-98]()

### Capability-to-Command Mapping

**Diagram: Command Collapse Mapping**

```mermaid
graph LR
    subgraph "v4 Commands (Legacy)"
        C1["/sc:research"]
        C2["/sc:index-repo"]
        C3["/sc:troubleshoot"]
        C4["/sc:analyze"]
        C5["/sc:explain"]
        C6["/sc:estimate"]
        C7["/sc:recommend"]
        C9["/sc:load"]
        C10["/sc:index"]
        C12["/sc:brainstorm"]
        C13["/sc:design"]
        C15["/sc:implement"]
        C16["/sc:improve"]
        C18["/sc:build"]
        C19["/sc:test"]
        C21["/sc:save"]
        C22["/sc:reflect"]
    end
    
    subgraph "v5 Capabilities (7)"
        Cap1["search"]
        Cap2["summarize"]
        Cap3["retrieve"]
        Cap4["plan"]
        Cap5["edit"]
        Cap6["execute"]
        Cap7["record"]
    end
    
    C1 --> Cap1
    C2 --> Cap1
    C3 --> Cap1
    
    C4 --> Cap2
    C5 --> Cap2
    C6 --> Cap2
    C7 --> Cap2
    
    C9 --> Cap3
    C10 --> Cap3
    
    C12 --> Cap4
    C13 --> Cap4
    
    C15 --> Cap5
    C16 --> Cap5
    
    C18 --> Cap6
    C19 --> Cap6
    
    C21 --> Cap7
    C22 --> Cap7
```

**Sources**: [docs/capability-mapping-v5.md:20-76]()

## Intent Detection and Routing

### Intent Classification System

The v5 architecture introduces an intent detection layer that analyzes natural language input and routes it to the appropriate capability. The system uses keyword matching and context analysis to determine intent.

**Diagram: Intent → Capability → Implementation Flow**

```mermaid
sequenceDiagram
    participant User
    participant IntentDetector as "Intent Detector"
    participant CapabilityRouter as "Capability Router"
    participant GatewayConfig as "gateway-config.yaml"
    participant MCPServer as "MCP Server"
    
    User->>IntentDetector: "Check if this code has security issues"
    IntentDetector->>IntentDetector: Extract keywords:<br/>"security", "check", "code"
    IntentDetector->>IntentDetector: Classify intent:<br/>security_analysis
    IntentDetector->>CapabilityRouter: capability=summarize,<br/>implementation_hint=sequential-thinking
    
    CapabilityRouter->>GatewayConfig: Load capability config
    GatewayConfig-->>CapabilityRouter: implementations=[sequential-thinking (priority 1),<br/>native (priority 2)]
    
    CapabilityRouter->>CapabilityRouter: Evaluate conditions:<br/>complexity=high
    CapabilityRouter->>MCPServer: Use sequential-thinking MCP
    
    MCPServer-->>CapabilityRouter: Analysis result
    CapabilityRouter-->>User: Security analysis report
```

**Sources**: [docs/capability-mapping-v5.md:84-124](), [docs/capability-mapping-v5.md:152-165]()

### gateway-config.yaml Schema

The `gateway-config.yaml` file defines the capability routing logic. Each capability specifies multiple implementations with priority and condition-based selection.

**Example: Capability Configuration Structure**

```yaml
# Proposed v5 Schema
capabilities:
  summarize:
    description: "Extract, analyze, compare"
    implementations:
      - name: sequential-thinking
        priority: 1
        conditions:
          - complexity: "high"
          - multi_step: true
      - name: native
        priority: 2
        conditions:
          - complexity: "low"
    fallback: native

  edit:
    description: "File editing and refactoring"
    implementations:
      - name: serena
        priority: 1
        conditions:
          - scope: "multi_file"
          - refactoring: true
      - name: native
        priority: 2
    fallback: native
```

**Sources**: [docs/capability-mapping-v5.md:126-207]()

## Implementation Routing Architecture

### MCP Server Selection Logic

The capability router selects MCP server implementations using a priority-based system. This leverages the existing registry of MCP servers defined in the codebase [src/superclaude/cli/install_mcp.py:35-98]().

**Diagram: Implementation Selection Algorithm**

```mermaid
graph TB
    Start["User Intent Classified"]
    GetCap["Load Capability Config<br/>from gateway-config.yaml"]
    GetImpls["Get Implementation List<br/>Sorted by Priority"]
    
    EvalLoop["For each implementation"]
    CheckCond["Evaluate Conditions<br/>complexity, scope, etc."]
    CondMatch{"Conditions<br/>Match?"}
    
    UseImpl["Use Implementation"]
    NextImpl["Try Next Implementation"]
    Fallback["Use Fallback Implementation"]
    
    Execute["Execute via MCP Server"]
    Return["Return Result"]
    
    Start --> GetCap
    GetCap --> GetImpls
    GetImpls --> EvalLoop
    
    EvalLoop --> CheckCond
    CheckCond --> CondMatch
    
    CondMatch -->|Yes| UseImpl
    CondMatch -->|No| NextImpl
    
    NextImpl -->|More impls| EvalLoop
    NextImpl -->|No more| Fallback
    
    UseImpl --> Execute
    Fallback --> Execute
    Execute --> Return
```

**Sources**: [docs/capability-mapping-v5.md:126-234](), [src/superclaude/cli/install_mcp.py:35-98]()

### Code Entity Mapping: v4 Commands to v5 Capabilities

The following diagram shows how current command installation and CLI entry points will be refactored into capability handlers.

**Diagram: Code-Level Transformation**

```mermaid
graph TB
    subgraph "v4 Code Structure"
        MainCLI["src/superclaude/cli/main.py<br/>@main.command() decorators<br/>install(), mcp(), doctor()"]
        
        InstallCmd["src/superclaude/cli/install_commands.py<br/>install_commands()<br/>Copy 30 .md files"]
        
        Commands["plugins/superclaude/commands/<br/>research.md<br/>brainstorm.md<br/>implement.md<br/>test.md"]
    end
    
    subgraph "v5 Code Structure (Proposed)"
        CapRouter["src/superclaude/capabilities/router.py<br/>CapabilityRouter class<br/>route_intent(user_input)"]
        
        IntentEngine["src/superclaude/capabilities/intent.py<br/>IntentClassifier class<br/>classify(user_input) → Capability"]
        
        Capabilities["src/superclaude/capabilities/<br/>search.py<br/>summarize.py<br/>retrieve.py<br/>plan.py<br/>edit.py<br/>execute.py<br/>record.py"]
        
        GatewayLoader["src/superclaude/capabilities/config.py<br/>load_gateway_config()<br/>select_implementation()"]
        
        MCPRegistry["src/superclaude/cli/install_mcp.py<br/>MCP_SERVERS registry<br/>AIRIS_GATEWAY config"]
    end
    
    MainCLI --> InstallCmd
    InstallCmd --> Commands
    
    CapRouter --> IntentEngine
    IntentEngine --> Capabilities
    Capabilities --> GatewayLoader
    GatewayLoader --> MCPRegistry
    
    Commands -.->|"Refactor into"| Capabilities
```

**Sources**: [src/superclaude/cli/main.py:15-101](), [src/superclaude/cli/install_commands.py:12-89](), [docs/capability-mapping-v5.md:20-83]()

## Migration Strategy: v4 → v5

### Three-Phase Migration Path

The migration follows a gradual deprecation strategy to ensure zero breaking changes for existing users.

1.  **Phase 1: Soft Deprecation (v5.0.0)**:
    *   Add capability router alongside existing command system.
    *   Route v4 commands through capability layer internally.
    *   Emit deprecation warnings in command output.
2.  **Phase 2: Capability Aliases (v5.4.0)**:
    *   Add shorthand commands: `/search`, `/plan`, `/edit`, etc.
    *   Primary documentation transitions to natural language.
    *   Legacy `/sc:*` commands marked for End-of-Life.
3.  **Phase 3: Command Removal (v6.0.0)**:
    *   Remove all v4 command files from `plugins/superclaude/commands/` [src/superclaude/cli/install_commands.py:92-123]().
    *   Pure capability-based system with natural language as the primary interface.

**Sources**: [docs/capability-mapping-v5.md:267-283](), [src/superclaude/cli/install_commands.py:92-123]()

## Token Efficiency Analysis

### Projected Token Savings

The capability-driven model reduces token overhead by eliminating explicit command parsing and the "command flood" in the prompt context.

| Scenario | v4 Tokens (Est.) | v5 Tokens (Est.) | Savings | Reason |
|----------|-----------|-----------|---------|--------|
| Security analysis | ~500 | ~100 | 80% | No command string parsing, direct intent mapping |
| Multi-step research | ~800 | ~200 | 75% | Single intent vs. multiple command invocations |
| Memory storage | ~300 | ~50 | 83% | Natural language more concise than command syntax |

**Sources**: [docs/capability-mapping-v5.md:293-299]()

### Efficiency Mechanisms

*   **Elimination of Command Parsing**: v4 requires parsing `/sc:command --option value` syntax; v5 processes natural language directly.
*   **Intent-Based Routing**: Single classification pass instead of multiple command lookups in the context.
*   **Automatic Tool Selection**: System selects optimal MCP server (e.g., `tavily` vs `context7`) without requiring user-specified flags [src/superclaude/cli/install_mcp.py:35-98]().

**Sources**: [docs/capability-mapping-v5.md:293-299](), [src/superclaude/cli/install_mcp.py:35-98]()

---

# Page: Development Guide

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

# Page: CLI Architecture and Commands

# CLI Architecture and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/capability-mapping-v5.md](docs/capability-mapping-v5.md)
- [src/superclaude/cli/install_commands.py](src/superclaude/cli/install_commands.py)
- [src/superclaude/cli/install_mcp.py](src/superclaude/cli/install_mcp.py)
- [src/superclaude/cli/main.py](src/superclaude/cli/main.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_cli_install.py](tests/unit/test_cli_install.py)
- [tests/unit/test_confidence.py](tests/unit/test_confidence.py)

</details>



This document covers the internal architecture of the SuperClaude command-line interface system, including command installation, MCP server management, and diagnostic utilities. The CLI is built using Click and provides the primary management interface for the SuperClaude Framework.

For information about the dual distribution system (npm/PyPI), see page 4.6. For command and skill installation mechanics, see page 5.2.

## Architecture Overview

The SuperClaude CLI is implemented as a Click-based command group in [src/superclaude/cli/main.py:15-23]() with primary commands for managing the framework installation, MCP servers, and skills.

**CLI Command Structure**

```mermaid
graph TB
    subgraph "CLI Entry Point"
        main["main()<br/>Click group<br/>@click.group()"]
    end
    
    subgraph "Command Definitions"
        install_cmd["install<br/>Install slash commands<br/>@main.command()"]
        mcp_cmd["mcp<br/>Manage MCP servers<br/>@main.command()"]
        update_cmd["update<br/>Update commands<br/>@main.command()"]
        install_skill_cmd["install-skill<br/>Install skills<br/>@main.command()"]
        doctor_cmd["doctor<br/>Health check<br/>@main.command()"]
    end
    
    subgraph "Implementation Logic"
        install_commands_mod["install_commands.py<br/>install_commands()<br/>install_agents()"]
        install_mcp_mod["install_mcp.py<br/>install_mcp_servers()<br/>install_airis_gateway()"]
        install_skill_mod["install_skill.py<br/>install_skill_command()"]
        doctor_mod["doctor.py<br/>run_doctor()"]
    end
    
    main --> install_cmd
    main --> mcp_cmd
    main --> update_cmd
    main --> install_skill_cmd
    main --> doctor_cmd
    
    install_cmd --> install_commands_mod
    mcp_cmd --> install_mcp_mod
    update_cmd --> install_commands_mod
    install_skill_cmd --> install_skill_mod
    doctor_cmd --> doctor_mod
```

**CLI Command Reference**

| Command | Purpose | Implementation | Default Target |
|---------|---------|----------------|----------------|
| `superclaude install` | Install slash commands and agents | [main.py:26-102]() | `~/.claude/commands/sc/` |
| `superclaude mcp` | Install/manage MCP servers | [main.py:103-147]() | User scope |
| `superclaude update` | Force update commands and agents | [main.py:148-182]() | `~/.claude/commands/sc/` |
| `superclaude install-skill` | Install optional skills | [main.py:183-221]() | `~/.claude/skills/` |
| `superclaude doctor` | Verify installation health | [main.py:222-261]() | N/A |

Sources: [src/superclaude/cli/main.py:1-261]()

## Command and Agent Installation System

The installation system copies markdown-based slash commands and agent definitions from the package source to the Claude Code configuration directories.

**Installation Logic Flow**

```mermaid
flowchart TD
    subgraph "Source Discovery"
        get_cmd_src["_get_commands_source()<br/>Finds commands/ dir"]
        get_agt_src["_get_agents_source()<br/>Finds agents/ dir"]
    end
    
    subgraph "Deployment"
        install_cmds["install_commands()<br/>Copies to sc/ subfolder"]
        install_agts["install_agents()<br/>Copies to agents/ folder"]
    end
    
    subgraph "Filesystem"
        cmd_target["~/.claude/commands/sc/*.md"]
        agt_target["~/.claude/agents/*.md"]
    end
    
    get_cmd_src --> install_cmds
    get_agt_src --> install_agts
    install_cmds --> cmd_target
    install_agts --> agt_target
```

**Source Resolution Strategy**
The `_get_commands_source()` [src/superclaude/cli/install_commands.py:92-124]() and `_get_agents_source()` [src/superclaude/cli/install_commands.py:165-191]() functions use a tiered approach:
1. **Package Root**: Looks for `commands/` or `agents/` inside the installed site-packages.
2. **Development Root**: Looks for `plugins/superclaude/commands/` or `agents/` relative to the repository root.

**Installation Behavior**
- **Namespace**: Commands are placed in `~/.claude/commands/sc/` [src/superclaude/cli/install_commands.py:23-25]() to ensure they appear under the `/sc:` prefix in Claude Code.
- **Integrity**: Uses `shutil.copy2()` [src/superclaude/cli/install_commands.py:57]() to preserve file metadata during deployment.
- **Force Flag**: Unless `--force` is provided, existing files are skipped [src/superclaude/cli/install_commands.py:51-53]().

Sources: [src/superclaude/cli/install_commands.py:1-240]()

## MCP Server Management System

SuperClaude provides a sophisticated MCP management system that supports the unified **AIRIS Gateway** and a registry of individual specialized servers.

**MCP Registry (Selection)**

| Server | Capability | Command / Transport |
|--------|------------|---------------------|
| `airis-mcp-gateway` | 60+ tools, HOT/COLD management | SSE (Docker-based) |
| `sequential-thinking` | Multi-step problem solving | `npx @modelcontextprotocol/server-sequential-thinking` |
| `tavily` | Real-time web search | `npx tavily-mcp@0.1.2` |
| `serena` | Semantic code analysis | `uvx serena start-mcp-server` |
| `context7` | Library documentation | `npx @upstash/context7-mcp` |

Sources: [src/superclaude/cli/install_mcp.py:21-98]()

**AIRIS Gateway Installation**
The recommended installation method uses `install_airis_gateway()` [src/superclaude/cli/install_mcp.py:172-230](), which:
1. Verifies Docker availability via `_run_command(["docker", "info"])` [src/superclaude/cli/install_mcp.py:161-170]().
2. Creates a dedicated directory at `~/.superclaude/airis-mcp-gateway/` [src/superclaude/cli/install_mcp.py:197]().
3. Downloads `docker-compose.yml` and a template configuration [src/superclaude/cli/install_mcp.py:204-207]().
4. Starts the gateway using `docker compose up -d` [src/superclaude/cli/install_mcp.py:221]().

**Integrity Verification**
The system includes a SHA-256 verification utility `_verify_file_integrity()` [src/superclaude/cli/install_mcp.py:128-158]() to ensure downloaded configuration files have not been tampered with.

Sources: [src/superclaude/cli/install_mcp.py:101-230]()

## Diagnostic and Health Utilities

The `doctor` command executes a suite of checks to verify the environment and installation state.

**Doctor Checks**
- **Pytest Plugin**: Verifies if the SuperClaude plugin is correctly loaded by pytest.
- **Skills**: Checks for the presence of optional skill bundles in `~/.claude/skills/`.
- **Configuration**: Validates existence of required framework configuration files.

The implementation in `run_doctor()` [src/superclaude/cli/main.py:237]() aggregates results into a report format, which is then rendered by the CLI with status symbols (✅/❌) [src/superclaude/cli/main.py:244-250]().

Sources: [src/superclaude/cli/main.py:222-261]()

## File System Layout After Installation

The CLI commands create a specific directory structure in the user's home directory to organize SuperClaude components.

**Installation Directory Structure**

```mermaid
graph TB
    subgraph "~/.claude/"
        commands_dir["commands/<br/>Claude Code commands"]
        skills_dir["skills/<br/>Optional skills"]
        agents_dir["agents/<br/>Specialized Agents"]
    end
    
    subgraph "~/.claude/commands/sc/"
        research_md["research.md<br/>/sc:research command"]
        implement_md["implement.md<br/>/sc:implement command"]
        other_cmds["... (30 total)"]
    end
    
    subgraph "~/.claude/agents/"
        pm_agent_md["pm.md<br/>@pm agent"]
        researcher_md["researcher.md<br/>@researcher agent"]
    end
    
    subgraph "~/.superclaude/"
        airis_dir["airis-mcp-gateway/<br/>Docker compose setup"]
    end
    
    commands_dir --> commands_dir_sc["sc/"]
    commands_dir_sc --> research_md
    commands_dir_sc --> other_cmds
    
    agents_dir --> pm_agent_md
    agents_dir --> researcher_md
    
    airis_dir --> compose_yml["docker-compose.yml"]
```

**Directory Purposes**

| Directory | Created By | Purpose |
|-----------|------------|---------|
| `~/.claude/commands/sc/` | `superclaude install` | Slash commands for Claude Code [src/superclaude/cli/install_commands.py:25]() |
| `~/.claude/agents/` | `superclaude install` | Agent definitions for Claude Code [src/superclaude/cli/install_commands.py:204]() |
| `~/.claude/skills/` | `superclaude install-skill` | Optional skill bundles [src/superclaude/cli/main.py:187]() |
| `~/.superclaude/airis-mcp-gateway/` | `superclaude mcp` | AIRIS Gateway Docker setup [src/superclaude/cli/install_mcp.py:197]() |

Sources: [src/superclaude/cli/install_commands.py:12-235](), [src/superclaude/cli/install_mcp.py:197]()

## Integration with Shell Installation Script

The CLI is the primary engine used by the framework's bootstrap scripts. The `install.sh` script typically wraps `superclaude install` and `superclaude doctor` to provide a "one-click" setup experience.

**Workflow Integration**
1. **Package Installation**: `pip install` or `uv pip install` of the SuperClaude package.
2. **Command Deployment**: The script calls `superclaude install` [src/superclaude/cli/main.py:43]() to populate the Claude Code command directory.
3. **Validation**: The script calls `superclaude doctor` [src/superclaude/cli/main.py:228]() to ensure the environment is ready for the PM Agent.

Sources: [src/superclaude/cli/main.py:43-241]()

---

# Page: Testing and CI/CD Pipeline

# Testing and CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pull-sync-framework.yml](.github/workflows/pull-sync-framework.yml)
- [.github/workflows/quick-check.yml](.github/workflows/quick-check.yml)
- [.github/workflows/readme-quality-check.yml](.github/workflows/readme-quality-check.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [install.sh](install.sh)
- [plugins/superclaude/scripts/clean_command_names.py](plugins/superclaude/scripts/clean_command_names.py)
- [scripts/README.md](scripts/README.md)
- [scripts/ab_test_workflows.py](scripts/ab_test_workflows.py)
- [scripts/analyze_workflow_metrics.py](scripts/analyze_workflow_metrics.py)
- [scripts/build_superclaude_plugin.py](scripts/build_superclaude_plugin.py)
- [scripts/publish.sh](scripts/publish.sh)
- [scripts/sync_from_framework.py](scripts/sync_from_framework.py)
- [setup.py](setup.py)
- [src/superclaude/scripts/clean_command_names.py](src/superclaude/scripts/clean_command_names.py)
- [tests/integration/test_pytest_plugin.py](tests/integration/test_pytest_plugin.py)
- [tests/unit/test_reflexion.py](tests/unit/test_reflexion.py)
- [tests/unit/test_self_check.py](tests/unit/test_self_check.py)
- [tests/unit/test_token_budget.py](tests/unit/test_token_budget.py)

</details>



This document describes the testing infrastructure, continuous integration workflows, and package distribution pipeline for the SuperClaude Framework. It covers the multi-tier quality strategy, PM Agent test infrastructure, workflow metrics collection, and automated publishing to PyPI and NPM.

## Overview of Testing Strategy

The SuperClaude Framework implements a comprehensive testing strategy designed to ensure quality while maintaining fast feedback loops for developers.

### Three-Tier Quality Strategy

The framework utilizes GitHub Actions to enforce quality across different stages of the development lifecycle.

Title: GitHub Actions Quality Tiers
```mermaid
graph TB
    subgraph "Tier 1: Quick Checks (2-3 min)"
        PR[Pull Request] --> QuickTest["quick-check.yml<br/>Unit tests (Python 3.10)<br/>Ruff linter<br/>Ruff format"]
    end
    
    subgraph "Tier 2: Full Test Suite (5-8 min)"
        Push[Push to master/integration] --> Matrix["test.yml<br/>Matrix: Python 3.10-3.12<br/>Full test suite<br/>Plugin verification<br/>Doctor health check"]
        Matrix --> Coverage["codecov upload<br/>fail_ci_if_error: false"]
    end
    
    subgraph "Tier 3: README Quality (1-2 min)"
        PR_MD[PR with .md changes] --> README["readme-quality-check.yml<br/>Structure consistency<br/>Link validation<br/>Translation sync"]
    end
    
    subgraph "Publishing Pipeline"
        Release[GitHub Release] --> Publish["publish-pypi.yml<br/>Build validation<br/>Version consistency<br/>TestPyPI/PyPI"]
    end
    
    QuickTest --> Merge{Pass?}
    Matrix --> Merge
    README --> Merge
    Merge -->|Yes| Release
```

Sources: [.github/workflows/quick-check.yml:1-50](), [.github/workflows/test.yml:1-176](), [.github/workflows/readme-quality-check.yml:1-30](), [.github/workflows/publish-pypi.yml:1-31]()

## Quick Check Workflow

The `Quick Check` workflow provides rapid feedback on pull requests by running essential quality gates on a single Python version.

### Workflow Configuration

Title: Quick Check Execution Flow
```mermaid
graph LR
    PR["Pull Request"] --> Trigger["on: pull_request"]
    Trigger --> Setup["Python 3.10 setup<br/>UV Installation"]
    Setup --> Deps["uv pip install -e .[dev]"]
    Deps --> Lint["ruff check src/ tests/"]
    Lint --> Format["ruff format --check"]
    Format --> Test["pytest tests/unit/ -v"]
    Test --> Plugin["Verify pytest plugin"]
    Plugin --> Summary["GitHub summary"]
```

Sources: [.github/workflows/quick-check.yml:1-55]()

### Key Features
- **Fast Execution**: Restricted to a 10-minute timeout [.github/workflows/quick-check.yml:11]().
- **UV Package Manager**: Uses `uv` for ultra-fast dependency installation [.github/workflows/quick-check.yml:22-29]().
- **Linter/Formatter**: Uses `ruff` for both linting and formatting checks [.github/workflows/quick-check.yml:35-42]().
- **Plugin Verification**: Ensures the `superclaude` pytest plugin loads correctly by checking `pytest --trace-config` [.github/workflows/quick-check.yml:43-46]().

## Full Test Suite Workflow

The `Tests` workflow executes comprehensive validation across multiple Python versions (3.10, 3.11, 3.12) with complete test coverage [.github/workflows/test.yml:11-18]().

### Workflow Components
1. **Matrix Testing**: Runs on Ubuntu Latest across supported Python versions [.github/workflows/test.yml:13-17]().
2. **Coverage Reporting**: Generates XML and terminal coverage reports for Python 3.10 [.github/workflows/test.yml:50-54]().
3. **Plugin Check**: Specifically verifies that core fixtures like `confidence_checker`, `self_check_protocol`, and `token_budget` are available [.github/workflows/test.yml:120-123]().
4. **Doctor Check**: Runs `superclaude doctor --verbose` to ensure the CLI health check utility functions in a clean environment [.github/workflows/test.yml:146-148]().

Sources: [.github/workflows/test.yml:1-176]()

## README Quality Check

The `README Quality Check` workflow ensures documentation consistency across 4 languages and validates link integrity.

### READMEQualityChecker Implementation
The workflow dynamically creates a `readme_checker.py` script to perform three core assessments:

| Check | Logic | File Reference |
|-------|-------|----------------|
| **Structure Consistency** | Extracts heading structures and compares header counts across multi-lang files. | [.github/workflows/readme-quality-check.yml:63-91]() |
| **Link Validation** | Validates local file existence and checks HTTP status for key domains (GitHub, PyPI, NPM). | [.github/workflows/readme-quality-check.yml:92-151]() |
| **Translation Sync** | Compares modification times to ensure translations aren't lagging behind the main README. | [.github/workflows/readme-quality-check.yml:152-173]() |

Sources: [.github/workflows/readme-quality-check.yml:38-173]()

## Publishing Pipeline

The publishing pipeline handles package distribution to PyPI with strict version and structure validation.

### Build and Publish Process
The `Publish to PyPI` workflow follows a multi-step verification process before uploading:

1. **Version Consistency**: A Python script verifies that `project.version` in `pyproject.toml` exactly matches `superclaude.__version__` [.github/workflows/publish-pypi.yml:59-82]().
2. **Package Validation**: Uses `twine check` to validate the metadata of the built distribution files [.github/workflows/publish-pypi.yml:95-98]().
3. **Target Selection**:
    - **TestPyPI**: Used for manual triggers or non-release testing [.github/workflows/publish-pypi.yml:101-108]().
    - **PyPI (Production)**: Triggered automatically on GitHub Release publication [.github/workflows/publish-pypi.yml:110-115]().
4. **Installation Test**: A secondary job `test-installation` attempts to install the package from TestPyPI and run a basic CLI version check to ensure the published artifact is functional [.github/workflows/publish-pypi.yml:137-173]().

Sources: [.github/workflows/publish-pypi.yml:1-173]()

## Framework Synchronization

The `Pull Sync from Framework` workflow automates the process of pulling updates from the core framework into plugin-specific distributions.

### Sync Logic
- **Namespace Isolation**: Uses `scripts/sync_from_framework.py` to transform content (e.g., adding `sc:` prefix to commands) [.github/workflows/pull-sync-framework.yml:57-62]().
- **Protection Check**: Ensures that "Plugin-owned" files (like `README.md`, `SECURITY.md`, and `core/` directories) are not overwritten during the sync [.github/workflows/pull-sync-framework.yml:63-89]().
- **Automated PR**: Creates a reviewable Pull Request with the changes instead of pushing directly to main [.github/workflows/pull-sync-framework.yml:123-141]().

Sources: [.github/workflows/pull-sync-framework.yml:1-141](), [scripts/sync_from_framework.py:66-112]()

## Metrics and Optimization

The framework includes scripts for analyzing workflow efficiency based on metrics collected during execution.

### Analysis Tools
- **Workflow Analysis**: `scripts/analyze_workflow_metrics.py` calculates success rates, average token usage, and identifies inefficiencies like token budget overruns [.scripts/analyze_workflow_metrics.py:101-186]().
- **A/B Testing**: `scripts/ab_test_workflows.py` uses `scipy.stats` to perform t-tests between different workflow variants, determining if changes provide statistically significant improvements in token efficiency [.scripts/ab_test_workflows.py:79-143]().

Sources: [scripts/analyze_workflow_metrics.py:1-200](), [scripts/ab_test_workflows.py:1-210]()

---

# Page: Component Development

# Component Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/quick-check.yml](.github/workflows/quick-check.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [install.sh](install.sh)
- [plugins/superclaude/scripts/clean_command_names.py](plugins/superclaude/scripts/clean_command_names.py)
- [scripts/ab_test_workflows.py](scripts/ab_test_workflows.py)
- [scripts/analyze_workflow_metrics.py](scripts/analyze_workflow_metrics.py)
- [scripts/build_superclaude_plugin.py](scripts/build_superclaude_plugin.py)
- [setup.py](setup.py)
- [src/superclaude/scripts/clean_command_names.py](src/superclaude/scripts/clean_command_names.py)

</details>



## Purpose and Scope

This document provides technical guidance for developing new components in the SuperClaude Framework. It covers the creation of **commands**, **agents**, **hooks**, **validators**, and **scripts** — the core extensibility points in the system. It also details the build process for plugin artifacts and the automated cleanup utilities used during development.

For information about the overall architecture, see [System Architecture](#4). For CLI command implementation, see [CLI Architecture and Commands](#5.1). For testing requirements, see [Testing and CI/CD Pipeline](#5.3). For deployment, see [Package Distribution and Publishing](#5.5).

**Sources**: [scripts/build_superclaude_plugin.py:1-7](), [src/superclaude/scripts/clean_command_names.py:1-15]()

---

## Component Architecture Overview

The SuperClaude Framework uses a plugin-based architecture where components are defined as markdown files with YAML frontmatter or JSON configuration files. All components are distributed through two parallel directory structures: `src/superclaude/` for package distribution and `plugins/superclaude/` for plugin system integration.

### Component Type Hierarchy

```mermaid
graph TB
    subgraph "Component Types"
        Commands["Commands<br/>/sc:* slash commands<br/>30 behavioral instructions"]
        Agents["Agents<br/>Specialized personas<br/>Domain expertise"]
        Hooks["Hooks<br/>Event triggers<br/>Session automation"]
        Validators["Validators<br/>Quality gates<br/>Pre-execution checks"]
        Scripts["Scripts<br/>Utility automation<br/>Shell and Python"]
    end
    
    subgraph "Distribution Paths"
        SrcDist["src/superclaude/<br/>Package distribution<br/>PyPI deployment"]
        PluginDist["plugins/superclaude/<br/>Plugin system<br/>Development source"]
    end
    
    subgraph "Runtime System"
        ClaudeCommands["~/.claude/commands/sc/<br/>Installed commands<br/>User-facing interface"]
        PMInit["PM Mode Init<br/>Session start hooks<br/>Validator chains"]
        MCPIntegration["MCP Server Integration<br/>External tool coordination"]
    end
    
    Commands --> SrcDist
    Agents --> SrcDist
    Hooks --> SrcDist
    Validators --> SrcDist
    Scripts --> SrcDist
    
    Commands --> PluginDist
    Agents --> PluginDist
    Hooks --> PluginDist
    Validators --> PluginDist
    Scripts --> PluginDist
    
    SrcDist --> ClaudeCommands
    Hooks --> PMInit
    Validators --> PMInit
    Commands --> MCPIntegration
    Agents --> MCPIntegration
```

**Sources**: [scripts/build_superclaude_plugin.py:74-76](), [install.sh:200-218]()

---

## Plugin Build Process

The framework includes a specialized build script, `scripts/build_superclaude_plugin.py`, which generates the final distribution artifacts from unified sources.

### Build Workflow

The build process performs the following operations:
1. **Metadata Loading**: Loads `metadata.json` and injects the version from the root `VERSION` file [scripts/build_superclaude_plugin.py:21-33]().
2. **Artifact Cleaning**: Cleans the `dist/plugins/superclaude` directory [scripts/build_superclaude_plugin.py:69-72]().
3. **Directory Copying**: Recursively copies `agents`, `commands`, `hooks`, `scripts`, and `skills` from the source to the distribution folder [scripts/build_superclaude_plugin.py:74-76]().
4. **Manifest Rendering**: Uses templates (`plugin.template.json`, `marketplace.template.json`) to generate the final `.claude-plugin/plugin.json` and `marketplace.json` files [scripts/build_superclaude_plugin.py:78-86]().
5. **Test Bundling**: Copies plugin-specific tests into the manifest directory [scripts/build_superclaude_plugin.py:88-91]().

### Natural Language to Code Entity Space: Build System

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Metadata["Plugin Metadata"]
        Artifacts["Plugin Artifacts"]
        Manifests["Plugin Manifests"]
    end

    subgraph "Code Entity Space"
        BuildScript["scripts/build_superclaude_plugin.py"]
        MetadataJSON["plugins/superclaude/manifest/metadata.json"]
        VersionFile["VERSION"]
        PluginJSON["dist/plugins/superclaude/.claude-plugin/plugin.json"]
        DistRoot["dist/plugins/superclaude/"]
    end

    Metadata -- "defined in" --> MetadataJSON
    Metadata -- "versioned by" --> VersionFile
    BuildScript -- "reads" --> MetadataJSON
    BuildScript -- "reads" --> VersionFile
    BuildScript -- "populates" --> DistRoot
    BuildScript -- "renders" --> PluginJSON
    Artifacts -- "stored in" --> DistRoot
    Manifests -- "output to" --> PluginJSON
```

**Sources**: [scripts/build_superclaude_plugin.py:15-18](), [scripts/build_superclaude_plugin.py:50-93]()

---

## Command Development

Commands are defined as markdown files with YAML frontmatter. A critical development utility, `src/superclaude/scripts/clean_command_names.py`, ensures that these files remain clean and follow framework conventions.

### Command Name Cleanup
The framework derives command names from the plugin name and filename, making explicit `name:` attributes in frontmatter redundant [src/superclaude/scripts/clean_command_names.py:5-7]().

The `clean_command_names.py` script:
- Scans the `commands/` directory [src/superclaude/scripts/clean_command_names.py:141]().
- Uses regex `^\s*name\s*:\s*.*$` to identify and remove redundant name attributes [src/superclaude/scripts/clean_command_names.py:57-64]().
- Normalizes whitespace and newlines after modification [src/superclaude/scripts/clean_command_names.py:66-70]().

### Command Creation Checklist

| Step | Requirement | Verification |
|------|-------------|--------------|
| 1 | Create `.md` file in `plugins/superclaude/commands/` | File exists in source |
| 2 | Add YAML frontmatter (category, complexity, mcp-servers) | Valid YAML structure |
| 3 | Run `clean_command_names.py` | Redundant `name:` attribute removed |
| 4 | Define Behavioral Flow | Step-by-step instructions present |
| 5 | Specify Critical Boundaries | Clear "Will/Won't" sections |

**Sources**: [src/superclaude/scripts/clean_command_names.py:1-125](), [plugins/superclaude/scripts/clean_command_names.py:1-125]()

---

## Hook and Script Development

Hooks enable event-driven automation, such as the `SessionStart` event which triggers environment initialization.

### Session Initialization Pattern
The `install.sh` script automates the setup of these hooks and commands. It performs prerequisite checks for Python 3.10+ and the `uv` package manager [install.sh:96-140](), then installs the package in editable mode [install.sh:177-198]().

The `superclaude install` command is then used to deploy 30 slash commands to `~/.claude/commands/sc/` [install.sh:210-211]().

### Natural Language to Code Entity Space: Initialization

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Prereqs["Prerequisite Checks"]
        PackageInstall["Package Installation"]
        CommandDeploy["Command Deployment"]
    end

    subgraph "Code Entity Space"
        InstallScript["install.sh"]
        CheckPython["check_python()"]
        CheckUV["check_uv()"]
        UVInstall["uv pip install -e '.[dev]'"]
        SCInstall["superclaude install"]
        TargetDir["~/.claude/commands/sc/"]
    end

    Prereqs -- "implemented by" --> CheckPython
    Prereqs -- "implemented by" --> CheckUV
    PackageInstall -- "uses" --> UVInstall
    CommandDeploy -- "calls" --> SCInstall
    SCInstall -- "writes to" --> TargetDir
    InstallScript -- "orchestrates" --> CheckPython
    InstallScript -- "orchestrates" --> UVInstall
    InstallScript -- "orchestrates" --> SCInstall
```

**Sources**: [install.sh:1-12](), [install.sh:177-218]()

---

## Workflow Optimization and Testing

New components should be evaluated using the framework's optimization scripts to ensure efficiency.

### A/B Testing and Metrics
Developers can use `scripts/ab_test_workflows.py` and `scripts/analyze_workflow_metrics.py` to compare component performance.
- **ABTestAnalyzer**: Performs t-tests between workflow variants to determine statistical significance (p < 0.05) [scripts/ab_test_workflows.py:23-94]().
- **WorkflowMetricsAnalyzer**: Identifies inefficiencies such as token budget overruns (e.g., >30% over expected budget for a given complexity) [scripts/analyze_workflow_metrics.py:148-186]().

### CI/CD Integration
The framework enforces quality through GitHub Actions:
- **quick-check.yml**: Runs unit tests and linters for rapid PR feedback [ .github/workflows/quick-check.yml:8-41]().
- **test.yml**: Executes a full test matrix across Python 3.10, 3.11, and 3.12 [ .github/workflows/test.yml:12-48]().
- **doctor-check**: Verifies system health using `superclaude doctor --verbose` [ .github/workflows/test.yml:124-149]().

**Sources**: [scripts/ab_test_workflows.py:1-12](), [scripts/analyze_workflow_metrics.py:1-11](), [ .github/workflows/README.md:1-35]()

---

# Page: Package Distribution and Publishing

# Package Distribution and Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/readme-quality-check.yml](.github/workflows/readme-quality-check.yml)
- [Makefile](Makefile)
- [VERSION](VERSION)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [scripts/README.md](scripts/README.md)
- [scripts/publish.sh](scripts/publish.sh)
- [scripts/uninstall_legacy.sh](scripts/uninstall_legacy.sh)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)

</details>



This document covers the SuperClaude Framework's build process, version management, and publication to PyPI and NPM registries. It detailing the automation provided by GitHub Actions and the supporting local scripts used for development and testing.

## Overview

SuperClaude Framework employs a dual-distribution strategy. The core logic is distributed as a Python package via PyPI, while an NPM package serves as a cross-platform wrapper to simplify installation for Node.js users. The build system utilizes `hatchling` as the build backend, defined in `pyproject.toml` [pyproject.toml:1-3]().

**Key Distribution Components:**
- **Build Backend**: `hatchling` [pyproject.toml:3]().
- **Primary Registry**: PyPI (`superclaude`) [pyproject.toml:6]().
- **Secondary Registry**: NPM (`@bifrost_inc/superclaude`) [package.json:2]().
- **Automation**: GitHub Actions `publish-pypi.yml` workflow [.github/workflows/publish-pypi.yml:1-173]().
- **Local Tooling**: `scripts/publish.sh` and `scripts/build_and_upload.py` [scripts/README.md:1-32]().

Sources: [pyproject.toml:1-8](), [package.json:1-4](), [.github/workflows/publish-pypi.yml:1-10](), [scripts/README.md:1-32]()

---

## Build System Architecture

The build process transforms the source code in `src/superclaude` and plugin assets in `plugins/` into distributable artifacts.

```mermaid
graph TB
    subgraph "Source Space (Code Entities)"
        PYPROJECT["pyproject.toml"]
        INIT_PY["src/superclaude/__init__.py"]
        SRC_DIR["src/superclaude/"]
        PLUGINS_DIR["plugins/"]
    end
    
    subgraph "Build Logic (Scripts & Actions)"
        BUILD_CMD["python -m build"]
        TWINE_CHECK["python -m twine check"]
        V_CHECK["Version Consistency Script"]
    end
    
    subgraph "Distribution Space (Artifacts)"
        WHEEL["dist/*.whl (Wheel)"]
        SDIST["dist/*.tar.gz (sdist)"]
    end
    
    PYPROJECT --> V_CHECK
    INIT_PY --> V_CHECK
    V_CHECK -->|"Success"| BUILD_CMD
    
    SRC_DIR --> BUILD_CMD
    PLUGINS_DIR --> BUILD_CMD
    
    BUILD_CMD --> WHEEL
    BUILD_CMD --> SDIST
    
    WHEEL --> TWINE_CHECK
    SDIST --> TWINE_CHECK
```

**Build Process Phases**
1. **Verification**: The workflow validates that the version string in `pyproject.toml` matches the `__version__` variable in `src/superclaude/__init__.py` [.github/workflows/publish-pypi.yml:61-82]().
2. **Cleanup**: Existing `dist/` and `build/` directories are removed to ensure a clean environment [.github/workflows/publish-pypi.yml:84-86]().
3. **Artifact Generation**: `python -m build` generates both a Wheel (binary) and a Source Distribution (sdist) [.github/workflows/publish-pypi.yml:88-91]().
4. **Metadata Validation**: `twine check` verifies that the generated artifacts meet PyPI's metadata requirements [.github/workflows/publish-pypi.yml:95-98]().

Sources: [.github/workflows/publish-pypi.yml:50-98](), [pyproject.toml:69-88](), [src/superclaude/__init__.py:8]()

---

## Version Management

SuperClaude maintains versioning across multiple files to ensure consistency across the Python package, the NPM wrapper, and the CLI.

| File Path | Purpose | Entity |
| :--- | :--- | :--- |
| `pyproject.toml` | PyPI Metadata | `[project] version` [pyproject.toml:7]() |
| `src/superclaude/__init__.py` | Runtime Version | `__version__` [src/superclaude/__init__.py:8]() |
| `VERSION` | Global Reference | Text content [VERSION:1]() |
| `package.json` | NPM Metadata | `"version"` [package.json:3]() |

**Version Consistency Enforcement**
The `publish-pypi.yml` workflow contains a Python-based check that dynamically imports `superclaude.__version__` and compares it against the parsed `pyproject.toml` value [.github/workflows/publish-pypi.yml:61-82](). If these do not match, the publication pipeline fails immediately.

Sources: [pyproject.toml:7](), [src/superclaude/__init__.py:8](), [VERSION:1](), [package.json:3](), [.github/workflows/publish-pypi.yml:61-82]()

---

## Publication Workflows

### GitHub Actions (CI/CD)
The primary method for publishing is the `Publish to PyPI` workflow.

```mermaid
graph TD
    subgraph "Triggers"
        REL["Release Published"]
        MANUAL["Workflow Dispatch"]
    end

    subgraph "Job: build-and-publish"
        SETUP["Setup Python 3.11"]
        VERIFY["Verify Structure & Version"]
        BUILD["Build dist/*"]
        
        TEST_UPLOAD["Upload to TestPyPI"]
        PROD_UPLOAD["Upload to PyPI"]
    end

    REL --> SETUP
    MANUAL --> SETUP
    SETUP --> VERIFY
    VERIFY --> BUILD
    
    BUILD -->|"If manual target=testpypi"| TEST_UPLOAD
    BUILD -->|"If Release or manual target=pypi"| PROD_UPLOAD
```

**Workflow Targets:**
- **Production**: Triggered by a GitHub Release or manual dispatch with `target: pypi` [.github/workflows/publish-pypi.yml:110-112](). Uses the `PYPI_API_TOKEN` secret.
- **Testing**: Triggered by manual dispatch with `target: testpypi` [.github/workflows/publish-pypi.yml:101-103](). Uses the `TEST_PYPI_API_TOKEN` secret.

Sources: [.github/workflows/publish-pypi.yml:1-116](), [.env.example:4-12]()

### Local Publishing Scripts
For developers needing to publish manually or test builds locally, two scripts are provided in the `scripts/` directory.

**1. `scripts/publish.sh`**
A shell wrapper providing a simplified interface for common tasks [scripts/publish.sh:1-5]().
- `test`: Builds and uploads to TestPyPI [scripts/publish.sh:48-53]().
- `prod`: Builds and uploads to production PyPI (requires confirmation) [scripts/publish.sh:60-66]().
- `clean`: Removes build artifacts [scripts/publish.sh:74-78]().

**2. `scripts/build_and_upload.py`**
The underlying Python engine that handles complex logic like version checking, `twine` execution, and installation testing [scripts/README.md:30-48](). It supports flags like `--skip-validation`, `--test-install`, and `--clean`.

Sources: [scripts/publish.sh:47-95](), [scripts/README.md:7-48]()

---

## NPM Distribution Architecture

The NPM package `@bifrost_inc/superclaude` acts as a wrapper for the Python package to facilitate installation in Node.js-centric environments.

```mermaid
graph LR
    subgraph "NPM Registry"
        NPMPKG["@bifrost_inc/superclaude"]
    end

    subgraph "Installation Logic"
        POSTINSTALL["bin/install.js"]
        UPDATE["bin/update.js"]
    end

    subgraph "System"
        PIPX["pipx / pip"]
        PY_PKG["Python: superclaude"]
    end

    NPMPKG -->|"npm install"| POSTINSTALL
    POSTINSTALL -->|"executes"| PIPX
    PIPX -->|"downloads"| PY_PKG
```

**NPM Package Hooks:**
- **postinstall**: Executes `node ./bin/install.js` to ensure the Python framework is installed on the host system [package.json:6]().
- **update**: Executes `node ./bin/update.js` to synchronize the Python version with the wrapper version [package.json:7]().

Sources: [package.json:1-10](), [package.json:46-51]()

---

## Package Artifacts and Metadata

The framework uses `hatchling` to include non-Python assets (like plugins and commands) into the final distribution.

**Hatch Configuration (`pyproject.toml`):**
- **Packages**: Only `src/superclaude` is included as the primary code directory [pyproject.toml:70]().
- **Force-Include**: Maps `src` to `superclaude/_src` and `plugins` to `superclaude/_plugins` within the wheel to ensure plugin assets are bundled [pyproject.toml:76-79]().
- **Sdist Inclusion**: Explicitly includes `tests/`, `README.md`, and `LICENSE` in the source distribution [pyproject.toml:80-88]().

**Entry Points:**
- **CLI**: The `superclaude` command is mapped to `superclaude.cli.main:main` [pyproject.toml:62-63]().
- **Pytest Plugin**: Auto-discovery is enabled by mapping `superclaude` to `superclaude.pytest_plugin` in the `pytest11` entry point [pyproject.toml:66-67]().

Sources: [pyproject.toml:61-88](), [src/superclaude/__init__.py:12-21]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/quick-check.yml](.github/workflows/quick-check.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [install.sh](install.sh)
- [plugins/superclaude/scripts/clean_command_names.py](plugins/superclaude/scripts/clean_command_names.py)
- [scripts/ab_test_workflows.py](scripts/ab_test_workflows.py)
- [scripts/analyze_workflow_metrics.py](scripts/analyze_workflow_metrics.py)
- [scripts/build_superclaude_plugin.py](scripts/build_superclaude_plugin.py)
- [setup.py](setup.py)
- [src/superclaude/scripts/clean_command_names.py](src/superclaude/scripts/clean_command_names.py)

</details>



This document describes how to configure a local development environment for contributing to or extending the SuperClaude Framework. It covers prerequisites, dependency installation using modern tools like `uv`, development tool configuration, and verification procedures via the `install.sh` bootstrap script and `superclaude doctor`.

For information about the build and publishing process, see [Package Distribution and Publishing (5.5)](). For testing procedures and CI/CD workflows, see [Testing and CI/CD Pipeline (5.3)](). For extending functionality with new components, see [Component Development (5.4)]().

---

## Prerequisites

### System Requirements

SuperClaude requires the following base system components:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python | `>=3.10` | Tested on 3.10, 3.11, 3.12 [setup-python@v5]() |
| Git | Any version | For repository cloning and development [install.sh:118-128]() |
| UV | Latest | High-performance package manager [install.sh:130-141]() |
| Node.js | `>=16` (optional) | Required for NPM wrapper development [.gitignore:84-88]() |

**Sources:** [install.sh:96-141](), [.github/workflows/test.yml:17](), [.gitignore:84-88]()

### Recommended Tools

The following tools are utilized in the development and CI/CD pipelines:

- **uv**: Primary package manager used for environment sync and dependency resolution [.github/workflows/test.yml:28-31]().
- **ruff**: Fast linter and formatter used for code quality checks [.github/workflows/quick-check.yml:35-42]().
- **pytest**: Test runner with the `superclaude` plugin enabled [.github/workflows/test.yml:116-119]().
- **bash**: Required for running the `install.sh` bootstrap script [install.sh:1]().

---

## Environment Setup Workflow

### Development Environment Layers

The environment is structured to ensure isolation between the host OS, the Python environment, and the SuperClaude-specific configuration.

```mermaid
graph TB
    subgraph "Operating System Layer"
        OS["OS: Linux/macOS/Windows"]
    end
    
    subgraph "Package Management (UV)"
        UV["UV Binary"]
        VEnv["Virtual Environment<br/>.venv/"]
    end
    
    subgraph "Dependency Layer"
        CoreDeps["Core Dependencies<br/>pytest, click, rich"]
        DevDeps["Dev Dependencies<br/>ruff, mypy, pytest-cov,<br/>scipy, pytest-benchmark"]
    end
    
    subgraph "Build & Distribution"
        Hatchling["Hatchling Build Backend"]
        PyProject["pyproject.toml"]
        SetupPy["setup.py (Shim)"]
    end
    
    subgraph "Development Tools"
        Ruff["Ruff<br/>Linter + Formatter"]
        Doctor["SuperClaude Doctor<br/>Health Check"]
        Pytest["Pytest<br/>Plugin Host"]
    end
    
    subgraph "IDE Layer"
        VSCode["VS Code / Cursor / JetBrains"]
    end
    
    OS --> UV
    UV --> VEnv
    VEnv --> CoreDeps
    VEnv --> DevDeps
    
    CoreDeps --> Hatchling
    PyProject --> Hatchling
    SetupPy --> PyProject
    
    DevDeps --> Ruff
    DevDeps --> Pytest
    
    Ruff --> VSCode
    Pytest --> VSCode
    Doctor --> OS
```

**Sources:** [setup.py:1-11](), [install.sh:1-33](), [.github/workflows/test.yml:28-38]()

---

## Step-by-Step Setup

### 1. Clone Repository

```bash
git clone https://github.com/SuperClaude-Org/SuperClaude_Framework.git
cd SuperClaude_Framework
```

### 2. Automated Installation (Bootstrap)

The framework provides an `install.sh` script that automates prerequisite checks, `uv` installation, and package setup.

```bash
chmod +x install.sh
./install.sh
```

The script performs:
1. **Python Check**: Verifies Python `>=3.10` [install.sh:96-116]().
2. **UV Check/Install**: Installs the `uv` package manager if missing [install.sh:130-171]().
3. **Editable Install**: Runs `uv pip install -e ".[dev]"` to install the package and development tools [install.sh:177-198]().
4. **Slash Command Deployment**: Runs `superclaude install` to copy commands to `~/.claude/commands/sc/` [install.sh:200-218]().
5. **Verification**: Runs `superclaude doctor` to verify system health [install.sh:220-235]().

**Sources:** [install.sh:1-235]()

### 3. Manual Setup with UV

If you prefer manual control, use `uv` directly:

```bash
# Create and activate environment
uv venv
source .venv/bin/activate

# Install in editable mode with development tools
uv pip install -e ".[dev]"
```

**Sources:** [.github/workflows/test.yml:36-39](), [.github/workflows/README.md:49-55]()

---

## Build System Configuration

### Hatchling and Setup Shim

SuperClaude uses `pyproject.toml` as the primary configuration. A minimal `setup.py` exists only as a shim for legacy tools, deferring all logic to the modern configuration.

```mermaid
graph LR
    subgraph "Source Control"
        PyProject["pyproject.toml<br/>(Primary Config)"]
        SetupPy["setup.py<br/>(Legacy Shim)"]
    end
    
    subgraph "Build Process"
        Hatchling["Hatchling Backend"]
        UV["UV / Pip"]
    end
    
    subgraph "Output"
        Editable["Editable Install<br/>(Live code links)"]
        Dist["Dist Artifacts<br/>(Wheel/SDist)"]
    end
    
    SetupPy -- "defers to" --> PyProject
    PyProject -- "configures" --> Hatchling
    UV -- "invokes" --> Hatchling
    Hatchling --> Editable
    Hatchling --> Dist
```

**Sources:** [setup.py:1-11](), [.github/workflows/test.yml:38]()

---

## Development Tool Configuration

### Pytest Plugin Discovery

The framework is a `pytest` plugin. Discovery is verified by checking if `superclaude` appears in the trace configuration.

```bash
pytest --trace-config | grep superclaude
```

The CI pipeline specifically checks for the availability of core fixtures like `confidence_checker`, `self_check_protocol`, and `token_budget`.

**Sources:** [.github/workflows/test.yml:116-123]()

### Ruff (Linter & Formatter)

The project uses `ruff` for both linting and formatting. Configuration is handled within `pyproject.toml`.

**Usage:**
```bash
# Check for linting errors
ruff check src/ tests/

# Check formatting
ruff format --check src/ tests/
```

**Sources:** [.github/workflows/quick-check.yml:35-42]()

### Workflow Metrics and A/B Testing

For developers working on optimization, the `scripts/` directory contains tools for analyzing performance data.

- **`analyze_workflow_metrics.py`**: Analyzes `workflow_metrics.jsonl` to identify inefficiencies and token overruns [scripts/analyze_workflow_metrics.py:22-187]().
- **`ab_test_workflows.py`**: Compares two workflow variants using statistical t-tests to determine winners based on metrics like `tokens_used` [scripts/ab_test_workflows.py:23-210]().

**Sources:** [scripts/analyze_workflow_metrics.py:1-187](), [scripts/ab_test_workflows.py:1-210]()

---

## Environment Verification Checklist

Use this checklist to verify your development environment:

| Check | Command | Expected Result |
|-------|---------|-----------------|
| **Python** | `python3 --version` | `>= 3.10.0` |
| **UV** | `uv --version` | Successful version output |
| **Package** | `python -c "import superclaude"` | No `ImportError` |
| **CLI** | `superclaude --version` | Current version from `VERSION` file |
| **Doctor** | `superclaude doctor --verbose` | All health checks `PASSED` |
| **Plugin** | `pytest --fixtures \| grep pm_context` | Fixture is listed |

**Sources:** [.github/workflows/test.yml:33-148](), [install.sh:220-235]()

---

## Version Control Exclusions

The `.gitignore` file is configured to protect sensitive data and exclude environment-specific artifacts.

| Category | Patterns |
|----------|----------|
| **Virtual Envs** | `venv/`, `.venv/`, `env/` [.gitignore:50-57]() |
| **Lock Files** | `uv.lock`, `package-lock.json`, `Pipfile.lock` [.gitignore:148-154]() |
| **Security** | `.env`, `*.key`, `*.pem`, `secrets/` [.gitignore:136-147]() |
| **Claude Specific**| `.claude/history/`, `.claude/cache/` [.gitignore:101-107]() |
| **Builds** | `dist/`, `build/`, `*.egg-info/` [.gitignore:7-21]() |

**Sources:** [.gitignore:1-182]()

---

## Utility Scripts for Development

### Command Name Cleanup

When creating new commands, developers should use the cleanup script to ensure YAML frontmatter is consistent with the plugin's auto-naming system.

- **File**: `src/superclaude/scripts/clean_command_names.py`
- **Function**: `clean_name_attributes(content)` [src/superclaude/scripts/clean_command_names.py:45-72]()
- **Purpose**: Removes redundant `name:` attributes from command markdown files to avoid naming conflicts [src/superclaude/scripts/clean_command_names.py:3-8]().

### Plugin Artifact Builder

To build the specific plugin distribution (separate from the Python package):

- **File**: `scripts/build_superclaude_plugin.py`
- **Logic**: Renders `plugin.template.json` and `marketplace.template.json` using metadata and the current `VERSION` file [scripts/build_superclaude_plugin.py:21-41]().
- **Output**: Generates artifacts in `dist/plugins/superclaude/` [scripts/build_superclaude_plugin.py:17]().

**Sources:** [src/superclaude/scripts/clean_command_names.py:1-168](), [scripts/build_superclaude_plugin.py:1-97]()

---

# Page: Troubleshooting and Diagnostics

# Troubleshooting and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [plugins/superclaude/skills/troubleshoot/SKILL.md](plugins/superclaude/skills/troubleshoot/SKILL.md)

</details>



## Purpose and Scope

This page documents diagnostic tools, common issues, and debugging techniques for the SuperClaude Framework. It covers the built-in health check system, MCP server diagnostics, plugin verification, and systematic approaches to identifying and resolving problems. The framework emphasizes a "Root Cause Analysis" (RCA) approach to troubleshooting, strictly prohibiting blind retries.

**Sources**: [CONTRIBUTING.md:15-34](), [plugins/superclaude/skills/troubleshoot/SKILL.md:1-41](), [src/superclaude/cli/main.py:208-247]()

---

## Diagnostic Tools Architecture

```mermaid
graph TB
    subgraph "CLI_Diagnostic_Commands"
        Doctor["superclaude doctor<br/>Health Check"]
        Install["superclaude install<br/>--list"]
        MCPList["superclaude mcp<br/>--list"]
        Version["superclaude<br/>--version"]
    end
    
    subgraph "Pytest_Integration_Checks"
        TraceConfig["pytest<br/>--trace-config"]
        Fixtures["pytest<br/>--fixtures"]
        Markers["pytest<br/>--markers"]
    end
    
    subgraph "Health_Check_Components"
        PluginCheck["Plugin Loaded<br/>conftest.py"]
        CommandCheck["Commands Installed<br/>~/.claude/commands/sc/"]
        SkillCheck["Skills Present<br/>~/.claude/skills/"]
        AgentCheck["Agents Deployed<br/>~/.claude/agents/"]
    end
    
    subgraph "MCP_Diagnostics"
        ClaudeMCP["claude mcp list"]
        ServerHealth["curl localhost:9400/health"]
        DockerPS["docker ps"]
        MCPTrace["MCP Connection Test"]
    end
    
    Doctor --> PluginCheck
    Doctor --> CommandCheck
    Doctor --> SkillCheck
    Doctor --> AgentCheck
    
    TraceConfig --> PluginCheck
    Fixtures --> PluginCheck
    
    MCPList --> ClaudeMCP
    MCPList --> ServerHealth
    MCPList --> DockerPS
    
    style Doctor stroke-width:4px
```

**Diagnostic Tools Overview**: SuperClaude provides multiple diagnostic entry points. The `doctor` command performs comprehensive health checks of the installation, including the verification of 20 agent files and 30 slash commands. Pytest integration checks verify the plugin system loads correctly. MCP diagnostics validate server connectivity and configuration.

**Sources**: [src/superclaude/cli/main.py:208-247](), [CHANGELOG.md:12-35](), [src/superclaude/cli/install_mcp.py:126-135]()

---

## Systematic Troubleshooting Protocol

The framework includes a specialized `troubleshoot` skill that enforces a rigorous Root Cause Analysis (RCA) protocol. This protocol is mandatory when encountering unexpected behavior.

### The Troubleshooting Protocol (RCA)

1.  **STOP**: Do not re-execute the same failing command.
2.  **Observe**: Capture exact error messages and expected outcomes.
3.  **Hypothesize**: List 2-3 possible causes (config, permissions, dependencies).
4.  **Investigate**: Check logs, stack traces, and `superclaude doctor`.
5.  **Root Cause**: Identify the fundamental cause, not just symptoms.
6.  **Fix**: Implement a targeted solution.
7.  **Verify**: Confirm the fix works.
8.  **Learn**: Document the solution in memory for future reference.

**Sources**: [plugins/superclaude/skills/troubleshoot/SKILL.md:6-19]()

### Prohibited Anti-Patterns

| Anti-Pattern | Reason for Prohibition |
| :--- | :--- |
| "Just try again" | Waste of tokens and time; ignores underlying state issues. |
| Increasing wait times | Masks performance bottlenecks or deadlocks. |
| Ignoring warnings | Accumulates technical debt and future failures. |

**Sources**: [plugins/superclaude/skills/troubleshoot/SKILL.md:21-26]()

---

## Doctor Command - Health Check System

The `superclaude doctor` command is the primary diagnostic interface for installation validation.

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI["src/superclaude/cli/main.py"]
    participant Doctor["doctor_logic"]
    participant FS["File System Checks"]
    
    User->>CLI: superclaude doctor --verbose
    CLI->>Doctor: run_doctor(verbose=True)
    
    Doctor->>FS: Check ~/.claude/commands/sc/ (30 files)
    FS-->>Doctor: result
    
    Doctor->>FS: Check ~/.claude/agents/ (20 files)
    FS-->>Doctor: result
    
    Doctor->>FS: Check ~/.claude/skills/ (troubleshoot, etc.)
    FS-->>Doctor: result
    
    Doctor->>CLI: aggregated_results
    CLI->>User: Display Health Status Table
```

**Health Check Results Schema**

| Check | Validates | Pass Criteria |
| :--- | :--- | :--- |
| **Agent Installation** | `~/.claude/agents/` | 20 agent files present [CHANGELOG.md:12-12]() |
| **Command Deployment** | `~/.claude/commands/sc/` | 30 slash commands available [CHANGELOG.md:57-57]() |
| **Integrity Check** | SHA-256 Hashes | Downloaded files match expected hashes [CHANGELOG.md:13-13]() |
| **Plugin Loading** | Pytest Entry Points | `superclaude` plugin visible to pytest |

**Sources**: [src/superclaude/cli/main.py:208-247](), [CHANGELOG.md:10-35]()

---

## Common Issues and Resolution

### Issue Resolution Decision Tree

```mermaid
graph TB
    Start["Issue Reported"]
    
    Start --> Category{Issue Category?}
    
    Category -->|Installation| InstallIssues["Installation Issues"]
    Category -->|Commands| CommandIssues["Command Issues"]
    Category -->|MCP| MCPIssues["MCP Issues"]
    
    InstallIssues -->|Permission| PermFix["chmod 700 ~/.claude/"]
    InstallIssues -->|ModuleNotFound| ModFix["uv pip install -e ."]
    
    CommandIssues -->|Not Found| InstallCmd["superclaude install --components core"]
    CommandIssues -->|Encoding| UTF8Fix["Update to v4.2.0+ (UTF-8 fix)"]
    
    MCPIssues -->|Docker| DockerCheck["docker ps && docker compose logs"]
    MCPIssues -->|API Key| KeyCheck["Check .env or export KEY=..."]
    
    style Start stroke-width:4px
```

### 1. Installation and Environment Issues

#### Permission Denied (`Errno 13`)
**Symptom**: `PermissionError` when writing to `~/.claude/`.
**Diagnosis**: Check directory ownership and modes.
**Resolution**:
```bash
chmod 700 ~/.claude/
chmod 755 ~/.claude/commands/
```
**Sources**: [SECURITY.md:229-265](), [CONTRIBUTING.md:346-347]()

#### Module Not Found
**Symptom**: `ModuleNotFoundError: No module named 'superclaude'`.
**Diagnosis**: Package not installed in the active Python environment or path mismatch.
**Resolution**:
```bash
uv pip install -e ".[dev]"
# Or via pipx
pipx install superclaude
```
**Sources**: [CHANGELOG.md:26-27](), [CONTRIBUTING.md:35-44]()

### 2. Command and Agent Issues

#### Missing /sc: Commands
**Symptom**: Claude Code does not recognize `/sc:` slash commands.
**Diagnosis**: The `.md` files were not deployed to `~/.claude/commands/sc/`.
**Resolution**: Run `superclaude install`.
**Sources**: [CHANGELOG.md:12-15](), [src/superclaude/cli/main.py:29-90]()

#### Encoding Errors
**Symptom**: `UnicodeDecodeError` during command execution.
**Diagnosis**: Non-UTF-8 environment on Windows or older framework versions.
**Resolution**: Upgrade to v4.2.0+. The framework now enforces UTF-8 for MCP output.
**Sources**: [CHANGELOG.md:47-47]()

---

## MCP Server Diagnostics

### AIRIS Gateway (Docker-based)
If the unified gateway is used (port 9400), verify the Docker state.

| Tool | Command | Purpose |
| :--- | :--- | :--- |
| **Health Check** | `curl http://localhost:9400/health` | Verify SSE endpoint is active. |
| **Container Logs** | `docker compose logs -f` | Check for connection errors or API timeouts. |
| **Process Check** | `docker ps` | Ensure the `airis-gateway` container is "Up". |

**Sources**: [CHANGELOG.md:38-41](), [src/superclaude/cli/install_mcp.py:137-268]()

### Individual Server Issues
For servers like `tavily` or `serena`:
*   **Tavily**: Verify `TAVILY_API_KEY` is set.
*   **Serena**: Requires `uv` for installation as it is a git-based server, not npm.
*   **Morph**: Verify the npm package name `morphllm` in the registry.

**Sources**: [CHANGELOG.md:101-103](), [src/superclaude/cli/install_mcp.py:26-91]()

---

## Gathering Information for Support

When reporting a bug, follow the `Required Format` from the troubleshooting protocol to provide maintainers with actionable data.

**Standard Bug Report Template**:
```markdown
## Root Cause Analysis
**SuperClaude Version**: [SuperClaude --version]
**Environment**: [OS, Python version, Claude Code version]
**Error**: [Exact error message/traceback]
**Expected**: [Description of expected behavior]
**Cause**: [Result of your investigation]
**Fix**: [What you tried to resolve it]
```

**Sources**: [CONTRIBUTING.md:28-44](), [SECURITY.md:58-78](), [plugins/superclaude/skills/troubleshoot/SKILL.md:28-38]()

---

# Page: Reference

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

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)

</details>



## Purpose and Scope

This document provides a technical reference for the configuration files that govern the SuperClaude Framework. It covers the dual-distribution package metadata (`pyproject.toml`, `package.json`), the automated testing configuration (`pytest.ini_options`), and the "documentation-as-configuration" Markdown files (`CLAUDE.md`, `PLANNING.md`, `TASK.md`, `KNOWLEDGE.md`) that program AI behavior at session start.

---

## Package Metadata and Build Configuration

SuperClaude utilizes a dual-distribution system, managed primarily by `pyproject.toml` for the Python core and `package.json` for the Node.js wrapper.

### Python Configuration (pyproject.toml)

The `pyproject.toml` file uses the `hatchling` build backend to manage the framework's distribution as both a library and a `pytest` plugin.

| Section | Key Purpose | Implementation Detail |
|:---|:---|:---|
| `[project]` | Core Metadata | Defines version `4.3.0` and dependencies like `pytest`, `click`, and `rich` [pyproject.toml:5-38](). |
| `[project.scripts]` | CLI Entrypoint | Maps the `superclaude` command to `superclaude.cli.main:main` [pyproject.toml:62-63](). |
| `[project.entry-points.pytest11]` | Plugin Discovery | Registers `superclaude` as a pytest plugin via `superclaude.pytest_plugin` [pyproject.toml:66-67](). |
| `[tool.hatch.build]` | Build Targets | Includes `src/` and `plugins/` in the wheel, with forced inclusion of internal sources [pyproject.toml:69-78](). |

**Sources**: [pyproject.toml:1-88]()

### Node.js Wrapper (package.json)

The `package.json` defines the NPM package `@bifrost_inc/superclaude`, which acts as a distribution wrapper for the Python package.

*   **Post-install Hook**: Executes `node ./bin/install.js` to bootstrap the Python environment [package.json:6]().
*   **Version Sync**: Maintained at `4.3.0` to match the core framework [package.json:3]().
*   **Engines**: Requires `node >=16` [package.json:40]().

**Sources**: [package.json:1-52]()

---

## Pytest and Quality Control Configuration

The framework enforces rigorous testing standards through specific `pytest` configurations and linting rules defined in `pyproject.toml`.

### Pytest Options and Custom Markers

The `[tool.pytest.ini_options]` section defines how the `PM Agent` interacts with the test suite.

```mermaid
graph TD
    subgraph "Pytest Configuration [tool.pytest.ini_options]"
        OPTS["addopts: -v, --strict-markers"]
        PATHS["testpaths: ['tests']"]
    end

    subgraph "Custom Markers (Behavioral Tags)"
        CONF["confidence_check: Pre-execution assessment"]
        SELF["self_check: Post-implementation validation"]
        REFL["reflexion: Error learning/prevention"]
        COMP["complexity: Task level (simple/medium/complex)"]
        HALL["hallucination: Detection tests"]
    end

    OPTS --> CONF
    OPTS --> SELF
    OPTS --> REFL
    OPTS --> COMP
    OPTS --> HALL
```

**Sources**: [pyproject.toml:98-117]()

### Linting and Formatting Rules

The project enforces code quality through `black`, `ruff`, and `mypy`.

*   **Black**: Sets a line length of `88` and targets Python `3.10+` [pyproject.toml:142-144]().
*   **Ruff**: Configured to select Error (`E`), Pyflakes (`F`), Isort (`I`), PEP8-naming (`N`), and Warning (`W`) categories [pyproject.toml:164-165]().
*   **Mypy**: Enforces `check_untyped_defs` and `no_implicit_optional` for strict type safety [pyproject.toml:168-177]().

**Sources**: [pyproject.toml:142-177]()

---

## Documentation-as-Configuration System

SuperClaude uses Markdown files as active behavioral configuration. Claude Code reads these files at session start to initialize its operational logic.

### Configuration System Architecture

This diagram bridges the natural language instructions in Markdown files to the code entities that execute them.

```mermaid
graph TB
    subgraph "Natural Language Space (Markdown)"
        CLAUDE_MD["CLAUDE.md<br/>Environment Rules"]
        PLANNING_MD["PLANNING.md<br/>Architectural Principles"]
    end

    subgraph "Code Entity Space (Python)"
        CONF_CHECK["ConfidenceChecker<br/>(src/superclaude/pm_agent/confidence.py)"]
        SELF_CHECK["SelfCheckProtocol<br/>(src/superclaude/pm_agent/self_check.py)"]
        REFL_PAT["ReflexionPattern<br/>(src/superclaude/pm_agent/reflexion.py)"]
    end

    CLAUDE_MD -.->|"Defines Rules for"| CONF_CHECK
    PLANNING_MD -.->|"Defines Protocols for"| SELF_CHECK
    PLANNING_MD -.->|"Defines Patterns for"| REFL_PAT

    CONF_CHECK -->|"Exports"| INIT["superclaude.__init__"]
    SELF_CHECK -->|"Exports"| INIT
    REFL_PAT -->|"Exports"| INIT
```

**Sources**: [src/superclaude/__init__.py:12-21](), [pyproject.toml:113-115]()

### Behavioral File Reference

| File | Technical Role | Key Content |
|:---|:---|:---|
| `CLAUDE.md` | **Runtime Environment** | Enforces `uv` commands, defines project structure, and lists `make` commands. |
| `PLANNING.md` | **Architectural Logic** | Defines "Confidence-First" and "Parallel-First" execution principles. |
| `TASK.md` | **State Tracking** | Maintains current task priority (CRITICAL, HIGH, MEDIUM, LOW) and status. |
| `KNOWLEDGE.md` | **Heuristic Memory** | Documents ROI insights (25-250x) and hallucination detection patterns (94% accuracy). |

---

## Configuration Data Flow

The following diagram illustrates how versioning and metadata flow from the root configuration files into the package components.

```mermaid
graph LR
    subgraph "Source of Truth"
        VER_FILE["VERSION file"]
    end

    subgraph "Metadata Consumers"
        PY_PROJ["pyproject.toml<br/>version = '4.3.0'"]
        PKG_JSON["package.json<br/>version = '4.3.0'"]
        PY_INIT["src/superclaude/__init__.py<br/>__version__ = '4.3.0'"]
    end

    VER_FILE -->|"Manual Sync"| PY_PROJ
    VER_FILE -->|"Manual Sync"| PKG_JSON
    VER_FILE -->|"Manual Sync"| PY_INIT

    subgraph "Build Artifacts"
        WHEEL["Python Wheel<br/>(hatchling)"]
        NPM_PKG["NPM Package<br/>(wrapper)"]
    end

    PY_PROJ --> WHEEL
    PKG_JSON --> NPM_PKG
```

**Sources**: [VERSION:1](), [pyproject.toml:7](), [package.json:3](), [src/superclaude/__init__.py:8]()

### Versioning Strategy

The framework maintains a strict versioning synchronization across three distinct files:
1.  **`VERSION`**: A plain text file used by build scripts [VERSION:1]().
2.  **`pyproject.toml`**: Used by `hatchling` for PyPI distribution [pyproject.toml:7]().
3.  **`package.json`**: Used by NPM for Node.js distribution [package.json:3]().

All files currently reflect version `4.3.0`.

**Sources**: [VERSION:1](), [pyproject.toml:7](), [package.json:3](), [src/superclaude/__init__.py:8]()

---

# Page: Memory File Formats

# Memory File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mcp/mcp-integration-policy.md](docs/mcp/mcp-integration-policy.md)
- [docs/memory/README.md](docs/memory/README.md)
- [docs/memory/WORKFLOW_METRICS_SCHEMA.md](docs/memory/WORKFLOW_METRICS_SCHEMA.md)
- [docs/memory/last_session.md](docs/memory/last_session.md)
- [docs/memory/next_actions.md](docs/memory/next_actions.md)
- [docs/memory/patterns_learned.jsonl](docs/memory/patterns_learned.jsonl)
- [docs/memory/pm_context.md](docs/memory/pm_context.md)
- [docs/memory/reflexion.jsonl.example](docs/memory/reflexion.jsonl.example)
- [docs/memory/solutions_learned.jsonl](docs/memory/solutions_learned.jsonl)
- [docs/memory/token_efficiency_validation.md](docs/memory/token_efficiency_validation.md)
- [docs/mistakes/test_database_connection-2025-11-11.md](docs/mistakes/test_database_connection-2025-11-11.md)
- [docs/mistakes/test_database_connection-2025-11-14.md](docs/mistakes/test_database_connection-2025-11-14.md)
- [docs/mistakes/test_reflexion_with_real_exception-2025-11-11.md](docs/mistakes/test_reflexion_with_real_exception-2025-11-11.md)
- [docs/mistakes/test_reflexion_with_real_exception-2025-11-14.md](docs/mistakes/test_reflexion_with_real_exception-2025-11-14.md)
- [docs/mistakes/unknown-2025-11-11.md](docs/mistakes/unknown-2025-11-11.md)
- [docs/mistakes/unknown-2025-11-14.md](docs/mistakes/unknown-2025-11-14.md)
- [docs/reference/pm-agent-autonomous-reflection.md](docs/reference/pm-agent-autonomous-reflection.md)
- [docs/research/llm-agent-token-efficiency-2025.md](docs/research/llm-agent-token-efficiency-2025.md)
- [docs/research/reflexion-integration-2025.md](docs/research/reflexion-integration-2025.md)
- [docs/user-guide/memory-system.md](docs/user-guide/memory-system.md)

</details>



This document specifies the file formats used by SuperClaude Framework's memory and learning systems. These formats define how the PM Agent persists error learnings, workflow metrics, and implementation patterns across sessions.

For information about how the memory system operates and user interaction patterns, see [Memory and Learning Systems](#3.6). For implementation details of the memory components, see [PM Agent Quality Patterns](#4.3).

## Overview

SuperClaude Framework uses local file-based storage for all memory systems. All memory files use the JSON Lines (JSONL) format, where each line is a complete, valid JSON object. This format enables:

- **Append-only writes** - No file locking required for concurrent access.
- **Streaming reads** - Process one entry at a time without loading the entire file.
- **Simple tooling** - Standard Unix tools (`grep`, `jq`, `tail`) work directly.
- **Version control friendly** - Git can track changes line-by-line.

### Memory System Data Flow

The following diagram illustrates how code entities interact with the various memory file formats.

**Memory System Architecture: Code to Storage Mapping**

```mermaid
graph TB
    subgraph "Python Implementation Space"
        RM_PY["ReflexionMemory<br/>reflexion_memory.py"]
        PYTEST_PY["conftest.py<br/>@pytest.mark.reflexion"]
        PM_CMD["pm.md<br/>(PM Agent Command)"]
        MISTAKE_GEN["Mistake Generator<br/>reflexion_memory.py"]
    end
    
    subgraph "JSONL Storage (docs/memory/)"
        RF["reflexion.jsonl"]
        SLF["solutions_learned.jsonl"]
        WMF["workflow_metrics.jsonl"]
        PLF["patterns_learned.jsonl"]
    end
    
    subgraph "Markdown Storage (docs/mistakes/)"
        MD_FILES["test_name-YYYY-MM-DD.md"]
    end
    
    RM_PY -->|"append_entry()"| RF
    PYTEST_PY -->|"pytest_runtest_makereport"| SLF
    PM_CMD -->|"record_metrics()"| WMF
    RM_PY -->|"extract_patterns()"| PLF
    
    SLF -->|"triggers"| MD_FILES
    MISTAKE_GEN -->|"creates from"| SLF
```

Sources: [docs/memory/README.md:1-24](), [docs/memory/WORKFLOW_METRICS_SCHEMA.md:1-10](), [docs/memory/solutions_learned.jsonl:1-57](), [docs/memory/pm_context.md:17-25]()

## Storage Location

Memory data is stored in two primary directories within the project root.

### JSONL Files (Primary Storage)

Located at `docs/memory/`:
- `reflexion.jsonl`: Error history database used by the built-in `ReflexionMemory` system [docs/mcp/mcp-integration-policy.md:26-27]().
- `solutions_learned.jsonl`: Detailed test failure logs captured by the pytest plugin [docs/memory/solutions_learned.jsonl:1-10]().
- `workflow_metrics.jsonl`: Performance and token tracking for A/B testing [docs/memory/WORKFLOW_METRICS_SCHEMA.md:5-10]().
- `patterns_learned.jsonl`: Repository of successful implementation patterns [docs/memory/patterns_learned.jsonl:1-2]().

### Markdown Files (Detailed Analysis)

Located at `docs/mistakes/`:
- Detailed post-mortem analysis documents (e.g., `test_database_connection-2025-11-14.md`).
- These files provide structured root cause analysis, prevention checklists, and lessons learned [docs/mistakes/test_database_connection-2025-11-14.md:1-45]().

Sources: [docs/memory/README.md:63-70](), [docs/memory/pm_context.md:17-25](), [docs/mcp/mcp-integration-policy.md:26-27]()

## Reflexion Memory Format

**File:** `docs/memory/reflexion.jsonl`

**Purpose:** Stores error patterns and rules to prevent recurrence. This is the primary storage for the built-in `ReflexionMemory` system, which is always available and project-scoped [docs/mcp/mcp-integration-policy.md:11-31]().

**Implementation:** Managed by `superclaude/core/pm_init/reflexion_memory.py` [docs/mcp/mcp-integration-policy.md:26]().

### Schema

| Field | Type | Description |
|-------|------|-------------|
| `ts` | ISO 8601 | Timestamp of the error [docs/memory/reflexion.jsonl.example:2]() |
| `task` | string | The high-level task being attempted |
| `mistake` | string | Description of the error |
| `evidence` | string | Traceback or concrete error message |
| `rule` | string | The learned prevention rule |
| `fix` | string | The applied solution |
| `status` | string | Lifecycle status (e.g., "adopted") |

### Search Logic

The system uses keyword-based search with a 50% overlap threshold to find similar past errors [docs/mcp/mcp-integration-policy.md:28](). If an optional `mindbase` MCP is installed via `airis-mcp-gateway`, it enhances this with semantic search [docs/mcp/mcp-integration-policy.md:33-46]().

Sources: [docs/mcp/mcp-integration-policy.md:11-31](), [docs/memory/reflexion.jsonl.example:1-16](), [docs/research/reflexion-integration-2025.md:81-106]()

## Solutions Learned Format

**File:** `docs/memory/solutions_learned.jsonl`

**Purpose:** Captures raw exception data during test execution. It serves as the source for generating detailed mistake records in `docs/mistakes/`.

### Example Entry
```json
{"test_name": "test_database_connection", "error_type": "ConnectionError", "error_message": "Could not connect to database", "solution": "Ensure database is running and credentials are correct", "timestamp": "2025-11-11T18:05:14.947103"}
```

Sources: [docs/memory/solutions_learned.jsonl:1-10](), [docs/mistakes/test_database_connection-2025-11-14.md:1-45]()

## Workflow Metrics Format

**File:** `docs/memory/workflow_metrics.jsonl`

**Purpose:** Enables continuous A/B testing for workflow optimization by tracking token consumption and success rates [docs/memory/pm_context.md:49-54]().

### Schema and Field Definitions

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | string | ISO 8601 timestamp |
| `session_id` | string | Unique identifier for the session |
| `task_type` | string | Taxonomy (e.g., `typo_fix`, `bug_fix`) [docs/memory/WORKFLOW_METRICS_SCHEMA.md:59-88]() |
| `complexity` | string | 5-layer classification (e.g., `light`, `medium`) [docs/memory/WORKFLOW_METRICS_SCHEMA.md:103-130]() |
| `workflow_id` | string | Variant ID (e.g., `progressive_v3_layer2`) |
| `tokens_used` | integer | Total token count consumed by the task |
| `success` | boolean | Whether the task was completed successfully |

### Intent Classification Mapping

The `PM Agent` uses these metrics to refine its **Intent Classification System** [docs/memory/pm_context.md:33-40]():

```mermaid
graph LR
    subgraph "Intent Classification"
        UL["Ultra-Light<br/>(100-500 tokens)"]
        L["Light<br/>(500-2K tokens)"]
        M["Medium<br/>(2-5K tokens)"]
        H["Heavy<br/>(5-20K tokens)"]
        UH["Ultra-Heavy<br/>(20K+ tokens)"]
    end
    
    UL -->|"Layers"| L01["Layer 0 & 1"]
    L -->|"Layers"| L02["Layer 0, 1, 2"]
    M -->|"Layers"| L03["Layer 0-3"]
    H -->|"Layers"| L04["Layer 0-4"]
    UH -->|"Layers"| L05["Layer 0-5"]
    
    L01 -.->|"Metrics Log"| WMF["workflow_metrics.jsonl"]
```

Sources: [docs/memory/WORKFLOW_METRICS_SCHEMA.md:11-28](), [docs/memory/pm_context.md:33-54](), [docs/memory/token_efficiency_validation.md:37-43]()

## Token Efficiency Validation

The memory system is central to the **Token-Efficient Architecture (2025 Redesign)**. By using progressive loading and local memory, SuperClaude achieves significant reductions in token overhead [docs/memory/pm_context.md:26-31]().

- **Layer 0 Bootstrap**: Uses only 150 tokens (95% reduction) [docs/memory/token_efficiency_validation.md:10-17]().
- **Progressive Loading**: Context is loaded on-demand across 5 layers [docs/memory/token_efficiency_validation.md:29-35]().
- **Memory Savings**: Using `ReflexionMemory` provides 20-35% token savings by preventing redundant investigation [docs/memory/pm_context.md:55-60]().

Sources: [docs/memory/pm_context.md:26-60](), [docs/memory/token_efficiency_validation.md:10-54](), [docs/memory/last_session.md:30-35]()

## Patterns Learned Format

**File:** `docs/memory/patterns_learned.jsonl`

**Purpose:** Stores successful architectural or implementation patterns identified during the PDCA cycle.

### Schema
| Field | Type | Description |
|-------|------|-------------|
| `pattern` | string | Name of the pattern (e.g., `local-file-memory`) |
| `description` | string | Explanation of why this pattern is used |
| `date` | string | Date of discovery |

Sources: [docs/memory/patterns_learned.jsonl:1-2](), [docs/memory/README.md:68-73]()

---

# Page: Workflow Metrics and Optimization

# Workflow Metrics and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/quick-check.yml](.github/workflows/quick-check.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [docs/mcp/mcp-integration-policy.md](docs/mcp/mcp-integration-policy.md)
- [docs/memory/README.md](docs/memory/README.md)
- [docs/memory/WORKFLOW_METRICS_SCHEMA.md](docs/memory/WORKFLOW_METRICS_SCHEMA.md)
- [docs/memory/pm_context.md](docs/memory/pm_context.md)
- [docs/memory/reflexion.jsonl.example](docs/memory/reflexion.jsonl.example)
- [docs/memory/token_efficiency_validation.md](docs/memory/token_efficiency_validation.md)
- [docs/reference/pm-agent-autonomous-reflection.md](docs/reference/pm-agent-autonomous-reflection.md)
- [docs/research/llm-agent-token-efficiency-2025.md](docs/research/llm-agent-token-efficiency-2025.md)
- [docs/research/reflexion-integration-2025.md](docs/research/reflexion-integration-2025.md)
- [docs/user-guide/memory-system.md](docs/user-guide/memory-system.md)
- [install.sh](install.sh)
- [plugins/superclaude/scripts/clean_command_names.py](plugins/superclaude/scripts/clean_command_names.py)
- [scripts/ab_test_workflows.py](scripts/ab_test_workflows.py)
- [scripts/analyze_workflow_metrics.py](scripts/analyze_workflow_metrics.py)
- [scripts/build_superclaude_plugin.py](scripts/build_superclaude_plugin.py)
- [setup.py](setup.py)
- [src/superclaude/scripts/clean_command_names.py](src/superclaude/scripts/clean_command_names.py)

</details>



## Purpose and Scope

This document describes the SuperClaude Framework's workflow metrics collection and optimization system. The system automatically tracks task execution performance, analyzes patterns, and uses A/B testing to continuously improve workflow efficiency.

**Coverage**: This page focuses on the technical implementation of metrics collection, analysis scripts, and statistical optimization. It covers the logic within `scripts/analyze_workflow_metrics.py` and `scripts/ab_test_workflows.py`.

**Key Files**:
- `docs/memory/workflow_metrics.jsonl`: Append-only metrics log [docs/memory/pm_context.md:49-54]().
- `scripts/analyze_workflow_metrics.py`: Weekly analysis and inefficiency detection tool [scripts/analyze_workflow_metrics.py:1-11]().
- `scripts/ab_test_workflows.py`: Statistical comparison tool for workflow variants [scripts/ab_test_workflows.py:1-12]().

---

## System Architecture

The workflow metrics system operates as a continuous feedback loop, collecting performance data during task execution and using statistical analysis to identify optimal workflows.

### High-Level Data Flow

The following diagram illustrates how the PM Agent interacts with the metrics storage and how analysis scripts process that data.

**Workflow Metrics Data Pipeline**
```mermaid
graph TB
    subgraph "Execution Layer (src/superclaude/pm_agent/)"
        PM["PM Agent Logic"]
        BOOT["Layer 0 Bootstrap"]
        INTENT["Intent Classification"]
        LOAD["Progressive Loading"]
    end
    
    subgraph "Data Collection"
        METRIC_GEN["Metric Record Generator"]
    end
    
    subgraph "Storage (docs/memory/)"
        JSONL["workflow_metrics.jsonl"]
    end
    
    subgraph "Optimization Layer (scripts/)"
        ANALYZE["analyze_workflow_metrics.py"]
        AB_TEST["ab_test_workflows.py"]
    end
    
    PM --> BOOT
    BOOT --> INTENT
    INTENT --> LOAD
    
    BOOT -.->|session_id| METRIC_GEN
    INTENT -.->|task_type, complexity| METRIC_GEN
    LOAD -.->|tokens_used, layers| METRIC_GEN
    
    METRIC_GEN -->|Append| JSONL
    
    JSONL --> ANALYZE
    JSONL --> AB_TEST
    
    ANALYZE -->|Best Workflows| PM
    AB_TEST -->|Variant Promotion| PM
```

**Sources**: [docs/memory/pm_context.md:42-54](), [docs/memory/token_efficiency_validation.md:37-43](), [scripts/analyze_workflow_metrics.py:22-30]()

---

## Data Schema

The metrics system uses JSON Lines (JSONL) format. Each entry represents a single task execution session, facilitating easy appending and parsing [docs/memory/token_efficiency_validation.md:118-123]().

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | string | ISO 8601 execution timestamp [scripts/analyze_workflow_metrics.py:58-59](). |
| `session_id` | string | Unique identifier for the session [docs/memory/token_efficiency_validation.md:40](). |
| `task_type` | string | Category of task (e.g., `bug_fix`, `feature`) [scripts/analyze_workflow_metrics.py:68-69](). |
| `complexity` | string | One of 5 levels (ultra-light to ultra-heavy) [scripts/analyze_workflow_metrics.py:87-88](). |
| `workflow_id` | string | ID of the specific workflow variant used [scripts/ab_test_workflows.py:44](). |
| `tokens_used` | integer | Total tokens consumed during the task [scripts/analyze_workflow_metrics.py:75](). |
| `time_ms` | integer | Execution time in milliseconds [scripts/analyze_workflow_metrics.py:76](). |
| `success` | boolean | Whether the task was completed successfully [scripts/analyze_workflow_metrics.py:77](). |

**Sources**: [docs/memory/pm_context.md:50-53](), [docs/memory/token_efficiency_validation.md:37-43](), [scripts/analyze_workflow_metrics.py:64-118]()

---

## Analysis Framework

The `WorkflowMetricsAnalyzer` class in `scripts/analyze_workflow_metrics.py` processes the raw JSONL data to identify trends and inefficiencies.

### Key Analysis Functions

- **`analyze_by_workflow`**: Groups data by `workflow_id` to calculate average tokens, median tokens, and success rates per variant [scripts/analyze_workflow_metrics.py:101-118]().
- **`identify_best_workflows`**: Determines the most efficient workflow for each `task_type`, filtering for those with at least a 95% success rate [scripts/analyze_workflow_metrics.py:120-146]().
- **`identify_inefficiencies`**: Flags records that exceed pre-defined token budgets (e.g., 30% over budget) or exhibit slow execution for light tasks [scripts/analyze_workflow_metrics.py:148-186]().
- **`calculate_token_savings`**: Compares actual usage against an "unlimited baseline" to quantify the impact of the progressive loading strategy [scripts/analyze_workflow_metrics.py:188-200]().

**Sources**: [scripts/analyze_workflow_metrics.py:22-200]()

---

## A/B Testing Framework

The `ABTestAnalyzer` class in `scripts/ab_test_workflows.py` provides a rigorous statistical foundation for workflow optimization.

### Statistical Comparison Logic

The framework uses an independent t-test to compare two variants (Variant A and Variant B) on a specific metric, typically `tokens_used` [scripts/ab_test_workflows.py:79-94]().

**A/B Test Decision Flow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A_DATA["Extract Variant A Values"]
        B_DATA["Extract Variant B Values"]
    end
    
    subgraph "Statistical Analysis (scipy.stats)"
        TTEST["Perform ttest_ind"]
        PVAL{"p-value < 0.05?"}
    end
    
    subgraph "Winner Determination"
        SAMP{"Samples >= 20?"}
        COMPARE{"Compare Means"}
        WIN_A["Variant A Wins"]
        WIN_B["Variant B Wins"]
        NO_SIG["No Significant Difference"]
    end
    
    A_DATA --> TTEST
    B_DATA --> TTEST
    TTEST --> PVAL
    PVAL -->|No| NO_SIG
    PVAL -->|Yes| SAMP
    SAMP -->|No| NO_SIG
    SAMP -->|Yes| COMPARE
    COMPARE -->|A < B| WIN_A
    COMPARE -->|B < A| WIN_B
```

### Promotion Logic
The system generates actionable recommendations based on the analysis:
- **Promote**: If Variant B is statistically better and provides significant improvement [scripts/ab_test_workflows.py:162-163]().
- **Keep Current**: If no significant difference is detected [scripts/ab_test_workflows.py:152-153]().
- **Continue Testing**: If the sample size is below 20 trials per variant [scripts/ab_test_workflows.py:121-123]().

**Sources**: [scripts/ab_test_workflows.py:79-168](), [docs/memory/token_efficiency_validation.md:111-116]()

---

## Optimization Strategy: ε-Greedy

SuperClaude employs an ε-greedy strategy to balance the use of proven workflows with the exploration of new variants.

1.  **Exploitation (80%)**: The PM Agent selects the "Current Best" workflow for the identified task type [docs/memory/token_efficiency_validation.md:112]().
2.  **Exploration (20%)**: The agent selects an experimental workflow variant to collect new performance data [docs/memory/token_efficiency_validation.md:113]().
3.  **Evaluation**: After 20 trials, the `ABTestAnalyzer` evaluates the experimental variant against the baseline [docs/memory/token_efficiency_validation.md:114-115]().
4.  **Promotion**: If the experimental variant is statistically superior (p < 0.05), it is promoted to the "Current Best" [docs/memory/token_efficiency_validation.md:115]().

**Sources**: [docs/memory/pm_context.md:53-54](), [docs/memory/token_efficiency_validation.md:109-117]()

---

## Token Efficiency Benchmarks

The metrics system validates the 5-layer progressive loading strategy against historical wastes.

| Task Complexity | OLD Tokens (Auto-load) | NEW Tokens (Progressive) | Reduction |
| :--- | :--- | :--- | :--- |
| **Ultra-Light** | 2,300 | 850-1,150 | 63-72% |
| **Light** | 3,500 | 1,350 | 61% |
| **Medium** | 7,100 | 3,850 | 46% |
| **Heavy** | 17,300 | 10,350 | 40% |

**Sources**: [docs/memory/pm_context.md:71-79](), [docs/memory/token_efficiency_validation.md:57-84]()

---

## Usage Guide

### Analyzing Performance
To generate a weekly report on workflow efficiency:
```bash
python scripts/analyze_workflow_metrics.py --period week
```
This script loads the `workflow_metrics.jsonl` file and identifies the best workflows per task type [scripts/analyze_workflow_metrics.py:22-41](), [scripts/analyze_workflow_metrics.py:120-146]().

### Running an A/B Test
To compare a new experimental workflow against the current standard:
```bash
python scripts/ab_test_workflows.py \
    --variant-a progressive_v3_layer2 \
    --variant-b experimental_eager_layer3 \
    --metric tokens_used
```
This requires `scipy` for statistical calculations [scripts/ab_test_workflows.py:20]().

**Sources**: [scripts/analyze_workflow_metrics.py:1-11](), [scripts/ab_test_workflows.py:1-12]()

---

# Page: Pytest Markers and Fixtures

# Pytest Markers and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [docs/capability-mapping-v5.md](docs/capability-mapping-v5.md)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)
- [src/superclaude/cli/install_commands.py](src/superclaude/cli/install_commands.py)
- [src/superclaude/cli/install_mcp.py](src/superclaude/cli/install_mcp.py)
- [src/superclaude/cli/main.py](src/superclaude/cli/main.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_pytest_plugin.py](tests/integration/test_pytest_plugin.py)
- [tests/unit/test_cli_install.py](tests/unit/test_cli_install.py)
- [tests/unit/test_confidence.py](tests/unit/test_confidence.py)
- [tests/unit/test_reflexion.py](tests/unit/test_reflexion.py)
- [tests/unit/test_self_check.py](tests/unit/test_self_check.py)
- [tests/unit/test_token_budget.py](tests/unit/test_token_budget.py)

</details>



This page provides a complete reference for the custom pytest markers and fixtures provided by the SuperClaude pytest plugin. These testing utilities integrate PM Agent quality patterns into the test lifecycle, enabling confidence checking, self-validation, error learning, and token budgeting within your test suite.

For information about PM Agent quality patterns themselves (confidence checking, self-check protocol, reflexion), see [PM Agent Quality Patterns](#4.3). For information about setting up the test suite and CI/CD pipelines, see [Testing and CI/CD Pipeline](#5.3).

---

## Plugin Auto-Discovery

The SuperClaude pytest plugin is automatically loaded when the package is installed, via the entry point mechanism defined in the project configuration [pyproject.toml:65-67]().

### Plugin Loading Flow
```mermaid
graph LR
    Install["pip install superclaude"] --> EntryPoint["pyproject.toml<br/>[project.entry-points.pytest11]"]
    EntryPoint --> PytestDiscover["pytest discovers<br/>superclaude plugin"]
    PytestDiscover --> PluginLoad["superclaude.pytest_plugin<br/>loaded automatically"]
    PluginLoad --> FixturesAvailable["Fixtures available:<br/>confidence_checker,<br/>self_check_protocol, etc."]
    PluginLoad --> MarkersRegistered["Markers registered:<br/>@pytest.mark.confidence_check,<br/>@pytest.mark.self_check, etc."]
```

**Sources**: [pyproject.toml:65-67](), [src/superclaude/__init__.py:1-21]()

---

## Pytest Markers

The SuperClaude pytest plugin provides two categories of markers: auto-markers (based on directory structure) and custom markers (for PM Agent patterns).

### Auto-Markers

The plugin automatically applies markers based on test file location:

| Directory Pattern | Auto-Applied Marker | Purpose |
|------------------|---------------------|---------|
| `tests/unit/` | `@pytest.mark.unit` | Component unit tests |
| `tests/integration/` | `@pytest.mark.integration` | Component integration tests |

This allows running specific test categories without manual marker decoration:

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration
```

**Sources**: [pyproject.toml:108-110](), [tests/integration/test_pytest_plugin.py:110-121]()

### Custom Markers

Custom markers integrate PM Agent quality patterns into the test lifecycle:

### Quality Pattern Integration
```mermaid
graph TB
    subgraph "Pre-Execution Markers"
        ConfidenceCheck["@pytest.mark.confidence_check<br/>Assess confidence before test"]
    end
    
    subgraph "Post-Execution Markers"
        SelfCheck["@pytest.mark.self_check<br/>Validate implementation evidence"]
        Hallucination["@pytest.mark.hallucination<br/>Detect AI hallucinations"]
    end
    
    subgraph "Continuous Learning Markers"
        Reflexion["@pytest.mark.reflexion<br/>Record errors for learning"]
    end
    
    subgraph "Resource Allocation Markers"
        Complexity["@pytest.mark.complexity('level')<br/>Token budget allocation"]
        Performance["@pytest.mark.performance<br/>Performance benchmarks"]
    end
    
    ConfidenceCheck --> Test["Test Execution"]
    Test --> SelfCheck
    Test --> Hallucination
    Test --> Reflexion
    Complexity --> Test
    Performance --> Test
```

**Sources**: [pyproject.toml:108-117](), [tests/unit/test_confidence.py:163-182]()

### Marker Reference Table

| Marker | Purpose | Parameters | Typical Usage |
|--------|---------|------------|---------------|
| `unit` | Unit test (auto-applied) | None | Component testing |
| `integration` | Integration test (auto-applied) | None | Multi-component testing |
| `confidence_check` | Pre-execution confidence assessment | None | Verify confidence ≥0.7 before proceeding |
| `self_check` | Post-implementation validation | None | Evidence-based verification |
| `hallucination` | Hallucination detection test | None | Validate against AI output quality |
| `reflexion` | Error learning and prevention | None | Record failures for cross-session learning |
| `performance` | Performance benchmark | None | Measure execution time/tokens |
| `complexity` | Task complexity level | `"simple"`, `"medium"`, `"complex"` | Token budget allocation |

**Sources**: [pyproject.toml:108-117](), [tests/unit/test_confidence.py:163-164]()

---

## Pytest Fixtures

The plugin provides five core fixtures that implement PM Agent patterns:

### Fixture-to-Code Association
```mermaid
graph TB
    PytestPlugin["superclaude.pytest_plugin"]
    
    PytestPlugin --> ConfidenceCheckerFix["@pytest.fixture<br/>confidence_checker()"]
    PytestPlugin --> SelfCheckFix["@pytest.fixture<br/>self_check_protocol()"]
    PytestPlugin --> ReflexionFix["@pytest.fixture<br/>reflexion_pattern()"]
    PytestPlugin --> TokenBudgetFix["@pytest.fixture<br/>token_budget()"]
    PytestPlugin --> PMContextFix["@pytest.fixture<br/>pm_context()"]
    
    ConfidenceCheckerFix --> ConfidenceClass["ConfidenceChecker<br/>src/superclaude/pm_agent/confidence.py"]
    SelfCheckFix --> SelfCheckClass["SelfCheckProtocol<br/>src/superclaude/pm_agent/self_check.py"]
    ReflexionFix --> ReflexionClass["ReflexionPattern<br/>src/superclaude/pm_agent/reflexion.py"]
    TokenBudgetFix --> TokenBudgetClass["TokenBudgetManager<br/>src/superclaude/pm_agent/token_budget.py"]
    PMContextFix --> ContextUtil["pm_context fixture<br/>tests/integration/test_pytest_plugin.py"]
```

**Sources**: [src/superclaude/__init__.py:11-21](), [tests/integration/test_pytest_plugin.py:13-44]()

### Fixture Specifications

#### `confidence_checker`
**Returns**: `ConfidenceChecker` instance.
**Purpose**: Pre-execution confidence assessment using weighted checks [tests/unit/test_confidence.py:27-28]().

**Methods**:
- `assess(context: Dict[str, Any]) -> float`: Returns confidence score (0.0-1.0) [tests/unit/test_confidence.py:28-31]().
- `get_recommendation(confidence: float) -> str`: Returns action advice based on score [tests/unit/test_confidence.py:84-104]().

**Confidence Check Weights**:
- Duplicate check: 25% [tests/unit/test_confidence.py:20]()
- Architecture compliance: 25% [tests/unit/test_confidence.py:21]()
- Official documentation: 20% [tests/unit/test_confidence.py:22]()
- OSS reference: 15% [tests/unit/test_confidence.py:23]()
- Root cause identification: 15% [tests/unit/test_confidence.py:24]()

**Sources**: [tests/unit/test_confidence.py:15-31](), [src/superclaude/pm_agent/confidence.py]()

#### `self_check_protocol`
**Returns**: `SelfCheckProtocol` instance.
**Purpose**: Post-implementation validation using implementation evidence [tests/integration/test_pytest_plugin.py:19-23]().

**Methods**:
- `validate(implementation: Dict[str, Any]) -> Tuple[bool, List[str]]`: Returns (passed, issues) [tests/integration/test_pytest_plugin.py:83-84]().

**Sources**: [tests/integration/test_pytest_plugin.py:19-23](), [tests/conftest.py:51-73]()

#### `reflexion_pattern`
**Returns**: `ReflexionPattern` instance.
**Purpose**: Error learning and cross-session pattern prevention [tests/integration/test_pytest_plugin.py:25-29]().

**Methods**:
- `record_error(error_info: Dict[str, Any])`: Persist error pattern [tests/integration/test_pytest_plugin.py:28]().
- `get_solution(error_info: Dict[str, Any])`: Propose solution based on history [tests/integration/test_pytest_plugin.py:29]().

**Sources**: [tests/integration/test_pytest_plugin.py:25-29](), [src/superclaude/pm_agent/reflexion.py]()

#### `token_budget`
**Returns**: `TokenBudgetManager` instance.
**Purpose**: Token allocation based on task complexity [tests/integration/test_pytest_plugin.py:31-36]().

**Attributes**:
- `limit: int`: Token budget limit [tests/integration/test_pytest_plugin.py:34]().
- `complexity: str`: Complexity level [tests/integration/test_pytest_plugin.py:35]().

**Sources**: [tests/integration/test_pytest_plugin.py:31-36](), [pyproject.toml:116]()

#### `pm_context`
**Returns**: Context dictionary containing project and memory paths.
**Purpose**: Provide shared context for PM Agent operations [tests/integration/test_pytest_plugin.py:37-44]().

**Typical Contents**:
- `memory_dir`: Path to memory storage [tests/integration/test_pytest_plugin.py:40]().
- `pm_context`: Path to context file [tests/integration/test_pytest_plugin.py:41]().
- `last_session`: Path to previous session log [tests/integration/test_pytest_plugin.py:42]().
- `next_actions`: Path to pending tasks [tests/integration/test_pytest_plugin.py:43]().

**Sources**: [tests/integration/test_pytest_plugin.py:37-44](), [tests/conftest.py:96-116]()

---

## Fixture Interaction Patterns

The fixtures are designed to work together in a systematic workflow:

### PM Agent Workflow Sequence
```mermaid
sequenceDiagram
    participant Test as Test Function
    participant Conf as confidence_checker
    participant Exec as Test Execution
    participant Self as self_check_protocol
    participant Reflex as reflexion_pattern
    participant Budget as token_budget
    
    Note over Test,Budget: Setup Phase
    Test->>Budget: Request token_budget fixture
    Budget-->>Test: TokenBudgetManager(complexity="medium", limit=1000)
    
    Note over Test,Budget: Pre-Execution Phase
    Test->>Conf: confidence_checker.assess(context)
    Conf->>Conf: 5-point weighted check
    Conf-->>Test: confidence_score (0.0-1.0)
    
    alt confidence >= 0.7
        Test->>Exec: Proceed with test
    else confidence < 0.7
        Test->>Test: pytest.skip("Confidence too low")
    end
    
    Note over Test,Budget: Execution Phase
    Exec->>Exec: Run test logic
    
    Note over Test,Budget: Post-Execution Phase
    Exec->>Self: self_check_protocol.validate(implementation)
    Self->>Self: Check requirements & evidence
    Self-->>Exec: (passed, issues)
    
    alt validation passed
        Exec-->>Test: Test PASSED
    else validation failed
        Exec->>Reflex: reflexion_pattern.record_error(error_info)
        Reflex-->>Exec: Error recorded
        Exec-->>Test: Test FAILED with learning
    end
```

**Sources**: [tests/integration/test_pytest_plugin.py:45-91](), [tests/unit/test_confidence.py:163-182]()

---

## Running Tests with Markers

### Basic Marker Selection

```bash
# Run only confidence check tests
pytest -m confidence_check

# Run only self-check tests
pytest -m self_check

# Run only reflexion tests
pytest -m reflexion

# Run tests with specific complexity
pytest -m 'complexity("medium")'
```

### Combined Marker Selection

```bash
# Run unit tests with confidence checks
pytest -m "unit and confidence_check"

# Run integration tests excluding performance
pytest -m "integration and not performance"
```

### Marker Configuration
Markers are declared in the project configuration to ensure strict validation [pyproject.toml:103-117]().

```toml
[tool.pytest.ini_options]
addopts = [
    "-v",
    "--strict-markers",
    "--tb=short",
]
markers = [
    "unit: Unit tests",
    "integration: Integration tests",
    "hallucination: Hallucination detection tests",
    "performance: Performance benchmark tests",
    "confidence_check: Pre-execution confidence assessment",
    "self_check: Post-implementation validation",
    "reflexion: Error learning and prevention",
    "complexity: Task complexity level (simple, medium, complex)",
]
```

**Sources**: [pyproject.toml:98-117]()

---

## Troubleshooting

### Fixtures Not Available
If fixtures like `confidence_checker` are not found, verify the plugin is registered in the environment.

**Solutions**:
1. Check `pyproject.toml` entry points [pyproject.toml:65-67]().
2. Run `pytest --fixtures` to see if `superclaude` fixtures appear [tests/integration/test_pytest_plugin.py:13-36]().
3. Ensure the package is installed in the current environment (`pip install -e .`).

### Markers Not Recognized
If you receive `PytestUnknownMarkWarning`, ensure the marker is listed in the `ini_options` [pyproject.toml:108-117]().

**Sources**: [pyproject.toml:98-117](), [tests/integration/test_pytest_plugin.py:101-109]()

---

# Page: Community and Contribution

# Community and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODEOWNERS](CODEOWNERS)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

</details>



This document provides an overview of community participation and contribution processes for the SuperClaude Framework. It covers community structure, contribution workflows, communication channels, and quality standards that govern how developers can participate in and contribute to the project.

For detailed contributing procedures and development setup, see [Contributing Guide](#7.1). For security vulnerability reporting and responsible disclosure, see [Security Policy](#7.2). For community standards, see [Code of Conduct](#7.3).

## Community Structure

The SuperClaude Framework operates as an open-source project with a structured community focused on systematic software development workflows and AI-assisted development tools. Governance is managed by core maintainers as defined in the `CODEOWNERS` file [CODEOWNERS:1-2]().

**Community Structure Overview:**

```mermaid
graph TB
    subgraph "Project Leadership"
        MAINTAINERS["Core Maintainers<br/>GitHub @NomenAK @mithun50"]
        CONDUCT["Conduct Team<br/>anton.knoery@gmail.com"]
        SECURITY["Security Team<br/>Vulnerability Response"]
    end
    
    subgraph "Contribution Areas"
        CODE["Code Development<br/>src/superclaude/"]
        DOCS["Documentation<br/>CONTRIBUTING.md<br/>docs/ hierarchy"]
        TESTING["Testing & QA<br/>pytest plugin<br/>Execution tests"]
        COMMUNITY["Community Support<br/>GitHub Issues/Discussions<br/>User guidance"]
    end
    
    subgraph "Communication Channels"
        GITHUB_ISSUES["GitHub Issues<br/>Bug reports<br/>Feature requests"]
        GITHUB_DISCUSSIONS["GitHub Discussions<br/>General questions<br/>Best practices"]
        EMAIL["Email Contact<br/>anton.knoery@gmail.com<br/>Security/conduct issues"]
    end
    
    subgraph "Quality Gates"
        CODE_REVIEW["Code Review<br/>Technical standards<br/>Architecture alignment"]
        DOC_REVIEW["Documentation Review<br/>Clarity & completeness<br/>Example validation"]
        SECURITY_REVIEW["Security Review<br/>Vulnerability assessment<br/>Best practices"]
    end
    
    MAINTAINERS --> CODE
    MAINTAINERS --> DOCS
    CONDUCT --> COMMUNITY
    SECURITY --> SECURITY_REVIEW
    
    CODE --> CODE_REVIEW
    DOCS --> DOC_REVIEW
    TESTING --> CODE_REVIEW
    COMMUNITY --> GITHUB_ISSUES
    
    GITHUB_ISSUES --> MAINTAINERS
    GITHUB_DISCUSSIONS --> COMMUNITY
    EMAIL --> CONDUCT
    EMAIL --> SECURITY
    
    CODE_REVIEW --> MAINTAINERS
    DOC_REVIEW --> MAINTAINERS
    SECURITY_REVIEW --> SECURITY
```

Sources: [CONTRIBUTING.md:1-9]() [CODE_OF_CONDUCT.md:143-152]() [SECURITY.md:7-12]() [CODEOWNERS:1-2]()

## Contribution Workflow

The contribution process follows a structured workflow from initial setup through code integration, involving multiple code entities and validation stages. Contributions are evaluated against the project's mission of enabling systematic software development [CONTRIBUTING.md:5-8]().

**Development and Contribution Workflow:**

```mermaid
graph TD
    subgraph "Development Setup"
        FORK["Fork Repository<br/>SuperClaude_Framework"]
        CLONE["Local Clone<br/>git clone"]
        ENV["Dev Environment<br/>Python 3.8+<br/>Node.js 18+"]
    end
    
    subgraph "Component Development"
        CORE_COMP["Core Logic<br/>src/superclaude/core/"]
        PM_AGENT["PM Agent<br/>src/superclaude/pm_agent/"]
        EXECUTION["Execution Engine<br/>src/superclaude/execution/"]
        MCP_ARCH["MCP Architecture<br/>src/superclaude/mcp/"]
        CLI_ARCH["CLI Modules<br/>src/superclaude/cli/"]
    end
    
    subgraph "Installation & Distribution"
        INSTALLER["Installer Script<br/>install.sh"]
        PYPROJECT["Build Config<br/>pyproject.toml"]
        PACKAGE_JSON["NPM Config<br/>package.json"]
    end
    
    subgraph "Validation Pipeline"
        TESTS["Test Suite<br/>pytest<br/>136+ tests"]
        INTEGRITY["Integrity Check<br/>SHA-256 verification"]
        SECURITY_SCAN["Security Scan<br/>Vulnerability check"]
    end
    
    subgraph "Integration Targets"
        CLAUDE_DIR["~/.claude/<br/>Installation target"]
        AGENTS_DIR["~/.claude/agents/<br/>20 Agent files"]
        COMMANDS_DIR["~/.claude/commands/sc/<br/>30 Slash commands"]
    end
    
    FORK --> CLONE
    CLONE --> ENV
    ENV --> CORE_COMP
    ENV --> PM_AGENT
    ENV --> EXECUTION
    ENV --> MCP_ARCH
    ENV --> CLI_ARCH
    
    CORE_COMP --> PYPROJECT
    PM_AGENT --> PYPROJECT
    EXECUTION --> PYPROJECT
    MCP_ARCH --> PACKAGE_JSON
    CLI_ARCH --> PYPROJECT
    
    PYPROJECT --> TESTS
    PACKAGE_JSON --> TESTS
    
    TESTS --> INTEGRITY
    INTEGRITY --> SECURITY_SCAN
    
    SECURITY_SCAN --> CLAUDE_DIR
    CLAUDE_DIR --> AGENTS_DIR
    CLAUDE_DIR --> COMMANDS_DIR
```

Sources: [CONTRIBUTING.md:149-198]() [CHANGELOG.md:10-35]() [SECURITY.md:117-151]()

## Contribution Types

### Bug Reports
Bug reports require specific environment data including SuperClaude, Claude Code, Python, and OS versions [CONTRIBUTING.md:17-25]().

**Issue Labels:**
- `bug`: Confirmed software defects [CONTRIBUTING.md:47]()
- `enhancement`: Feature improvements [CONTRIBUTING.md:48]()
- `documentation`: Documentation issues [CONTRIBUTING.md:49]()
- `good-first-issue`: Beginner-friendly contributions [CONTRIBUTING.md:51]()

### Feature Requests
Features are evaluated based on their alignment with the systematic development mission [CONTRIBUTING.md:54-59](). Current focus areas include specialized agents for ML/Blockchain, MCP integrations, and quality gates [CONTRIBUTING.md:60-65]().

### Documentation
High-impact needs include real-world workflow examples, video tutorials, and MCP setup guides [CONTRIBUTING.md:101-114](). Documentation should follow a progressive complexity model [CONTRIBUTING.md:123-126]().

### Code Contributions
Priorities include command parser improvements, agent routing optimization, and cross-platform support [CONTRIBUTING.md:152-189](). Recent updates added SHA-256 integrity verification and comprehensive execution tests [CHANGELOG.md:13-14]().

## Community Guidelines

### Professional Standards
The community values professional communication, inclusive participation, and a focus on technical merit [CODE_OF_CONDUCT.md:13-44](). Disrespectful communication, harassment, and technical misconduct (such as intentionally introducing vulnerabilities) are strictly prohibited [CODE_OF_CONDUCT.md:47-76]().

### Quality Standards
- **Testing**: All code must include comprehensive tests [CONTRIBUTING.md:178]().
- **Compatibility**: Maintain Python 3.8+ and cross-platform support [CONTRIBUTING.md:184-185]().
- **Security**: Follow secure-by-design principles and remove dangerous patterns like `shell=True` [CHANGELOG.md:19]() [SECURITY.md:5-12]().

## Support and Security

| Channel | Purpose | Response Time |
|---------|---------|---------------|
| GitHub Issues | Bugs & Features | Standard Review |
| GitHub Security | Vulnerabilities | 48-72 hours [SECURITY.md:8]() |
| Email | Security/Conduct | 48-72 hours [SECURITY.md:19]() |

**Security Severity Levels:**
- **Critical**: Remote code execution or credential theft (7-day fix target) [SECURITY.md:119-123]().
- **High**: Privilege escalation or sensitive data exposure (14-day fix target) [SECURITY.md:124-128]().

Sources: [SECURITY.md:117-138]() [CODE_OF_CONDUCT.md:145-149]()

## Recognition and Licensing
Contributions are licensed under the project's license terms [CODE_OF_CONDUCT.md:131](). Significant contributors are recognized in release notes and community milestones [CODE_OF_CONDUCT.md:43-44](). Recent contributors include Mithun Gowda B [CHANGELOG.md:100]().

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/pull-sync-framework.yml](.github/workflows/pull-sync-framework.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [scripts/sync_from_framework.py](scripts/sync_from_framework.py)

</details>



## Purpose and Scope

This document provides technical guidance for contributing to the SuperClaude Framework codebase. It covers contribution workflows, development environment setup, component architecture, testing requirements, and the automated synchronization process for plugin distribution.

For broader community guidelines and behavioral expectations, see [Code of Conduct](#7.3). For security vulnerability reporting, see [Security Policy](#7.2). For detailed development environment configuration, see [Development Environment Setup](#5.6). For testing procedures, see [Testing and CI/CD Pipeline](#5.3).

**Sources:** [CONTRIBUTING.md:1-10](), [SECURITY.md:1-12](), [CODE_OF_CONDUCT.md:1-10]()

---

## Contribution Types

### Bug Reports

Bug reports require environment information collected via CLI diagnostics. Before reporting, contributors should verify the issue isn't covered in existing documentation [CONTRIBUTING.md:12-15]().

**Required Information:**
| Field | Collection Method | Example |
|-------|------------------|---------|
| SuperClaude Version | `superclaude --version` | 4.3.0 |
| Python Version | `python3 --version` | 3.10.12 |
| Claude Code Version | `claude --version` | 1.5.2 |
| OS | System info | Ubuntu 22.04 |
| Error Logs | Console output | `ModuleNotFoundError` trace |

**Sources:** [CONTRIBUTING.md:11-45](), [CHANGELOG.md:18-28]()

### Feature Requests

Feature proposals must demonstrate integration with the existing architecture. High-priority features include new specialized agents for emerging domains (ML, blockchain) and additional MCP server integrations [CONTRIBUTING.md:60-65]().

**Integration Points:**
- **Commands**: New slash command in `plugins/superclaude/commands/` [plugins/superclaude/commands/]()
- **Agents**: Domain specialist in `plugins/superclaude/agents/` [plugins/superclaude/agents/]()
- **Modes**: Behavioral mode in `plugins/superclaude/modes/` [plugins/superclaude/modes/]()
- **MCP Servers**: External tool configuration in `setup/components/mcp.py` [setup/components/mcp.py]()

**Sources:** [CONTRIBUTING.md:53-82](), [CHANGELOG.md:12-16]()

---

## Development Workflow

### Sync-from-Framework Workflow

SuperClaude uses a dual-repository strategy where the Framework acts as the source of truth, and the Plugin repository is a transformed distribution.

**Namespace Transformation Logic:**
1. **Commands**: Prefixed with `sc:` (e.g., `/brainstorm` → `/sc:brainstorm`) [scripts/sync_from_framework.py:81-112]()
2. **Agents**: Prefixed with `sc-` in frontmatter (e.g., `name: backend` → `name: sc-backend`) [scripts/sync_from_framework.py:115-163]()
3. **Files**: Filenames are prefixed with `sc-` during synchronization [scripts/sync_from_framework.py:221-223]()

### Sync Automation Diagram

```mermaid
graph TD
    subgraph "Source: SuperClaude_Framework"
        F_CMD["commands/*.md"]
        F_AGT["agents/*.md"]
    end

    subgraph "Transformation: sync_from_framework.py"
        T_CMD["ContentTransformer.transform_command()"]
        T_AGT["ContentTransformer.transform_agent()"]
        T_FILE["FileSyncer.sync_directory()"]
    end

    subgraph "Target: Plugin Distribution"
        P_CMD["commands/sc-*.md"]
        P_AGT["agents/sc-*.md"]
        P_META["docs/.framework-sync-commit"]
    end

    F_CMD --> T_CMD
    F_AGT --> T_AGT
    T_CMD --> T_FILE
    T_AGT --> T_FILE
    T_FILE --> P_CMD
    T_FILE --> P_AGT
    
    Workflow[".github/workflows/pull-sync-framework.yml"] --> T_FILE
    P_META -- "Check for updates" --> Workflow
```

**Sources:** [.github/workflows/pull-sync-framework.yml:1-62](), [scripts/sync_from_framework.py:66-235]()

### Pull Request Checklist

Contributors must follow the standard Git workflow: Fork → Topic Branch → Upstream PR [ .github/PULL_REQUEST_TEMPLATE.md:20-21]().

**PR Requirements:**
- **Git**: Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:`) [.github/PULL_REQUEST_TEMPLATE.md:23]().
- **Code**: Changes limited to a single purpose (aim for ~200 lines diff) [.github/PULL_REQUEST_TEMPLATE.md:26]().
- **Tests**: Appropriate tests added for new features/fixes [.github/PULL_REQUEST_TEMPLATE.md:28]().
- **Security**: No secrets committed; necessary files excluded via `.gitignore` [.github/PULL_REQUEST_TEMPLATE.md:33-34]().

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-53](), [CONTRIBUTING.md:190-207]()

---

## Component Implementation for Contributors

### Adding New Commands

Commands are markdown files that provide behavioral instructions to Claude.

**Registration in `setup/components/commands.py`:**
Contributors must register the source and target paths for the installer to recognize the new command [setup/components/commands.py]().

| Property | Description |
|----------|-------------|
| `source` | Path in the repository (e.g., `plugins/superclaude/commands/research.md`) |
| `target` | Path in user's home (e.g., `~/.claude/commands/sc/research.md`) |
| `version` | Current framework version for integrity checks |

**Sources:** [CHANGELOG.md:43-45](), [scripts/sync_from_framework.py:76-112]()

### MCP Server Integration Patterns

SuperClaude supports multiple installation methods for MCP servers to ensure cross-platform compatibility.

```mermaid
graph LR
    subgraph "MCP Installation Methods"
        NPM["npm (Node.js)"]
        UV["uv (Python)"]
        DOCKER["Docker (AIRIS)"]
    end

    subgraph "Logic: setup/components/mcp.py"
        DET["Auto-detection of existing servers"]
        MERGE["Smart server merging"]
        VAL["SHA-256 integrity verification"]
    end

    subgraph "Targets"
        CONF[".claude.json"]
        DESC["claude_desktop_config.json"]
    end

    NPM --> MERGE
    UV --> MERGE
    DOCKER --> MERGE
    DET --> MERGE
    MERGE --> VAL
    VAL --> CONF
    VAL --> DESC
```

**Sources:** [setup/components/mcp.py](), [CHANGELOG.md:13](), [CHANGELOG.md:79-81](), [CHANGELOG.md:101-103]()

---

## Quality Assurance

### Testing Infrastructure

The test suite includes unit tests, integration tests, and comprehensive execution tests for core engines [CHANGELOG.md:14]().

**Core Test Categories:**
- **ParallelExecutor**: Tests for concurrent task execution.
- **ReflectionEngine**: Tests for self-correction and plan adjustment.
- **ConfidenceChecker**: Tests for architecture doc checks and root cause specificity [CHANGELOG.md:20]().

**Sources:** [CHANGELOG.md:14-21](), [CONTRIBUTING.md:268-301]()

### CI/CD Pipelines

Automated checks are enforced on every PR:
1. **Quick Check**: Fast linting and unit tests [.github/workflows/quick-check.yml]().
2. **Framework Sync**: Automated pull-sync from upstream [ .github/workflows/pull-sync-framework.yml]().
3. **Protected File Check**: Ensures sync doesn't overwrite Plugin-owned files like `README.md` or `SECURITY.md` [.github/workflows/pull-sync-framework.yml:68-89]().

**Sources:** [.github/workflows/pull-sync-framework.yml:68-89](), [scripts/sync_from_framework.py:42-45]()

---

## Security and Ethics

### Vulnerability Reporting

Security is prioritized through secure-by-design principles. Vulnerabilities should be reported directly to maintainers at `anton.knoery@gmail.com` [SECURITY.md:15-18]().

**Severity Targets:**
- **Critical (CVSS 9.0-10.0)**: 7-day fix target [SECURITY.md:121]().
- **High (CVSS 7.0-8.9)**: 14-day fix target [SECURITY.md:126]().

**Sources:** [SECURITY.md:82-138](), [CHANGELOG.md:19]()

### Community Standards

The project enforces professional communication and technical merit. Unacceptable behavior includes personal attacks, sharing misinformation, or intentionally introducing malicious code [CODE_OF_CONDUCT.md:47-70]().

**Sources:** [CODE_OF_CONDUCT.md:11-76]()

---

# Page: Security Policy

# Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document defines the security policy for the SuperClaude Framework, including vulnerability reporting procedures, supported versions, response timelines, and security architecture. It serves as the authoritative reference for security researchers, users, and contributors seeking to understand security practices and report vulnerabilities responsibly. [SECURITY.md:1-5]()

**Scope Coverage:**
- Vulnerability disclosure and reporting process [SECURITY.md:13-38]()
- Version support lifecycle and patching policy [SECURITY.md:152-172]()
- Security features and validation mechanisms [SECURITY.md:190-265]()
- Severity classification and response timelines [SECURITY.md:117-151]()
- Contact information and escalation procedures [SECURITY.md:598-629]()

**Related Documentation:**
- For contributing code with security considerations, see [7.1 Contributing Guide](7.1)
- For community conduct and safety, see [7.3 Code of Conduct](7.3)
- For security architecture details, see [4.7 Security and Validation](4.7)

**Sources:** [SECURITY.md:1-50]()

## Vulnerability Reporting

### Responsible Disclosure Process

SuperClaude Framework prioritizes timely response to security reports through a structured disclosure process that balances transparency with responsible coordination. [SECURITY.md:7-12]()

**Vulnerability Reporting Flow**
```mermaid
sequenceDiagram
    participant R as "Security Researcher"
    participant CT as "Conduct Team<br/>anton.knoery@gmail.com"
    participant M as "Maintainers"
    participant C as "Community"
    
    R->>CT: "Report vulnerability via email"
    Note over R,CT: "Include: version, OS, Python version,<br/>reproduction steps, PoC"
    
    CT->>R: "Acknowledgment (48 hours)"
    Note over CT: "Assign tracking ID"
    
    CT->>M: "Internal assessment"
    M->>M: "Confirm vulnerability<br/>Assess severity (CVSS)"
    
    M->>CT: "Investigation findings (72 hours)"
    CT->>R: "Initial assessment + timeline"
    
    par "Weekly Updates"
        M->>CT: "Progress updates"
        CT->>R: "Status communication"
    end
    
    M->>M: "Develop fix"
    Note over M: "Critical: 7-14 days<br/>High: 14-30 days<br/>Medium: 30-60 days"
    
    M->>CT: "Fix ready for testing"
    CT->>R: "Pre-release notification"
    R->>CT: "Validation feedback"
    
    M->>C: "Security advisory + patch"
    CT->>R: "Public acknowledgment"
    
    Note over R,C: "Coordinated disclosure"
```

**Sources:** [SECURITY.md:13-110]()

### Vulnerability Report Template

**Required Information:**
- **SuperClaude Version:** Output of `SuperClaude --version` [SECURITY.md:42]()
- **Environment:** OS version, Python version (`python3 --version`), Claude Code version (`claude --version`) [SECURITY.md:43-45]()
- **Vulnerability Summary:** Brief technical description [SECURITY.md:46]()
- **Impact Assessment:** Potential security implications [SECURITY.md:65-66]()
- **Reproduction Steps:** Exact commands and configuration [SECURITY.md:68-71]()
- **Proof of Concept:** Minimal code demonstrating the issue [SECURITY.md:73-74]()

**Contact Methods:**

| Channel | Purpose | Response Time |
|---------|---------|---------------|
| anton.knoery@gmail.com | Primary vulnerability reports | 48 hours [SECURITY.md:15-19]() |
| GitHub Security Advisories | GitHub-hosted issues | 48-72 hours [SECURITY.md:25]() |
| Encrypted (GPG) | Sensitive disclosures | Available on request [SECURITY.md:27]() |

**Sources:** [SECURITY.md:39-78]()

## Supported Versions

### Version Support Lifecycle

The framework maintains security support based on version lifecycle with clear end-of-support dates: [SECURITY.md:154-162]()

| Version | Security Support | End of Support | Status |
|---------|------------------|----------------|--------|
| 4.3.x | ✅ Full support | TBD (current) | All security issues addressed [CHANGELOG.md:10-13]() |
| 4.2.x | ✅ Full support | TBD | All security issues addressed [CHANGELOG.md:36]() |
| 4.1.x | ✅ Full support | TBD | All security issues addressed [CHANGELOG.md:54]() |
| 3.x.x | ⚠️ Critical only | June 2025 | Only CVSS 9.0+ vulnerabilities [SECURITY.md:159]() |
| 2.x.x | ❌ No support | December 2024 | Upgrade required [SECURITY.md:160]() |
| 1.x.x | ❌ No support | June 2024 | Upgrade required [SECURITY.md:161]() |

**Support Policy:**
- **Full Support:** All security issues receive patches with regular releases [SECURITY.md:164]()
- **Critical Only:** Only critical vulnerabilities (CVSS 9.0+) receive emergency patches [SECURITY.md:165]()
- **No Support:** No security patches; immediate upgrade recommended [SECURITY.md:166]()

**Sources:** [SECURITY.md:152-189](), [CHANGELOG.md:10-107]()

## Security Architecture

### Framework Component Security Mapping

The following diagram maps security features to their implementation in the codebase:

**Security-by-Design Implementation**
```mermaid
graph TB
    subgraph "Input Validation Layer"
        CLIValidation["CLI Argument Parsing<br/>src/superclaude/cli/main.py"]
        CommandValidation["Command Boundaries<br/>CHANGELOG.md:43"]
        ConfigValidation["SHA-256 Integrity<br/>CHANGELOG.md:13"]
    end
    
    subgraph "Execution Security"
        ConfidenceChecker["ConfidenceChecker<br/>src/superclaude/pm_agent/confidence.py"]
        SelfCheck["SelfCheckProtocol<br/>src/superclaude/pm_agent/self_check.py"]
        TokenBudget["TokenBudgetManager<br/>src/superclaude/pm_agent/token_budget.py"]
    end
    
    subgraph "File System Protection"
        PathValidation["Subprocess Sanitization<br/>CHANGELOG.md:19"]
        PermissionCheck["Permission Validation<br/>~/.claude directory (700)"]
        BackupSystem["Backup Creation<br/>setup/utils/backup.py"]
    end
    
    subgraph "MCP Server Security"
        MCPValidation["MCP Request/Response Validation<br/>src/superclaude/mcp/"]
        CredentialMgmt["Environment variables<br/>CHANGELOG.md:22"]
        ConnectionSecurity["Connection Timeout & Retry<br/>Error isolation"]
    end
    
    subgraph "Configuration Security"
        ConfigFilePerms["Config File Permissions (600)<br/>~/.claude/.claude.json"]
        SchemaValidation["JSON Schema Validation<br/>setup/components/"]
        SecretRedaction["Secret Redaction<br/>Logs and error messages"]
    end
    
    CLIValidation --> ConfidenceChecker
    CommandValidation --> ConfidenceChecker
    ConfigValidation --> PermissionCheck
    
    ConfidenceChecker --> SelfCheck
    SelfCheck --> TokenBudget
    
    PathValidation --> BackupSystem
    PermissionCheck --> ConfigFilePerms
    
    MCPValidation --> ConnectionSecurity
    CredentialMgmt --> SchemaValidation
    
    ConfigFilePerms --> SecretRedaction
```

**Sources:** [SECURITY.md:190-265](), [CHANGELOG.md:10-35](), [src/superclaude/pm_agent/confidence.py:1-20]()

### Security Validation Pipeline

The framework implements multiple validation stages during command execution:

**Execution Security Pipeline**
```mermaid
graph LR
    Input["User Command Input"]
    
    subgraph "Pre-Execution Validation"
        CLIParse["CLI Parser<br/>src/superclaude/cli/main.py"]
        PathCheck["Subprocess list-based run<br/>CHANGELOG.md:19"]
        ConfCheck["ConfidenceChecker<br/>src/superclaude/pm_agent/confidence.py"]
    end
    
    subgraph "Runtime Security"
        AgentIsolation["Agent Privilege Separation<br/>~/.claude/agents/"]
        ResourceMonitor["Resource Limits<br/>Memory & token usage"]
        FileProtection["File Access Controls<br/>User permissions respected"]
    end
    
    subgraph "Post-Execution Validation"
        SelfCheckProto["SelfCheckProtocol<br/>src/superclaude/pm_agent/self_check.py"]
        OutputScan["Output Validation<br/>Security indicators"]
        IntegrityCheck["SHA-256 Verification<br/>CHANGELOG.md:13"]
    end
    
    Input --> CLIParse
    CLIParse --> PathCheck
    PathCheck --> ConfCheck
    
    ConfCheck -->|"confidence >= 0.7"| AgentIsolation
    ConfCheck -->|"confidence < 0.7"| Stop["STOP - Request clarification"]
    
    AgentIsolation --> ResourceMonitor
    ResourceMonitor --> FileProtection
    
    FileProtection --> SelfCheckProto
    SelfCheckProto --> OutputScan
    OutputScan --> IntegrityCheck
    IntegrityCheck --> Complete["Execution Complete"]
```

**Sources:** [SECURITY.md:193-265](), [CHANGELOG.md:10-25](), [src/superclaude/pm_agent/confidence.py:1-20]()

### File System Protection Implementation

Recent updates replaced `shell=True` with list-based `subprocess.run` to prevent command injection. [CHANGELOG.md:19]() Additionally, SHA-256 integrity verification is now enforced for downloaded configuration files. [CHANGELOG.md:13]()

**Implementation Details:**

| Protection | Implementation | Location |
|------------|----------------|----------|
| Shell Injection Prevention | List-based `subprocess.run` with `$SHELL` | `_run_command()` [CHANGELOG.md:19]() |
| Integrity Verification | SHA-256 hashes for downloads | Installer [CHANGELOG.md:13]() |
| Backup creation | Atomic tar archives | [setup/utils/backup.py]() |
| Configuration integrity | JSON schema validation | [setup/components/]() |
| Permission enforcement | OS permission checks | File system layer [SECURITY.md:229-265]() |

**Sources:** [CHANGELOG.md:10-35](), [SECURITY.md:229-265]()

## Severity Levels

### CVSS-Based Classification

Security vulnerabilities are classified using CVSS with framework-specific impact assessment: [SECURITY.md:117-138]()

| Severity | CVSS Score | Response Time | Fix Target | Examples |
|----------|------------|---------------|------------|----------|
| **Critical** | 9.0-10.0 | 12 hours | 7 days | Remote code execution, arbitrary file system access |
| **High** | 7.0-8.9 | 24 hours | 14 days | Privilege escalation, sensitive data exposure |
| **Medium** | 4.0-6.9 | 48 hours | 30 days | Information disclosure, denial of service |
| **Low** | 0.1-3.9 | 72 hours | Next release | Minor information leaks, rate limiting bypass |

**Severity Assessment Factors:**
- **Attack Vector:** Network vs Local access [SECURITY.md:140]()
- **Attack Complexity:** Simple vs complex exploitation [SECURITY.md:141]()
- **Privileges Required:** None vs authenticated access [SECURITY.md:142]()
- **Scope:** Framework core vs specific component impact [SECURITY.md:144]()

**Sources:** [SECURITY.md:117-151]()

## Response Timeline

### Vulnerability Handling Process

SuperClaude commits to a structured response timeline for security disclosures: [SECURITY.md:80-116]()

| Phase | Duration | Activities |
|-------|----------|------------|
| **Initial Response** | 48 hours | Receipt acknowledgment, tracking ID assignment [SECURITY.md:84-87]() |
| **Investigation** | 72 hours | Vulnerability confirmation, severity assessment [SECURITY.md:89-92]() |
| **Status Updates** | Weekly | Progress communication, timeline adjustments [SECURITY.md:94-97]() |
| **Fix Development** | Severity-dependent | Patch development, testing, validation [SECURITY.md:99-103]() |
| **Disclosure** | Coordinated | Pre-release notification, public advisory [SECURITY.md:105-110]() |

**Sources:** [SECURITY.md:80-116]()

## Security Features

### Framework Component Security (v4.3.0)

**Input Validation & Sanitization:**
- **CLI Parameters:** Type checking and range validation in `src/superclaude/cli/main.py`.
- **Command Injection Prevention:** Removal of `shell=True` in subprocess calls. [CHANGELOG.md:19]()
- **SHA-256 Verification:** Automatic integrity checks for `docker-compose` and `mcp-config` files. [CHANGELOG.md:13]()

**Quality Gates:**
- **ConfidenceChecker:** Implemented real checks for codebase search, architecture docs, and research references. [CHANGELOG.md:20]()
- **SelfCheckProtocol:** Validates task execution against requirements with 94% hallucination detection.
- **TokenBudgetManager:** Enforces token efficiency to prevent resource exhaustion attacks.

**Sources:** [CHANGELOG.md:10-35](), [SECURITY.md:192-222]()

## Contact Information

**Primary Security Contact:**
- **Email:** anton.knoery@gmail.com [SECURITY.md:15]()
- **Monitored By:** Core maintainers [SECURITY.md:15]()
- **Response Time:** 48-72 hours for initial acknowledgment [SECURITY.md:8-19]()

**GitHub Security Integration:**
- **Security Advisories:** Available in the repository security tab. [SECURITY.md:25]()
- **Vulnerability Reporting:** GitHub's private vulnerability reporting system. [SECURITY.md:25]()

**Sources:** [SECURITY.md:598-629]()

---

# Page: Code of Conduct

# Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)

</details>



## Purpose and Scope

This document defines the community standards, behavioral expectations, and enforcement procedures for the SuperClaude Framework project. The Code of Conduct establishes professional communication standards, inclusive participation guidelines, and conflict resolution mechanisms for all project interactions.

The SuperClaude Framework is committed to fostering an inclusive, professional, and collaborative community focused on advancing AI-assisted software development [CODE_OF_CONDUCT.md:3-5]().

**Scope Coverage:**
- All GitHub repositories under SuperClaude-Org organization [CODE_OF_CONDUCT.md:272-274]().
- Issues, pull requests, discussions, and code reviews [CODE_OF_CONDUCT.md:275-276]().
- Community forums, chat channels, and communication platforms [CODE_OF_CONDUCT.md:278-281]().
- Events, conferences, and project-related gatherings [CODE_OF_CONDUCT.md:283-287]().
- External platforms when representing the SuperClaude community [CODE_OF_CONDUCT.md:289-293]().

**Key Files:**
- [CODE_OF_CONDUCT.md:1-150]() - Core policy and standards.
- [CONTRIBUTING.md:1-9]() - Project mission and community approach.
- [SECURITY.md:3-38]() - Reporting vulnerabilities and responsible disclosure.

Sources: CODE_OF_CONDUCT.md:1-20, CODE_OF_CONDUCT.md:271-310, CONTRIBUTING.md:1-9

---

## Community Standards

### Positive Behavior Requirements

The framework defines explicit positive behavior standards categorized by their impact on the ecosystem:

| Category | Requirements | File Reference |
|----------|-------------|----------------|
| **Professional Communication** | Use clear technical language, provide constructive feedback, ask clarifying questions, share knowledge. | [CODE_OF_CONDUCT.md:15-19]() |
| **Collaborative Development** | Focus on technical merit, respect experience levels, acknowledge contributions, participate in code reviews. | [CODE_OF_CONDUCT.md:21-25]() |
| **Inclusive Participation** | Welcome newcomers, use inclusive language, provide context for decisions, create learning opportunities. | [CODE_OF_CONDUCT.md:27-31]() |
| **Quality Focus** | Maintain high code/doc standards, prioritize user value, support evidence-based decisions. | [CODE_OF_CONDUCT.md:33-37]() |
| **Community Building** | Participate in good faith, share workflows/patterns, help troubleshoot, celebrate milestones. | [CODE_OF_CONDUCT.md:39-43]() |

Sources: CODE_OF_CONDUCT.md:11-43

### Unacceptable Behavior

Prohibited behaviors are categorized into five distinct classes to ensure a safe technical environment:

**Disrespectful Communication:**
- Personal attacks, insults, or derogatory comments [CODE_OF_CONDUCT.md:48]().
- Harassment, trolling, or deliberately disruptive behavior [CODE_OF_CONDUCT.md:49]().
- Discriminatory language or behavior [CODE_OF_CONDUCT.md:50]().

**Unprofessional Conduct:**
- Deliberately sharing misinformation or harmful technical advice [CODE_OF_CONDUCT.md:54]().
- Spamming or advertising unrelated products [CODE_OF_CONDUCT.md:55]().
- Violating intellectual property rights or licensing terms [CODE_OF_CONDUCT.md:57]().

**Destructive Behavior:**
- Sabotaging project infrastructure, code, or community resources [CODE_OF_CONDUCT.md:60]().
- Intentionally introducing security vulnerabilities or malicious code [CODE_OF_CONDUCT.md:61]().
- Sharing private or confidential information without permission [CODE_OF_CONDUCT.md:62]().

**Technical Misconduct:**
- Submitting plagiarized code or claiming others' work [CODE_OF_CONDUCT.md:66]().
- Knowingly providing incorrect or misleading technical information [CODE_OF_CONDUCT.md:67]().
- Ignoring security best practices or circumventing quality gates [CODE_OF_CONDUCT.md:68-69]().

**Community Violations:**
- Violating project licensing terms [CODE_OF_CONDUCT.md:72]().
- Creating multiple accounts to circumvent moderation [CODE_OF_CONDUCT.md:74]().
- Coordinating attacks or harassment campaigns [CODE_OF_CONDUCT.md:75]().

Sources: CODE_OF_CONDUCT.md:45-75

---

## Organizational Structure

### Conduct Team Architecture

The following diagram maps the organizational roles defined in the conduct and security policies to their functional areas.

```mermaid
graph TB
    subgraph "Primary Contact Points"
        EMAIL["anton.knoery@gmail.com<br/>Monitored by Conduct Team"]
        GH_SEC["GitHub Security Advisories<br/>Vulnerability Reporting"]
    end
    
    subgraph "Maintainer Responsibilities"
        ST_ENFORCE["Standards Enforcement<br/>CODE_OF_CONDUCT.md:80-84"]
        TECH_LEAD["Technical Leadership<br/>CODE_OF_CONDUCT.md:86-90"]
        INC_BUILD["Inclusive Building<br/>CODE_OF_CONDUCT.md:92-96"]
        TRANS_COMM["Transparency<br/>CODE_OF_CONDUCT.md:98-102"]
        CONF_RES["Conflict Resolution<br/>CODE_OF_CONDUCT.md:104-108"]
    end

    subgraph "Community Member Duties"
        QUAL_CONTRIB["Quality Contributions<br/>CODE_OF_CONDUCT.md:111-115"]
        PROF_COMM["Prof. Communication<br/>CODE_OF_CONDUCT.md:117-121"]
        RESP_BEHAVE["Responsible Behavior<br/>CODE_OF_CONDUCT.md:129-133"]
    end

    EMAIL --> ST_ENFORCE
    GH_SEC --> TECH_LEAD
    ST_ENFORCE --- INC_BUILD
    TECH_LEAD --- TRANS_COMM
    INC_BUILD --- CONF_RES
    
    QUAL_CONTRIB --> TECH_LEAD
    PROF_COMM --> ST_ENFORCE
    RESP_BEHAVE --> CONF_RES
```

**Response Timeline:**
- **Initial Acknowledgment:** Within 48 hours [SECURITY.md:84]().
- **Investigation:** Initial assessment within 72 hours [SECURITY.md:89]().
- **Status Updates:** Weekly during active investigations [SECURITY.md:94]().

Sources: CODE_OF_CONDUCT.md:77-140, SECURITY.md:82-98

---

## Enforcement Process

### Reporting Workflow

The framework utilizes a structured workflow for handling incidents, moving from initial report to final resolution and documentation.

```mermaid
graph TD
    START["Incident Occurs"] --> REPORT["Submit Report to anton.knoery@gmail.com<br/>CODE_OF_CONDUCT.md:148"]
    
    subgraph "Phase 1: Intake"
        REPORT --> ACK["Acknowledge (48-72h)<br/>CODE_OF_CONDUCT.md:149"]
        ACK --> VALIDATE["Validate Information<br/>SECURITY.md:41-48"]
    end
    
    subgraph "Phase 2: Investigation"
        VALIDATE --> INVESTIGATE["Fact Finding<br/>Review Evidence"]
        INVESTIGATE --> SEVERITY["Assess Severity Level<br/>SECURITY.md:117-138"]
    end
    
    subgraph "Phase 3: Resolution"
        SEVERITY --> DECISION["Determine Consequence<br/>CODE_OF_CONDUCT.md:233"]
        DECISION --> NOTIFY["Notify Involved Parties"]
        NOTIFY --> ENFORCE["Apply Sanctions"]
    end
    
    ENFORCE --> END["Documentation & Closure"]
```

Sources: CODE_OF_CONDUCT.md:143-231, SECURITY.md:41-48, SECURITY.md:117-138

### Report Template Structure

When reporting a conduct violation or security issue, the following information is essential for processing:

- **SuperClaude Version:** Output of `SuperClaude --version` [SECURITY.md:42]().
- **Environment Details:** OS, Python version, and Claude Code version [SECURITY.md:43-45]().
- **Incident Summary:** Clear description of the behavior or vulnerability [SECURITY.md:62-63]().
- **Evidence:** Reproduction steps, proof-of-concept code, or screenshots [SECURITY.md:68-74]().
- **Impact Assessment:** Potential security impact or community harm [SECURITY.md:65-66]().

Sources: SECURITY.md:39-78

---

## Consequence Levels

The project follows a tiered approach to enforcement, ranging from educational guidance to permanent bans.

### Severity-Based Actions

| Severity | Action Type | Target Timeline | Examples |
|----------|-------------|-----------------|----------|
| **Low** | Educational/Warning | Next release cycle | Minor validation errors, inappropriate language [SECURITY.md:135-138]() |
| **Medium** | Temporary Restriction | 30-60 days | Information disclosure, persistent disruption [SECURITY.md:129-132]() |
| **High** | Long-term Suspension | 14-30 days | Privilege escalation, harassment [SECURITY.md:124-127]() |
| **Critical** | Permanent Ban | 7-14 days | Remote code execution, credential theft, doxxing [SECURITY.md:119-122]() |

Sources: SECURITY.md:99-103, SECURITY.md:117-138

---

## Responsibilities

### Project Maintainers

Maintainers are responsible for the health of both the codebase and the community:
- **Standards Enforcement:** Monitoring interactions and addressing violations fairly [CODE_OF_CONDUCT.md:81-82]().
- **Technical Leadership:** Ensuring code quality via reviews and architectural guidance [CODE_OF_CONDUCT.md:87]().
- **Security Management:** Responsible disclosure handling and security best practices [CODE_OF_CONDUCT.md:89]().
- **Conflict Resolution:** Mediating technical disagreements and finding consensus [CODE_OF_CONDUCT.md:106]().

### Community Members

Contributors and users are expected to uphold the following:
- **Quality Standards:** Following coding, testing, and documentation guidelines [CODE_OF_CONDUCT.md:112]().
- **Professionalism:** Communicating respectfully and sharing knowledge [CODE_OF_CONDUCT.md:118-120]().
- **Responsible Reporting:** Reporting violations and security issues through the correct channels [CODE_OF_CONDUCT.md:130]().
- **Intellectual Property:** Respecting licensing and confidentiality [CODE_OF_CONDUCT.md:131-132]().

Sources: CODE_OF_CONDUCT.md:79-140

---

## Security Integration

The Code of Conduct is deeply integrated with the project's security posture. Technical misconduct, such as intentionally introducing vulnerabilities, is treated as a high-severity conduct violation [CODE_OF_CONDUCT.md:61, 68]().

**Supported Versions for Security/Conduct Support:**
- **4.1.x:** Full support (Current) [SECURITY.md:158]().
- **3.x.x:** Critical only until June 2025 [SECURITY.md:159]().
- **Legacy:** No support [SECURITY.md:160-161]().

Sources: SECURITY.md:152-162, CODE_OF_CONDUCT.md:60-70

---

# Page: Version History and Roadmap

# Version History and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [docs/Development/ARCHITECTURE.md](docs/Development/ARCHITECTURE.md)
- [docs/Development/PROJECT_STATUS.md](docs/Development/PROJECT_STATUS.md)
- [docs/Development/ROADMAP.md](docs/Development/ROADMAP.md)
- [docs/Development/TASKS.md](docs/Development/TASKS.md)
- [docs/Development/installation-flow-understanding.md](docs/Development/installation-flow-understanding.md)
- [docs/Development/pm-agent-ideal-workflow.md](docs/Development/pm-agent-ideal-workflow.md)
- [docs/Development/project-structure-understanding.md](docs/Development/project-structure-understanding.md)

</details>



## Purpose and Scope

This document provides a comprehensive history of SuperClaude Framework releases, tracking architectural evolution, feature additions, breaking changes, and migration guidance. It covers the transition from the initial persona-based system to the current agent-driven architecture and outlines the future development roadmap, including the planned v5.0 capability-driven model.

**Coverage**: This page documents version progression, component evolution, breaking changes, migration paths, and future development priorities based on the project's changelog and roadmap.

**Sources**: [CHANGELOG.md:1-10](), [docs/Development/ROADMAP.md:1-10](), [pyproject.toml:1-10]()

---

## Release Timeline Overview

SuperClaude has evolved through several major iterations, moving from a collection of instruction files to a sophisticated Python-based framework with deep Claude Code integration.

### Framework Evolution Timeline

```mermaid
timeline
    title "SuperClaude Framework Evolution"
    section v3.x Foundation
        2024 : Persona-based system
             : 15 Commands
             : 4 MCP Servers
    section v4.0.x Agents
        2025-01 : Agent Architecture
                : Namespace Migration (/sc:)
                : 25 Commands
    section v4.1.x Polish
        2025-09 : Documentation Integration
                : MCP Auto-detection
                : v4.1.5 Release
    section v4.2.x Advanced
        2026-01 : AIRIS MCP Gateway
                : 30 Commands
                : 8 MCP Servers
    section v4.3.x Quality
        2026-03 : SHA-256 Verification
                : 20 Agent Files
                : Comprehensive Tests
```

**Sources**: [CHANGELOG.md:1-115](), [docs/Development/PROJECT_STATUS.md:35-56]()

---

## Detailed Version History

### v4.3.0 - Quality & Integrity (2026-03-22)

The most recent release focuses on security, test coverage, and deeper integration with Claude Code's native extension points.

**Key Additions**:
*   **Agent Installation**: `superclaude install` now deploys 20 specialized agent files to `~/.claude/agents/` [CHANGELOG.md:12-12]().
*   **Integrity Verification**: Implementation of SHA-256 hashes for downloaded `docker-compose` and `mcp-config` files [CHANGELOG.md:13-13]().
*   **Testing Expansion**: 62 new tests for `ParallelExecutor`, `ReflectionEngine`, and `SelfCorrectionEngine`, bringing the total to 136 [CHANGELOG.md:14-14]().
*   **Gap Analysis**: Documentation of critical migration paths for skills and hooks in `KNOWLEDGE.md` [CHANGELOG.md:16-16]().

**Security Fixes**:
*   **Shell Injection Prevention**: Replaced `shell=True` with list-based `subprocess.run` using the user-controlled `$SHELL` environment variable [CHANGELOG.md:19-19]().
*   **Logic Hardening**: Replaced `ConfidenceChecker` stubs with real implementations for codebase search and root cause specificity [CHANGELOG.md:20-20]().

**Sources**: [CHANGELOG.md:10-35]()

### v4.2.0 - AIRIS Gateway & Boundaries (2026-01-18)

Introduced the unified MCP solution and clarified command responsibilities.

*   **AIRIS MCP Gateway**: Optional unified gateway providing 60+ tools with 98% token reduction via HOT/COLD tool management [CHANGELOG.md:38-41]().
*   **Command Boundaries**: Explicit scope definitions and handoff instructions for all 30 slash commands [CHANGELOG.md:43-43]().
*   **New Servers**: Integration of `Airis Agent` and `MindBase` MCP servers [CHANGELOG.md:42-42]().

**Sources**: [CHANGELOG.md:36-53]()

### v4.1.9 - Framework Restoration (2026-01-15)

A critical maintenance release that restored the full framework capabilities.

*   **Restoration**: Complete SuperClaude framework restored from stable commit `d4a17fc` [CHANGELOG.md:56-56]().
*   **Command Expansion**: All 30 slash commands restored with full documentation [CHANGELOG.md:57-57]().
*   **Tavily Integration**: Web search capabilities via Tavily MCP [CHANGELOG.md:60-60]().

**Sources**: [CHANGELOG.md:54-71]()

---

## Architectural Evolution: v3 to v4

The transition from v3 to v4 represented a fundamental shift in how Claude Code interacts with the framework.

```mermaid
graph TD
    subgraph "v3.0 (Persona Model)"
        P["11 Personas"]
        C_v3["15 Commands"]
        M_v3["4 MCP Servers"]
    end

    subgraph "v4.0+ (Agent Model)"
        A["20 Specialized Agents"]
        C_v4["30 Slash Commands"]
        M_v4["8 MCP Servers"]
        PM["PM Agent Meta-Layer"]
    end

    P -->|"Split into"| A
    C_v3 -->|"Expanded to"| C_v4
    M_v3 -->|"Integrated with"| M_v4
    A -->|"Orchestrated by"| PM
```

**Key Structural Changes**:
1.  **Namespace Migration**: Commands moved from root to `/sc:` prefix to avoid user collisions [CHANGELOG.md:117-117]().
2.  **Deployment Logic**: Transitioned from manual file copying to the `superclaude install` CLI command [docs/Development/installation-flow-understanding.md:7-18]().
3.  **Context Loading**: Implementation of the `@import` strategy in `CLAUDE.md` [docs/Development/ARCHITECTURE.md:71-89]().

**Sources**: [CHANGELOG.md:114-138](), [docs/Development/ARCHITECTURE.md:19-44](), [docs/Development/installation-flow-understanding.md:7-45]()

---

## Development Roadmap

The roadmap is divided into five phases, focusing on turning SuperClaude into a self-improving platform.

### Phase 1: Documentation Structure (Completed)
Establish the foundation for systematic development.
*   **Deliverables**: `ARCHITECTURE.md`, `ROADMAP.md`, `TASKS.md` [docs/Development/ROADMAP.md:24-56]().

### Phase 2: PM Agent Integration (In Progress)
Integrating the PM Agent as an always-active meta-layer.
*   **Implementation**: `session_lifecycle.py`, `pdca_engine.py`, and `memory_ops.py` [docs/Development/ROADMAP.md:59-116]().
*   **Goal**: Automated Plan-Do-Check-Act (PDCA) cycles [docs/Development/ARCHITECTURE.md:131-136]().

### Phase 3: Serena MCP Integration (Planned)
Full persistence across sessions.
*   **Capability**: Cross-session context restoration and semantic memory [docs/Development/ROADMAP.md:119-172]().
*   **Logic**: `list_memories()`, `read_memory()`, and `write_memory()` hooks [docs/Development/ARCHITECTURE.md:197-219]().

### Phase 4: Documentation Strategy (Planned)
Systematic knowledge management.
*   **Structure**: Templates for `hypothesis`, `experiment`, `lessons`, and `patterns` [docs/Development/ROADMAP.md:174-215]().
*   **Automation**: 7-day temporary file cleanup and knowledge graph visualization [docs/Development/ROADMAP.md:199-208]().

### Phase 5: Auto-Activation (Research)
Intelligent initialization.
*   **Goal**: PM Agent mode loads automatically at session start without manual command [docs/Development/ROADMAP.md:217-238]().

**Sources**: [docs/Development/ROADMAP.md:1-238](), [docs/Development/PROJECT_STATUS.md:9-18]()

---

## Future: Capability-Driven Architecture (v5.0)

Planned v5.0 changes involve collapsing the complex command set into a simplified, intent-based model.

### Mapping Code Entities to Capabilities

The following diagram bridges the current command implementation (Code Space) to the future capability model (Natural Language Space).

```mermaid
graph LR
    subgraph "Code Entity Space (v4.x)"
        C1["/sc:implement"]
        C2["/sc:analyze"]
        C3["/sc:research"]
        C4["/sc:test"]
        C5["/sc:save"]
    end

    subgraph "Natural Language Space (v5.0)"
        V1["edit"]
        V2["summarize"]
        V3["search"]
        V4["execute"]
        V5["record"]
    end

    C1 -.-> V1
    C2 -.-> V2
    C3 -.-> V3
    C4 -.-> V4
    C5 -.-> V5

    style V1 font-weight:bold
    style V2 font-weight:bold
    style V3 font-weight:bold
    style V4 font-weight:bold
    style V5 font-weight:bold
```

**Architectural Goals for v5.0**:
1.  **Intent Routing**: Claude Code will detect the user's intent and route it to one of 7 canonical capabilities.
2.  **Plugin Collapsing**: The 30 current `.md` command files will be refactored into modular skill plugins.
3.  **Unified Gateway**: Mandatory use of the AIRIS Gateway for all tool orchestration.

**Sources**: [docs/Development/ARCHITECTURE.md:93-148](), [CHANGELOG.md:15-16](), [docs/Development/pm-agent-ideal-workflow.md:300-316]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [KNOWLEDGE.md](KNOWLEDGE.md)
- [PLANNING.md](PLANNING.md)
- [README-ja.md](README-ja.md)
- [README-kr.md](README-kr.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [TASK.md](TASK.md)
- [VERSION](VERSION)
- [docs/capability-mapping-v5.md](docs/capability-mapping-v5.md)
- [docs/mcp/mcp-integration-policy.md](docs/mcp/mcp-integration-policy.md)
- [docs/memory/README.md](docs/memory/README.md)
- [docs/memory/WORKFLOW_METRICS_SCHEMA.md](docs/memory/WORKFLOW_METRICS_SCHEMA.md)
- [docs/memory/pm_context.md](docs/memory/pm_context.md)
- [docs/memory/reflexion.jsonl.example](docs/memory/reflexion.jsonl.example)
- [docs/memory/token_efficiency_validation.md](docs/memory/token_efficiency_validation.md)
- [docs/reference/pm-agent-autonomous-reflection.md](docs/reference/pm-agent-autonomous-reflection.md)
- [docs/research/llm-agent-token-efficiency-2025.md](docs/research/llm-agent-token-efficiency-2025.md)
- [docs/research/reflexion-integration-2025.md](docs/research/reflexion-integration-2025.md)
- [docs/user-guide/memory-system.md](docs/user-guide/memory-system.md)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/superclaude/__init__.py](src/superclaude/__init__.py)
- [src/superclaude/cli/doctor.py](src/superclaude/cli/doctor.py)
- [src/superclaude/cli/install_commands.py](src/superclaude/cli/install_commands.py)
- [src/superclaude/cli/install_mcp.py](src/superclaude/cli/install_mcp.py)
- [src/superclaude/cli/install_skill.py](src/superclaude/cli/install_skill.py)
- [src/superclaude/cli/main.py](src/superclaude/cli/main.py)
- [src/superclaude/execution/__init__.py](src/superclaude/execution/__init__.py)
- [src/superclaude/execution/parallel.py](src/superclaude/execution/parallel.py)
- [src/superclaude/execution/reflection.py](src/superclaude/execution/reflection.py)
- [src/superclaude/execution/self_correction.py](src/superclaude/execution/self_correction.py)
- [src/superclaude/pm_agent/confidence.py](src/superclaude/pm_agent/confidence.py)
- [src/superclaude/pm_agent/reflexion.py](src/superclaude/pm_agent/reflexion.py)
- [src/superclaude/pytest_plugin.py](src/superclaude/pytest_plugin.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/test_cli_install.py](tests/unit/test_cli_install.py)
- [tests/unit/test_confidence.py](tests/unit/test_confidence.py)

</details>



This glossary provides technical definitions for codebase-specific terms, jargon, and domain concepts used throughout the SuperClaude Framework. It is designed to help onboarding engineers navigate the intersection of Natural Language Space (behavioral instructions) and Code Entity Space (Python implementation).

## Core Concepts

### 1. PM Agent
The **Project Management (PM) Agent** is the central orchestration layer of the framework. It enforces systematic workflows through three core quality patterns: `ConfidenceChecker`, `SelfCheckProtocol`, and `ReflexionPattern`. It is implemented as a set of Python classes and exposed to Claude Code via an agent definition file.

*   **Implementation**: [src/superclaude/pm_agent/](src/superclaude/pm_agent/)
*   **Agent Definition**: [src/superclaude/agents/pm-agent.md](src/superclaude/agents/pm-agent.md)()
*   **Key Classes**: `ConfidenceChecker`, `SelfCheckProtocol`, `ReflexionPattern` [src/superclaude/__init__.py:12-14]()

### 2. ConfidenceChecker
A pre-execution assessment mechanism that evaluates the AI's understanding of a task before work begins. It uses a scoring threshold (typically ≥90%) to determine if the agent should proceed, present alternatives, or ask clarifying questions.

*   **Logic**: [src/superclaude/pm_agent/confidence.py]()
*   **Thresholds**: [CLAUDE.md:128-131]()
*   **Usage**: Accessed via the `confidence_checker` pytest fixture [src/superclaude/pytest_plugin.py:118]()

### 3. SelfCheckProtocol
A post-implementation validation framework that requires evidence-based confirmation of task completion. It prevents "hallucinated success" by mandating verification through tests or documentation.

*   **Logic**: [src/superclaude/pm_agent/self_check.py]()
*   **Fixture**: `self_check_protocol` [CLAUDE.md:168-173]()

### 4. ReflexionPattern
A persistent learning system that records errors and successful patterns into `.jsonl` files. It allows the framework to perform "cross-session pattern matching" to prevent recurring mistakes.

*   **Logic**: [src/superclaude/pm_agent/reflexion.py]()
*   **Data Format**: [docs/memory/reflexion.jsonl.example]()
*   **Integration**: Uses HTTP API integration with Mindbase for semantic search [CHANGELOG.md:23]()

### 5. Wave-Checkpoint-Wave
An execution pattern used by the `ParallelExecutor` to maximize speed. It groups independent tasks into "waves," executes them in parallel, and hits a "checkpoint" for dependency resolution before starting the next wave.

*   **Implementation**: [src/superclaude/execution/parallel.py]()
*   **Performance**: 3.5x faster than sequential execution [CLAUDE.md:143]()

---

## Natural Language Space to Code Entity Space

The following diagram bridges the conceptual names used in documentation with the specific entities found in the codebase.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User/Docs)"
        A["/sc:pm command"]
        B["@pm-agent"]
        C["Confidence Check"]
        D["Error Learning"]
    end

    subgraph "Code Entity Space (Source)"
        A1["~/.claude/commands/sc/pm.md"]
        B1["src/superclaude/agents/pm-agent.md"]
        C1["src/superclaude/pm_agent/confidence.py"]
        D1["src/superclaude/pm_agent/reflexion.py"]
        E1["src/superclaude/pytest_plugin.py"]
    end

    A --> A1
    B --> B1
    C --> C1
    C --> E1
    D --> D1
```
**Sources**: [CLAUDE.md:23-52](), [src/superclaude/cli/main.py:26-43](), [src/superclaude/pytest_plugin.py:108-117]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AIRIS Gateway** | A unified MCP solution providing 60+ tools via a single SSE endpoint. | [src/superclaude/cli/install_mcp.py:21-31]() |
| **Behavioral Mode** | A set of instructions that modifies Claude's core persona (e.g., `Token Efficiency`). | [src/superclaude/modes/]() |
| **Doctor** | A CLI diagnostic utility that checks installation health and plugin loading. | [src/superclaude/cli/doctor.py]() |
| **HOT/COLD Tools** | A management strategy in the AIRIS Gateway that reduces token usage by 98%. | [CHANGELOG.md:40]() |
| **Progressive Loading** | A 5-layer context strategy to manage token budgets effectively. | [README.md:175-180]() |
| **Skill** | An installable capability for Claude Code, separate from commands or agents. | [src/superclaude/cli/install_skill.py]() |
| **Slash Command** | A user-invoked shortcut (e.g., `/sc:research`) mapped to a markdown instruction file. | [src/superclaude/commands/]() |
| **UV** | The mandatory Python package manager used for all operations in this repo. | [CLAUDE.md:7-17]() |

---

## Execution Flow

The following diagram illustrates the data flow during a standard `intelligent_execute` cycle within the PM Agent framework.

**Execution Lifecycle Flow**
```mermaid
sequenceDiagram
    participant U as User/Claude
    participant CC as ConfidenceChecker
    participant PE as ParallelExecutor
    participant SC as SelfCheckProtocol
    participant RP as ReflexionPattern

    U->>CC: assess(context)
    alt Confidence < 70%
        CC-->>U: Request Clarification
    else Confidence >= 90%
        CC-->>U: Proceed to Execution
        U->>PE: execute_tasks(task_list)
        PE->>PE: Wave-Checkpoint-Wave
        PE-->>U: Implementation Complete
        U->>SC: validate(evidence)
        SC-->>U: Validation Result
        opt On Failure
            U->>RP: learn_from_error(failure_dict)
        end
    end
```
**Sources**: [src/superclaude/pm_agent/confidence.py](), [src/superclaude/execution/parallel.py](), [src/superclaude/pm_agent/self_check.py](), [src/superclaude/pm_agent/reflexion.py]()

---

## Infrastructure & Distribution

### Dual Distribution System
SuperClaude is distributed as both a Python package (PyPI) and an NPM wrapper.
*   **Python (Core)**: Managed via `pyproject.toml` [pyproject.toml:1-68]().
*   **NPM (Wrapper)**: Managed via `package.json`, which triggers a `postinstall` script to set up the Python environment [package.json:1-6]().

### MCP (Model Context Protocol)
A protocol used to connect Claude Code to external tools and data sources. SuperClaude provides an interactive installer for these servers.
*   **Registry**: [src/superclaude/cli/install_mcp.py:35-98]()
*   **CLI Command**: `superclaude mcp` [src/superclaude/cli/main.py:103-117]()

### Pytest Integration
The framework includes a pytest plugin that is automatically discovered via entry points. It provides custom markers for categorizing AI-related tests.
*   **Entry Point**: `superclaude = "superclaude.pytest_plugin"` [pyproject.toml:67]()
*   **Custom Markers**: `hallucination`, `confidence_check`, `self_check`, `reflexion`, `complexity` [pyproject.toml:108-117]()

**Sources**: [pyproject.toml:1-117](), [package.json:1-53](), [src/superclaude/cli/install_mcp.py:1-100](), [CLAUDE.md:114-125]()