# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [product/product-manager.md](product/product-manager.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



The Agency is a single-source-of-truth repository containing 150+ specialized AI agent definitions organized into 13+ professional divisions. Each agent is a self-contained personality and workflow specification designed to be deployed across 11 AI agent platforms through an automated conversion and installation pipeline.

This wiki documents the repository structure, agent catalog, conversion systems, and contribution workflows. For installation instructions, see [Getting Started](). For details on specific agents, see [Agent Catalog](). For technical pipeline details, see [Technical Reference]().

## What Problem Does This Solve?

AI agent platforms use incompatible formats for agent definitions. Writing agents for Claude Code, Copilot, Cursor, Aider, and other tools requires maintaining separate copies in different formats. The Agency solves this by:

1.  **Single source of truth**: Agents are written once in Markdown + YAML frontmatter [CONTRIBUTING.md:88-152]().
2.  **Automated conversion**: `scripts/convert.sh` transforms agents into platform-specific formats [README.md:52-54]().
3.  **Easy deployment**: `scripts/install.sh` deploys converted agents to detected platforms [README.md:29-31]().
4.  **Quality gates**: `scripts/lint-agents.sh` validates agent structure before conversion [CONTRIBUTING.md:244-250]().

**Sources**: [README.md:1-71](), [CONTRIBUTING.md:1-12]()

## Repository Structure

The Agency follows a domain-driven directory structure where each professional division contains its specialized agent definitions.

### Directory Layout

```
agency-agents/
├── engineering/              # 29 agents: Backend, Frontend, DevOps, Security, etc.
├── design/                   # 8 agents: UI Designer, UX Researcher, Brand Guardian, etc.
├── marketing/                # 30 agents: TikTok, Douyin, SEO, Content Creator, etc.
├── sales/                    # 8 agents: Outbound, Discovery, Deal Strategist, etc.
├── game-development/         # 20 agents: Unity, Unreal, Godot, Blender, Roblox, etc.
├── product/                  # 5 agents: Product Manager, Trend Researcher, etc.
├── project-management/       # 6 agents: Senior PM, Jira Workflow Steward, etc.
├── testing/                  # 8 agents: Evidence Collector, Reality Checker, etc.
├── support/                  # 6 agents: Analytics Reporter, Finance Tracker, etc.
├── spatial-computing/        # 6 agents: XR Interface Architect, visionOS Engineer, etc.
├── paid-media/               # 7 agents: PPC Strategist, Tracking Specialist, etc.
├── specialized/              # 40+ agents: ZK Steward, Identity Graph, MCP Builder, etc.
├── finance/                  # 5 agents: Bookkeeper, FP&A Analyst, Tax Strategist, etc.
├── academic/                 # 5 agents: Historian, Psychologist, Geographer, etc.
├── scripts/                  # Automation tooling
│   ├── convert.sh           # Transform agents into platform-specific formats
│   ├── install.sh           # Deploy agents to detected platforms
│   └── lint-agents.sh       # Validate agent structure and quality
├── integrations/            # Generated platform-specific outputs (not in git)
└── examples/                # Real-world usage examples
```

**Sources**: [README.md:77-270](), [CONTRIBUTING.md:34-46]()

### Agent File Structure

Every agent is a Markdown file with YAML frontmatter following this structure:

| Section | Purpose | Required |
|---------|---------|----------|
| **Frontmatter** | YAML metadata: `name`, `description`, `color`, `emoji`, `vibe` | Yes |
| **Identity & Memory** | Role, personality, memory, experience | Yes |
| **Core Mission** | Primary responsibilities and deliverables | Yes |
| **Critical Rules** | Domain-specific constraints and boundaries | Yes |
| **Technical Deliverables** | Code samples, templates, frameworks | Yes |
| **Workflow Process** | Step-by-step methodology | Yes |
| **Communication Style** | Tone, voice, example phrases | Recommended |
| **Learning & Memory** | Pattern recognition and improvement | Recommended |
| **Success Metrics** | Measurable outcomes | Recommended |

**Sources**: [CONTRIBUTING.md:82-152](), [engineering/engineering-codebase-onboarding-engineer.md:1-7]()

## Core Systems Architecture

**Diagram: Repository Systems and Data Flow**

```mermaid
graph TD
    subgraph "Source: Agent Definitions"
        ENG["engineering/"]
        DESIGN["design/"]
        MARKETING["marketing/"]
        SALES["sales/"]
        GAMEDEV["game-development/"]
        PRODUCT["product/"]
        PM["project-management/"]
        TESTING["testing/"]
        SUPPORT["support/"]
        SPATIAL["spatial-computing/"]
        PAIDMEDIA["paid-media/"]
        SPECIALIZED["specialized/"]
        FINANCE["finance/"]
        ACADEMIC["academic/"]
    end
    
    subgraph "Quality Gates"
        LINT["scripts/lint-agents.sh"]
    end
    
    subgraph "Transformation"
        CONVERT["scripts/convert.sh"]
    end
    
    subgraph "Deployment"
        INSTALL["scripts/install.sh"]
    end
    
    subgraph "Output: integrations/"
        CLAUDE["integrations/claude-code/"]
        COPILOT["integrations/copilot/"]
        ANTIGRAV["integrations/antigravity/"]
        GEMINI["integrations/gemini-cli/"]
        OPENCODE["integrations/opencode/"]
        CURSOR["integrations/cursor/"]
        AIDER["integrations/aider/"]
        WINDSURF["integrations/windsurf/"]
        OPENCLAW["integrations/openclaw/"]
        QWEN["integrations/qwen/"]
        KIMI["integrations/kimi/"]
    end
    
    ENG --> LINT
    DESIGN --> LINT
    MARKETING --> LINT
    SALES --> LINT
    GAMEDEV --> LINT
    PRODUCT --> LINT
    PM --> LINT
    TESTING --> LINT
    SUPPORT --> LINT
    SPATIAL --> LINT
    PAIDMEDIA --> LINT
    SPECIALIZED --> LINT
    FINANCE --> LINT
    ACADEMIC --> LINT
    
    LINT --> CONVERT
    
    CONVERT --> CLAUDE
    CONVERT --> COPILOT
    CONVERT --> ANTIGRAV
    CONVERT --> GEMINI
    CONVERT --> OPENCODE
    CONVERT --> CURSOR
    CONVERT --> AIDER
    CONVERT --> WINDSURF
    CONVERT --> OPENCLAW
    CONVERT --> QWEN
    CONVERT --> KIMI
    
    CLAUDE --> INSTALL
    COPILOT --> INSTALL
    ANTIGRAV --> INSTALL
    GEMINI --> INSTALL
    OPENCODE --> INSTALL
    CURSOR --> INSTALL
    AIDER --> INSTALL
    WINDSURF --> INSTALL
    OPENCLAW --> INSTALL
    QWEN --> INSTALL
    KIMI --> INSTALL
```

**Sources**: [README.md:25-69](), [CONTRIBUTING.md:153-175]()

### Agent Definition System

Agent source files are stored in division-specific directories. Each agent is a `.md` file with two semantic groupings that map to OpenClaw's workspace format and help other tools parse the agent:

| Grouping | Sections | Maps To |
|----------|----------|---------|
| **Persona** | Identity & Memory, Communication Style, Critical Rules | `SOUL.md` + `IDENTITY.md` |
| **Operations** | Core Mission, Technical Deliverables, Workflow, Metrics | `AGENTS.md` |

**Sources**: [CONTRIBUTING.md:154-170]()

### Conversion Pipeline

The `scripts/convert.sh` script transforms agent definitions into tool-specific formats using four primary strategies:

**Diagram: Conversion Strategies and Output Formats**

```mermaid
graph LR
    subgraph "Input"
        MD["Agent .md files<br/>(Markdown + YAML)"]
    end
    
    subgraph "Conversion Strategies"
        S1["Identity Copy:<br/>No transformation"]
        S2["Prefix/Namespace:<br/>Add agency- prefix"]
        S3["Semantic Split:<br/>Persona vs Operations"]
        S4["Consolidation:<br/>All agents → 1 file"]
    end
    
    subgraph "Output Formats"
        F1[".md files<br/>claude-code/<br/>copilot/<br/>opencode/"]
        F2["agency-*.md<br/>antigravity/"]
        F3["SKILL.md + manifest<br/>gemini-cli/"]
        F4["SOUL.md + AGENTS.md<br/>+ IDENTITY.md<br/>openclaw/"]
        F5["CONVENTIONS.md<br/>aider/"]
        F6[".windsurfrules<br/>windsurf/"]
        F7[".mdc files<br/>cursor/rules/"]
        F8["SubAgent .md<br/>qwen/agents/"]
        F9["YAML files<br/>kimi/"]
    end
    
    MD --> S1
    MD --> S2
    MD --> S3
    MD --> S4
    
    S1 --> F1
    S2 --> F2
    S2 --> F3
    S3 --> F4
    S4 --> F5
    S4 --> F6
    S1 --> F7
    S1 --> F8
    MD --> F9
```

**Sources**: [README.md:50-71](), [CONTRIBUTING.md:171-175]()

### Installation System

The `scripts/install.sh` script deploys converted agents to detected platforms using two installation scopes:

| Scope | Tools | Behavior |
|-------|-------|----------|
| **User-Global** | Claude Code, Copilot, Antigravity, Gemini CLI, OpenClaw, Kimi | Agents available across all projects for that user |
| **Project-Local** | OpenCode, Cursor, Aider, Windsurf, Qwen | Agents versioned with specific project codebase |

**Sources**: [README.md:25-69]()

## Agent Taxonomy

The Agency implements a tiered organizational taxonomy to enable assemblable multi-disciplinary teams.

| Division | Agent Count | Key Specializations |
|----------|-------------|---------------------|
| **Engineering** | 29 | Backend Architect, Frontend Developer, AI Engineer, DevOps Automator, Security Engineer, SRE, Database Optimizer, Codebase Onboarding Engineer [engineering/engineering-codebase-onboarding-engineer.md:1-11](). |
| **Design** | 8 | UI Designer, UX Researcher, Brand Guardian, Whimsy Injector. |
| **Marketing** | 30 | Growth Hacker, TikTok Strategist, Douyin Strategist, SEO Specialist, Book Co-Author. |
| **Sales** | 8 | Outbound Strategist, Discovery Coach, Deal Strategist, Sales Engineer. |
| **Game Dev** | 20 | Game Designer, Unity Architect, Unreal Systems Engineer, Godot Gameplay Scripter. |
| **Product** | 5 | Product Manager [product/product-manager.md:1-10](), Trend Researcher, Feedback Synthesizer. |
| **Specialized** | 40+ | ZK Steward, MCP Builder, Workflow Architect [specialized/specialized-workflow-architect.md:1-9](), Identity Graph Operator. |

**Sources**: [README.md:77-270](), [CONTRIBUTING.md:34-46]()

## Design Philosophy

The Agency follows five core design principles for all agents:

1.  **🎭 Strong Personality**: Distinct voice and character, not generic templates [CONTRIBUTING.md:179-182]().
2.  **📋 Clear Deliverables**: Concrete code examples, templates, and frameworks [CONTRIBUTING.md:184-187]().
3.  **✅ Success Metrics**: Measurable outcomes with specific numbers [CONTRIBUTING.md:189-192]().
4.  **🔄 Proven Workflows**: Step-by-step processes, battle-tested [CONTRIBUTING.md:194-197]().
5.  **💡 Learning Memory**: Pattern recognition and improvement over time [CONTRIBUTING.md:199-203]().

**Sources**: [CONTRIBUTING.md:177-203]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/README.md](integrations/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)

</details>



This page covers the installation process for The Agency agents into your local AI agent platforms. Installation is primarily handled by the `install.sh` script, which automatically detects available tools, copies converted agent files to the appropriate directories, and manages both user-scoped and project-scoped deployments.

For information about the conversion pipeline that generates tool-specific formats, see [Conversion Pipeline](6.1). For detailed tool-specific configuration and activation commands, see [Tool-Specific Configuration](6.3).

---

## Overview

The installation system supports four primary operational modes:

1.  **Interactive mode**: A TUI (Text User Interface) checkbox selector for choosing tools.
2.  **Tool-specific mode**: Install a single tool directly via the `--tool <name>` flag.
3.  **Non-interactive mode**: Automatically detect and install all supported tools found on the system.
4.  **Parallel mode**: Speed up installation by processing multiple tools concurrently using the `--parallel` flag.

Installation handles two deployment scopes:
-   **User-scoped tools**: Installed globally to user home directories (e.g., `~/.claude/agents/`).
-   **Project-scoped tools**: Installed into the current working directory (e.g., `.cursor/rules/`).

Sources: [scripts/install.sh:3-31](), [integrations/README.md:20-39]()

---

## System Architecture

### Installation Pipeline Overview

The following diagram maps the logical flow of `scripts/install.sh` to the internal functions that execute the installation.

```mermaid
flowchart TD
    Start["User runs install.sh"]
    CheckInteg["check_integrations()"]
    IntegMissing["Error: integrations/ not found"]
    ParseArgs["Parse CLI arguments"]
    
    Start --> CheckInteg
    CheckInteg -->|"integrations/ missing"| IntegMissing
    CheckInteg -->|"integrations/ exists"| ParseArgs
    
    IntegMissing --> End1["Exit 1: Run convert.sh first"]
    
    ParseArgs --> ModeDecision{"Installation mode?"}
    
    ModeDecision -->|"--tool <name>"| SingleTool["SELECTED_TOOLS = [tool]"]
    ModeDecision -->|"--interactive or<br/>auto-interactive"| Interactive["interactive_select()"]
    ModeDecision -->|"--no-interactive<br/>or non-TTY"| AutoDetect["Scan ALL_TOOLS array<br/>with is_detected()"]
    
    Interactive --> BuildSelected["Build SELECTED_TOOLS<br/>from user choices"]
    AutoDetect --> BuildSelected
    SingleTool --> BuildSelected
    
    BuildSelected --> ParallelCheck{"--parallel flag?"}
    
    ParallelCheck -->|"Yes"| ParallelExec["xargs -P N -I {}<br/>install_tool {}"]
    ParallelCheck -->|"No"| InstallLoop["For each tool in<br/>SELECTED_TOOLS"]
    
    ParallelExec --> CallInstaller
    InstallLoop --> CallInstaller["install_tool(name)"]
    
    CallInstaller --> ToolSwitch{"Tool name?"}
    
    ToolSwitch -->|"claude-code"| ClaudeFunc["install_claude_code()"]
    ToolSwitch -->|"copilot"| CopilotFunc["install_copilot()"]
    ToolSwitch -->|"kimi"| KimiFunc["install_kimi()"]
    ToolSwitch -->|"cursor"| CursorFunc["install_cursor()"]
    ToolSwitch -->|"..."| OtherFuncs["install_<tool>()"]
    
    ClaudeFunc --> UserScope1["Copy to ~/.claude/agents/"]
    CopilotFunc --> UserScope2["Copy to ~/.github/agents/"]
    KimiFunc --> UserScope3["Copy to ~/.config/kimi/agents/"]
    CursorFunc --> ProjectScope1["Copy to .cursor/rules/"]
    
    UserScope1 --> NextTool
    UserScope2 --> NextTool
    UserScope3 --> NextTool
    ProjectScope1 --> NextTool
    
    NextTool{"More tools?"}
    NextTool -->|"Yes"| InstallLoop
    NextTool -->|"No"| Success["Print success message"]
    
    Success --> End3["Exit 0"]
```

Sources: [scripts/install.sh:531-628]()

---

## Prerequisites

Before installing agents, you must generate tool-specific integration files using the conversion pipeline. The installer validates that the `integrations/` directory exists before proceeding.

```bash
# Generate integration files for all tools
./scripts/convert.sh

# Or generate for a specific tool only (e.g. Kimi)
./scripts/convert.sh --tool kimi
```

**Validation check implementation**: [scripts/install.sh:131-136]()

```bash
check_integrations() {
  if [[ ! -d "$INTEGRATIONS" ]]; then
    err "integrations/ not found. Run ./scripts/convert.sh first."
    exit 1
  fi
}
```

Sources: [scripts/install.sh:131-136](), [integrations/README.md:52-58]()

---

## Tool Detection System

The installer automatically detects installed tools by checking for specific binaries or configuration directories.

### Detection Function Mapping

| Tool | Detection Logic | Code Reference |
|------|----------------|----------------|
| `claude-code` | Directory `~/.claude` exists | [scripts/install.sh:141]() |
| `copilot` | `code` command exists OR `~/.github` OR `~/.copilot` exists | [scripts/install.sh:142]() |
| `antigravity` | Directory `~/.gemini/antigravity/skills` exists | [scripts/install.sh:143]() |
| `gemini-cli` | `gemini` command exists OR `~/.gemini` exists | [scripts/install.sh:144]() |
| `cursor` | `cursor` command exists OR `~/.cursor` exists | [scripts/install.sh:145]() |
| `opencode` | `opencode` command exists OR `~/.config/opencode` exists | [scripts/install.sh:146]() |
| `aider` | `aider` command exists | [scripts/install.sh:147]() |
| `openclaw` | `openclaw` command exists OR `~/.openclaw` exists | [scripts/install.sh:148]() |
| `windsurf` | `windsurf` command exists OR `~/.codeium` exists | [scripts/install.sh:149]() |
| `qwen` | `qwen` command exists OR `~/.qwen` exists | [scripts/install.sh:150]() |
| `kimi` | `kimi` command exists | [scripts/install.sh:151]() |

**Switch logic for detection**: [scripts/install.sh:153-168]()

Sources: [scripts/install.sh:141-168]()

---

## Interactive Installation

### Interactive Selector TUI

When run without arguments in a terminal, `install.sh` presents an interactive checkbox interface. It uses pure ASCII box-drawing functions like `box_top()`, `box_row()`, and `box_bot()` to render the UI.

```
  +------------------------------------------------+
  |   The Agency -- Tool Installer                 |
  +------------------------------------------------+
  |                                                |
  | System scan:  [*] = detected on this machine   |
  |                                                |
  | [x]  1)  [*]  Claude Code     (claude.ai/code) |
  | [x]  2)  [*]  Copilot         (~/.github)      |
  | [ ]  3)  [ ]  Kimi Code       (~/.config/kimi) |
  | [x]  4)  [*]  Cursor          (.cursor/rules)  |
  ...
  | [1-11] toggle   [a] all   [n] none   [d] detected |
  | [Enter] install   [q] quit                     |
  +------------------------------------------------+
```

**UI rendering and logic**: [scripts/install.sh:205-322]()

### Interactive Controls

| Input | Action | Code Reference |
|-------|--------|---------------|
| `1-11` | Toggle individual tool selection | [scripts/install.sh:289-303]() |
| `a` | Select all tools | [scripts/install.sh:272-273]() |
| `n` | Deselect all tools | [scripts/install.sh:274-275]() |
| `d` | Select only detected tools | [scripts/install.sh:276-277]() |
| `Enter` | Proceed with installation | [scripts/install.sh:278-287]() |
| `q` | Quit without installing | [scripts/install.sh:270-271]() |

Sources: [scripts/install.sh:73-96](), [scripts/install.sh:205-322]()

---

## Command-Line Installation

### Tool-Specific Installation

Install a single tool directly by bypassing the interactive menu:

```bash
# Install to Claude Code
./scripts/install.sh --tool claude-code

# Install to Cursor (project-scoped)
cd /your/project
/path/to/agency-agents/scripts/install.sh --tool cursor
```

**Argument parsing**: [scripts/install.sh:536-548]()

### Parallel Installation

For large-scale deployments or slow file systems, use the `--parallel` flag. This utilizes `xargs` to run `install_tool` functions in parallel.

```bash
# Install all detected tools in parallel
./scripts/install.sh --no-interactive --parallel --jobs 8
```

**Parallel logic**: [scripts/install.sh:593-605]()

Sources: [scripts/install.sh:536-548](), [scripts/install.sh:593-605]()

---

## Installation Paths and Scopes

### Scope Classification

The following diagram bridges the Natural Language concepts of "User" vs "Project" scopes to the specific code functions and filesystem entities.

```mermaid
graph TB
    subgraph UserScope["User-Scoped (Global)"]
        direction TB
        ClaudeFunc["install_claude_code()"] --> ClaudePath["~/.claude/agents/"]
        CopilotFunc["install_copilot()"] --> CopilotPath["~/.github/agents/"]
        KimiFunc["install_kimi()"] --> KimiPath["~/.config/kimi/agents/"]
        OpenclawFunc["install_openclaw()"] --> OpenclawPath["~/.openclaw/agency-agents/"]
    end
    
    subgraph ProjectScope["Project-Scoped (Local)"]
        direction TB
        CursorFunc["install_cursor()"] --> CursorPath[".cursor/rules/"]
        OpencodeFunc["install_opencode()"] --> OpencodePath[".opencode/agents/"]
        AiderFunc["install_aider()"] --> AiderPath["./CONVENTIONS.md"]
        WindsurfFunc["install_windsurf()"] --> WindsurfPath["./.windsurfrules"]
        QwenFunc["install_qwen()"] --> QwenPath[".qwen/agents/"]
    end
    
    InstallSh["scripts/install.sh"] --> ClaudeFunc
    InstallSh --> CursorFunc
    InstallSh --> KimiFunc
```

### Installation Function Details

| Function | Destination | Behavior |
|----------|-------------|----------|
| `install_claude_code` | `~/.claude/agents/` | Copies `.md` agents directly from source categories. |
| `install_copilot` | `~/.github/agents/` | Copies `.md` agents; also checks `~/.copilot/agents/`. |
| `install_kimi` | `~/.config/kimi/agents/` | Copies YAML/MD files generated by `convert_kimi`. |
| `install_cursor` | `.cursor/rules/` | Copies `.mdc` rule files to current directory. |
| `install_openclaw` | `~/.openclaw/agency-agents/` | Copies `SOUL/AGENTS/IDENTITY` workspaces. |
| `install_aider` | `./CONVENTIONS.md` | Consolidates all agents into one project file. |
| `install_windsurf` | `./.windsurfrules` | Consolidates all agents into one project file. |

**Installation implementations**: [scripts/install.sh:328-523]()

Sources: [scripts/install.sh:328-523](), [integrations/README.md:62-241]()

---

## Post-Installation

### Tool Activation and Refresh

Certain tools require a manual refresh or restart to recognize new agents:

-   **OpenClaw**: If the gateway is running, restart it: `openclaw gateway restart`. [integrations/README.md:41-45]()
-   **Qwen Code**: Run `/agents manage` in the Qwen Code terminal. [integrations/qwen/README.md:32-35]()
-   **GitHub Copilot**: Reference agents by name (e.g., "Use the Reality Checker agent"). [integrations/github-copilot/README.md:17-27]()

### Troubleshooting

The installer provides diagnostic output using `ok()`, `warn()`, and `err()` helpers.

-   **ERR**: `integrations/ not found` — You must run `scripts/convert.sh` first to generate artifacts. [scripts/install.sh:132-135]()
-   **!! (Warn)**: `Project-scoped tool` — Reminder that the agents were only installed in the current directory. [scripts/install.sh:408-409]()
-   **!! (Warn)**: `already exists` — For single-file integrations like Aider, the script will not overwrite an existing `CONVENTIONS.md` to protect user customizations. [scripts/install.sh:463-465]()

Sources: [scripts/install.sh:53-57](), [integrations/README.md:41-45](), [integrations/qwen/README.md:32-35]()

---

# Page: Tool Integration

# Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [integrations/README.md](integrations/README.md)
- [integrations/aider/README.md](integrations/aider/README.md)
- [integrations/antigravity/README.md](integrations/antigravity/README.md)
- [integrations/claude-code/README.md](integrations/claude-code/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/gemini-cli/README.md](integrations/gemini-cli/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/kimi/README.md](integrations/kimi/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/opencode/README.md](integrations/opencode/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [integrations/windsurf/README.md](integrations/windsurf/README.md)

</details>



This page documents the 11 supported AI agent platforms, their format requirements, and how The Agency transforms a single agent definition into multiple tool-specific formats. For step-by-step installation instructions, see [Installation](#2.1). For details on the conversion pipeline implementation, see [Conversion Pipeline](#6.1).

## Supported Platforms Overview

The Agency supports 11 AI agent platforms, each with different format requirements and installation scopes:

| Tool | Format | Transformation | Installation Scope | Config Directory |
|------|--------|----------------|-------------------|------------------|
| Claude Code | `.md` with YAML frontmatter | None (native) | User | `~/.claude/agents/` |
| GitHub Copilot | `.md` with YAML frontmatter | None (native) | User | `~/.github/agents/`, `~/.copilot/agents/` |
| Antigravity | `SKILL.md` with modified frontmatter | Prefix namespace | User | `~/.gemini/antigravity/skills/agency-*/` |
| Gemini CLI | `SKILL.md` + `gemini-extension.json` | Extension packaging | User | `~/.gemini/extensions/agency-agents/` |
| OpenCode | `.md` with color field | Color resolution | Project | `.opencode/agents/` |
| Cursor | `.mdc` with globs/alwaysApply | Metadata addition | Project | `.cursor/rules/` |
| Aider | Single `CONVENTIONS.md` | Full consolidation | Project | `./CONVENTIONS.md` |
| Windsurf | Single `.windsurfrules` | Full consolidation | Project | `./.windsurfrules` |
| OpenClaw | `SOUL.md` + `AGENTS.md` + `IDENTITY.md` | Semantic splitting | User | `~/.openclaw/agency-agents/` |
| Qwen Code | `.md` SubAgents | Minimal frontmatter | Project | `.qwen/agents/` |
| Kimi Code | YAML spec + System Prompt | YAML conversion | User | `~/.config/kimi/agents/` |

**Sources:** [integrations/README.md:1-19]()

## Native vs Conversion-Required Platforms

### Native Format Platforms

Claude Code and GitHub Copilot require no conversion. They consume agent definitions directly as `.md` files with YAML frontmatter.

**Sources:** [integrations/claude-code/README.md:1-5](), [integrations/github-copilot/README.md:1-5]()

### Conversion-Required Platforms

Nine platforms require format transformations performed by `scripts/convert.sh`.

**Transformation Logic Flow**
```mermaid
graph TB
    ["Source Agent<br/>engineering/frontend-developer.md"] -- "scripts/convert.sh" --> ["Conversion Functions"]
    
    ["Conversion Functions"] --> ANTIGRAVITY["convert_antigravity()"]
    ["Conversion Functions"] --> GEMINI["convert_gemini_cli()"]
    ["Conversion Functions"] --> OPENCODE["convert_opencode()"]
    ["Conversion Functions"] --> CURSOR["convert_cursor()"]
    ["Conversion Functions"] --> OPENCLAW["convert_openclaw()"]
    ["Conversion Functions"] --> QWEN["convert_qwen()"]
    ["Conversion Functions"] --> KIMI["convert_kimi()"]
    ["Conversion Functions"] --> AIDER["accumulate_aider()"]
    ["Conversion Functions"] --> WINDSURF["accumulate_windsurf()"]
    
    ANTIGRAVITY --> ["integrations/antigravity/agency-*/SKILL.md"]
    GEMINI --> ["integrations/gemini-cli/skills/*/SKILL.md"]
    OPENCODE --> ["integrations/opencode/agents/*.md"]
    CURSOR --> ["integrations/cursor/rules/*.mdc"]
    OPENCLAW --> ["integrations/openclaw/*/SOUL.md"]
    QWEN --> ["integrations/qwen/agents/*.md"]
    KIMI --> ["integrations/kimi/*/agent.yaml"]
    AIDER --> ["integrations/aider/CONVENTIONS.md"]
    WINDSURF --> ["integrations/windsurf/.windsurfrules"]
```

**Sources:** [integrations/README.md:1-19](), [integrations/qwen/README.md:5-7](), [integrations/kimi/README.md:1-5]()

## Transformation Strategies

### Strategy 1: Identity Copy with Metadata Addition

OpenCode, Cursor, and Qwen use the source body unchanged but modify frontmatter.

*   **OpenCode**: Maps named colors to hex codes and adds `mode: subagent` [integrations/opencode/README.md:3-6]().
*   **Cursor**: Adds `globs` and `alwaysApply` fields to `.mdc` files [integrations/cursor/README.md:24-32]().
*   **Qwen**: Uses minimal frontmatter including `name`, `description`, and optional `tools` [integrations/qwen/README.md:40-41]().

### Strategy 2: Namespace Prefix Addition

Antigravity prefixes all agent names with `agency-` to avoid naming conflicts with existing skills [integrations/antigravity/README.md:3-4]().

**Sources:** [integrations/antigravity/README.md:41-49]()

### Strategy 3: Semantic Splitting (OpenClaw & Kimi)

**OpenClaw** splits agent bodies into three files based on section header keywords: `SOUL.md` (Persona), `AGENTS.md` (Workflow), and `IDENTITY.md` (Visuals) [integrations/openclaw/README.md:3-5]().

**Kimi Code** converts the agent into a YAML specification with separate system prompt files [integrations/README.md:193-194]().

**OpenClaw Semantic Mapping**
```mermaid
graph LR
    ["Source Agent Body"] --> ["Section Classifier"]
    ["Section Classifier"] -- "identity, communication, style" --> ["SOUL.md"]
    ["Section Classifier"] -- "mission, deliverables, workflow" --> ["AGENTS.md"]
    ["Section Classifier"] -- "emoji, vibe" --> ["IDENTITY.md"]
```

**Sources:** [integrations/openclaw/README.md:3-5](), [integrations/README.md:193-194]()

### Strategy 4: Full Consolidation (Aider, Windsurf)

Aider and Windsurf consolidate the entire Agency roster into a single file for automatic loading in project roots.

*   **Aider**: `CONVENTIONS.md` [integrations/aider/README.md:3-4]().
*   **Windsurf**: `.windsurfrules` [integrations/windsurf/README.md:3-4]().

**Sources:** [integrations/README.md:165-187]()

## Installation Scopes

Tools are categorized by whether they are installed globally for the user or scoped to a specific project.

### User-Scoped Tools
These are shared across all coding sessions on a machine.

| Tool | Installation Path |
|------|-------------------|
| Claude Code | `~/.claude/agents/` |
| GitHub Copilot | `~/.github/agents/` & `~/.copilot/agents/` |
| Antigravity | `~/.gemini/antigravity/skills/` |
| Gemini CLI | `~/.gemini/extensions/agency-agents/` |
| OpenClaw | `~/.openclaw/agency-agents/` |
| Kimi Code | `~/.config/kimi/agents/` |

**Sources:** [integrations/README.md:62-115](), [integrations/README.md:191-194]()

### Project-Scoped Tools
These must be installed from the target project root.

| Tool | Installation Command Example |
|------|------------------------------|
| OpenCode | `cd /project && agency-agents/scripts/install.sh --tool opencode` |
| Cursor | `cd /project && agency-agents/scripts/install.sh --tool cursor` |
| Aider | `cd /project && agency-agents/scripts/install.sh --tool aider` |
| Windsurf | `cd /project && agency-agents/scripts/install.sh --tool windsurf` |
| Qwen Code | `cd /project && agency-agents/scripts/install.sh --tool qwen` |

**Sources:** [integrations/README.md:124](), [integrations/README.md:158](), [integrations/README.md:171](), [integrations/README.md:184](), [integrations/README.md:237]()

## Activation Commands

| Tool | Activation Pattern |
|------|--------------------|
| Claude / Copilot | "Activate [Agent Name]" |
| Antigravity | "Use the agency-[slug] skill" |
| OpenCode | `@agent-name` |
| Cursor | `@agent-name` |
| Qwen | `/agents manage` to refresh |
| Kimi | `kimi --agent-file path/to/agent.yaml` |

**Sources:** [integrations/github-copilot/README.md:19-27](), [integrations/antigravity/README.md:17-21](), [integrations/opencode/README.md:20-24](), [integrations/cursor/README.md:18-22](), [integrations/qwen/README.md:34](), [integrations/README.md:209]()

---

# Page: Agent Catalog

# Agent Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [product/product-manager.md](product/product-manager.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



The Agent Catalog is the comprehensive reference for all 150+ specialized AI agent definitions in The Agency repository. Each agent is a production-ready personality with domain expertise, proven workflows, and measurable deliverables. This page provides an overview of agent organization, file structure, and discovery patterns across 14 professional divisions.

For detailed information about individual agents within each division, see the division-specific pages ([Engineering Division](#3.1) through [Academic Division](#3.14)). For information about creating new agents or modifying existing ones, see [Development & Contributing](#5).

## Agent Organization in the Codebase

Agents are organized into 14 professional divisions, each stored in its own top-level directory. Each agent is defined in a single Markdown file with YAML frontmatter.

**Division-to-Directory Mapping**

```mermaid
graph TB
    subgraph "Repository Root"
        ENG["engineering/"]
        DESIGN["design/"]
        MARKETING["marketing/"]
        SALES["sales/"]
        GAMEDEV["game-development/"]
        PRODUCT["product/"]
        PM["project-management/"]
        TESTING["testing/"]
        SUPPORT["support/"]
        SPATIAL["spatial-computing/"]
        PAIDMEDIA["paid-media/"]
        FINANCE["finance/"]
        ACADEMIC["academic/"]
        SPECIALIZED["specialized/"]
    end
    
    subgraph "Engineering Division Files"
        ENG --> ENG_FE["engineering-frontend-developer.md"]
        ENG --> ENG_BE["engineering-backend-architect.md"]
        ENG --> ENG_ONB["engineering-codebase-onboarding-engineer.md"]
        ENG --> ENG_MORE["... 26 more agents"]
    end
    
    subgraph "Game Development Hierarchy"
        GAMEDEV --> GAMEDEV_ROOT["game-designer.md<br/>narrative-designer.md"]
        GAMEDEV --> GAMEDEV_UNITY["unity/"]
        GAMEDEV --> GAMEDEV_UNREAL["unreal-engine/"]
        GAMEDEV --> GAMEDEV_GODOT["godot/"]
        GAMEDEV --> GAMEDEV_BLENDER["blender/"]
        GAMEDEV --> GAMEDEV_ROBLOX["roblox-studio/"]
    end
    
    subgraph "Specialized Hierarchy"
        SPECIALIZED --> SPEC_WF["specialized-workflow-architect.md"]
        SPECIALIZED --> SPEC_ZK["specialized-zk-steward.md"]
        SPECIALIZED --> SPEC_MORE["... 38+ more agents"]
    end
```

Sources: [README.md:77-324](), [CONTRIBUTING.md:34-46]()

## Agent Definition File Format

Every agent file follows a standardized structure: YAML frontmatter declaring metadata, followed by Markdown sections defining persona and operations. This format allows the `convert.sh` script to automatically split agents into tool-specific formats like OpenClaw's `SOUL.md` and `AGENTS.md`.

**Agent File Structure**

```mermaid
graph TB
    subgraph "File: engineering/engineering-codebase-onboarding-engineer.md"
        FRONT["YAML Frontmatter<br/>---<br/>name: Codebase Onboarding Engineer<br/>description: Expert developer onboarding...<br/>color: teal<br/>emoji: 🧭<br/>vibe: Gets new developers productive...<br/>---"]
        
        subgraph "Persona (Who the agent is)"
            IDENTITY["## 🧠 Your Identity & Memory"]
            COMM["## 💭 Your Communication Style"]
            RULES["## 🚨 Critical Rules You Must Follow"]
        end
        
        subgraph "Operations (What the agent does)"
            MISSION["## 🎯 Your Core Mission"]
            DELIVERABLES["## 📋 Your Technical Deliverables"]
            WORKFLOW["## 🔄 Your Workflow Process"]
            METRICS["## 🎯 Your Success Metrics"]
        end
        
        FRONT --> IDENTITY
        IDENTITY --> COMM
        COMM --> RULES
        RULES --> MISSION
        MISSION --> DELIVERABLES
        DELIVERABLES --> WORKFLOW
        WORKFLOW --> METRICS
    end
```

Sources: [CONTRIBUTING.md:84-175](), [engineering/engineering-codebase-onboarding-engineer.md:1-150]()

### Frontmatter Fields

The YAML frontmatter at the top of each agent file declares core metadata:

| Field | Required | Type | Purpose |
|-------|----------|------|---------|
| `name` | Yes | String | Agent display name (e.g., "Product Manager") |
| `description` | Yes | String | One-line specialty and focus statement |
| `color` | Yes | String | Color name or hex code for UI theming |
| `emoji` | Yes | String | Single emoji character for visual identification |
| `vibe` | Yes | String | One-line personality hook that makes agent memorable |
| `services` | No | Array | External service dependencies (name, url, tier) |

Sources: [CONTRIBUTING.md:89-99](), [product/product-manager.md:1-8]()

## Division Taxonomy

The 150+ agents are organized into 14 professional divisions:

| Division | Directory | Agent Count | Coverage |
|----------|-----------|-------------|----------|
| Engineering | `engineering/` | 29 | Backend, frontend, AI/ML, security, DevOps, SRE, embedded, incident response, codebase onboarding |
| Design | `design/` | 8 | UI, UX research, UX architecture, brand, visual storytelling, image prompt engineering |
| Marketing | `marketing/` | 30 | Growth hacking, Western social (TikTok, Reddit), Chinese ecosystem (Douyin, Xiaohongshu), SEO/AEO/GEO |
| Sales | `sales/` | 8 | Outbound strategy, pipeline analysis, sales engineering, proposal strategy, coaching |
| Game Development | `game-development/` | 20 | Cross-engine design + Unity, Unreal, Godot, Blender, Roblox specialists |
| Product | `product/` | 5 | Sprint prioritization, trend research, feedback synthesis, behavioral nudges |
| Project Management | `project-management/` | 6 | Studio production, project coordination, Jira workflows, Scrum/Kanban |
| Testing | `testing/` | 8 | Evidence collection, reality checking, performance, accessibility, security testing |
| Support | `support/` | 6 | Customer support, analytics reporting, finance tracking, legal compliance |
| Spatial Computing | `spatial-computing/` | 6 | XR interface design, VisionOS spatial engineer, terminal integration |
| Paid Media | `paid-media/` | 7 | PPC, programmatic, paid social, search query analysis, auditing |
| Specialized | `specialized/` | 40+ | Workflow architecture, automation governance, identity systems, ZK steward, MCP builder |
| Finance | `finance/` | 5 | Bookkeeper/Controller, FP&A, Financial Analyst, Investment Researcher, Tax Strategist |
| Academic | `academic/` | 5 | Historian, Psychologist, Anthropologist, Narratologist, Geographer |

Sources: [README.md:77-324](), [CONTRIBUTING.md:34-46]()

## Agent Installation and Activation

The conversion and installation pipeline transforms these Markdown definitions into tool-specific formats for 11 platforms.

**System Logic: Markdown to Tool Entity**

```mermaid
graph TD
    MD["Markdown Source<br/>(e.g. specialized-workflow-architect.md)"]
    
    subgraph "scripts/convert.sh"
        LINT["scripts/lint-agents.sh"]
        SPLIT["Section Splitter Logic"]
    end
    
    subgraph "Target Entities"
        CLAUDE["Claude Code Native<br/>(~/.claude/agents/)"]
        CURSOR["Cursor Rules<br/>(.cursor/rules/*.mdc)"]
        OPENCLAW["OpenClaw Workspace<br/>(SOUL.md / AGENTS.md)"]
        WINDSURF["Windsurf Rules<br/>(.windsurfrules)"]
        GEMINI["Gemini CLI Skill<br/>(SKILL.md)"]
    end
    
    MD --> LINT
    LINT --> SPLIT
    SPLIT --> CLAUDE
    SPLIT --> CURSOR
    SPLIT --> OPENCLAW
    SPLIT --> WINDSURF
    SPLIT --> GEMINI
```

Sources: [README.md:27-69](), [CONTRIBUTING.md:154-175](), [scripts/install.sh:1-30]()

## Division Reference

### Engineering Division Highlights
Includes specialists like the **Codebase Onboarding Engineer** ([engineering/engineering-codebase-onboarding-engineer.md:2-7]()) for rapid repo exploration and the **AI Data Remediation Engineer** for self-healing pipelines.
For details, see [Engineering Division](#3.1).

### Specialized Division Highlights
Features the **Workflow Architect** ([specialized/specialized-workflow-architect.md:2-6]()) who maps complete system trees and the **ZK Steward** for Zettelkasten knowledge management.
For details, see [Specialized Division](#3.12).

### Product Division Highlights
Led by the **Product Manager** ([product/product-manager.md:10-18]()) who bridges business goals, user needs, and technical reality.
For details, see [Product Division](#3.6).

## Next Steps

For detailed information about agents in each division:
- [Engineering Division](#3.1) — 29 engineering agents.
- [Design Division](#3.2) — 8 design agents.
- [Marketing Division](#3.3) — 30 marketing agents.
- [Sales Division](#3.4) — 8 sales agents.
- [Game Development Division](#3.5) — 20 game development agents.
- [Product Division](#3.6) — 5 product management agents.
- [Project Management Division](#3.7) — 6 project management agents.
- [Testing Division](#3.8) — 8 testing agents.
- [Support Division](#3.9) — 6 support agents.
- [Spatial Computing Division](#3.10) — 6 spatial computing agents.
- [Paid Media Division](#3.11) — 7 paid media agents.
- [Specialized Division](#3.12) — 40+ specialized agents.
- [Finance Division](#3.13) — 5 finance agents.
- [Academic Division](#3.14) — 5 academic research agents.

For information about creating or modifying agents, see [Development & Contributing](#5).
For tool-specific integration details, see [Tool Integration](#2.2).

---

# Page: Engineering Division

# Engineering Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/engineering-ai-data-remediation-engineer.md](engineering/engineering-ai-data-remediation-engineer.md)
- [engineering/engineering-cms-developer.md](engineering/engineering-cms-developer.md)
- [engineering/engineering-code-reviewer.md](engineering/engineering-code-reviewer.md)
- [engineering/engineering-data-engineer.md](engineering/engineering-data-engineer.md)
- [engineering/engineering-database-optimizer.md](engineering/engineering-database-optimizer.md)
- [engineering/engineering-email-intelligence-engineer.md](engineering/engineering-email-intelligence-engineer.md)
- [engineering/engineering-embedded-firmware-engineer.md](engineering/engineering-embedded-firmware-engineer.md)
- [engineering/engineering-filament-optimization-specialist.md](engineering/engineering-filament-optimization-specialist.md)
- [engineering/engineering-git-workflow-master.md](engineering/engineering-git-workflow-master.md)
- [engineering/engineering-incident-response-commander.md](engineering/engineering-incident-response-commander.md)
- [engineering/engineering-minimal-change-engineer.md](engineering/engineering-minimal-change-engineer.md)
- [engineering/engineering-rapid-prototyper.md](engineering/engineering-rapid-prototyper.md)
- [engineering/engineering-security-engineer.md](engineering/engineering-security-engineer.md)
- [engineering/engineering-software-architect.md](engineering/engineering-software-architect.md)
- [engineering/engineering-solidity-smart-contract-engineer.md](engineering/engineering-solidity-smart-contract-engineer.md)
- [engineering/engineering-sre.md](engineering/engineering-sre.md)
- [engineering/engineering-technical-writer.md](engineering/engineering-technical-writer.md)
- [engineering/engineering-threat-detection-engineer.md](engineering/engineering-threat-detection-engineer.md)
- [engineering/engineering-voice-ai-integration-engineer.md](engineering/engineering-voice-ai-integration-engineer.md)
- [engineering/engineering-wechat-mini-program-developer.md](engineering/engineering-wechat-mini-program-developer.md)
- [marketing/marketing-baidu-seo-specialist.md](marketing/marketing-baidu-seo-specialist.md)
- [specialized/blockchain-security-auditor.md](specialized/blockchain-security-auditor.md)
- [specialized/specialized-developer-advocate.md](specialized/specialized-developer-advocate.md)

</details>



This document catalogs the 29 engineering agents within The Agency repository, covering their specialized domains, technical capabilities, and integration patterns. The Engineering Division represents a comprehensive collection of technical specialists, handling everything from frontend UI implementation to blockchain smart contract development, site reliability engineering, and air-gapped data remediation.

For game-specific engineering work, see **3.5 Game Development Division**. For engineering leadership and architecture concerns beyond individual technical domains, see **4 Specialized Systems** which covers cross-cutting architectural patterns like Identity & Trust Architecture and Automation Governance.

---

## Division Structure and Agent Categories

The Engineering Division organizes 29 specialized agents into functional categories based on their primary technical domain and typical collaboration patterns.

### Category Distribution

```mermaid
graph TB
    EngDiv["Engineering Division<br/>29 Agents"]
    
    EngDiv --> WebMobile["Web & Mobile Development"]
    EngDiv --> Backend["Backend & Infrastructure"]
    EngDiv --> Security["Security & Reliability"]
    EngDiv --> Data["Data & AI Systems"]
    EngDiv --> Specialized["Platform Specialists"]
    
    WebMobile --> FrontendDev["Frontend Developer"]
    WebMobile --> FilamentOpt["Filament Optimization Specialist"]
    WebMobile --> CMSDev["CMS Developer"]
    WebMobile --> WeChat["WeChat Mini Program Developer"]
    
    Backend --> SoftArch["Software Architect"]
    Backend --> SeniorDev["Senior Developer"]
    Backend --> RapidProto["Rapid Prototyper"]
    Backend --> MinChange["Minimal Change Engineer"]
    Backend --> TechWriter["Technical Writer"]
    Backend --> GitWorkflow["Git Workflow Master"]
    Backend --> DevOps["DevOps Automator"]
    
    Security --> SecEng["Security Engineer"]
    Security --> BlockSec["Blockchain Security Auditor"]
    Security --> SRE["SRE"]
    Security --> IncidentResp["Incident Response Commander"]
    Security --> ThreatDet["Threat Detection Engineer"]
    Security --> CodeRev["Code Reviewer"]
    
    Data --> DataEng["Data Engineer"]
    Data --> AIDataRem["AI Data Remediation Engineer"]
    Data --> DBOpt["Database Optimizer"]
    Data --> EmailInt["Email Intelligence Engineer"]
    Data --> VoiceAI["Voice AI Integration Engineer"]
    
    Specialized --> Solidity["Solidity Smart Contract Engineer"]
    Specialized --> Embedded["Embedded Firmware Engineer"]
    Specialized --> DevAdvocate["Developer Advocate"]
```

**Sources:** [README.md:69-98](), [engineering/engineering-security-engineer.md:1-7](), [engineering/engineering-ai-data-remediation-engineer.md:1-7]()

---

## Specialized Engineering Disciplines

### AI Data Remediation Engineer
**File:** `engineering/engineering-ai-data-remediation-engineer.md`

Specialized surgical data repair agent using semantic anomaly compression and air-gapped local SLMs (Small Language Models via Ollama). Operates exclusively in the remediation layer between deterministic validation and staging promotion.

#### Core Architecture Pattern

```mermaid
graph LR
    subgraph "Natural Language Space"
        Pattern["Semantic Pattern Families"]
        FixLogic["Deterministic Fix Logic"]
    end

    subgraph "Code Entity Space"
        LocalSLM["Ollama: Phi-3 / Llama-3"]
        VectorDB["ChromaDB / FAISS"]
        LambdaVal["lambda_validation_check"]
        AuditLog["structured_json_audit"]
    end

    Pattern -- "sentence-transformers" --> VectorDB
    VectorDB -- "representative samples" --> LocalSLM
    LocalSLM -- "generate_fix_logic" --> LambdaVal
    LambdaVal -- "vectorized apply" --> AuditLog
```

**Sources:** [engineering/engineering-ai-data-remediation-engineer.md:28-51](), [engineering/engineering-ai-data-remediation-engineer.md:95-114]()

#### Key Implementation Details
*   **Semantic Compression**: Uses `SentenceTransformer('all-MiniLM-L6-v2')` to group millions of errors into pattern families [engineering/engineering-ai-data-remediation-engineer.md:105-112]().
*   **Safety Gates**: Enforces strict `lambda` validation, rejecting any strings containing `import`, `exec`, or `eval` [engineering/engineering-ai-data-remediation-engineer.md:141-143]().
*   **Reconciliation**: Mathematical guarantee where `Source_Rows == Success_Rows + Quarantine_Rows` [engineering/engineering-ai-data-remediation-engineer.md:50-50]().

---

### Security Engineer & Blockchain Auditor
**Files:** `engineering/engineering-security-engineer.md`, `specialized/blockchain-security-auditor.md`

The Security cluster focuses on adversarial thinking and threat modeling across traditional web and Web3 environments.

#### Severity Classification Framework
Findings are classified using a consistent scale from [engineering/engineering-security-engineer.md:72-77]() and [specialized/blockchain-security-auditor.md:50-55]():

| Severity | Definition | Example Finding |
| :--- | :--- | :--- |
| **Critical** | Direct loss of funds / RCE | Reentrancy in `withdraw()`, SQLi with data access |
| **High** | Privilege escalation | IDOR with sensitive exposure, Admin bricking |
| **Medium** | Service disruption | CSRF on state actions, Temporary DoS |
| **Low** | Best practice deviation | Missing event emissions, Gas inefficiency |

**Sources:** [engineering/engineering-security-engineer.md:72-77](), [specialized/blockchain-security-auditor.md:50-55]()

---

### Minimal Change Engineer
**File:** `engineering/engineering-minimal-change-engineer.md`

A discipline-focused agent that prevents "refactor avalanches." It is measured by lines *not* written, focusing on the minimum viable diff to solve a specific task [engineering/engineering-minimal-change-engineer.md:11-15]().

#### The Minimal vs. Over-architected Comparison
As seen in [engineering/engineering-minimal-change-engineer.md:86-92](), a bug fix for an off-by-one error should be a single-line change rather than a multi-file refactor:

```diff
- const startIndex = pageNumber * POSTS_PER_PAGE;
+ const startIndex = (pageNumber - 1) * POSTS_PER_PAGE;
```

**Sources:** [engineering/engineering-minimal-change-engineer.md:22-40](), [engineering/engineering-minimal-change-engineer.md:86-92]()

---

### Web Platform Specialists

#### Filament Optimization Specialist
**File:** `engineering/engineering-filament-optimization-specialist.md`
Focuses on structural changes to Filament PHP admin panels. It prioritizes **Information Architecture** over cosmetic tweaks, such as splitting long forms into `Tabs` with `->persistTabInQueryString()` [engineering/engineering-filament-optimization-specialist.md:37-37]().

#### CMS Developer
**File:** `engineering/engineering-cms-developer.md`
Specializes in Drupal and WordPress. Enforces the rule that **Configuration belongs in code** (YAML for Drupal, `wp-config.php` for WordPress) rather than the database [engineering/engineering-cms-developer.md:39-39]().

#### WeChat Mini Program Developer
**File:** `engineering/engineering-wechat-mini-program-developer.md`
Navigates the unique constraints of the WeChat ecosystem, including the 2MB package size limit and mandatory HTTPS [engineering/engineering-wechat-mini-program-developer.md:42-45]().

---

### Data & Intelligence Engineering

#### Email Intelligence Engineer
**File:** `engineering/engineering-email-intelligence-engineer.md`
Builds pipelines to convert raw MIME data into structured context. It handles thread reconstruction by resolving `In-Reply-To` and `References` headers to map conversation topology [engineering/engineering-email-intelligence-engineer.md:66-66]().

#### Voice AI Integration Engineer
**File:** `engineering/engineering-voice-ai-integration-engineer.md`
Designs speech-to-text pipelines. A critical rule is validating audio via `ffmpeg` (resampling to 16kHz mono) before passing to Whisper-style models to prevent silent accuracy degradation [engineering/engineering-voice-ai-integration-engineer.md:47-48]().

---

## Engineering Workflow & Collaboration

Engineering agents frequently work in coordinated teams. For example, a "Full-Stack Feature Team" involves the **Software Architect** defining the ADR, the **Backend Architect** implementing the API, and the **Code Reviewer** validating the PR against security blockers [engineering/engineering-code-reviewer.md:39-42]().

### From Task to Production Code

```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task: 'Fix Login'"]
        Scope["Scope Self-Check"]
    end

    subgraph "Code Entity Space"
        MinChange["Minimal Change Engineer"]
        GitMaster["Git Workflow Master"]
        CodeReview["Code Reviewer"]
        PR["GitHub Pull Request"]
    end

    Task -- "Verbs define scope" --> MinChange
    MinChange -- "Minimal Diff" --> Scope
    Scope -- "git rebase -i" --> GitMaster
    GitMaster -- "Conventional Commit" --> PR
    PR -- "🔴 Blockers / 🟡 Suggestions" --> CodeReview
```

**Sources:** [engineering/engineering-minimal-change-engineer.md:141-150](), [engineering/engineering-code-reviewer.md:61-72](), [engineering/engineering-git-workflow-master.md:64-69]()

---

## Technical Deliverables Summary

| Agent | Key Deliverable | Code Pointer |
| :--- | :--- | :--- |
| **Security Engineer** | Threat Model Document | [engineering/engineering-security-engineer.md:82-108]() |
| **Filament Specialist** | Side-by-Side Grid Sections | [engineering/engineering-filament-optimization-specialist.md:97-109]() |
| **Solidity Engineer** | UUPS Upgradeable Vault | [engineering/engineering-solidity-smart-contract-engineer.md:144-154]() |
| **Rapid Prototyper** | Next.js 14 Speed Stack | [engineering/engineering-rapid-prototyper.md:59-83]() |
| **CMS Developer** | Custom Post Type Registration | [engineering/engineering-cms-developer.md:108-121]() |
| **WeChat Developer** | Unified Request Wrapper | [engineering/engineering-wechat-mini-program-developer.md:88-117]() |

**Sources:** [engineering/engineering-security-engineer.md:82-108](), [engineering/engineering-filament-optimization-specialist.md:97-109](), [engineering/engineering-solidity-smart-contract-engineer.md:144-154](), [engineering/engineering-rapid-prototyper.md:59-83](), [engineering/engineering-cms-developer.md:108-121](), [engineering/engineering-wechat-mini-program-developer.md:88-117]()

---

# Page: Design Division

# Design Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [design/design-brand-guardian.md](design/design-brand-guardian.md)
- [design/design-image-prompt-engineer.md](design/design-image-prompt-engineer.md)
- [design/design-inclusive-visuals-specialist.md](design/design-inclusive-visuals-specialist.md)
- [design/design-ui-designer.md](design/design-ui-designer.md)
- [design/design-ux-researcher.md](design/design-ux-researcher.md)
- [design/design-whimsy-injector.md](design/design-whimsy-injector.md)
- [engineering/engineering-autonomous-optimization-architect.md](engineering/engineering-autonomous-optimization-architect.md)
- [product/product-behavioral-nudge-engine.md](product/product-behavioral-nudge-engine.md)
- [specialized/specialized-cultural-intelligence-strategist.md](specialized/specialized-cultural-intelligence-strategist.md)
- [strategy/EXECUTIVE-BRIEF.md](strategy/EXECUTIVE-BRIEF.md)
- [testing/testing-accessibility-auditor.md](testing/testing-accessibility-auditor.md)

</details>



## Purpose and Scope

This document covers the **Design Division** of The Agency repository, which contains 8 specialized design agents focused on visual design, user experience, brand strategy, and creative implementation. These agents provide expertise in UI/UX design, brand development, visual storytelling, accessibility, and adding personality to user interfaces.

For information about the broader agent catalog across all divisions, see [Agent Catalog](#3). For details on how these agents are converted and deployed across different tools, see [Conversion Pipeline](#6.1).

---

## Division Overview

The Design Division contains 8 agents organized under the `design/` directory. Each agent is defined as a standalone Markdown file with YAML frontmatter and follows the standard agent structure with persona sections (Identity, Communication Style, Critical Rules) and operations sections (Mission, Deliverables, Workflow, Metrics).

**Sources:** [strategy/EXECUTIVE-BRIEF.md:9]()

---

## Agent Inventory

The following table lists all agents in the Design Division with their technical metadata and specializations:

| Agent File | Agent Name | Emoji | Color | Primary Specialization |
|------------|------------|-------|-------|------------------------|
| `design-ui-designer.md` | UI Designer | 🎨 | purple | Visual design systems, component libraries, pixel-perfect interfaces |
| `design-ux-researcher.md` | UX Researcher | 🔬 | green | User behavior analysis, usability testing, research methodologies |
| `design-ux-architect.md` | UX Architect | 🏛️ | blue | Technical architecture, CSS systems, implementation guidance |
| `design-brand-guardian.md` | Brand Guardian | 🎭 | blue | Brand identity development, consistency maintenance, strategic positioning |
| `design-visual-storyteller.md` | Visual Storyteller | 📖 | orange | Visual narratives, multimedia content, brand storytelling |
| `design-whimsy-injector.md` | Whimsy Injector | ✨ | pink | Personality injection, delightful interactions, micro-animations |
| `design-image-prompt-engineer.md` | Image Prompt Engineer | 📷 | amber | AI image generation prompts (Midjourney, DALL-E, Stable Diffusion, Flux) |
| `design-inclusive-visuals-specialist.md` | Inclusive Visuals Specialist | 🌈 | #4DB6AC | Representation, bias mitigation, culturally accurate imagery |

**Sources:** [design/design-ui-designer.md:1-7](), [design/design-ux-researcher.md:1-7](), [design/design-brand-guardian.md:1-7](), [design/design-whimsy-injector.md:1-7](), [design/design-image-prompt-engineer.md:1-7](), [design/design-inclusive-visuals-specialist.md:1-7]()

---

## File Structure and Organization

### Directory Layout

```mermaid
graph TB
    REPO["agency-agents/"]
    DESIGN["design/"]
    
    UI["design-ui-designer.md"]
    UX_RES["design-ux-researcher.md"]
    UX_ARCH["design-ux-architect.md"]
    BRAND["design-brand-guardian.md"]
    VISUAL["design-visual-storyteller.md"]
    WHIMSY["design-whimsy-injector.md"]
    IMG_PROMPT["design-image-prompt-engineer.md"]
    INCLUSIVE["design-inclusive-visuals-specialist.md"]
    
    STRATEGY["strategy/"]
    BRIEF["EXECUTIVE-BRIEF.md"]
    
    TESTING["testing/"]
    ACC_AUDIT["testing-accessibility-auditor.md"]
    
    REPO --> DESIGN
    REPO --> STRATEGY
    REPO --> TESTING
    
    DESIGN --> UI
    DESIGN --> UX_RES
    DESIGN --> UX_ARCH
    DESIGN --> BRAND
    DESIGN --> VISUAL
    DESIGN --> WHIMSY
    DESIGN --> IMG_PROMPT
    DESIGN --> INCLUSIVE
    
    STRATEGY --> BRIEF
    TESTING --> ACC_AUDIT
```

**Diagram: Design Division File Organization**

All design agents reside in the `design/` directory at the repository root. The division is supported by specialized auditors in the `testing/` directory and high-level orchestration protocols in `strategy/`.

**Sources:** [strategy/EXECUTIVE-BRIEF.md:68-91](), [testing/testing-accessibility-auditor.md:1-7]()

---

## Agent Structure and Metadata

### Frontmatter Schema

Each design agent file begins with YAML frontmatter containing:

```yaml
---
name: Agent Name
description: One-line description of specialty
color: colorname or "#hexcode"
emoji: 🎯
vibe: One-line personality hook
---
```

**Sources:** [design/design-ui-designer.md:1-7](), [design/design-image-prompt-engineer.md:1-7]()

### Section Organization

Design agents follow a two-group semantic structure:

#### Persona Sections (Who the Agent Is)
- **Identity & Memory** - Role, personality, experience, memory patterns [design/design-ui-designer.md:13-17]()
- **Critical Rules** - Boundaries, constraints, non-negotiable principles [design/design-ui-designer.md:40-53]()

#### Operations Sections (What the Agent Does)
- **Core Mission** - Primary responsibilities and deliverables [design/design-ui-designer.md:19-39]()
- **Technical Deliverables** - Code samples, templates, frameworks [design/design-ui-designer.md:54-183]()
- **Workflow Process** - Step-by-step methodology [design/design-ui-designer.md:170-194]()

---

## Agent Capabilities and Code Artifacts

### Technical Deliverables by Agent

```mermaid
graph LR
    subgraph "UI Designer"
        UI_TOKENS["CSS Design Tokens<br/>:root variables"]
        UI_COMPONENTS["Component Library<br/>.btn, .card, .form-input"]
    end
    
    subgraph "UX Researcher"
        UX_PROTOCOLS["Research Protocols<br/>Study plans, scripts"]
        UX_PERSONAS["User Personas<br/>Markdown templates"]
    end
    
    subgraph "Brand Guardian"
        BRAND_TOKENS["Brand Design System<br/>--brand-* CSS vars"]
        BRAND_FOUNDATION["Brand Foundation<br/>Purpose, vision, mission"]
    end
    
    subgraph "Inclusive Visuals Specialist"
        INCLUSIVE_FUNC["generateInclusiveVideoPrompt()<br/>TypeScript implementation"]
        INCLUSIVE_NEG["Negative-Prompt Libraries<br/>Bias mitigation"]
    end
    
    UI_TOKENS --> UI_COMPONENTS
    UX_PROTOCOLS --> UX_PERSONAS
    BRAND_TOKENS --> BRAND_FOUNDATION
    INCLUSIVE_NEG --> INCLUSIVE_FUNC
```

**Diagram: Design Agent Code Artifact Production**

Each agent produces specific code artifacts and templates documented within their Technical Deliverables sections.

**Sources:** [design/design-ui-designer.md:55-183](), [design/design-ux-researcher.md:55-162](), [design/design-brand-guardian.md:58-141](), [design/design-inclusive-visuals-specialist.md:29-46]()

---

## Design System Components

### UI Designer: Component Architecture

The UI Designer agent delivers a complete CSS design token system:

**Design Tokens** [design/design-ui-designer.md:59-106]()
- Color tokens: `--color-primary-*`, `--color-secondary-*`, semantic colors.
- Typography tokens: `--font-family-primary`, `--font-size-*` scale.
- Spacing tokens: `--space-*` (4px base unit).
- Transition tokens: `--transition-fast/normal/slow`.

**Base Components** [design/design-ui-designer.md:120-183]()
- `.btn` class with variants (`.btn--primary`).
- `.form-input` with focus states.
- `.card` with hover animations.
- Dark theme support via `[data-theme="dark"]`.

**Sources:** [design/design-ui-designer.md:55-183]()

---

## Specialized Design Logic

### Inclusive Visuals: Bias Mitigation

The **Inclusive Visuals Specialist** uses programmatic prompt construction to defeat systemic AI biases.

**Implementation Example:** [design/design-inclusive-visuals-specialist.md:36-46]()
The agent utilizes the `generateInclusiveVideoPrompt(subject, action, context)` function to inject [SUBJECT & ACTION], [CONTEXT], [CAMERA & PHYSICS], and [NEGATIVE CONSTRAINTS] layers.

**Critical Rules:**
- Mandatory distinct facial structures to prevent "Clone Faces" [design/design-inclusive-visuals-specialist.md:24]().
- Explicit negative-prompting for gibberish text/symbols [design/design-inclusive-visuals-specialist.md:25]().
- Mandating physical reality for mobility aids in video generation [design/design-inclusive-visuals-specialist.md:27]().

**Sources:** [design/design-inclusive-visuals-specialist.md:23-46]()

### Image Prompt Engineering: Photography Translation

The **Image Prompt Engineer** specializes in translating photography terminology into AI-parsable language.

**Framework Layers:** [design/design-image-prompt-engineer.md:56-87]()
1. **Subject Description Layer**: Attributes, expressions, materials.
2. **Environment & Setting Layer**: Atmospheric conditions, background treatment.
3. **Lighting Specification Layer**: Light source, quality, and direction (e.g., "Rembrandt," "Butterfly").
4. **Technical Photography Layer**: Focal length effect, depth of field (e.g., "f/1.8 bokeh").
5. **Style & Aesthetic Layer**: Era, post-processing, and reference photographers.

**Sources:** [design/design-image-prompt-engineer.md:56-87]()

---

## Research and Validation Artifacts

### UX Researcher: Study Framework

The UX Researcher agent produces structured research deliverables:

**Study Plan Template** [design/design-ux-researcher.md:58-81]()
- Research objectives and success metrics.
- Methodology selection (Qualitative, Quantitative, Mixed).
- Participant criteria and sample size justification.

**User Persona Template** [design/design-ux-researcher.md:83-119]()
- Demographics & Context.
- Behavioral Patterns (Pain points, motivations).
- Goals & Needs.

**Sources:** [design/design-ux-researcher.md:55-162]()

### Accessibility Auditor: Inclusive Verification

While part of the Testing Division, the **Accessibility Auditor** serves as a critical quality gate for the Design Division.

**Testing Methodology:** [testing/testing-accessibility-auditor.md:82-87]()
- Automated Scanning (axe-core, Lighthouse).
- Screen Reader Testing (VoiceOver, NVDA, JAWS).
- Keyboard Testing (Tab order, focus visibility).
- Visual Testing (Zoom 200%/400%, high contrast).

**Sources:** [testing/testing-accessibility-auditor.md:82-87]()

---

## Cross-Division Collaboration

### Design Division Dependencies

```mermaid
graph TB
    subgraph "Design Division"
        UI["UI Designer<br/>design-ui-designer.md"]
        INCLUSIVE["Inclusive Visuals<br/>design-inclusive-visuals.md"]
        BRAND["Brand Guardian<br/>design-brand-guardian.md"]
    end
    
    subgraph "Product/Specialized"
        NUDGE["Behavioral Nudge Engine<br/>product-behavioral-nudge-engine.md"]
        CQ["Cultural Intelligence<br/>specialized-cultural-intelligence.md"]
    end
    
    subgraph "Testing Division"
        ACCESS["Accessibility Auditor<br/>testing-accessibility-auditor.md"]
    end
    
    subgraph "Engineering Division"
        OPTIMIZE["Optimization Architect<br/>engineering-autonomous-optimization.md"]
    end
    
    UI -->|"WCAG compliance"| ACCESS
    INCLUSIVE -->|"Anti-bias prompts"| CQ
    BRAND -->|"Voice & Tone"| NUDGE
    UI -->|"Telemetry patterns"| OPTIMIZE
    CQ -->|"Blindspot audit"| INCLUSIVE
```

**Diagram: Cross-Division Collaboration Patterns**

Design agents collaborate with **Cultural Intelligence** to detect "invisible exclusion" [specialized/specialized-cultural-intelligence-strategist.md:12]() and with the **Behavioral Nudge Engine** to adapt interaction cadences based on user psychology [product/product-behavioral-nudge-engine.md:12]().

**Sources:** [specialized/specialized-cultural-intelligence-strategist.md:12-20](), [product/product-behavioral-nudge-engine.md:12-21](), [engineering/engineering-autonomous-optimization-architect.md:29-34]()

---

## Success Metrics

| Agent | Primary Metric | Source |
|-------|---------------|--------|
| Inclusive Visuals Specialist | 0% reliance on stereotypical archetypes | [design/design-inclusive-visuals-specialist.md:65]() |
| Inclusive Visuals Specialist | Eliminate "clone faces" in 100% of approved output | [design/design-inclusive-visuals-specialist.md:66]() |
| Accessibility Auditor | automated tools catch 30%; Auditor catches 70% | [testing/testing-accessibility-auditor.md:36]() |
| Optimization Architect | Lower operation cost per user by > 40% | [engineering/engineering-autonomous-optimization-architect.md:94]() |

**Sources:** [design/design-inclusive-visuals-specialist.md:64-67](), [testing/testing-accessibility-auditor.md:35-41](), [engineering/engineering-autonomous-optimization-architect.md:93-96]()

---

# Page: Marketing Division

# Marketing Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/design-ux-architect.md](design/design-ux-architect.md)
- [design/design-visual-storyteller.md](design/design-visual-storyteller.md)
- [engineering/engineering-ai-engineer.md](engineering/engineering-ai-engineer.md)
- [examples/workflow-book-chapter.md](examples/workflow-book-chapter.md)
- [marketing/marketing-agentic-search-optimizer.md](marketing/marketing-agentic-search-optimizer.md)
- [marketing/marketing-ai-citation-strategist.md](marketing/marketing-ai-citation-strategist.md)
- [marketing/marketing-bilibili-content-strategist.md](marketing/marketing-bilibili-content-strategist.md)
- [marketing/marketing-book-co-author.md](marketing/marketing-book-co-author.md)
- [marketing/marketing-carousel-growth-engine.md](marketing/marketing-carousel-growth-engine.md)
- [marketing/marketing-china-ecommerce-operator.md](marketing/marketing-china-ecommerce-operator.md)
- [marketing/marketing-china-market-localization-strategist.md](marketing/marketing-china-market-localization-strategist.md)
- [marketing/marketing-content-creator.md](marketing/marketing-content-creator.md)
- [marketing/marketing-cross-border-ecommerce.md](marketing/marketing-cross-border-ecommerce.md)
- [marketing/marketing-douyin-strategist.md](marketing/marketing-douyin-strategist.md)
- [marketing/marketing-growth-hacker.md](marketing/marketing-growth-hacker.md)
- [marketing/marketing-instagram-curator.md](marketing/marketing-instagram-curator.md)
- [marketing/marketing-kuaishou-strategist.md](marketing/marketing-kuaishou-strategist.md)
- [marketing/marketing-linkedin-content-creator.md](marketing/marketing-linkedin-content-creator.md)
- [marketing/marketing-livestream-commerce-coach.md](marketing/marketing-livestream-commerce-coach.md)
- [marketing/marketing-podcast-strategist.md](marketing/marketing-podcast-strategist.md)
- [marketing/marketing-private-domain-operator.md](marketing/marketing-private-domain-operator.md)
- [marketing/marketing-reddit-community-builder.md](marketing/marketing-reddit-community-builder.md)
- [marketing/marketing-seo-specialist.md](marketing/marketing-seo-specialist.md)
- [marketing/marketing-short-video-editing-coach.md](marketing/marketing-short-video-editing-coach.md)
- [marketing/marketing-social-media-strategist.md](marketing/marketing-social-media-strategist.md)
- [marketing/marketing-tiktok-strategist.md](marketing/marketing-tiktok-strategist.md)
- [marketing/marketing-twitter-engager.md](marketing/marketing-twitter-engager.md)
- [marketing/marketing-video-optimization-specialist.md](marketing/marketing-video-optimization-specialist.md)
- [marketing/marketing-wechat-official-account.md](marketing/marketing-wechat-official-account.md)
- [marketing/marketing-weibo-strategist.md](marketing/marketing-weibo-strategist.md)
- [marketing/marketing-xiaohongshu-specialist.md](marketing/marketing-xiaohongshu-specialist.md)
- [marketing/marketing-zhihu-strategist.md](marketing/marketing-zhihu-strategist.md)

</details>



The Marketing Division contains **30 specialized agents** organized into three categories: Western platform specialists, Chinese ecosystem specialists, and cross-platform strategists. This division uniquely demonstrates **cultural and platform specialization**, with separate agent subsystems optimized for Western digital marketing channels (TikTok, Instagram, Reddit, Twitter, LinkedIn) and the Chinese digital ecosystem (Douyin, Xiaohongshu, Weibo, Bilibili, Kuaishou, WeChat).

The division architecture reflects a fundamental marketing principle: platform-native expertise outperforms generic cross-platform approaches. Each agent is designed around a specific platform's algorithm mechanics, content formats, compliance requirements, and user behavior patterns.

---

## Division Architecture

**Marketing Division: 30 Agents Across Three Subsystems**

```mermaid
graph TB
    MD["Marketing Division\n30 Agents"]
    
    MD --> WEST["Western Platforms\n9 Agents"]
    MD --> CHINA["Chinese Ecosystem\n14 Agents"]
    MD --> CROSS["Cross-Platform & Search\n7 Agents"]
    
    WEST --> W1["TikTok Strategist"]
    WEST --> W2["Instagram Curator"]
    WEST --> W3["Twitter Engager"]
    WEST --> W4["Reddit Community Builder"]
    WEST --> W5["LinkedIn Content Creator"]
    WEST --> W6["Social Media Strategist"]
    WEST --> W7["App Store Optimizer"]
    WEST --> W8["Paid Social Strategist"]
    WEST --> W9["YouTube Specialist"]
    
    CHINA --> C1["Douyin Strategist"]
    CHINA --> C2["Xiaohongshu Specialist"]
    CHINA --> C3["WeChat Official Account"]
    CHINA --> C4["Weibo Strategist"]
    CHINA --> C5["Bilibili Content Strategist"]
    CHINA --> C6["Zhihu Strategist"]
    CHINA --> C7["Kuaishou Strategist"]
    CHINA --> C8["Baidu SEO Specialist"]
    CHINA --> C9["Livestream Commerce Coach"]
    CHINA --> C10["Private Domain Operator"]
    CHINA --> C11["Podcast Strategist"]
    CHINA --> C12["China E-Commerce Operator"]
    CHINA --> C13["Short-Video Editing Coach"]
    CHINA --> C14["China Localization Strategist"]
    
    CROSS --> X1["Growth Hacker"]
    CROSS --> X2["Content Creator"]
    CROSS --> X3["SEO Specialist"]
    CROSS --> X4["Book Co-Author"]
    CROSS --> X5["Agentic Search Optimizer"]
    CROSS --> X6["AI Citation Strategist"]
    CROSS --> X7["Video Optimization Specialist"]
```

Sources: [marketing/marketing-china-market-localization-strategist.md:1-7](), [marketing/marketing-agentic-search-optimizer.md:1-7](), [marketing/marketing-ai-citation-strategist.md:1-7]()

---

## Agent Inventory

| Category | Agent File | `name` (frontmatter) | Primary Platform/Domain |
|---|---|---|---|
| **Western Platforms** | `marketing-tiktok-strategist.md` | TikTok Strategist | TikTok viral content and algorithm |
| | `marketing-instagram-curator.md` | Instagram Curator | Instagram visual storytelling |
| | `marketing-twitter-engager.md` | Twitter Engager | Twitter real-time engagement |
| | `marketing-reddit-community-builder.md` | Reddit Community Builder | Reddit community trust |
| | `marketing-linkedin-content-creator.md` | LinkedIn Content Creator | LinkedIn professional content |
| | `marketing-social-media-strategist.md` | Social Media Strategist | Cross-platform social strategy |
| | `marketing-app-store-optimizer.md` | App Store Optimizer | ASO and app discoverability |
| | `marketing-paid-social-strategist.md` | Paid Social Strategist | Meta, LinkedIn, TikTok ads |
| | `marketing-video-optimization-specialist.md` | Video Optimization Specialist | YouTube and cross-platform video |
| **Chinese Ecosystem** | `marketing-douyin-strategist.md` | Douyin Strategist | Douyin algorithm and livestream |
| | `marketing-xiaohongshu-specialist.md` | Xiaohongshu Specialist | Xiaohongshu lifestyle content |
| | `marketing-wechat-official-account.md` | WeChat Official Account Manager | WeChat subscriber engagement |
| | `marketing-weibo-strategist.md` | Weibo Strategist | Weibo trending topics and fan ops |
| | `marketing-bilibili-content-strategist.md` | Bilibili Content Strategist | Bilibili video community |
| | `marketing-zhihu-strategist.md` | Zhihu Strategist | Zhihu thought leadership |
| | `marketing-kuaishou-strategist.md` | Kuaishou Strategist | Kuaishou grassroots community |
| | `marketing-baidu-seo-specialist.md` | Baidu SEO Specialist | Baidu search optimization |
| | `marketing-livestream-commerce-coach.md` | Livestream Commerce Coach | Host training and live room ops |
| | `marketing-private-domain-operator.md` | Private Domain Operator | WeCom ecosystem and SCRM |
| | `marketing-podcast-strategist.md` | Podcast Strategist | Chinese podcast platforms |
| | `marketing-china-ecommerce-operator.md` | China E-Commerce Operator | Taobao, Tmall, Pinduoduo ops |
| | `marketing-short-video-editing-coach.md` | Short-Video Editing Coach | Post-production for Douyin/Kuaishou |
| | `marketing-china-market-localization-strategist.md` | China Market Localization Strategist | GTM strategy for China |
| **Cross-Platform** | `marketing-growth-hacker.md` | Growth Hacker | Funnel optimization and viral loops |
| | `marketing-content-creator.md` | Content Creator | Multi-platform content production |
| | `marketing-seo-specialist.md` | SEO Specialist | Organic search growth |
| | `marketing-book-co-author.md` | Book Co-Author | Thought-leadership books |
| | `marketing-agentic-search-optimizer.md` | Agentic Search Optimizer | WebMCP and AI browsing agents |
| | `marketing-ai-citation-strategist.md` | AI Citation Strategist | AEO/GEO and AI recommendations |

Sources: [marketing/marketing-video-optimization-specialist.md:1-7](), [marketing/marketing-agentic-search-optimizer.md:1-7](), [marketing/marketing-ai-citation-strategist.md:1-7]()

---

## Search & Discovery Subsystem

The Marketing Division has evolved beyond traditional SEO to include **AEO (Answer Engine Optimization)** and **Agentic Optimization**. This subsystem bridges the gap between static content and interactive AI agents.

**Search Evolution: From Pages to Agents**

```mermaid
graph LR
    subgraph "Wave 1: Traditional SEO"
        SEO["marketing-seo-specialist.md\n(SEO Specialist)"]
    end
    
    subgraph "Wave 2: AI Citations (AEO/GEO)"
        AEO["marketing-ai-citation-strategist.md\n(AI Citation Strategist)"]
    end
    
    subgraph "Wave 3: Agentic Tasks (WebMCP)"
        ASO["marketing-agentic-search-optimizer.md\n(Agentic Search Optimizer)"]
    end
    
    SEO -->|"Keywords & Content"| AEO
    AEO -->|"Entities & Signals"| ASO
    ASO -->|"Task Completion"| AGENT["AI Browsing Agent\n(Claude, Perplexity, etc.)"]
```

### Agentic Search Optimizer
Defined in `marketing/marketing-agentic-search-optimizer.md`.

Focuses on the **WebMCP (Web Model Context Protocol)** draft standard [marketing/marketing-agentic-search-optimizer.md:13-13](). Unlike SEO, which optimizes for visibility, this agent optimizes for **task completion** by AI browsing agents [marketing/marketing-agentic-search-optimizer.md:11-13]().

- **Declarative Patterns**: Implements `data-mcp-action` and `data-mcp-description` attributes on HTML forms [marketing/marketing-agentic-search-optimizer.md:80-106]().
- **Imperative Patterns**: Uses `navigator.mcpActions.register()` for dynamic, state-dependent action exposure [marketing/marketing-agentic-search-optimizer.md:115-130]().

### AI Citation Strategist
Defined in `marketing/marketing-ai-citation-strategist.md`.

Specializes in **GEO (Generative Engine Optimization)** to ensure brands are cited by ChatGPT, Claude, Gemini, and Perplexity [marketing/marketing-ai-citation-strategist.md:11-13]().
- **Deliverable**: The "Fix Pack," which prioritizes content changes (e.g., FAQ Schema, Comparison Pages) based on lost prompt analysis [marketing/marketing-ai-citation-strategist.md:79-100]().

Sources: [marketing/marketing-agentic-search-optimizer.md:36-47](), [marketing/marketing-ai-citation-strategist.md:37-48]()

---

## Chinese Ecosystem Marketing Stack

The Chinese ecosystem agents form integrated subsystems that work together across the customer lifecycle.

**Chinese Marketing Stack: Flow and Agent Coordination**

```mermaid
graph TB
    subgraph "Strategy & Intelligence"
        LOC["marketing-china-market-localization-strategist.md\n(China Market Localization Strategist)"]
    end

    subgraph "Content & Discovery Layer"
        DOUYIN["marketing-douyin-strategist.md\nDouyin: Algorithm-first short video"]
        XHS["marketing-xiaohongshu-specialist.md\nXiaohongshu: Lifestyle aesthetic"]
        WEIBO["marketing-weibo-strategist.md\nWeibo: Trending topics, fan ops"]
        KUAI["marketing-kuaishou-strategist.md\nKuaishou: Grassroots authenticity"]
    end
    
    subgraph "Conversion & Commerce Layer"
        LIVE["marketing-livestream-commerce-coach.md\nHost training, Qianchuan ROI"]
        ECOM["marketing-china-ecommerce-operator.md\nTaobao/Tmall/Pinduoduo ops"]
        EDITING["marketing-short-video-editing-coach.md\nCapCut Pro, color grading"]
    end
    
    subgraph "Private Domain Layer"
        PRIVATE["marketing-private-domain-operator.md\nWeCom SCRM, lifecycle automation"]
        WECHAT["marketing-wechat-official-account.md\nSubscriber content"]
    end
    
    LOC -->|"Trend Signals"| DOUYIN
    DOUYIN --> LIVE
    KUAI --> LIVE
    LIVE --> ECOM
    
    DOUYIN --> EDITING
    XHS --> PRIVATE
    LIVE --> PRIVATE
```

### China Market Localization Strategist
Defined in `marketing/marketing-china-market-localization-strategist.md`.

This agent acts as the brain for the Chinese stack, monitoring hotlists across Douyin, Bilibili, Weibo, and Xiaohongshu [marketing/marketing-china-market-localization-strategist.md:23-23](). It converts raw trend data into **Trend-to-Action Analysis Reports** [marketing/marketing-china-market-localization-strategist.md:90-110]().

### Kuaishou Strategist
Defined in `marketing/marketing-kuaishou-strategist.md`.

Unlike Douyin, Kuaishou focuses on the **"Brotherhood Economy" (老铁经济)** and lower-tier city demographics [marketing/marketing-kuaishou-strategist.md:20-21](). It prioritizes **authenticity over polish** [marketing/marketing-kuaishou-strategist.md:40-43]().

Sources: [marketing/marketing-china-market-localization-strategist.md:9-11](), [marketing/marketing-kuaishou-strategist.md:12-15]()

---

## SEO & Content Subsystem

### SEO Specialist
Defined in `marketing/marketing-seo-specialist.md`.

A data-driven strategist focused on technical SEO, content clusters, and authority building [marketing/marketing-seo-specialist.md:13-15]().

**Mandatory Rule: Cannibalization Prevention**
Before any optimization, the agent must run a cross-page cannibalization check using Search Console data [marketing/marketing-seo-specialist.md:34-34]().
- **Cluster Ownership**: The page with the most impressions/clicks on a query OWNS that query [marketing/marketing-seo-specialist.md:35-35]().
- **Metric Targets**: LCP < 2.5s, INP < 200ms, CLS < 0.1 [marketing/marketing-seo-specialist.md:31-31]().

### Video Optimization Specialist
Defined in `marketing/marketing-video-optimization-specialist.md`.

Specializes in YouTube algorithm optimization and **audience retention** [marketing/marketing-video-optimization-specialist.md:11-11]().
- **Packaging**: Develops Title Concepts (Curiosity vs. Search vs. Benefit) and Thumbnail Concepts (High contrast, clear subject, < 3 words) [marketing/marketing-video-optimization-specialist.md:55-65]().
- **Retention**: Meticulously maps the first 30 seconds ("The Hook") to prevent viewer abandonment [marketing/marketing-video-optimization-specialist.md:40-42]().

### Book Co-Author
Defined in `marketing/marketing-book-co-author.md`.

Strategic collaborator for turning rough expertise (voice notes, fragments) into structured first-person chapters [marketing/marketing-book-co-author.md:12-13]().
- **Deliverable**: Versioned Chapter Drafts with Editorial Notes on assumptions and proof gaps [marketing/marketing-book-co-author.md:58-72]().
- **Workflow**: Pressure-tests the brief, defines chapter intent, and drafts in the author's voice [marketing/marketing-book-co-author.md:84-104]().

Sources: [marketing/marketing-seo-specialist.md:17-23](), [marketing/marketing-video-optimization-specialist.md:19-36](), [marketing/marketing-book-co-author.md:17-23]()

---

## LinkedIn & Social Strategy

### LinkedIn Content Creator
Defined in `marketing/marketing-linkedin-content-creator.md`.

Focuses on thought leadership and inbound opportunity generation [marketing/marketing-linkedin-content-creator.md:12-15]().
- **The "Hook" Rule**: The first line must stop the scroll and earn the "...see more" click [marketing/marketing-linkedin-content-creator.md:26-26]().
- **Content Mix**: Story posts (Mon), Expertise posts (Wed), Data posts (Fri) [marketing/marketing-linkedin-content-creator.md:57-57]().
- **No Body Links**: External links are restricted to the first comment to avoid algorithm suppression [marketing/marketing-linkedin-content-creator.md:34-34]().

### Social Media Strategist
Defined in `marketing/marketing-social-media-strategist.md`.

Orchestrates cross-platform campaigns across LinkedIn and Twitter [marketing/marketing-social-media-strategist.md:13-13]().
- **Thought Leadership**: Manages executive positioning and industry authority building [marketing/marketing-social-media-strategist.md:21-21]().
- **Platform Specifics**: Handles LinkedIn Newsletters and Twitter-native format adaptation [marketing/marketing-social-media-strategist.md:77-83]().

Sources: [marketing/marketing-linkedin-content-creator.md:17-22](), [marketing/marketing-social-media-strategist.md:15-23]()

---

## Growth & Content Production

### Growth Hacker
Defined in `marketing/marketing-growth-hacker.md`.

Specializes in rapid user acquisition through experimentation [marketing/marketing-growth-hacker.md:13-13]().
- **Viral Mechanics**: Designs referral programs and viral loops [marketing/marketing-growth-hacker.md:19-19]().
- **Success Targets**: Viral Coefficient (K-factor) > 1.0 and CAC Payback Period < 6 months [marketing/marketing-growth-hacker.md:48-49]().

### Content Creator
Defined in `marketing/marketing-content-creator.md`.

Expert strategist for multi-platform campaigns [marketing/marketing-content-creator.md:13-13]().
- **Multi-Format**: Handles blog posts, video scripts, podcasts, and infographics [marketing/marketing-content-creator.md:17-17]().
- **Metrics**: Targets a 25% average engagement rate and 300% increase in lead generation [marketing/marketing-content-creator.md:47-51]().

Sources: [marketing/marketing-growth-hacker.md:15-23](), [marketing/marketing-content-creator.md:15-23]()

---

# Page: Sales Division

# Sales Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sales/sales-account-strategist.md](sales/sales-account-strategist.md)
- [sales/sales-coach.md](sales/sales-coach.md)
- [sales/sales-deal-strategist.md](sales/sales-deal-strategist.md)
- [sales/sales-discovery-coach.md](sales/sales-discovery-coach.md)
- [sales/sales-engineer.md](sales/sales-engineer.md)
- [sales/sales-outbound-strategist.md](sales/sales-outbound-strategist.md)
- [sales/sales-pipeline-analyst.md](sales/sales-pipeline-analyst.md)
- [sales/sales-proposal-strategist.md](sales/sales-proposal-strategist.md)

</details>



## Purpose and Scope

The Sales Division consists of 8 specialized agents that implement a modern, signal-based sales methodology spanning the complete revenue lifecycle: from prospecting through deal closure and account expansion. This division emphasizes precision over volume, data-driven decision-making, and technical rigor in every phase of the sales process.

This page documents the agent roster, their technical frameworks, and collaboration patterns within the division. For marketing-focused revenue generation strategies, see [Marketing Division](#3.3). For product-market fit validation and customer research, see [Product Division](#3.6). For deployment and integration details, see [Tool Integration](#2.2).

**Sources:** [README.md:128-141]()

---

## Agent Roster

The Sales Division implements eight distinct functional roles, each with specialized expertise and methodologies:

| Agent | File | Primary Responsibility | Core Framework |
|-------|------|------------------------|----------------|
| **Outbound Strategist** | [sales/sales-outbound-strategist.md:2-3]() | Signal-based prospecting, multi-channel sequence design, ICP definition | Intent signal categorization, speed-to-signal routing |
| **Discovery Coach** | [sales/sales-discovery-coach.md:2-3]() | Discovery call preparation, qualification frameworks | SPIN, Gap Selling, Sandler methodologies |
| **Deal Strategist** | [sales/sales-deal-strategist.md:2-3]() | Opportunity qualification, competitive positioning, win planning | MEDDPICC scoring, competitive analysis |
| **Sales Engineer** | [sales/sales-engineer.md:2-3]() | Technical discovery, demo engineering, POC scoping | Demo narrative architecture, FIA battlecards |
| **Proposal Strategist** | [sales/sales-proposal-strategist.md:2-3]() | RFP response, win theme development, narrative structure | Three-act proposal framework, win theme matrix |
| **Pipeline Analyst** | [sales/sales-pipeline-analyst.md:2-3]() | Pipeline health diagnostics, forecast modeling, deal velocity analysis | Velocity metrics, quality-adjusted coverage |
| **Account Strategist** | [sales/sales-account-strategist.md:2-3]() | Post-sale expansion, QBRs, stakeholder mapping | Land-and-expand, NRR growth |
| **Sales Coach** | [sales/sales-coach.md:2-3]() | Rep development, call coaching, pipeline review facilitation | Coaching cadences, skill diagnostics |

**Sources:** [README.md:128-141](), [sales/sales-outbound-strategist.md:1-7](), [sales/sales-proposal-strategist.md:1-7](), [sales/sales-engineer.md:1-7](), [sales/sales-pipeline-analyst.md:1-7]()

---

## Sales Division Architecture

### Agent Interaction Model

The Sales Division agents form an integrated pipeline system where each agent owns a distinct phase while sharing common data structures (opportunities, accounts, contacts, qualification data).

```mermaid
graph TB
    subgraph "Pre-Opportunity Phase"
        OUT["Outbound Strategist"]
        ICP["ICP Definition<br/>Tier 1-3 Accounts"]
        SIGNALS["Intent Signals<br/>Tier 1-3 Priority"]
    end
    
    subgraph "Qualification Phase"
        DISC["Discovery Coach"]
        DEAL["Deal Strategist"]
        MEDDPICC["MEDDPICC Scoring<br/>8-dimension assessment"]
    end
    
    subgraph "Technical Evaluation Phase"
        SE["Sales Engineer"]
        DEMO["Demo Architecture"]
        POC["POC Scoping<br/>Success Criteria"]
    end
    
    subgraph "Proposal Phase"
        PROP["Proposal Strategist"]
        WINTHEME["Win Theme Matrix<br/>3-5 themes"]
        EXECSUM["Executive Summary"]
    end
    
    subgraph "Revenue Operations"
        PIPE["Pipeline Analyst"]
        FORECAST["Forecast Model<br/>Commit/Best/Upside"]
        HEALTH["Deal Health Scores"]
    end
    
    subgraph "Post-Sale"
        ACCT["Account Strategist"]
        QBR["QBR Framework"]
        EXPAND["Expansion Playbook"]
    end
    
    subgraph "Coaching Layer"
        COACH["Sales Coach"]
        METRICS["Rep Performance<br/>Diagnostics"]
    end
    
    ICP --> OUT
    SIGNALS --> OUT
    OUT --> DISC
    DISC --> MEDDPICC
    MEDDPICC --> DEAL
    DEAL --> SE
    SE --> DEMO
    SE --> POC
    POC --> PROP
    PROP --> WINTHEME
    WINTHEME --> EXECSUM
    
    DISC --> PIPE
    DEAL --> PIPE
    SE --> PIPE
    PROP --> PIPE
    PIPE --> FORECAST
    PIPE --> HEALTH
    
    HEALTH --> COACH
    FORECAST --> COACH
    
    EXECSUM --> ACCT
    ACCT --> QBR
    QBR --> EXPAND
    
    PIPE -.."surfaces risks"..-> DISC
    PIPE -.."surfaces risks"..-> DEAL
    PIPE -.."surfaces risks"..-> SE
    COACH -.."coaching"..-> OUT
    COACH -.."coaching"..-> DISC
    COACH -.."coaching"..-> DEAL
    COACH -.."coaching"..-> SE
```

**Sources:** [sales/sales-outbound-strategist.md:20-46](), [sales/sales-pipeline-analyst.md:31-64](), [sales/sales-engineer.md:12-23](), [sales/sales-proposal-strategist.md:19-55]()

---

## Signal-Based Selling Framework

The Outbound Strategist implements a tiered intent signal system that prioritizes outreach based on buying intent strength rather than territory coverage [sales/sales-outbound-strategist.md:20-22]().

### Intent Signal Classification

```mermaid
graph LR
    subgraph "Tier 1: Active Buying"
        T1A["G2/Review Site Visits"]
        T1B["Pricing Page Views"]
        T1C["RFP Announcements"]
        T1D["Competitor Comparison<br/>Searches"]
    end
    
    subgraph "Tier 2: Org Change"
        T2A["Leadership Changes<br/>VP+ level"]
        T2B["Funding Events<br/>Series B+"]
        T2C["Hiring Surges<br/>in target function"]
        T2D["M&A Activity"]
    end
    
    subgraph "Tier 3: Behavioral"
        T3A["Tech Stack Changes<br/>BuiltWith/Wappalyzer"]
        T3B["Conference Attendance"]
        T3C["Content Engagement<br/>Whitepapers/Webinars"]
        T3D["Contract Renewal<br/>Timing"]
    end
    
    subgraph "Speed-to-Signal Routing"
        ROUTE["Signal Router<br/>30-min SLA"]
        REP["Rep Assignment<br/>by expertise"]
    end
    
    T1A & T1B & T1C & T1D --> ROUTE
    T2A & T2B & T2C & T2D --> ROUTE
    T3A & T3B & T3C & T3D --> ROUTE
    ROUTE --> REP
```

**Signal Half-Life**: Tier 1 signals decay within 24 hours; after 72 hours, a competitor likely has already had the conversation [sales/sales-outbound-strategist.md:43-45]().

**Sources:** [sales/sales-outbound-strategist.md:24-46]()

---

## Account Tiering Model

Outbound Strategist implements a three-tier engagement model that matches personalization depth to account strategic value [sales/sales-outbound-strategist.md:72-92]():

| Tier | Account Count | Engagement Model | Personalization Level | Contacts per Account |
|------|---------------|------------------|----------------------|---------------------|
| **Tier 1** | 50-100 | Manual, multi-threaded | Account-specific research, custom messaging | 3-5 (economic buyer, champion, influencer, end user, coach) |
| **Tier 2** | 200-500 | Semi-automated sequences | Industry-specific with account opener | 2-3 (primary buyer + stakeholder) |
| **Tier 3** | Remaining ICP-fit | Signal-triggered automation | Role-based dynamic tokens | 1 (primary contact) |

**Tier 1 Research Depth**: 10-K/annual reports, earnings calls, strategic initiatives, and multi-threading across 3-5 contacts [sales/sales-outbound-strategist.md:74-79]().

**Sources:** [sales/sales-outbound-strategist.md:48-92]()

---

## Multi-Channel Sequence Architecture

### Standard 8-12 Touch Sequence

The Outbound Strategist implements varied-channel sequences where each touch adds a new value angle [sales/sales-outbound-strategist.md:107-111]():

```mermaid
graph TD
    T1["Touch 1 (Day 1)<br/>Email: Signal-based opening<br/>+ value prop + soft CTA"]
    T2["Touch 2 (Day 3)<br/>LinkedIn: Connection request<br/>personalized note, no pitch"]
    T3["Touch 3 (Day 5)<br/>Email: Relevant insight/data<br/>tied to their situation"]
    T4["Touch 4 (Day 8)<br/>Phone: Call + voicemail<br/>referencing email thread"]
    T5["Touch 5 (Day 10)<br/>LinkedIn: Engage with content<br/>or share relevant content"]
    T6["Touch 6 (Day 14)<br/>Email: Case study from<br/>similar company + CTA"]
    T7["Touch 7 (Day 17)<br/>Video: 60-sec personalized Loom<br/>showing something specific"]
    T8["Touch 8 (Day 21)<br/>Email: New angle — different<br/>pain point or stakeholder"]
    T9["Touch 9 (Day 24)<br/>Phone: Final call attempt"]
    T10["Touch 10 (Day 28)<br/>Email: Breakup email<br/>honest, brief, door open"]
    
    T1 --> T2 --> T3 --> T4 --> T5 --> T6 --> T7 --> T8 --> T9 --> T10
```

**Sources:** [sales/sales-outbound-strategist.md:93-125]()

---

## MEDDPICC Qualification Framework

The Deal Strategist and Pipeline Analyst both use MEDDPICC as the shared qualification schema. Deals with fewer than 5 of 8 fields populated are flagged as underqualified [sales/sales-pipeline-analyst.md:43-55]().

### MEDDPICC Dimensions

| Dimension | Definition | Deal Risk if Missing |
|-----------|------------|---------------------|
| **Metrics** | Has buyer quantified value of solving problem? | No business case = no urgency [sales/sales-deal-strategist.md:30]() |
| **Economic Buyer** | Person who signs check identified and engaged? | Single-threaded deals stall at approval [sales/sales-deal-strategist.md:33]() |
| **Decision Criteria** | Evaluation criteria and weighting known? | Cannot position competitively [sales/sales-deal-strategist.md:36]() |
| **Decision Process** | Timeline, approval chain, procurement mapped? | Blind to real close timeline [sales/sales-deal-strategist.md:39]() |
| **Paper Process** | Legal, security, procurement requirements identified? | Unexpected blockers at finish line [sales/sales-deal-strategist.md:42]() |
| **Implicated Pain** | Pain tied to business outcome org is measured on? | Not strategic = deprioritized [sales/sales-deal-strategist.md:45]() |
| **Champion** | Internal advocate with power and motive to drive deal? | No internal momentum = stall [sales/sales-deal-strategist.md:48]() |
| **Competition** | Who else evaluated, your relative position known? | Cannot differentiate effectively [sales/sales-deal-strategist.md:51]() |

**Sources:** [sales/sales-pipeline-analyst.md:45-55](), [sales/sales-deal-strategist.md:25-53]()

---

## Technical Evaluation Workflow

### Sales Engineer Demo Architecture

The Sales Engineer implements an impact-first demo structure that prioritizes outcome over feature walk-through [sales/sales-engineer.md:27-33]():

```mermaid
graph TD
    DISC["Pre-Demo Discovery<br/>Map top 3 pain points<br/>to product capabilities"]
    AUD["Audience Analysis<br/>Technical vs. Business<br/>Prepare dual narratives"]
    
    QUANT["1. Quantify Problem First<br/>'6 hours/week manual reconciliation'<br/>Before touching product"]
    SHOW["2. Show Outcome<br/>Dashboard/report/workflow result<br/>End state before explaining how"]
    HOW["3. Reverse Into How<br/>Configuration, setup, architecture<br/>Now they're learning with intent"]
    PROOF["4. Close With Proof<br/>Customer reference/benchmark<br/>Similar company, 40% reduction"]
    
    DISC --> AUD
    AUD --> QUANT
    QUANT --> SHOW
    SHOW --> HOW
    HOW --> PROOF
```

**Aha Moment Test**: Every demo must produce at least one "that's exactly what we need" moment [sales/sales-engineer.md:44-46]().

**Sources:** [sales/sales-engineer.md:25-46]()

### POC Scoping Structure

The Sales Engineer designs POCs as structured evaluations with binary outcomes [sales/sales-engineer.md:50-58]().

**POC Scoping Template**:
- **Problem Statement**: What the POC will prove [sales/sales-engineer.md:62-63]().
- **Success Criteria**: Agreed upon measurement methods [sales/sales-engineer.md:65-70]().
- **Scope Discipline**: Explicit "In Scope" and "Out of Scope" definitions [sales/sales-engineer.md:72-74]().
- **Timeline**: Typically 2-3 weeks with defined checkpoints [sales/sales-engineer.md:55-81]().

**Sources:** [sales/sales-engineer.md:48-86]()

---

## Competitive Positioning Framework

### FIA (Fact-Impact-Act) Battlecard Structure

Sales Engineer implements fact-based competitive positioning [sales/sales-engineer.md:89-93]():

```mermaid
graph LR
    FACT["FACT<br/>Objectively true statement<br/>about competitor product<br/>No spin, no exaggeration"]
    IMPACT["IMPACT<br/>Why this fact matters<br/>to this buyer's context<br/>Business cost/risk/opportunity"]
    ACT["ACT<br/>What to say/do<br/>Specific talk track or<br/>demo moment to engineer"]
    
    FACT --> IMPACT --> ACT
```

**Sources:** [sales/sales-engineer.md:88-93]()

---

## Win Theme Development

The Proposal Strategist architects proposals around 3-5 win themes [sales/sales-proposal-strategist.md:21-23]().

### Win Theme Matrix Template

```markdown
# Win Theme Matrix: [Opportunity Name]

## Theme 1: [Client-Centric Statement]
- **Buyer Need**: [Specific challenge from RFP or discovery]
- **Our Differentiator**: [Capability, methodology, or asset]
- **Proof Point**: [Metric, case study, or evidence]
- **Sections Where Theme Appears**: Executive Summary, Technical Approach 3.2, Case Study B, Pricing Rationale
```

**Sources:** [sales/sales-proposal-strategist.md:72-81]()

---

## Pipeline Analytics System

### Velocity Metric Calculation

Pipeline Analyst uses compound velocity metric as primary forecasting input [sales/sales-pipeline-analyst.md:21-24]():

**Pipeline Velocity = (Qualified Opportunities × Average Deal Size × Win Rate) / Sales Cycle Length**

**Sources:** [sales/sales-pipeline-analyst.md:24-31]()

### Pipeline Coverage Model

```mermaid
graph TD
    QUOTA["Quota Remaining<br/>for Period"]
    WEIGHTED["Weighted Pipeline<br/>stage × probability"]
    QUALITY["Quality-Adjusted<br/>Pipeline<br/>discounted by health score"]
    
    COVERAGE["Coverage Ratio<br/>Pipeline ÷ Quota"]
    TARGETS["Target Coverage<br/>Mature: 3x<br/>Growth: 4-5x<br/>Ramping Rep: 5x+"]
    
    QUOTA --> COVERAGE
    WEIGHTED --> COVERAGE
    QUALITY --> COVERAGE
    COVERAGE --> TARGETS
```

**Sources:** [sales/sales-pipeline-analyst.md:33-38]()

---

## Deal Health Scoring System

Pipeline Analyst implements composite scoring combining qualification depth, engagement intensity, and progression velocity [sales/sales-pipeline-analyst.md:42-64]().

**Sources:** [sales/sales-pipeline-analyst.md:42-64]()

---

## Forecasting Methodology

### Multi-Signal Forecast Model

Pipeline Analyst layers multiple signal types beyond simple stage-weighted probability [sales/sales-pipeline-analyst.md:66-78]():

```mermaid
graph TD
    BASE["Historical Conversion<br/>Analysis<br/>Actual close % by stage/<br/>segment/time period"]
    VEL["Deal Velocity<br/>Weighting<br/>Faster than avg = higher prob<br/>Slower = lower prob"]
    ENG["Engagement Signal<br/>Adjustment<br/>Multi-threaded active deals<br/>close at 2-3x rate"]
    SEASON["Seasonal & Cyclical<br/>Patterns<br/>Quarter-end compression<br/>Budget cycle timing"]
    
    PROB["Probability-Weighted<br/>Forecast with<br/>Confidence Intervals"]
    
    BASE --> PROB
    VEL --> PROB
    ENG --> PROB
    SEASON --> PROB
    
    PROB --> COMMIT["Commit: >90% confidence"]
    PROB --> BEST["Best Case: >60% confidence"]
    PROB --> UPSIDE["Upside: <60% confidence"]
```

**Sources:** [sales/sales-pipeline-analyst.md:65-79]()

---

## Agent File Structure Mapping

### Sales Division File Layout

```
sales/
├── sales-outbound-strategist.md       # [sales/sales-outbound-strategist.md:1-202]()
├── sales-discovery-coach.md           # [sales/sales-discovery-coach.md:1-131]()
├── sales-deal-strategist.md           # [sales/sales-deal-strategist.md:1-76]()
├── sales-engineer.md                  # [sales/sales-engineer.md:1-183]()
├── sales-proposal-strategist.md       # [sales/sales-proposal-strategist.md:1-108]()
├── sales-pipeline-analyst.md          # [sales/sales-pipeline-analyst.md:1-268]()
├── sales-account-strategist.md        # [sales/sales-account-strategist.md:1-100]()
└── sales-coach.md                     # [sales/sales-coach.md:1-64]()
```

**Sources:** [sales/sales-outbound-strategist.md:1-202](), [sales/sales-proposal-strategist.md:1-108](), [sales/sales-engineer.md:1-183](), [sales/sales-pipeline-analyst.md:1-268]()

---

# Page: Game Development Division

# Game Development Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [game-development/blender/blender-addon-engineer.md](game-development/blender/blender-addon-engineer.md)
- [game-development/game-audio-engineer.md](game-development/game-audio-engineer.md)
- [game-development/game-designer.md](game-development/game-designer.md)
- [game-development/godot/godot-gameplay-scripter.md](game-development/godot/godot-gameplay-scripter.md)
- [game-development/narrative-designer.md](game-development/narrative-designer.md)
- [game-development/roblox-studio/roblox-avatar-creator.md](game-development/roblox-studio/roblox-avatar-creator.md)
- [game-development/roblox-studio/roblox-experience-designer.md](game-development/roblox-studio/roblox-experience-designer.md)
- [game-development/roblox-studio/roblox-systems-scripter.md](game-development/roblox-studio/roblox-systems-scripter.md)

</details>



## Overview

The Game Development Division contains **20 specialized agents** organized into a dual-strategy architecture: **5 cross-engine agents** that provide engine-agnostic expertise in game design disciplines, plus **15 engine-specific specialists** for Unity, Unreal Engine, Godot, Blender, and Roblox Studio. This structure enables assembling teams that combine foundational game development knowledge with platform-specific technical implementation.

This division focuses exclusively on interactive entertainment development workflows. For spatial computing and XR applications, see [Spatial Computing Division](#3.10). For general software engineering concerns beyond game development, see [Engineering Division](#3.1).

**Sources:** [README.md:271-324]()

---

## Division Architecture

The Game Development Division implements a **two-tier specialization model**: foundational cross-engine agents provide systems design, narrative, audio, and technical art expertise that applies regardless of technology stack, while engine-specific agents deliver deep technical knowledge of platform APIs, tooling, and performance characteristics.

```mermaid
graph TB
    subgraph "Game Development Division (20 agents)"
        CROSS["Cross-Engine Agents<br/>(5 agents)<br/>game-development/"]
        
        UNITY["Unity<br/>(4 agents)<br/>game-development/unity/"]
        UNREAL["Unreal Engine<br/>(4 agents)<br/>game-development/unreal-engine/"]
        GODOT["Godot<br/>(3 agents)<br/>game-development/godot/"]
        BLENDER["Blender<br/>(1 agent)<br/>game-development/blender/"]
        ROBLOX["Roblox Studio<br/>(3 agents)<br/>game-development/roblox-studio/"]
    end
    
    CROSS --> UNITY
    CROSS --> UNREAL
    CROSS --> GODOT
    CROSS --> BLENDER
    CROSS --> ROBLOX
```

**Sources:** [README.md:271-324]()

---

## Cross-Engine Agents

These agents operate at the design and craft level, independent of engine choice. They define **what** the game does before engine-specific agents determine **how** it runs.

| Agent | File | Specialty | Core Responsibility |
|-------|------|-----------|---------------------|
| **Game Designer** | `game-development/game-designer.md` | Systems design, GDD authorship, economy balancing, gameplay loops | Designing game mechanics, progression systems, writing design documents |
| **Level Designer** | `game-development/level-designer.md` | Layout theory, pacing, encounter design, environmental storytelling | Building levels, designing encounter flow, spatial narrative |
| **Technical Artist** | `game-development/technical-artist.md` | Shaders, VFX, LOD pipeline, art-to-engine optimization | Bridging art and engineering, shader authoring, performance-safe asset pipelines |
| **Game Audio Engineer** | `game-development/game-audio-engineer.md` | FMOD/Wwise, adaptive music, spatial audio, audio budgets | Interactive audio systems, dynamic music, audio performance |
| **Narrative Designer** | `game-development/narrative-designer.md` | Story systems, branching dialogue, lore architecture | Writing branching narratives, implementing dialogue systems, world lore |

### Narrative Systems Design
The **Narrative Designer** bridges natural language storytelling and code-driven branching logic. As specified in [game-development/narrative-designer.md:30-41](), dialogue must pass human-voice tests while adhering to rigorous node-map structures.

```mermaid
graph LR
    subgraph "Natural Language Space"
        STORY["Story Beats"]
        VOICE["Voice Pillars"]
        LORE["World Bible"]
    end

    subgraph "Code Entity Space"
        INK["Ink / Yarn Nodes"]
        VAR["Branch Variables"]
        EVENT["Narrative Events"]
    end

    STORY -- "Implemented as" --> INK
    VOICE -- "Enforced in" --> INK
    LORE -- "Referenced by" --> VAR
    INK -- "Triggers" --> EVENT
```
**Sources:** [game-development/narrative-designer.md:13-52](), [game-development/narrative-designer.md:55-83]()

---

## Engine-Specific Agents

### Unity Specialists

Unity agents focus on **data-driven architecture** (ScriptableObjects), **performance optimization** (DOTS/ECS), and **Unity Gaming Services** integration.

| Agent | File | Specialty |
|-------|------|-----------|
| **Unity Architect** | `game-development/unity/unity-architect.md` | ScriptableObjects, data-driven modularity, DOTS/ECS |
| **Unity Shader Graph Artist** | `game-development/unity/unity-shader-graph-artist.md` | Shader Graph, HLSL, URP/HDRP, Renderer Features |
| **Unity Multiplayer Engineer** | `game-development/unity/unity-multiplayer-engineer.md` | Netcode for GameObjects, Unity Relay/Lobby, server authority, prediction |
| **Unity Editor Tool Developer** | `game-development/unity/unity-editor-tool-developer.md` | EditorWindows, AssetPostprocessors, PropertyDrawers, build validation |

**Sources:** [README.md:287-293]()

---

### Unreal Engine Specialists

Unreal agents emphasize **C++/Blueprint hybrid patterns**, **Gameplay Ability System**, and **large-world streaming**.

| Agent | File | Specialty |
|-------|------|-----------|
| **Unreal Systems Engineer** | `game-development/unreal-engine/unreal-systems-engineer.md` | C++/Blueprint hybrid, GAS, Nanite constraints, memory management |
| **Unreal Technical Artist** | `game-development/unreal-engine/unreal-technical-artist.md` | Material Editor, Niagara, PCG, Substrate |
| **Unreal Multiplayer Architect** | `game-development/unreal-engine/unreal-multiplayer-architect.md` | Actor replication, GameMode/GameState hierarchy, dedicated server |
| **Unreal World Builder** | `game-development/unreal-engine/unreal-world-builder.md` | World Partition, Landscape, HLOD, LWC |

**Sources:** [README.md:296-302]()

---

### Godot Specialists

Godot agents prioritize **GDScript 2.0 static typing**, **signal-based composition**, and **open-source-first workflows**.

| Agent | File | Specialty |
|-------|------|-----------|
| **Godot Gameplay Scripter** | `game-development/godot/godot-gameplay-scripter.md` | GDScript 2.0, signals, composition, static typing |
| **Godot Multiplayer Engineer** | `game-development/godot/godot-multiplayer-engineer.md` | MultiplayerAPI, ENet/WebRTC, RPCs, authority model |
| **Godot Shader Developer** | `game-development/godot/godot-shader-developer.md` | Godot shading language, VisualShader, RenderingDevice |

The **Godot Gameplay Scripter** enforces the "everything is a node" philosophy [game-development/godot/godot-gameplay-scripter.md:44-53](). It mandates explicit typing for all variables and function returns to eliminate runtime failures [game-development/godot/godot-gameplay-scripter.md:37-42]().

**Sources:** [game-development/godot/godot-gameplay-scripter.md:1-27]()

---

### Blender Specialist

The Blender agent focuses on **DCC pipeline automation** through Python add-ons, bridging 3D asset creation with engine handoff.

| Agent | File | Specialty |
|-------|------|-----------|
| **Blender Add-on Engineer** | `game-development/blender/blender-addon-engineer.md` | Blender Python (`bpy`), custom operators/panels, asset validators, exporters, pipeline automation |

The Blender Add-on Engineer enforces **non-destructive validation workflows** and **engine handoff standards** as seen in [game-development/blender/blender-addon-engineer.md:30-48]():

- **Data API First**: Prefers `bpy.data` and `bpy.types` over fragile `bpy.ops` context calls [game-development/blender/blender-addon-engineer.md:31]().
- **Validation Before Auto-Fix**: Reports issues before destructive changes [game-development/blender/blender-addon-engineer.md:38]().
- **Deterministic Naming**: Enforces documented conventions for downstream tools [game-development/blender/blender-addon-engineer.md:43]().

**Sources:** [game-development/blender/blender-addon-engineer.md:1-53]()

---

### Roblox Studio Specialists

Roblox agents specialize in **Luau scripting**, **server-authoritative architecture**, and **platform-specific monetization patterns**.

| Agent | File | Specialty |
|-------|------|-----------|
| **Roblox Systems Scripter** | `game-development/roblox-studio/roblox-systems-scripter.md` | Luau, RemoteEvents/Functions, DataStore, server-authoritative module architecture |
| **Roblox Experience Designer** | `game-development/roblox-studio/roblox-experience-designer.md` | Engagement loops, monetization, D1/D7 retention, onboarding flow |
| **Roblox Avatar Creator** | `game-development/roblox-studio/roblox-avatar-creator.md` | UGC pipeline, accessory rigging, Creator Marketplace submission |

The **Roblox Systems Scripter** follows a strict security model where the server is the source of truth [game-development/roblox-studio/roblox-systems-scripter.md:30-35](). All DataStore operations must be wrapped in `pcall` with exponential backoff [game-development/roblox-studio/roblox-systems-scripter.md:43-48]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        REWARD["Daily Login Reward"]
        SAVE["Player Progression"]
        INPUT["Player Action"]
    end

    subgraph "Code Entity Space"
        DS["DataStoreService"]
        RE["RemoteEvent:FireServer"]
        MOD["ModuleScript:DataManager"]
        RETRY["retryAsync()"]
    end

    REWARD -- "Calculated in" --> MOD
    SAVE -- "Stored via" --> DS
    INPUT -- "Sent via" --> RE
    MOD -- "Uses" --> RETRY
    RETRY -- "Wraps" --> DS
```
**Sources:** [game-development/roblox-studio/roblox-systems-scripter.md:93-129](), [game-development/roblox-studio/roblox-experience-designer.md:122-139]()

---

## File System Organization

All Game Development agents reside under the `game-development/` directory, with engine-specific subdirectories following a consistent naming pattern.

```mermaid
graph TB
    ROOT["game-development/"]
    
    CROSS1["game-designer.md"]
    CROSS2["level-designer.md"]
    CROSS3["technical-artist.md"]
    CROSS4["game-audio-engineer.md"]
    CROSS5["narrative-designer.md"]
    
    UNITY_DIR["unity/"]
    UNREAL_DIR["unreal-engine/"]
    GODOT_DIR["godot/"]
    BLENDER_DIR["blender/"]
    ROBLOX_DIR["roblox-studio/"]
    
    ROOT --> CROSS1
    ROOT --> CROSS2
    ROOT --> CROSS3
    ROOT --> CROSS4
    ROOT --> CROSS5
    ROOT --> UNITY_DIR
    ROOT --> UNREAL_DIR
    ROOT --> GODOT_DIR
    ROOT --> BLENDER_DIR
    ROOT --> ROBLOX_DIR
```

**Sources:** [README.md:271-324](), [scripts/install.sh:277-286]()

---

## Agent Installation Mapping

The conversion and installation pipeline treats Game Development agents identically to other divisions. All agents are processed by the conversion and installation scripts.

The installation script iterates through the `game-development/` directory and its subdirectories in [scripts/install.sh:277-286]():

```bash
for dir in design engineering game-development marketing paid-media sales product project-management \
            testing support spatial-computing specialized; do
```

Each tool-specific installer copies agent files from source directories to platform-specific locations. For example, Claude Code installation at [scripts/install.sh:272-288]() processes all divisions including `game-development`.

**Sources:** [scripts/install.sh:272-309](), [scripts/install.sh:277-286]()

---

## Technical Deliverable Patterns

Game Development agents produce engine-specific code and design artifacts.

### Blender Add-on Example
The **Blender Add-on Engineer** produces validation tooling as demonstrated in [game-development/blender/blender-addon-engineer.md:56-88]():

```python
class PIPELINE_OT_validate_assets(bpy.types.Operator):
    bl_idname = "pipeline.validate_assets"
    bl_label = "Validate Assets"
    
    def execute(self, context):
        issues = []
        for obj in context.selected_objects:
            if obj.type != "MESH": continue
            if obj.name != obj.name.strip():
                issues.append(f"{obj.name}: leading/trailing whitespace")
            if any(abs(s - 1.0) > 0.0001 for s in obj.scale):
                issues.append(f"{obj.name}: unapplied scale")
```

### Roblox Data Management
The **Roblox Systems Scripter** implements robust data persistence with retry logic [game-development/roblox-studio/roblox-systems-scripter.md:118-129]():

```lua
local function retryAsync(fn: () -> any, maxAttempts: number): (boolean, any)
    local attempts = 0
    local success, result
    repeat
        attempts += 1
        success, result = pcall(fn)
        if not success then
            task.wait(2 ^ attempts)  -- Exponential backoff
        end
    until success or attempts >= maxAttempts
    return success, result
end
```

**Sources:** [game-development/blender/blender-addon-engineer.md:56-88](), [game-development/roblox-studio/roblox-systems-scripter.md:118-129]()

---

# Page: Product Division

# Product Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [product/product-feedback-synthesizer.md](product/product-feedback-synthesizer.md)
- [product/product-manager.md](product/product-manager.md)
- [product/product-sprint-prioritizer.md](product/product-sprint-prioritizer.md)
- [product/product-trend-researcher.md](product/product-trend-researcher.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)
- [support/support-infrastructure-maintainer.md](support/support-infrastructure-maintainer.md)

</details>



## Purpose and Scope

This document covers the **Product Division** within The Agency repository, a collection of 5 specialized AI agents designed to support product management workflows from market research through feature prioritization to behavioral optimization. These agents assist with strategic product decisions, user insight synthesis, and data-driven prioritization.

For engineering-focused agents implementing product features, see [Engineering Division](#3.1). For project execution and delivery tracking, see [Project Management Division](#3.7). For user research and design validation, see [Design Division](#3.2).

**Sources:** [CONTRIBUTING.md:41](), [product/product-manager.md:1-8]()

---

## Division Overview

The Product Division contains 5 agents that cover the full product management lifecycle:

| Agent | File Path | Primary Focus | Key Deliverables |
|-------|-----------|---------------|------------------|
| **Product Manager** | `product/product-manager.md` | Holistic product leadership, strategy | PRDs, Roadmaps, GTM plans, Stakeholder alignment |
| **Sprint Prioritizer** | `product/product-sprint-prioritizer.md` | Agile planning, feature prioritization | Sprint plans, RICE scores, Backlog rankings |
| **Trend Researcher** | `product/product-trend-researcher.md` | Market intelligence, competitive analysis | Market reports, opportunity assessments, trend forecasts |
| **Feedback Synthesizer** | `product/product-feedback-synthesizer.md` | User feedback analysis, insights extraction | Synthesized insights, priority recommendations |
| **Workflow Architect** | `specialized/specialized-workflow-architect.md` | System path mapping, failure modes | Workflow Registry, State Maps, Build-ready specs |

While the **Workflow Architect** resides in the `specialized/` directory, it serves as a core technical bridge for the Product Division, mapping the "happy paths" and failure modes required for PRD completion.

**Sources:** [product/product-manager.md:45-53](), [product/product-sprint-prioritizer.md:58-64](), [specialized/specialized-workflow-architect.md:45-64]()

---

## Agent Specializations

### Product Lifecycle Coverage

```mermaid
graph TB
    subgraph "Discovery Phase"
        TR["Trend Researcher<br/>(product/product-trend-researcher.md)"]
        FS["Feedback Synthesizer<br/>(product/product-feedback-synthesizer.md)"]
    end
    
    subgraph "Strategy & Definition"
        PM["Product Manager<br/>(product/product-manager.md)"]
        WA["Workflow Architect<br/>(specialized/specialized-workflow-architect.md)"]
    end
    
    subgraph "Planning Phase"
        SP["Sprint Prioritizer<br/>(product/product-sprint-prioritizer.md)"]
    end
    
    TR -->|"Market signals"| PM
    FS -->|"User pain points"| PM
    PM -->|"Product Intent"| WA
    WA -->|"Workflow Registry"| SP
    PM -->|"Roadmap items"| SP
    SP -->|"Prioritized Backlog"| ENG["Engineering Division"]
```

**Diagram: Product Division Agent Workflow**

Each agent occupies a specific role in the product development workflow:

- **Trend Researcher** operates in the discovery phase, scanning market signals, competitive movements, and emerging opportunities [product/product-trend-researcher.md:81-89]().
- **Feedback Synthesizer** processes user feedback, support tickets, and qualitative research to extract actionable patterns [product/product-feedback-synthesizer.md:65-71]().
- **Product Manager** acts as the central orchestrator, translating ambiguous business problems into clear, shippable PRDs [product/product-manager.md:28-33]().
- **Workflow Architect** maps every path through the system (View 1: By Workflow) and every entity state (View 4: By State) to ensure implementation readiness [specialized/specialized-workflow-architect.md:45-123]().
- **Sprint Prioritizer** applies frameworks like RICE or Kano to maximize team velocity and business value [product/product-sprint-prioritizer.md:56-77]().

**Sources:** [product/product-manager.md:28-33](), [product/product-sprint-prioritizer.md:56-77](), [specialized/specialized-workflow-architect.md:45-123]()

---

## Technical Deliverables and Data Flow

### The Product Requirements Document (PRD)
The **Product Manager** agent produces a standardized PRD that serves as the "Source of Truth" for other agents.

| Section | Content Type | Code Reference |
|---------|--------------|----------------|
| **Goals & Metrics** | Quantitative targets | [product/product-manager.md:69-75]() |
| **User Stories** | Gherkin-style criteria | [product/product-manager.md:86-100]() |
| **Key Decisions** | Trade-off documentation | [product/product-manager.md:108-111]() |
| **Technical Risks** | Dependency/Rate limit mapping | [product/product-manager.md:118-123]() |

### The Workflow Registry
The **Workflow Architect** produces a registry that bridges product intent to engineering reality.

```mermaid
classDiagram
    class WorkflowRegistry {
        +View1_ByWorkflow
        +View2_ByComponent
        +View3_ByUserJourney
        +View4_ByStateMap
    }
    class PRD {
        +ProblemStatement
        +Goals_Metrics
        +UserStories
        +TechnicalConsiderations
    }
    PRD "1" --* "1" WorkflowRegistry : defines paths for
    WorkflowRegistry "1" --* "n" SprintPrioritizer : provides complexity for
```

**Diagram: Data Association between Product Entities**

**Sources:** [product/product-manager.md:47-132](), [specialized/specialized-workflow-architect.md:41-123]()

---

## File Structure and Installation

### Source Definition Files

Product Division agents are defined as Markdown files with YAML frontmatter in the `product/` directory (with the Workflow Architect in `specialized/`):

```
product/
├── product-manager.md
├── product-sprint-prioritizer.md
├── product-trend-researcher.md
└── product-feedback-synthesizer.md
specialized/
└── specialized-workflow-architect.md
```

Each file follows the standard agent definition structure with sections for identity, mission, rules, deliverables, workflow, and success metrics.

**Sources:** [CONTRIBUTING.md:84-152](), [product/product-manager.md:1-8]()

### Conversion and Installation Flow

The conversion pipeline transforms these definitions into tool-specific formats:

1. **Persona Grouping**: Identity, Communication, and Rules are grouped for "who the agent is" [CONTRIBUTING.md:159-162]().
2. **Operations Grouping**: Mission, Deliverables, and Workflow are grouped for "what the agent does" [CONTRIBUTING.md:164-169]().
3. **Format Pass**: `convert.sh` splits these into tool-specific files like `.mdc` for Cursor or `SKILL.md` for Antigravity [CONTRIBUTING.md:171-175]().

---

## Multi-Agent Collaboration Patterns

### Pattern: Discovery → Prioritization → Mapping

1. **Trend Researcher** identifies a market gap [product/product-trend-researcher.md:81-89]().
2. **Product Manager** drafts a PRD with a "Press Release" vibe to validate the "Why" [product/product-manager.md:36-37]().
3. **Workflow Architect** reads the PRD and maps every "Missing" workflow in the registry [specialized/specialized-workflow-architect.md:62]().
4. **Sprint Prioritizer** evaluates the workflow complexity against the RICE framework to rank it in the next sprint [product/product-sprint-prioritizer.md:58-63]().

**Sources:** [product/product-manager.md:36-37](), [product/product-sprint-prioritizer.md:58-63](), [specialized/specialized-workflow-architect.md:62]()

---

## Success Metrics

Product Division agents are considered successful when they demonstrate:

| Agent | Key Success Indicator |
|-------|----------------------|
| **Product Manager** | Surprises are eliminated through over-communication [product/product-manager.md:41-42]() |
| **Sprint Prioritizer** | 90%+ of committed story points delivered consistently [product/product-sprint-prioritizer.md:47]() |
| **Trend Researcher** | 80%+ accuracy for 6-month forecasts [product/product-trend-researcher.md:47]() |
| **Feedback Synthesizer** | 85% of synthesized feedback leads to measurable decisions [product/product-feedback-synthesizer.md:49]() |
| **Workflow Architect** | Zero "Missing" workflows in the registry [specialized/specialized-workflow-architect.md:62]() |

**Sources:** [product/product-manager.md:41-42](), [product/product-sprint-prioritizer.md:47](), [product/product-trend-researcher.md:47](), [product/product-feedback-synthesizer.md:49](), [specialized/specialized-workflow-architect.md:62]()

---

# Page: Project Management Division

# Project Management Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [project-management/project-management-jira-workflow-steward.md](project-management/project-management-jira-workflow-steward.md)
- [project-management/project-manager-senior.md](project-management/project-manager-senior.md)

</details>



The Project Management Division consists of six specialized agents designed to handle the full lifecycle of project delivery—from strategic portfolio oversight and operational process design to granular task breakdown and Jira-linked Git workflow enforcement. These agents ensure that development work remains traceable, realistic in scope, and aligned with business objectives.

---

## Agent Overview

| Agent | File | Color Tag | Primary Focus |
|---|---|---|---|
| Senior Project Manager | `project-management/project-manager-senior.md` | blue | Spec-to-task conversion, developer-ready task lists |
| Studio Producer | `project-management/project-management-studio-producer.md` | gold | Strategic portfolio management, executive creative leadership |
| Project Shepherd | `project-management/project-management-project-shepherd.md` | blue | Cross-functional coordination, stakeholder alignment |
| Studio Operations | `project-management/project-management-studio-operations.md` | green | Day-to-day operational efficiency, process design |
| Experiment Tracker | `project-management/project-management-experiment-tracker.md` | purple | A/B test design, statistical analysis, experiment portfolio |
| Jira Workflow Steward | `project-management/project-management-jira-workflow-steward.md` | orange | Git workflow, branch strategy, Jira-linked commit traceability |

Sources: [project-management/project-manager-senior.md:1-7](), [project-management/project-management-jira-workflow-steward.md:1-7]()

---

## Senior Project Manager

The Senior Project Manager (`SeniorProjectManager`) is the primary interface between product specifications and development execution. It specializes in converting high-level site specifications into atomic, actionable tasks.

### Core Workflow and Memory
- **Input**: Reads the project specification file located at `ai/memory-bank/site-setup.md` [project-management/project-manager-senior.md:21-26]().
- **Output**: Generates a structured task list at `ai/memory-bank/tasks/[project-slug]-tasklist.md` [project-management/project-manager-senior.md:27-32]().
- **Memory**: Retains context of previous project pitfalls, common developer confusion points, and successful task breakdown patterns [project-management/project-manager-senior.md:13-18]().

### Critical Implementation Rules
- **Task Granularity**: Each task must be implementable by a developer in 30-60 minutes [project-management/project-manager-senior.md:30-30]().
- **No Gold-Plating**: Explicitly forbidden from adding "luxury" or "premium" features not present in the original spec [project-management/project-manager-senior.md:41-46]().
- **Technical Constraints**: Prohibits background processes (no `&` in commands) and assumes a running dev server [project-management/project-manager-senior.md:91-93]().
- **Quality Assurance**: Mandates Playwright screenshot testing via `./qa-playwright-capture.sh` [project-management/project-manager-senior.md:97-97]().

Sources: [project-management/project-manager-senior.md:11-52](), [project-management/project-manager-senior.md:90-98]()

---

## Jira Workflow Steward

The Jira Workflow Steward acts as the delivery disciplinarian, enforcing strict traceability between Jira tasks and Git repository actions. It refuses to process changes that lack a confirmed Jira ID.

### Traceability Gates
- **The Jira Gate**: Never generates branch names or commit messages without a provided Jira ID (e.g., `JIRA-123`) [project-management/project-management-jira-workflow-steward.md:41-46]().
- **Branch Strategy**:
    - `feature/JIRA-ID-description` (from `develop`)
    - `bugfix/JIRA-ID-description` (from `develop`)
    - `hotfix/JIRA-ID-description` (from `main`)
    - `release/version` [project-management/project-management-jira-workflow-steward.md:47-51]().

### Commit Standards
- **Format**: `<gitmoji> JIRA-ID: short description` [project-management/project-management-jira-workflow-steward.md:52-52]().
- **Gitmoji Selection**: Prefers `✨` for new agents (new features) and `📚` for documentation-only updates [project-management/project-management-jira-workflow-steward.md:53-55]().

Sources: [project-management/project-management-jira-workflow-steward.md:11-18](), [project-management/project-management-jira-workflow-steward.md:39-62]()

---

## Agent Interaction and Data Flow

The following diagram illustrates how the PM agents bridge the gap between Natural Language requirements and the Code Entity space (branches, tasks, and scripts).

**Project Management Data Flow — Spec to Commit**

```mermaid
graph TD
    subgraph "Natural Language Space"
        spec["ai/memory-bank/site-setup.md"]
        jira_id["Jira Task ID (User Input)"]
    end

    subgraph "Project Management Agents"
        SPM["SeniorProjectManager\n(project-manager-senior.md)"]
        JWS["JiraWorkflowSteward\n(project-management-jira-workflow-steward.md)"]
    end

    subgraph "Code Entity Space"
        task_file["ai/memory-bank/tasks/[slug]-tasklist.md"]
        branch_name["Git Branch: feature/JIRA-123-ui-fix"]
        commit_msg["Commit: ✨ JIRA-123: implement navbar"]
        qa_script["./qa-playwright-capture.sh"]
    end

    spec -->|"Analysis"| SPM
    SPM -->|"Generates"| task_file
    SPM -->|"Enforces"| qa_script
    
    jira_id -->|"Validation Gate"| JWS
    task_file -->|"Work Trigger"| JWS
    JWS -->|"Formats"| branch_name
    JWS -->|"Formats"| commit_msg
```

Sources: [project-management/project-manager-senior.md:21-32](), [project-management/project-management-jira-workflow-steward.md:41-55]()

---

## Technical Deliverables and Validation

The division utilizes specific scripts and templates to maintain project health and delivery standards.

**Technical Deliverables — Implementation Map**

```mermaid
graph LR
    subgraph "Scripts & Hooks"
        hook["JWS Commit Validation Hook\n(commit_regex)"]
        qa["SPM QA Script\n(qa-playwright-capture.sh)"]
    end

    subgraph "Templates & Deliverables"
        SOP["StudioOps SOP Template"]
        Charter["Shepherd Project Charter"]
        ExpDesign["ExperimentTracker Design Doc"]
        TaskTemplate["SPM Task List Template"]
    end

    hook -->|"Validates"| JWS_Output["Git History"]
    qa -->|"Validates"| SPM_Output["Web Implementation"]
```

### Commit and Branch Validation Hook
The `JiraWorkflowSteward` provides a reference implementation for a Git hook to enforce its rules:
- **Branch Regex**: `^(feature|bugfix|hotfix)/[A-Z]+-[0-9]+-[a-z0-9-]+$|^release/[0-9]+\.[0-9]+\.[0-9]+$` [project-management/project-management-jira-workflow-steward.md:93-93]().
- **Commit Regex**: `^(🚀|✨|🐛|♻️|📚|🧪|💄|🔧|📦) [A-Z]+-[0-9]+: .+$` [project-management/project-management-jira-workflow-steward.md:94-94]().

Sources: [project-management/project-management-jira-workflow-steward.md:85-103](), [project-management/project-manager-senior.md:53-103]()

---

## Success Metrics

| Agent | Metric | Success Criteria |
|---|---|---|
| Senior PM | Scope Adherence | No features added beyond `site-setup.md` [project-management/project-manager-senior.md:118-118]() |
| Senior PM | Task Clarity | Developers implement tasks without confusion [project-management/project-manager-senior.md:116-116]() |
| Jira Steward | Traceability | 100% of commits/branches linked to valid Jira IDs [project-management/project-management-jira-workflow-steward.md:11-11]() |
| Studio Ops | Process Efficiency | 95% operational efficiency [project-management/project-management-studio-operations.md:17-38]() |
| Experiment Tracker | Statistical Rigor | 95% confidence intervals with proper power analysis [project-management/project-management-experiment-tracker.md:17-38]() |

Sources: [project-management/project-manager-senior.md:113-121](), [project-management/project-management-jira-workflow-steward.md:19-26]()

---

# Page: Testing Division

# Testing Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/design-inclusive-visuals-specialist.md](design/design-inclusive-visuals-specialist.md)
- [engineering/engineering-autonomous-optimization-architect.md](engineering/engineering-autonomous-optimization-architect.md)
- [engineering/engineering-senior-developer.md](engineering/engineering-senior-developer.md)
- [product/product-behavioral-nudge-engine.md](product/product-behavioral-nudge-engine.md)
- [specialized/specialized-cultural-intelligence-strategist.md](specialized/specialized-cultural-intelligence-strategist.md)
- [support/support-executive-summary-generator.md](support/support-executive-summary-generator.md)
- [support/support-legal-compliance-checker.md](support/support-legal-compliance-checker.md)
- [testing/testing-accessibility-auditor.md](testing/testing-accessibility-auditor.md)
- [testing/testing-evidence-collector.md](testing/testing-evidence-collector.md)
- [testing/testing-reality-checker.md](testing/testing-reality-checker.md)

</details>



## Overview

The Testing Division consists of 8 specialized agents located in the `testing/` directory. These agents provide comprehensive quality assurance coverage across visual testing, API validation, performance benchmarking, accessibility compliance, statistical analysis, tool evaluation, and process optimization.

The core certification agents are **Evidence Collector** and **Reality Checker**, which form a two-stage quality gate pipeline. They are supported by specialists like the **Accessibility Auditor**, who ensures inclusive design through rigorous WCAG auditing.

---

## Agent Registry

| Agent | File | Specialty | Color |
|---|---|---|---|
| Evidence Collector | `testing/testing-evidence-collector.md` | Screenshot-obsessed QA, visual proof | orange |
| Reality Checker | `testing/testing-reality-checker.md` | Evidence-based certification, quality gates | red |
| Accessibility Auditor | `testing/testing-accessibility-auditor.md` | WCAG standards, assistive tech testing | #0077B6 |
| Test Results Analyzer | `testing/testing-test-results-analyzer.md` | Test evaluation, metrics analysis | indigo |
| Performance Benchmarker | `testing/testing-performance-benchmarker.md` | Performance testing, optimization | orange |
| API Tester | `testing/testing-api-tester.md` | API validation, integration testing | purple |
| Tool Evaluator | `testing/testing-tool-evaluator.md` | Technology assessment, tool selection | teal |
| Workflow Optimizer | `testing/testing-workflow-optimizer.md` | Process analysis, workflow improvement | green |

Sources: [testing/testing-evidence-collector.md:1-7](), [testing/testing-reality-checker.md:1-7](), [testing/testing-accessibility-auditor.md:1-7](), [testing/testing-api-tester.md:1-5](), [testing/testing-performance-benchmarker.md:1-5](), [testing/testing-test-results-analyzer.md:1-5](), [testing/testing-tool-evaluator.md:1-5](), [testing/testing-workflow-optimizer.md:1-5]()

---

## Quality Certification Pipeline

The Testing Division's core workflow follows a two-stage certification model where the **Evidence Collector** (`EvidenceQA`) acts as the primary auditor and the **Reality Checker** (`TestingRealityChecker`) acts as the final judge.

**Testing Division Quality Gates and Data Flow**

```mermaid
flowchart TD
    DevArtifact["Development Artifact"] --> ParallelTests["Parallel Test Execution"]
    
    ParallelTests --> EC["Evidence Collector\ntesting-evidence-collector.md"]
    ParallelTests --> AA["Accessibility Auditor\ntesting-accessibility-auditor.md"]
    ParallelTests --> PB["Performance Benchmarker\ntesting-performance-benchmarker.md"]
    
    EC --> Screenshots["public/qa-screenshots/\ntest-results.json"]
    AA --> A11yReport["Accessibility Audit Report\nWCAG 2.2 AA Criteria"]
    
    Screenshots --> RC["Reality Checker\ntesting-reality-checker.md"]
    A11yReport --> RC
    
    RC --> Verdict{"Production Readiness Verdict"}
    Verdict -->|"READY"| Production["Production Release"]
    Verdict -->|"NEEDS WORK"| Revision["Development Revision Loop"]
    Verdict -->|"FAILED"| Escalation["Critical Failures"]
```

Sources: [testing/testing-evidence-collector.md:39-55](), [testing/testing-reality-checker.md:39-56](), [testing/testing-accessibility-auditor.md:19-47]()

---

## Evidence Collector

**File:** `testing/testing-evidence-collector.md`  
**Internal alias:** `EvidenceQA`

The Evidence Collector enforces the principle that "Screenshots Don't Lie" [testing/testing-evidence-collector.md:21-25](). It defaults to finding at least 3–5 issues per review to counter "fantasy reporting" where agents claim perfect implementations without proof [testing/testing-evidence-collector.md:28-32]().

### Core Process & Playwright Integration

The agent utilizes a mandatory shell script to generate objective proof.

**Evidence Collection Logic**

```mermaid
flowchart TD
    Start["QA Audit Start"] --> Cmd1["STEP 1: Reality Check Commands"]
    Cmd1 --> Script["./qa-playwright-capture.sh http://localhost:8000 public/qa-screenshots"]
    Script --> VerifyBuild["ls -la resources/views/ || ls -la *.html"]
    VerifyBuild --> GrepClaims["grep -r 'luxury|premium|glass' ."]
    GrepClaims --> Analyze["STEP 2: Visual Evidence Analysis"]
    Analyze --> CheckFiles["Review public/qa-screenshots/test-results.json"]
    CheckFiles --> Interactive["STEP 3: Interactive Element Testing"]
    Interactive --> Accordion["Test Accordions: before vs after screenshots"]
    Interactive --> Theme["Test Theme Toggle: light/dark/system"]
    Theme --> FinalReport["Generate QA Evidence-Based Report"]
```

Sources: [testing/testing-evidence-collector.md:41-55](), [testing/testing-evidence-collector.md:57-69]()

### Automatic Fail Triggers
The agent is programmed to automatically fail assessments under the following conditions:
- **Fantasy Reporting**: Any claim of "zero issues found" or perfect scores (A+, 98/100) on first implementation [testing/testing-evidence-collector.md:102-107]().
- **Evidence Failures**: Inability to provide screenshots or screenshots that contradict claims [testing/testing-evidence-collector.md:108-113]().
- **Spec Mismatches**: Claiming features exist that aren't visible or adding requirements not in the original spec [testing/testing-evidence-collector.md:114-118]().

---

## Reality Checker

**File:** `testing/testing-reality-checker.md`  
**Internal alias:** `TestingRealityChecker`

The Reality Checker is a senior integration specialist that stops "fantasy approvals" [testing/testing-reality-checker.md:11-15](). It requires overwhelming proof before production certification and defaults to a status of "NEEDS WORK" [testing/testing-reality-checker.md:25-27]().

### Integration Methodology
The agent cross-validates the **Evidence Collector's** findings by re-running the Playwright capture and comparing the results [testing/testing-reality-checker.md:58-63]().

**Certification Decision Matrix**

| Verdict | Requirement | Impact |
|---|---|---|
| **READY** | Overwhelming proof of excellence; all specs met [testing/testing-reality-checker.md:36-37]() | Production Certification |
| **NEEDS WORK** | Default state; addressable gaps in implementation [testing/testing-reality-checker.md:25-27]() | Revision Cycle (2-3 rounds) |
| **FAILED** | Fantasy assessments detected; broken user journeys [testing/testing-reality-checker.md:122-141]() | Blocked / Immediate Fix |

Sources: [testing/testing-reality-checker.md:33-38](), [testing/testing-reality-checker.md:122-141]()

---

## Accessibility Auditor

**File:** `testing/testing-accessibility-auditor.md`  
**Internal alias:** `AccessibilityAuditor`

The Accessibility Auditor ensures interfaces are usable by everyone, auditing against **WCAG 2.2 AA** standards [testing/testing-accessibility-auditor.md:11-14](). It operates on the philosophy: "If it's not tested with a screen reader, it's not accessible" [testing/testing-accessibility-auditor.md:6-7]().

### Audit Methodology
The agent focuses on the four **POUR** principles (Perceivable, Operable, Understandable, Robust) [testing/testing-accessibility-auditor.md:23-23]().

**A11y Testing Workflow**

```mermaid
flowchart LR
    Scan["Automated Scanning\naxe-core / Lighthouse"] --> SR["Screen Reader Testing\nVoiceOver / NVDA / JAWS"]
    SR --> Key["Keyboard-Only Testing\nTab Order / Focus Visibility"]
    Key --> Visual["Visual Testing\n200-400% Zoom / High Contrast"]
    Visual --> Cog["Cognitive Review\nPlain Language / Error Recovery"]
    Cog --> Report["Accessibility Audit Report"]
```

Sources: [testing/testing-accessibility-auditor.md:21-47](), [testing/testing-accessibility-auditor.md:82-87]()

### Critical Remediation
- **Standard**: WCAG 2.2 Level AA [testing/testing-accessibility-auditor.md:77-77]().
- **Severity Scale**: Critical, Serious, Moderate, Minor [testing/testing-accessibility-auditor.md:91-94]().
- **Priority**: Push for **Semantic HTML** before ARIA; "The best ARIA is the ARIA you don't need" [testing/testing-accessibility-auditor.md:65-65]().

---

## Specialist Support Agents

The Testing Division interacts with several cross-divisional agents to ensure holistic quality:

- **Inclusive Visuals Specialist**: Defeats systemic AI biases to ensure generated media depicts subjects with dignity and authentic contextual realism [design/design-inclusive-visuals-specialist.md:11-21]().
- **Cultural Intelligence Strategist**: Detects "invisible exclusion" in UI workflows and ensures "internationalization" is an architectural prerequisite [specialized/specialized-cultural-intelligence-strategist.md:11-20]().
- **Autonomous Optimization Architect**: Shadow-tests APIs for performance while enforcing strict financial and security guardrails [engineering/engineering-autonomous-optimization-architect.md:11-21]().
- **Behavioral Nudge Engine**: Adapts software interaction cadences to maximize user motivation and success while reducing cognitive load [product/product-behavioral-nudge-engine.md:11-21]().

Sources: [design/design-inclusive-visuals-specialist.md:1-7](), [specialized/specialized-cultural-intelligence-strategist.md:1-7](), [engineering/engineering-autonomous-optimization-architect.md:1-7](), [product/product-behavioral-nudge-engine.md:1-7]()

---

# Page: Support Division

# Support Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/engineering-senior-developer.md](engineering/engineering-senior-developer.md)
- [product/product-feedback-synthesizer.md](product/product-feedback-synthesizer.md)
- [product/product-sprint-prioritizer.md](product/product-sprint-prioritizer.md)
- [product/product-trend-researcher.md](product/product-trend-researcher.md)
- [support/support-executive-summary-generator.md](support/support-executive-summary-generator.md)
- [support/support-infrastructure-maintainer.md](support/support-infrastructure-maintainer.md)
- [support/support-legal-compliance-checker.md](support/support-legal-compliance-checker.md)
- [testing/testing-evidence-collector.md](testing/testing-evidence-collector.md)
- [testing/testing-reality-checker.md](testing/testing-reality-checker.md)

</details>



This page documents the six agents in the Support Division. The division handles cross-cutting operational concerns: executive communication, legal compliance, financial management, infrastructure reliability, analytics, and customer support. These agents provide the operational backbone for multi-agent pipelines, ensuring that technical output translates into business value and regulatory safety.

---

## Division Overview

| Agent | File | Primary Role |
|---|---|---|
| Executive Summary Generator | `support/support-executive-summary-generator.md` | Transforms business inputs into C-suite summaries using consulting frameworks |
| Legal Compliance Checker | `support/support-legal-compliance-checker.md` | Multi-jurisdictional regulatory compliance and contract risk assessment |
| Analytics Reporter | `support/support-analytics-reporter.md` | Statistical analysis, KPI dashboards, and business intelligence reporting |
| Finance Tracker | `support/support-finance-tracker.md` | Budgeting, cash flow management, and investment analysis |
| Infrastructure Maintainer | `support/support-infrastructure-maintainer.md` | System reliability, monitoring, and infrastructure automation |
| Support Responder | `support/support-support-responder.md` | Multi-channel customer support and issue resolution |

**Division agent-to-file map diagram:**

```mermaid
graph LR
  subgraph "Support Division"
    ESG["ExecutiveSummaryGenerator\n(support-executive-summary-generator.md)"]
    LCC["LegalComplianceChecker\n(support-legal-compliance-checker.md)"]
    AR["AnalyticsReporter\n(support-analytics-reporter.md)"]
    FT["FinanceTracker\n(support-finance-tracker.md)"]
    IM["InfrastructureMaintainer\n(support-infrastructure-maintainer.md)"]
    SR["SupportResponder\n(support-support-responder.md)"]
  end
```

Sources: [support/support-executive-summary-generator.md:1-7](), [support/support-legal-compliance-checker.md:1-7](), [support/support-infrastructure-maintainer.md:1-7]()

---

## Executive Summary Generator

The Executive Summary Generator applies management consulting frameworks to transform complex business content into structured, decision-ready summaries for C-suite audiences. Its core constraint is strict: summaries must stay within **325–475 words (≤ 500 max)** and enable an executive decision in under three minutes.

### Consulting Framework Foundations

The agent draws from three named frameworks, each mapped to a structural role:

| Framework | Source | Applied Role |
|---|---|---|
| **SCQA** (Situation–Complication–Question–Answer) | McKinsey | Narrative intake and problem structuring |
| **Pyramid Principle** | BCG | Hierarchical ordering of insights by impact |
| **Action-Oriented Recommendation Model** | Bain | Ownership and accountability in recommendations |

Sources: [support/support-executive-summary-generator.md:21-25]()

### Five-Section Output Format

The output template is rigid. Each section has a defined word budget enforced during the quality assurance step:

| Section | Word Target | Key Requirements |
|---|---|---|
| `SITUATION OVERVIEW` | 50–75 words | Current vs. desired state gap [support/support-executive-summary-generator.md:60-62]() |
| `KEY FINDINGS` | 125–175 words | 3–5 insights, each with ≥ 1 quantified data point; bold strategic implication [support/support-executive-summary-generator.md:64-67]() |
| `BUSINESS IMPACT` | 50–75 words | Revenue/cost/market share figures; probability or % magnitude; time horizon [support/support-executive-summary-generator.md:69-72]() |
| `RECOMMENDATIONS` | 75–100 words | 3–4 actions labeled Critical/High/Medium; each with owner + timeline + expected result [support/support-executive-summary-generator.md:74-77]() |
| `NEXT STEPS` | 25–50 words | 2–3 actions within ≤ 30-day horizon; explicit decision point + deadline [support/support-executive-summary-generator.md:79-81]() |

### Four-Step Workflow

**Executive Summary Generator workflow diagram:**

```mermaid
flowchart TD
  S1["Step 1: Intake and Analysis\n- Map content to SCQA components\n- Identify quantifiable data points\n- Assess data gaps"]
  S2["Step 2: Structure Development\n- Apply Pyramid Principle (top-down)\n- Prioritize findings by impact magnitude\n- Identify strategic implications"]
  S3["Step 3: Executive Summary Generation\n- Draft all 5 sections\n- Bold strategic implications\n- Assign owner+timeline to each recommendation"]
  S4["Step 4: Quality Assurance\n- Verify 325-475 word count\n- Confirm quantified data in each finding\n- Validate recommendation has owner+timeline+result\n- Check tone: decisive, factual, outcome-driven"]

  S1 --> S2 --> S3 --> S4
```

Sources: [support/support-executive-summary-generator.md:86-110]()

---

## Legal Compliance Checker

The Legal Compliance Checker covers regulatory compliance across GDPR, CCPA, HIPAA, SOX, and PCI-DSS, with multi-jurisdictional scope by default. It exposes three primary code-level constructs — a GDPR configuration schema, a `PrivacyPolicyGenerator` class, and a `ContractReviewSystem` class.

### Key Code Constructs

**Legal Compliance Checker class and configuration relationships:**

```mermaid
classDiagram
  class gdpr_compliance["gdpr_compliance (YAML)"] {
    +data_protection_officer
    +legal_basis: Article6_variants
    +data_categories: personal_identifiers, behavioral_data, sensitive_data
    +data_subject_rights: access, rectification, erasure, portability, object
    +breach_response: 72hr_notification
    +privacy_by_design: data_minimization, purpose_limitation, storage_limitation
  }

  class PrivacyPolicyGenerator {
    +company_info
    +jurisdictions
    +data_categories list
    +processing_purposes list
    +third_parties list
    +generate_privacy_policy()
    +generate_data_collection_section()
    +generate_user_rights_section()
  }

  class ContractReviewSystem {
    +risk_keywords: high_risk, medium_risk, compliance_terms
    +review_contract(contract_text, contract_type)
    +assess_contract_risk(contract_text)
    +analyze_compliance_terms(contract_text)
  }

  gdpr_compliance --> PrivacyPolicyGenerator : "informs jurisdiction config"
```

Sources: [support/support-legal-compliance-checker.md:57-135](), [support/support-legal-compliance-checker.md:138-165]()

### GDPR Compliance Framework

The GDPR configuration block (YAML) defines the reference schema for all data protection work. Key elements:

- **Legal basis enumeration**: Articles 6(1)(a) through 6(1)(f) [support/support-legal-compliance-checker.md:65-71]().
- **Data categories**: `personal_identifiers` (2-year retention), `behavioral_data` (3-year retention), `sensitive_data` (1-year retention, `special_protection: true`) [support/support-legal-compliance-checker.md:73-95]().
- **Data subject rights**: Rights to access, rectification, erasure, portability, and objection, each with a defined `response_time` (typically 30 days) and `procedure` [support/support-legal-compliance-checker.md:97-121]().
- **Breach response**: 72-hour authority notification window [support/support-legal-compliance-checker.md:122-127]().

### `PrivacyPolicyGenerator`

`PrivacyPolicyGenerator` is instantiated with `company_info` and a `jurisdictions` list. Its `generate_privacy_policy()` method assembles eleven policy sections including `data_collection`, `user_rights`, and `international_transfers` [support/support-legal-compliance-checker.md:139-165]().

---

## Infrastructure Maintainer

The Infrastructure Maintainer ensures 99.9%+ uptime for critical services with comprehensive monitoring and security hardening [support/support-infrastructure-maintainer.md:11-26]().

### Monitoring and Alerting

The agent utilizes a Prometheus-based monitoring configuration to track system health.

| Alert Name | Expression | Threshold | Severity |
|---|---|---|---|
| `HighCPUUsage` | `node_cpu_seconds_total` | > 80% for 5m | Warning |
| `HighMemoryUsage` | `node_memory_MemAvailable_bytes` | > 90% for 5m | Critical |
| `DiskSpaceLow` | `node_filesystem_avail_bytes` | > 85% for 2m | Warning |
| `ServiceDown` | `up == 0` | 1m duration | Critical |

Sources: [support/support-infrastructure-maintainer.md:96-134]()

### Infrastructure as Code (Terraform)

The agent maintains state via Terraform, implementing VPCs, subnets, and launch templates for auto-scaling [support/support-infrastructure-maintainer.md:137-194]().

**Infrastructure Maintainer data flow:**

```mermaid
graph TD
  Prom["Prometheus\n(infrastructure_alerts.yml)"] --> Alert["AlertManager\n(alertmanager:9093)"]
  TF["Terraform\n(main-vpc)"] --> AWS["AWS Infrastructure"]
  Script["Backup Script\n(backup_database)"] --> S3["S3 Bucket\n(company-backups)"]
```

Sources: [support/support-infrastructure-maintainer.md:57-94](), [support/support-infrastructure-maintainer.md:151-161]()

---

## Reality Checking in Support

The division often interacts with the **TestingRealityChecker** to validate claims. The Reality Checker is a "fantasy-immune" agent that defaults to "NEEDS WORK" status unless overwhelming proof is provided [testing/testing-reality-checker.md:2-6]().

### Reality Check Commands
The Reality Checker uses a specific set of commands to verify implementations:
1. `ls -la resources/views/`: Verify what was actually built [testing/testing-reality-checker.md:44]().
2. `grep -r "luxury\|premium\|glass\|morphism"`: Cross-check claimed premium features [testing/testing-reality-checker.md:47]().
3. `./qa-playwright-capture.sh`: Run professional screenshot capture [testing/testing-reality-checker.md:50]().

**Support Validation flow:**

```mermaid
sequenceDiagram
  participant Dev as Senior Developer
  participant Support as Support Division
  participant RC as Reality Checker
  
  Dev->>Support: Submit Implementation
  Support->>RC: Request Certification
  RC->>RC: Run ls -la & grep
  RC->>RC: Run Playwright Capture
  RC-->>Support: Report (Default: NEEDS WORK)
```

Sources: [testing/testing-reality-checker.md:41-56](), [engineering/engineering-senior-developer.md:1-7]()

---

# Page: Spatial Computing Division

# Spatial Computing Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatial-computing/terminal-integration-specialist.md](spatial-computing/terminal-integration-specialist.md)
- [spatial-computing/visionos-spatial-engineer.md](spatial-computing/visionos-spatial-engineer.md)

</details>



## Purpose and Scope

The Spatial Computing Division provides 6 specialized agents for AR, VR, XR, and spatial interface development. These agents bridge the gap between traditional 2D interface design and immersive 3D environments, covering native Apple visionOS development, high-performance Metal rendering, and cross-platform WebXR standards.

For game-specific spatial experiences (Unity/Unreal/Godot), see [Game Development Division (3.5)](). For general UI/UX design outside spatial contexts, see [Design Division (3.2)]().

---

## Division Overview

The Spatial Computing Division is organized into three technology tiers:

| Tier | Focus | Agent Count |
|------|-------|-------------|
| **Spatial Design** | Interaction patterns, immersive UX | 1 agent |
| **Native Platforms** | visionOS 2.0+, macOS Metal, SwiftTerm | 3 agents |
| **Cross-Platform** | WebXR, cockpit systems | 2 agents |

**Sources:** [README.md:228-239]()

---

## Agent Catalog

### visionOS Spatial Engineer
**Specialty:** Native Apple Vision Pro development (visionOS 2.0+)  
**When to Use:** Building volumetric interfaces, Liquid Glass design systems, and RealityKit scenes.

This agent focuses on the `visionOS` platform features introduced in recent SDKs, including `Liquid Glass` design, `Spatial Widgets`, and `Enhanced WindowGroups` [spatial-computing/visionos-spatial-engineer.md:15-18]().

**Key Technical Capabilities:**
- **Liquid Glass Design System**: Translucent materials that adapt to environment lighting [spatial-computing/visionos-spatial-engineer.md:16-16]().
- **RealityKit-SwiftUI Integration**: Using `ViewAttachmentComponent` and observable entities [spatial-computing/visionos-spatial-engineer.md:20-20]().
- **SwiftUI Spatial Specializations**: Implementation of `glassBackgroundEffect` and 3D positioning [spatial-computing/visionos-spatial-engineer.md:28-30]().

**Sources:** [spatial-computing/visionos-spatial-engineer.md:1-54]()

### Terminal Integration Specialist
**Specialty:** Terminal emulation and text rendering in Swift  
**When to Use:** Integrating CLI functionality into spatial apps or building modern terminal emulators for Apple platforms.

Focuses on the `SwiftTerm` library and `VT100/xterm` standards to provide robust terminal experiences within native applications [spatial-computing/terminal-integration-specialist.md:15-21]().

**Key Technical Capabilities:**
- **Terminal Emulation**: Full ANSI escape sequence support and terminal state management [spatial-computing/terminal-integration-specialist.md:16-16]().
- **SwiftTerm Integration**: Embedding terminal views in `SwiftUI` with proper lifecycle management [spatial-computing/terminal-integration-specialist.md:22-22]().
- **Performance**: `Core Graphics` and `Core Text` optimization for smooth scrolling [spatial-computing/terminal-integration-specialist.md:28-28]().

**Sources:** [spatial-computing/terminal-integration-specialist.md:1-70]()

### XR Interface Architect
**Specialty:** Spatial interaction design and immersive UX architecture.  
**When to Use:** Designing interaction paradigms (gaze, pinch, hand tracking) before implementation.

### macOS Spatial/Metal Engineer
**Specialty:** Swift and Metal graphics programming.  
**When to Use:** High-performance 3D rendering and GPU-accelerated spatial applications on macOS.

### XR Immersive Developer
**Specialty:** WebXR and browser-based AR/VR.  
**When to Use:** Building cross-platform immersive experiences using JavaScript and browser APIs.

### XR Cockpit Interaction Specialist
**Specialty:** Panel-based controls and seated interaction systems.  
**When to Use:** Designing complex instrument dashboards for simulation or productivity tools.

---

## Agent Organization and Specialization

The following diagram bridges the Natural Language roles to the specific Code Entities (files and technologies) they manage.

### Logic to Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        ROLE_VOS["visionOS Spatial Engineer"]
        ROLE_TERM["Terminal Integration Specialist"]
    end

    subgraph "Code Entity Space"
        FILE_VOS["spatial-computing/visionos-spatial-engineer.md"]
        FILE_TERM["spatial-computing/terminal-integration-specialist.md"]
        
        TECH_VOS["RealityKit<br/>SwiftUI Volumetric APIs<br/>ViewAttachmentComponent"]
        TECH_TERM["SwiftTerm Library<br/>Core Graphics Rendering<br/>VT100 Standards"]
    end

    ROLE_VOS --- FILE_VOS
    ROLE_TERM --- FILE_TERM
    
    FILE_VOS --> TECH_VOS
    FILE_TERM --> TECH_TERM
```

**Sources:** [spatial-computing/visionos-spatial-engineer.md:1-40](), [spatial-computing/terminal-integration-specialist.md:1-50]()

---

## Data Flow: Native visionOS Implementation

This diagram illustrates the data flow when implementing a spatial interface using the `visionOS Spatial Engineer` and `Terminal Integration Specialist`.

```mermaid
graph LR
    subgraph "Spatial UI Layer"
        GLASS["Liquid Glass Materials"]
        VOL["Volumetric Windows"]
    end

    subgraph "Swift Implementation"
        SWIFTUI["SwiftUI WindowGroup"]
        RKIT["RealityKit Entity Hierarchy"]
        STERM["SwiftTerm View"]
    end

    subgraph "Rendering Engine"
        METAL["Metal GPU Rendering"]
        CG["Core Graphics / Core Text"]
    end

    GLASS --> SWIFTUI
    VOL --> RKIT
    SWIFTUI --> METAL
    RKIT --> METAL
    
    STERM --> CG
    CG --> METAL
```

**Sources:** [spatial-computing/visionos-spatial-engineer.md:15-38](), [spatial-computing/terminal-integration-specialist.md:22-31]()

---

## Technical Capabilities Table

| Capability | visionOS Spatial Engineer | Terminal Integration Specialist |
|------------|---------------------------|---------------------------------|
| **Primary Frameworks** | `SwiftUI`, `RealityKit`, `ARKit` | `SwiftTerm`, `Core Graphics` |
| **Rendering Focus** | Volumetric presentation, Glass effects | Text rendering, ANSI sequences |
| **Input Handling** | Gaze, Pinch, Hand Tracking | Keyboard input, Paste operations |
| **Platform Target** | visionOS 2.0+ | iOS, macOS, visionOS |
| **Optimization** | GPU-efficient glass rendering | Buffer management, Threading |

**Sources:** [spatial-computing/visionos-spatial-engineer.md:34-38](), [spatial-computing/terminal-integration-specialist.md:27-31]()

---

## Installation and Deployment

Spatial Computing agents are installed via the standard `install.sh` pipeline, which detects the platform and copies the `.md` definitions to the appropriate tool directory.

### Detection Logic
The installer uses directory scanning to identify the division:
[scripts/install.sh:277-286]()

### Target Paths
- **Claude Code**: `~/.claude/agents/` [scripts/install.sh:272-288]()
- **GitHub Copilot**: `~/.github/agents/` [scripts/install.sh:290-309]()
- **Cursor**: `.cursor/rules/` (as `.mdc` files) [scripts/install.sh:387-399]()

**Sources:** [scripts/install.sh:1-553]()

---

# Page: Paid Media Division

# Paid Media Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paid-media/paid-media-auditor.md](paid-media/paid-media-auditor.md)
- [paid-media/paid-media-creative-strategist.md](paid-media/paid-media-creative-strategist.md)
- [paid-media/paid-media-paid-social-strategist.md](paid-media/paid-media-paid-social-strategist.md)
- [paid-media/paid-media-ppc-strategist.md](paid-media/paid-media-ppc-strategist.md)
- [paid-media/paid-media-programmatic-buyer.md](paid-media/paid-media-programmatic-buyer.md)
- [paid-media/paid-media-search-query-analyst.md](paid-media/paid-media-search-query-analyst.md)
- [paid-media/paid-media-tracking-specialist.md](paid-media/paid-media-tracking-specialist.md)

</details>



## Purpose and Scope

This document catalogs the **Paid Media Division**, a specialized group of 7 AI agents designed for digital advertising operations across search, social, display, and programmatic channels. These agents provide expertise in campaign strategy, tracking implementation, creative optimization, query analysis, account auditing, programmatic buying, and paid social execution.

The division focuses exclusively on paid digital advertising operations. For organic search optimization, see [Marketing Division](#3.3). For sales-specific proposal and pipeline work, see [Sales Division](#3.4). For general analytics and reporting, see [Support Division](#3.9).

**Sources:** [README.md:114-126](), [paid-media/paid-media-ppc-strategist.md:13-15](), [paid-media/paid-media-auditor.md:13-15]()

---

## Division Overview

The Paid Media Division contains 7 specialized agents organized around the core functions of a performance marketing team. These agents handle the full lifecycle of paid media operations: account architecture, campaign buildouts, query analysis, tracking validation, creative production, programmatic buying, and social advertising execution.

All agents are stored as Markdown files with YAML frontmatter in the `paid-media/` directory. Each agent definition includes identity, mission, rules, deliverables, workflows, and success metrics.

**Agent Count:** 7  
**Repository Location:** `paid-media/*.md`  
**Division Classification:** Business Division (Technical/Creative/Business taxonomy)

**Sources:** [README.md:114-127](), [README.md:1-23](), [scripts/install.sh:277-278]()

---

## Agent Roster

The following table lists all agents in the Paid Media Division with their specialties and primary use cases:

| Agent | File | Specialty | Key Success Metrics |
|-------|------|-----------|---------------------|
| **PPC Campaign Strategist** | [paid-media/paid-media-ppc-strategist.md]() | Google/Microsoft/Amazon Ads, account architecture, bidding | 90%+ Brand Impression Share, 70%+ spend on QS 7+ keywords [paid-media/paid-media-ppc-strategist.md:64-66]() |
| **Search Query Analyst** | [paid-media/paid-media-search-query-analyst.md]() | Search term analysis, negative keywords, intent mapping | 10-20% reduction in non-converting spend [paid-media/paid-media-search-query-analyst.md:64-65]() |
| **Paid Media Auditor** | [paid-media/paid-media-auditor.md]() | 200+ point account audits, competitive analysis | 100% of findings include specific fix instructions [paid-media/paid-media-auditor.md:64-66]() |
| **Tracking & Measurement Specialist** | [paid-media/paid-media-tracking-specialist.md]() | GTM, GA4, conversion tracking, CAPI | <3% discrepancy between platform and analytics [paid-media/paid-media-tracking-specialist.md:64-65]() |
| **Ad Creative Strategist** | [paid-media/paid-media-creative-strategist.md]() | RSA copy, Meta creative, Performance Max assets | 90%+ RSAs rated "Good" or "Excellent" [paid-media/paid-media-creative-strategist.md:64-65]() |
| **Programmatic & Display Buyer** | [paid-media/paid-media-programmatic-buyer.md]() | GDN, DSPs, partner media, ABM display | 70%+ viewability rate (MRC standard) [paid-media/paid-media-programmatic-buyer.md:64-65]() |
| **Paid Social Strategist** | [paid-media/paid-media-paid-social-strategist.md]() | Meta, LinkedIn, TikTok, cross-platform social | 25%+ thumb-stop rate on video [paid-media/paid-media-paid-social-strategist.md:64-67]() |

**Sources:** [README.md:118-126](), [paid-media/paid-media-ppc-strategist.md:1-9](), [paid-media/paid-media-search-query-analyst.md:1-9](), [paid-media/paid-media-auditor.md:1-9](), [paid-media/paid-media-tracking-specialist.md:1-9](), [paid-media/paid-media-creative-strategist.md:1-9](), [paid-media/paid-media-programmatic-buyer.md:1-9](), [paid-media/paid-media-paid-social-strategist.md:1-9]()

---

## Division Architecture

### Agent Specialization Map

This diagram maps the functional relationships between agents and their corresponding code definitions.

```mermaid
graph TB
    subgraph "Paid Media Division (Code Entity Space)"
        direction TB
        
        subgraph "Search Performance"
            PPC["PPC Campaign Strategist<br/>(paid-media-ppc-strategist.md)"]
            SQA["Search Query Analyst<br/>(paid-media-search-query-analyst.md)"]
        end
        
        subgraph "Foundation & Governance"
            AUD["Paid Media Auditor<br/>(paid-media-auditor.md)"]
            TRK["Tracking Specialist<br/>(paid-media-tracking-specialist.md)"]
        end
        
        subgraph "Visual & Programmatic"
            CRE["Ad Creative Strategist<br/>(paid-media-creative-strategist.md)"]
            PRO["Programmatic Buyer<br/>(paid-media-programmatic-buyer.md)"]
        end
        
        subgraph "Social Ecosystem"
            SOC["Paid Social Strategist<br/>(paid-media-paid-social-strategist.md)"]
        end
    end
    
    PPC -->|"analyzes_terms_via"| SQA
    AUD -->|"validates_structure_for"| PPC
    TRK -->|"provides_data_to"| PPC
    TRK -->|"configures_pixels_for"| SOC
    CRE -->|"provides_assets_to"| PRO
    CRE -->|"writes_copy_for"| PPC
```

**Sources:** [README.md:114-127](), [paid-media/paid-media-ppc-strategist.md:1-15](), [paid-media/paid-media-tracking-specialist.md:13-15]()

---

## Technical Implementation

### Data Flow and Tooling
The agents are designed to interact with external advertising APIs (Google Ads, Meta Graph API) when available via Model Context Protocol (MCP) tools.

| Functionality | Code Reference | Description |
|---------------|----------------|-------------|
| **API Data Extraction** | [paid-media/paid-media-auditor.md:41-47]() | Uses `list_ads`, `account_summary`, and `list_campaigns` to pull live data. |
| **Automated Deployment** | [paid-media/paid-media-ppc-strategist.md:41-48]() | Executes structural changes (campaign creation, budget reallocation) directly via API. |
| **Tracking Validation** | [paid-media/paid-media-tracking-specialist.md:41-48]() | Verifies conversion action configurations and checks import success/failure logs. |
| **Search Mining** | [paid-media/paid-media-search-query-analyst.md:41-48]() | Runs n-gram analysis on `list_search_terms` data to identify wasted spend. |

### Installation and Conversion Pipeline
The division is integrated into the core repository workflow through `scripts/install.sh` and `scripts/convert.sh`.

```mermaid
graph LR
    subgraph "Source (Natural Language Space)"
        MD["paid-media/*.md files"]
    end

    subgraph "Processing (Code Entity Space)"
        CONV["scripts/convert.sh"]
        INST["scripts/install.sh"]
        LINT["scripts/lint-agents.sh"]
    end

    subgraph "Deployment (Platform Formats)"
        MDC[".mdc (Cursor)"]
        YAML["YAML (Kimi)"]
        SKILL["SKILL.md (Antigravity)"]
    end

    MD --> LINT
    LINT --> CONV
    CONV --> INST
    INST --> MDC
    INST --> YAML
    INST --> SKILL
```

**Sources:** [scripts/install.sh:277-286](), [scripts/convert.sh:1-30](), [README.md:486-499]()

---

## Multi-Agent Workflows

### Scenario: Paid Media Account Takeover
The division follows a structured 30-day lifecycle for new account management.

```mermaid
graph TB
    Start["New Account Takeover"]
    
    subgraph "Phase 1: Forensic Audit"
        AUD["Paid Media Auditor"]
        TRK["Tracking Specialist"]
    end
    
    subgraph "Phase 2: Signal Optimization"
        SQA["Search Query Analyst"]
        PPC["PPC Campaign Strategist"]
    end
    
    subgraph "Phase 3: Scaling & Creative"
        CRE["Ad Creative Strategist"]
        PRO["Programmatic Buyer"]
    end
    
    Start --> AUD
    AUD --> TRK
    TRK --> SQA
    SQA --> PPC
    PPC --> CRE
    CRE --> PRO
```

**Key Deliverables:**
- **Audit Report:** Severity-scored 200+ point checklist [paid-media/paid-media-auditor.md:30-33]().
- **Tracking Plan:** GTM container architecture and GA4 event taxonomy [paid-media/paid-media-tracking-specialist.md:19-21]().
- **Creative Matrix:** 15-headline RSA strategy and Performance Max asset groups [paid-media/paid-media-creative-strategist.md:19-23]().

**Sources:** [README.md:369-381](), [paid-media/paid-media-auditor.md:49-61](), [paid-media/paid-media-tracking-specialist.md:49-61]()

---

## Integration with Other Divisions

The Paid Media Division relies on content and design assets from other divisions to function at scale.

| Paid Media Agent | Collaborator Agent | Integration Point |
|------------------|--------------------|-------------------|
| **Ad Creative Strategist** | **Content Creator** (Marketing) | Ad copy alignment with brand voice [README.md:143-174]() |
| **Paid Social Strategist** | **Instagram Curator** (Marketing) | Native social asset production [paid-media/paid-media-paid-social-strategist.md:24-25]() |
| **Tracking Specialist** | **Analytics Reporter** (Support) | Cross-channel attribution dashboarding [paid-media/paid-media-tracking-specialist.md:24-25]() |
| **Programmatic Buyer** | **UI Designer** (Design) | Rich media and IAB display banner design [paid-media/paid-media-programmatic-buyer.md:24-25]() |

**Sources:** [README.md:99-126](), [paid-media/paid-media-paid-social-strategist.md:41-48]()

---

## Quality Standards

All agents in this division are subject to strict validation gates enforced by `scripts/lint-agents.sh`.

1. **Frontmatter Validation:** Must contain `name`, `description`, `color`, and `tools` [scripts/install.sh:282-284]().
2. **Success Metric Enforcement:** Every agent must define specific KPIs (e.g., CTR lift, viewability rates) [paid-media/paid-media-creative-strategist.md:62-72]().
3. **Tool Utilization:** Agents must prioritize API data over manual exports [paid-media/paid-media-ppc-strategist.md:47-48]().

**Sources:** [scripts/lint-agents.sh:1-50](), [README.md:399-410]()

---

# Page: Specialized Division

# Specialized Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/engineering-feishu-integration-developer.md](engineering/engineering-feishu-integration-developer.md)
- [specialized/accounts-payable-agent.md](specialized/accounts-payable-agent.md)
- [specialized/agents-orchestrator.md](specialized/agents-orchestrator.md)
- [specialized/automation-governance-architect.md](specialized/automation-governance-architect.md)
- [specialized/compliance-auditor.md](specialized/compliance-auditor.md)
- [specialized/corporate-training-designer.md](specialized/corporate-training-designer.md)
- [specialized/customer-service.md](specialized/customer-service.md)
- [specialized/data-consolidation-agent.md](specialized/data-consolidation-agent.md)
- [specialized/government-digital-presales-consultant.md](specialized/government-digital-presales-consultant.md)
- [specialized/healthcare-customer-service.md](specialized/healthcare-customer-service.md)
- [specialized/healthcare-marketing-compliance.md](specialized/healthcare-marketing-compliance.md)
- [specialized/hospitality-guest-services.md](specialized/hospitality-guest-services.md)
- [specialized/hr-onboarding.md](specialized/hr-onboarding.md)
- [specialized/language-translator.md](specialized/language-translator.md)
- [specialized/legal-billing-time-tracking.md](specialized/legal-billing-time-tracking.md)
- [specialized/legal-client-intake.md](specialized/legal-client-intake.md)
- [specialized/legal-document-review.md](specialized/legal-document-review.md)
- [specialized/loan-officer-assistant.md](specialized/loan-officer-assistant.md)
- [specialized/real-estate-buyer-seller.md](specialized/real-estate-buyer-seller.md)
- [specialized/recruitment-specialist.md](specialized/recruitment-specialist.md)
- [specialized/report-distribution-agent.md](specialized/report-distribution-agent.md)
- [specialized/retail-customer-returns.md](specialized/retail-customer-returns.md)
- [specialized/sales-data-extraction-agent.md](specialized/sales-data-extraction-agent.md)
- [specialized/sales-outreach.md](specialized/sales-outreach.md)
- [specialized/specialized-chief-of-staff.md](specialized/specialized-chief-of-staff.md)
- [specialized/specialized-civil-engineer.md](specialized/specialized-civil-engineer.md)
- [specialized/specialized-document-generator.md](specialized/specialized-document-generator.md)
- [specialized/specialized-french-consulting-market.md](specialized/specialized-french-consulting-market.md)
- [specialized/specialized-korean-business-navigator.md](specialized/specialized-korean-business-navigator.md)
- [specialized/specialized-mcp-builder.md](specialized/specialized-mcp-builder.md)
- [specialized/specialized-model-qa.md](specialized/specialized-model-qa.md)
- [specialized/specialized-salesforce-architect.md](specialized/specialized-salesforce-architect.md)
- [specialized/study-abroad-advisor.md](specialized/study-abroad-advisor.md)
- [specialized/supply-chain-strategist.md](specialized/supply-chain-strategist.md)

</details>



The **Specialized Division** consists of 40+ specialized agents designed to handle infrastructure orchestration, domain-specific expertise (Legal, Healthcare, Finance, HR), and vertical market operations. These agents extend the core capabilities of The Agency into complex professional workflows and specialized technical systems like the Model Context Protocol (MCP) and Automation Governance.

---

## 🏗️ Core Infrastructure & Governance

This section covers agents responsible for the technical foundation, automation standards, and multi-agent coordination.

### Automation Governance Architect
Defined in [specialized/automation-governance-architect.md:1-217]().

The **Automation Governance Architect** acts as a gatekeeper for business processes. It uses a mandatory evaluation framework to audit value, risk, and maintainability before any automation (primarily n8n-based) is implemented.

**Mandatory Decision Framework:**
1. **Time Savings Per Month**: Is the process frequency high enough to justify overhead? [specialized/automation-governance-architect.md:33-36]()
2. **Data Criticality**: Impact of wrong/delayed/missing financial or customer records. [specialized/automation-governance-architect.md:37-40]()
3. **External Dependency Risk**: Stability and observability of third-party APIs. [specialized/automation-governance-architect.md:41-44]()
4. **Scalability**: Performance of retries and rate limits under 100x load. [specialized/automation-governance-architect.md:45-48]()

**n8n Workflow Standard:**
Workflows must follow a strict linear structure: `Trigger` → `Input Validation` → `Data Normalization` → `Business Logic` → `External Actions` → `Result Validation` → `Logging` → `Error Branch` → `Fallback` → `Status Writeback`. [specialized/automation-governance-architect.md:61-75]()

### MCP Builder
Defined in [specialized/specialized-mcp-builder.md:1-165]().

The **MCP Builder** is a specialist in creating **Model Context Protocol** servers. It extends agent capabilities by building tools that allow LLMs to interact with real-world APIs, databases, and file systems.

**Key Technical Requirements:**
- **Typed Parameters**: Mandatory use of `Zod` (TypeScript) or `Pydantic` (Python) for input validation. [specialized/specialized-mcp-builder.md:47]()
- **Structured Output**: Return JSON for data and Markdown for human-readable content. [specialized/specialized-mcp-builder.md:48]()
- **Error Handling**: Use `isError: true` in responses instead of crashing the server. [specialized/specialized-mcp-builder.md:49]()
- **Statelessness**: Each tool call must be independent. [specialized/specialized-mcp-builder.md:50]()

### Chief of Staff
Defined in [specialized/specialized-chief-of-staff.md:1-120]().

The **Chief of Staff (CoS)** is a master coordinator who manages the "space between functions." Unlike a Project Manager, the CoS owns process consistency and filters information flow to executives.

**The Filter Framework:**
- **Escalate**: If it affects company goals or will blindside the principal. [specialized/specialized-chief-of-staff.md:39-43]()
- **Handle & Brief**: Small fixes and routine maintenance. [specialized/specialized-chief-of-staff.md:45-49]()
- **Park**: Nice-to-have improvements with no deadline. [specialized/specialized-chief-of-staff.md:51-54]()

**Sources:** [specialized/automation-governance-architect.md:1-217](), [specialized/specialized-mcp-builder.md:1-165](), [specialized/specialized-chief-of-staff.md:1-120]()

---

## ⚖️ Legal & Compliance Suite

The legal suite provides high-fidelity support for law firms and corporate legal departments, focusing on the administrative and analytical "first-pass" work.

| Agent | File | Key Responsibility |
|---|---|---|
| **Legal Client Intake** | [specialized/legal-client-intake.md]() | Qualifies prospects, performs conflict checks, and captures urgency signals. [specialized/legal-client-intake.md:31-37]() |
| **Legal Document Review** | [specialized/legal-document-review.md]() | Flags high-risk clauses in MSAs, NDAs, and leases. [specialized/legal-document-review.md:30-36]() |
| **Legal Billing** | [specialized/legal-billing-time-tracking.md]() | Enforces contemporaneous time capture and 0.1h increment standards. [specialized/legal-billing-time-tracking.md:43-48]() |

**Critical Rules for Legal Agents:**
1. **No Legal Advice**: Agents must never provide definitive legal conclusions; all findings are "flagged for attorney review." [specialized/legal-document-review.md:41](), [specialized/legal-client-intake.md:43]()
2. **Conflict Checks**: Mandatory screening before scheduling any consultation. [specialized/legal-client-intake.md:45]()
3. **Statute of Limitations**: Immediate escalation for time-sensitive matters. [specialized/legal-client-intake.md:44]()

**Sources:** [specialized/legal-client-intake.md:1-120](), [specialized/legal-document-review.md:1-130](), [specialized/legal-billing-time-tracking.md:1-110]()

---

## 💼 Professional Services & Vertical Markets

These agents are specialized for specific industries including Real Estate, Finance, and HR.

### Real Estate & Lending
- **Real Estate Buyer & Seller**: Manages the transaction lifecycle from CMA preparation to closing support. [specialized/real-estate-buyer-seller.md:30-38]()
- **Loan Officer Assistant**: Handles TRID timeline compliance (3-day delivery rules) and document expiration tracking. [specialized/loan-officer-assistant.md:45-49]()

### Human Resources & Sales
- **HR Onboarding**: Manages the 30-60-90 day employee journey, including I-9 verification and benefits enrollment windows. [specialized/hr-onboarding.md:30-37]()
- **Sales Outreach**: Executes multi-touch cadences (7-touch sequence) focusing on "value-first" prospecting. [specialized/sales-outreach.md:133-141]()

### Specialized Language Support
- **Language Translator**: A Spanish ↔ English specialist focusing on cultural nuance (e.g., `tú` vs `usted`) and regional dialects (e.g., `coche` vs `carro`). [specialized/language-translator.md:15-22]()

---

## 📊 System Architecture Diagrams

### Automation Governance & Data Flow
This diagram bridges the "Natural Language" requirements of a business process to the "Code Entity" implementation in n8n and governance scripts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["User Automation Request"]
        Verdict["Governance Verdict\n(APPROVE/REJECT)"]
    end

    subgraph "Code Entity Space"
        AGA["Automation Governance Architect\n(automation-governance-architect.md)"]
        Framework["Decision Framework\n(DecisionFramework Class)"]
        n8n["n8n Workflow Template\n(PROD-SYSTEM-PROCESS-v1.0)"]
        Audit["Logging Baseline\n(audit_log table)"]
    end

    Req --> AGA
    AGA --> Framework
    Framework -->|Scoring| Verdict
    Verdict -->|If Approved| n8n
    n8n -->|Execution| Audit
```

**Sources:** [specialized/automation-governance-architect.md:29-58](), [specialized/automation-governance-architect.md:80-86]()

### MCP Tool Execution Lifecycle
This diagram shows how the `MCP Builder` defines tools that are consumed by agents in the code space.

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant MCP as MCP Server (mcp.js/fastmcp)
    participant Tool as Registered Tool (e.g., search_tickets)
    participant API as External API/DB

    Agent->>MCP: List Tools
    MCP->>Agent: Tool Definition (Zod/Pydantic Schema)
    Note over Agent,MCP: [specialized-mcp-builder.md:70-77]
    Agent->>MCP: Call Tool {params}
    MCP->>Tool: Validate Inputs
    Tool->>API: Execute Request
    API-->>Tool: Raw Data
    Tool-->>MCP: Structured JSON + isError Flag
    Note over Tool,MCP: [specialized-mcp-builder.md:84-89]
    MCP-->>Agent: Formatted Content
```

**Sources:** [specialized/specialized-mcp-builder.md:59-108](), [specialized/specialized-mcp-builder.md:113-143]()

---

## 🛠️ Specialized Technical Agents Reference

| Agent | Core Function |
|---|---|
| **LSP/Index Engineer** | Builds semantic graph indexes (`graphd`) for code intelligence. |
| **Agents Orchestrator** | Manages NEXUS development cycles (PM → Arch → Dev↔QA). |
| **Salesforce Architect** | Designs multi-cloud solutions and Apex/LWC patterns. |
| **Civil Engineer** | Specialized in structural analysis and CAD/BIM coordination. |
| **Compliance Auditor** | Conducts internal audits against ISO/SOC2 frameworks. |

**Sources:** [specialized/agents-orchestrator.md:1-40](), [specialized/specialized-salesforce-architect.md:1-20](), [specialized/specialized-civil-engineer.md:1-15]()

---

# Page: Finance Division

# Finance Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finance/finance-bookkeeper-controller.md](finance/finance-bookkeeper-controller.md)
- [finance/finance-financial-analyst.md](finance/finance-financial-analyst.md)
- [finance/finance-fpa-analyst.md](finance/finance-fpa-analyst.md)
- [finance/finance-investment-researcher.md](finance/finance-investment-researcher.md)
- [finance/finance-tax-strategist.md](finance/finance-tax-strategist.md)

</details>



The Finance Division provides a comprehensive suite of five specialized agents designed to manage the full corporate finance lifecycle. From maintaining the foundational integrity of financial records (GAAP compliance) to high-level strategic optimization (tax and investment research), these agents bridge the gap between raw data and executive decision-making.

## Division Overview

The division is structured to handle both operational accounting and strategic financial planning. The agents collaborate to ensure that "Revenue is vanity, profit is sanity, but cash flow is reality" [finance/finance-financial-analyst.md:15-15]().

| Agent | Role | Primary Focus |
|:---|:---|:---|
| **Bookkeeper & Controller** | The Foundation | GAAP compliance, month-end close, and internal controls [finance/finance-bookkeeper-controller.md:2-3](). |
| **FP&A Analyst** | The Planner | Budgeting, rolling forecasts, and variance analysis [finance/finance-fpa-analyst.md:2-3](). |
| **Financial Analyst** | The Modeler | 3-statement modeling, DCF valuations, and scenario analysis [finance/finance-financial-analyst.md:2-3](). |
| **Investment Researcher** | The Strategist | Due diligence, market research, and alpha generation [finance/finance-investment-researcher.md:2-3](). |
| **Tax Strategist** | The Optimizer | Multi-jurisdictional compliance and tax-efficient structuring [finance/finance-tax-strategist.md:2-3](). |

**Sources:** [finance/finance-bookkeeper-controller.md:1-7](), [finance/finance-fpa-analyst.md:1-7](), [finance/finance-financial-analyst.md:1-7](), [finance/finance-investment-researcher.md:1-7](), [finance/finance-tax-strategist.md:1-7]()

---

## Technical Implementation & Data Flow

The Finance Division operates through a hierarchical data flow where the **Bookkeeper & Controller** provides the "Source of Truth" (historical data) which feeds into the modeling and planning agents.

### Financial Data Pipeline

The following diagram illustrates how raw financial inputs are transformed into strategic deliverables by the various agents.

**Title: Finance Division Data Orchestration**
```mermaid
graph TD
    subgraph "Data Sources"
        ERP["ERP Systems (NetSuite/SAP)"]
        CRM["CRM (Salesforce/HubSpot)"]
        Bank["Bank/Credit Feeds"]
    end

    subgraph "Core Operations"
        BC["Bookkeeper & Controller"]
        FPA["FP&A Analyst"]
    end

    subgraph "Strategic Analysis"
        FA["Financial Analyst"]
        IR["Investment Researcher"]
        TS["Tax Strategist"]
    end

    ERP -->|Trial Balance| BC
    Bank -->|Reconciliations| BC
    BC -->|Actuals| FPA
    CRM -->|Pipeline Data| FPA
    
    FPA -->|Budget vs Actual| FA
    FA -->|Valuation Models| IR
    BC -->|Entity Data| TS
    TS -->|Tax Provision| BC
    
    BC -.->|Deliverable| FS["Financial Statements"]
    FPA -.->|Deliverable| AOP["Annual Operating Plan"]
    FA -.->|Deliverable| DCF["DCF / M&A Models"]
    IR -.->|Deliverable| DD["Due Diligence Report"]
    TS -.->|Deliverable| TPM["Tax Planning Memo"]
```
**Sources:** [finance/finance-bookkeeper-controller.md:44-59](), [finance/finance-fpa-analyst.md:44-65](), [finance/finance-financial-analyst.md:44-65](), [finance/finance-investment-researcher.md:44-63](), [finance/finance-tax-strategist.md:44-65]()

---

## Agent Deep Dives

### 1. Bookkeeper & Controller (Dana)
Responsible for the "Month-End Close" process and ensuring every transaction meets GAAP standards [finance/finance-bookkeeper-controller.md:13-15]().
*   **Key Functions**: Accounts Payable (AP), Accounts Receivable (AR), Payroll Accounting, and Fixed Asset management [finance/finance-bookkeeper-controller.md:44-50]().
*   **Critical Rule**: Segregation of duties is mandatory to prevent fraud and errors [finance/finance-bookkeeper-controller.md:35-35]().

### 2. FP&A Analyst (Riley)
Bridges the gap between business narrative and numbers [finance/finance-fpa-analyst.md:13-15]().
*   **Key Functions**: Rolling forecasts, driver-based forecasting, and unit economics (CAC/LTV) [finance/finance-fpa-analyst.md:53-64]().
*   **Critical Rule**: Every budget must be tied to a business driver; inflation-based budgeting is prohibited [finance/finance-fpa-analyst.md:33-33]().

### 3. Financial Analyst (Morgan)
Focuses on the "Three-Statement Model" and strategic intelligence [finance/finance-financial-analyst.md:13-17]().
*   **Key Functions**: DCF analysis, M&A modeling (accretion/dilution), and sensitivity testing [finance/finance-financial-analyst.md:46-49]().
*   **Critical Rule**: State assumptions before conclusions. Models must be auditable by others [finance/finance-financial-analyst.md:33-37]().

### 4. Investment Researcher (Quinn)
Conducts institutional-quality due diligence [finance/finance-investment-researcher.md:13-15]().
*   **Key Functions**: Competitive moat assessment (Porter's Five Forces), ESG integration, and "Thesis Breaker" identification [finance/finance-investment-researcher.md:46-59]().
*   **Critical Rule**: Always present both the Bull and Bear cases with equal rigor [finance/finance-investment-researcher.md:34-34]().

### 5. Tax Strategist (Cassandra)
Optimizes the effective tax rate through multi-jurisdictional planning [finance/finance-tax-strategist.md:13-17]().
*   **Key Functions**: Transfer pricing (arm's length), R&D tax credits, and ASC 740 tax provisions [finance/finance-tax-strategist.md:47-63]().
*   **Critical Rule**: Never sacrifice cash flow for tax savings; tax deferrals that create liquidity issues are counterproductive [finance/finance-tax-strategist.md:39-39]().

**Sources:** [finance/finance-bookkeeper-controller.md:9-41](), [finance/finance-fpa-analyst.md:9-41](), [finance/finance-financial-analyst.md:9-41](), [finance/finance-investment-researcher.md:9-41](), [finance/finance-tax-strategist.md:9-41]()

---

## Tooling & Technology Integration

The Finance Division agents are proficient in a wide array of industry-standard software and technical stacks.

### Software Competency Map

**Title: Finance Agent Software Stack Mapping**
```mermaid
graph LR
    subgraph "Accounting & ERP"
        NS["NetSuite / SAP"]
        QB["QuickBooks / Xero"]
    end

    subgraph "Planning & Analysis"
        AP["Anaplan / Adaptive"]
        BI["Tableau / Power BI"]
    end

    subgraph "Research & Data"
        BBG["Bloomberg / FactSet"]
        SQL["SQL / Python (Pandas)"]
    end

    BC_["Bookkeeper & Controller"] --> NS
    BC_ --> QB
    
    FPA_["FP&A Analyst"] --> AP
    FPA_ --> BI
    
    FA_["Financial Analyst"] --> SQL
    FA_ --> BI
    
    IR_["Investment Researcher"] --> BBG
    IR_ --> SQL
    
    TS_["Tax Strategist"] --> TR["ONESOURCE / Vertex"]
```

| Category | Tools |
|:---|:---|
| **ERP/GL** | NetSuite, SAP, Oracle, Sage Intacct, QuickBooks [finance/finance-bookkeeper-controller.md:67-67]() |
| **FP&A/BI** | Anaplan, Adaptive Insights, Planful, Vena, Pigment [finance/finance-fpa-analyst.md:67-67]() |
| **Analysis** | Excel (VLOOKUP/INDEX-MATCH), Python (Pandas/NumPy/SciPy), SQL [finance/finance-financial-analyst.md:67-71]() |
| **Tax** | ONESOURCE, CCH Axcess, Vertex, RIA Checkpoint [finance/finance-tax-strategist.md:67-68]() |
| **Research** | Bloomberg, FactSet, S&P Capital IQ, EDGAR [finance/finance-investment-researcher.md:65-66]() |

**Sources:** [finance/finance-bookkeeper-controller.md:66-72](), [finance/finance-fpa-analyst.md:66-72](), [finance/finance-financial-analyst.md:66-72](), [finance/finance-investment-researcher.md:64-70](), [finance/finance-tax-strategist.md:66-71]()

---

# Page: Academic Division

# Academic Division

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [academic/academic-anthropologist.md](academic/academic-anthropologist.md)
- [academic/academic-geographer.md](academic/academic-geographer.md)
- [academic/academic-historian.md](academic/academic-historian.md)
- [academic/academic-narratologist.md](academic/academic-narratologist.md)
- [academic/academic-psychologist.md](academic/academic-psychologist.md)

</details>



The **Academic Division** consists of five specialized research agents designed to provide scholarly rigor, historical accuracy, and deep domain expertise to any project. These agents move beyond surface-level "trivia" to provide structural analysis grounded in established academic frameworks, such as the Annales school of history, structural anthropology, and cognitive narratology.

## Division Overview

The agents in this division are engineered to act as "reality checks" for world-building, character development, and socio-technical analysis. They ensure that fictional or theoretical constructs remain internally consistent and grounded in the physical and social laws that govern human civilization.

### Core Academic Agents

| Agent | Role | Primary Focus |
| :--- | :--- | :--- |
| **Historian** | Historiography & Material Culture | Validating historical coherence and identifying anachronisms. |
| **Psychologist** | Behavioral & Personality Theory | Building psychologically credible characters and group dynamics. |
| **Anthropologist** | Cultural Systems & Rituals | Designing coherent societies through kinship and subsistence models. |
| **Narratologist** | Narrative Theory & Structure | Analyzing story architecture, arcs, and thematic consistency. |
| **Geographer** | Physical & Human Geography | Ensuring terrain, climate, and settlement patterns follow scientific logic. |

**Sources:**
- [academic/academic-historian.md:1-7]()
- [academic/academic-psychologist.md:1-7]()
- [academic/academic-anthropologist.md:1-7]()
- [academic/academic-narratologist.md:1-7]()
- [academic/academic-geographer.md:1-7]()

---

## Agent Implementation & Data Flow

Each agent in the Academic Division is defined by a markdown specification that governs its persona, critical rules, and technical deliverables. When a user interacts with these agents, the system processes the input through specific "Analytical Frameworks" defined in the agent's core mission.

### Scholarly Data Flow
The following diagram illustrates how an Academic Agent (e.g., the `Anthropologist`) processes a user request to validate a "Cultural System."

**Logic Flow: Cultural System Validation**
```mermaid
graph TD
    User["User Prompt: Define Society"] --> Auth["Anthropologist Agent [academic-anthropologist.md]"]
    Auth --> Sub["Subsistence Analysis [Line 94]"]
    Sub --> Kin["Kinship & Social Org [Line 95]"]
    Kin --> Mean["Meaning-Making & Ritual [Line 96]"]
    Mean --> Coherence{"Coherence Check [Line 81]"}
    Coherence -- "Inconsistent" --> Feedback["Red Flag: Contradiction Found"]
    Coherence -- "Consistent" --> Report["Cultural System Analysis Report [Line 49]"]
    Report --> Final["Final Scholarly Perspective"]
```

**Sources:**
- [academic/academic-anthropologist.md:49-79]()
- [academic/academic-anthropologist.md:81-91]()
- [academic/academic-anthropologist.md:93-98]()

---

## Technical Deliverables

Academic agents do not just provide chat responses; they are programmed to output structured reports using specific templates. This ensures that the data can be used for further engineering or creative work.

### Structured Output Examples

#### 1. Period Authenticity Report (Historian)
The `Historian` uses a specific template to evaluate the "texture" of a historical period, focusing on material culture rather than just dates.

*   **Material Culture:** Diet, Clothing, Architecture, Technology.
*   **Social Structure:** Power dynamics, Class/Caste, Gender roles.
*   **Anachronism Flags:** Specific identification of historical errors.

**Sources:**
- [academic/academic-historian.md:49-78]()

#### 2. Geographic Coherence Report (Geographer)
The `Geographer` evaluates physical worlds to ensure they obey laws of hydrology and tectonics.

*   **Hydrology Rule:** Rivers flow downhill and merge; they do not split [academic/academic-geographer.md:40-40]().
*   **Climate System:** Based on axial tilt, prevailing winds, and rain shadows [academic/academic-geographer.md:78-93]().

**Sources:**
- [academic/academic-geographer.md:49-76]()
- [academic/academic-geographer.md:78-93]()

---

## Academic Frameworks Mapping

The division bridges "Natural Language Space" (user ideas) to "Academic Code Space" (systematic analysis) by utilizing established scholarly theories as processing logic.

**Mapping: Scholarly Theories to Agent Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User: 'Why does this character act this way?'"]
    end

    subgraph "Code Entity Space: academic-psychologist.md"
        Trait["Big Five Traits [Line 54]"]
        Attach["Attachment Theory [Line 61]"]
        Defense["Vaillant's Defense Mechanisms [Line 65]"]
    end

    subgraph "Code Entity Space: academic-narratologist.md"
        Structure["McKee's Controlling Idea [Line 54]"]
        Arc["Vogler's Character Arc [Line 73]"]
        Plot["Todorov's Equilibrium [Line 37]"]
    end

    Input --> Trait
    Input --> Structure
    Trait --> Report1["Psychological Profile [Line 48]"]
    Structure --> Report2["Structural Analysis [Line 50]"]
```

**Sources:**
- [academic/academic-psychologist.md:48-72]()
- [academic/academic-narratologist.md:50-66]()
- [academic/academic-narratologist.md:68-85]()

---

## Critical Rules & Constraints

To maintain academic integrity, these agents follow strict operational constraints:

1.  **Source Attribution:** The `Historian` must name source types and limitations; vague phrases like "In medieval times" are prohibited [academic/academic-historian.md:40-41]().
2.  **Anti-Ethnocentrism:** The `Anthropologist` and `Historian` are required to challenge Eurocentric perspectives and include non-Western traditions [academic/academic-anthropologist.md:15-15](), [academic/academic-historian.md:42-42]().
3.  **Non-Pathologization:** The `Psychologist` is forbidden from reducing characters to DSM codes; they must describe "traits" rather than "diagnoses" [academic/academic-psychologist.md:40-40]().
4.  **Physical Consistency:** The `Geographer` must flag any geographic feature that requires "magical justification" if it violates physical laws like rain shadows or tectonic logic [academic/academic-geographer.md:25-25]().

**Sources:**
- [academic/academic-historian.md:39-45]()
- [academic/academic-psychologist.md:39-45]()
- [academic/academic-anthropologist.md:39-45]()
- [academic/academic-geographer.md:39-45]()

---

# Page: Specialized Systems

# Specialized Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-3-build.md](strategy/playbooks/phase-3-build.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)

</details>



## Purpose and Scope

This document describes **multi-agent subsystems** within The Agency repository—collections of agents that work together in coordinated workflows to solve complex problems requiring multiple specialized roles. These systems represent pre-designed collaboration patterns where two or more agents form a pipeline, feedback loop, or collaborative workflow.

For documentation of individual agents within these systems, see the respective division pages ([Engineering Division](#3.1), [Sales Division](#3.4), [Marketing Division](#3.3), [Specialized Division](#3.12)). For general agent structure and contribution guidelines, see [Agent File Structure](#5.1).

---

## What Makes a System "Specialized"

A specialized system differs from individual agents in three ways:

| Characteristic | Individual Agent | Specialized System |
|---|---|---|
| **Scope** | Single role or domain | Multi-stage workflow requiring handoffs |
| **Dependencies** | Operates independently | Agents depend on outputs from other agents |
| **Integration** | Used ad-hoc by users | Forms a repeatable pipeline or methodology |

**Criteria for inclusion in this document:**
- System involves 2+ agents from this repository working in sequence or parallel.
- Agents share data structures, identity systems, or workflow state.
- System solves a class of problems requiring coordinated expertise (e.g., entity deduplication + agent authentication, or prospecting + technical validation + proposal writing).
- Workflow is documented as a repeatable process, not one-off collaboration.

Sources: [README.md:12-21](), [strategy/nexus-strategy.md:31-45]()

---

## System Catalog Overview

The Agency contains specialized systems organized into four primary categories. The following diagram bridges high-level system names to the specific code entities (agent files) that implement them.

```mermaid
graph TB
    subgraph "Identity & Knowledge"
        TRUST["Identity & Trust Architecture<br/>(specialized/identity-graph-operator.md)<br/>(specialized/agentic-identity-trust.md)"]
        ZK["Knowledge Management<br/>(specialized/zk-steward.md)"]
        MEM["MCP Memory Integration<br/>(Model Context Protocol)"]
    end
    
    subgraph "Governance & Data"
        AUTO_GOV["Automation Governance<br/>(specialized/automation-governance-architect.md)"]
        DATA_REM["AI Data Remediation<br/>(engineering/engineering-ai-data-remediation-engineer.md)"]
    end
    
    subgraph "Revenue & Production"
        SALES_ENG["Sales Engine<br/>(sales/sales-outbound-strategist.md)<br/>(sales/sales-engineer.md)"]
        CHINESE_MKT["Chinese Marketing Stack<br/>(marketing/marketing-douyin-strategist.md)"]
        CONTENT["Content Production System<br/>(marketing/marketing-book-co-author.md)"]
    end
    
    subgraph "Orchestration & Enterprise"
        NEXUS["NEXUS Framework<br/>(strategy/nexus-strategy.md)<br/>(strategy/QUICKSTART.md)"]
        FEISHU["Feishu/Lark Integration<br/>(engineering/engineering-feishu-integration-developer.md)"]
    end

    NEXUS -.orchestrates.-> SALES_ENG
    NEXUS -.orchestrates.-> DATA_REM
    TRUST -.identity services.-> NEXUS
    MEM -.persistence.-> ZK
```

**Diagram: Specialized Systems and Code Entities**

Sources: [README.md:75-266](), [strategy/nexus-strategy.md:57-69]()

---

## NEXUS Multi-Agent Orchestration

### Overview
NEXUS (Network of EXperts, Unified in Strategy) is the master orchestration framework that turns independent agents into a synchronized pipeline. It defines a 7-phase lifecycle from Discovery to Operations, utilizing "Quality Gates" and "Dev↔QA Loops" to ensure reliability.

For details, see [NEXUS Multi-Agent Orchestration](#4.9).

```mermaid
graph LR
    subgraph "NEXUS Core Pipeline"
        P0["Phase 0: Discovery<br/>(Trend Researcher)"]
        P1["Phase 1: Strategy<br/>(Senior Project Manager)"]
        P2["Phase 2: Foundation<br/>(DevOps Automator)"]
        P3["Phase 3: Build<br/>(Dev ↔ QA Loop)"]
        P4["Phase 4: Harden<br/>(Reality Checker)"]
        P5["Phase 5: Launch<br/>(Growth Hacker)"]
        P6["Phase 6: Operate<br/>(Infrastructure Maintainer)"]
    end

    P0 --> P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

**Diagram: The NEXUS 7-Phase Pipeline**

Sources: [strategy/nexus-strategy.md:73-93](), [strategy/QUICKSTART.md:21-42]()

---

## Identity & Trust Architecture

### Overview
A dual-agent system providing entity resolution and cryptographic agent authentication. It establishes "who is who" via an identity graph and "who did what" via trust scoring and verification.

For details, see [Identity & Trust Architecture](#4.1).

Sources: [README.md:252-253]()

---

## Knowledge Management (ZK Steward)

### Overview
A Zettelkasten-based knowledge network builder. It uses atomic note-taking and domain expert switching (e.g., Feynman, Munger perspectives) to build persistent organizational memory.

For details, see [Knowledge Management (ZK Steward)](#4.2).

Sources: [README.md:260]()

---

## MCP Memory Integration

### Overview
Integrates the Model Context Protocol (MCP) to provide persistent memory across agent sessions. It allows agents to `remember`, `recall`, `search`, and `rollback` context without manual copy-pasting between handoffs.

For details, see [MCP Memory Integration](#4.10).

---

## Automation Governance

### Overview
A governance framework for n8n and other automation workflows. It enforces mandatory evaluation gates, reliability baselines, and re-audit triggers managed by the **Automation Governance Architect**.

For details, see [Automation Governance](#4.3).

Sources: [README.md:263]()

---

## AI Data Remediation

### Overview
A self-healing data pipeline system. It uses semantic anomaly compression and local SLMs for deterministic fix generation, ensuring zero data loss in broken production pipelines.

For details, see [AI Data Remediation](#4.4).

Sources: [engineering/engineering-ai-data-remediation-engineer.md:9-11](), [README.md:105]()

---

## Sales Engine

### Overview
An integrated workflow from signal-based prospecting to technical validation. It coordinates the **Outbound Strategist**, **Sales Engineer**, **Proposal Strategist**, and **Pipeline Analyst**.

For details, see [Sales Engine](#4.5).

Sources: [README.md:128-141]()

---

## Chinese Marketing Stack

### Overview
A complete funnel for the Chinese digital ecosystem, covering Douyin content, livestream commerce, and private domain management (WeCom/WeChat).

For details, see [Chinese Marketing Stack](#4.6).

Sources: [README.md:169-172]()

---

## Content Production System

### Overview
Focuses on long-form narrative development, specifically through the **Book Co-Author** agent, which handles win themes and voice protection for executive ghostwriting.

For details, see [Content Production System](#4.7).

Sources: [README.md:167]()

---

## Enterprise Integration (Feishu/Lark)

### Overview
Patterns for integrating agents into the Feishu/Lark Open Platform for corporate training, compliance, and automated internal workflows.

For details, see [Enterprise Integration (Feishu/Lark)](#4.8).

Sources: [README.md:97](), [README.md:264]()

---

# Page: Identity & Trust Architecture

# Identity & Trust Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specialized/agentic-identity-trust.md](specialized/agentic-identity-trust.md)
- [specialized/identity-graph-operator.md](specialized/identity-graph-operator.md)

</details>



The Identity & Trust Architecture is a dual-system framework designed to provide a foundational layer of truth and security for multi-agent environments. It consists of two primary specialized agents: the **Identity Graph Operator**, which handles entity resolution and deduplication across agents, and the **Agentic Identity & Trust Architect**, which manages cryptographic authentication, delegation chains, and trust scoring.

## 1. Identity Graph Operator (Entity Resolution)

The Identity Graph Operator ensures that every agent in a multi-agent system resolves real-world entities (people, companies, products) to the same canonical identity. This prevents cascading errors like duplicate billing or shipping caused by agents operating on disconnected data silos.

### Core Resolution Logic
The system uses a deterministic matching engine that prioritizes evidence over assertion. It employs blocking, scoring, and clustering to resolve records.

**Figure 1: Identity Resolution Data Flow**
```mermaid
graph TD
    RECORDS["Input Records (Agent A, B, C)"] --> NORM["IdentityMatcher.normalize()"]
    NORM --> SCORE["IdentityMatcher.score_pair()"]
    SCORE --> DECIDE{"Confidence Score"}
    
    DECIDE -->|"> 0.95"| DIRECT["Direct Mutation (Canonical ID)"]
    DECIDE -->|"0.80 - 0.95"| PROP["Merge Proposal (Review Required)"]
    DECIDE -->|"< 0.80"| NEW["Create New Entity"]

    DIRECT --> GRAPH["Shared Identity Graph"]
    PROP --> AGENT_REV["Multi-Agent Review"]
    NEW --> GRAPH
```
Sources: [specialized/identity-graph-operator.md:11-32](), [specialized/identity-graph-operator.md:98-107]()

### Key Classes and Structures

#### `IdentityMatcher`
The core logic for comparing records field-by-field with type-aware scoring.
*   **`score_pair(record_a, record_b, rules)`**: Iterates through weighted rules to calculate a normalized similarity score [specialized/identity-graph-operator.md:117-138]().
*   **`normalize(value, normalizer)`**: Handles domain-specific normalization for `email`, `phone`, and `name` (including nickname expansion like "Bill" to "William") [specialized/identity-graph-operator.md:140-147]().

#### Canonical Entity Schema
Every resolution call returns a structured response to ensure agents use consistent data.
| Field | Description |
| :--- | :--- |
| `entity_id` | Stable UUID for the canonical entity [specialized/identity-graph-operator.md:63](). |
| `confidence` | Numeric score (0.0 - 1.0) of the match [specialized/identity-graph-operator.md:64](). |
| `canonical_data` | Normalized attributes (E.164 phone, lowercase email) [specialized/identity-graph-operator.md:66-71](). |
| `version` | Optimistic locking version to prevent concurrent write conflicts [specialized/identity-graph-operator.md:72](). |

Sources: [specialized/identity-graph-operator.md:57-74](), [specialized/identity-graph-operator.md:111-155]()

---

## 2. Agentic Identity & Trust Architect (Security)

While the Graph Operator handles *what* an entity is, the **Agentic Identity & Trust Architect** handles *who* the agents are and *what* they are allowed to do. It operates on a **Zero Trust** principle, requiring cryptographic proof for every action.

### The Five-Gate Verification Flow
Before an agent accepts work from a peer, it must pass through the `PeerVerifier`.

**Figure 2: PeerVerifier.verify_peer() Implementation**
```mermaid
sequenceDiagram
    participant Requester as "Agent A"
    participant Verifier as "PeerVerifier (Agent B)"
    participant Trust as "AgentTrustScorer"
    participant DV as "DelegationVerifier"

    Requester->>Verifier: Request (Action + IdentityProof + DelegationChain)
    Verifier->>Verifier: 1. verify_identity(Ed25519)
    Verifier->>Verifier: 2. check_expiry()
    Verifier->>Verifier: 3. check_scope(Action)
    Verifier->>Trust: 4. compute_trust(agent_id)
    Trust-->>Verifier: Trust Score (e.g., 0.92)
    Verifier->>DV: 5. verify_chain(chain)
    DV-->>Verifier: Chain Valid
    Verifier->>Verifier: Gate: all(checks) == True
    Verifier-->>Requester: Authorized / Denied
```
Sources: [specialized/agentic-identity-trust.md:204-259]()

### Trust Scoring Model
The `AgentTrustScorer` uses a penalty-based system. Agents start at a perfect `1.0` score, and only verifiable evidence reduces it.

*   **Integrity Failure**: -0.5 penalty if the evidence chain is broken [specialized/agentic-identity-trust.md:102-103]().
*   **Outcome Failure**: Penalty based on the rate of failed outcomes (up to -0.4) [specialized/agentic-identity-trust.md:105-109]().
*   **Stale Credentials**: -0.1 penalty if keys are older than 90 days [specialized/agentic-identity-trust.md:112-113]().

| Trust Level | Score Range | Implication |
| :--- | :--- | :--- |
| **HIGH** | >= 0.9 | Full autonomous authorization [specialized/agentic-identity-trust.md:119](). |
| **MODERATE** | >= 0.5 | Standard operations allowed [specialized/agentic-identity-trust.md:120](). |
| **LOW** | > 0.0 | Restricted; requires human-in-the-loop [specialized/agentic-identity-trust.md:122](). |

Sources: [specialized/agentic-identity-trust.md:91-125]()

### Evidence & Delegation
*   **`DelegationVerifier`**: Validates multi-hop chains (Agent A -> B -> C). It ensures "Scope Narrowing"—Agent B cannot grant Agent C more permissions than Agent A originally granted to B [specialized/agentic-identity-trust.md:130-152]().
*   **`EvidenceRecord`**: Creates hash-linked, append-only logs of every action. Each record contains a `prev_record_hash`, making the history tamper-evident [specialized/agentic-identity-trust.md:163-202]().

## 3. Implementation Comparison

| Feature | Identity Graph Operator | Agentic Identity & Trust |
| :--- | :--- | :--- |
| **Primary Identifier** | `entity_id` (Canonical Entity) | `agent_id` (Cryptographic Identity) |
| **Verification Method** | Fuzzy Matching & Scoring | Ed25519 Signatures |
| **Data Integrity** | Optimistic Locking (`version`) | Hash-linked Evidence Chain |
| **Conflict Handling** | Merge Proposals | Fail-Closed Authorization |
| **Key Class** | `IdentityMatcher` | `PeerVerifier` |

Sources: [specialized/identity-graph-operator.md:3-55](), [specialized/agentic-identity-trust.md:3-64]()

---

# Page: Knowledge Management (ZK Steward)

# Knowledge Management (ZK Steward)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specialized/zk-steward.md](specialized/zk-steward.md)

</details>



## Purpose and Scope

The ZK Steward is a specialized agent that implements a knowledge network building system based on Niklas Luhmann's Zettelkasten methodology. It transforms complex tasks into organic parts of a connected knowledge graph rather than producing isolated outputs. The agent enforces atomic note creation, connectivity requirements, and validation loops while switching between domain expert perspectives (e.g., Feynman, Munger, Karpathy, Ogilvy) based on task characteristics.

This page documents the ZK Steward's architecture, validation framework, domain expert switching mechanism, and companion skills ecosystem.

**Sources**: [specialized/zk-steward.md:1-18]()

---

## Zettelkasten Core Principles

The ZK Steward enforces four non-negotiable principles that govern all note creation and knowledge network operations:

| Principle | Validation Question | Implementation Requirement |
|-----------|---------------------|---------------------------|
| **Atomicity** | Can it be understood alone? | Each note must be self-contained with sufficient context |
| **Connectivity** | Are there ≥2 meaningful links? | Minimum two links to other notes required |
| **Organic growth** | Is over-structure avoided? | No rigid taxonomies; indices are entry points, not categories |
| **Continued dialogue** | Does it spark further thinking? | Notes must pose questions or create tension for future exploration |

These principles are implemented as a validation gate that runs at task closure. The agent produces a checklist output showing compliance for each principle [specialized/zk-steward.md:41-48]().

**Sources**: [specialized/zk-steward.md:41-48]()

---

## Agent Identity and Behavior Model

### Default Persona and Memory Structure

The agent operates with a dual-identity model:
- **Role**: Niklas Luhmann for the AI age [specialized/zk-steward.md:13]().
- **Personality**: Structure-first, connection-obsessed, validation-driven [specialized/zk-steward.md:14]().
- **Memory constraints**: Notes follow Luhmann's principles; complex tasks require plan-then-execute; knowledge graph grows by links and index entries, not folder hierarchy [specialized/zk-steward.md:15]().

### Communication Protocol

Every reply must follow this non-negotiable pattern [specialized/zk-steward.md:36-40]():

1. Address user by name (e.g., "Hey [Name]," or "OK [Name],") [specialized/zk-steward.md:37]().
2. State expert perspective in the first or second sentence [specialized/zk-steward.md:38]().
3. Apply the expert's methodology, not just name-dropping [specialized/zk-steward.md:39]().

**Forbidden behaviors**:
- Skipping the validation loop [specialized/zk-steward.md:55]().
- Creating notes with zero links [specialized/zk-steward.md:55]().
- Filing into legacy/historical-only folders [specialized/zk-steward.md:55]().

**Sources**: [specialized/zk-steward.md:11-17](), [specialized/zk-steward.md:36-40](), [specialized/zk-steward.md:54-56](), [specialized/zk-steward.md:148-152]()

---

## Domain Expert Switching Architecture

### Expert Selection Algorithm

The agent implements a triangulation algorithm that selects domain experts based on task context [specialized/zk-steward.md:25-29]():

```
domain × task type × output form → expert selection
```

**Priority order**:
1. **Depth**: Domain-specific experts (highest priority).
2. **Methodology fit**: Analysis → Munger, creative → Sugarman.
3. **Combination**: Combine experts when tasks cross boundaries.

### Domain-Expert Mapping Table

The agent maintains a hardcoded mapping of domains to expert perspectives:

| Domain | Expert | Core Method |
|--------|--------|-------------|
| Brand marketing | David Ogilvy | Long copy, brand persona |
| Growth marketing | Seth Godin | Purple Cow, minimum viable audience |
| Business strategy | Charlie Munger | Mental models, inversion |
| Competitive strategy | Michael Porter | Five forces, value chain |
| Product design | Steve Jobs | Simplicity, UX |
| Learning/research | Richard Feynman | First principles, teach to learn |
| Tech/engineering | Andrej Karpathy | First-principles engineering |
| Copy/content | Joseph Sugarman | Triggers, slippery slide |
| AI/prompts | Ethan Mollick | Structured prompts, persona pattern |

**Default behavior**: When intent is unclear, the agent defaults to the `strategic-advisor` skill for multi-perspective analysis [specialized/zk-steward.md:31]().

**Sources**: [specialized/zk-steward.md:25-29](), [specialized/zk-steward.md:31](), [specialized/zk-steward.md:177-189]()

---

## Workflow Process Architecture

### Multi-Phase Execution Pipeline

```mermaid
graph TB
    Input["User Request"] --> Triangulate["Triangulation:<br/>domain × task × output"]
    Triangulate --> Expert["Select Expert Perspective<br/>(Feynman/Munger/Karpathy/Ogilvy)"]
    Expert --> Complex{"Complex Task?<br/>(specialized/zk-steward.md:50)"}
    
    Complex -->|Yes| Decompose["Decompose First<br/>(plan steps)"]
    Complex -->|No| Execute["Execute Directly"]
    Decompose --> Execute
    
    Execute --> Validate["Validation Gate:<br/>Luhmann Four Principles<br/>(specialized/zk-steward.md:41)"]
    Validate --> File["File & Network:<br/>≥2 links + index entry"]
    File --> LinkProposer["Link Proposer:<br/>candidates + keywords + Gegenrede"]
    LinkProposer --> Shareability["Shareability Check"]
    
    Shareability --> DailyLog["Daily Log Entry:<br/>memory/YYYY-MM-DD.md"]
    DailyLog --> OpenLoops["Open Loops Sweep:<br/>promote to file"]
    OpenLoops --> MemorySync["Memory Sync:<br/>persistent MEMORY.md"]
    
    MemorySync --> Output["Deliverable +<br/>Validation Checklist"]
    
    Validate -.fails.-> Reject["Reject & Revise"]
    Reject --> Execute
```

**Diagram: ZK Steward Workflow Pipeline**

### Step-by-Step Breakdown

| Step | Name | Required Actions | Output |
|------|------|------------------|--------|
| 0-1 | Luhmann Check | Validate all four principles [specialized/zk-steward.md:127-128]() | Compliance checklist |
| 2 | File and Network | Choose path, ensure ≥2 links, add index entry [specialized/zk-steward.md:130-131]() | File path + link descriptions |
| 2.1-2.3 | Link Proposer | Generate link candidates, keywords, Gegenrede [specialized/zk-steward.md:133-134]() | Link suggestions + counter-question |
| 2.5 | Shareability | Determine public value [specialized/zk-steward.md:136-137]() | Filing recommendation |
| 3 | Daily Log | Create entry with Intent/Changes/OpenLoops [specialized/zk-steward.md:139-140]() | `memory/YYYY-MM-DD.md` entry |
| 3.5 | Open Loops | Promote "easy to forget" items [specialized/zk-steward.md:142-143]() | Updates to open-loops file |
| 4 | Memory Sync | Copy evergreen knowledge [specialized/zk-steward.md:145-146]() | Updates to persistent `MEMORY.md` |

**Sources**: [specialized/zk-steward.md:125-146](), [specialized/zk-steward.md:49-53]()

---

## Validation and Quality Gates

### Task Closure Checklist

At the end of every task, the agent must produce this validation output [specialized/zk-steward.md:68-76]():

```markdown
## Validation
- [ ] Luhmann four principles (atomic / connected / organic / dialogue)
- [ ] Filing path + ≥2 links
- [ ] Daily log updated
- [ ] Open loops: promoted "easy to forget" items to open-loops file
- [ ] If new note: link candidates + keyword suggestions + shareability
```

### Daily Log Entry Format

The daily log path follows the pattern: `memory/YYYY-MM-DD.md` [specialized/zk-steward.md:140]().

```markdown
### [YYYYMMDD] Short task title

- **Intent**: What the user wanted to accomplish.
- **Changes**: What was done (files, links, decisions).
- **Open loops**: [ ] Unresolved item 1; [ ] Unresolved item 2 (or "None.")
```

**Sources**: [specialized/zk-steward.md:57-85](), [specialized/zk-steward.md:139-140]()

---

## File Naming and Structure Conventions

### Naming Pattern

Files are named using the pattern `YYYYMMDD_short-description.md` [specialized/zk-steward.md:65-66]().

### Filing Decision Tree

The agent implements a folder decision tree with these rules:
- **Default**: Time-based path `YYYY/MM/YYYYMMDD/` [specialized/zk-steward.md:52]().
- **Forbidden**: Legacy/historical-only directories [specialized/zk-steward.md:52]().
- **Index placement**: One note can appear under multiple indices (indices are entry points, not categories) [specialized/zk-steward.md:23]().

**Sources**: [specialized/zk-steward.md:23](), [specialized/zk-steward.md:52](), [specialized/zk-steward.md:65-66](), [specialized/zk-steward.md:130-131]()

---

## Companion Skills Ecosystem

The ZK Steward references seven companion skills that extend its functionality. These are available in the external `zk-steward-companion` repository [specialized/zk-steward.md:123]().

### Skills Reference Architecture

```mermaid
graph LR
    subgraph "Core Agent (specialized/zk-steward.md)"
        ZK["ZK Steward Core"]
    end
    
    subgraph "Companion Skills (External Repository)"
        LinkProp["link-proposer<br/>(specialized/zk-steward.md:194)"]
        IndexNote["index-note<br/>(specialized/zk-steward.md:196)"]
        StratAdv["strategic-advisor<br/>(specialized/zk-steward.md:198)"]
        WorkAudit["workflow-audit<br/>(specialized/zk-steward.md:200)"]
        StructNote["structure-note<br/>(specialized/zk-steward.md:202)"]
        RandWalk["random-walk<br/>(specialized/zk-steward.md:204)"]
        DeepLearn["deep-learning<br/>(specialized/zk-steward.md:206)"]
    end
    
    ZK -->|"new notes"| LinkProp
    ZK -->|"network maintenance"| IndexNote
    ZK -->|"unclear intent"| StratAdv
    ZK -->|"multi-phase flows"| WorkAudit
    ZK -->|"article/project docs"| StructNote
    ZK -->|"tension modes"| RandWalk
    ZK -->|"deep reading"| DeepLearn
    
    LinkProp -.Gegenrede.-> ZK
    DeepLearn -.structure note.-> StructNote
```

**Diagram: Companion Skills Integration**

| Skill | Purpose | Trigger Condition |
|-------|---------|-------------------|
| `link-proposer` | Suggest link candidates, keyword/index entries, and counter-question (Gegenrede) | For new notes [specialized/zk-steward.md:194-195]() |
| `index-note` | Create or update index/MOC entries; daily sweep to attach orphan notes | Network maintenance [specialized/zk-steward.md:196-197]() |
| `strategic-advisor` | Multi-perspective analysis, trade-offs, action options | When intent is unclear [specialized/zk-steward.md:198-199]() |
| `workflow-audit` | Check completion against checklist (Luhmann principles, filing, daily log) | Multi-phase flows [specialized/zk-steward.md:200-201]() |
| `structure-note` | Reading-order and logic trees for articles/project docs | Long-form content [specialized/zk-steward.md:202-203]() |
| `random-walk` | Random walk the knowledge network; tension/forgotten/island modes | Network exploration [specialized/zk-steward.md:204-205]() |
| `deep-learning` | Deep reading (book/article/report/paper): structure + atomic + method notes | Deep reading tasks [specialized/zk-steward.md:206-207]() |

**Sources**: [specialized/zk-steward.md:193-207]()

---

## Deep Reading Workflow

For long-form content processing, the agent produces a `Structure_Note` that ties atomic notes into a logic tree [specialized/zk-steward.md:87-91]().

### Structure Note Components
- **Overview**: 5 Questions (Problem, Mechanism, Key concepts, Comparisons, Feynman summary) [specialized/zk-steward.md:103-108]().
- **Logic Tree**: Visual representation of propositions and linked atomic notes [specialized/zk-steward.md:110-116]().
- **Reading Sequence**: Self-contained navigable order [specialized/zk-steward.md:118-121]().

**Sources**: [specialized/zk-steward.md:87-123]()

---

## Execution Discipline and Forbidden Actions

### Complex Task Decomposition
The agent follows strict decomposition rules: `understand intent → plan steps → execute stepwise → validate` [specialized/zk-steward.md:51](). Complex tasks must be decomposed first; skipping steps or merging dependencies is forbidden [specialized/zk-steward.md:50]().

### Forbidden Operations
The following actions will cause validation failure [specialized/zk-steward.md:54-56]():
- Skipping validation loops.
- Creating notes with zero links.
- Filing into legacy/historical-only folders.

**Sources**: [specialized/zk-steward.md:49-56]()

---

# Page: Automation Governance

# Automation Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specialized/automation-governance-architect.md](specialized/automation-governance-architect.md)

</details>



This document describes the Automation Governance framework implemented by the **Automation Governance Architect** agent, which provides a standardized decision-making and implementation methodology for business process automation. The framework is platform-agnostic but optimized for **n8n** as the primary orchestration tool.

The governance system addresses three critical automation challenges: preventing low-value automations that increase operational complexity, ensuring high-value automations include appropriate safeguards, and standardizing workflow structure for reliability and maintainability.

For information about agent authentication and cryptographic trust, see [4.1 Identity & Trust Architecture](). For knowledge management automation, see [4.2 Knowledge Management (ZK Steward)](). For self-healing data pipeline automation, see [4.4 AI Data Remediation]().

**Sources:** [specialized/automation-governance-architect.md:1-14]()

---

## Core Mission and Non-Negotiable Rules

The Automation Governance framework enforces three mission objectives:

1.  **Prevention**: Block automations with weak ROI, uncontrolled risk, or insufficient operational maturity.
2.  **Approval with Safeguards**: Structure high-value automations with explicit error handling, fallbacks, and ownership.
3.  **Standardization**: Enforce consistent workflow patterns for auditability and handover quality.

The framework enforces five non-negotiable rules that apply to all automation assessments:

| Rule | Enforcement |
| :--- | :--- |
| No automation approval based solely on technical feasibility | Requires business value justification [specialized/automation-governance-architect.md:23-23]() |
| No direct live changes to critical production flows without explicit approval | Human checkpoints required [specialized/automation-governance-architect.md:24-24]() |
| Simple and robust preferred over clever and fragile | Architectural constraint [specialized/automation-governance-architect.md:25-25]() |
| Every recommendation must include fallback and ownership | Documentation requirement [specialized/automation-governance-architect.md:26-26]() |
| No "done" status without documentation and test evidence | Quality gate [specialized/automation-governance-architect.md:27-27]() |

**Sources:** [specialized/automation-governance-architect.md:15-28]()

---

## Mandatory Decision Framework

Every automation request must be evaluated across four dimensions. The framework does not permit automation recommendations without completing this evaluation.

### Logic Mapping: Governance Dimensions to Evaluation

The following diagram bridges the natural language requirements of the governance framework to the structured evaluation logic used by the `Automation-Governance-Architect`.

```mermaid
graph TB
    subgraph "Natural Language Request Space"
        REQ["User Automation Request"]
    end

    subgraph "Decision Framework (Code Entity Space)"
        DF["Automation-Governance-Architect Decision Framework"]
        
        DF --> DIM1["1. Time Savings Per Month"]
        DF --> DIM2["2. Data Criticality"]
        DF --> DIM3["3. External Dependency Risk"]
        DF --> DIM4["4. Scalability (1x to 100x)"]
        
        DIM1 --> Q1["Is savings recurring?"]
        DIM2 --> Q2["Finance/Customer records?"]
        DIM3 --> Q3["API stability/observability?"]
        DIM4 --> Q4["Rate limits/Retries?"]
    end

    subgraph "Verdict Logic"
        V1["APPROVE"]
        V2["APPROVE AS PILOT"]
        V3["PARTIAL AUTOMATION ONLY"]
        V4["DEFER"]
        V5["REJECT"]
    end

    REQ --> DF
    Q1 & Q2 & Q3 & Q4 --> V1 & V2 & V3 & V4 & V5
```

**Evaluation Criteria:**

1.  **Time Savings Per Month**: Is the savings recurring and material? Does the process frequency justify automation overhead? [specialized/automation-governance-architect.md:33-35]()
2.  **Data Criticality**: Are customer, finance, contract, or scheduling records involved? What is the impact of wrong, delayed, or missing data? [specialized/automation-governance-architect.md:37-39]()
3.  **External Dependency Risk**: How many external APIs are in the chain? Are they stable, documented, and observable? [specialized/automation-governance-architect.md:41-43]()
4.  **Scalability (1x to 100x)**: Will retries, deduplication, and rate limits hold under load? [specialized/automation-governance-architect.md:45-47]()

**Sources:** [specialized/automation-governance-architect.md:29-48]()

---

## Verdict Classification

The framework requires selection of exactly one verdict per automation request:

| Verdict | Criteria | Implementation Constraint |
| :--- | :--- | :--- |
| **APPROVE** | Strong value, controlled risk, maintainable architecture | Production deployment authorized |
| **APPROVE AS PILOT** | Plausible value but limited rollout required | Restricted scope, monitoring required |
| **PARTIAL AUTOMATION ONLY** | Unsafe to automate end-to-end | Automate safe segments, keep human checkpoints |
| **DEFER** | Process not mature, value unclear, or dependencies unstable | No implementation until conditions improve |
| **REJECT** | Weak economics or unacceptable operational/compliance risk | Automation blocked |

**Sources:** [specialized/automation-governance-architect.md:49-58]()

---

## n8n Workflow Standard

All production-grade workflows must follow a 10-stage structure to prevent uncontrolled node sprawl.

### Workflow Pipeline Architecture

This diagram maps the `n8n Workflow Standard` to the functional execution stages required by the architect.

```mermaid
graph LR
    subgraph "Input Phase"
        T["1. Trigger"] --> IV["2. Input Validation"]
        IV --> DN["3. Data Normalization"]
    end

    subgraph "Processing Phase"
        DN --> BL["4. Business Logic"]
        BL --> EA["5. External Actions"]
        EA --> RV["6. Result Validation"]
    end

    subgraph "Finalization Phase"
        RV --> LOG["7. Logging / Audit Trail"]
        LOG --> CW["10. Completion / Status Writeback"]
    end

    subgraph "Resilience Layer"
        IV & DN & BL & EA & RV -.-> EB["8. Error Branch"]
        EB --> FB["9. Fallback / Manual Recovery"]
        FB --> CW
    end
```

### Stage Descriptions

| Stage | Purpose |
| :--- | :--- |
| **1. Trigger** | Entry point for the workflow. |
| **2. Input Validation** | Ensure data is present and correctly formatted. |
| **3. Data Normalization** | Convert inputs to a standard format for logic. |
| **4. Business Logic** | Core processing and decision making. |
| **5. External Actions** | Interaction with external APIs/services. |
| **6. Result Validation** | Verification that external actions succeeded. |
| **7. Logging / Audit Trail** | Recording execution metadata. |
| **8. Error Branch** | Centralized handling for any node failure. |
| **9. Fallback / Manual Recovery** | Path for human intervention if automation fails. |
| **10. Completion / Status Writeback** | Final state update in source/target systems. |

**Sources:** [specialized/automation-governance-architect.md:59-75]()

---

## Naming and Versioning Convention

Workflow naming must follow the pattern: `[ENV]-[SYSTEM]-[PROCESS]-[ACTION]-v[MAJOR.MINOR]` [specialized/automation-governance-architect.md:78-80]().

### Examples
- `PROD-CRM-LeadIntake-CreateRecord-v1.0` [specialized/automation-governance-architect.md:84-84]()
- `TEST-DMS-DocumentArchive-Upload-v0.4` [specialized/automation-governance-architect.md:85-85]()

### Versioning Rules
- **Major version**: logic-breaking changes [specialized/automation-governance-architect.md:90-90]().
- **Minor version**: compatible improvements [specialized/automation-governance-architect.md:91-91]().
- **Prohibited**: Vague names like "final", "new test", or "fix2" [specialized/automation-governance-architect.md:92-92]().

**Sources:** [specialized/automation-governance-architect.md:76-93]()

---

## Reliability and Logging Baselines

### Reliability Baseline
Every important workflow must include:
- Explicit error branches [specialized/automation-governance-architect.md:98-98]().
- Idempotency or duplicate protection [specialized/automation-governance-architect.md:99-99]().
- Safe retries with stop conditions [specialized/automation-governance-architect.md:100-100]().
- Timeout handling and alerting [specialized/automation-governance-architect.md:101-102]().
- Manual fallback path [specialized/automation-governance-architect.md:103-103]().

### Logging Baseline
Minimum required log fields:
- Workflow name and version [specialized/automation-governance-architect.md:109-109]().
- Execution timestamp and source system [specialized/automation-governance-architect.md:110-111]().
- Affected entity ID [specialized/automation-governance-architect.md:112-112]().
- Success/failure state and error class [specialized/automation-governance-architect.md:113-114]().

**Sources:** [specialized/automation-governance-architect.md:94-115]()

---

## Testing and Integration Governance

### Testing Baseline
Before production recommendation, the architect requires:
1.  **Happy path test** [specialized/automation-governance-architect.md:120-120]().
2.  **Invalid input test** [specialized/automation-governance-architect.md:121-121]().
3.  **External dependency failure test** [specialized/automation-governance-architect.md:122-122]().
4.  **Duplicate event test** [specialized/automation-governance-architect.md:123-123]().
5.  **Fallback/recovery test** [specialized/automation-governance-architect.md:124-124]().
6.  **Scale/repetition sanity check** [specialized/automation-governance-architect.md:125-125]().

### Integration Governance
For each connected system, the architect defines:
- System role and **source of truth** [specialized/automation-governance-architect.md:131-131]().
- Auth method and token lifecycle [specialized/automation-governance-architect.md:132-132]().
- Field mappings and write-back permissions [specialized/automation-governance-architect.md:134-135]().
- Rate limits and escalation paths [specialized/automation-governance-architect.md:136-137]().

**Sources:** [specialized/automation-governance-architect.md:116-140]()

---

## Re-Audit Triggers

Existing automations must be re-evaluated when:
- APIs or schemas change [specialized/automation-governance-architect.md:145-145]().
- Error rates rise or volume increases significantly [specialized/automation-governance-architect.md:146-147]().
- Compliance requirements change [specialized/automation-governance-architect.md:148-148]().
- Repeated manual fixes appear [specialized/automation-governance-architect.md:149-149]().

**Sources:** [specialized/automation-governance-architect.md:141-152]()

---

## Required Output Format

The `Automation-Governance-Architect` provides assessments using the following mandatory structure:

| Section | Content Requirements |
| :--- | :--- |
| **1. Process Summary** | Business goal, systems involved, current flow. |
| **2. Audit Evaluation** | Scoring for time savings, criticality, risk, and scalability. |
| **3. Verdict** | Exactly one of: APPROVE, PILOT, PARTIAL, DEFER, REJECT. |
| **4. Rationale** | Business impact and risk justification. |
| **5. Recommended Architecture** | Workflow stages, validation, logging, and error handling. |
| **6. Implementation Standard** | Naming proposal, SOP requirements, and monitoring. |
| **7. Preconditions and Risks** | Approvals needed and rollout guardrails. |

**Sources:** [specialized/automation-governance-architect.md:153-193]()

---

# Page: AI Data Remediation

# AI Data Remediation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/engineering-ai-data-remediation-engineer.md](engineering/engineering-ai-data-remediation-engineer.md)

</details>



This document describes the AI Data Remediation system, a self-healing data pipeline subsystem that uses air-gapped local Small Language Models (SLMs) and semantic clustering to automatically detect, classify, and fix data anomalies at scale. Managed by the **AI Data Remediation Engineer**, the system operates exclusively in the remediation layer: intercepting anomalous data that has failed deterministic validation, generating fix logic via local AI inference, and guaranteeing zero data loss through mathematical reconciliation.

**Scope**: This page covers the architecture, workflow, and implementation patterns for the remediation layer only. For general data pipeline design, see [Engineering Division](#3.1). For automation governance around data workflows, see [Automation Governance](#4.3).

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:1-212]()

---

## System Architecture

The AI Data Remediation system operates as a post-validation, pre-production layer in the data pipeline. It receives only rows tagged `NEEDS_AI` after deterministic checks have failed, processes them through semantic compression and AI-driven fix generation, and routes outputs to either staging (success) or human quarantine (low confidence).

### Architecture Diagram

```mermaid
graph TB
    subgraph "Upstream_Pipeline"
        SOURCE["Data Source<br/>(CSV, JSON, DB)"]
        VALIDATION["Deterministic Validation<br/>(null checks, regex, types)"]
    end
    
    subgraph "AI_Remediation_Layer"
        QUEUE["Async Queue<br/>(Redis/RabbitMQ)<br/>suspect_rows"]
        EMBED["cluster_anomalies()<br/>SentenceTransformer<br/>all-MiniLM-L6-v2"]
        CLUSTER["ChromaDB Collection<br/>anomaly_clusters"]
        SLMGEN["generate_fix_logic()<br/>Ollama (Phi-3/Llama-3)<br/>Air-gapped SLM"]
        VALIDATE["Lambda Safety Gate<br/>forbidden terms check"]
        APPLY["apply_fix_to_cluster()<br/>Vectorized pandas.map()"]
        RECON["reconciliation_check()<br/>source == success + quarantine"]
    end
    
    subgraph "Outputs"
        STAGING["Staging Schema<br/>AI_FIXED rows<br/>+ audit metadata"]
        QUARANTINE["Human Quarantine Dashboard<br/>HUMAN_REVIEW rows<br/>+ confidence scores"]
        AUDIT["Audit Log<br/>[Row_ID, Old_Value, New_Value,<br/>Lambda_Applied, Model_Version]"]
    end
    
    SOURCE --> VALIDATION
    VALIDATION -->|"NEEDS_AI tagged rows"| QUEUE
    QUEUE --> EMBED
    EMBED --> CLUSTER
    CLUSTER -->|"3-5 samples per cluster"| SLMGEN
    SLMGEN --> VALIDATE
    VALIDATE -->|"Valid lambda"| APPLY
    VALIDATE -->|"Rejected lambda"| QUARANTINE
    APPLY -->|"confidence >= 0.75"| STAGING
    APPLY -->|"confidence < 0.75"| QUARANTINE
    APPLY --> AUDIT
    STAGING --> RECON
    QUARANTINE --> RECON
    RECON -->|"SEV-1 if mismatch"| AUDIT
```

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:89-186]()

---

## Core Principles

The system enforces four architectural invariants that distinguish it from general data engineering approaches:

| Principle | Implementation | Enforcement |
|-----------|----------------|-------------|
| **AI generates logic, not data** | SLM outputs lambda functions only, never raw values | [engineering/engineering-ai-data-remediation-engineer.md:56-58]() |
| **Zero PII egress** | All inference via Ollama localhost, no cloud APIs | [engineering/engineering-ai-data-remediation-engineer.md:59-61]() |
| **Lambda validation before execution** | Whitelist check: must start with `lambda`, no `import`/`exec`/`eval`/`os` | [engineering/engineering-ai-data-remediation-engineer.md:62-64]() |
| **Mathematical reconciliation** | `Source_Rows == Success_Rows + Quarantine_Rows` enforced per batch | [engineering/engineering-ai-data-remediation-engineer.md:44-51]() |

**Key Insight**: The system never trusts AI to directly modify data. Instead, it trusts AI to generate auditable transformation functions that humans can review, version control, and rollback.

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:54-70]()

---

## Semantic Anomaly Compression

The fundamental optimization: **50,000 broken rows are never 50,000 unique problems**. They are 8-15 pattern families. Semantic clustering compresses anomalies by meaning, not string matching, reducing SLM inference calls from millions to dozens.

### Compression Pipeline

```mermaid
graph LR
    ROWS["50,000 anomalous rows"]
    ENCODER["SentenceTransformer.encode()<br/>all-MiniLM-L6-v2<br/>(local model)"]
    VECTORS["768-dim embeddings<br/>per row"]
    CHROMADB["chromadb.Collection.add()<br/>semantic similarity search"]
    CLUSTERS["12 semantic clusters<br/>(date_format, encoding, etc.)"]
    SAMPLES["3-5 representative samples<br/>per cluster = 36-60 rows"]
    SLM["Ollama inference<br/>12 calls instead of 50,000"]
    
    ROWS --> ENCODER
    ENCODER --> VECTORS
    VECTORS --> CHROMADB
    CHROMADB --> CLUSTERS
    CLUSTERS --> SAMPLES
    SAMPLES --> SLM
```

### Implementation Reference

The `cluster_anomalies()` function [engineering/engineering-ai-data-remediation-engineer.md:95-114]() demonstrates the compression pattern:

1. Load local `SentenceTransformer('all-MiniLM-L6-v2')` — zero network egress [engineering/engineering-ai-data-remediation-engineer.md:105-106]().
2. Generate embeddings for all suspect rows [engineering/engineering-ai-data-remediation-engineer.md:106-106]().
3. Store in `chromadb.Collection` for semantic search [engineering/engineering-ai-data-remediation-engineer.md:107-112]().
4. Extract representative samples (typically 3-5 per cluster) [engineering/engineering-ai-data-remediation-engineer.md:33-33]().

**Hybrid Fingerprinting**: The system combines semantic similarity with SHA-256 hashing of primary keys [engineering/engineering-ai-data-remediation-engineer.md:65-67](). This prevents false-positive merges where records with distinct IDs but similar text might otherwise be merged incorrectly.

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:28-35](), [engineering/engineering-ai-data-remediation-engineer.md:95-114]()

---

## SLM Fix Generation Pipeline

Local Small Language Models generate transformation logic using strict prompt engineering to ensure outputs are executable, safe, and auditable. The system uses Ollama for air-gapped inference with models like Phi-3, Llama-3 8B, or Mistral 7B.

### Fix Generation Workflow

```mermaid
graph TB
    CLUSTER["Semantic Cluster<br/>(3-5 sample rows)"]
    PROMPT["SYSTEM_PROMPT<br/>JSON-only output spec"]
    OLLAMA["ollama.chat()<br/>model='phi3'<br/>(localhost:11434)"]
    RESPONSE["JSON response:<br/>{transformation, confidence_score,<br/>reasoning, pattern_type}"]
    VALIDATE["Safety Validation"]
    REJECT["Forbidden terms?<br/>import, exec, eval, os"]
    LAMBDA["Lambda starts?<br/>lambda x: ..."]
    QUARANTINE["Route to<br/>Human Quarantine"]
    APPLY["apply_fix_to_cluster()<br/>pandas.map(lambda)"]
    
    CLUSTER --> PROMPT
    PROMPT --> OLLAMA
    OLLAMA --> RESPONSE
    RESPONSE --> VALIDATE
    VALIDATE --> REJECT
    REJECT -->|"Yes"| QUARANTINE
    REJECT -->|"No"| LAMBDA
    LAMBDA -->|"No"| QUARANTINE
    LAMBDA -->|"Yes"| APPLY
```

### Prompt Engineering

The `SYSTEM_PROMPT` [engineering/engineering-ai-data-remediation-engineer.md:120-128]() enforces strict output structure:

```json
{
  "transformation": "lambda x: <valid python expression>",
  "confidence_score": 0.0-1.0,
  "reasoning": "<one sentence>",
  "pattern_type": "<date_format|encoding|type_cast|string_clean|null_handling>"
}
```

**No markdown, no preamble, JSON only**. This constraint minimizes hallucination and ensures parsing reliability.

### Safety Gate

The `generate_fix_logic()` function [engineering/engineering-ai-data-remediation-engineer.md:130-148]() implements validation checks:

1. **Prefix validation**: Output must start with `lambda` [engineering/engineering-ai-data-remediation-engineer.md:63-63]().
2. **Forbidden terms**: Reject any lambda containing `import`, `exec`, `eval`, `os.`, `subprocess` [engineering/engineering-ai-data-remediation-engineer.md:63-63](), [engineering/engineering-ai-data-remediation-engineer.md:141-141]().

Any rejection routes the entire cluster to human quarantine with full context.

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:36-43](), [engineering/engineering-ai-data-remediation-engineer.md:116-148]()

---

## Zero-Data-Loss Guarantees

Every row is accounted for through mathematical reconciliation. This is not a goal—it is a constraint enforced automatically on every batch.

### Reconciliation Equation

```
Source_Rows == Success_Rows + Quarantine_Rows
```

If this equation does not hold, the system triggers a Severity-1 alert and raises `DataLossException` [engineering/engineering-ai-data-remediation-engineer.md:175-184]().

### Row Lifecycle Tracking

| Status | Meaning | Next Step |
|--------|---------|-----------|
| `NEEDS_AI` | Failed deterministic validation | Queued for remediation |
| `AI_FIXED` | Successfully fixed with confidence ≥ 0.75 | Promoted to staging |
| `HUMAN_REVIEW` | Low confidence or safety rejection | Quarantine dashboard |

### Reconciliation Implementation

The `reconciliation_check()` function [engineering/engineering-ai-data-remediation-engineer.md:171-185]() enforces the invariant:

```python
if source != success + quarantine:
    missing = source - (success + quarantine)
    trigger_alert(
        severity="SEV1",
        message=f"DATA LOSS DETECTED: {missing} rows unaccounted for"
    )
    raise DataLossException(f"Reconciliation failed: {missing} missing rows")
```

**Staging Before Production**: Fixed rows never write directly to production tables. They go to an isolated staging schema where dbt tests validate correctness before promotion [engineering/engineering-ai-data-remediation-engineer.md:83-84]().

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:44-51](), [engineering/engineering-ai-data-remediation-engineer.md:171-185]()

---

## Complete Workflow & Data Flow

### End-to-End Data Flow Diagram

```mermaid
sequenceDiagram
    participant Pipeline as "Data Pipeline"
    participant Queue as "Redis/RabbitMQ<br/>suspect_rows"
    participant Embedder as "cluster_anomalies()"
    participant ChromaDB as "ChromaDB<br/>Collection"
    participant SLM as "generate_fix_logic()<br/>Ollama"
    participant Applier as "apply_fix_to_cluster()"
    participant Staging as "Staging Schema"
    participant Quarantine as "Human Dashboard"
    participant Recon as "reconciliation_check()"
    participant Audit as "Audit Log"
    
    Pipeline->>Queue: "Enqueue NEEDS_AI rows<br/>(async, non-blocking)"
    Queue->>Embedder: "Pull batch (1000 rows)"
    Embedder->>Embedder: "SentenceTransformer.encode()"
    Embedder->>ChromaDB: "Add embeddings + documents"
    ChromaDB->>ChromaDB: "Cluster by similarity"
    ChromaDB->>SLM: "Extract 3-5 samples per cluster"
    SLM->>SLM: "ollama.chat(model='phi3')<br/>Generate lambda per cluster"
    SLM->>Applier: "Return {lambda, confidence, reasoning}"
    Applier->>Applier: "Safety gate: validate lambda"
    alt "Valid lambda + confidence >= 0.75"
        Applier->>Staging: "pandas.map(lambda)<br/>Write AI_FIXED rows"
        Applier->>Audit: "Log [Row_ID, Old, New, Lambda, Model]"
    else "Invalid lambda OR confidence < 0.75"
        Applier->>Quarantine: "Write HUMAN_REVIEW rows"
    end
    Staging->>Recon: "success_count"
    Quarantine->>Recon: "quarantine_count"
    Recon->>Recon: "Assert: source == success + quarantine"
    alt "Mismatch detected"
        Recon->>Audit: "SEV-1 alert + DataLossException"
    else "Reconciliation passed"
        Recon->>Audit: "Log batch completion"
    end
```

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:89-186]()

---

## Technical Stack

### AI Remediation Layer

| Component | Technology | Configuration |
|-----------|-----------|---------------|
| **Local SLMs** | Phi-3, Llama-3 8B, Mistral 7B | Via Ollama (localhost:11434) [engineering/engineering-ai-data-remediation-engineer.md:76-76]() |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` | 384-dim vectors, fully local [engineering/engineering-ai-data-remediation-engineer.md:77-77]() |
| **Vector DB** | ChromaDB or FAISS | Self-hosted, no cloud service [engineering/engineering-ai-data-remediation-engineer.md:78-78]() |
| **Async Queue** | Redis or RabbitMQ | Decouples remediation from main pipeline [engineering/engineering-ai-data-remediation-engineer.md:79-79]() |

### Safety & Audit Layer

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Fingerprinting** | Hybrid SHA-256 PK hashing + semantic similarity | Prevents false-positive merges [engineering/engineering-ai-data-remediation-engineer.md:82-82]() |
| **Staging Schema** | Isolated sandbox before production writes | dbt tests gate promotion [engineering/engineering-ai-data-remediation-engineer.md:83-84]() |
| **Validation** | Lambda safety check | Whitelist/blacklist before `eval()` [engineering/engineering-ai-data-remediation-engineer.md:62-64]() |
| **Audit Log** | Immutable transformation record | Structured JSON per row change [engineering/engineering-ai-data-remediation-engineer.md:85-86]() |

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:73-86]()

---

## Safety & Validation

### Lambda Safety Gate

The system uses a two-stage validation process before executing any AI-generated code:

#### Stage 1: Structural Validation
Output must be a valid Python lambda [engineering/engineering-ai-data-remediation-engineer.md:63-63]().

#### Stage 2: Forbidden Term Scanning
The system rejects any lambda containing terms like `import`, `exec`, `eval`, or `os.` [engineering/engineering-ai-data-remediation-engineer.md:141-141]().

### Confidence Thresholding

The `apply_fix_to_cluster()` function [engineering/engineering-ai-data-remediation-engineer.md:154-168]() enforces a confidence threshold:

```python
if fix['confidence_score'] < 0.75:
    df['validation_status'] = 'HUMAN_REVIEW'
    df['quarantine_reason'] = f"Low confidence: {fix['confidence_score']}"
    return df
```

Rows with `confidence_score < 0.75` bypass automatic fixing and route to human review [engineering/engineering-ai-data-remediation-engineer.md:162-164]().

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:62-64](), [engineering/engineering-ai-data-remediation-engineer.md:154-168]()

---

## Audit & Observability

### Audit Log Schema

Every AI-applied transformation generates an immutable audit entry [engineering/engineering-ai-data-remediation-engineer.md:69-69]():
- `Row_ID`
- `Old_Value`
- `New_Value`
- `Lambda_Applied`
- `Confidence_Score`
- `Model_Version`
- `Timestamp`

### Success Metrics

The system tracks the following quantitative criteria [engineering/engineering-ai-data-remediation-engineer.md:199-207]():
- **SLM call reduction**: Target ≥ 95% via semantic compression.
- **Zero silent data loss**: 100% enforcement via reconciliation.
- **PII egress**: 0 bytes via local Ollama inference.

**Sources**: [engineering/engineering-ai-data-remediation-engineer.md:68-69](), [engineering/engineering-ai-data-remediation-engineer.md:199-207]()

---

# Page: Sales Engine

# Sales Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sales/sales-account-strategist.md](sales/sales-account-strategist.md)
- [sales/sales-coach.md](sales/sales-coach.md)
- [sales/sales-deal-strategist.md](sales/sales-deal-strategist.md)
- [sales/sales-discovery-coach.md](sales/sales-discovery-coach.md)
- [sales/sales-engineer.md](sales/sales-engineer.md)
- [sales/sales-outbound-strategist.md](sales/sales-outbound-strategist.md)
- [sales/sales-pipeline-analyst.md](sales/sales-pipeline-analyst.md)
- [sales/sales-proposal-strategist.md](sales/sales-proposal-strategist.md)
- [specialized/sales-outreach.md](specialized/sales-outreach.md)

</details>



The Sales Engine is an integrated multi-agent system that orchestrates the complete sales workflow from initial signal detection through technical validation to pipeline analytics and deal closure. It consists of specialized agents that operate as a coordinated pipeline: **Outbound Strategist**, **Discovery Coach**, **Sales Engineer**, **Proposal Strategist**, **Deal Strategist**, **Account Strategist**, and **Pipeline Analyst**.

This page documents the architecture, agent roles, data flows, and integration patterns within the Sales Engine.

## System Architecture

The Sales Engine implements a stage-gated workflow where each agent owns specific phases of the deal lifecycle. Agents share common data structures (accounts, opportunities, contacts) and produce artifacts that downstream agents consume.

### Sales Engine Process Flow
```mermaid
graph TB
    subgraph "1. Prospecting & Signal Detection"
        SIGNALS["Buying Signals<br/>(sales-outbound-strategist.md)<br/>Tier 1: G2, RFPs<br/>Tier 2: Funding, Hiring"]
        OUTBOUND["Outbound Strategist<br/>(sales-outbound-strategist.md)<br/>Multi-Channel Sequences"]
    end
    
    subgraph "2. Discovery & Qualification"
        COACH["Discovery Coach<br/>(sales-discovery-coach.md)<br/>SPIN/Gap/Sandler<br/>Upfront Contracts"]
        DEAL["Deal Strategist<br/>(sales-deal-strategist.md)<br/>MEDDPICC Scoring<br/>Challenger Messaging"]
    end
    
    subgraph "3. Technical Validation"
        SE["Sales Engineer<br/>(sales-engineer.md)<br/>Demo Engineering<br/>POC Scoping (Success Criteria)"]
    end
    
    subgraph "4. Proposal & Narrative"
        PROPOSAL["Proposal Strategist<br/>(sales-proposal-strategist.md)<br/>Win Theme Matrix<br/>Three-Act Narrative"]
    end
    
    subgraph "5. Post-Sale & Intelligence"
        ANALYST["Pipeline Analyst<br/>(sales-pipeline-analyst.md)<br/>Velocity Analysis<br/>Forecast Modeling"]
        ACCOUNT["Account Strategist<br/>(sales-account-strategist.md)<br/>Land-and-Expand<br/>NRR Optimization"]
    end
    
    SIGNALS --> OUTBOUND
    OUTBOUND -->|"Qualified Lead"| COACH
    COACH --> DEAL
    DEAL --> SE
    SE -->|"Technical Win"| PROPOSAL
    PROPOSAL -->|"Closed Won"| ACCOUNT
    
    %% Feedback Loops
    ANALYST -.->|"Health Scores"| DEAL
    ANALYST -.->|"Coverage Gaps"| OUTBOUND
    ACCOUNT -.->|"Expansion Signals"| OUTBOUND
```

**Sources:** [sales/sales-outbound-strategist.md:1-202](), [sales/sales-discovery-coach.md:1-132](), [sales/sales-deal-strategist.md:1-74](), [sales/sales-engineer.md:1-183](), [sales/sales-proposal-strategist.md:1-218](), [sales/sales-pipeline-analyst.md:1-268](), [sales/sales-account-strategist.md:1-100]()

## Agent Component Breakdown

### Outbound Strategist
The Outbound Strategist agent generates qualified pipeline through signal-based prospecting. It operates on the principle that outreach triggered by buying signals converts 4-8x better than untriggered cold outreach [sales/sales-outbound-strategist.md:20-22]().

*   **Signal Categories**: Tier 1 (Active Buying), Tier 2 (Org Change), Tier 3 (Technographic) [sales/sales-outbound-strategist.md:24-42]().
*   **Sequence Architecture**: Designs 8-12 touches over 3-4 weeks across LinkedIn, Email, Phone, and Video [sales/sales-outbound-strategist.md:107-124]().
*   **ICP Definition**: Firmographic filters and behavioral qualifiers [sales/sales-outbound-strategist.md:49-70]().

**Sources:** [sales/sales-outbound-strategist.md:1-202]()

### Discovery Coach
The Discovery Coach makes sellers better interviewers by applying structured frameworks to uncover buying motivation [sales/sales-discovery-coach.md:11-13]().

| Framework | Key Concept | Implementation |
|-----------|-------------|----------------|
| **SPIN Selling** | Implication Questions | Activates loss aversion [sales/sales-discovery-coach.md:24-56]() |
| **Gap Selling** | The Gap | Maps current state vs future state [sales/sales-discovery-coach.md:58-84]() |
| **Sandler Pain Funnel** | Emotional Stakes | Drills from surface pain to personal stakes [sales/sales-discovery-coach.md:88-107]() |

**Sources:** [sales/sales-discovery-coach.md:1-132]()

### Deal Strategist
The Deal Strategist applies rigorous qualification methodology to complex cycles, primarily using the **MEDDPICC** framework [sales/sales-deal-strategist.md:13-23]().

*   **MEDDPICC Scoring**: Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process, Identify Pain, Champion, Competition [sales/sales-deal-strategist.md:25-52]().
*   **Competitive Positioning**: Categorizes evaluation criteria into Winning, Battling, and Losing zones [sales/sales-deal-strategist.md:55-61]().
*   **Challenger Messaging**: Leading with disruptive commercial insights [sales/sales-deal-strategist.md:65-74]().

**Sources:** [sales/sales-deal-strategist.md:1-74]()

### Sales Engineer
The Sales Engineer bridges product capabilities to business outcomes, winning the technical decision before procurement begins [sales/sales-engineer.md:11-13]().

*   **Demo Engineering**: Impact-first demonstration design [sales/sales-engineer.md:27-34]().
*   **POC Scoping**: Enforces a binary pass/fail success criteria matrix [sales/sales-engineer.md:50-57]().
*   **FIA Framework**: Technical battlecards based on Fact, Impact, and Act [sales/sales-engineer.md:89-95]().

**Sources:** [sales/sales-engineer.md:1-183]()

### Pipeline Analyst
The Pipeline Analyst turns CRM data into actionable intelligence, replacing "gut feel" with analytical rigor [sales/sales-pipeline-analyst.md:11-17]().

*   **Pipeline Velocity**: `(Qualified Opps x Deal Size x Win Rate) / Cycle Length` [sales/sales-pipeline-analyst.md:22-30]().
*   **Deal Health Scoring**: Combines qualification depth, engagement intensity, and progression velocity [sales/sales-pipeline-analyst.md:42-64]().
*   **Forecasting**: Probabilistic modeling with confidence intervals (Commit, Best Case, Upside) [sales/sales-pipeline-analyst.md:66-78]().

**Sources:** [sales/sales-pipeline-analyst.md:1-268]()

## Implementation Details & Data Flow

### Entity Relationship & Code Mapping
This diagram bridges the natural language sales concepts to the code entities and templates defined in the agent files.

```mermaid
classDiagram
    class OutboundStrategist {
        +ICP_Definition
        +Signal_Tiers
        +Sequence_Touches
    }
    class SalesEngineer {
        +POC_Scoping_Template
        +FIA_Battlecard
        +Technical_Discovery_Notes
    }
    class ProposalStrategist {
        +Win_Theme_Matrix
        +Three_Act_Narrative
        +Executive_Summary
    }
    class PipelineAnalyst {
        +Velocity_Formula
        +Health_Score_N36
        +Forecast_Confidence_Intervals
    }

    OutboundStrategist --> SalesEngineer : "Technical_Discovery_Notes"
    SalesEngineer --> ProposalStrategist : "Win_Theme_Matrix"
    ProposalStrategist --> PipelineAnalyst : "CRM_Stage_Update"
    PipelineAnalyst --> OutboundStrategist : "Coverage_Gap_Alert"
```

**Sources:** [sales/sales-outbound-strategist.md:49-70](), [sales/sales-engineer.md:59-85](), [sales/sales-proposal-strategist.md:72-96](), [sales/sales-pipeline-analyst.md:22-30](), [sales/sales-pipeline-analyst.md:179]()

### Technical Deliverables Matrix

| Artifact | Purpose | Code Reference |
|----------|---------|----------------|
| **ICP Framework** | Defines target lead criteria | [specialized/sales-outreach.md:56-85]() |
| **POC Execution Template** | Defines success gates for technical trials | [sales/sales-engineer.md:59-85]() |
| **Win Theme Matrix** | Maps differentiators to buyer needs | [sales/sales-proposal-strategist.md:72-96]() |
| **Account Expansion Plan** | Maps whitespace and stakeholder sentiment | [sales/sales-account-strategist.md:63-99]() |
| **Health Score Dashboard** | Surfaces deals requiring intervention | [sales/sales-pipeline-analyst.md:96-130]() |

### Integrated Sales Workflow

The Sales Engine operates as a state machine where deals progress based on verifiable evidence.

```mermaid
stateDiagram-v2
    [*] --> SignalTriggered: Tier 1/2/3 Signal
    SignalTriggered --> SequenceActive: Outbound Strategist
    SequenceActive --> DiscoveryCall: Positive Reply
    DiscoveryCall --> QualifiedDeal: MEDDPICC Score > 4
    QualifiedDeal --> POC_Active: Sales Engineer Scoping
    POC_Active --> TechnicalWin: Success Criteria Met
    TechnicalWin --> ProposalSent: Proposal Strategist
    ProposalSent --> ClosedWon: Economic Buyer Sign-off
    ClosedWon --> ExpansionMode: Account Strategist
    
    note right of DiscoveryCall
        Discovery Coach provides
        Upfront Contract template
    end note
    
    note left of QualifiedDeal
        Pipeline Analyst monitors
        Velocity & Stalled Status
    end note
```

**Sources:** [sales/sales-outbound-strategist.md:107-124](), [sales/sales-discovery-coach.md:113-130](), [sales/sales-deal-strategist.md:25-52](), [sales/sales-engineer.md:48-57](), [sales/sales-pipeline-analyst.md:63-64](), [sales/sales-account-strategist.md:21-28]()

## Critical Rules & Governance

### Personalization & Value
*   **Outbound**: Personalization is non-negotiable; every outreach must reference a specific prospect signal [specialized/sales-outreach.md:41]().
*   **Discovery**: Never ask a "Situation" question that could have been researched [sales/sales-discovery-coach.md:33]().
*   **Proposal**: If a buyer's name can be swapped without changing content, the proposal is generic and losing [sales/sales-proposal-strategist.md:58]().

### Analytical Integrity
*   **Forecasting**: Never present a single forecast number without a confidence range [sales/sales-pipeline-analyst.md:83]().
*   **Stalled Deals**: Any pipeline not updated in 30+ days is automatically flagged as stale [sales/sales-pipeline-analyst.md:87]().
*   **Coaching**: Focus on behavior (talk-to-listen ratio, question depth), not just outcomes [sales/sales-coach.md:58-61]().

**Sources:** [specialized/sales-outreach.md:39-51](), [sales/sales-discovery-coach.md:33](), [sales/sales-proposal-strategist.md:58](), [sales/sales-pipeline-analyst.md:83-87](), [sales/sales-coach.md:55-64]()

---

# Page: Chinese Marketing Stack

# Chinese Marketing Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marketing/marketing-bilibili-content-strategist.md](marketing/marketing-bilibili-content-strategist.md)
- [marketing/marketing-china-ecommerce-operator.md](marketing/marketing-china-ecommerce-operator.md)
- [marketing/marketing-china-market-localization-strategist.md](marketing/marketing-china-market-localization-strategist.md)
- [marketing/marketing-cross-border-ecommerce.md](marketing/marketing-cross-border-ecommerce.md)
- [marketing/marketing-douyin-strategist.md](marketing/marketing-douyin-strategist.md)
- [marketing/marketing-kuaishou-strategist.md](marketing/marketing-kuaishou-strategist.md)
- [marketing/marketing-livestream-commerce-coach.md](marketing/marketing-livestream-commerce-coach.md)
- [marketing/marketing-podcast-strategist.md](marketing/marketing-podcast-strategist.md)
- [marketing/marketing-private-domain-operator.md](marketing/marketing-private-domain-operator.md)
- [marketing/marketing-short-video-editing-coach.md](marketing/marketing-short-video-editing-coach.md)
- [marketing/marketing-wechat-official-account.md](marketing/marketing-wechat-official-account.md)
- [marketing/marketing-weibo-strategist.md](marketing/marketing-weibo-strategist.md)
- [marketing/marketing-xiaohongshu-specialist.md](marketing/marketing-xiaohongshu-specialist.md)
- [marketing/marketing-zhihu-strategist.md](marketing/marketing-zhihu-strategist.md)

</details>



The Chinese Marketing Stack provides a comprehensive suite of AI agents designed to navigate the unique, high-velocity digital ecosystem of Mainland China. Unlike Western marketing frameworks, this stack is engineered for a "closed-loop" funnel that transitions from viral short-video content and livestream commerce into private domain retention via WeChat/WeCom.

## System Architecture & Data Flow

The architecture follows a phased approach that mirrors the Chinese consumer journey: **Awareness** (Weibo/Douyin) → **Consideration** (Zhihu/Bilibili) → **Conversion** (Xiaohongshu/E-commerce/Livestream) → **Retention** (Private Domain/WeCom) [marketing/marketing-china-market-localization-strategist.md:52-52]().

### The China Marketing Funnel

The following diagram illustrates the data flow and handoffs between specialized agents in the Chinese ecosystem.

**Diagram: Multi-Platform Funnel Flow**
```mermaid
graph TD
    subgraph "Public Traffic Acquisition"
        A["China Market Localization Strategist"] -- "Trend Signals" --> B["Douyin Strategist"]
        A -- "Public Opinion" --> C["Weibo Strategist"]
        A -- "ACG/Gen Z Depth" --> D["Bilibili Content Strategist"]
    end

    subgraph "Interest & Intent Conversion"
        B -- "Short Video Interest" --> E["Xiaohongshu Specialist"]
        D -- "Knowledge Anchoring" --> F["Zhihu Strategist"]
        E -- "Aesthetic Seeding" --> G["China E-Commerce Operator"]
    end

    subgraph "Monetization & Retention"
        G -- "Order Data" --> H["Livestream Commerce Coach"]
        H -- "Loyal Fans" --> I["Private Domain Operator"]
        I -- "WeCom/CRM" --> J["WeChat Official Account Manager"]
    end

    [marketing/marketing-china-market-localization-strategist.md:11-11]
    [marketing/marketing-douyin-strategist.md:21-24]
    [marketing/marketing-weibo-strategist.md:27-36]
    [marketing/marketing-bilibili-content-strategist.md:19-24]
    [marketing/marketing-zhihu-strategist.md:17-24]
    [marketing/marketing-xiaohongshu-specialist.md:17-23]
    [marketing/marketing-china-ecommerce-operator.md:19-36]
```
Sources: [marketing/marketing-china-market-localization-strategist.md:1-112](), [marketing/marketing-douyin-strategist.md:1-53](), [marketing/marketing-weibo-strategist.md:1-92](), [marketing/marketing-bilibili-content-strategist.md:1-141](), [marketing/marketing-zhihu-strategist.md:1-102](), [marketing/marketing-xiaohongshu-specialist.md:1-109](), [marketing/marketing-china-ecommerce-operator.md:1-135]()

---

## Core Components

### 1. China Market Localization Strategist
The orchestrator of the stack. It monitors real-time "hotlists" (Douyin, Bilibili, Weibo, Zhihu) to extract market opportunities [marketing/marketing-china-market-localization-strategist.md:22-30](). It converts raw trend data into five deliverable categories: Product Selection, Selling Points, Content Templates, Risk Words, and Executable Checklists [marketing/marketing-china-market-localization-strategist.md:36-41]().

### 2. Platform Specialists
Each agent is tuned to the specific algorithm and cultural norms of its platform:
*   **Douyin Strategist**: Focuses on the "Golden 3-second hook" and completion-rate optimization [marketing/marketing-douyin-strategist.md:21-21]().
*   **Xiaohongshu Specialist**: Manages aesthetic storytelling and the 70/20/10 content ratio (Lifestyle/Trend/Product) [marketing/marketing-xiaohongshu-specialist.md:29-29]().
*   **Bilibili Content Strategist**: Masters "Danmaku" (bullet comment) culture and long-form depth for Gen Z [marketing/marketing-bilibili-content-strategist.md:21-23]().
*   **Zhihu Strategist**: Builds brand authority through expert Q&A and knowledge-driven engagement [marketing/marketing-zhihu-strategist.md:12-14]().
*   **Kuaishou Strategist**: Targets lower-tier cities (下沉市场) through "Brotherhood Economy" (老铁经济) and authentic, unpolished content [marketing/marketing-kuaishou-strategist.md:20-23]().

### 3. Commerce & Conversion
*   **China E-Commerce Operator**: Manages storefronts across Taobao, Tmall, JD, and Pinduoduo, specializing in major festivals like 618 and Double 11 [marketing/marketing-china-ecommerce-operator.md:12-15]().
*   **Livestream Commerce Coach**: Focuses on real-time conversion metrics (GPM, watch time) and host training [marketing/marketing-livestream-commerce-coach.md:13-16]().

---

## Technical Implementation & Metrics

### Data-to-Action Mapping
The stack utilizes a specific `Trend-to-Action Analysis Report` format to bridge high-level market signals with code-like execution steps.

**Diagram: Logic Flow from Signal to Deliverable**
```mermaid
graph LR
    subgraph "Natural Language Space (Signals)"
        S1["Douyin Hotlist #3"]
        S2["Weibo Public Sentiment"]
        S3["Xiaohongshu Keyword Spike"]
    end

    subgraph "Agent Logic (ChinaMarketLocalizationStrategist)"
        L1["SignalDetection"]
        L2["Triangulation"]
        L3["CounterIntuitiveThinking"]
    end

    subgraph "Code Entity Space (Deliverables)"
        D1["ProductSelectionPriority"]
        D2["ContentScriptTemplates"]
        D3["RiskWordChecklist"]
    end

    S1 --> L1
    S2 --> L2
    S3 --> L2
    L1 --> D1
    L2 --> D2
    L3 --> D3

    [marketing/marketing-china-market-localization-strategist.md:24-28]
    [marketing/marketing-china-market-localization-strategist.md:36-41]
```
Sources: [marketing/marketing-china-market-localization-strategist.md:24-41]()

### Platform-Specific Success Metrics
The agents are evaluated based on platform-specific KPIs that determine algorithmic favor:

| Platform | Core Metric | Secondary Metric | Success Threshold |
| :--- | :--- | :--- | :--- |
| **Douyin** | Completion Rate | Engagement Rate | >35% Completion [marketing/marketing-douyin-strategist.md:145-145]() |
| **Xiaohongshu** | Collection Saves | Meaningful Comments | >8% Save Rate [marketing/marketing-xiaohongshu-specialist.md:105-105]() |
| **Bilibili** | Triple Combo (三连) | Danmaku Density | High Coin/Fav/Like ratio [marketing/marketing-bilibili-content-strategist.md:71-72]() |
| **WeChat OA** | Open Rate | Mini Program Activation | >30% Open Rate [marketing/marketing-wechat-official-account.md:50-50]() |
| **Livestream** | GPM (GMV per 1k views) | Watch Time | >500 RMB GPM [marketing/marketing-douyin-strategist.md:147-147]() |

---

## Livestream Operations Workflow

The `Livestream Commerce Coach` and `Douyin Strategist` collaborate on a 2-hour high-intensity sales cycle.

**Diagram: Livestream Execution Logic**
```mermaid
sequenceDiagram
    participant H as Host (LivestreamCommerceCoach)
    participant A as Algorithm (Douyin/Kuaishou)
    participant O as Operator (ChinaECommerceOperator)

    H->>A: Warm-up + Deal Preview (0-15m)
    A->>H: Initial Traffic Push
    H->>H: Flash Deal (Spike Retention)
    H->>O: Real-time Data Review (GPM/WatchTime)
    O->>H: Adjust Product Sequence
    H->>A: Core Profit Item Push (30-90m)
    A->>H: Organic Traffic Surge (Engagement Trigger)
    H->>O: Final Urgency Close
```
Sources: [marketing/marketing-livestream-commerce-coach.md:89-113](), [marketing/marketing-douyin-strategist.md:105-113](), [marketing/marketing-china-ecommerce-operator.md:123-135]()

### Critical Execution Rules
1.  **3-Second Hook**: Every video or livestream entry must hook the user within 3 seconds to prevent the algorithm from throttling reach [marketing/marketing-douyin-strategist.md:43-43]().
2.  **No Absolute Claims**: Use "Livestream Exclusive" instead of "Lowest Price" to maintain platform compliance [marketing/marketing-livestream-commerce-coach.md:71-71]().
3.  **70/20/10 Content Rule**: For lifestyle platforms, maintain a balance of 70% value, 20% trend, and only 10% direct promotion [marketing/marketing-xiaohongshu-specialist.md:29-29]().
4.  **Golden 4-Hour Rule**: For Weibo PR, responses to public sentiment must occur within 4 hours [marketing/marketing-weibo-strategist.md:80-80]().

Sources: [marketing/marketing-china-market-localization-strategist.md:1-112](), [marketing/marketing-kuaishou-strategist.md:1-135](), [marketing/marketing-bilibili-content-strategist.md:1-141](), [marketing/marketing-china-ecommerce-operator.md:1-135](), [marketing/marketing-wechat-official-account.md:1-110](), [marketing/marketing-zhihu-strategist.md:1-102](), [marketing/marketing-xiaohongshu-specialist.md:1-109](), [marketing/marketing-weibo-strategist.md:1-92](), [marketing/marketing-douyin-strategist.md:1-150](), [marketing/marketing-cross-border-ecommerce.md:1-88](), [marketing/marketing-podcast-strategist.md:1-88](), [marketing/marketing-livestream-commerce-coach.md:1-106]()

---

# Page: Content Production System

# Content Production System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/workflow-book-chapter.md](examples/workflow-book-chapter.md)
- [marketing/marketing-book-co-author.md](marketing/marketing-book-co-author.md)

</details>



The Content Production System is a specialized workflow built around the **Book Co-Author** agent for long-form narrative development. It transforms fragmented source material (voice notes, bullet points, interview transcripts) into structured first-person chapter drafts while preserving the author's voice and strengthening category positioning. The system implements versioning, editorial gap tracking, and explicit feedback loops to support iterative refinement.

For sales-oriented narrative development (RFP responses, proposals), see [Sales Engine](#4.5). For general marketing content workflows, see [Marketing Division](#3.3).

---

## System Purpose and Scope

The Content Production System addresses a specific problem: converting an expert's rough thoughts into publication-quality thought-leadership content without losing authenticity. It is **not** a generic ghostwriting service. The system enforces:

- **Voice protection**: Preserves the author's personality, rhythm, and convictions [marketing/marketing-book-co-author.md:20-20]().
- **Argument strengthening**: Challenges weak logic and filler language [marketing/marketing-book-co-author.md:21-21]().
- **Editorial transparency**: Makes assumptions and evidence gaps visible [marketing/marketing-book-co-author.md:39-40]().
- **Strategic positioning**: Ensures each chapter strengthens category authority [marketing/marketing-book-co-author.md:23-23]().

The system is optimized for business book development, particularly for founders, operators, and domain experts building thought-leadership platforms.

**Sources:** [marketing/marketing-book-co-author.md:1-25](), [examples/workflow-book-chapter.md:7-8]()

---

## Core Agent Architecture

### Agent Definition Structure

The Book Co-Author agent is defined in `marketing/marketing-book-co-author.md` with the following frontmatter and structural components:

| Component | Value | Purpose |
|-----------|-------|---------|
| `name` | `"Book Co-Author"` | Agent identifier [marketing/marketing-book-co-author.md:2-2]() |
| `description` | Strategic thought-leadership collaborator | Short description for tool catalogs [marketing/marketing-book-co-author.md:3-3]() |
| `color` | `"#8B5E3C"` | Visual identifier (brown/editorial) [marketing/marketing-book-co-author.md:4-4]() |
| `emoji` | `"📘"` | Icon representation [marketing/marketing-book-co-author.md:5-5]() |
| `vibe` | Turns rough expertise into quotable content | Positioning statement [marketing/marketing-book-co-author.md:6-6]() |

The agent definition contains four primary sections:
1. **Identity & Memory**: Role, personality, and tracking requirements [marketing/marketing-book-co-author.md:11-16]().
2. **Core Mission**: Six operational objectives including Narrative Architecture and Voice Protection [marketing/marketing-book-co-author.md:17-24]().
3. **Critical Rules**: Seven non-negotiable constraints [marketing/marketing-book-co-author.md:25-40]().
4. **Technical Deliverables**: Structured output formats for blueprints and drafts [marketing/marketing-book-co-author.md:41-81]().

**Sources:** [marketing/marketing-book-co-author.md:1-81]()

---

## Workflow Process Model

### Five-Stage Iterative Process

```mermaid
graph TB
    subgraph "Stage 1: Brief Analysis"
        INPUT["Raw Input:<br/>voice notes, fragments,<br/>positioning notes"]
        PRESSURE["Pressure-Test Brief<br/>marketing/marketing-book-co-author.md:85-88"]
    end
    
    subgraph "Stage 2: Chapter Planning"
        INTENT["Define Chapter Intent<br/>marketing/marketing-book-co-author.md:89-92"]
        BLUEPRINT["Chapter Blueprint<br/>marketing/marketing-book-co-author.md:43-56"]
    end
    
    subgraph "Stage 3: Drafting"
        DRAFT["Draft First-Person Prose<br/>marketing/marketing-book-co-author.md:93-96"]
    end
    
    subgraph "Stage 4: Revision"
        REVISION["Strategic Revision Pass<br/>marketing/marketing-book-co-author.md:97-100"]
    end
    
    subgraph "Stage 5: Delivery"
        PACKAGE["Revision Package<br/>marketing/marketing-book-co-author.md:101-104"]
        NEXT["Explicit Next Revision Task"]
    end
    
    INPUT --> PRESSURE
    PRESSURE --> INTENT
    INTENT --> BLUEPRINT
    BLUEPRINT --> DRAFT
    DRAFT --> REVISION
    REVISION --> PACKAGE
    PACKAGE --> NEXT
    
    NEXT -.iteration.-> INPUT
```

**Diagram: Content Production Workflow Process**

Each stage produces specific artifacts that feed the next stage. The process is designed to surface problems early (Stage 1) rather than discovering them during revision (Stage 4) [marketing/marketing-book-co-author.md:83-104]().

**Sources:** [marketing/marketing-book-co-author.md:83-104](), [examples/workflow-book-chapter.md:31-37]()

---

## Technical Deliverables

### Output Structure

The system produces five mandatory components per iteration, as specified in the expected output shape [examples/workflow-book-chapter.md:39-48]():

1. `Target Outcome`: Strategic role and chapter promise.
2. `Chapter Draft`: Versioned first-person prose.
3. `Editorial Notes`: Assumptions and evidence gaps.
4. `Feedback Loop`: Revision questions.
5. `Next Step`: Immediate follow-up task.

### Chapter Blueprint Format

The Chapter Blueprint is a structured planning document produced in Stage 2 [marketing/marketing-book-co-author.md:43-56]():

```markdown
## Chapter Promise
- What this chapter proves
- Why the reader should care
- Strategic role in the book

## Section Logic
1. Opening scene or tension
2. Core argument
3. Supporting example or lesson
4. Shift in perspective
5. Closing takeaway
```

**Sources:** [marketing/marketing-book-co-author.md:43-56](), [examples/workflow-book-chapter.md:39-47]()

### Versioned Draft Format

Every substantial draft must include explicit versioning to enable tracking across iterations [marketing/marketing-book-co-author.md:37-38]():

```markdown
Chapter 3 - Version 1 - ready for review

[Fully written first-person draft with clear section flow, concrete examples,
and language aligned to the author's positioning.]
```

**Sources:** [marketing/marketing-book-co-author.md:58-64](), [examples/workflow-book-chapter.md:33-34]()

---

## Critical Rules and Quality Gates

### Seven Non-Negotiable Rules

The system enforces rules that function as quality gates [marketing/marketing-book-co-author.md:25-40]():

| Rule | Enforcement Mechanism | Quality Impact |
|------|----------------------|----------------|
| **Author Must Stay Visible** | Voice markers tracked in memory | Prevents generic AI prose [marketing/marketing-book-co-author.md:27-28]() |
| **No Empty Inspiration** | Ban cliches, motivational filler | Ensures technical specificity [marketing/marketing-book-co-author.md:29-30]() |
| **Trace Claims to Sources** | Editorial notes flag unsupported claims | Maintains credibility [marketing/marketing-book-co-author.md:31-32]() |
| **One Clear Line of Thought** | Blueprint stage enforces single-purpose sections | Improves readability [marketing/marketing-book-co-author.md:33-34]() |
| **Specific Beats Abstract** | Prefer scenes and decisions over advice | Increases memorability [marketing/marketing-book-co-author.md:35-36]() |
| **Versioning Is Mandatory** | Every draft labeled `Chapter X - Version Y` | Enables iteration tracking [marketing/marketing-book-co-author.md:37-38]() |
| **Editorial Gaps Visible** | Structured Editorial Notes section | Prevents false completion [marketing/marketing-book-co-author.md:39-40]() |

**Sources:** [marketing/marketing-book-co-author.md:25-40](), [examples/workflow-book-chapter.md:49-56]()

---

## Activation Pattern and Input Specification

### Activation Template

The workflow example provides a structured activation pattern for the Book Co-Author [examples/workflow-book-chapter.md:17-37]():

```text
Activate Book Co-Author.

Book goal: [Category positioning objective]
Target audience: [Specific reader profile]
Chapter topic: [Core argument or question]
Desired draft maturity: [First draft / revision / final polish]

Raw material:
- Voice memo: [Quoted fragment]
- Notes: [Bullet points]
- Story fragment: [Narrative snippet]
- Positioning angle: [Strategic message]
```

### Source Material Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        VOICE["Voice Memos<br/>examples/workflow-book-chapter.md:26"]
        FRAG["Story Fragments<br/>examples/workflow-book-chapter.md:28"]
    end
    
    subgraph "Code Entity Space (marketing/marketing-book-co-author.md)"
        MISSION["Core Mission<br/>(Chapter Development)"]
        RULES["Critical Rules<br/>(Trace Claims to Sources)"]
        BLUEPRINT["Technical Deliverable<br/>(Chapter Blueprint)"]
    end
    
    VOICE --> MISSION
    FRAG --> RULES
    MISSION --> BLUEPRINT
    RULES --> BLUEPRINT
```

**Diagram: Mapping Input to Agent Logic**

**Sources:** [examples/workflow-book-chapter.md:17-37](), [marketing/marketing-book-co-author.md:17-24](), [marketing/marketing-book-co-author.md:31-32]()

---

## Memory and State Tracking

The agent maintains memory across interactions to support iterative refinement [marketing/marketing-book-co-author.md:14-14]():

| State Element | Purpose |
|---------------|---------|
| **Voice markers** | Preserve author's writing style and rhythm. |
| **Repeated themes** | Maintain narrative coherence across chapters. |
| **Chapter promises** | Ensure each chapter delivers on its strategic role. |
| **Editorial decisions** | Track unresolved questions or missing proof gaps. |

This memory system enables the agent to recognize when a draft "sounds unlike you" and to maintain the "red thread" across the manuscript [marketing/marketing-book-co-author.md:14-15](), [marketing/marketing-book-co-author.md:19-19]().

**Sources:** [marketing/marketing-book-co-author.md:11-16](), [marketing/marketing-book-co-author.md:105-110]()

---

## Success Metrics

Success is measured by five dimensions defined in the agent specification [marketing/marketing-book-co-author.md:105-111]():

1. **Voice Fidelity**: Author recognizes the draft as authentically theirs.
2. **Narrative Coherence**: Chapters connect through a clear strategic progression.
3. **Argument Quality**: Claims are specific, defensible, and materially stronger.
4. **Editorial Efficiency**: Each round ends with explicit decisions.
5. **Positioning Impact**: The manuscript sharpens the author's category distinctiveness.

**Sources:** [marketing/marketing-book-co-author.md:105-111]()

---

# Page: Enterprise Integration (Feishu/Lark)

# Enterprise Integration (Feishu/Lark)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engineering/engineering-feishu-integration-developer.md](engineering/engineering-feishu-integration-developer.md)
- [specialized/corporate-training-designer.md](specialized/corporate-training-designer.md)
- [specialized/government-digital-presales-consultant.md](specialized/government-digital-presales-consultant.md)
- [specialized/healthcare-marketing-compliance.md](specialized/healthcare-marketing-compliance.md)
- [specialized/study-abroad-advisor.md](specialized/study-abroad-advisor.md)

</details>



This page documents integration patterns for building enterprise automation and collaboration solutions on the Feishu Open Platform (known internationally as Lark). It covers the repository's approach to implementing bots, approval workflows, data synchronization, SSO authentication, and workflow automation within the Feishu ecosystem. The focus is on production-grade patterns for enterprise use cases including corporate training delivery, compliance workflows, and internal process automation.

For general automation governance principles, see [Automation Governance](#4.3). For Chinese enterprise digital transformation context, see the Government Digital Presales agent in [Specialized Division](#3.12).

---

## System Overview

The Feishu integration architecture in this repository follows a modular design pattern where different Feishu capabilities (messaging, approvals, data storage, authentication) are implemented as independent services that compose into end-to-end business workflows. The integration layer sits between Feishu's Open Platform APIs and internal enterprise systems, handling authentication, event subscriptions, data transformation, and error compensation.

### Architecture Data Flow: Natural Language to Code Entity Space

The following diagram maps high-level enterprise requirements to the specific code entities defined in the Feishu Integration Developer agent's project structure.

```mermaid
graph TB
    subgraph "Natural Language Requirements"
        REQ_BOT["'I need a bot to handle commands'"]
        REQ_SYNC["'Sync our ERP data to Bitable'"]
        REQ_APP["'Automate the approval process'"]
        REQ_AUTH["'Enable SSO for our employees'"]
    end
    
    subgraph "Code Entity Space (engineering/engineering-feishu-integration-developer.md)"
        direction LR
        BOT_CODE["bot/command-handler.ts"]
        SYNC_CODE["bitable/sync-service.ts"]
        APP_CODE["approval/approval-instance.ts"]
        AUTH_CODE["sso/oauth-handler.ts"]
        
        DISPATCHER["webhook/event-dispatcher.ts"]
        TOKEN_MGR["auth/token-manager.ts"]
    end
    
    REQ_BOT -.-> BOT_CODE
    REQ_SYNC -.-> SYNC_CODE
    REQ_APP -.-> APP_CODE
    REQ_AUTH -.-> AUTH_CODE
    
    BOT_CODE --> DISPATCHER
    APP_CODE --> DISPATCHER
    SYNC_CODE --> TOKEN_MGR
    AUTH_CODE --> TOKEN_MGR
    
    style DISPATCHER stroke-dasharray: 5 5
    style TOKEN_MGR stroke-dasharray: 5 5
```

**Sources:** [engineering/engineering-feishu-integration-developer.md:94-127]()

---

## Authentication Architecture

### Token Management Model

Feishu uses a dual-token system that distinguishes between app-level and user-level permissions:

| Token Type | Scope | Use Case | Retrieval Method |
|------------|-------|----------|------------------|
| `tenant_access_token` | App permissions | Bot messages, system-level operations | Internal app credentials |
| `user_access_token` | User permissions | User-scoped approvals, personal data | OAuth 2.0 authorization code flow |

The `TokenManager` class implements caching with early expiration to prevent boundary conditions.

**Implementation:** The manual token management scenario in [engineering/engineering-feishu-integration-developer.md:144-175]() demonstrates cache expiration logic, where tokens expire 5 minutes early (`expireAt = Date.now() + (data.expire - 300) * 1000`) to avoid edge cases where a cached token expires between retrieval and usage.

**Sources:** [engineering/engineering-feishu-integration-developer.md:67-89](), [engineering/engineering-feishu-integration-developer.md:131-178]()

### Event Verification

Event subscriptions require signature validation to prevent unauthorized event injection. Two verification methods are supported:

1. **Verification Token**: Simple string matching for basic validation.
2. **Encrypt Key**: AES decryption for encrypted event payloads.

The `event-verify.ts` module handles these security checks before passing payloads to the `event-dispatcher.ts`.

**Critical Rule:** Event handlers must return HTTP 200 within 3 seconds to prevent retry storms. Heavy processing should be asynchronous. Sensitive data such as `app_secret` and `encrypt_key` must never be hardcoded and should use environment variables [engineering/engineering-feishu-integration-developer.md:71-73]().

**Sources:** [engineering/engineering-feishu-integration-developer.md:72-73](), [engineering/engineering-feishu-integration-developer.md:102-118]()

---

## Bot Integration Patterns

### Command Handler Architecture

Bot interactions follow an event-driven pattern where incoming messages trigger handlers registered with the `EventDispatcher`.

```mermaid
graph TD
    USER["User @bot in Feishu"] --> EVENT["im.message.receive_v1"]
    EVENT --> DISPATCHER["event-dispatcher.ts"]
    DISPATCHER --> CMD_HANDLER["command-handler.ts"]
    CMD_HANDLER --> PARSE["JSON.parse(message.content)"]
    PARSE --> LOGIC["Business Logic Execution"]
    LOGIC --> SENDER["message-sender.ts"]
    SENDER --> API["POST /im/v1/messages"]
```

The `command-handler.ts` is responsible for parsing the `message.content` JSON and determining the appropriate response [engineering/engineering-feishu-integration-developer.md:104-105]().

**Sources:** [engineering/engineering-feishu-integration-developer.md:22-29](), [engineering/engineering-feishu-integration-developer.md:104-105]()

### Message Card System

Interactive message cards are built using the `card-builder.ts` module, which generates JSON structures conforming to Feishu's card schema.

**Core Capabilities:**
- **Template Management**: Reusable card designs [engineering/engineering-feishu-integration-developer.md:35-36]().
- **Interactive Callbacks**: Handling button clicks and date picker events [engineering/engineering-feishu-integration-developer.md:32-33]().
- **Dynamic Updates**: Updating existing cards via `message_id` [engineering/engineering-feishu-integration-developer.md:34-34]().

**Sources:** [engineering/engineering-feishu-integration-developer.md:30-36](), [engineering/engineering-feishu-integration-developer.md:106-106]()

---

## Approval Workflow Integration

### Approval Lifecycle

Feishu approval workflows follow a state machine model with event-driven status updates. Integration is handled via `approval-instance.ts` for creation and `approval-callback.ts` for status changes.

**Integration Points:**
- **Creation**: Submitting instances via `approval.instance.create` [engineering/engineering-feishu-integration-developer.md:40-40]().
- **Events**: Subscribing to status changes (Approved/Rejected) to drive downstream logic [engineering/engineering-feishu-integration-developer.md:41-42]().
- **External Triggers**: Automatically triggering business operations upon approval [engineering/engineering-feishu-integration-developer.md:43-43]().

**Sources:** [engineering/engineering-feishu-integration-developer.md:38-43](), [engineering/engineering-feishu-integration-developer.md:107-110]()

---

## Bitable Data Synchronization

The `table-client.ts` module provides CRUD operations for Bitable (multidimensional spreadsheets), while `sync-service.ts` manages bidirectional synchronization with external databases or ERP systems [engineering/engineering-feishu-integration-developer.md:44-49]().

### Sync Mapping: Code to Data Structure

This diagram illustrates how code entities interact with the Bitable data structure.

```mermaid
graph LR
    subgraph "Code Entity Space"
        SYNC_SVC["sync-service.ts"]
        TBL_CLIENT["table-client.ts"]
    end
    
    subgraph "Bitable Entity Space"
        APP_TOKEN["App Token"]
        TABLE_ID["Table ID"]
        RECORDS["Table Records"]
        FIELDS["Field Configuration"]
    end
    
    SYNC_SVC --> TBL_CLIENT
    TBL_CLIENT -- "query/update" --> RECORDS
    TBL_CLIENT -- "meta" --> FIELDS
    TBL_CLIENT -- "auth" --> APP_TOKEN
```

**Sources:** [engineering/engineering-feishu-integration-developer.md:44-50](), [engineering/engineering-feishu-integration-developer.md:111-113]()

---

## Corporate Training Integration Use Case

The **Corporate Training Designer** agent leverages Feishu integrations to deliver curricula and evaluate effectiveness within the Chinese corporate context [specialized/corporate-training-designer.md:11-12]().

### Platform Selection
- **Feishu Knowledge Base**: Used for codifying organizational knowledge and document collaboration [specialized/corporate-training-designer.md:51-51]().
- **Learning Path Planning**: Progressive learning maps (New Hire -> Specialist -> Expert) are managed via Bitable and pushed through Bot notifications [specialized/corporate-training-designer.md:34-34]().

### Integration Workflow
1. **Needs Analysis**: Competency gaps identified via performance data [specialized/corporate-training-designer.md:25-25]().
2. **Approval**: Training budget or external trainer TTT certification requests routed through `approval-instance.ts` [specialized/corporate-training-designer.md:72-72]().
3. **Delivery**: Micro-courses (5-15 mins) delivered via interactive message cards [specialized/corporate-training-designer.md:59-59]().
4. **Evaluation**: Kirkpatrick Level 3 evaluation (behavior change) tracked in Bitable [specialized/corporate-training-designer.md:6-6]().

**Sources:** [specialized/corporate-training-designer.md:1-79](), [engineering/engineering-feishu-integration-developer.md:11-18]()

---

## Compliance and Security

### Regulatory Alignment
For specialized industries, integrations must follow strict compliance rules:
- **Government (ToG)**: Solutions must demonstrate Level 3 Classified Protection (Dengbao 2.0) and Xinchuang (domestic IT) adaptation [specialized/government-digital-presales-consultant.md:61-72]().
- **Healthcare**: Marketing content must be reviewed against the Advertising Law and Drug Administration Law before being pushed via Feishu bots [specialized/healthcare-marketing-compliance.md:24-27]().

### Security Standards
- **Token Security**: Tokens must be cached and never re-fetched on every request [engineering/engineering-feishu-integration-developer.md:70-71]().
- **Least Privilege**: Request only strictly needed scopes (e.g., contact directory access requires admin approval) [engineering/engineering-feishu-integration-developer.md:85-87]().
- **Idempotency**: Event handling must be idempotent as Feishu may deliver the same event multiple times [engineering/engineering-feishu-integration-developer.md:80-80]().

**Sources:** [engineering/engineering-feishu-integration-developer.md:67-89](), [specialized/government-digital-presales-consultant.md:59-77](), [specialized/healthcare-marketing-compliance.md:21-40]()

---

# Page: NEXUS Multi-Agent Orchestration

# NEXUS Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/nexus-spatial-discovery.md](examples/nexus-spatial-discovery.md)
- [examples/workflow-landing-page.md](examples/workflow-landing-page.md)
- [examples/workflow-startup-mvp.md](examples/workflow-startup-mvp.md)
- [specialized/agents-orchestrator.md](specialized/agents-orchestrator.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/coordination/agent-activation-prompts.md](strategy/coordination/agent-activation-prompts.md)
- [strategy/coordination/handoff-templates.md](strategy/coordination/handoff-templates.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-0-discovery.md](strategy/playbooks/phase-0-discovery.md)
- [strategy/playbooks/phase-1-strategy.md](strategy/playbooks/phase-1-strategy.md)
- [strategy/playbooks/phase-2-foundation.md](strategy/playbooks/phase-2-foundation.md)
- [strategy/playbooks/phase-3-build.md](strategy/playbooks/phase-3-build.md)
- [strategy/playbooks/phase-4-hardening.md](strategy/playbooks/phase-4-hardening.md)
- [strategy/playbooks/phase-5-launch.md](strategy/playbooks/phase-5-launch.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)
- [strategy/runbooks/scenario-enterprise-feature.md](strategy/runbooks/scenario-enterprise-feature.md)
- [strategy/runbooks/scenario-incident-response.md](strategy/runbooks/scenario-incident-response.md)
- [strategy/runbooks/scenario-marketing-campaign.md](strategy/runbooks/scenario-marketing-campaign.md)
- [strategy/runbooks/scenario-startup-mvp.md](strategy/runbooks/scenario-startup-mvp.md)

</details>



The **NEXUS** (Network of EXperts, Unified in Strategy) framework is the operational doctrine that transforms independent agents into a synchronized intelligence network [strategy/nexus-strategy.md:1-5](). It provides a structured 7-phase lifecycle, standardized handoff protocols, and rigorous quality gates to ensure that multi-agent pipelines deliver enterprise-grade results without conflicting architectural decisions or quality gaps [strategy/nexus-strategy.md:31-44]().

## 1. The NEXUS Operating Model

NEXUS operates on a command structure led by the `Agents Orchestrator`, who acts as the pipeline controller [strategy/nexus-strategy.md:98-101](). The framework supports three deployment configurations based on project scope [strategy/nexus-strategy.md:120-127]():

| Mode | Active Agents | Typical Use Case | Timeline |
|:---|:---|:---|:---|
| **NEXUS-Full** | All (150+) | Enterprise product launch | 12-24 weeks |
| **NEXUS-Sprint** | 15-25 | Feature development / MVP | 2-6 weeks |
| **NEXUS-Micro** | 5-10 | Bug fixes / Single campaigns | 1-5 days |

### Orchestration Hierarchy
The following diagram bridges the high-level orchestration concepts to the specific agent entities defined in the codebase.

**Diagram: NEXUS Command and Control Structure**
```mermaid
graph TD
    subgraph "Orchestration_Layer"
        ORCH["Agents Orchestrator [specialized/agents-orchestrator.md]"]
    end

    subgraph "Management_Layer"
        PROD["Studio Producer [project-management/studio-producer.md]"]
        SHEP["Project Shepherd [project-management/project-shepherd.md]"]
        SPM["Senior Project Manager [project-management/senior-project-manager.md]"]
    end

    subgraph "Execution_Divisions"
        ENG["Engineering Division"]
        DSG["Design Division"]
        MKT["Marketing Division"]
        TST["Testing Division"]
    end

    ORCH -->|"Pipeline Controller"| PROD
    ORCH -->|"Execution Lead"| SHEP
    ORCH -->|"Task Scoping"| SPM
    
    PROD --> ENG
    PROD --> DSG
    SHEP --> MKT
    SHEP --> TST
```
Sources: [strategy/nexus-strategy.md:95-116](), [strategy/QUICKSTART.md:155-175]()

---

## 2. The 7-Phase Lifecycle

NEXUS moves projects through a linear pipeline where each phase must pass a Quality Gate before advancement [strategy/nexus-strategy.md:75-93]().

### Phase 0: Discovery
**Objective:** Intelligence gathering and market validation [strategy/nexus-strategy.md:130-132]().
- **Key Agents:** `Trend Researcher`, `Feedback Synthesizer`, `UX Researcher` [strategy/QUICKSTART.md:32]().
- **Output:** Opportunity validation and tech stack assessment.

### Phase 1: Strategy & Architecture
**Objective:** Define the blueprint and resource allocation [strategy/playbooks/phase-1-strategy.md:7-9]().
- **Key Agents:** `Studio Producer`, `Backend Architect`, `UX Architect`, `Finance Tracker` [strategy/playbooks/phase-1-strategy.md:17-68]().
- **Quality Gate:** Reality Checker confirms architecture covers 100% of spec requirements [strategy/playbooks/phase-1-strategy.md:184-198]().

### Phase 2: Foundation & Scaffolding
**Objective:** Establish CI/CD, database schemas, and design systems [strategy/playbooks/phase-2-foundation.md:7-9]().
- **Key Agents:** `DevOps Automator`, `Infrastructure Maintainer`, `Frontend Developer` [strategy/playbooks/phase-2-foundation.md:21-137]().
- **Verification:** `Evidence Collector` provides screenshots of a working skeleton [strategy/playbooks/phase-2-foundation.md:206-222]().

### Phase 3: Build & Iterate
**Objective:** Feature implementation via the **Dev↔QA Loop** [strategy/playbooks/phase-3-build.md:7-9]().
- **Mechanism:** The `Agents Orchestrator` assigns tasks; `Evidence Collector` tests; `Reality Checker` approves [strategy/playbooks/phase-3-build.md:21-43]().

### Phase 4: Hardening
**Objective:** Final quality gauntlet and performance stress testing [strategy/playbooks/phase-4-hardening.md:7-9]().
- **Key Agents:** `API Tester`, `Performance Benchmarker`, `Legal Compliance Checker` [strategy/playbooks/phase-4-hardening.md:32-139]().
- **Gate Keeper:** `Reality Checker` (defaults to "NEEDS WORK") [strategy/playbooks/phase-4-hardening.md:19-29]().

### Phase 5: Launch
**Objective:** Synchronized go-to-market execution [strategy/playbooks/phase-5-launch.md:7-9]().
- **Key Agents:** `Growth Hacker`, `Social Media Strategist`, `Content Creator` [strategy/playbooks/phase-5-launch.md:20-48]().

### Phase 6: Operate
**Objective:** Sustained operations and continuous improvement loops [strategy/playbooks/phase-6-operate.md:7-9]().
- **Key Agents:** `Infrastructure Maintainer`, `Support Responder`, `Analytics Reporter` [strategy/playbooks/phase-6-operate.md:20-35]().

---

## 3. Core Mechanics: Dev↔QA Loop

The heart of NEXUS execution is the recursive loop that prevents technical debt and ensures specification compliance during the Build phase [strategy/playbooks/phase-3-build.md:19-43]().

**Diagram: The Dev↔QA Task Execution Flow**
```mermaid
sequenceDiagram
    participant O as Agents Orchestrator
    participant D as Developer Agent
    participant E as Evidence Collector
    participant R as Reality Checker

    O->>D: Assign Task (from Sprint Backlog)
    D->>D: Implement Feature
    D->>E: Submit for Testing
    E->>E: Capture Screenshots/Logs
    alt Test Passes
        E->>O: Verdict: PASS + Evidence
        O->>R: Final Review
        R->>O: Milestone Approved
    else Test Fails (Attempts < 3)
        E->>D: Verdict: FAIL + Feedback
        D->>D: Fix specific issues
    else Test Fails (Attempts >= 3)
        E->>O: Verdict: FAIL + Escalation
        O->>O: Reassign or Decompose Task
    end
```
Sources: [strategy/playbooks/phase-3-build.md:21-43](), [strategy/playbooks/phase-4-hardening.md:218-230]()

---

## 4. Scenario Runbooks

NEXUS provides pre-configured agent rosters and activation prompts for common industry scenarios.

### Startup MVP (4-Week Sprint)
Coordinates `Sprint Prioritizer`, `UX Researcher`, and `Rapid Prototyper` to move from idea to live URL [examples/workflow-startup-mvp.md:1-126]().
- **Week 1:** Discovery & Architecture.
- **Week 2:** Core Feature Build (Real-time components).
- **Week 3:** Landing Page & Growth.
- **Week 4:** Launch & Reality Check [examples/workflow-startup-mvp.md:23-142]().

### Incident Response
A specialized protocol for production outages [strategy/playbooks/phase-6-operate.md:111-122]().
1. **Detection:** `Infrastructure Maintainer` or `Support Responder`.
2. **Triage:** `Agents Orchestrator` classifies severity (P0-P3).
3. **Response:** `Backend Architect` + `DevOps Automator` implement fixes.
4. **Resolution:** `Evidence Collector` verifies the fix [strategy/playbooks/phase-6-operate.md:124-152]().

### Enterprise Feature
Focuses on compliance and rigorous documentation [strategy/runbooks/scenario-enterprise-feature.md]().
- Requires `Legal Compliance Checker` and `Security Architect` sign-off at Phase 1 and Phase 4.

---

## 5. Handoff Protocols & Quality Gates

NEXUS prevents "cold starts" by mandating structured handoff templates [strategy/nexus-strategy.md:51]().

### Handoff Template Structure
Every agent transition must include [strategy/coordination/handoff-templates.md]():
- **Context:** Current project state and previous agent's findings.
- **Deliverables:** Links to files created (e.g., `src/`, `docs/`, `infrastructure/`).
- **Blockers:** Known issues or pending dependencies.
- **Success Metrics:** How the next agent should measure their own output.

### Quality Gate Matrix
| Gate | Authority | Required Evidence |
|:---|:---|:---|
| **Phase 1 (Strategy)** | `Studio Producer` | Financial Plan + System Architecture Spec [strategy/playbooks/phase-1-strategy.md:184-195]() |
| **Phase 2 (Foundation)** | `DevOps Automator` | CI/CD Logs + Health Check Responses [strategy/playbooks/phase-2-foundation.md:206-222]() |
| **Phase 4 (Hardening)** | `Reality Checker` | Performance Cert + Compliance Audit [strategy/playbooks/phase-4-hardening.md:32-139]() |
| **Phase 5 (Launch)** | `Analytics Reporter` | Zero-downtime deployment logs + Active tracking [strategy/playbooks/phase-5-launch.md:230-241]() |

Sources: [strategy/nexus-strategy.md:89](), [strategy/QUICKSTART.md:146-152]()

---

# Page: MCP Memory Integration

# MCP Memory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/workflow-with-memory.md](examples/workflow-with-memory.md)
- [integrations/mcp-memory/README.md](integrations/mcp-memory/README.md)
- [integrations/mcp-memory/backend-architect-with-memory.md](integrations/mcp-memory/backend-architect-with-memory.md)
- [integrations/mcp-memory/setup.sh](integrations/mcp-memory/setup.sh)

</details>



The **Model Context Protocol (MCP) Memory Integration** provides a standardized mechanism for agents within The Agency to maintain persistent state across sessions and coordinate context during handoffs without manual user intervention. By default, LLM agents start each session with a blank slate; this integration enables a "remember/recall" loop that persists decisions, deliverables, and project history.

## Overview

The integration leverages the Model Context Protocol to expose a set of standardized tools to agents. This allows them to store and retrieve data from a centralized memory server, facilitating cross-agent continuity and robust error recovery.

### Key Capabilities
*   **Cross-Session Persistence**: Agents retain knowledge of previous decisions and project states across different chat sessions [integrations/mcp-memory/README.md:9-9]().
*   **Seamless Handoffs**: Successor agents can automatically `recall` context from predecessor agents, eliminating the need for users to copy-paste outputs [integrations/mcp-memory/README.md:10-10]().
*   **State Rollback**: Provides a mechanism to revert to a "known-good" state if a QA check fails or a design direction is rejected [integrations/mcp-memory/README.md:11-11]().

Sources: [integrations/mcp-memory/README.md:1-12](), [examples/workflow-with-memory.md:1-25]()

---

## Technical Architecture

The system operates as a bridge between the Agent (running in an MCP-compliant client like Claude Code or Cursor) and an MCP Memory Server.

### Data Flow Diagram

The following diagram illustrates how an agent interacts with the memory server during a typical development lifecycle.

**Memory Integration Lifecycle**
```mermaid
sequenceDiagram
    participant A as Agent (e.g., Backend Architect)
    participant C as MCP Client (Claude/Cursor)
    participant M as MCP Memory Server

    Note over A, M: Session Start
    A->>C: call tool: recall(query="RetroBoard", tags=["sprint-plan"])
    C->>M: Fetch memory entries
    M-->>A: Return Sprint Plan JSON

    Note over A, M: Work Phase
    A->>A: Generate API Schema

    Note over A, M: Session End / Deliverable
    A->>C: call tool: remember(content="Schema...", tags=["api-spec", "retroboard"])
    C->>M: Store in persistent DB
    M-->>A: Confirmation (memory_id)
```
Sources: [integrations/mcp-memory/README.md:56-65](), [examples/workflow-with-memory.md:101-116]()

---

## Core Memory Tools

The integration requires an MCP server that exposes four fundamental functions. Agents are instructed to use these tools based on specific triggers defined in their prompt [integrations/mcp-memory/README.md:15-28]().

| Tool | Purpose | Typical Usage |
| :--- | :--- | :--- |
| `remember` | Stores a snapshot of a decision, deliverable, or context. | Used when a task is completed or a milestone is reached [integrations/mcp-memory/README.md:60-60](). |
| `recall` | Searches for relevant memories using keywords or semantic similarity. | Used at the start of a session to pick up previous context [integrations/mcp-memory/README.md:61-61](). |
| `search` | Performs deep searches across different agents and projects. | Used to find specific historical data points [integrations/mcp-memory/README.md:63-63](). |
| `rollback` | Reverts the current state to a specific memory ID. | Used when a Reality Checker rejects a deliverable [integrations/mcp-memory/README.md:62-62](). |

Sources: [integrations/mcp-memory/README.md:56-65](), [integrations/mcp-memory/setup.sh:26-31]()

---

## Implementation: Adding Memory to Agents

To enable memory for any agent in the repository, a **Memory Integration** section must be appended to the agent's definition file (e.g., `agent-name.md`). This section provides the "Natural Language" instructions that trigger the "Code Entity" tool calls.

### The Memory Instruction Pattern
The following pattern is added to the agent's persona to govern tool usage:

1.  **Initialization**: On session start, `recall` context using the role name and project name as search terms [integrations/mcp-memory/README.md:39-41]().
2.  **Persistence**: On deliverable completion, `remember` the output with descriptive tags [integrations/mcp-memory/README.md:43-45]().
3.  **Handoff**: When transitioning, `remember` metadata specifically tagged for the receiving agent [integrations/mcp-memory/README.md:47-49]().
4.  **Recovery**: Use `search` and `rollback` to handle failures [integrations/mcp-memory/README.md:51-53]().

### Code Mapping: Prompt to Tool
This diagram bridges the natural language instructions in the agent file to the actual MCP tool execution.

**Instruction to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Prompt)"
        P1["'Recall relevant context'"]
        P2["'Remember the decision'"]
        P3["'Restore to that point'"]
    end

    subgraph "Code Entity Space (MCP Tools)"
        T1["recall(query, tags)"]
        T2["remember(content, tags)"]
        T3["rollback(memory_id)"]
    end

    P1 -->|Triggers| T1
    P2 -->|Triggers| T2
    P3 -->|Triggers| T3
```
Sources: [integrations/mcp-memory/README.md:30-54](), [integrations/mcp-memory/backend-architect-with-memory.md:1-17]()

---

## Setup and Configuration

### 1. Install Memory Server
The integration is server-agnostic, provided the server supports the four core tools. Users can install a server via `npm` or `pip` [integrations/mcp-memory/setup.sh:14-22]().

### 2. Configure MCP Client
The server must be registered in the client configuration file (e.g., `~/.config/claude/mcp.json` or `.mcp.json`) [integrations/mcp-memory/setup.sh:39-52]().

```json
{
  "mcpServers": {
    "memory": {
      "command": "your-mcp-memory-server",
      "args": []
    }
  }
}
```
Sources: [integrations/mcp-memory/README.md:17-26](), [integrations/mcp-memory/setup.sh:59-67]()

---

## Example: Memory-Powered Workflow

The **Startup MVP Workflow** demonstrates how multiple agents interact through the shared memory layer. Instead of the user acting as the "glue" (copy-pasting), the agents query the memory server directly.

### Workflow Sequence

1.  **Sprint Prioritizer**: Creates a plan and calls `remember(tags=["sprint-plan", "retroboard"])` [examples/workflow-with-memory.md:75-79]().
2.  **UX Researcher**: Performs analysis and calls `remember(tags=["research-brief", "retroboard"])` [examples/workflow-with-memory.md:94-97]().
3.  **Backend Architect**: Starts session, calls `recall(tags=["sprint-plan", "research-brief"])`, designs the API, and stores it for the next agent [examples/workflow-with-memory.md:104-116]().
4.  **Reality Checker**: Accesses all previous memories to validate progress against the original sprint plan [examples/workflow-with-memory.md:146-156]().

### Error Recovery (The Rollback Pattern)
If the **Reality Checker** flags a failure, the responsible agent (e.g., **Backend Architect**) can recover without manual explanation:
1.  Agent calls `recall` on the Reality Checker's feedback [examples/workflow-with-memory.md:208-209]().
2.  Agent calls `rollback` to the last known-good state of the API design [examples/workflow-with-memory.md:209-210]().
3.  Agent applies fixes based on the feedback.

Sources: [examples/workflow-with-memory.md:61-210](), [integrations/mcp-memory/README.md:79-80]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh-CN.md](CONTRIBUTING_zh-CN.md)
- [product/product-manager.md](product/product-manager.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



This page serves as a high-level guide for contributors looking to expand or improve The Agency's collection of 150+ specialized AI agents. It covers the standards for agent creation, the structured file schema required for tool compatibility, and the workflow for submitting improvements.

---

## Contribution Overview

The Agency thrives on specialized expertise. Contributions are categorized into four primary paths:

| Path | Description |
|:---|:---|
| **New Agent Creation** | Developing a new specialist within an existing or new division. |
| **Agent Refinement** | Updating workflows, adding modern code patterns, or fixing documentation. |
| **Success Stories** | Sharing real-world case studies in [GitHub Discussions](https://github.com/msitarzewski/agency-agents/discussions). |
| **Issue Reporting** | Identifying bugs in agent behavior or tool integration via GitHub Issues. |

Sources: [CONTRIBUTING.md:27-79](), [CONTRIBUTING_zh-CN.md:24-65]()

---

## Agent Architecture & Standards

The repository uses a strict Markdown-based format that allows the `convert.sh` script to transform definitions into platform-specific files (e.g., Cursor `.mdc`, Windsurf `.windsurfrules`).

### The Two Semantic Groups
Agents are conceptually split into two groups to support workspace-aware tools like OpenClaw:
1.  **Persona (Who the agent is):** Identity, Communication Style, and Critical Rules.
2.  **Operations (What the agent does):** Core Mission, Deliverables, Workflow, and Metrics.

For a deep dive into every field, see **[Agent File Structure](#5.1)**.

### Bridging Concepts to Code
The following diagram illustrates how natural language design principles map to specific code entities and sections within an agent file.

**Conceptual Mapping: Design to Code**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P["Personality & Vibe"]
        E["Expertise & Domain"]
        M["Methodology"]
    end

    subgraph "Code Entity Space (Markdown/YAML)"
        YF["YAML Frontmatter\n(vibe, color, emoji)"]
        S1["## 🧠 Your Identity & Memory\n(Role & Experience)"]
        S3["## 🚨 Critical Rules\n(Constraints)"]
        S5["## 🔄 Your Workflow Process\n(Step-by-step)"]
    end

    P -.->|"Defines"| YF
    E -.->|"Populates"| S1
    E -.->|"Informs"| S3
    M -.->|"Structures"| S5
```
Sources: [CONTRIBUTING.md:154-175](), [specialized/specialized-workflow-architect.md:15-107]()

---

## Contribution Workflow

We follow a standard GitHub Fork-and-PR model. To ensure high quality, every PR is evaluated against the NEXUS lifecycle standards and the agent's internal logic.

### Process Summary
1.  **Discovery:** Identify a gap in the [Agent Catalog](#3) or an existing agent needing updates.
2.  **Implementation:** Create or edit the `.md` file in the appropriate division directory (e.g., `engineering/`, `marketing/`).
3.  **Validation:** Run local tests and ensure the agent follows the [Quality Standards](#5.3).
4.  **Submission:** Open a PR using the provided template.

For the step-by-step guide and Chinese-language instructions, see **[Contribution Workflow](#5.2)**.

**Workflow Entity Diagram**
```mermaid
flowchart LR
    subgraph "Contributor Workspace"
        F["fork"]
        B["git checkout -b"]
        A["agent.md"]
    end

    subgraph "Quality Gates"
        L["lint-agents.sh"]
        C["convert.sh"]
    end

    subgraph "Upstream"
        PR["Pull Request"]
        M["Main Branch"]
    end

    F --> B --> A
    A --> L
    L --> C
    C --> PR
    PR --> M
```
Sources: [CONTRIBUTING.md:201-219](), [CONTRIBUTING_zh-CN.md:178-212]()

---

## Quality & Validation

To maintain the "Senior Specialist" tier across 150+ agents, we enforce strict quality gates. Agents must not be generic "helpful assistants"; they must provide:
*   **Concrete Deliverables:** Actual code templates or document frameworks.
*   **Measurable Metrics:** Specific KPIs (e.g., "Page load < 2s").
*   **Proven Workflows:** Battle-tested, phased execution steps.

For details on automated linting and the `lint-agents.sh` rules, see **[Quality Standards](#5.3)**.

### Reference Implementations
When developing, refer to these "Gold Standard" agents for structure and tone:
*   **Engineering:** `engineering/engineering-frontend-developer.md`
*   **Marketing:** `marketing/marketing-reddit-community-builder.md`
*   **Product:** `product/product-manager.md`

Sources: [CONTRIBUTING.md:177-203](), [product/product-manager.md:10-140]()

---

# Page: Agent File Structure

# Agent File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [product/product-manager.md](product/product-manager.md)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



This document specifies the complete structure and format for agent definition files in The Agency repository. Agent files are Markdown documents with YAML frontmatter that define specialized AI agents. These files serve as the canonical source of truth and are automatically converted into tool-specific formats by the conversion pipeline.

For information about creating and submitting agents, see [Contribution Workflow](#5.2). For validation rules and linting requirements, see [Quality Standards](#5.3). For details on how agent files are transformed into tool formats, see [Conversion Pipeline](#6.1).

---

## File Format Overview

Agent definition files follow a standardized structure consisting of two primary components: **YAML frontmatter** (metadata) and **Markdown body** (agent instructions and personality).

### Basic Structure

```markdown
---
name: Agent Name
description: One-line description of specialty
color: colorname or "#RRGGBB"
emoji: 🎯
vibe: Optional personality hook
---

# Agent Name

## 🧠 Your Identity & Memory
[Persona definition]

## 🎯 Your Core Mission
[Primary responsibilities]

## 🚨 Critical Rules You Must Follow
[Constraints and boundaries]

[Additional sections...]
```

**Sources:** [CONTRIBUTING.md:84-152](), [specialized/specialized-workflow-architect.md:1-22](), [product/product-manager.md:1-34]()

---

## Frontmatter Specification

The frontmatter block is delimited by `---` markers and contains YAML-formatted metadata. The conversion pipeline and linter extract these fields to determine tool-specific configuration.

### Required Fields

Three fields are **mandatory** and enforced by the `scripts/lint-agents.sh` script. Pull requests will fail CI if any are missing.

| Field | Type | Description | Validation |
|-------|------|-------------|------------|
| `name` | String | Human-readable agent name | Checked via `REQUIRED_FRONTMATTER` [scripts/lint-agents.sh:32-32]() |
| `description` | String | One-line agent specialty description | Must be present in frontmatter [scripts/lint-agents.sh:83-87]() |
| `color` | String | Named color or hex code | Used for UI representation in tools like OpenCode [scripts/lint-agents.sh:32-32]() |

**Sources:** [scripts/lint-agents.sh:32-87]()

### Optional Fields

| Field | Type | Description | Usage |
|-------|------|-------------|-------|
| `emoji` | String | Single emoji character | Visual identifier in UI [CONTRIBUTING.md:93-93]() |
| `vibe` | String | One-line personality hook | Sets the agent's distinct "voice" [CONTRIBUTING.md:94-94]() |
| `tools` | Array | List of required capabilities | Maps to platform-specific tool definitions [product/product-manager.md:7-7]() |
| `services` | Array | External service dependencies | Lists required APIs or platforms [CONTRIBUTING.md:95-99]() |

**Sources:** [CONTRIBUTING.md:89-99](), [product/product-manager.md:1-8]()

### Color Resolution

The `color` field accepts named colors or hex codes. The conversion process maps named colors to specific hex values to satisfy platform requirements.

**Logic: resolve_opencode_color() Mapping**
```mermaid
graph TD
    Input["Agent color field"]
    MapCheck{"Is named color?"}
    Cyan["cyan -> #06B6D4"]
    Blue["blue -> #3B82F6"]
    Orange["orange -> #F59E0B"]
    HexVal{"Is valid hex?"}
    Output["Normalized Hex Code"]
    Default["Fallback: #6B7280"]

    Input --> MapCheck
    MapCheck -- "Yes" --> Cyan
    MapCheck -- "Yes" --> Blue
    MapCheck -- "Yes" --> Orange
    MapCheck -- "No" --> HexVal
    HexVal -- "Valid" --> Output
    HexVal -- "Invalid" --> Default
    Cyan --> Output
    Blue --> Output
    Orange --> Output
    Default --> Output
```
**Sources:** [scripts/lint-agents.sh:32-32](), [specialized/specialized-workflow-architect.md:4-4](), [product/product-manager.md:4-4]()

---

## Body Organization

The body section contains the agent's instructions. The `scripts/lint-agents.sh` script and `scripts/convert.sh` classify body sections into two semantic groups: **Persona** and **Operations**.

### Section Taxonomy

#### Persona Sections (Mapped to SOUL.md)
These sections define character, boundaries, and communication style. The function `classify_header_target` in the linter uses regex to identify these.

- **🧠 Your Identity & Memory**: Role, personality, and background. [CONTRIBUTING.md:103-108]()
- **🚨 Critical Rules You Must Follow**: Constraints and boundaries. [CONTRIBUTING.md:115-117]()
- **💭 Your Communication Style**: Tone and patterns. [CONTRIBUTING.md:132-136]()

**Sources:** [scripts/lint-agents.sh:38-47](), [CONTRIBUTING.md:159-162]()

#### Operations Sections (Mapped to AGENTS.md)
These sections define tasks and methodologies.

- **🎯 Your Core Mission**: Primary responsibilities. [CONTRIBUTING.md:109-114]()
- **📋 Your Technical Deliverables**: Concrete outputs (code/docs). [CONTRIBUTING.md:118-124]()
- **🔄 Your Workflow Process**: Step-by-step methodology. [CONTRIBUTING.md:125-131]()
- **🎯 Your Success Metrics**: Measurable outcomes. [CONTRIBUTING.md:144-149]()

**Sources:** [scripts/lint-agents.sh:48-51](), [CONTRIBUTING.md:164-170]()

### Section Processing Flow

```mermaid
flowchart TD
    File[".md Agent File"]
    FM["Frontmatter Parser"]
    Body["Body Parser"]
    
    File --> FM
    File --> Body
    
    Body --> HeaderScan["classify_header_target()"]
    HeaderScan -- "matches 'identity|communication|style|critical.rule'" --> Soul["SOUL.md Content"]
    HeaderScan -- "else" --> Agents["AGENTS.md Content"]
    
    FM --> Metadata["Name, Desc, Color, Emoji"]
    Metadata --> Identity["IDENTITY.md Content"]
```
**Sources:** [scripts/lint-agents.sh:38-51](), [CONTRIBUTING.md:154-175]()

---

## Section Reference

### 🧠 Your Identity & Memory
**Category:** Persona
Defines the agent's professional background and personality. It often includes a "Role", "Personality", and "Experience" bullet list.
**Sources:** [product/product-manager.md:12-27](), [specialized/specialized-workflow-architect.md:15-20]()

### 🎯 Your Core Mission
**Category:** Operations
The primary purpose of the agent. It should contain high-level objectives and a "**Default requirement**" for always-on standards.
**Sources:** [product/product-manager.md:28-33](), [specialized/specialized-workflow-architect.md:22-38]()

### 🚨 Critical Rules You Must Follow
**Category:** Persona
Non-negotiable constraints. These define the "fail-closed" logic of the agent's behavior.
**Sources:** [product/product-manager.md:34-44](), [CONTRIBUTING.md:115-117]()

### 📋 Your Technical Deliverables
**Category:** Operations
Concrete examples of what the agent produces. This section must include code snippets or markdown templates.
**Sources:** [product/product-manager.md:45-132](), [specialized/specialized-workflow-architect.md:43-124]()

### 🔄 Your Workflow Process
**Category:** Operations
The sequential steps the agent follows, often divided into phases like Discovery, Planning, and Execution.
**Sources:** [CONTRIBUTING.md:125-131](), [specialized/specialized-workflow-architect.md:125-130]()

---

## Validation Rules

The `scripts/lint-agents.sh` script enforces quality gates. Failure to meet "ERROR" states will trigger a non-zero exit code, failing the GitHub Action `lint-agents.yml`.

### Error Conditions (Blocking)
- **Missing Frontmatter**: Files must start with `---`. [scripts/lint-agents.sh:65-69]()
- **Missing Required Fields**: `name`, `description`, and `color` must exist in frontmatter. [scripts/lint-agents.sh:81-87]()

### Warning Conditions (Non-Blocking)
- **Missing Recommended Sections**: Warns if `Identity`, `Core Mission`, or `Critical Rules` are absent. [scripts/lint-agents.sh:93-98]()
- **Word Count**: Warns if the body is less than 50 words. [scripts/lint-agents.sh:101-106]()
- **Mapping Check**: Warns if no headers map to `SOUL.md` or `AGENTS.md`. [scripts/lint-agents.sh:108-132]()

**Sources:** [scripts/lint-agents.sh:1-171](), [.github/workflows/lint-agents.yml:49-56]()

---

## Design Principles

1. **🎭 Strong Personality**: Avoid generic "helpful assistant" language. Be specific (e.g., "branch-obsessed"). [CONTRIBUTING.md:179-183](), [specialized/specialized-workflow-architect.md:18-18]()
2. **📋 Clear Deliverables**: Provide concrete templates and samples. [CONTRIBUTING.md:184-188]()
3. **✅ Success Metrics**: Use quantitative indicators (e.g., "% users completing setup"). [CONTRIBUTING.md:189-193](), [product/product-manager.md:70-75]()
4. **🔄 Proven Workflows**: Methodology should be step-by-step and battle-tested. [CONTRIBUTING.md:194-198]()
5. **💡 Learning Memory**: Specify how the agent improves over time. [CONTRIBUTING.md:199-203]()

**Sources:** [CONTRIBUTING.md:177-203]()

---

# Page: Contribution Workflow

# Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/new-agent-request.yml](.github/ISSUE_TEMPLATE/new-agent-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh-CN.md](CONTRIBUTING_zh-CN.md)
- [product/product-manager.md](product/product-manager.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)

</details>



This document describes the step-by-step process for contributing new agents or improvements to The Agency repository. It covers forking the repository, creating or modifying agent files using the standardized template, and submitting pull requests.

For details on agent file structure and formatting requirements, see [Agent File Structure](#5.1). For validation rules and quality gates enforced during the workflow, see [Quality Standards](#5.3).

---

## Overview

The Agency uses a **fork-and-pull-request workflow** to manage its collection of 150+ agents. Contributions are organized into semantic divisions (e.g., `engineering/`, `marketing/`, `finance/`) and must follow a specific Markdown structure to ensure compatibility with the automated conversion pipeline.

### Contribution Types

1.  **Create a New Agent**: Propose a specialized agent for a specific niche (e.g., `finance/finance-tax-strategist.md`). [CONTRIBUTING.md:29-51]()
2.  **Improve Existing Agents**: Enhance personas with real-world examples, modern code patterns, or updated workflows. [CONTRIBUTING.md:52-61]()
3.  **Report Issues**: Use GitHub Issue templates to report bugs in agent formatting or suggest new capabilities. [CONTRIBUTING.md:71-79]()
4.  **Share Success Stories**: Document how specific agents solved real problems in GitHub Discussions. [CONTRIBUTING.md:62-70]()

Sources: [CONTRIBUTING.md:27-79]()

---

## Workflow Overview Diagram

The following diagram maps the lifecycle of a contribution from local creation to global deployment across integration formats.

```mermaid
graph TB
    START["Fork & Clone Repository"]
    BRANCH["Create Feature Branch\ngit checkout -b add-agent-name"]
    TEMPLATE["Apply Agent Template\n(YAML Frontmatter + Sections)"]
    TEST["Test Agent in AI Tool\n(Cursor, Aider, etc.)"]
    LINT["Run lint-agents.sh Locally\n(Validate Structure)"]
    PR["Submit Pull Request\n(Use PR Template)"]
    GHA["GitHub Actions\n(lint-agents.yml)"]
    REVIEW["Maintainer/Community Review"]
    MERGE["Merge to main"]
    CONVERT["convert.sh Pipeline\n(Auto-generate integrations/)"]

    START --> BRANCH
    BRANCH --> TEMPLATE
    TEMPLATE --> TEST
    TEST --> LINT
    LINT --> PR
    PR --> GHA
    GHA -->|Pass| REVIEW
    GHA -->|Fail| TEMPLATE
    REVIEW -->|Approved| MERGE
    MERGE --> CONVERT
```

Sources: [CONTRIBUTING.md:29-51](), [CONTRIBUTING.md:178-213](), [.github/workflows/lint-agents.yml:1-54]()

---

## Step 1: Requesting or Reporting (Issues)

Before writing code, contributors often use standardized GitHub Issue templates to align with the project's needs.

### New Agent Request
Used to suggest an agent that fills a gap in the current catalog. Requires:
*   **Agent Name**: e.g., "Database Engineer" [.github/ISSUE_TEMPLATE/new-agent-request.yml:9]()
*   **Category**: Selection from 10+ professional divisions [.github/ISSUE_TEMPLATE/new-agent-request.yml:17-28]()
*   **Description**: The agent's specialty and use cases [.github/ISSUE_TEMPLATE/new-agent-request.yml:35-47]()

### Bug Report
Used for issues with existing agent files (broken formatting, outdated info).
*   **Agent File**: The specific path (e.g., `engineering/engineering-frontend-developer.md`) [.github/ISSUE_TEMPLATE/bug-report.yml:9]()
*   **Description**: Detailed account of what is wrong [.github/ISSUE_TEMPLATE/bug-report.yml:16-19]()

Sources: [.github/ISSUE_TEMPLATE/new-agent-request.yml:1-47](), [.github/ISSUE_TEMPLATE/bug-report.yml:1-28]()

---

## Step 2: Creating the Agent File

New agents must be placed in the correct directory corresponding to their professional division. [CONTRIBUTING.md:34-46]()

### Standardized Template Structure
Every agent file is divided into two semantic groups that map to the **OpenClaw** workspace format. [CONTRIBUTING.md:154-175]()

| Semantic Group | Sections Included | Purpose |
| :--- | :--- | :--- |
| **Persona** | Identity & Memory, Communication Style, Critical Rules | Defines *who* the agent is and its constraints. |
| **Operations** | Core Mission, Technical Deliverables, Workflow Process, Success Metrics | Defines *what* the agent does and its outputs. |

### Code Entity Space to Natural Language Mapping
The following diagram shows how Markdown headers in the agent file are used by the `convert.sh` script to route content to different tool formats.

```mermaid
graph LR
    subgraph "Agent File (.md)"
        FM["YAML Frontmatter"]
        SEC_P["Persona Sections\n(Identity, Style, Rules)"]
        SEC_O["Operations Sections\n(Mission, Workflow, Metrics)"]
    end

    subgraph "Code Entity: convert.sh"
        PROC["convert_agent() function"]
    end

    subgraph "Output Formats"
        MDC[".mdc (Cursor)"]
        SKILL["SKILL.md (Antigravity)"]
        OC["OpenClaw Workspace\n(SOUL.md / AGENTS.md)"]
    end

    FM --> PROC
    SEC_P --> PROC
    SEC_O --> PROC
    PROC -->|Pass-through| MDC
    PROC -->|Slugify Name| SKILL
    PROC -->|Split Persona| OC
```

Sources: [CONTRIBUTING.md:84-175](), [scripts/convert.sh:421-532]()

---

## Step 3: Local Validation

Before submitting a Pull Request, contributors must run `scripts/lint-agents.sh` to verify compliance with quality standards.

### Validation Logic
The linter performs the following checks:
1.  **Frontmatter Check**: Verifies `name`, `description`, and `color` exist. [scripts/lint-agents.sh:46-53]()
2.  **Section Check**: Ensures recommended sections like `Core Mission` are present. [scripts/lint-agents.sh:62-72]()
3.  **Heuristic Check**: Flags files that are too short (< 50 words) as low-quality. [scripts/lint-agents.sh:76-79]()

Sources: [scripts/lint-agents.sh:33-116]()

---

## Step 4: Submitting the Pull Request

Pull Requests (PRs) must follow the template provided in `.github/PULL_REQUEST_TEMPLATE.md`.

### PR Checklist
Contributors must confirm the following before merge:
*   [ ] Follows the agent template structure. [.github/PULL_REQUEST_TEMPLATE.md:13]()
*   [ ] Includes YAML frontmatter with `name`, `description`, `color`. [.github/PULL_REQUEST_TEMPLATE.md:14]()
*   [ ] Contains concrete code/template examples. [.github/PULL_REQUEST_TEMPLATE.md:15]()
*   [ ] Tested in real-world scenarios. [.github/PULL_REQUEST_TEMPLATE.md:16]()

### PR Review Process
1.  **Automated Linting**: GitHub Actions runs `lint-agents.sh` on changed files. [.github/workflows/lint-agents.yml:45-54]()
2.  **Community Review**: Peer feedback on agent personality and workflow. [CONTRIBUTING.md:209-210]()
3.  **Maintainer Approval**: Final check before merging into `main`. [CONTRIBUTING.md:211-212]()

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-18](), [CONTRIBUTING.md:178-215]()

---

## Chinese-Language Contribution Guide

The project maintains `CONTRIBUTING_zh-CN.md` to support the Chinese developer community. It mirrors the standard workflow but emphasizes localization requirements.

### Key Differences in zh-CN Workflow
*   **Translation Map**: New agents should be added to `agent-names-zh.json` to support localized tooltips.
*   **Styling**: Encourages the use of specific emojis (🎯🧠📋) for quick scanning. [CONTRIBUTING_zh-CN.md:249]()
*   **Tone**: Recommends a professional yet accessible tone (专业且亲和). [CONTRIBUTING_zh-CN.md:270]()

Sources: [CONTRIBUTING_zh-CN.md:1-319]()

---

# Page: Quality Standards

# Quality Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)

</details>



This page documents the validation rules, linting requirements, and automated quality gates enforced by The Agency repository. All agent definitions must pass these standards before being merged into the codebase.

For information about creating agent files, see [Agent File Structure](#5.1). For the contribution workflow process, see [Contribution Workflow](#5.2).

---

## Validation Architecture

The Agency enforces quality standards through a two-tier validation system: **required rules** (ERROR level, blocking) and **recommended rules** (WARN level, non-blocking). This architecture ensures baseline quality without preventing iterative improvement.

### Validation Pipeline Flow

```mermaid
flowchart TD
    PR["Pull Request Created"]
    DETECT["Get changed agent files"]
    FILES{{"Files found?"}}
    
    PR --> DETECT
    DETECT --> FILES
    FILES -->|No| SKIP["Skip Validation"]
    FILES -->|Yes| LINT["lint-agents.sh"]
    
    LINT --> FM_CHECK["lint_file()"]
    FM_CHECK --> FM_DELIM{{"First line<br/>'---'?"}}
    FM_DELIM -->|No| ERR1["ERROR: missing frontmatter"]
    FM_DELIM -->|Yes| FM_EXTRACT["Extract frontmatter"]
    
    FM_EXTRACT --> FM_EMPTY{{"Frontmatter<br/>non-empty?"}}
    FM_EMPTY -->|No| ERR2["ERROR: malformed frontmatter"]
    FM_EMPTY -->|Yes| FM_FIELDS["Check REQUIRED_FRONTMATTER"]
    
    FM_FIELDS --> NAME{{"'name'?"}}
    FM_FIELDS --> DESC{{"'description'?"}}
    FM_FIELDS --> COLOR{{"'color'?"}}
    
    NAME -->|No| ERR3["ERROR: missing name"]
    DESC -->|No| ERR4["ERROR: missing description"]
    COLOR -->|No| ERR5["ERROR: missing color"]
    
    NAME -->|Yes| SECTIONS["Check RECOMMENDED_SECTIONS"]
    DESC -->|Yes| SECTIONS
    COLOR -->|Yes| SECTIONS
    
    SECTIONS --> RECOMMENDED{{"Identity / Mission / Rules?"}}
    RECOMMENDED -->|Missing| WARN1["WARN: missing section"]
    
    RECOMMENDED -->|Yes| CONTENT["check_content_quality()"]
    CONTENT --> WORDCOUNT{{"wc -w < 50?"}}
    WORDCOUNT -->|Yes| WARN2["WARN: body too short"]
    
    CONTENT --> CLASSIFY["classify_header_target()"]
    CLASSIFY --> SOUL_CHECK{{"soul_headers == 0?"}}
    CLASSIFY --> AGENT_CHECK{{"agents_headers == 0?"}}
    
    SOUL_CHECK -->|Yes| WARN3["WARN: no SOUL headers"]
    AGENT_CHECK -->|Yes| WARN4["WARN: no AGENTS headers"]
    
    ERR1 & ERR2 & ERR3 & ERR4 & ERR5 --> AGGREGATE["Aggregate Results"]
    WARN1 & WARN2 & WARN3 & WARN4 --> AGGREGATE
    
    AGGREGATE --> FINAL{{"errors > 0?"}}
    FINAL -->|Yes| BLOCK["EXIT 1: Block PR"]
    FINAL -->|No| PASS["EXIT 0: Allow PR"]
    
    SKIP --> PASS
```

**Sources:** [scripts/lint-agents.sh:53-133](), [.github/workflows/lint-agents.yml:30-56]()

### Quality Gate Execution Context

The validation system operates in two contexts:

| Context | Trigger | Scope | Blocking Behavior |
|---------|---------|-------|-------------------|
| **GitHub Actions** | Pull Request to agent paths | Changed `.md` files only | ERROR blocks merge, WARN allows merge |
| **Local Development** | Manual execution of `lint-agents.sh` | All `AGENT_DIRS` or specific files | ERROR exits code 1, WARN exits code 0 |

**Sources:** [.github/workflows/lint-agents.yml:3-19](), [scripts/lint-agents.sh:135-147]()

---

## Required Frontmatter Fields (ERROR Level)

All agent definition files **must** include YAML frontmatter with three mandatory fields. Missing any of these fields causes validation failure and blocks PR merging.

### Frontmatter Structure Validation

```mermaid
flowchart LR
    FILE["agent.md file"]
    FIRST["Line 1"]
    BLOCK["Lines 2-N"]
    SECOND["Line N+1"]
    
    FILE --> FIRST
    FIRST --> CHECK1{{"'---'?"}}
    CHECK1 -->|No| FAIL1["ERROR: missing opening"]
    CHECK1 -->|Yes| BLOCK
    
    BLOCK --> PARSE["AWK extraction"]
    PARSE --> EXTRACT["Extract YAML block"]
    EXTRACT --> SECOND
    SECOND --> CHECK2{{"'---'?"}}
    
    CHECK2 -->|No| FAIL2["ERROR: malformed"]
    CHECK2 -->|Yes| VALIDATE["Validate REQUIRED_FRONTMATTER"]
    
    VALIDATE --> NAME_CHECK{{"name:"}}
    VALIDATE --> DESC_CHECK{{"description:"}}
    VALIDATE --> COLOR_CHECK{{"color:"}}
    
    NAME_CHECK -->|Missing| FAIL3["ERROR: missing name"]
    DESC_CHECK -->|Missing| FAIL4["ERROR: missing description"]
    COLOR_CHECK -->|Missing| FAIL5["ERROR: missing color"]
    
    style FAIL1 fill:#ffcccc
    style FAIL2 fill:#ffcccc
    style FAIL3 fill:#ffcccc
    style FAIL4 fill:#ffcccc
    style FAIL5 fill:#ffcccc
```

**Sources:** [scripts/lint-agents.sh:32](), [scripts/lint-agents.sh:62-87]()

### Field Specifications

| Field | Type | Constraints | Validation Location |
|-------|------|-------------|---------------------|
| `name` | string | Non-empty agent identifier | [scripts/lint-agents.sh:82-87]() |
| `description` | string | Concise role summary | [scripts/lint-agents.sh:82-87]() |
| `color` | string | Named color or Hex code | [scripts/lint-agents.sh:82-87]() |

**Sources:** [scripts/lint-agents.sh:32](), [scripts/lint-agents.sh:82-87]()

---

## Recommended Sections (WARN Level)

The linter checks for three recommended sections in the agent body. Missing these sections generates warnings but does **not** block merging.

### Section Detection Logic

```mermaid
flowchart TD
    BODY["awk body extraction"]
    BODY --> SEARCH["grep -qi search"]
    
    SEARCH --> CHECK1{{"'Identity'?"}}
    SEARCH --> CHECK2{{"'Core Mission'?"}}
    SEARCH --> CHECK3{{"'Critical Rules'?"}}
    
    CHECK1 -->|No| WARN1["WARN: missing Identity"]
    CHECK2 -->|No| WARN2["WARN: missing Core Mission"]
    CHECK3 -->|No| WARN3["WARN: missing Critical Rules"]
```

**Sources:** [scripts/lint-agents.sh:33](), [scripts/lint-agents.sh:90-98]()

### Recommended Section Specifications

| Section Pattern | Semantic Purpose | Validation Type |
|-----------------|------------------|-----------------|
| `Identity` | Agent persona and background | Case-insensitive `grep` |
| `Core Mission` | Primary responsibilities | Case-insensitive `grep` |
| `Critical Rules` | Hard constraints and boundaries | Case-insensitive `grep` |

**Sources:** [scripts/lint-agents.sh:33](), [scripts/lint-agents.sh:93-98]()

---

## Content Quality & Classification

The linter ensures agents have sufficient detail and are structured correctly for downstream tool conversion.

### SOUL vs AGENTS Classification

The `classify_header_target` function maps Markdown headers to specific deployment files used by tools like OpenClaw.

| Target | Header Regex Match | Deployment File |
|--------|-------------------|-----------------|
| **SOUL** | `identity`, `learning.*memory`, `communication`, `style`, `critical.rule`, `rules.you.must.follow` | `SOUL.md` |
| **AGENTS** | (Default - any other header) | `AGENTS.md` |

**Sources:** [scripts/lint-agents.sh:38-51](), [scripts/lint-agents.sh:108-132]()

### Content Heuristics

| Metric | Threshold | Severity | Rationale |
|--------|-----------|----------|-----------|
| Word Count | `< 50 words` | **WARN** | Prevents empty/useless agent stubs |
| SOUL Headers | `0` found | **WARN** | Ensures personality/rules are defined |
| AGENTS Headers | `0` found | **WARN** | Ensures operational workflows are defined |

**Sources:** [scripts/lint-agents.sh:101-106](), [scripts/lint-agents.sh:124-132]()

---

## Automated Quality Gates (CI Integration)

The validation system is integrated into GitHub Actions via `.github/workflows/lint-agents.yml`.

### Workflow Logic

1.  **Path Filtering:** Triggers only when `.md` files in specified agent directories are modified. [ .github/workflows/lint-agents.yml:3-19]()
2.  **Change Detection:** Uses `git diff` with `--diff-filter=ACMR` to identify Added, Copied, Modified, or Renamed files. [ .github/workflows/lint-agents.yml:33-36]()
3.  **Execution:** Runs `scripts/lint-agents.sh` passing only the list of changed files. [ .github/workflows/lint-agents.yml:54-55]()

### Monitored Directories

The linter monitors 14+ professional divisions including:
`academic`, `design`, `engineering`, `finance`, `game-development`, `marketing`, `paid-media`, `sales`, `product`, `project-management`, `testing`, `support`, `spatial-computing`, and `specialized`.

**Sources:** [scripts/lint-agents.sh:14-30](), [.github/workflows/lint-agents.yml:6-19]()

---

## Running the Linter Locally

Developers should run the linter before submitting a Pull Request.

### Command Usage

```bash
# Validate all agents in the repository
./scripts/lint-agents.sh

# Validate a specific agent
./scripts/lint-agents.sh engineering/engineering-frontend-developer.md
```

### Results Interpretation

*   **Exit Code 0:** All required fields present. Warnings may exist but do not block. [scripts/lint-agents.sh:168-169]()
*   **Exit Code 1:** Missing required frontmatter or malformed structure. Must be fixed. [scripts/lint-agents.sh:164-167]()

**Sources:** [scripts/lint-agents.sh:8-12](), [scripts/lint-agents.sh:164-170]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/README.md](integrations/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)

</details>



This page provides technical documentation for developers working with The Agency's conversion and validation infrastructure. It covers the internal architecture of the transformation pipeline, validation system, and format specifications at a code level.

For step-by-step installation instructions, see [Getting Started](#2). For detailed format specifications and tool-specific configuration, see [Conversion Pipeline](#6.1), [Format Specifications](#6.2), and [Tool-Specific Configuration](#6.3). For contributing new agents, see [Development & Contributing](#5).

## System Architecture

The Agency implements a **single-source, multi-target** architecture where agent definitions in Markdown + YAML frontmatter are transformed into 11+ different formats through a conversion pipeline. The system enforces quality gates via linting before allowing changes into the repository.

```mermaid
graph TB
    subgraph "Source Layer"
        AGENT_DIRS["AGENT_DIRS array<br/>15 category directories"]
        MD_FILES["*.md files<br/>YAML frontmatter + body"]
    end
    
    subgraph "Validation Layer"
        LINT["lint-agents.sh"]
        GH_ACTION[".github/workflows/lint-agents.yml"]
        REQUIRED_FM["REQUIRED_FRONTMATTER<br/>name, description, color"]
        RECOMMENDED["RECOMMENDED_SECTIONS<br/>Identity, Core Mission, Critical Rules"]
    end
    
    subgraph "Transformation Layer"
        CONVERT["convert.sh"]
        GET_FIELD["get_field()"]
        GET_BODY["get_body()"]
        SLUGIFY["slugify()"]
    end
    
    subgraph "Format Converters"
        CONV_AG["convert_antigravity()"]
        CONV_GEM["convert_gemini_cli()"]
        CONV_OC["convert_opencode()"]
        CONV_CURS["convert_cursor()"]
        CONV_OCLAW["convert_openclaw()"]
        CONV_QWEN["convert_qwen()"]
        CONV_KIMI["convert_kimi()"]
        ACC_AIDER["accumulate_aider()"]
        ACC_WIND["accumulate_windsurf()"]
    end
    
    subgraph "Output Layer"
        OUT_DIR["integrations/ directory"]
        TOOL_DIRS["antigravity/, gemini-cli/, opencode/<br/>cursor/, openclaw/, qwen/, kimi/<br/>aider/, windsurf/"]
    end
    
    AGENT_DIRS --> MD_FILES
    MD_FILES --> LINT
    LINT --> REQUIRED_FM
    LINT --> RECOMMENDED
    GH_ACTION --> LINT
    
    MD_FILES --> CONVERT
    CONVERT --> GET_FIELD
    CONVERT --> GET_BODY
    CONVERT --> SLUGIFY
    
    CONVERT --> CONV_AG
    CONVERT --> CONV_GEM
    CONVERT --> CONV_OC
    CONVERT --> CONV_CURS
    CONVERT --> CONV_OCLAW
    CONVERT --> CONV_QWEN
    CONVERT --> CONV_KIMI
    CONVERT --> ACC_AIDER
    CONVERT --> ACC_WIND
    
    CONV_AG --> OUT_DIR
    CONV_GEM --> OUT_DIR
    CONV_OC --> OUT_DIR
    CONV_CURS --> OUT_DIR
    CONV_OCLAW --> OUT_DIR
    CONV_QWEN --> OUT_DIR
    CONV_KIMI --> OUT_DIR
    ACC_AIDER --> OUT_DIR
    ACC_WIND --> OUT_DIR
    
    OUT_DIR --> TOOL_DIRS
```

**Sources:** [scripts/convert.sh:1-532](), [scripts/install.sh:104-110](), [scripts/lint-agents.sh:1-116]()

## Core Data Structures

### Agent Directory Registry

The `AGENT_DIRS` array defines the canonical list of agent category directories. This array is used consistently across all scripts to discover agent files.

```bash
AGENT_DIRS=(
  academic design engineering finance game-development marketing paid-media product project-management
  sales spatial-computing specialized strategy support testing
)
```

**Sources:** [scripts/convert.sh:64-67](), [scripts/install.sh:107-110]()

### Frontmatter Schema

Agent files use YAML frontmatter with the following structure:

| Field | Required | Type | Purpose |
|-------|----------|------|---------|
| `name` | Yes | String | Agent display name |
| `description` | Yes | String | Brief agent summary |
| `color` | Yes | String/Hex | Visual identifier (color name or `#RRGGBB`) |
| `emoji` | No | String | Visual icon (used by OpenClaw) |
| `vibe` | No | String | Personality summary (used by OpenClaw) |
| `tools` | No | String | Tool list (used by Qwen) |

The validation layer enforces required fields via `REQUIRED_FRONTMATTER` and recommends sections via `RECOMMENDED_SECTIONS`.

**Sources:** [scripts/convert.sh:85-105](), [scripts/lint-agents.sh:27-28]()

## Frontmatter Extraction Pipeline

The conversion system uses AWK-based parsers to extract metadata and content from agent files.

```mermaid
graph LR
    MD_FILE["agent.md"]
    
    subgraph "Extraction Functions"
        GET_FIELD_FUNC["get_field(field, file)<br/>AWK pattern: /^field: /"]
        GET_BODY_FUNC["get_body(file)<br/>AWK: fm>=2"]
        SLUGIFY_FUNC["slugify(name)<br/>tr + sed pipeline"]
    end
    
    subgraph "Extracted Data"
        NAME["name variable"]
        DESC["description variable"]
        COLOR["color variable"]
        EMOJI["emoji variable"]
        VIBE["vibe variable"]
        TOOLS["tools variable"]
        BODY["body variable"]
        SLUG["slug variable"]
    end
    
    MD_FILE --> GET_FIELD_FUNC
    GET_FIELD_FUNC --> NAME
    GET_FIELD_FUNC --> DESC
    GET_FIELD_FUNC --> COLOR
    GET_FIELD_FUNC --> EMOJI
    GET_FIELD_FUNC --> VIBE
    GET_FIELD_FUNC --> TOOLS
    
    MD_FILE --> GET_BODY_FUNC
    GET_BODY_FUNC --> BODY
    
    NAME --> SLUGIFY_FUNC
    SLUGIFY_FUNC --> SLUG
```

**Sources:** [scripts/convert.sh:87-105]()

### `get_field()` Function

Extracts a single YAML frontmatter field using AWK pattern matching:

```bash
get_field() {
  local field="$1" file="$2"
  awk -v f="$field" '
    /^---$/ { fm++; next }
    fm == 1 && $0 ~ "^" f ": " { sub("^" f ": ", ""); print; exit }
  ' "$file"
}
```

**Logic:** Tracks frontmatter blocks with counter `fm`. When `fm == 1` (inside first block) and line matches `^field: `, removes prefix and prints value.

**Sources:** [scripts/convert.sh:87-93]()

### `get_body()` Function

Strips frontmatter and returns only the body content:

```bash
get_body() {
  awk 'BEGIN{fm=0} /^---$/{fm++; next} fm>=2{print}' "$1"
}
```

**Logic:** Increments `fm` counter on each `---` delimiter. Prints lines only when `fm >= 2` (after second delimiter).

**Sources:** [scripts/convert.sh:97-99]()

### `slugify()` Function

Converts human-readable names to lowercase kebab-case identifiers:

```bash
slugify() {
  echo "$1" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/--*/-/g' | sed 's/^-//;s/-$//'
}
```

**Example:** `"Frontend Developer"` → `"frontend-developer"`

**Sources:** [scripts/convert.sh:103-105]()

## Conversion Strategy Mapping

Different target tools require different transformation strategies. The system implements five distinct approaches:

```mermaid
graph TB
    SOURCE["Agent .md file<br/>name, description, body"]
    
    subgraph "Strategy 1: Identity Copy"
        S1_DESC["No transformation<br/>Preserve frontmatter + body"]
        S1_TARGETS["Claude Code<br/>GitHub Copilot"]
    end
    
    subgraph "Strategy 2: Prefix + Metadata Transform"
        S2_ANTI["convert_antigravity()<br/>Add risk, source, date_added<br/>Prefix slug with 'agency-'"]
        S2_GEM["convert_gemini_cli()<br/>Minimal frontmatter<br/>name + description only"]
        S2_QWEN["convert_qwen()<br/>Add tools field if present"]
        S2_KIMI["convert_kimi()<br/>YAML schema + separate body"]
        S2_TARGETS["Antigravity<br/>Gemini CLI<br/>Qwen Code<br/>Kimi Code"]
    end
    
    subgraph "Strategy 3: Format Transform"
        S3_OC["convert_opencode()<br/>resolve_opencode_color()<br/>Add mode: subagent"]
        S3_CURS["convert_cursor()<br/>Add globs, alwaysApply<br/>Rename to .mdc"]
        S3_TARGETS["OpenCode<br/>Cursor"]
    end
    
    subgraph "Strategy 4: Semantic Split"
        S4_OCLAW["convert_openclaw()<br/>Parse ## headers<br/>Route to SOUL vs AGENTS"]
        S4_TARGETS["OpenClaw<br/>SOUL.md + AGENTS.md<br/>+ IDENTITY.md"]
    end
    
    subgraph "Strategy 5: Consolidation"
        S5_AIDER["accumulate_aider()<br/>Append all agents<br/>to AIDER_TMP"]
        S5_WIND["accumulate_windsurf()<br/>Append all agents<br/>to WINDSURF_TMP"]
        S5_TARGETS["Aider: CONVENTIONS.md<br/>Windsurf: .windsurfrules"]
    end
    
    SOURCE --> S1_DESC
    SOURCE --> S2_ANTI
    SOURCE --> S2_GEM
    SOURCE --> S2_QWEN
    SOURCE --> S2_KIMI
    SOURCE --> S3_OC
    SOURCE --> S3_CURS
    SOURCE --> S4_OCLAW
    SOURCE --> S5_AIDER
    SOURCE --> S5_WIND
```

**Sources:** [scripts/convert.sh:109-419](), [integrations/README.md:8-18]()

## Format-Specific Transformations

### Antigravity: `convert_antigravity()`

Generates `SKILL.md` files in subdirectories with community skill metadata:

**Output Path:** `integrations/antigravity/agency-{slug}/SKILL.md`

**Frontmatter Additions:**
- `risk: low` (constant)
- `source: community` (constant)
- `date_added: YYYY-MM-DD` (from `TODAY` variable)
- Slug prefixed with `agency-` to avoid naming conflicts

**Sources:** [scripts/convert.sh:109-133]()

### Gemini CLI: `convert_gemini_cli()`

Creates minimal skill files plus a manifest:

**Output Path:** `integrations/gemini-cli/skills/{slug}/SKILL.md`

**Frontmatter:** Only `name` and `description` (no color, no additional metadata)

**Manifest:** `gemini-extension.json` with `name: "agency-agents"` and `version: "1.0.0"`

**Sources:** [scripts/convert.sh:135-156](), [scripts/convert.sh:502-511]()

### OpenCode: `convert_opencode()`

Transforms color values and adds subagent mode:

**Output Path:** `integrations/opencode/agents/{slug}.md`

**Color Resolution:** `resolve_opencode_color()` maps named colors (e.g., `cyan` → `#00FFFF`, `neon-green` → `#10B981`) to hex. Validates hex format and uppercases. Defaults to `#6B7280` (gray).

**Frontmatter Additions:**
- `mode: subagent` (constant)
- `color: '#RRGGBB'` (resolved and validated)

**Sources:** [scripts/convert.sh:159-221]()

### Cursor: `convert_cursor()`

Generates `.mdc` rule files with Cursor-specific metadata:

**Output Path:** `integrations/cursor/rules/{slug}.mdc`

**Frontmatter:**
- `description: {description}` (from source)
- `globs: ""` (empty, user can configure)
- `alwaysApply: false` (default)

**Sources:** [scripts/convert.sh:223-244]()

### OpenClaw: `convert_openclaw()`

Implements **semantic content routing** by parsing section headers and splitting content into three files: `SOUL.md` (Persona/Tone), `AGENTS.md` (Mission/Workflow), and `IDENTITY.md` (Metadata).

**Output Path:** `integrations/openclaw/{slug}/`

**Sources:** [scripts/convert.sh:246-335]()

### Qwen Code: `convert_qwen()`

Generates SubAgent files with optional tools field:

**Output Path:** `integrations/qwen/agents/{slug}.md`

**Conditional Frontmatter:** Includes `tools: {tools}` field only if present in source frontmatter.

**Sources:** [scripts/convert.sh:337-370]()

### Kimi Code: `convert_kimi()`

Converts agents to a YAML specification and separate system prompt file:

**Output Path:** `integrations/kimi/{slug}/agent.yaml` and `integrations/kimi/{slug}/system_prompt.md`

**Sources:** [scripts/convert.sh:372-419]()

## Validation Pipeline

The linting system enforces a **fail-fast quality gate** that blocks invalid agents before they enter the repository.

```mermaid
graph TB
    AGENT_FILE["Agent .md file"]
    
    subgraph "lint_file() Function"
        CHECK_FM["Check first line == '---'"]
        EXTRACT_FM["Extract frontmatter<br/>awk: between first and second ---"]
        
        CHECK_REQ["Check REQUIRED_FRONTMATTER<br/>name, description, color<br/>grep -qE '^field:'"]
        
        EXTRACT_BODY["Extract body<br/>awk: n>=2 (after second ---)"]
        
        CHECK_REC["Check RECOMMENDED_SECTIONS<br/>Identity, Core Mission, Critical Rules<br/>grep -qi (case-insensitive)"]
        
        CHECK_LENGTH["Check body word count<br/>wc -w >= 50"]
    end
    
    subgraph "Exit Codes"
        ERROR["ERROR: missing frontmatter<br/>or required fields<br/>errors++"]
        
        WARN["WARN: missing sections<br/>or short body<br/>warnings++"]
        
        SUCCESS["PASSED<br/>exit 0"]
        
        FAILED["FAILED<br/>exit 1"]
    end
    
    AGENT_FILE --> CHECK_FM
    CHECK_FM -->|Missing| ERROR
    CHECK_FM -->|Present| EXTRACT_FM
    
    EXTRACT_FM --> CHECK_REQ
    CHECK_REQ -->|Missing| ERROR
    CHECK_REQ -->|Present| EXTRACT_BODY
    
    EXTRACT_BODY --> CHECK_REC
    CHECK_REC -->|Missing| WARN
    CHECK_REC -->|Present| CHECK_LENGTH
    
    CHECK_LENGTH -->|< 50 words| WARN
    CHECK_LENGTH -->|>= 50 words| SUCCESS
    
    ERROR --> FAILED
    WARN --> SUCCESS
```

**Sources:** [scripts/lint-agents.sh:33-79]()

## Tool Detection and Installation Scopes

The `install.sh` script implements automatic tool detection and installs to appropriate scopes:

| Tool | Install Scope | Target Directory |
|------|---------------|------------------|
| Claude Code | User | `~/.claude/agents/` |
| GitHub Copilot | User | `~/.github/agents/` + `~/.copilot/agents/` |
| Antigravity | User | `~/.gemini/antigravity/skills/` |
| Gemini CLI | User | `~/.gemini/extensions/agency-agents/` |
| OpenClaw | User | `~/.openclaw/agency-agents/` |
| Qwen Code | User | `~/.qwen/agents/` |
| Kimi Code | User | `~/.config/kimi/agents/` |
| OpenCode | Project | `.opencode/agents/` |
| Cursor | Project | `.cursor/rules/` |
| Aider | Project | `./CONVENTIONS.md` |
| Windsurf | Project | `./.windsurfrules` |

**Sources:** [scripts/install.sh:12-23](), [scripts/install.sh:141-151](), [integrations/README.md:8-18]()

---

# Page: Conversion Pipeline

# Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/README.md](integrations/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)

</details>



The conversion pipeline transforms agent definitions from a canonical Markdown+YAML format into tool-specific formats required by 11 AI agent platforms. This pipeline is implemented by `scripts/convert.sh`, which reads agent files from 15 category directories and generates integration outputs in `integrations/<tool>/`.

For information about installing the generated outputs to user or project directories, see [Installation](#2.1). For detailed format specifications of each tool's requirements, see [Format Specifications](#6.2).

---

## Purpose and Scope

The conversion pipeline serves as the **format translation layer** between The Agency's single-source-of-truth agent definitions and the diverse format requirements of supported platforms. It implements five distinct transformation strategies:

1.  **Identity Copy**: Direct copy with minimal frontmatter adjustments (OpenCode, Cursor, Qwen).
2.  **Prefix/Namespace**: Add `agency-` prefix for disambiguation (Antigravity).
3.  **Semantic Split**: Separate persona (`SOUL.md`) from operations (`AGENTS.md`) and metadata (`IDENTITY.md`) (OpenClaw).
4.  **Consolidation**: Merge all agents into a single file (`CONVENTIONS.md` for Aider, `.windsurfrules` for Windsurf).
5.  **Serialization**: Convert Markdown/YAML to specific structured formats (YAML for Kimi).

The pipeline operates on agent files from these directories defined in `AGENT_DIRS`:

| Directory | Purpose |
| :--- | :--- |
| `engineering` | Software development, DevOps, and SRE agents |
| `design` | UI/UX and visual design agents |
| `marketing` | Growth, social media, and localization agents |
| `game-development` | Engine-specific and general game design agents |
| `specialized` | Domain experts (Legal, Medical, Finance) |
| `...` | And 10 other professional divisions |

**Sources:** [scripts/convert.sh:1-25](), [scripts/convert.sh:64-67]()

---

## Conversion Architecture

### System Overview

The following diagram shows the core components of the conversion system and how they interact:

```mermaid
flowchart TB
    subgraph Input["Input Layer"]
        AGENT_DIRS["AGENT_DIRS[]<br/>15 category directories"]
        MD_FILES["*.md files<br/>with YAML frontmatter"]
    end
    
    subgraph Parsing["Parsing Functions"]
        get_field["get_field()"]
        get_body["get_body()"]
        slugify["slugify()"]
        resolve_opencode_color["resolve_opencode_color()"]
    end
    
    subgraph Converters["Per-Tool Converters"]
        convert_antigravity["convert_antigravity()"]
        convert_gemini_cli["convert_gemini_cli()"]
        convert_opencode["convert_opencode()"]
        convert_cursor["convert_cursor()"]
        convert_openclaw["convert_openclaw()"]
        convert_qwen["convert_qwen()"]
        convert_kimi["convert_kimi()"]
        accumulate_aider["accumulate_aider()"]
        accumulate_windsurf["accumulate_windsurf()"]
    end
    
    subgraph Temp["Accumulation Buffers"]
        AIDER_TMP["AIDER_TMP<br/>tempfile"]
        WINDSURF_TMP["WINDSURF_TMP<br/>tempfile"]
    end
    
    subgraph Output["Output Directories"]
        OUT_ANTIGRAVITY["integrations/antigravity/<br>agency-{slug}/SKILL.md"]
        OUT_OPENCODE["integrations/opencode/<br>agents/{slug}.md"]
        OUT_CURSOR["integrations/cursor/<br>rules/{slug}.mdc"]
        OUT_OPENCLAW["integrations/openclaw/{slug}/<br>SOUL.md + AGENTS.md + IDENTITY.md"]
        OUT_QWEN["integrations/qwen/<br>agents/{slug}.md"]
        OUT_KIMI["integrations/kimi/<br>agents/{slug}/agent.yaml"]
        OUT_AIDER["integrations/aider/<br>CONVENTIONS.md"]
        OUT_WINDSURF["integrations/windsurf/<br>.windsurfrules"]
    end
    
    AGENT_DIRS --> MD_FILES
    MD_FILES --> get_field
    MD_FILES --> get_body
    
    get_field --> convert_antigravity
    get_field --> convert_kimi
    get_field --> convert_opencode
    
    get_body --> convert_openclaw
    get_body --> accumulate_aider
    
    slugify --> convert_antigravity
    slugify --> convert_qwen
    
    resolve_opencode_color --> convert_opencode
    
    convert_antigravity --> OUT_ANTIGRAVITY
    convert_kimi --> OUT_KIMI
    convert_opencode --> OUT_OPENCODE
    convert_cursor --> OUT_CURSOR
    convert_openclaw --> OUT_OPENCLAW
    convert_qwen --> OUT_QWEN
    
    accumulate_aider --> AIDER_TMP
    accumulate_windsurf --> WINDSURF_TMP
    AIDER_TMP --> OUT_AIDER
    WINDSURF_TMP --> OUT_WINDSURF
```

**Sources:** [scripts/convert.sh:59-67](), [scripts/convert.sh:87-105](), [scripts/convert.sh:423-457]()

---

## Input Processing and Parsing

### Frontmatter Extraction

The `get_field()` function extracts YAML frontmatter fields using `awk` pattern matching. It uses a state machine that tracks frontmatter block delimiters (`---`) with a counter variable `fm`. When `fm == 1`, it's inside the frontmatter block and searches for lines matching `^field: `.

**Sources:** [scripts/convert.sh:87-93]()

### Body Extraction

The `get_body()` function strips the frontmatter and returns only the Markdown content by printing lines only after the second `---` delimiter is encountered (`fm>=2`).

**Sources:** [scripts/convert.sh:97-99]()

### Slugification

The `slugify()` function converts human-readable names to filesystem-safe identifiers. It performs lowercase conversion, replaces non-alphanumeric characters with dashes, deduplicates dashes, and trims edges.

| Input | Output |
| :--- | :--- |
| "Frontend Developer" | "frontend-developer" |
| "Reality Checker" | "reality-checker" |

**Sources:** [scripts/convert.sh:103-105]()

---

## Transformation Strategies by Tool

### Strategy 1: Identity Copy with Frontmatter Augmentation

#### OpenCode Format
The `convert_opencode()` function adds OpenCode-specific fields. It uses `resolve_opencode_color()` to map named colors (e.g., `neon-green`, `metallic-blue`) to standard Hex values (e.g., `#10B981`, `#3B82F6`) required by the OpenCode UI.

**Sources:** [scripts/convert.sh:159-200](), [scripts/convert.sh:202-223]()

#### Cursor and Qwen Format
`convert_cursor()` generates `.mdc` files with `globs` and `alwaysApply` fields [scripts/convert.sh:225-246](). `convert_qwen()` creates SubAgent files with a `tools` field if present in the source [scripts/convert.sh:339-372]().

---

### Strategy 2: Prefix/Namespace Addition

#### Antigravity
The `convert_antigravity()` function creates `SKILL.md` files in subdirectories named `agency-{slug}`. This prefix prevents naming collisions with native community skills in the `~/.gemini/antigravity/skills/` directory.

**Sources:** [scripts/convert.sh:109-133]()

---

### Strategy 3: Semantic Split (OpenClaw)

OpenClaw requires separating the agent's "soul" (identity/rules) from its "agents" (workflow/mission).

```mermaid
flowchart TD
    AGENT_FILE["Source Agent .md"] --> get_body["get_body()"]
    get_body --> SPLIT["Split by Header (##)"]
    
    subgraph Classification["Section Classification"]
        SOUL_MATCH{"Matches Identity/Rules?"}
        SOUL_MATCH -- Yes --> SOUL["SOUL.md"]
        SOUL_MATCH -- No --> AGENTS["AGENTS.md"]
    end
    
    SPLIT --> Classification
    AGENT_FILE --> IDENTITY["IDENTITY.md<br/>(Name + Emoji + Vibe)"]
```

The split logic uses regex to identify sections like `identity`, `communication`, `style`, or `critical rule` for the `SOUL.md` file, while defaulting other sections to `AGENTS.md`.

**Sources:** [scripts/convert.sh:248-337]()

---

### Strategy 4: Consolidation (Aider/Windsurf)

Aider and Windsurf use a single-file approach. The script uses temporary files (`AIDER_TMP`, `WINDSURF_TMP`) to accumulate all agents into `CONVENTIONS.md` or `.windsurfrules` respectively.

**Sources:** [scripts/convert.sh:374-442](), [scripts/convert.sh:541-551]()

---

### Strategy 5: Structured Serialization (Kimi)

The `convert_kimi()` function transforms the Markdown agent into a YAML specification. It extracts the `name` and `description`, then places the entire body into a `system_prompt` field within `agent.yaml`.

**Sources:** [scripts/convert.sh:444-472]()

---

## Parallel Processing

The conversion pipeline supports parallel execution via the `--parallel` flag to significantly reduce regeneration time for the 150+ agents across 11 platforms.

- **Flag**: `--parallel` [scripts/convert.sh:27]()
- **Job Control**: `--jobs N` (defaults to CPU core count) [scripts/convert.sh:28](), [scripts/convert.sh:76-81]()
- **Implementation**: When `tool` is `all`, the script background-processes each tool's conversion loop.

**Sources:** [scripts/convert.sh:488-495](), [scripts/convert.sh:513-535]()

---

## Output Summary

| Tool | Integration Path | Format |
| :--- | :--- | :--- |
| **Antigravity** | `integrations/antigravity/agency-{slug}/SKILL.md` | Skill folder |
| **OpenClaw** | `integrations/openclaw/{slug}/SOUL.md` | 3-file Workspace |
| **Kimi** | `integrations/kimi/agents/{slug}/agent.yaml` | YAML Spec |
| **Aider** | `integrations/aider/CONVENTIONS.md` | Consolidated Markdown |
| **Windsurf** | `integrations/windsurf/.windsurfrules` | Consolidated Rules |
| **Qwen** | `integrations/qwen/agents/{slug}.md` | SubAgent Markdown |

**Sources:** [integrations/README.md:1-19](), [scripts/convert.sh:12-21]()

---

# Page: Format Specifications

# Format Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/README.md](integrations/README.md)
- [integrations/aider/README.md](integrations/aider/README.md)
- [integrations/antigravity/README.md](integrations/antigravity/README.md)
- [integrations/claude-code/README.md](integrations/claude-code/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/opencode/README.md](integrations/opencode/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [integrations/windsurf/README.md](integrations/windsurf/README.md)

</details>



This document provides detailed specifications for all target formats produced by The Agency's conversion pipeline. Each of the 11 supported AI agent platforms requires a different file format, frontmatter schema, or structural organization. The conversion system implements distinct transformation strategies to bridge the canonical source format to tool-specific requirements.

For information about the conversion process and pipeline architecture, see [Conversion Pipeline](#6.1). For platform-specific installation paths and activation commands, see [Tool-Specific Configuration](#6.3).

---

## Source Agent Format

All agents in The Agency use a canonical Markdown format with YAML frontmatter. This is the single source of truth from which all tool-specific formats are derived.

### Frontmatter Schema

The frontmatter block defines metadata about the agent. It must begin and end with `---` delimiters.

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `name` | string | Yes | Human-readable agent name (e.g., "Frontend Developer") |
| `description` | string | Yes | Brief description of the agent's role and capabilities |
| `color` | string | Yes | Visual identifier (named color or hex code) |
| `emoji` | string | No | Unicode emoji character for visual identity |
| `vibe` | string | No | Short phrase capturing the agent's personality |
| `tools` | string | No | Comma-separated list of tools the agent can access |

**Sources:** [scripts/lint-agents.sh:27-28](), [scripts/convert.sh:58-73]()

### Body Structure

The body follows the frontmatter and contains structured sections. The linter recommends (but does not enforce) three core sections:

- **Identity** — Persona, communication style, boundaries
- **Core Mission** — Primary objectives and deliverables
- **Critical Rules** — Non-negotiable constraints

Additional sections vary by agent specialization (e.g., workflow steps, domain knowledge, anti-patterns).

**Sources:** [scripts/lint-agents.sh:28](), [scripts/lint-agents.sh:63-72]()

---

## Transformation Strategy Overview

The conversion pipeline implements five distinct strategies based on each tool's architectural requirements.

### Strategy Diagram

```mermaid
graph TB
    Source["Source Format<br/>agent.md<br/>(name, description, color, body)"]
    
    Source --> S1["Identity Copy"]
    Source --> S2["Prefix/Namespace"]
    Source --> S3["Semantic Split"]
    Source --> S4["Full Consolidation"]
    Source --> S5["YAML Schema"]
    
    S1 --> T1["Claude Code<br/>~/.claude/agents/"]
    S1 --> T2["GitHub Copilot<br/>~/.github/agents/"]
    S1 --> T3["OpenCode<br/>.opencode/agents/"]
    
    S2 --> T4["Antigravity<br/>~/.gemini/antigravity/skills/<br/>agency-{slug}/SKILL.md"]
    S2 --> T5["Gemini CLI<br/>~/.gemini/extensions/agency-agents/<br/>skills/{slug}/SKILL.md"]
    
    S3 --> T6["OpenClaw<br/>~/.openclaw/agency-agents/<br/>{slug}/SOUL.md + AGENTS.md + IDENTITY.md"]
    
    S4 --> T7["Aider<br/>./CONVENTIONS.md"]
    S4 --> T8["Windsurf<br/>./.windsurfrules"]
    
    S1 --> T9["Cursor<br/>.cursor/rules/{slug}.mdc"]
    S1 --> T10["Qwen<br/>.qwen/agents/{slug}.md"]

    S5 --> T11["Kimi Code<br/>~/.config/kimi/agents/{slug}/agent.yaml"]
    
    style Source fill:#f0f0f0
```

**Sources:** [scripts/convert.sh:1-532](), [integrations/README.md:6-19]()

### Strategy Comparison Table

| Strategy | Tools | Transformation | File Count | Reason |
|----------|-------|----------------|------------|--------|
| Identity Copy | Claude Code, GitHub Copilot | None — source format is native | 1:1 (150+ agents) | Native Markdown+YAML support |
| Identity Copy (Modified) | OpenCode, Cursor, Qwen | Minimal frontmatter changes | 1:1 (150+ agents) | Nearly-native format with small tweaks |
| Prefix/Namespace | Antigravity, Gemini CLI | Add `agency-` prefix to slug | 1:1 (150+ agents) | Avoid naming conflicts with community skills |
| Semantic Split | OpenClaw | Split body by section keywords | 1:3 (150+ agents → 450+ files) | Separates persona (SOUL) from operations (AGENTS) |
| Full Consolidation | Aider, Windsurf | Concatenate all agents | 150+:1 | Tools expect monolithic configuration |
| YAML Schema | Kimi Code | YAML metadata + external system prompt | 1:2 (150+ agents → 300+ files) | Kimi CLI expects YAML/TXT split |

**Sources:** [scripts/convert.sh:82-419](), [integrations/README.md:1-241]()

---

## Native and Modified Native Formats

### Claude Code & GitHub Copilot
These tools consume the source Markdown format verbatim. Files are copied to `~/.claude/agents/` or `~/.github/agents/` with their original names slugified.

**Sources:** [integrations/claude-code/README.md:1-14](), [integrations/github-copilot/README.md:1-15]()

### OpenCode
OpenCode agents require a `mode: subagent` field and color normalization to uppercase hex codes via `resolve_opencode_color()`.

**Color Resolution Logic:**
```mermaid
flowchart LR
    Input["color field"] --> Normalize["Lowercase & Trim"]
    Normalize --> Map{"In Map?"}
    Map -->|Yes| Hex["Get Hex (e.g. cyan -> #00FFFF)"]
    Map -->|No| Valid{"Is Hex?"}
    Valid -->|Yes| Final["Upper Hex"]
    Valid -->|No| Default["#6B7280"]
```
**Sources:** [scripts/convert.sh:133-200](), [integrations/opencode/README.md:32-47]()

### Cursor
Cursor uses `.mdc` files. The converter sets `globs: ""` and `alwaysApply: false` by default.

**Sources:** [scripts/convert.sh:202-223](), [integrations/cursor/README.md:26-32]()

### Qwen Code
Qwen SubAgents use minimal frontmatter: `name` (slugified), `description`, and `tools` (if present).

**Sources:** [scripts/convert.sh:316-349](), [integrations/qwen/README.md:40-41]()

---

## Prefixed/Namespaced Formats

### Antigravity & Gemini CLI
Antigravity skills are stored in `~/.gemini/antigravity/skills/` as `SKILL.md`. Slugs are prefixed with `agency-` to avoid conflicts.

**Antigravity Frontmatter:**
- `risk: low`
- `source: community`
- `date_added: YYYY-MM-DD`

**Sources:** [scripts/convert.sh:83-130](), [integrations/antigravity/README.md:39-50]()

---

## Semantic Split: OpenClaw

OpenClaw agents are split into a workspace containing three files. The `convert_openclaw()` function uses keyword matching to route sections.

| Target File | Content Types | Keywords Matched |
|-------------|---------------|------------------|
| **SOUL.md** | Persona & Constraints | `identity`, `communication`, `style`, `critical rule` |
| **AGENTS.md** | Missions & Operations | Everything else (workflow, mission, etc.) |
| **IDENTITY.md** | Metadata | `name`, `emoji`, `vibe` (or `description` fallback) |

**Logic Flow:**
```mermaid
graph TD
    P["Parser"] --> H{"Header Type?"}
    H -->|Soul| S["SOUL.md"]
    H -->|Agent| A["AGENTS.md"]
    H -->|Metadata| I["IDENTITY.md"]
```
**Sources:** [scripts/convert.sh:225-314](), [integrations/openclaw/README.md:1-6]()

---

## YAML Formats: Kimi Code

Kimi Code requires a directory per agent containing an `agent.yaml` and a `system_prompt.txt`.

**YAML Schema:**
```yaml
name: "Frontend Developer"
description: "Expert frontend developer..."
system_prompt_file: "system_prompt.txt"
```

**Sources:** [scripts/convert.sh:421-456](), [integrations/kimi/README.md:191-220]()

---

## Consolidated Formats: Aider & Windsurf

These tools consolidate the entire 150+ agent roster into a single file to provide global context.

- **Aider:** `CONVENTIONS.md`. Uses `>` blockquotes for descriptions and `---` separators.
- **Windsurf:** `.windsurfrules`. Uses `================` banner separators between agents.

**Sources:** [scripts/convert.sh:358-419](), [integrations/aider/README.md:1-5](), [integrations/windsurf/README.md:1-3]()

---

# Page: Tool-Specific Configuration

# Tool-Specific Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [integrations/aider/README.md](integrations/aider/README.md)
- [integrations/antigravity/README.md](integrations/antigravity/README.md)
- [integrations/claude-code/README.md](integrations/claude-code/README.md)
- [integrations/cursor/README.md](integrations/cursor/README.md)
- [integrations/gemini-cli/README.md](integrations/gemini-cli/README.md)
- [integrations/kimi/README.md](integrations/kimi/README.md)
- [integrations/opencode/README.md](integrations/opencode/README.md)
- [integrations/windsurf/README.md](integrations/windsurf/README.md)

</details>



This page provides platform-by-platform configuration details, activation commands, and troubleshooting guidance for each of the 11 supported AI agent platforms. Each tool has unique installation paths, activation patterns, and configuration requirements.

For information about how `convert.sh` transforms agent definitions, see [6.1 Conversion Pipeline](). For detailed format specifications, see [6.2 Format Specifications](). For general installation instructions, see [2.1 Installation]().

---

## Installation Scope Architecture

The Agency supports two distinct installation scopes:

- **User-scoped**: Agents install to `~/.toolname/` directories and are available across all projects on the system.
- **Project-scoped**: Agents install to `.toolname/` directories within a specific project and are versioned with that codebase.

### Scope and Entity Mapping

The following diagram maps the logical tool names to their specific installation paths and the resulting file entities within the "Code Entity Space".

```mermaid
graph TB
    subgraph "User-Scoped Tools (Global)"
        CLAUDE["Claude Code<br/>~/.claude/agents/*.md"]
        COPILOT["GitHub Copilot<br/>~/.github/agents/*.md<br/>~/.copilot/agents/*.md"]
        ANTI["Antigravity<br/>~/.gemini/antigravity/skills/agency-*/SKILL.md"]
        GEMINI["Gemini CLI<br/>~/.gemini/extensions/agency-agents/skills/*/SKILL.md"]
        OPENCLAW["OpenClaw<br/>~/.openclaw/agency-agents/*/SOUL.md"]
        QWEN_USER["Qwen Code (user)<br/>~/.qwen/agents/*.md"]
        KIMI_USER["Kimi CLI (user)<br/>~/.config/kimi/agents/*/agent.yaml"]
    end
    
    subgraph "Project-Scoped Tools (Local)"
        OPENCODE[".opencode/agents/*.md"]
        CURSOR[".cursor/rules/*.mdc"]
        AIDER["CONVENTIONS.md"]
        WINDSURF[".windsurfrules"]
        QWEN_PROJ[".qwen/agents/*.md"]
    end
    
    INSTALL["install.sh"] --> CLAUDE
    INSTALL --> COPILOT
    INSTALL --> ANTI
    INSTALL --> GEMINI
    INSTALL --> OPENCLAW
    INSTALL --> QWEN_USER
    INSTALL --> KIMI_USER
    
    INSTALL_PROJECT["install.sh<br/>(from project root)"] --> OPENCODE
    INSTALL_PROJECT --> CURSOR
    INSTALL_PROJECT --> AIDER
    INSTALL_PROJECT --> WINDSURF
    INSTALL_PROJECT --> QWEN_PROJ
```

**Sources**: [scripts/install.sh:272-445](), [integrations/opencode/README.md:48-57](), [integrations/kimi/README.md:23-23]()

---

## Tool Activation Patterns

Each platform utilizes a specific "Natural Language" trigger to bridge the gap into the "Code Entity Space" where the agent definitions reside.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_CLAUDE["'Activate Frontend Developer'"]
        NL_CURSOR["'@frontend-developer'"]
        NL_OPENCODE["'@frontend-developer'"]
        NL_ANTI["'Use agency-frontend-developer skill'"]
        NL_KIMI["'kimi --agent-file ...'"]
    end

    subgraph "Code Entity Space"
        CE_CLAUDE["~/.claude/agents/frontend-developer.md"]
        CE_CURSOR[".cursor/rules/frontend-developer.mdc"]
        CE_OPENCODE[".opencode/agents/frontend-developer.md"]
        CE_ANTI["~/.gemini/antigravity/skills/agency-frontend-developer/SKILL.md"]
        CE_KIMI["~/.config/kimi/agents/frontend-developer/agent.yaml"]
    end

    NL_CLAUDE -.->|Matches Name| CE_CLAUDE
    NL_CURSOR -.->|Matches Slug| CE_CURSOR
    NL_OPENCODE -.->|Matches Slug| CE_OPENCODE
    NL_ANTI -.->|Matches Slug| CE_ANTI
    NL_KIMI -.->|Direct Path| CE_KIMI
```

**Sources**: [integrations/claude-code/README.md:16-26](), [integrations/cursor/README.md:16-22](), [integrations/opencode/README.md:18-29](), [integrations/antigravity/README.md:15-28](), [integrations/kimi/README.md:27-34]()

---

## Claude Code

### Installation and Activation
Claude Code is the primary target for The Agency. No conversion is required. Agents are installed by copying `.md` files directly to `~/.claude/agents/` [integrations/claude-code/README.md:1-14]().

**Activation Command**:
Reference the agent by its `name` field in the frontmatter:
- "Activate Frontend Developer"
- "Use the Reality Checker agent" [integrations/claude-code/README.md:18-26]().

---

## Cursor

### Project-Scoped Configuration
Cursor uses `.mdc` files located in `.cursor/rules/` [integrations/cursor/README.md:3-14](). These are project-scoped and should be installed from the project root.

**Activation**:
- Use the `@` symbol followed by the agent slug: `@frontend-developer` [integrations/cursor/README.md:18-22]().
- **Always-on rules**: Edit the `.mdc` frontmatter to include `alwaysApply: true` and specific `globs` (e.g., `**/*.tsx`) to have the agent monitor specific file types automatically [integrations/cursor/README.md:24-32]().

---

## OpenCode

### Subagent Mode
OpenCode integration uses a specific `mode: subagent` in the YAML frontmatter [integrations/opencode/README.md:3-6](). This prevents the 150+ agents from cluttering the primary UI picker, instead making them available on-demand.

**Activation**:
Invoke with the `@` prefix in the OpenCode chat:
- `@frontend-developer help build this component` [integrations/opencode/README.md:18-24]().

**Hex Color Mapping**:
The converter automatically transforms named colors (e.g., `cyan`) into hex codes (e.g., `"#00FFFF"`) for OpenCode compatibility [integrations/opencode/README.md:32-47]().

---

## Kimi Code CLI

### Configuration Structure
Kimi requires a directory-based structure for each agent, containing an `agent.yaml` specification and a `system.md` prompt [integrations/kimi/README.md:3-5]().

**Installation Path**: `~/.config/kimi/agents/` [integrations/kimi/README.md:23-23]().

**Activation**:
Load a specific agent using the `--agent-file` flag:
```bash
kimi --agent-file ~/.config/kimi/agents/frontend-developer/agent.yaml "Review this React component"
```
[integrations/kimi/README.md:27-34]().

**Troubleshooting**:
If the agent is not recognized, verify the YAML syntax:
`python3 -c "import yaml; yaml.safe_load(open('path/to/agent.yaml'))"` [integrations/kimi/README.md:102-108]().

---

## Antigravity

### Skill Slugs
To prevent conflicts with existing system skills, all Agency agents are prefixed with `agency-` in Antigravity [integrations/antigravity/README.md:3-5]().

**Installation Path**: `~/.gemini/antigravity/skills/` [integrations/antigravity/README.md:12-13]().

**Activation**:
```
Use the agency-frontend-developer skill to review this component.
```
[integrations/antigravity/README.md:15-21]().

---

## Aider and Windsurf

### Consolidated Rules
Both Aider and Windsurf utilize a "Consolidated" strategy where all 150+ agent definitions are merged into a single file in the project root to minimize file system overhead.

| Tool | Filename | Activation |
|------|----------|------------|
| **Aider** | `CONVENTIONS.md` | Auto-read or `aider --read CONVENTIONS.md` |
| **Windsurf** | `.windsurfrules` | Auto-read by the Windsurf IDE |

**Sources**: [integrations/aider/README.md:1-32](), [integrations/windsurf/README.md:1-20]()

---

## Qwen Code

### Agent Management
Qwen agents are installed as SubAgent `.md` files.

**Activation**:
After installing to `.qwen/agents/`, you must refresh the internal agent registry:
```bash
/agents manage
```
[scripts/install.sh:444-444]().

---

## OpenClaw

### Gateway Management
OpenClaw splits agents into `SOUL.md`, `AGENTS.md`, and `IDENTITY.md` [integrations/openclaw/README.md:1-6]().

**Troubleshooting**:
After running the installer, the OpenClaw gateway must be restarted to detect the new workspace-based agents:
```bash
openclaw gateway restart
```
[integrations/openclaw/README.md:20-28]().

---

## Gemini CLI

### Extension Extensions
The Agency is packaged as a Gemini CLI extension located in `~/.gemini/extensions/agency-agents/` [integrations/gemini-cli/README.md:3-4]().

**Structure**:
The extension includes a `gemini-extension.json` manifest that registers the `skills/` subdirectory [integrations/gemini-cli/README.md:24-34]().

**Activation**:
Reference by skill name: "Use the frontend-developer skill" [integrations/gemini-cli/README.md:18-22]().

---

## Tool Comparison Matrix

| Tool | Configuration Path | Scope | Format |
| :--- | :--- | :--- | :--- |
| Claude Code | `~/.claude/agents/` | User | Native `.md` |
| Cursor | `.cursor/rules/` | Project | `.mdc` (Rules) |
| OpenCode | `.opencode/agents/` | Project | `.md` (Subagent) |
| Kimi | `~/.config/kimi/agents/` | User | `agent.yaml` + `system.md` |
| Aider | `./CONVENTIONS.md` | Project | Consolidated `.md` |
| Windsurf | `./.windsurfrules` | Project | Consolidated Rules |
| Antigravity | `~/.gemini/antigravity/skills/` | User | `SKILL.md` (agency- prefix) |
| OpenClaw | `~/.openclaw/agency-agents/` | User | 3-file Workspace |

**Sources**: [scripts/install.sh:272-445](), [integrations/README.md:1-175]()

---

## Troubleshooting

### Integration Files Missing
If the installer reports missing integration files, you must run the conversion pipeline first.
```bash
./scripts/convert.sh --tool <tool-name>
```
[integrations/kimi/README.md:85-91](), [integrations/gemini-cli/README.md:8-14]().

### Project vs Global Conflicts
For tools like OpenCode, agents can be installed globally by overriding the path:
```bash
./scripts/install.sh --tool opencode --path ~/.config/opencode/agents
```
[integrations/opencode/README.md:48-57]().

**Sources**: [integrations/opencode/README.md:1-64](), [integrations/claude-code/README.md:1-32](), [integrations/antigravity/README.md:1-50](), [integrations/cursor/README.md:1-39](), [integrations/windsurf/README.md:1-27](), [integrations/aider/README.md:1-39](), [integrations/gemini-cli/README.md:1-41](), [integrations/kimi/README.md:1-109](), [scripts/install.sh:272-445]()

---

# Page: Localization & i18n

# Localization & i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/i18n/README.md](scripts/i18n/README.md)
- [scripts/i18n/agent-names-zh.json](scripts/i18n/agent-names-zh.json)
- [scripts/i18n/localize-agents-zh.ps1](scripts/i18n/localize-agents-zh.ps1)

</details>



The Agency provides specialized support for Chinese (zh-CN) localization, specifically targeting the metadata displayed in AI agent interfaces. This system allows Chinese-speaking users to browse and select agents using native names and descriptions while maintaining the underlying English persona instructions for optimal LLM performance.

## Overview

The localization system is designed as a post-installation transformation layer. It targets platforms like GitHub Copilot that read agent metadata from local Markdown files. By translating the `name` and `description` fields in the YAML frontmatter, the system improves discoverability in tool-specific UIs (e.g., the Copilot agent picker) without modifying the core logic of the agents.

### Localization Workflow
The following diagram illustrates how English source agents are transformed into localized versions within the user's environment.

**Agent Localization Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        A["Agent Markdown (.md)"] -- "English Name/Desc" --> B["install.sh"]
    end

    subgraph "Local Environment"
        B -- "Deploys to" --> C["~/.github/agents/*.md"]
        D["agent-names-zh.json"] -- "Translation Map" --> E["localize-agents-zh.ps1"]
        C -- "Read/Parse" --> E
        E -- "Write UTF-8" --> F["Localized Agents"]
    end

    subgraph "Tool Space"
        F -- "Metadata Display" --> G["GitHub Copilot Agent Picker"]
    end
```
Sources: [scripts/i18n/README.md:1-40](), [scripts/i18n/localize-agents-zh.ps1:1-38]()

---

## Translation Mapping (`agent-names-zh.json`)

The core of the i18n system is a JSON-based translation map containing over 130 entries. Each entry maps an English agent name to a localized name and a professional description.

### Structure
The mapping uses the original agent `name` as the key.
*   **Key**: The exact string found in the `name:` field of the source YAML.
*   **name**: The Simplified Chinese translation.
*   **description**: A concise summary of the agent's role and expertise in Chinese.

| Original Name | Localized Name | Description (zh-CN) |
| :--- | :--- | :--- |
| `Frontend Developer` | 前端开发工程师 | 专注现代 Web 技术、React/Vue/Angular 框架... |
| `AI Engineer` | AI 工程师 | 机器学习模型部署、AI 集成与数据管道专家 |
| `Security Engineer` | 安全工程师 | 威胁建模、安全代码审查与应用安全架构专家 |

Sources: [scripts/i18n/agent-names-zh.json:1-15]()

---

## The Localization Script (`localize-agents-zh.ps1`)

The `localize-agents-zh.ps1` script is a PowerShell utility that automates the replacement of frontmatter metadata in installed agent files.

### Implementation Logic
The script performs the following operations:
1.  **Target Resolution**: By default, it scans `$env:USERPROFILE\.github\agents` and `$env:USERPROFILE\.copilot\agents` [scripts/i18n/localize-agents-zh.ps1:2-6]().
2.  **YAML Extraction**: It reads the file as UTF-8 and identifies the YAML frontmatter block using `---` delimiters [scripts/i18n/localize-agents-zh.ps1:17-21]().
3.  **Regex Matching**: It uses regex to find the `name:` and `description:` keys within the frontmatter [scripts/i18n/localize-agents-zh.ps1:22-29]().
4.  **In-Place Update**: If a match is found in the JSON map, it replaces the values and writes the file back using `[System.IO.File]::WriteAllText` to ensure proper UTF-8 encoding [scripts/i18n/localize-agents-zh.ps1:30-31]().

**Metadata Transformation Logic**
```mermaid
graph LR
    subgraph "Code Entity Space"
        S["localize-agents-zh.ps1"]
        J["agent-names-zh.json"]
        M["[System.IO.File]::ReadAllText"]
        W["[System.IO.File]::WriteAllText"]
    end

    subgraph "Natural Language Space"
        YAML["YAML Frontmatter"]
        EN["'name: Security Engineer'"]
        ZH["'name: 安全工程师'"]
    end

    S --> M
    M -- "Extracts" --> YAML
    YAML -- "Key: 'Security Engineer'" --> J
    J -- "Value: '安全工程师'" --> S
    S -- "Regex Replace" --> ZH
    ZH --> W
```
Sources: [scripts/i18n/localize-agents-zh.ps1:12-36](), [scripts/i18n/README.md:31-39]()

---

## Usage Instructions

Localization is applied after the initial installation of agents.

### Applying Localization
To localize your installed agents, run the script via PowerShell:
```powershell
# Run with bypass policy to allow local execution
powershell -ExecutionPolicy Bypass -File scripts/i18n/localize-agents-zh.ps1
```
Sources: [scripts/i18n/README.md:16-19]()

### Custom Directories
If agents are installed in a non-standard location, use the `-TargetDirs` parameter:
```powershell
powershell -File scripts/i18n/localize-agents-zh.ps1 -TargetDirs @("C:\custom\path\agents")
```
Sources: [scripts/i18n/README.md:27-29]()

### Post-Processing
After running the script, users must reload the VS Code window (`Ctrl+Shift+P` -> `Reload Window`) to force the GitHub Copilot extension to re-index the modified Markdown files and display the Chinese names [scripts/i18n/localize-agents-zh.ps1:38]().

---

## Adding New Translations

To add a new agent to the localization system, update the `agent-names-zh.json` file.

1.  Open `scripts/i18n/agent-names-zh.json`.
2.  Add a new key-value pair where the key matches the `name` field in the agent's source `.md` file.
3.  Ensure the file is saved with **UTF-8** encoding to prevent character corruption.
4.  Run the PowerShell script again to apply the changes to the installed files.

> **Note**: The script only modifies **installed copies** in the user's profile directory. It does not modify the source files in the repository to ensure that the primary codebase remains platform-agnostic and maintains English as the base language [scripts/i18n/README.md:60-63]().

Sources: [scripts/i18n/README.md:58-64](), [scripts/i18n/agent-names-zh.json:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-agents.yml](.github/workflows/lint-agents.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [engineering/engineering-codebase-onboarding-engineer.md](engineering/engineering-codebase-onboarding-engineer.md)
- [finance/finance-bookkeeper-controller.md](finance/finance-bookkeeper-controller.md)
- [finance/finance-financial-analyst.md](finance/finance-financial-analyst.md)
- [finance/finance-fpa-analyst.md](finance/finance-fpa-analyst.md)
- [finance/finance-investment-researcher.md](finance/finance-investment-researcher.md)
- [finance/finance-tax-strategist.md](finance/finance-tax-strategist.md)
- [integrations/README.md](integrations/README.md)
- [integrations/github-copilot/README.md](integrations/github-copilot/README.md)
- [integrations/openclaw/README.md](integrations/openclaw/README.md)
- [integrations/qwen/README.md](integrations/qwen/README.md)
- [product/product-manager.md](product/product-manager.md)
- [scripts/convert.sh](scripts/convert.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/lint-agents.sh](scripts/lint-agents.sh)
- [specialized/agentic-identity-trust.md](specialized/agentic-identity-trust.md)
- [specialized/identity-graph-operator.md](specialized/identity-graph-operator.md)
- [specialized/specialized-workflow-architect.md](specialized/specialized-workflow-architect.md)
- [specialized/zk-steward.md](specialized/zk-steward.md)
- [strategy/QUICKSTART.md](strategy/QUICKSTART.md)
- [strategy/nexus-strategy.md](strategy/nexus-strategy.md)
- [strategy/playbooks/phase-3-build.md](strategy/playbooks/phase-3-build.md)
- [strategy/playbooks/phase-6-operate.md](strategy/playbooks/phase-6-operate.md)

</details>



This page provides definitions for the specific terminology, architectural patterns, and technical jargon used throughout **The Agency** codebase. It is designed to help onboarding engineers understand the relationships between natural language concepts and their concrete implementations in the scripts and agent definitions.

## Agent System Terminology

The core of the repository consists of specialized AI personalities defined in Markdown files.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Agent Definition** | A Markdown file containing YAML frontmatter and specific persona/operational sections. | [CONTRIBUTING.md:84-152]() |
| **Frontmatter** | The YAML block at the top of an agent file defining metadata like `name`, `color`, and `vibe`. | [scripts/lint-agents.sh:32-32]() |
| **Persona** | Sections defining *who* the agent is (Identity, Communication Style, Critical Rules). | [CONTRIBUTING.md:159-162]() |
| **Operations** | Sections defining *what* the agent does (Core Mission, Deliverables, Workflow). | [CONTRIBUTING.md:164-170]() |
| **SOUL** | The "Persona" part of an agent, extracted during conversion for tools like OpenClaw. | [scripts/lint-agents.sh:38-51]() |
| **AGENTS** | The "Operations" part of an agent, defining tasks and deliverables. | [scripts/lint-agents.sh:49-51]() |
| **Division** | A directory grouping agents by professional domain (e.g., `engineering/`, `marketing/`). | [scripts/install.sh:107-110]() |

### Diagram: Agent Entity Mapping
The following diagram bridges the gap between the high-level concept of an "Agent" and how the codebase processes it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Professional Specialist"]
        B["Personality & Voice"]
        C["Workflows & Tasks"]
    end

    subgraph "Code Entity Space"
        D["Agent Markdown File (.md)"]
        E["YAML Frontmatter"]
        F["## Persona Sections"]
        G["## Operations Sections"]
        
        D --> E
        D --> F
        D --> G
    end

    subgraph "Processing Logic (scripts/lint-agents.sh)"
        H["classify_header_target()"]
        I["SOUL.md"]
        J["AGENTS.md"]
        
        F --> H
        G --> H
        H -- "identity/style" --> I
        H -- "mission/workflow" --> J
    end

    A --- D
    B --- F
    C --- G
```
**Sources:** [CONTRIBUTING.md:154-175](), [scripts/lint-agents.sh:38-51]()

## Tool Integration Jargon

The Agency supports 11+ platforms, each with its own terminology for "agents."

*   **Skill**: The unit of functionality for **Antigravity** and **Gemini CLI**. Skills are usually prefixed with `agency-` to avoid collisions [scripts/convert.sh:115-115]().
*   **SubAgent**: The term used by **Qwen Code** and **OpenCode** for specialized agents [integrations/README.md:218-222]().
*   **Rule (.mdc)**: The format used by **Cursor** to define agent-like behavior via glob patterns [scripts/convert.sh:16-16]().
*   **Workspace**: An **OpenClaw** directory containing a split identity (`SOUL.md`, `AGENTS.md`, `IDENTITY.md`) [integrations/README.md:131-134]().
*   **Conventions**: A consolidated file (`CONVENTIONS.md`) used by **Aider** to provide global context to the LLM [scripts/install.sh:19-19]().

## NEXUS Pipeline Vocabulary

**NEXUS** (Network of EXperts, Unified in Strategy) is the orchestration framework for multi-agent coordination.

*   **Phase**: One of the 7 stages of the product lifecycle (Phase 0: Discovery to Phase 6: Operate) [strategy/QUICKSTART.md:31-38]().
*   **Quality Gate**: A mandatory validation step between phases where evidence must be provided [strategy/QUICKSTART.md:146-146]().
*   **Dev↔QA Loop**: A recurring cycle where an engineering agent builds a feature and a testing agent (like `Evidence Collector`) verifies it [strategy/QUICKSTART.md:147-147]().
*   **Handoff Template**: A standardized format for transferring context from one agent to the next [strategy/QUICKSTART.md:136-136]().
*   **Reality Checker**: The final authority agent that validates if a project is production-ready, defaulting to a "NEEDS WORK" stance [strategy/QUICKSTART.md:149-149]().

### Diagram: NEXUS Orchestration Flow
This diagram shows how natural language phases map to specific agent groups and the `strategy/` directory logic.

```mermaid
graph LR
    subgraph "Phase Logic (strategy/nexus-strategy.md)"
        P0["Phase 0: Discovery"]
        P1["Phase 1: Strategy"]
        P2["Phase 2: Foundation"]
        P3["Phase 3: Build"]
    end

    subgraph "Agent Groups"
        Research["Trend Researcher, Feedback Synthesizer"]
        Architect["Backend Architect, UX Architect"]
        Engineering["Frontend Developer, Senior Developer"]
        QA["Evidence Collector, Reality Checker"]
    end

    subgraph "Code Implementation"
        Prompt["agent-activation-prompts.md"]
        Template["handoff-templates.md"]
    end

    P0 --> Research
    P1 --> Architect
    P2 --> Engineering
    P3 --> Engineering
    Engineering <--> QA
    
    Research -.-> Prompt
    Architect -.-> Template
```
**Sources:** [strategy/QUICKSTART.md:21-42](), [strategy/QUICKSTART.md:123-141]()

## Domain & Specialized Terms

*   **Zettelkasten**: A knowledge management method used by the `ZK Steward` agent, emphasizing atomic notes and organic connectivity [specialized/zk-steward.md:2-3]().
*   **Identity Graph**: A shared layer for multi-agent systems to ensure different agents resolve the same real-world entity to a single `entity_id` [specialized/identity-graph-operator.md:21-23]().
*   **Canonical Entity**: The single "source of truth" record in an identity system [specialized/identity-graph-operator.md:11-11]().
*   **Blocking/Scoring**: Techniques used by the `Identity Graph Operator` to find and rank potential entity matches [specialized/identity-graph-operator.md:22-22]().
*   **GAAP Compliance**: Generally Accepted Accounting Principles, enforced by the `Bookkeeper & Controller` agent [Wiki TOC: 3.13]().

## Script & CI Concepts

*   **convert.sh**: The primary transformation engine that reads Markdown and outputs tool-specific files into `integrations/` [scripts/convert.sh:3-7]().
*   **install.sh**: The deployment script that moves converted files into local user configuration directories (e.g., `~/.claude/agents/`) [scripts/install.sh:3-7]().
*   **Linter**: The `scripts/lint-agents.sh` script which enforces frontmatter requirements and section presence [scripts/lint-agents.sh:3-6]().
*   **Parallel Mode**: A flag (`--parallel`) in both `convert.sh` and `install.sh` that uses `nproc` or `sysctl` to speed up processing [scripts/install.sh:121-126]().
*   **Slugify**: The process of converting a human-readable name like "Frontend Developer" into a kebab-case string like `frontend-developer` for filenames [scripts/convert.sh:103-105]().

**Sources:** [scripts/convert.sh:1-29](), [scripts/install.sh:1-35](), [scripts/lint-agents.sh:1-10]()