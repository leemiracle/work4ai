<!-- source: DeepWiki mcp.deepwiki.com · repo SuperClaude-Org/SuperClaude_Framework · page 2 Getting Started · fetched 2026-11-19 -->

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

