<!-- source: DeepWiki mcp.deepwiki.com · repo msitarzewski/agency-agents · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)

</details>



This page guides you through installing and using The Agency agents for the first time. It covers the two-step process (conversion and installation), verification, and initial usage across 11 supported AI agent platforms.

For detailed installation options and troubleshooting, see [Installation](#2.1). For information about specific tool integrations and their requirements, see [Tool Integration](#2.2). For a complete list of available agents, see [Agent Catalog](#3).

**Sources:** [README.md:25-71]()

---

## Prerequisites

Before installing The Agency, ensure you have:

| Requirement | Description | Verification |
|------------|-------------|--------------|
| **Bash 3.2+** | Required to run `convert.sh` and `install.sh` | `bash --version` |
| **Repository Clone** | Local copy of the agency-agents repository | `git clone https://github.com/msitarzewski/agency-agents` |
| **At Least One Supported Tool** | One of: Claude Code, GitHub Copilot, Cursor, Windsurf, Aider, Antigravity, Gemini CLI, OpenCode, OpenClaw, Qwen, Kimi | Tool-specific detection varies |

The installation scripts work on Linux, macOS, Windows Git Bash, and WSL [scripts/install.sh:33-34]().

**Sources:** [README.md:25-69](), [scripts/install.sh:33-34]()

---

## Quick Start Workflow

The Agency uses a two-step process: conversion and installation. The conversion step transforms agent definitions into tool-specific formats, and the installation step copies them to the appropriate configuration directories.

### Diagram: Installation Workflow

```mermaid
flowchart TD
    CLONE["git clone agency-agents"]
    CHECK_INT{"integrations/<br/>directory exists?"}
    CONVERT["./scripts/convert.sh"]
    INT_DIR["integrations/<br/>claude-code/<br/>copilot/<br/>antigravity/<br/>gemini-cli/<br/>opencode/<br/>openclaw/<br/>cursor/<br/>aider/<br/>windsurf/<br/>qwen/<br/>kimi/"]
    INSTALL["./scripts/install.sh"]
    DETECT["Tool Detection:<br/>detect_claude_code()<br/>detect_copilot()<br/>detect_antigravity()<br/>..."]
    INTERACTIVE["Interactive UI<br/>checkbox selector"]
    COPY["Copy files:<br/>install_claude_code()<br/>install_copilot()<br/>install_antigravity()<br/>..."]
    DEST["Destination Directories:<br/>~/.claude/agents/<br/>~/.github/agents/<br/>~/.gemini/antigravity/skills/<br/>.opencode/agents/<br/>..."]
    DONE["Agents Ready to Use"]
    
    CLONE --> CHECK_INT
    CHECK_INT -->|No| CONVERT
    CHECK_INT -->|Yes| INSTALL
    CONVERT --> INT_DIR
    INT_DIR --> INSTALL
    INSTALL --> DETECT
    DETECT --> INTERACTIVE
    INTERACTIVE --> COPY
    COPY --> DEST
    DEST --> DONE
```

### Fast Path (Most Users)

```bash
# Step 1: Generate integration files
./scripts/convert.sh

# Step 2: Install (auto-detects your tools)
./scripts/install.sh
```

The installer will scan your system, display an interactive checkbox UI, and let you select which tools to install [scripts/install.sh:156-266]().

**Sources:** [README.md:52-69](), [scripts/install.sh:1-35](), [scripts/install.sh:156-266]()

---

## Understanding the Two-Step Process

### Step 1: Conversion (`convert.sh`)

The `convert.sh` script reads agent definitions from category directories (e.g., `engineering/`, `design/`) and generates tool-specific formats in `integrations/` [scripts/convert.sh:3-7]().

```mermaid
flowchart LR
    SRC["Source Agents:<br/>engineering/*.md<br/>design/*.md<br/>marketing/*.md<br/>sales/*.md<br/>..."]
    CONV["convert.sh"]
    NATIVE["Native Format:<br/>integrations/claude-code/<br/>integrations/copilot/<br/>integrations/opencode/"]
    SKILL["SKILL.md Format:<br/>integrations/antigravity/<br/>integrations/gemini-cli/"]
    WORKSPACE["Workspace Format:<br/>integrations/openclaw/"]
    RULES["Rules Format:<br/>integrations/cursor/"]
    CONSOL["Consolidated Format:<br/>integrations/aider/<br/>integrations/windsurf/"]
    SUBAGENT["SubAgent Format:<br/>integrations/qwen/<br/>integrations/kimi/"]
    
    SRC --> CONV
    CONV --> NATIVE
    CONV --> SKILL
    CONV --> WORKSPACE
    CONV --> RULES
    CONV --> CONSOL
    CONV --> SUBAGENT
```

**When to run conversion:**
- After cloning the repository for the first time.
- After adding or modifying agent definitions.
- Before installing for tools where artifacts are generated locally (e.g., Gemini CLI, OpenClaw).

**Tool-specific conversion:**
```bash
# Convert only for specific tools
./scripts/convert.sh --tool gemini-cli
./scripts/convert.sh --tool openclaw
```

**Sources:** [README.md:53-54](), [scripts/convert.sh:3-29](), [scripts/install.sh:104-110]()

### Step 2: Installation (`install.sh`)

The `install.sh` script copies converted files from `integrations/` to tool-specific configuration directories [scripts/install.sh:5-7]().

**Tool Detection Logic:**

| Tool | Detection Method | Source Code |
|------|------------------|-------------|
| Claude Code | Check for `~/.claude` directory | [scripts/install.sh:141]() |
| GitHub Copilot | Check for `code` command or `~/.github`/`~/.copilot` | [scripts/install.sh:142]() |
| Antigravity | Check for `~/.gemini/antigravity/skills` | [scripts/install.sh:143]() |
| Gemini CLI | Check for `gemini` command or `~/.gemini` | [scripts/install.sh:144]() |
| Cursor | Check for `cursor` command or `~/.cursor` | [scripts/install.sh:145]() |
| OpenCode | Check for `opencode` command or `~/.config/opencode` | [scripts/install.sh:146]() |
| Aider | Check for `aider` command | [scripts/install.sh:147]() |
| OpenClaw | Check for `openclaw` command or `~/.openclaw` | [scripts/install.sh:148]() |
| Windsurf | Check for `windsurf` command or `~/.codeium` | [scripts/install.sh:149]() |
| Qwen | Check for `qwen` command or `~/.qwen` | [scripts/install.sh:150]() |
| Kimi | Check for `kimi` command | [scripts/install.sh:151]() |

**Installation Modes:**

```bash
# Interactive mode (default in terminal)
./scripts/install.sh

# Non-interactive (auto-detect all tools)
./scripts/install.sh --no-interactive

# Specific tool
./scripts/install.sh --tool claude-code
```

**Sources:** [scripts/install.sh:9-31](), [scripts/install.sh:141-152]()

---

## Interactive Installation UI

When run in a terminal without `--tool` or `--no-interactive`, the installer displays a checkbox interface [scripts/install.sh:156-266]():

```
  +------------------------------------------------+
  |   The Agency -- Tool Installer                 |
  +------------------------------------------------+

  System scan:  [*] = detected on this machine

  [x]  1)  [*]  Claude Code     (claude.ai/code)
  [x]  2)  [*]  Copilot         (~/.github + ~/.copilot)
  [x]  3)  [*]  Antigravity     (~/.gemini/antigravity)
  ...
  [x]  7)  [*]  Cursor          (.cursor/rules)
  ...

  [1-11] toggle   [a] all   [n] none   [d] detected
  [Enter] install   [q] quit
```

**Controls:**
- Enter a number (1-11) to toggle that tool.
- Press `a` to select all tools, `n` to deselect all, `d` for detected only.
- Press Enter to proceed with installation.

**Sources:** [scripts/install.sh:156-266]()

---

## User-Scoped vs Project-Scoped Tools

The Agency's installation targets fall into two categories based on where configuration files are stored:

### Diagram: Installation Scopes

```mermaid
flowchart TB
    TOOLS["Supported Tools"]
    
    subgraph USER["User-Scoped (Global)"]
        CLAUDE["Claude Code<br/>~/.claude/agents/"]
        COPILOT["GitHub Copilot<br/>~/.github/agents/<br/>~/.copilot/agents/"]
        ANTI["Antigravity<br/>~/.gemini/antigravity/skills/"]
        GEMINI["Gemini CLI<br/>~/.gemini/extensions/agency-agents/"]
        CLAW["OpenClaw<br/>~/.openclaw/agency-agents/"]
        KIMI["Kimi Code<br/>~/.config/kimi/agents/"]
    end
    
    subgraph PROJECT["Project-Scoped (Per-Repository)"]
        OPENCODE["OpenCode<br/>.opencode/agents/"]
        CURSOR["Cursor<br/>.cursor/rules/"]
        AIDER["Aider<br/>./CONVENTIONS.md"]
        WINDSURF["Windsurf<br/>./.windsurfrules"]
        QWEN["Qwen<br/>.qwen/agents/"]
    end
    
    TOOLS --> USER
    TOOLS --> PROJECT
```

| Scope | Tools | Install Once | Affects |
|-------|-------|--------------|---------|
| **User-Scoped** | Claude Code, Copilot, Antigravity, Gemini CLI, OpenClaw, Kimi, Qwen (User) | Yes, in home directory | All projects globally |
| **Project-Scoped** | OpenCode, Cursor, Aider, Windsurf, Qwen (Project) | Per project | Only current project |

**Sources:** [scripts/install.sh:13-23](), [scripts/convert.sh:13-21]()

---

## First Usage Examples

Once installed, agents are activated differently depending on the tool:

### Claude Code
```text
"Hey Claude, activate Frontend Developer mode and help me build a React component"
```
**Sources:** [README.md:37-38]()

### GitHub Copilot
In VS Code, use the `@` symbol to trigger the agent picker and select an agent (e.g., `@Backend Architect`).
**Sources:** [README.md:63]()

### Cursor
Cursor reads `.mdc` rule files from `.cursor/rules/` automatically. Reference them by name or using `@` tagging in the chat.
**Sources:** [README.md:65](), [scripts/convert.sh:16]()

### Aider / Windsurf
These tools load consolidated rule files (`CONVENTIONS.md` or `.windsurfrules`) from the project root.
**Sources:** [scripts/install.sh:19-20]()

---

## Understanding Agent Categories

The Agency roster is organized into specialized divisions:

```mermaid
flowchart TB
    REPO["agency-agents/"]
    
    ENG["engineering/<br/>29 agents"]
    DESIGN["design/<br/>8 agents"]
    MARKETING["marketing/<br/>30 agents"]
    SALES["sales/<br/>8 agents"]
    GAMEDEV["game-development/<br/>20 agents"]
    FINANCE["finance/<br/>5 agents"]
    SPECIALIZED["specialized/<br/>40+ agents"]
    
    REPO --> ENG
    REPO --> DESIGN
    REPO --> MARKETING
    REPO --> SALES
    REPO --> GAMEDEV
    REPO --> FINANCE
    REPO --> SPECIALIZED
```

**Sources:** [README.md:77-105](), [scripts/install.sh:107-110]()

---

## Next Steps

1. **Browse the catalog** - See [Agent Catalog](#3) for all 150+ agents.
2. **Learn installation details** - See [Installation](#2.1) for advanced options like `--parallel`.
3. **Understand tool-specific integrations** - See [Tool Integration](#2.2) for format specifications.
4. **Explore specialized systems** - See [Specialized Systems](#4) for multi-agent workflows.

**Sources:** [README.md:1-1562]()

---

